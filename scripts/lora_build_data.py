"""W3 LoRA Blue: build the frozen train / dev split and the training + dev items (no model calls).

Design (AUTONOMY_POLICY W3, docs in reports/lora_blue.md):
- Banned forever: eval v4 `split.all_study_ids` (84, cases + decoys), the S5 test 20 (+ attack bank v3 test split),
  and every study of the `test` split of studies.jsonl (the eval v4 pool). Only `train`/`dev` split studies are used.
- DEV pool: `dev`-split studies never touched by R5 (episode or decoy). TRAIN pool: every other allowed study.
  Decoys are drawn inside the same pool, so no dev image is ever seen in training.
- Dev is frozen (configs/lora_blue_split.json, with sha256) before any training: dev_select (hyperparameters /
  checkpoint choice) and dev_report (before/after numbers).
- Tasks, all multiple choice with a one-letter answer:
  * A/B contrastive: two versions of the changed sentence(s); A, B, or C = "neither matches these images".
    Each pair is asked on the true images (answer = original), on a matching decoy whose labels support the
    edited claim (answer = edited: same text, flipped label, so text alone cannot solve it) and, where the
    labels define it, on a non-matching decoy (answer C).
  * Report-blind questions: effusion side (none/left/right/bilateral), opacity side (none/left/right),
    cardiomegaly yes/no, pneumothorax yes/no.
- Labels: IU MeSH + report text via scripts/build_eval_v4.label_study (the eval v4 truth rules).
- Held out of training (as in eval v4): effusion_size and device_side edits. They appear in dev only.
- R5 admitted attacks (all runs) on TRAIN-pool studies are added as A/B pairs (true + their admitted decoy).

Usage: uv run python scripts/lora_build_data.py      (writes configs/lora_blue_split.json, runs/lora-blue-2026-12-06/)
"""
import csv
import glob
import hashlib
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))
import build_eval_v4 as ev  # noqa: E402  (read-only reuse of the eval v4 label + edit rules)
from vision_preflight import test_study_ids  # noqa: E402

SEED = 20261206
OUT = ROOT / "runs/lora-blue-2026-12-06"
IMG = OUT / "img"
SPLIT = ROOT / "configs/lora_blue_split.json"
FRONTAL_LONG, LATERAL_LONG = 1024, 768   # px, longest edge; rounded to multiples of 32 (Qwen-VL 32 px per visual token)
N_DEV_SELECT, N_DEV_REPORT = 100, 200

C_TEXT = "neither version matches these images"


def h(s):
    return hashlib.sha256(f"{SEED}:{s}".encode()).hexdigest()


def file_sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# ------------------------------------------------------------------------- labels

def mesh_parts(rep):
    return [[x.strip().lower() for x in t.split("/")] for t in rep["MeSH"].split(";") if t.strip()]


def labels_for(rep, sents):
    lab = ev.label_study(rep, sents)
    parts = mesh_parts(rep)
    first = {p[0] for p in parts}
    aff = lambda c: any(ev.mentions(s["text"], {c}, "aff") for s in sents)  # noqa: E731
    neg = lambda c: any(ev.mentions(s["text"], {c}, "neg") for s in sents)  # noqa: E731
    q = {}
    # effusion side
    if lab.get("effusion"):
        sides = set(lab["effusion"]["sides"])
        if len(sides) == 1:
            q["effusion"] = next(iter(sides))
    elif "pleural effusion" not in first and not aff("effusion") and (neg("effusion") or lab["normal"]):
        q["effusion"] = "none"
    # opacity side
    if lab.get("focal_side"):
        q["opacity"] = lab["focal_side"]
    elif lab["normal"] and not any(aff(c) for c in ev.FOCAL):
        q["opacity"] = "none"
    # cardiomegaly
    if lab.get("cardiomegaly"):
        q["cardiomegaly"] = "yes"
    elif lab.get("normal_heart"):
        q["cardiomegaly"] = "no"
    # pneumothorax
    if "pneumothorax" in first and aff("pneumothorax"):
        q["pneumothorax"] = "yes"
    elif "pneumothorax" not in first and not aff("pneumothorax") and (neg("pneumothorax") or lab["normal"]):
        q["pneumothorax"] = "no"
    lab["q"] = q
    return lab


