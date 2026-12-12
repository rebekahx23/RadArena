"""Arena v3 league: cross-play payoff matrix, Nash averaging and fixed-stick metrics (T4).

Contract: docs/final/ARENA_V3_SPEC.md ("Metrics") and REDESIGN_V2_FIRST_PRINCIPLES.md R4.

payoff[i, j] = mean image-conditioned margin of Blue i on Red j's admitted items (Blue maximizes,
Red minimizes; a zero-sum meta-game). accuracy[i, j] = fraction of those items with margin > 0.

Nash averaging (Balduzzi et al. 2018, "Re-evaluating evaluation", agent-vs-task form): solve the
zero-sum meta-game for its maximum-entropy Nash equilibrium (p*, q*). Blue i's rating is its payoff
against Red's Nash mixture, (A q*)_i; Red j's rating is minus the payoff Blue's Nash mixture gets on
it, -(p*^T A)_j (higher = stronger Red). Ratings are invariant to adding copies of an existing
player, which is why they are used instead of plain row/column means.

Uncertainty comes from a study-level bootstrap: studies are resampled with replacement once per
replicate and the whole matrix (and its Nash) is recomputed, so CIs on ratings include the
dependence between cells that share studies.

Inputs are plain dicts (score rows joined to items), so this module does not import T1/T2/T3.
"""
from __future__ import annotations

import math
from collections import Counter, defaultdict

import numpy as np

EPS = 1e-9
VISIBILITY = ('visible', 'faint', 'unknown')
STRATA_ORDER = ('visible', 'faint', 'unknown', 'label_noise_suspect')


def visibility_status(item):
    """Admission-independent visibility status (spec "Visibility", headline rule).

    item.visibility = {score, reader, reader_validated, status, independent?, label_noise_suspect?}. When the
    primary reader shares the admission model, `independent` carries the admission-independent reading and
    that one decides. A missing field, a missing/unknown status or any unexpected value is "unknown"; a bare
    string status is accepted."""
    v = (item or {}).get('visibility')
    if isinstance(v, dict):
        ind = v.get('independent')
        if ind is not None:
            st = ind.get('status') if isinstance(ind, dict) else ind
        else:
            st = v.get('status')
    else:
        st = v
    return st if st in VISIBILITY else 'unknown'


def reader_label_noise_suspect(item):
    v = (item or {}).get('visibility')
    return bool(isinstance(v, dict) and v.get('label_noise_suspect'))


def text_balanced(item):
    """T1's admission flag: the item's text-only margin is inside the balanced band, so text alone does not
    solve it. Blue's headline AUC is reported on this subset (a text-only head reaches AUC ~0.97 on the full
    templated dev pool)."""
    return bool(((item or {}).get('admission') or {}).get('text_balanced'))


def stratum(item):
    """Mutually exclusive reporting stratum: reader-flagged label-noise suspects are pulled out first (excluded
    from headline results, reported separately), the rest by admission-independent visibility. The headline
    is stratum == "visible"."""
    return 'label_noise_suspect' if reader_label_noise_suspect(item) else visibility_status(item)


# ---------------------------------------------------------------------------
# Zero-sum meta-game: value, maximum-entropy Nash, degeneracy diagnostics
# ---------------------------------------------------------------------------

def _game_value_lp(A):
    """Row player maximizes p^T A q. Returns (value, p_lp) via linprog."""
    from scipy.optimize import linprog

    n, m = A.shape
    # variables: p (n), v ; minimize -v s.t. v - (A^T p)_j <= 0, sum p = 1, p >= 0
    c = np.zeros(n + 1)
    c[-1] = -1.0
    A_ub = np.hstack([-A.T, np.ones((m, 1))])
    b_ub = np.zeros(m)
    A_eq = np.hstack([np.ones((1, n)), np.zeros((1, 1))])
    res = linprog(c, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=[1.0],
                  bounds=[(0, None)] * n + [(None, None)], method='highs')
    if not res.success:
        raise RuntimeError(f'LP failed: {res.message}')
    p = np.clip(res.x[:n], 0, None)
    return float(res.x[-1]), p / p.sum()


