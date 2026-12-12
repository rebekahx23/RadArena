"""Blue gym harness: failure bank -> before eval -> gym session -> after eval (docs/final/BLUE_GYM.md).

Dry run (default) prints the plan and writes nothing. --fake runs the whole pipeline with a
deterministic offline Blue (no network). --execute makes paid calls through the audited
harness (scripts/eval_common.SegmentedAudit: one global cap, prompt-bounded reserves,
provider max_price filters, AuditedLM refuses calls outside the audit).

The config is default-off: pass --enable (or set "enabled": true) to run.
The 20 S5 test studies and the whole studies.jsonl test split are refused everywhere.

Example (smoke):
  uv run --frozen python scripts/run_blue_gym.py --config configs/blue_gym.json --enable \
      --output runs/_scratch/blue-gym-smoke-<ts> --execute --api-cap 1.0
"""
import argparse
import hashlib
import json
import sys
import uuid
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
sys.path.insert(0, str(ROOT / 'src'))

from radarena import blue_gym as G  # noqa: E402

SETS = ('fresh', 'regression', 'ordinary')


# ---------------------------------------------------------------- backends

class FakeBackend:
    """Offline Blue (radarena.blue_gym.fake_check / fake_reflection)."""
    calls = 0

    def check(self, case, memory, feedback, attempt):
        self.calls += 1
        return dict(G.fake_check(case, memory, feedback, attempt), exemplars_used=[])

    def reflect(self, memory, records, bounds):
        self.calls += 1
        return G.fake_reflection({'attempts': records, 'max_rules': bounds['max_rules_per_session'],
                                  'max_exemplars': bounds['max_exemplars_per_session']})


class GymBackend:
    """Direct-image Blue (Gemini 3 Flash by default) that sees this study's images plus
    retrieved exemplar images. Construct inside an active audit context."""

    def __init__(self, cfg, cache_dir):
        import dspy
        from eval_common import make_lm
        from radarena.clinical_context import Indications
        from radarena.knowledge import load_pack
        self.dspy, self.cfg = dspy, cfg
        self.blue_lm = make_lm(cfg['models']['blue'], cfg.get('max_tokens', 2048))
        self.updater_lm = make_lm(cfg['models']['updater'], cfg.get('max_tokens', 2048))
        self.indications = Indications(cfg['context']['indication_csv'])
        self.pack = load_pack(Path(cfg['context']['reference_pack']))
        self.renderer = G.resolve_renderer(cfg['exemplar_renderer'])
        self.cache = Path(cache_dir)
        self.cache.mkdir(parents=True, exist_ok=True)

    def image(self, path, expected=None):
        from PIL import Image
        data = Path(path).read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        if expected and digest != expected:
            raise ValueError(f'Image changed: {path}')
        side = self.cfg.get('image_max_side')
        if not side:
            return self.dspy.Image.from_path(str(path))
        target = self.cache / f'{digest[:20]}-{side}.jpg'
        if not target.exists():
            im = Image.open(path).convert('L')
            im.thumbnail((side, side))
            im.save(target, 'JPEG', quality=90)
        return self.dspy.Image.from_path(str(target))

    def signature(self, memory):
        if memory.get('instructions_override') and self.cfg.get('gepa', {}).get('apply_instructions'):
            return G.GymImageCheck.with_instructions(memory['instructions_override'])
        return G.GymImageCheck

    def inputs(self, case, memory, feedback):
        views = self.cfg.get('max_views', 2)
        k = self.cfg['memory_bounds'].get('exemplars_k', 2)
        ex = G.retrieve_exemplars(memory, case['candidate'], case['study_id'], k)
        rendered = self.renderer(ex)
        budget = 8 - min(views, len(case['image_paths']))      # MODEL_BOUNDS max_images for Gemini 3 Flash
        ex_paths = rendered['image_paths'][:max(0, budget)]
        return ex, dict(candidate=[G.Sentence.model_validate(s) for s in case['candidate']],
                        clinical_context=self.indications.get(case['study_id']) if self.cfg['context'].get('indication') else '',
                        images=[self.image(p, h) for p, h in list(zip(case['image_paths'], case['image_sha256']))[:views]],
                        reference_notes=self.pack.render('verifier'),
                        strategies=list(memory['rules']) + rendered['as_strategies'],
                        exemplars=rendered['exemplars'], exemplar_images=[self.image(p) for p in ex_paths],
                        practice_feedback=feedback or '')

    def check(self, case, memory, feedback, attempt):
        from dspy.utils.exceptions import AdapterParseError
        from radarena.agents import validate_verdict
        ex, kw = self.inputs(case, memory, feedback)
        p = self.dspy.Predict(self.signature(memory))
        p.set_lm(self.blue_lm)
        used = [e['exemplar_id'] for e in ex]
        try:
            with self.dspy.context(lm=self.blue_lm, adapter=self.dspy.JSONAdapter(), track_usage=True):
                r = p(**kw)
            v = r.verdict.model_dump() if hasattr(r.verdict, 'model_dump') else r.verdict
            verdict = validate_verdict(v, kw['candidate'], ['direct_image']).model_dump()
            return {'status': 'ok', 'verdict': verdict, 'exemplars_used': used}
        except (ValueError, AdapterParseError) as exc:
            return {'status': 'invalid_output', 'verdict': None, 'exemplars_used': used,
                    'exception_type': type(exc).__name__, 'exception_message': str(exc)[:1000]}

    def reflect(self, memory, records, bounds):
        def predict(signature, **kw):
            p = self.dspy.Predict(signature)
            p.set_lm(self.updater_lm)
            with self.dspy.context(lm=self.updater_lm, adapter=self.dspy.JSONAdapter(), track_usage=True):
                return p(**kw)
        return G.reflect_with(predict)(memory, records, bounds)


