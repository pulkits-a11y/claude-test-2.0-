"""Build buffett-berkshire's assets (run from buffett-berkshire/, after scripts/car_clean.py):

  python3 -I scripts/prep_assets.py <buffett_v3a_60fps_r3.mp4> <car.mp4 from car_clean.py> <untold.mp4> \
      <Randomly glowing dots [0-13s].mp4> <hands video> <texture 44.webp> <Creation of Adam scan.jpg> \
      <remotion-video/public> <@fontsource/poor-story package dir> <Inter OFL.txt>

The segment is 35.000-38.783 s of the user's 60 fps video ("The same man took Berkshire Hathaway, a failing
textile mill"); the scene's time 0 is 35.000. Every moving picture is a numbered JPEG sequence the scene draws
itself, one picture per 60 fps frame, so the motion-blur passes never blend two footage frames.

  car/c000-c047    the car shot without its caption (car_clean.py), 35.000-35.783
  rect/r000-r060   the textile shots for the vertical cutout, 37.350-38.350: the user's two shots taken from
                   their clean source (untold.mp4, same framing, no caption), black and white, a vertical slice
                   (the roll shot's around the roll's end, the spools' at the centre) at 716x1268 (2x the 358x634 rect)
  tail/t000-t024   the user's own spools shot after the cut, 38.367-38.767, unchanged
  vo.wav           the user's audio for the whole segment
  texture.jpg      the linen texture (44.webp) at 1920x1080
  dots.js          the dots overlay turned to 16:9 (transpose): its dot grid sampled per frame (mean brightness of
                   each of the 37 x 65 cells, pitch 29.43 px at 1080p) over an active stretch, as window.__bhDots
  dotmatrix.jpg    the dot-matrix hands (the hands video's first frame)
  arm_adam.png, arm_god.png   the two forearms cut out of the public-domain fresco scan (GrabCut, keyed on the plaster)
  (pics/ comes from scripts/prep_photos.py: the user's Drive photos)
  tall_a.jpg, tall_b.jpg   a black-and-white Buffett close-up broken into slices and blocks (the tall card)
  fonts/           Inter Display Bold, Medium, Regular and Poor Story Regular (all OFL), with their licences
"""
import json, os, shutil, subprocess, sys
import cv2
import numpy as np

V, CAR, U, DOTS, HANDS, TEX, ADAM, PUB, HAND, INTER_OFL = sys.argv[1:11]
A = "assets"
for d in ("car", "rect", "tail", "fonts"):
    os.makedirs(f"{A}/{d}", exist_ok=True)
Q = [cv2.IMWRITE_JPEG_QUALITY, 93]


def decode(path, ss, n, w=1920, h=1080, vf=None):
    """n frames from ss (input seek), as uint8 BGR arrays."""
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{ss:.4f}", "-i", path, "-frames:v", str(n)]
    if vf:
        cmd += ["-vf", vf]
    cmd += ["-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)


# ---------------------------------------------------------------- car/ (35.000-35.783)
car = decode(CAR, 0, 48)
for k, f in enumerate(car):
    cv2.imwrite(f"{A}/car/c{k:03d}.jpg", f, Q)

# ---------------------------------------------------------------- rect/ (37.350 + k/60, k = 0..60)
# untold.mp4 at 24 fps, decoded from the same seek points the shot matching used; source = user time + offset
SHOTS = [(36.967, 37.867, 1918.5, 1883.65, 0.30), (37.867, 38.783, 1932.0, 1896.06, 0.50)]   # ..., slice centre
src = [(a, b, decode(U, ss, 96), ss, off, cx) for a, b, ss, off, cx in SHOTS]
RW, RH = 716, 1268
for k in range(61):
    t = 37.35 + k / 60
    for a, b, fr, ss, off, cx in src:
        if a <= t + 1e-6 < b:
            img, xc = fr[int(round((t + off - ss) * 24))], cx
    gw = int(round(1080 * RW / RH))
    x0 = int(np.clip(xc * 1920 - gw / 2, 0, 1920 - gw))   # the roll shot: its slice takes in the roll's end and shaft
    sl = cv2.resize(img[:, x0:x0 + gw], (RW, RH), interpolation=cv2.INTER_AREA)
    L = cv2.cvtColor(sl, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    L = np.clip((L - 0.04) / 0.92, 0, 1)
    L = L * L * (3 - 2 * L) * 0.6 + L * 0.4            # the reel's contrasty black and white
    L = np.where(L > 0.8, 0.8 + (L - 0.8) * 0.55, L)   # the white cloth keeps its texture
    cv2.imwrite(f"{A}/rect/r{k:03d}.jpg", (L * 255).astype(np.uint8), Q)

# ---------------------------------------------------------------- tail/ (38.367-38.767), vo.wav
tail = decode(V, 38.3667, 25)
for k, f in enumerate(tail):
    cv2.imwrite(f"{A}/tail/t{k:03d}.jpg", f, Q)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "35.0", "-i", V, "-t", "3.78333", "-vn", "-ac", "2", "-ar", "48000",
                "-c:a", "pcm_s16le", f"{A}/vo.wav"], check=True)

