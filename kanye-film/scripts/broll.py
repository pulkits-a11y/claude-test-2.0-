#!/usr/bin/env python3
"""The moving pictures of version 7: every shot is a clip from the Kanye West Drive folder at its own speed, logos and captions cropped out.
usage: python3 scripts/broll.py <kanye-edit/raw> [group ...]     -> assets/seq/<name>/NNN.webp and assets/img/img.json
A shot: name, clip, time, pictures, size, crop (x, y, w of the picture, in parts of it; the height follows the size), grade."""
import cv2, fcntl, glob, json, os, shutil, subprocess, sys
import numpy as np
from concurrent.futures import ThreadPoolExecutor
RAW = sys.argv[1]; HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); IMG, SEQ = HERE + "/assets/img", HERE + "/assets/seq"; J = IMG + "/img.json"
path = lambda n: (glob.glob(f"{RAW}/{n}.*") or glob.glob(f"{RAW}/{n}*"))[0]
sec = lambda t: float(t) if isinstance(t, (int, float)) else sum(float(x) * 60 ** i for i, x in enumerate(reversed(t.split(":"))))
F, H, C, T, S = (1920, 1080), (960, 540), (900, 1000), (480, 372), (1200, 640)      # full frame, half, card, turning tile, the square of the wall
TV, CW = (1200, 850), (1600, 1000); FULL = (0, 0, 1)
RISE, INC, FASH, WIRE, JEEN, RUN, RAWV = "doc_rise_of_kanye", "doc_incredible_story", "doc_kanye_fashion", "through_the_wire_b", "jeenyuhs", "edit_runaway_lookatya", "new_rawvision"
SHOTS = {
    # ---- 24 pictures a second
    "bg": (24, [("bg", RAWV, 8.93, 40, F, FULL, "bw")]),
    "card": (24, [("c00", "vma_2009_taylor", 13.20, 4, F, (.02, .0, .82), ""), ("c01", RUN, 88.4, 3, CW, (.09, .10, .56), ""), ("c02", RUN, 101.6, 3, CW, (.20, .12, .54), ""), ("c03", "funniest_moments", 8.6, 4, C, (.33, .02, .40), ""), ("c04", RISE, "134:17.4", 3, C, (.24, .0, .42), ""),
                  ("c05", RUN, 105.4, 3, C, (.34, .18, .36), ""), ("c06", RISE, "96:47.8", 3, C, (.50, .09, .32), ""), ("c07", RISE, "160:50", 3, C, (.26, .06, .42), ""), ("c08", "doc_tragic_tale", 620.2, 3, C, (.26, .02, .44), "lift"), ("c09", "x17_free", 29.2, 3, C, (.30, .10, .36), ""), ("c10", INC, 592.6, 3, C, (.28, .02, .44), "lift"),
                  ("c11", RISE, "45:52", 3, C, (.38, .0, .36), ""), ("c12", RISE, "113:28", 3, C, (.30, .10, .40), ""), ("c13", RISE, "153:45", 4, C, (.30, .02, .44), ""), ("c14", "funniest_moments", 134.4, 8, C, (.26, .0, .42), "")]),
    "ind": (24, [("i0", "vma_2009_taylor", 8.35, 16, F, (.02, .08, .755), ""), ("i1", RISE, "106:20.0", 16, F, (.0, .0, .78), ""), ("i2", "new_bolqiaaa", 15.20, 13, F, (.0, .06, 1), "")]),
    "nine": (24, [("n_tl", "doc_how_built_yeezy", 312.0, 30, H, (.08, .04, .84), ""), ("n_tm", "forbes_yeezy_process", 11.2, 30, H, (.0, .02, .88), ""), ("n_tr", INC, 373.86, 30, H, (.13, .07, .73), ""), ("n_ml", "fastcompany_uncut", 21.0, 30, H, (.12, .12, .74), ""), ("n_mc", RAWV, 20.80, 26, (1100, 610), (.203, .12, .62), ""),
                  ("n_mr", RISE, "46:02", 30, H, (.24, .0, .66), "lift"), ("n_bl", INC, 105.3, 30, H, (.10, .02, .84), "lift"), ("n_bm", RISE, "23:12.5", 30, H, (.12, .02, .70), ""), ("n_br", "doc_tragic_tale", 590.0, 30, H, (.08, .04, .84), "")]),
    "quick": (24, [("q0", FASH, 1602.9, 8, F, (.12, .0, .74), ""), ("q1", "doc_tragic_tale", 187.4, 8, F, (.02, .02, .94), "")]),
    "built": (24, [("b0", "forbes_yeezy_process", 311.2, 14, F, (.0, .0, .86), ""), ("d0", "reel10", .3, 13, F, (.0, .2, 1), "")]),
    "money": (24, [("m_rain", "doc_how_built_yeezy", 444.62, 12, F, (.0, .12, .84), ""), ("m_gap", "doc_tragic_tale", 173.5, 12, F, (.05, .0, .90), "")]),
    "empire": (24, [("e0", "forbes_yeezy_process", 500.4, 7, F, (.0, .0, .86), ""), ("e1", "yeezy_season3_msg", 252.4, 5, F, (.06, .10, .80), "lift"), ("e2", FASH, 1865.8, 5, F, FULL, ""), ("e3", RISE, "95:06.4", 5, F, FULL, ""), ("e4", "doc_how_built_yeezy", 43.4, 5, F, (.03, .115, .84), ""), ("e5", FASH, 1777.0, 5, F, FULL, "")]),
    "stadium": (24, [("s0", RAWV, 27.96, 4, S, FULL, ""), ("s1", RAWV, 3.42, 7, S, FULL, ""), ("s2", RAWV, 2.76, 7, S, FULL, ""), ("s3", RAWV, 18.9, 7, S, (.0, .1, 1), ""), ("s4", RAWV, 23.98, 6, S, FULL, "lift"), ("s5", RAWV, 21.90, 6, S, FULL, ""), ("s6", RAWV, 16.95, 8, S, (.0, .06, 1), ""), ("s7", RAWV, 24.69, 7, S, FULL, ""), ("s8", RAWV, 27.12, 20, S, (.0, .1, 1), "lift")]),
    # ---- 30 pictures a second
    "turn": (30, [("t00", RISE, "11:57.5", 40, T, (.20, .04, .56), ""), ("t01", FASH, 437.2, 44, T, (.17, .02, .62), ""), ("t02", INC, 209.4, 46, T, (.22, .0, .60), "lift"), ("t03", RISE, "14:17.9", 48, T, (.18, .0, .56), ""), ("t04", INC, 221.4, 48, T, (.20, .0, .60), "lift"), ("t05", RISE, "14:13.0", 56, T, (.12, .02, .60), ""), ("t06", RISE, "8:23", 50, T, (.14, .0, .52), "lift"), ("t07", WIRE, 188.7, 42, T, (.12, .06, .74), ""),
                  ("t08", WIRE, 191.4, 40, T, (.10, .06, .76), ""), ("t09", RISE, "21:11.0", 34, T, (.14, .04, .66), ""), ("t10", RISE, "17:01", 28, T, (.12, .0, .58), ""), ("t11", INC, 318.0, 24, T, (.20, .0, .60), "lift"), ("t12", WIRE, 14.6, 20, T, (.10, .06, .74), ""), ("t13", RISE, "8:09", 36, T, (.14, .02, .64), "")]),
    "roc": (30, [("roc", JEEN, 61.867, 44, F, (.20, .13, .65), "roc")]),
    "polo": (30, [("p0", INC, 66.75, 10, F, (.0, .0, 1), "pink"), ("p1", FASH, 607.35, 10, F, (.16, .04, .68), "")]),
    "street": (30, [("g0", WIRE, 159.35, 12, F, (.012, .0, .97), ""), ("g1", WIRE, 172.55, 12, F, (.012, .0, .97), ""), ("g2", WIRE, 145.62, 13, F, (.012, .0, .97), "")]),
    "not": (30, [("x0", RISE, "16:06.6", 20, F, (.075, .05, .765), ""), ("x1", JEEN, 38.6, 18, F, (.165, .27, .69), "roc")]),
    "tv": (30, [("v0", FASH, 595.9, 12, TV, (.26, .06, .60), ""), ("v1", FASH, 599.2, 12, TV, (.27, .02, .59), ""), ("v2", FASH, 577.0, 10, TV, (.29, .0, .50), ""), ("v3", INC, 289.4, 12, TV, (.18, .0, .64), "lift")]),
    "star": (30, [("r0", RISE, "21:34.6", 5, TV, (.14, .04, .60), "lift"), ("r1", RISE, "21:38.1", 5, TV, (.14, .04, .60), ""), ("r2", RISE, "22:03.7", 5, TV, (.14, .0, .60), ""), ("r3", RISE, "21:40.0", 5, TV, (.14, .04, .60), ""), ("r4", INC, 308.6, 5, TV, (.21, .138, .56), ""), ("r5", RISE, "24:02.6", 5, TV, (.20, .0, .58), ""), ("r6", RISE, "23:00.2", 5, TV, (.14, .04, .60), ""), ("r7", RISE, "22:35.4", 5, TV, (.14, .04, .60), ""), ("r8", RISE, "21:43.1", 14, TV, (.14, .04, .60), ""), ("r9", RISE, "21:45.9", 14, TV, (.14, .04, .60), "")]),
    "went": (30, [("w0", "doc_tragic_tale", 21.7, 18, F, (.0, .0, .96), ""), ("w1", RISE, "52:10.2", 9, F, (.17, .0, .82), ""), ("w2", RISE, "53:25.1", 18, F, FULL, "")]),
}


