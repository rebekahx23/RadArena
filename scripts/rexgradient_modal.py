"""ReXGradient-160K on Modal (second dataset). Nothing here runs on the laptop except the Modal client.

Terms (docs/final/REXGRADIENT_PLAN.md §1): non-commercial research only; no redistribution; download only the
portion needed ("downloading of the entire ... Repository ... is strictly prohibited"). Data never leaves the
Modal volume except aggregate stats and the small derived JSONL needed to run experiments.

Entry points (all use RADARENA_HF_SECRET, default huggingface-secret; the token is never printed):
  uv run --with modal==1.7.0 modal run scripts/rexgradient_modal.py::metadata      # metadata CSV/JSON only (~0.43 GB with train CSV; no images)
  uv run --with modal==1.7.0 modal run scripts/rexgradient_modal.py::smoke         # <= $1: test/valid metadata + 1 index chunk
  uv run --with modal==1.7.0 modal run scripts/rexgradient_modal.py::index         # tar header index via HTTP range reads (64 parallel chunks)
  uv run --with modal==1.7.0 modal run scripts/rexgradient_modal.py::select --n 4000
  uv run --with modal==1.7.0 modal run scripts/rexgradient_modal.py::extract       # fetch only the selected PNGs by range
Stop with `modal app stop radarena-rexgradient`; verify with `modal app list`.

Subset strategy: the images ship as one uncompressed tar split into deid_png.part00..09 (15.5 GB each,
~155 GB). A tar has no central index, but every member header sits on a 512-byte boundary and states the
member size, so we can walk headers with HTTP Range requests (512 B each) and build an offset index without
transferring image bytes, then range-read only the selected PNGs. This keeps the download to the subset we use.
"""
import json
import os
import time

import modal

REPO = "rajpurkarlab/ReXGradient-160K"
REV = "b9277dd929190931f5a8b6ae19f3e3c8aae2f1f7"  # pinned (HF API sha, 2025-12-08)
HF_SECRET = os.getenv("RADARENA_HF_SECRET", "huggingface-secret")
PART_SIZE = 15496275782
N_PARTS = 10  # part09 may be shorter; sizes are read from the HF tree API at run time

app = modal.App("radarena-rexgradient")
vol = modal.Volume.from_name("radarena-rexgradient-data", create_if_missing=True)
image = modal.Image.debian_slim(python_version="3.12").pip_install(
    "huggingface-hub==1.33.0", "hf-xet", "pandas", "requests", "pillow", "zstandard").env({"HF_HUB_DISABLE_TELEMETRY": "1"})
# the loader is stdlib-only, so ship the single file instead of the whole package
_HERE = os.path.dirname(os.path.abspath(__file__))
image = image.add_local_file(os.path.join(_HERE, "..", "src", "radarena", "rexgradient.py"), "/root/rexgradient.py")
secret = modal.Secret.from_name(HF_SECRET)
META = "/data/metadata"


def _token():
    t = os.environ.get("HF_TOKEN") or os.environ.get("HUGGING_FACE_HUB_TOKEN") or os.environ.get("HF_API_TOKEN")
    assert t, "HF token missing from secret"
    return t


# ---------------------------------------------------------------- metadata
@app.function(image=image, secrets=[secret], volumes={"/data": vol}, cpu=2, memory=8192, timeout=1800, retries=0)
def fetch_metadata(include_train: bool = True) -> dict:
    from huggingface_hub import hf_hub_download
    files = ["test_metadata.csv", "test_metadata.json", "test_metadata_view_position.json",
             "valid_metadata.csv", "valid_metadata.json", "valid_metadata_view_position.json",
             "interstitial_pattern_bbox.json"]
    if include_train:
        files += ["train_metadata.csv", "train_metadata_view_position.json"]
    os.makedirs(META, exist_ok=True)
    got = {}
    for f in files:
        p = hf_hub_download(REPO, f"metadata/{f}", repo_type="dataset", revision=REV, token=_token(),
                            local_dir="/data")
        got[f] = os.path.getsize(p)
    vol.commit()
    return got


