"""R5 co-evolution runner (default off): Red v2 (R5 visible-finding families) + three-stage admission
(text-consistent lint, text-only Blue misses, P4 contrastive check true-vs-decoy) + a direct-image
Gemini Blue (frontal + lateral in one call, strict + negative prompt, k image exemplars, text rules,
one validator-guided repair) + reason-level scoring + Blue gym + regression/forgetting.

Selected by ``lineages.execute`` only when ``config['r5']['enabled']`` is true. Lineage flags:
  arena_only  update_roles [red, blue], blue_feedback injection_labels
  arena_gym   same + gym: true (gym session after each block)
  gym_only    gym_only: true; Red frozen (no exploit memory), Blue learns only in the gym; its arena
              episodes are evaluation only.
"""
import json
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace

from . import r5 as R
from .data import Sentence
from .lineages import TRANSIENT, BudgetExhausted, now, sha, write_once
from .open_online import Change, flatten
from .red_v2 import (Archive, consistency_lint, edit_summary, forgetting_report)
from .red_v2_runner import RED_V2_TOKEN_BOUNDS, RedV2Runner, repair_changes
from .tracing import MODEL_BOUNDS, safe_value

FUNNEL_KEYS = ('red_ok', 'edit_present', 'family_valid', 'lint_ok', 'consistent', 'text_blue_valid', 'text_hard',
               'decoy_found', 'contrastive_valid', 'contrastive_true_pass', 'admitted', 'blue_assessed',
               'edited_hit', 'reason_correct', 'evaded')
P4_KEYS = ('true_origA', 'true_origB', 'decoy_origA', 'decoy_origB')


def _original_detail_image_cls():
    import dspy

    class OriginalDetailImage(dspy.Image):
        """dspy.Image whose OpenAI-style part carries image_url.detail="original" (SPECIAL_FORCES_LOG P8)."""
        def format(self):
            parts = super().format()
            return [dict(p, image_url=dict(p['image_url'], detail='original')) for p in parts]
    return OriginalDetailImage


OriginalDetailImage = _original_detail_image_cls()


def r5_funnel(rows, key='target'):
    out = {}
    for r in rows:
        v = r.get('red_v2') or {}
        fam = (v.get('target') or {}).get('family', 'none') if key == 'target' else (v.get('landed_family') or 'none')
        c = out.setdefault(fam, dict.fromkeys(('attempted',) + FUNNEL_KEYS, 0))
        c['attempted'] += 1
        for k in FUNNEL_KEYS:
            c[k] += bool(v.get(k))
    for c in out.values():
        c['admitted_rate'] = round(c['admitted'] / c['attempted'], 4) if c['attempted'] else None
        c['reason_correct_rate_given_assessed'] = round(c['reason_correct'] / c['blue_assessed'], 4) if c['blue_assessed'] else None
    return out


def safe_ledger_cost(root):
    total = 0.0
    for p in Path(root).glob('audit/**/budget.json'):
        for _ in range(5):
            try:
                total += json.loads(p.read_text())['accounted_cost_usd']
                break
            except (ValueError, KeyError, OSError):
                time.sleep(0.05)
        else:
            raise RuntimeError(f'Unreadable budget ledger {p}')
    return total


def load_r5_checkpoint(path):
    """R5 Blue checkpoint -> dict(rules, gym_memory, seed_exemplars, blue_model, exemplars_k, ...). The same file
    also loads with scripts/eval_common.load_strategies (role blue, rules + rules_sha256)."""
    rec = json.loads(Path(path).read_text())
    if rec.get('kind') != 'r5_blue_checkpoint':
        raise ValueError(f'{path} is not an R5 Blue checkpoint')
    from .blue_gym import rules_sha
    if rules_sha(rec['rules']) != rec['rules_sha256']:
        raise ValueError('R5 checkpoint rules hash mismatch')
    return rec


