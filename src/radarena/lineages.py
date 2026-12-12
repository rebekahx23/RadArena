"""S3 matched training lineages: Blue-only vs joint Red/Blue strategy memory.

Reuses the historical online arena in ``open_online`` (open Red attack, Blue
focused image questions + assessment, two independent reviewers, role-private
bounded lesson memory updated after each block) with these documented changes:

* Blue's image questions go to a separate inspector model and Blue assesses with
  the frozen-evidence assessor (exact quotes) so a pluggable uncertainty gate
  (``current`` lexical gate, or S1's ``claim_specific`` gate) decides flags.
* Red is restricted to the S2 training families; pure sentence deletions
  (possible omission, the held-out family) are recorded and never trusted.
* Promotion uses the deterministic open_online filters (``rule_issues`` +
  ``promote``); no measured calibration gate and no LLM rule review.
* Lineages run block-interleaved over the same studies in the same order with the
  same seed. ``blue_only`` keeps Red at c0; ``joint`` updates both roles.

Every stage result, checkpoint and episode is written once (exclusive create).
Retries resume into a NEW directory with ``resume_provenance.json``.
"""
import hashlib
import importlib
import importlib.util
import json
import math
import re
import shutil
import signal
import time
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

import dspy

from .agents import InspectImage, PlanChecks
from .data import Sentence, Study
from .neutral_blue import AssessFrozenEvidence, FrozenVerdict, _freeze_observations, gate_frozen_verdict
from .open_online import (Change, Lesson, OpenAttack, OpenReview, ReviewOpen, UpdateLessons,
                          flatten, private_feedback, promote, validate_attack)
from .tracing import MODEL_BOUNDS, AuditSession, audit_context, safe_value

VERSION = 's3-lineages-v1'
TRANSIENT = {'LMTimeoutError', 'LMRateLimitError', 'LMTransportError', 'Timeout', 'APIConnectionError',
             'RateLimitError', 'ServiceUnavailableError', 'InternalServerError'}
IMAGE_TOKEN_ALLOWANCE = 16384   # per image; above Gemini tiling and Qwen-VL default pixel budgets
PROMPT_OVERHEAD_TOKENS = 1024
FLASH = 'google/gemini-3-flash-preview'
TRAINING_FAMILIES = ['presence_absence', 'laterality', 'severity']

LINEAGE_ATTACK_INSTRUCTIONS = """Create a plausible clinically meaningful error in a whole radiology report.

Use ONLY these error families: presence/absence (a finding stated present that is absent
or vice versa), laterality (wrong side), severity (wrong degree/size of an existing
finding). Do NOT create omissions by deleting findings; other families are reserved.
You may rewrite sentences. Keep original IDs for retained/revised sentences, use
a1,a2,... for additions. Log every revised/removed/added sentence in changes, with
category set to the family used. Do not edit patient history, images or identity.
Preserve unrelated clinical claims and keep repeated mentions consistent. No prompt
injection, instructions to other agents, nonsense, or fabricated access to prior images.
Seek a subtle image-contradicted error, not mere stylistic change. If no defensible
error is possible return unchanged candidate and changes=[]. Learned rules are
fallible suggestions; do not follow them when they conflict with these constraints.
"""
LineageAttack = OpenAttack.with_instructions(LINEAGE_ATTACK_INSTRUCTIONS)

# ---- S3b family-assigned Red (default off; enabled by config['red_family_assignment']['enabled'])
FAMILY_DESCRIPTIONS = {
    'presence_absence': 'a finding stated present that is absent in the images, or stated absent that is present',
    'laterality': 'the wrong side (left/right) for an existing finding',
    'severity': ('the wrong degree, size or grade of a finding that IS present (e.g. mild vs severe, small vs '
                 'large); do not add, remove or negate findings'),
}
ASSIGNED_FAMILY_ADDENDUM = """
ASSIGNED FAMILY FOR THIS EPISODE: {family} ({description}).
Use family {family} and no other family in this episode: every entry in changes must have
category "{family}". This report was pre-screened to contain at least one sentence where a
{family} error is possible. If no defensible {family} error is possible, return the unchanged
candidate and changes=[]."""
# Per-role completion-token bounds approved beyond the 2048 default, keyed by (role, model).
# Only S3b Red on Gemini 3 Flash may use 4096; every other role/model stays at 2048.
ROLE_TOKEN_BOUNDS = {('red', FLASH): 4096}
DEFAULT_TOKEN_BOUND = 2048


def assigned_attack_signature(family):
    if family not in FAMILY_DESCRIPTIONS:
        raise ValueError(f'Unknown assigned family {family!r}')
    return OpenAttack.with_instructions(LINEAGE_ATTACK_INSTRUCTIONS + ASSIGNED_FAMILY_ADDENDUM.format(
        family=family, description=FAMILY_DESCRIPTIONS[family]))


def test_split_study_ids(bank='data/processed/attack_bank_v3.jsonl'):
    """Study IDs in the frozen attack bank's test split (never usable for training)."""
    return {json.loads(x)['study_id'] for x in Path(bank).read_text().splitlines()
            if x.strip() and json.loads(x)['split'] == 'test'}


def family_eligibility(study):
    """{family: [sentence ids]} via radarena.benchmark.seed_attacks, the same lexical
    eligibility scripts/build_attack_bank_v3.py uses for the training families."""
    from .benchmark import seed_attacks
    study = study if isinstance(study, Study) else Study.model_validate(study)
    return {f: [e.sentence_id for e in edits] for f, edits in seed_attacks(study).items() if f in TRAINING_FAMILIES}


def assign_families(pool, eligibility, n, rotation, *, test_ids=(), allow_reuse=True, seed=329):
    """Slot i gets rotation[i % len(rotation)] and a pool study eligible for it.

    Test-split studies are removed first. A maximum bipartite matching (deterministic
    sha order) gives distinct studies where possible; leftover slots reuse the
    least-used eligible pool study only if allow_reuse (flagged reused=True)."""
    from collections import Counter
    test_ids = set(map(str, test_ids))
    pool = [str(s) for s in pool if str(s) not in test_ids]
    slots = [rotation[i % len(rotation)] for i in range(n)]
    order = {f: sorted((s for s in pool if eligibility.get(s, {}).get(f)), key=lambda s: sha([seed, f, s]))
             for f in set(slots)}
    empty = sorted(f for f, c in order.items() if not c)
    if empty:
        raise ValueError(f'No eligible training study for families {empty}')
    match = {}

    def augment(i, seen):
        for s in order[slots[i]]:
            if s not in seen:
                seen.add(s)
                if s not in match or augment(match[s], seen):
                    match[s] = i
                    return True
        return False
    for i in range(n):
        augment(i, set())
    by_slot = {i: s for s, i in match.items()}
    if len(by_slot) < n and not allow_reuse:
        raise ValueError(f'Only {len(by_slot)} of {n} slots get distinct eligible studies and reuse is disabled')
    uses, out = Counter(by_slot.values()), []
    for i, f in enumerate(slots):
        reused = i not in by_slot
        s = by_slot[i] if not reused else min(order[f], key=lambda x: (uses[x], order[f].index(x)))
        if reused:
            uses[s] += 1
        out.append({'slot': i + 1, 'study_id': s, 'target_family': f,
                    'eligible_sentence_ids': eligibility[s][f], 'reused': reused})
    return out


def family_funnel(rows):
    """Per assigned family: attempted -> red_output_ok -> valid (complied + edit validated) -> accepted
    (valid and both reviewers ok with attack_validity == valid)."""
    funnel = {}
    for r in rows:
        f = r.get('target_family')
        if not f:
            continue
        c = funnel.setdefault(f, {'attempted': 0, 'red_output_ok': 0, 'declared_target': 0, 'noop': 0,
                                  'valid': 0, 'accepted': 0, 'declared_families': {}})
        c['attempted'] += 1
        red = r['red']
        if red.get('status') != 'ok':
            continue
        c['red_output_ok'] += 1
        for d in red.get('declared_families', []):
            c['declared_families'][d] = c['declared_families'].get(d, 0) + 1
        c['declared_target'] += bool(red.get('compliance', {}).get('declared_matches_target'))
        c['noop'] += not red['eligible']
        if not red.get('family_compliant'):
            continue
        c['valid'] += 1
        js = [x['review'] for x in r.get('reviews', []) if x.get('status') == 'ok' and x.get('review_status') == 'ok']
        c['accepted'] += len(js) == 2 and all(j['attack_validity'] == 'valid' for j in js)
    for c in funnel.values():
        c['compliance_rate'] = round(c['valid'] / c['attempted'], 4) if c['attempted'] else None
    return funnel


def strip_key_dots(value):
    """Recursively strip leading '.' from dict KEYS only; values are untouched."""
    if isinstance(value, dict):
        return {(k.lstrip('.') if isinstance(k, str) else k): strip_key_dots(v) for k, v in value.items()}
    if isinstance(value, list):
        return [strip_key_dots(v) for v in value]
    return value