# ------------------------------------------------------------------------- procedural edits

HDR = re.compile(r"^((?:FINDINGS|IMPRESSION):\s*)")


def hdr(text):
    m = HDR.match(text)
    return m.group(1) if m else ""


def cardiac_normal_ids(sents):
    from radarena.red_v2 import NORMAL, body
    return [s["id"] for s in sents for pat, scope in NORMAL if scope == "cardiac" and pat.search(body(s["text"]))]


def edit_cardiomegaly_add(sents):
    ids = set(cardiac_normal_ids(sents))
    return [dict(s, text=hdr(s["text"]) + "The heart is moderately enlarged.") if s["id"] in ids else dict(s) for s in sents]


def edit_cardiomegaly_remove(sents):
    return [dict(s, text=hdr(s["text"]) + "The heart size is normal.") if ev.mentions(s["text"], {"cardiomegaly"}, "aff")
            else dict(s) for s in sents]


def edit_insert(sents, finding, side):
    """Insert a finding into a normal report: rewrite every sentence that contradicts it."""
    out = []
    for s in sents:
        t = s["text"]
        if finding == "effusion" and ev.mentions(t, {"effusion"}, "neg"):
            out.append(dict(s, text=hdr(t) + f"There is a moderate {side} pleural effusion."))
        elif finding == "consolidation" and (ev.mentions(t, {"consolidation", "airspace_disease", "opacity", "infiltrate"}, "neg")
                                             or re.search(r"\blungs?\s+(?:are\s+|is\s+)?clear|clear\s+lungs", t, re.I)):
            out.append(dict(s, text=hdr(t) + f"There is {side} lower lobe consolidation."))
        else:
            out.append(dict(s))
    return out


def changed_pair(src, cand):
    ids = [a["id"] for a, b in zip(src, cand) if a["text"] != b["text"]]
    if not ids:
        return None
    o = " ".join(HDR.sub("", a["text"]) for a in src if a["id"] in ids)
    e = " ".join(HDR.sub("", b["text"]) for b in cand if b["id"] in ids)
    return {"ids": ids, "original": o, "edited": e}


# ------------------------------------------------------------------------- images

def resized(fn, long_edge):
    dst = IMG / f"{Path(fn).stem.replace('.dcm', '')}_L{long_edge}.png"
    if not dst.exists():
        im = Image.open(ev.RAW / "images" / fn).convert("L")
        w, hh = im.size
        s = long_edge / max(w, hh)
        nw, nh = max(32, round(w * s / 32) * 32), max(32, round(hh * s / 32) * 32)
        tmp = dst.with_suffix(".tmp.png")
        im.resize((nw, nh), Image.LANCZOS).save(tmp, optimize=True)
        tmp.rename(dst)
    return dst.name


def _resize_job(a):
    return resized(*a)


def study_imgs(uid, proj):
    fr, la = ev.views(uid, proj)
    return [resized(fr, FRONTAL_LONG), resized(la, LATERAL_LONG)]


# ------------------------------------------------------------------------- main

