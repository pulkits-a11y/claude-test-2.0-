"""Build the Palmer face library: aligned, matted, teal-graded faces in four treatments.
usage: python3 -I prep_faces.py <picked.json> <outdir> <modnet.onnx> [ids...]
Face space: 1000 x 1250 units, eyes at (370,520)/(630,520). Output density PX px/unit.
Writes <outdir>/<id>_<ph|sk|ink|ht>.webp (RGBA) and <outdir>/<id>_alpha.png
"""
import sys, json, os
import numpy as np, cv2
from multiprocessing import Pool

PICK, OUT, MODNET = sys.argv[1:4]
ONLY = sys.argv[4:]
PX = 1.6
FW, FH = int(1000 * PX), int(1250 * PX)
TPL = np.array([[370, 520], [630, 520], [500.8, 668.6], [394.0, 821.0], [609.4, 821.0]], np.float32)
os.makedirs(OUT, exist_ok=True)

# reference teal grade: R-G offset k as a function of luma (measured on the reference's face fragments)
KL = np.array([0, 7, 22, 37, 52, 67, 82, 97, 112, 127, 142, 157, 172, 187, 202, 217, 232, 247, 255], np.float32)
KK = np.array([2, 3, 8, 13.7, 17.8, 20.1, 20.6, 19.6, 18.4, 17.5, 17.2, 17.8, 18.5, 15.3, 12.4, 9.6, 7.8, 1.0, 0], np.float32)

def teal(L, strength=1.0):
    """L: float32 luma 0..255 -> RGB float32"""
    k = np.interp(L, KL, KK) * strength
    G = L + 0.299 * k
    R = L - 0.701 * k
    return np.stack([R, G, G], -1).clip(0, 255)

def matte(img):
    import onnxruntime as ort
    s = ort.InferenceSession(MODNET, providers=["CPUExecutionProvider"])
    x = cv2.resize(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), (512, 640), interpolation=cv2.INTER_AREA).astype(np.float32) / 127.5 - 1
    a = s.run(None, {s.get_inputs()[0].name: x.transpose(2, 0, 1)[None]})[0][0, 0]
    a = cv2.resize(a, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_CUBIC).clip(0, 1)
    # firm up the edge a little (hair stays soft)
    a = np.clip((a - 0.08) / 0.84, 0, 1)
    a = a * a * (3 - 2 * a)
    return a.astype(np.float32)

