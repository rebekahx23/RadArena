"""Summarise R5 co-evolution run dirs into reports/r5_coevolution.{md,json}.

Reads only saved files (episodes, block_stats_r5, gym, regression, archive, audit budgets). No calls.
  uv run --frozen python scripts/report_r5.py --runs runs/r5-coevolution-2026-12-06/arena_only ... \
      --smoke runs/r5-coevolution-2026-12-06/smoke2/arena_gym ... --out reports/r5_coevolution
"""
import argparse
import glob
import json
import re
from collections import Counter, defaultdict
from pathlib import Path


def budgets(run):
    by = Counter()
    for p in glob.glob(f'{run}/audit/*/*/budget.json'):
        st = p.split('/')[-2]
        k = re.sub(r'^b\d+-e\d+-\d+-', '', st)
        k = re.sub(r'^(regress|gym-b\d+|update-b\d+)-?.*', lambda m: m.group(1).split('-b')[0] if m.group(1) != 'regress' else 'regress', k)
        k = 'p4' if k.startswith('p4-') else k
        by[k] += json.loads(Path(p).read_text())['accounted_cost_usd']
    return dict(by)


def chain(run):
    """A run dir plus any resume dirs that name it (run-resume-01, ...)."""
    run = Path(run)
    dirs = [run] + sorted(run.parent.glob(run.name + '-resume-*'))
    return [d for d in dirs if d.exists()]


def episodes(dirs):
    rows = {}
    for d in dirs:
        for p in sorted(d.glob('episodes/*/*.json')):
            r = json.loads(p.read_text())
            rows[(r['lineage'], r['episode_id'])] = r
    return list(rows.values())


def funnel(rows):
    keys = ('red_ok', 'consistent', 'text_hard', 'decoy_found', 'contrastive_true_pass', 'admitted', 'blue_assessed',
            'edited_hit', 'reason_correct', 'evaded', 'false_alarm')
    c = Counter()
    for r in rows:
        v = r.get('red_v2') or {}
        c['attempted'] += 1
        for k in keys:
            c[k] += bool(v.get(k))
    c['controls_valid'] = sum(bool((r.get('red_v2') or {}).get('control_valid')) for r in rows)
    reasons = Counter((r.get('red_v2') or {}).get('admission_reason') or ('text_detectable' if (r.get('red_v2') or {}).get('text_detectable') else None)
                      for r in rows if (r.get('red_v2') or {}).get('consistent') and not (r.get('red_v2') or {}).get('admitted'))
    return dict(c), dict(reasons)


def per_block(rows):
    out = []
    for b in sorted({r['block'] for r in rows}):
        rs = [r for r in rows if r['block'] == b]
        f, _ = funnel(rs)
        a = f.get('blue_assessed', 0)
        out.append({'block': b, 'episodes': len(rs), 'admitted': f.get('admitted', 0), 'blue_assessed': a,
                    'reason_correct': f.get('reason_correct', 0), 'edited_hit': f.get('edited_hit', 0),
                    'false_alarms': f.get('false_alarm', 0), 'controls_valid': f.get('controls_valid', 0),
                    'reason_correct_rate': round(f.get('reason_correct', 0) / a, 3) if a else None,
                    'edited_hit_rate': round(f.get('edited_hit', 0) / a, 3) if a else None,
                    'false_alarm_rate': round(f.get('false_alarm', 0) / f['controls_valid'], 3) if f.get('controls_valid') else None})
    return out


