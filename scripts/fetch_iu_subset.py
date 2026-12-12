"""Fetch only the IU chest X-ray files an eval v4 quick start needs, and verify them.

The full Kaggle export is ~14 GB (7,470 PNGs, about 1.7 MB each). One eval v4 case needs 4 PNGs (true study + decoy
study, frontal + lateral) plus the two CSVs (~2 MB). This script installs exactly those files into
data/raw/iu_xray/ (the layout scripts/run_eval_v4.py reads) and checks every image against the SHA-256 recorded in
the frozen bank (data/processed/eval_v4_bank.jsonl) and both CSVs against reports/benchmark_inventory.json.

Sources, tried in order (the first that has a file wins; nothing is overwritten):
  1. data/raw/iu_xray/ itself (a full download already in place: nothing to do)
  2. data/quickstart/iu_xray/   (optional small sample pack, if the maintainers ship one; see data/README.md)
  3. --from-dir DIR             (any folder holding the files, searched recursively by file name; e.g. files you
                                 downloaded one by one from the Kaggle web page, or `kaggle datasets download -f` output)
  4. --from-zip ZIP             (the full Kaggle ZIP; only the needed members are extracted). Default:
                                 data/downloads/iu_xray.zip if it exists
  5. --kaggle                   (Kaggle API, single-file downloads; needs KAGGLE_USERNAME + KAGGLE_KEY or
                                 ~/.kaggle/kaggle.json). Not tested by the authors: no Kaggle token was available.

Examples
  uv run python scripts/fetch_iu_subset.py                       # default quick-start case
  uv run python scripts/fetch_iu_subset.py --n 5                 # the 5-case smoke subset of run_eval_v4.py
  uv run python scripts/fetch_iu_subset.py --all --from-zip ~/Downloads/archive.zip   # all 68 eval v4 cases (~280 MB)
  uv run python scripts/fetch_iu_subset.py --list                # print the Kaggle paths of the needed files
"""
import argparse
import base64
import hashlib
import io
import json
import os
import shutil
import sys
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/iu_xray"
PACK = ROOT / "data/quickstart/iu_xray"
BANK = ROOT / "data/processed/eval_v4_bank.jsonl"
INVENTORY = ROOT / "reports/benchmark_inventory.json"
DEFAULT_CASE = "aeeb32ee35d8b4f67f4db6a5"
KAGGLE_DATASET = "raddar/chest-xrays-indiana-university"
KAGGLE_IMAGE_DIR = "images/images_normalized"   # layout inside the Kaggle export


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def bank_rows():
    return [json.loads(x) for x in BANK.read_text().splitlines() if x.strip()]


def smoke_ids(n):
    """Same deterministic subset as `run_eval_v4.py run --smoke N` (half attacks over distinct families, half controls)."""
    sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]
    import build_eval_v4 as B
    import run_eval_v4 as R
    rows = sorted(bank_rows(), key=lambda r: (int(r["study_id"]), r["case_id"]))
    return [c["case_id"] for c in R.select_cases(B.run_cases(rows), smoke=n)]


def needed(case_ids):
    """{relative path under data/raw/iu_xray: expected sha256 or None} for the CSVs and the cases' true + decoy images."""
    csv_sha = json.loads(INVENTORY.read_text())["data_inventory"]["source_csv_sha256"]
    want = {name: h for name, h in csv_sha.items()}
    rows = {r["case_id"]: r for r in bank_rows()}
    missing = [c for c in case_ids if c not in rows]
    if missing:
        raise SystemExit(f"Unknown eval v4 case IDs: {missing}")
    for cid in case_ids:
        r = rows[cid]
        for p, h in zip(r["image_paths"] + r["decoy"]["image_paths"], r["image_sha256"] + r["decoy"]["image_sha256"]):
            rel = Path(p).relative_to("data/raw/iu_xray").as_posix()
            want[rel] = h
    return want


def kaggle_path(rel):
    return rel if not rel.startswith("images/") else f"{KAGGLE_IMAGE_DIR}/{Path(rel).name}"


def ok(path, h):
    return path.is_file() and (h is None or sha256(path) == h)


def install_bytes(target, data, h):
    if h is not None and hashlib.sha256(data).hexdigest() != h:
        return False
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_suffix(target.suffix + ".part")
    tmp.write_bytes(data)
    tmp.replace(target)
    return True


def from_dir(directory, todo):
    index = {}
    for p in Path(directory).rglob("*"):
        if p.is_file():
            index.setdefault(p.name, []).append(p)
    got = []
    for rel, h in todo.items():
        for cand in index.get(Path(rel).name, []):
            if ok(cand, h):
                target = RAW / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(cand, target)
                got.append(rel)
                break
    return got


def from_zip(path, todo):
    got = []
    with zipfile.ZipFile(path) as z:
        by_name = {}
        for info in z.infolist():
            by_name.setdefault(Path(info.filename).name, []).append(info)
        for rel, h in todo.items():
            for info in by_name.get(Path(rel).name, []):
                if install_bytes(RAW / rel, z.read(info), h):
                    got.append(rel)
                    break
    return got


