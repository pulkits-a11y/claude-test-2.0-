"""Footage for BuffettOracle3 as 30 fps JPEG sequences in public/buffett_oracle3/seq/<name>/f000.jpg ...
  g_*  "was the greatest investor of all time", reel DgfQe49vPsF's opening (its 0-42) with Buffett in place of its
       buildings: Buffett shots from the Drive clips in the reel's black and white (blacks ~12, whites ~235, soft
       contrast); its two whip pans (its 1-5 and 14-18) are baked here as fast pans, a long blur along x
  m_*  "a man worth around $150 billion", reel DgieV0Zvmvn's opening: the 2023 Berkshire meeting, its burnt-in
       subtitles, source line, YAPSS watermark and the two-shot's placard words painted out, in that reel's grade (navy curtain, warm skin, crushed
       suits), measured on its frames 2 and 20
usage (from remotion-video/): python3 -I scripts/oracle3/prep_footage.py <clips dir> <drive2 dir> [names...]
"""
import os, sys, shutil, subprocess
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "public/buffett_oracle3/seq")
clips, drive2 = sys.argv[1:3]
only = set(sys.argv[3:])

LIFE = "crop=1916:900:0:0"  # drops the "From Becoming Warren Buffett / HBO/Life Stories" caption
HBO = "delogo=x=1108:y=622:w=154:h=74"  # the HBO bug on hbo_becoming
MEET = f"{clips}/berkshire2023.mp4"

# name: (source, start s, frames, ffmpeg filter, extra)
SEQS = {
    # the cuts under "greatest" (our 33-54): his desk at Kiewit Plaza, sharp for a frame, then whipped away
    "g_desk": (f"{clips}/lifestories.mp4", 131.0, 7, LIFE, {"whip": [0.0, 0.1, 0.22, 0.3, 0.3, 0.34, 0.3]}),
    "g_lobby": (f"{clips}/lifestories.mp4", 260.4, 3, LIFE, {}),  # standing in the Berkshire lobby (the reel's playground)
    "g_stage": (f"{drive2}/godfather.mp4", 1139.15, 3, "", {}),  # waving on stage: the white flash
    "g_lectern": (f"{drive2}/godfather.mp4", 1135.0, 3, "", {}),
    "g_close": (f"{drive2}/rubenstein.mp4", 1484.85, 3, "", {"bloomberg": True}),
    "g_behind": (f"{clips}/hbo_becoming.mp4", 16.25, 6, HBO, {"whip": [0.07, 0.12, 0.18, 0.2, 0.18, 0.14]}),
    # behind the typed "investor of all time" (our 55-84): the Bloomberg interview, talking with his hands
    "g_type": (f"{drive2}/rubenstein.mp4", 1452.0, 32, "", {"bloomberg": True}),
    # the meeting: the two-shot, the single (talking), and the punch-in (laughing)
    "m_wide": (MEET, 22.0, 14, "", {"meet": "wide"}),
    # place: scale, x, y of the frame's top-left corner, and the picture row from which it goes black. The reel's
    # single has his head 0.145 W wide at x 0.256-0.401, its top at 0.164 H; its punch-in 0.197 W at 0.244-0.441,
    # top 0.105 H (the 2023 close-ups are tighter: his head is 0.203 / 0.197 W, its top at 0.017 / 0.039 H)
    "m_close": (MEET, 158.0, 56, "", {"meet": "close", "place": (0.75, -61, 163, 0.9)}),
    "m_punch": (MEET, 169.2, 27, "", {"meet": "close", "place": (1.0, -271, 71, 0.9)}),
}


def probe(path, entries):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", f"stream={entries}", "-of", "csv=p=0", path], capture_output=True, text=True, check=True)
    return r.stdout.strip().split(",")


