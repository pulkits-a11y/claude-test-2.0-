"""BuffettFlow footage: the board's moving pictures as JPEG sequences (public/buffett_flow/seq/<card>/f000.jpg ...),
graded like BuffettV2 (prep_v2's warm duotone, and its cross-process for the archive), plus the board's surface
(public/buffett_flow/board.jpg).
Every card is cut from one continuous shot (no cut inside; checked with ffmpeg's scene score), one sequence frame per
composition frame, sampled from the source in real time at its own rate. The face is stabilised on the eyes (template
tracking, 90% of the head's movement taken out) so the opening close-up on one eye holds still while he talks.
usage (from remotion-video/): python3 -I scripts/buffett2/prep_flow.py <clips dir> <drive dir> [--only a,b] [--preview out.jpg] [--board]
"""
import os, sys, subprocess, argparse
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)  # -I leaves the script's own folder off the path
from prep_v2 import CBS, HBO, grade  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "public/buffett_flow")
FPS = 30

# name: source, start (s), frames, crop (x, y, w, h) in source px, out (w, h), source filter, tone and grade (prep_v2)
#   track: the template box (x, y, w, h) followed through the shot; stab: how much of its movement is taken out
CARDS = {
    # the open: Buffett in close-up (Rubenstein interview), one eye filling the frame, then the face in its disc
    "face": dict(src="rubenstein", t=653.0, n=60, crop=(320, 0, 880, 880), out=(1400, 1400), track=(620, 300, 360, 170), stab=0.9,
                 ev=0.0, black=0.04, white=0.92, gamma=1.1, contrast=0.35, blur=0.9, q=86),
    # walking down the office corridor toward the camera (above Life Stories' caption, source y < 926)
    "corridor": dict(src="lifestories", t=40.0, n=48, crop=(330, 0, 1200, 900), out=(640, 480), ev=0.1, black=0.04, white=0.72, gamma=1.3, contrast=0.45, blur=1.0),
    # waving from the stage over the crowd's raised hands, the screen behind him lit (blue-filter mix, graduated down)
    "stage": dict(src="godfather", t=1138.85, n=58, crop=(300, 0, 1440, 1080), out=(1000, 750), mix=(0.05, 0.25, 0.7), grad=(0.3, 0.56, 0.16),
                  ev=0.35, black=0.08, white=0.92, gamma=1.05, contrast=0.4, blur=1.2),
    # his hands turning the newspaper, high key
    "hands": dict(src="lifestories", t=20.6, n=66, crop=(0, 0, 1200, 900), out=(760, 570), ev=1.0, black=0.03, white=1.15, gamma=0.6, contrast=0.05, ceil=0.86, blur=1.3),
    # reading at his desk in a pool of light
    "desk": dict(src="lifestories", t=132.0, n=56, crop=(250, 0, 1216, 912), out=(720, 540), ev=0.3, black=0.06, white=0.8, gamma=1.3, contrast=0.55, blur=1.0),
    # from behind, walking up to the Berkshire Hathaway sign (HBO's Becoming Warren Buffett)
    "behind": dict(src="hbo_becoming", t=15.6, n=42, crop=(60, 0, 720, 720), out=(800, 800), vf=HBO, ev=-0.1, black=0.06, white=0.9, gamma=1.3, contrast=0.5, blur=1.0),
    # the archive, cross-processed
    "a_cert": dict(src="cbs_sunday", t=64.3, n=40, crop=(40, 0, 960, 720), out=(700, 525), vf=CBS, grade="xp", ev=0.1, black=0.02, white=0.97, gamma=1.0, contrast=0.3, blur=1.2),
    "a_floor": dict(src="untold", t=289.0, n=40, crop=(240, 0, 1440, 1080), out=(700, 525), grade="xp", desat=0.35, ev=0.15, black=0.03, white=0.95, gamma=1.0, contrast=0.35, blur=1.3),
    "a_sign": dict(src="godfather", t=20.0, n=40, crop=(100, 0, 1200, 900), out=(720, 540), grade="xp", ev=0.0, black=0.04, white=0.95, gamma=1.0, contrast=0.3, blur=1.3),
    "a_vhs": dict(src="godfather", t=696.55, n=36, crop=(0, 0, 1280, 960), out=(700, 525), grade="xp", desat=0.85, ev=0.15, black=0.04, white=0.95, gamma=1.0, contrast=0.35, blur=1.5),
    # night, walking out to his jet
    "jet": dict(src="cbs_sunday", t=427.0, n=40, crop=(436, 0, 960, 720), out=(640, 480), vf=CBS, ev=0.0, black=0.05, white=0.78, gamma=1.3, contrast=0.4, blur=1.2),
}


def source(clips, drive, name):
    for d in (clips, drive):
        p = os.path.join(d, name + ".mp4")
        if os.path.exists(p):
            return p
    sys.exit(f"missing source {name}.mp4")


def probe(src):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-of", "csv=p=0", src], capture_output=True, text=True, check=True).stdout.strip()
    w, h, rate = out.split(",")
    num, den = map(float, rate.split("/"))
    return int(w), int(h), num / den