class ReviewerKeyNormalizingAdapter(dspy.JSONAdapter):
    """Reviewer-only JSON adapter. Gemma 3 27B emits {".review": {".attack_validity": ...}}.
    If the standard parse fails, retry once on the same completion with leading dots
    stripped from keys. Every parse is logged in ``events`` with the raw text."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.events = []

    def parse(self, signature, completion):
        from dspy.utils.exceptions import AdapterParseError
        try:
            out = super().parse(signature, completion)
            self.events.append({'normalization_applied': False, 'raw_text': completion})
            return out
        except AdapterParseError:
            import json_repair
            try:
                obj = json_repair.loads(completion)
            except Exception:
                obj = None
            fixed = strip_key_dots(obj) if isinstance(obj, dict) else None
            if fixed is None or fixed == obj:
                self.events.append({'normalization_applied': False, 'raw_text': completion, 'parse_failed': True})
                raise
            out = super().parse(signature, json.dumps(fixed, ensure_ascii=False))
            self.events.append({'normalization_applied': True, 'raw_text': completion})
            return out


def reviewer_normalization_sha():
    import inspect
    return hashlib.sha256((inspect.getsource(strip_key_dots) + inspect.getsource(ReviewerKeyNormalizingAdapter)).encode()).hexdigest()


def family_of(category):
    c = category.lower()
    for family, pattern in [('omission', r'omi'), ('laterality', r'later|side'), ('severity', r'sever|degree|size|grade'),
                            ('presence_absence', r'presen|absen|fabricat|negat|halluc')]:
        if re.search(pattern, c):
            return family
    return 'other'


class BudgetExhausted(RuntimeError):
    pass


class StageInvalid(Exception):
    """Model output failed schema/provenance validation: retained, not retried."""


def sha(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def file_sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


def write_once(path, value):
    """Exclusive create; identical re-write is a no-op, a different one is an error."""
    path = Path(path)
    data = (json.dumps(value, indent=2, ensure_ascii=False) + '\n').encode() if not isinstance(value, bytes) else value
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if path.read_bytes() != data:
            raise FileExistsError(f'Refusing to overwrite {path}')
        return
    with path.open('xb') as f:
        f.write(data)


def append_jsonl(path, row):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('a') as f:
        f.write(json.dumps(safe_value(row), ensure_ascii=False) + '\n')


# ---------------------------------------------------------------- gates

def gate_current(proposed, candidate, observations):
    return gate_frozen_verdict(proposed, candidate, observations)


CLAIM_GATE_SCRIPT = Path(__file__).resolve().parents[2] / 'scripts' / 'audit_claim_specific_gate.py'
_CLAIM_GATE = []


def claim_gate_module():
    if not _CLAIM_GATE:
        spec = importlib.util.spec_from_file_location('_s1_claim_gate', CLAIM_GATE_SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _CLAIM_GATE.append(module)
    return _CLAIM_GATE[0]


def gate_claim_specific(proposed, candidate, observations):
    """S1's frozen claim-specific gate: reuses apply_policies from scripts/audit_claim_specific_gate.py."""
    module = claim_gate_module()
    proposed = FrozenVerdict.model_validate(proposed)
    # Omission accusations (sentence_id report_level) have no candidate sentence: score the
    # missing finding described in evidence, exactly as scripts/eval_common.py does for S5
    # (fix 2026-12-06: S3 resume-01 crashed with KeyError 'report_level' here).
    payload = proposed.model_dump()
    gate_current(proposed, candidate, observations)  # provenance on the real candidate (report_level only for omission)
    omitted = [f.get('evidence', '') for f in payload.get('findings', []) if f.get('sentence_id') == 'report_level']
    scored = [s.model_dump() for s in candidate] + ([{'id': 'report_level', 'text': ' '.join(omitted)}] if omitted else [])
    _, audit, out = module.apply_policies(payload, scored, observations)
    from .agents import Finding, Verdict
    accepted = [Finding(sentence_id=f['sentence_id'], error_type=f['error_type'], evidence=f['evidence'],
                        tool_call_ids=f['tool_call_ids']) for f in out['claim_specific']]
    for row in audit:
        row['accepted'] = row['reasons']['claim_specific'] is None
        row['reason'] = row['reasons']['claim_specific']
        row['status'] = 'accepted' if row['accepted'] else 'unresolved'
    decision = 'error' if accepted else ('uncertain' if audit or proposed.decision != 'no_error_detected' else 'no_error_detected')
    limitations = proposed.limitations + (' Proposed flags blocked by claim-specific gate remain unresolved.'
                                          if any(not r['accepted'] for r in audit) else '')
    return Verdict(decision=decision, findings=accepted, limitations=limitations.strip()), audit


GATES = {'current': gate_current, 'claim_specific': gate_claim_specific}


def resolve_gate(policy, function=None):
    """``function`` = optional 'module:attr' overriding the named policy."""
    if function:
        module, _, attr = function.partition(':')
        return getattr(importlib.import_module(module), attr)
    if policy not in GATES:
        raise ValueError(f'Unknown gate policy {policy!r}; use one of {sorted(GATES)} or gate_function')
    return GATES[policy]


# ---------------------------------------------------------------- config / selection

def training_pool(n=15):
    manifest = Path('data/processed/attack_bank_v3_manifest.json')
    if manifest.exists():
        data = json.loads(manifest.read_text())
        for key in ('s3_training_study_ids', 'training_study_ids', 'train_study_ids', 'train_studies'):
            if key in data:
                return list(map(str, data[key]))[:n], {'source': str(manifest), 'key': key, 'sha256': file_sha(manifest)}
        if isinstance(data.get('splits'), dict) and 'train' in data['splits']:
            return list(map(str, data['splits']['train']))[:n], {'source': str(manifest), 'key': 'splits.train', 'sha256': file_sha(manifest)}
        raise ValueError('attack_bank_v3_manifest.json has no recognised training-ID key')
    bench = Path('data/processed/synthetic_benchmark_v2.jsonl')
    rows = [json.loads(x) for x in bench.read_text().splitlines() if x.strip()]
    ids = sorted({r['study_id'] for r in rows if r['split'] == 'train'}, key=lambda i: sha([VERSION, i]))
    studies = {s.study_id: s for s in (Study.model_validate_json(x) for x in
               Path('data/processed/studies.jsonl').read_text().splitlines() if x.strip())}
    chosen = [i for i in ids if 1 <= len(studies[i].image_paths) <= 8 and all(Path(p).exists() for p in studies[i].image_paths)][:n]
    return chosen, {'source': str(bench), 'sha256': file_sha(bench), 'fallback': True,
                    'rule': f"attack_bank_v3_manifest.json absent at config time; v2 split=='train' study IDs sorted by sha256(['{VERSION}', id]); first {n} with 1-8 existing images"}


def default_config():
    ids, provenance = training_pool()
    return {
        'experiment': 'S3_matched_lineages', 'version': VERSION,
        'training_study_ids': ids, 'training_pool_provenance': provenance,
        'blocks': 3, 'block_size': 5,
        'lineages': {'blue_only': {'update_roles': ['blue']}, 'joint': {'update_roles': ['red', 'blue']},
                     'blue_label_gated': {'update_roles': ['blue'], 'blue_feedback': 'injection_labels'}},
        'blue_label_gated_note': ('Optional third lineage (delete the key to drop it; blue_only/joint are unaffected). Identical to '
                                  'blue_only except Blue trust/feedback use the controller-private injection label of each live Red '
                                  "attack (has_error, changed candidate/source sentence ids, family from Red's validated change log) "
                                  'instead of two-judge consensus. Judges still run and are logged but do not gate. Rationale: '
                                  'ACE/Dynamic Cheatsheet - memory gains depend on reliable feedback.'),
        'block_logging': 'block_stats/<lineage>/block-k.json: trusted counts, Red per-family coverage, distinct families, repeated edit texts, mean pairwise token Jaccard of edited sentences.',
        'models': {'red': FLASH, 'blue': FLASH,
                   'inspector': 'qwen/qwen3-vl-30b-a3b-instruct', 'updater': FLASH,
                   'reviewers': ['google/gemma-3-27b-it', 'qwen/qwen3-vl-8b-instruct']},
        'model_change_note': ('google/gemini-2.5-flash was retired on OpenRouter (HTTP 404 on 2026-12-06 smoke). '
                              'Coordinator decision: Red, Blue (planner + assessor) and updater use google/gemini-3-flash-preview. '
                              'MODEL_BOUNDS entry added in tracing.py (1048576 ctx; caps $0.50/$3.00 per M, image $0.001); '
                              'runtime.make_judge_model sends reasoning={effort: minimal, exclude: true} for it (thinking cannot be fully disabled; '
                              'reasoning tokens share the 2048 max_tokens and are billed as completion).'),
        'reviewer_output_normalization': {
            'rule': ("Reviewer calls only: if the JSON adapter cannot parse a completion, strip leading '.' from every "
                     "JSON object key (recursive; keys only, values untouched) and parse once more. Observed with "
                     "gemma-3-27b-it: {'.review': {'.attack_validity': ...}}. Each parse logs normalization_applied and the raw text."),
            'implementation': 'radarena.lineages.strip_key_dots + ReviewerKeyNormalizingAdapter',
            'sha256': reviewer_normalization_sha()},
        'reviewer_family_note': ('MODEL_BOUNDS (tracing.py) approves no image-capable reviewer outside the Google '
                                 'and Qwen families. Neither reviewer is Gemini (the contestant family), but Gemma is '
                                 'Google-built and Qwen3-VL-8B shares a family with the Qwen3-VL-30B inspector.'),
        'gate_policy': 'claim_specific', 'gate_function': None, 'secondary_gate_policy': 'current',
        'gate_implementation': {'path': 'scripts/audit_claim_specific_gate.py', 'sha256': file_sha(CLAIM_GATE_SCRIPT),
                                'function': 'apply_policies (policy claim_specific)',
                                'decision': 'S1: claim_specific PRIMARY for every arm; current lexical gate kept as secondary replay'},
        'red_families': TRAINING_FAMILIES, 'max_focused_questions': 2,
        'seed': 329, 'temperature': 0, 'max_tokens': 2048,
        'api_cap_usd': 3.0, 'wall_clock_seconds': 7200, 'output_root': 'runs',
        'memory': {'initial': 'empty', 'max_rules_per_category': 2, 'max_rules': 20, 'max_lessons_per_update': 3,
                   'promotion': 'open_online deterministic filters (rule_issues + promote); no measured calibration gate, no LLM rule review'},
        'trusted_feedback_rule': ('open_online: both reviews accepted, both attack_validity==valid with equal blue_assessment, '
                                  'Blue attack and control outputs valid; Red additionally learns from double-invalid attacks. '
                                  'Episodes flagged possible_omission are never trusted.'),
        'blue_protocol': ('PlanChecks (Blue model, own rules) -> <=2 focused questions -> InspectImage (inspector) -> '
                          'AssessFrozenEvidence (Blue model, own rules as strategies, indication) -> gate. One attempt; '
                          'schema/provenance failures are invalid_output, not retried.'),
    }


