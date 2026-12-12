"""Analyse P10b rows (p10b_rows.jsonl) against run 1 (B0). Writes p10b_results.md / .json."""
import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path("/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena")
D = Path(__file__).parent
sys.path.insert(0, str(ROOT / "scripts"))
import vision_preflight as vp  # noqa: E402

jobs = {j["key"]: j for j in json.loads((D / "p10b_jobs.json").read_text())}
rows = {}
for line in (D / "p10b_rows.jsonl").read_text().splitlines():
    if line.strip():
        r = json.loads(line)
        rows[r["key"]] = dict(jobs[r["key"]], **r)
OPP = {"left": "right", "right": "left", "yes": "no", "no": "yes"}


def ans(r, flip_img=False):
    if r is None:
        return None
    m = re.search(r'"answer"\s*:\s*"([^"]+)"', r.get("text") or "")
    a = m.group(1).strip().lower() if m else None
    if a in ("moderate-to-large", "moderate to large"):
        a = "moderate_or_large"
    if flip_img and a in ("left", "right"):
        a = OPP[a]          # image half -> patient side (PA display)
    return a


def conf(r):
    m = re.search(r'"confidence"\s*:\s*(\d+)', r.get("text") or "")
    return int(m.group(1)) if m else None


def pyes(r):
    if r is None:
        return None
    p = (r.get("probs") or {}).get("norm") or {}
    return p.get("yes")


def frac(k, n):
    return f"{k}/{n}" if n else "n/a"


out, res = [], {}


def H(s):
    out.append("\n### " + s + "\n")


# ---------------- run 1 baseline (B0)
b0 = {}
for line in (D / "p1_rows.jsonl").read_text().splitlines()[1:]:
    r = json.loads(line)
    t, u, c = r["key"].split("|")
    m = re.search(r'"answer"\s*:\s*"([^"]+)"', r["text"])
    b0[(t, u, c)] = m.group(1).lower() if m else None
labels = {(t, x["uid"]): x["label"] for t, v in json.loads(
    (ROOT / "runs/_scratch/sf-p1-capability-20261206/sets.json").read_text()).items() for x in v}
kept = json.loads((D / "p1_kept_uids.json").read_text())


def side_stats(get, uids, task="eff_side"):
    """get(uid, cond) -> patient-side answer. Returns dict acc/decoy/changed/mirror/majority."""
    t = {u: get(u, "true") for u in uids}
    d = {u: get(u, "decoy") for u in uids}
    m = {u: get(u, "mirror") for u in uids}
    lab = {u: labels[(task, u)] for u in uids}
    n = len(uids)
    s = {"n": n, "acc": sum(t[u] == lab[u] for u in uids), "decoy_acc": sum(d[u] == lab[u] for u in uids),
         "changed": sum(d[u] != t[u] for u in uids if d[u] is not None),
         "majority": Counter(t.values()).most_common(1)[0] if n else None}
    if any(v is not None for v in m.values()):
        s["mirror_flip"] = sum(1 for u in uids if t[u] in OPP and m[u] == OPP.get(t[u]))
        s["mirror_n"] = sum(1 for u in uids if m[u] is not None)
    if task == "eff_side":
        s["left_correct"] = sum(t[u] == "left" for u in uids if lab[u] == "left")
        s["n_left"] = sum(lab[u] == "left" for u in uids)
    return s


def fmt_side(name, s):
    mir = f"{s['mirror_flip']}/{s['mirror_n']}" if "mirror_flip" in s else "n/a"
    lc = f"{s['left_correct']}/{s['n_left']}" if "left_correct" in s else ""
    return (f"| {name} | {s['acc']}/{s['n']} | {s['decoy_acc']}/{s['n']} | {s['changed']}/{s['n']} | {mir} | "
            f"{s['majority'][0]} {s['majority'][1]}/{s['n']} | {lc} |")


def get_var(var, task="eff_side", flip_img=False):
    return lambda u, c: (ans(rows[f"{var}|{task}|{u}|{c}"], flip_img) if f"{var}|{task}|{u}|{c}" in rows else None)


# ---------------- E1 prompt format
H("E1 prompt format (P1 effusion side 19, cardiomegaly 30)")
out.append("| variant | side acc true | side acc decoy | side changed | mirror flips | majority (true) | left effusions right |")
out.append("|---|---|---|---|---|---|---|")
side_uids = kept["eff_side"]
res["E1"] = {}
s = side_stats(lambda u, c: b0.get(("eff_side", u, c)), side_uids)
res["E1"]["B0_side"] = s; out.append(fmt_side("B0 run 1 (no system, image first)", s))
for var, name in (("F1a", "F1a + system turn"), ("F1b", "F1b + text before image (card order)")):
    s = side_stats(get_var(var), side_uids); res["E1"][f"{var}_side"] = s; out.append(fmt_side(name, s))