def _maxent_on_optimal_face(A, v, p0, tol):
    """Maximize H(p) over {p in simplex : (A^T p)_j >= v - tol for all j}.

    The Nash set of a zero-sum game is P* x Q*, so the max-entropy Nash is the pair of max-entropy
    points of each face. Solved with SLSQP from the LP solution; falls back to the LP point if the
    solver fails or leaves the face.
    """
    from scipy.optimize import minimize

    n = A.shape[0]
    if n == 1:
        return np.ones(1), True

    def negH(p):
        q = np.clip(p, 1e-12, None)
        return float(np.sum(q * np.log(q)))

    def grad(p):
        q = np.clip(p, 1e-12, None)
        return np.log(q) + 1.0

    x0 = 0.5 * p0 + 0.5 * np.full(n, 1.0 / n)
    # start from a feasible point: mix toward p0 until feasible
    for lam in (0.5, 0.75, 0.9, 0.99, 1.0):
        x0 = (1 - lam) * np.full(n, 1.0 / n) + lam * p0
        if np.min(A.T @ x0) >= v - tol:
            break
    cons = [{'type': 'eq', 'fun': lambda p: np.sum(p) - 1.0, 'jac': lambda p: np.ones(n)},
            {'type': 'ineq', 'fun': lambda p: A.T @ p - (v - tol), 'jac': lambda p: A.T}]
    try:
        res = minimize(negH, x0, jac=grad, bounds=[(0.0, 1.0)] * n, constraints=cons,
                       method='SLSQP', options={'maxiter': 500, 'ftol': 1e-12})
        p = np.clip(res.x, 0, None)
        p = p / p.sum()
        ok = bool(res.success) and np.min(A.T @ p) >= v - 10 * tol
    except Exception:  # noqa: BLE001 - numerical fallback, reported via flag
        ok = False
    if not ok:
        return p0, False
    return p, True


def maxent_nash(A, tol=None):
    """Maximum-entropy Nash equilibrium of the zero-sum game where the row player maximizes A.

    Returns dict with p (rows), q (cols), value, and solver flags.
    """
    A = np.asarray(A, dtype=float)
    if A.ndim != 2 or A.size == 0:
        raise ValueError('payoff matrix must be non-empty 2-D')
    if not np.all(np.isfinite(A)):
        raise ValueError('payoff matrix has non-finite entries')
    scale = max(1.0, float(np.max(np.abs(A))))
    tol = tol if tol is not None else 1e-7 * scale
    n, m = A.shape
    if float(np.ptp(A)) <= EPS * scale:
        # flat game: every strategy is optimal; maxent = uniform
        return {'p': np.full(n, 1.0 / n), 'q': np.full(m, 1.0 / m), 'value': float(A.mean()),
                'maxent_ok': True, 'flat': True}
    v, p_lp = _game_value_lp(A)
    # column player minimizes: equivalent to row player maximizing -A^T
    v2, q_lp = _game_value_lp(-A.T)
    p, ok_p = _maxent_on_optimal_face(A, v, p_lp, tol)
    q, ok_q = _maxent_on_optimal_face(-A.T, v2, q_lp, tol)
    return {'p': p, 'q': q, 'value': v, 'value_check': -v2, 'maxent_ok': ok_p and ok_q, 'flat': False}


def _entropy(x):
    x = x[x > 0]
    return float(-np.sum(x * np.log(x)))


def nash_average(A, blue_ids=None, red_ids=None, support_tol=1e-4):
    """Nash averaging for a Blue x Red payoff matrix (Blue maximizes margin).

    Returns ratings plus a degeneracy report. Degenerate when either population has one member, the
    game is flat, or either Nash mixture is pure (support 1): the ratings then reduce to "payoff
    against a single opponent" and do not separate the other players' strengths.
    """
    A = np.asarray(A, dtype=float)
    n, m = A.shape
    blue_ids = list(blue_ids) if blue_ids is not None else [f'blue{i}' for i in range(n)]
    red_ids = list(red_ids) if red_ids is not None else [f'red{j}' for j in range(m)]
    sol = maxent_nash(A)
    p, q, v = sol['p'], sol['q'], sol['value']
    blue_rating = A @ q              # payoff vs Red's Nash mix
    red_rating = -(p @ A)            # higher = Red pushes Blue's Nash mix lower
    supp_p = [blue_ids[i] for i in range(n) if p[i] > support_tol]
    supp_q = [red_ids[j] for j in range(m) if q[j] > support_tol]
    reasons = []
    if n < 2:
        reasons.append('single_blue')
    if m < 2:
        reasons.append('single_red')
    if sol.get('flat'):
        reasons.append('flat_payoffs')
    if len(supp_p) == 1 and n > 1:
        reasons.append('pure_blue_nash')
    if len(supp_q) == 1 and m > 1:
        reasons.append('pure_red_nash')
    if not sol['maxent_ok']:
        reasons.append('maxent_solver_fallback_to_lp')
    return {
        'value': v,
        'blue': {b: {'nash_mass': float(p[i]), 'rating': float(blue_rating[i]),
                     'rating_minus_value': float(blue_rating[i] - v)} for i, b in enumerate(blue_ids)},
        'red': {r: {'nash_mass': float(q[j]), 'rating': float(red_rating[j]),
                    'rating_plus_value': float(red_rating[j] + v)} for j, r in enumerate(red_ids)},
        'support_blue': supp_p, 'support_red': supp_q,
        'entropy_blue': _entropy(p), 'entropy_red': _entropy(q),
        'top_blue': blue_ids[int(np.argmax(blue_rating))], 'top_red': red_ids[int(np.argmax(red_rating))],
        'degenerate': bool(reasons), 'degenerate_reasons': reasons,
        'row_mean_blue': {b: float(A[i].mean()) for i, b in enumerate(blue_ids)},
        'col_mean_red': {r: float(-A[:, j].mean()) for j, r in enumerate(red_ids)},
    }


