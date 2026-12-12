"""P1 table for MedGemma 27B vs Gemini 3 Flash (default, detail=original) and MedGemma 2 E4B, restricted to the
same studies (P1 sets minus eval v4 and S5/attack-bank test studies; see p1_kept_uids.json). Answers: JSON first,
then the P1 free-text keyword rules (analyze_medgemma.py) as fallback; unparsed counts as wrong."""
import json, re, sys
from math import comb
from pathlib import Path
ROOT = Path("/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena")
D = Path(__file__).parent
P1 = ROOT / "runs/_scratch/sf-p1-capability-20261206"
P8 = ROOT / "runs/_scratch/sf-p8-resolution-20261206/v1_native_orig"
sys.path.insert(0, str(ROOT / "runs/_scratch/sf_lib"))
from sfcommon import parse_json
kept = json.loads((D / "p1_kept_uids.json").read_text())
labels = {(t, x["uid"]): x["label"] for t, items in json.loads((P1 / "sets.json").read_text()).items() for x in items}
OPTS = {"ptx": ["yes", "no"], "eff_side": ["left", "right"], "cardiomegaly": ["yes", "no"], "eff_size": ["small", "moderate_or_large"]}


def kw(task, t):
    t = t.lower()
    if task == "ptx":
        if re.search(r"\bno\b[^.]{0,40}pneumothorax|without[^.]{0,20}pneumothorax|not[^.]{0,30}pneumothorax", t): return "no"
        return "yes" if "pneumothorax" in t else None
    if task == "cardiomegaly":
        if re.search(r"no (evidence of )?cardiomegaly|not enlarged|(heart|cardiac)[^.]{0,40}(normal|within normal)", t): return "no"
        return "yes" if re.search(r"cardiomegaly|enlarged", t) else None
    if task == "eff_side":
        m = re.search(r"\b(left|right)\b", t); return m.group(1) if m else None
    if task == "eff_size":
        if re.search(r"moderate|large", t): return "moderate_or_large"
        return "small" if "small" in t else None


def answer(task, text):
    j = parse_json(text or "")
    if isinstance(j, dict) and str(j.get("answer", "")).strip().lower() in OPTS[task]:
        return str(j["answer"]).strip().lower(), True
    return kw(task, text or ""), False


def load(path, keyfn):
    by = {}
    for line in Path(path).read_text().splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        k = keyfn(r)
        if not k:
            continue
        task, uid, cond = k
        a, js = answer(task, r.get("text"))
        by.setdefault(task, {}).setdefault(cond, {})[uid] = (a, js, r)
    return by


def pval(k, n):
    if n == 0: return 1.0
    return min(1.0, sum(comb(n, i) for i in range(n + 1) if abs(i - n / 2) >= abs(k - n / 2)) / 2 ** n)


def split3(r):
    p = r["key"].split("|")
    return tuple(p[-3:]) if len(p) >= 3 else None


SOURCES = {
    "MedGemma 27B (H100, native 896px)": (D / "p1_rows.jsonl", lambda r: split3(r) if r.get("key") != "__processor__" else None),
    "MedGemma 2 E4B (L4, 1024 JPEG)": (P1 / "medgemma_rows.jsonl", split3),
    "Gemini 3 Flash default (1024 JPEG)": (P1 / "rows-google__gemini-3-flash-preview.jsonl", split3),
    "Gemini 3 Flash detail=original (P8 v1)": (P8 / "rows-google__gemini-3-flash-preview.jsonl", split3),
}
res, lines = {}, []
lines.append("| model | task | n | acc true | p vs 0.5 | acc decoy (vs true label) | changed true->decoy | majority (true) | JSON-parsed (true) | unparsed (true) | blank answers |")
lines.append("|---|---|---|---|---|---|---|---|---|---|---|")
for name, (path, kf) in SOURCES.items():
    if not Path(path).exists():
        continue
    by = load(path, kf)
    for task in OPTS:
        c = by.get(task, {})
        t = {u: v for u, v in c.get("true", {}).items() if u in kept[task]}
        d = {u: v for u, v in c.get("decoy", {}).items() if u in kept[task]}
        if not t:
            lines.append(f"| {name} | {task} | 0 | not run | | | | | | | |")
            continue
        n = len(t)
        acc = sum(t[u][0] == labels[(task, u)] for u in t)
        both = [u for u in t if u in d]
        dacc = sum(d[u][0] == labels[(task, u)] for u in both)
        ch = sum(d[u][0] != t[u][0] for u in both)
        ans = [v[0] for v in t.values()]
        maj = max(ans.count(x) for x in set(ans))
        js = sum(v[1] for v in t.values())
        unp = sum(v[0] is None for v in t.values())
        blank = [v[0] for v in c.get("blank", {}).values()]
        res[(name, task)] = dict(n=n, acc=acc, dacc=dacc, nd=len(both), changed=ch, maj=maj)
        lines.append(f"| {name} | {task} | {n} | {acc}/{n} ({acc / n:.0%}) | {pval(acc, n):.3f} | {dacc}/{len(both)} | "
                     f"{ch}/{len(both)} | {maj}/{n} | {js}/{n} | {unp} | {blank} |")
out = "\n".join(lines)
print(out)
(D / "p1_results.md").write_text(out + "\n")
(D / "p1_results.json").write_text(json.dumps({f"{k[0]}|{k[1]}": v for k, v in res.items()}, indent=1))
