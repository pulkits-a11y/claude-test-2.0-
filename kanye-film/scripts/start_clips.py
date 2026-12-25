#!/usr/bin/env python3
"""The moving pictures of the film's start (version 8, on reel De4q8RtoL29): every one is a clip from the Kanye West Drive folder at its own speed and its own picture rate.
usage: python3 scripts/start_clips.py <kanye-edit/raw> [name ...]     -> assets/seq/<name>/NNN.webp and assets/img/img.json (with fps)
       names besides the clips: logos (the four marks on the white card, cut out of the Drive's own videos), plate (s_f without him, for the depth; after scripts/mattes.py s_f)
       and wall (the sunlit wall behind him in s_i and s_i2 turned down for his name; once, after scripts/mattes.py s_i s_i2)
A clip: name: (file, time, pictures, rate, crop x, y, width, height in parts of the source, output width, look). Rate "24d": 24 pictures stored at 30 a second, the repeats taken out."""
import cv2, fcntl, glob, json, os, shutil, subprocess, sys
import numpy as np
from concurrent.futures import ThreadPoolExecutor
RAW = sys.argv[1]; HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); IMG, SEQ = HERE + "/assets/img", HERE + "/assets/seq"; J = IMG + "/img.json"
path = lambda n: (glob.glob(f"{RAW}/{n}.*") or glob.glob(f"{RAW}/{n}*"))[0]
VMA, BBC, FAST, FORB, RISE, TRAG, INC, RAWV, X17, RUN = "vma_2009_taylor", "doc_how_built_yeezy", "fastcompany_uncut", "forbes_yeezy_process", "doc_rise_of_kanye", "doc_tragic_tale", "doc_incredible_story", "new_rawvision", "x17_free", "edit_runaway_lookatya"
CLIPS = {
    "s_a": (VMA, 13.17, 31, 30, .030, .010, .745, .915, 1920, "lamps"),                 # This is the most: he points
    "s_b": (VMA, 14.13, 28, 30, .400, .030, .450, .500, 1920, "lamps bw"),               # hated man: closer, black and white
    "s_c": (BBC, 311.60, 17, "24d", .155, .000, .650, .765, 1280, ""),             # in the music: the radio studio, in the white frame
    "s_d": (FAST, 21.00, 14, 24, .205, .000, .795, .795, 1920, "bw"),              # industry
    "s_e": (FAST, 21.50, 15, 24, .225, .015, .650, .650, 1920, ""),                #   the same, closer, in colour
    "s_i": (FORB, 118.40, 17, 24, .000, .000, 1.00, 1.00, 1500, ""),               # Kanye West: framed (its wall goes down afterwards: wall)
    "s_i2": (FORB, 119.025, 20, 24, .100, .020, .740, .740, 1920, ""),              #   the same, closer
    "s_f": (RISE, 635.55, 26, 24, .000, .000, 1.00, 1.00, 1920, ""),               # A college dropout
    "s_t1": (FORB, 135.40, 7, 24, .420, .020, .420, .747, 520, ""), "s_t2": (FORB, 129.00, 7, 24, .200, .000, .560, .996, 520, ""), "s_t3": (FORB, 462.10, 7, 24, .310, .000, .560, .996, 520, ""), "s_t4": (FORB, 494.70, 7, 24, .300, .060, .500, .889, 520, ""),
    "s_t5": (FORB, 109.45, 46, 24, .340, .000, .520, .970, 640, ""), "s_mus": (TRAG, 80.60, 21, 25, .285, .030, .500, .930, 640, "lift"), "s_fas": (INC, 46.50, 38, 60, .240, .070, .490, .915, 640, "lift"),      # the card: who built a $2 billion empire, music, fashion
    "s_j": (RAWV, 9.375, 19, 24, 0, 0, 1, 1, 1920, ""), "s_k": (RAWV, 11.10, 11, 24, 0, 0, 1, 1, 1920, "dim"), "s_l": (RAWV, 8.070, 30, 24, 0, 0, 1, 1, 1920, ""),      # stadiums, packed, worldwide
    "s_h": (X17, 83.93, 47, 30, .160, .000, .750, 1.00, 1440, "dusk"),                 # until 2022: he walks through the arch into his empty office
    "s_m": (RUN, 125.20, 17, "24d", .095, .040, .810, .910, 1920, ""), "s_n": (RUN, 129.50, 16, "24d", .095, .220, .500, .5625, 1920, ""),      # when he lost / all of it
}