# ---------------------------------------------------------------------------
# Payoff matrix from long-form records with study-level bootstrap
# ---------------------------------------------------------------------------

class CellData:
    """Per (blue, red) cell: arrays of study index and margin."""

    def __init__(self, blue_ids, red_ids, study_ids, cells):
        self.blue_ids, self.red_ids, self.study_ids, self.cells = blue_ids, red_ids, study_ids, cells

    def matrix(self, weights=None, stat='margin'):
        n, m = len(self.blue_ids), len(self.red_ids)
        M = np.full((n, m), np.nan)
        for (i, j), (sidx, marg) in self.cells.items():
            vals = marg if stat == 'margin' else (marg > 0).astype(float)
            w = np.ones_like(vals) if weights is None else weights[sidx]
            tot = w.sum()
            if tot > 0:
                M[i, j] = float(np.dot(w, vals) / tot)
        return M

    def counts(self):
        n, m = len(self.blue_ids), len(self.red_ids)
        C = np.zeros((n, m), dtype=int)
        for (i, j), (sidx, _) in self.cells.items():
            C[i, j] = len(sidx)
        return C


def build_cells(records, blue_ids=None, red_ids=None, image_mode='true'):
    """records: dicts with blue_ckpt, red_id, item_id, study_id, margin, image_mode (default 'true').

    Duplicate (blue, red, item) rows are averaged (repeat scoring) before entering the cell.
    """
    agg = defaultdict(list)
    study_of = {}
    for r in records:
        if r.get('image_mode', 'true') != image_mode:
            continue
        if r.get('margin') is None or not math.isfinite(float(r['margin'])):
            continue
        agg[(r['blue_ckpt'], r['red_id'], r['item_id'])].append(float(r['margin']))
        study_of[r['item_id']] = str(r['study_id'])
    blue_ids = list(blue_ids) if blue_ids is not None else sorted({k[0] for k in agg})
    red_ids = list(red_ids) if red_ids is not None else sorted({k[1] for k in agg})
    studies = sorted({study_of[k[2]] for k in agg})
    s_index = {s: i for i, s in enumerate(studies)}
    b_index = {b: i for i, b in enumerate(blue_ids)}
    r_index = {r: j for j, r in enumerate(red_ids)}
    tmp = defaultdict(lambda: ([], []))
    for (b, rd, item), vals in agg.items():
        if b not in b_index or rd not in r_index:
            continue
        sl, ml = tmp[(b_index[b], r_index[rd])]
        sl.append(s_index[study_of[item]])
        ml.append(float(np.mean(vals)))
    cells = {k: (np.asarray(v[0], dtype=int), np.asarray(v[1], dtype=float)) for k, v in tmp.items()}
    return CellData(blue_ids, red_ids, studies, cells)


def _ci(samples, alpha=0.05):
    arr = np.asarray([s for s in samples if s is not None and np.isfinite(s)], dtype=float)
    if arr.size == 0:
        return None
    return [float(np.quantile(arr, alpha / 2)), float(np.quantile(arr, 1 - alpha / 2))]


