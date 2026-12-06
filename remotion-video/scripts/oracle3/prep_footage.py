"""Footage for BuffettOracle3 as 30 fps JPEG sequences in public/buffett_oracle3/seq/<name>/f000.jpg ...
  g_*  "was the greatest investor of all time", reel DgfQe49vPsF's opening (its 0-42) as the first version cut it,
       with Buffett in place of its buildings: Buffett shots from the Drive clips in the reel's black and white (luma
       stretched from each shot's own 0.5/99.5 percentiles to 12..235, a soft S); its two whip pans baked here as fast
       pans, a long blur along x; the shot under its white flash a negative; then the Bloomberg interview under the
       typed "investor of all time"
  m_*  "a man worth around $150 billion" on David Rubenstein's Bloomberg interview (its bug painted out): the two-shot
       and the over-the-shoulder single in reel DgieV0Zvmvn's grade (navy shadows, warm skin, crushed blacks), and the
       countdown's three shots (cut with white clicks under the rolling number): reframed like the user's countdown
       reference (the close-up as tight as its, held still on his face, tracked), and graded like it: dark, soft and
       hazy, lit from the left, cool shadows and a warm face
The frames named below are the scenes' own: from "The" on (the collage, the meeting, the countdown) they are v3's, the
film showing them 11 frames earlier (src/BuffettOracle3/timing.ts's PAUSE).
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
HBO = "delogo=x=1108:y=622:w=154:h=74"  # the HBO bug on hbo_becoming, painted out
LUMA = np.array([0.114, 0.587, 0.299], np.float32)  # BGR -> grey (Rec. 601)

# name: (source, start s, frames, ffmpeg filter, extra). extra: "whip": per-frame pan speeds (fractions of the width a
# frame, see whip()); "grade_on": grade on the first n frames only; "negative": inverted after the grade; "bloomberg":
# the Bloomberg bug painted out; "grade": the meeting's or the countdown's grade instead of the black and white; "frame",
# "track": the countdown's framing
SEQS = {
    # 33-99: reel DgfQe49vPsF's opening as the first version cut it
    # 33-54 under "greatest": his desk at Kiewit Plaza, sharp for a frame, then whipped away; the Berkshire lobby (the
    # reel's playground); waving on stage under the white flash, a negative like the reel's flash shot (its 8-9, an
    # aerial of tower blocks inverted); at the lectern; a close-up; walking away, whipped
    "g_desk": (f"{clips}/lifestories.mp4", 131.0, 7, LIFE, {"whip": [0.0, 0.1, 0.22, 0.3, 0.3, 0.34, 0.3]}),
    "g_lobby": (f"{clips}/lifestories.mp4", 260.4, 3, LIFE, {}),
    "g_stage": (f"{drive2}/godfather.mp4", 1139.15, 3, "", {"negative": True}),
    "g_lectern": (f"{drive2}/godfather.mp4", 1135.0, 3, "", {}),
    "g_close": (f"{drive2}/rubenstein.mp4", 1484.85, 3, "", {"bloomberg": True}),
    "g_behind": (f"{clips}/hbo_becoming.mp4", 16.25, 6, HBO, {"whip": [0.07, 0.12, 0.18, 0.2, 0.18, 0.14]}),
    # 55-99 behind the typed "investor of all time": the Bloomberg interview, talking with his hands (graded on its
    # first 32 frames, as first made, when the article took over at 84)
    "g_type": (f"{drive2}/rubenstein.mp4", 1452.0, 56, "", {"bloomberg": True, "grade_on": 32}),
    # 165-173 "a man": the two-shot (reel DgieV0Zvmvn's 0-11)
    "m_two": (f"{drive2}/rubenstein.mp4", 985.6, 9, "", {"bloomberg": True, "grade": "meet"}),
    # 174-194 "worth around": over Rubenstein's shoulder, Buffett on the left, the words on the dark right (its 12-)
    "m_single": (f"{drive2}/rubenstein.mp4", 1017.5, 21, "", {"bloomberg": True, "grade": "meet"}),
    # 195-255 "one hundred and fifty billion": the countdown's close-up, not the reference's clip: Buffett talking, as
    # tight as the reference's (his glasses half the frame wide, their middle at x 0.38, y 0.37, under the number), the
    # face held there as he leans (track: the box followed, as fractions of the source; 85 % of its motion taken out),
    # dark and soft like the reference
    # 195-216 ("one hundred and"; 61 frames graded together, as first made, the first 22 shown); then the edit under
    # the number, a white click on each cut (countdown.json)
    "m_cd": (f"{drive2}/rubenstein.mp4", 831.45, 61, "", {"bloomberg": True, "grade": "dark", "frame": (1.7, (0.33, 0.285), (0.38, 0.37)), "track": ((0.20, 0.21, 0.47, 0.37), 0.85)}),
    # 217-230 "fifty": the other camera, over Rubenstein's shoulder, Buffett seated up on the left and Rubenstein's head
    # a dark shape at the right edge
    "m_cd2": (f"{drive2}/rubenstein.mp4", 484.6, 14, "", {"bloomberg": True, "grade": "dark", "frame": (1.1, (0.286, 0.213), (0.34, 0.3))}),
    # 231-255 "billion": a punch-in on his face, tighter than the first close-up (his glasses two-thirds of the frame
    # wide), held still under the settled number
    "m_cd3": (f"{drive2}/rubenstein.mp4", 1303.9, 25, "", {"bloomberg": True, "grade": "dark", "frame": (2.0, (0.365, 0.36), (0.4, 0.36)), "track": ((0.22, 0.28, 0.52, 0.45), 0.85)}),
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


def bw(img, lo, hi, black=12.0, white=235.0, contrast=0.18):
    """the reel's black and white: luma stretched from the shot's 0.5/99.5 percentiles to black..white, a soft S"""
    L = img.astype(np.float32) @ LUMA
    x = np.clip((L - lo) / max(1.0, hi - lo), 0, 1)
    x = x + contrast * (x - 0.5) * (1 - np.abs(2 * x - 1))  # a gentle S around the middle
    return np.repeat((black + (white - black) * np.clip(x, 0, 1))[..., None], 3, 2)


def whip(seq_, speeds):
    """the reel's whip pans, as the first version baked them: frame i moves left by the running sum of speeds (fractions of the width a frame)
    and is blurred along x by its own speed (a full shutter); mirrored out sideways so nothing runs out"""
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


def reframe(img, s, src, dst):
    """img scaled by s so that its point src (fractions of its width and height) lands on dst (fractions of the
    1920x1080 frame); past its edges it is reflected"""
    h, w = img.shape[:2]
    M = np.float32([[s, 0, dst[0] * 1920 - s * src[0] * w], [0, s, dst[1] * 1080 - s * src[1] * h]])
    return cv2.warpAffine(img, M, (1920, 1080), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


NAVY = np.array([74, 36, 18], np.float32)  # BGR: reel DgieV0Zvmvn's curtain


def meet_grade(img):
    """reel DgieV0Zvmvn's look on the interview: its warm skin and cream whites kept, the shadows and the restaurant
    behind pulled towards the reel's navy, crushed blacks, a gentle S"""
    x = img.astype(np.float32)
    L = x @ LUMA
    x = L[..., None] + 0.8 * (x - L[..., None])
    w = np.clip(1 - L / 110, 0, 1)[..., None] ** 1.2  # the darker, the more navy
    x = x * (1 - 0.7 * w) + NAVY * np.clip(L / 60, 0, 1.2)[..., None] * 0.7 * w
    y = np.clip((x - 8) / 235, 0, 1)
    y = y + 0.2 * (y - 0.5) * (1 - np.abs(2 * y - 1))
    return np.clip(y * 255, 0, 255)


