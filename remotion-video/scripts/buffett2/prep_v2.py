"""BuffettV2 footage: cut, crop and grade every shot into a JPEG sequence (public/buffett2/seq/<shot>/f000.jpg ...).
The reel's look, measured off its frames: black-and-white footage mapped onto a warm cream duotone with crushed blacks
(Y 10 -> 6,6,6 ... 230 -> 233,228,216), soft optics, and the archive montage cross-processed per channel
(yellow-green highlights, blue pulled down in the highlights, magenta shadows) with a red/blue fringe.
One sequence frame per composition frame, sampled from the source in real time at its own rate (a 24 fps source keeps
its 24p cadence inside the 30 fps edit, like the reel).
usage (from remotion-video/): python3 -I scripts/buffett2/prep_v2.py <clips dir> <drive dir> [--only a,b] [--preview out.jpg]
"""
import os, sys, subprocess, argparse
import numpy as np, cv2

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "public/buffett2/seq")
FPS = 30

CBS = "delogo=x=985:y=598:w=92:h=96"
HBO = "delogo=x=1108:y=622:w=154:h=74"

# name: source, start (s), frames, square crop (x, y, side) in source px, size out, source filter, tone, grade
#   tone: ev (stops), black/white points (0..1 of the source luma), gamma, contrast (s-curve mix), blur (px at 1080)
#         ceil: the brightest output (0..1), for high-key shots whose whites sit below the cream (the reel's hand ~217)
SHOTS = {
    # 25-29: night, Buffett walking out to his jet (the reel's shuttle on the pad at night)
    "jet": dict(src="cbs_sunday", t=427.0, n=5, crop=(556, 0, 720), size=1200, vf=CBS, ev=-0.5, black=0.07, white=0.85, gamma=1.6, contrast=0.4, blur=1.4),
    # 30-31: a blown-out frame (the reel's overexposed launch close-up): Buffett at the Summit podium, burnt out
    "blowout": dict(src="godfather", t=1136.4, n=2, crop=(450, 0, 900), size=1200, ev=1.5, black=0.0, white=1.0, gamma=0.9, contrast=0.25, blur=2.0),
    # 32-38: Buffett walking down the office corridor toward the camera
    "corridor": dict(src="lifestories", t=40.0, n=7, crop=(480, 0, 900), size=1200, ev=-0.45, black=0.05, white=0.8, gamma=1.75, contrast=0.5, blur=1.3),
    # 39-44: waving from the Summit stage over the crowd's raised hands, the backdrop lit like the reel's sky
    # (a blue-filter black-and-white mix makes the blue screen bright; the lower half graded down to the dark crowd)
    "stage": dict(src="godfather", t=1139.15, n=6, crop=(600, 0, 1080), size=1200, mix=(0.05, 0.25, 0.7), grad=(0.3, 0.56, 0.16), ev=0.35, black=0.08, white=0.92, gamma=1.05, contrast=0.4, blur=1.4),
    # 45-88: the close-up inside the circle (the reel's Earth)
    "circle": dict(src="rubenstein", t=1238.0, n=44, crop=(340, 0, 1020), size=1200, ev=0.0, black=0.04, white=0.92, gamma=1.1, contrast=0.35, blur=1.2),
    # 95-98: the whip into the office (synthesised from this frame, see whip())
    "whipsrc": dict(src="hbo_becoming", t=16.3, n=1, crop=(60, 0, 720), size=1200, vf=HBO, ev=0.3, black=0.04, white=0.9, gamma=1.0, contrast=0.4, blur=1.0),
    # 100-104: from behind, Buffett walking up to the Berkshire Hathaway sign (the reel's figure at the window)
    "behind": dict(src="hbo_becoming", t=16.25, n=5, crop=(60, 0, 720), size=1200, vf=HBO, ev=-0.1, black=0.06, white=0.9, gamma=1.3, contrast=0.5, blur=1.2),
    # 105-114: his hands turning the newspaper, high key (the reel's hand writing); every Life Stories crop stays above
    # its two-line caption (source y >= 926)
    "hands": dict(src="lifestories", t=20.75, n=10, crop=(0, 0, 905), size=1200, ev=1.0, black=0.03, white=1.15, gamma=0.6, contrast=0.05, ceil=0.86, blur=1.6),
    # 130-136: at his desk, as wide as the source goes above its caption, in a pool of light (the reel's desk from above)
    "deskwide": dict(src="lifestories", t=131.0, n=7, crop=(250, 0, 912), size=1200, ev=0.25, black=0.05, white=0.82, gamma=1.3, contrast=0.55, blur=1.3),
    # 139-173: closer on the desk, then the same shot small inside the corner marks
    "desk": dict(src="lifestories", t=132.3, n=35, crop=(400, 30, 860), size=1200, ev=0.3, black=0.06, white=0.8, gamma=1.3, contrast=0.55, blur=1.2),
    # 174-193: the archive, cross-processed (the reel's filmed newspapers and archive film); a_sign is the old Berkshire
    # Hathaway mill's rooftop sign, its big letters cut by the top edge like the reel's headlines
    "a_cert": dict(src="cbs_sunday", t=64.3, n=4, crop=(100, 0, 720), size=1200, vf=CBS, grade="xp", ev=0.1, black=0.02, white=0.97, gamma=1.0, contrast=0.3, blur=1.4),
    "a_floor": dict(src="untold", t=289.0, n=4, crop=(420, 0, 1080), size=1200, grade="xp", desat=0.35, ev=0.15, black=0.03, white=0.95, gamma=1.0, contrast=0.35, blur=1.6),
    "a_sign": dict(src="godfather", t=20.0, n=4, crop=(200, 0, 800), size=1200, grade="xp", ev=0.0, black=0.04, white=0.95, gamma=1.0, contrast=0.3, blur=1.6),
    "a_vhs": dict(src="godfather", t=697.0, n=8, crop=(40, 0, 960), size=1200, grade="xp", desat=0.85, ev=0.15, black=0.04, white=0.95, gamma=1.0, contrast=0.35, blur=1.8),
}

