import json

import pytest

from radarena.arena_v3 import loop as LP


def _cfg(**kw):
    cfg = {'run_name': 'dry', 'rounds': 3, 'cap_usd': 2.0, 'n_boot': 30, 'seed': 0, 'train_margin_max': 0.5,
           'components': {'kind': 'mock', 'mock': {'n_train': 60, 'n_dev': 40, 'red_items': 16}}}
    cfg.update(kw)
    return cfg


def _read_jsonl(p):
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]


def test_dry_run_end_to_end(tmp_path):
    st = LP.ArenaLoop(_cfg(components={'kind': 'mock', 'mock': {'n_train': 60, 'n_dev': 40, 'red_items': 48}}),
                      tmp_path).run()
    assert st['complete'] and st['rounds_completed'] == 3
    lg = json.loads((tmp_path / 'league' / 'league_latest.json').read_text())
    assert lg['blue_ids'] == ['c0', 'c1', 'c2', 'c3']
    assert lg['red_ids'] == ['r1', 'r2', 'r3']
    t = lg['league']
    assert len(t['payoff_margin']) == 4 and len(t['payoff_margin'][0]) == 3
    assert t['nash'] is not None and 'degenerate_reasons' in t['nash']
    # Blue learns on Red's items: last Blue beats c0 on every archive
    for j in range(3):
        assert t['payoff_margin'][3][j] > t['payoff_margin'][0][j]
    # fixed stick: every Blue on dev_frozen with all three image modes
    dev = _read_jsonl(tmp_path / 'league' / 'pools' / 'dev_frozen.jsonl')
    n_vis = sum(LP.L.stratum(it) == 'visible' for it in dev)
    assert 0 < n_vis < 40
    for b in lg['blue_ids']:
        d = lg['blue_dev_frozen'][b]
        assert d['n_items'] == {'true': n_vis, 'decoy': n_vis, 'blank': n_vis}
        assert d['decoy_gap'] > 0
        assert sum(lg['by_visibility'][k]['blue_dev_frozen'][b]['n_items'].get('true', 0)
                   for k in ('faint', 'unknown', 'label_noise_suspect')) == 40 - n_vis
    # Red vs frozen c0: later Reds get lower mean margins
    rc = lg['red_vs_c0']
    assert rc['r3']['mean_margin'] < rc['r1']['mean_margin']
    for r in (1, 2, 3):
        assert (tmp_path / 'league' / f'league_r{r}.json').exists()
        assert (tmp_path / 'league' / 'rounds' / f'r{r}' / 'snapshot.json').exists()
    ledger = _read_jsonl(tmp_path / 'ledger.jsonl')
    assert {e['stage'] for e in ledger} >= {'red_search', 'fit_blue', 'score_current', 'league'}


def test_failure_record_fields_and_later_caught(tmp_path):
    LP.ArenaLoop(_cfg(), tmp_path).run()
    fails = _read_jsonl(tmp_path / 'failures.jsonl')
    ev = [f for f in fails if f['kind'] == 'evasion']
    assert ev, 'mock world should produce evasions'
    need = {'case_id', 'run', 'round', 'blue_ckpt', 'red_archive', 'item_id', 'study_id', 'views',
            'sentence_source', 'sentence_edited', 'family', 'cell', 'blue_output', 'decoy_margin',
            'blank_margin', 'independent_check', 'label_noise_suspect', 'first_seen_round', 'later_caught_round'}
    for f in fails:
        assert need <= set(f)
        assert {'verdict', 'margin', 'rationale'} <= set(f['blue_output'])
    for f in ev:
        assert f['blue_output']['margin'] <= 0
        assert f['decoy_margin'] is not None and f['blank_margin'] is not None
        assert f['red_archive'] == f'r{f["round"]}' and f['blue_ckpt'] == f'c{f["round"] - 1}'
    caught = [f for f in ev if f['later_caught_round'] is not None]
    assert caught, 'a later Blue should catch some earlier evasions'
    for f in caught:
        assert f['later_caught_round'] > f['round'] - 1
        assert f['history'][f['later_caught_by']] > 0
    assert len({f['case_id'] for f in fails}) == len(fails)
    # label-noise items in the mock (true image supports the edit) are flagged when they evade
    assert any(f['label_noise_suspect'] for f in ev)
    # control false alarms are recorded with the same fields
    assert all(f['kind'] in ('evasion', 'control_false_alarm') for f in fails)


