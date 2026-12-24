#!/usr/bin/env python3
"""Cuts every picture of the two new parts from the Kanye West Drive folder.     usage: python3 scripts/prep.py <kanye-edit/raw> <models> [group ...]
groups: card bg clip grid page tiles ring studio guys polo props ground (guys needs v5 of the film as renders/v5.mp4, ground the renders of grass.py in renders/ground).   <models>: isnet-general-use.onnx, face_detection_yunet_2023mar.onnx, realesr-general-x4v3.pth
Pictures go to assets/img (img.json holds sizes and face places), moving ones to assets/seq/<name>/NNN.webp, 24 a second, at the clip's own speed."""
import cv2, glob, json, os, shutil, subprocess, sys
import numpy as np
from concurrent.futures import ThreadPoolExecutor
RAW, MOD = sys.argv[1:3]; HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); IMG, SEQ = HERE + "/assets/img", HERE + "/assets/seq"; J = IMG + "/img.json"; os.makedirs(IMG, exist_ok=True)
path = lambda n: (glob.glob(f"{RAW}/{n}.*") or glob.glob(f"{RAW}/{n}*"))[0]
sec = lambda t: float(t) if isinstance(t, (int, float)) else sum(float(x) * 60 ** i for i, x in enumerate(reversed(t.split(":"))))
META = {}


def still(n, t): return cv2.imdecode(np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{sec(t):.3f}", "-i", path(n), "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True, check=True).stdout, np.uint8), 1)
def save(name, im, q=90): cv2.imwrite(f"{IMG}/{name}.webp", im, [cv2.IMWRITE_WEBP_QUALITY, q]); META[name] = META.get(name, {}) | dict(w=im.shape[1], h=im.shape[0])