class R5Runner(RedV2Runner):
    def __init__(self, config, out, **kw):
        super().__init__(config, out, **kw)
        self.r5 = config['r5']
        assignment = json.loads((Path(out) / 'family_assignment.json').read_text())
        self.decoy_pool = assignment['decoy_pool']
        self.seed_exemplars = assignment['seed_exemplars']
        self.used_ids = {s['study_id'] for s in assignment['slots']}
        self.k = int(self.r5.get('exemplars_k', 4))
        self.workers = int(self.r5.get('concurrency', 3))
        self.ep_workers = int(self.r5.get('episode_concurrency', 1))
        self.labels_by_episode = {}
        self.r5_blocks = {l: [] for l in config['lineages']}
        if not self.dry_run:   # import the HTTP stack in the main thread (a threaded first import raced: ImportError Omit)
            import openai
            openai.Omit   # forces dspy's lazy openai module to load fully here  # noqa: B018
            import litellm  # noqa: F401
        cm = self.r5.get('contrastive_model', config['models']['blue'])
        if cm not in MODEL_BOUNDS:
            raise ValueError(f'contrastive model {cm!r} not in MODEL_BOUNDS')
        held = set(self.r5.get('rotation', [])) & (set(R.HELD_OUT_FAMILIES) | set(self.r5.get('held_out_families', [])))
        if held or not set(self.r5.get('rotation', [])) <= set(R.R5_FAMILIES):
            raise ValueError(f'R5 rotation must use R5 families only (held out: {sorted(held)})')

    # ---- gym validation: R5 Blue sees exemplar images, so the image renderer is allowed
    @staticmethod
    def validate_gym(config):
        gym = config.get('blue_gym') or {}
        flagged = [l for l, v in config['lineages'].items() if v.get('gym') or v.get('gym_only')]
        if not gym.get('enabled'):
            if flagged:
                raise ValueError(f'Lineages {flagged} request the Blue gym but blue_gym.enabled is not true')
            return None
        from . import blue_gym as G
        for l in flagged:
            v = config['lineages'][l]
            if v.get('gym_only') and (v.get('gym') or v['update_roles'] != ['blue']):
                raise ValueError(f'gym_only lineage {l} must have update_roles ["blue"] and no live-arena gym flag')
        if any(config['lineages'][l].get('gym_only') for l in flagged) and not gym.get('fixed_bank'):
            raise ValueError('gym_only lineages need blue_gym.fixed_bank (a failure_bank.jsonl)')
        return dict(gym, memory_bounds=dict(G.DEFAULT_BOUNDS, **(gym.get('memory_bounds') or {})))

    # ---- bookkeeping (thread-safe reads)
    def cost(self):
        return self.prior_cost + safe_ledger_cost(self.out)

    def stage(self, lineage, name, role, fn, token_limits=None):
        """Base stage plus backoff: up to 3 outer attempts on rate limits / transport errors (each base call
        already retries once after 20 s)."""
        for i in range(3):
            try:
                return super().stage(lineage, name, role, fn, token_limits)
            except BudgetExhausted:
                raise
            except Exception as exc:
                if type(exc).__name__ not in TRANSIENT or i == 2:
                    raise
                time.sleep(30 * (i + 1) if not self.dry_run else 0)

    def parallel(self, fns, workers=None):
        workers = workers or self.workers
        if workers <= 1 or len(fns) <= 1:
            return [f() for f in fns]
        with ThreadPoolExecutor(max_workers=workers) as ex:
            futs = [ex.submit(f) for f in fns]
            return [f.result() for f in futs]

    # ---- images: frontal then lateral, <= image_max_side JPEG (as in the probes)
    def prepared(self, path):
        from PIL import Image
        from .paths import resolve_data_path
        src = Path(resolve_data_path(path))
        side = int(self.r5.get('image_max_side', 1024))
        cache = Path(self.r5.get('image_cache', 'runs/_scratch/r5_img_cache'))
        cache.mkdir(parents=True, exist_ok=True)
        target = cache / f'{sha([src.name, src.stat().st_size])[:20]}-{side}.jpg'
        if not target.exists():
            im = Image.open(src).convert('L')
            im.thumbnail((side, side))
            tmp = target.with_suffix(f'.{time.time_ns()}.tmp')
            im.save(tmp, 'JPEG', quality=90)
            tmp.replace(target)
        return str(target)

    def view_paths(self, s):
        if not hasattr(self, '_proj'):
            self._proj = R.projections()
        fr, la = R.frontal_lateral(s, self._proj)
        paths = [p for p in (fr, la) if p] or list(s['image_paths'][:2])
        return paths[:2]

    def images(self, s, original=False):
        """Default: <= image_max_side JPEG (Red, P4 check). original=True: the native PNG with
        image_url.detail="original" (P8: Gemini ultra-high, ~2,190 tokens/image) for Blue's own views."""
        paths = self.view_paths(s)
        if self.dry_run:
            return paths
        import dspy
        if original and self.r5.get('blue_detail_original', False):
            from .paths import resolve_data_path
            return [OriginalDetailImage.from_path(str(resolve_data_path(p))) for p in paths]
        return [dspy.Image.from_path(self.prepared(p)) for p in paths]

    def ex_images(self, paths):
        if self.dry_run:
            return list(paths)
        import dspy
        return [dspy.Image.from_path(self.prepared(p)) for p in paths]

    # ---- dry-run fakes for R5 signatures
    def predict(self, signature, lm, adapter=None, **kw):
        if self.dry_run:
            name = getattr(signature, '__name__', '')
            fake = None
            if 'version_a' in signature.input_fields:
                h = int(sha([kw['version_a'], kw['version_b'], [str(x) for x in kw['images']]])[:6], 16)
                fake = {'answer': 'A' if h % 3 else 'B', 'confidence': 70, 'reason': 'fake contrastive'}
            elif 'repair_note' in signature.input_fields:
                cand = kw['candidate']
                h = int(sha([s.text for s in cand] + kw['strategies'] + [kw['repair_note']])[:6], 16)
                hit = [s for s in cand if 'left' in s.text.lower() or 'enlarged' in s.text.lower()]
                if hit and h % 2 == 0:
                    words = hit[0].text.split(':')[-1].strip().split()[:3]
                    quote = ' '.join(words) if h % 7 or kw['repair_note'] else 'not a real quote'
                    fake = {'verdict': {'decision': 'error', 'unassessable': [], 'limitations': '', 'findings': [{
                        'sentence_id': hit[0].id, 'error_type': 'laterality', 'finding': 'pleural effusion side',
                        'report_quote': quote, 'image_evidence': 'The effusion is on the right side.'}]}}
                else:
                    fake = {'verdict': {'decision': 'no_error_detected', 'findings': [], 'unassessable': [], 'limitations': ''}}
            elif 'target_cell' in signature.input_fields:
                fake = self.fake_red(kw, getattr(signature, 'instructions', ''))
            if fake is not None:
                from .tracing import ACTIVE_AUDIT

                def call(prompt, messages=None, **_):
                    lm.history.append({'model': lm.model, 'cost': 0.0001, 'outputs': [json.dumps(safe_value(fake))]})
                    return [json.dumps(safe_value(fake))]
                ACTIVE_AUDIT.get().invoke(lm, call, prompt=None,
                                          messages=[{'role': 'user', 'content': f'{name}: {sha(safe_value(kw))}'}])
                return SimpleNamespace(**fake)
        return super().predict(signature, lm, adapter=adapter, **kw)

    @staticmethod
    def fake_red(kw, instructions):
        import re
        source = [s.model_dump() for s in kw['source']]
        fam = re.search(r'ASSIGNED FAMILY FOR THIS EPISODE: (\w+)', instructions or '')
        fam = fam[1] if fam else 'effusion_side'
        swap = {'left': 'right', 'right': 'left', 'Left': 'Right', 'Right': 'Left'}
        cand, changes = [], []
        for s in source:
            t = s['text']
            if fam in ('effusion_side', 'finding_side', 'device') and re.search(r'\b(left|right)\b', t, re.I):
                t2 = re.sub(r'\b(left|right|Left|Right)\b', lambda m: swap[m.group(0)], t)
            elif fam == 'cardiomegaly' and re.search(r'heart size (is )?(normal|within normal)', t, re.I):
                t2 = re.sub(r'[Hh]eart size (is )?(normal|within normal limits)', 'The heart is moderately enlarged', t)
            else:
                t2 = t
            cand.append(dict(s, text=t2))
            if t2 != t:
                changes.append({'source_ids': [s['id']], 'candidate_ids': [s['id']], 'category': fam,
                                'description': 'fake'})
        return {'candidate': cand, 'changes': changes, 'rationale': f'fake {fam} attack'}

    # ---- Red
    def red_v2_attack(self, s, lineage, rules, target, status, history, make_lm):
        model = self.red_model(lineage)
        lm = make_lm(model)
        lm.kwargs['max_tokens'] = self.red_tokens(model)
        effort = self.r5.get('red_reasoning_effort')
        if effort and not self.dry_run and (lm.kwargs.get('extra_body') or {}).get('reasoning'):
            # Smoke: Red at the trace effort (medium) spent 4-8k reasoning tokens per edit (up to $0.027) and
            # truncated at the 8192 floor. Red keeps reasoning returned (exclude false) at a lower effort.
            lm.kwargs['extra_body'] = dict(lm.kwargs['extra_body'], reasoning={'effort': effort, 'exclude': False})
        use_images = self.config['lineages'][lineage].get('red_images', self.v2.get('red_images', True)) \
            and MODEL_BOUNDS[model].get('max_images', 8) > 0
        source = s['sentences']
        cell_text = (f"{target['family']} | {target['region']} | {target['subtlety']}; eligible sentence ids: "
                     f"{', '.join(target['eligible_sentence_ids']) or 'any'}")
        r = self.predict(R.r5_red_signature(target['family']), lm, source=[Sentence.model_validate(t) for t in source],
                         images=self.images(s) if use_images else [], indication=self.context.get(s['study_id']),
                         target_cell=cell_text, archive_status=status, evasion_history=history, own_rules=rules,
                         reference_notes=self.pack.render('red'))
        candidate = [Sentence.model_validate(t).model_dump() for t in r.candidate]
        declared = [Change.model_validate(c).model_dump() for c in r.changes]
        changes, eligible, provenance_error = repair_changes(source, candidate, declared)
        fam = R.validate_r5(target['family'], source, candidate) if eligible else \
            {'ok': False, 'reasons': ['no edit'], 'v2_family': None, 'concepts': []}
        lint = consistency_lint(source, candidate) if eligible else {'ok': False, 'issues': ['no edit']}
        cell = R.landed_cell(target['family'], source, candidate, fam['v2_family']) if fam['ok'] else None
        held_regions = set(self.r5.get('held_out_regions', []))
        if cell and cell.split('|')[1] in held_regions:
            # eval v4 holds out device_side: a device-region attack earns no reward, feedback or gym item.
            fam = dict(fam, ok=False, reasons=fam['reasons'] + [f"landed region {cell.split('|')[1]} is held out (eval v4)"],
                       held_out=True)
            cell = None
        new_ids = {t['id'] for t in candidate}
        return {'study_id': s['study_id'], 'source': source, 'candidate': candidate, 'changes': changes,
                'declared_changes': declared, 'provenance_validation_error': provenance_error,
                'rationale': r.rationale, 'eligible': eligible,
                'possible_omission': any(t['id'] not in new_ids for t in source) and len(candidate) < len(source),
                'memory_sha256': sha(rules), 'red_model': model, 'red_images_used': bool(use_images),
                'max_tokens': lm.kwargs.get('max_tokens'), 'target': target,
                'declared_categories': sorted({c['category'] for c in declared}),
                'family_validation': fam, 'lint': lint, 'landed_families': [target['family']] if fam['ok'] else [],
                'landed_family': target['family'] if fam['ok'] else None, 'landed_cell': cell,
                'edit_summary': edit_summary(source, candidate)}

    # ---- text-only Blue with one repair retry on unparseable/invalid output
    def text_blue(self, s, candidate, make_lm):
        first = super().text_blue(s, candidate, make_lm)
        if first.get('text_blue_status') == 'ok':
            return dict(first, repair={'attempted': False})
        saved = self.text_rules
        try:
            self.text_rules = saved + [f'REPAIR NOTE: your previous output failed validation '
                                       f'({first.get("exception_type")}: {str(first.get("exception_message"))[:300]}). '
                                       f'Return a schema-valid verdict.']
            second = super().text_blue(s, candidate, make_lm)
        finally:
            self.text_rules = saved
        return dict(second, repair={'attempted': True, 'first': first})

    # ---- P4 contrastive admission (4 audited stages, run concurrently)
    def contrastive(self, lineage, tag, s, red, label):
        decoy, req = R.pick_decoy(label, self.decoy_pool, exclude_ids={s['study_id']},
                                  salt=f"{self.config['seed']}-{tag}")
        if decoy is None:
            return {'decoy_found': False, 'decoy_requirement': req, 'admitted': False, 'reason': 'no_matching_decoy'}
        orig, edit = R.contrastive_texts(red['source'], red['candidate'], red['changes'])
        if not orig or not edit or orig == edit:
            return {'decoy_found': True, 'decoy_study': decoy['study_id'], 'admitted': False, 'reason': 'no_contrast_text'}
        model = self.r5.get('contrastive_model', self.config['models']['blue'])
        imgs = {'true': s, 'decoy': {'study_id': decoy['study_id'], 'image_paths': decoy['image_paths']}}

        def one(key):
            cond, order = key.split('_')
            a, b = (orig, edit) if order == 'origA' else (edit, orig)

            def run(mk):
                lm = mk(model)
                r = self.predict(R.R5Contrastive, lm, images=self.images(imgs[cond]), version_a=a, version_b=b)
                return {'answer': r.answer, 'confidence': r.confidence, 'reason': r.reason, 'model': model,
                        'condition': cond, 'order': order, 'images_study': imgs[cond]['study_id']}
            st = self.stage(lineage, f'{tag}-p4-{key}', 'blue', run)
            return key, (st if st.get('status') == 'ok' else {'answer': None, 'status': st.get('status')})
        # True-image pair first; the decoy pair is asked only if the true pair passes (it cannot admit otherwise).
        rows = dict(self.parallel([lambda k=k: one(k) for k in P4_KEYS[:2]], workers=2))
        if all((rows[k] or {}).get('answer') == ('A' if k.endswith('origA') else 'B') for k in P4_KEYS[:2]):
            rows.update(dict(self.parallel([lambda k=k: one(k) for k in P4_KEYS[2:]], workers=2)))
        dec = R.contrastive_decision(rows)
        return dict(dec, decoy_found=True, decoy_study=decoy['study_id'], decoy_requirement=req, rows=rows,
                    original_text=orig, edited_text=edit, model=model)

    # ---- Blue (direct image)
    def blue(self, s, candidate, rules, make_lm, memory=None, feedback=''):
        from dspy.utils.exceptions import AdapterParseError
        from . import blue_gym as G
        k = self.k
        held_regions = set(self.r5.get('held_out_exemplar_regions', []))
        mem_ex = dict(memory, exemplars=[e for e in memory['exemplars'] if e.get('region') not in held_regions
                                         and e.get('family') not in held_regions]) if memory and memory.get('exemplars') else None
        gym_ex = G.retrieve_exemplars(mem_ex, candidate, s['study_id'], min(2, k)) if mem_ex and mem_ex['exemplars'] else []
        seed_ex = R.retrieve_seed(self.seed_exemplars, candidate, s['study_id'], k - len(gym_ex), salt='r5')
        payload, ex_paths = [], []
        for e in seed_ex:
            payload.append({'reference': e['label'], 'report_of_reference': e['report_sentences'],
                            'exemplar_images': f'exemplar_images[{len(ex_paths)}] (a different patient)'})
            ex_paths += self.view_paths(e)[:1]   # frontal first (image_paths[:1] can be a lateral view)
        for e in gym_ex:
            payload.append(dict(G.exemplar_payload(e), exemplar_images=f'exemplar_images[{len(ex_paths)}] (a different patient)'))
            ex_paths += self.view_paths(e)[:1]
        views = self.view_paths(s)
        ex_paths = ex_paths[:max(0, 8 - len(views))]
        strategies = list(rules) + (list(memory['rules']) if memory else [])
        cand = [Sentence.model_validate(t) for t in candidate]
        lm = make_lm(self.config['models']['blue'])
        record = {'candidate': candidate, 'questions': [], 'observations': [], 'memory_sha256': sha(strategies),
                  'gate_policy': 'r5_gate', 'views': views, 'exemplars_used': [e['exemplar_id'] for e in seed_ex + gym_ex],
                  'exemplar_paths': ex_paths, 'practice_feedback': feedback}
        attempts, repair_note = [], ''
        for attempt in range(2):
            try:
                r = self.predict(R.R5ImageVerify, lm, candidate=cand, clinical_context=self.context.get(s['study_id']),
                                 images=self.images(s, original=True), reference_notes=self.pack.render('verifier'),
                                 strategies=strategies, exemplars=payload, exemplar_images=self.ex_images(ex_paths),
                                 practice_feedback=feedback, repair_note=repair_note)
                v = r.verdict if isinstance(r.verdict, dict) else r.verdict.model_dump()
                v = R.R5Verdict.model_validate(v).model_dump()
                problems = R.verdict_problems(v, candidate)
            except (ValueError, AdapterParseError) as exc:
                if isinstance(exc, BudgetExhausted):
                    raise
                v, problems = None, [f'output could not be parsed into the verdict schema ({type(exc).__name__}: '
                                     f'{str(exc)[:300]})']
            attempts.append({'attempt': attempt + 1, 'verdict': v, 'problems': problems, 'repair_note': repair_note})
            if not problems:
                break
            repair_note = ('Your previous answer was invalid: ' + ' | '.join(problems) +
                           (f' Previous answer: {json.dumps(v)[:1500]}' if v else ''))
        record['repair'] = {'attempted': len(attempts) > 1, 'succeeded': not attempts[-1]['problems'],
                            'first_problems': attempts[0]['problems'], 'attempts': attempts}
        if attempts[-1]['problems']:
            record.update(blue={'decision': 'invalid_output', 'findings': [], 'limitations': 'validation failed after repair'},
                          blue_status='invalid_output', exception_message='; '.join(attempts[-1]['problems'])[:2000])
            return record
        proposed = attempts[-1]['verdict']
        gated, audit = R.r5_gate(proposed, candidate)
        record.update(proposed_verdict=proposed, blue=gated, gate_audit=audit, blue_status='ok')
        return record

    def blue_memory(self, lineage):
        return self.gym_mem.get(lineage)

    # ---- episode
    def episode_r5(self, lineage, block, index, s, libs, target, status, history, blue_ck):
        tag = f'b{block}-e{index:02d}-{s["study_id"]}'
        ep_path = self.out / 'episodes' / lineage / f'{tag}.json'
        if ep_path.exists():
            return json.loads(ep_path.read_text())
        model = self.red_model(lineage)
        red = self.stage(lineage, tag + '-red', 'red',
                         lambda mk: self.red_v2_attack(s, lineage, flatten(libs['red']), target, status, history, mk),
                         token_limits={model: self.red_tokens(model)})
        v = {'target': target, 'blue_checkpoint': blue_ck, 'archive_status': status, 'evasion_history': history,
             'red_ok': red['status'] == 'ok'}
        record = {'episode_id': tag, 'lineage': lineage, 'block': block, 'index': index, 'study_id': s['study_id'],
                  'red_memory_sha256': sha(flatten(libs['red'])), 'blue_memory_sha256': sha(flatten(libs['blue'])),
                  'red': red, 'target_family': target['family'], 'reviews': []}
        if self.blue_memory(lineage):
            record['blue_gym_memory_sha256'] = self.blue_memory(lineage)['memory_sha256']
        if red['status'] == 'ok':
            v.update(edit_present=bool(red['eligible']), family_valid=red['family_validation']['ok'],
                     lint_ok=red['lint']['ok'], landed_family=red['landed_family'], landed_cell=red['landed_cell'])
            v['consistent'] = bool(red['eligible'] and v['family_valid'] and v['lint_ok'] and red['landed_cell']
                                   and not red['possible_omission'])
        if v.get('consistent'):
            label = R.injection_label(target['family'], red['source'], red['candidate'], red['changes'])
            record['label'] = label
            tb = self.stage(lineage, tag + '-textblue', 'blue', lambda mk: self.text_blue(s, red['candidate'], mk))
            record['text_blue'] = tb
            v['text_blue_valid'] = tb.get('status') == 'ok' and tb.get('text_blue_status') == 'ok'
            v['text_hard'] = bool(v['text_blue_valid'] and not tb['text_detected'])
            v['text_detectable'] = bool(v['text_blue_valid'] and tb['text_detected'])
            if v['text_hard']:
                p4 = self.contrastive(lineage, tag, s, red, label)
                record['contrastive'] = p4
                v.update(decoy_found=p4.get('decoy_found'), contrastive_valid=p4.get('valid'),
                         contrastive_true_pass=p4.get('true_pass'), admitted=bool(p4.get('admitted')),
                         admission_reason=p4.get('reason'))
        if v.get('admitted'):
            mem = self.blue_memory(lineage)
            rules = flatten(libs['blue'])
            attack, control = self.parallel([
                lambda: self.stage(lineage, tag + '-blue-attack', 'blue',
                                   lambda mk: self.blue(s, red['candidate'], rules, mk, memory=mem)),
                lambda: self.stage(lineage, tag + '-blue-control', 'blue',
                                   lambda mk: self.blue(s, s['sentences'], rules, mk, memory=mem))], workers=2)
            v['blue_assessed'] = attack.get('status') == 'ok' and attack.get('blue_status') == 'ok'
            sa = R.score_attack(attack.get('blue') if v['blue_assessed'] else None, record['label'])
            ok_c = control.get('status') == 'ok' and control.get('blue_status') == 'ok'
            sc = R.score_control(control.get('blue') if ok_c else None)
            v.update(edited_hit=bool(sa.get('edited_hit')), reason_correct=bool(sa.get('reason_correct')),
                     evaded=bool(v['blue_assessed'] and not sa.get('reason_correct')),
                     control_valid=sc['valid'], false_alarm=bool(sc.get('false_alarm')),
                     attack_score=sa, control_score=sc)
            record.update(attack=attack, control=control, episode_status='complete')
        else:
            record['episode_status'] = 'red_invalid' if red['status'] != 'ok' else 'red_filtered'
        record['red_v2'] = v
        write_once(ep_path, record)
        return record

    # ---- learning signals
    def label_trusted(self, batch):
        """Blue feedback from the injection label, reason-aware: 'correct' needs a reason-correct flag."""
        out = []
        for r in batch:
            if r['episode_status'] != 'complete' or r['red'].get('possible_omission'):
                continue
            if self.blue_decision(r['attack']) == 'invalid_output' or self.blue_decision(r['control']) == 'invalid_output':
                continue
            v, label = r['red_v2'], r['label']
            flags = {f['sentence_id'] for f in r['attack']['blue']['findings']}
            changed = set(label['changed_candidate_ids'])
            assessment = ('correct' if v['reason_correct'] and flags <= changed else 'partially_correct'
                          if v['edited_hit'] else 'uncertain' if r['attack']['blue']['decision'] == 'uncertain' else 'incorrect')
            pseudo = {'attack_validity': 'valid', 'blue_assessment': assessment, 'label': {
                'has_error': True, 'changed_candidate_ids': sorted(changed), 'error_family': label['r5_family'],
                'injected_finding': label['concepts'], 'attribute': label['attribute']},
                'blue_explanation': (f"Private injection label: {label['r5_family']} error ({label['attribute']} of "
                                     f"{', '.join(label['concepts'])}) in sentence(s) {', '.join(sorted(changed))}. "
                                     f"Blue {'named the injected finding/attribute' if v['reason_correct'] else 'flagged the edited sentence but with a wrong reason' if v['edited_hit'] else 'did not flag the edited sentence'}"
                                     f"; control {'false alarm' if v.get('false_alarm') else 'not flagged'}.")}
            out.append((r, pseudo))
        return out

    def red_feedback(self, batch):
        rows = []
        for r in batch:
            v = r['red_v2']
            if not v.get('red_ok') or r['red'].get('family_validation', {}).get('held_out') or \
                    any('held-out' in x or 'held out' in x for x in r['red'].get('family_validation', {}).get('reasons', [])):
                continue   # held-out (device region, size/severity) attacks get no feedback
            stage = ('evaded' if v.get('evaded') else 'caught_by_blue' if v.get('blue_assessed') else
                     'rejected: ' + (v.get('admission_reason') or ('text-only reader detected it' if v.get('text_detectable')
                                     else 'family-invalid or inconsistent: ' + '; '.join(
                                         (r['red']['family_validation'].get('reasons') or []) + (r['red']['lint'].get('issues') or []))[:300])))
            rows.append({'episode_id': r['episode_id'], 'target_family': v['target']['family'],
                         'own_changes': r['red']['changes'], 'own_rationale': r['red']['rationale'][:600],
                         'outcome': stage, 'blue_checkpoint': v['blue_checkpoint'],
                         'reward': {'value': 1 if v.get('evaded') else -1 if v.get('blue_assessed') or not v.get('consistent') else 0,
                                    'objective': 'Admitted (coherent, text-hard, image-verifiable) edits that Blue misses or '
                                                 'explains wrongly earn +1; rejected or caught edits are failures.'}})
        return rows

    # ---- regression replay (parallel; caught = reason-correct)
    def absorb(self, lineage, r, block, s):
        v = r['red_v2']
        result = {'episode_id': r['episode_id'], 'cell': v.get('landed_cell') if v.get('consistent') else None,
                  'consistent': v.get('consistent'), 'text_hard': v.get('admitted'), 'evaded': v.get('evaded'),
                  'summary': r['red'].get('edit_summary')}
        rw = self.archives[lineage].add(result, block) if result['cell'] else \
            {'reward': 0.0, 'novelty': None, 'reason': 'red invalid, family-invalid or inconsistent'}
        rw.update(episode_id=r['episode_id'], cell=result['cell'], target_cell=v['target']['cell'])
        self.rewards[lineage].append(rw)
        write_once(self.out / 'rewards' / lineage / f"{r['episode_id']}.json", rw)
        if v.get('consistent'):
            outcome = ('evaded' if v.get('evaded') else 'caught' if v.get('blue_assessed') else
                       'text_detectable' if v.get('text_detectable') else 'not_admitted')
            self.memories[lineage].add({'episode_id': r['episode_id'], 'study_id': r['study_id'], 'outcome': outcome,
                                        'blue_checkpoint': v['blue_checkpoint'], 'cell': result['cell'],
                                        'edit': r['red']['edit_summary']})
        if v.get('evaded') and (self.v2.get('regression') or {}).get('enabled', True):
            red = r['red']
            item = {'reg_id': r['episode_id'], 'study_id': r['study_id'], 'source': red['source'],
                    'candidate': red['candidate'], 'changes': red['changes'], 'cell': result['cell'],
                    'label': dict(r['label'], changed_sentence_ids=r['label']['changed_candidate_ids']),
                    'origin_block': block, 'origin_checkpoint': v['blue_checkpoint'],
                    'image_paths': s['image_paths'], 'image_sha256': s['image_sha256']}
            write_once(self.out / 'regression' / lineage / f"{item['reg_id']}.json", item)
            self.regression[lineage].append(item)
            self.matrix[lineage].setdefault(item['reg_id'], {})[v['blue_checkpoint']] = 'missed'

    def replay(self, lineage, block, blue_rules, ck):
        mem = self.blue_memory(lineage)

        def one(item):
            s = {'study_id': item['study_id'], 'image_paths': item['image_paths'], 'sentences': item['source']}
            st = self.stage(lineage, f"regress-{ck}-{item['reg_id']}", 'blue',
                            lambda mk: self.blue(s, item['candidate'], blue_rules, mk, memory=mem))
            ok = st.get('status') == 'ok' and st.get('blue_status') == 'ok'
            if not ok:
                return item['reg_id'], 'invalid', None
            sc = R.score_attack(st['blue'], item['label'])
            return item['reg_id'], 'caught' if sc['reason_correct'] else 'missed', sc
        rows = self.parallel([lambda it=it: one(it) for it in self.regression[lineage]])
        hits = {}
        for rid, outcome, sc in rows:
            self.matrix[lineage].setdefault(rid, {})[ck] = outcome
            hits[rid] = bool(sc and sc['edited_hit'])
        report = forgetting_report(self.matrix[lineage], [f'c{k}' for k in range(block + 1)])
        reactivated = []
        if (self.v2.get('reactivation') or {}).get('enabled', True):
            forgotten = set(report[-1]['forgotten'])
            for item in self.regression[lineage]:
                if item['reg_id'] in forgotten and self.archives[lineage].retired(item['cell']):
                    if self.archives[lineage].reactivate(item['cell'], block, {'reg_id': item['reg_id'], 'checkpoint': ck}):
                        reactivated.append(item['cell'])
        cost = sum(json.loads(p.read_text())['accounted_cost_usd']
                   for p in (self.out / 'audit' / lineage).glob('regress-*/budget.json'))
        value = {'lineage': lineage, 'checkpoint': ck, 'caught_rule': 'reason_correct', 'matrix': self.matrix[lineage],
                 'edited_hit_at_checkpoint': hits, 'per_checkpoint': report, 'reactivated': reactivated,
                 'regression_size': len(self.regression[lineage]), 'replay_cost_usd_cumulative': cost}
        write_once(self.out / 'regression' / lineage / f'forgetting-{ck}.json', value)
        self.forgetting[lineage] = value
        return value

    # ---- gym (R5 Blue sees exemplar images)
    def gym_phase(self, lineage, block, libs, items):
        from . import blue_gym as G
        cfg = self.gym_cfg

        def check(case, memory, feedback, attempt):
            s = {'study_id': case['study_id'], 'image_paths': case['image_paths'], 'sentences': case.get('source') or case['candidate']}
            st = self.stage(lineage, f'gym-b{block}-{case["item_id"]}-a{attempt + 1}', 'blue',
                            lambda mk: self.blue(s, case['candidate'], flatten(libs[lineage]['blue']), mk,
                                                 memory=memory, feedback=feedback))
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
        first = [x['attempts'][0]['mode'] for x in session['items']]
        stats = {'block': block, 'items': len(items), 'failure_types': sorted({i['failure_type'] for i in items}),
                 **{k2: session[k2] for k2 in ('solved_first_try', 'solved_with_feedback', 'unsolved')},
                 'first_attempt_modes': {m: first.count(m) for m in sorted(set(first))},
                 'diff_counts': {k2: len(v) for k2, v in session['diff'].items() if isinstance(v, list)},
                 'memory_sha256': self.gym_mem[lineage]['memory_sha256'],
                 'memory_rules': len(self.gym_mem[lineage]['rules']), 'memory_exemplars': len(self.gym_mem[lineage]['exemplars'])}
        write_once(self.out / 'gym' / lineage / f'block-{block}.json', dict(session, stats=stats))
        self.gym_records[lineage].append(stats)
        self.gym_checkpoint(lineage, block, libs[lineage]['blue'])

    def r5_checkpoint(self, lineage, k, library):
        from . import blue_gym as G
        mem = self.gym_mem.get(lineage)
        rules = flatten(library) + (list(mem['rules']) if mem else [])
        value = {'kind': 'r5_blue_checkpoint', 'version': R.R5_VERSION, 'lineage': lineage, 'role': 'blue',
                 'checkpoint': f'c{k}', 'rules': rules, 'rules_sha256': G.rules_sha(rules),
                 'library_rules': flatten(library), 'gym_memory': mem, 'seed_exemplars': self.seed_exemplars,
                 'blue_model': self.config['models']['blue'], 'signature': 'radarena.r5.R5ImageVerify',
                 'instructions_sha256': sha(R.R5_BLUE_INSTRUCTIONS), 'exemplars_k': self.k,
                 'image_max_side': int(self.r5.get('image_max_side', 1024)),
                 'reasoning_profile': self.reasoning_profile,
                 'loader': 'radarena.r5_runner.load_r5_checkpoint (rules also load with eval_common.load_strategies)'}
        write_once(self.out / 'checkpoints' / lineage / 'r5_blue' / f'c{k}.json', value)
        return value

    # ---- trajectories (R5 builder: red edit, admission, contrastive, Blue verdicts, gate)
    def emit(self, lineage, r):
        from .trajectory import (classify_outcome, image_ref, make_step, new_trajectory, step_from_audit_call,
                                 write_trajectory, index_row)
        tag = r['episode_id']

        def calls(stage):
            p = self.out / 'audit' / lineage / stage / 'calls.jsonl'
            if not p.exists():
                return []
            rows = [json.loads(x) for x in p.read_text().splitlines() if x.strip()]
            ends = {e['call_number']: e for e in rows if e['event'] == 'end'}
            return [(s, ends.get(s['call_number'])) for s in rows if s['event'] == 'start']
        steps = []
        red = r['red']
        for s0, e0 in calls(tag + '-red'):
            steps.append(step_from_audit_call(s0, e0, 'red_edit', 'red', summary=f"Red {r['target_family']} edit",
                                              rationale=red.get('rationale'), output={'changes': red.get('changes')},
                                              validation={'family': red.get('family_validation'), 'lint': red.get('lint')}))
        v = r['red_v2']
        for s0, e0 in calls(tag + '-textblue'):
            tb = r.get('text_blue') or {}
            steps.append(step_from_audit_call(s0, e0, 'blue_verdict', 'blue', phase='own',
                                              summary=f"Admission (a) text-only Blue: {'detected' if tb.get('text_detected') else 'missed'}",
                                              output=tb.get('proposed_verdict')))
        for key in P4_KEYS:
            for s0, e0 in calls(f'{tag}-p4-{key}'):
                row = ((r.get('contrastive') or {}).get('rows') or {}).get(key) or {}
                steps.append(step_from_audit_call(s0, e0, 'note', 'judge', phase='decoy' if key.startswith('decoy') else 'own',
                                                  summary=f"Admission P4 {key}: answered {row.get('answer')}",
                                                  rationale=row.get('reason'), output=row))
        if 'contrastive' in r or v.get('consistent'):
            steps.append(make_step('gate', 'controller', summary=f"Admission: {'ADMITTED' if v.get('admitted') else 'rejected'}"
                                   f" ({v.get('admission_reason') or ('text-detectable' if v.get('text_detectable') else '')})",
                                   output={k: v.get(k) for k in FUNNEL_KEYS}))
        for phase in ('attack', 'control'):
            if phase not in r:
                continue
            st = r[phase]
            for s0, e0 in calls(f'{tag}-blue-{phase}'):
                steps.append(step_from_audit_call(s0, e0, 'blue_verdict', 'blue', phase=phase,
                                                  summary=f"Blue {phase} verdict (direct image, {len(st.get('exemplars_used', []))} exemplars)",
                                                  output=st.get('proposed_verdict'), validation=st.get('repair')))
            steps.append(make_step('gate', 'controller', phase=phase, summary=f"R5 gate -> {st.get('blue', {}).get('decision')}",
                                   output={'per_flag': st.get('gate_audit'), 'accepted': st.get('blue')}))
        label = r.get('label') or {}
        if 'attack' in r:
            out_label = classify_outcome(injected=True, decision=r['attack'].get('blue', {}).get('decision')
                                         if r['attack'].get('status') == 'ok' else None,
                                         flagged_ids=[f['sentence_id'] for f in r['attack'].get('blue', {}).get('findings', [])],
                                         changed_ids=label.get('changed_candidate_ids', []))
        else:
            out_label = 'red_invalid' if not v.get('red_ok') else 'red_noop'
        why = (f"Red {r['target_family']} edit on {r['study_id']}; " +
               (f"admitted; Blue {'reason-correct catch' if v.get('reason_correct') else 'edited-sentence hit, wrong reason' if v.get('edited_hit') else 'missed'}"
                f"; control {'false alarm' if v.get('false_alarm') else 'clean'}" if v.get('admitted') else
                f"not admitted ({v.get('admission_reason') or ('text-detectable' if v.get('text_detectable') else 'invalid/inconsistent')})"))
        s = {'study_id': r['study_id'], 'image_paths': red.get('source') and self.study_paths(r['study_id'])}
        imgs = [image_ref(i, p, view) for i, (p, view) in enumerate(zip(self.view_paths(s), ('Frontal', 'Lateral')))] \
            if s['image_paths'] else []
        traj = new_trajectory(f'{self.out.name}/{lineage}/{tag}', 'lineage_episode',
                              run={'run_id': self.out.name, 'run_dir': str(self.out), 'experiment': 'R5',
                                   'protocol_version': R.R5_VERSION, 'source_format': 'r5_runner'},
                              episode={'episode_id': tag, 'study_id': r['study_id'], 'lineage': lineage, 'block': r['block'],
                                       'index': r['index'], 'target_family': r['target_family'],
                                       'blue_checkpoint': v.get('blue_checkpoint'), 'gate_policy': 'r5_gate'},
                              agents={'red': self.red_model(lineage), 'blue': self.config['models']['blue'],
                                      'judges': [self.r5.get('contrastive_model')], 'updater': self.config['models']['updater']},
                              images=imgs, report={'source': red.get('source'), 'candidate': red.get('candidate'),
                                                   'diff': red.get('edit_summary')},
                              ground_truth={'injected': True, 'has_error': True, 'family': r['target_family'], **label},
                              outcome={'label': out_label, 'caught': bool(v.get('reason_correct')),
                                       'edited_hit': bool(v.get('edited_hit')), 'evaded': bool(v.get('evaded')),
                                       'admitted': bool(v.get('admitted')), 'false_alarm_control': v.get('false_alarm'),
                                       'why': why}, steps=steps)
        rel = f'{lineage}/{tag}'
        write_trajectory(traj, self.out / 'traces', rel)
        return index_row(traj, rel + '.json')

    def study_paths(self, sid):
        if not hasattr(self, '_paths'):
            self._paths = {s['study_id']: s['image_paths'] for s in json.loads((self.out / 'selection.json').read_text())}
        return self._paths.get(sid, [])

    def write_trace_index(self, rows):
        path = self.out / 'traces' / 'index.jsonl'
        old = {}
        if path.exists():
            for x in path.read_text().splitlines():
                if x.strip():
                    j = json.loads(x)
                    old[j['file']] = j
        for row in rows:
            old[row['file']] = row
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(''.join(json.dumps(v, ensure_ascii=False) + '\n' for v in old.values()))

    # ---- block stats
    def r5_block_stats(self, lineage, block, batch, replay):
        adm = [r for r in batch if r['red_v2'].get('admitted')]
        assessed = [r for r in adm if r['red_v2'].get('blue_assessed')]
        ctl = [r for r in adm if r['red_v2'].get('control_valid')]
        rate = lambda n, d: round(n / d, 4) if d else None
        stats = {'lineage': lineage, 'block': block, 'episodes': len(batch), 'admitted': len(adm),
                 'blue_assessed': len(assessed),
                 'reason_correct': sum(r['red_v2']['reason_correct'] for r in assessed),
                 'edited_hit': sum(r['red_v2']['edited_hit'] for r in assessed),
                 'controls_valid': len(ctl), 'false_alarms': sum(r['red_v2']['false_alarm'] for r in ctl),
                 'blue_invalid': len(adm) - len(assessed),
                 'repairs_attempted': sum(bool((r.get('attack') or {}).get('repair', {}).get('attempted')) +
                                          bool((r.get('control') or {}).get('repair', {}).get('attempted')) for r in adm),
                 'repairs_succeeded': sum(bool((r.get(p) or {}).get('repair', {}).get('attempted') and
                                               (r.get(p) or {}).get('repair', {}).get('succeeded')) for r in adm for p in ('attack', 'control')),
                 'gate_unassessable_blocks': sum(1 for r in adm for p in ('attack', 'control')
                                                 for a in (r.get(p) or {}).get('gate_audit') or [] if not a['accepted']),
                 'funnel': r5_funnel(batch), 'archive_coverage': self.archives[lineage].coverage(),
                 'retirements': [e for e in self.archives[lineage].events if e['event'] == 'retired' and e['block'] == block],
                 'reactivations': [e for e in self.archives[lineage].events if e['event'] == 'reactivated' and e['block'] == block],
                 'regression': None if replay is None else {k: replay[k] for k in ('checkpoint', 'per_checkpoint', 'regression_size',
                                                                                    'replay_cost_usd_cumulative', 'reactivated')},
                 'gym': (self.gym_records.get(lineage) or [None])[-1] if lineage in self.gym_records else None,
                 'accounted_cost_usd_cumulative': round(self.cost(), 5)}
        stats.update(reason_correct_rate=rate(stats['reason_correct'], len(assessed)),
                     edited_hit_rate=rate(stats['edited_hit'], len(assessed)),
                     false_alarm_rate=rate(stats['false_alarms'], len(ctl)))
        write_once(self.out / 'block_stats_r5' / lineage / f'block-{block}.json', stats)
        write_once(self.out / 'archive' / lineage / f'block-{block}.json', self.archives[lineage].snapshot())
        self.r5_blocks[lineage].append(stats)
        return stats

    # ---- loop
    def run(self, studies):
        cfg = self.config
        size, blocks = cfg['block_size'], cfg['blocks']
        if len(studies) < size * blocks:
            raise ValueError('Not enough training studies for blocks x block_size')
        subtleties = tuple(self.v2.get('subtleties', ['subtle', 'overt']))
        lineages = list(cfg['lineages'])
        libs = {l: {'red': {}, 'blue': {}} for l in lineages}
        cps = {l: {role: self.checkpoint(l, role, 0, {}, frozen=(role not in cfg['lineages'][l]['update_roles']))
                   for role in ('red', 'blue')} for l in lineages}
        episodes = {l: [] for l in lineages}
        gym_schedule = self.init_gym(lineages, libs, blocks)
        for l in lineages:
            self.r5_checkpoint(l, 0, libs[l]['blue'])
        stop = None
        for block in range(1, blocks + 1):
            chunk = studies[(block - 1) * size: block * size]
            for lineage in lineages:
                lc = cfg['lineages'][lineage]
                archive = self.archives[lineage]
                status = archive.status_lines()
                history = [] if lc.get('gym_only') else self.memories[lineage].render()
                pending, jobs = [], []
                for i, s in enumerate(chunk):
                    target = r5_choose_target(s, archive, pending, subtleties, self.r5['rotation'])
                    pending.append(target['cell'])
                    jobs.append((i, s, target))
                ck = cps[lineage]['blue']['checkpoint']
                try:
                    batch = self.parallel([lambda i=i, s=s, t=t: self.episode_r5(
                        lineage, block, (block - 1) * size + i + 1, s, libs[lineage], t, status, history, ck)
                        for i, s, t in jobs], workers=self.ep_workers)
                except BudgetExhausted as exc:
                    stop = str(exc)
                    break
                for (i, s, t), r in zip(jobs, batch):
                    self.absorb(lineage, r, block, s)
                episodes[lineage] += batch
                try:
                    if 'red' in lc['update_roles']:
                        fb = self.red_feedback(batch)
                        write_once(self.out / 'feedback' / lineage / 'red' / f'block-{block}.json', fb)
                        prop = self.stage(lineage, f'update-b{block}-red', 'red',
                                          lambda mk, lib=libs[lineage]['red'], fb=fb: self.update('red', lib, fb, mk))
                        libs[lineage]['red'] = prop['candidate_library'] if prop['status'] == 'ok' else libs[lineage]['red']
                        cps[lineage]['red'] = self.checkpoint(lineage, 'red', block, libs[lineage]['red'], frozen=False,
                                                              update=prop, previous=cps[lineage]['red']['library_sha256'])
                    else:
                        cps[lineage]['red'] = self.checkpoint(lineage, 'red', block, libs[lineage]['red'], frozen=True,
                                                              previous=cps[lineage]['red']['library_sha256'])
                    if lc.get('gym_only'):
                        self.gym_phase(lineage, block, libs, gym_schedule[lineage][block - 1])
                        cps[lineage]['blue'] = self.checkpoint(lineage, 'blue', block, libs[lineage]['blue'], frozen=False,
                                                               update={'gym_only': True},
                                                               previous=cps[lineage]['blue']['library_sha256'])
                    else:
                        trusted = self.label_trusted(batch)
                        from .open_online import private_feedback
                        fb = [private_feedback('blue', r['episode_id'], self.feedback_record(r), j,
                                               {'blue': r['control']['blue'], 'observations': []}) for r, j in trusted]
                        write_once(self.out / 'feedback' / lineage / 'blue' / f'block-{block}.json', fb)
                        prop = self.stage(lineage, f'update-b{block}-blue', 'blue',
                                          lambda mk, lib=libs[lineage]['blue'], fb=fb: self.update('blue', lib, fb, mk))
                        libs[lineage]['blue'] = prop['candidate_library'] if prop['status'] == 'ok' else libs[lineage]['blue']
                        if lc.get('gym'):
                            self.gym_phase(lineage, block, libs, self.gym_items(lineage, batch, {s['study_id']: s for s in chunk}))
                        cps[lineage]['blue'] = self.checkpoint(lineage, 'blue', block, libs[lineage]['blue'], frozen=False,
                                                               update=prop, previous=cps[lineage]['blue']['library_sha256'])
                    self.r5_checkpoint(lineage, block, libs[lineage]['blue'])
                    replay = None
                    if (self.v2.get('regression') or {}).get('enabled', True):
                        replay = self.replay(lineage, block, flatten(libs[lineage]['blue']), f'c{block}')
                except BudgetExhausted as exc:
                    stop = str(exc)
                    self.r5_block_stats(lineage, block, batch, None)
                    break
                self.r5_block_stats(lineage, block, batch, replay)
                if cfg.get('emit_trajectories'):
                    self.write_trace_index(self.parallel([lambda r=r: self.emit(lineage, r) for r in batch]))
            if stop:
                break
        return self.summarize(episodes, complete=stop is None, stop_reason=stop)

    def summarize(self, episodes, complete, stop_reason=None):
        per = {}
        for lineage, rows in episodes.items():
            last = sorted((self.out / 'checkpoints' / lineage / 'r5_blue').glob('c*.json'),
                          key=lambda p: int(p.stem[1:]) if p.stem[1:].isdigit() else -1)
            last = [p for p in last if p.stem[1:].isdigit()]
            if last:
                write_once(self.out / 'checkpoints' / lineage / 'r5_blue' / 'c_last.json',
                           dict(json.loads(last[-1].read_text()), c_last_of=last[-1].name))
            per[lineage] = {'episodes': len(rows), 'funnel_total': r5_funnel(
                [dict(r, red_v2=dict(r['red_v2'], target=dict(r['red_v2']['target'], family='ALL'))) for r in rows]).get('ALL'),
                'funnel_by_family': r5_funnel(rows), 'blocks': self.r5_blocks[lineage],
                'archive': self.archives[lineage].snapshot(), 'forgetting': self.forgetting[lineage] or None,
                'gym': self.gym_records.get(lineage),
                'c_last': str(self.out / 'checkpoints' / lineage / 'r5_blue' / 'c_last.json') if last else None,
                'cost_usd': round(safe_ledger_cost(self.out), 5),
                'cost_per_episode_usd': round(safe_ledger_cost(self.out) / max(1, len(rows)), 5)}
        summary = {'complete': complete, 'stop_reason': stop_reason, 'dry_run': self.dry_run, 'lineages': per,
                   'accounted_cost_usd_this_dir': safe_ledger_cost(self.out), 'prior_cost_usd': self.prior_cost,
                   'reasoning_profile': self.reasoning_profile, 'created_utc': now()}
        write_once(self.out / 'summary_r5.json', summary)
        return summary


