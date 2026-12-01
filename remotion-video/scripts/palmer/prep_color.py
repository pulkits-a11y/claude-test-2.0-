"""Original-colour versions ("col") of the Tony Stark / Iron Man faces, regions, armour and the suit hero image.
Reuses each face's existing alpha (<id>_alpha.png), so no matting is re-run.
usage: python3 -I prep_color.py <libdir> <entries2.json> <entries3.json> <esrgan.pth> <photos_stark_dir> <ids...>
"""
import sys, os, json, glob
import numpy as np, cv2
lib, e2, e3, esr, stark_dir = sys.argv[1:6]
IDS = sys.argv[6:]
NOREG = os.environ.get("NOREG") == "1"
ESR_IDS = set(filter(None, os.environ.get("ESR_IDS", "").split(","))) or None
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import esrgan

PX = 1.6
FW, FH = 1600, 2000
TPL = np.array([[370, 520], [630, 520], [500.8, 668.6], [394.0, 821.0], [609.4, 821.0]], np.float32)
REG = {"eyes": (120, 380, 760, 300), "mouth": (230, 620, 540, 460)}
E = {e["id"]: e for e in json.load(open(e2)) + json.load(open(e3))}

def natural(bgr):
    # keep the original colour; only a gentle level stretch so dark posters are not muddy
    f = bgr.astype(np.float32)
    lo = np.percentile(f, 0.5); hi = np.percentile(f, 99.6)
    f = (f - lo) / max(1, hi - lo)
    f = np.clip(f, 0, 1) ** 0.95
    return (f * 250 + 3).clip(0, 255).astype(np.uint8)

