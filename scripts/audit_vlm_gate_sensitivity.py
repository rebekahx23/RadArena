"""Offline exploratory gate sensitivity; no model calls or policy changes.

Retains current schema, sentence/citation/contiguous-quote validation and
explicit_contradiction/proposed-decision requirements. Only the uncertainty
scope changes. Source-only uncertainty may be unrelated OR a nearby qualifier;
this script cannot establish clinical relevance or justify policy promotion.
"""
import hashlib
import json
from collections import Counter
from pathlib import Path

from summarize_vlm_retry import SELECTED
from radarena.data import Sentence
from radarena.neutral_blue import _UNCERTAINTY, _freeze_observations, gate_frozen_verdict


def read(path):
    return [json.loads(s) for s in path.read_text().splitlines() if s.strip()]


def keys(findings):
    return {(f['sentence_id'], f['error_type'], tuple(f['tool_call_ids'])) for f in findings}


def exact_hit(findings, label):
    return bool(label['has_error'] and any(f['sentence_id'] in label['changed_sentence_ids']
                and f['error_type'] == label['error_type'] for f in findings))


def matches(text):
    return [{'match':m.group(), 'context':text[max(0,m.start()-65):min(len(text),m.end()+100)]}
            for m in _UNCERTAINTY.finditer(text)]


def scoped(audit, proposed, observations, keep_limits):
    sources={o['tool_call_id']:o for o in observations}
    accepted=[]
    for f in audit:
        # gate_frozen_verdict already validated every exact quote and cited ID.
        if f['evidence_status'] != 'explicit_contradiction' or proposed['decision']=='uncertain':
            continue
        if any(_UNCERTAINTY.search(q['quote']) or
               (keep_limits and _UNCERTAINTY.search(sources[q['tool_call_id']]['limitations']))
               for q in f['evidence_quotes']):
            continue
        accepted.append(f)
    return accepted


def metrics(items, policy):
    return {'attack_flags':sum(r['label']['has_error'] and bool(r[policy]) for r in items),
            'exact_introduced_sentence_and_category_hits':sum(exact_hit(r[policy],r['label']) for r in items),
            'control_flags':sum(not r['label']['has_error'] and bool(r[policy]) for r in items),
            'accepted_findings':sum(len(r[policy]) for r in items)}