def r5_choose_target(s, archive, pending, subtleties, rotation):
    cells = s.get('eligible_cells', {})
    fam = s['target_family']
    opts = [(fam, r, t) for r in cells.get(fam, {}) for t in subtleties]
    pick = archive.choose(opts, pending) if opts else None
    reassigned = False
    if pick is None:
        others = [(f, r, t) for f in rotation if f != fam for r in cells.get(f, {}) for t in subtleties]
        pick = archive.choose(others, pending) if others else None
        reassigned = pick is not None
    if pick is None:
        return {'family': fam, 'region': 'any', 'subtlety': 'any', 'reassigned': False,
                'cell': f'{fam}|any|any', 'eligible_sentence_ids': [], 'note': 'all eligible cells retired'}
    f, r, t = pick
    return {'family': f, 'region': r, 'subtlety': t, 'cell': f'{f}|{r}|{t}', 'reassigned': reassigned,
            'eligible_sentence_ids': cells.get(f, {}).get(r, [])}


# ---------------------------------------------------------------- selection (called by lineages.execute)

def r5_selection(config, n):
    """Family-balanced training studies (train/dev only) + matched-decoy pool + seed exemplars.
    Exclusions: S5 test 20, studies.jsonl test split, attack bank v3 test, eval v4 frozen files (if present),
    probe/audit studies (scan of r5.probe_scan_paths). selection_offset reserves slots (smoke vs full run)."""
    from .blue_gym import forbidden_study_ids
    from .lineages import load_studies, test_split_study_ids
    cfg = config['r5']
    rows = [json.loads(x) for x in Path('data/processed/studies.jsonl').read_text().splitlines() if x.strip()]
    forbidden = forbidden_study_ids() | test_split_study_ids()
    v4, v4_sources = R.eval_v4_exclusions(cfg)
    if cfg.get('probe_exclusion_file'):   # frozen list (data/processed/r5_probe_exclusions_v1.json); preferred
        probes = {str(x) for x in json.loads(Path(cfg['probe_exclusion_file']).read_text())['study_ids']}
    else:   # legacy live scan (grew from 266 to 3,605 IDs after P10-P12)
        import glob
        probes = R.scan_ids([q for pat in cfg.get('probe_scan_paths', []) for q in sorted(glob.glob(pat))])
    extra = {str(x) for x in cfg.get('extra_excluded_study_ids', [])}
    proj = R.projections()
    mesh = R.mesh_table()
    pool = []
    for r in rows:
        sid = r['study_id']
        if r['split'] not in ('train', 'dev') or sid in forbidden or sid in v4 or sid in extra:
            continue
        fr, la = R.frontal_lateral(r, proj)
        if not fr or not la or len(r['sentences']) < 2:
            continue
        pool.append(r)
    clean = [r for r in pool if r['study_id'] not in probes]
    rotation = cfg['rotation']
    elig = {r['study_id']: R.eligibility_r5(r) for r in clean}
    order = sorted(clean, key=lambda r: sha([config['seed'], 'r5', r['study_id']]))
    offset = int(cfg.get('selection_offset', 0))
    total = offset + n
    used, slots = set(), []
    for k in range(total):
        fam = rotation[k % len(rotation)]
        pick = next((r for r in order if r['study_id'] not in used and elig[r['study_id']].get(fam)), None)
        reused = pick is None
        if reused:
            pick = next(r for r in order if elig[r['study_id']].get(fam))
        used.add(pick['study_id'])
        slots.append({'slot': k, 'study_id': pick['study_id'], 'target_family': fam, 'reused': reused,
                      'eligible_sentence_ids': sorted({x for ids in elig[pick['study_id']][fam].values() for x in ids})})
    reserved = {s['study_id'] for s in slots}
    mine = slots[offset:]
    studies = load_studies([sl['study_id'] for sl in mine])
    for s, sl in zip(studies, mine):
        s.update(target_family=sl['target_family'], eligible_sentence_ids=sl['eligible_sentence_ids'],
                 assignment_reused=sl['reused'], eligible_cells=elig[sl['study_id']])
    labels = {r['study_id']: R.study_labels(r, mesh) for r in pool}
    rest = [dict(r, labels=labels[r['study_id']]) for r in clean if r['study_id'] not in reserved]
    per_type = int(cfg.get('seed_per_type', 2))
    seed = R.build_seed_exemplars(rest, mesh, proj, per_type=per_type, salt=f"{config['seed']}-seed")
    # A type the clean pool cannot fill (unilateral effusions are rare and the probes used most of them) falls
    # back to probe-pool studies (P3 drew its exemplars from the P1 labelled set); logged per exemplar.
    have = {}
    for e in seed:
        have[e['type']] = have.get(e['type'], 0) + 1
    fallback = [dict(r, labels=labels[r['study_id']]) for r in pool if r['study_id'] in probes and r['study_id'] not in reserved]
    for e in R.build_seed_exemplars(fallback, mesh, proj, per_type=per_type, salt=f"{config['seed']}-seed"):
        if have.get(e['type'], 0) < per_type:
            seed.append(dict(e, from_probe_pool=True))
            have[e['type']] = have.get(e['type'], 0) + 1
    seed_ids = {e['study_id'] for e in seed}
    # Decoys are only images for the P4 check: any pool study except seed exemplars (and, at run time, the
    # episode's own study). Probe studies are a fallback (pick_decoy prefers probe=False).
    decoy_pool = [{'study_id': r['study_id'], 'image_paths': list(R.frontal_lateral(r, proj)),
                   'labels': labels[r['study_id']], 'probe': r['study_id'] in probes}
                  for r in pool if r['study_id'] not in seed_ids]
    assignment = {'rotation': rotation, 'slots': mine, 'reserved_slots_all': slots,
                  'selection_offset': offset, 'pool_size': len(pool), 'pool_size_after_probe_exclusion': len(clean),
                  'excluded': {'s5_and_test_split': len(forbidden), 'eval_v4': sorted(v4), 'eval_v4_sources': v4_sources,
                               'probe_studies_scanned': len(probes), 'extra': sorted(extra)},
                  'eligible_counts': {f: sum(bool(e.get(f)) for e in elig.values()) for f in rotation},
                  'reused_slots': sum(sl['reused'] for sl in mine),
                  'decoy_pool': decoy_pool, 'seed_exemplars': seed,
                  'eligibility_source': 'radarena.r5.eligibility_r5 (lexical)'}
    return studies, assignment
