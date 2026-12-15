"""Render PalmerVR with real motion blur and its sound (public/palmer_vr/audio/mix.wav: the voiceover and the clicks).

Since v6 the piece opens on "His name is Palmer Luckey" from the user's edit v12 (1.8 s of its frames, drawn once each,
no blur), then a white frame cuts to the board at "At 17": v12's last frame before it and the board's first two after
it get an RGB-split, sliced glitch (glitch() below). The board's own clock (camera.json) runs SHIFT ahead of the piece's.

Every output frame is the average of exact sub-frames across the reel's exposure, ~1/68 s (16-bit average in ffmpeg,
so the flat paper does not band). The number of sub-frames follows the camera's on-screen speed (src/PalmerVR/camera.json):
one on the slow drifts, more on fast moves. Where the reel drops to 15 fps (the opening, the pull-back, the push and the
pan, and the Oculus frame) each 1/15 s step is drawn once as the reel draws it, a double exposure when the camera moves,
and held. The bars, the flicker and the drifts move in 12 fps steps in the composition itself.
The composition is 30 fps; at --fps 60 every composition frame f is drawn at f and f + 0.5.

usage (from remotion-video/):
  python3 -I scripts/palmer_vr/render.py out.mp4 [--fps 60] [--draft] [--frames A-B] [--workers 4] [--keep DIR] [--serve BUNDLE] [--plan]
  (with --keep, chunks of --frames can be rendered one call at a time; a last call without --frames encodes them)
  env REMOTION_BROWSER = a Chrome / headless-shell binary (default: the Playwright headless shell in /opt/pw-browsers)
"""
import argparse, glob, json, math, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--fps", type=int, default=60, choices=(30, 60))
ap.add_argument("--draft", action="store_true", help="one sample per frame (no motion blur)")
ap.add_argument("--frames", default="", help="output frames to render, e.g. 0-120 (default: all)")
ap.add_argument("--workers", type=int, default=4)
ap.add_argument("--keep", default="", help="keep sub-frames and averaged frames here")
ap.add_argument("--serve", default="", help="an existing bundle directory")
ap.add_argument("--crf", type=float, default=None)
ap.add_argument("--plan", action="store_true", help="print the sub-frame plan and exit")
a = ap.parse_args()

CAM = json.load(open(os.path.join(ROOT, "src/PalmerVR/camera.json")))
TM = CAM["times"]  # the same moments the composition reads (the board's time)
V12 = CAM["v12"]  # the opening from the user's edit v12
SHIFT = TM["CUT"] - V12["len"]  # board time = the piece's time + SHIFT
DUR, CFPS, W, H = V12["dur"], 30, 1920, 1080
K = a.fps // CFPS
NOUT = int(round(DUR * a.fps))
SHUTTER = 1 / 68  # seconds: the reel's exposure (its pan frames show a double image ~22% of a 15 fps step long)

EASE = {
    "linear": lambda x: x,
    "outCubic": lambda x: 1 - (1 - x) ** 3,
    "inCubic": lambda x: x ** 3,
    "outQuad": lambda x: 1 - (1 - x) ** 2,
    "inQuad": lambda x: x * x,
    "outQuart": lambda x: 1 - (1 - x) ** 4,
    "outSine": lambda x: math.sin(x * math.pi / 2),
    "inOutSine": lambda x: 0.5 - 0.5 * math.cos(math.pi * x),
    "inOutCubic": lambda x: 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2,
}

