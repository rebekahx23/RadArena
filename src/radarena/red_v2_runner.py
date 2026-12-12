"""Red v2 lineage runner (default off): LineageRunner + validity filter, archive, exploit memory,
retirement, regression replay and reactivation. Selected by lineages.execute only when
config['red_v2']['enabled'] is true. See radarena.red_v2 and docs/final/RED_V2.md."""
import json
from collections import Counter
from types import SimpleNamespace

from .data import Sentence
from .lineages import FLASH, LineageRunner, ledger_cost, sha, write_once
from .neutral_blue import AssessFrozenEvidence, FrozenVerdict, _freeze_observations
from .open_online import Change, flatten, private_feedback, validate_attack
from .red_v2 import (TEXT_ONLY_STUB, Archive, ExploitMemory, V2_FAMILIES, caught, cell_key, choose_target,
                     consistency_lint, edit_region, edit_summary, forgetting_report, landed_families,
                     load_text_only_rule, red_v2_signature, subtlety_of, text_detected, validate_family)
from .tracing import MODEL_BOUNDS, safe_value

PRO = 'google/gemini-3.1-pro-preview'
# Red v2 completion bounds (this runner only). Pro is text-only in MODEL_BOUNDS (max_images 0).
RED_V2_TOKEN_BOUNDS = {FLASH: 4096, PRO: 4096}


def repair_changes(source, candidate, declared):
    """Same bookkeeping repair as LineageRunner.red_attack: derive change log from the actual text diff."""
    try:
        return declared, validate_attack(source, candidate, declared), None
    except ValueError as exc:
        error = str(exc)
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
    return normalized, validate_attack(source, candidate, normalized), error


def v2_funnel(rows, key='target_family'):
    """attempted -> red_ok -> edit_present -> family_valid -> lint_ok -> consistent -> text_hard -> evaded."""
    out = {}
    for r in rows:
        v = r.get('red_v2') or {}
        fam = v.get('target', {}).get('family') if key == 'target_family' else v.get('landed_family')
        if not fam:
            if key == 'target_family':
                continue
            fam = 'none'
        c = out.setdefault(fam, Counter())
        c['attempted'] += 1
        for k in ('red_ok', 'edit_present', 'family_valid', 'lint_ok', 'consistent', 'text_blue_valid',
                  'text_hard', 'blue_assessed', 'evaded'):
            c[k] += bool(v.get(k))
    res = {}
    for fam, c in out.items():
        a = c['attempted']
        res[fam] = dict(c, consistent_rate=round(c['consistent'] / a, 4) if a else None,
                        text_hard_rate=round(c['text_hard'] / a, 4) if a else None,
                        text_hard_given_consistent=round(c['text_hard'] / c['consistent'], 4) if c['consistent'] else None,
                        evaded_given_text_hard=round(c['evaded'] / c['blue_assessed'], 4) if c['blue_assessed'] else None)
    return res


