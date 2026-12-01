"""Hi-res close-up regions (eyes / mouth bands) for selected faces, upscaled with Real-ESRGAN.
usage: python3 -I prep_regions.py <picked.json> <libdir> <modnet.onnx> <esrgan.pth> <jobs.json>
jobs.json: [{"id": "m01", "region": "eyes"|"mouth", "treat": ["ph","sk",...]}]
Writes <libdir>/<id>_<region>_<treat>.webp at 4 px/unit and prints region rects (face units).
"""
import sys, json, os
import numpy as np, cv2
pick, lib, modnet, esr, jobsf = sys.argv[1:6]
sys.argv = ["prep_faces.py", pick, lib, modnet]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prep_faces as pf
import esrgan

REG = {"eyes": (120, 380, 760, 300), "mouth": (230, 620, 540, 460), "eye_r": (420, 360, 460, 340)}
PXR = 4.0
P = json.load(open(pick))
jobs = json.load(open(jobsf))
for j in jobs:
    fid, rname = j["id"], j["region"]
    m = P[fid]
    rx, ry, rw, rh = REG[rname]
    W, H = int(rw * PXR), int(rh * PXR)
    img = cv2.imread(m["frame"])
    lm = np.array(m["lm"], np.float32)
    M1, _ = cv2.estimateAffinePartial2D(lm, pf.TPL, method=cv2.LMEDS)  # source px -> face units
    Minv = cv2.invertAffineTransform(M1)
    corners = np.array([[rx, ry], [rx + rw, ry], [rx, ry + rh], [rx + rw, ry + rh]], np.float32)
    src = cv2.transform(corners[None], Minv)[0]
    pad = 24
    x0, y0 = int(max(0, src[:, 0].min() - pad)), int(max(0, src[:, 1].min() - pad))
    x1, y1 = int(min(img.shape[1], src[:, 0].max() + pad)), int(min(img.shape[0], src[:, 1].max() + pad))
    crop = img[y0:y1, x0:x1]
    up = esrgan.upscale(crop, esr)
    # blend 70% ESRGAN with 30% Lanczos to keep some skin texture
    lz = cv2.resize(crop, (up.shape[1], up.shape[0]), interpolation=cv2.INTER_LANCZOS4)
    up = cv2.addWeighted(up, 0.7, lz, 0.3, 0)
    # map: upscaled crop px -> source px -> face units -> region canvas px
    A = np.array([[0.25, 0, x0], [0, 0.25, y0], [0, 0, 1]], np.float64)
    B = np.vstack([M1, [0, 0, 1]])
    C = np.array([[PXR, 0, -rx * PXR], [0, PXR, -ry * PXR], [0, 0, 1]], np.float64)
    T = (C @ B @ A)[:2]
    reg = cv2.warpAffine(up, T, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    # alpha from the full-face matte
    af = cv2.imread(f"{lib}/{fid}_alpha.png", 0).astype(np.float32) / 255
    S = np.array([[PXR / pf.PX, 0, -rx * PXR], [0, PXR / pf.PX, -ry * PXR]], np.float64)
    a = cv2.warpAffine(af, S, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).clip(0, 1)
    pf.PX = PXR
    reg = pf.fill_bg(reg, a)
    # luma normalisation using the full face's stats is not available here: normalise on the region itself
    g = cv2.cvtColor(reg, cv2.COLOR_BGR2GRAY).astype(np.float32)
    clahe = cv2.createCLAHE(clipLimit=1.6, tileGridSize=(8, 8))
    g = 0.6 * g + 0.4 * clahe.apply(g.astype(np.uint8)).astype(np.float32)
    v = g[a > 0.6] if (a > 0.6).sum() > 1000 else g.ravel()
    lo, hi = np.percentile(v, 1.5), np.percentile(v, 99.3)
    n = ((g - lo) / max(1, hi - lo)).clip(0, 1) ** 1.08
    n = (0.5 + (n - 0.5) * 1.12).clip(0, 1)
    L = (n * 238 + 4).astype(np.float32)
    seed = abs(hash(fid + rname)) % 10000
    for t in j["treat"]:
        rgb = {"ph": lambda: pf.teal(L), "sk": lambda: pf.sketch(L, seed), "ink": lambda: pf.ink(L, seed), "ht": lambda: pf.halftone(L, seed)}[t]()
        pf.save_rgba(f"{lib}/{fid}_{rname}_{t}.webp", rgb, a, 84)
    pf.PX = 1.6
    print("region", fid, rname, (rx, ry, rw, rh), (W, H), flush=True)
