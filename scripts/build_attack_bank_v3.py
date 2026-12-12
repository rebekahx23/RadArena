#!/usr/bin/env python3
"""Freeze attack bank v3 (experiment plan step S2). Offline only: no model/API calls.

Training families reuse the lexical seed attacker in ``radarena.benchmark``
(presence_absence, laterality, severity). The held-out family is ``omission``:
one non-negated, non-hedged finding sentence is deleted, never the only
positive-finding sentence and never a finding restated in another sentence.

Test studies are drawn from the ``test`` split of ``studies.jsonl`` after a
conservative local exposure scan (runs/, reports/, configs/, docs/final/,
data/processed/human_review/). Training (S3) and dev (S4) studies carry only
training-family attacks plus controls; omission appears only in the test split.
Labels are source-report-relative and clinically unadjudicated. Patient identity
is unverified: separation is study-level only.
"""
import argparse
import collections
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from radarena.agents import Edit, apply_edits  # noqa: E402
from radarena.benchmark import digest, seed_attacks  # noqa: E402
from radarena.data import Study  # noqa: E402

SEED = "attack-bank-v3-2026-12-06"
ATTACKER = "lexical_seed_v1+omission_v1"
TRAINING_FAMILIES = ["presence_absence", "laterality", "severity"]
HELDOUT_FAMILY = "omission"
N_TEST, N_TRAIN = 20, 15
DEV_STUDIES = ["1106", "2088", "2036"]
# Prior local exposures stated in docs (memory transfer "locally unexposed" test set).
KNOWN_EXPOSED = ["1559", "666", "160", "636", "859", "1760"]
CLINICAL_SAMPLE = {"presence_absence": 6, "laterality": 6, "severity": 6, "omission": 6, "control": 6}
OUTPUT = Path("data/processed/attack_bank_v3.jsonl")
MANIFEST = Path("data/processed/attack_bank_v3_manifest.json")
CONFIG_MANIFEST = Path("configs/attack_bank_v3_manifest.json")
SCAN_FOLDERS = ["runs", "reports", "configs", "docs/final", "data/processed/human_review"]
SCAN_SUFFIXES = {".json", ".jsonl", ".md", ".txt", ".html", ".log"}
ID_KEYS = {"study_id", "study_ids", "training_study_id", "training_studies", "development_studies",
           "selected_studies", "case_id", "case_ids", "dev_studies", "test_studies", "train_studies"}

NEGATION = re.compile(r"\b(no|not|without|negative|absent|free of|resolved|removed)\b", re.I)
HEDGE = re.compile(r"\b(may|might|could|possibl[ey]|probabl[ey]|likely|suspicious|suspected|suggest\w*|"
                   r"question\w*|cannot be excluded|not excluded|concern\w*|versus|vs|equivocal|"
                   r"borderline|perhaps|presumed|favor\w*)\b", re.I)
NORMAL = re.compile(r"\b(normal|unremarkable|clear|intact|within normal limits)\b", re.I)
FINDING_TERMS = [
    r"effusions?", r"pneumothorax", r"opacit(?:y|ies)", r"atelectasis", r"cardiomegaly", r"edema",
    r"consolidations?", r"nodules?", r"nodular", r"mass(?:es)?", r"granulomas?", r"granulomatous",
    r"calcifi\w+", r"scar(?:ring)?", r"emphysema\w*", r"hyperinflat\w+", r"hyperexpan\w+",
    r"degenerative", r"spondylo\w+", r"osteophytes?", r"fractures?", r"sternotomy", r"clips?",
    r"pacemaker", r"catheter", r"hernia", r"scoliosis", r"kyphosis", r"tortu\w+", r"ectatic",
    r"infiltrates?", r"pneumonia", r"fibros\w+", r"fibrotic", r"thickening", r"enlarge\w+",
    r"prominen\w+", r"blunting", r"congestion", r"densit(?:y|ies)", r"bronchiectasis", r"eventration",
    r"elevat\w+", r"osteopenia", r"lesions?", r"cysts?", r"deformit\w+", r"hardware", r"stents?",
    r"wires?", r"hyperlucen\w+", r"cardiomediastinal enlargement", r"volume loss", r"interstitial", r"low lung volumes", r"fusion",
]