# the countdown reference's picture, measured on its settled frames without the words: its luma (Rec. 601) and the
# colour there as B, G, R multiples of it: cool shadows, a warm face; its blacks ~14, most of its background 15-20, the
# lit face up to ~110 and nothing brighter (its brightest tones, neutral-cool, are a window's light on the left: here
# the face's highlights stay warm)
CD_L = np.array([13.0, 16.9, 23.6, 36.2, 53.1, 69.9, 90.8, 112.0], np.float32)
CD_RATIO = np.array([[1.225, 1.073, 0.770], [1.103, 0.992, 0.889], [0.973, 1.009, 1.014], [0.915, 0.986, 1.061], [0.869, 0.974, 1.099], [0.888, 0.987, 1.068], [0.91, 0.99, 1.05], [0.94, 0.995, 1.035]], np.float32)
CD_LO, CD_HI = 13.0, 116.0  # the picture's black and its brightest
CD_P95 = 92.0  # its lit face (its 95th percentile is 101, with the light on the left; the face itself sits lower)


def dark_grade(frames_, spot):
    """the countdown's picture like the user's countdown reference: soft and hazy (its picture is far softer and
    flatter than the source), the light falling off away from his face (spot: its centre and radius in px) into the
    reference's dark, the face's own contrast kept (a straight gain that puts the lit face where the reference's is,
    between its lifted black and its dim white) and its colours by tone"""
    yy, xx = np.mgrid[0:1080, 0:1920].astype(np.float32)
    cx, cy, r = spot
    light = 0.1 + 0.9 * np.exp(-(((xx - cx) / r) ** 2 + ((yy - cy) / (1.1 * r)) ** 2))
    L = np.stack([cv2.GaussianBlur(f.astype(np.float32) @ LUMA, (0, 0), 3.2) for f in frames_]) / 255 * light
    G = 1.25  # a little deeper in the shadows, as the reference's face falls off into its dark
    gain = ((CD_P95 - CD_LO) / (CD_HI - CD_LO)) / np.percentile(L[::6], 95) ** G
    out = []
    for l in L:
        t = gain * l**G
        t = np.where(t > 0.85, 0.85 + 0.15 * np.tanh((t - 0.85) / 0.15), t)  # a soft shoulder up to its white
        y = CD_LO + (CD_HI - CD_LO) * t
        y = 0.8 * y + 0.2 * cv2.GaussianBlur(y, (0, 0), 30)  # the haze: less local contrast
        ratio = np.stack([np.interp(y, CD_L, CD_RATIO[:, c]) for c in range(3)], -1)
        out.append(np.clip(y[..., None] * ratio, 0, 255))
    return np.stack(out)