def frames(path, ss, n, vf, width=1920):
    """n frames at 30 fps from ss, after vf, scaled to width (even height), as uint8 BGR"""
    a, b = probe(path, "r_frame_rate")[0].split("/")
    fr = float(a) / float(b)
    w, h = [int(v) for v in probe(path, "width,height")[:2]]
    for part in vf.split(","):
        if part.startswith("crop="):
            w, h = [int(v) for v in part[5:].split(":")[:2]]
    oh = int(round(h * width / w / 2)) * 2
    chain = [c for c in [vf] if c]
    chain.append("fps=30" if abs(fr - 30) < 0.2 else "minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1")
    chain.append(f"scale={width}:{oh}:flags=lanczos")
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-t", f"{n / 30 + 0.5:.3f}", "-i", path, "-vf", ",".join(chain), "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True)
    raw = np.frombuffer(p.stdout, np.uint8)
    if raw.size < n * width * oh * 3:
        sys.exit(f"{path}: got {raw.size // (width * oh * 3)} of {n} frames")
    return raw[: n * width * oh * 3].reshape(n, oh, width, 3).copy()


def grab(path, t):
    return frames(path, t, 1, "")[0]


def bloomberg_mask(path):
    """the Bloomberg bug's letters (a fixed overlay), found on a close-up frame where they sit on his dark suit"""
    g = cv2.cvtColor(grab(path, 1485.5), cv2.COLOR_BGR2GRAY).astype(np.float32)
    m = np.zeros(g.shape, np.uint8)
    roi = (slice(950, 1055), slice(40, 430))
    m[roi] = (g[roi] > 95).astype(np.uint8) * 255
    return cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))


def yapss_mask():
    """the YAPSS watermark (top right, light letters over the curtain), from the median of a few frames: whatever is
    brighter than the curtain once strokes narrower than 61 px are opened away"""
    st = np.median(np.stack([grab(MEET, t) for t in (24.0, 160.0, 170.0)]), 0).astype(np.uint8)
    g = cv2.cvtColor(st, cv2.COLOR_BGR2GRAY)
    m = np.zeros(g.shape, np.uint8)
    y0, y1, x0, x1 = 0, 150, 1450, 1920
    roi = g[y0:y1, x0:x1]
    bg = cv2.morphologyEx(roi, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61)))
    m[y0:y1, x0:x1] = ((roi.astype(np.int16) - bg) > 12).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    return cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))


# the two placards standing on the table in the two-shot ("AVAILABLE FOR SALE", "HELD-TO-MATURITY"): x0, y0, x1, y1
PLACARDS = [(205, 632, 768, 748), (828, 632, 1392, 748)]


CLOSE_PLACARD = [(595, 778, 1920, 1042)]  # the close-ups' "AVAILABLE FOR SALE", in the rows taken from the plate


def blank_placards(f, rects=PLACARDS):
    """the placards' white letters inpainted, then their faces smoothed (inset from the edges) so no ghost is left"""
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    m = np.zeros(g.shape, np.uint8)
    inner = np.zeros(g.shape, np.float32)
    for x0, y0, x1, y1 in rects:
        roi = g[y0:y1, x0:x1].astype(np.int16)
        m[y0:y1, x0:x1] = ((roi - np.median(roi)) > 35).astype(np.uint8) * 255
        inner[y0 + 8 : y1 - 6, x0 + 8 : x1 - 8] = 1
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    out = cv2.inpaint(f, m, 9, cv2.INPAINT_NS).astype(np.float32)
    inner = cv2.GaussianBlur(inner, (0, 0), 3)[..., None]
    noise = np.random.default_rng(7).normal(0, 2.0, out.shape).astype(np.float32)
    out = out * (1 - inner) + (cv2.GaussianBlur(out, (0, 0), 14) + noise) * inner
    return np.clip(out, 0, 255).astype(np.uint8)


