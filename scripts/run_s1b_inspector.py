"""S1b: larger image inspector on the 3 dev studies, same protocol as the focused follow-up.

Resume-safe phases (never overwrite; committed evidence/predictions are never regenerated):
  smoke   - one per-view call on the deployed worker (study 1106, view 0, neutral question)
  collect - 3 studies x 2 candidates x 2 repeats x 2 arms (neutral/focused), fresh per-view
            calls, 384 output tokens; stops the Modal app afterwards (also on failure)
  assess  - Gemini 3.1 Pro assessor via FrozenEvidenceVerifier (current gate applied and the
            ungated proposal saved); the frozen claim-specific gate is replayed offline by
            scripts/analyze_s1b_inspector.py.

Protocol code (questions, rotation, freeze checks) is imported from
scripts/run_followup_experiments.py so the only change vs runs/followup-focused-resume-02
is the inspector worker.
"""
import argparse
import json
import os
import signal
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from run_followup_experiments import focused_question, freeze
from run_vlm_matrix import Deadline, Trace, append, attest, digest, immutable, output_lock, read_rows, summarize, TEXT_MODEL, VISION_MODEL


def now():
    return datetime.now(timezone.utc).isoformat()


def arm_order(case, repeat, arms):
    shift = (int(case['case_id'][:8], 16) + repeat) % len(arms)
    return arms[shift:] + arms[:shift]


def stop_app(out, app, reason):
    from radarena.tracing import safe_value
    started = now()
    try:
        r = subprocess.run(['uv', 'run', '--with', 'modal==1.7.0', 'modal', 'app', 'stop', app, '--yes'],
                           timeout=90, capture_output=True, text=True)
        append(out / 'cleanup.jsonl', {'reason': reason, 'stop_started_utc': started, 'stop_finished_utc': now(),
                                       'returncode': r.returncode, 'output': safe_value(r.stdout + r.stderr)[-2000:]})
        return r.returncode == 0
    except Exception as exc:
        append(out / 'cleanup.jsonl', {'reason': reason, 'stop_started_utc': started, 'status': 'unconfirmed',
                                       'exception': safe_value(str(exc))})
        return False


def worker_handle(config):
    import modal
    m = config['model']
    return modal.Cls.from_name(m['app'], m['class'])(revision=m['revision'])


def smoke(config, cases, out, trace):
    if (out / 'smoke.json').exists():
        print('smoke already done'); return
    from radarena.neutral_blue import NEUTRAL_QUESTION
    worker = worker_handle(config)
    case = next(c for c in cases if c['study_id'] == config['study_ids'][0])
    raw = Path(case['image_paths'][0]).read_bytes()
    result, aid = trace.call('smoke', {'case_id': case['case_id'], 'study_id': case['study_id'], 'view_index': 0},
                             {'image_sha256': case['image_sha256'][0], 'question': NEUTRAL_QUESTION},
                             lambda: worker.inspect.remote(images=[raw], question=NEUTRAL_QUESTION, max_new_tokens=384),
                             lambda r: attest(r, config['model'], config['model']['worker_sha256']))
    immutable(out / 'smoke.json', (json.dumps({'attempt_id': aid, 'result': result}, indent=2) + '\n').encode())
    print(json.dumps({k: result[k] for k in ['input_tokens', 'output_tokens', 'inference_seconds', 'load_seconds', 'output_cap_reached']}))
    print(result['observation'][:1500])


def collect(config, cases, out, trace):
    from radarena.neutral_blue import NEUTRAL_QUESTION
    done = {(r['case_id'], r['repeat'], r['arm']) for r in read_rows(out / 'evidence.jsonl')}
    worker = None
    try:
        for repeat in range(1, config['repeats'] + 1):
            for case in cases:
                for arm in arm_order(case, repeat, list(config['arms'])):
                    if (case['case_id'], repeat, arm) in done:
                        continue
                    if worker is None:
                        worker = worker_handle(config)
                    question = NEUTRAL_QUESTION if arm == 'neutral' else focused_question(case['candidate'])
                    obs = []
                    for i, path in enumerate(case['image_paths']):
                        raw = Path(path).read_bytes()
                        result, aid = trace.call('collect', {'case_id': case['case_id'], 'study_id': case['study_id'], 'repeat': repeat, 'arm': arm, 'view_index': i},
                            {'image_sha256': case['image_sha256'][i], 'question': question},
                            lambda: worker.inspect.remote(images=[raw], question=question, max_new_tokens=384),
                            lambda r: attest(r, config['model'], config['model']['worker_sha256']))
                        obs.append({'tool_call_id': aid, 'observation': result['observation'],
                                    'limitations': result.get('case_limits', ''), 'worker_result': result})
                    append(out / 'evidence.jsonl', {'case_id': case['case_id'], 'study_id': case['study_id'], 'repeat': repeat,
                                                    'arm': arm, 'observations': obs, 'evidence_sha256': digest(obs)})
                    done.add((case['case_id'], repeat, arm))
                    print(f'collected {case["study_id"]} r{repeat} {arm} ({len(done)}/24)', flush=True)
    finally:
        ok = stop_app(out, config['model']['app'], 'after_collect')
        print('modal app stop', 'ok' if ok else 'UNCONFIRMED', flush=True)