# the reel's black-and-white mapping (input luma -> its warm duotone), measured on its frames
DUO = np.array([[0, 3, 3, 3], [10, 6, 6, 6], [40, 40, 40, 39], [80, 81, 80, 77], [120, 123, 120, 114], [160, 165, 161, 150],
                [200, 205, 200, 187], [230, 233, 228, 216], [255, 250, 243, 230]], np.float32)
# its archive cross-process, per channel (measured as luma -> RGB on its B&W/colour pair of the same newspaper)
XP = {
    "r": [[0, 3], [10, 12], [40, 43], [80, 86], [120, 128], [160, 166], [200, 200], [230, 227], [255, 244]],
    "g": [[0, 3], [10, 9], [40, 37], [80, 78], [120, 122], [160, 166], [200, 209], [230, 232], [255, 246]],
    "b": [[0, 3], [10, 8], [40, 40], [80, 76], [120, 98], [160, 115], [200, 150], [230, 182], [255, 200]],
}


def lut(points):
    p = np.array(points, np.float32)
    return np.interp(np.arange(256), p[:, 0], p[:, 1]).astype(np.float32)


DUO_LUT = np.stack([lut(DUO[:, [0, k]]) for k in (1, 2, 3)], 1)  # 256 x 3 (RGB)
XP_LUT = [lut(XP[c]) for c in "rgb"]


def frames(clips, drive, s):
    """the shot's source frames, one per composition frame (nearest source frame in real time)"""
    src = os.path.join(clips, s["src"] + ".mp4")
    if not os.path.exists(src):
        src = os.path.join(drive, s["src"] + ".mp4")
    rate = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", src], capture_output=True, text=True, check=True).stdout.strip()
    num, den = map(float, rate.split("/"))
    fps = num / den
    x, y, side = s["crop"]
    vf = ",".join(v for v in (s.get("vf"), f"crop={side}:{side}:{x}:{y}", f"scale={s['size']}:{s['size']}:flags=lanczos") if v)
    dur = s["n"] / FPS + 2 / fps
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{s['t']:.3f}", "-i", src, "-t", f"{dur:.3f}", "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    S = s["size"]
    clip = np.frombuffer(raw, np.uint8).reshape(-1, S, S, 3)
    idx = [min(len(clip) - 1, int(round(k / FPS * fps))) for k in range(s["n"])]
    return [clip[i] for i in idx]


def tone(y, s):
    """exposure, black/white points, gamma and an s-curve on 0..1 luma"""
    y = y * 2 ** s["ev"]
    y = np.clip((y - s["black"]) / (s["white"] - s["black"]), 0, 1) ** s["gamma"]
    sm = y * y * (3 - 2 * y)
    return (y + (sm - y) * s["contrast"]) * s.get("ceil", 1.0)