def grade(a, g):
    if g == "bw": x = a.astype(np.float32) / 255; l = x @ np.float32([.30, .45, .25]); l = np.clip((l - .035) * 1.55, 0, 1) ** .86; return cv2.cvtColor((l * 255).astype(np.uint8), cv2.COLOR_GRAY2BGR)
    if g == "lift": x = np.clip(a.astype(np.float32) / 255 * 1.45, 0, 1) ** .80; return (x * 255).astype(np.uint8)
    if g == "roc": x = a.astype(np.float32) / 255; x = np.clip((x - .03) * 1.12, 0, 1) ** .95 * np.float32([.97, 1., 1.04]); return (np.clip(x, 0, 1) * 255).astype(np.uint8)
    if g == "pink": v = cv2.cvtColor(a, cv2.COLOR_BGR2HSV).astype(np.float32); v[..., 1] = np.clip(v[..., 1] * 1.08, 0, 255); v[..., 2] = np.clip((v[..., 2] / 255 * 1.35) ** .85, 0, 1) * 255; return cv2.cvtColor(v.astype(np.uint8), cv2.COLOR_HSV2BGR)
    return a


def shot(fps, s):
    name, n, t, k, (w, h), (cx, cy, cw), g = s; f = path(n); W, Hh = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip().split(",")[:2])
    pw = cw * W; ph = pw * h / w; y = min(cy * Hh, Hh - ph); assert ph <= Hh + 1, (name, "crop too tall", ph, Hh); vf = f"fps={fps},crop={int(pw) // 2 * 2}:{int(ph) // 2 * 2}:{int(cx * W)}:{max(0, int(y))},scale={w}:{h}:flags=lanczos"
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{sec(t):.3f}", "-t", f"{k / fps + .4:.3f}", "-i", f, "-vf", vf, "-frames:v", str(k), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout; A = np.frombuffer(b, np.uint8).reshape(-1, h, w, 3)
    d = f"{SEQ}/{name}"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d); q = 82 if w >= 1900 else 78
    for i in range(k): cv2.imwrite(f"{d}/{i:03d}.webp", grade(A[min(i, len(A) - 1)], g), [cv2.IMWRITE_WEBP_QUALITY, q])
    z = [cv2.resize(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), (64, 36), interpolation=cv2.INTER_AREA).astype(np.float32) for a in A]; n_ = lambda a: (a - a.mean()) / (a.std() + 4); cuts = [i + 1 for i in range(len(z) - 1) if (n_(z[i]) * n_(z[i + 1])).mean() < .55]
    return "seq_" + name, dict(n=k, w=w, h=h), f"{name}:{len(A)}" + (f" CUT at {cuts}" if cuts else "")



if __name__ == "__main__":
    G = sys.argv[2:] or list(SHOTS); R = list(ThreadPoolExecutor(4).map(lambda a: shot(*a), [(SHOTS[g][0], s) for g in G for s in SHOTS[g][1]]))
    with open(J + ".lock", "w") as L: fcntl.flock(L, fcntl.LOCK_EX); M = json.load(open(J)); M.update({a: b for a, b, _ in R}); M = {k: v for k, v in M.items() if os.path.exists(f"{SEQ}/{k[4:]}" if k.startswith("seq_") else f"{IMG}/{k}.webp")}; json.dump(M, open(J, "w"), indent=0, sort_keys=True)
    os.path.exists(J + ".lock") and os.remove(J + ".lock"); print(" ".join(c for _, _, c in R))