def frames(clips, drive, s):
    src = source(clips, drive, s["src"])
    w, h, fps = probe(src)
    dur = s["n"] / FPS + 2 / fps
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{s['t']:.3f}", "-i", src, "-t", f"{dur:.3f}"]
    if s.get("vf"):
        cmd += ["-vf", s["vf"]]
    raw = subprocess.run(cmd + ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    clip = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    idx = [min(len(clip) - 1, int(round(k / FPS * fps))) for k in range(s["n"])]
    x, y, cw, ch = s["crop"]
    ow, oh = s["out"]
    if not s.get("track"):
        interp = cv2.INTER_AREA if cw > ow else cv2.INTER_LANCZOS4
        return [cv2.resize(clip[i][y : y + ch, x : x + cw], (ow, oh), interpolation=interp) for i in idx], None
    # follow the template (both eyes and the bridge of the glasses) and take most of its movement out
    tx, ty, tw, th = s["track"]
    gray = lambda im: cv2.cvtColor(im, cv2.COLOR_RGB2GRAY)
    tpl = gray(clip[idx[0]])[ty : ty + th, tx : tx + tw]
    m = 90
    offs = []
    for i in idx:
        win = gray(clip[i])[ty - m : ty + th + m, tx - m : tx + tw + m]
        res = cv2.matchTemplate(win, tpl, cv2.TM_CCOEFF_NORMED)
        _, score, _, loc = cv2.minMaxLoc(res)
        offs.append((loc[0] - m, loc[1] - m, score))
    o = np.array(offs, np.float64)
    k = np.array([1, 2, 3, 2, 1], np.float64)
    k /= k.sum()
    sm = np.stack([np.convolve(np.pad(o[:, c], 2, mode="edge"), k, mode="valid") for c in range(2)], 1) * s["stab"]
    sx, sy = cw / ow, ch / oh
    out = []
    for n, i in enumerate(idx):
        dx, dy = sm[n]
        M = np.array([[1 / sx, 0, -(x + dx) / sx], [0, 1 / sy, -(y + dy) / sy]], np.float64)
        out.append(cv2.warpAffine(clip[i], M, (ow, oh), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT))
    return out, o


def board(path, size=2400):
    """the board: very dark warm grey with the fibres of a paper scan (high-pass) and a broad, faint mottling"""
    paper = cv2.imread(os.path.join(ROOT, "public/palmer/tex/paper.jpg"), cv2.IMREAD_GRAYSCALE).astype(np.float32)
    tall = np.concatenate([paper, paper[::-1]], 0)  # mirrored, so the square has no seam
    side = min(tall.shape[:2])
    sq = cv2.resize(tall[:side, :side], (size, size), interpolation=cv2.INTER_AREA)
    hp = sq - cv2.GaussianBlur(sq, (0, 0), 18)
    hp /= hp.std() + 1e-6
    rng = np.random.default_rng(11)
    mott = cv2.GaussianBlur(rng.standard_normal((size, size)).astype(np.float32), (0, 0), 140)
    mott /= np.abs(mott).max() + 1e-6
    lum = 13.0 + 2.2 * hp + 3.5 * mott
    rgb = np.stack([lum * 1.0, lum * 0.975, lum * 0.93], -1)
    cv2.imwrite(path, cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
    print("board", path, flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clips")
    ap.add_argument("drive")
    ap.add_argument("--only", default="")
    ap.add_argument("--preview", default="")
    ap.add_argument("--board", action="store_true")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    if a.board:
        board(os.path.join(OUT, "board.jpg"))
    names = [n for n in CARDS if not a.only or n in a.only.split(",")]
    thumbs = []
    for name in names:
        s = CARDS[name]
        raw, track = frames(a.clips, a.drive, s)
        fr = [grade(x, s) for x in raw]
        d = os.path.join(OUT, "seq", name)
        os.makedirs(d, exist_ok=True)
        for old in os.listdir(d):
            os.remove(os.path.join(d, old))
        for i, im in enumerate(fr):
            cv2.imwrite(os.path.join(d, f"f{i:03d}.jpg"), cv2.cvtColor(im, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, s.get("q", 84)])
        msg = f"{name} {len(fr)} frames {s['out'][0]}x{s['out'][1]}"
        if track is not None:
            msg += f", tracked: shift x {track[:, 0].min():.0f}..{track[:, 0].max():.0f}, y {track[:, 1].min():.0f}..{track[:, 1].max():.0f}, worst match {track[:, 2].min():.2f}"
        print(msg, flush=True)
        if a.preview:
            for i in sorted({0, len(fr) // 2, len(fr) - 1}):
                t = cv2.resize(fr[i], (320, int(round(320 * fr[i].shape[0] / fr[i].shape[1]))), interpolation=cv2.INTER_AREA)
                cell = np.zeros((320, 320, 3), np.uint8)
                cell[: t.shape[0]] = t[:320]
                cv2.putText(cell, f"{name} {i}", (6, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 60, 60), 1)
                thumbs.append(cell)
    if a.preview and thumbs:
        cols = 6
        rows = (len(thumbs) + cols - 1) // cols
        sheet = np.zeros((rows * 320, cols * 320, 3), np.uint8)
        for k, t in enumerate(thumbs):
            sheet[(k // cols) * 320 : (k // cols + 1) * 320, (k % cols) * 320 : (k % cols + 1) * 320] = t
        cv2.imwrite(a.preview, cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])


if __name__ == "__main__":
    main()