def fit(im, w, h, cx=.5, cy=.5, z=1.):
    """w x h filled with the picture, (cx, cy) of it as near the middle as its edges allow"""
    H, W = im.shape[:2]; s = max(w / W, h / H) * z; x = min(max(cx * W * s - w / 2, 0), W * s - w); y = min(max(cy * H * s - h / 2, 0), H * s - h); a = cv2.GaussianBlur(im, (0, 0), .45 / s) if s < .7 else im
    return cv2.warpAffine(a, np.float32([[s, 0, -x], [0, s, -y]]), (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def frames(n, t, k, film30=False):
    """k pictures from time t, 24 a second like the reel, at the clip's own speed; film30: a film stored at 30 a second repeats pictures, the repeats go"""
    f = ("" if film30 else "fps=24,") + "scale='min(1920,iw)':-2"; m = round(k * 1.3) + 4 if film30 else k
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{sec(t):.3f}", "-t", f"{m / 24 + .5:.3f}", "-i", path(n), "-vf", f, "-frames:v", str(m), "-f", "image2pipe", "-vcodec", "bmp", "-"], capture_output=True, check=True).stdout; o = []; i = 0
    while i < len(r): L = int.from_bytes(r[i + 2:i + 6], "little"); o.append(cv2.imdecode(np.frombuffer(r[i:i + L], np.uint8), 1)); i += L
    if film30: g = [cv2.resize(a, (320, 180), interpolation=cv2.INTER_AREA).astype(np.float32) for a in o]; d = [9.] + [float(np.abs(x - y).mean()) for x, y in zip(g[1:], g)]; o = [a for a, v in zip(o, d) if v > .35 * np.median(d)][:k]
    if len(o) < k: print("  short:", n, t, len(o), "of", k)
    return o + [o[-1]] * (k - len(o))


def seq(name, L, q=80):
    d = f"{SEQ}/{name}"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d); [cv2.imwrite(f"{d}/{i:03d}.webp", a, [cv2.IMWRITE_WEBP_QUALITY, q]) for i, a in enumerate(L)]; META["seq_" + name] = dict(n=len(L), w=L[0].shape[1], h=L[0].shape[0]); print(name, len(L), L[0].shape[1::-1], round(sum(os.path.getsize(p) for p in glob.glob(d + "/*")) / 1e6, 1), "MB", flush=True)


def face(im):
    H, W = im.shape[:2]; d = cv2.FaceDetectorYN.create(MOD + "/face_detection_yunet_2023mar.onnx", "", (W, H), .55); f = d.detect(im)[1]
    if f is None: return None
    f = max(f, key=lambda v: v[2] * v[3]); return [float(v) for v in f[:4]]


_n = None
def isnet(im):
    global _n
    import onnxruntime as ort
    _n = _n or ort.InferenceSession(MOD + "/isnet-general-use.onnx", providers=["CPUExecutionProvider"]); x = cv2.resize(im, (1024, 1024), interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.float32) / 255 - .5; o = _n.run(None, {_n.get_inputs()[0].name: x.transpose(2, 0, 1)[None]})[0][0, 0]; o = (o - o.min()) / (o.max() - o.min() + 1e-9)
    return cv2.resize(o, (im.shape[1], im.shape[0]), interpolation=cv2.INTER_CUBIC).clip(0, 1)


def x4(im, keep=.5):
    """four times larger (Real-ESRGAN general v3), mixed with a plain enlargement so skin does not turn to wax"""
    import torch, torch.nn as nn
    class Net(nn.Module):
        def __init__(s):
            super().__init__(); b = [nn.Conv2d(3, 64, 3, 1, 1), nn.PReLU(64)]
            for _ in range(32): b += [nn.Conv2d(64, 64, 3, 1, 1), nn.PReLU(64)]
            s.body = nn.ModuleList(b + [nn.Conv2d(64, 48, 3, 1, 1)]); s.up = nn.PixelShuffle(4)
        def forward(s, x):
            o = x
            for l in s.body: o = l(o)
            return s.up(o) + nn.functional.interpolate(x, scale_factor=4, mode="nearest")
    m = Net(); m.load_state_dict(torch.load(MOD + "/realesr-general-x4v3.pth", map_location="cpu", weights_only=True)["params"]); m.eval(); torch.set_num_threads(4)
    with torch.no_grad(): o = m(torch.from_numpy(im[..., ::-1].astype(np.float32).transpose(2, 0, 1)[None].copy() / 255))[0].numpy()
    o = (o.transpose(1, 2, 0)[..., ::-1].clip(0, 1) * 255); p = cv2.resize(im, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC).astype(np.float32); return (o * (1 - keep) + p * keep).clip(0, 255).astype(np.uint8)


def cut(name, im, a, feather=.8, q=92):
    """a cut-out: colours of the edge taken from inside, so no rim of the old background stays"""
    a = np.clip((a - .08) / .84, 0, 1); core = (a > .97).astype(np.uint8); core = cv2.erode(core, np.ones((3, 3), np.uint8), iterations=2); w = cv2.GaussianBlur(core.astype(np.float32), (0, 0), 4); f = cv2.GaussianBlur(im.astype(np.float32) * core[..., None], (0, 0), 4) / np.maximum(w, 1e-3)[..., None]; k = np.where(core[..., None] > 0, im, np.where(w[..., None] > .02, f, im)); a = cv2.GaussianBlur(a.astype(np.float32), (0, 0), feather); a = np.clip((a - .12) / .82, 0, 1)
    ys, xs = np.where(a > .02); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; save(name, np.dstack([k.clip(0, 255), a * 255]).astype(np.uint8)[y0:y1, x0:x1], q)


# "This is the most hated man": each picture two to four frames. crop: x, y, w, h kept (logos go)
CARD = [("doc_incredible_story", "0:06", None), ("doc_incredible_story", "8:45", None), ("bbc_adidas_cuts_ties", "0:26", (.12, 0, .76, 1)), ("doc_rise_of_kanye", "58:43", (0, .12, .84, .88)), ("doc_tragic_tale", "10:20", None), ("doc_rise_of_kanye", "77:26", None), ("edit_runaway_lookatya", "1:40", (.26, .10, .50, .76)), ("doc_incredible_story", "13:31", None), ("doc_rise_of_kanye", "160:52", (0, 0, .86, 1)), ("doc_rise_of_kanye", "56:10", (0, .14, .9, .72)), ("doc_incredible_story", "13:10", None),
        ("funniest_moments", "0:09", None), ("doc_rise_of_kanye", "113:30", (.35, 0, .5, .84)), ("doc_rise_of_kanye", "154:00", None), ("doc_incredible_story", "12:12", None)]
FACE = {1: [.27, .01, .14, .34], 4: [.44, .15, .20, .42], 6: [.39, .10, .20, .46]}      # the detector misses these three
def g_card():
    def one(a):
        i, (n, t, c) = a; im = still(n, t); H, W = im.shape[:2]
        if c: im = im[round(c[1] * H):round((c[1] + c[3]) * H), round(c[0] * W):round((c[0] + c[2]) * W)]
        f = face(im); return i, im, f and [v / s for v, s in zip(f, (im.shape[1], im.shape[0]) * 2)]
    with ThreadPoolExecutor(3) as ex: L = list(ex.map(one, enumerate(CARD)))
    for i, im, f in L: save(f"card_{i:02d}", im, 88); META[f"card_{i:02d}"]["face"] = [round(v, 4) for v in FACE.get(i) or f]; print(i, CARD[i][:2], im.shape[1::-1], META[f"card_{i:02d}"]["face"])
    im = still("doc_rise_of_kanye", "36:40"); save("west", im, 92); META["west"]["face"] = [round(v / s, 4) for v, s in zip(face(im), (im.shape[1], im.shape[0]) * 2)]


def g_bg():      # his concerts in black and white: the foggy stadium of "Donda" full of phone lights, then him on the lit globe
    for name, n, t, k, cy in (("stadium", "doc_rise_of_kanye", "118:38.55", 44, .5), ("globe", "reel11", "0:01.385", 40, .46)): seq(name, [cv2.cvtColor(fit(a, 1600, 900, .5, cy), cv2.COLOR_BGR2GRAY) for a in frames(n, t, k)], 80)
def g_clip():      # the empire: every Yeezy ever made seen from above, then "Power"
    seq("spiral", [fit(a, 1920, 1080, .47, .47, 1.07) for a in frames("forbes_yeezy_process", "1:49.3", 31)], 84); seq("power", [fit(a, 1920, 1080) for a in frames("edit_i_guess_well_never_know", "1:03.95", 22, True)], 88)


# the grid: cell (row and column), clip, time, pictures, middle of the crop, zoom. m: "Music", f: "fashion", s: "stadiums packed worldwide"
GRID = [("m_c", "doc_rise_of_kanye", "52:01.1", 23, .42, .30, 1.0), ("m_tm", "doc_rise_of_kanye", "72:03.2", 28, .5, .4, 1.), ("m_tl", "doc_rise_of_kanye", "80:09", 33, .5, .5, 1.), ("m_tr", "doc_tragic_tale", "1:11.5", 36, .52, .5, 1.24), ("m_bl", "doc_rise_of_kanye", "80:02", 32, .5, .35, 1.), ("m_bm", "reel11", "0:38.83", 30, .5, .42, 1.), ("m_br", "new_rawvision", "0:12", 24, .4, .5, 1.),
        ("f_c", "doc_kanye_fashion", "28:33", 16, .5, .4, 1.), ("f_tm", "bbc_adidas_cuts_ties", "1:58.5", 15, .58, .52, 1.25), ("f_tl", "doc_incredible_story", "10:39.9", 15, .5, .5, 1.), ("f_br", "forbes_yeezy_process", "2:05.4", 15, .45, .45, 1.1),
        ("s_tl", "doc_rise_of_kanye", "72:09.7", 42, .5, .6, 1.), ("s_tm", "doc_kanye_fashion", "32:00.4", 42, .45, .45, 1.), ("s_tr", "reel09", "0:24.9", 44, .5, .42, 1.), ("s_ml", "doc_kanye_fashion", "31:37.2", 44, .5, .4, 1.), ("s_mr", "reel08", "0:24.1", 48, .5, .42, 1.), ("s_bl", "doc_tragic_tale", "6:30.4", 46, .6, .5, 1.), ("s_bm", "reel01", "0:12.34", 31, .5, .75, 1.), ("s_bm2", "reel03", "0:44.8", 14, .5, .45, 1.), ("s_br", "reel01", "0:13.75", 25, .5, .5, 1.), ("s_br2", "reel12", "0:19.9", 22, .5, .5, 1.)]
def g_grid():
    with ThreadPoolExecutor(3) as ex: list(ex.map(lambda g: seq(g[0], [fit(a, 1000, 520, g[4], g[5], g[6]) for a in frames(g[1], g[2], g[3])], 80), GRID))


PAGE = [("doc_rise_of_kanye", "21:40"), ("doc_kanye_fashion", "9:30.6"), ("doc_kanye_fashion", "10:47.6"), ("through_the_wire_b", "0:33"), ("doc_rise_of_kanye", "22:12"), ("doc_kanye_fashion", "9:56"), ("doc_how_built_yeezy", "2:51"), ("doc_rise_of_kanye", "15:20"), ("doc_rise_of_kanye", "21:46.9"), ("scene_pack", "1:49.9"), ("doc_rise_of_kanye", "22:28.9"), ("through_the_wire_b", "3:15.9"), ("doc_kanye_fashion", "11:28.4"), ("doc_how_built_yeezy", "2:47.8"), ("doc_rise_of_kanye", "23:30"), ("through_the_wire_b", "2:14"), ("reel10", "0:03"), ("doc_rise_of_kanye", "9:55")]
def side(im):      # black bars at the sides of 4:3 pictures go
    m = np.where(im.max(2).max(0) > 26)[0]; return im[:, m[0] + 3:m[-1] - 3] if len(m) > 40 and (m[0] > 12 or m[-1] < im.shape[1] - 12) else im
def g_page():
    with ThreadPoolExecutor(3) as ex: L = list(ex.map(lambda a: fit(side(still(*a)), 624, 351, .5, .38), PAGE))
    save("page", np.vstack([np.hstack(L[i:i + 3]) for i in range(0, 18, 3)]), 84); im = still("doc_incredible_story", "1:14.2"); f = face(im); save("avatar", fit(im, 220, 220, (f[0] + f[2] / 2) / im.shape[1], (f[1] + f[3] * .5) / im.shape[0], 1.7), 88)


TILES = [("jeenyuhs", "0:12", .42, .4, 1.25), ("doc_kanye_fashion", "7:16.5", .66, .30, 1.55), ("doc_kanye_fashion", "5:52", .42, .4, 1.1), ("scene_pack", "1:03", .55, .4, 1.15), ("doc_incredible_story", "3:31", .5, .45, 1.2), ("scene_pack", "0:58", .5, .4, 1.15), ("through_the_wire_b", "2:45", .55, .45, 1.1), ("doc_incredible_story", "2:59", .4, .45, 1.05), ("doc_rise_of_kanye", "80:05", .5, .35, 1.1),
         ("scene_pack", "0:05", .42, .42, 1.15), ("doc_rise_of_kanye", "14:20", .36, .40, 1.15), ("doc_incredible_story", "4:02", .58, .54, 1.42), ("through_the_wire_b", "3:10", .5, .45, 1.1), ("doc_rise_of_kanye", "17:00", .45, .30, 1.2), ("jeenyuhs", "0:48", .42, .45, 1.2)]
def g_tiles():
    with ThreadPoolExecutor(3) as ex: [save(f"tile_{i}", im, 88) for i, im in enumerate(ex.map(lambda a: fit(side(still(a[0], a[1])), 560, 434, a[2], a[3], a[4]), TILES))]
RING = [("doc_kanye_fashion", "7:02", .45, .4, 1.), ("doc_kanye_fashion", "7:05.5", .5, .3, 1.), ("doc_incredible_story", "3:56.5", .55, .55, 1.15), ("through_the_wire_b", "3:16.3", .5, .5, 1.), ("doc_rise_of_kanye", "80:09.4", .5, .5, 1.), ("through_the_wire_b", "4:11.5", .5, .45, 1.2), ("through_the_wire_b", "3:18.8", .5, .5, 1.), ("doc_rise_of_kanye", "14:41.6", .5, .42, 1.77), ("through_the_wire_b", "3:18.3", .5, .5, 1.), ("scene_pack", "1:03", .55, .4, 1.1), ("through_the_wire_b", "3:17.7", .5, .45, 1.), ("doc_incredible_story", "1:17.5", .5, .5, 1.1), ("through_the_wire_b", "3:19.2", .5, .5, 1.), ("doc_incredible_story", "3:38", .42, .4, 1.0), ("through_the_wire_b", "2:20.6", .5, .4, 1.), ("through_the_wire_b", "3:18", .5, .5, 1.)]
def g_ring():
    with ThreadPoolExecutor(3) as ex: [save(f"ring_{i:02d}", im, 88) for i, im in enumerate(ex.map(lambda a: fit(side(still(a[0], a[1])), 420, 400, a[2], a[3], a[4]), RING))]


def g_studio():      # Kanye in his home studio, 1997: him and his chair by the matte, the desk by hand
    im = still("doc_kanye_fashion", 348.5); a = isnet(im); a = np.where(a > .55, 1., a / .55 * 0); a[:, 760:] *= 0; p = np.float32([(500, 190), (528, 172), (546, 158), (600, 154), (628, 146), (655, 149), (674, 172), (668, 215), (690, 238), (706, 222), (716, 198), (760, 204), (812, 222), (808, 264), (835, 276), (885, 290), (882, 322), (908, 334), (908, 511), (500, 511)]) * 1.409; m = np.zeros(im.shape[:2], np.uint8); cv2.fillPoly(m, [p.astype(np.int32)], 255, cv2.LINE_AA); a = np.maximum(cv2.GaussianBlur(a.astype(np.float32), (0, 0), 1.2), cv2.GaussianBlur(m, (0, 0), 1.2) / 255.); a[:, :300] = 0
    b = im.astype(np.float32); b = 255 * np.clip((b / 255) ** 1.06 * np.float32([.86, .98, 1.10]), 0, 1); cut("studio", b.astype(np.uint8), a, 1.)
def g_guys():
    """the "street guys" photo of v5 (it is not in the Drive folder): the frames where the camera passes it, laid over each other; the dot mesh stands still on the screen, so it averages out"""
    c = cv2.VideoCapture(HERE + "/renders/v5.mp4"); c.set(1, 954); F = [c.read()[1] for _ in range(16)]; G = [cv2.GaussianBlur(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (0, 0), 2.2) for f in F]; o = cv2.SIFT_create(3000); m = np.zeros(G[0].shape, np.uint8); m[70:990, 600:1760] = 255; kb, db = o.detectAndCompute(G[1], m); Z = 1.25; W, H = 1500, 1200; T = np.float64([[Z, 0, -590 * Z], [0, Z, -60 * Z], [0, 0, 1]]); acc = np.zeros((H, W, 3), np.float64); wt = np.zeros((H, W, 1), np.float64)
    for k, (f, g) in enumerate(zip(F, G)):
        if k in (2,): continue      # the flash before "street"
        ka, da = o.detectAndCompute(g, None); M = [a for a, b in cv2.BFMatcher().knnMatch(da, db, k=2) if a.distance < .75 * b.distance]; A, inl = cv2.estimateAffinePartial2D(np.float32([ka[q.queryIdx].pt for q in M]), np.float32([kb[q.trainIdx].pt for q in M]), ransacReprojThreshold=2); X = T @ np.vstack([A, [0, 0, 1]])
        white = (f.min(2) > 200).astype(np.uint8) if k > 1 else np.zeros(f.shape[:2], np.uint8); white = cv2.dilate(white, np.ones((41, 41), np.uint8)); w = 1. - cv2.GaussianBlur(white.astype(np.float32), (0, 0), 6); acc += cv2.warpPerspective(f.astype(np.float32), X, (W, H), flags=cv2.INTER_CUBIC) * cv2.warpPerspective(w, X, (W, H))[..., None]; wt += cv2.warpPerspective(w, X, (W, H))[..., None]
    a = (acc / np.maximum(wt, .01)).clip(0, 255)
    fy, fx = np.fft.fftfreq(H)[:, None] * 512, np.fft.fftfreq(W)[None] * 512; N = np.ones((H, W))      # the mesh is six pairs of lines in the spectrum (cycles in 512 pixels): they go, the picture stays
    for y, x, q in ((70, 40, 11), (39, -69, 11), (110, -30, 9), (30, 108, 9), (179, 40, 9), (40, -181, 9), (140, 80, 8), (78, -138, 8), (31, 109, 9), (101, 11, 8), (11, -101, 8)):
        for u in (1, -1): N *= 1 - np.exp(-((fy - u * y) ** 2 + (fx - u * x) ** 2) / (2 * q * q))
    a = np.dstack([np.fft.ifft2(np.fft.fft2(a[..., i]) * N).real for i in range(3)]).clip(0, 255); b = np.clip((a / 255 - .035) * 1.62, 0, 1) ** .86; b = (b * 255).astype(np.uint8); cv2.imwrite(HERE + "/renders/guys_flat.png", b)
    b = cv2.GaussianBlur(b.astype(np.float32), (0, 0), 1.8); b = np.clip(b + .55 * (b - cv2.GaussianBlur(b, (0, 0), 6)), 0, 255).astype(np.uint8)
    LEFT = [(445, 188), (475, 190), (505, 206), (528, 222), (546, 250), (556, 285), (553, 320), (545, 360), (537, 390), (522, 425), (512, 455), (500, 482), (482, 503), (505, 516), (535, 543), (568, 572), (597, 607), (613, 640), (623, 682), (635, 732), (645, 785), (652, 840), (662, 880), (669, 915), (658, 944), (654, 1000), (651, 1130), (66, 1130), (66, 982), (62, 958), (36, 936), (-20, 925), (-20, 705), (14, 640), (40, 590), (90, 535), (150, 500), (205, 476), (250, 461), (285, 458), (304, 440), (318, 415), (326, 398), (314, 388), (311, 362), (306, 330), (311, 308), (326, 300), (336, 285), (344, 258), (358, 233), (384, 210), (415, 194)]
    RIGHT = [(905, 98), (925, 80), (955, 73), (985, 78), (1015, 98), (1035, 130), (1042, 170), (1040, 205), (1050, 208), (1055, 235), (1048, 270), (1040, 285), (1032, 280), (1028, 310), (1026, 345), (1050, 352), (1075, 344), (1100, 343), (1120, 350), (1130, 360), (1155, 362), (1180, 375), (1205, 400), (1225, 440), (1240, 490), (1255, 545), (1268, 600), (1272, 650), (1268, 700), (1255, 740), (1235, 750), (1170, 752), (1170, 770), (1168, 850), (1172, 950), (1176, 1050), (1175, 1130), (770, 1130), (752, 1080), (735, 1030), (724, 1000), (735, 982), (748, 975), (735, 950), (710, 915), (704, 895), (712, 860), (725, 810), (740, 770), (750, 740), (742, 715), (728, 690), (715, 650), (712, 600), (712, 550), (716, 500), (726, 450), (738, 410), (752, 380), (770, 365), (800, 360), (815, 362), (832, 350), (855, 345), (875, 348), (895, 345), (893, 320), (880, 290), (872, 262), (868, 235), (864, 215), (868, 190), (872, 160), (880, 128), (895, 102)]
    def solid(P): m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.int32(np.float32(P) * 16)], 255, cv2.LINE_AA, 4); return m
    g = solid(RIGHT); M = np.where(cv2.erode(g, np.ones((17, 17), np.uint8)) > 0, cv2.GC_FGD, np.where(cv2.dilate(g, np.ones((13, 13), np.uint8)) > 0, np.where(g > 0, cv2.GC_PR_FGD, cv2.GC_PR_BGD), cv2.GC_BGD)).astype(np.uint8); cv2.grabCut(b, M, None, np.zeros((1, 65)), np.zeros((1, 65)), 3, cv2.GC_INIT_WITH_MASK); g = np.where((M == 1) | (M == 3), 255, 0).astype(np.uint8)
    m = np.maximum(cv2.GaussianBlur(solid(LEFT), (0, 0), 3.), cv2.GaussianBlur(g, (0, 0), 3.5)) / 255.; m = np.clip((m - .32) / .4, 0, 1); cut("guys", b[:1110], m[:1110], 1.)


