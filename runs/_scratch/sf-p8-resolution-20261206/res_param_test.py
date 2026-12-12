"""P8 step 1: does OpenRouter pass a resolution setting through to Gemini? Measures prompt tokens per image.
One non-test image (3369, frontal, 2496x2048 PNG), same tiny prompt, several request shapes.
usage: res_param_test.py MODEL CAP"""
import base64, json, sys
sys.path.insert(0, "/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena/runs/_scratch/sf_lib")
from sfcommon import Runner, ROOT, RAW, assert_not_test, data_uri
from radarena.tracing import MODEL_BOUNDS

OUT = ROOT / "runs/_scratch/sf-p8-resolution-20261206/res_param"
model, cap = sys.argv[1], float(sys.argv[2])
FN = "3369_IM-1621-1001.dcm.png"
assert_not_test("3369")
png = "data:image/png;base64," + base64.b64encode((RAW / "images" / FN).read_bytes()).decode()
jpg1024 = data_uri(FN)
run = Runner(OUT, model, cap, max_tokens=64)
base_body = dict(run.lm.kwargs["extra_body"])
Q = {"type": "text", "text": 'Reply {"ok": true} only.'}


def im(url, **extra):
    d = {"url": url}
    d.update(extra)
    return {"type": "image_url", "image_url": d}


variants = {
    "text_only": ([Q], {}),
    "jpg1024_default": ([im(jpg1024), Q], {}),
    "png_native_default": ([im(png), Q], {}),
    "png_detail_low": ([im(png, detail="low"), Q], {}),
    "png_detail_high": ([im(png, detail="high"), Q], {}),
    "png_detail_ultra_high": ([im(png, detail="ultra_high"), Q], {}),
    "png_body_media_resolution_high": ([im(png), Q], {"media_resolution": "MEDIA_RESOLUTION_HIGH"}),
    "png_body_media_resolution_low": ([im(png), Q], {"media_resolution": "MEDIA_RESOLUTION_LOW"}),
    "png_genconfig_media_resolution_low": ([im(png), Q], {"generationConfig": {"mediaResolution": "MEDIA_RESOLUTION_LOW"}}),
    "png_x2_default": ([im(png), im(png), Q], {}),
    "png_body_media_resolution_ultra_high": ([im(png), Q], {"media_resolution": "MEDIA_RESOLUTION_ULTRA_HIGH"}),
    "png_body_media_resolution_ultra_high_lc": ([im(png), Q], {"media_resolution": "ultra_high"}),
    "png_detail_original": ([im(png, detail="original"), Q], {}),
    "png_detail_xhigh": ([im(png, detail="xhigh"), Q], {}),
    "png_detail_auto": ([im(png, detail="auto"), Q], {}),
    "png_part_media_resolution_ultra": ([{"type": "image_url", "image_url": {"url": png}, "media_resolution": {"level": "media_resolution_ultra_high"}}, Q], {}),
}
only = sys.argv[3].split(",") if len(sys.argv) > 3 else list(variants)
res = {}
p = OUT / "tokens.json"
if p.exists():
    res = json.loads(p.read_text())
for name in only:
    content, extra = variants[name]
    if name in res:
        continue
    body = dict(base_body)
    body.update(extra)
    run.audit.set_context(role="probe", key=f"res|{name}")
    try:
        run.lm.kwargs["extra_body"] = body   # provider max_price caps kept unchanged (from make_lm)
        assert run.lm.kwargs["extra_body"]["provider"] == base_body["provider"]
        out = run.lm(messages=[{"role": "user", "content": content}])
        run.lm.kwargs["extra_body"] = dict(base_body)
        u = run.lm.history[-1]["usage"]
        res[name] = {"prompt_tokens": u.get("prompt_tokens"), "completion_tokens": u.get("completion_tokens"),
                     "cost": run.lm.history[-1].get("cost"), "text": (out[0] if isinstance(out[0], str) else out[0].get("text"))[:60]}
    except Exception as e:  # noqa: BLE001
        if "cap reached" in str(e):
            raise
        res[name] = {"error": f"{type(e).__name__}: {str(e)[:200]}"}
    print(name, res[name], flush=True)
    p.write_text(json.dumps(res, indent=1))
print("SPENT", run.audit.spent)