def kaggle_auth():
    user, key = os.environ.get("KAGGLE_USERNAME"), os.environ.get("KAGGLE_KEY")
    cfg = Path(os.environ.get("KAGGLE_CONFIG_DIR", Path.home() / ".kaggle")) / "kaggle.json"
    if not (user and key) and cfg.exists():
        d = json.loads(cfg.read_text())
        user, key = d.get("username"), d.get("key")
    if user and key:
        return "Basic " + base64.b64encode(f"{user}:{key}".encode()).decode()
    token = os.environ.get("KAGGLE_API_TOKEN")
    return f"Bearer {token}" if token else None


def from_kaggle(todo):
    auth = kaggle_auth()
    if not auth:
        print("  --kaggle: no Kaggle credentials (KAGGLE_USERNAME/KAGGLE_KEY, ~/.kaggle/kaggle.json or KAGGLE_API_TOKEN)",
              file=sys.stderr)
        return []
    got = []
    for rel, h in todo.items():
        url = (f"https://www.kaggle.com/api/v1/datasets/download/{KAGGLE_DATASET}/"
               f"{urllib.parse.quote(kaggle_path(rel), safe='')}")
        req = urllib.request.Request(url, headers={"Authorization": auth, "User-Agent": "radarena-fetch/1"})
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                data = resp.read()
        except urllib.error.HTTPError as exc:
            print(f"  --kaggle: HTTP {exc.code} for {kaggle_path(rel)}", file=sys.stderr)
            continue
        if data[:4] == b"PK\x03\x04" and not rel.endswith(".zip"):   # Kaggle may wrap a single file in a ZIP
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                data = z.read(z.infolist()[0])
        if install_bytes(RAW / rel, data, h):
            got.append(rel)
        else:
            print(f"  --kaggle: hash mismatch for {rel}; not installed", file=sys.stderr)
    return got


def ensure(case_ids, from_dirs=(), zip_path=None, kaggle=False, quiet=False):
    """Install and verify the files for case_ids. Returns the list of still-missing relative paths."""
    want = needed(case_ids)
    say = (lambda *a: None) if quiet else (lambda *a: print(*a, flush=True))
    todo = {}
    for rel, h in want.items():
        p = RAW / rel
        if p.is_file():
            if not ok(p, h):
                raise SystemExit(f"{p} exists but its SHA-256 differs from the frozen bank / inventory. "
                                 "Your copy of the IU export differs from the one used in the paper.")
        else:
            todo[rel] = h
    if not todo:
        say(f"data: all {len(want)} needed files present and verified under {RAW.relative_to(ROOT)}/")
        return []
    say(f"data: {len(todo)} of {len(want)} needed files missing; looking for them")
    sources = [("sample pack " + str(PACK.relative_to(ROOT)), lambda t: from_dir(PACK, t))] if PACK.is_dir() else []
    sources += [(f"--from-dir {d}", (lambda d: lambda t: from_dir(d, t))(d)) for d in from_dirs]
    zp = Path(zip_path) if zip_path else ROOT / "data/downloads/iu_xray.zip"
    if zp.is_file():
        sources.append((f"--from-zip {zp}", lambda t: from_zip(zp, t)))
    if kaggle:
        sources.append(("--kaggle", from_kaggle))
    for label, fn in sources:
        got = fn(todo)
        for rel in got:
            todo.pop(rel, None)
        if got:
            say(f"  {label}: installed {len(got)} file(s)")
        if not todo:
            break
    if todo:
        say("data: still missing (Kaggle paths):")
        for rel in todo:
            say(f"  {kaggle_path(rel)}")
    else:
        say(f"data: all {len(want)} needed files installed and verified")
    return list(todo)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--case", help=f"comma-separated eval v4 case IDs (default {DEFAULT_CASE})")
    p.add_argument("--n", type=int, help="the deterministic N-case smoke subset of run_eval_v4.py")
    p.add_argument("--all", action="store_true", help="all 68 eval v4 cases (148 PNGs, ~280 MB)")
    p.add_argument("--from-dir", action="append", default=[])
    p.add_argument("--from-zip")
    p.add_argument("--kaggle", action="store_true")
    p.add_argument("--list", action="store_true", help="only list the Kaggle paths of the needed files")
    a = p.parse_args(argv)
    if a.all:
        ids = [r["case_id"] for r in bank_rows()]
    elif a.n:
        ids = smoke_ids(a.n)
    else:
        ids = (a.case or DEFAULT_CASE).split(",")
    if a.list:
        for rel, h in needed(ids).items():
            print(f"{kaggle_path(rel)}  {h}")
        return
    missing = ensure(ids, a.from_dir, a.from_zip, a.kaggle)
    if missing:
        sys.exit("Some files are missing. Download them from https://www.kaggle.com/datasets/" + KAGGLE_DATASET +
                 " (single files from the web page, or the full ZIP) and rerun with --from-dir or --from-zip.")


if __name__ == "__main__":
    main()
