"""Explicit continuation of unattempted assessments; never recollect images."""
import argparse
import json
import os
from pathlib import Path
import signal

from run_vlm_matrix import Deadline, Trace, append, digest, immutable, output_lock, read_rows


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--additional-api-cap',type=float,required=True)
    a=p.parse_args()
    if not 0<a.additional_api_cap<=.35:
        raise ValueError('Continuation allowance must be at most $0.35')
    config=json.loads((a.source/'config.json').read_text())
    cases=read_rows(a.source/'cases.jsonl')
    evidence=read_rows(a.source/'evidence.jsonl')
    old=read_rows(a.source/'predictions.jsonl')
    prior_attempts=read_rows(a.source/'attempts.jsonl')
    # A timed-out in-flight request may have been billed. Keep an explicit
    # missing-output outcome instead of silently paying to repeat that trial.
    prior_keys={(r['case_id'],r['repeat'],r['arm']) for r in old}
    for r in prior_attempts:
        if r.get('event')=='end' and r.get('kind')=='assess' and r.get('exception_type')=='TimeoutError':
            key=(r['case_id'],r['repeat'],r['arm'])
            if key not in prior_keys:
                case=next(c for c in cases if c['case_id']==r['case_id'])
                old.append({'case_id':r['case_id'],'study_id':r['study_id'],'repeat':r['repeat'],'arm':r['arm'],
                            'status':'interrupted_output','private_label':case['private_label'],
                            'attempt_id':r['attempt_id'],'exception_message':'Prior timed-out assessment retained; not repeated because charge/output is unknown.'})
                prior_keys.add(key)
    expected={(c['case_id'],n,arm) for c in cases for n in range(1,config['repeats']+1) for arm in config['arms']}
    by_key={(r['case_id'],r['repeat'],r['arm']):r for r in evidence}
    done={(r['case_id'],r['repeat'],r['arm']) for r in old}
    if len(by_key)!=len(evidence) or set(by_key)!=expected or len(done)!=len(old):
        raise ValueError('Missing/duplicate evidence or predictions; cannot resume')
    with output_lock(a.output):
        for name in ['config.json','cases.jsonl','evidence.jsonl']:
            immutable(a.output/name,(a.source/name).read_bytes())
        immutable(a.output/'predictions.jsonl',''.join(json.dumps(r)+'\n' for r in old).encode())
        immutable(a.output/'resume_provenance.json',(json.dumps({'source':str(a.source.resolve()),'source_predictions_sha256':digest(old),'source_attempts_sha256':digest(read_rows(a.source/'attempts.jsonl')),'additional_api_cap_usd':a.additional_api_cap,'accounting':'Prior accounting remains at source; new ledger covers only unattempted calls. Invalid outputs retained and not retried.','prior_budget':json.loads((a.source/'openrouter_audit/budget.json').read_text())},indent=2)+'\n').encode())
        import dspy
        from dspy.utils.exceptions import AdapterParseError
        from radarena.data import Sentence
        from radarena.neutral_blue import FrozenEvidenceVerifier
        from radarena.runtime import make_models
        from radarena.tracing import AuditSession,audit_context,safe_value
        os.environ.update(RADARENA_TEXT_MODEL='google/gemini-3.1-pro-preview',RADARENA_VISION_MODEL='qwen/qwen3-vl-30b-a3b-instruct',RADARENA_MAX_TOKENS='2048')
        deadline=Deadline(600)
        def timeout(signum,frame):raise TimeoutError('Continuation timeout')
        signal.signal(signal.SIGALRM,timeout);signal.alarm(600)
        trace=Trace(a.output,deadline,digest({'source':str(a.source),'config':config}))
        class BoundedAudit(AuditSession):
            def invoke(self,*x,**kw):deadline.check();return super().invoke(*x,**kw)
        try:
            with audit_context(BoundedAudit(a.output/'openrouter_audit',a.additional_api_cap,100)) as audit:
                text,_=make_models(cache=False);verifier=FrozenEvidenceVerifier(text_lm=text)
                for n in range(1,config['repeats']+1):
                    for case in cases:
                        arms=config['arms'];shift=(int(case['case_id'][:8],16)+n)%len(arms)
                        for arm in arms[shift:]+arms[:shift]:
                            key=(case['case_id'],n,arm)
                            if key in done:continue
                            ev=by_key[key];obs=ev['observations']
                            if digest(obs)!=ev['evidence_sha256']:raise ValueError('Evidence checksum mismatch')
                            audit.set_context(study_id=case['study_id'],repeat=n,case_id=case['case_id'],arm=arm)
                            row={'case_id':case['case_id'],'study_id':case['study_id'],'repeat':n,'arm':arm,'private_label':case['private_label'],'evidence_sha256':digest(obs)}
                            def assess():
                                r=verifier(candidate=[Sentence.model_validate(s) for s in case['candidate']],observations=obs,strategies=config.get('strategies',{}).get(arm,[]))
                                return {'verdict':r.verdict.model_dump(),'proposed_verdict':r.proposed_verdict.model_dump(),'gated_findings':r.gated_findings}
                            try:
                                result,aid=trace.call('assess',{k:row[k] for k in ['case_id','study_id','repeat','arm']},{'candidate':digest(case['candidate']),'evidence':digest(obs)},assess)
                                row.update(status='ok',attempt_id=aid,**result)
                            except (ValueError,AdapterParseError) as exc:
                                row.update(status='invalid_output',exception_message=safe_value(str(exc)),proposed_verdict=verifier.last_proposed_verdict)
                            append(a.output/'predictions.jsonl',row)
        finally:signal.alarm(0)


if __name__=='__main__':main()