# ---------------------------------------------------------------- GEPA

def run_gepa(cfg, backend, bank, memory, audit):
    """Optional GEPA pass over the failure bank; returns a record (instructions or skip reason)."""
    gcfg = cfg.get('gepa') or {}
    if not gcfg.get('enabled'):
        return {'status': 'disabled'}
    ok, detail = G.gepa_status()
    if not ok:
        return {'status': 'skipped', 'reason': detail}
    if isinstance(backend, FakeBackend):
        return {'status': 'skipped', 'reason': 'fake backend (offline run)'}
    import dspy
    from radarena.tracing import audit_context

    class GymProgram(dspy.Module):
        def __init__(self):
            super().__init__()
            self.check = dspy.Predict(G.GymImageCheck)
            self.check.set_lm(backend.blue_lm)

        def forward(self, **kw):
            with audit_context(audit):    # worker threads do not inherit the audit contextvar
                with dspy.context(adapter=dspy.JSONAdapter()):
                    return self.check(**kw)

    def example(item):
        _, kw = backend.inputs(item, memory, '')
        return dspy.Example(case=item, **kw).with_inputs(*kw.keys())
    data = [example(i) for i in bank]
    student = GymProgram()
    before = student.check.signature.instructions
    if audit is not None:
        audit.set_context(role='gym:gepa')
    try:
        with audit_context(audit):
            optimizer = dspy.GEPA(metric=G.gepa_metric, max_metric_calls=int(gcfg.get('max_metric_calls', 30)),
                                  reflection_lm=backend.updater_lm, num_threads=1, track_stats=False,
                                  reflection_minibatch_size=int(gcfg.get('minibatch', 3)), seed=int(G.sha(cfg['seed'])[:8], 16))
            best = optimizer.compile(student, trainset=data, valset=data)
    except Exception as exc:
        return {'status': 'failed', 'reason': f'{type(exc).__name__}: {str(exc)[:500]}', 'detail': detail}
    after = best.check.signature.instructions
    return {'status': 'ok', 'detail': detail, 'instructions_before': before, 'instructions': after,
            'changed': after != before, 'max_metric_calls': gcfg.get('max_metric_calls', 30)}