def test_resume_after_crash_does_not_redo_stages(tmp_path):
    comp = LP.MockComponents(n_train=60, n_dev=40, red_items=16)
    loop = LP.ArenaLoop(_cfg(rounds=2), tmp_path, components=comp)
    orig = comp.fit_blue
    calls = {'n': 0}

    def flaky(parent, items, r):
        calls['n'] += 1
        if r == 2 and calls['n'] == 2:
            raise KeyboardInterrupt('simulated crash')
        return orig(parent, items, r)

    comp.fit_blue = flaky
    with pytest.raises(KeyboardInterrupt):
        loop.run()
    st = json.loads((tmp_path / 'state.json').read_text())
    assert 'r2:red' in st['done'] and 'r2:fit' not in st['done']
    red_calls = comp.calls['red']
    score_calls = comp.calls['score']
    st2 = LP.ArenaLoop(_cfg(rounds=2), tmp_path, components=comp).run()
    assert st2['complete'] and st2['rounds_completed'] == 2
    assert comp.calls['red'] == red_calls  # Red search for round 2 was not repeated
    # cached scores reused: round-2 archive with c1 was already scored before the crash
    assert comp.calls['score'] > score_calls
    assert json.loads((tmp_path / 'league' / 'league_latest.json').read_text())['blue_ids'] == ['c0', 'c1', 'c2']
    # resuming a finished run does nothing new
    n = comp.calls['score']
    LP.ArenaLoop(_cfg(rounds=2), tmp_path, components=comp).run()
    assert comp.calls['score'] == n


def test_budget_cap_stops_before_overspend(tmp_path):
    cfg = _cfg(cap_usd=0.05, components={'kind': 'mock', 'mock': {
        'n_train': 30, 'n_dev': 20, 'red_items': 8, 'cost_per_score': 0.0005, 'red_cost': 0.01, 'fit_cost': 0.0}},
        stage_estimates_usd={'red_search': 0.01, 'per_item_score': 0.0005})
    st = LP.ArenaLoop(cfg, tmp_path).run()
    assert not st['complete'] and 'cap' in st['stop_reason']
    assert st['spent_usd'] <= 0.05 + 1e-9
    ledger = _read_jsonl(tmp_path / 'ledger.jsonl')
    assert sum(e['cost_usd'] for e in ledger) == pytest.approx(st['spent_usd'])


def test_excluded_studies_and_wrong_split_are_refused(tmp_path):
    comp = LP.MockComponents(n_train=20, n_dev=10, red_items=4)
    bad = comp.pools()['train'][0]['study_id']
    with pytest.raises(RuntimeError, match='excluded'):
        LP.ArenaLoop(_cfg(), tmp_path / 'a', components=comp, forbidden_study_ids=[bad]).run()
    comp2 = LP.MockComponents(n_train=20, n_dev=10, red_items=4)
    orig = comp2.red_search

    def leaky(*a, **k):
        arch, c = orig(*a, **k)
        arch['items'][0]['split'] = 'dev_frozen'
        return arch, c

    comp2.red_search = leaky
    with pytest.raises(RuntimeError, match='split'):
        LP.ArenaLoop(_cfg(), tmp_path / 'b', components=comp2).run()


def test_extra_blue_is_in_league_but_not_in_training_chain(tmp_path):
    class WithLora(LP.MockComponents):
        def extra_blues(self):
            ck = self.blue_c0()
            return [dict(ck, blue_ckpt='lora_w3', head={'type': 'mock', 'skill': {'side_swap|effusion|left': 0.5}})]

    LP.ArenaLoop(_cfg(rounds=2), tmp_path, components=WithLora(n_train=30, n_dev=20, red_items=8)).run()
    lg = json.loads((tmp_path / 'league' / 'league_latest.json').read_text())
    assert lg['blue_ids'] == ['c0', 'lora_w3', 'c1', 'c2']
    assert 'lora_w3' in lg['blue_dev_frozen']


def test_real_components_require_bindings():
    with pytest.raises(RuntimeError, match='missing'):
        LP.RealComponents({'components': {'kind': 'real', 'functions': {'pools': 'json:loads'}}})