def look(a, g, i=0):
    f = a.astype(np.float32) / 255; L = np.maximum(f @ np.float32([.11, .59, .30]), 1e-3); S = lambda p, q, v: np.clip((v - p) / (q - p), 0, 1) ** 2 * (3 - 2 * np.clip((v - p) / (q - p), 0, 1)); press = lambda k, m: f * (np.where(L < k, L, k + (L - k) * m) / L)[..., None]      # brights above k come down to m of their height
    if g.startswith("lamps"):      # the lit windows behind the words go down to a deep blue, so that white type reads on them; he himself is not touched
        h, w = L.shape; X, Y = np.meshgrid(np.arange(w) / w, np.arange(h) / h); e = .60 + .003 * i if g == "lamps" else .30; W_ = ((1 - S(e, e + .06, X)) * (1 - S(.64, .72, Y) if g == "lamps" else 1))[..., None].astype(np.float32)
        q = press(.10, .24) * (1 + S(.2, .8, L)[..., None] * np.float32([.42, .02, -.18])); return look(np.clip((f * (1 - W_) + q * W_) * 255, 0, 255).astype(np.uint8), g[6:])
    if g == "dusk": q = press(.34, .52) * .80; m = q @ np.float32([.11, .59, .30]); return np.clip((q * .62 + m[..., None] * .38) * np.float32([1.10, 1.0, .93]) * 255, 0, 255).astype(np.uint8)
    if g == "dim": return np.clip(press(.45, .60) * 225, 0, 255).astype(np.uint8)
    if g == "bw": x = a.astype(np.float32) / 255; l = np.clip((x @ np.float32([.16, .54, .30]) - .015) * 1.16, 0, 1); l = l * .93 + .07 * l * l * (3 - 2 * l); return cv2.cvtColor((l * 255).astype(np.uint8), cv2.COLOR_GRAY2BGR)
    if g == "lift": return (np.clip(a.astype(np.float32) / 255 * 1.30, 0, 1) ** .84 * 255).astype(np.uint8)
    return a


def clip(name):
    n, t, k, r, x, y, w, h, ow, g = CLIPS[name]; f = path(n); W, H = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip().split(",")[:2])
    X, Y, cw, ch = [int(round(v)) // 2 * 2 for v in (x * W, y * H, w * W, h * H)]; ch = min(ch, H - Y); oh = int(round(ow * ch / cw / 2)) * 2; m = k if r != "24d" else int(k * 1.3) + 6
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", f, "-an", "-vsync", "passthrough", "-vf", f"crop={cw}:{ch}:{X}:{Y},scale={ow}:{oh}:flags=lanczos+accurate_rnd", "-frames:v", str(m), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout; A = list(np.frombuffer(b, np.uint8).reshape(-1, oh, ow, 3))
    s = [cv2.resize(cv2.cvtColor(a, 6), (320, 180), interpolation=cv2.INTER_AREA).astype(np.float32) for a in A]; d = [9.] + [float(np.abs(p - q).mean()) for p, q in zip(s[1:], s)]
    if r == "24d": med = np.median(d[1:]); A = [a for a, v in zip(A, d) if v > max(.10, .22 * med)]
    cut = [i for i, v in enumerate(d[1:len(A)], 1) if v > 7 * np.median(d[1:]) + 8]; D = f"{SEQ}/{name}"; shutil.rmtree(D, ignore_errors=True); os.makedirs(D)
    for i in range(k):
        a = look(A[min(i, len(A) - 1)], g, i)
        if ow / cw > 1.3: a = np.clip(a + .45 * (a.astype(np.float32) - cv2.GaussianBlur(a, (0, 0), 2.2)), 0, 255).astype(np.uint8)      # enlarged ones get their edges back
        cv2.imwrite(f"{D}/{i:03d}.webp", a, [cv2.IMWRITE_WEBP_QUALITY, 88 if ow > 700 else 85])
    return "seq_" + name, dict(n=k, w=ow, h=oh, fps=24 if r == "24d" else r), f"{name} {min(len(A), k)}/{k} {ow}x{oh} x{ow / cw:.2f}" + (f" CUT {cut}" if cut else "")


def logos():
    """adidas, Nike, YZY Gap and Roc-A-Fella as they stand in the documentaries, on nothing"""
    def frame(n, t): return cv2.imdecode(np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", path(n), "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True, check=True).stdout, np.uint8), 1).astype(np.float32) / 255
    def save(name, bgr, a):
        ys, xs = np.where(a > .5); y0, y1, x0, x1 = max(0, ys.min() - 6), ys.max() + 7, max(0, xs.min() - 6), xs.max() + 7; o = np.dstack([bgr, a])[y0:y1, x0:x1]; w = 420; o = cv2.resize(o, (w, round(o.shape[0] * w / o.shape[1])), interpolation=cv2.INTER_AREA)
        cv2.imwrite(f"{IMG}/{name}.webp", (o * 255 + .5).clip(0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 95]); return name, dict(w=o.shape[1], h=o.shape[0]), f"{name} {o.shape[1]}x{o.shape[0]}"
    def parts(a, ok):      # only the pieces of ink that belong to the mark
        n, L, st, _ = cv2.connectedComponentsWithStats((a > .4).astype(np.uint8), 8); m = np.isin(L, [i for i in range(1, n) if ok(*st[i])]).astype(np.float32); return a * cv2.dilate(m, np.ones((5, 5)))
    F, ST = "doc_kanye_fashion", lambda v, a, b: np.clip((v - a) / (b - a), 0, 1); R = []
    f = frame(F, 205.5); H, W = f.shape[:2]; a = parts(1 - ST(f.mean(2), .15, .85), lambda x, y, w, h, n: x > .08 * W and n > 60); R.append(save("logo_adidas", np.full_like(f, .07), a))
    f = frame(F, 80.5); a = parts(ST(f[..., 1], .15, .85), lambda x, y, w, h, n: n > 1500); R.append(save("logo_nike", np.full_like(f, 1) * np.float32([.05, .05, .82]), a))
    f = frame(F, 2391.5); d = ST(np.abs(f - 1).max(2), .1, .5); m = np.zeros((H + 2, W + 2), np.uint8); q = (d > .5).astype(np.uint8); cv2.floodFill(q, m, (3, 3), 2); a = cv2.GaussianBlur((q != 2).astype(np.float32), (0, 0), .8); R.append(save("logo_yzy", f, a))
    f = frame(INC, 208.4); g = f[165:915, 711:1211]; a = 1 - ST(g.mean(2), .16, .42); a[:3] = a[-3:] = 0; a[:, :3] = a[:, -3:] = 0; R.append(save("logo_roc", np.full_like(g, .06), a))
    return R