# ---------------------------------------------------------------- run

def validate_config(cfg):
    if cfg.get('step') != 'blue_gym':
        raise ValueError('Not a blue_gym config')
    if cfg['exemplar_renderer'] not in G.EXEMPLAR_RENDERERS and ':' not in cfg['exemplar_renderer']:
        raise ValueError('Unknown exemplar_renderer')
    if not 0 < cfg['api_cap_usd'] <= 1.5:
        raise ValueError('api_cap_usd must be in (0, 1.5] for this harness')
    if cfg['session']['hint_level'] not in ('outcome', 'full'):
        raise ValueError('hint_level must be outcome or full')


def build_plan(cfg):
    """Everything that can be fixed before any model call (probe cases, regression, ordinary)."""
    forbidden = G.forbidden_study_ids()
    bank_rows = [json.loads(x) for x in Path(G.TEST_BANK).read_text().splitlines() if x.strip()]
    bank_studies = {str(r['study_id']) for r in bank_rows}
    reg_rows = []
    for src in cfg['regression']['sources']:
        if src['kind'] == 'file' and Path(src['path']).exists():
            reg_rows += [json.loads(x) for x in Path(src['path']).read_text().splitlines() if x.strip()]
        elif src['kind'] == 'red_v2_runs':
            reg_rows += G.regression_rows_from_red_v2([Path(p) for p in src['runs'] if Path(p).exists()], src.get('lineages'))
        elif src['kind'] == 'lineage_runs':
            reg_rows += G.regression_rows_from_lineages([Path(p) for p in src['runs'] if Path(p).exists()], src.get('lineages'))
    regression = G.regression_cases(reg_rows, forbidden=forbidden)
    # Red v2 rows first (the real regression suite), then the S3 stand-in, each sha-ordered.
    seen, uniq = set(), []
    for c in sorted(regression, key=lambda c: ('cell' not in c, G.sha([cfg['seed'], c['case_id']]))):
        key = (c['study_id'], G.sha(c['candidate']))
        if key not in seen:
            seen.add(key)
            uniq.append(c)
    regression = uniq[:cfg['regression']['max_cases']]
    exclude = bank_studies | {c['study_id'] for c in regression}
    pool = G.load_pool(forbidden=forbidden, exclude=exclude, splits=tuple(cfg['pool']['splits']),
                       max_images=cfg.get('max_views', 2))
    probe = G.probe_cases(pool, cfg['probe']['n_attacks'], cfg['probe']['n_controls'], seed=f"{cfg['seed']}-probe")
    ordinary = G.ordinary_cases(n_attacks=cfg['ordinary']['n_attacks'], n_controls=cfg['ordinary']['n_controls'],
                                seed=f"{cfg['seed']}-ordinary")
    for rows in (probe, regression, ordinary):
        G.assert_non_test(rows, forbidden)
    return {'forbidden_count': len(forbidden), 'pool_size': len(pool), 'probe': probe, 'regression': regression,
            'ordinary': ordinary, 'pool_ids': [s.study_id for s in pool]}, pool, forbidden


def estimate(cfg, plan):
    n_bank = cfg['bank']['max_items']
    per = cfg.get('cost_estimate_per_call_usd', 0.004)
    calls = (len(plan['probe']) + 2 * (n_bank + len(plan['regression']) + len(plan['ordinary']))
             + n_bank * cfg['session']['attempts_per_item'] + 1)
    return {'calls_upper_bound': calls, 'estimated_cost_usd': round(calls * per, 3),
            'gepa_extra_calls': cfg['gepa'].get('max_metric_calls', 0) if cfg['gepa'].get('enabled') else 0}