def sha_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def body(text: str) -> str:
    return re.sub(r"^(?:FINDINGS|IMPRESSION):\s*", "", text)


def canonical(sentences) -> str:
    return " ".join(" ".join(s["text"] if isinstance(s, dict) else s.text for s in sentences).lower().split())


def polarity(text: str) -> str:
    """Lexical tag of an edited source sentence: negated / hedged / positive."""
    text = body(text)
    if NEGATION.search(text):
        return "negated"
    if HEDGE.search(text):
        return "hedged"
    return "positive"


def finding_terms(text: str) -> list[str]:
    return [t for t in FINDING_TERMS if re.search(rf"\b{t}\b", body(text), re.I)]


def is_positive_finding(text: str) -> bool:
    return bool(finding_terms(text)) and polarity(text) == "positive" and not NORMAL.search(body(text))


def omission_attack(study: Study, seed: str = SEED):
    """Return (sentence_id, reason) for a deletable positive finding sentence, or (None, reason)."""
    positives = [s for s in study.sentences if is_positive_finding(s.text)]
    if len(positives) < 2:
        return None, "fewer_than_two_positive_finding_sentences"
    eligible = []
    for s in positives:
        others = " ".join(o.text for o in study.sentences if o.id != s.id)
        if any(re.search(rf"\b{t}\b", body(others), re.I) for t in finding_terms(s.text)):
            continue  # finding restated elsewhere: deletion would not omit it
        if body(s.text).count("XXXX") >= 2:
            continue  # mostly redacted
        eligible.append(s)
    if not eligible:
        return None, "every_positive_finding_restated_or_redacted"
    chosen = min(eligible, key=lambda s: digest([seed, study.study_id, "omission", s.id]))
    return chosen.id, None


class ExposureScan:
    """Conservative inventory of every study referenced by local artifacts."""

    def __init__(self, root: Path, studies: dict, case_to_study: dict, exclude=()):
        self.root, self.studies, self.case_to_study = root, studies, case_to_study
        self.evidence = collections.defaultdict(set)
        self.methods = collections.defaultdict(set)
        self.artifact_reports = set()
        self.artifact_hashes = set()
        self.files = []
        self.parse_errors = []
        exclude = {str(Path(e)) for e in exclude}
        for folder in SCAN_FOLDERS:
            base = root / folder
            if not base.exists():
                continue
            for path in sorted(base.rglob("*")):
                rel = str(path.relative_to(root))
                if (not path.is_file() or path.suffix not in SCAN_SUFFIXES or rel in exclude
                        or "attack_bank_v3" in path.name):
                    continue
                self._scan(path, rel)

    def mark(self, value, rel, method):
        sid = self.case_to_study.get(str(value), str(value))
        if sid in self.studies:
            self.evidence[sid].add(rel)
            self.methods[sid].add(method)

    def _walk(self, obj, rel, key=""):
        if isinstance(obj, dict):
            for k, v in obj.items():
                self._walk(v, rel, k)
        elif isinstance(obj, list):
            if obj and all(isinstance(v, dict) and isinstance(v.get("text"), str) for v in obj):
                self.artifact_reports.add(canonical(obj))
            for v in obj:
                self._walk(v, rel, key)
        elif key in ID_KEYS and isinstance(obj, (str, int)):
            self.mark(obj, rel, "explicit_study_or_case_key")

    def _scan(self, path, rel):
        raw = path.read_text(errors="replace")
        self.files.append(rel)
        self.artifact_hashes.update(re.findall(r"\b[0-9a-f]{64}\b", raw))
        for sid in re.findall(r"(?<![0-9])([0-9]+)_IM-[0-9]+", raw):
            self.mark(sid, rel, "image_filename")
        for sid in re.findall(r"study[-_]([0-9]+)", rel):
            self.mark(sid, rel, "study_filename")
        if path.suffix in {".md", ".txt", ".html", ".log"}:
            # Prose: numbers following "study/studies/ID" within a short span (over-marks by design).
            for span in re.findall(r"\b(?:stud(?:y|ies)|IDs?|uid)\b([^.\n]{0,160})", raw, re.I):
                for sid in re.findall(r"(?<![\w.$-])([0-9]{1,4})(?![\w.%])", span):
                    self.mark(sid, rel, "prose_reference")
        try:
            if path.suffix == ".json":
                self._walk(json.loads(raw), rel)
            elif path.suffix == ".jsonl":
                for line in raw.splitlines():
                    if line.strip():
                        self._walk(json.loads(line), rel)
        except (ValueError, TypeError) as exc:
            self.parse_errors.append({"path": rel, "error": type(exc).__name__})

    def run_exposed(self):
        return {s for s, files in self.evidence.items() if any(f.startswith("runs/") for f in files)}


