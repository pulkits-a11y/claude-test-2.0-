#!/usr/bin/env python3
"""Cuts every picture of the piece.

    python3 -I scripts/prep.py <raw dir from fetch.sh> <kanye-edit/raw> <isnet-general-use.onnx> [shoes[=part of a name] camp people notes box]

shoes   assets/img/shoe_*.webp   the Yeezys and adidas shoes cut out, their soft floor shadow kept as see-through black
camp    assets/seq/camp/NN.webp  the crowd outside a Foot Locker (CNBC Make It, "How Kanye built Yeezy", 0:05.5), 16 pictures a second
people  assets/img/p_*.webp      Ye, cut out of the user's clips, for the wall of thumbnails
notes   assets/img/note_*.webp   both sides of a one-dollar note in one brown, like the reel's (public-domain scans)
box     assets/img/card.webp     a sheet of brown cardboard for the 350 box
"""
import glob, os, subprocess, sys
import cv2
import numpy as np

RAW, CLIPS, ISNET = sys.argv[1:4]
GROUPS = sys.argv[4:] or ["shoes", "camp", "people", "notes", "box"]
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG, SEQ = os.path.join(HERE, "assets/img"), os.path.join(HERE, "assets/seq")
os.makedirs(IMG, exist_ok=True)
_net = None


def matte(bgr):
    """subject alpha 0..1 (ISNet)"""
    global _net
    if _net is None:
        import onnxruntime as ort
        o = ort.SessionOptions(); o.intra_op_num_threads = 2; _net = ort.InferenceSession(ISNET, o, providers=["CPUExecutionProvider"])
    h, w = bgr.shape[:2]
    x = cv2.resize(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB), (1024, 1024), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255 - .5
    y = _net.run(None, {_net.get_inputs()[0].name: x.transpose(2, 0, 1)[None]})[0][0, 0]
    y = (y - y.min()) / (y.max() - y.min() + 1e-6)
    return cv2.resize(y, (w, h), interpolation=cv2.INTER_LINEAR)


def save(name, bgra, q=92):
    cv2.imwrite(os.path.join(IMG, name + ".webp"), np.clip(bgra, 0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, q])
    print(name, bgra.shape[:2])


def shoe(path):
    im = cv2.imread(path).astype(np.float32); h, w = im.shape[:2]
    if h > 600: im = im[(h - 600) // 2:(h - 600) // 2 + 600]; h = 600
    lum = im.min(2)
    # the shoe: what ISNet sees, tightened by the picture itself (the studio white is 253-255)
    big = cv2.resize(im, (w * 2, h * 2), interpolation=cv2.INTER_CUBIC); m = matte(np.clip(big, 0, 255).astype(np.uint8)); m = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA)
    solid = (m > .5).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(solid); solid = (lab == 1 + st[1:, 4].argmax()).astype(np.uint8)
    inv = 1 - solid; n, lab, st, _ = cv2.connectedComponentsWithStats(inv)                      # close pinholes inside
    for i in range(1, n):
        if st[i, 4] < 60: solid[lab == i] = 1
    a = np.clip((cv2.GaussianBlur(m, (0, 0), .7) - .3) / .45, 0, 1) * cv2.dilate(solid, np.ones((3, 3), np.uint8))
    a = np.maximum(a, cv2.erode(solid, np.ones((3, 3), np.uint8)))
    # shadow: what is darker than the white outside the shoe, only low down
    sh = np.clip((250 - lum) / 250, 0, 1); ys = np.where(solid.any(1))[0]; y1 = ys.max(); fade = np.clip((np.arange(h) - (y1 - 90)) / 50, 0, 1)[:, None]; sh = cv2.GaussianBlur(sh * (1 - a), (0, 0), 1.2) * fade * .9
    c = (im - (1 - a[..., None]) * 254) / np.maximum(a[..., None], .05); c = np.clip(c, 0, 255); c = np.where(a[..., None] > .02, c, 0)
    A = a + sh * (1 - a); rgb = np.where(A[..., None] > .003, (c * a[..., None] + np.array([30, 24, 26], np.float32) * (sh * (1 - a))[..., None]) / np.maximum(A[..., None], 1e-4), 0)
    ys, xs = np.where(A > .012); y0, y1, x0, x1 = max(ys.min() - 3, 0), min(ys.max() + 4, h), max(xs.min() - 3, 0), min(xs.max() + 4, w)
    sy, sx = np.where(solid > 0)
    return np.dstack([rgb, A * 255])[y0:y1, x0:x1], (int(sx.min() - x0), int(sy.min() - y0), int(sx.max() - x0), int(sy.max() - y0))