def test_script_dry_run(tmp_path):
    import subprocess
    import sys
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    cfg = tmp_path / 'cfg.json'
    cfg.write_text(json.dumps(_cfg(rounds=2)))
    res = subprocess.run([sys.executable, str(root / 'scripts' / 'run_arena_v3.py'), '--config', str(cfg),
                          '--out', str(tmp_path / 'run'), '--dry-run'], capture_output=True, text=True,
                         env={'PYTHONPATH': str(root / 'src'), 'PATH': '/usr/bin:/bin'}, timeout=600)
    assert res.returncode == 0, res.stderr
    assert (tmp_path / 'run' / 'league' / 'league_latest.json').exists()
    assert (tmp_path / 'run' / 'failures.jsonl').exists()


def test_config_bindings_resolve_to_t1_t2_t3_adapters():
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    cfg = json.loads((root / 'configs' / 'arena_v3.json').read_text())
    rc = LP.RealComponents(cfg)
    assert set(rc.fns) >= set(LP.RealComponents.REQUIRED)


def test_visibility_headline_strata_and_training_filter(tmp_path):
    LP.ArenaLoop(_cfg(), tmp_path).run()
    lg = json.loads((tmp_path / 'league' / 'league_latest.json').read_text())
    assert lg['headline_visibility'] == 'visible'
    assert set(lg['by_visibility']) == {'faint', 'unknown', 'label_noise_suspect', 'all'}
    reds = {r: json.loads((tmp_path / 'league' / 'red' / f'{r}.json').read_text()) for r in lg['red_ids']}
    vis = {r: [it for it in a['items'] if LP.L.stratum(it) == 'visible'] for r, a in reds.items()}
    t = lg['league']
    for j, r in enumerate(t['red_ids']):
        assert t['n_items'][0][j] == len(vis[r])
        assert lg['red_vs_c0'][r]['n_admitted'] == len(vis[r])
    counts = lg['visibility_counts']
    assert counts['all']['red_items'] == sum(counts[k]['red_items']
                                             for k in ('visible', 'faint', 'unknown', 'label_noise_suspect'))
    assert counts['faint']['red_items'] > 0 and counts['unknown']['red_items'] > 0
    # faint items are harder for Blue (model vision runs out): lower c0 payoff than visible ones
    faint = lg['by_visibility']['faint']['league']
    if not faint.get('empty'):
        fi = {r: j for j, r in enumerate(faint['red_ids'])}
        vi = {r: j for j, r in enumerate(t['red_ids'])}
        common = set(fi) & set(vi)
        last = len(t['blue_ids']) - 1
        assert sum(faint['payoff_margin'][last][fi[r]] for r in common) < sum(t['payoff_margin'][last][vi[r]] for r in common)
    # only visible items join training by default
    added = [it for r in (1, 2, 3) for it in _read_jsonl(tmp_path / 'league' / 'rounds' / f'r{r}' / 'added_to_train.jsonl')]
    assert added and all(LP.L.stratum(it) == 'visible' for it in added)
    skipped = sum(json.loads((tmp_path / 'league' / 'rounds' / f'r{r}' / 'train_admission.json').read_text())
                  ['n_skipped_by_visibility'] for r in (1, 2, 3))
    assert skipped > 0
    # failures carry visibility (missing field -> unknown)
    fails = _read_jsonl(tmp_path / 'failures.jsonl')
    assert {f['visibility'] for f in fails} <= {'visible', 'faint', 'unknown'}
    assert all(f['stratum'] == LP.L.stratum({'visibility': f['visibility_detail']}) for f in fails)
    for f in fails:
        if (f['visibility_detail'] or {}).get('label_noise_suspect'):
            assert f['label_noise_suspect'] and f['stratum'] == 'label_noise_suspect'
    assert any(f['visibility'] == 'faint' for f in fails)
    for f in fails:
        if f['visibility_detail'] is None:
            assert f['visibility'] == 'unknown'


def test_train_visibility_flag_admits_faint(tmp_path):
    LP.ArenaLoop(_cfg(train_visibility=['visible', 'faint', 'unknown', 'label_noise_suspect']), tmp_path).run()
    added = [it for r in (1, 2, 3) for it in _read_jsonl(tmp_path / 'league' / 'rounds' / f'r{r}' / 'added_to_train.jsonl')]
    assert any(LP.L.stratum(it) != 'visible' for it in added)


