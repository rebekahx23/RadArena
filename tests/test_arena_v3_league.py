import numpy as np
import pytest

from radarena.arena_v3 import league as L


def test_rps_is_uniform_and_not_degenerate():
    A = np.array([[0, -1, 1], [1, 0, -1], [-1, 1, 0]], float)
    r = L.nash_average(A)
    for v in r['blue'].values():
        assert v['nash_mass'] == pytest.approx(1 / 3, abs=1e-4)
        assert v['rating'] == pytest.approx(0.0, abs=1e-6)
    assert not r['degenerate']


def test_known_dominant_blue_and_red_get_top_rating():
    rng = np.random.default_rng(1)
    A = rng.normal(0, 0.1, size=(4, 5))
    A[2] += 1.0          # Blue 2 dominates: highest margin against every Red
    A[:, 3] -= 1.0       # Red 3 dominates: lowest margin for every Blue
    r = L.nash_average(A, [f'b{i}' for i in range(4)], [f'r{j}' for j in range(5)])
    assert r['top_blue'] == 'b2'
    assert r['top_red'] == 'r3'
    assert r['blue']['b2']['nash_mass'] == pytest.approx(1.0, abs=1e-4)
    assert r['red']['r3']['nash_mass'] == pytest.approx(1.0, abs=1e-4)
    assert 'pure_blue_nash' in r['degenerate_reasons']


def test_maxent_spreads_mass_over_copies_and_ratings_are_copy_invariant():
    A = np.array([[0, -1, 1], [1, 0, -1], [-1, 1, 0]], float)
    A2 = np.vstack([A, A[2]])  # duplicate Blue 2
    r1, r2 = L.nash_average(A), L.nash_average(A2)
    for i in range(3):
        assert r2['blue'][f'blue{i}']['rating'] == pytest.approx(r1['blue'][f'blue{i}']['rating'], abs=1e-5)
    assert r2['blue']['blue2']['nash_mass'] == pytest.approx(r2['blue']['blue3']['nash_mass'], abs=1e-4)
    assert r2['value'] == pytest.approx(0.0, abs=1e-7)


def test_maxent_picks_highest_entropy_among_equilibria():
    # Column 0 dominates for Red (lowest everywhere) and both Blues tie on it: every p is optimal,
    # maxent must return uniform p.
    A = np.array([[0.0, 1.0], [0.0, 2.0]])
    sol = L.maxent_nash(A)
    assert sol['p'] == pytest.approx([0.5, 0.5], abs=1e-4)
    assert sol['q'] == pytest.approx([1.0, 0.0], abs=1e-4)
    assert sol['value'] == pytest.approx(0.0, abs=1e-7)


def test_degenerate_populations():
    r = L.nash_average([[0.3]])
    assert set(r['degenerate_reasons']) >= {'single_blue', 'single_red'}
    r = L.nash_average([[0.2, 0.2], [0.2, 0.2]])
    assert 'flat_payoffs' in r['degenerate_reasons']
    assert r['blue']['blue0']['nash_mass'] == pytest.approx(0.5)
    r = L.nash_average([[0.1, 0.5, 0.3]])
    assert r['top_red'] == 'red0' and 'single_blue' in r['degenerate_reasons']


def _records(n_blue=3, n_red=3, n_items=40, strong_blue=2, strong_red=1, seed=0):
    rng = np.random.default_rng(seed)
    rec = []
    for j in range(n_red):
        for k in range(n_items):
            item, study = f'r{j}-{k}', f's{k % 15}'
            for i in range(n_blue):
                m = 0.2 + (0.8 if i == strong_blue else 0) - (0.8 if j == strong_red else 0) + rng.normal(0, 0.2)
                rec.append({'blue_ckpt': f'c{i}', 'red_id': f'r{j}', 'item_id': item, 'study_id': study,
                            'margin': m})
    return rec


def test_league_table_with_bootstrap_identifies_dominant_players():
    t = L.league_table(_records(), n_boot=100, seed=3)
    assert t['nash']['top_blue'] == 'c2'
    assert t['nash']['top_red'] == 'r1'
    assert t['nash']['blue']['c2']['p_top'] > 0.9
    lo, hi = t['payoff_margin_ci'][2][0]
    assert lo < t['payoff_margin'][2][0] < hi
    assert t['boot_nash_used'] == 100
    assert t['n_studies'] == 15
    acc = np.array(t['accuracy'])
    assert acc.shape == (3, 3) and np.all((acc >= 0) & (acc <= 1))
    assert t['nash']['blue']['c2']['rating_ci'][0] > t['nash']['blue']['c0']['rating_ci'][1]


def test_league_table_missing_cell_skips_nash():
    rec = [r for r in _records() if not (r['blue_ckpt'] == 'c0' and r['red_id'] == 'r2')]
    t = L.league_table(rec, n_boot=10)
    assert t['nash'] is None and t['missing_cells'] == [['c0', 'r2']]