class Runner:
    def __init__(self, cfg, out, backend, trace=None, audit=None):
        self.cfg, self.out, self.backend, self.trace, self.audit = cfg, Path(out), backend, trace, audit

    def log(self, name, row):
        append_row(self.out / name, row)

    def check(self, case, memory, feedback='', attempt=0, role='blue'):
        if self.audit is not None:
            self.audit.set_context(role=role, case_id=case['case_id'], study_id=case['study_id'], attempt=attempt)
        if self.trace is None:
            return self.backend.check(case, memory, feedback, attempt)
        result, _ = self.trace.call(role, {'case_id': case['case_id'], 'attempt': attempt},
                                    {'candidate': G.sha(case['candidate']), 'memory': memory['memory_sha256'],
                                     'feedback': G.sha(feedback)},
                                    lambda: self.backend.check(case, memory, feedback, attempt))
        return result

    def evaluate(self, name, cases, memory, phase):
        rows = []
        for case in cases:
            r = self.check(case, memory, role=f'eval:{name}:{phase}')
            mode = G.classify(case['label'], r.get('verdict'), r.get('status', 'ok'))
            row = {'set': name, 'phase': phase, 'case_id': case['case_id'], 'study_id': case['study_id'],
                   'has_error': case['label']['has_error'], 'family': case['label']['family'],
                   'target_failure_type': case.get('target_failure_type'), 'match': case.get('match'),
                   'mode': mode, 'status': r.get('status'), 'verdict': r.get('verdict'),
                   'exemplars_used': r.get('exemplars_used', []), 'memory_sha256': memory['memory_sha256']}
            self.log('predictions.jsonl', row)
            rows.append(row)
        return rows

    def reflect(self, memory, records, bounds):
        if self.audit is not None:
            self.audit.set_context(role='gym:reflect')
        return self.backend.reflect(memory, records, bounds)


def append_row(path, row):
    from radarena.tracing import safe_value
    with Path(path).open('a') as f:
        f.write(json.dumps(safe_value(row), ensure_ascii=False) + '\n')


def write_json(path, value):
    path = Path(path)
    if path.exists():
        raise FileExistsError(f'Refusing to overwrite {path}')
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')


