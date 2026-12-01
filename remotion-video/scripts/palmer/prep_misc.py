"""Hardware fragments (teal photo / ink / sketch) and paper / scratch / dust / block textures.
usage: python3 -I prep_misc.py <hwframes_dir> <outdir> <picked.json> <modnet.onnx>
"""
import sys, os, glob
import numpy as np, cv2
hwdir, out, pick, modnet = sys.argv[1:5]
sys.argv = ["prep_faces.py", pick, out, modnet]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prep_faces as pf
os.makedirs(f"{out}/hw", exist_ok=True)
os.makedirs(f"{out}/tex", exist_ok=True)
rng = np.random.default_rng(7)

def save_jpg(fn, rgb, q=86):
    cv2.imwrite(fn, rgb[..., ::-1].clip(0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, q])

# ---------- hardware ----------
KEEP = ["hw00", "hw02", "hw03", "hw04", "hw05", "hw06", "hw10", "hw11", "hw13", "hw14", "hw15", "hw17"]
pf.PX = 1.3
for f in sorted(glob.glob(f"{hwdir}/hw*.png")):
    k = os.path.basename(f)[:4]
    if k not in KEEP:
        continue
    img = cv2.imread(f)
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    lo, hi = np.percentile(g, 1), np.percentile(g, 99.5)
    n = ((g - lo) / max(1, hi - lo)).clip(0, 1) ** 1.1
    n = (0.5 + (n - 0.5) * 1.15).clip(0, 1)
    L = (n * 236 + 6).astype(np.float32)
    save_jpg(f"{out}/hw/{k}_ph.jpg", pf.teal(L))
    save_jpg(f"{out}/hw/{k}_ink.jpg", pf.ink(L, 11))
    save_jpg(f"{out}/hw/{k}_sk.jpg", pf.sketch(L, 12))
    print("hw", k, flush=True)

# ---------- textures ----------
def fbm(h, w, scales, seed, amps=None):
    r = np.random.default_rng(seed)
    acc = np.zeros((h, w), np.float32)
    amps = amps or [1.0] * len(scales)
    for s, a in zip(scales, amps):
        sh, sw = max(2, int(h / s)), max(2, int(w / s))
        n = r.normal(0, 1, (sh, sw)).astype(np.float32)
        acc += a * cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)
    return acc

W, H = 2600, 1500
# paper: neutral grey, mottled stains, fibres, fine grain
base = fbm(H, W, [700, 300, 120, 40], 1, [1.0, 0.7, 0.45, 0.25])
base = (base - base.mean()) / base.std()
fib = cv2.GaussianBlur(np.random.default_rng(2).normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.7)
grain = np.random.default_rng(3).normal(0, 1, (H, W)).astype(np.float32)
paper = 168 + 13 * base + 4.5 * fib + 3 * grain
# a few darker stains (soft blotches)
for _ in range(14):
    cx, cy = rng.uniform(0, W), rng.uniform(0, H)
    r = rng.uniform(40, 260)
    yy, xx = np.ogrid[0:H, 0:W]
    d = ((xx - cx) ** 2 + (yy - cy) ** 2) / (r * r)
    ring = np.exp(-d) * rng.uniform(4, 12)
    paper -= ring.astype(np.float32)
# creases: faint long lines
crease = np.zeros((H, W), np.float32)
for _ in range(7):
    x0, y0 = rng.uniform(0, W), rng.uniform(0, H)
    ang = rng.uniform(0, np.pi)
    L2 = rng.uniform(600, 2400)
    x1, y1 = x0 + np.cos(ang) * L2, y0 + np.sin(ang) * L2
    cv2.line(crease, (int(x0), int(y0)), (int(x1), int(y1)), 1.0, 2, cv2.LINE_AA)
crease = cv2.GaussianBlur(crease, (0, 0), 1.5)
paper += 6 * crease - 4 * cv2.GaussianBlur(crease, (0, 0), 6)
paper = paper.clip(0, 255)
save_jpg(f"{out}/tex/paper.jpg", np.dstack([paper] * 3), 88)

# scratches (white + dark), transparent PNGs, 3 variants
for v in range(3):
    a = np.zeros((H, W), np.float32); col = np.zeros((H, W), np.float32)
    r = np.random.default_rng(100 + v)
    for _ in range(26):
        x0 = r.uniform(0, W); y0 = r.uniform(-200, H)
        ang = np.radians(r.uniform(70, 110) if r.random() < 0.7 else r.uniform(20, 160))
        L2 = r.uniform(80, 900)
        x1, y1 = x0 + np.cos(ang) * L2, y0 + np.sin(ang) * L2
        th = 1 if r.random() < 0.8 else 2
        lum = 255 if r.random() < 0.6 else 20
        tmp = np.zeros_like(a)
        cv2.line(tmp, (int(x0), int(y0)), (int(x1), int(y1)), 1.0, th, cv2.LINE_AA)
        alpha = r.uniform(0.25, 0.7)
        sel = tmp > 0
        a[sel] = np.maximum(a[sel], tmp[sel] * alpha)
        col[sel] = lum
    # dust specks
    for _ in range(420):
        x, y = int(r.uniform(0, W)), int(r.uniform(0, H))
        rad = int(r.choice([1, 1, 1, 2, 2, 3, 5]))
        lum = 255 if r.random() < 0.35 else 25
        cv2.circle(a, (x, y), rad, float(r.uniform(0.3, 0.9)), -1, cv2.LINE_AA)
        cv2.circle(col, (x, y), rad, float(lum), -1, cv2.LINE_AA)
    rgba = np.dstack([col, col, col, a * 255]).clip(0, 255).astype(np.uint8)
    cv2.imwrite(f"{out}/tex/scratch{v}.png", rgba)

# crumpled paper block (light)
cr = fbm(900, 900, [200, 80, 30, 12], 21, [1, 0.8, 0.6, 0.3])
gy, gx = np.gradient(cv2.GaussianBlur(cr, (0, 0), 1.5))
shade = 0.5 + 0.9 * (gx * 0.7 - gy * 0.7)
ridges = np.abs(cv2.Laplacian(cv2.GaussianBlur(cr, (0, 0), 2), cv2.CV_32F))
crumple = 205 + 22 * shade - 30 * (ridges / ridges.max()) + 3 * np.random.default_rng(22).normal(0, 1, cr.shape)
save_jpg(f"{out}/tex/crumple.jpg", pf.teal(crumple.clip(0, 255).astype(np.float32), 0.5), 88)
# ribbed texture block
yy, xx = np.mgrid[0:900, 0:900].astype(np.float32)
rib = 120 + 40 * np.sin(xx / 3.2 + 0.4 * fbm(900, 900, [60], 31)) + 10 * fbm(900, 900, [8], 32)
save_jpg(f"{out}/tex/ribbed.jpg", pf.teal(rib.clip(0, 255).astype(np.float32)), 86)
# halftone dot block
pf.PX = 1.0
ht = pf.halftone(np.full((900, 900), 150, np.float32) + 60 * fbm(900, 900, [300], 41), 42)
save_jpg(f"{out}/tex/dots.jpg", ht, 86)
# grain tiles for per-frame film grain (neutral, 3 variants)
for v in range(4):
    gtile = np.random.default_rng(200 + v).normal(0, 1, (540, 960)).astype(np.float32)
    gtile = cv2.GaussianBlur(gtile, (0, 0), 0.8)
    gtile = (128 + 40 * gtile / gtile.std()).clip(0, 255).astype(np.uint8)
    cv2.imwrite(f"{out}/tex/grain{v}.png", gtile)
print("textures done")
