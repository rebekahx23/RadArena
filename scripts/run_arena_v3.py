#!/usr/bin/env python3
"""Arena v3 co-evolution loop + league (T4). docs/final/ARENA_V3_SPEC.md.

  # offline dry run with the synthetic mock world (no model calls, $0)
  uv run python scripts/run_arena_v3.py --dry-run --out runs/arena-v3/dry

  # real run: components bound in configs/arena_v3.json (components.kind = "real"); resumable
  caffeinate -i uv run --with modal==1.7.0 python scripts/run_arena_v3.py --out runs/arena-v3 --rounds 3

  # recompute league tables from saved scores (no model calls)
  uv run python scripts/run_arena_v3.py --out runs/arena-v3 --league-only

The run directory holds state.json (resume), ledger.jsonl (per-stage audited spend), failures.jsonl
(Red's successful attacks + control false alarms) and league/ (scores, checkpoints, archives,
league_r*.json).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from radarena.arena_v3 import loop as LP  # noqa: E402


def forbidden_ids(cfg):
    if cfg.get('components', {}).get('kind') == 'mock':
        return set()
    from radarena.arena_v3 import splits
    return splits.forbidden_ids(splits.load_splits(ROOT / cfg.get('splits', 'configs/arena_v3_splits.json')))


def _f(x, nd=3):
    return '-' if x is None else (f'{x:.{nd}f}' if isinstance(x, float) else str(x))


def _ci(c, nd=3):
    return '' if not c else f' [{_f(c[0], nd)}, {_f(c[1], nd)}]'


def _block_md(d_, tag):
    L = []
    L.append(f'### {tag}Blue on dev_frozen (fixed stick; 95% study-bootstrap CI)\n')
    L.append('Headline Blue metrics: AUC on the text-balanced subset and the decoy gap (true minus decoy margin); '
             'full-subset AUC is shown for reference only (the templated pool is largely solvable from text).\n')
    L.append('| Blue | n | AUC text-balanced (n) | decoy gap | AUC all | accuracy | mean margin (true) | blank gap |')
    L.append('|---|---:|---:|---:|---:|---:|---:|---:|')
    for b, d in d_['blue_dev_frozen'].items():
        ci = d.get('ci', {})
        tb = d.get('text_balanced') or {}
        L.append(f"| {b} | {d['n_items'].get('true', 0)} | "
                 f"{_f(tb.get('auc'))}{_ci((tb.get('ci') or {}).get('auc'))} ({(tb.get('n_items') or {}).get('true', 0)}) | "
                 f"{_f(d.get('decoy_gap'))}{_ci(ci.get('decoy_gap'))} | {_f(d.get('auc'))}{_ci(ci.get('auc'))} | "
                 f"{_f(d.get('accuracy'))}{_ci(ci.get('accuracy'))} | {_f(d.get('mean_margin_true'))} | "
                 f"{_f(d.get('blank_gap'))} |")
    L.append(f'\n### {tag}Red archives against frozen Blue c0\n')
    L.append('| Red | round | searched against | admitted | mean margin | min margin | evasion rate | cells | template entropy |')
    L.append('|---|---:|---|---:|---:|---:|---:|---:|---:|')
    for r, d in d_['red_vs_c0'].items():
        L.append(f"| {r} | {d.get('round')} | {d.get('searched_against')} | {d['n_admitted']} | "
                 f"{_f(d.get('mean_margin'))}{_ci(d.get('mean_margin_ci'))} | {_f(d.get('min_margin'))} | "
                 f"{_f(d.get('evasion_rate'))} | {d['cells']} | {_f(d.get('template_entropy'))} |")
    t = d_['league']
    if not t.get('empty'):
        L.append(f'\n### {tag}Payoff matrix: mean margin of Blue (row) on Red (column) admitted items [95% CI]; accuracy\n')
        L.append('| Blue \\ Red | ' + ' | '.join(t['red_ids']) + ' |')
        L.append('|---|' + '---:|' * len(t['red_ids']))
        for i, b in enumerate(t['blue_ids']):
            cells = []
            for j in range(len(t['red_ids'])):
                ci = (t.get('payoff_margin_ci') or [[None] * len(t['red_ids'])] * len(t['blue_ids']))[i][j]
                cells.append(f"{_f(t['payoff_margin'][i][j])}{_ci(ci)}; acc {_f(t['accuracy'][i][j], 2)}")
            L.append(f'| {b} | ' + ' | '.join(cells) + ' |')
        n = t.get('nash')
        if n:
            L.append(f"\n### {tag}Nash averaging (max-entropy Nash; value {_f(n['value'])}; degenerate: "
                     f"{n['degenerate']} {n['degenerate_reasons']}; bootstrap replicates used {t.get('boot_nash_used')})\n")
            L.append('| player | Nash mass | rating [95% CI] | P(top) | plain mean |')
            L.append('|---|---:|---:|---:|---:|')
            for b, v in n['blue'].items():
                L.append(f"| Blue {b} | {_f(v['nash_mass'])} | {_f(v['rating'])}{_ci(v.get('rating_ci'))} | "
                         f"{_f(v.get('p_top'), 2)} | {_f(n['row_mean_blue'][b])} |")
            for r, v in n['red'].items():
                L.append(f"| Red {r} | {_f(v['nash_mass'])} | {_f(v['rating'])}{_ci(v.get('rating_ci'))} | "
                         f"{_f(v.get('p_top'), 2)} | {_f(n['col_mean_red'][r])} |")
    return L


def report_markdown(out):
    """Markdown tables from league_latest.json, ledger.jsonl and failures.jsonl (no model calls)."""
    out = Path(out)
    lg = json.loads((out / 'league' / 'league_latest.json').read_text())
    st = json.loads((out / 'state.json').read_text())
    ledger = [json.loads(x) for x in (out / 'ledger.jsonl').read_text().splitlines() if x.strip()] \
        if (out / 'ledger.jsonl').exists() else []
    fails = [json.loads(x) for x in (out / 'failures.jsonl').read_text().splitlines() if x.strip()] \
        if (out / 'failures.jsonl').exists() else []
    L = []
    L.append(f"Run `{out}`: rounds completed {st.get('rounds_completed')}, complete {st.get('complete')}, "
             f"stop reason {st.get('stop_reason')}, spend ${st.get('spent_usd', 0):.4f}.\n")
    vc = lg.get('visibility_counts', {})
    L.append('Visibility (spec "Visibility"): headline tables use items whose admission-independent reading is '
             'visible and that the reader did not flag as label-noise suspects; faint, unknown and label-noise-suspect '
             'items are secondary tables. Item counts: ' + ', '.join(f"{k}: dev {v['dev_items']}, red {v['red_items']}"
                                                          for k, v in vc.items()) + '.\n')
    allb = (lg.get('by_visibility') or {}).get('all') or {}
    L.append('### Blue headline: text-balanced AUC and decoy gap on dev_frozen [95% study-bootstrap CI]\n')
    L.append('| Blue | AUC text-balanced, all items (n) | AUC text-balanced, visible (n) | decoy gap, visible | decoy gap, all |')
    L.append('|---|---:|---:|---:|---:|')
    for b, d in lg['blue_dev_frozen'].items():
        a = (allb.get('blue_dev_frozen') or {}).get(b, {})
        ta, tv = a.get('text_balanced') or {}, d.get('text_balanced') or {}
        L.append(f"| {b} | {_f(ta.get('auc'))}{_ci((ta.get('ci') or {}).get('auc'))} ({(ta.get('n_items') or {}).get('true', 0)}) | "
                 f"{_f(tv.get('auc'))}{_ci((tv.get('ci') or {}).get('auc'))} ({(tv.get('n_items') or {}).get('true', 0)}) | "
                 f"{_f(d.get('decoy_gap'))}{_ci((d.get('ci') or {}).get('decoy_gap'))} | "
                 f"{_f(a.get('decoy_gap'))}{_ci((a.get('ci') or {}).get('decoy_gap'))} |")
    L.append('')
    if lg.get('margin_units'):
        L.append(f"Margins (payoff, decoy gap, Red margins) are in {lg['margin_units']} units; scales: "
                 + ', '.join(f'{b} {v:.3g}' for b, v in (lg.get('margin_scale') or {}).items()) + '.\n')
    L += _block_md(lg, 'Visible items (headline). ')
    for name in ('faint', 'unknown', 'label_noise_suspect'):
        blk = (lg.get('by_visibility') or {}).get(name)
        if blk:
            L.append('')
            L += _block_md(blk, f"{name.replace('_', '-').capitalize()} items (secondary). ")
    L.append('\n### Spend by stage (audited ledger)\n')
    by = {}
    for e in ledger:
        by[(e['round'], e['stage'])] = by.get((e['round'], e['stage']), 0.0) + e['cost_usd']
    L.append('| round | stage | USD |')
    L.append('|---:|---|---:|')
    for (r, s_), v in sorted(by.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        L.append(f'| {r} | {s_} | {v:.4f} |')
    ev = [f for f in fails if f['kind'] == 'evasion']
    L.append(f"\n### Failure cases (failures.jsonl)\n\n{len(ev)} evasions, "
             f"{sum(f['kind'] == 'control_false_alarm' for f in fails)} control false alarms, "
             f"{sum(f.get('later_caught_round') is not None for f in ev)} evasions caught by a later Blue, "
             f"{sum(bool(f.get('label_noise_suspect')) for f in ev)} flagged label-noise suspects.")
    L.append('\n| stratum | evasions | later caught | label-noise suspects | control false alarms |')
    L.append('|---|---:|---:|---:|---:|')
    for v in ('visible', 'faint', 'unknown', 'label_noise_suspect'):
        evv = [f for f in ev if f.get('stratum', f.get('visibility', 'unknown')) == v]
        L.append(f"| {v} | {len(evv)} | {sum(f.get('later_caught_round') is not None for f in evv)} | "
                 f"{sum(bool(f.get('label_noise_suspect')) for f in evv)} | "
                 f"{sum(f['kind'] == 'control_false_alarm' and f.get('stratum', f.get('visibility', 'unknown')) == v for f in fails)} |")
    return '\n'.join(L) + '\n'


def export_evidence(out):
    """Run-hygiene evidence (docs/final/RUN_HYGIENE.md): one compact predictions file per arm (Blue checkpoint)
    and summary.json with the headline numbers the report quotes. No images, no raw logprobs."""
    out = Path(out)
    lg = json.loads((out / 'league' / 'league_latest.json').read_text())
    st = json.loads((out / 'state.json').read_text())
    sys.path.insert(0, str(ROOT / 'src'))
    from radarena.arena_v3 import league as L
    items = {}
    for p in [out / 'league' / 'pools' / 'dev_frozen.jsonl'] + sorted((out / 'league' / 'red').glob('*.json')):
        if p.suffix == '.jsonl':
            for x in p.read_text().splitlines():
                if x.strip():
                    it = json.loads(x)
                    items[it['item_id']] = (it, 'dev_frozen')
        else:
            a = json.loads(p.read_text())
            for it in a['items']:
                items.setdefault(it['item_id'], (it, a['red_id']))
    rows = {}
    for x in (out / 'league' / 'scores.jsonl').read_text().splitlines():
        if not x.strip():
            continue
        r = json.loads(x)
        if r['item_id'] not in items:
            continue
        it, src = items[r['item_id']]
        rows.setdefault(r['blue_ckpt'], {})[(r['item_id'], r['image_mode'])] = {
            'item_id': r['item_id'], 'source': src, 'condition': r['image_mode'], 'margin': round(r['margin'], 5),
            'correct': bool(r['margin'] > 0) if r['image_mode'] == 'true' else None,
            'family': it.get('family'), 'stratum': L.stratum(it), 'text_balanced': L.text_balanced(it)}
    pdir = out / 'predictions'
    pdir.mkdir(exist_ok=True)
    for b, d in rows.items():
        (pdir / f'{b}.jsonl').write_text(''.join(json.dumps(v, sort_keys=True) + '\n' for v in d.values()))
    allb = (lg.get('by_visibility') or {}).get('all') or {}
    t = lg['league']
    summary = {
        'run': st.get('run'), 'rounds_completed': st.get('rounds_completed'), 'complete': st.get('complete'),
        'spent_usd': st.get('spent_usd'), 'margin_units': lg.get('margin_units'), 'margin_scale': lg.get('margin_scale'),
        'visibility_counts': lg.get('visibility_counts'),
        'blue_headline': {b: {
            'auc_text_balanced_all': ((allb.get('blue_dev_frozen') or {}).get(b, {}).get('text_balanced') or {}).get('auc'),
            'auc_text_balanced_all_ci': (((allb.get('blue_dev_frozen') or {}).get(b, {}).get('text_balanced') or {}).get('ci') or {}).get('auc'),
            'n_text_balanced_all': (((allb.get('blue_dev_frozen') or {}).get(b, {}).get('text_balanced') or {}).get('n_items') or {}).get('true'),
            'decoy_gap_visible': d.get('decoy_gap'), 'decoy_gap_visible_ci': (d.get('ci') or {}).get('decoy_gap'),
            'auc_visible': d.get('auc'), 'accuracy_visible': d.get('accuracy'), 'n_visible': (d.get('n_items') or {}).get('true'),
            'auc_all': (allb.get('blue_dev_frozen') or {}).get(b, {}).get('auc')}
            for b, d in lg['blue_dev_frozen'].items()},
        'red_vs_c0_visible': {r: {k: v.get(k) for k in ('n_admitted', 'mean_margin', 'mean_margin_ci', 'min_margin',
                                                         'evasion_rate', 'cells', 'template_entropy')}
                              for r, v in lg['red_vs_c0'].items()},
        'red_vs_c0_all': {r: {k: v.get(k) for k in ('n_admitted', 'mean_margin', 'mean_margin_ci', 'min_margin',
                                                     'evasion_rate', 'cells', 'stratum_counts')}
                          for r, v in (allb.get('red_vs_c0') or {}).items()},
        'payoff_visible': {'blue_ids': t.get('blue_ids'), 'red_ids': t.get('red_ids'),
                           'margin': t.get('payoff_margin'), 'accuracy': t.get('accuracy'), 'n_items': t.get('n_items')},
        'nash_visible': ({'value': t['nash']['value'], 'degenerate': t['nash']['degenerate'],
                          'degenerate_reasons': t['nash']['degenerate_reasons'],
                          'blue': {b: {k: v.get(k) for k in ('nash_mass', 'rating', 'rating_ci', 'p_top')}
                                   for b, v in t['nash']['blue'].items()},
                          'red': {r: {k: v.get(k) for k in ('nash_mass', 'rating', 'rating_ci', 'p_top')}
                                  for r, v in t['nash']['red'].items()}} if t.get('nash') else None),
    }
    (out / 'summary.json').write_text(json.dumps(summary, indent=1, sort_keys=True) + '\n')
    return summary


def main(argv=None):
    import faulthandler
    import signal
    faulthandler.register(signal.SIGUSR1, all_threads=True)  # `kill -USR1 <pid>` dumps stacks to stderr
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--config', default=str(ROOT / 'configs/arena_v3.json'))
    ap.add_argument('--out', default=None)
    ap.add_argument('--rounds', type=int, default=None)
    ap.add_argument('--cap', type=float, default=None, help='override cap_usd (never above the config cap)')
    ap.add_argument('--dry-run', action='store_true', help='use mock components; no model calls')
    ap.add_argument('--league-only', action='store_true', help='recompute league from saved scores')
    ap.add_argument('--no-session', action='store_true', help='do not open a warm scorer session (cache-only stages)')
    ap.add_argument('--evidence', action='store_true', help='write predictions/<arm>.jsonl and summary.json')
    ap.add_argument('--report-md', default=None, help='write markdown tables for this run to the given path')
    a = ap.parse_args(argv)
    cfg = json.loads(Path(a.config).read_text())
    if a.dry_run:
        cfg = dict(cfg, components=dict(cfg.get('components', {}), kind='mock'),
                   run_name=cfg.get('run_name', 'arena-v3') + '-dry')
    if a.no_session:
        cfg['components'] = dict(cfg['components'], functions=dict(cfg['components'].get('functions', {}),
                                                                   round_session=None))
    if a.cap is not None:
        cfg['cap_usd'] = min(float(a.cap), float(cfg.get('cap_usd', a.cap)))
    out = Path(a.out or cfg.get('out', 'runs/arena-v3'))
    if not out.is_absolute():
        out = ROOT / out
    if a.league_only:
        loop = LP.ArenaLoop(cfg, out, components=object())
        r = loop.state.get('rounds_completed', 0)
        dev = loop._pool('dev_frozen')
        s = LP.write_league(loop.league_dir, loop.blues(), loop.reds(), dev, loop._scores, r,
                            n_boot=int(cfg.get('n_boot', 500)), seed=int(cfg.get('seed', 0)),
                            spent=loop.state.get('spent_usd'),
                            standardize=bool(cfg.get('standardize_margins', True)))
        print(json.dumps({'round': r, 'blue_ids': s['blue_ids'], 'red_ids': s['red_ids']}))
        if not a.report_md:
            return 0
    if a.evidence:
        export_evidence(out)
        if not a.report_md:
            return 0
    if a.report_md:
        Path(a.report_md).write_text(report_markdown(out))
        return 0
    out.mkdir(parents=True, exist_ok=True)
    (out / 'config_used.json').write_text(json.dumps(cfg, indent=1, sort_keys=True) + '\n')
    loop = LP.ArenaLoop(cfg, out, forbidden_study_ids=forbidden_ids(cfg))
    st = loop.run(a.rounds)
    print(json.dumps({k: st.get(k) for k in ('run', 'complete', 'rounds_completed', 'spent_usd', 'stop_reason')}))
    return 0 if st.get('complete') else 2


if __name__ == '__main__':
    raise SystemExit(main())