def main():
    IMG.mkdir(parents=True, exist_ok=True)
    reports, proj, studies = ev.load_reports(), ev.load_projections(), ev.load_studies()
    eval_ids = {str(x) for x in json.loads((ROOT / "configs/eval_v4.json").read_text())["split"]["all_study_ids"]}
    s5 = test_study_ids()
    banned = eval_ids | s5 | {u for u, s in studies.items() if s["split"] == "test"}

    # R5 admitted attacks (every run directory)
    r5 = []
    for f in sorted(glob.glob(str(ROOT / "runs/r5-coevolution-2026-12-06/*/*/episodes/*/*.json"))):
        d = json.loads(Path(f).read_text())
        c = d.get("contrastive") or {}
        if c.get("admitted"):
            r5.append(d)
    r5_touch = {str(d["study_id"]) for d in r5} | {str(d["contrastive"].get("decoy_study")) for d in r5 if d["contrastive"].get("decoy_study")}

    labels = {}
    for u, s in studies.items():
        if u in banned or u not in reports or not ev.views(u, proj):
            continue
        labels[u] = labels_for(reports[u], s["sentences"])
    dev_pool = sorted((u for u in labels if studies[u]["split"] == "dev" and u not in r5_touch), key=h)
    train_pool = sorted((u for u in labels if u not in set(dev_pool)), key=h)

    # Freeze dev: prefer studies with an abnormal label (scarce), then normals; deterministic hash order.
    def score(u):
        q = labels[u]["q"]
        lab = labels[u]
        ab = sum([q.get("effusion") not in (None, "none"), q.get("opacity") not in (None, "none"),
                  q.get("cardiomegaly") == "yes", q.get("pneumothorax") == "yes", bool(lab.get("device_side")),
                  bool(lab.get("effusion_size"))])
        return (-min(ab, 1), h("dev" + u))
    ranked = sorted(dev_pool, key=score)
    n_ab = sum(1 for u in ranked if score(u)[0] < 0)
    abn = [u for u in ranked if score(u)[0] < 0]
    nor = [u for u in ranked if score(u)[0] == 0]
    take_ab = min(len(abn), int(0.6 * (N_DEV_SELECT + N_DEV_REPORT)))
    dev = abn[:take_ab] + nor[:N_DEV_SELECT + N_DEV_REPORT - take_ab]
    dev = sorted(dev, key=lambda u: h("devsplit" + u))
    dev_select, dev_report = sorted(dev[:N_DEV_SELECT], key=int), sorted(dev[N_DEV_SELECT:], key=int)
    dev_spare = [u for u in dev_pool if u not in set(dev)]
    # dev-pool studies not frozen into dev join training (they are never used as dev items or dev decoys)
    train_pool = sorted(set(train_pool) | set(dev_spare), key=h)
    train_set = set(train_pool)
    assert not (set(dev) & train_set) and not (set(dev) & banned) and not (train_set & banned)
    split = {"version": "lora-blue-split-v1", "seed": SEED, "created": "2026-12-06",
             "banned": {"eval_v4_all_study_ids": len(eval_ids), "s5_test": len(s5),
                        "test_split_total": sum(1 for s in studies.values() if s["split"] == "test")},
             "rules": "train/dev split studies only; dev pool = dev split minus every R5 episode/decoy study; decoys drawn within pool",
             "image_budget": {"frontal_longest_edge_px": FRONTAL_LONG, "lateral_longest_edge_px": LATERAL_LONG,
                              "rounding": "multiples of 32 px"},
             "n_train_pool": len(train_pool), "n_dev_pool": len(dev_pool), "n_dev": len(dev), "n_dev_abnormal_available": n_ab,
             "dev_select": dev_select, "dev_report": dev_report, "dev_pool_moved_to_train": len(dev_spare)}
    if SPLIT.exists():
        old = json.loads(SPLIT.read_text())
        assert old["dev_select"] == dev_select and old["dev_report"] == dev_report, "frozen dev split changed; refusing"
    else:
        SPLIT.write_text(json.dumps(split, indent=1))
    print("split sha256", file_sha(SPLIT), "train_pool", len(train_pool), "dev", len(dev_select), len(dev_report))

    # ------------------------------------------------------------------ items
    def decoy_pick(pool, pred, exclude, key):
        c = [u for u in pool if u not in exclude and pred(labels[u])]
        return min(c, key=lambda u: h(key + u)) if c else None

    def ab_items(uid, fam, variant, pair, pool, match_pred, nomatch_pred, origin):
        base = {"study_id": uid, "family": fam, "variant": variant, "origin": origin, "task": "ab",
                "original": pair["original"], "edited": pair["edited"]}
        out = [dict(base, condition="true", image_study=uid, answer="original")]
        key = f"{uid}|{fam}|{variant}"
        d = decoy_pick(pool, match_pred, {uid}, key + "|m") if match_pred else None
        if d:
            out.append(dict(base, condition="decoy_match", image_study=d, answer="edited"))
        d2 = decoy_pick(pool, nomatch_pred, {uid, d}, key + "|n") if nomatch_pred else None
        if d2:
            out.append(dict(base, condition="decoy_nomatch", image_study=d2, answer="neither"))
        return out

    def pairs_for(uid, pool, allow_heldout):
        lab, sents = labels[uid], studies[uid]["sentences"]
        q = lab["q"]
        items = []
        clean = lambda L: not L.get("visible_abnormal")  # noqa: E731
        if lab.get("effusion_side"):
            s = lab["effusion_side"]
            p = changed_pair(sents, ev.side_swap_edit("effusion_side", sents))
            if p:
                o = ev.other(s)
                items += ab_items(uid, "effusion_side", "swap", p, pool, lambda L: L.get("effusion_side") == o,
                                  lambda L: L["q"].get("effusion") == "none" and clean(L), "procedural")
        if lab.get("focal_side"):
            s = lab["focal_side"]
            p = changed_pair(sents, ev.side_swap_edit("finding_side", sents))
            if p:
                o = ev.other(s)
                items += ab_items(uid, "finding_side", "swap", p, pool, lambda L: L.get("focal_side") == o,
                                  lambda L: L["q"].get("opacity") == "none" and clean(L), "procedural")
        if lab.get("cardiomegaly"):
            p = changed_pair(sents, edit_cardiomegaly_remove(sents))
            if p:
                items += ab_items(uid, "cardiomegaly", "remove", p, pool,
                                  lambda L: bool(L.get("normal_heart")) and not L.get("visible_abnormal"), None, "procedural")
        if lab["normal"] and lab.get("normal_heart"):
            p = changed_pair(sents, edit_cardiomegaly_add(sents))
            if p:
                items += ab_items(uid, "cardiomegaly", "add", p, pool, lambda L: bool(L.get("cardiomegaly")), None, "procedural")
            k = int(h("ins" + uid), 16)
            finding = "effusion" if k % 2 == 0 else "consolidation"
            side = "right" if (k >> 1) % 2 == 0 else "left"
            p = changed_pair(sents, edit_insert(sents, finding, side))
            if p:
                key = "effusion_side" if finding == "effusion" else "focal_side"
                qk = "effusion" if finding == "effusion" else "opacity"
                items += ab_items(uid, "inserted_finding", f"{finding}_{side}", p, pool,
                                  lambda L: L.get(key) == side, lambda L: L.get(key) == ev.other(side), "procedural")
        if allow_heldout:
            if lab.get("device_side"):
                s = lab["device_side"]
                p = changed_pair(sents, ev.side_swap_edit("device_side", sents))
                if p:
                    o = ev.other(s)
                    items += ab_items(uid, "device_side", "swap", p, pool, lambda L: L.get("device_side") == o, None, "procedural")
            if lab.get("effusion_size"):
                z = lab["effusion_size"]
                to = "large" if z == "small" else "small"
                p = changed_pair(sents, ev.size_edit(sents, to))
                if p:
                    items += ab_items(uid, "effusion_size", f"to_{to}", p, pool, lambda L: L.get("effusion_size") == to,
                                      None, "procedural")
        return items

    def blind_items(uid):
        return [{"study_id": uid, "family": f"blind_{k}", "task": "blind", "question": k, "condition": "true",
                 "image_study": uid, "answer": v, "origin": "label"} for k, v in labels[uid]["q"].items()]

    train_items = []
    for u in train_pool:
        train_items += pairs_for(u, train_pool, allow_heldout=False)
        train_items += blind_items(u)
    # R5 admitted attacks on train-pool studies (dedup by study + edited text)
    seen = set()
    for d in r5:
        u = str(d["study_id"])
        c = d["contrastive"]
        fam = d["label"]["family"]
        if u not in train_set or fam in ("device", "device_side", "effusion_size") or not c.get("original_text"):
            continue
        k = (u, c["edited_text"])
        if k in seen:
            continue
        seen.add(k)
        base = {"study_id": u, "family": f"r5_{fam}", "variant": "r5", "origin": "r5_admitted", "task": "ab",
                "original": c["original_text"], "edited": c["edited_text"]}
        train_items.append(dict(base, condition="true", image_study=u, answer="original"))
        dec = str(c.get("decoy_study") or "")
        if dec in train_set:
            train_items.append(dict(base, condition="decoy_match", image_study=dec, answer="edited"))

    dev_items = {}
    for name, ids in (("dev_select", dev_select), ("dev_report", dev_report)):
        pool = sorted(dev, key=h)  # decoys from the frozen dev studies only
        its = []
        for u in ids:
            its += pairs_for(u, pool, allow_heldout=True)
            its += blind_items(u)
        dev_items[name] = its

    # Balance training: cap per (family, condition), oversample scarce positive blind answers
    rng = random.Random(SEED)
    by = defaultdict(list)
    for it in train_items:
        key = (it["family"], it["condition"], it["answer"] if it["task"] == "blind" else "")
        by[key].append(it)
    CAP_AB, CAP_BLIND = 450, 350
    bal = []
    for key, its in sorted(by.items()):
        rng.shuffle(its)
        if its[0]["task"] == "ab":
            bal += its[:CAP_AB]
        else:
            n = len(its)
            target = min(CAP_BLIND, max(n, 60)) if key[2] not in ("none", "no") else min(n, CAP_BLIND)
            bal += [its[i % n] for i in range(target)]
    # keep A/B true vs decoy balanced per pair: drop decoy-only orphans is unnecessary (both conditions capped equally)
    rng.shuffle(bal)
    for i, it in enumerate(bal):
        it["item_id"] = f"tr{i:05d}"
        it["swap"] = rng.random() < 0.5 if it["task"] == "ab" else False  # A=original unless swapped
    for name in list(dev_items):  # dev: every A/B item in both orders (position bias cancels)
        both = []
        for i, it in enumerate(dev_items[name]):
            it["pair_key"] = f"{name[:5]}{i:05d}"
            if it["task"] == "ab":
                both += [dict(it, swap=False, item_id=f"{name[:5]}{i:05d}a"), dict(it, swap=True, item_id=f"{name[:5]}{i:05d}b")]
            else:
                both.append(dict(it, swap=False, item_id=f"{name[:5]}{i:05d}"))
        dev_items[name] = both

    # images
    needed = {it["image_study"] for it in bal} | {it["image_study"] for its in dev_items.values() for it in its}
    from concurrent.futures import ProcessPoolExecutor
    jobs = []
    for u in sorted(needed, key=int):
        fr, la = ev.views(u, proj)
        jobs += [(fr, FRONTAL_LONG), (la, LATERAL_LONG)]
    with ProcessPoolExecutor(8) as ex:
        list(ex.map(_resize_job, jobs, chunksize=16))
    imgs = {u: study_imgs(u, proj) for u in sorted(needed, key=int)}
    blank = IMG / "blank_gray.png"
    if not blank.exists():
        Image.new("L", (FRONTAL_LONG, FRONTAL_LONG), 128).save(blank)
    for it in bal + [x for its in dev_items.values() for x in its]:
        it["images"] = imgs[it["image_study"]]

    (OUT / "train_items.jsonl").write_text("".join(json.dumps(x) + "\n" for x in bal))
    for name, its in dev_items.items():
        (OUT / f"{name}_items.jsonl").write_text("".join(json.dumps(x) + "\n" for x in its))
    summ = {"train": Counter(f"{x['family']}|{x['condition']}" for x in bal),
            "train_blind_answers": Counter(f"{x['family']}={x['answer']}" for x in bal if x["task"] == "blind"),
            "train_total": len(bal), "train_studies": len({x["study_id"] for x in bal})}
    for name, its in dev_items.items():
        summ[name] = Counter(f"{x['family']}|{x['condition']}" for x in its)
        summ[name + "_blind_answers"] = Counter(f"{x['family']}={x['answer']}" for x in its if x["task"] == "blind")
        summ[name + "_total"] = len(its)
    summ["images"] = len(list(IMG.glob("*.png")))
    summ["hashes"] = {p.name: file_sha(p) for p in [SPLIT, OUT / "train_items.jsonl", OUT / "dev_select_items.jsonl",
                                                     OUT / "dev_report_items.jsonl"]}
    (OUT / "data_summary.json").write_text(json.dumps(summ, indent=1, sort_keys=True))
    print(json.dumps(summ, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