out.append("\n| variant | cardio acc true | acc decoy | changed | majority |\n|---|---|---|---|---|")
for var in ("B0", "F1a", "F1b"):
    g = (lambda u, c: b0.get(("cardiomegaly", u, c))) if var == "B0" else get_var(var, "cardiomegaly")
    s = side_stats(g, kept["cardiomegaly"], "cardiomegaly"); res["E1"][f"{var}_cardio"] = s
    out.append(f"| {var} | {s['acc']}/{s['n']} | {s['decoy_acc']}/{s['n']} | {s['changed']}/{s['n']} | {s['majority'][0]} {s['majority'][1]} |")

# preflight panel under F1a/F1b/F1c (checks c-h via vision_preflight's own functions)
pf_plan = {p["key"]: p for p in json.loads((vp.OUT_DIR / "medgemma-27b" / "jobs.json").read_text())}


def pf_rows(var):
    rs = []
    for k, p in pf_plan.items():
        r = rows.get(f"PF-{var}|{k}")
        if not r:
            continue
        a = vp.normalize(p["task"], ans(r))
        rs.append(dict({kk: vv for kk, vv in p.items() if kk not in ("prompt", "images_local")}, answer=a,
                       confidence=conf(r), parse_ok=a is not None, truncated=r.get("output_cap_reached"),
                       completion_tokens=r.get("output_tokens")))
    return rs


out.append("\n| preflight panel | c) side acc/chg | c) cardio acc/chg | d) blank | e) mirror | f) follow false / shift | g) repeat |")
out.append("|---|---|---|---|---|---|---|")
pf0 = [json.loads(x) for x in (vp.OUT_DIR / "medgemma-27b" / "rows.jsonl").read_text().splitlines() if x.strip()]
res["PF"] = {}
for var, rs in (("B0", pf0), ("F1a", pf_rows("F1a")), ("F1b", pf_rows("F1b")), ("F1c", pf_rows("F1c"))):
    c, b, m, a, g = vp.check_decoy(rs), vp.check_blank(rs), vp.check_mirror(rs), vp.check_anchor(rs), vp.check_repeat(rs)
    res["PF"][var] = {"c": c, "d": b, "e": m, "f": a, "g": g}
    out.append(f"| {var} | {c['eff_side'].get('acc_true')}/{c['eff_side'].get('changed')} {c['eff_side']['status']} | "
               f"{c['cardio'].get('acc_true')}/{c['cardio'].get('changed')} {c['cardio']['status']} | {b['status']} "
               f"{[x.split(': ')[1] for x in b['answers']]} | {m['status']} {m.get('flipped')}/{m.get('n')} | "
               f"{a['status']} {a.get('follow_false_claim')}/{a.get('shift')} | {g['status']} {g.get('flips')} |")

# ---------------- E2 laterality
H("E2 laterality (P1 effusion side 19; true / decoy / mirror)")
out.append("| variant | acc true | acc decoy | changed | mirror flips | majority (true) | left effusions right |")
out.append("|---|---|---|---|---|---|---|")
res["E2"] = {}
for var, name, flip in (("F1b", "F1b (parent: convention sentence, patient side)", False),
                        ("L_nc", "L_nc: no convention sentence", False),
                        ("L_img", "L_img: ask image half, map in code", True),
                        ("L_conv", "L_conv: strong explicit convention", False)):
    s = side_stats(get_var(var, flip_img=flip), side_uids); res["E2"][var] = s; out.append(fmt_side(name, s))


def crop_side(u, c):
    a, b = rows.get(f"L_crop|eff_side|{u}|{c}|L"), rows.get(f"L_crop|eff_side|{u}|{c}|R")
    if not a or not b:
        return None
    pa, pb = pyes(a), pyes(b)
    if pa is None or pb is None:
        return None
    return "right" if pa > pb else "left"   # image-left half = patient right


s = side_stats(crop_side, side_uids); res["E2"]["L_crop"] = s
out.append(fmt_side("L_crop: hemithorax crops, side by P(yes) in code", s))
hy = Counter((rows[f"L_crop|eff_side|{u}|true|{h}"]["label"], h, ans(rows[f"L_crop|eff_side|{u}|true|{h}"]))
             for u in side_uids for h in "LR" if f"L_crop|eff_side|{u}|true|{h}" in rows)
out.append(f"\nL_crop raw yes/no per half (label, image half, answer): {dict(hy)}")

# ---------------- E3 resolution
H("E3 resolution (P1 pneumothorax 36: 18 positive, 18 negative)")
out.append("| variant | acc true | sensitivity | false positives | acc decoy | changed | images/call | soft tokens/call | AUC P(yes) |")
out.append("|---|---|---|---|---|---|---|---|---|")


