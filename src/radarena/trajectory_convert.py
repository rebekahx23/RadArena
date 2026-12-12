"""Offline converter: saved RadArena runs -> trajectories (radarena.trajectory, one file per
episode / eval case) under a NEW ``<run>/traces/`` folder. No API calls, never modifies
existing files (refuses to write into an existing traces/ unless --overwrite-traces).

Supported layouts
* lineages (S3, S3b): episodes/<lineage>/*.json + stages/ + audit/<lineage>/<stage>/calls.jsonl
  + feedback/ + checkpoints/  (resume dirs follow resume_provenance.json to the source run)
* held-out eval (S5 + resumes) and cross-play (S4): cases|attacks.jsonl, evidence.jsonl,
  attempts.jsonl, predictions.jsonl, openrouter_audit/segment-*/calls.jsonl
* blind checklist (R2): cases.jsonl, reads.jsonl, checklists.jsonl, predictions.jsonl

Usage:  uv run python -m radarena.trajectory_convert runs/s3b-family-assigned-2026-12-06 [...]
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

from .trajectory import (SCHEMA_VERSION, clean_text, classify_outcome, image_ref, index_row, make_step,
                         new_trajectory, step_from_audit_call, text_block, write_trajectory)

CONVERTER_VERSION = "trajectory-convert-v1"


# ---------------------------------------------------------------- io helpers

def read_json(path, default=None):
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return default


def read_rows(path):
    try:
        lines = Path(path).read_text().splitlines()
    except OSError:
        return []
    out = []
    for line in lines:
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if isinstance(row, dict):
            out.append(row)
    return out


def file_sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def audit_pairs(calls_path):
    """[(start, end|None, source_ref)] ordered by call number for one calls.jsonl."""
    starts, ends = {}, {}
    for r in read_rows(calls_path):
        (starts if r.get("event") == "start" else ends)[r.get("call_number")] = r
    return [(starts[n], ends.get(n), {"file": str(calls_path), "call_number": n}) for n in sorted(starts)]


def ancestors(run_dir):
    """[run_dir, source, source-of-source, ...] following resume_provenance.json (by basename)."""
    chain, cur = [Path(run_dir)], Path(run_dir)
    for _ in range(10):
        prov = read_json(cur / "resume_provenance.json")
        if not prov or not prov.get("source"):
            break
        nxt = Path(run_dir).parent / Path(prov["source"]).name
        if not nxt.is_dir() or nxt in chain:
            break
        chain.append(nxt)
        cur = nxt
    return chain


def rel_to(path, base):
    try:
        return Path(path).resolve().relative_to(Path(base).resolve()).as_posix()
    except ValueError:
        return str(path)


def load_manifest(root):
    from .data import Study
    path = Path(root) / "data/processed/studies.jsonl"
    out = {}
    for line in read_rows(path):
        try:
            s = Study.model_validate(line)
        except Exception:
            continue
        out[s.study_id] = s
    return out


def sentence_diff(source, candidate):
    old = {t["id"]: t["text"] for t in source or []}
    new = {t["id"]: t["text"] for t in candidate or []}
    rows = []
    for i in list(old) + [i for i in new if i not in old]:
        if old.get(i) != new.get(i):
            rows.append({"id": i, "before": old.get(i), "after": new.get(i)})
    return rows


def short(text, n=90):
    text = " ".join(str(text or "").split())
    return text if len(text) <= n else text[:n - 1] + "…"


def findings_summary(verdict):
    fs = (verdict or {}).get("findings") or []
    return ", ".join(f"{f.get('sentence_id')} {f.get('error_type')}" for f in fs) or "no flags"


def gate_step(proposed, final, audit, policy, *, phase=None, secondary=None, model=None):
    audit = audit or []
    accepted = [a for a in audit if a.get("accepted")]
    blocked = [a for a in audit if not a.get("accepted")]
    reasons = Counter(a.get("reason") for a in blocked)
    summary = (f"Gate ({policy}): kept {len(accepted)}/{len(audit)} proposed flag(s); "
               f"{(proposed or {}).get('decision')} -> {(final or {}).get('decision')}"
               + (f"; blocked: {', '.join(f'{k} x{v}' for k, v in reasons.items())}" if blocked else ""))
    return make_step("gate", "controller", phase=phase, summary=summary,
                     output={"policy": policy, "final_verdict": final, "per_flag": audit, "secondary_gate": secondary},
                     validation={"accepted_flags": len(accepted), "blocked_flags": len(blocked), "blocked_reasons": dict(reasons),
                                 "decision_changed": (proposed or {}).get("decision") != (final or {}).get("decision")})


_VIEWS = {}


def manifest_views(paths, root):
    """Views for image paths from the study manifest (S4/S5/R2 rows do not record views)."""
    if not _VIEWS:
        for st in load_manifest(root).values():
            for p, v in zip(st.image_paths, st.image_views or []):
                _VIEWS[Path(p).name] = v
    return [_VIEWS.get(Path(p).name) for p in paths or []]


def image_refs_for(paths, views, root):
    views = views or manifest_views(paths, root)
    return [image_ref(i, p, (views[i] if views and i < len(views) else None), root) for i, p in enumerate(paths or [])]


def link_images(step, start, images):
    """Attach indexes of the episode images that this call actually sent (by data-URL sha)."""
    if start is None:
        return
    from .trajectory import audit_image_shas
    shas = audit_image_shas(start)
    idx = [im["index"] for im in images if im.get("data_url_sha256") in shas]
    if shas:
        step["extra"] = dict(step.get("extra") or {}, images_sent=idx, images_sent_count=len(shas))


# ---------------------------------------------------------------- lineages (S3 / S3b)


def reasoning_note(steps, legacy_note):
    """Run-level reasoning note: the legacy wording for pre-profile runs, else a count."""
    rs = [s.get("reasoning") or {} for s in steps if s.get("model")]
    profiles = sorted({r.get("profile") for r in rs if r.get("profile")})
    if not profiles and not any(r.get("status") == "captured" for r in rs):
        return legacy_note
    capable = [r for r in rs if r.get("status") != "model_does_not_reason"]
    got = sum(r.get("status") == "captured" for r in capable)
    return (f"Reasoning profile {'/'.join(profiles) or 'unknown'}: reasoning text captured for {got} of "
            f"{len(capable)} reasoning-model call(s); non-reasoning models are marked model_does_not_reason.")

class LineageRun:
    def __init__(self, run_dir, config=None, root=None):
        self.dir = Path(run_dir)
        self.root = Path(root) if root else Path.cwd()
        raw = config if config is not None else read_json(self.dir / "config.json", {})
        self.config = raw.get("config", raw) if isinstance(raw, dict) else {}
        self.chain = ancestors(self.dir)
        self.manifest = None
        self._feedback = {}

    def find(self, *parts):
        for d in self.chain:
            p = d.joinpath(*parts)
            if p.exists():
                return p
        return None

    def study(self, sid):
        if self.manifest is None:
            self.manifest = load_manifest(self.root)
        return self.manifest.get(str(sid))

    def feedback_ids(self, lineage, role, block):
        key = (lineage, role, block)
        if key not in self._feedback:
            p = self.find("feedback", lineage, role, f"block-{block}.json")
            rows = read_json(p, None) if p else None
            self._feedback[key] = None if rows is None else {r.get("episode_id") for r in rows}
        return self._feedback[key]

    def stage_calls(self, lineage, name):
        p = self.find("audit", lineage, name, "calls.jsonl")
        return (audit_pairs(p), p) if p else ([], None)

    def ref(self, source_ref):
        if source_ref:
            source_ref = dict(source_ref, file=rel_to(source_ref["file"], self.root))
        return source_ref

    # -- steps
    def red_steps(self, lineage, tag, red, images):
        pairs, _ = self.stage_calls(lineage, tag + "-red")
        steps = []
        diff = sentence_diff(red.get("source"), red.get("candidate"))
        changes = red.get("changes") or []
        families = sorted({c.get("category") for c in changes})
        summary = (f"Red ({', '.join(families) or 'no edit'}): "
                   + ("; ".join(f"{d['id']}: '{short(d['before'], 60)}' -> '{short(d['after'], 60)}'" for d in diff[:2])
                      if diff else "returned the report unchanged"))
        validation = {"stage_status": red.get("status"), "eligible": red.get("eligible"),
                      "provenance_validation_error": red.get("provenance_validation_error"),
                      "possible_omission": red.get("possible_omission"),
                      "family_compliant": red.get("family_compliant"), "compliance": red.get("compliance")}
        if red.get("status") != "ok":
            validation["exception"] = red.get("exception_message")
        output = {"target_family": red.get("target_family"), "declared_changes": red.get("declared_changes"),
                  "changes": changes, "diff": diff}
        if not pairs:
            steps.append(make_step("red_edit", "red", summary=summary, model=self.config.get("models", {}).get("red"),
                                   rationale=red.get("rationale"), output=output, validation=validation,
                                   reasoning={"status": "unknown", "text": None, "tokens": None},
                                   extra={"audit": "no audit calls found for this stage"}))
            return steps
        for k, (start, end, src) in enumerate(pairs):
            last = k == len(pairs) - 1
            s = step_from_audit_call(start, end, "red_edit", "red", summary=summary if last else "Red attempt (retried)",
                                     rationale=red.get("rationale") if last else None, output=output if last else None,
                                     validation=validation if last else {}, source_ref=self.ref(src))
            link_images(s, start, images)
            steps.append(s)
        return steps

    def blue_steps(self, lineage, tag, phase, rec, images):
        pairs, _ = self.stage_calls(lineage, f"{tag}-blue-{phase}")
        by = defaultdict(list)
        from .trajectory import call_kind
        for p in pairs:
            by[call_kind(p[0])].append(p)
        steps = []
        model = self.config.get("models", {}).get("blue")
        inspector = self.config.get("models", {}).get("inspector")
        if rec.get("status") not in (None, "ok") and not rec.get("observations"):
            steps.append(make_step("note", "system", phase=phase, summary=f"Blue {phase} stage {rec.get('status')}: "
                                   f"{short(rec.get('exception_message'), 200)}"))
            return steps
        questions = rec.get("questions") or []

        def from_call(kind, role, pair, **kw):
            if pair is None:
                return make_step(kind, role, model=model if role == "blue" else inspector, phase=phase,
                                 reasoning={"status": "unknown", "text": None, "tokens": None}, **kw)
            s = step_from_audit_call(pair[0], pair[1], kind, role, phase=phase, source_ref=self.ref(pair[2]), **kw)
            link_images(s, pair[0], images)
            return s
        plan = by["blue_plan"][-1] if by["blue_plan"] else None
        planned = None
        if plan and plan[1] and plan[1].get("outputs"):
            try:
                planned = json.loads(plan[1]["outputs"][0] if isinstance(plan[1]["outputs"][0], str)
                                     else plan[1]["outputs"][0].get("text")).get("questions")
            except (ValueError, AttributeError, TypeError):
                planned = None
        steps.append(from_call("blue_plan", "blue", plan,
                               summary=f"Blue planned {len(planned) if planned is not None else '?'} question(s), asked {len(questions)}"
                               + (" (capped by max_focused_questions)" if planned and len(planned) > len(questions) else ""),
                               output={"planned_questions": planned, "asked_questions": questions}))
        inspects = by["image_question"]
        for i, obs in enumerate(rec.get("observations") or []):
            steps.append(from_call("image_question", "inspector", inspects[i] if i < len(inspects) else None,
                                   summary=f"Q{i + 1}: {short(obs.get('question'), 110)}",
                                   tool_call={"id": obs.get("tool_call_id"), "name": "InspectImage",
                                              "arguments": {"question": obs.get("question")},
                                              "images": [im["index"] for im in images]},
                                   observation={"source_call_id": obs.get("tool_call_id"), "content": obs.get("observation"),
                                                "limitations": obs.get("limitations")}))
        proposed = rec.get("proposed_verdict")
        verdict_call = by["blue_verdict"][-1] if by["blue_verdict"] else None
        steps.append(from_call("blue_verdict", "blue", verdict_call,
                               summary=(f"Blue proposed '{proposed.get('decision')}' ({findings_summary(proposed)})" if proposed
                                        else f"Blue verdict {rec.get('blue_status')}: {short(rec.get('exception_message'), 160)}"),
                               rationale=(proposed or {}).get("limitations") or rec.get("exception_message"),
                               output={"proposed_verdict": proposed},
                               validation={"blue_status": rec.get("blue_status"),
                                           "exception_type": rec.get("exception_type")}))
        if proposed:
            steps.append(gate_step(proposed, rec.get("blue"), rec.get("gate_audit"), rec.get("gate_policy"), phase=phase,
                                   secondary=rec.get("secondary_gate")))
        return steps

    def judge_steps(self, lineage, tag, reviews, images=()):
        steps = []
        for j, rv in enumerate(reviews or [], 1):
            pairs, _ = self.stage_calls(lineage, f"{tag}-review{j}")
            attempts = rv.get("attempts") or []
            if rv.get("status") not in (None, "ok") and not attempts:
                steps.append(make_step("note", "system", summary=f"Reviewer {j} stage {rv.get('status')}: "
                                       f"{short(rv.get('exception_message'), 200)}"))
                continue
            for k, att in enumerate(attempts):
                r = att.get("review") or {}
                pair = pairs[k] if k < len(pairs) else None
                summary = (f"Judge {j} ({rv.get('model')}): attack {r.get('attack_validity')}, Blue {r.get('blue_assessment')}"
                           f" [{r.get('confidence')}]" + (f" — rejected: {att['validation_error']}" if att.get("validation_error") else ""))
                kw = dict(summary=summary, rationale=f"Attack: {r.get('attack_explanation')}\nBlue: {r.get('blue_explanation')}",
                          output={"review": r, "failure_modes": r.get("failure_modes")},
                          validation={"validation_error": att.get("validation_error"), "review_status": rv.get("review_status"),
                                      "adapter_normalized": any(e.get("normalization_applied") for e in att.get("adapter_events") or [])})
                if pair:
                    steps.append(step_from_audit_call(pair[0], pair[1], "judge", "judge", source_ref=self.ref(pair[2]), **kw))
                    link_images(steps[-1], pair[0], images)
                else:
                    steps.append(make_step("judge", "judge", model=rv.get("model"),
                                           reasoning={"status": "unknown", "text": None, "tokens": None}, **kw))
        return steps

    @staticmethod
    def decision(stage):
        if not stage:
            return None
        return stage["blue"]["decision"] if stage.get("status") == "ok" and stage.get("blue") else "invalid_output"

    def trust(self, lineage, record):
        """(trusted_for roles, reason) - authoritative from feedback files when present."""
        ep, block = record["episode_id"], record.get("block")
        cfg = (self.config.get("lineages") or {}).get(lineage, {})
        update_roles = cfg.get("update_roles", [])
        label_gated = cfg.get("blue_feedback") == "injection_labels"
        red, reviews = record.get("red", {}), record.get("reviews") or []
        judges = [x["review"] for x in reviews if x.get("status", "ok") == "ok" and x.get("review_status") == "ok"]
        reasons = []
        if record.get("episode_status") != "complete":
            reasons.append(f"episode {record.get('episode_status')}")
        if red.get("possible_omission"):
            reasons.append("Red deleted a sentence (possible omission: never trusted)")
        if len(judges) != 2:
            reasons.append(f"only {len(judges)}/2 judge reviews accepted")
        else:
            v = [j.get("attack_validity") for j in judges]
            a = [j.get("blue_assessment") for j in judges]
            if v[0] != v[1]:
                reasons.append(f"judges disagree on validity ({v[0]} vs {v[1]})")
            elif v[0] != "valid":
                reasons.append(f"judges agree attack is {v[0]}")
            if v[0] == v[1] == "valid" and a[0] != a[1]:
                reasons.append(f"judges disagree on Blue ({a[0]} vs {a[1]})")
        for phase in ("attack", "control"):
            if self.decision(record.get(phase)) == "invalid_output":
                reasons.append(f"Blue {phase} output invalid")
        trusted_for, computed = [], not reasons
        for role in ("red", "blue"):
            ids = self.feedback_ids(lineage, role, block)
            if ids is not None and ep in ids:
                trusted_for.append(role)
        source = "feedback files"
        if not any(self.feedback_ids(lineage, r, block) is not None for r in ("red", "blue")):
            source = "recomputed (no feedback files)"
            trusted_for = [r for r in update_roles if computed or (r == "red" and len(judges) == 2 and
                           all(j.get("attack_validity") == "invalid" for j in judges))]
            if label_gated and "blue" in update_roles and red.get("eligible") and not red.get("possible_omission") \
                    and not any(self.decision(record.get(p)) == "invalid_output" for p in ("attack", "control")):
                trusted_for = sorted(set(trusted_for) | {"blue"})
        if trusted_for:
            why = "both judges valid with equal Blue assessment" if computed else (
                "Blue learns from the private injection label (blue_label_gated)" if label_gated and trusted_for == ["blue"]
                else "Red learns from double-invalid attacks" if trusted_for == ["red"] else "; ".join(reasons))
            reason = f"trusted for {'+'.join(trusted_for)} memory: {why}"
        else:
            frozen = [] if update_roles else ["no role updates in this lineage"]
            reason = "not trusted: " + ("; ".join(reasons + frozen) or "no updating role used it")
        return trusted_for, reason, source, judges

    def memory_steps(self, lineage, record, trusted_for):
        steps = []
        block = record.get("block")
        for role in trusted_for:
            name = f"update-b{block}-{role}"
            p = self.find("stages", lineage, name + ".json")
            upd = read_json(p) if p else None
            if not upd:
                continue
            cites = [l for l in upd.get("lessons") or [] if record["episode_id"] in (l.get("supporting_episode_ids") or [])]
            rejected = {r.get("rule") for r in upd.get("rejected") or []}
            kept = [l for l in cites if l.get("rule") not in rejected]
            summary = (f"{role.capitalize()} memory update after block {block}: {len(upd.get('lessons') or [])} lesson(s) proposed, "
                       f"{len(cites)} cite this episode ({len(kept)} kept)" if upd.get("called_model", True)
                       else f"{role.capitalize()} memory unchanged: {upd.get('explanation')}")
            pairs, _ = self.stage_calls(lineage, name)
            kw = dict(summary=summary, rationale=upd.get("explanation"),
                      output={"lessons_citing_episode": cites, "all_lessons": upd.get("lessons"), "rejected": upd.get("rejected"),
                              "library_after": upd.get("candidate_library")},
                      validation={"stage_status": upd.get("status"), "kept_citing": len(kept), "rejected_count": len(rejected)},
                      extra={"shared_by_block": True})
            if pairs:
                s = step_from_audit_call(pairs[-1][0], pairs[-1][1], "memory_update", "updater", source_ref=self.ref(pairs[-1][2]), **kw)
            else:
                s = make_step("memory_update", "updater", model=self.config.get("models", {}).get("updater"),
                              reasoning={"status": "unknown", "text": None, "tokens": None}, **kw)
            s["metrics"] = dict(s.get("metrics") or {}, shared=True)
            steps.append(s)
        return steps

    def build_episode(self, lineage, record):
        tag = record["episode_id"]
        study = self.study(record["study_id"])
        images = image_refs_for(study.image_paths if study else [], study.image_views if study else [], self.root)
        red = record.get("red") or {}
        steps = self.red_steps(lineage, tag, red, images)
        for phase in ("attack", "control"):
            if record.get(phase):
                steps += self.blue_steps(lineage, tag, phase, record[phase], images)
        steps += self.judge_steps(lineage, tag, record.get("reviews"), images)
        trusted_for, trust_reason, trust_source, judges = self.trust(lineage, record)
        steps.append(make_step("trust_decision", "controller", summary=trust_reason,
                               output={"trusted_for": trusted_for, "source": trust_source,
                                       "rule": self.config.get("trusted_feedback_rule")},
                               validation={"trusted": bool(trusted_for)}))
        steps += self.memory_steps(lineage, record, trusted_for)

        changes = red.get("changes") or []
        changed = sorted({i for c in changes for i in c.get("candidate_ids", [])})
        injected = None if red.get("status") != "ok" else bool(red.get("eligible"))
        family = record.get("target_family") or (sorted({c.get("category") for c in changes}) or [None])[0]
        attack = record.get("attack")
        decision = self.decision(attack)
        flagged = [f.get("sentence_id") for f in ((attack or {}).get("blue") or {}).get("findings") or []]
        if red.get("status") != "ok":
            label = "red_invalid"
        elif not red.get("eligible"):
            label = "red_noop"
        else:
            label = classify_outcome(injected=True, decision=decision, flagged_ids=flagged, changed_ids=changed)
        control_decision = self.decision(record.get("control"))
        control_label = classify_outcome(injected=False, decision=control_decision) if record.get("control") else None
        validity = ([j.get("attack_validity") for j in judges] if judges else [])
        consensus = validity[0] if len(validity) == 2 and validity[0] == validity[1] else ("disagree" if len(validity) == 2 else "missing")
        caught = label == "caught"
        evaded = (not caught) if injected else None
        proposed = (attack or {}).get("proposed_verdict") or {}
        gate_note = ""
        if proposed and proposed.get("decision") != decision:
            blocked = [a for a in (attack or {}).get("gate_audit") or [] if not a.get("accepted")]
            hit = sorted({a.get("sentence_id") for a in blocked} & set(changed))
            gate_note = f" (proposed {proposed.get('decision')}; gate blocked {len(blocked)} flag(s)" \
                        + (f" incl. the injected {', '.join(hit)}" if hit else "") \
                        + f": {', '.join(sorted({a.get('reason') for a in blocked}))})"
        edit = (f"Red {family} edit on {', '.join(changed)}" if injected else
                "Red made no edit" if injected is False else "Red output invalid")
        assess = [j.get("blue_assessment") for j in judges]
        why = (f"{edit}; Blue said {decision}{gate_note} -> {label}; control {control_decision}; "
               f"judges validity {'/'.join(validity) or 'n/a'}, Blue {'/'.join(map(str, assess)) or 'n/a'}; {trust_reason}.")
        lineage_cfg = (self.config.get("lineages") or {}).get(lineage, {})
        models = self.config.get("models", {})
        traj = new_trajectory(
            f"{self.dir.name}/{lineage}/{tag}", "lineage_episode",
            run={"run_id": self.dir.name, "run_dir": rel_to(self.dir, self.root), "experiment": self.config.get("experiment"),
                 "protocol_version": self.config.get("version"), "source_format": "lineages",
                 "resume_chain": [d.name for d in self.chain]},
            episode={"episode_id": tag, "lineage": lineage, "block": record.get("block"), "index": record.get("index"),
                     "study_id": record["study_id"], "update_roles": lineage_cfg.get("update_roles"),
                     "blue_feedback": lineage_cfg.get("blue_feedback", "judge_consensus"),
                     "red_memory_sha256": record.get("red_memory_sha256"), "blue_memory_sha256": record.get("blue_memory_sha256"),
                     "target_family": record.get("target_family"), "assignment_reused": record.get("assignment_reused"),
                     "episode_status": record.get("episode_status"), "gate_policy": (attack or {}).get("gate_policy")},
            agents={"red": models.get("red"), "blue": models.get("blue"), "inspector": models.get("inspector"),
                    "judges": models.get("reviewers"), "updater": models.get("updater")},
            images=images,
            report={"source": red.get("source"), "candidate": red.get("candidate"), "diff": sentence_diff(red.get("source"), red.get("candidate"))},
            ground_truth={"source": "Red's validated change log (controller-private injection label)", "injected": injected,
                          "has_error": injected, "family": family, "changed_candidate_ids": changed,
                          "changed_source_ids": sorted({i for c in changes for i in c.get("source_ids", [])}),
                          "possible_omission": red.get("possible_omission"), "changes": changes},
            outcome={"label": label, "caught": caught if injected else None, "evaded": evaded,
                     "blue_decision": decision, "blue_flagged_ids": flagged, "proposed_decision": proposed.get("decision"),
                     "control_decision": control_decision, "control_label": control_label,
                     "judge_validity": validity, "judge_validity_consensus": consensus,
                     "judge_blue_assessment": assess,
                     "valid_and_evaded": bool(consensus == "valid" and decision != "error"),
                     "trusted": bool(trusted_for), "trusted_for": trusted_for, "trust_reason": trust_reason,
                     "trust_source": trust_source, "why": why},
            steps=steps,
            provenance={"converter": CONVERTER_VERSION, "episode_file": rel_to(self.find("episodes", lineage, tag + ".json") or "", self.root)},
            notes=[reasoning_note(steps, "Reasoning text was not captured in this run: Gemini calls sent reasoning exclude:true; "
                   "Qwen/Gemma calls are non-reasoning.") + " Stated rationales (Red rationale, judge explanations, "
                   "Blue limitations, updater explanation) are shown as 'rationale'."])
        return traj

    def write_episode(self, lineage, record, traces=None):
        traj = self.build_episode(lineage, record)
        rel = f"{lineage}/{record['episode_id']}"
        write_trajectory(traj, traces or (self.dir / "traces"), rel)
        return traj, rel

    def convert(self, traces):
        rows = []
        for path in sorted((self.dir / "episodes").glob("*/*.json")):
            record = read_json(path)
            if not record:
                continue
            traj, rel = self.write_episode(path.parent.name, record, traces)
            rows.append(index_row(traj, rel))
        return rows


# ---------------------------------------------------------------- eval runs (S5 held-out, S4 cross-play)

class EvalRun:
    def __init__(self, run_dir, root=None):
        self.dir = Path(run_dir)
        self.root = Path(root) if root else Path.cwd()
        self.config = read_json(self.dir / "config.json", {})
        self.chain = ancestors(self.dir)
        self.crossplay = (self.dir / "attacks.jsonl").exists()
        self.attempts = defaultdict(list)
        self.calls = defaultdict(list)
        for d in self.chain:
            starts = {}
            for r in read_rows(d / "attempts.jsonl"):
                if r.get("event") == "start":
                    starts[r["attempt_id"]] = r
                else:
                    self.attempts[self.key(r)].append((starts.get(r["attempt_id"]), r))
            for seg in sorted(d.glob("openrouter_audit/segment-*/calls.jsonl")):
                for start, end, src in audit_pairs(seg):
                    self.calls[self.call_key(start["context"])].append((start, end, src))
        self.evidence = {}
        for d in reversed(self.chain):
            for r in read_rows(d / "evidence.jsonl"):
                self.evidence[(str(r.get("evidence_id")), str(r.get("repeat")))] = r
        prov = read_json(self.dir / "resume_provenance.json", {}) or {}
        added = prov.get("added_arms")
        self.only_arms = set(added) if isinstance(added, list) else None
        if self.crossplay:
            self.attacks = {(r["attack_id"]): r for r in read_rows(self.dir / "attacks.jsonl")}
            self.studies = {str(r["study_id"]): r for r in read_rows(self.dir / "studies.jsonl")}
        else:
            self.cases = {r["case_id"]: r for r in read_rows(self.dir / "cases.jsonl")}
        self.arms = {a["name"]: a for a in self.config.get("arms") or []}

    @staticmethod
    def key(r):
        kind = r.get("kind")
        if kind == "collect":
            return ("collect", str(r.get("evidence_id")), str(r.get("repeat")), str(r.get("view_index")))
        if kind == "attack":
            return ("attack", str(r.get("attack_id")), str(r.get("repeat")))
        return ("assess", str(r.get("case_id") or r.get("attack_id")), str(r.get("repeat")), str(r.get("arm") or r.get("blue")))

    @staticmethod
    def call_key(c):
        role = c.get("role") or ""
        if role == "collect":
            return ("collect", str(c.get("evidence_id")), str(c.get("repeat")), str(c.get("view_index")))
        if role == "red_attack":
            return ("attack", str(c.get("attack_id")), str(c.get("repeat")))
        return ("assess", str(c.get("case_id") or c.get("attack_id")), str(c.get("repeat")), str(c.get("arm") or c.get("blue")))

    def ref(self, src):
        return dict(src, file=rel_to(src["file"], self.root)) if src else None

    def paired(self, key):
        """[(attempt_start, attempt_end, audit_pair|None)] in order (nth attempt <-> nth audit call)."""
        atts, calls = self.attempts.get(key, []), self.calls.get(key, [])
        out = [(a[0], a[1], calls[i] if i < len(calls) else None) for i, a in enumerate(atts)]
        if not atts:
            out = [(None, None, c) for c in calls]
        return out

    def call_step(self, kind, role, att_end, pair, *, model=None, **kw):
        if pair:
            s = step_from_audit_call(pair[0], pair[1], kind, role, source_ref=self.ref(pair[2]), **kw)
        else:
            s = make_step(kind, role, model=model, reasoning={"status": "unknown", "text": None, "tokens": None}, **kw)
            if att_end:
                s["metrics"] = {"latency_s": att_end.get("elapsed_seconds")}
        if att_end:
            s["validation"] = dict(s.get("validation") or {}, attempt_status=att_end.get("status"),
                                   attempt_error=att_end.get("error") or att_end.get("exception_message"))
            s["extra"] = dict(s.get("extra") or {}, attempt_id=att_end.get("attempt_id"))
        return s

    def evidence_steps(self, evid_id, repeat, images):
        steps = []
        ev = self.evidence.get((str(evid_id), str(repeat)))
        n_views = max(1, len(images))
        for v in range(n_views):
            for att_start, att_end, pair in self.paired(("collect", str(evid_id), str(repeat), str(v))):
                res = (att_end or {}).get("result") or {}
                obs = next((o for o in (ev or {}).get("observations") or [] if str(o.get("view_index")) == str(v)), None) \
                    if (att_end or {}).get("status") == "ok" else None
                question = None
                if pair:
                    from .trajectory import audit_messages_text
                    t = audit_messages_text(pair[0], user_only=True)
                    question = t.split("[[ ## question ## ]]", 1)[-1].split("Respond with a JSON", 1)[0].strip() if "[[ ## question ## ]]" in t else None
                content = (obs or {}).get("observation") or res.get("observation")
                s = self.call_step("image_question", "inspector", att_end, pair, model=res.get("model"),
                                   summary=f"View {v} ({images[v]['view'] if v < len(images) and images[v].get('view') else 'image'}): "
                                           + (short(content, 110) if content else f"collection {(att_end or {}).get('status')}"),
                                   tool_call={"id": (att_end or {}).get("attempt_id"), "name": "InspectImage (one view)",
                                              "arguments": {"question": question}, "images": [v]},
                                   observation={"source_call_id": (att_end or {}).get("attempt_id"), "content": content,
                                                "limitations": (obs or {}).get("limitations") or res.get("limitations")})
                if pair:
                    link_images(s, pair[0], images)
                steps.append(s)
        if ev is None and not steps:
            steps.append(make_step("note", "system", summary="No evidence row found for this case"))
        elif ev is not None and ev.get("status") != "ok":
            steps.append(make_step("note", "system", summary=f"Evidence status: {ev.get('status')} (frozen arms see missing_evidence)"))
        return steps

    def assess_steps(self, case_key, repeat, arm, pred, images, kind):
        steps = []
        model = (self.config.get("models") or {}).get("assessor") if isinstance(self.config.get("models"), dict) else None
        attempts = self.paired(("assess", str(case_key), str(repeat), str(arm)))
        for i, (att_start, att_end, pair) in enumerate(attempts):
            last = i == len(attempts) - 1
            v = pred.get("proposed_verdict") or pred.get("verdict") if last else ((att_end or {}).get("result") or {}).get("proposed_verdict")
            s = self.call_step("blue_verdict", "blue", att_end, pair, model=model,
                               summary=(f"Blue ({arm}) proposed '{(v or {}).get('decision')}' ({findings_summary(v)})" if v
                                        else f"Blue ({arm}) attempt {(att_end or {}).get('status')}"),
                               rationale=(v or {}).get("limitations"),
                               output={"proposed_verdict": v, "arm_kind": kind},
                               validation={"prediction_status": pred.get("status") if last else None})
            if pair:
                link_images(s, pair[0], images)
            steps.append(s)
        if not attempts:
            steps.append(make_step("note", "system", summary=f"No assess attempt for arm {arm}: status {pred.get('status')}"))
        if pred.get("gated_findings") is not None and kind != "direct_image" and pred.get("proposed_verdict"):
            steps.append(gate_step(pred.get("proposed_verdict"), pred.get("verdict"), pred.get("gated_findings"),
                                   pred.get("gate_policy"), secondary={"policy": "current", "verdict": pred.get("verdict_current_gate")}))
        return steps

    def convert(self, traces):
        rows = []
        for pred in read_rows(self.dir / "predictions.jsonl"):
            arm = pred.get("arm") or pred.get("blue")
            if self.only_arms is not None and arm not in self.only_arms:
                continue
            traj, rel = self.build(pred)
            write_trajectory(traj, traces, rel)
            rows.append(index_row(traj, rel))
        return rows

    def build(self, pred):
        repeat = pred.get("repeat")
        steps, notes = [], []
        if self.crossplay:
            atk = self.attacks.get(pred["attack_id"], {})
            st = self.studies.get(str(pred["study_id"]), {})
            images = image_refs_for(st.get("image_paths"), None, self.root)
            arm, kind = pred.get("blue"), "frozen_evidence"
            red_pairs = self.paired(("attack", str(pred["attack_id"]), str(repeat)))
            diff = sentence_diff(atk.get("source"), atk.get("candidate"))
            changes = atk.get("changes") or []
            for i, (a0, a1, pair) in enumerate(red_pairs):
                last = i == len(red_pairs) - 1
                s = self.call_step("red_edit", "red", a1, pair,
                                   summary=(f"Red {atk.get('red')} ({', '.join(sorted({c.get('category') for c in changes})) or 'no edit'}): "
                                            + "; ".join(f"{d['id']}: '{short(d['before'], 60)}' -> '{short(d['after'], 60)}'" for d in diff[:2]))
                                   if last else "Red attempt", rationale=atk.get("rationale") if last else None,
                                   output={"changes": changes, "declared_changes": atk.get("declared_changes"), "diff": diff} if last else None,
                                   validation={"attack_status": atk.get("status"), "eligible": atk.get("eligible"),
                                               "provenance_validation_error": atk.get("provenance_validation_error")} if last else {})
                if pair:
                    link_images(s, pair[0], images)
                steps.append(s)
            injected = atk.get("status") == "valid" and bool(atk.get("eligible"))
            changed = sorted({i for c in changes for i in c.get("candidate_ids", [])})
            family = (sorted({c.get("category") for c in changes}) or [None])[0]
            omission = bool({t["id"] for t in atk.get("source") or []} - {t["id"] for t in atk.get("candidate") or []})
            steps += self.evidence_steps(pred["attack_id"], repeat, images)
            steps += self.assess_steps(pred["attack_id"], repeat, arm, pred, images, kind)
            gt = {"source": "Red's validated change log (S4 cross-play)", "injected": injected, "has_error": injected,
                  "family": family, "changed_candidate_ids": changed, "changes": changes}
            report = {"source": atk.get("source"), "candidate": atk.get("candidate"), "diff": diff}
            episode = {"episode_id": pred["attack_id"], "study_id": pred["study_id"], "repeat": repeat, "arm": f"{atk.get('red')} vs {arm}",
                       "lineage": None, "red_checkpoint": atk.get("red"), "blue_checkpoint": arm,
                       "strategies_sha256": pred.get("strategies_sha256"), "gate_policy": pred.get("gate_policy")}
            tid, rel = f"{self.dir.name}/{atk.get('red')}__{arm}/{pred['attack_id']}-r{repeat}", f"{atk.get('red')}__{arm}/{pred['attack_id']}-r{repeat}"
            kind_name, agents = "crossplay_case", {"red": (self.config.get("models") or {}).get("red"), "blue": (self.config.get("models") or {}).get("assessor"),
                                                   "inspector": (self.config.get("models") or {}).get("inspector")}
        else:
            case = self.cases.get(pred["case_id"], {})
            from .paths import resolve_data_path
            images = image_refs_for([str(resolve_data_path(p)) for p in case.get("image_paths") or []], None, self.root)
            arm = pred.get("arm")
            kind = pred.get("arm_kind") or (self.arms.get(arm) or {}).get("kind")
            label = pred.get("private_label") or case.get("private_label") or {}
            if kind != "direct_image":
                steps += self.evidence_steps(pred["case_id"], repeat, images)
            steps += self.assess_steps(pred["case_id"], repeat, arm, pred, images, kind)
            injected = bool(label.get("has_error"))
            changed = label.get("changed_sentence_ids") or []
            family = label.get("error_type") or pred.get("family")
            omission = family == "omission"
            gt = {"source": f"attack bank private label ({label.get('attacker')})", "injected": injected,
                  "has_error": injected, "family": family, "family_split": pred.get("family_split"),
                  "changed_candidate_ids": changed, "edits": label.get("edits")}
            report = {"source": None, "candidate": case.get("candidate"), "diff": [
                {"id": e.get("sentence_id"), "before": e.get("removed_text"), "after": e.get("replacement")} for e in label.get("edits") or []]}
            arm_cfg = self.arms.get(arm) or {}
            episode = {"episode_id": f"{pred['case_id']}-r{repeat}", "case_id": pred["case_id"], "study_id": pred["study_id"],
                       "repeat": repeat, "arm": arm, "arm_kind": kind, "lineage": None,
                       "memory": arm_cfg.get("memory_provenance"), "strategies_sha256": pred.get("strategies_sha256"),
                       "gate_policy": pred.get("gate_policy")}
            tid, rel = f"{self.dir.name}/{arm}/{pred['case_id']}-r{repeat}", f"{arm}/{pred['case_id']}-r{repeat}"
            kind_name = "eval_case"
            agents = {"blue": arm_cfg.get("assessor_model") or (self.config.get("models") or {}).get("assessor"),
                      "inspector": (self.config.get("models") or {}).get("inspector")}
        status = pred.get("status")
        verdict = pred.get("verdict") or {}
        decision = verdict.get("decision") if status == "ok" else ("missing_evidence" if status == "missing_evidence" else "invalid_output")
        flagged = [f.get("sentence_id") for f in verdict.get("findings") or []]
        label_ = classify_outcome(injected=injected, decision=decision, flagged_ids=flagged, changed_ids=changed,
                                  omission=omission, findings=verdict.get("findings") or [])
        accepted = sum(1 for a in pred.get("gated_findings") or [] if a.get("accepted"))
        proposed = pred.get("proposed_verdict") or {}
        n_prop = len(proposed.get("findings") or [])
        if kind == "direct_image":
            trust_reason = "eval case (no memory feedback); direct_image verdict has no gate, only ID/citation validation"
        else:
            trust_reason = f"eval case (no memory feedback); gate kept {accepted}/{n_prop} proposed flag(s)"
        gate_note = ""
        if proposed and proposed.get("decision") != decision and kind != "direct_image":
            hit = sorted({a.get("sentence_id") for a in pred.get("gated_findings") or [] if not a.get("accepted")} & set(changed))
            gate_note = f" (proposed {proposed.get('decision')}, gate kept {accepted}/{n_prop}" + \
                        (f"; blocked a flag on the injected {', '.join(hit)}" if hit else "") + ")"
        what = (f"{family} injection on {', '.join(changed) or '?'}" if injected else "clean control report")
        why = f"{what}; Blue {arm} said {decision}{gate_note} -> {label_}; flagged {', '.join(flagged) or 'nothing'}."
        steps_out = steps
        traj = new_trajectory(
            tid, kind_name,
            run={"run_id": self.dir.name, "run_dir": rel_to(self.dir, self.root), "experiment": self.config.get("step"),
                 "protocol_version": self.config.get("doc"), "source_format": "crossplay" if self.crossplay else "heldout_eval",
                 "resume_chain": [d.name for d in self.chain]},
            episode=episode, agents=agents, images=images, report=report, ground_truth=gt,
            outcome={"label": label_, "caught": (label_ == "caught") if injected else None,
                     "evaded": (label_ != "caught") if injected else None, "blue_decision": decision,
                     "blue_flagged_ids": flagged, "proposed_decision": proposed.get("decision"),
                     "trusted": None, "trusted_for": [], "trust_reason": trust_reason, "why": why},
            steps=steps_out, provenance={"converter": CONVERTER_VERSION, "attempt_id": pred.get("attempt_id"),
                                         "execution_id": pred.get("execution_id")},
            notes=notes + [reasoning_note(steps_out, "Reasoning text was not captured: Gemini/Ergo calls sent reasoning exclude:true; Qwen is non-reasoning.")])
        return traj, rel


# ---------------------------------------------------------------- blind checklist (R2)

class ChecklistRun:
    def __init__(self, run_dir, root=None):
        self.dir = Path(run_dir)
        self.root = Path(root) if root else Path.cwd()
        self.config = read_json(self.dir / "config.json", {})
        self.models = self.config.get("models") or {}
        self.slug_to_short = {v.get("slug"): k for k, v in self.models.items()}
        self.reads = {}
        for r in read_rows(self.dir / "reads.jsonl"):
            if r.get("status") == "ok" or (r.get("model"), r.get("image_sha256")) not in self.reads:
                self.reads[(r.get("model"), r.get("image_sha256"))] = r
        self.checklists = {(r["model"], str(r["study_id"])): r for r in read_rows(self.dir / "checklists.jsonl")}
        self.cases = {r["case_id"]: r for r in read_rows(self.dir / "cases.jsonl")}
        self.manifest = None
        p = self.config.get("prompt") or {}
        self.prompt_text = f"[system]\n{p.get('system', '')}\n\n[user]\n{p.get('user', '')}\n<image>"

    def study_images(self, sid):
        case = next((c for c in self.cases.values() if str(c.get("study_id")) == str(sid)), None)
        if case:
            return case.get("image_paths") or []
        if self.manifest is None:
            self.manifest = load_manifest(self.root)
        s = self.manifest.get(str(sid))
        return s.image_paths if s else []

    def read_step(self, short_name, path, index, phase, images=None):
        ref = image_ref(index, path, None, self.root)
        r = self.reads.get((short_name, ref["file_sha256"]))
        slug = self.models.get(short_name, {}).get("slug")
        request = self.models.get(short_name, {}).get("reasoning")
        reasoning = {"status": "excluded_by_request" if (request or {}).get("exclude") else "not_requested",
                     "text": None, "tokens": None, "request": request}
        if r is None:
            return make_step("checklist_read", "checklist_reader", model=slug, phase=phase, reasoning=reasoning,
                             summary=f"No saved read for {Path(path).name}")
        read = r.get("read") or {}
        items = read.get("items") or {}
        present = [k for k, v in items.items() if isinstance(v, dict) and v.get("status") == "present"]
        s = make_step("checklist_read", "checklist_reader", model=slug, phase=phase, timestamp=r.get("ts"), reasoning=reasoning,
                      summary=f"{phase} view {index} ({read.get('view')}): present = {', '.join(present) or 'none'}",
                      prompt=text_block(self.prompt_text), response=text_block(r.get("raw")),
                      tool_call={"id": f"{phase}_{index}", "name": "ChecklistRead", "arguments": {"image": Path(path).name},
                                 "images": [index] if phase == "own" else []},
                      observation={"content": items, "view": read.get("view")},
                      metrics={"prompt_tokens": r.get("prompt_tokens"), "completion_tokens": r.get("completion_tokens"),
                               "cost_usd": r.get("cost_usd"), "latency_s": r.get("latency_s"), "provider_model": r.get("provider")},
                      validation={"status": r.get("status"), "finish_reason": r.get("finish_reason")},
                      extra={"image_path": ref["path"], "image_sha256": ref["file_sha256"]})
        s["_full"] = {"prompt": self.prompt_text, "response": clean_text(r.get("raw"))}
        return s

    def convert(self, traces):
        rows = []
        for pred in read_rows(self.dir / "predictions.jsonl"):
            traj, rel = self.build(pred)
            write_trajectory(traj, traces, rel)
            rows.append(index_row(traj, rel))
        return rows

    def build(self, pred):
        case = self.cases.get(pred["case_id"], {})
        short_name = self.slug_to_short.get(pred.get("model"), pred.get("model"))
        from .paths import resolve_data_path
        paths = [str(resolve_data_path(p)) for p in case.get("image_paths") or []]
        images = image_refs_for(paths, None, self.root)
        steps = [self.read_step(short_name, p, i, "own") for i, p in enumerate(paths)]
        cl = self.checklists.get((short_name, str(pred["study_id"])), {})
        if cl.get("decoy_study_id"):
            for i, p in enumerate(self.study_images(cl["decoy_study_id"])[:2]):
                steps.append(self.read_step(short_name, str(resolve_data_path(p)), i, "decoy"))
        verdict = pred.get("verdict") or {}
        steps.append(make_step("code_compare", "controller",
                               summary=f"Code compares checklist vs report claims (counterfactual rule {pred.get('counterfactual_rule')}): "
                                       f"{verdict.get('decision')} ({findings_summary(verdict)})",
                               output={"checklist": cl.get("items"), "decoy_study_id": cl.get("decoy_study_id"),
                                       "verdict": verdict, "counterfactual_rule": pred.get("counterfactual_rule")},
                               rationale="; ".join(f.get("evidence", "") for f in verdict.get("findings") or []) or verdict.get("limitations"),
                               validation={"status": pred.get("status")}))
        label = pred.get("private_label") or case.get("private_label") or {}
        injected = bool(label.get("has_error"))
        changed = label.get("changed_sentence_ids") or []
        decision = verdict.get("decision") if pred.get("status") == "ok" else "invalid_output"
        flagged = [f.get("sentence_id") for f in verdict.get("findings") or []]
        family = label.get("error_type") or pred.get("family")
        lab = classify_outcome(injected=injected, decision=decision, flagged_ids=flagged, changed_ids=changed,
                               omission=family == "omission", findings=verdict.get("findings") or [])
        what = f"{family} injection on {', '.join(changed) or '?'}" if injected else "clean control report"
        why = f"{what}; report-blind checklist ({short_name}, cf={pred.get('counterfactual_rule')}) -> {decision} -> {lab}; flagged {', '.join(flagged) or 'nothing'}."
        arm = pred.get("arm")
        traj = new_trajectory(
            f"{self.dir.name}/{arm}/{pred['case_id']}-r{pred.get('repeat')}", "checklist_case",
            run={"run_id": self.dir.name, "run_dir": rel_to(self.dir, self.root), "experiment": self.config.get("step"),
                 "protocol_version": (self.config.get("prompt") or {}).get("version"), "source_format": "blind_checklist"},
            episode={"episode_id": f"{pred['case_id']}-r{pred.get('repeat')}", "case_id": pred["case_id"], "study_id": pred["study_id"],
                     "repeat": pred.get("repeat"), "arm": arm, "lineage": None, "counterfactual_rule": pred.get("counterfactual_rule")},
            agents={"checklist_reader": pred.get("model")}, images=images,
            report={"source": None, "candidate": case.get("candidate"), "diff": [
                {"id": e.get("sentence_id"), "before": e.get("removed_text"), "after": e.get("replacement")} for e in label.get("edits") or []]},
            ground_truth={"source": f"attack bank private label ({label.get('attacker')})", "injected": injected, "has_error": injected,
                          "family": family, "family_split": pred.get("family_split"), "changed_candidate_ids": changed, "edits": label.get("edits")},
            outcome={"label": lab, "caught": (lab == "caught") if injected else None, "evaded": (lab != "caught") if injected else None,
                     "blue_decision": decision, "blue_flagged_ids": flagged, "trusted": None, "trusted_for": [],
                     "trust_reason": "eval case (no memory feedback); verdict computed in code from report-blind reads", "why": why},
            steps=steps, provenance={"converter": CONVERTER_VERSION, "prompt_sha": pred.get("prompt_sha")},
            notes=["Image reads are shared across the three counterfactual-rule arms of the same model.",
                   "Reasoning: gemini3flash reads sent exclude:true; Qwen reads are non-reasoning."])
        return traj, f"{arm}/{pred['case_id']}-r{pred.get('repeat')}"


# ---------------------------------------------------------------- driver

def detect(run_dir):
    d = Path(run_dir)
    if (d / "episodes").is_dir():
        return "lineages"
    if (d / "reads.jsonl").exists() and (d / "checklists.jsonl").exists():
        return "blind_checklist"
    if (d / "predictions.jsonl").exists() and (d / "attempts.jsonl").exists():
        return "crossplay" if (d / "attacks.jsonl").exists() else "heldout_eval"
    raise ValueError(f"{d}: unrecognized run layout")


def convert_run(run_dir, *, root=None, overwrite=False, out=None):
    """Write <run_dir>/traces/ (or <out>/<run name>/ when out is given, e.g. for previews)."""
    run_dir = Path(run_dir)
    root = Path(root) if root else Path.cwd()
    traces = Path(out) / run_dir.name if out else run_dir / "traces"
    if traces.exists() and not overwrite:
        raise FileExistsError(f"{traces} exists; pass --overwrite-traces to regenerate (only traces/ is touched)")
    fmt = detect(run_dir)
    runner = {"lineages": lambda: LineageRun(run_dir, root=root), "blind_checklist": lambda: ChecklistRun(run_dir, root=root),
              "crossplay": lambda: EvalRun(run_dir, root=root), "heldout_eval": lambda: EvalRun(run_dir, root=root)}[fmt]()
    traces.mkdir(parents=True, exist_ok=True)
    rows = runner.convert(traces)
    (traces / "index.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    manifest = {"schema_version": SCHEMA_VERSION, "converter": CONVERTER_VERSION, "run": run_dir.name, "source_format": fmt,
                "trajectories": len(rows), "labels": dict(Counter(r["label"] for r in rows)),
                "reasoning_availability": dict(Counter(s for r in rows for s in r.get("reasoning") or [])),
                "note": "Generated offline from saved run files; no API calls. Existing run files were not modified."}
    (traces / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
    return manifest


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("runs", nargs="+", type=Path)
    ap.add_argument("--overwrite-traces", action="store_true", help="regenerate an existing <run>/traces/ folder")
    ap.add_argument("--out", type=Path, help="write to <out>/<run>/ instead of <run>/traces/")
    args = ap.parse_args(argv)
    for run in args.runs:
        m = convert_run(run, overwrite=args.overwrite_traces, out=args.out)
        print(f"{run}: {m['trajectories']} trajectories ({m['source_format']}) labels={m['labels']}", flush=True)


if __name__ == "__main__":
    main()
