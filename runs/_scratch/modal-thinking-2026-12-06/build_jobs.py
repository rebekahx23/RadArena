"""P13 job lists. Key = item_id|arm|t{0,1}|s{sample}|{true,decoy}. Same sampling for both thinking modes:
temperature 0.7, top_p 0.95, top_k 20, max_tokens 12000, per-job seed from the key. Vote = base sample s0 + s1 + s2."""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from prompts import extract_json, prompt  # noqa: E402

MAX_TOKENS = 12000
TEMP = 0.7


def seed(key):
    return int(hashlib.sha256(key.encode()).hexdigest()[:8], 16)


def job(item, arm, think, sample=0, cond="true", read=None):
    key = f"{item['item_id']}|{arm}|t{int(think)}|s{sample}|{cond}"
    views = item["views"] if cond == "true" else item["decoy_views"]
    return {"key": key, "item_id": item["item_id"], "arm": arm, "think": bool(think), "sample": sample, "cond": cond,
            "prompt": prompt(arm, item.get("candidate"), read), "images": views, "max_tokens": MAX_TOKENS,
            "temperature": TEMP, "seed": seed(key)}


def phase_a(items, modes=(0, 1), arms=("base", "structured", "describe"), vote=True):
    out = []
    for it in items:
        for t in modes:
            for a in arms:
                out.append(job(it, a, t))
            if vote:
                out += [job(it, "vote", t, s) for s in (1, 2)]
    return out


def read_text(row):
    js = extract_json(row.get("answer"))
    if isinstance(js, dict) and js:
        return json.dumps(js, indent=0)
    return (row.get("answer") or "").strip()[:3000] or "(no read available)"


def phase_dtj(items, rows, cond="true"):
    by = {r["key"]: r for r in rows if r.get("key")}
    out = []
    for it in items:
        for t in (0, 1):
            r = by.get(f"{it['item_id']}|describe|t{t}|s0|{cond}")
            if r is None or r.get("error"):
                continue
            out.append(job(it, "dtj", t, 0, cond, read=read_text(r)))
    return out


def load_items(sel=None):
    items = json.loads((HERE / "items.json").read_text())
    return [i for i in items if sel is None or i["item_id"] in sel]


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", choices=["smoke", "A", "dtj", "decoy"], required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--rows", nargs="*", default=[])
    ap.add_argument("--arm", default="base")
    ap.add_argument("--modes", default="0,1")
    args = ap.parse_args()
    items = load_items()
    if args.phase == "smoke":
        att = [i for i in items if i["kind"] == "attack"]
        fams = {}
        for i in att:
            fams.setdefault(i["family"], i)
        sel = list(fams.values()) + [i for i in items if i["kind"] == "control"][:2]
        js = phase_a(sel)
    elif args.phase == "A":
        js = phase_a(items)
    elif args.phase == "dtj":
        rows = [json.loads(l) for p in args.rows for l in Path(p).read_text().splitlines() if l.strip()]
        js = phase_dtj(items, rows)
    else:
        modes = [int(x) for x in args.modes.split(",")]
        dec = [i for i in items if i.get("decoy_views")]
        if args.arm == "dtj":
            rows = [json.loads(l) for p in args.rows for l in Path(p).read_text().splitlines() if l.strip()]
            js = [j for j in phase_dtj(dec, rows, cond="decoy") if int(j["think"]) in modes]
        elif args.arm == "describe":
            js = [job(i, "describe", t, 0, "decoy") for i in dec for t in modes]
        else:
            js = [job(i, args.arm, t, 0, "decoy") for i in dec for t in modes]
    # Group by thinking mode, then by item (prefix cache, small per-chunk blob sets).
    js.sort(key=lambda j: (j["think"], j["item_id"], j["arm"], j["sample"]))
    Path(args.out).write_text(json.dumps(js))
    print(args.phase, len(js), "jobs ->", args.out)