def place(img, sc, ox, oy, black_from=None):
    """the frame scaled by sc with its top-left corner at (ox, oy) on a 1920x1080 canvas, as the reel frames its man.
    Where the picture does not reach, the curtain is carried on: mirrored at the right, and up from the picture's top
    row at the top (its folds are vertical, so each column's colour continues upward, with a little vertical texture).
    Below the picture, and from the picture's row `black_from` down, it is black (the reel's dark table front)."""
    h, w = img.shape[:2]
    sw, sh = int(round(w * sc)), int(round(h * sc))
    src = cv2.resize(img, (sw, sh), interpolation=cv2.INTER_AREA if sc < 1 else cv2.INTER_LINEAR).astype(np.float32)
    if black_from is not None:
        rows = np.arange(sh, dtype=np.float32)[:, None, None] / sh
        src *= 1 - np.clip((rows - black_from) / 0.04, 0, 1)
    out = np.zeros((1080, 1920, 3), np.float32)
    x0, y0 = max(0, ox), max(0, oy)
    x1, y1 = min(1920, ox + sw), min(1080, oy + sh)
    out[y0:y1, x0:x1] = src[y0 - oy : y1 - oy, x0 - ox : x1 - ox]
    if x1 < 1920:  # mirror the picture's right part into the gap
        k = 1920 - x1
        out[y0:y1, x1:] = out[y0:y1, x1 - k : x1][:, ::-1]
    if x0 > 0:
        out[y0:y1, :x0] = out[y0:y1, x0 : 2 * x0][:, ::-1]
    if y0 > 0:
        base = out[y0 : y0 + 4].mean(0)  # each column's curtain at the picture's top
        t = np.arange(y0, dtype=np.float32)[:, None, None] / y0
        tex = cv2.GaussianBlur(np.random.default_rng(11).normal(0, 1, (y0, 1920)).astype(np.float32), (0, 0), sigmaX=0.8, sigmaY=6)
        ext = base[None] * (0.9 + 0.1 * t) * (1 + 0.05 * tex[..., None])
        out[:y0] = ext
        ramp = np.clip(np.arange(10, dtype=np.float32) / 10, 0, 1)[:, None, None]  # soften the seam
        out[y0 : y0 + 10] = out[y0 : y0 + 10] * ramp + base[None] * (1 - ramp)
    return np.clip(out, 0, 255)


def bw(img, lo, hi, black=12.0, white=235.0, gamma=1.0, contrast=0.18):
    """the reel's black and white: luma stretched from the shot's 0.5/99.5 percentiles to black..white, a soft S"""
    L = img.astype(np.float32) @ LUMA
    x = np.clip((L - lo) / max(1.0, hi - lo), 0, 1) ** gamma
    x = x + contrast * (x - 0.5) * (1 - np.abs(2 * x - 1))  # a gentle S around the middle
    return np.repeat((black + (white - black) * np.clip(x, 0, 1))[..., None], 3, 2)


def whip(seq_, speeds):
    """a fast pan to the left: frame i moves by the running sum of speeds (fractions of the width a frame) and is
    blurred along x by its own speed (a full shutter); the frame is mirrored out sideways so nothing runs out"""
    n, h, w, _ = seq_.shape
    out = []
    pos = 0.0
    for i, v in enumerate(speeds):
        img = seq_[min(i, n - 1)].astype(np.float32)
        pos += v * w
        wide = np.concatenate([img, img[:, ::-1], img, img[:, ::-1], img], 1)
        x0 = int(round(pos)) % (2 * w)
        crop = wide[:, x0 : x0 + 3 * w]  # a frame's width of margin each side of the one we keep
        k = int(round(v * w))
        if k > 2:
            crop = cv2.blur(crop, (k, 1))
            crop = cv2.GaussianBlur(crop, (0, 0), sigmaX=0.1 + k * 0.02, sigmaY=1.2)
        out.append(crop[:, w : 2 * w])
    return np.stack(out)


# the meeting grade, measured from the source to the reel's frames 2 and 20: its curtain is navy (18,36,74), its skin
# warm (cheek (193,127,77), lit forehead (237,226,166)), its whites cream. One set of curves for what is blue in the
# source (the curtain (35,44,60), the suits), one for what is warm or neutral (skin (116,80,73)..(203,176,170), shirt,
# hair), blended by how blue each pixel is.
def curves(points):
    return np.stack([np.interp(np.arange(256), [p[0] for p in points[c]], [p[1] for p in points[c]]) for c in (0, 1, 2)], 1).astype(np.float32)


COOL = curves({
    2: [(0, 0), (35, 14), (53, 24), (70, 42), (120, 130), (170, 202), (215, 240), (255, 255)],  # R
    1: [(0, 0), (44, 33), (80, 64), (130, 136), (180, 202), (225, 236), (255, 250)],  # G
    0: [(0, 2), (30, 34), (60, 74), (71, 78), (100, 90), (150, 120), (200, 165), (255, 215)],  # B
})
WARM = curves({
    2: [(0, 0), (50, 30), (116, 140), (180, 215), (230, 245), (255, 255)],
    1: [(0, 0), (50, 28), (80, 90), (130, 150), (180, 205), (230, 236), (255, 250)],
    0: [(0, 0), (60, 30), (73, 50), (120, 90), (170, 145), (230, 200), (255, 225)],
})


