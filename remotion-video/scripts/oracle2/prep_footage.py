"""Moving footage for BuffettOracle2 as 30 fps JPEG sequences in public/buffett_oracle2/seq/<name>/f000.jpg...
24/25 fps sources are converted with motion-compensated interpolation so every frame moves; 29.97 fps sources map
frame for frame. The Bloomberg watermark on the Rubenstein interview is painted out (its mask is found from the
close-up, where its letters sit on his dark suit). The cash shots get the reel's
money grade baked in: teal shadows and cream highlights on the stacks, sepia on the bills (tone curves measured on the
reel's frames 975 and 1001).
usage (from remotion-video/): python3 -I scripts/oracle2/prep_footage.py <clips dir> <drive2 dir> <mixkit dir> [names...]
  clips dir: the Buffett Drive clips (lifestories, cbs_sunday, funniest, advisoranalyst ...)
  drive2 dir: the second Drive batch (rubenstein, godfather, untold)
  mixkit dir: the Mixkit stock cash clips (free licence), named <id>.mp4
"""
import os, sys, subprocess, shutil
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)  # -I leaves the script's own folder off the path
OUT = os.path.join(ROOT, "public/buffett_oracle2/seq")
clips, drive2, mixkit = sys.argv[1:4]
only = set(sys.argv[4:])

LIFE = "crop=1916:900:0:0"  # drops the "From Becoming Warren Buffett / HBO/Life Stories" caption
CBS = "delogo=x=985:y=598:w=92:h=96"  # the CBS Sunday Morning sun

# name: (source path, start s, frames at 30 fps, ffmpeg filter before scaling, output width, extra)
SEQS = {
    # A: the card on the canvas. The two-shot while he talks with his hands, then the close-up the card zooms into
    "a_wide": (f"{drive2}/rubenstein.mp4", 1452.0, 34, "", 1280, {"inpaint": True}),
    "a_cu": (f"{drive2}/rubenstein.mp4", 1484.85, 80, "", 1920, {"inpaint": True}),
    # B: the collage. Backdrop: HBO's Becoming Warren Buffett interview close-up (his face near the middle, like the
    # reel's speech close-up); tiles: HD shots from the Drive clips
    "b_hbo": (f"{clips}/lifestories.mp4", 81.8, 58, LIFE, 1920, {}),
    "t_fans": (f"{clips}/lifestories.mp4", 244.7, 66, LIFE, 960, {}),
    "t_omaha": (f"{drive2}/untold.mp4", 1080.5, 66, "", 960, {}),
    "t_summit": (f"{drive2}/godfather.mp4", 1135.0, 66, "", 960, {}),
    "t_drive": (f"{clips}/lifestories.mp4", 260.4, 66, LIFE, 960, {}),
    "t_office": (f"{clips}/lifestories.mp4", 131.0, 66, LIFE, 960, {}),
    "t_lobby": (f"{clips}/lifestories.mp4", 255.5, 66, LIFE, 960, {}),
    "t_gates": (f"{clips}/funniest.mp4", 326.0, 66, "crop=958:560:160:0", 960, {}),
    "t_dq": (f"{clips}/cbs_sunday.mp4", 19.6, 66, CBS, 960, {}),
    "t_arch": (f"{clips}/lifestories.mp4", 66.1, 66, LIFE, 960, {}),
    "p_bull": (f"{clips}/cbs_sunday.mp4", 55.0, 40, CBS, 960, {}),
    "p_fortune": (f"{clips}/cbs_sunday.mp4", 414.5, 40, CBS, 960, {}),
    # C: the 2025 Berkshire meeting arena for "a man worth around": the crowd on its feet seen from behind and above,
    # facing the stage and its screens (the reel's atrium audience facing its screen); CNBC's two bugs removed
    "c_crowd": (f"{clips}/advisoranalyst.mp4", 100.6, 32, "", 1920, {"unbug": True, "sharpen": 0.5}),
    # D: the cash, graded like the reel's money run
    "d_sea": (f"{mixkit}/47005.mp4", 3.0, 8, "", 1920, {"grade": "teal", "vignette": 0.35}),
    "d_bands": (f"{mixkit}/46988.mp4", 8.0, 5, "", 1920, {"grade": "teal", "vignette": 0.35}),
    "d_pile": (f"{mixkit}/47517.mp4", 2.0, 14, "", 1920, {"grade": "teal", "vignette": 0.6}),
    "d_spread": (f"{mixkit}/18249.mp4", 3.3, 8, "", 1920, {"grade": "warm", "vignette": 0.3}),
    "d_franklin": (f"{mixkit}/18301.mp4", 8.1, 6, "", 1920, {"grade": "sepia", "vignette": 0.3}),
    "d_macro": (f"{mixkit}/18261.mp4", 0.8, 7, "", 1920, {"grade": "sepia", "vignette": 0.3}),
    "d_old1": (f"{mixkit}/5024.mp4", 9.6, 5, "", 1920, {"grade": "sepia", "vignette": 0.3}),
    "d_battered": (f"{mixkit}/5025.mp4", 2.0, 6, "", 1920, {"grade": "sepia", "vignette": 0.3}),
}