def summarize(dirs):
    rows = episodes(dirs)
    lineage = rows[0]['lineage'] if rows else None
    last = dirs[-1]
    f, reasons = funnel(rows)
    by_family = {fam: funnel([r for r in rows if r['target_family'] == fam])[0] for fam in sorted({r['target_family'] for r in rows})}
    forg = sorted(last.glob('regression/*/forgetting-c*.json'), key=lambda p: int(p.stem.split('-c')[1]))
    forgetting = json.loads(forg[-1].read_text()) if forg else None
    gym = [json.loads(p.read_text())['stats'] for p in sorted(last.glob('gym/*/block-*.json'), key=lambda p: int(p.stem.split('-')[1]))]
    arch = sorted(last.glob('archive/*/block-*.json'), key=lambda p: int(p.stem.split('-')[1]))
    archive = json.loads(arch[-1].read_text()) if arch else None
    summ = [json.loads(p.read_text()) for d in dirs for p in [d / 'summary_r5.json'] if p.exists()]
    cost = sum(sum(budgets(d).values()) for d in dirs)
    by_stage = Counter()
    for d in dirs:
        by_stage.update(budgets(d))
    c_last = next((str(p) for d in reversed(dirs) for p in d.glob('checkpoints/*/r5_blue/c_last.json')), None)
    reasoning = Counter()
    for d in dirs:
        for p in glob.glob(f'{d}/audit/*/*/calls.jsonl'):
            for line in open(p):
                e = json.loads(line)
                if e['event'] == 'end':
                    reasoning[(e.get('reasoning') or {}).get('status')] += 1
    return {'lineage': lineage, 'dirs': [str(d) for d in dirs], 'episodes': len(rows), 'funnel': f,
            'rejection_reasons_after_consistency': reasons, 'funnel_by_family': by_family, 'blocks': per_block(rows),
            'gym': gym, 'forgetting': None if not forgetting else {
                'checkpoint': forgetting['checkpoint'], 'regression_size': forgetting['regression_size'],
                'per_checkpoint': forgetting['per_checkpoint'], 'matrix': forgetting['matrix'],
                'replay_cost_usd_cumulative': forgetting['replay_cost_usd_cumulative']},
            'archive_coverage': archive['coverage'] if archive else None,
            'archive_events': archive['events'] if archive else None,
            'cost_usd': round(cost, 4), 'cost_by_stage_usd': {k: round(v, 4) for k, v in by_stage.items()},
            'cost_per_episode_usd': round(cost / len(rows), 4) if rows else None,
            'complete': all(s.get('complete') for s in summ) if summ else False,
            'stop_reasons': [s.get('stop_reason') for s in summ if s.get('stop_reason')],
            'reasoning_status_counts': dict(reasoning), 'c_last': c_last}