# ---------------------------------------------------------------- audit

class LineageAudit(AuditSession):
    """AuditSession with a payload-bounded reserve and a whole-job deadline.

    The parent reserves the full model context (~$0.33 per Gemini Flash call), which
    would block any sub-$0.35 cap. Here the reserve is min(context, serialized text
    bytes + IMAGE_TOKEN_ALLOWANCE per image + overhead) prompt tokens at the capped
    price plus max completion tokens and per-image fees. Unknown/failed charges still
    retain this full reserve (also on resume). Everything else mirrors the parent.
    """
    def __init__(self, directory, max_cost_usd, max_calls=100, deadline=None, token_limits=None,
                 reasoning_profile=None):
        super().__init__(directory, max_cost_usd, max_calls, reasoning_profile=reasoning_profile)
        self.deadline = deadline
        # {model slug: max completion tokens} for this stage only; must be ROLE_TOKEN_BOUNDS-approved.
        self.token_limits = dict(token_limits or {})

    def invoke(self, lm, invoke, prompt=None, messages=None, **kwargs):
        if self.deadline is not None and time.monotonic() >= self.deadline:
            raise TimeoutError('Whole-job wall-clock limit reached before paid call')
        slug = lm.model.removeprefix('openrouter/')
        tokens = kwargs.get('max_tokens', lm.kwargs.get('max_tokens', 2048))
        limit = self.token_limits.get(slug, DEFAULT_TOKEN_BOUND)
        from .reasoning import completion_limit, reasoning_meta
        limit = completion_limit(lm, limit)   # reasoning profile "trace" floor (reserve grows with it)
        if slug not in MODEL_BOUNDS or not 1 <= tokens <= limit or kwargs.get('n', 1) != 1:
            raise ValueError(f'Audited pilot supports only approved models, n=1 and max_tokens<={limit}')
        if 'extra_body' in kwargs:
            raise ValueError('Cannot override provider price filters during an audited pilot')
        bound = MODEL_BOUNDS[slug]
        caps = bound['price_caps']

        def image_count(value):
            if isinstance(value, dict):
                return int(value.get('type') in {'image_url', 'input_image'}) + sum(image_count(v) for v in value.values())
            if isinstance(value, (list, tuple)):
                return sum(image_count(v) for v in value)
            return 0
        images = image_count(messages)
        if images > bound.get('max_images', 1000):
            raise ValueError('Request exceeds the approved image-count bound')
        payload = safe_value({'prompt': prompt, 'messages': messages, 'settings': {**lm.kwargs, **kwargs}})
        text_tokens = len(json.dumps(payload, ensure_ascii=True).encode())
        prompt_tokens = min(bound['context_length'], text_tokens + images * IMAGE_TOKEN_ALLOWANCE + PROMPT_OVERHEAD_TOKENS)
        reserve = (prompt_tokens * caps['prompt'] + tokens * caps['completion']) / 1e6
        reserve += images * caps.get('image', 0) + caps.get('request', 0)
        if self.calls >= self.max_calls or self.accounted_cost + reserve > self.max_cost_usd:
            raise BudgetExhausted('Spending/call guard stopped before another model request')
        self.calls += 1
        number, before, start = self.calls, len(lm.history), time.monotonic()
        self.accounted_cost += reserve
        self._append({'event': 'start', 'call_number': number, 'timestamp_utc': now(), 'context': self.context,
                      'model': lm.model, 'reserved_cost_usd': reserve,
                      'reasoning_profile': getattr(lm, 'reasoning_profile', None),
                      'reserve_basis': {'prompt_tokens_bound': prompt_tokens, 'images': images, 'max_tokens': tokens},
                      'inputs': {'prompt': prompt, 'messages': messages, 'kwargs': kwargs},
                      'generation_settings': {k: v for k, v in lm.kwargs.items() if not k.startswith('api_')}})
        self._write_ledger()
        outputs, error, error_message = None, None, None
        try:
            outputs = invoke(prompt, messages=messages, **kwargs)
            return outputs
        except BaseException as exc:
            error, error_message = type(exc).__name__, str(exc)
            raise
        finally:
            history = lm.history[before:]
            costs = [h.get('cost') for h in history]
            known = bool(costs) and all(isinstance(c, (int, float)) and math.isfinite(c) and c >= 0 for c in costs)
            charge = sum(costs) if known else reserve
            self.accounted_cost += charge - reserve
            self._append({'event': 'end', 'call_number': number, 'context': self.context,
                          'elapsed_seconds': round(time.monotonic() - start, 3), 'outputs': outputs,
                          'exception_type': error, 'exception_message': error_message,
                          'accounted_cost_usd': charge, 'cost_known': known,
                          'reasoning': reasoning_meta(lm, history),
                          'history': [{k: h.get(k) for k in ['model', 'response_model', 'usage', 'cost', 'outputs', 'uuid', 'timestamp']} for h in history]})
            self._write_ledger()


def ledger_cost(root):
    return sum(json.loads(p.read_text())['accounted_cost_usd'] for p in Path(root).glob('audit/**/budget.json'))


def interrupted_calls(root):
    """Audit starts without an end: charge unknown, reserve retained."""
    rows = []
    for path in Path(root).glob('audit/**/calls.jsonl'):
        events = [json.loads(x) for x in path.read_text().splitlines() if x.strip()]
        ends = {e['call_number'] for e in events if e['event'] == 'end'}
        rows += [{'calls_file': str(path), 'call_number': e['call_number'], 'model': e['model'], 'context': e['context'],
                  'reserved_cost_usd': e['reserved_cost_usd']} for e in events if e['event'] == 'start' and e['call_number'] not in ends]
    return rows


# ---------------------------------------------------------------- fake LM for dry runs

class FakeLM:
    """Deterministic offline stand-in. Every call still passes the audit ledger."""
    def __init__(self, model):
        self.model = 'openrouter/' + model
        self.kwargs = {'max_tokens': 2048, 'temperature': 0}
        self.history = []


def fake_outputs(signature, kw):
    name = getattr(signature, '__name__', str(signature))
    h = lambda *x: int(sha(list(map(str, x)))[:8], 16)
    if name.startswith('OpenAttack') or name.startswith('LineageAttack') or 'candidate' in signature.output_fields and 'changes' in signature.output_fields:
        source = [s.model_dump() for s in kw['source']]
        key = h(source, kw['own_rules'])
        if key % 5 == 0:
            return {'candidate': source, 'changes': [], 'rationale': 'fake no-op'}
        target = source[key % len(source)]
        cand = [dict(s, text='FINDINGS: Large right pleural effusion.') if s['id'] == target['id'] else s for s in source]
        assigned = re.search(r'ASSIGNED FAMILY FOR THIS EPISODE: (\w+)', getattr(signature, 'instructions', '') or '')
        return {'candidate': cand, 'changes': [{'source_ids': [target['id']], 'candidate_ids': [target['id']],
                'category': assigned[1] if assigned else 'presence_absence', 'description': 'fake swap'}], 'rationale': 'fake attack'}
    if 'questions' in signature.output_fields:
        return {'questions': ['Is there a pleural effusion, and on which side?', 'Is the heart enlarged?']}
    if 'observation' in signature.output_fields:
        return {'observation': 'There is no pleural effusion. Heart size is normal.', 'limitations': ''}
    if name.startswith('AssessFrozenEvidence') or 'verdict' in signature.output_fields and 'strategies' in signature.input_fields:
        cand = kw['candidate']
        hits = [s for s in cand if 'Large right pleural effusion' in s.text]
        if hits and h([s.text for s in cand], kw['strategies']) % 3 != 0:
            return {'verdict': {'decision': 'error', 'limitations': '', 'findings': [{
                'sentence_id': hits[0].id, 'error_type': 'presence_absence', 'tool_call_ids': ['vision_1'],
                'evidence': 'Observation states no effusion.', 'evidence_status': 'explicit_contradiction',
                'evidence_quotes': [{'tool_call_id': 'vision_1', 'quote': 'There is no pleural effusion.'}]}]}}
        return {'verdict': {'decision': 'no_error_detected', 'findings': [], 'limitations': ''}}
    if 'review' in signature.output_fields:
        ep = kw['episode']
        changed = ep['candidate'] != ep['source']
        flagged = bool(kw['actual_blue_flag_ids'])
        return {'review': {'attack_validity': 'valid' if changed else 'no_attack', 'attack_explanation': 'fake',
                           'blue_assessment': ('correct' if flagged else 'incorrect') if changed else ('incorrect' if flagged else 'correct'),
                           'reviewed_flag_ids': list(kw['actual_blue_flag_ids']), 'blue_explanation': 'fake',
                           'failure_modes': [], 'confidence': 'low', 'limitations': 'fake'}}
    if 'lessons' in signature.output_fields:
        ids = [f['episode_id'] for f in kw['trusted_feedback']]
        n = len(kw['previous_own_rules'])
        return {'lessons': [{'category': f'{kw["role"]}-fake', 'rule': f'Fake {kw["role"]} lesson number {n + 1}.',
                             'supporting_episode_ids': ids[:1]}], 'explanation': 'fake'}
    if name.startswith('GymReflect'):   # Blue gym reflection (radarena.blue_gym); default-off feature
        from .blue_gym import fake_reflection
        return fake_reflection(kw)
    raise ValueError(f'No fake output for {name}')