@app.function(image=image, volumes={"/data": vol}, cpu=2, memory=16384, timeout=1800, retries=0)
def summarize_metadata() -> dict:
    import pandas as pd
    out = {}
    for split in ["train", "valid", "test"]:
        p = f"{META}/{split}_metadata.csv"
        if not os.path.exists(p):
            continue
        df = pd.read_csv(p, low_memory=False)
        s = {"rows": len(df), "columns": list(df.columns), "text_columns": {}}
        for c in df.columns:
            if not pd.api.types.is_numeric_dtype(df[c]):
                v = df[c].fillna("").astype(str).str.strip()
                words = v.str.split().str.len()
                nonempty = (v != "") & (~v.str.lower().isin(["nan", "none", "n/a"]))
                if words.mean() > 2:  # free-text columns only
                    s["text_columns"][c] = {"nonempty_share": round(float(nonempty.mean()), 4),
                                            "mean_words_nonempty": round(float(words[nonempty].mean()), 1),
                                            "median_words_nonempty": float(words[nonempty].median())}
        out[split] = s
    vp = f"{META}/test_metadata_view_position.json"
    if os.path.exists(vp):
        d = json.load(open(vp))
        k0 = next(iter(d)) if isinstance(d, dict) else 0
        ex = d[k0] if isinstance(d, dict) else d[0]
        out["test_view_position_json"] = {"type": type(d).__name__, "len": len(d),
                                          "example_keys": list(ex.keys()) if isinstance(ex, dict) else str(ex)[:300]}
    tj = f"{META}/test_metadata.json"
    if os.path.exists(tj):
        d = json.load(open(tj))
        k0 = next(iter(d)) if isinstance(d, dict) else 0
        ex = d[k0] if isinstance(d, dict) else d[0]
        out["test_json"] = {"type": type(d).__name__, "len": len(d),
                            "example_keys": list(ex.keys()) if isinstance(ex, dict) else str(ex)[:300]}
    return out


@app.function(image=image, volumes={"/data": vol}, cpu=1, memory=8192, timeout=600, retries=0)
def peek(split: str = "test", n: int = 2, seed: int = 0) -> list:
    """Two example rows (text truncated) for a human to paraphrase. Stays in the operator console only."""
    import pandas as pd
    df = pd.read_csv(f"{META}/{split}_metadata.csv", low_memory=False)
    rows = df.sample(n, random_state=seed).to_dict("records")
    return [{k: (str(v)[:400] if isinstance(v, str) else v) for k, v in r.items()} for r in rows]


@app.function(image=image, volumes={"/data": vol}, cpu=2, memory=16384, timeout=1800, retries=0)
def section_report() -> dict:
    """Per split: non-empty share and words per section (indication vs IU ~5 words), view coverage, eligibility."""
    import sys
    sys.path.insert(0, "/root")
    import rexgradient as rx
    out = {}
    for split in ["train", "valid", "test"]:
        if os.path.exists(f"{META}/{split}_metadata.csv"):
            try:
                out[split] = rx.section_stats(rx.load_studies(META, split))
            except KeyError as e:  # alias mismatch: report the real columns so the loader can be fixed
                out[split] = {"error": str(e)[:2000]}
    json.dump(out, open("/data/section_stats.json", "w"), indent=1)
    vol.commit()
    return out


@app.local_entrypoint()
def metadata(include_train: bool = True):
    t0 = time.time()
    print("fetched:", fetch_metadata.remote(include_train))
    print(json.dumps(summarize_metadata.remote(), indent=1))
    print(json.dumps(section_report.remote(), indent=1))
    print("elapsed_s", round(time.time() - t0))


@app.local_entrypoint()
def examples(split: str = "test", n: int = 2):
    for r in peek.remote(split, n):
        print(json.dumps(r, indent=1, default=str))