# ---------------------------------------------------------------- texture.jpg
tex = cv2.imread(TEX, cv2.IMREAD_COLOR)
cv2.imwrite(f"{A}/texture.jpg", cv2.resize(tex, (1920, 1080), interpolation=cv2.INTER_CUBIC), Q)

# ---------------------------------------------------------------- dots.js
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", DOTS, "-vf", "transpose=1,format=gray", "-f", "rawvideo", "-"],
                     capture_output=True, check=True).stdout
dv = np.frombuffer(raw, np.uint8).reshape(-1, 720, 1280)
P = 19.62
mx = dv.max(0).astype(np.float32)


def phase(p):
    n = np.arange(len(p))
    return ((-np.angle((p * np.exp(-2j * np.pi * n / P)).sum())) % (2 * np.pi)) / (2 * np.pi) * P


ox, oy = phase(mx.mean(0)), phase(mx.mean(1))
xs, ys = np.arange(ox, 1280, P), np.arange(oy, 720, P)
F0, NF = 400, 30                                      # an active stretch of the overlay
cells = []
for f in range(F0, F0 + NF):
    ii = np.pad(dv[f].astype(np.float64).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    c = np.zeros((len(ys), len(xs)))
    for j, y in enumerate(ys):
        y0, y1 = int(max(0, round(y - P / 2))), int(min(720, round(y + P / 2)))
        for k, x in enumerate(xs):
            x0, x1 = int(max(0, round(x - P / 2))), int(min(1280, round(x + P / 2)))
            c[j, k] = (ii[y1, x1] - ii[y0, x1] - ii[y1, x0] + ii[y0, x0]) / ((y1 - y0) * (x1 - x0))
    cells.append("".join(chr(48 + min(74, int(v / 2))) for v in c.ravel()))   # brightness/2 as one character
print("dots grid x0 %.2f y0 %.2f, %d x %d cells" % (ox, oy, len(xs), len(ys)))
data = {"pitch": P * 1.5, "x0": ox * 1.5, "y0": oy * 1.5, "cols": len(xs), "rows": len(ys), "frames": cells}
open(f"{A}/dots.js", "w").write("window.__bhDots = " + json.dumps(data, separators=(",", ":")) + ";\n")

# ---------------------------------------------------------------- dotmatrix.jpg
pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of",
                     "csv=p=0", HANDS], capture_output=True, text=True, check=True).stdout.strip().split(",")
h0 = decode(HANDS, 0, 1, int(pr[0]), int(pr[1]))[0]
cv2.imwrite(f"{A}/dotmatrix.jpg", cv2.resize(h0, (1920, 1080), interpolation=cv2.INTER_CUBIC), Q)