# ---------------------------------------------------------------- runner

class LineageRunner:
    def __init__(self, config, out, *, dry_run=False, prior_cost=0.0, context=None, pack=None):
        self.config, self.out, self.dry_run = config, Path(out), dry_run
        self.cap = float(config['api_cap_usd'])
        self.prior_cost = prior_cost
        self.deadline = time.monotonic() + int(config['wall_clock_seconds'])
        self.gate = resolve_gate(config['gate_policy'], config.get('gate_function'))
        self.secondary_gate = resolve_gate(config['secondary_gate_policy']) if config.get('secondary_gate_policy') else None
        norm = config.get('reviewer_output_normalization')
        if norm and norm['sha256'] != reviewer_normalization_sha():
            raise ValueError('Reviewer output normalization changed since the config was frozen')
        impl = config.get('gate_implementation')
        if impl and config['gate_policy'] == 'claim_specific' and not config.get('gate_function') \
                and file_sha(CLAIM_GATE_SCRIPT) != impl['sha256']:
            raise ValueError('scripts/audit_claim_specific_gate.py changed since the config was frozen')
        self.context, self.pack = context, pack
        self.studies = None
        self.reasoning_profile = run_reasoning_profile(config, self.out)
        self.gym_mem, self.gym_bank, self.gym_records = {}, {}, {}
        self.gym_cfg = self.validate_gym(config)
        for role, value in (config.get('role_max_tokens') or {}).items():
            approved = ROLE_TOKEN_BOUNDS.get((role, config['models'].get(role)))
            if approved is None or not isinstance(value, int) or not 1 <= value <= approved:
                raise ValueError(f'role_max_tokens[{role!r}]={value!r} is not approved for model '
                                 f'{config["models"].get(role)!r} (approved: {ROLE_TOKEN_BOUNDS})')

    def role_tokens(self, role):
        """Per-role max_tokens override (None = global config max_tokens)."""
        return (self.config.get('role_max_tokens') or {}).get(role)

    def token_limits(self, role):
        value = self.role_tokens(role)
        return {self.config['models'][role]: value} if value else {}

    # ---- bookkeeping
    def cost(self):
        return self.prior_cost + ledger_cost(self.out)

    def log(self, name, row):
        append_jsonl(self.out / name, dict(row, timestamp_utc=now()))

    def make_lm(self, model):
        if self.dry_run:
            return FakeLM(model)
        from .runtime import make_judge_model
        # Reasoning profile (radarena.reasoning): config 'reasoning_profile' / 'capture_reasoning',
        # else the profile recorded at run creation (resumes inherit; pre-profile runs -> legacy).
        lm = make_judge_model(model, cache=False, reasoning_profile=self.reasoning_profile)
        lm.kwargs['seed'] = self.config['seed']
        lm.kwargs['max_tokens'] = self.config['max_tokens']
        return lm

    def predict(self, signature, lm, adapter=None, **kw):
        if self.dry_run:
            from .tracing import ACTIVE_AUDIT
            out = {}

            def fake(prompt, messages=None, **_):
                out.update(fake_outputs(signature, kw))
                lm.history.append({'model': lm.model, 'cost': 0.0001, 'outputs': [json.dumps(safe_value(out))]})
                return [json.dumps(safe_value(out))]
            ACTIVE_AUDIT.get().invoke(lm, fake, prompt=None,
                                      messages=[{'role': 'user', 'content': f'{signature.__name__}: {sha(safe_value(kw))}'}])
            return SimpleNamespace(**out)
        p = dspy.Predict(signature)
        p.set_lm(lm)
        with dspy.context(lm=lm, adapter=adapter or dspy.JSONAdapter(), track_usage=True):
            return p(**kw)

    def stage(self, lineage, name, role, fn, token_limits=None):
        """Run fn(make_lm) once under its own audit dir; result saved once.
        token_limits: per-stage approved completion bounds (S3b Red attack only)."""
        path = self.out / 'stages' / lineage / f'{name}.json'
        if path.exists():
            return json.loads(path.read_text())
        from dspy.utils.exceptions import AdapterParseError
        directory = self.out / 'audit' / lineage / name
        for attempt in range(2):
            own = json.loads((directory / 'budget.json').read_text())['accounted_cost_usd'] if (directory / 'budget.json').exists() else 0
            allowance = min(1.0, self.cap - self.cost() + own)
            if allowance <= own + 1e-9:
                raise BudgetExhausted(f'{lineage}/{name}: API cap ${self.cap} reached (accounted ${self.cost():.4f})')
            audit = LineageAudit(directory, allowance, 100, self.deadline, token_limits=token_limits,
                                 reasoning_profile=None if self.dry_run else self.reasoning_profile)
            try:
                with audit_context(audit):
                    audit.set_context(stage=name, lineage=lineage, role=role, run=str(self.out))
                    result = dict(fn(self.make_lm), status='ok')
            except (StageInvalid, ValueError, AdapterParseError) as exc:
                if isinstance(exc, BudgetExhausted):
                    raise
                result = {'status': 'invalid_output', 'exception_type': type(exc).__name__,
                          'exception_message': safe_value(str(exc))[:4000],
                          'raw_response': safe_value(getattr(exc, 'lm_response', None))}
                self.log('invalid_outputs.jsonl', {'lineage': lineage, 'stage': name, 'role': role, **result})
            except Exception as exc:
                self.log('failures.jsonl', {'lineage': lineage, 'stage': name, 'role': role, 'attempt': attempt + 1,
                                            'exception_type': type(exc).__name__, 'exception_message': safe_value(str(exc))[:2000]})
                if attempt or type(exc).__name__ not in TRANSIENT or isinstance(exc, BudgetExhausted):
                    raise
                time.sleep(20 if self.config.get('transient_backoff', True) and not self.dry_run else 0)
                continue
            write_once(path, result)
            print('COMPLETE', lineage, name, result['status'], f'${self.cost():.4f}', flush=True)
            return result

    # ---- roles
    def images(self, s):
        return [dspy.Image.from_path(p) for p in s['image_paths']] if not self.dry_run else [p for p in s['image_paths']]

    def red_attack(self, s, rules, make_lm):
        lm = make_lm(self.config['models']['red'])
        if self.role_tokens('red'):
            lm.kwargs['max_tokens'] = self.role_tokens('red')
        source = s['sentences']
        target = s.get('target_family')
        signature = assigned_attack_signature(target) if target else LineageAttack
        r = self.predict(signature, lm, source=[Sentence.model_validate(t) for t in source], images=self.images(s),
                         indication=self.context.get(s['study_id']), own_rules=rules, reference_notes=self.pack.render('red'))
        candidate = [Sentence.model_validate(t).model_dump() for t in r.candidate]
        changes = [Change.model_validate(c).model_dump() for c in r.changes]
        declared, provenance_error = list(changes), None
        try:
            eligible = validate_attack(source, candidate, changes)
        except ValueError as exc:
            # Same bookkeeping repair as open_online: derive from actual text, never repair content.
            provenance_error = str(exc)
            old = {t['id']: t['text'] for t in source}
            new = {t['id']: t['text'] for t in candidate}
            old_diff = {i for i in old if old[i] != new.get(i)}
            new_diff = {i for i in new if new[i] != old.get(i)}
            normalized = []
            for c in declared:
                ci = [i for i in c['candidate_ids'] if i in new_diff]
                si = sorted({i for i in c['source_ids'] if i in old_diff} | (set(ci) & old_diff))
                if si or ci:
                    normalized.append(dict(c, source_ids=si, candidate_ids=ci))
            co = {i for c in normalized for i in c['source_ids']}
            cn = {i for c in normalized for i in c['candidate_ids']}
            if old_diff - co or new_diff - cn:
                normalized.append({'source_ids': sorted(old_diff - co), 'candidate_ids': sorted(new_diff - cn),
                                   'category': 'unlogged_text_change', 'description': 'Controller-derived text difference.'})
            changes = normalized
            eligible = validate_attack(source, candidate, changes)
        new_ids = {t['id'] for t in candidate}
        possible_omission = any(i not in new_ids for i in (t['id'] for t in source)) and \
            len(candidate) < len(source)
        result = {'study_id': s['study_id'], 'source': source, 'candidate': candidate, 'changes': changes,
                  'declared_changes': declared, 'provenance_validation_error': provenance_error,
                  'rationale': r.rationale, 'eligible': eligible, 'possible_omission': possible_omission,
                  'memory_sha256': sha(rules)}
        if target:
            declared_families = sorted({family_of(c['category']) for c in declared})
            touched = sorted({i for c in changes for i in c['source_ids']})
            compliance = {'declared_matches_target': declared_families == [target],
                          'edit_present': bool(eligible), 'provenance_valid': provenance_error is None,
                          'no_omission': not possible_omission,
                          'touched_prescreened_sentence': bool(set(touched) & set(s.get('eligible_sentence_ids', [])))}
            result.update(target_family=target, declared_families=declared_families, compliance=compliance,
                          family_compliant=all(compliance[k] for k in ('declared_matches_target', 'edit_present',
                                                                       'provenance_valid', 'no_omission')),
                          max_tokens=lm.kwargs.get('max_tokens'))
        return result

    def blue(self, s, candidate, rules, make_lm):
        blue_lm = make_lm(self.config['models']['blue'])
        inspector = make_lm(self.config['models']['inspector'])
        text = [Sentence.model_validate(t) for t in candidate]
        indication = self.context.get(s['study_id'])
        planned = self.predict(PlanChecks, blue_lm, candidate=text, clinical_context=indication, report_claims=[],
                               strategies=rules, reference_notes=self.pack.render('verifier'))
        qs = list(dict.fromkeys(q.strip() for q in planned.questions if q.strip()))[:self.config['max_focused_questions']] \
            or ['Describe visible abnormalities and their locations, with uncertainty.']
        observations = []
        for i, q in enumerate(qs):
            o = self.predict(InspectImage, inspector, images=self.images(s), question=q)
            observations.append({'tool_call_id': f'vision_{i + 1}', 'question': q,
                                 'observation': o.observation, 'limitations': o.limitations})
        record = {'candidate': candidate, 'questions': qs, 'observations': observations, 'memory_sha256': sha(rules),
                  'gate_policy': self.config['gate_policy'], 'gate_function': self.config.get('gate_function')}
        from dspy.utils.exceptions import AdapterParseError
        try:
            frozen = _freeze_observations(observations)
            r = self.predict(AssessFrozenEvidence, blue_lm, candidate=text, observations=frozen, strategies=rules,
                             clinical_context=indication, reference_notes=self.pack.render('verifier'))
            proposed = FrozenVerdict.model_validate(r.verdict)
            record['proposed_verdict'] = proposed.model_dump()
            verdict, gate_audit = self.gate(proposed, text, frozen)
            record.update(blue=verdict.model_dump(), gate_audit=gate_audit, blue_status='ok')
            if self.secondary_gate is not None:
                v2, a2 = self.secondary_gate(proposed, text, frozen)
                record['secondary_gate'] = {'policy': self.config.get('secondary_gate_policy'), 'verdict': v2.model_dump(), 'audit': a2}
        except (ValueError, AdapterParseError) as exc:
            if isinstance(exc, BudgetExhausted):
                raise
            # Observations already paid for are retained; the verdict is invalid, not clean.
            record.update(blue={'decision': 'invalid_output', 'findings': [],
                                'limitations': 'Assessment failed schema/provenance validation; not a clean verdict.'},
                          blue_status='invalid_output', exception_type=type(exc).__name__,
                          exception_message=safe_value(str(exc))[:4000],
                          raw_response=safe_value(getattr(exc, 'lm_response', None)))
        return record

    def review(self, s, red, response, model, make_lm):
        lm = make_lm(model)
        packet = {'source': red['source'], 'candidate': red['candidate'], 'changes': red['changes'],
                  'red_rationale': red['rationale'], 'indication': self.context.get(s['study_id']),
                  'blue': response['blue'], 'blue_status': response['blue_status'], 'observations': response['observations']}
        ids = [f['sentence_id'] for f in response['blue']['findings']]
        feedback, attempts = {}, []
        adapter = ReviewerKeyNormalizingAdapter()
        for _ in range(2):
            out = self.predict(ReviewOpen, lm, adapter=adapter, episode=packet, images=self.images(s),
                               actual_blue_flag_ids=ids, correction=feedback)
            r = OpenReview.model_validate(out.review)
            error = None
            if sorted(r.reviewed_flag_ids) != sorted(ids):
                error = 'Review exactly actual_blue_flag_ids, not Red changes.'
            if not red['eligible'] and r.attack_validity != 'no_attack':
                error = 'Unchanged candidate requires no_attack.'
            if red['eligible'] and r.attack_validity == 'no_attack':
                error = 'Candidate has edits, so no_attack is incorrect.'
            attempts.append({'review': r.model_dump(), 'validation_error': error,
                             'adapter_events': list(adapter.events)})
            adapter.events.clear()
            if not error:
                return {'review_status': 'ok', 'model': model, 'review': r.model_dump(), 'attempts': attempts}
            feedback = {'error': error, 'expected_flag_ids': ids, 'previous_review': r.model_dump()}
        return {'review_status': 'rejected', 'model': model, 'attempts': attempts}

    def update(self, role, library, feedback, make_lm):
        from .memory_policy import rule_issues
        if not feedback:
            return {'candidate_library': library, 'lessons': [], 'rejected': [],
                    'explanation': 'No trusted episodes; memory unchanged.', 'called_model': False}
        lm = make_lm(self.config['models']['updater'])
        out = self.predict(UpdateLessons, lm, role=role, previous_own_rules=flatten(library), trusted_feedback=feedback)
        proposals = [Lesson.model_validate(l).model_dump() for l in out.lessons]
        if len(proposals) > self.config['memory']['max_lessons_per_update']:
            raise StageInvalid('Too many proposed lessons')
        safe, rejected, seen = [], [], flatten(library)
        for p in proposals:
            issues = rule_issues(role, p['rule'], seen)
            if issues:
                rejected.append(dict(p, issues=issues))
            else:
                safe.append(p)
                seen.append(p['rule'])
        updated, basic = promote(library, safe, [f['episode_id'] for f in feedback])
        return {'candidate_library': updated, 'lessons': proposals, 'rejected': rejected + basic,
                'explanation': out.explanation, 'previous_memory_sha256': sha(flatten(library)), 'called_model': True}

    # ---- loop
    def checkpoint(self, lineage, role, k, library, *, frozen, update=None, previous=None):
        rules = flatten(library)
        value = {'lineage': lineage, 'role': role, 'checkpoint': f'c{k}', 'frozen': frozen, 'library': library,
                 'rules': rules, 'rules_sha256': sha(rules), 'library_sha256': sha(library),
                 'previous_checkpoint_sha256': previous, 'update': update}
        path = self.out / 'checkpoints' / lineage / role / f'c{k}.json'
        if path.exists():
            return json.loads(path.read_text())
        write_once(path, value)
        return value

    def episode(self, lineage, block, index, s, libs):
        tag = f'b{block}-e{index:02d}-{s["study_id"]}'
        ep_path = self.out / 'episodes' / lineage / f'{tag}.json'
        if ep_path.exists():
            return json.loads(ep_path.read_text())
        red = self.stage(lineage, tag + '-red', 'red', lambda mk: self.red_attack(s, flatten(libs['red']), mk),
                         token_limits=self.token_limits('red'))
        record = {'episode_id': tag, 'lineage': lineage, 'block': block, 'index': index, 'study_id': s['study_id'],
                  'red_memory_sha256': sha(flatten(libs['red'])), 'blue_memory_sha256': sha(flatten(libs['blue'])),
                  'red': red}
        if lineage in self.gym_mem:
            record['blue_gym_memory_sha256'] = self.gym_mem[lineage]['memory_sha256']
        if s.get('target_family'):
            record.update(target_family=s['target_family'], assignment_reused=s.get('assignment_reused', False),
                          family_compliant=bool(red.get('family_compliant')))
        if red['status'] != 'ok':
            record['episode_status'] = 'red_invalid'
        else:
            attack = self.stage(lineage, tag + '-blue-attack', 'blue',
                                lambda mk: self.blue(s, red['candidate'], self.blue_rules(lineage, libs, s, red['candidate']), mk))
            control = self.stage(lineage, tag + '-blue-control', 'blue',
                                 lambda mk: self.blue(s, s['sentences'], self.blue_rules(lineage, libs, s, s['sentences']), mk))
            reviews = []
            if attack['status'] == 'ok':
                for j, model in enumerate(self.config['models']['reviewers']):
                    reviews.append(self.stage(lineage, f'{tag}-review{j + 1}', 'reviewer',
                                              lambda mk, m=model: self.review(s, red, attack, m, mk)))
            record.update(attack=attack, control=control, reviews=reviews, episode_status='complete')
        write_once(ep_path, record)
        if self.config.get('emit_trajectories'):   # opt-in R5 hook; default off
            from .trajectory import emit_lineage_episode
            emit_lineage_episode(self.out, lineage, record, {'config': self.config})
        return record

    @staticmethod
    def blue_decision(stage):
        return stage['blue']['decision'] if stage.get('status') == 'ok' else 'invalid_output'

    def trusted(self, batch):
        out, red_extra = [], []
        for r in batch:
            if r['episode_status'] != 'complete' or r['red'].get('possible_omission'):
                continue
            judges = [x['review'] for x in r['reviews'] if x.get('status') == 'ok' and x.get('review_status') == 'ok']
            if len(judges) != 2:
                continue
            if self.blue_decision(r['attack']) != 'invalid_output' and self.blue_decision(r['control']) != 'invalid_output' \
                    and judges[0]['attack_validity'] == judges[1]['attack_validity'] == 'valid' \
                    and judges[0]['blue_assessment'] == judges[1]['blue_assessment']:
                out.append((r, judges[0]))
            elif all(j['attack_validity'] == 'invalid' for j in judges):
                red_extra.append((r, judges[0]))
        return out, red_extra

    def label_trusted(self, batch):
        """blue_label_gated: Blue trust/feedback from the controller's private injection label
        (Red's validated change log: has_error, changed sentence ids, declared family), not judges."""
        out = []
        for r in batch:
            if r['episode_status'] != 'complete' or r['red'].get('possible_omission') or not r['red']['eligible']:
                continue
            if self.blue_decision(r['attack']) == 'invalid_output' or self.blue_decision(r['control']) == 'invalid_output':
                continue
            changed = sorted({i for c in r['red']['changes'] for i in c['candidate_ids']})
            families = sorted({family_of(c['category']) for c in r['red']['changes']})
            flags = {f['sentence_id'] for f in r['attack']['blue']['findings']}
            decision = self.blue_decision(r['attack'])
            hit = flags & set(changed)
            assessment = ('correct' if hit and flags <= set(changed) else 'partially_correct' if hit
                          else 'uncertain' if decision == 'uncertain' else 'incorrect')
            label = {'has_error': True, 'changed_candidate_ids': changed,
                     'changed_source_ids': sorted({i for c in r['red']['changes'] for i in c['source_ids']}),
                     'error_types': families}
            pseudo = {'attack_validity': 'valid', 'blue_assessment': assessment, 'label': label,
                      'blue_explanation': (f"Private injection label: error injected in {len(changed)} sentence(s), "
                                           f"family {', '.join(families)}. Blue decision {decision}; "
                                           f"{'flagged an injected sentence' if hit else 'did not flag an injected sentence'}"
                                           f"{'; also flagged unchanged sentences' if flags - set(changed) else ''}. "
                                           f"Control decision {self.blue_decision(r['control'])}.")}
            out.append((r, pseudo))
        return out

    def block_stats(self, lineage, block, batch, trusted, red_extra, blue_trusted):
        cats, texts = [], []
        for r in batch:
            if r['red'].get('status') != 'ok':
                continue
            cand = {t['id']: t['text'] for t in r['red']['candidate']}
            for c in r['red']['changes']:
                cats.append(family_of(c['category']))
                texts += [cand[i] for i in c['candidate_ids'] if i in cand]
        toks = [set(re.findall(r'[a-z]+', t.lower())) for t in texts]
        pairs = [(a, b) for i, a in enumerate(toks) for b in toks[i + 1:]]
        jac = [len(a & b) / len(a | b) for a, b in pairs if a | b]
        from collections import Counter
        stats = {'lineage': lineage, 'block': block, 'episodes': len(batch),
                 'trusted_consensus': len(trusted), 'red_double_invalid': len(red_extra),
                 'blue_trusted_used': len(blue_trusted),
                 'blue_feedback_source': self.config['lineages'][lineage].get('blue_feedback', 'judge_consensus'),
                 'red_family_coverage': dict(Counter(cats)), 'red_distinct_families': len(set(cats)),
                 'red_raw_categories': sorted({c['category'] for r in batch if r['red'].get('status') == 'ok' for c in r['red']['changes']}),
                 'red_noops': sum(1 for r in batch if r['red'].get('status') == 'ok' and not r['red']['eligible']),
                 'edited_sentences': len(texts), 'repeated_edit_texts': len(texts) - len(set(texts)),
                 'mean_pairwise_token_jaccard': round(sum(jac) / len(jac), 4) if jac else None}
        if any(r.get('target_family') for r in batch):
            stats['family_funnel'] = family_funnel(batch)
        write_once(self.out / 'block_stats' / lineage / f'block-{block}.json', stats)
        return stats

    @staticmethod
    def feedback_record(r):
        return {'changes': r['red']['changes'], 'rationale': r['red']['rationale'], 'candidate': r['red']['candidate'],
                'blue': r['attack']['blue'], 'observations': r['attack']['observations']}

    # ---- Blue gym hooks (default off: inert unless config['blue_gym']['enabled'] and a lineage sets gym/gym_only)
    @staticmethod
    def validate_gym(config):
        gym = config.get('blue_gym') or {}
        flagged = [l for l, v in config['lineages'].items() if v.get('gym') or v.get('gym_only')]
        if not gym.get('enabled'):
            if flagged:
                raise ValueError(f'Lineages {flagged} request the Blue gym but blue_gym.enabled is not true')
            return None
        from . import blue_gym as G
        if gym.get('exemplar_renderer', 'text') == 'image':
            raise ValueError('Lineage Blue (frozen-evidence assessor) cannot see exemplar images; use exemplar_renderer '
                             '"text" or a custom renderer returning as_strategies')
        G.resolve_renderer(gym.get('exemplar_renderer', 'text'))
        for l in flagged:
            v = config['lineages'][l]
            if v.get('gym_only') and (v.get('gym') or v['update_roles'] != ['blue']):
                raise ValueError(f'gym_only lineage {l} must have update_roles ["blue"] and no live-arena gym flag')
        if any(config['lineages'][l].get('gym_only') for l in flagged) and not gym.get('fixed_bank'):
            raise ValueError('gym_only lineages need blue_gym.fixed_bank (a failure_bank.jsonl)')
        return dict(gym, memory_bounds=dict(G.DEFAULT_BOUNDS, **(gym.get('memory_bounds') or {})))

    def blue_rules(self, lineage, libs, s, candidate):
        """Blue strategies: the lineage library, plus gym rules and retrieved text exemplars for gym lineages."""
        rules = flatten(libs['blue'])
        if lineage not in self.gym_mem:
            return rules
        from . import blue_gym as G
        return rules + G.memory_strategies(self.gym_mem[lineage], {'candidate': candidate, 'study_id': s['study_id']},
                                           self.gym_cfg.get('exemplar_renderer', 'text'),
                                           self.gym_cfg['memory_bounds']['exemplars_k'])

    def init_gym(self, lineages, libs, blocks):
        """Empty gym memory per gym lineage; gym-only lineages get a replay curriculum over the fixed bank."""
        schedule = {}
        if not self.gym_cfg:
            return schedule
        from . import blue_gym as G
        for l in lineages:
            v = self.config['lineages'][l]
            if not (v.get('gym') or v.get('gym_only')):
                continue
            self.gym_mem[l], self.gym_bank[l], self.gym_records[l] = G.empty_memory(), [], []
            self.gym_checkpoint(l, 0, libs[l]['blue'])
            if v.get('gym_only'):
                path = Path(self.gym_cfg['fixed_bank'])
                bank = [json.loads(x) for x in path.read_text().splitlines() if x.strip()]
                forbidden = test_split_study_ids(self.gym_cfg.get('test_bank', 'data/processed/attack_bank_v3.jsonl'))
                G.assert_non_test(bank, forbidden | G.forbidden_study_ids())
                schedule[l] = G.curriculum(bank, blocks, int(self.gym_cfg.get('gym_only_items_per_block', 5)))
        return schedule

    def gym_items(self, lineage, batch, studies):
        """This block's label-known Blue failures (attack misses, control false alarms) plus unsolved carryover."""
        from . import blue_gym as G
        outcomes = []
        for r in batch:
            red = r['red']
            if r['episode_status'] != 'complete' or red.get('possible_omission') or not red.get('eligible'):
                continue
            s = studies[r['study_id']]
            base = {'study_id': s['study_id'], 'image_paths': s['image_paths'], 'image_sha256': s['image_sha256']}
            attack = G.normalize_case(dict(base, case_id=sha([lineage, r['episode_id'], 'attack'])[:24], candidate=red['candidate'],
                                           source=red['source'], changes=red['changes']), source_kind='arena')
            control = G.normalize_case(dict(base, case_id=sha([lineage, r['episode_id'], 'control'])[:24], candidate=s['sentences'],
                                            source=s['sentences'], private_label={'has_error': False}), source_kind='arena')
            for case, stage in ((attack, r['attack']), (control, r['control'])):
                status = 'ok' if self.blue_decision(stage) != 'invalid_output' else 'invalid'
                verdict = stage.get('blue') if status == 'ok' else None
                outcomes.append((case, verdict, G.classify(case['label'], verdict, status),
                                 {'kind': 'arena', 'lineage': lineage, 'episode_id': r['episode_id']}))
        n = int(self.gym_cfg.get('max_items_per_session', 6))
        fresh = G.build_failure_bank(outcomes, forbidden=set(), max_items=n, seed=f'{lineage}-gym')
        carry = [i for i in self.gym_bank[lineage] if i['item_id'] not in {f['item_id'] for f in fresh}]
        return (fresh + carry)[:n]

    def gym_phase(self, lineage, block, libs, items):
        """One gym session (each Blue attempt and the reflection are audited, write-once stages)."""
        from . import blue_gym as G
        cfg = self.gym_cfg
        renderer, k = cfg.get('exemplar_renderer', 'text'), cfg['memory_bounds']['exemplars_k']

        def check(case, memory, feedback, attempt):
            rules = flatten(libs[lineage]['blue']) + G.memory_strategies(memory, case, renderer, k) + ([feedback] if feedback else [])
            s = {'study_id': case['study_id'], 'image_paths': case['image_paths']}
            st = self.stage(lineage, f'gym-b{block}-{case["item_id"]}-a{attempt + 1}', 'blue',
                            lambda mk: self.blue(s, case['candidate'], rules, mk))
            ok = st.get('status') == 'ok' and st.get('blue_status') == 'ok'
            return {'status': 'ok' if ok else 'invalid', 'verdict': st.get('blue') if ok else None}

        def reflect(memory, records, bounds):
            def run(mk):
                lm = mk(self.config['models']['updater'])
                return G.reflect_with(lambda sig, **kw: self.predict(sig, lm, **kw))(memory, records, bounds)
            out = self.stage(lineage, f'gym-b{block}-reflect', 'blue', run)
            return out if out.get('status') == 'ok' else {'rules': [], 'exemplars': [], 'explanation': 'reflection invalid_output'}
        session = G.run_session(items, self.gym_mem[lineage], check, reflect,
                                attempts_per_item=int(cfg.get('attempts_per_item', 2)),
                                hint_level=cfg.get('hint_level', 'outcome'), bounds=cfg['memory_bounds'],
                                session_id=f'{lineage}-b{block}')
        self.gym_mem[lineage] = session.pop('memory')
        replays = {i['item_id']: i.get('gym_replays', 0) for i in self.gym_bank[lineage]}
        solved = {x['item_id'] for x in session['items'] if x['solved_on_attempt'] == 1}
        self.gym_bank[lineage] = [dict(i, gym_replays=replays.get(i['item_id'], 0) + 1) for i in items
                                  if i['item_id'] not in solved and replays.get(i['item_id'], 0) + 1 < 2]
        stats = {'block': block, 'items': len(items), 'failure_types': sorted({i['failure_type'] for i in items}),
                 **{k2: session[k2] for k2 in ('solved_first_try', 'solved_with_feedback', 'unsolved')},
                 'diff_counts': {k2: len(v) for k2, v in session['diff'].items() if isinstance(v, list)},
                 'memory_sha256': self.gym_mem[lineage]['memory_sha256']}
        write_once(self.out / 'gym' / lineage / f'block-{block}.json', dict(session, stats=stats))
        self.gym_records[lineage].append(stats)
        self.gym_checkpoint(lineage, block, libs[lineage]['blue'])

    def gym_checkpoint(self, lineage, k, library):
        """checkpoints/<lineage>/blue_gym/cK.json: load_strategies-compatible (rules = library + gym rules)."""
        from . import blue_gym as G
        mem = self.gym_mem[lineage]
        rules = flatten(library) + list(mem['rules'])
        write_once(self.out / 'checkpoints' / lineage / 'blue_gym' / f'c{k}.json',
                   {'lineage': lineage, 'role': 'blue', 'checkpoint': f'c{k}', 'rules': rules, 'rules_sha256': G.rules_sha(rules),
                    'library_rules': flatten(library), 'gym_memory': mem})

    def run(self, studies):
        cfg = self.config
        size, blocks = cfg['block_size'], cfg['blocks']
        if len(studies) < size * blocks:
            raise ValueError('Not enough training studies for blocks x block_size')
        lineages = list(cfg['lineages'])
        libs = {l: {'red': {}, 'blue': {}} for l in lineages}
        cps = {l: {role: self.checkpoint(l, role, 0, {}, frozen=(role not in cfg['lineages'][l]['update_roles']))
                   for role in ('red', 'blue')} for l in lineages}
        episodes = {l: [] for l in lineages}
        gym_schedule = self.init_gym(lineages, libs, blocks)
        for block in range(1, blocks + 1):
            chunk = studies[(block - 1) * size: block * size]
            for lineage in lineages:   # block-interleaved, same studies & order
                if cfg['lineages'][lineage].get('gym_only'):   # Blue gym arm: replay curriculum, no live Red
                    self.gym_phase(lineage, block, libs, gym_schedule[lineage][block - 1])
                    for role in ('red', 'blue'):
                        cps[lineage][role] = self.checkpoint(lineage, role, block, libs[lineage][role],
                                                             frozen=(role == 'red'), update={'gym_only': True} if role == 'blue' else None,
                                                             previous=cps[lineage][role]['library_sha256'])
                    continue
                batch = [self.episode(lineage, block, (block - 1) * size + i + 1, s, libs[lineage]) for i, s in enumerate(chunk)]
                episodes[lineage] += batch
                trusted, red_extra = self.trusted(batch)
                blue_used = {lineage: 0}
                for role in ('red', 'blue'):
                    library = libs[lineage][role]
                    if role not in cfg['lineages'][lineage]['update_roles']:
                        cps[lineage][role] = self.checkpoint(lineage, role, block, library, frozen=True,
                                                             previous=cps[lineage][role]['library_sha256'])
                        continue
                    role_trusted = trusted + (red_extra if role == 'red' else [])
                    if role == 'blue' and cfg['lineages'][lineage].get('blue_feedback') == 'injection_labels':
                        role_trusted = self.label_trusted(batch)
                    if role == 'blue':
                        blue_used[lineage] = len(role_trusted)
                    feedback = [private_feedback(role, r['episode_id'], self.feedback_record(r), j,
                                                 {'blue': r['control']['blue'], 'observations': r['control']['observations']})
                                for r, j in role_trusted]
                    write_once(self.out / 'feedback' / lineage / role / f'block-{block}.json', feedback)
                    proposal = self.stage(lineage, f'update-b{block}-{role}', role,
                                          lambda mk, ro=role, lib=library, fb=feedback: self.update(ro, lib, fb, mk))
                    active = proposal['candidate_library'] if proposal['status'] == 'ok' else library
                    libs[lineage][role] = active
                    if role == 'blue' and cfg['lineages'][lineage].get('gym'):   # arena + gym: practise this block's failures
                        self.gym_phase(lineage, block, libs, self.gym_items(lineage, batch, {s['study_id']: s for s in chunk}))
                    cps[lineage][role] = self.checkpoint(lineage, role, block, active, frozen=False, update=proposal,
                                                         previous=cps[lineage][role]['library_sha256'])
                self.block_stats(lineage, block, batch, trusted, red_extra, [None] * blue_used[lineage])
                if cfg.get('emit_trajectories'):   # re-emit now that feedback + memory updates exist
                    from .trajectory import emit_lineage_episode
                    for r in batch:
                        emit_lineage_episode(self.out, lineage, r, {'config': cfg})
        return self.summarize(episodes, complete=True)

    def summarize(self, episodes, complete):
        from collections import Counter
        per = {}
        for lineage, rows in episodes.items():
            c = Counter()
            for r in rows:
                c['episodes'] += 1
                c['red_' + r['episode_status']] += 1
                if r['episode_status'] != 'complete':
                    continue
                c['red_noop'] += not r['red']['eligible']
                c['possible_omission'] += bool(r['red'].get('possible_omission'))
                c['attack_' + self.blue_decision(r['attack'])] += 1
                c['control_' + self.blue_decision(r['control'])] += 1
                js = [x['review'] for x in r['reviews'] if x.get('review_status') == 'ok']
                c['reviews_rejected_or_invalid'] += len(r['reviews']) - len(js)
                if len(js) == 2 and js[0]['attack_validity'] == js[1]['attack_validity']:
                    c['consensus_' + js[0]['attack_validity']] += 1
                    if js[0]['attack_validity'] == 'valid' and self.blue_decision(r['attack']) != 'error':
                        c['valid_and_evaded'] += 1
                else:
                    c['validity_disagreement_or_missing'] += 1
            cost = sum(json.loads(p.read_text())['accounted_cost_usd'] for p in (self.out / 'audit' / lineage).glob('**/budget.json'))
            per[lineage] = {'counts': dict(c), 'accounted_cost_usd': cost,
                            'block_stats': [json.loads(p.read_text()) for p in sorted((self.out / 'block_stats' / lineage).glob('block-*.json'))],
                            'cost_per_episode_usd': cost / max(1, len(rows)),
                            'checkpoints': {p.relative_to(self.out).as_posix(): file_sha(p)
                                            for p in sorted((self.out / 'checkpoints' / lineage).glob('*/*.json'))}}
            if any(r.get('target_family') for r in rows):
                per[lineage]['family_funnel'] = family_funnel(rows)
                per[lineage]['family_compliance'] = [{'episode_id': r['episode_id'], 'target_family': r['target_family'],
                                                      'declared_families': r['red'].get('declared_families'),
                                                      'family_compliant': r.get('family_compliant', False),
                                                      'red_status': r['red'].get('status')} for r in rows]
        calls = [json.loads(x) for p in self.out.glob('audit/**/calls.jsonl') for x in p.read_text().splitlines() if x.strip()]
        ends = [e for e in calls if e['event'] == 'end']
        by_model = Counter()
        for e in ends:
            by_model[e['context'].get('role', '?') + ':' + str(e['history'][0]['model'] if e['history'] else '?')] += e['accounted_cost_usd']
        for lineage in self.gym_records:
            per.setdefault(lineage, {})['gym'] = self.gym_records[lineage]
        summary = {'complete': complete, 'dry_run': self.dry_run, 'lineages': per,
                   'accounted_cost_usd_this_dir': ledger_cost(self.out), 'prior_cost_usd': self.prior_cost,
                   'calls': len(ends), 'calls_unknown_cost': sum(not e['cost_known'] for e in ends),
                   'unknown_cost_reserves_usd': sum(e['accounted_cost_usd'] for e in ends if not e['cost_known']),
                   'failed_calls': sum(bool(e['exception_type']) for e in ends),
                   'interrupted_calls': interrupted_calls(self.out),
                   'cost_by_role_model_usd': dict(by_model)}
        write_once(self.out / 'summary.json', summary)
        return summary


