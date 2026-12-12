"""Eval v5 runner: scripts/run_eval_v4.py pointed at the frozen eval v5 bank (docs/final/EVAL_V5.md).

Not a fork: importing build_eval_v5 repoints build_eval_v4's paths (bank, split, config) to eval v5, and load_cases
checks configs/eval_v5.json against the sha recorded in docs/final/EVAL_V5.md instead of the eval v4 hash. Every
other behaviour (arms, R5 checkpoint loading, audited per-unit ledgers, caps, resume) is run_eval_v4's.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))
import build_eval_v5  # noqa: E402,F401  (repoints build_eval_v4 module globals)
import build_eval_v4 as B  # noqa: E402
import run_eval_v4 as R  # noqa: E402

EVAL_V5_CONFIG_SHA256 = "7ad5fcefdf0c63e8ec95a0ced7c2a89ac12c7e402e5534dcab67454db9d5bad9"


def load_cases():
    rows, cfg = B.load_bank(verify=True)
    if EVAL_V5_CONFIG_SHA256 and R.file_sha(B.CONFIG) != EVAL_V5_CONFIG_SHA256:
        raise ValueError("configs/eval_v5.json differs from the frozen hash in docs/final/EVAL_V5.md")
    rows = sorted(rows, key=lambda r: (int(r["study_id"]), r["case_id"]))
    return B.run_cases(rows), rows, cfg


R.load_cases = load_cases
R.RUNNER_VERSION = "eval-v5-runner-v1 (eval-v4-runner-v1 on the eval v5 bank)"

if __name__ == "__main__":
    R.main()
