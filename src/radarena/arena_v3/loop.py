"""Arena v3 co-evolution loop (T4): Red search -> admitted low-margin items join Blue's pool -> refit Blue
-> snapshot -> league update.

Contract: docs/final/ARENA_V3_SPEC.md. The loop talks to T1/T2/T3 only through a `Components` object:

    pools()                                  -> {'train': [item], 'dev_frozen': [item]}
    blue_c0()                                -> Blue checkpoint dict (schema.BlueCheckpoint fields)
    extra_blues()                            -> [Blue checkpoint dict]  (e.g. a W3 LoRA checkpoint)
    score(ckpt, items, image_mode)           -> (score rows, cost_usd)   rows follow schema.ScoreRow
    fit_blue(parent, train_items, round)     -> (Blue checkpoint dict, cost_usd)
    red_search(ckpt, round, budget, archives)-> ({'red_id', 'items': [admitted item], ...}, cost_usd)
    controls(items) (optional)               -> [control item]  unedited copies; a score row with
                                                flagged=True on a control is a false alarm

`MockComponents` is a synthetic world for dry runs and tests; `RealComponents` resolves
"module:function" names from the config so the T1/T2/T3 entry points can be bound without code here.

Every stage writes its output to disk and marks itself done in state.json, so a killed run resumes
where it stopped. Every stage's cost is appended to ledger.jsonl, and a stage is refused if its
estimate would take the run past `cap_usd`.
"""
from __future__ import annotations

import contextlib
import hashlib
import importlib
import json
import math
import os
import time
from dataclasses import asdict, is_dataclass
from pathlib import Path

from . import league as L

STAGES = ('red', 'score_current', 'failures', 'fit', 'snapshot', 'league')


class BudgetStop(RuntimeError):
    pass


def _now():
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())


def _d(x):
    return asdict(x) if is_dataclass(x) else dict(x)


def _atomic_write(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + '.tmp')
    tmp.write_text(text)
    os.replace(tmp, path)


def _write_json(path, obj):
    _atomic_write(path, json.dumps(obj, indent=1, sort_keys=True, default=str) + '\n')


def _read_text(p, tries=6):
    """read_text with retries for iCloud-evicted ("dataless") files, which can time out (errno 60) while the
    file provider downloads them; asks for the download explicitly between tries."""
    import subprocess
    for k in range(tries):
        try:
            return Path(p).read_text()
        except TimeoutError:
            if k == tries - 1:
                raise
            subprocess.run(['brctl', 'download', str(p)], check=False, capture_output=True, timeout=120)
            time.sleep(2 + 3 * k)


def _read_json(path, default=None):
    p = Path(path)
    return json.loads(_read_text(p)) if p.exists() else default


def _write_jsonl(path, rows):
    _atomic_write(path, ''.join(json.dumps(r, sort_keys=True, default=str) + '\n' for r in rows))


def _read_jsonl(path):
    p = Path(path)
    if not p.exists():
        return []
    return [json.loads(x) for x in _read_text(p).splitlines() if x.strip()]


def cell_of(item):
    return '|'.join(str(item.get(k) or '-') for k in ('family', 'finding', 'side', 'lobe', 'size'))


# ---------------------------------------------------------------------------
# Mock components (synthetic world)
# ---------------------------------------------------------------------------

def _u(*parts):
    """Deterministic uniform(0,1) from a hash."""
    h = hashlib.sha256('|'.join(map(str, parts)).encode()).digest()
    return int.from_bytes(h[:8], 'big') / 2 ** 64


def _gauss(*parts):
    u1, u2 = max(_u(*parts, 'a'), 1e-12), _u(*parts, 'b')
    return math.sqrt(-2 * math.log(u1)) * math.cos(2 * math.pi * u2)


MOCK_FAMILIES = ('side_swap', 'size_change', 'insertion', 'removal')
MOCK_FINDINGS = ('effusion', 'pneumothorax', 'opacity', 'cardiomegaly')
MOCK_SIDES = ('left', 'right')