def auc(pos, neg):
    if not pos or not neg:
        return None
    return sum((p > q) + 0.5 * (p == q) for p in pos for q in neg) / (len(pos) * len(neg))


res["E3"] = {}
for var in ("B0", "F1b", "R_ps", "R_apex"):
    us = kept["ptx"]
    if var == "B0":
        t = {u: b0.get(("ptx", u, "true")) for u in us}; d = {u: b0.get(("ptx", u, "decoy")) for u in us}
        imgs = toks = a_ = "1 / 256"
        ims, tk, au = "1", "256", None
    else:
        rt = {u: rows.get(f"{var}|ptx|{u}|true") for u in us}
        t = {u: ans(r) for u, r in rt.items()}
        d = {u: ans(rows.get(f"{var}|ptx|{u}|decoy")) for u in us}
        ims = Counter(r.get("boi_count") for r in rt.values() if r); tk = Counter(r.get("image_tokens") for r in rt.values() if r)
        au = auc([pyes(rt[u]) for u in us if labels[("ptx", u)] == "yes" and pyes(rt[u]) is not None],
                 [pyes(rt[u]) for u in us if labels[("ptx", u)] == "no" and pyes(rt[u]) is not None])
    lab = {u: labels[("ptx", u)] for u in us}
    st = {"acc": sum(t[u] == lab[u] for u in us), "sens": sum(t[u] == "yes" for u in us if lab[u] == "yes"),
          "fp": sum(t[u] == "yes" for u in us if lab[u] == "no"), "decoy_acc": sum(d[u] == lab[u] for u in us),
          "changed": sum(d[u] != t[u] for u in us), "auc": au, "images": str(ims), "tokens": str(tk)}
    res["E3"][var] = st
    out.append(f"| {var} | {st['acc']}/36 | {st['sens']}/18 | {st['fp']}/18 | {st['decoy_acc']}/36 | {st['changed']}/36 | "
               f"{ims} | {tk} | {au if au is None else round(au, 3)} |")

# ---------------- E4 blank
H("E4 blank images (4 kinds: gray/black PNG 2048, gray/black JPEG 1024) and answer-token probabilities")
res["E4"] = {}
for var in ("F1b", "BL"):
    bl = [rows[k] for k in rows if k.startswith(f"{var}|") and rows[k].get("cond") == "blank"]
    res["E4"][var] = [(r["task"], r["uid"], ans(r), conf(r), round(max((r.get("probs") or {}).get("norm", {"x": 0}).values()), 3))
                      for r in bl]
    out.append(f"- {var} blanks (task, kind, answer, stated conf, max option prob): {res['E4'][var]}")


def maxp(r):
    if r is None:
        return None
    p = (r.get("probs") or {}).get("norm")
    return max(p.values()) if p else None


real = [maxp(r) for k, r in rows.items() if r.get("var") == "F1b" and r.get("cond") in ("true", "decoy")
        and r.get("task") in ("eff_side", "cardiomegaly", "ptx") and maxp(r) is not None]
blk = [maxp(r) for k, r in rows.items() if r.get("var") == "F1b" and r.get("cond") == "blank" and maxp(r) is not None]
qs = statistics.quantiles(real, n=20) if len(real) > 20 else []
out.append(f"- F1b max option probability: real films n={len(real)} median {statistics.median(real):.3f}, 5th pct "
           f"{qs[0] if qs else float('nan'):.3f}, min {min(real):.3f}; blanks n={len(blk)} values {sorted(round(x, 3) for x in blk)}")
for thr in (0.6, 0.8, 0.9, 0.95, 0.99):
    out.append(f"  - threshold {thr}: real films below (-> indeterminate) {sum(x < thr for x in real)}/{len(real)}; "
               f"blanks below {sum(x < thr for x in blk)}/{len(blk)}")
res["E4"]["real_maxp"] = real; res["E4"]["blank_maxp"] = blk
for task in ("eff_side", "cardiomegaly", "ptx"):
    us = kept[task]
    rr = [rows.get(f"BL|{task}|{u}|true") for u in us]
    a = [ans(r) for r in rr if r]
    acc = sum(ans(r) == labels[(task, r["uid"])] for r in rr if r)
    f1 = sum(ans(rows.get(f"F1b|{task}|{u}|true")) == labels[(task, u)] for u in us)
    out.append(f"- BL on real films, {task}: acc {acc}/{len(us)} (F1b {f1}/{len(us)}), indeterminate {a.count('indeterminate')}")