from grade_lib import grade  # noqa: E402


def fps_of(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip()
    a, b = r.split("/")
    return float(a) / float(b)


def size_of(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip()
    w, h = r.split(",")[:2]
    return int(w), int(h)


def frames(path, ss, n, vf, width):
    """n frames at 30 fps from ss, after vf, scaled to width (even height), as float32 BGR"""
    fr = fps_of(path)
    w, h = size_of(path)
    for part in vf.split(","):
        if part.startswith("crop="):
            w, h = [int(v) for v in part[5:].split(":")[:2]]
    oh = int(round(h * width / w / 2)) * 2
    chain = [c for c in [vf] if c]
    if abs(fr - 30) > 0.2 and abs(fr - 29.97) > 0.05:
        chain.append("minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1")
    else:
        chain.append("fps=30")
    chain.append(f"scale={width}:{oh}:flags=lanczos")
    dur = n / 30 + 0.5
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-t", f"{dur:.3f}", "-i", path, "-vf", ",".join(chain), "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True)
    raw = np.frombuffer(p.stdout, np.uint8)
    k = raw.size // (width * oh * 3)
    if k < n:
        sys.exit(f"{path}: got {k} of {n} frames")
    return raw[: n * width * oh * 3].reshape(n, oh, width, 3)


_mask = {}


def bloomberg_mask(path):
    """the watermark's letters, found on a close-up frame where they sit on his dark suit (they are a fixed overlay,
    so the same mask fits every shot of the interview), widened a little to take their soft edges"""
    if path in _mask:
        return _mask[path]
    cap = cv2.VideoCapture(path)
    cap.set(cv2.CAP_PROP_POS_MSEC, 1485.5 * 1000)
    ok, im = cap.read()
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
    m = np.zeros(g.shape, np.uint8)
    roi = (slice(950, 1055), slice(40, 430))
    m[roi] = (g[roi] > 95).astype(np.uint8) * 255
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
    _mask[path] = m
    ys, xs = np.nonzero(m)
    print(f"  watermark mask: {len(xs)} px, x {xs.min()}-{xs.max()}, y {ys.min()}-{ys.max()}")
    return m


def unbug_cnbc(img):
    """CNBC's two bugs on the arena shots (positions in the 852x478 source): LIVE, top left over the dark roof, is
    painted out; the meeting badge, bottom left over the crowd, is covered with the same rows from the right side of the
    frame, mirrored (people at the same distance), feathered into the picture outside the badge"""
    h, w = img.shape[:2]
    k = w / 852
    m = np.zeros((h, w), np.uint8)
    m[int(9 * k) : int(44 * k), int(9 * k) : int(86 * k)] = 255
    out = cv2.inpaint(np.ascontiguousarray(img), m, 9, cv2.INPAINT_TELEA)
    y0, x1, f = int(358 * k), int(171 * k), int(14 * k)
    off = int(150 * k)  # from a little in from the right edge, so the two bottom corners don't mirror each other
    src = out[y0:h, w - x1 - off : w - off][:, ::-1].astype(np.float32)
    a = (np.clip(np.arange(h - y0) / f, 0, 1)[:, None] * np.clip((x1 - 1 - np.arange(x1)) / f, 0, 1)[None, :])[..., None]
    out[y0:h, 0:x1] = np.clip(src * a + out[y0:h, 0:x1].astype(np.float32) * (1 - a), 0, 255).astype(np.uint8)
    return out


for name, (path, ss, n, vf, width, extra) in SEQS.items():
    if only and name not in only:
        continue
    fr = frames(path, ss, n, vf, width)
    d = os.path.join(OUT, name)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    m = None
    if extra.get("inpaint"):
        m = bloomberg_mask(path)
        if m.shape[1] != width:
            m = (cv2.resize(m, (width, fr.shape[1]), interpolation=cv2.INTER_AREA) > 40).astype(np.uint8) * 255
    if extra.get("grade"):
        L = fr[::max(1, n // 4)].astype(np.float32) @ np.array([0.114, 0.587, 0.299], np.float32)
        lo, hi = np.percentile(L, 1.5), np.percentile(L, 99.3)
    for i in range(n):
        img = fr[i]
        if m is not None:
            img = cv2.inpaint(np.ascontiguousarray(img), m, 7, cv2.INPAINT_TELEA)
        if extra.get("unbug"):
            img = unbug_cnbc(img)
        if extra.get("grade"):
            img = np.clip(grade(img.astype(np.float32), extra["grade"], lo, hi, extra.get("vignette", 0)), 0, 255).astype(np.uint8)
        if extra.get("sharpen"):
            b = cv2.GaussianBlur(img, (0, 0), 1.4)
            img = cv2.addWeighted(img, 1 + extra["sharpen"], b, -extra["sharpen"], 0)
        cv2.imwrite(os.path.join(d, f"f{i:03d}.jpg"), img, [cv2.IMWRITE_JPEG_QUALITY, 92 if width > 1000 else 88])
    print(f"{name:11s} {n:3d} frames {fr.shape[2]}x{fr.shape[1]} from {os.path.basename(path)} @ {ss}s")