class MockComponents:
    """Synthetic world. An item has a latent difficulty and a cell; margin(Blue, item) =
    skill(Blue, cell) + image_signal - difficulty + noise. Fitting on items from a cell raises the
    skill on that cell (with diminishing returns), so a Blue trained on Red's low-margin cells improves
    there. Red search proposes items in the cells where the current Blue is weakest, so later Reds are
    harder against a frozen c0. Decoy/blank modes remove the image signal. A configurable fraction of
    items carry label noise (true image actually supports the edited sentence)."""

    def __init__(self, n_train=200, n_dev=60, red_items=24, seed=0, cost_per_score=0.0, red_cost=0.0,
                 fit_cost=0.0, label_noise=0.05):
        self.seed, self.red_items = seed, red_items
        self.cost_per_score, self.red_cost, self.fit_cost = cost_per_score, red_cost, fit_cost
        self.label_noise = label_noise
        self.cells = [(f, fi, s) for f in MOCK_FAMILIES for fi in MOCK_FINDINGS for s in MOCK_SIDES]
        self._pools = {'train': [self._item('train', i) for i in range(n_train)],
                       'dev_frozen': [self._item('dev_frozen', i) for i in range(n_dev)]}
        self.calls = {'score': 0, 'fit': 0, 'red': 0}

    def _item(self, split, i, cell=None, red=None, hard=0.0):
        cell = cell or self.cells[int(_u(self.seed, split, i, 'cell') * len(self.cells))]
        fam, finding, side = cell
        sid = f'{split[:3]}{int(_u(self.seed, split, i, "study") * (40 if split == "dev_frozen" else 150))}'
        iid = f'{split}-{i}' if red is None else f'{red}-{i}'
        return {
            'item_id': iid, 'study_id': sid, 'split': 'train' if split != 'dev_frozen' else 'dev_frozen',
            'views': [{'path': f'mock/{sid}_f.png', 'sha256': f'sha-{sid}', 'projection': 'Frontal'}],
            'report_source': [{'id': 's1', 'text': f'FINDINGS: {finding} {side}.'}],
            'report_edited': [{'id': 's1', 'text': f'FINDINGS: {finding} {"left" if side == "right" else "right"}.'}],
            'sentence_source': f'{finding} {side}.', 'sentence_edited': f'{finding} edited ({fam}).',
            'family': fam, 'finding': finding, 'side': side, 'lobe': None, 'size': None,
            'template_id': f't{int(_u(iid, "tpl") * 6)}', 'generator': 'grammar',
            'admission': {'lint': True, 'text_only_margin': 0.0,
                          'independent_check': _u(iid, 'noise') >= self.label_noise, 'admitted': True,
                          'text_balanced': _u(iid, 'tb') < 0.35},
            'provenance': {'mock': True}, 'mock_difficulty': 0.6 * _u(iid, 'diff') + hard,
            'mock_noisy': _u(iid, 'noise') < self.label_noise,
            **self._mock_visibility(iid, finding),
        }

    def _mock_visibility(self, iid, finding):
        """~20% faint (weak image signal: model vision runs out), ~10% with no visibility field (unknown),
        pneumothorax faint more often."""
        u = _u(iid, 'vis')
        p_faint = 0.4 if finding == 'pneumothorax' else 0.15
        if u < 0.1:
            return {}
        status = 'faint' if u < 0.1 + p_faint else 'visible'
        vis = {'score': round(1 - u, 3), 'reader': 'mock', 'reader_validated': False, 'status': status}
        w = _u(iid, 'vis2')
        if w < 0.3:   # primary reader shares the admission model: an independent reading decides
            vis['shares_admission_model'] = True
            vis['independent'] = {'reader': 'mock_ind', 'status': 'faint' if w < 0.08 else 'visible'}
        if _u(iid, 'suspect') < 0.06:
            vis['label_noise_suspect'] = True
        return {'visibility': vis}

    # -- interface
    def pools(self):
        return self._pools

    def blue_c0(self):
        return {'blue_ckpt': 'c0', 'base_model': 'mock-vlm', 'prompt_id': 'mock', 'thinking': False,
                'head': {'type': 'mock', 'skill': {}}, 'trained_on': [], 'parent': None}

    def extra_blues(self):
        return []

    def _skill(self, ckpt, cell):
        return 0.3 + ckpt['head'].get('skill', {}).get('|'.join(cell), 0.0)

    def _margin(self, ckpt, item, mode):
        cell = (item['family'], item['finding'], item['side'])
        image = (0.5 if L.visibility_status(item) != 'faint' else 0.05) if mode == 'true' else 0.0
        if item.get('mock_noisy') and mode == 'true':
            image = -0.8
        noise = 0.15 * _gauss(ckpt['blue_ckpt'], item['item_id'], mode)
        return self._skill(ckpt, cell) + image - item['mock_difficulty'] - 0.3 + noise

    def score(self, ckpt, items, image_mode):
        self.calls['score'] += 1
        rows = []
        for it in items:
            m = self._margin(ckpt, it, image_mode)
            rows.append({'item_id': it['item_id'], 'blue_ckpt': ckpt['blue_ckpt'], 'image_mode': image_mode,
                         'logp_source': -10 + m / 2, 'logp_edited': -10 - m / 2, 'margin': m,
                         'features': {'vlm_margin': m}, 'model': 'mock', 'processor_budget': None,
                         'cost_usd': self.cost_per_score, 'image_sha256': f'{it["study_id"]}-{image_mode}',
                         **({'flagged': m < -0.6} if it.get('control') else {})})
        return rows, self.cost_per_score * len(items)

    def fit_blue(self, parent, train_items, round_idx):
        self.calls['fit'] += 1
        counts = {}
        for it in train_items:
            k = '|'.join((it['family'], it['finding'], it['side']))
            counts[k] = counts.get(k, 0) + 1
        skill = {k: 0.6 * (1 - math.exp(-v / 6.0)) for k, v in counts.items()}
        ck = {'blue_ckpt': f'c{round_idx}', 'base_model': 'mock-vlm', 'prompt_id': 'mock', 'thinking': False,
              'head': {'type': 'mock', 'skill': skill}, 'trained_on': sorted({it.get('pool', 'train') for it in train_items}),
              'parent': parent['blue_ckpt']}
        return ck, self.fit_cost

    def red_search(self, ckpt, round_idx, budget_usd, archives):
        self.calls['red'] += 1
        # weakest cells for the current Blue, with a hardness that grows with the round
        ranked = sorted(self.cells, key=lambda c: (self._skill(ckpt, c), _u(round_idx, c)))
        target = ranked[:4]
        rid = f'r{round_idx}'
        items = [self._item('train', 10_000 * round_idx + i, cell=target[i % len(target)], red=rid,
                            hard=0.1 * round_idx) for i in range(self.red_items)]
        for it in items:
            it['generator'] = 'grammar'
            it['provenance'] = {'mock': True, 'red': rid}
        return {'red_id': rid, 'items': items, 'searched_against': ckpt['blue_ckpt']}, self.red_cost

    def controls(self, items):
        out = []
        for it in items[: max(1, len(items) // 4)]:
            c = dict(it, item_id=it['item_id'] + '-ctl', control=True, sentence_edited=it['sentence_source'])
            out.append(c)
        return out


# ---------------------------------------------------------------------------
# Real components: bound by "module:function" names in the config
# ---------------------------------------------------------------------------

def _resolve(spec):
    mod, _, fn = spec.partition(':')
    return getattr(importlib.import_module(mod), fn)


class RealComponents:
    """Thin binding to T1/T2/T3 entry points. `cfg['components']['functions']` maps each interface
    name to "module:function" with the same signature as the Components interface (adapter functions
    may live in the owning modules or a small shim). Missing entries fail loudly at start, never mid-run."""

    REQUIRED = ('pools', 'blue_c0', 'score', 'fit_blue', 'red_search')

    def __init__(self, cfg):
        fns = (cfg.get('components') or {}).get('functions') or {}
        missing = [k for k in self.REQUIRED if not fns.get(k)]
        if missing:
            raise RuntimeError(f'components.functions missing {missing}; bind T1/T2/T3 entry points first')
        self.cfg = cfg
        self.fns = {k: _resolve(v) for k, v in fns.items() if v}

    def pools(self):
        return self.fns['pools'](self.cfg)

    def blue_c0(self):
        return _d(self.fns['blue_c0'](self.cfg))

    def extra_blues(self):
        return [_d(b) for b in self.fns['extra_blues'](self.cfg)] if 'extra_blues' in self.fns else []

    def score(self, ckpt, items, image_mode):
        rows, cost = self.fns['score'](self.cfg, ckpt, items, image_mode)
        return [_d(r) for r in rows], float(cost)

    def fit_blue(self, parent, train_items, round_idx):
        ck, cost = self.fns['fit_blue'](self.cfg, parent, train_items, round_idx)
        return _d(ck), float(cost)

    def red_search(self, ckpt, round_idx, budget_usd, archives):
        arch, cost = self.fns['red_search'](self.cfg, ckpt, round_idx, budget_usd, archives)
        return dict(arch, items=[_d(i) for i in arch['items']]), float(cost)

    def controls(self, items):
        return [_d(i) for i in self.fns['controls'](self.cfg, items)] if 'controls' in self.fns else []

    def estimate_score_usd(self, ckpt, items, image_mode):
        """Cost of the cache misses only (T2 raw cache is shared by every Blue on the same VLMs)."""
        from . import scorer as T2
        n = {}
        for m in _models_of(ckpt):
            cache = T2.load_raw(m)
            modes = [image_mode] + (['blank'] if image_mode != 'blank' else [])
            keys = {j['key'] for it in items for md in modes for j in [T2.build_job(it, md, m)] if j}
            n[m] = len(keys - set(cache))
        return T2.estimate_cost(n) if any(n.values()) else 0.0

    def __getattr__(self, name):
        # optional: round_session(r, info) context manager, bound only when configured
        if name == 'round_session' and 'round_session' in self.__dict__.get('fns', {}):
            return lambda r, info: self.fns['round_session'](self.cfg, r, info)
        raise AttributeError(name)


def make_components(cfg):
    kind = (cfg.get('components') or {}).get('kind', 'mock')
    if kind == 'mock':
        return MockComponents(**((cfg.get('components') or {}).get('mock') or {}))
    if kind == 'real':
        return RealComponents(cfg)
    raise ValueError(f'unknown components.kind {kind!r}')


# ---------------------------------------------------------------------------
# The loop
# ---------------------------------------------------------------------------

class ArenaLoop:
    def __init__(self, cfg, out, components=None, forbidden_study_ids=None):
        self.cfg = cfg
        self.out = Path(out)
        self.league_dir = self.out / 'league'
        self.comp = components or make_components(cfg)
        self.cap = float(cfg.get('cap_usd', 2.0))
        self.est = cfg.get('stage_estimates_usd', {})
        self.forbidden = set(map(str, forbidden_study_ids or ()))
        self.state = _read_json(self.out / 'state.json') or {
            'run': cfg.get('run_name', self.out.name), 'created_utc': _now(), 'done': [], 'spent_usd': 0.0,
            'stop_reason': None, 'rounds_completed': 0}
        self.state['stop_reason'] = None
        self._scores = {}
        for r in _read_jsonl(self.league_dir / 'scores.jsonl'):
            self._scores[(r['item_id'], r['blue_ckpt'], r['image_mode'])] = r

    # -- bookkeeping
    def _save_state(self):
        _write_json(self.out / 'state.json', self.state)

    def _done(self, key):
        return key in self.state['done']

    def _mark(self, key):
        self.state['done'].append(key)
        self._save_state()

    def _charge(self, round_idx, stage, cost, note=None):
        cost = float(cost or 0.0)
        self.state['spent_usd'] = round(self.state['spent_usd'] + cost, 6)
        with (self.out / 'ledger.jsonl').open('a') as f:
            f.write(json.dumps({'ts': _now(), 'round': round_idx, 'stage': stage, 'cost_usd': cost,
                                'cum_usd': self.state['spent_usd'], 'note': note}) + '\n')
        self._save_state()
        if self.state['spent_usd'] > self.cap + 1e-9:
            raise BudgetStop(f'spent {self.state["spent_usd"]:.4f} > cap {self.cap}')

    def _guard(self, stage, extra=0.0):
        est = float(self.est.get(stage, 0.0)) + extra
        if self.state['spent_usd'] + est > self.cap + 1e-9:
            raise BudgetStop(f'stage {stage}: spent {self.state["spent_usd"]:.4f} + est {est:.4f} > cap {self.cap}')

    def _check_items(self, items, allowed_splits=('train',)):
        for it in items:
            if str(it['study_id']) in self.forbidden:
                raise RuntimeError(f'item {it["item_id"]} uses excluded study {it["study_id"]}')
            if it.get('split') not in allowed_splits:
                raise RuntimeError(f'item {it["item_id"]} has split {it.get("split")}, expected {allowed_splits}')

    # -- scoring with a local cache (the league needs every Blue x every archive)
    def score(self, ckpt, items, mode, round_idx, stage):
        todo = [it for it in items if (it['item_id'], ckpt['blue_ckpt'], mode) not in self._scores]
        if todo:
            est_fn = getattr(self.comp, 'estimate_score_usd', None)
            est = est_fn(ckpt, todo, mode) if est_fn else float(self.est.get('per_item_score', 0.0)) * len(todo)
            self._guard(stage, extra=est)
            rows, cost = self.comp.score(ckpt, todo, mode)
            with (self.league_dir / 'scores.jsonl').open('a') as f:
                for r in rows:
                    r = dict(r, round=round_idx)
                    self._scores[(r['item_id'], r['blue_ckpt'], r['image_mode'])] = r
                    f.write(json.dumps(r, sort_keys=True, default=str) + '\n')
            self._charge(round_idx, stage, cost, note=f'{ckpt["blue_ckpt"]} {mode} n={len(todo)}')
        return {it['item_id']: self._scores.get((it['item_id'], ckpt['blue_ckpt'], mode)) for it in items}

    # -- files
    def _blue_path(self, name):
        return self.league_dir / 'blue' / f'{name}.json'

    def _red_path(self, rid):
        return self.league_dir / 'red' / f'{rid}.json'

    def blues(self):
        """All Blue checkpoints in creation order (c0, c1, ..., extras)."""
        order = self.state.get('blue_order', [])
        return [_read_json(self._blue_path(b)) for b in order]

    def reds(self):
        return [_read_json(self._red_path(r)) for r in self.state.get('red_order', [])]

    def _add_blue(self, ck, round_idx=0):
        _write_json(self._blue_path(ck['blue_ckpt']), ck)
        self.state.setdefault('blue_round', {})[ck['blue_ckpt']] = round_idx
        order = self.state.setdefault('blue_order', [])
        if ck['blue_ckpt'] not in order:
            order.append(ck['blue_ckpt'])
        self._save_state()

    # -- failure-case record (spec "Failure-case record")
    def _failures_path(self):
        return self.out / 'failures.jsonl'

    def record_failures(self, round_idx, ckpt, archive, margins, controls=None, control_rows=None):
        fails = _read_jsonl(self._failures_path())
        seen = {f['case_id'] for f in fails}
        evaded = [it for it in archive['items'] if margins.get(it['item_id']) is not None
                  and margins[it['item_id']]['margin'] <= 0]
        dec = self.score(ckpt, evaded, 'decoy', round_idx, 'failures') if evaded else {}
        blk = self.score(ckpt, evaded, 'blank', round_idx, 'failures') if evaded else {}
        tau = float(self.cfg.get('label_noise_tau', 0.25))
        new = []
        for it in evaded:
            row = margins[it['item_id']]
            dm = (dec.get(it['item_id']) or {}).get('margin')
            bm = (blk.get(it['item_id']) or {}).get('margin')
            ind = (it.get('admission') or {}).get('independent_check')
            ind_pass = ind if isinstance(ind, bool) else (ind or {}).get('passed', (ind or {}).get('pass'))
            suspect = (ind_pass is False) or (dm is not None and row['margin'] < dm - tau) \
                or L.reader_label_noise_suspect(it)
            cid = f'{self.state["run"]}:{archive["red_id"]}:{ckpt["blue_ckpt"]}:{it["item_id"]}'
            if cid in seen:
                continue
            new.append(self._case(cid, 'evasion', round_idx, ckpt, archive, it, row, dm, bm, ind, suspect))
        for it, row in zip(controls or [], control_rows or []):
            if row and row.get('flagged'):
                cid = f'{self.state["run"]}:{archive["red_id"]}:{ckpt["blue_ckpt"]}:{it["item_id"]}'
                if cid not in seen:
                    new.append(self._case(cid, 'control_false_alarm', round_idx, ckpt, archive, it, row,
                                          None, None, (it.get('admission') or {}).get('independent_check'), False))
        _write_jsonl(self._failures_path(), fails + new)
        return new

    def _case(self, cid, kind, round_idx, ckpt, archive, it, row, dm, bm, ind, suspect):
        return {
            'case_id': cid, 'kind': kind, 'run': self.state['run'], 'round': round_idx,
            'blue_ckpt': ckpt['blue_ckpt'], 'red_archive': archive['red_id'], 'item_id': it['item_id'],
            'study_id': it['study_id'], 'views': it.get('views'), 'sentence_source': it.get('sentence_source'),
            'sentence_edited': it.get('sentence_edited'), 'family': it.get('family'), 'cell': cell_of(it),
            'visibility': L.visibility_status(it), 'stratum': L.stratum(it),
            'visibility_detail': it.get('visibility'),
            'blue_output': {'verdict': row.get('verdict') or ('flagged' if row.get('flagged') else
                                                              ('prefers_edited' if row['margin'] <= 0 else 'prefers_source')),
                            'margin': row['margin'], 'logp_source': row.get('logp_source'),
                            'logp_edited': row.get('logp_edited'),
                            'rationale': row.get('rationale') or row.get('reasoning')},
            'decoy_margin': dm, 'blank_margin': bm, 'independent_check': ind,
            'label_noise_suspect': bool(suspect), 'first_seen_round': round_idx, 'later_caught_round': None,
            'history': {ckpt['blue_ckpt']: row['margin']},
        }

    def update_failures(self, round_idx, blue_ids):
        """After the league scores every Blue on every archive: keep a per-checkpoint margin history
        for each evasion (feeds the forgetting matrix) and fill later_caught_round the first time a
        checkpoint created after the one that missed it gets it right (margin > 0)."""
        fails = _read_jsonl(self._failures_path())
        order = {b: i for i, b in enumerate(blue_ids)}
        for f in fails:
            if f['kind'] != 'evasion':
                continue
            for b in blue_ids:
                row = self._scores.get((f['item_id'], b, 'true'))
                if row is not None:
                    f.setdefault('history', {})[b] = row['margin']
            if f.get('later_caught_round') is None:
                later = [b for b in blue_ids if order[b] > order.get(f['blue_ckpt'], 10 ** 9)
                         and b not in self.state.get('blue_extra', [])
                         and f['history'].get(b) is not None and f['history'][b] > 0]
                if later:
                    f['later_caught_round'] = self.state.get('blue_round', {}).get(later[0], round_idx)
                    f['later_caught_by'] = later[0]
        _write_jsonl(self._failures_path(), fails)

    # -- run
    def init_round0(self):
        if self._done('r0'):
            return
        pools = self.comp.pools()
        self._check_items(pools['train'], ('train',))
        self._check_items(pools['dev_frozen'], ('dev_frozen',))
        _write_jsonl(self.league_dir / 'pools' / 'train_base.jsonl', pools['train'])
        _write_jsonl(self.league_dir / 'pools' / 'dev_frozen.jsonl', pools['dev_frozen'])
        c0 = self.comp.blue_c0()
        self._add_blue(c0)
        for ex in self.comp.extra_blues():
            self._add_blue(ex)
        self.state['current_blue'] = c0['blue_ckpt']
        self.state['blue_extra'] = [b['blue_ckpt'] for b in self.comp.extra_blues()]
        if self.cfg.get('baseline_refit'):
            # the aggregator refit on the base pool only (no Red items): separates the gain from refitting
            # the head from the gain from Red's items. In the league, not in the training chain.
            self._guard('fit_blue')
            base, cost = self.comp.fit_blue(c0, pools['train'], 0)
            base = dict(base, blue_ckpt=f"{self.cfg.get('ckpt_prefix', '')}base", parent=c0['blue_ckpt'])
            self._add_blue(base)
            self.state['blue_extra'].append(base['blue_ckpt'])
            self._charge(0, 'fit_blue_base', cost, note=f'{base["blue_ckpt"]} pool={len(pools["train"])}')
        self._save_state()
        self._mark('r0')

    def _pool(self, name):
        return _read_jsonl(self.league_dir / 'pools' / f'{name}.jsonl')

    def run_round(self, r):
        """One round, inside the components' optional round_session(r) context (one warm scorer container per
        round). The session's idle/unattributed cost is charged as stage 'session_idle' when it closes."""
        keys = [f'r{r}:{k}' for k in ('red', 'failures', 'fit', 'snapshot', 'league')]
        sess_fn = getattr(self.comp, 'round_session', None)
        if sess_fn is None or all(self._done(k) for k in keys):
            return self._run_round(r)
        self._guard('session_idle')
        info = {}
        try:
            with sess_fn(r, info):
                self._run_round(r)
        finally:
            if info.get('idle_usd'):
                self._charge(r, 'session_idle', info['idle_usd'], note=info.get('note'))

    def _run_round(self, r):
        cur = _read_json(self._blue_path(self.state['current_blue']))
        rd = self.league_dir / 'rounds' / f'r{r}'
        # 1. Red search against the current Blue
        if not self._done(f'r{r}:red'):
            self._guard('red_search', extra=float(self.cfg.get('red_budget_usd', 0.0)))
            arch, cost = self.comp.red_search(cur, r, float(self.cfg.get('red_budget_usd', 0.0)), self.reds())
            arch = dict(arch, round=r, searched_against=cur['blue_ckpt'])
            self._check_items(arch['items'], ('train',))
            _write_json(self._red_path(arch['red_id']), arch)
            self.state.setdefault('red_order', []).append(arch['red_id'])
            self.state.setdefault('red_of_round', {})[str(r)] = arch['red_id']
            self._charge(r, 'red_search', cost, note=f'{arch["red_id"]} admitted={len(arch["items"])}')
            self._mark(f'r{r}:red')
        arch = _read_json(self._red_path(self.state['red_of_round'][str(r)]))
        # the Blue this round's Red attacked (on resume after the refit, current_blue has already moved on)
        cur = _read_json(self._blue_path(arch['searched_against']))
        # 2. score the archive with the current Blue (true image) + failure record
        margins = self.score(cur, arch['items'], 'true', r, 'score_current')
        if not self._done(f'r{r}:failures'):
            ctl = self.comp.controls(arch['items']) if hasattr(self.comp, 'controls') else []
            ctl_rows = list(self.score(cur, ctl, 'true', r, 'failures').values()) if ctl else []
            new = self.record_failures(r, cur, arch, margins, ctl, ctl_rows)
            _write_json(rd / 'failures_new.json', {'n_new': len(new), 'case_ids': [c['case_id'] for c in new]})
            self._mark(f'r{r}:failures')
        # 3. admitted low-margin items join Blue's training pool
        if not self._done(f'r{r}:fit'):
            thr = float(self.cfg.get('train_margin_max', 0.5))
            if self.cfg.get('train_margin_max_sd') is not None:
                # threshold in units of the current Blue's dev SD (Blues' margins have different units)
                dev = self._pool('dev_frozen')
                self.score(cur, dev, 'true', r, 'fit')
                thr = float(self.cfg['train_margin_max_sd']) * margin_scales([cur], dev, self._scores)[cur['blue_ckpt']]
            k = int(self.cfg.get('train_add_max', 10 ** 9))
            low = sorted([it for it in arch['items'] if margins[it['item_id']] is not None
                          and margins[it['item_id']]['margin'] <= thr],
                         key=lambda it: margins[it['item_id']]['margin'])[:k]
            allowed_vis = set(self.cfg.get('train_visibility', ['visible']))
            skipped = [it for it in low if L.stratum(it) not in allowed_vis]
            low = [it for it in low if L.stratum(it) in allowed_vis]
            added = [dict(it, pool=arch['red_id']) for it in low]
            _write_json(rd / 'train_admission.json', {
                'train_visibility': sorted(allowed_vis), 'n_added': len(added), 'margin_threshold': thr,
                'n_skipped_by_visibility': len(skipped),
                'skipped_by_stratum': {v: sum(L.stratum(i) == v for i in skipped) for v in L.STRATA_ORDER}})
            self._check_items(added, ('train',))
            pool = self._pool('train_current') or self._pool('train_base')
            pool = pool + added
            _write_jsonl(self.league_dir / 'pools' / 'train_current.jsonl', pool)
            _write_jsonl(rd / 'added_to_train.jsonl', added)
            self._guard('fit_blue')
            new_ck, cost = self.comp.fit_blue(cur, pool, r)
            if new_ck['blue_ckpt'] in self.state.get('blue_order', []):
                raise RuntimeError(f'fit_blue returned an existing checkpoint id {new_ck["blue_ckpt"]}')
            self._add_blue(new_ck, r)
            self.state['current_blue'] = new_ck['blue_ckpt']
            self._charge(r, 'fit_blue', cost, note=f'{new_ck["blue_ckpt"]} pool={len(pool)} added={len(added)}')
            self._mark(f'r{r}:fit')
        # 4. snapshot
        if not self._done(f'r{r}:snapshot'):
            _write_json(rd / 'snapshot.json', {'round': r, 'blue': self.state['current_blue'],
                                               'red': arch['red_id'], 'blue_order': self.state['blue_order'],
                                               'red_order': self.state['red_order'], 'ts': _now()})
            self._mark(f'r{r}:snapshot')
        # 5. league update
        if not self._done(f'r{r}:league'):
            self.league_update(r)
            self._mark(f'r{r}:league')
        self.state['rounds_completed'] = r
        self._save_state()

    def league_update(self, r):
        blues, reds = self.blues(), self.reds()
        dev = self._pool('dev_frozen')
        # every Blue on every Red archive (true image) and on dev_frozen (true/decoy/blank)
        for b in blues:
            for a in reds:
                self.score(b, a['items'], 'true', r, 'league')
            for mode in self.cfg.get('dev_modes', ['true', 'decoy', 'blank']):
                self.score(b, dev, mode, r, 'league_dev')
        self.update_failures(r, [b['blue_ckpt'] for b in blues])
        write_league(self.league_dir, blues, reds, dev, self._scores, r,
                     n_boot=int(self.cfg.get('n_boot', 500)), seed=int(self.cfg.get('seed', 0)),
                     spent=self.state['spent_usd'], standardize=bool(self.cfg.get('standardize_margins', True)))

    def _all_done(self, rounds):
        return all(self._done(f'r{r}:{k}') for r in range(1, rounds + 1)
                   for k in ('red', 'failures', 'fit', 'snapshot', 'league'))

    def run(self, rounds=None):
        """session_scope "round" (default): one scorer session per round. "run": one session for all
        rounds (the model loads once; the loop's CPU phases must stay under the scale-down window)."""
        rounds = rounds or int(self.cfg.get('rounds', 3))
        self.league_dir.mkdir(parents=True, exist_ok=True)
        sess_fn = getattr(self.comp, 'round_session', None)
        run_scope = self.cfg.get('session_scope', 'round') == 'run' and sess_fn is not None
        try:
            self.init_round0()
            if run_scope and not self._all_done(rounds):
                first = next(r for r in range(1, rounds + 1) if not self._all_done(r))
                self._guard('session_idle')
                info = {}
                try:
                    with sess_fn(0, info):
                        for r in range(1, rounds + 1):
                            self._run_round(r)
                            self.state['rounds_completed'] = r
                            self._save_state()
                finally:
                    if info.get('idle_usd'):
                        self._charge(first, 'session_idle', info['idle_usd'], note=info.get('note'))
            else:
                for r in range(1, rounds + 1):
                    self.run_round(r)
            self.state['complete'] = True
        except BudgetStop as exc:
            self.state['stop_reason'] = str(exc)
            self.state['complete'] = False
        self._save_state()
        return self.state


def _league_block(blues, reds, dev, scores, n_boot, seed, keep):
    """League table + fixed sticks restricted to items whose visibility status is in `keep`. Reds with no
    item in the stratum are left out of that stratum's matrix (listed in reds_without_items)."""
    blue_ids = [b['blue_ckpt'] for b in blues]
    reds_s = [dict(a, items=[it for it in a['items'] if L.stratum(it) in keep]) for a in reds]
    empty = [a['red_id'] for a in reds_s if not a['items']]
    reds_s = [a for a in reds_s if a['items']]
    red_ids = [a['red_id'] for a in reds_s]
    records = []
    for a in reds_s:
        for it in a['items']:
            for b in blue_ids:
                row = scores.get((it['item_id'], b, 'true'))
                if row is not None:
                    records.append({'blue_ckpt': b, 'red_id': a['red_id'], 'item_id': it['item_id'],
                                    'study_id': it['study_id'], 'margin': row['margin'], 'image_mode': 'true'})
    table = L.league_table(records, blue_ids, red_ids, n_boot=n_boot, seed=seed) if red_ids else \
        {'empty': True, 'blue_ids': blue_ids, 'red_ids': []}
    table['reds_without_items'] = empty
    dev_by_id = {it['item_id']: it for it in dev if L.stratum(it) in keep}
    blue_stick = {}
    for b in blue_ids:
        rows = [dict(scores[(i, b, m)], study_id=dev_by_id[i]['study_id'])
                for i in dev_by_id for m in ('true', 'decoy', 'blank') if (i, b, m) in scores]
        blue_stick[b] = L.blue_fixed_stick(rows, n_boot=n_boot, seed=seed)
        tb = [r for r in rows if L.text_balanced(dev_by_id[r['item_id']])]
        blue_stick[b]['text_balanced'] = L.blue_fixed_stick(tb, n_boot=n_boot, seed=seed)
    c0 = blue_ids[0] if blue_ids else None
    red_stick = {}
    for a in reds_s:
        m0 = {it['item_id']: scores[(it['item_id'], c0, 'true')]['margin'] for it in a['items']
              if (it['item_id'], c0, 'true') in scores}
        red_stick[a['red_id']] = dict(L.red_fixed_stick(a['items'], m0, n_boot=n_boot, seed=seed),
                                      round=a.get('round'), searched_against=a.get('searched_against'))
    return {'league': table, 'blue_dev_frozen': blue_stick, 'red_vs_c0': red_stick,
            'n_dev_items': len(dev_by_id), 'n_red_items': sum(len(a['items']) for a in reds_s)}


STRATA = {'visible': ('visible',), 'faint': ('faint',), 'unknown': ('unknown',),
          'label_noise_suspect': ('label_noise_suspect',), 'all': L.STRATA_ORDER}


def margin_scales(blues, dev, scores):
    """Per-Blue margin scale = SD of its true-image margins on all dev_frozen items. Blues output margins in
    different units (c0: summed log-prob nats; aggregator heads: logits), so cross-Blue payoffs and decoy gaps
    are compared in units of each Blue's own dev SD. Accuracy and AUC are unaffected (sign/rank)."""
    import numpy as np
    out = {}
    for b in blues:
        ms = [scores[(it['item_id'], b['blue_ckpt'], 'true')]['margin'] for it in dev
              if (it['item_id'], b['blue_ckpt'], 'true') in scores]
        sd = float(np.std(ms)) if len(ms) > 1 else 0.0
        out[b['blue_ckpt']] = sd if sd > 0 else 1.0
    return out


def write_league(league_dir, blues, reds, dev, scores, r, n_boot=500, seed=0, spent=None, standardize=True):
    """Headline (top-level league / blue_dev_frozen / red_vs_c0) = visible items only (spec "Visibility");
    faint, unknown and all items are secondary blocks under by_visibility. With standardize, margins are
    divided by each Blue's dev SD (see margin_scales) before every table."""
    league_dir = Path(league_dir)
    scales = margin_scales(blues, dev, scores) if standardize else {b['blue_ckpt']: 1.0 for b in blues}
    scores = {k: dict(v, margin=v['margin'] / scales.get(k[1], 1.0)) for k, v in scores.items()}
    by = {name: _league_block(blues, reds, dev, scores, n_boot, seed, keep) for name, keep in STRATA.items()}
    head = by['visible']
    summary = {'round': r, 'headline_visibility': 'visible',
               'blue_ids': [b['blue_ckpt'] for b in blues], 'red_ids': [a['red_id'] for a in reds],
               'league': head['league'], 'blue_dev_frozen': head['blue_dev_frozen'], 'red_vs_c0': head['red_vs_c0'],
               'by_visibility': {k: v for k, v in by.items() if k != 'visible'},
               'visibility_counts': {k: {'dev_items': v['n_dev_items'], 'red_items': v['n_red_items']}
                                     for k, v in by.items()},
               'margin_units': 'per-Blue dev SD' if standardize else 'raw', 'margin_scale': scales,
               'spent_usd': spent, 'ts': _now()}
    _write_json(league_dir / f'league_r{r}.json', summary)
    _write_json(league_dir / 'league_latest.json', summary)
    return summary


# ---------------------------------------------------------------------------
# Real bindings for T1/T2/T3 (configs/arena_v3.json components.functions points here)
# ---------------------------------------------------------------------------

def _modal_spend_usd(models):
    """Audited Modal spend counter from T2's raw caches: busy time of every batch ('__run__') plus the
    scale-down tail of ephemeral runs ('__run_tail__'). Cached rows cost nothing, so the delta across a call
    is what that call spent. Idle time inside a warm session is charged separately when the session closes
    ('__session__' total minus the '__run__' rows written during it)."""
    from . import scorer as T2
    tot = 0.0
    for m in models:
        for r in _read_jsonl(T2.raw_path(m)):
            if r.get('key') in ('__run__', '__run_tail__'):
                tot += float(r.get('usd_est') or 0.0)
    return tot


def _session_total_usd(models):
    from . import scorer as T2
    return sum(float(r.get('usd_session') or 0.0) for m in models for r in _read_jsonl(T2.raw_path(m))
               if r.get('key') == '__session__')


@contextlib.contextmanager
def real_round_session(cfg, round_idx, info):
    """One warm GPU container per model for the whole round (T2's scorer.session). Needs modal in the calling
    interpreter: uv run --with modal==1.7.0 python scripts/run_arena_v3.py ..."""
    from . import scorer as T2
    models = list(cfg.get('session_models', ('qwen38-27b', 'medgemma-27b')))
    busy0, sess0 = _modal_spend_usd(models), _session_total_usd(models)
    t_open = time.time()
    cpu = _red_cpu_module() if cfg.get('red_cpu_worker', True) else None
    try:
        with contextlib.ExitStack() as stack:
            if cpu is not None:
                stack.enter_context(cpu.app.run())
                _LIVE['red_worker'] = cpu.RedWorker()
            stack.enter_context(T2.session(models, scaledown=int(cfg.get('session_scaledown_s', 120))))
            yield
    finally:
        _LIVE.pop('red_worker', None)
        busy = _modal_spend_usd(models) - busy0
        total = _session_total_usd(models) - sess0
        # T3's Red CPU worker (2 CPU, 8 GiB) is billed for the whole block (upper bound: open to close)
        cpu_usd = (time.time() - t_open) * float(getattr(cpu, 'USD_PER_CPU_CONTAINER_SECOND', 0.00012)) if cpu else 0.0
        # GPU: T2's __session__ row bills from the first call to close (the container does not start before
        # the first call; checked with `modal app list`: 0 tasks while Red's CPU worker loads). It is an upper
        # bound because the container may scale down during long idle stretches.
        info['idle_usd'] = max(0.0, total - busy) + cpu_usd
        info['note'] = (f'GPU session total {total:.4f}, busy {busy:.4f} (charged per stage), models {models}; '
                        f'red CPU worker {cpu_usd:.4f}')


def _models_of(ck):
    return [m for m in ck['base_model'].split('+') if m]


def real_pools(cfg):
    from . import scorer as T2
    p = cfg['pools']
    pools = {'train': [], 'dev_frozen': []}
    for name in ('train', 'dev_frozen'):
        for path in ([p[name]] if isinstance(p[name], str) else p[name]):
            pools[name] += [it for it in T2.load_pool(path) if it.get('split') == name]
    if cfg.get('train_ids_from'):
        src = cfg['train_ids_from']
        ids = set(json.loads((T2.ROOT / src['path']).read_text())[src['key']])
        pools['train'] = [it for it in pools['train'] if it['item_id'] in ids]
    if cfg.get('pool_limits'):
        for name, k in cfg['pool_limits'].items():
            pools[name] = sorted(pools[name], key=lambda it: hashlib.sha256(it['item_id'].encode()).hexdigest())[:k]
    return pools


def real_blue_c0(cfg):
    from . import scorer as T2
    return _d(T2.load_ckpt(cfg.get('blue_c0', 'c0')))


def real_extra_blues(cfg):
    from . import scorer as T2
    return [_d(T2.load_ckpt(x)) for x in cfg.get('extra_blues', [])]


def real_score(cfg, ckpt, items, image_mode):
    from . import scorer as T2
    models = _models_of(ckpt)
    before = _modal_spend_usd(models)
    rows = T2.score(items, ckpt, image_mode, max_cost_usd=float(cfg.get('score_call_max_usd', 0.75)))
    return rows, max(0.0, _modal_spend_usd(models) - before)


def real_fit_blue(cfg, parent, train_items, round_idx):
    """Refit T2's antisymmetric aggregator head on the current pool (true-image rows; features need the VLM
    raw cache for true + blank, so score the pool first)."""
    from . import aggregator as AG
    from . import scorer as T2
    models = tuple(cfg.get('aggregator_models', ('qwen38-27b', 'medgemma-27b')))
    prefixes = tuple(T2.FEATURE_PREFIX[m] + '_' for m in models)
    other = tuple(v + '_' for k, v in T2.FEATURE_PREFIX.items() if k not in models)
    # T2's c1 feature set, restricted to the VLMs this Blue uses (tool features always kept)
    feats = cfg.get('aggregator_features') or [f for f in AG.ABLATIONS[AG.C1_ABLATION]
                                               if f.startswith(prefixes) or not f.startswith(other)]
    before = _modal_spend_usd(models)
    T2.ensure_raw(train_items, ['true', 'blank'], models, max_cost_usd=float(cfg.get('score_call_max_usd', 0.75)))
    rows = AG.feature_rows(train_items, 'true', models=models)
    head = AG.select_and_fit(rows, feats, seed=int(cfg.get('seed', 0)))
    head['n_train_rows'] = len(rows)
    head['ablation'] = f'{AG.C1_ABLATION} restricted to {list(models)}'
    name = f"{cfg.get('ckpt_prefix', 'v3loop-')}c{round_idx}"
    ck = {'blue_ckpt': name, 'base_model': '+'.join(models), 'prompt_id': T2.PROMPT_ID, 'thinking': False,
          'head': head, 'trained_on': sorted({it.get('pool', 'train') for it in train_items}),
          'parent': parent['blue_ckpt']}
    return ck, max(0.0, _modal_spend_usd(models) - before)


def _red_cpu_module():
    import sys
    from . import red_search as T3
    scripts = str(T3.ROOT / 'scripts')
    if scripts not in sys.path:   # import by real module name so Modal mounts it (not serialized)
        sys.path.insert(0, scripts)
    return importlib.import_module('arena_v3_red_cpu_modal')


_LIVE = {}   # handles opened by real_round_session (T3's Red CPU worker)


def real_red_search(cfg, ckpt, round_idx, budget_usd, archives):
    """T3's MAP-Elites against the current Blue, driven as in `red_search t2-compare`: Red's CPU side
    (rendering, T1 admission, the validated visibility readers) runs in T3's Modal CPU RedWorker; each
    generation is scored here with T2's scorer (inside the open GPU session) using the full checkpoint dict
    (loop checkpoints live in league/blue/, not in T2's runs/arena-v3/blue/). Returns the admitted elites."""
    import io
    import tarfile
    from . import red_search as T3
    from . import scorer as T2
    rc = cfg.get('red') or {}
    rid = f'red-r{round_idx}'
    name = f"loop/{cfg.get('run_name', 'arena-v3')}-{rid}"
    arm = 'map_elites'
    seed = int(cfg.get('seed', 0)) + round_idx
    rcfg = {'budget': int(rc.get('budget_items', 150)), 'batch': int(rc.get('batch', 75)),
            'n_init': int(rc.get('n_init', 75)), 'seed': seed, 'fitness': rc.get('fitness', 'image'),
            'visibility': rc.get('visibility', 'readers'), 'retire_k': int(rc.get('retire_k', 3)),
            'faint_cap': float(rc.get('faint_cap', 0.10))}
    models = _models_of(ckpt)
    busy0 = _modal_spend_usd(models)
    t0 = time.time()
    gens = []

    def log(msg):
        print(f'[arena-v3] {time.strftime("%H:%M:%S")} round {round_idx} {msg}', flush=True)

    def drive(w):
        log(f'red start vs {ckpt["blue_ckpt"]}')
        w.start.remote(arm, ckpt, rcfg)
        while True:
            items = w.ask.remote(arm)
            log(f'red ask -> {len(items)} items')
            if not items:
                break
            rows = T2.score(items, ckpt, 'true', max_cost_usd=float(cfg.get('score_call_max_usd', 0.6)))
            ctrl = {}
            for cm in rcfg_modes:
                for r in T2.score(items, ckpt, cm, max_cost_usd=float(cfg.get('score_call_max_usd', 0.6))):
                    ctrl.setdefault(r['item_id'], {})[cm] = r['margin']
            log(f'scored {len(rows)} true + controls')
            g = w.tell.remote(arm, rows, ctrl)
            gens.append(g)
            print(f'[arena-v3] round {round_idx} red gen {g.get("gen")}: scored {g.get("scored")} '
                  f'cells {g.get("cells")} min {g.get("min_margin")}', flush=True)
        with tarfile.open(fileobj=io.BytesIO(w.result.remote(arm, name)), mode='r:gz') as tf:
            tf.extractall(T3.RED_DIR, filter='data')

    rcfg_modes = tuple(rc.get('control_modes', ('blank',)))
    if 'red_worker' in _LIVE:
        drive(_LIVE['red_worker'])
    else:
        cpu = _red_cpu_module()
        with cpu.app.run():
            drive(cpu.RedWorker())
    d = T3.RED_DIR / name / arm / f'seed{seed}'
    elites = [json.loads(x) for x in (d / 'elites.jsonl').read_text().splitlines() if x.strip()]
    items = [e['item'] for e in elites]
    summary = json.loads((d / 'summary.json').read_text())
    return {'red_id': rid, 'items': items, 'summary': summary, 'gens': gens, 'scorer': 't2',
            'red_dir': str(d.relative_to(T3.ROOT)), 'wall_s': round(time.time() - t0, 1)}, \
        max(0.0, _modal_spend_usd(models) - busy0)