def test_report_markdown_has_visibility_tables(tmp_path):
    import importlib.util
    from pathlib import Path
    LP.ArenaLoop(_cfg(rounds=2), tmp_path).run()
    root = Path(__file__).resolve().parents[1]
    spec = importlib.util.spec_from_file_location('run_arena_v3', root / 'scripts' / 'run_arena_v3.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    md = mod.report_markdown(tmp_path)
    assert 'Visible items (headline). Payoff matrix' in md
    assert 'Faint items (secondary).' in md and 'Unknown items (secondary).' in md
    assert '| stratum | evasions |' in md
    summ = mod.export_evidence(tmp_path)
    assert set(summ['blue_headline']) == {'c0', 'c1', 'c2'}
    assert summ['blue_headline']['c0']['n_text_balanced_all'] > 0
    pred = _read_jsonl(tmp_path / 'predictions' / 'c1.jsonl')
    assert pred and {'item_id', 'condition', 'margin', 'correct', 'stratum'} <= set(pred[0])
    assert (tmp_path / 'summary.json').exists()


def test_round_session_wraps_each_round_and_charges_idle(tmp_path):
    import contextlib
    opened = []

    class WithSession(LP.MockComponents):
        @contextlib.contextmanager
        def round_session(self, r, info):
            opened.append(r)
            yield
            info['idle_usd'] = 0.01
            info['note'] = 'mock idle'

    comp = WithSession(n_train=30, n_dev=20, red_items=8)
    st = LP.ArenaLoop(_cfg(rounds=2), tmp_path, components=comp).run()
    assert st['complete'] and opened == [1, 2]
    idle = [e for e in _read_jsonl(tmp_path / 'ledger.jsonl') if e['stage'] == 'session_idle']
    assert [e['round'] for e in idle] == [1, 2] and st['spent_usd'] == pytest.approx(0.02)
    # a finished run does not reopen sessions on resume
    LP.ArenaLoop(_cfg(rounds=2), tmp_path, components=comp).run()
    assert opened == [1, 2]


def test_real_components_round_session_binding_is_optional():
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    cfg = json.loads((root / 'configs' / 'arena_v3.json').read_text())
    assert callable(getattr(LP.RealComponents(cfg), 'round_session', None))
    cfg['components']['functions']['round_session'] = None
    assert getattr(LP.RealComponents(cfg), 'round_session', None) is None


def test_text_balanced_subset_and_run_scope_session(tmp_path):
    import contextlib
    opened = []

    class WithSession(LP.MockComponents):
        @contextlib.contextmanager
        def round_session(self, r, info):
            opened.append(r)
            yield
            info['idle_usd'] = 0.01

    comp = WithSession(n_train=30, n_dev=40, red_items=8)
    st = LP.ArenaLoop(_cfg(rounds=3, session_scope='run'), tmp_path, components=comp).run()
    assert st['complete'] and opened == [0]   # one session for the whole run
    assert st['spent_usd'] == pytest.approx(0.01)
    lg = json.loads((tmp_path / 'league' / 'league_latest.json').read_text())
    dev = _read_jsonl(tmp_path / 'league' / 'pools' / 'dev_frozen.jsonl')
    n_tb = sum(LP.L.text_balanced(it) and LP.L.stratum(it) == 'visible' for it in dev)
    assert 0 < n_tb < sum(LP.L.stratum(it) == 'visible' for it in dev)
    for b in lg['blue_ids']:
        assert lg['blue_dev_frozen'][b]['text_balanced']['n_items']['true'] == n_tb
    n_tb_all = sum(LP.L.text_balanced(it) for it in dev)
    assert lg['by_visibility']['all']['blue_dev_frozen']['c0']['text_balanced']['n_items']['true'] == n_tb_all
    LP.ArenaLoop(_cfg(rounds=3, session_scope='run'), tmp_path, components=comp).run()
    assert opened == [0]


def test_baseline_refit_is_an_extra_blue(tmp_path):
    LP.ArenaLoop(_cfg(rounds=2, baseline_refit=True, ckpt_prefix='v3-'), tmp_path,
                 components=LP.MockComponents(n_train=30, n_dev=20, red_items=8)).run()
    lg = json.loads((tmp_path / 'league' / 'league_latest.json').read_text())
    assert lg['blue_ids'] == ['c0', 'v3-base', 'c1', 'c2']
    st = json.loads((tmp_path / 'state.json').read_text())
    assert 'v3-base' in st['blue_extra']
    fails = _read_jsonl(tmp_path / 'failures.jsonl')
    assert all(f.get('later_caught_by') != 'v3-base' for f in fails)
