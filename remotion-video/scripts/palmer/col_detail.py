"""Fast original-colour faces for low-resolution sources, without a new Real-ESRGAN pass.
Colour and the broad light come from a Lanczos warp of the colour photo; the fine detail comes from the
face's existing Real-ESRGAN teal version (<id>_ph.webp, same 1600x2000 face canvas), after its tone curve
is matched back to the colour photo's. Gives the upscaled sharpness in seconds instead of minutes.
usage: python3 -I col_detail.py <libdir> <entries2.json> <entries3.json> <outdir> <ids...>
"""
import sys, os, json
import numpy as np, cv2

lib, e2, e3, outdir = sys.argv[1:5]
IDS = sys.argv[5:]
PX = 1.6
FW, FH = 1600, 2000
TPL = np.array([[370, 520], [630, 520], [500.8, 668.6], [394.0, 821.0], [609.4, 821.0]], np.float32)
E = {e["id"]: e for e in json.load(open(e2)) + json.load(open(e3))}
SPLIT = 2.6  # px: below this the detail comes from the upscaled teal face


def natural(bgr):
    f = bgr.astype(np.float32)
    lo = np.percentile(f, 0.5); hi = np.percentile(f, 99.6)
    f = (f - lo) / max(1, hi - lo)
    f = np.clip(f, 0, 1) ** 0.95
    return (f * 250 + 3).clip(0, 255).astype(np.uint8)


def warp_colour(e):
    img = cv2.imread(e["file"])
    lm = np.array(e["lm"], np.float32)
    if e.get("flip"):
        img = img[:, ::-1].copy(); W0 = img.shape[1]
        lm[:, 0] = W0 - 1 - lm[:, 0]; lm = lm[[1, 0, 2, 4, 3]]
    M1, _ = cv2.estimateAffinePartial2D(lm, TPL, method=cv2.LMEDS)
    Cm = np.array([[PX, 0, 0], [0, PX, 0], [0, 0, 1]], np.float64)
    T = (Cm @ np.vstack([M1, [0, 0, 1]]))[:2]
    return cv2.warpAffine(img, T, (FW, FH), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)


def match(src, ref, mask):
    q = np.linspace(0, 100, 513)
    sp = np.percentile(src[mask], q); rp = np.percentile(ref[mask], q)
    sp = np.maximum.accumulate(sp + np.arange(len(q)) * 1e-4)
    return np.interp(src, sp, rp).astype(np.float32)


def build(fid):
    e = E[fid]
    a = cv2.imread(f"{lib}/faces/{fid}_alpha.png", 0).astype(np.float32) / 255
    ph = cv2.imread(f"{lib}/faces/{fid}_ph.webp", cv2.IMREAD_UNCHANGED)
    col = warp_colour(e)
    ycc = cv2.cvtColor(col, cv2.COLOR_BGR2YCrCb).astype(np.float32)
    Y = ycc[..., 0]
    tY = ph[..., 1].astype(np.float32)  # the teal grade keeps G close to grey
    m = a > 0.5
    tY = match(tY, Y, m)
    det = tY - cv2.GaussianBlur(tY, (0, 0), SPLIT)
    det = 26 * np.tanh(det / 26)  # soft cap: no sparkle where the matched curve is steep
    ycc[..., 0] = cv2.GaussianBlur(Y, (0, 0), SPLIT) + det
    out = cv2.cvtColor(ycc.clip(0, 255).astype(np.uint8), cv2.COLOR_YCrCb2BGR)
    return natural(out), a


os.makedirs(outdir, exist_ok=True)
for fid in IDS:
    out_f = f"{outdir}/{fid}_col.webp"
    if fid not in E:  # mirrored copy (h16f, h19f)
        base = cv2.imread(f"{outdir}/{fid[:-1]}_col.webp", cv2.IMREAD_UNCHANGED)
        if base is None:
            print("no base for", fid); continue
        cv2.imwrite(out_f, base[:, ::-1], [cv2.IMWRITE_WEBP_QUALITY, 84]); print("col mirror", fid, flush=True)
        continue
    bgr, a = build(fid)
    cv2.imwrite(out_f, np.dstack([bgr, (a * 255).astype(np.uint8)]), [cv2.IMWRITE_WEBP_QUALITY, 84])
    print("col detail", fid, flush=True)
