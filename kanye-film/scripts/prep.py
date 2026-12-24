#!/usr/bin/env python3
"""Cuts the pictures that scripts/broll.py does not: the wall of music and fashion, the video page, the ring of records, the polo portrait and the dusk ground.     usage: python3 scripts/prep.py <kanye-edit/raw> <models> [group ...]
groups: grid page ring polo ground (ground needs scripts/grass.py's dusk render in renders/ground).   <models>: isnet-general-use.onnx, face_detection_yunet_2023mar.onnx, realesr-general-x4v3.pth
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


RING = [("doc_kanye_fashion", "7:02", .45, .4, 1.), ("doc_kanye_fashion", "7:05.5", .5, .3, 1.), ("doc_incredible_story", "3:56.5", .55, .55, 1.15), ("through_the_wire_b", "3:16.3", .5, .5, 1.), ("doc_rise_of_kanye", "80:09.4", .5, .5, 1.), ("through_the_wire_b", "4:11.5", .5, .45, 1.2), ("through_the_wire_b", "3:18.8", .5, .5, 1.), ("doc_rise_of_kanye", "14:41.6", .5, .42, 1.77), ("through_the_wire_b", "3:18.3", .5, .5, 1.), ("scene_pack", "1:03", .55, .4, 1.1), ("through_the_wire_b", "3:17.7", .5, .45, 1.), ("doc_incredible_story", "1:17.5", .5, .5, 1.1), ("through_the_wire_b", "3:19.2", .5, .5, 1.), ("doc_incredible_story", "3:38", .42, .4, 1.0), ("through_the_wire_b", "2:20.6", .5, .4, 1.), ("through_the_wire_b", "3:18", .5, .5, 1.)]
def g_ring():
    with ThreadPoolExecutor(3) as ex: [save(f"ring_{i:02d}", im, 88) for i, im in enumerate(ex.map(lambda a: fit(side(still(a[0], a[1])), 420, 400, a[2], a[3], a[4]), RING))]


def g_polo():
    im = still("doc_kanye_fashion", 467.5); a = isnet(im); big = x4(im[:, 200:1140]); A = cv2.resize(a[:, 200:1140], big.shape[1::-1], interpolation=cv2.INTER_CUBIC); s = .5; big = cv2.resize(big, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); A = cv2.resize(A, big.shape[1::-1], interpolation=cv2.INTER_AREA); cut("polo", big, np.clip((A - .25) / .6, 0, 1), 1.2)


def g_ground():      # Blender's grass at dusk, graded like the reel's: the band of sun steeper, burnt orange (168, 98, 30), the shade (15, 26, 13)
    a = cv2.imread(f"{HERE}/renders/ground/dusk.png").astype(np.float32) / 255
    H, W = a.shape[:2]; a = cv2.warpAffine(a, cv2.getRotationMatrix2D((W / 2, H * .62), 4.6, 1.20) + np.float32([[0, 0, 0], [0, 0, -70]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); l = cv2.GaussianBlur(a.max(2), (0, 0), 14); k = np.clip((l - .085) / .17, 0, 1)[..., None]; k = k * k * (3 - 2 * k); d = a / np.maximum(l[..., None], .02); t = np.clip(a.max(2, keepdims=True) / np.maximum(l[..., None], .02), .25, 2.2); a = (np.float32([13, 27, 15]) * (1 - k) + np.float32([27, 92, 160]) * k) / 255 * (.30 + .72 * t) * (.8 + .2 * d / np.maximum(d.max(2, keepdims=True), .1))
    save("ground_dusk", (np.clip(a, 0, 1) * 255).astype(np.uint8), 90)


for g in sys.argv[3:] or ["grid", "page", "ring", "polo", "ground"]: globals()["g_" + g]()
import fcntl
with open(J + ".lock", "w") as L: fcntl.flock(L, fcntl.LOCK_EX); C = json.load(open(J)) if os.path.exists(J) else {}; C.update(META); C = {k: v for k, v in C.items() if os.path.exists(f"{SEQ}/{k[4:]}" if k.startswith("seq_") else f"{IMG}/{k}.webp")}; json.dump(C, open(J, "w"), indent=0, sort_keys=True)
os.path.exists(J + ".lock") and os.remove(J + ".lock"); print(len(META), "written")