# ---------------------------------------------------------------- arm_adam.png, arm_god.png
img = cv2.imread(ADAM)
hh, ww = img.shape[:2]
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.int16)
S_, Vv = hsv[..., 1], hsv[..., 2]
wall = (S_ < 38) & (Vv > 150)
for name, (x0, y0, x1, y1) in {"adam": (760, 590, 1345, 800), "god": (1330, 560, 1830, 840)}.items():
    m = np.full((hh, ww), cv2.GC_BGD, np.uint8)
    m[y0:y1, x0:x1] = cv2.GC_PR_BGD
    reg = np.zeros((hh, ww), bool)
    reg[y0:y1, x0:x1] = True
    skin = reg & (S_ > 60) & (Vv > 90)
    m[skin] = cv2.GC_PR_FGD
    m[cv2.erode(skin.astype(np.uint8), np.ones((15, 15), np.uint8)).astype(bool)] = cv2.GC_FGD
    m[reg & wall] = cv2.GC_BGD
    cv2.grabCut(img, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 8, cv2.GC_INIT_WITH_MASK)
    a = ((m == cv2.GC_FGD) | (m == cv2.GC_PR_FGD)).astype(np.uint8)
    _, lab, st, _ = cv2.connectedComponentsWithStats(a)
    a = (lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
    a = cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    alpha = cv2.GaussianBlur(a.astype(np.float32), (0, 0), 1.2)
    if name == "god":
        alpha[:, x0 + 345:] *= np.clip((x0 + 385 - np.arange(x0 + 345, ww)) / 40.0, 0, 1)   # no red robe
    cv2.imwrite(f"{A}/arm_{name}.png", np.dstack([img, (alpha * 255).astype(np.uint8)])[y0:y1, x0:x1])

# ---------------------------------------------------------------- tall_a.jpg, tall_b.jpg
seq = os.path.join(PUB, "buffett_oracle3/seq/g_close")
im = cv2.imread(os.path.join(seq, sorted(os.listdir(seq))[1]))
g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
TW, TH = 646, 938
base = cv2.resize(g[:, 330:330 + int(1080 * TW / TH)], (TW, TH), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
base = np.clip((base - 0.08) * 1.25, 0, 1) ** 1.15 * 0.85
r = np.random.default_rng(11)
for name in ("a", "b"):
    out = base.copy()
    for _ in range(14):                                # slices pushed sideways
        y, hgt = int(r.integers(0, TH - 40)), int(r.integers(6, 46))
        out[y:y + hgt] = np.roll(out[y:y + hgt], int(r.integers(-60, 60)), axis=1)
    for _ in range(5):                                 # blocks gone coarse
        y, x = int(r.integers(0, TH - 120)), int(r.integers(0, TW - 160))
        bh, bw = int(r.integers(40, 120)), int(r.integers(60, 160))
        small = cv2.resize(out[y:y + bh, x:x + bw], (max(1, bw // 14), max(1, bh // 14)), interpolation=cv2.INTER_AREA)
        out[y:y + bh, x:x + bw] = cv2.resize(small, (bw, bh), interpolation=cv2.INTER_NEAREST)
    yy = np.linspace(0, 1, TH)[:, None]
    out *= np.clip(yy / 0.12, 0, 1) * np.clip((1 - yy) / 0.10, 0, 1) * 0.85 + 0.15
    cv2.imwrite(f"{A}/tall_{name}.jpg", (out * 255).astype(np.uint8), Q)

# ---------------------------------------------------------------- fonts
for f in ("Bold", "Medium", "Regular"):
    shutil.copy(f"/usr/share/fonts/opentype/inter/InterDisplay-{f}.otf", f"{A}/fonts/")
shutil.copy(f"{HAND}/files/poor-story-latin-400-normal.woff2", f"{A}/fonts/PoorStory-Regular.woff2")
shutil.copy(f"{HAND}/LICENSE", f"{A}/fonts/OFL-PoorStory.txt")
shutil.copy(INTER_OFL, f"{A}/fonts/OFL-Inter.txt")
print("done")