def pchip(pts, u):
    """Monotone cubic through [[u, v], ...] (the same as pchip() in src/PalmerVR/index.tsx)."""
    n = len(pts)
    if u <= pts[0][0]:
        return pts[0][1]
    if u >= pts[-1][0]:
        return pts[-1][1]
    h = [pts[i + 1][0] - pts[i][0] for i in range(n - 1)]
    d = [(pts[i + 1][1] - pts[i][1]) / h[i] for i in range(n - 1)]
    m = [0.0] * n
    m[0], m[-1] = d[0], d[-1]
    for i in range(1, n - 1):
        if d[i - 1] * d[i] <= 0:
            m[i] = 0.0
        else:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    i = 0
    while i < n - 2 and u > pts[i + 1][0]:
        i += 1
    s = (u - pts[i][0]) / h[i]
    return ((2 * s ** 3 - 3 * s ** 2 + 1) * pts[i][1] + (s ** 3 - 2 * s ** 2 + s) * h[i] * m[i]
            + (-2 * s ** 3 + 3 * s ** 2) * pts[i + 1][1] + (s ** 3 - s ** 2) * h[i] * m[i + 1])

def channel(segs, base, t, log):
    enc = math.log if log else (lambda v: v)
    v = enc(base)
    for s in segs:
        if s[0] == "set":
            if t >= s[1]:
                v = enc(s[2]); continue
            break
        if s[0] == "table":
            _, t0, t1, to, pts = s
            if t < t0:
                break
            if t >= t1:
                v = enc(to); continue
            v = v + (enc(to) - v) * pchip(pts, (t - t0) / (t1 - t0))
            break
        t0, t1, to, e = s
        if t < t0:
            break
        if t >= t1:
            v = enc(to); continue
        v = v + (enc(to) - v) * EASE[e](min(1, max(0, (t - t0) / (t1 - t0))))
        break
    return math.exp(v) if log else v

def cam(t):
    return (channel(CAM["z"], CAM["base"]["z"], t, True), channel(CAM["x"], CAM["base"]["x"], t, False),
            channel(CAM["y"], CAM["base"]["y"], t, False))

SWAP = [s[1] for s in CAM["z"] if s[0] == "set"]

def smear(t0, t1):
    """Longest on-screen travel (px) of any frame corner between t0 and t1 (camera only)."""
    if any(t0 <= s <= t1 for s in SWAP):
        return 0.0
    za, xa, ya = cam(t0)
    zb, xb, yb = cam(t1)
    tm = (t0 + t1) / 2
    zm, xm, ym = cam(tm)
    best = 0.0
    for sx, sy in ((0, 0), (W, 0), (0, H), (W, H), (W / 2, H / 2)):
        bx, by = xm + (sx - W / 2) / zm, ym + (sy - H / 2) / zm  # the board point under this corner at tm
        pa = (W / 2 + (bx - xa) * za, H / 2 + (by - ya) * za)
        pb = (W / 2 + (bx - xb) * zb, H / 2 + (by - yb) * zb)
        best = max(best, math.hypot(pb[0] - pa[0], pb[1] - pa[1]))
    return best

def blur_len(t):
    """Longest on-screen smear (px) of any frame corner over one shutter interval centred on t."""
    return smear(t - SHUTTER / 2, t + SHUTTER / 2)

# The reel's fast moves update at 15 fps (the pull-back to the collage, the push and the pan), each image a double
# exposure: two crisp positions. In these windows every 1/15 s step (counted from the window's start, so a transition
# lands on a step) is drawn once, two sub-frames EXPO apart when the camera moves, and held; elsewhere frames are
# continuous with a 1/68 s shutter. EXPO is set so the doubling at our pan's peak matches the reel's (~60 px).
STEPPED = [(TM["PULL"], TM["PULL_END"] + 0.07), (TM["PUSH"], TM["PAN1"]), (TM["OC"], TM["DUR"])]  # board time
STEP, EXPO = 1 / 15, 1 / 140

def step_of(t):
    for i, (w0, w1) in enumerate(STEPPED):
        if w0 <= t < w1:
            return (i, math.floor((t - w0) / STEP + 1e-6))
    return None

def step_start(st):
    return STEPPED[st[0]][0] + st[1] * STEP

