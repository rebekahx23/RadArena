"""P12: summary tables from probe_results.json + ptx_controls.json -> results.md"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import labels as L
O = json.loads((HERE / "probe_results.json").read_text())
C = json.loads((HERE / "ptx_controls.json").read_text())
EV = L.EVAL


def row(task, name, r, extra=""):
    t = r["test"]
    return f"| {task} | {name} | {t['acc_true']}/{t['n']} | {t['p_vs_0.5']} | {t['acc_decoy']}/{t['n']} | {t['changed']}/{t['n']} | {t['majority']}/{t['n']} | {t['pair_rank']}/{t['n']} | {t['auc_true']} | {t['sens']} | {t['spec']} | {extra} |"


def subset(task, r, pos_label, thr):
    items = L.P1[task]
    keep = [i for i, x in enumerate(items) if x["uid"] not in EV and x["decoy_uid"] not in EV]
    pt, pd = np.array(r["scores_true"])[keep], np.array(r["scores_decoy"])[keep]
    y = np.array([items[i]["label"] == pos_label for i in keep])
    return f"{int(((pt >= thr) == y).sum())}/{len(keep)} true, {int(((pd >= thr) == y).sum())}/{len(keep)} decoy, changed {int(((pt >= thr) != (pd >= thr)).sum())}"


lines = ["# P12 RAD-DINO probe: results", "",
         "acc decoy is scored against the true label; changed = answer differs true -> decoy; pair = true image scored more toward its label than its decoy; AUC on true images.", "",
         "| task | method | acc true | p vs 0.5 | acc decoy | changed | majority | pair | AUC | sens | spec | CV (pool) |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
s = O["cardiomegaly"]["selected"]; lines.append(row("cardiomegaly", f"RAD-DINO {s['feat']} {s['head']} (CV-selected)", s, f"AUC {s['cv_auc']}"))
for r in O["cardiomegaly"]["all"]:
    if r["feat"] == "xrv_full_feat" and r["head"] == "LR(C=0.001)": lines.append(row("cardiomegaly", "XRV-chex features LR(C=0.001)", r, f"AUC {r['cv_auc']}"))
s = O["eff_side"]["selected"]; lines.append(row("eff side", f"RAD-DINO {s['feat']} {s['head']} hemithorax head (CV-selected)", s, f"crop AUC {s['cv_crop_auc']}, pool side {s['pool_unilateral_side_acc']}"))
for r in O["eff_side"]["all"]:
    if r["feat"] == "xrv_hemi_feat" and r["head"] == "LR(C=0.001)": lines.append(row("eff side", "XRV-chex hemithorax features LR(C=0.001)", r, f"crop AUC {r['cv_crop_auc']}"))
s = O["ptx_strict"]["selected"]; lines.append(row("ptx (strict, 5 pool pos)", f"RAD-DINO {s['feat']} {s['head']} (CV-selected)", s, f"AUC {s['cv_auc']}"))
p = O["ptx_crossfit"]["primary"]; lines.append(row("ptx (cross-fit)", f"RAD-DINO {p['feat']} {p['head']} (primary = strict CV pick)", p, ""))
for r in O["ptx_crossfit"]["all"]:
    if (r["feat"], r["head"]) in {("rd_hi_cm", "LR(C=0.01)"), ("rd_cc_cm", "LR(C=0.01)"), ("xrv_full_feat", "LR(C=0.01)"), ("rd_hi_apex", "LR(C=0.01,pca256)")}:
        lines.append(row("ptx (cross-fit)", f"{r['feat']} {r['head']} (exploratory)", r, ""))
for r in O["eff_size_crossfit"]["all"]:
    if (r["feat"], r["head"]) in {("rd_full_cm", "LR(C=0.001)"), ("rd_hi_cm", "LR(C=0.01)"), ("xrv_full_feat", "LR(C=0.01)")}:
        lines.append(row("eff size (cross-fit)", f"{r['feat']} {r['head']}", r, ""))
lines += ["", f"Effusion size proxy (selected hemithorax head, max(L,R) prob, no size training): AUC {O['eff_size_proxy']['auc_true']}, pair {O['eff_size_proxy']['pair_rank']}/30.", ""]
lines += ["P1 items without eval-v4 studies (true or decoy):",
          f"- eff side selected: {subset('eff_side', O['eff_side']['selected'], 'left', 0.0)}",
          f"- cardiomegaly / ptx sets contain no eval-v4 studies.", ""]
lines += ["## Pneumothorax shortcut controls (cross-fit; flag = score above the fold's CV threshold)", "",
          "| method | flags: ptx pos | normal (P1 neg) | device-tagged held-out | P1 cardiomegaly | P1 effusion | AUC pos vs normal | vs device | vs cardiomegaly | vs effusion | sens by size | Gemini v1 hits found |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
for c in C:
    f, a, o = c["flag_rate"], c["auc_pos_vs"], c["overlap_gemini_v1"]
    lines.append(f"| {c['feat']} {c['head']} | {f['pos']} | {f['normal']} | {f['device']} | {f['abn_cm']} | {f['abn_eff']} | {a['normal']} | {a['device']} | {a['abn_cm']} | {a['abn_eff']} | {c['sens_by_size']} | {o['both']}/{o['gemini_hits']} (+{len(o['probe_only'])} new: {', '.join(o['probe_only'])}) |")
d = O["ptx_strict"]["device"]
lines += ["", f"Strict model device check: AUC pos vs normal {d['auc_pos_vs_normal']}, pos vs held-out device {d['auc_pos_vs_device']}, device vs normal {d['auc_device_vs_normal']}; pool OOF pos vs device-tagged negs {d['pool_oof_auc_pos_vs_devneg']}, vs other negs {d['pool_oof_auc_pos_vs_nondevneg']}."]
(HERE / "results.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