def aligned(e, M_canvas, W, H, use_esr):
    img = cv2.imread(e["file"])
    lm = np.array(e["lm"], np.float32)
    if e.get("flip"):
        img = img[:, ::-1].copy(); W0 = img.shape[1]
        lm[:, 0] = W0 - 1 - lm[:, 0]; lm = lm[[1, 0, 2, 4, 3]]
    M1, _ = cv2.estimateAffinePartial2D(lm, TPL, method=cv2.LMEDS)  # source -> face units
    Cm = np.vstack([M_canvas, [0, 0, 1]])  # face units -> canvas px
    if use_esr:
        Minv = cv2.invertAffineTransform((Cm @ np.vstack([M1, [0, 0, 1]]))[:2])
        corners = np.array([[0, 0], [W, 0], [0, H], [W, H]], np.float32)
        src = cv2.transform(corners[None], Minv)[0]
        x0, y0 = int(max(0, src[:, 0].min() - 16)), int(max(0, src[:, 1].min() - 16))
        x1, y1 = int(min(img.shape[1], src[:, 0].max() + 16)), int(min(img.shape[0], src[:, 1].max() + 16))
        crop = img[y0:y1, x0:x1]
        need = W / max(1, (src[:, 0].max() - src[:, 0].min())) * (x1 - x0)  # canvas px across the crop
        pre = min(1.0, (need / 4) / max(1, crop.shape[1]) * 1.25)
        if pre < 1.0:
            crop = cv2.resize(crop, (max(8, int(crop.shape[1] * pre)), max(8, int(crop.shape[0] * pre))), interpolation=cv2.INTER_AREA)
        up = esrgan.upscale(crop, esr)
        lz = cv2.resize(crop, (up.shape[1], up.shape[0]), interpolation=cv2.INTER_LANCZOS4)
        up = cv2.addWeighted(up, 0.75, lz, 0.25, 0)
        sx = (x1 - x0) / up.shape[1]; sy = (y1 - y0) / up.shape[0]
        A = np.array([[sx, 0, x0], [0, sy, y0], [0, 0, 1]], np.float64)
        T = (Cm @ np.vstack([M1, [0, 0, 1]]) @ A)[:2]
        return cv2.warpAffine(up, T, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    T = (Cm @ np.vstack([M1, [0, 0, 1]]))[:2]
    out = cv2.warpAffine(img, T, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    bl = cv2.GaussianBlur(out, (0, 0), 1.4)
    return cv2.addWeighted(out, 1.3, bl, -0.3, 0)

def save(fn, bgr, a):
    cv2.imwrite(fn, np.dstack([bgr, (a * 255).astype(np.uint8)]), [cv2.IMWRITE_WEBP_QUALITY, 84])

for fid in IDS:
    src_id = fid[:-1] if fid.endswith("f") and fid not in E else fid  # h19f is a mirror of h19
    e = E.get(src_id)
    if e is None:
        print("no entry", fid); continue
    alpha_f = f"{lib}/faces/{fid}_alpha.png"
    if not os.path.exists(alpha_f):
        print("no alpha", fid); continue
    a = cv2.imread(alpha_f, 0).astype(np.float32) / 255
    # full face (skip if done)
    out_f = f"{lib}/faces/{fid}_col.webp"
    if not os.path.exists(out_f):
        if src_id != fid:  # mirrored copy of an existing colour face
            base = cv2.imread(f"{lib}/faces/{src_id}_col.webp", cv2.IMREAD_UNCHANGED)
            if base is not None:
                cv2.imwrite(out_f, base[:, ::-1], [cv2.IMWRITE_WEBP_QUALITY, 84]); print("col mirror", fid, flush=True)
            continue
        M = np.array([[PX, 0, 0], [0, PX, 0]], np.float64)
        use = bool(e.get("esr")) and (ESR_IDS is None or fid in ESR_IDS)
        img = aligned(e, M, FW, FH, use)
        save(out_f, natural(img), a)
        print("col", fid, flush=True)
    # close-up regions where the teal library has them
    for reg, (rx, ry, rw, rh) in REG.items():
        if NOREG:
            break
        if not glob.glob(f"{lib}/faces/{fid}_{reg}_*.webp") or os.path.exists(f"{lib}/faces/{fid}_{reg}_col.webp"):
            continue
        P4 = 4.0
        M = np.array([[P4, 0, -rx * P4], [0, P4, -ry * P4]], np.float64)
        img = aligned(e, M, int(rw * P4), int(rh * P4), True)
        S = np.array([[P4 / PX, 0, -rx * P4], [0, P4 / PX, -ry * P4]], np.float64)
        ar = cv2.warpAffine(a, S, (int(rw * P4), int(rh * P4)), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).clip(0, 1)
        save(f"{lib}/faces/{fid}_{reg}_col.webp", natural(img), ar)
        print("col region", fid, reg, flush=True)

# armour pieces and the suit (same canvases as their teal versions)
for f in sorted(glob.glob(f"{stark_dir}/*.jpg")):
    b = os.path.basename(f)
    k = "ar" + b[:2]
    if os.path.exists(f"{lib}/hw/{k}_ph.jpg") and not os.path.exists(f"{lib}/hw/{k}_col.jpg"):
        img = cv2.imread(f); h, w = img.shape[:2]
        s = 1920 / max(h, w); img = cv2.resize(img, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
        if img.shape[0] > 1080:
            s2 = 1080 / img.shape[0]; img = cv2.resize(img, (int(img.shape[1] * s2), 1080), interpolation=cv2.INTER_AREA)
        can = np.zeros((1080, 1920, 3), np.uint8); y0 = (1080 - img.shape[0]) // 2; x0 = (1920 - img.shape[1]) // 2
        can[y0:y0 + img.shape[0], x0:x0 + img.shape[1]] = img
        cv2.imwrite(f"{lib}/hw/{k}_col.jpg", natural(can), [cv2.IMWRITE_JPEG_QUALITY, 88]); print("col armour", k)
if not os.path.exists(f"{lib}/hw/hero_im19_col.jpg"):
    img = cv2.imread(f"{stark_dir}/19_Iron_Man_2008_helmet_theatrical_poster.jpg")
    cv2.imwrite(f"{lib}/hw/hero_im19_col.jpg", natural(img), [cv2.IMWRITE_JPEG_QUALITY, 88]); print("col hero")
