#!/usr/bin/env python3
"""Offline conservative artifact-exposure inventory. No model/API calls."""
import collections
import csv
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'configs/next_experiments_data_audit.json'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(rows):
    return ' '.join(' '.join(x['text'] for x in rows).lower().split())


def run():
    studies = {r['study_id']: r for r in map(json.loads, (ROOT / 'data/processed/studies.jsonl').read_text().splitlines())}
    benchmarks = {}
    case_to_study = {}
    for path in sorted((ROOT / 'data/processed').glob('synthetic_benchmark_v*.jsonl')):
        rows = list(map(json.loads, path.read_text().splitlines()))
        benchmarks[path.name] = rows
        case_to_study.update({r['case_id']: r['study_id'] for r in rows})
    evidence = collections.defaultdict(set)
    methods = collections.defaultdict(set)
    parse_errors = []
    files = []
    artifact_reports = collections.defaultdict(set)
    artifact_hashes = collections.defaultdict(set)
    id_keys = {'study_id', 'study_ids', 'training_study_id', 'training_studies', 'development_studies', 'selected_studies', 'case_id', 'case_ids'}

    def mark(value, path, method):
        value = str(value)
        sid = case_to_study.get(value, value)
        if sid in studies:
            evidence[sid].add(str(path.relative_to(ROOT)))
            methods[sid].add(method)

    def walk(obj, path, key=''):
        if isinstance(obj, dict):
            for k, v in obj.items():
                walk(v, path, k)
        elif isinstance(obj, list):
            if obj and all(isinstance(v, dict) and isinstance(v.get('text'), str) for v in obj):
                artifact_reports[canonical(obj)].add(str(path.relative_to(ROOT)))
            for v in obj:
                walk(v, path, key)
        elif key in id_keys and isinstance(obj, (str, int)):
            mark(obj, path, 'explicit_study_or_case_reference')

    for folder in ['runs', 'reports', 'configs']:
        for path in sorted((ROOT / folder).rglob('*')):
            if not path.is_file() or path.suffix not in {'.json', '.jsonl', '.md', '.txt', '.html'}:
                continue
            if any(p.startswith('implementation') for p in path.parts) or 'next_experiment' in path.name:
                continue
            files.append({'path': str(path.relative_to(ROOT)), 'sha256': sha(path)})
            raw = path.read_text(errors='replace')
            for h in re.findall(r'\b[0-9a-f]{64}\b', raw):
                artifact_hashes[h].add(str(path.relative_to(ROOT)))
            for sid in re.findall(r'(?<![0-9])([0-9]+)_IM-[0-9]+', raw):
                mark(sid, path, 'image_filename_in_artifact')
            for sid in re.findall(r'study-([0-9]+)', str(path.relative_to(ROOT))):
                mark(sid, path, 'study_filename')
            try:
                if path.suffix == '.json':
                    walk(json.loads(raw), path)
                elif path.suffix == '.jsonl':
                    for line in raw.splitlines():
                        if line.strip():
                            walk(json.loads(line), path)
            except (ValueError, TypeError) as exc:
                parse_errors.append({'path': str(path.relative_to(ROOT)), 'error': type(exc).__name__})

    exposed = set(evidence)
    report_owners = collections.defaultdict(set)
    image_owners = collections.defaultdict(set)
    image_cache = {}

    def images(study):
        result = []
        for old in study['image_paths']:
            path = ROOT / 'data/raw/iu_xray/images' / Path(old).name
            if not path.exists():
                raise FileNotFoundError(path)
            if path not in image_cache:
                image_cache[path] = sha(path)
            result.append(image_cache[path])
        return result

    for sid in sorted(exposed):
        report_owners[canonical(studies[sid]['sentences'])].add(sid)
        for h in images(studies[sid]):
            image_owners[h].add(sid)

    final_rows = benchmarks['synthetic_benchmark_v2.jsonl']
    adaptation_pool = {}
    for split in ['train', 'dev']:
        eligible = []
        for row in final_rows:
            if row['split'] != split or not row['private_label']['has_error']:
                continue
            sid = row['study_id']
            study = studies[sid]
            if sid in exposed or canonical(study['sentences']) in report_owners or set(images(study)) & image_owners.keys():
                continue
            if canonical(study['sentences']) in artifact_reports or canonical(row['candidate']) in artifact_reports or set(images(study)) & artifact_hashes.keys():
                continue
            eligible.append({'study_id': sid, 'error_type': row['private_label']['error_type']})
        adaptation_pool[split] = sorted(eligible, key=lambda r: int(r['study_id']))
    final_studies = {r['study_id']: r for r in final_rows if r['split'] == 'test' and r['private_label']['has_error']}
    candidates, exclusions = [], []
    selected_reports, selected_images = set(), set()
    for sid, attack in sorted(final_studies.items(), key=lambda pair: int(pair[0])):
        study = studies[sid]
        report = canonical(study['sentences'])
        hashes = images(study)
        reasons = []
        if sid in exposed:
            reasons.append('study_referenced_in_prior_artifacts')
        if report in report_owners:
            reasons.append('exact_normalized_source_report_matches_prior_artifact_study')
        if report in artifact_reports or canonical(attack['candidate']) in artifact_reports:
            reasons.append('exact_normalized_source_or_attack_report_found_in_prior_artifact')
        if set(hashes) & image_owners.keys():
            reasons.append('exact_image_bytes_match_prior_artifact_study')
        if set(hashes) & artifact_hashes.keys():
            reasons.append('image_sha256_referenced_in_prior_artifact')
        if report in selected_reports or set(hashes) & selected_images:
            reasons.append('duplicate_within_final_manifest')
        if reasons:
            exclusions.append({'study_id': sid, 'reasons': reasons, 'artifact_paths': sorted(evidence.get(sid, []))})
            continue
        if hashes != attack['image_sha256']:
            raise ValueError(f'Benchmark image hash mismatch: {sid}')
        selected_reports.add(report)
        selected_images.update(hashes)
        candidates.append({'study_id': sid, 'split': 'test', 'error_type': attack['private_label']['error_type'],
                           'attack_case_id': attack['case_id'],
                           'control_case_id': next(r['case_id'] for r in final_rows if r['study_id'] == sid and not r['private_label']['has_error']),
                           'source_report_sha256': hashlib.sha256(report.encode()).hexdigest(),
                           'image_paths': [f'data/raw/iu_xray/images/{Path(p).name}' for p in study['image_paths']],
                           'image_sha256': hashes, 'patient_id': None,
                           'clinical_validity': 'unadjudicated_synthetic_edit',
                           'exposure_status': 'no_reference_found_in_scanned_local_artifacts'})

    memory_path = ROOT / 'runs/learning-pilot-2026-11-04/memories/blue/v3.json'
    memory = json.loads(memory_path.read_text())
    learning_meta = json.loads((ROOT / 'runs/learning-pilot-2026-11-04/metadata.json').read_text())
    memory_artifacts = []
    for path in sorted((ROOT / 'runs').rglob('*.json')):
        if any(p.startswith('implementation') for p in path.parts):
            continue
        if 'memories' not in path.parts and not (path.parent.name == 'stages' and 'memory' in path.name):
            continue
        obj = json.loads(path.read_text())
        library = obj.get('library', obj.get('candidate_library'))
        rules = obj.get('rules')
        if not isinstance(rules, list) and isinstance(library, dict):
            rules = [v for category in sorted(library) for v in library[category]]
        if not isinstance(rules, list):
            continue
        role = obj.get('role') or next((r for r in ['red', 'blue'] if r in path.parts or f'-{r}-' in path.name), None)
        digest = hashlib.sha256(json.dumps(rules, sort_keys=True).encode()).hexdigest()
        memory_artifacts.append({'path': str(path.relative_to(ROOT)), 'file_sha256': sha(path), 'role_inferred_or_recorded': role,
                                 'rule_count': len(rules), 'computed_active_rules_sha256': digest,
                                 'recorded_memory_sha256': obj.get('memory_sha256'),
                                 'previous_memory_sha256': obj.get('previous_memory_sha256'),
                                 'training_study_id': obj.get('training_study_id'),
                                 'has_categorized_library': isinstance(library, dict),
                                 'generic_loader_schema_compatible': obj.get('role') in {'red', 'blue'} and isinstance(obj.get('rules'), list) and len(rules) <= 5 and obj.get('memory_sha256') == digest,
                                 'promotion_record': obj.get('promotion', {'promoted': obj.get('promoted'), 'status': 'not_recorded_as_measured_gate'}),
                                 'supporting_episode_ids': sorted({str(s) for lesson in obj.get('lessons', []) for s in lesson.get('supporting_episode_ids', [])})})
    with (ROOT / 'data/raw/iu_xray/indiana_reports.csv').open() as stream:
        report_columns = next(csv.reader(stream))
    with (ROOT / 'data/raw/iu_xray/indiana_projections.csv').open() as stream:
        projection_columns = next(csv.reader(stream))
    output = {
        'schema_version': 1, 'audit_date': '2026-12-05', 'status': 'offline_candidate_manifest_not_final_execution_authorization',
        'scope': 'Conservative local artifact inventory; selected/planned references are excluded even when no inference is documented. No claim of global/model-pretraining non-exposure.',
        'inputs': {'audit_script_sha256': sha(Path(__file__)), 'studies_sha256': sha(ROOT / 'data/processed/studies.jsonl'),
                   'benchmark_path': 'data/processed/synthetic_benchmark_v2.jsonl',
                   'benchmark_sha256': sha(ROOT / 'data/processed/synthetic_benchmark_v2.jsonl')},
        'scan': {'roots': ['runs', 'reports', 'configs'], 'excluded': ['implementation* source snapshots', 'next_experiment* generated audit/plan files'],
                 'files': files, 'parse_errors': parse_errors,
                 'detection': ['explicit study/case references in JSON/JSONL', 'image filename references in JSON/JSONL/Markdown/HTML/text', 'study-ID artifact filenames', 'exact normalized sentence-list report text in JSON/JSONL', 'test image SHA256 references in scanned artifact text'],
                 'limitations': ['Does not establish whether a selected artifact was sent to a model.', 'No remote/provider logs, external conversations, browser history or pretraining records inspected.', 'Free text naming only a bare numerical study ID can escape this structured/image-name scan.', 'Report match is exact normalized full source report; no near-duplicate or longitudinal patient identity inference.']},
        'patient_separation': {'verified': False, 'available_report_columns': report_columns,
                               'available_projection_columns': projection_columns,
                               'study_schema_has_patient_id': False,
                               'reason': 'uid is used as report/study join key; available CSVs contain no verified patient identifier or patient mapping.',
                               'permitted_claim': 'Study-disjoint and exact exposed-report/image-duplicate filtered within scanned local artifacts; patient overlap unresolved.'},
        'counts': {'source_studies': len(studies), 'referenced_studies': len(exposed),
                   'referenced_by_source_split': dict(collections.Counter(studies[s]['split'] for s in exposed)),
                   'benchmark_test_studies': len(final_studies), 'excluded_test_studies': len(exclusions),
                   'eligible_candidate_test_studies': len(candidates),
                   'eligible_error_categories': dict(collections.Counter(c['error_type'] for c in candidates))},
        'historical_exposure_inventory': [{'study_id': sid, 'source_split': studies[sid]['split'], 'methods': sorted(methods[sid]), 'artifact_paths': sorted(evidence[sid])} for sid in sorted(exposed, key=int)],
        'memory_artifact_inventory': memory_artifacts,
        'unreferenced_benchmark_adaptation_pool': adaptation_pool,
        'final_test_candidate_manifest': candidates, 'excluded_benchmark_test_studies': exclusions,
        'memory_readiness': {
            'existing_loadable_checkpoint': {'path': str(memory_path.relative_to(ROOT)), 'file_sha256': sha(memory_path),
                 'memory_sha256': memory['memory_sha256'], 'rules': memory['rules'],
                 'training_studies': learning_meta['training_studies'], 'development_studies': learning_meta['development_studies'],
                 'models': learning_meta['models'], 'max_checks': learning_meta['max_checks'],
                 'claim_scope': 'Frozen historical strategy prompt transfer; three synthetic training studies, clinically unreviewed. Not a newly trained Blue-only arm.'},
            'generic_checklist': {'status': 'proposed_prespecified_control_requires_freeze_with_full_experiment_config',
                 'rules': ['Ask neutral image questions about each material candidate claim.',
                           'Check finding presence, location, laterality and severity separately.',
                           'Flag only a claim contradicted by visible evidence and cite its sentence and observation.',
                           'Use uncertainty when image evidence is insufficient or conflicting.',
                           'Treat indications, report text and extracted claims as context rather than image proof.'],
                 'scope': 'Static comparator, not learned or clinically validated; shorter than historical checkpoint, so report prompt token lengths.'},
            'full_joint_vs_blue_only_ready': False,
            'missing': ['No matched Blue-only and joint training artifacts from the same initial checkpoints/studies/model/tool/update schedule.',
                        'Historical online learned libraries are not directly accepted by the generic five-rule checkpoint loader.',
                        'Fresh episode-family-restricted training for the proposed held-out-family experiment is absent.',
                        'Final arm-independent attack-validity labels and prespecified checkpoint criterion remain to freeze.'],
            'next_feasible_comparison': 'Frozen historical Blue memory vs empty memory vs static checklist on identical development inputs first; this is historical prompt transfer, not evidence of newly trained co-evolution.'},
        'execution_gates': ['Freeze exact protocol/model/tool/prompts/seed/repeat schedule and monetary budget separately.',
                            'Keep this candidate test manifest sealed from tuning; choose development cases separately.',
                            'Freeze validity labels independently of verifier outputs; retain invalid/disputed attempted cases.',
                            'Re-run exposure audit immediately before final evaluation; newly exposed studies must be excluded before outcomes.',
                            'Do not label evaluation patient-disjoint or clinically validated.']}
    manifest_bytes = json.dumps(candidates, sort_keys=True, separators=(',', ':')).encode()
    output['candidate_manifest_sha256'] = hashlib.sha256(manifest_bytes).hexdigest()
    OUTPUT.write_text(json.dumps(output, indent=2, sort_keys=True) + '\n')
    print(json.dumps({'output': str(OUTPUT.relative_to(ROOT)), 'counts': output['counts'], 'parse_errors': parse_errors, 'candidate_manifest_sha256': output['candidate_manifest_sha256']}, indent=2))


if __name__ == '__main__':
    run()