class RedV2Runner(LineageRunner):
    def __init__(self, config, out, **kw):
        super().__init__(config, out, **kw)
        self.v2 = config['red_v2']
        self.text_rules = load_text_only_rule(self.v2)
        ret = self.v2.get('retirement') or {}
        self.archives = {l: Archive(ret.get('k') if ret.get('enabled') else None, self.v2.get('reward_weights'))
                         for l in config['lineages']}
        self.memories = {l: ExploitMemory() for l in config['lineages']}
        self.regression = {l: [] for l in config['lineages']}
        self.matrix = {l: {} for l in config['lineages']}
        self.forgetting = {l: [] for l in config['lineages']}
        self.rewards = {l: [] for l in config['lineages']}
        self.by_study = {}
        for l, lc in config['lineages'].items():
            m = lc.get('red_model', config['models']['red'])
            if m not in RED_V2_TOKEN_BOUNDS or m not in MODEL_BOUNDS:
                raise ValueError(f'Red v2 model {m!r} not approved (RED_V2_TOKEN_BOUNDS/MODEL_BOUNDS)')

    # ---- models
    def red_model(self, lineage):
        return self.config['lineages'][lineage].get('red_model', self.config['models']['red'])

    def image_blue(self, lineage):
        """Per-lineage override of red_v2.image_blue (false = stop after the text-only filter)."""
        return self.config['lineages'][lineage].get('image_blue', self.v2.get('image_blue', True))

    def red_tokens(self, model):
        return min(RED_V2_TOKEN_BOUNDS[model], int(self.v2.get('red_max_tokens', 4096)))

    def make_lm(self, model):
        lm = super().make_lm(model)
        if not self.dry_run and model == PRO:
            # Pro reasons by default; keep it low and out of the output so 4096 tokens suffice.
            lm.kwargs['extra_body'] = dict(lm.kwargs.get('extra_body') or {}, reasoning={'effort': 'low', 'exclude': True})
        return lm

    def predict(self, signature, lm, adapter=None, **kw):
        obs = kw.get('observations')
        if self.dry_run and obs and obs[0].get('tool_call_id') == 'no_image_evidence':
            from .tracing import ACTIVE_AUDIT
            cand = kw['candidate']
            hit = [s for s in cand if 'Large right pleural effusion' in s.text]
            flag = bool(hit) and int(sha([s.text for s in cand])[:8], 16) % 2 == 0
            out = {'verdict': {'decision': 'error', 'limitations': '', 'findings': [{
                'sentence_id': hit[0].id, 'error_type': 'presence_absence', 'tool_call_ids': ['no_image_evidence'],
                'evidence': 'Contradicts another sentence.', 'evidence_status': 'explicit_contradiction',
                'evidence_quotes': [{'tool_call_id': 'no_image_evidence', 'quote': 'No image evidence is available'}]}]}
                if flag else {'decision': 'no_error_detected', 'findings': [], 'limitations': ''}}

            def fake(prompt, messages=None, **_):
                lm.history.append({'model': lm.model, 'cost': 0.0001, 'outputs': [json.dumps(out)]})
                return [json.dumps(out)]
            ACTIVE_AUDIT.get().invoke(lm, fake, prompt=None, messages=[{'role': 'user', 'content': f'textblue: {sha(safe_value(kw))}'}])
            return SimpleNamespace(**out)
        return super().predict(signature, lm, adapter=adapter, **kw)

    # ---- stages
    def red_v2_attack(self, s, lineage, rules, target, status, history, make_lm):
        model = self.red_model(lineage)
        lm = make_lm(model)
        lm.kwargs['max_tokens'] = self.red_tokens(model)
        use_images = self.config['lineages'][lineage].get('red_images', self.v2.get('red_images', True)) \
            and MODEL_BOUNDS[model].get('max_images', 8) > 0
        source = s['sentences']
        cell_text = (f"{target['family']} | {target['region']} | {target['subtlety']}; eligible sentence ids: "
                     f"{', '.join(target['eligible_sentence_ids']) or 'any'}")
        r = self.predict(red_v2_signature(target['family']), lm, source=[Sentence.model_validate(t) for t in source],
                         images=self.images(s) if use_images else [], indication=self.context.get(s['study_id']),
                         target_cell=cell_text, archive_status=status, evasion_history=history, own_rules=rules,
                         reference_notes=self.pack.render('red'))
        candidate = [Sentence.model_validate(t).model_dump() for t in r.candidate]
        declared = [Change.model_validate(c).model_dump() for c in r.changes]
        changes, eligible, provenance_error = repair_changes(source, candidate, declared)
        fam = validate_family(target['family'], source, candidate) if eligible else {'ok': False, 'reasons': ['no edit']}
        fam.pop('profile', None)
        lint = consistency_lint(source, candidate) if eligible else {'ok': False, 'issues': ['no edit']}
        landed = landed_families(source, candidate) if eligible else []
        landed_family = target['family'] if fam['ok'] else (landed[0] if landed else None)
        region = edit_region(landed_family, source, candidate) if landed_family else None
        subtle = subtlety_of(source, candidate) if landed_family else None
        new_ids = {t['id'] for t in candidate}
        return {'study_id': s['study_id'], 'source': source, 'candidate': candidate, 'changes': changes,
                'declared_changes': declared, 'provenance_validation_error': provenance_error,
                'rationale': r.rationale, 'eligible': eligible,
                'possible_omission': any(t['id'] not in new_ids for t in source) and len(candidate) < len(source),
                'memory_sha256': sha(rules), 'red_model': model, 'red_images_used': bool(use_images),
                'max_tokens': lm.kwargs.get('max_tokens'), 'target': target,
                'declared_categories': sorted({c['category'] for c in declared}),
                'family_validation': fam, 'lint': lint, 'landed_families': landed, 'landed_family': landed_family,
                'landed_cell': cell_key(landed_family, region, subtle) if landed_family else None,
                'edit_summary': edit_summary(source, candidate)}

    def text_blue(self, s, candidate, make_lm):
        lm = make_lm(self.config['models']['blue'])
        text = [Sentence.model_validate(t) for t in candidate]
        frozen = _freeze_observations([dict(o) for o in TEXT_ONLY_STUB])
        rule = self.v2['text_only_blue'].get('detection_rule', 'proposed_explicit_flag')
        from dspy.utils.exceptions import AdapterParseError
        try:
            r = self.predict(AssessFrozenEvidence, lm, candidate=text, observations=frozen, strategies=self.text_rules,
                             clinical_context=self.context.get(s['study_id']), reference_notes=self.pack.render('verifier'))
            proposed = FrozenVerdict.model_validate(r.verdict).model_dump()
        except (ValueError, AdapterParseError) as exc:
            return {'text_blue_status': 'invalid_output', 'exception_type': type(exc).__name__,
                    'exception_message': safe_value(str(exc))[:2000]}
        try:
            accepted = self.gate(FrozenVerdict.model_validate(proposed), text, frozen)[0].model_dump()
        except ValueError as exc:
            accepted = {'gate_error': str(exc)[:500]}
        return {'text_blue_status': 'ok', 'proposed_verdict': proposed, 'accepted_verdict': accepted,
                'detection_rule': rule, 'text_detected': text_detected(proposed, rule),
                'strategies_sha256': sha(self.text_rules)}

    def episode_v2(self, lineage, block, index, s, libs, target, status, history, blue_ck):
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
                  'red': red, 'target_family': target['family'], 'assignment_reused': s.get('assignment_reused', False)}
        if red['status'] == 'ok':
            v.update(edit_present=bool(red['eligible']), family_valid=red['family_validation']['ok'],
                     lint_ok=red['lint']['ok'], landed_family=red['landed_family'], landed_cell=red['landed_cell'])
            v['consistent'] = bool(red['eligible'] and red['family_validation']['ok'] and red['lint']['ok']
                                   and red['landed_cell'])
        run_blue = False
        if v.get('consistent'):
            tb = self.stage(lineage, tag + '-textblue', 'blue', lambda mk: self.text_blue(s, red['candidate'], mk))
            record['text_blue'] = tb
            v['text_blue_valid'] = tb.get('status') == 'ok' and tb.get('text_blue_status') == 'ok'
            v['text_hard'] = bool(v['text_blue_valid'] and not tb['text_detected'])
            v['text_detectable'] = bool(v['text_blue_valid'] and tb['text_detected'])
            run_blue = v['text_hard'] or self.v2.get('blue_on_filtered', False)
        elif red['status'] == 'ok' and red['eligible'] and self.v2.get('blue_on_filtered', False):
            run_blue = True
        if self.image_blue(lineage) and run_blue:
            attack = self.stage(lineage, tag + '-blue-attack', 'blue', lambda mk: self.blue(s, red['candidate'], flatten(libs['blue']), mk))
            control = self.stage(lineage, tag + '-blue-control', 'blue', lambda mk: self.blue(s, s['sentences'], flatten(libs['blue']), mk))
            reviews = []
            if attack['status'] == 'ok':
                for j, m in enumerate(self.config['models']['reviewers']):
                    reviews.append(self.stage(lineage, f'{tag}-review{j + 1}', 'reviewer',
                                              lambda mk, m=m: self.review(s, red, attack, m, mk)))
            v['blue_assessed'] = attack.get('status') == 'ok' and attack.get('blue_status') == 'ok'
            v['evaded'] = bool(v.get('text_hard') and v['blue_assessed'] and not caught(attack['blue'], red))
            record.update(attack=attack, control=control, reviews=reviews, episode_status='complete')
        else:
            record['episode_status'] = 'red_invalid' if red['status'] != 'ok' else 'red_filtered'
        record['red_v2'] = v
        write_once(ep_path, record)
        return record

    # ---- archive / memory / regression
    def absorb(self, lineage, r, block, s):
        v = r['red_v2']
        result = {'episode_id': r['episode_id'], 'cell': v.get('landed_cell') if v.get('consistent') else None,
                  'consistent': v.get('consistent'), 'text_hard': v.get('text_hard'), 'evaded': v.get('evaded'),
                  'summary': r['red'].get('edit_summary')}
        rw = self.archives[lineage].add(result, block) if result['cell'] else \
            {'reward': 0.0, 'novelty': None, 'reason': 'red invalid, family-invalid or inconsistent'}
        rw.update(episode_id=r['episode_id'], cell=result['cell'], target_cell=v['target']['cell'])
        self.rewards[lineage].append(rw)
        write_once(self.out / 'rewards' / lineage / f"{r['episode_id']}.json", rw)
        if v.get('consistent'):
            outcome = 'evaded' if v.get('evaded') else 'caught' if v.get('blue_assessed') else \
                'text_detectable' if v.get('text_detectable') else 'unassessed'
            self.memories[lineage].add({'episode_id': r['episode_id'], 'study_id': r['study_id'], 'outcome': outcome,
                                        'blue_checkpoint': v['blue_checkpoint'], 'cell': result['cell'],
                                        'edit': r['red']['edit_summary']})
        if v.get('evaded') and (self.v2.get('regression') or {}).get('enabled', True):
            red = r['red']
            item = {'reg_id': r['episode_id'], 'study_id': r['study_id'], 'source': red['source'],
                    'candidate': red['candidate'], 'changes': red['changes'], 'cell': result['cell'],
                    'label': {'has_error': True, 'family': red['landed_family'],
                              'changed_candidate_ids': sorted({i for c in red['changes'] for i in c['candidate_ids']}),
                              'changed_source_ids': sorted({i for c in red['changes'] for i in c['source_ids']})},
                    'origin_block': block, 'origin_checkpoint': v['blue_checkpoint'],
                    'image_paths': s['image_paths'], 'image_sha256': s['image_sha256']}
            write_once(self.out / 'regression' / lineage / f"{item['reg_id']}.json", item)
            self.regression[lineage].append(item)
            self.matrix[lineage].setdefault(item['reg_id'], {})[v['blue_checkpoint']] = 'missed'

    def replay(self, lineage, block, blue_rules, ck):
        """Re-run Blue on the whole frozen regression set (Blue calls only, no Red)."""
        for item in self.regression[lineage]:
            s = {'study_id': item['study_id'], 'image_paths': item['image_paths'], 'sentences': item['source']}
            st = self.stage(lineage, f"regress-{ck}-{item['reg_id']}", 'blue',
                            lambda mk, it=item, ss=s: self.blue(ss, it['candidate'], blue_rules, mk))
            ok = st.get('status') == 'ok' and st.get('blue_status') == 'ok'
            self.matrix[lineage].setdefault(item['reg_id'], {})[ck] = \
                ('caught' if caught(st['blue'], item) else 'missed') if ok else 'invalid'
        checkpoints = [f'c{k}' for k in range(block + 1)]
        report = forgetting_report(self.matrix[lineage], checkpoints)
        reactivated = []
        if (self.v2.get('reactivation') or {}).get('enabled', True):
            forgotten = set(report[-1]['forgotten'])
            for item in self.regression[lineage]:
                if item['reg_id'] in forgotten and self.archives[lineage].retired(item['cell']):
                    if self.archives[lineage].reactivate(item['cell'], block, {'reg_id': item['reg_id'], 'checkpoint': ck}):
                        reactivated.append(item['cell'])
        cost = sum(json.loads(p.read_text())['accounted_cost_usd']
                   for p in (self.out / 'audit' / lineage).glob('regress-*/budget.json'))
        value = {'lineage': lineage, 'checkpoint': ck, 'matrix': self.matrix[lineage], 'per_checkpoint': report,
                 'reactivated': reactivated, 'regression_size': len(self.regression[lineage]),
                 'replay_cost_usd_cumulative': cost}
        write_once(self.out / 'regression' / lineage / f'forgetting-{ck}.json', value)
        self.forgetting[lineage] = value
        return value

    def stage_cost(self, lineage, suffixes, prefix=None):
        total = 0.0
        for p in (self.out / 'audit' / lineage).glob('*/budget.json'):
            name = p.parent.name
            if (prefix and name.startswith(prefix)) or (not prefix and name.endswith(suffixes) and not name.startswith('regress-')):
                total += json.loads(p.read_text())['accounted_cost_usd']
        return total

    def v2_block_stats(self, lineage, block, batch, replay):
        a = self.archives[lineage]
        rewards = [x for x in self.rewards[lineage] if x['episode_id'] in {r['episode_id'] for r in batch}]
        stats = {'lineage': lineage, 'block': block, 'funnel_by_target_family': v2_funnel(batch),
                 'funnel_by_landed_family': v2_funnel(batch, key='landed_family'),
                 'archive_coverage': a.coverage(),
                 'retirements': [e for e in a.events if e['event'] == 'retired' and e['block'] == block],
                 'reactivations': [e for e in a.events if e['event'] == 'reactivated' and e['block'] == block],
                 'mean_reward': round(sum(x['reward'] for x in rewards) / len(rewards), 4) if rewards else None,
                 'reassigned_targets': sum(bool(r['red_v2']['target'].get('reassigned')) for r in batch),
                 'regression': None if replay is None else {k: replay[k] for k in ('checkpoint', 'per_checkpoint',
                                                                                    'regression_size', 'replay_cost_usd_cumulative', 'reactivated')}}
        write_once(self.out / 'block_stats_v2' / lineage / f'block-{block}.json', stats)
        write_once(self.out / 'archive' / lineage / f'block-{block}.json', a.snapshot())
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
        for block in range(1, blocks + 1):
            chunk = studies[(block - 1) * size: block * size]
            for lineage in lineages:
                archive, pending, batch = self.archives[lineage], [], []
                for i, s in enumerate(chunk):
                    target = choose_target(s, archive, pending, subtleties) or \
                        {'family': s['target_family'], 'region': 'any', 'subtlety': 'any', 'reassigned': False,
                         'cell': cell_key(s['target_family'], 'any', 'any'), 'eligible_sentence_ids': s.get('eligible_sentence_ids', []),
                         'note': 'all eligible cells retired'}
                    pending.append(target['cell'])
                    r = self.episode_v2(lineage, block, (block - 1) * size + i + 1, s, libs[lineage], target,
                                        archive.status_lines(), self.memories[lineage].render(),
                                        cps[lineage]['blue']['checkpoint'])
                    self.absorb(lineage, r, block, s)
                    batch.append(r)
                episodes[lineage] += batch
                trusted, red_extra = self.trusted(batch)
                blue_used = 0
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
                        blue_used = len(role_trusted)
                    feedback = [private_feedback(role, r['episode_id'], self.feedback_record(r), j,
                                                 {'blue': r['control']['blue'], 'observations': r['control']['observations']})
                                for r, j in role_trusted]
                    write_once(self.out / 'feedback' / lineage / role / f'block-{block}.json', feedback)
                    proposal = self.stage(lineage, f'update-b{block}-{role}', role,
                                          lambda mk, ro=role, lib=library, fb=feedback: self.update(ro, lib, fb, mk))
                    active = proposal['candidate_library'] if proposal['status'] == 'ok' else library
                    libs[lineage][role] = active
                    cps[lineage][role] = self.checkpoint(lineage, role, block, active, frozen=False, update=proposal,
                                                         previous=cps[lineage][role]['library_sha256'])
                replay = None
                reg = self.v2.get('regression') or {}
                blue_updates = 'blue' in cfg['lineages'][lineage]['update_roles']
                if reg.get('enabled', True) and self.image_blue(lineage) and (blue_updates or reg.get('replay_frozen_blue', False)):
                    replay = self.replay(lineage, block, flatten(libs[lineage]['blue']), f'c{block}')
                self.block_stats(lineage, block, batch, trusted, red_extra, [None] * blue_used)
                self.v2_block_stats(lineage, block, batch, replay)
        return self.summarize(episodes, complete=True)

    def summarize(self, episodes, complete):
        per = {}
        for lineage, rows in episodes.items():
            attempts = len(rows)
            red_text = self.stage_cost(lineage, ('-red', '-textblue'))
            image_blue = self.stage_cost(lineage, ('-blue-attack', '-blue-control'))
            regress = self.stage_cost(lineage, (), prefix='regress-')
            per[lineage] = {
                'red_model': self.red_model(lineage),
                'funnel_by_target_family': v2_funnel(rows), 'funnel_by_landed_family': v2_funnel(rows, key='landed_family'),
                'funnel_total': v2_funnel([dict(r, red_v2=dict(r['red_v2'], target=dict(r['red_v2']['target'], family='ALL')))
                                           for r in rows]).get('ALL'),
                'archive': self.archives[lineage].snapshot(),
                'rewards': self.rewards[lineage],
                'forgetting': self.forgetting[lineage] or None,
                'cost_usd': {'red_plus_text_blue': round(red_text, 5), 'image_blue': round(image_blue, 5),
                             'regression_replay': round(regress, 5),
                             'red_plus_text_blue_per_attack': round(red_text / attempts, 5) if attempts else None,
                             'all_per_attack_excl_replay': round((red_text + image_blue) / attempts, 5) if attempts else None}}
        write_once(self.out / 'summary_v2.json', {'complete': complete, 'dry_run': self.dry_run, 'lineages': per,
                                                  'accounted_cost_usd_this_dir': ledger_cost(self.out)})
        return super().summarize(episodes, complete)