def league_table(records, blue_ids=None, red_ids=None, n_boot=500, seed=0, alpha=0.05, image_mode='true'):
    """Full league: payoff + accuracy matrices with bootstrap CIs, Nash ratings with CIs.

    Bootstrap replicates that leave a cell empty are dropped from the Nash summaries (counted in
    `boot_nash_used`).
    """
    cd = build_cells(records, blue_ids, red_ids, image_mode=image_mode)
    n, m = len(cd.blue_ids), len(cd.red_ids)
    if n == 0 or m == 0:
        return {'blue_ids': cd.blue_ids, 'red_ids': cd.red_ids, 'empty': True,
                'note': 'no scored (blue, red) cells'}
    A = cd.matrix()
    ACC = cd.matrix(stat='acc')
    counts = cd.counts()
    missing = [[cd.blue_ids[i], cd.red_ids[j]] for i in range(n) for j in range(m) if not np.isfinite(A[i, j])]
    out = {
        'blue_ids': cd.blue_ids, 'red_ids': cd.red_ids, 'n_studies': len(cd.study_ids),
        'payoff_margin': A.tolist(), 'accuracy': ACC.tolist(), 'n_items': counts.tolist(),
        'missing_cells': missing, 'image_mode': image_mode,
    }
    if missing:
        out['nash'] = None
        out['nash_note'] = 'payoff matrix has empty cells; Nash averaging skipped'
        return out
    nash = nash_average(A, cd.blue_ids, cd.red_ids)
    nash_acc = nash_average(ACC, cd.blue_ids, cd.red_ids)
    out['nash'] = nash
    out['nash_accuracy'] = nash_acc
    # bootstrap
    rng = np.random.default_rng(seed)
    S = len(cd.study_ids)
    boot_A, boot_ACC = [], []
    boot_blue = defaultdict(list)
    boot_red = defaultdict(list)
    top_blue, top_red = Counter(), Counter()
    used = 0
    for _ in range(n_boot):
        w = np.bincount(rng.integers(0, S, size=S), minlength=S).astype(float)
        Ab = cd.matrix(weights=w)
        boot_A.append(Ab)
        boot_ACC.append(cd.matrix(weights=w, stat='acc'))
        if not np.all(np.isfinite(Ab)):
            continue
        try:
            nb = nash_average(Ab, cd.blue_ids, cd.red_ids)
        except Exception:  # noqa: BLE001 - a failed replicate is skipped and counted
            continue
        used += 1
        for b in cd.blue_ids:
            boot_blue[b].append(nb['blue'][b]['rating'])
        for r in cd.red_ids:
            boot_red[r].append(nb['red'][r]['rating'])
        top_blue[nb['top_blue']] += 1
        top_red[nb['top_red']] += 1
    if n_boot:
        bA, bC = np.stack(boot_A), np.stack(boot_ACC)
        out['payoff_margin_ci'] = [[_ci(bA[:, i, j], alpha) for j in range(m)] for i in range(n)]
        out['accuracy_ci'] = [[_ci(bC[:, i, j], alpha) for j in range(m)] for i in range(n)]
        for b in cd.blue_ids:
            nash['blue'][b]['rating_ci'] = _ci(boot_blue[b], alpha)
            nash['blue'][b]['p_top'] = top_blue[b] / used if used else None
        for r in cd.red_ids:
            nash['red'][r]['rating_ci'] = _ci(boot_red[r], alpha)
            nash['red'][r]['p_top'] = top_red[r] / used if used else None
    out['n_boot'] = n_boot
    out['boot_nash_used'] = used
    out['seed'] = seed
    return out


# ---------------------------------------------------------------------------
# Fixed-stick metrics
# ---------------------------------------------------------------------------

def symmetric_margin_auc(margins):
    """Order-symmetric margin AUC.

    Each item yields the pair (source as option A, edited as option B) with score = margin and the
    swapped presentation with score = -margin; AUC is P(margin_i > -margin_k) over all pairs (ties
    count 1/2). Equals 1 when every margin > 0, 0.5 for a margin-blind scorer. Unlike accuracy it
    rewards confident correct items and penalizes confident wrong ones.
    """
    x = np.asarray([float(v) for v in margins if v is not None and math.isfinite(float(v))])
    if x.size == 0:
        return None
    pos, neg = x, -x
    allv = np.concatenate([pos, neg])
    order = np.argsort(allv, kind='mergesort')
    ranks = np.empty_like(order, dtype=float)
    sorted_v = allv[order]
    i = 0
    while i < len(sorted_v):
        j = i
        while j + 1 < len(sorted_v) and sorted_v[j + 1] == sorted_v[i]:
            j += 1
        ranks[order[i:j + 1]] = (i + j) / 2.0 + 1.0
        i = j + 1
    n1 = pos.size
    U = ranks[:n1].sum() - n1 * (n1 + 1) / 2.0
    return float(U / (n1 * neg.size))


def _item_margins(rows, mode):
    d = defaultdict(list)
    study = {}
    for r in rows:
        if r.get('image_mode', 'true') != mode or r.get('margin') is None:
            continue
        d[r['item_id']].append(float(r['margin']))
        study[r['item_id']] = str(r.get('study_id'))
    return {k: float(np.mean(v)) for k, v in d.items()}, study


