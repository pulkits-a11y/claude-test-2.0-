"""Second face batch: still photos (Palmer, Tony Stark, Iron Man helmets), optionally ESRGAN-upscaled.
usage: python3 -I prep_faces2.py <entries.json> <outdir> <modnet.onnx> <birefnet.onnx> <esrgan.pth>
entries: [{"id","file","lm":[[x,y]*5],"esr":bool,"matte":"modnet"|"birefnet","flip":bool}]
Same face space / outputs as prep_faces.py.
"""
import sys, json, os
import numpy as np, cv2
entf, out, modnet, biref, esr = sys.argv[1:6]
sys.argv = ["prep_faces.py", "-", out, modnet]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prep_faces as pf
import esrgan
os.makedirs(out, exist_ok=True)

_bs = None
def birefnet(img):
    global _bs
    import onnxruntime as ort
    if _bs is None:
        _bs = ort.InferenceSession(biref, providers=["CPUExecutionProvider"])
    inp = _bs.get_inputs()[0]
    x = cv2.resize(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), (1024, 1024), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    x = (x - np.array([0.485, 0.456, 0.406], np.float32)) / np.array([0.229, 0.224, 0.225], np.float32)
    o = _bs.run(None, {inp.name: x.transpose(2, 0, 1)[None]})[-1][0, 0]
    o = 1 / (1 + np.exp(-o)) if o.min() < 0 or o.max() > 1 else o
    a = cv2.resize(o.astype(np.float32), (img.shape[1], img.shape[0]), interpolation=cv2.INTER_CUBIC).clip(0, 1)
    return a

ents = json.load(open(entf))
for e in ents:
    fid = e["id"]
    if os.path.exists(f"{out}/{fid}_ph.webp") and not e.get("force"):
        print("skip", fid); continue
    img = cv2.imread(e["file"])
    lm = np.array(e["lm"], np.float32)
    if e.get("flip"):
        img = img[:, ::-1].copy()
        W0 = img.shape[1]
        lm[:, 0] = W0 - 1 - lm[:, 0]
        lm = lm[[1, 0, 2, 4, 3]]
    M1, _ = cv2.estimateAffinePartial2D(lm, pf.TPL, method=cv2.LMEDS)  # source -> face units
    if e.get("esr"):
        Minv = cv2.invertAffineTransform(M1)
        corners = np.array([[0, 0], [1000, 0], [0, 1250], [1000, 1250]], np.float32)
        src = cv2.transform(corners[None], Minv)[0]
        x0, y0 = int(max(0, src[:, 0].min() - 16)), int(max(0, src[:, 1].min() - 16))
        x1, y1 = int(min(img.shape[1], src[:, 0].max() + 16)), int(min(img.shape[0], src[:, 1].max() + 16))
        crop = img[y0:y1, x0:x1]
        # cap the ESRGAN input so the 4x output is not far beyond what the canvas needs
        need = pf.FW / (1000 / max(1, (x1 - x0)))  # px the canvas wants across the crop
        pre = min(1.0, (need / 4) / max(1, crop.shape[1]) * 1.25)
        if pre < 1.0:
            crop = cv2.resize(crop, (int(crop.shape[1] * pre), int(crop.shape[0] * pre)), interpolation=cv2.INTER_AREA)
        up = esrgan.upscale(crop, esr)
        lz = cv2.resize(crop, (up.shape[1], up.shape[0]), interpolation=cv2.INTER_LANCZOS4)
        up = cv2.addWeighted(up, 0.75, lz, 0.25, 0)
        sx = (x1 - x0) / up.shape[1]; sy = (y1 - y0) / up.shape[0]
        A = np.array([[sx, 0, x0], [0, sy, y0], [0, 0, 1]], np.float64)
        B = np.vstack([M1, [0, 0, 1]])
        C = np.diag([pf.PX, pf.PX, 1.0])
        T = (C @ B @ A)[:2]
        al = cv2.warpAffine(up, T, (pf.FW, pf.FH), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    else:
        M, _ = cv2.estimateAffinePartial2D(lm, pf.TPL * pf.PX, method=cv2.LMEDS)
        al = cv2.warpAffine(img, M, (pf.FW, pf.FH), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
        bl = cv2.GaussianBlur(al, (0, 0), 1.6)
        al = cv2.addWeighted(al, 1.35, bl, -0.35, 0)
    a = birefnet(al) if e.get("matte") == "birefnet" else pf.matte(al)
    a = a * pf.head_prior(fid)
    al = pf.fill_bg(al, a)
    L = pf.norm_luma(al, a)
    seed = abs(hash(fid)) % 10000
    pf.save_rgba(f"{out}/{fid}_ph.webp", pf.teal(L), a, 82)
    pf.save_rgba(f"{out}/{fid}_sk.webp", pf.sketch(L, seed), a)
    pf.save_rgba(f"{out}/{fid}_ink.webp", pf.ink(L, seed), a)
    pf.save_rgba(f"{out}/{fid}_ht.webp", pf.halftone(L, seed), a)
    cv2.imwrite(f"{out}/{fid}_alpha.png", (a * 255).astype(np.uint8))
    print("built", fid, flush=True)