def grade(rgb, s):
    f = rgb.astype(np.float32) / 255
    if s["blur"] > 0:
        f = cv2.GaussianBlur(f, (0, 0), s["blur"])
    if s.get("desat"):
        g = f.mean(-1, keepdims=True)
        f = g + (f - g) * (1 - s["desat"])
    if s.get("grade") == "xp":
        # colour kept, each channel through the tone and its cross-process curve, then a red/blue fringe
        out = np.empty_like(f)
        for k in range(3):
            v = np.clip(tone(f[..., k], s) * 255, 0, 255)
            out[..., k] = np.interp(v, np.arange(256), XP_LUT[k])
        shift = 3
        out[..., 0] = np.roll(out[..., 0], shift, 1)
        out[..., 2] = np.roll(out[..., 2], -shift, 1)
        return np.clip(out, 0, 255).astype(np.uint8)
    mr, mg, mb = s.get("mix", (0.2126, 0.7152, 0.0722))
    yl = mr * f[..., 0] + mg * f[..., 1] + mb * f[..., 2]
    y = tone(yl, s)
    if s.get("grad"):
        # graduated: full above y0, falling to `low` below y1 (the reel's bright sky over a dark crowd)
        y0, y1, low = s["grad"]
        r = np.clip((np.linspace(0, 1, y.shape[0]) - y0) / (y1 - y0), 0, 1)
        r = r * r * (3 - 2 * r)
        y = y * (1 - (1 - low) * r)[:, None]
    v = np.clip(y * 255, 0, 255)
    out = np.stack([np.interp(v, np.arange(256), DUO_LUT[:, k]) for k in range(3)], -1)
    return np.clip(out, 0, 255).astype(np.uint8)


def whip(src_rgb):
    """the reel's whip into the next shot: two frames burnt out to cream, then two frames of hard horizontal smear
    (a fast pan: a long box blur along x that keeps the frame's big light and dark masses, faint broad bands across it)"""
    f = src_rgb.astype(np.float32)
    S = f.shape[1]
    smear = cv2.blur(f, (int(S * 0.34), 1), borderType=cv2.BORDER_REFLECT)
    rows = cv2.GaussianBlur(np.random.default_rng(3).normal(0, 1, (S, 1)).astype(np.float32), (0, 0), 16)
    rows /= np.abs(rows).max() + 1e-6
    smear = np.clip(smear * (1 + 0.1 * rows[:, :, None]), 0, 255)
    burnt = 255 - (255 - smear) * 0.08  # +3.6 stops: almost flat cream, the bars barely there
    toned = np.clip((smear - 28) * 1.4, 0, 255)
    return [burnt, burnt, toned, toned]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clips")
    ap.add_argument("drive")
    ap.add_argument("--only", default="")
    ap.add_argument("--preview", default="")
    a = ap.parse_args()
    names = [n for n in SHOTS if not a.only or n in a.only.split(",")]
    thumbs = []
    for name in names:
        s = SHOTS[name]
        fr = [grade(x, s) for x in frames(a.clips, a.drive, s)]
        if name == "whipsrc":
            seq, fr = "whip", [np.clip(w, 0, 255).astype(np.uint8) for w in whip(fr[0])]
            # the burnt frames go back through the duotone so they sit on the reel's cream, not white
            for i in range(len(fr)):
                yl = fr[i].astype(np.float32).mean(-1)
                fr[i] = np.clip(np.stack([np.interp(yl, np.arange(256), DUO_LUT[:, k]) for k in range(3)], -1), 0, 255).astype(np.uint8)
        else:
            seq = name
        d = os.path.join(OUT, seq)
        os.makedirs(d, exist_ok=True)
        for old in os.listdir(d):
            os.remove(os.path.join(d, old))
        for i, im in enumerate(fr):
            cv2.imwrite(os.path.join(d, f"f{i:03d}.jpg"), cv2.cvtColor(im, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
        print(seq, len(fr), "frames", flush=True)
        if a.preview:
            for i in sorted({0, len(fr) // 2, len(fr) - 1}):
                t = cv2.resize(fr[i], (300, 300), interpolation=cv2.INTER_AREA)
                cv2.putText(t, f"{seq} {i}", (6, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 60, 60), 1)
                thumbs.append(t)
    if a.preview and thumbs:
        cols = 6
        rows = (len(thumbs) + cols - 1) // cols
        sheet = np.zeros((rows * 300, cols * 300, 3), np.uint8)
        for k, t in enumerate(thumbs):
            sheet[(k // cols) * 300:(k // cols + 1) * 300, (k % cols) * 300:(k % cols + 1) * 300] = t
        cv2.imwrite(a.preview, cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])


if __name__ == "__main__":
    main()