# the composition's whole-frame blur (sceneBlur() in src/PalmerVR/index.tsx, px): banding hides under it, so fewer
# samples are needed
PUSH, OUT0, OC = TM["PUSH"], TM["OUT0"], TM["OC"]
DEFOCUS = [(0, 0), (0.067, 3), (0.133, 6.5), (0.2, 9.3), (0.267, 8.5), (0.333, 6.8), (0.4, 5.5), (0.5, 4.8), (0.567, 3.8), (0.633, 2.2), (0.7, 0)]
OUT_BLUR = [(0, 0), (0.05, 3.5), (0.1, 8.5), (0.2, 11)]
IN_BLUR = [(0, 11), (0.2, 10.5), (0.267, 6), (0.3, 3), (0.333, 1.2), (0.367, 0)]

def keys(k, t):
    if t <= k[0][0]:
        return k[0][1]
    for (ua, va), (ub, vb) in zip(k, k[1:]):
        if t < ub:
            return va + (vb - va) * (t - ua) / (ub - ua)
    return k[-1][1]

def defocus(t):
    if PUSH <= t < PUSH + 0.7:
        return keys(DEFOCUS, t - PUSH)
    if OUT0 <= t < OC:
        return keys(OUT_BLUR, t - OUT0)
    if OC <= t < OC + 0.367:
        return keys(IN_BLUR, t - OC)
    return 0.0

def opening(k):
    """v12's frames and the white frame: drawn once, as they are"""
    return k / a.fps < V12["len"] or k / a.fps + SHIFT < TM["PULL"]

def samples(k):
    if a.draft or opening(k):
        return 1
    t = k / a.fps + SHIFT
    return max(1, min(20, math.ceil(blur_len(t) / (2.0 + 0.8 * defocus(t)))))

frames = range(NOUT)
if a.frames:
    sel = set()
    for part in a.frames.split(","):
        lo, _, hi = part.partition("-")
        sel.update(range(int(lo), int(hi or lo) + 1))
    frames = [k for k in frames if k in sel]

jobs = []  # (output frame, composition frame, samples, shutter in comp frames, offset)
copies = {}  # output frame -> the output frame whose image it holds (15 fps steps)
rep = {}  # step -> its first output frame over the whole film
def board_step(k):
    return None if opening(k) else step_of(k / a.fps + SHIFT)

for k in range(NOUT):
    st = board_step(k)
    if st is not None and st not in rep:
        rep[st] = k
need = set(frames)
for k in frames:  # a held frame whose step image is not in this batch and not on disk renders it too
    st = board_step(k)
    if st is not None and rep[st] != k:
        need.add(rep[st])
for k in sorted(need):
    st = board_step(k)
    if st is None:
        n = samples(k)
        f, off = divmod(k, K)
        jobs.append((k, f, n, SHUTTER * CFPS, off / K))
        continue
    if rep[st] != k:
        copies[k] = rep[st]
        continue
    t0 = step_start(st)
    n = 1 if a.draft or smear(t0, t0 + EXPO) < 2.0 else 2
    fc = (t0 - SHIFT + EXPO / 2) * CFPS  # the composition's frames count the piece's time
    f = int(math.floor(fc))
    jobs.append((k, f, n, 2 * EXPO * CFPS, fc - f))  # two samples at t0 and t0 + EXPO
print(f"{len(jobs)} frames, {sum(j[2] for j in jobs)} sub-frames, max {max(j[2] for j in jobs)} per frame", flush=True)
if a.plan:
    sys.exit(0)

work = a.keep or tempfile.mkdtemp(prefix="palmer_vr_")
os.makedirs(os.path.join(work, "sub"), exist_ok=True)
os.makedirs(os.path.join(work, "seq"), exist_ok=True)
env = dict(os.environ, COMP="PalmerVR")
env.setdefault("REMOTION_BROWSER", "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell")
serve = a.serve or subprocess.run(["node", "scripts/bundle.mjs"], cwd=ROOT, env=env, capture_output=True, text=True, check=True).stdout.strip().splitlines()[-1]

def sub_name(f, off, j):
    tag = f"_h{round(off * 100)}" if off else ""
    return os.path.join(work, "sub", f"f{f:03d}{tag}_s{j:02d}.png")

