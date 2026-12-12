"""P12: RAD-DINO (+ XRV densenet121-res224-chex) embeddings for IU frontal films on Modal (ephemeral app).
usage: uv run --with modal==1.7.0 modal run embed_modal.py --pack PACKDIR --out EMBDIR
Variants per image (RAD-DINO = microsoft/rad-dino @ 110cbc18, MIT, not gated, no OpenI in training):
  rd_cc   : HF processor default (shortest edge 518, centre crop 518x518) -> cls, mean patch, 6x6 pooled patch grid
  rd_full : whole image, shortest edge 518, no crop (pos-embedding interpolation) -> cls, mean, 6x6 grid
  rd_hi   : whole image at the 1036 px pack size (~1.6-2x training res) -> cls, mean, 6x6 grid
  rd_hemi : content bbox split at its centre column; image-left half = patient right (PA), image-right half
            (patient left) mirrored so the lateral wall is on the left in both; width 518 -> cls, mean, 6x3 grid
  xrv     : densenet121-res224-chex (CheXpert only) 1024-d features + 18 outputs, full image and both hemi crops
"""
import io
import json
import modal

REV = "110cbc18d5133582e320b43d53bf5c44e410c936"
app = modal.App("radarena-sf-p12-raddino")
image = (modal.Image.debian_slim(python_version="3.12")
         .pip_install("torch==2.9.1", "torchvision==0.24.1", "transformers==4.57.1", "pillow==12.0.0",
                      "numpy<2.4", "torchxrayvision==1.5.7", "huggingface_hub")
         .env({"HF_HUB_DISABLE_TELEMETRY": "1"})
         .run_commands(f"python -c \"from transformers import AutoModel, AutoImageProcessor; AutoModel.from_pretrained('microsoft/rad-dino', revision='{REV}'); AutoImageProcessor.from_pretrained('microsoft/rad-dino', revision='{REV}')\"")
         .run_commands("python -c \"import torchxrayvision as xrv; xrv.models.DenseNet(weights='densenet121-res224-chex')\""))