def fill_bg(img, a):
    """replace the background with colours pushed out from the subject (no halos in the treatments); computed at 1/4 res"""
    H, W = img.shape[:2]
    q = 4
    sm = cv2.resize(img, (W // q, H // q), interpolation=cv2.INTER_AREA).astype(np.float32)
    ms = cv2.resize((a > 0.6).astype(np.float32), (W // q, H // q), interpolation=cv2.INTER_AREA)
    ms = (ms > 0.5).astype(np.float32)
    out = sm.copy()
    filled = ms.copy()
    for sg in (1.5, 4, 10, 25, 60):
        num = cv2.GaussianBlur(sm * ms[..., None], (0, 0), sg)
        den = cv2.GaussianBlur(ms, (0, 0), sg)[..., None]
        est = num / np.maximum(den, 1e-5)
        take = (filled < 0.5) & (den[..., 0] > 0.01)
        out[take] = est[take]
        filled[take] = 1
    if (filled < 0.5).any():
        out[filled < 0.5] = sm[ms > 0.5].mean(0) if ms.sum() > 0 else 128
    out = cv2.GaussianBlur(out, (0, 0), 1.0)
    big = cv2.resize(out, (W, H), interpolation=cv2.INTER_CUBIC)
    k = cv2.GaussianBlur(a, (0, 0), 2)[..., None]
    return (img.astype(np.float32) * k + big * (1 - k)).clip(0, 255).astype(np.uint8)

def head_prior(fid):
    yy, xx = np.mgrid[0:FH, 0:FW].astype(np.float32) / PX
    # head ellipse + widening neck/shoulders trapezoid (face units)
    e = ((xx - 500) / 500) ** 2 + ((yy - 600) / 640) ** 2
    head = np.clip((1.0 - e) * 6, 0, 1)
    halfw = np.interp(yy, [880, 1250], [260, 560])
    sh = np.clip((halfw - np.abs(xx - 500)) / 30, 0, 1) * np.clip((yy - 860) / 40, 0, 1)
    pr = np.maximum(head, sh)
    # soft fade at the canvas edges so shoulders never end on a hard line
    edge = np.clip(xx / 70, 0, 1) * np.clip((1000 - xx) / 70, 0, 1) * np.clip((1250 - yy) / 120, 0, 1)
    pr = pr * edge * edge * (3 - 2 * edge)
    if fid.startswith("y_wired"):
        pr *= np.clip((yy - 330) / 25, 0, 1) * np.clip((330 - np.abs(xx - 500)) / 25, 0, 1)
    return pr.astype(np.float32)

def norm_luma(img, a):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    clahe = cv2.createCLAHE(clipLimit=1.6, tileGridSize=(8, 8))
    g = 0.6 * g + 0.4 * clahe.apply(g.astype(np.uint8)).astype(np.float32)
    core = g[int(380 * PX):int(1000 * PX), int(250 * PX):int(750 * PX)]
    ac = a[int(380 * PX):int(1000 * PX), int(250 * PX):int(750 * PX)] > 0.6
    v = core[ac] if ac.sum() > 500 else core.ravel()
    lo, hi = np.percentile(v, 1.5), np.percentile(v, 99.3)
    n = ((g - lo) / max(1, hi - lo)).clip(0, 1)
    # gentle S curve, slightly crushed blacks like the reference
    n = n ** 1.08
    n = 0.5 + (n - 0.5) * 1.12
    return (n.clip(0, 1) * 238 + 4).astype(np.float32)

def paper_noise(h, w, seed, scale=1.0):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, (h, w)).astype(np.float32)
    n1 = cv2.GaussianBlur(n, (0, 0), 0.6 * scale)
    n2 = cv2.GaussianBlur(rng.normal(0, 1, (h // 8 + 1, w // 8 + 1)).astype(np.float32), (0, 0), 2)
    n2 = cv2.resize(n2, (w, h), interpolation=cv2.INTER_CUBIC)
    return n1 * 0.6 + n2 * 1.2

def sketch(L, seed):
    g = L / 255.0
    inv = 1 - g
    blur = cv2.GaussianBlur(inv, (0, 0), 5.0 * PX)
    dodge = (g / np.maximum(1e-3, 1 - blur)).clip(0, 1)
    s = dodge ** 2.2
    # graphite shading in the darks
    tone = cv2.GaussianBlur(g, (0, 0), 1.2)
    s = s * (0.22 + 0.78 * tone ** 0.7)
    h, w = g.shape
    # directional hatch strokes where it is dark
    rng = np.random.default_rng(seed)
    hatch = np.ones_like(g)
    dark = cv2.GaussianBlur(1 - tone, (0, 0), 3)
    for ang, thr in ((40, 0.45), (-35, 0.62)):
        lines = np.zeros_like(g)
        n = int(w * h / 900)
        for _ in range(n):
            x, y = rng.uniform(0, w), rng.uniform(0, h)
            if dark[int(min(h - 1, y)), int(min(w - 1, x))] < thr:
                continue
            L2 = rng.uniform(10, 34) * PX
            dx, dy = np.cos(np.radians(ang)) * L2, np.sin(np.radians(ang)) * L2
            cv2.line(lines, (int(x), int(y)), (int(x + dx), int(y + dy)), 1.0, 1, cv2.LINE_AA)
        hatch *= 1 - 0.35 * cv2.GaussianBlur(lines, (0, 0), 0.5)
    s = s * hatch
    s = s * (1 + 0.035 * paper_noise(h, w, seed + 1))
    out = (0.08 + 0.9 * s).clip(0, 1) * 255
    return teal(out, 0.45)

def xdog(g, sigma=0.9, k=1.6, tau=0.985, eps=-0.02, phi=12):
    g1 = cv2.GaussianBlur(g, (0, 0), sigma * PX)
    g2 = cv2.GaussianBlur(g, (0, 0), sigma * k * PX)
    d = g1 - tau * g2
    e = np.where(d >= eps, 1.0, 1 + np.tanh(phi * (d - eps)))
    return e.clip(0, 1).astype(np.float32)

def ink(L, seed):
    g = cv2.GaussianBlur(L / 255.0, (0, 0), 0.8)
    h, w = g.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = 1 - g
    out = np.ones_like(g)
    per = 5.5 * PX
    rng = np.random.default_rng(seed)
    wob = cv2.resize(rng.normal(0, 1, (h // 40 + 1, w // 40 + 1)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    for ang, start in ((45, 0.18), (-45, 0.42), (0, 0.66), (80, 0.82)):
        t = np.radians(ang)
        u = (xx * np.cos(t) + yy * np.sin(t)) / per + 0.35 * wob
        wave = 0.5 + 0.5 * np.cos(2 * np.pi * u)
        cover = ((d - start) / (1 - start)).clip(0, 1)
        line = np.clip((cover * 1.3 - wave) * 4 + 0.5, 0, 1)
        out *= 1 - line * 0.92
    out *= xdog(g)
    out = cv2.GaussianBlur(out, (0, 0), 0.45)
    paper = 0.93 + 0.03 * paper_noise(h, w, seed + 3)
    res = (out * paper).clip(0, 1) * 255
    return teal(res * 0.97 + 4, 0.55)

def halftone(L, seed):
    g = cv2.GaussianBlur(L / 255.0, (0, 0), 2.2)
    h, w = g.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    c = 6.0 * PX
    t = np.radians(45)
    u = (xx * np.cos(t) + yy * np.sin(t)) / c
    v = (-xx * np.sin(t) + yy * np.cos(t)) / c
    du = u - np.round(u); dv = v - np.round(v)
    dist = np.sqrt(du * du + dv * dv)
    r = 0.72 * np.sqrt((1 - g).clip(0, 1))
    dot = np.clip((r - dist) * c * 1.2 + 0.5, 0, 1)
    out = 1 - dot * 0.9
    out = out * (0.95 + 0.04 * paper_noise(h, w, seed + 5))
    return teal(out.clip(0, 1) * 238 + 10, 0.6)

def save_rgba(fn, rgb, a, q=80):
    bgra = np.dstack([rgb[..., ::-1], a * 255]).clip(0, 255).astype(np.uint8)
    cv2.imwrite(fn, bgra, [cv2.IMWRITE_WEBP_QUALITY, q])

def build(item):
    fid, m = item
    img = cv2.imread(m["frame"])
    lm = np.array(m["lm"], np.float32)
    M, _ = cv2.estimateAffinePartial2D(lm, TPL * PX, method=cv2.LMEDS)
    al = cv2.warpAffine(img, M, (FW, FH), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    # mild unsharp to counter the upsampling
    bl = cv2.GaussianBlur(al, (0, 0), 1.6)
    al = cv2.addWeighted(al, 1.45, bl, -0.45, 0)
    a = matte(al) * head_prior(fid)
    al = fill_bg(al, a)
    L = norm_luma(al, a)
    seed = abs(hash(fid)) % 10000
    save_rgba(f"{OUT}/{fid}_ph.webp", teal(L), a, 82)
    save_rgba(f"{OUT}/{fid}_sk.webp", sketch(L, seed), a)
    save_rgba(f"{OUT}/{fid}_ink.webp", ink(L, seed), a)
    save_rgba(f"{OUT}/{fid}_ht.webp", halftone(L, seed), a)
    cv2.imwrite(f"{OUT}/{fid}_alpha.png", (a * 255).astype(np.uint8))
    return fid

if __name__ == "__main__":
    P = json.load(open(PICK))
    items = [(k, v) for k, v in P.items() if not ONLY or k in ONLY]
    with Pool(4) as pool:
        for fid in pool.imap_unordered(build, items):
            print("built", fid, flush=True)