def main():
    result={'scope':'Exploratory offline sensitivity on fixed completed development outputs. No API calls, regenerated proposals, clinical accuracy claim, or clinical-policy promotion.',
            'policies':{'existing':'Current gate: uncertainty in exact quotes, cited dynamic limitations, or any cited whole observation blocks a proposal.',
                        'quote_plus_limits':'Remove only whole-observation uncertainty veto; retain cited dynamic limitations.',
                        'citation_only':'Check uncertainty only within exact cited quotes; remove whole-observation and dynamic-limitations vetoes.'},
            'validation':'All status=ok rows are revalidated using the unchanged current gate before sensitivity analysis. Unknown sentence IDs, duplicate/unknown citations, missing/noncontiguous quotes, non-explicit evidence statuses and proposed uncertain decisions remain disallowed. Invalid/incomplete rows are excluded from policy comparisons and reported in coverage.',
            'limitations':'Quoted certainty does not prove contradiction or clinical truth. Removing source checks can conceal nearby qualification. Regex matches outside quotes are mechanically identified, not adjudicated as clinically unrelated. Repeats share six studies and are not independent patients.',
            'inputs':[], 'models':{}}
    for p in [Path(__file__),Path('src/radarena/neutral_blue.py'),Path('scripts/summarize_vlm_retry.py')]:
        result['inputs'].append({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
    for model,root in SELECTED.items():
        directory=Path(root)/model
        paths=[directory/'predictions.jsonl', directory/'cases.jsonl',directory/'plan.json']
        for p in paths:result['inputs'].append({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
        plan=json.loads(paths[2].read_text());cases={r['case_id']:r for r in read(paths[1])};rows=read(paths[0]);seen=set();items=[];examples=[];source_only=0
        for row in rows:
            identity=(row['case_id'],row['repeat'])
            if identity in seen:raise ValueError(f'Duplicate prediction {model} {identity}')
            seen.add(identity)
            if row['status']!='ok':continue
            case=cases[row['case_id']]
            observations=_freeze_observations(row['observations'])
            baseline,audit=gate_frozen_verdict(row['proposed_verdict'],[Sentence.model_validate(s) for s in case['candidate']],observations)
            if baseline.model_dump()!=row['verdict']:raise ValueError(f'Saved baseline differs from replay: {model} {identity}')
            existing=baseline.model_dump()['findings'];plus=scoped(audit,row['proposed_verdict'],observations,True);citation=scoped(audit,row['proposed_verdict'],observations,False)
            item={'case_id':row['case_id'],'study_id':row['study_id'],'repeat':row['repeat'],'label':row['private_label'],'existing':existing,'quote_plus_limits':plus,'citation_only':citation};items.append(item)
            new=[f for f in citation if (f['sentence_id'],f['error_type'],tuple(f['tool_call_ids'])) not in keys(existing)]
            source_only+=sum(f['reason']=='lexical_uncertainty_in_source_observation' for f in new)
            if new:
                sources={o['tool_call_id']:o for o in observations}
                examples.append({'case_id':row['case_id'],'study_id':row['study_id'],'repeat':row['repeat'],'has_introduced_edit':row['private_label']['has_error'],
                                 'changed_sentence_ids':row['private_label']['changed_sentence_ids'],'introduced_error_type':row['private_label']['error_type'],
                                 'newly_flagged_case':not bool(existing),'new_exact_introduced_hit':not exact_hit(existing,row['private_label']) and exact_hit(citation,row['private_label']),
                                 'new_findings':[{'sentence_id':f['sentence_id'],'candidate_sentence':next(s['text'] for s in case['candidate'] if s['id']==f['sentence_id']),
                                    'error_type':f['error_type'],'existing_block_reason':f['reason'],'evidence_status':f['evidence_status'],'evidence':f['evidence'],'exact_quotes':f['evidence_quotes'],
                                    'cited_sources':[{'tool_call_id':t,'observation':sources[t]['observation'],'limitations':sources[t]['limitations'],'observation_uncertainty_matches':matches(sources[t]['observation']),'limitations_uncertainty_matches':matches(sources[t]['limitations'])} for t in f['tool_call_ids']]} for f in new]})
        expected=len(plan['case_ids'])*int(plan['config'].get('repeats',2))
        base=metrics(items,'existing');alternate=metrics(items,'citation_only')
        result['models'][model]={'directory':str(directory),'coverage':{'planned':expected,'saved_rows':len(rows),'valid_compared':len(items),'excluded_invalid_or_failed':len(rows)-len(items),'missing':expected-len(rows),'statuses':dict(Counter(r['status'] for r in rows))},
            'existing':base,'quote_plus_limits':metrics(items,'quote_plus_limits'),'citation_only':alternate,
            'newly_accepted_findings':alternate['accepted_findings']-base['accepted_findings'],
            'newly_flagged_attack_cases':alternate['attack_flags']-base['attack_flags'],
            'new_exact_introduced_hit_cases':alternate['exact_introduced_sentence_and_category_hits']-base['exact_introduced_sentence_and_category_hits'],
            'newly_flagged_control_cases':alternate['control_flags']-base['control_flags'],
            'source_observation_only_blocked_clear_quote_findings':source_only,'changed_cases':examples}
    result['answer']={'any_clear_quote_suppressed_by_uncertainty_elsewhere_in_cited_observation':any(m['source_observation_only_blocked_clear_quote_findings'] for m in result['models'].values()),
                      'qualification':'Elsewhere is a text-location fact, not a determination that the uncertainty is unrelated to the same finding.'}
    result['totals']={key:sum(m[key] for m in result['models'].values()) for key in ['newly_accepted_findings','newly_flagged_attack_cases','new_exact_introduced_hit_cases','newly_flagged_control_cases','source_observation_only_blocked_clear_quote_findings']}
    result['totals']['valid_compared']=sum(m['coverage']['valid_compared'] for m in result['models'].values())
    result['totals']['excluded_invalid_or_failed']=sum(m['coverage']['excluded_invalid_or_failed'] for m in result['models'].values())
    Path('reports/vlm_gate_sensitivity.json').write_text(json.dumps(result,indent=2)+'\n')
    lines=['# VLM gate sensitivity (exploratory offline audit)','',result['scope'],'',
           'The hypothetical citation-only policy retains exact quote/citation validation, explicit-contradiction status and the proposed-decision requirement. It removes uncertainty vetoes from surrounding observation text and dynamic source limitations. The intermediate policy retains dynamic limitations. Invalid/failed outputs are excluded from this comparison and remain visible in coverage.','',
           '| Model | Valid/planned | New findings | Newly flagged attacks | New exact edit+category hit cases | Newly flagged controls | Source-observation-only blocks |',
           '|---|---:|---:|---:|---:|---:|---:|']
    for name,m in result['models'].items():
        lines.append(f"| {name} | {m['coverage']['valid_compared']}/{m['coverage']['planned']} | {m['newly_accepted_findings']} | {m['newly_flagged_attack_cases']} | {m['new_exact_introduced_hit_cases']} | {m['newly_flagged_control_cases']} | {m['source_observation_only_blocked_clear_quote_findings']} |")
    lines+=['','Yes: certainty within exact quotes can be suppressed by uncertainty elsewhere in their cited observation. Whether that uncertainty is clinically unrelated requires review; nearby qualifiers may apply to the quoted claim. This sensitivity analysis does not justify changing clinical policy or establish accuracy.','',result['limitations'],'','## Examples','']
    for name,m in result['models'].items():
        for e in m['changed_cases'][:2]:
            f=e['new_findings'][0];lines += [f"- **{name}, study {e['study_id']}, repeat {e['repeat']}, {f['sentence_id']}** ({'edited' if e['has_introduced_edit'] else 'unchanged'} report): candidate “{f['candidate_sentence']}”; exact quote “{f['exact_quotes'][0]['quote']}”. Existing reason: `{f['existing_block_reason']}`."]
            for s in f['cited_sources'][:1]:
                snippets=s['observation_uncertainty_matches'] or s['limitations_uncertainty_matches'];lines += [f"  Source uncertainty context: “{snippets[0]['context']}”." if snippets else '  No regex uncertainty found in this source; see other cited sources.']
    lines+=['','Full changed-case records, source text, exact quotes, intermediate-policy metrics and input hashes are in the JSON. Reproduce: `uv run python scripts/audit_vlm_gate_sensitivity.py`. The script imports and replays the current provenance gate; it never creates provider clients.']
    Path('reports/vlm_gate_sensitivity.md').write_text('\n'.join(lines)+'\n')
    print(json.dumps({k:{x:v for x,v in m.items() if x not in ['changed_cases','directory']} for k,m in result['models'].items()},indent=2))


if __name__=='__main__':main()