def g_polo():
    im = still("doc_kanye_fashion", 467.5); a = isnet(im); big = x4(im[:, 200:1140]); A = cv2.resize(a[:, 200:1140], big.shape[1::-1], interpolation=cv2.INTER_CUBIC); s = .5; big = cv2.resize(big, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); A = cv2.resize(A, big.shape[1::-1], interpolation=cv2.INTER_AREA); cut("polo", big, np.clip((A - .25) / .6, 0, 1), 1.2)
def g_props():
    im = still("through_the_wire_b", 241.4); q = np.float32([(278, 62), (1269, -20), (1373, 949), (397, 1032)]); w, h = 760, 742; save("polaroid", cv2.warpPerspective(im, cv2.getPerspectiveTransform(q, np.float32([(0, 0), (w, 0), (w, h), (0, h)])), (w, h), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE), 90)
    save("blueprint", fit(side(still("doc_kanye_fashion", "7:05.5")), 640, 640, .5, .3), 90); im = still("doc_incredible_story", 208.4); save("roc", im[158:1015 - 0, 595:1190] if False else im, 90)


def g_ground():      # Blender's three grounds, graded like the reel's
    for n in ("day", "dusk", "lawn"):
        a = cv2.imread(f"{HERE}/renders/ground/{n}.png").astype(np.float32) / 255
        if n == "day":      # paler and hazier: the reel's field is Lab 46, -15, 27 on average
            v = cv2.cvtColor(np.clip(a * 1.04, 0, 1) ** 1.12 * np.float32([.80, 1.02, .98]), cv2.COLOR_BGR2Lab); m = v[..., 0].mean(); v[..., 0] = (v[..., 0] - m) * 1.12 + m + 12.5; v[..., 1] *= .78; v[..., 2] *= .84; a = cv2.cvtColor(v.astype(np.float32), cv2.COLOR_Lab2BGR)
        elif n == "dusk":      # the band of sun steeper, burnt orange (168, 98, 30), the shade (15, 26, 13)
            H, W = a.shape[:2]; a = cv2.warpAffine(a, cv2.getRotationMatrix2D((W / 2, H * .62), 4.6, 1.20) + np.float32([[0, 0, 0], [0, 0, -70]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); l = cv2.GaussianBlur(a.max(2), (0, 0), 14); k = np.clip((l - .085) / .17, 0, 1)[..., None]; k = k * k * (3 - 2 * k); d = a / np.maximum(l[..., None], .02); t = np.clip(a.max(2, keepdims=True) / np.maximum(l[..., None], .02), .25, 2.2); a = (np.float32([13, 27, 15]) * (1 - k) + np.float32([27, 92, 160]) * k) / 255 * (.30 + .72 * t) * (.8 + .2 * d / np.maximum(d.max(2, keepdims=True), .1))
        else: a = np.clip((a - .02) * 1.12, 0, 1) ** 1.1 * np.float32([.86, 1.0, .94])
        save("ground_" + n, (np.clip(a, 0, 1) * 255).astype(np.uint8), 90)


for g in sys.argv[3:] or ["card", "bg", "clip", "grid", "page", "tiles", "ring", "studio", "guys", "polo", "props", "ground"]: globals()["g_" + g]()
import fcntl
with open(J + ".lock", "w") as L: fcntl.flock(L, fcntl.LOCK_EX); C = json.load(open(J)) if os.path.exists(J) else {}; C.update(META); C = {k: v for k, v in C.items() if os.path.exists(f"{SEQ}/{k[4:]}" if k.startswith("seq_") else f"{IMG}/{k}.webp")}; json.dump(C, open(J, "w"), indent=0, sort_keys=True)
os.path.exists(J + ".lock") and os.remove(J + ".lock"); print(len(META), "written")