def navy(img):
    x = np.clip(img, 0, 255).astype(np.uint8)
    cool = np.stack([COOL[x[..., c], c] for c in range(3)], -1)
    warm = np.stack([WARM[x[..., c], c] for c in range(3)], -1)
    b_r = cv2.GaussianBlur(x[..., 0].astype(np.float32) - x[..., 2].astype(np.float32), (0, 0), 1.5)
    w = np.clip((b_r + 10) / 30, 0, 1)[..., None]
    return cool * w + warm * (1 - w)


plate = None
ymask = None
bmasks = {}

for name, (path, ss, n, vf, extra) in SEQS.items():
    if only and name not in only:
        continue
    k = len(extra.get("whip", [])) or n
    fr = frames(path, ss, max(n, k), vf)
    if extra.get("bloomberg"):
        if path not in bmasks:
            bmasks[path] = bloomberg_mask(path)
        m = bmasks[path]
        fr = np.stack([cv2.inpaint(f, m, 7, cv2.INPAINT_TELEA) for f in fr])
    meet = extra.get("meet")
    if meet:
        if ymask is None:
            ymask = yapss_mask()
            ys, xs = np.nonzero(ymask)
            print(f"  YAPSS mask: {len(xs)} px, x {xs.min()}-{xs.max()}, y {ys.min()}-{ys.max()}")
        h = fr.shape[1]
        rows = np.arange(h, dtype=np.float32)[:, None, None] / h
        if meet == "wide":
            # the reel's two-shot has a clean table: the placards' words are painted out (plain dark panels)
            fr = np.stack([blank_placards(f) for f in fr])
            # under the table it is black: the subtitles and the source line go with it
            a = np.clip((rows - 0.695) / 0.015, 0, 1)
            fr = np.stack([(f * (1 - a)).astype(np.uint8) for f in fr])
        else:
            # the placard under the subtitles never moves: take those rows from a frame without a subtitle, with the
            # placard's words painted out (a plain dark panel, like the reel's table front)
            if plate is None:
                plate = blank_placards(grab(MEET, 166.0), CLOSE_PLACARD).astype(np.float32)
            a = np.clip((rows - 0.775) / 0.02, 0, 1)
            fr = np.stack([(f * (1 - a) + plate * a).astype(np.uint8) for f in fr])
        fr = np.stack([cv2.inpaint(f, ymask, 7, cv2.INPAINT_NS) for f in fr])
        fr = np.stack([np.clip(navy(f), 0, 255).astype(np.uint8) for f in fr])
        if "place" in extra:
            # framed as the reel frames its man (his head's box measured on the reel's 20-60 and 74-82), the
            # source's sharpness taken down to the reel's (its footage is ~720 px across)
            sc, ox, oy, bf = extra["place"]
            fr = np.stack([np.clip(cv2.GaussianBlur(place(f, sc, ox, oy, bf), (0, 0), 1.3), 0, 255).astype(np.uint8) for f in fr])
    else:
        L = fr[:: max(1, len(fr) // 4)].astype(np.float32) @ LUMA
        lo, hi = np.percentile(L, 0.5), np.percentile(L, 99.5)
        fr = np.stack([np.clip(bw(f, lo, hi), 0, 255).astype(np.uint8) for f in fr])
        if extra.get("whip"):
            fr = np.clip(whip(fr, extra["whip"]), 0, 255).astype(np.uint8)
    d = os.path.join(OUT, name)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    for i, img in enumerate(fr):
        cv2.imwrite(os.path.join(d, f"f{i:03d}.jpg"), img, [cv2.IMWRITE_JPEG_QUALITY, 92])
    print(f"{name:10s} {len(fr):3d} frames {fr.shape[2]}x{fr.shape[1]} from {os.path.basename(path)} @ {ss}s", flush=True)