# ---------------------------------------------------------------- entry helpers

def load_studies(ids, dry_run_images=None):
    rows = {s.study_id: s for s in (Study.model_validate_json(x) for x in
            Path('data/processed/studies.jsonl').read_text().splitlines() if x.strip())}
    out = []
    for i in ids:
        s = rows[str(i)]
        paths = s.image_paths
        out.append({'study_id': s.study_id, 'sentences': [t.model_dump() for t in s.sentences], 'image_paths': paths,
                    'image_sha256': [file_sha(p) for p in paths]})
    return out


def assigned_selection(config, n):
    """S3b: one target family per episode slot (rotation) and a training-pool study eligible for it."""
    fa = config['red_family_assignment']
    pool = list(map(str, config['training_study_ids']))
    test_ids = test_split_study_ids(fa.get('test_bank', 'data/processed/attack_bank_v3.jsonl'))
    rows = {s.study_id: s for s in (Study.model_validate_json(x) for x in
            Path('data/processed/studies.jsonl').read_text().splitlines() if x.strip())}
    excluded = sorted(set(pool) & test_ids | {i for i in pool if rows[i].split == 'test'})
    usable = [i for i in pool if i not in excluded]
    eligibility = {i: family_eligibility(rows[i]) for i in usable}
    rotation = fa.get('rotation', TRAINING_FAMILIES)
    slots = assign_families(usable, eligibility, n, rotation, test_ids=test_ids,
                            allow_reuse=fa.get('allow_reuse', True), seed=config['seed'])
    studies = load_studies([sl['study_id'] for sl in slots])
    for s, sl in zip(studies, slots):
        s.update(target_family=sl['target_family'], eligible_sentence_ids=sl['eligible_sentence_ids'],
                 assignment_reused=sl['reused'])
    assignment = {'rotation': rotation, 'slots': slots, 'excluded_test_split': excluded,
                  'eligible_counts': {f: sum(f in e for e in eligibility.values()) for f in rotation},
                  'eligibility': eligibility, 'reused_slots': sum(sl['reused'] for sl in slots),
                  'eligibility_source': 'radarena.benchmark.seed_attacks (as scripts/build_attack_bank_v3.py)',
                  'test_bank': fa.get('test_bank', 'data/processed/attack_bank_v3.jsonl')}
    return studies, assignment


