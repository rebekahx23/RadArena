"""P9 tool-augmented VLM arm. Gemini 3 Flash gets the P1 question with: the frontal image (same <=1024 JPEG as P1),
the segmentation overlay, two segmentation-guided crops (lower zones for effusion side, apices for pneumothorax;
none for cardiomegaly) and a tool-output text block computed by seg_tools.py ON THE IMAGE SHOWN (so under decoy the
tools also read the decoy). Classifier numbers use the 'chex' weights (CheXpert only, no OpenI) to avoid leakage.
Plain-image baseline = P1 Gemini 3 Flash rows (same model, prompt, temperature 0).
usage: python run_vlm_tools.py CAP [TASKS] [CONDS]"""
import base64
import json
import sys
from pathlib import Path

sys.path.insert(0, "/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena/runs/_scratch/sf_lib")
from sfcommon import Runner, img, txt, parse_json, assert_not_test, ROOT  # noqa: E402

OUT = Path(__file__).resolve().parent
P1 = ROOT / "runs/_scratch/sf-p1-capability-20261206"
sys.path.insert(0, str(P1))
SETS = json.loads((P1 / "sets.json").read_text())
F = {json.loads(l)["filename"]: json.loads(l) for l in (OUT / "features.jsonl").read_text().splitlines()}
for l in (OUT / "features_extra.jsonl").read_text().splitlines():
    e = json.loads(l)
    F[e["filename"]].update(e)
MODEL = "google/gemini-3-flash-preview"
SYS = ("You are an expert chest radiologist. You will see one frontal chest radiograph plus outputs of image-analysis "
       "tools run on that same radiograph (an anatomical segmentation overlay, segmentation-guided crops and numeric "
       "measurements). The tools are imperfect: segmentation can miss opacified lung, and the classifier probabilities "
       "are only moderately accurate. Use them as evidence together with your own reading of the image. "
       "Standard radiographic display: the patient's right side appears on the viewer's left. Reply with JSON only.")
Q = {
    "ptx": 'Is there a pneumothorax? Reply {"answer": "yes" or "no", "confidence": 0-100}.',
    "eff_side": ('This patient has a pleural effusion on exactly one side. Which side, the patient\'s left or right? '
                 'Reply {"answer": "left" or "right", "confidence": 0-100}.'),
    "eff_side_lung": None,
    "cardiomegaly": 'Is the heart enlarged (cardiomegaly)? Reply {"answer": "yes" or "no", "confidence": 0-100}.',
}


def jpg(path):
    return {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + base64.b64encode(Path(path).read_bytes()).decode()}}