def assess(config, cases, out, trace, deadline):
    from dspy.utils.exceptions import AdapterParseError
    from radarena.data import Sentence
    from radarena.neutral_blue import FrozenEvidenceVerifier
    from radarena.runtime import make_models, load_environment
    from radarena.tracing import AuditSession, audit_context, safe_value
    evidence = {(r['case_id'], r['repeat'], r['arm']): r for r in read_rows(out / 'evidence.jsonl')}
    expected = {(c['case_id'], n, a) for c in cases for n in range(1, config['repeats'] + 1) for a in config['arms']}
    if set(evidence) != expected:
        raise ValueError('Assessment requires complete collected evidence')
    preds = read_rows(out / 'predictions.jsonl')
    done = {(r['case_id'], r['repeat'], r['arm']) for r in preds}
    # A timed-out/interrupted assessment may have been billed: keep it as an explicit
    # missing outcome instead of paying to repeat it.
    attempts = read_rows(out / 'attempts.jsonl')
    ended = {r['attempt_id'] for r in attempts if r['event'] == 'end' and r.get('status') == 'ok'}
    for r in attempts:
        if r['event'] == 'start' and r['kind'] == 'assess' and r['attempt_id'] not in ended:
            key = (r['case_id'], r['repeat'], r['arm'])
            if key not in done:
                case = next(c for c in cases if c['case_id'] == r['case_id'])
                append(out / 'predictions.jsonl', {'case_id': r['case_id'], 'study_id': r['study_id'], 'repeat': r['repeat'], 'arm': r['arm'],
                       'status': 'interrupted_output', 'private_label': case['private_label'], 'attempt_id': r['attempt_id'],
                       'exception_message': 'Prior failed/interrupted assessment retained; not repeated.'})
                done.add(key)
    load_environment()
    os.environ.update(RADARENA_TEXT_MODEL=TEXT_MODEL, RADARENA_VISION_MODEL=VISION_MODEL, RADARENA_MAX_TOKENS='2048')

    class BoundedAudit(AuditSession):
        def invoke(self, *a, **kw):
            deadline.check()
            return super().invoke(*a, **kw)
    with audit_context(BoundedAudit(out / 'openrouter_audit', config['api_cap_usd'], 100)) as audit:
        text, _ = make_models(cache=False)
        if text.model != 'openrouter/' + TEXT_MODEL:
            raise ValueError('Assessor differs from the frozen protocol')
        verifier = FrozenEvidenceVerifier(text_lm=text)
        for repeat in range(1, config['repeats'] + 1):
            for case in cases:
                for arm in arm_order(case, repeat, list(config['arms'])):
                    key = (case['case_id'], repeat, arm)
                    if key in done:
                        continue
                    ev = evidence[key]
                    obs = ev['observations']
                    if digest(obs) != ev['evidence_sha256']:
                        raise ValueError('Evidence checksum mismatch')
                    audit.set_context(study_id=case['study_id'], repeat=repeat, case_id=case['case_id'], arm=arm)
                    row = {'case_id': case['case_id'], 'study_id': case['study_id'], 'repeat': repeat, 'arm': arm,
                           'private_label': case['private_label'], 'evidence_sha256': digest(obs)}

                    def run():
                        r = verifier(candidate=[Sentence.model_validate(s) for s in case['candidate']], observations=obs,
                                     strategies=config.get('strategies', {}).get(arm, []))
                        return {'verdict': r.verdict.model_dump(), 'proposed_verdict': r.proposed_verdict.model_dump(),
                                'gated_findings': r.gated_findings}
                    try:
                        result, aid = trace.call('assess', {k: row[k] for k in ['case_id', 'study_id', 'repeat', 'arm']},
                                                 {'candidate': digest(case['candidate']), 'evidence': digest(obs)}, run)
                        row.update(status='ok', attempt_id=aid, **result)
                    except (ValueError, AdapterParseError) as exc:
                        row.update(status='invalid_output', exception_message=safe_value(str(exc)),
                                   proposed_verdict=verifier.last_proposed_verdict)
                    append(out / 'predictions.jsonl', row)
                    done.add(key)
                    print(f'assessed {case["study_id"]} r{repeat} {arm} {row["status"]}', flush=True)


