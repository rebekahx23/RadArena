"""Adversarial LoRA co-evolution (radarena-advlora): build A/B scoring items for Red's candidate pool, the fixed
arena v3 dev set and the eval v4 bank, in W3's item format (scripts/lora_modal.py build_prompt).

- pool: arena v3 train-pool items that pass the headline visibility rule (aggregator.headline_visible: visible by an
  admission-independent reader and not label_noise_suspect). 451 items. Red may only admit from this set.
- dev: arena v3 dev_frozen items that are headline-visible (129) or text-balanced (58); union 169 (18 overlap).
  Flags hv / tb kept so each subset is reported separately.
- eval v4: W3's frozen eval_v4_items.jsonl A/B rows (136 rows = 34 attacks x {true, decoy} x 2 orders). Test only.
Each arena item -> 4 rows: {true, decoy_match} x {order A=original, order A=edited}.
Images: same budget as W3 (frontal 1024 px, lateral 768 px longest edge, multiples of 32); reused from W3's
resized cache when present (read-only), otherwise resized here. At most one frontal + one lateral view.
Writes runs/adv-lora-2026-12-06/{pool,dev,eval_v4}_items.jsonl and img/.
"""
import json
import shutil
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from radarena.arena_v3.aggregator import headline_visible  # noqa: E402

OUT = ROOT / "runs/adv-lora-2026-12-06"
IMG = OUT / "img"
W3 = ROOT / "runs/lora-blue-2026-12-06"
FR, LA = 1024, 768


def resized(path, long_edge):
    name = f"{Path(path).name.replace('.dcm.png', '').replace('.png', '')}_L{long_edge}.png"
    dst = IMG / name
    if dst.exists():
        return name
    src = W3 / "img" / name
    if src.exists():
        shutil.copyfile(src, dst)
        return name
    im = Image.open(ROOT / path).convert("L")
    w, h = im.size
    s = long_edge / max(w, h)
    nw, nh = max(32, round(w * s / 32) * 32), max(32, round(h * s / 32) * 32)
    im.resize((nw, nh), Image.LANCZOS).save(dst, optimize=True)
    return name


def view_imgs(views):
    fr = [v for v in views if (v.get("projection") or "").lower().startswith("front")]
    la = [v for v in views if (v.get("projection") or "").lower().startswith("lat")]
    out = []
    if fr:
        out.append(resized(fr[0]["path"], FR))
    if la:
        out.append(resized(la[0]["path"], LA))
    if not out:
        out.append(resized(views[0]["path"], FR))
    return out


def rows_for(it, extra):
    base = {"study_id": str(it["study_id"]), "family": it["family"], "finding": it.get("finding"), "task": "ab",
            "origin": "arena_v3", "src_item": it["item_id"], "original": it["sentence_source"],
            "edited": it["sentence_edited"], **extra}
    out = []
    for cond, st, views, ans in (("true", str(it["study_id"]), it["views"], "original"),
                                 ("decoy_match", str(it["decoy"]["study_id"]), it["decoy"]["views"], "edited")):
        ims = view_imgs(views)
        for sw in (False, True):
            out.append(dict(base, condition=cond, image_study=st, images=ims, answer=ans, swap=sw,
                            pair_key=f"{it['item_id']}|{cond}", item_id=f"{it['item_id']}|{cond}|{'b' if sw else 'a'}"))
    return out


def main():
    IMG.mkdir(parents=True, exist_ok=True)
    pools = ROOT / "runs/arena-v3/pools"
    tr = [json.loads(x) for x in (pools / "train.visibility.jsonl").read_text().splitlines() if x.strip()]
    dv = [json.loads(x) for x in (pools / "dev_frozen.visibility.jsonl").read_text().splitlines() if x.strip()]
    pool = []
    for it in tr:
        if headline_visible(it.get("visibility")):
            cell = f"{it['family']}|{it.get('finding')}|{it.get('side') or it.get('size') or '-'}"
            pool += rows_for(it, {"cell": cell, "text_balanced": bool(it["admission"].get("text_balanced")),
                                  "text_only_margin": it["admission"].get("text_only_margin"),
                                  "visibility": {k: it["visibility"].get(k) for k in ("status", "reader", "score")} |
                                  {"independent": (it["visibility"].get("independent") or {}).get("status")}})
    dev = []
    for it in dv:
        hv, tb = headline_visible(it.get("visibility")), bool(it["admission"].get("text_balanced"))
        if hv or tb:
            dev += rows_for(it, {"hv": hv, "tb": tb})
    ev = [json.loads(x) for x in (W3 / "eval_v4_items.jsonl").read_text().splitlines() if x.strip()]
    ev = [r for r in ev if r["task"] == "ab"]
    for r in ev:
        for n in r["images"]:
            if not (IMG / n).exists():
                shutil.copyfile(W3 / "img" / n, IMG / n)
    for name, rows in (("pool", pool), ("dev", dev), ("eval_v4", ev)):
        (OUT / f"{name}_items.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
        print(name, len(rows), "rows", len({r["pair_key"].split("|")[0] for r in rows}), "items")
    # leakage guard: pool/dev studies never in eval v4 or the S5 test studies (arena v3 splits exclude them)
    sp = json.loads((ROOT / "configs/arena_v3_splits.json").read_text())
    excl = {str(s) for v in sp["excluded"].values() for s in (v if isinstance(v, list) else [])}
    used = {r["study_id"] for r in pool + dev} | {r["image_study"] for r in pool + dev}
    assert not used & excl, sorted(used & excl)[:10]
    print("images", len(list(IMG.glob("*.png"))), "excluded-overlap 0")


if __name__ == "__main__":
    main()