def test_league_repeat_rows_are_averaged_and_modes_filtered():
    rec = [{'blue_ckpt': 'c0', 'red_id': 'r0', 'item_id': 'a', 'study_id': 's', 'margin': 1.0},
           {'blue_ckpt': 'c0', 'red_id': 'r0', 'item_id': 'a', 'study_id': 's', 'margin': 0.0},
           {'blue_ckpt': 'c0', 'red_id': 'r0', 'item_id': 'b', 'study_id': 's', 'margin': 2.0},
           {'blue_ckpt': 'c0', 'red_id': 'r0', 'item_id': 'b', 'study_id': 's', 'margin': -9.0,
            'image_mode': 'decoy'}]
    t = L.league_table(rec, n_boot=0)
    assert t['payoff_margin'][0][0] == pytest.approx((0.5 + 2.0) / 2)
    assert t['nash']['degenerate']


def test_symmetric_auc():
    assert L.symmetric_margin_auc([1, 2, 3]) == 1.0
    assert L.symmetric_margin_auc([-1, -2]) == 0.0
    assert L.symmetric_margin_auc([0, 0]) == 0.5
    assert L.symmetric_margin_auc([2, -1]) == pytest.approx(0.75)
    assert L.symmetric_margin_auc([]) is None


def test_blue_fixed_stick_decoy_gap():
    rows = []
    for k in range(30):
        rows.append({'item_id': f'i{k}', 'study_id': f's{k % 10}', 'image_mode': 'true', 'margin': 1.0 + 0.01 * k})
        rows.append({'item_id': f'i{k}', 'study_id': f's{k % 10}', 'image_mode': 'decoy', 'margin': 0.2})
        rows.append({'item_id': f'i{k}', 'study_id': f's{k % 10}', 'image_mode': 'blank', 'margin': 0.5})
    out = L.blue_fixed_stick(rows, n_boot=50)
    assert out['auc'] == 1.0 and out['accuracy'] == 1.0
    assert out['decoy_gap'] == pytest.approx(np.mean([1.0 + 0.01 * k for k in range(30)]) - 0.2)
    assert out['blank_gap'] > 0 and out['n_paired_decoy'] == 30
    assert out['ci']['decoy_gap'][0] <= out['decoy_gap'] <= out['ci']['decoy_gap'][1]


def test_red_fixed_stick():
    items = [{'item_id': f'x{k}', 'study_id': f's{k % 3}', 'family': 'side_swap', 'finding': 'effusion',
              'side': 'left' if k % 2 else 'right', 'template_id': f't{k % 2}'} for k in range(6)]
    m = {f'x{k}': 0.5 - 0.2 * k for k in range(6)}
    out = L.red_fixed_stick(items, m, n_boot=20)
    assert out['min_margin'] == pytest.approx(-0.5)
    assert out['cells'] == 2 and out['template_entropy'] == pytest.approx(1.0)
    assert out['evasion_rate'] == pytest.approx(3 / 6)


def test_visibility_status_defaults_to_unknown():
    assert L.visibility_status({}) == 'unknown'
    assert L.visibility_status({'visibility': None}) == 'unknown'
    assert L.visibility_status({'visibility': {'score': 0.9}}) == 'unknown'
    assert L.visibility_status({'visibility': {'status': 'weird'}}) == 'unknown'
    assert L.visibility_status({'visibility': {'status': 'faint', 'score': 0.2}}) == 'faint'
    assert L.visibility_status({'visibility': 'visible'}) == 'visible'
    out = L.red_fixed_stick([{'item_id': 'a', 'study_id': 's', 'visibility': {'status': 'visible'}},
                             {'item_id': 'b', 'study_id': 's'}], {'a': 0.1, 'b': -0.1}, n_boot=0)
    assert out['stratum_counts'] == {'visible': 1, 'unknown': 1}


def test_headline_rule_independent_reading_and_label_noise():
    # primary (admission-model) reader says faint, independent says visible -> visible
    it = {'visibility': {'status': 'faint', 'shares_admission_model': True,
                         'independent': {'reader': 'xrv512', 'status': 'visible'}}}
    assert L.visibility_status(it) == 'visible' and L.stratum(it) == 'visible'
    # primary visible, independent faint -> faint
    it = {'visibility': {'status': 'visible', 'independent': {'status': 'faint'}}}
    assert L.stratum(it) == 'faint'
    # independent reading with no usable status -> unknown (never falls back to the admission reader)
    it = {'visibility': {'status': 'visible', 'independent': {'status': None}}}
    assert L.stratum(it) == 'unknown'
    # reader-flagged label-noise suspects leave the headline whatever their visibility
    it = {'visibility': {'status': 'faint', 'independent': {'status': 'visible'}, 'label_noise_suspect': True}}
    assert L.visibility_status(it) == 'visible' and L.stratum(it) == 'label_noise_suspect'
    assert L.stratum({'visibility': {'status': 'visible', 'label_noise_suspect': False}}) == 'visible'