def refreeze(config, out, phase):
    if (out / 'config.json').read_bytes() != (json.dumps(config, sort_keys=True, indent=2) + '\n').encode():
        raise ValueError('Config differs from frozen run config')
    cases = read_rows(out / 'cases.jsonl')
    import hashlib
    if hashlib.sha256(Path(config['benchmark']).read_bytes()).hexdigest() != config['benchmark_sha256']:
        raise ValueError('Benchmark changed')
    snap = out / f'implementation_{phase}'
    for source in [Path(__file__), Path('scripts/run_vlm_matrix.py'), Path('scripts/run_followup_experiments.py'),
                   Path('scripts/audit_claim_specific_gate.py'), *sorted(Path('src/radarena').glob('*.py'))]:
        p = snap / source
        p.parent.mkdir(parents=True, exist_ok=True)
        immutable(p, source.read_bytes())
    return cases


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--config', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--phase', choices=['smoke', 'collect', 'assess'], required=True)
    p.add_argument('--execute', action='store_true')
    a = p.parse_args()
    config = json.loads(a.config.read_text())
    if config['kind'] != 'focused' or config['repeats'] != 2 or not 0 < config['api_cap_usd'] <= .6:
        raise ValueError('Unexpected S1b config')
    out = a.output
    with output_lock(out):
        if a.phase == 'assess' and (out / 'config.json').exists():
            # Amendment (2026-12-06): unrelated concurrent edits to src/radarena made the
            # shared implementation/ snapshot refuse to re-freeze. Verify the frozen config
            # and cases byte-for-byte, then snapshot this phase's code separately.
            cases = refreeze(config, out, a.phase)
        else:
            cases = freeze(config, out)
            p2 = out / 'implementation' / 'scripts' / 'run_s1b_inspector.py'
            p2.parent.mkdir(parents=True, exist_ok=True)
            immutable(p2, Path(__file__).read_bytes())
        if not a.execute:
            print(json.dumps({'dry_run': True, 'cases': len(cases), 'arms': config['arms'], 'phase': a.phase}))
            return
        seconds = config['phase_deadlines_seconds'][a.phase]
        deadline = Deadline(seconds)

        def timed_out(signum, frame):
            raise TimeoutError('Hard phase timeout reached')
        old = signal.signal(signal.SIGALRM, timed_out)
        signal.alarm(seconds)
        append(out / 'phases.jsonl', {'phase': a.phase, 'event': 'start', 'utc': now(), 'deadline_seconds': seconds})
        trace = Trace(out, deadline, digest({'phase': a.phase, 'start': now(), 'config': config}))
        status = 'failed'
        try:
            if a.phase == 'smoke':
                smoke(config, cases, out, trace)
            elif a.phase == 'collect':
                collect(config, cases, out, trace)
            else:
                assess(config, cases, out, trace, deadline)
            status = 'ok'
        finally:
            signal.alarm(0)
            signal.signal(signal.SIGALRM, old)
            append(out / 'phases.jsonl', {'phase': a.phase, 'event': 'end', 'utc': now(), 'status': status})
            if a.phase == 'assess':
                for arm in config['arms']:
                    d = out / arm
                    d.mkdir(exist_ok=True)
                    (d / 'predictions.jsonl').write_text(''.join(json.dumps(r) + '\n' for r in read_rows(out / 'predictions.jsonl') if r['arm'] == arm))
                    (d / 'attempts.jsonl').write_text(''.join(json.dumps(r) + '\n' for r in read_rows(out / 'attempts.jsonl') if r.get('arm') == arm))
                    summarize(d, cases, config['repeats'])


if __name__ == '__main__':
    main()
