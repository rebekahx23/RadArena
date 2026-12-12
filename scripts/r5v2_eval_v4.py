"""Eval v4 for R5 v2 Blue checkpoints (W2). scripts/run_eval_v4.py is frozen (W1) and only calls OpenRouter, so this
file reuses its bank loader, blank image, prediction-row format and config builder, but makes every Blue call
through R5V2Runner.blue: exactly the Blue used in the R5 v2 arena (Qwen3.8-27B on the Modal vLLM servers, thinking
on, T=0.7, base prompt, no indication, k=2 seed exemplars, checkpoint rules + gym memory, r5_gate).

Output (run_eval_v4 layout, so `scripts/run_eval_v4.py analyze --output <dir>` works on it):
  <out>/config.json, cases.jsonl, predictions.jsonl (S5 row format), blank/blank_gray_2048.png, stages/ (cached calls)

  python scripts/r5v2_eval_v4.py --out runs/r5v2-2026-12-06/eval_v4 \
      --arm r5v2_c0=runs/r5v2-2026-12-06/main/s329/arena_only:c0 --arm r5v2_arena_only_s329_c2=...:c2 \
      --conditions true decoy blank --workers 24
Resume = rerun (cached stages are reused; rows already in predictions.jsonl are skipped).
"""
import argparse
import json
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
sys.path.insert(0, str(ROOT / 'src'))


def main():
    import run_eval_v4 as E
    from r5v2_eval import ckpt, make_runner
    import r5v2_eval
    p = argparse.ArgumentParser()
    p.add_argument('--out', required=True)
    p.add_argument('--arm', action='append', required=True, help='NAME=RUN_DIR:CHECKPOINT')
    p.add_argument('--conditions', nargs='+', default=['true', 'decoy', 'blank'])
    p.add_argument('--workers', type=int, default=24)
    p.add_argument('--limit', type=int)
    p.add_argument('--bank', help='another bank in the eval v4 row format (e.g. data/processed/eval_v5_bank.jsonl)')
    p.add_argument('--bank-config', help='its config (sha256 checked), e.g. configs/eval_v5.json')
    p.add_argument('--attacks-only', action='store_true')
    a = p.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    r5v2_eval.EVAL_ROOT = out / 'runners'
    if a.bank:   # eval v5 etc.: same row format; verify the bank sha256 and every image hash, then the same case fields
        import hashlib
        import build_eval_v4 as B
        raw_bytes = Path(a.bank).read_bytes()
        bcfg = json.loads(Path(a.bank_config).read_text())
        if hashlib.sha256(raw_bytes).hexdigest() != bcfg['bank']['sha256']:
            raise SystemExit('bank sha256 differs from its config')
        raw_rows = [json.loads(x) for x in raw_bytes.decode().splitlines() if x.strip()]
        for r in raw_rows:
            for q, h in zip(r['image_paths'] + r['decoy']['image_paths'], r['image_sha256'] + r['decoy']['image_sha256']):
                if E.file_sha(ROOT / q) != h:
                    raise SystemExit(f'image hash mismatch {q}')
        raw_rows = sorted(raw_rows, key=lambda r: (int(r['study_id']), r['case_id']))
        cases = B.run_cases(raw_rows)
    else:
        cases, raw_rows, _ = E.load_cases()            # verifies bank, split, config hash and every image hash
    if a.attacks_only:
        cases = [c for c in cases if c['family'] != 'control']
    if a.limit:
        cases = cases[:a.limit]
    raw = {r['case_id']: r for r in raw_rows}
    blank = E.blank_image(out)
    arms, jobs = [], []
    for spec in a.arm:
        name, rest = spec.split('=', 1)
        run, ck_name = rest.rsplit(':', 1)
        lineage = next(iter(json.loads((Path(run) / 'config.json').read_text())['config']['lineages']))
        ck = ckpt(run, lineage, ck_name)
        if ck is None:
            raise SystemExit(f'{spec}: no checkpoint')
        rn = make_runner(f'ev4-{name}', run)
        arms.append({'name': name, 'kind': 'image_blue', 'model': rn.config['models']['blue'], 'cap_usd': 0.0,
                     'repeats': {c: (1 if c in a.conditions else 0) for c in E.CONDITIONS},
                     'checkpoint_provenance': {'run': run, 'lineage': lineage, 'checkpoint': ck_name,
                                               'rules': len(ck.get('library_rules') or []),
                                               'gym_rules': len((ck.get('gym_memory') or {}).get('rules', []))},
                     'protocol': 'R5 v2 Blue via R5V2Runner.blue (thinking on, T=0.7, no indication); 1 repeat'})
        for c in cases:
            for cond in a.conditions:
                jobs.append((name, rn, ck, c, cond))
    cfg = E.build_config(arms, cases, out, 0.0, note='R5 v2 checkpoints (scripts/r5v2_eval_v4.py); Modal vLLM, $0 API')
    if a.bank:
        cfg.update(bank=a.bank, bank_sha256=E.file_sha(Path(a.bank)), bank_config=a.bank_config, eval_v4_config_sha256=None,
                   split_sha256=None, attacks_only=a.attacks_only)
    cfg['script'] = 'scripts/r5v2_eval_v4.py'
    (out / 'config.json').write_text(json.dumps(cfg, indent=1))
    (out / 'cases.jsonl').write_text(''.join(json.dumps(c) + '\n' for c in cases))
    pred_p = out / 'predictions.jsonl'
    done = set()
    if pred_p.exists():
        for x in pred_p.read_text().splitlines():
            r = json.loads(x)
            done.add((r['base_arm'], r['case_id'], r['image_condition']))
    lock = threading.Lock()

    def one(job):
        name, rn, ck, c, cond = job
        if (name, c['case_id'], cond) in done:
            return None
        if cond == 'true':
            paths = c['image_paths']
        elif cond == 'decoy':
            paths = raw[c['case_id']]['decoy']['image_paths']
        else:
            paths = [str(blank), str(blank)]
        s = {'study_id': c['study_id'], 'image_paths': paths, 'sentences': c['candidate']}
        st = rn.stage('eval', f"{name}-{cond}-{c['case_id']}", 'blue',
                      lambda mk: rn.blue(s, c['candidate'], ck['library_rules'], mk, memory=ck.get('gym_memory')))
        ok = st.get('status') == 'ok' and st.get('blue_status') == 'ok'
        result = {'status': 'ok' if ok else (st.get('blue_status') or st.get('status')),
                  'verdict': E.to_analyzer_verdict(st.get('blue')) if ok else None,
                  'proposed_verdict': E.to_analyzer_verdict(st.get('proposed_verdict')) if ok else None,
                  'views': st.get('views'), 'gate_audit': st.get('gate_audit'),
                  'exception_message': st.get('exception_message')}
        arm = next(x for x in arms if x['name'] == name)
        row = E.pred_row(c, arm, cond, 1, result, None, 0.0, 1)
        with lock:
            with open(pred_p, 'a') as f:
                f.write(json.dumps(row) + '\n')
        return row

    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        rows = [r for r in ex.map(one, jobs) if r]
    print(json.dumps({'new_rows': len(rows), 'invalid': sum(r['status'] != 'ok' for r in rows), 'arms': [x['name'] for x in arms]}))


if __name__ == '__main__':
    main()