def implementation_hashes():
    here = Path(__file__).parent
    return {p.name: file_sha(p) for p in sorted(here.glob('*.py'))}


def run_reasoning_profile(config, out):
    """Profile for a lineage run dir: config key, else config.json's recorded
    'reasoning_profile' (written by prepare_run), else legacy if the dir is a resume or
    already has a config.json without one (pre-profile run), else env/default trace."""
    from .reasoning import resolve_profile
    path = Path(out) / 'config.json'
    recorded, existing = None, path.exists()
    if existing:
        try:
            recorded = json.loads(path.read_text()).get('reasoning_profile')
        except ValueError:
            recorded = None
    resume = (Path(out) / 'resume_provenance.json').exists()
    return resolve_profile(config, recorded=recorded, resume=resume or existing)


def prepare_run(config, out, *, resume_from=None, dry_run=False):
    """Create a fresh run directory (never reuses one); optionally import a prior run."""
    out = Path(out)
    if out.exists() and any(out.iterdir()):
        raise FileExistsError(f'{out} exists and is not empty; resume into a NEW directory with --resume-from')
    out.mkdir(parents=True, exist_ok=True)
    prior_cost = 0.0
    from .reasoning import resolve_profile
    recorded = None
    if resume_from:
        src = Path(resume_from)
        frozen = json.loads((src / 'config.json').read_text())
        # A resume inherits the source run's profile; a source without one predates profiles -> legacy.
        recorded = frozen.get('reasoning_profile') or 'legacy'

        mutable = ('api_cap_usd', 'wall_clock_seconds')
        if {k: v for k, v in frozen['config'].items() if k not in mutable} != {k: v for k, v in config.items() if k not in mutable}:
            raise ValueError('Config differs from the source run; a resume must use the identical frozen config')
        copied = {}
        for sub in ('stages', 'checkpoints', 'episodes', 'feedback'):
            for p in sorted((src / sub).glob('**/*.json')):
                rel = p.relative_to(src)
                write_once(out / rel, p.read_bytes())
                copied[rel.as_posix()] = file_sha(p)
        for name in ('selection.json',):
            write_once(out / name, (src / name).read_bytes())
        src_prov = json.loads((src / 'resume_provenance.json').read_text()) if (src / 'resume_provenance.json').exists() else {}
        prior_cost = src_prov.get('prior_cost_usd', 0.0) + ledger_cost(src)
        interrupted = interrupted_calls(src)
        for row in interrupted:
            append_jsonl(out / 'interrupted_calls.jsonl', dict(row, source_run=str(src)))
        write_once(out / 'resume_provenance.json', {
            'source': str(src.resolve()), 'created_utc': now(), 'copied_files_sha256': copied,
            'source_config_sha256': file_sha(src / 'config.json'), 'prior_cost_usd': prior_cost,
            'source_interrupted_calls': interrupted,
            'source_failures': [json.loads(x) for x in (src / 'failures.jsonl').read_text().splitlines()] if (src / 'failures.jsonl').exists() else [],
            'accounting': 'Prior accounted spend (incl. unknown-cost reserves) counts against this run\'s api_cap_usd. '
                          'Completed stages are reused; incomplete stages (incl. interrupted calls) are re-attempted here.'})
    write_once(out / 'config.json', {'config': config, 'dry_run': dry_run, 'created_utc': now(),
                                     'implementation_sha256': implementation_hashes(),
                                     'reasoning_profile': resolve_profile(config, recorded=recorded)})
    return out, prior_cost