for part in [g[6:] for g in GROUPS if g.startswith("shoes")]:
    import json
    from concurrent.futures import ThreadPoolExecutor
    f = os.path.join(IMG, "shoes.json"); meta = json.load(open(f)) if part and os.path.exists(f) else {}
    P = [p for p in sorted(glob.glob(RAW + "/shoes/*.jpg")) if part in p]; matte(np.zeros((8, 8, 3), np.uint8))

    def one(p):
        n = os.path.basename(p)[:-4].replace("Yeezy-", "").replace("Boost-", "").lower().replace("-", "_"); o, box = shoe(p); save("shoe_" + n, o); return n, [o.shape[1], o.shape[0], *box]
    with ThreadPoolExecutor(3) as ex: meta.update(ex.map(one, P))
    json.dump(dict(sorted(meta.items())), open(f, "w"), separators=(",", ":"))

if "camp" in GROUPS:
    d = os.path.join(SEQ, "camp"); os.makedirs(d, exist_ok=True)
    f = os.path.join(CLIPS, "doc_how_built_yeezy.mp4")
    # the crowd packed outside a Foot Locker, the camera sweeping along it, cropped below the channel's logo and the uploader's name.
    # the source repeats a picture now and then: those are dropped, and 19 of the rest are taken at even steps (16 a second)
    for o in os.listdir(d): os.remove(os.path.join(d, o))
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", "5.5", "-t", "1.28", "-i", f, "-an", "-vf", "crop=1728:972:192:104,scale=1312:738:flags=lanczos,eq=contrast=1.08:saturation=1.22", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
    v = np.frombuffer(r, np.uint8).reshape(-1, 738, 1312, 3); small = [cv2.resize(x, (160, 90), interpolation=cv2.INTER_AREA).astype(np.float32) for x in v]
    keep = [0] + [i for i in range(1, len(v)) if np.abs(small[i] - small[i - 1]).mean() > 3]
    for i in range(19): cv2.imwrite(os.path.join(d, f"{i + 1:02d}.webp"), v[keep[round(i * (len(keep) - 1) / 18)]], [cv2.IMWRITE_WEBP_QUALITY, 90])
    print("camp", len(os.listdir(d)))

if "people" in GROUPS:
    def frame(clip, t):
        r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(t), "-i", os.path.join(CLIPS, clip), "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True, check=True).stdout
        return cv2.imdecode(np.frombuffer(r, np.uint8), 1)
    for name, clip, t, box in (("smile", "doc_kanye_fashion.mp4", 1713., (420, 20, 920, 720)),
                               ("forbes", "forbes_yeezy_process.mkv", 424., (0, 0, 1240, 1000))):
        im = frame(clip, t); x0, y0, x1, y1 = box; im = im[y0:y1, x0:x1]; m = matte(im); m = np.clip((cv2.GaussianBlur(m, (0, 0), .8) - .35) / .45, 0, 1)
        n, lab, st, _ = cv2.connectedComponentsWithStats((m > .3).astype(np.uint8)); m = m * cv2.dilate((lab == 1 + st[1:, 4].argmax()).astype(np.uint8), np.ones((5, 5), np.uint8))
        im = im.astype(np.float32) / 255
        if name == "forbes": im = np.clip(im * np.array([1.22, 1.06, .98], np.float32) * 1.42, 0, None); im = np.where(im > .7, .7 + .3 * np.tanh((im - .7) / .3), im) ** .82      # shot in low sun: opened up to sit on white
        save("p_" + name, np.dstack([np.clip(im * 1.03, 0, 1) * 255, m * 255]))

if "notes" in GROUPS:
    for n in ("front", "back"):
        im = cv2.imread(f"{RAW}/notes/one_{n}.jpg").astype(np.float32); g = im.mean(2); ys, xs = np.where(g < 205); im = im[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        g = cv2.resize(im.mean(2), (900, 384), interpolation=cv2.INTER_AREA) / 255; lo, hi = np.percentile(g, 2), np.percentile(g, 97); g = np.clip((g - lo) / (hi - lo), 0, 1)
        g = np.clip(.55 * g + .45 * cv2.GaussianBlur(g, (0, 0), 7), 0, 1) ** 1.5                 # the engraving's greys pulled together into a solid frame
        lo, hi = np.array([44, 88, 140], np.float32), np.array([222, 234, 246], np.float32); save("note_" + n, np.dstack([lo + (hi - lo) * g[..., None], np.full(g.shape, 255, np.float32)]))

if "box" in GROUPS:
    r = np.random.default_rng(7); h, w = 760, 1100
    fib = sum(cv2.resize(cv2.GaussianBlur(r.normal(0, 1, (h // s + 1, w // (s * 5) + 1)).astype(np.float32), (0, 0), .8), (w, h), interpolation=cv2.INTER_CUBIC) * k for s, k in ((1, 1.6), (2, 2.2), (5, 1.8)))
    cor = np.sin(np.arange(h) * 2 * np.pi / 13)[:, None] * .9                                     # the corrugation just showing through
    base = np.array([104, 150, 192], np.float32) + (fib + cor)[..., None] * np.array([1., 1.05, 1.1], np.float32); save("card", np.dstack([base, np.full((h, w), 255, np.float32)]))