def tool_text(task, f):
    ch = lambda r, l: f["xrv_crops"][r]["chex"][l]  # noqa: E731
    if task == "cardiomegaly":
        return (f"Tool outputs (anatomical segmentation, TorchXRayVision ChestX-Det PSPNet):\n"
                f"- measure_ctr: heart width / thoracic width = {f['ctr']:.2f} using the outer edges of both lung masks; "
                f"{f['ctr_sym']:.2f} using twice the larger half-width from the spine midline. "
                f"Conventional threshold for cardiomegaly on a PA film: CTR > 0.50.\n"
                f"- classifier (DenseNet, CheXpert weights) on the whole image: P(cardiomegaly) = {f['xrv_full']['chex']['Cardiomegaly']:.2f} "
                f"(0.50 = calibrated operating point).")
    if task == "eff_side":
        return (f"Tool outputs:\n- patient-side lung masks (overlay: blue = patient RIGHT lung, green = patient LEFT lung). "
                f"Left/right lung mask height ratio = {f['lung_height_L_over_R']:.2f}; area ratio = {f['lung_area_ratio_L_over_R']:.2f} "
                f"(a shorter or smaller mask can mean fluid or opacity obscures that base; the left lung is normally a bit smaller).\n"
                f"- side_effusion_prob (DenseNet, CheXpert weights, on each lower-zone crop; 0.50 = calibrated operating point): "
                f"patient RIGHT lower zone {ch('lower_right', 'Effusion'):.2f}, patient LEFT lower zone {ch('lower_left', 'Effusion'):.2f}.\n"
                f"Images after the radiograph: segmentation overlay, then crop of the patient RIGHT lower zone, then crop of the patient LEFT lower zone.")
    if task == "eff_side_lung":
        return (f"Tool outputs:\n- patient-side lung masks (overlay: blue = patient RIGHT lung, green = patient LEFT lung). "
                f"Left/right lung mask height ratio = {f['lung_height_L_over_R']:.2f}; area ratio = {f['lung_area_ratio_L_over_R']:.2f} "
                f"(a shorter or smaller mask can mean fluid or opacity obscures that base; the left lung is normally a bit smaller).\n"
                f"- side_effusion_prob (DenseNet, CheXpert weights, on each whole-hemithorax crop around the lung mask; 0.50 = calibrated operating point): "
                f"patient RIGHT hemithorax {ch('lung_right', 'Effusion'):.2f}, patient LEFT hemithorax {ch('lung_left', 'Effusion'):.2f}.\n"
                f"Images after the radiograph: segmentation overlay, then crop of the patient RIGHT hemithorax, then crop of the patient LEFT hemithorax.")
    if task == "ptx":
        return (f"Tool outputs:\n- pneumothorax classifier (DenseNet, CheXpert weights; 0.50 = calibrated operating point): "
                f"whole image {f['xrv_full']['chex']['Pneumothorax']:.2f}; patient RIGHT apical crop {ch('apex_right', 'Pneumothorax'):.2f}; "
                f"patient LEFT apical crop {ch('apex_left', 'Pneumothorax'):.2f}.\n"
                f"Images after the radiograph: segmentation overlay, then crop of the patient RIGHT apex, then crop of the patient LEFT apex.")


def main():
    cap = float(sys.argv[1])
    tasks = sys.argv[2].split(",") if len(sys.argv) > 2 else ["ptx", "eff_side", "cardiomegaly"]
    conds = sys.argv[3].split(",") if len(sys.argv) > 3 else ["true", "decoy"]
    run = Runner(OUT, MODEL, cap, max_tokens=256)
    for task in tasks:
        for cond in conds:
            for it in SETS["eff_side" if task == "eff_side_lung" else task]:
                assert_not_test(it["uid"]); assert_not_test(it["decoy_uid"])
                fn = it["frontal"] if cond == "true" else it["decoy_frontal"]
                f = F[fn]
                if not f.get("seg_ok"):
                    continue
                stem = fn.replace(".png", "")
                parts = [img(fn), jpg(OUT / "overlays" / f"{stem}__overlay.jpg")]
                if task == "eff_side":
                    parts += [jpg(OUT / "crops" / f"{stem}__lower_right.jpg"), jpg(OUT / "crops" / f"{stem}__lower_left.jpg")]
                if task == "eff_side_lung":
                    parts += [jpg(OUT / "crops" / f"{stem}__lung_right.jpg"), jpg(OUT / "crops" / f"{stem}__lung_left.jpg")]
                if task == "ptx":
                    parts += [jpg(OUT / "crops" / f"{stem}__apex_right.jpg"), jpg(OUT / "crops" / f"{stem}__apex_left.jpg")]
                parts.append(txt(tool_text(task, f) + "\n\n" + Q["eff_side" if task == "eff_side_lung" else task]))
                key = f"{task}|{it['uid']}|{cond}"
                row = run.ask(key, [{"role": "system", "content": SYS}, {"role": "user", "content": parts}],
                              {"task": task, "uid": it["uid"], "cond": cond, "label": it["label"], "image": fn})
                print(key, it["label"], (parse_json(row["text"]) or {}).get("answer"), row.get("error") or "", f"${run.audit.spent:.4f}", flush=True)
    print("SPENT", run.audit.spent)


if __name__ == "__main__":
    main()