def run(cfg, out, backend, *, trace=None, audit=None, start_memory=None, bank_from=None):
    out = Path(out)
    runner = Runner(cfg, out, backend, trace, audit)
    plan, pool, forbidden = build_plan(cfg)
    m0 = G.load_memory(start_memory) if start_memory else G.empty_memory()
    (out / 'memory').mkdir(parents=True, exist_ok=True)
    (out / 'gym').mkdir(exist_ok=True)
    write_json(out / 'memory' / 'm0.json', m0)
    # 1. failure bank
    if bank_from:
        bank = [json.loads(x) for x in (Path(bank_from) / 'failure_bank.jsonl').read_text().splitlines() if x.strip()]
        probe_rows = []
    else:
        probe_rows = runner.evaluate('probe', plan['probe'], m0, 'before')
        outcomes = [(c, r['verdict'], r['mode'], {'kind': 'probe', 'run': str(out), 'memory_sha256': m0['memory_sha256']})
                    for c, r in zip(plan['probe'], probe_rows)]
        for src in cfg['bank'].get('extra_sources', []):
            if src['kind'] == 'lineage_runs':
                for p in src['runs']:
                    if Path(p).exists():
                        outcomes += G.lineage_outcomes(p, src.get('lineages'))
        bank = G.build_failure_bank(outcomes, forbidden=forbidden, max_items=cfg['bank']['max_items'],
                                    seed=f"{cfg['seed']}-bank")
    G.assert_non_test(bank, forbidden)
    (out / 'failure_bank.jsonl').write_text(''.join(json.dumps(i, ensure_ascii=False) + '\n' for i in bank))
    # 2. return-evaluation sets (frozen before any eval)
    used = {c['study_id'] for c in plan['probe']} | {c['study_id'] for c in plan['regression']} | \
           {c['study_id'] for c in plan['ordinary']}
    fresh = G.fresh_instances(bank, pool, exclude_study_ids=used, per_item=cfg['fresh']['per_item'],
                              seed=f"{cfg['seed']}-fresh")
    sets = {'fresh': fresh, 'regression': plan['regression'], 'ordinary': plan['ordinary']}
    for rows in sets.values():
        G.assert_non_test(rows, forbidden)
    overlap = {a: sorted({c['study_id'] for c in sets[a]} & {i['study_id'] for i in bank}) for a in sets}
    write_json(out / 'eval_sets.json', {k: v for k, v in sets.items()} | {'bank_study_overlap': overlap,
                                                                          'forbidden_study_count': len(forbidden)})
    # 3. before
    before = {name: runner.evaluate(name, cases, m0, 'before') for name, cases in sets.items()}
    # 4. gym session
    sess = G.run_session(bank, m0, lambda c, m, f, a: runner.check(c, m, f, a, role='gym:attempt'), runner.reflect,
                         attempts_per_item=cfg['session']['attempts_per_item'], hint_level=cfg['session']['hint_level'],
                         bounds=cfg['memory_bounds'], session_id='s1', log=lambda r: runner.log('gym_log.jsonl', r))
    m1 = sess.pop('memory')
    gepa = run_gepa(cfg, backend, bank, m1, audit)
    if gepa.get('status') == 'ok' and gepa.get('changed') and cfg['gepa'].get('apply_instructions'):
        m1 = G.finalize_memory(dict(m1, instructions_override=gepa['instructions']))
    sess['gepa'] = gepa
    write_json(out / 'gym' / 'session-s1.json', sess)
    write_json(out / 'memory' / 'm1.json', m1)
    # 5. after
    after = {name: runner.evaluate(name, cases, m1, 'after') for name, cases in sets.items()}
    # 6. report
    report = {'version': G.GYM_VERSION, 'bank': {'items': len(bank),
                                                 'failure_types': dict(Counter(i['failure_type'] for i in bank)),
                                                 'probe': G.score(probe_rows) if probe_rows else None},
              'session': {k: sess[k] for k in ('solved_first_try', 'solved_with_feedback', 'unsolved')},
              'memory_diff': {k: len(v) for k, v in sess['diff'].items() if isinstance(v, list)},
              'memory_after': {'rules': m1['rules'], 'exemplars': len(m1['exemplars'])},
              'gepa': {k: v for k, v in gepa.items() if k != 'instructions_before'},
              'sets': {name: {'n': len(sets[name]), 'before': G.score(before[name]), 'after': G.score(after[name]),
                              'paired': G.paired(before[name], after[name])} for name in sets},
              'fresh_match': dict(Counter(c.get('match') for c in fresh)),
              'bank_study_overlap': overlap}
    write_json(out / 'report.json', report)
    (out / 'report.md').write_text(render_report(report))
    return report