todo = [j for j in jobs if not os.path.exists(os.path.join(work, "seq", f"k{j[0]:04d}.png"))]
procs = []
for w in range(a.workers):
    mine = todo[w::a.workers]
    if not mine:
        continue
    arg = ",".join(f"{f}:{n}:{sh:.6f}:{off}" for _, f, n, sh, off in mine)
    log = open(os.path.join(work, f"worker{w}.log"), "w")
    procs.append(subprocess.Popen(["node", "scripts/subframes.mjs", os.path.join(work, "sub"), arg, serve, "0.5"], cwd=ROOT, env=env, stdout=log, stderr=log))
for p in procs:
    if p.wait() != 0:
        sys.exit(f"a renderer failed; see {work}/worker*.log")

for k, f, n, sh, off in todo:
    dst = os.path.join(work, "seq", f"k{k:04d}.png")
    if os.path.exists(dst):
        continue
    srcs = [sub_name(f, off, j) for j in range(n)]
    if n == 1:
        shutil.move(srcs[0], dst)
        continue
    lst = os.path.join(work, "sub", f"list_{k}.txt")
    with open(lst, "w") as fh:
        for s in srcs:
            fh.write(f"file '{s}'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
                    "-vf", f"format=rgb48le,tmix=frames={n},select='eq(n\\,{n - 1})',format=rgb24", "-frames:v", "1", "-update", "1", dst], check=True)
    for s in srcs:
        os.remove(s)
    os.remove(lst)

for k, kr in copies.items():
    dst = os.path.join(work, "seq", f"k{k:04d}.png")
    if not os.path.exists(dst):
        shutil.copyfile(os.path.join(work, "seq", f"k{kr:04d}.png"), dst)

# the cut from v12 to the board: v12's last frame before the white one and the board's first after it, glitched
KC = math.ceil(V12["len"] * a.fps - 1e-6)  # the white frame
GLITCH = {KC - 1: 0.6, KC + 1: 1.0, KC + 2: 0.45} if a.fps == 60 else {KC - 1: 0.6, KC + 1: 0.8}

def glitch(src, dst, amt, seed):
    """RGB split (red right, blue left), a few horizontal slices pushed sideways, and the flash's afterglow"""
    import numpy as np, cv2
    im = cv2.imread(src).astype(np.float32)  # BGR
    out = im.copy()
    dx = int(round(18 * amt))
    out[..., 2] = np.roll(im[..., 2], dx, axis=1)
    out[..., 0] = np.roll(im[..., 0], -dx, axis=1)
    rng = np.random.default_rng(seed)
    for _ in range(int(3 + 4 * amt)):
        bh = int(rng.uniform(14, 24 + 90 * amt))
        y0 = int(rng.uniform(0, H - bh))
        out[y0:y0 + bh] = np.roll(out[y0:y0 + bh], int(rng.uniform(-1, 1) * 110 * amt), axis=1)
    out = out * (1 + 0.12 * amt) + 8 * amt
    cv2.imwrite(dst, np.clip(out, 0, 255).astype(np.uint8))

for k, amt in GLITCH.items():
    dst = os.path.join(work, "seq", f"k{k:04d}.png")
    raw = os.path.join(work, "seq", f"raw_k{k:04d}.png")  # the clean frame, kept so a re-run glitches it only once
    if os.path.exists(dst) and not os.path.exists(raw):
        shutil.copyfile(dst, raw)
    if os.path.exists(raw):
        glitch(raw, dst, amt, 7 + k)

if not a.frames:
    crf = a.crf if a.crf is not None else (12 if a.fps == 60 else 14)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(a.fps), "-i", os.path.join(work, "seq", "k%04d.png"),
                    "-i", os.path.join(ROOT, "public/palmer_vr/audio/mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow",
                    "-crf", str(crf), "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", "-shortest", a.out], check=True)
    print("wrote", a.out)
if not a.keep:
    shutil.rmtree(work)