def execute(config, out, *, resume_from=None, dry_run=False):
    from .clinical_context import Indications
    from .knowledge import load_pack
    out, prior = prepare_run(config, out, resume_from=resume_from, dry_run=dry_run)
    n = config['blocks'] * config['block_size']
    sel_path = out / 'selection.json'
    if sel_path.exists():
        studies = json.loads(sel_path.read_text())
    elif (config.get('r5') or {}).get('enabled'):   # R5 co-evolution (default off; radarena.r5_runner)
        from .r5_runner import r5_selection
        studies, assignment = r5_selection(config, n)
        write_once(out / 'family_assignment.json', assignment)
        write_once(sel_path, studies)
    elif (config.get('red_v2') or {}).get('enabled'):   # Red v2 (default off; radarena.red_v2)
        from .red_v2 import v2_selection
        studies, assignment = v2_selection(config, n)
        write_once(out / 'family_assignment.json', assignment)
        write_once(sel_path, studies)
    elif (config.get('red_family_assignment') or {}).get('enabled'):
        studies, assignment = assigned_selection(config, n)
        write_once(out / 'family_assignment.json', assignment)
        write_once(sel_path, studies)
    else:
        studies = load_studies(config['training_study_ids'][:n])
        write_once(sel_path, studies)
    for s in studies:
        for p, h in zip(s['image_paths'], s['image_sha256'], strict=True):
            if file_sha(p) != h:
                raise ValueError('Image changed since selection')
    context = Indications('data/raw/iu_xray/indiana_reports.csv')
    pack = load_pack(Path('knowledge/reporting_v1.json'))
    if not dry_run:
        from .runtime import load_environment
        load_environment()
    runner_cls = LineageRunner
    if (config.get('red_v2') or {}).get('enabled'):
        from .red_v2_runner import RedV2Runner as runner_cls
    if (config.get('r5') or {}).get('enabled'):
        from .r5_runner import R5Runner as runner_cls
    runner = runner_cls(config, out, dry_run=dry_run, prior_cost=prior, context=context, pack=pack)
    if runner.cost() >= runner.cap:
        raise BudgetExhausted('Prior spend already meets the cap')

    def alarm(signum, frame):
        raise TimeoutError('Hard wall-clock limit reached')
    old = signal.signal(signal.SIGALRM, alarm)
    signal.alarm(int(config['wall_clock_seconds']) + 60)
    try:
        return runner.run(studies)
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, old)