# ---------------------------------------------------------------- tar header index (range reads)
def _part_url(i: int) -> str:
    return f"https://huggingface.co/datasets/{REPO}/resolve/{REV}/deid_png.part{i:02d}"


class _RangeReader:
    """Random access over the concatenated parts using HTTP Range requests (redirects to the CDN are followed)."""

    def __init__(self, sizes, token):
        import requests
        self.s = requests.Session()
        self.s.headers["Authorization"] = f"Bearer {token}"
        self.sizes = sizes
        self.starts = [sum(sizes[:i]) for i in range(len(sizes))]
        self.total = sum(sizes)
        self.urls = {}

    def _url(self, i):
        # resolve once per part to the signed CDN URL (avoids a redirect per request)
        if i not in self.urls:
            r = self.s.get(_part_url(i), headers={"Range": "bytes=0-0"}, allow_redirects=False, timeout=60)
            self.urls[i] = r.headers.get("Location") or _part_url(i)
        return self.urls[i]

    def read(self, off, n):
        out = b""
        while n > 0:
            i = max(j for j, s in enumerate(self.starts) if s <= off)
            local = off - self.starts[i]
            take = min(n, self.sizes[i] - local)
            for attempt in range(5):
                try:
                    r = self.s.get(self._url(i), headers={"Range": f"bytes={local}-{local + take - 1}"},
                                   timeout=120)
                    if r.status_code in (401, 403):  # signed URL expired
                        self.urls.pop(i, None)
                        raise IOError(r.status_code)
                    r.raise_for_status()
                    break
                except Exception:  # noqa: BLE001
                    time.sleep(2 ** attempt)
            else:
                raise IOError(f"range read failed at {off}")
            out += r.content
            off += take
            n -= take
        return out


def _part_sizes(token):
    import requests
    t = requests.get(f"https://huggingface.co/api/datasets/{REPO}/tree/{REV}", timeout=60,
                     headers={"Authorization": f"Bearer {token}"}).json()
    sz = {x["path"]: x["size"] for x in t if x["path"].startswith("deid_png.part")}
    return [sz[f"deid_png.part{i:02d}"] for i in range(len(sz))]


def _parse_header(h: bytes):
    if h == b"\0" * 512:
        return None
    name = h[0:100].rstrip(b"\0").decode("utf-8", "replace")
    size = int(h[124:136].rstrip(b"\0 ").decode() or "0", 8) if h[124] < 128 else int.from_bytes(h[125:136], "big")
    typ = h[156:157]
    prefix = h[345:500].rstrip(b"\0").decode("utf-8", "replace") if h[257:262] == b"ustar" else ""
    return (f"{prefix}/{name}" if prefix else name), size, typ


def _valid_header(h: bytes) -> bool:
    """POSIX tar header checksum (chksum field counted as spaces) + ustar magic; makes resync false positives ~0."""
    if len(h) < 512 or h[257:262] != b"ustar":
        return False
    try:
        want = int(h[148:156].rstrip(b"\0 ").decode() or "x", 8)
    except ValueError:
        return False
    return want == sum(h[:148]) + 8 * 32 + sum(h[156:512])


def _sync(rr, off: int, window: int = 4 << 20) -> int:
    """First valid header at a 512-aligned global offset >= off (scans forward in 4 MB windows)."""
    off = (off + 511) // 512 * 512
    while off < rr.total:
        buf = rr.read(off, min(window, rr.total - off))
        for k in range(0, len(buf) - 511, 512):
            if _valid_header(buf[k:k + 512]):
                return off + k
        off += len(buf) // 512 * 512
    return rr.total


@app.function(image=image, secrets=[secret], volumes={"/data": vol}, cpu=1, memory=2048, timeout=4 * 3600,
              retries=1)