def render_report(rep):
    lines = ['# Blue gym run', '', f"Failure bank: {rep['bank']['items']} items; types {rep['bank']['failure_types']}",
             f"Gym session: solved first try {rep['session']['solved_first_try']}, with feedback "
             f"{rep['session']['solved_with_feedback']}, unsolved {rep['session']['unsolved']}",
             f"Memory diff: {rep['memory_diff']}", f"GEPA: {rep['gepa'].get('status')} {rep['gepa'].get('reason', '')}", '',
             '| set | n | detection before | after | control flags before | after | discrimination before | after | fixed | broken |',
             '|---|---|---|---|---|---|---|---|---|---|']
    for name, s in rep['sets'].items():
        b, a, p = s['before'], s['after'], s['paired']['counts']
        lines.append(f"| {name} | {s['n']} | {b['caught']}/{b['attacks']} | {a['caught']}/{a['attacks']} | "
                     f"{b['control_flags']}/{b['controls']} | {a['control_flags']}/{a['controls']} | "
                     f"{b['discrimination']} | {a['discrimination']} | {p.get('fixed', 0)} | {p.get('broken', 0)} |")
    return '\n'.join(lines) + '\n'


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--config', type=Path, default=ROOT / 'configs/blue_gym.json')
    p.add_argument('--output', type=Path)
    p.add_argument('--enable', action='store_true', help='Run even though the config is default-off')
    p.add_argument('--execute', action='store_true', help='Paid calls through the audited harness')
    p.add_argument('--fake', action='store_true', help='Offline deterministic Blue; no network')
    p.add_argument('--api-cap', type=float)
    p.add_argument('--wall-clock', type=int)
    p.add_argument('--bank-from', type=Path, help='Reuse failure_bank.jsonl from a previous gym run (skip probe)')
    p.add_argument('--start-memory', type=Path, help='Gym memory or rules checkpoint to start from (default empty)')
    p.add_argument('--gepa', action='store_true', help='Enable the optional GEPA pass for this run')
    a = p.parse_args(argv)
    cfg = json.loads(a.config.read_text())
    if a.api_cap:
        cfg['api_cap_usd'] = a.api_cap
    if a.wall_clock:
        cfg['wall_clock_seconds'] = a.wall_clock
    if a.gepa:
        cfg['gepa'] = dict(cfg['gepa'], enabled=True)
    validate_config(cfg)
    if not (cfg.get('enabled') or a.enable):
        print('blue_gym is disabled in the config (default off); pass --enable to run.')
        return 0
    import os
    os.chdir(ROOT)
    if not (a.execute or a.fake):
        plan, _, _ = build_plan(cfg)
        print(json.dumps({'dry_run': True, 'pool_size': plan['pool_size'], 'forbidden_study_ids': plan['forbidden_count'],
                          'probe_cases': len(plan['probe']), 'regression_cases': len(plan['regression']),
                          'ordinary_cases': len(plan['ordinary']), 'estimate': estimate(cfg, plan),
                          'gepa': G.gepa_status()}, indent=2))
        return 0
    if not a.output:
        p.error('--output is required')
    out = a.output
    if out.exists() and any(out.iterdir()):
        raise SystemExit(f'{out} exists and is not empty; use a new directory')
    out.mkdir(parents=True, exist_ok=True)
    write_json(out / 'config.json', {'config': cfg, 'mode': 'fake' if a.fake else 'execute',
                                     'bank_from': str(a.bank_from) if a.bank_from else None,
                                     'start_memory': str(a.start_memory) if a.start_memory else None,
                                     'implementation_sha256': {str(x.relative_to(ROOT)): G.file_sha(x) for x in
                                                               [Path(__file__), ROOT / 'src/radarena/blue_gym.py']}})
    if a.fake:
        report = run(cfg, out, FakeBackend(), start_memory=a.start_memory, bank_from=a.bank_from)
        print(render_report(report))
        return 0
    from eval_common import HardTimeout, SegmentedAudit, audit_costs
    from run_vlm_matrix import Deadline, Trace
    from radarena.runtime import load_environment
    from radarena.tracing import audit_context
    load_environment()
    deadline = Deadline(cfg['wall_clock_seconds'])
    with HardTimeout(cfg['wall_clock_seconds'] + 60):
        audit = SegmentedAudit(out / 'openrouter_audit', cfg['api_cap_usd'], deadline)
        with audit_context(audit):
            backend = GymBackend(cfg, out / 'img_cache')
            trace = Trace(out, deadline, str(uuid.uuid4()))
            try:
                report = run(cfg, out, backend, trace=trace, audit=audit, start_memory=a.start_memory,
                             bank_from=a.bank_from)
            finally:
                costs = audit_costs(out / 'openrouter_audit')
                (out / 'cost.json').write_text(json.dumps({'accounted_cost_usd': audit.spent, 'by_role': costs}, indent=2) + '\n')
    print(render_report(report))
    print(json.dumps({'accounted_cost_usd': audit.spent}, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