@app.cls(image=image, gpu=["L4", "A10G"], cpu=4, memory=16384, timeout=1200, retries=0, scaledown_window=30, max_containers=4)
class Enc:
    @modal.enter()
    def load(self):
        import torch, torchxrayvision as xrv
        from transformers import AutoModel, AutoImageProcessor
        self.proc = AutoImageProcessor.from_pretrained("microsoft/rad-dino", revision=REV)
        self.m = AutoModel.from_pretrained("microsoft/rad-dino", revision=REV).cuda().eval().half()
        self.x = xrv.models.DenseNet(weights="densenet121-res224-chex").cuda().eval()
        self.mean, self.std = 0.5307, 0.2583

    def _rd(self, pil, w, h, grid):
        import numpy as np, torch
        from PIL import Image
        a = np.asarray(pil.convert("L").resize((w, h), Image.BICUBIC), dtype=np.float32) / 255.0
        t = torch.from_numpy((a - self.mean) / self.std)[None, None].repeat(1, 3, 1, 1).cuda().half()
        return self._fwd(t, h // 14, w // 14, grid)

    def _fwd(self, t, gh, gw, grid):
        import torch
        with torch.inference_mode():
            o = self.m(pixel_values=t).last_hidden_state[0].float()
        cls, p = o[0], o[1:]
        g = p.T.reshape(1, -1, gh, gw)
        pooled = torch.nn.functional.adaptive_avg_pool2d(g, grid)[0].permute(1, 2, 0)  # gr, gc, 768
        return cls.cpu().numpy(), p.mean(0).cpu().numpy(), pooled.cpu().numpy()

    def _xrv(self, pil, square_crop):
        import numpy as np, torch, torchxrayvision as xrv, skimage.transform
        a = np.asarray(pil.convert("L"), dtype=np.float32)
        a = xrv.datasets.normalize(a, 255)[None]
        if square_crop:
            a = xrv.datasets.XRayCenterCrop()(a)
        a = skimage.transform.resize(a[0], (224, 224), preserve_range=True, anti_aliasing=True).astype(np.float32)
        t = torch.from_numpy(a)[None, None].cuda()
        with torch.inference_mode():
            f = self.x.features(t)
            f = torch.nn.functional.adaptive_avg_pool2d(torch.relu(f), 1).flatten(1)
            out = self.x(t)
        return f[0].cpu().numpy(), out[0].cpu().numpy()

    @modal.method()
    def run(self, items: list):
        import numpy as np, torch, time
        from PIL import Image, ImageOps
        r14 = lambda v: max(14, int(round(v / 14.0)) * 14)
        acc = {}
        def put(k, v):
            acc.setdefault(k, []).append(np.asarray(v, dtype=np.float16))
        t0 = time.monotonic()
        keys = []
        for it in items:
            pil = Image.open(io.BytesIO(it["jpg"])).convert("L")
            keys.append(it["uid"])
            W, H = pil.size
            # rd_cc: official processor
            pv = self.proc(images=pil.convert("RGB"), return_tensors="pt")["pixel_values"].cuda().half()
            c, m, g = self._fwd(pv, 37, 37, (6, 6)); put("rd_cc_cls", c); put("rd_cc_mean", m); put("rd_cc_grid", g)
            s = 518 / min(W, H)
            c, m, g = self._rd(pil, r14(W * s), r14(H * s), (6, 6)); put("rd_full_cls", c); put("rd_full_mean", m); put("rd_full_grid", g)
            c, m, g = self._rd(pil, r14(W), r14(H), (6, 6)); put("rd_hi_cls", c); put("rd_hi_mean", m); put("rd_hi_grid", g)
            x0, y0, x1, y1 = it["bbox"]
            if x1 - x0 < 50 or y1 - y0 < 50:
                x0, y0, x1, y1 = 0, 0, W, H
            xm = (x0 + x1) // 2
            pr = pil.crop((x0, y0, xm, y1))                       # image-left = patient right (PA)
            pl = ImageOps.mirror(pil.crop((xm, y0, x1, y1)))      # patient left, mirrored
            for side, cr in (("R", pr), ("L", pl)):
                cw, ch = cr.size
                s2 = 518 / cw
                hh = min(r14(ch * s2), 1400)
                c, m, g = self._rd(cr, 518, hh, (6, 3))
                put(f"rd_hemi{side}_cls", c); put(f"rd_hemi{side}_mean", m); put(f"rd_hemi{side}_grid", g)
                f, o = self._xrv(cr, square_crop=False); put(f"xrv_hemi{side}_feat", f); put(f"xrv_hemi{side}_out", o)
            f, o = self._xrv(pil, square_crop=True); put("xrv_full_feat", f); put("xrv_full_out", o)
        buf = io.BytesIO()
        np.savez(buf, uids=np.array(keys), **{k: np.stack(v) for k, v in acc.items()})
        return {"idx": items[0]["idx"], "npz": buf.getvalue(), "seconds": time.monotonic() - t0, "n": len(items)}


@app.local_entrypoint()
def main(pack: str, out: str, chunk: int = 150, limit: int = 0, meta_file: str = "images.json"):
    from pathlib import Path
    here = Path(__file__).resolve().parent
    meta = json.loads((here / meta_file).read_text())
    if limit:
        meta = meta[:limit]
    outd = Path(out); outd.mkdir(parents=True, exist_ok=True)
    chunks = [meta[i:i + chunk] for i in range(0, len(meta), chunk)]
    todo = [(i, c) for i, c in enumerate(chunks) if not (outd / f"chunk{i:03d}.npz").exists()]
    print(len(meta), "images,", len(todo), "chunks to do")
    payloads = [[{"idx": i, "uid": m["uid"], "bbox": m["bbox"], "jpg": (Path(pack) / (m["uid"] + ".jpg")).read_bytes()} for m in c] for i, c in todo]
    enc = Enc()
    idx = [i for i, _ in todo]
    for res in enc.run.map(payloads, kwargs={}, order_outputs=False, return_exceptions=True):
        if isinstance(res, Exception):
            print("chunk failed:", repr(res)[:300], flush=True); continue
        i = res["idx"]
        (outd / f"chunk{i:03d}.npz").write_bytes(res["npz"])
        print(f"chunk {i}: {res['n']} imgs in {res['seconds']:.1f}s", flush=True)