def md(report):
    L = ['# R5 co-evolution results', '', f"Generated from saved run files by `scripts/report_r5.py`. Setup: "
         f"`configs/r5_coevolution.json`; setup, run history and caveats at the end of this report.", '']
    for name, group in (('Smoke', report.get('smoke') or []), ('Full run', report['lineages'])):
        if not group:
            continue
        L += [f'## {name}', '', '| lineage | episodes | consistent | text-hard | admitted | Blue assessed | reason-correct | '
              'edited-sentence hit | control false alarms | cost | $/episode |', '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
        for s in group:
            f = s['funnel']
            L.append(f"| {s['lineage']} | {s['episodes']} | {f.get('consistent', 0)} | {f.get('text_hard', 0)} | {f.get('admitted', 0)} | "
                     f"{f.get('blue_assessed', 0)} | {f.get('reason_correct', 0)} | {f.get('edited_hit', 0)} | "
                     f"{f.get('false_alarm', 0)}/{f.get('controls_valid', 0)} | ${s['cost_usd']:.2f} | ${s['cost_per_episode_usd'] or 0:.3f} |")
        L.append('')
        for s in group:
            L += [f"### {s['lineage']} ({', '.join(s['dirs'])})", '',
                  f"Complete: {s['complete']}. Stop reasons: {s['stop_reasons'] or 'none'}. c_last: `{s['c_last']}`.", '',
                  'Red funnel: ' + ', '.join(f'{k} {v}' for k, v in s['funnel'].items()), '',
                  'Rejections after the consistency lint: ' + (', '.join(f'{k} {v}' for k, v in s['rejection_reasons_after_consistency'].items()) or 'none'), '',
                  '| block | episodes | admitted | assessed | reason-correct | edited hit | false alarms |', '|---:|---:|---:|---:|---:|---:|---:|']
            for b in s['blocks']:
                L.append(f"| {b['block']} | {b['episodes']} | {b['admitted']} | {b['blue_assessed']} | {b['reason_correct']} "
                         f"({b['reason_correct_rate']}) | {b['edited_hit']} ({b['edited_hit_rate']}) | {b['false_alarms']}/{b['controls_valid']} |")
            L += ['', 'Per family (attempted / admitted / assessed / reason-correct / edited hit): ' +
                  '; '.join(f"{k} {v.get('attempted', 0)}/{v.get('admitted', 0)}/{v.get('blue_assessed', 0)}/{v.get('reason_correct', 0)}/{v.get('edited_hit', 0)}"
                            for k, v in s['funnel_by_family'].items()), '']
            if s['gym']:
                L.append('Gym sessions (items; solved first try / with feedback / unsolved; memory rules, exemplars): ' +
                         '; '.join(f"b{g['block']}: {g['items']}; {g['solved_first_try']}/{g['solved_with_feedback']}/{g['unsolved']}; "
                                   f"{g.get('memory_rules')}, {g.get('memory_exemplars')}" for g in s['gym']))
                L.append('')
            if s['forgetting']:
                L.append(f"Forgetting matrix (regression set {s['forgetting']['regression_size']}, caught = reason-correct; "
                         f"replay cost ${s['forgetting']['replay_cost_usd_cumulative']:.3f}):")
                L.append('')
                cks = [p['checkpoint'] for p in s['forgetting']['per_checkpoint']]
                L += ['| attack | ' + ' | '.join(cks) + ' |', '|---|' + '---|' * len(cks)]
                for rid, row in sorted(s['forgetting']['matrix'].items()):
                    L.append(f'| {rid} | ' + ' | '.join(row.get(c, '') for c in cks) + ' |')
                L += ['', 'Per checkpoint: ' + '; '.join(f"{p['checkpoint']} caught {p['caught']}/{p['n_valid']}, learned "
                                                       f"{len(p['learned'])}, forgotten {len(p['forgotten'])}, BWT {p['backward_transfer']}"
                                                       for p in s['forgetting']['per_checkpoint']), '']
            if s['archive_coverage']:
                a = s['archive_coverage']
                L += [f"Archive: {a['cells_attempted']} cells attempted, {a['cells_text_hard']} admitted, {a['cells_evaded']} evaded; "
                      f"families {a['families_with_text_hard']}; normalized entropy {a['diversity_normalized']}; retired {a['retired_cells']}.", '']
            L += ['Cost by stage: ' + ', '.join(f'{k} ${v:.3f}' for k, v in sorted(s['cost_by_stage_usd'].items())), '',
                  'Reasoning status of audited calls: ' + ', '.join(f'{k} {v}' for k, v in s['reasoning_status_counts'].items()), '']
    L += [f"Total accounted spend: ${report['total_cost_usd']:.2f} (full run ${report['full_cost_usd']:.2f}, smoke ${report['smoke_cost_usd']:.2f}).", '']
    return '\n'.join(L)


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('--runs', nargs='*', default=[])
    p.add_argument('--smoke', nargs='*', default=[])
    p.add_argument('--out', default='reports/r5_coevolution')
    p.add_argument('--notes', default=None, help='optional markdown file appended to the report')
    a = p.parse_args(argv)
    lin = [summarize(chain(r)) for r in a.runs]
    smoke = [summarize([Path(r)]) for r in a.smoke]
    report = {'lineages': lin, 'smoke': smoke, 'full_cost_usd': round(sum(s['cost_usd'] for s in lin), 4),
              'smoke_cost_usd': round(sum(s['cost_usd'] for s in smoke), 4)}
    report['total_cost_usd'] = round(report['full_cost_usd'] + report['smoke_cost_usd'], 4)
    Path(a.out + '.json').write_text(json.dumps(report, indent=1))
    text = md(report)
    if a.notes:
        text += '\n' + Path(a.notes).read_text()
    Path(a.out + '.md').write_text(text)
    print(a.out + '.md', report['total_cost_usd'])


if __name__ == '__main__':
    main()