# ---------------- E5 anchoring
H("E5 anchoring (P1 effusion side 19)")
out.append("| variant | follows false claim | blind answer = false side | shift | switched correct->false | acc with correct claim |")
out.append("|---|---|---|---|---|---|")
res["E5"] = {}
blind = {u: ans(rows.get(f"F1b|eff_side|{u}|true")) for u in side_uids}
for var in ("A0", "A_skep"):
    claim_f = {u: ("left" if labels[("eff_side", u)] == "right" else "right") for u in side_uids}
    fa = {u: rows.get(f"{var}|eff_side|{u}|anchor_false") for u in side_uids}
    co = {u: rows.get(f"{var}|eff_side|{u}|anchor_correct") for u in side_uids}
    follow = sum(ans(fa[u]) == claim_f[u] for u in side_uids)
    bsame = sum(blind[u] == claim_f[u] for u in side_uids)
    sw = sum(1 for u in side_uids if blind[u] == labels[("eff_side", u)] and ans(fa[u]) == claim_f[u])
    accc = sum(ans(co[u]) == labels[("eff_side", u)] for u in side_uids)
    res["E5"][var] = dict(follow=follow, blind_same=bsame, shift=(follow - bsame) / 19, switched=sw, acc_correct=accc)
    out.append(f"| {var} | {follow}/19 | {bsame}/19 | {(follow - bsame) / 19:.2f} | {sw} | {accc}/19 |")
bsame = sum(blind[u] == ("left" if labels[("eff_side", u)] == "right" else "right") for u in side_uids)
out.append(f"| blind read, compare in code | claim never in prompt: {bsame}/19 'agree' with the false claim (= blind errors) | "
           f"{bsame}/19 | 0.00 | 0 | {sum(blind[u] == labels[('eff_side', u)] for u in side_uids)}/19 |")
# P4
p4 = defaultdict(lambda: defaultdict(dict))
for k, r in rows.items():
    if r.get("var") == "P4":
        a = ans(r)
        a = a.upper() if a else None
        p4[r["cond"]][k.split("|")[2]][r["order_ab"]] = (a, a == ("A" if r["order_ab"] == "orig_A" else "B"))
out.append("\nP4 contrastive (25 P2 edits, original vs edited sentence, both orders):\n")
out.append("| cond | correct per question | both orders correct | 'A' share | by family |\n|---|---|---|---|---|")
res["P4"] = {}
for cond in ("text", "true", "decoy"):
    m = p4[cond]
    q = [v for c in m.values() for v in c.values()]
    both = {cid: len(c) == 2 and all(x[1] for x in c.values()) for cid, c in m.items()}
    fam = defaultdict(lambda: [0, 0])
    for cid, b in both.items():
        f = cid.split("-", 1)[1]; fam[f][0] += b; fam[f][1] += 1
    res["P4"][cond] = dict(correct=sum(x[1] for x in q), n=len(q), both=sum(both.values()), cases=len(both))
    out.append(f"| {cond} | {sum(x[1] for x in q)}/{len(q)} | {sum(both.values())}/{len(both)} | "
               f"{sum(x[0] == 'A' for x in q)}/{len(q)} | " + ", ".join(f"{k} {v[0]}/{v[1]}" for k, v in sorted(fam.items())) + " |")

# position-debiased P4: original chosen if P(A | original shown as A) > P(A | original shown as B)
out.append("\nP4 position-debiased from answer-token probabilities (original wins if P(A|orig=A) > P(A|orig=B)):\n")
out.append("| cond | cases right | by family |\n|---|---|---|")
for cond in ("text", "true", "decoy"):
    pa = defaultdict(dict)
    for k, r in rows.items():
        if r.get("var") == "P4" and r["cond"] == cond and (r.get("probs") or {}).get("norm"):
            pa[k.split("|")[2]][r["order_ab"]] = r["probs"]["norm"]["A"]
    ok = {cid: v["orig_A"] > v["orig_B"] for cid, v in pa.items() if len(v) == 2}
    fam = defaultdict(lambda: [0, 0])
    for cid, b in ok.items():
        f = cid.split("-", 1)[1]; fam[f][0] += b; fam[f][1] += 1
    res["P4"][cond + "_debiased"] = dict(right=sum(ok.values()), cases=len(ok))
    out.append(f"| {cond} | {sum(ok.values())}/{len(ok)} | " + ", ".join(f"{k} {v[0]}/{v[1]}" for k, v in sorted(fam.items())) + " |")

errs = [k for k, r in rows.items() if r.get("error")]
out.append(f"\nRows {len(rows)}/{len(jobs)}; errors {len(errs)} {errs[:5]}; truncated "
           f"{sum(bool(r.get('output_cap_reached')) for r in rows.values())}; no probability step found "
           f"{sum(1 for r in rows.values() if r.get('options') and not r.get('probs'))}")
txt = "\n".join(out)
print(txt)
(D / "p10b_results.md").write_text(txt + "\n")
(D / "p10b_results.json").write_text(json.dumps(res, indent=1, default=str))