def wall():
    """the sunlit wall beside him goes down for his name; he himself, cut out by scripts/mattes.py, is not touched"""
    for name in ("s_i", "s_i2"):
        for i in range(CLIPS[name][2]):
            p, a = f"{SEQ}/{name}/{i:03d}.webp", cv2.imread(f"{SEQ}/{name}_a/{i:03d}.webp", cv2.IMREAD_UNCHANGED)[..., 3].astype(np.float32) / 255; f = cv2.imread(p).astype(np.float32) / 255; L = np.maximum(f @ np.float32([.11, .59, .30]), 1e-3); him = cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3))), (0, 0), 1.0)[..., None]
            q = f * (np.where(L < .24, L, .24 + (L - .24) * .27) / L)[..., None]; cv2.imwrite(p, np.clip((f * him + q * (1 - him)) * 255, 0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 88])
    return [("seq_s_i", json.load(open(J))["seq_s_i"], "the wall behind his name turned down")]


def plate():
    """s_f with him taken out of it: when he slides over the wall in front of the line of type, the strip he uncovers is wall"""
    n = CLIPS["s_f"][2]; F = [cv2.imread(f"{SEQ}/s_f/{i:03d}.webp") for i in range(n)]; A = [cv2.imread(f"{SEQ}/s_f_a/{i:03d}.webp", cv2.IMREAD_UNCHANGED)[..., 3] for i in range(n)]; D = [cv2.dilate((a > 12).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (53, 53))) for a in A]
    S = np.stack([np.where(d[..., None] > 0, np.nan, f) for f, d in zip(F, D)]).astype(np.float32); import warnings; warnings.simplefilter("ignore"); P = np.nanmedian(S, 0); hole = np.isnan(P[..., 0]).astype(np.uint8); P = np.nan_to_num(P).astype(np.uint8)
    q = cv2.resize(P, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); h = cv2.dilate(cv2.resize(hole, (q.shape[1], q.shape[0]), interpolation=cv2.INTER_NEAREST), np.ones((3, 3), np.uint8)); q = cv2.inpaint(q, h, 9, cv2.INPAINT_TELEA); q = cv2.resize(cv2.GaussianBlur(q, (0, 0), 1.2), (P.shape[1], P.shape[0]), interpolation=cv2.INTER_CUBIC)
    m = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 5)[..., None]; P = np.where(hole[..., None] > 0, q, P) * (1 - m) + q * m; O = f"{SEQ}/s_f_b"; shutil.rmtree(O, ignore_errors=True); os.makedirs(O)
    for i, (f, d) in enumerate(zip(F, D)): m = cv2.GaussianBlur(d.astype(np.float32), (0, 0), 4)[..., None]; cv2.imwrite(f"{O}/{i:03d}.webp", (f * (1 - m) + P * m).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 85])
    return [("seq_s_f_b", dict(n=n, w=F[0].shape[1], h=F[0].shape[0], fps=24), f"s_f_b {n} without him")]


if __name__ == "__main__":
    todo = sys.argv[2:] or [*CLIPS, "logos"]; R = []
    if "logos" in todo: todo.remove("logos"); R += logos()
    if "plate" in todo: todo.remove("plate"); R += plate()
    if "wall" in todo: todo.remove("wall"); R += wall()
    with ThreadPoolExecutor(4) as ex: R += list(ex.map(clip, todo))
    with open(J + ".lock", "w") as L: fcntl.flock(L, fcntl.LOCK_EX); M = json.load(open(J)); M.update({a: b for a, b, _ in R}); M = {k: v for k, v in M.items() if k not in ("seq_s_f", "seq_s_i_a", "seq_s_i2_a") and os.path.exists(f"{SEQ}/{k[4:]}" if k.startswith("seq_") else f"{IMG}/{k}.webp")}; json.dump(M, open(J, "w"), indent=0, sort_keys=True)
    os.path.exists(J + ".lock") and os.remove(J + ".lock"); print("\n".join(c for _, _, c in R))