def track(frames_, box, keep):
    """the box (fractions of the frame) found in every frame by matching the first frame's; returns each frame's
    offset from the first (fractions), smoothed, times keep"""
    h, w = frames_[0].shape[:2]
    x0, y0, x1, y1 = int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)
    grey = [cv2.GaussianBlur(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (0, 0), 1.5) for f in frames_]
    tpl = grey[0][y0:y1, x0:x1]
    offs = []
    for g in grey:
        res = cv2.matchTemplate(g, tpl, cv2.TM_CCOEFF_NORMED)
        _, score, _, (mx, my) = cv2.minMaxLoc(res)
        offs.append(((mx - x0) / w, (my - y0) / h, score))
    o = np.array(offs, np.float32)
    print("  track: score min %.2f, x offset %.3f..%.3f, y offset %.3f..%.3f" % (o[:, 2].min(), o[:, 0].min(), o[:, 0].max(), o[:, 1].min(), o[:, 1].max()))
    sm = np.stack([cv2.GaussianBlur(o[:, k].reshape(-1, 1), (1, 0), 3, borderType=cv2.BORDER_REPLICATE).ravel() for k in (0, 1)], 1)
    return sm * keep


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
    if "frame" in extra:
        sc, src, dst = extra["frame"]
        offs = track(fr, *extra["track"]) if "track" in extra else np.zeros((len(fr), 2), np.float32)
        fr = np.stack([reframe(f, sc, (src[0] + o[0], src[1] + o[1]), dst) for f, o in zip(fr, offs)])
    grade = extra.get("grade")
    if grade == "meet":
        fr = np.stack([meet_grade(f).astype(np.uint8) for f in fr])
    elif grade == "dark":
        sc, src, dst = extra["frame"]
        fr = dark_grade(fr, (dst[0] * 1920 - 150, dst[1] * 1080 + 40, 640)).astype(np.uint8)  # lit from the left, like the reference
    else:
        sample = fr[: extra.get("grade_on", len(fr))]
        L = sample[:: max(1, len(sample) // 4)].astype(np.float32) @ LUMA
        lo, hi = np.percentile(L, 0.5), np.percentile(L, 99.5)
        fr = np.stack([np.clip(bw(f, lo, hi), 0, 255).astype(np.uint8) for f in fr])
        if extra.get("whip"):
            fr = np.clip(whip(fr, extra["whip"]), 0, 255).astype(np.uint8)
        if extra.get("negative"):
            fr = 255 - fr
    d = os.path.join(OUT, name)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    for i, img in enumerate(fr):
        cv2.imwrite(os.path.join(d, f"f{i:03d}.jpg"), img, [cv2.IMWRITE_JPEG_QUALITY, 92])
    print(f"{name:10s} {len(fr):3d} frames {fr.shape[2]}x{fr.shape[1]} from {os.path.basename(path)} @ {ss}s", flush=True)