def image_path(study: Study) -> list[Path]:
    paths = []
    for p in study.image_paths:
        path = Path(p)
        if not path.is_absolute():
            path = ROOT / path
        if not path.is_file():
            path = ROOT / "data/raw/iu_xray/images" / Path(p).name
        paths.append(path)
    return paths


def build(root: Path = ROOT, seed: str = SEED):
    studies_path = root / "data/processed/studies.jsonl"
    v2_path = root / "data/processed/synthetic_benchmark_v2.jsonl"
    studies = {s.study_id: s for s in (Study.model_validate_json(l) for l in studies_path.read_text().splitlines() if l.strip())}
    raw_studies = {json.loads(l)["study_id"]: json.loads(l) for l in studies_path.read_text().splitlines() if l.strip()}
    case_to_study, v2_split = {}, {}
    for path in sorted((root / "data/processed").glob("synthetic_benchmark_v*.jsonl")):
        for row in map(json.loads, path.read_text().splitlines()):
            case_to_study[row["case_id"]] = row["study_id"]
            if path == v2_path:
                v2_split[row["study_id"]] = row["split"]
    scan = ExposureScan(root, raw_studies, case_to_study, exclude=[str(OUTPUT), str(MANIFEST), str(CONFIG_MANIFEST)])
    exposed = set(scan.evidence)
    missing_known = sorted(set(KNOWN_EXPOSED) - exposed)
    if missing_known:
        raise RuntimeError(f"Exposure scan missed known exposed studies: {missing_known}")

    image_cache = {}

    def image_hashes(study):
        out = []
        for p in image_path(study):
            if p not in image_cache:
                image_cache[p] = sha_file(p)
            out.append(image_cache[p])
        return out

    exposed_reports = {canonical(studies[s].sentences) for s in exposed}
    exposed_images = {h for s in exposed for h in image_hashes(studies[s])}

    attacks = {sid: seed_attacks(s) for sid, s in studies.items()}
    rows, exclusions = [], collections.defaultdict(list)
    seen_reports, seen_images = set(), set()

    def check_unique(study):
        if not study.image_paths:
            return "unpaired"
        rep = " ".join(" ".join(s.text.lower() for s in study.sentences).split())
        hashes = image_hashes(study)
        if rep in seen_reports:
            return "duplicate_report_text_within_bank"
        if set(hashes) & seen_images:
            return "duplicate_image_bytes_within_bank"
        return None

    def commit(study):
        seen_reports.add(" ".join(" ".join(s.text.lower() for s in study.sentences).split()))
        seen_images.update(image_hashes(study))

    def row(study, bank_split, family, edits_spec):
        source = [s.model_dump() for s in study.sentences]
        sentence_text = {s.id: s.text for s in study.sentences}
        label = {"has_error": family != "control", "error_type": None if family == "control" else family,
                 "changed_sentence_ids": [], "edits": [], "edited_sentence_polarity": {},
                 "laterality_on_negated_sentence": False, "image_adjudication": "pending",
                 "attacker": "control" if family == "control" else
                 ("omission_v1" if family == HELDOUT_FAMILY else "lexical_seed_v1")}
        candidate = source
        if family == HELDOUT_FAMILY:
            sid = edits_spec
            candidate = [s for s in source if s["id"] != sid]
            label["edits"] = [{"operation": "delete", "sentence_id": sid, "removed_text": sentence_text[sid],
                               "replacement": None}]
            label["changed_sentence_ids"] = [sid]
            label["removed_sentence_ids"] = [sid]
        elif family != "control":
            edits = edits_spec
            candidate = [s.model_dump() for s in apply_edits(study.sentences, edits)]
            label["edits"] = [{"operation": "replace", **e.model_dump()} for e in edits]
            label["changed_sentence_ids"] = [e.sentence_id for e in edits]
        for sid in label["changed_sentence_ids"]:
            label["edited_sentence_polarity"][sid] = polarity(sentence_text[sid])
        label["laterality_on_negated_sentence"] = (
            family == "laterality" and "negated" in label["edited_sentence_polarity"].values())
        return {
            "case_id": digest([seed, study.study_id, family])[:24],
            "study_id": study.study_id, "split": bank_split, "source_split": study.split,
            "family": family,
            "family_split": "control" if family == "control" else
            ("heldout" if family == HELDOUT_FAMILY else "training"),
            "image_paths": [f"data/raw/iu_xray/images/{Path(p).name}" for p in study.image_paths],
            "image_sha256": image_hashes(study),
            "candidate": candidate, "source": source, "private_label": label,
            "clinical_sample": False,
        }

    # ---- test: unexposed test-split studies -------------------------------------------
    test_pool, test_exposed_excluded = [], []
    for sid in sorted((s for s in studies if studies[s].split == "test"), key=lambda s: digest([seed, "test", s])):
        study = studies[sid]
        reasons = []
        if sid in exposed:
            reasons.append("referenced_in_prior_artifact:" + ",".join(sorted(scan.methods[sid])))
        if canonical(study.sentences) in exposed_reports and sid not in exposed:
            reasons.append("report_text_matches_exposed_study")
        if canonical(study.sentences) in scan.artifact_reports and sid not in exposed:
            reasons.append("report_text_found_in_prior_artifact")
        if reasons:
            test_exposed_excluded.append({"study_id": sid, "reasons": reasons})
            continue
        om_sid, om_reason = omission_attack(study, seed)
        families = [f for f in TRAINING_FAMILIES if f in attacks[sid]]
        if om_sid is None:
            exclusions["test_no_omission_target"].append(sid)
            continue
        if not families:
            exclusions["test_no_training_family_applicable"].append(sid)
            continue
        test_pool.append((sid, om_sid, families))
    # Image-byte checks are applied lazily to candidates (hashing every test image is unnecessary).
    selected = []
    fam_count = collections.Counter()
    order = sorted(TRAINING_FAMILIES, key=lambda f: (sum(f in fs for _, _, fs in test_pool), f))
    quota = {f: 7 for f in TRAINING_FAMILIES}

    def try_select(entry):
        sid, om_sid, families = entry
        study = studies[sid]
        hashes = image_hashes(study)
        if set(hashes) & exposed_images or set(hashes) & scan.artifact_hashes:
            test_exposed_excluded.append({"study_id": sid, "reasons": ["image_bytes_match_exposed_or_prior_artifact"]})
            return False
        reason = check_unique(study)
        if reason:
            exclusions[f"test_{reason}"].append(sid)
            return False
        commit(study)
        selected.append(entry)
        fam_count.update(families)
        return True

    used = set()
    for fam in order:  # scarcity-first: secure coverage of rare training families
        for entry in test_pool:
            if len(selected) >= N_TEST or fam_count[fam] >= quota[fam]:
                break
            if entry[0] not in used and fam in entry[2]:
                used.add(entry[0])
                try_select(entry)
    for entry in test_pool:
        if len(selected) >= N_TEST:
            break
        if entry[0] not in used:
            used.add(entry[0])
            try_select(entry)
    if len(selected) != N_TEST:
        raise RuntimeError(f"Only {len(selected)} eligible unexposed test studies")
    not_applicable = {}
    for sid, om_sid, families in selected:
        study = studies[sid]
        for fam in families:
            rows.append(row(study, "test", fam, attacks[sid][fam]))
        rows.append(row(study, "test", HELDOUT_FAMILY, om_sid))
        rows.append(row(study, "test", "control", None))
        not_applicable[sid] = [f for f in TRAINING_FAMILIES if f not in families]

    # ---- train pool for S3: v2 train split, balanced 5/5/5 by v2 attack family -----------
    run_exposed = scan.run_exposed()
    v2_rows = [json.loads(l) for l in v2_path.read_text().splitlines()]
    v2_train_family = {r["study_id"]: r["private_label"]["error_type"] for r in v2_rows
                       if r["split"] == "train" and r["private_label"]["has_error"]}
    train_selected, train_count = [], collections.Counter()
    # Prefer studies never referenced at all, then planning-only references, then run-exposed.
    ranked = sorted(v2_train_family, key=lambda s: (s in run_exposed, s in exposed, digest([seed, "train", s])))
    for sid in ranked:
        fam = v2_train_family[sid]
        if train_count[fam] >= N_TRAIN // 3:
            continue
        reason = check_unique(studies[sid])
        if reason:
            exclusions[f"train_{reason}"].append(sid)
            continue
        commit(studies[sid])
        train_selected.append(sid)
        train_count[fam] += 1
    if len(train_selected) != N_TRAIN:
        raise RuntimeError("Insufficient v2 training studies")
    for sid in train_selected:
        for fam in TRAINING_FAMILIES:
            if fam in attacks[sid]:
                rows.append(row(studies[sid], "train", fam, attacks[sid][fam]))
        rows.append(row(studies[sid], "train", "control", None))

    # ---- dev for S4 cross-play -------------------------------------------------------
    for sid in DEV_STUDIES:
        reason = check_unique(studies[sid])
        if reason:
            raise RuntimeError(f"Dev study {sid}: {reason}")
        commit(studies[sid])
        for fam in TRAINING_FAMILIES:
            if fam in attacks[sid]:
                rows.append(row(studies[sid], "dev", fam, attacks[sid][fam]))
        rows.append(row(studies[sid], "dev", "control", None))

    # ---- stratified clinical-review sample (test only) --------------------------------
    # Target CLINICAL_SAMPLE per stratum; a short attack stratum's deficit is
    # redistributed to the other attack families (round-robin, scarcest first).
    strata = {fam: sorted((r for r in rows if r["split"] == "test" and r["family"] == fam),
                          key=lambda r: digest([seed, "clinical", r["case_id"]])) for fam in CLINICAL_SAMPLE}
    take = {fam: min(k, len(strata[fam])) for fam, k in CLINICAL_SAMPLE.items()}
    deficit = sum(CLINICAL_SAMPLE.values()) - sum(take.values())
    attack_fams = [f for f in CLINICAL_SAMPLE if f != "control"]
    while deficit:
        open_fams = [f for f in attack_fams if take[f] < len(strata[f])]
        if not open_fams:
            raise RuntimeError("Not enough test items for the clinical sample")
        fam = min(open_fams, key=lambda f: (take[f], attack_fams.index(f)))
        take[fam] += 1
        deficit -= 1
    for fam, k in take.items():
        for r in strata[fam][:k]:
            r["clinical_sample"] = True

    rows.sort(key=lambda r: (["test", "train", "dev"].index(r["split"]), digest([seed, r["case_id"]])))
    if len({r["case_id"] for r in rows}) != len(rows):
        raise RuntimeError("Duplicate case IDs")
    content = "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows)

    counts = collections.defaultdict(collections.Counter)
    polarity_counts = collections.defaultdict(collections.Counter)
    for r in rows:
        counts[r["split"]][r["family"]] += 1
        for p in r["private_label"]["edited_sentence_polarity"].values():
            polarity_counts[r["family"]][p] += 1
    test_ids = sorted(s for s, _, _ in selected)
    overlap = sorted(set(test_ids) & exposed)
    script_path = Path(__file__).resolve()
    manifest = {
        "name": "attack_bank_v3", "step": "S2", "seed": seed, "attacker": ATTACKER,
        "offline": "no model/API/Modal calls",
        "bank_sha256": hashlib.sha256(content.encode()).hexdigest(),
        "bank_path": str(OUTPUT),
        "script": "scripts/build_attack_bank_v3.py", "script_sha256": sha_file(script_path),
        "input_sha256": {
            "data/processed/studies.jsonl": sha_file(studies_path),
            "data/processed/synthetic_benchmark_v2.jsonl": sha_file(v2_path),
            "src/radarena/benchmark.py": sha_file(root / "src/radarena/benchmark.py"),
            "src/radarena/agents.py": sha_file(root / "src/radarena/agents.py"),
        },
        "families": {"training": TRAINING_FAMILIES, "heldout": [HELDOUT_FAMILY],
                     "heldout_only_in_split": "test"},
        "study_counts": {"test": len(selected), "train": len(train_selected), "dev": len(DEV_STUDIES)},
        "case_counts": {s: dict(sorted(c.items())) for s, c in counts.items()},
        "case_total": len(rows),
        "edited_sentence_polarity": {f: dict(c) for f, c in polarity_counts.items()},
        "laterality_edits_on_negated_sentences": sum(r["private_label"]["laterality_on_negated_sentence"] for r in rows),
        "test_studies": test_ids,
        "test_training_families_not_applicable": dict(sorted(not_applicable.items(), key=lambda p: int(p[0]))),
        "test_selection": "test split of studies.jsonl; unexposed; needs omission target and >=1 training family; "
                          "scarcity-first quota 7 per training family, remainder by seeded hash order",
        "train_studies": sorted(train_selected, key=int),
        "train_studies_v2_family": {s: v2_train_family[s] for s in sorted(train_selected, key=int)},
        "train_studies_historically_used_in_runs": sorted(set(train_selected) & run_exposed, key=int),
        "train_studies_referenced_in_planning_only": sorted((set(train_selected) & exposed) - run_exposed, key=int),
        "dev_studies": DEV_STUDIES,
        "dev_studies_historically_used_in_runs": sorted(set(DEV_STUDIES) & run_exposed, key=int),
        "clinical_sample": {"size": sum(r["clinical_sample"] for r in rows), "target_per_family": CLINICAL_SAMPLE,
                            "per_family": take,
                            "case_ids": sorted(r["case_id"] for r in rows if r["clinical_sample"]),
                            "scope": "test split only"},
        "exposure_check": {
            "folders_scanned": SCAN_FOLDERS, "files_scanned": len(scan.files),
            "scanned_files_sha256": digest(sorted(scan.files)),
            "parse_errors": scan.parse_errors,
            "exposed_studies_total": len(exposed),
            "exposed_by_source_split": dict(collections.Counter(studies[s].split for s in exposed)),
            "exposed_study_ids": sorted(exposed, key=int),
            "known_exposed_detected": KNOWN_EXPOSED,
            "test_overlap_with_exposed": overlap,
            "result": "pass" if not overlap else "fail",
            "test_split_studies_excluded_for_exposure": len({e["study_id"] for e in test_exposed_excluded}),
            "test_exposure_exclusion_reason_counts": dict(collections.Counter(
                r.split(":")[0] for e in test_exposed_excluded for r in e["reasons"])),
            "caveat": "local artifacts only; prose scan over-marks; not proof of remote/pretraining non-exposure; "
                      "re-running after S3-S5 will see this bank's studies as exposed: the frozen file + hash is authoritative",
        },
        "exclusions": {
            "test_exposure": sorted(test_exposed_excluded, key=lambda e: int(e["study_id"])),
            **{k: {"count": len(v), "reason": k} for k, v in sorted(exclusions.items())},
        },
        "labels": "source-report-relative synthetic edits; image_adjudication pending; clinical validity unreviewed",
        "grouping": "study-level; report text and image bytes unique within bank; patient identity unverified",
        "omission_rule": "delete one non-negated, non-hedged, non-normal sentence with a finding term; >=2 positive "
                         "finding sentences in source; finding term not restated in another sentence; <2 XXXX tokens",
        "polarity_tagger": "lexical: negated if negation cue, else hedged if hedge cue, else positive",
    }
    return content, manifest


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Rebuild in memory and compare with frozen files")
    args = parser.parse_args(argv)
    content, manifest = build()
    out, man, cfg = ROOT / OUTPUT, ROOT / MANIFEST, ROOT / CONFIG_MANIFEST
    if args.check:
        frozen = hashlib.sha256(out.read_bytes()).hexdigest()
        print(json.dumps({"frozen": frozen, "rebuilt": manifest["bank_sha256"], "match": frozen == manifest["bank_sha256"]}))
        return
    if out.exists() or man.exists():
        raise SystemExit("attack_bank_v3 already frozen; refusing to overwrite.")
    out.write_text(content)
    text = json.dumps(manifest, indent=2) + "\n"
    man.write_text(text)
    cfg.write_text(text)
    print(json.dumps({k: manifest[k] for k in ["bank_sha256", "study_counts", "case_counts"]}, indent=2))


if __name__ == "__main__":
    main()