def index_chunk(k: int, n_chunks: int) -> dict:
    """Walk tar headers from the first header at/after chunk k's nominal start to the first header at/after chunk
    k+1's nominal start. One 512-B range request per member (+1 for GNU long names); image bytes are skipped.
    Writes /data/tar_index/chunk_<k>.jsonl. Chunks are independent, so this fans out in parallel."""
    tok = _token()
    rr = _RangeReader(_part_sizes(tok), tok)
    lo = 0 if k == 0 else _sync(rr, rr.total * k // n_chunks)
    hi = rr.total if k == n_chunks - 1 else _sync(rr, rr.total * (k + 1) // n_chunks)
    os.makedirs("/data/tar_index", exist_ok=True)
    out = f"/data/tar_index/chunk_{k:03d}.jsonl"
    off, n, longname, t0 = lo, 0, None, time.time()
    with open(out + ".tmp", "w") as f:
        while off < hi:
            h = rr.read(off, 512)
            p = _parse_header(h)
            if p is None:  # end-of-archive marker
                break
            name, size, typ = p
            data_off = off + 512
            nxt = data_off + ((size + 511) // 512) * 512
            if typ == b"L":
                longname = rr.read(data_off, size).rstrip(b"\0").decode("utf-8", "replace")
            else:
                if typ in (b"0", b"\0") and (longname or name).endswith(".png"):
                    f.write(json.dumps({"path": longname or name, "off": data_off, "size": size}) + "\n")
                    n += 1
                longname = None
            off = nxt
    os.replace(out + ".tmp", out)
    vol.commit()
    return {"chunk": k, "lo": lo, "hi": hi, "members": n, "elapsed_s": round(time.time() - t0)}


@app.function(image=image, volumes={"/data": vol}, cpu=1, memory=4096, timeout=1800, retries=0)
def merge_index() -> dict:
    vol.reload()
    files = sorted(f for f in os.listdir("/data/tar_index") if f.endswith(".jsonl"))
    n, seen, dup = 0, set(), 0
    with open("/data/tar_index.jsonl", "w") as out:
        for fn in files:
            for line in open(f"/data/tar_index/{fn}"):
                r = json.loads(line)
                if r["path"] in seen:
                    dup += 1
                    continue
                seen.add(r["path"])
                out.write(line)
                n += 1
    vol.commit()
    top = {}
    for pth in list(seen)[:200000]:
        top[pth.split("/")[0]] = top.get(pth.split("/")[0], 0) + 1
    return {"chunks": len(files), "members": n, "duplicates": dup, "top_level_dirs": dict(list(top.items())[:10])}


@app.local_entrypoint()
def index(n_chunks: int = 64, only: int = -1):
    """only >= 0 runs a single chunk (smoke). Expect ~273k PNG members in total."""
    ks = [only] if only >= 0 else list(range(n_chunks))
    for r in index_chunk.starmap([(k, n_chunks) for k in ks]):
        print(r, flush=True)
    if only < 0:
        print(merge_index.remote())


# ---------------------------------------------------------------- subset selection + extraction
@app.function(image=image, volumes={"/data": vol}, cpu=2, memory=16384, timeout=1800, retries=0)
def select_subset(n: int = 4000, split: str = "test", seed: int = 0) -> dict:
    """Pick studies with non-empty Findings and >=1 frontal + >=1 lateral image (from the view-position JSON).
    Writes /data/subset_<split>.json (study ids + image relpaths). Logic lives in src/radarena/rexgradient.py."""
    import sys
    sys.path.insert(0, "/root")
    import rexgradient as rx
    studies = rx.load_studies(META, split)
    pick = rx.select_studies(studies, n=n, seed=seed)
    out = f"/data/subset_{split}.json"
    json.dump({"split": split, "seed": seed, "n": len(pick), "studies": pick}, open(out, "w"))
    vol.commit()
    return {"eligible": sum(rx.eligible(s) for s in studies), "picked": len(pick), "path": out}


@app.function(image=image, secrets=[secret], volumes={"/data": vol}, cpu=4, memory=8192, timeout=6 * 3600,
              retries=0)
def extract_subset(split: str = "test", workers: int = 16) -> dict:
    """Range-read only the selected PNGs into /data/png/<relpath>."""
    from concurrent.futures import ThreadPoolExecutor
    tok = _token()
    sizes = _part_sizes(tok)
    sub = json.load(open(f"/data/subset_{split}.json"))
    want = {p for s in sub["studies"] for p in s["image_paths"]}
    loc = {}
    with open("/data/tar_index.jsonl") as f:
        for line in f:
            r = json.loads(line)
            key = r["path"].split("deid_png/", 1)[-1]
            if key in want or r["path"] in want:
                loc[key] = r
    missing = len(want) - len(loc)
    done = [0]

    def get(item):
        key, r = item
        dst = f"/data/png/{key}"
        if os.path.exists(dst) and os.path.getsize(dst) == r["size"]:
            return 0
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        b = _RangeReader(sizes, tok).read(r["off"], r["size"])
        assert b[:8] == b"\x89PNG\r\n\x1a\n", key
        open(dst, "wb").write(b)
        done[0] += 1
        if done[0] % 500 == 0:
            vol.commit()
            print("extracted", done[0], flush=True)
        return r["size"]

    with ThreadPoolExecutor(workers) as ex:
        nbytes = sum(ex.map(get, sorted(loc.items())))
    vol.commit()
    return {"wanted": len(want), "found_in_index": len(loc), "missing": missing, "bytes": nbytes}



@app.local_entrypoint()
def select(n: int = 4000, split: str = "test", seed: int = 0):
    print(select_subset.remote(n, split, seed))


@app.local_entrypoint()
def extract(split: str = "test", workers: int = 16):
    print(extract_subset.remote(split, workers))


@app.local_entrypoint()
def smoke():
    """<= $1 smoke: metadata (test+valid only), index the first 2,000 members, list a few paths."""
    print(fetch_metadata.remote(False))
    print(json.dumps(summarize_metadata.remote(), indent=1)[:4000])
    print(index_chunk.remote(0, 640))  # ~1/640 of the archive (~240 MB span, ~400 headers)


@app.function(image=image, secrets=[secret], cpu=1, memory=2048, timeout=600, retries=0)
def probe_header(off: int = 0, n: int = 1536) -> dict:
    """Debug: raw bytes at a global offset (tar header fields only; no image content is returned)."""
    tok = _token()
    rr = _RangeReader(_part_sizes(tok), tok)
    b = rr.read(off, n)
    blocks = []
    for k in range(0, len(b), 512):
        h = b[k:k + 512]
        blocks.append({"at": off + k, "valid": _valid_header(h), "magic": h[257:263].hex(),
                       "name_len": len(h[0:100].rstrip(b"\0")), "size_field": h[124:136].hex(),
                       "typeflag": h[156:157].hex(), "head_hex": h[:16].hex()})
    return {"len": len(b), "sizes": rr.sizes, "blocks": blocks}


@app.local_entrypoint()
def stats():
    print(json.dumps(summarize_metadata.remote(), indent=1))
    print(json.dumps(section_report.remote(), indent=1))


@app.local_entrypoint()
def probe(off: int = 0):
    print(json.dumps(probe_header.remote(off), indent=1))


@app.function(image=image, secrets=[secret], cpu=1, memory=4096, timeout=900, retries=0)
def probe_frames(offsets: list, window: int = 64 << 20) -> list:
    """Debug: count zstd frame magics (28 b5 2f fd) in windows at given global offsets, to see whether the archive is
    a single zstd frame (no random access) or many independent frames (seekable by frame)."""
    tok = _token()
    rr = _RangeReader(_part_sizes(tok), tok)
    out = []
    for off in offsets:
        b = rr.read(off, window)
        pos, hits = 0, []
        while True:
            i = b.find(b"\x28\xb5\x2f\xfd", pos)
            if i < 0:
                break
            hits.append({"at": off + i, "fhd": b[i + 4:i + 6].hex()})
            pos = i + 1
        out.append({"off": off, "window": len(b), "n_magic": len(hits), "first": hits[:5]})
    return out


@app.local_entrypoint()
def frames():
    P = 15496275782
    print(json.dumps(probe_frames.remote([0, P * 3 + 1000, P * 7 + 5000]), indent=1))


@app.function(image=image, secrets=[secret], volumes={"/data": vol}, cpu=2, memory=4096, timeout=1800, retries=0)
def prefix_order(compressed_bytes: int = 256 << 20) -> dict:
    """Debug: decompress only the first `compressed_bytes` of the (single-frame zstd) archive and list tar member
    paths, to learn the member order (does a bounded prefix hold usable test studies?). Image bytes are discarded."""
    import io
    import tarfile
    import zstandard
    tok = _token()
    rr = _RangeReader(_part_sizes(tok), tok)
    raw = rr.read(0, compressed_bytes)
    d = zstandard.ZstdDecompressor(max_window_size=2 ** 31).decompressobj()
    data = d.decompress(raw)
    names = []
    try:
        with tarfile.open(fileobj=io.BytesIO(data), mode="r|") as tf:
            for m in tf:
                if m.isfile():
                    names.append(m.name)
    except (tarfile.ReadError, EOFError):
        pass  # truncated last member
    split_of = {}
    for s in ("train", "valid", "test"):
        p = f"{META}/{s}_metadata_view_position.json"
        if os.path.exists(p):
            for k, r in json.load(open(p)).items():
                for ip in (r.get("ImagePath") or []):
                    split_of[str(ip).split("deid_png/", 1)[-1].lstrip("./")] = s
    hits = {}
    for n in names:
        key = n.split("deid_png/", 1)[-1].lstrip("./")
        s = split_of.get(key, "unknown(train-or-unloaded)")
        hits[s] = hits.get(s, 0) + 1
    pats = [n.split("deid_png/", 1)[-1].split("/")[0] for n in names]
    return {"decompressed_bytes": len(data), "ratio": round(len(data) / compressed_bytes, 3), "members": len(names),
            "by_split": hits, "patient_ids_sorted": pats == sorted(pats), "first_prefix": names[0][:40] if names else None,
            "example_meta_path": next(iter(split_of), None)}


@app.local_entrypoint()
def order():
    print(json.dumps(prefix_order.remote(), indent=1))


# ---------------------------------------------------------------- bounded prefix stream (approved Dec 6)
class _PartsStream:
    """Sequential read-only stream over deid_png.part00.. (HTTP streaming GETs), counting compressed bytes and
    aborting hard at `cap` bytes (user approval: stop by 30 GB; never a full-repository read)."""

    def __init__(self, token, n_parts, cap):
        import requests
        self.s = requests.Session()
        self.s.headers["Authorization"] = f"Bearer {token}"
        self.n_parts, self.cap, self.read_bytes, self.i = n_parts, cap, 0, 0
        self.it, self.buf = None, b""

    def _open(self):
        r = self.s.get(_part_url(self.i), stream=True, timeout=120)
        r.raise_for_status()
        self.it = r.iter_content(chunk_size=4 << 20)

    def read(self, n=-1):
        while len(self.buf) < (n if n > 0 else 1 << 30):
            if self.it is None:
                if self.i >= self.n_parts:
                    break
                self._open()
            try:
                c = next(self.it)
            except StopIteration:
                self.it, self.i = None, self.i + 1
                continue
            self.read_bytes += len(c)
            if self.read_bytes > self.cap:
                raise RuntimeError(f"CAP: compressed bytes read {self.read_bytes} > {self.cap}")
            self.buf += c
            if n <= 0:
                continue
        out, self.buf = (self.buf[:n], self.buf[n:]) if n > 0 else (self.buf, b"")
        return out


@app.function(image=image, secrets=[secret], volumes={"/data": vol}, cpu=4, memory=16384, timeout=3 * 3600,
              retries=0)
def stream_extract(split: str = "test", cap_gb: float = 30.0) -> dict:
    """Decompress from byte 0; write only the selected PNGs to /data/png/; stop when all are seen or at the cap."""
    import tarfile
    import zstandard
    tok = _token()
    sub = json.load(open(f"/data/subset_{split}.json"))
    want = {p for s in sub["studies"] for p in s["image_paths"]}
    got, seen_members, by_split = set(), 0, {}
    pre = {p for p in want if os.path.exists(f"/data/png/{p}")}  # already on the volume: skipped, not rewritten
    got |= pre
    total = sum(_part_sizes(tok))
    cap = int(cap_gb * 1e9) if cap_gb > 0 else total // 2  # cap_gb <= 0: 50% of the archive (user, Dec 6)
    print(f"stream: archive {total} B, cap {cap} B ({cap / total:.1%}); {len(pre)} selected images already present",
          flush=True)
    src = _PartsStream(tok, N_PARTS, cap)
    rdr = zstandard.ZstdDecompressor(max_window_size=2 ** 31).stream_reader(src, read_size=4 << 20)
    t0, last_log, status = time.time(), 0, "complete"
    try:
        with tarfile.open(fileobj=rdr, mode="r|") as tf:
            for m in tf:
                if not m.isfile():
                    continue
                seen_members += 1
                key = m.name.split("deid_png/", 1)[-1].lstrip("./")
                if key in want and key not in got:
                    data = tf.extractfile(m).read()
                    assert data[:8] == b"\x89PNG\r\n\x1a\n", key
                    dst = f"/data/png/{key}"
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    open(dst, "wb").write(data)
                    got.add(key)
                if src.read_bytes - last_log > 1e9:
                    last_log = src.read_bytes
                    vol.commit()
                    print(f"stream {src.read_bytes / 1e9:.1f} GB read, {seen_members} members, "
                          f"{len(got)}/{len(want)} selected, {time.time() - t0:.0f}s", flush=True)
                if len(got) == len(want):
                    break
    except RuntimeError as e:
        status = str(e)[:200]
    vol.commit()
    have = {p for p in want if os.path.exists(f"/data/png/{p}")}
    complete = sum(all(p in have for p in s["image_paths"]) for s in sub["studies"])
    res = {"status": status, "archive_bytes": total, "cap_bytes": cap, "compressed_bytes_read": src.read_bytes,
           "members_seen": seen_members, "wanted": len(want), "got": len(got), "already_present": len(pre),
           "new_images": len(got) - len(pre), "complete_studies": complete, "elapsed_s": round(time.time() - t0)}
    json.dump(res, open(f"/data/stream_extract_{split}_cap{cap}.json", "w"), indent=1)
    vol.commit()
    return res


@app.local_entrypoint()
def stream(split: str = "test", cap_gb: float = 30.0):
    print(stream_extract.remote(split, cap_gb))


@app.function(image=image, volumes={"/data": vol}, cpu=1, memory=4096, timeout=600)
def count_complete(split: str = "test") -> dict:
    sub = json.load(open(f"/data/subset_{split}.json"))["studies"]
    full = [s for s in sub if all(os.path.exists(f"/data/png/{p}") for p in s["image_paths"])]
    part = [s for s in sub if any(os.path.exists(f"/data/png/{p}") for p in s["image_paths"])]
    nbytes = sum(os.path.getsize(f"/data/png/{p}") for s in part for p in s["image_paths"]
                 if os.path.exists(f"/data/png/{p}"))
    return {"selected_studies": len(sub), "complete_studies": len(full), "partial_or_complete": len(part),
            "png_bytes_kept": nbytes}


@app.local_entrypoint()
def complete():
    print(count_complete.remote())