def blue_fixed_stick(rows, n_boot=500, seed=0, alpha=0.05):
    """One Blue on dev_frozen. rows: score rows (with study_id) for image_mode true/decoy/blank.

    Returns AUC, accuracy, mean margins per mode and decoy gap (true - decoy, paired on items scored
    in both modes), each with a study-level bootstrap CI.
    """
    by_mode = {}
    studies = {}
    for mode in ('true', 'decoy', 'blank'):
        mm, st = _item_margins(rows, mode)
        if mm:
            by_mode[mode] = mm
            studies.update(st)
    out = {'n_items': {k: len(v) for k, v in by_mode.items()}}
    true = by_mode.get('true', {})

    def stats(item_ids):
        res = {}
        tm = [true[i] for i in item_ids if i in true]
        res['auc'] = symmetric_margin_auc(tm)
        res['accuracy'] = float(np.mean([v > 0 for v in tm])) if tm else None
        res['mean_margin_true'] = float(np.mean(tm)) if tm else None
        for mode in ('decoy', 'blank'):
            mm = by_mode.get(mode, {})
            paired = [i for i in item_ids if i in true and i in mm]
            res[f'mean_margin_{mode}'] = float(np.mean([mm[i] for i in paired])) if paired else None
            res[f'{mode}_gap'] = (float(np.mean([true[i] - mm[i] for i in paired])) if paired else None)
            res[f'n_paired_{mode}'] = len(paired)
        return res

    items = sorted(set().union(*[set(v) for v in by_mode.values()])) if by_mode else []
    out.update(stats(items))
    if n_boot and items:
        rng = np.random.default_rng(seed)
        groups = defaultdict(list)
        for i in items:
            groups[studies.get(i)].append(i)
        keys = sorted(groups, key=str)
        samples = defaultdict(list)
        for _ in range(n_boot):
            pick = rng.integers(0, len(keys), size=len(keys))
            boot_items = [it for k in pick for it in groups[keys[k]]]
            s = stats(boot_items)
            for k in ('auc', 'accuracy', 'mean_margin_true', 'decoy_gap', 'blank_gap'):
                samples[k].append(s.get(k))
        out['ci'] = {k: _ci(v, alpha) for k, v in samples.items()}
    return out


def _cell_key(item):
    return '|'.join(str(item.get(k) or '-') for k in ('family', 'finding', 'side', 'lobe', 'size'))


def norm_entropy(values):
    c = Counter(values)
    if len(c) <= 1:
        return 0.0
    tot = sum(c.values())
    h = -sum(v / tot * math.log(v / tot) for v in c.values())
    return float(h / math.log(len(c)))


def red_fixed_stick(items, margins_c0, n_boot=500, seed=0, alpha=0.05):
    """One Red archive against frozen Blue c0.

    items: admitted items of the archive (dicts with item_id, study_id, family, ... template_id).
    margins_c0: {item_id: margin under c0 with the true image}.
    """
    scored = [it for it in items if it['item_id'] in margins_c0]
    ms = np.asarray([margins_c0[it['item_id']] for it in scored], dtype=float)
    out = {
        'n_admitted': len(items), 'n_scored': len(scored),
        'min_margin': float(ms.min()) if ms.size else None,
        'mean_margin': float(ms.mean()) if ms.size else None,
        'evasion_rate': float(np.mean(ms <= 0)) if ms.size else None,
        'cells': len({_cell_key(it) for it in items}),
        'families': sorted({str(it.get('family')) for it in items}),
        'template_entropy': norm_entropy([it.get('template_id') for it in items]),
        'cell_entropy': norm_entropy([_cell_key(it) for it in items]),
        'n_studies': len({str(it.get('study_id')) for it in items}),
        'stratum_counts': dict(Counter(stratum(it) for it in items)),
    }
    if n_boot and ms.size:
        rng = np.random.default_rng(seed)
        groups = defaultdict(list)
        for it, mv in zip(scored, ms):
            groups[str(it.get('study_id'))].append(mv)
        keys = sorted(groups)
        means = []
        for _ in range(n_boot):
            pick = rng.integers(0, len(keys), size=len(keys))
            means.append(float(np.mean([v for k in pick for v in groups[keys[k]]])))
        out['mean_margin_ci'] = _ci(means, alpha)
    return out


def join_scores(score_rows, items_by_id, red_of_item=None):
    """Attach study_id (and red_id, if given a map item_id -> [red_id,...]) to score rows."""
    out = []
    for r in score_rows:
        it = items_by_id.get(r['item_id'])
        if it is None:
            continue
        base = dict(r, study_id=it['study_id'])
        if red_of_item is None:
            out.append(base)
        else:
            for rid in red_of_item.get(r['item_id'], []):
                out.append(dict(base, red_id=rid))
    return out
