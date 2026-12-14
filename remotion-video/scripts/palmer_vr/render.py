"""Render PalmerVR with real motion blur and the voiceover.

Every output frame is the average of exact sub-frames across a 180-degree shutter (16-bit average in ffmpeg, so the
flat paper does not band). The number of sub-frames follows the camera's on-screen speed (src/PalmerVR/camera.json):
one on the slow drifts, up to 20 on the pan, so fast moves smear like the reel's and nothing strobes.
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
DUR, CFPS, W, H = 9.5, 30, 1920, 1080
K = a.fps // CFPS
NOUT = int(round(DUR * a.fps))
SHUTTER = 0.5 / a.fps  # seconds, 180 degrees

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

def channel(segs, base, t, log):
    enc = math.log if log else (lambda v: v)
    v = enc(base)
    for s in segs:
        if s[0] == "set":
            if t >= s[1]:
                v = enc(s[2]); continue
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

def blur_len(t):
    """Longest on-screen smear (px) of any frame corner over one shutter interval centred on t."""
    t0, t1 = t - SHUTTER / 2, t + SHUTTER / 2
    if any(t0 <= s <= t1 for s in SWAP):
        return 0.0
    za, xa, ya = cam(t0)
    zb, xb, yb = cam(t1)
    zm, xm, ym = cam(t)
    best = 0.0
    for sx, sy in ((0, 0), (W, 0), (0, H), (W, H), (W / 2, H / 2)):
        bx, by = xm + (sx - W / 2) / zm, ym + (sy - H / 2) / zm  # the board point under this corner at t
        pa = (W / 2 + (bx - xa) * za, H / 2 + (by - ya) * za)
        pb = (W / 2 + (bx - xb) * zb, H / 2 + (by - yb) * zb)
        best = max(best, math.hypot(pb[0] - pa[0], pb[1] - pa[1]))
    return best

def cut_edges(t):
    """Screen y of the opening cut-out's top and bottom, its half width, and the backdrop band's edges (index.tsx cutPose,
    backdropInset): the snap into the card is not a camera move, so its smear is measured here."""
    keys = [(0.0, 1.148, 0.152, "linear"), (0.267, 1.187, 0.117, "linear"), (0.3, 1.07, 0.008, "outCubic"),
            (0.333, 1.07, 0.008, "linear"), (0.367, 1.0, 0.0, "inOutSine")]
    s, d = 1.0, 0.0
    if t <= 0:
        s, d = keys[0][1], keys[0][2]
    else:
        for i in range(1, len(keys)):
            tb, sb, db, e = keys[i]
            ta, sa, da, _ = keys[i - 1]
            if t < tb:
                p = EASE[e](min(1, max(0, (t - ta) / (tb - ta))))
                s, d = sa + (sb - sa) * p, da + (db - da) * p
                break
    z, x, y = cam(t)
    fig = 688 * 0.93 * z
    bottom = H / 2 + (344 - y) * z + d * fig
    top = bottom - fig * s
    half = 275 * z * s
    oc = lambda v: 1 - (1 - min(1, max(0, v))) ** 3
    band_t = 53.5 + (33.6 - 53.5) * oc((t - 0.17) / 0.03)
    band_b = 46.5 + (26.5 - 46.5) * oc((t - 0.17) / 0.03)
    dn = oc((t - 0.267) / 0.033)
    band_t, band_b = band_t + (13.3 - band_t) * dn, band_b * (1 - dn)
    band_t *= 1 - oc((t - 0.333) / 0.034)
    card_h = 688 * z
    card_top = H / 2 + (-344 - y) * z
    return (top, bottom, half, card_top + card_h * band_t / 100, card_top + card_h * (1 - band_b / 100))

def cut_smear(t):
    if t > 0.42:
        return 0.0
    a_, b_ = cut_edges(t - SHUTTER / 2), cut_edges(t + SHUTTER / 2)
    return max(abs(u - v) for u, v in zip(a_, b_))

def defocus(t):  # same curve as the composition (px): banding hides under it, so fewer samples are needed
    if t < 5.82: return 0
    if t < 6.05: return 16 * ((t - 5.82) / 0.23) ** 2
    if t < 6.2: return 16
    if t < 6.44: return 16 * (1 - (1 - (1 - (t - 6.2) / 0.24) ** 3))
    return 0

def samples(k):
    if a.draft:
        return 1
    t = k / a.fps
    return max(1, min(20, math.ceil(max(blur_len(t), cut_smear(t)) / (2.0 + 0.8 * defocus(t)))))

frames = range(NOUT)
if a.frames:
    sel = set()
    for part in a.frames.split(","):
        lo, _, hi = part.partition("-")
        sel.update(range(int(lo), int(hi or lo) + 1))
    frames = [k for k in frames if k in sel]

jobs = []  # (output frame, composition frame, samples, shutter in comp frames, offset)
for k in frames:
    n = samples(k)
    f, off = divmod(k, K)
    jobs.append((k, f, n, SHUTTER * CFPS, off / K))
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

if not a.frames:
    crf = a.crf if a.crf is not None else (12 if a.fps == 60 else 14)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(a.fps), "-i", os.path.join(work, "seq", "k%04d.png"),
                    "-i", os.path.join(ROOT, "public/palmer_vr/vo.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow",
                    "-crf", str(crf), "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", "-shortest", a.out], check=True)
    print("wrote", a.out)
if not a.keep:
    shutil.rmtree(work)
