#!/usr/bin/env python3
"""Cuts every clip of the montage into 1920x1080 pictures at 24 a second (assets/seq/<shot>/NN.webp).
usage: python3 -I scripts/shots.py <raw folder of kanye-edit> [shot ...]
A shot: source, second, picture list (source frames after that second), crop (zoom, x, y of the middle of the part kept), options."""
import cv2, numpy as np, os, sys, shutil
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "../assets/seq"); W, H = 1920, 1080
SRC = dict(raw="new_rawvision", bol="new_bolqiaaa", iss="new_issa_rho", r01="reel01_DhDyvA4NmrM", r03="reel03_DZDtl_mP_88", r09="reel09_De_lUvFPlVi", r11="reel11_DboIyQ_MIoO",
           r12="reel12_DgWBYfRNbrM", sp="scene_pack", abc="ye_returns_chicago", vma="vma_2009_taylor", gr="edit_i_guess_well_never_know")
r = lambda n, a=0, s=1: [int(round(a + i * s)) for i in range(n)]
SHOTS = {
    # the whole world, lit ... then switched off (the same dome, the same camera place)
    "globe":   ("raw", 1.50, [8, 9, 10, 11], (1, .5, .5)),
    "beams":   ("r12", 3.28, r(3, 0, 3), (1, .5, .55)),
    "crowdc":  ("raw", 24.54, r(3, 2, 4), (1, .5, .5)),
    "earth":   ("r09", 5.21, r(7, 0, 1), (1.02, .5, .5)),
    "dome":    ("r09", 2.80, r(8, 4, 2), (1.02, .5, .5), {"fit": "earth"}),
    "hands":   ("r11", 20.71, r(6, 18, 3), (1, .5, .42)),
    "dark":    ("bol", 14.10, r(4, 0, 1), (1, .5, .55)),
    "sky":     ("r01", 2.33, r(26, 13, 1), (1.04, .5, .43)),
    # he never stopped: a dot on the horizon, bigger at every cut
    "face":    ("r03", 42.36, r(5, 0, 1), (1, .5, .45)),
    "scream":  ("bol", 9.55, r(4, 0, 1), (1, .5, .5)),
    "walk0":   ("r11", 24.58, r(3, 1, 3), (1, .5, .33)),
    "walk1":   ("r12", 14.64, r(3, 3, 3), (1.25, .46, .62)),
    "walk2":   ("r12", 9.04, r(3, 40, 4), (1.42, .42, .55)),
    "walk3":   ("r12", 16.48, r(3, 10, 3), (1.18, .43, .62)),
    "walk4":   ("iss", 24.20, r(2, 0, 2), (1, .56, .58)),
    "walk5":   ("r01", 37.71, [2, 5, 10], (1.06, .53, .55)),
    "walk6":   ("r03", 24.64, r(3, 1, 2), (1, .52, .58), {"flip": 1}),
    "walk7":   ("r03", 41.52, r(2, 3, 2), (1.10, .47, .40)),
    "himself": ("r01", 22.00, r(17, 18, 1), (1, .5, .5)),
    # the cities: six long shots, one for each thing the voice says
    "fill":    ("r01", 26.58, [0, 1, 2, 3, 2, 1, 0, 1, 2, 3, 3, 4, 5] + [6 + .72 * i for i in range(19)], (1, .5, .52)),
    "home":    ("sp", 98.40, r(10, 14, 2.5), (1.33, .5, .36)),
    "bean":    ("sp", 101.30, r(14, 0, 2.5), (1.33, .5, .42)),
    "fans":    ("raw", 12.00, r(14, 0, 1.25), (1, .5, .5)),
    "field":   ("abc", 6.90, r(15, 0, 1.25), (1.05, .5, .47)),
    "disc":    ("r11", 27.54, r(12, 0, 1), (1, .5, .5)),
    # Beyonce's record, 2009 and now
    "vma0":    ("vma", 13.30, r(5, 0, 3), (1.32, .40, .40)),
    "vma1":    ("vma", 13.90, r(7, 0, 3), (1.32, .40, .40)),
    "bey":     ("vma", 16.02, r(10, 0, 2), (1.30, .42, .40)),
    "rain":    ("raw", 4.04, r(5, 0, 4), (1, .5, .5)),
    "rocket":  ("raw", 17.96, r(5, 26, 5), (1.12, .5, .45)),
    "pyro":    ("r09", 23.21, r(4, 2, 6), (1.1, .5, .6)),
    "spark":   ("r12", 14.64, r(3, 14, 4), (1, .5, .5)),
    # the answer: the same arm in the air, 2005 and now
    "grammy":  ("gr", 44.30, r(16, 0, 1.25), (1.29, .42, .388)),
    "fist":    ("r03", 43.60, [10, 10, 9, 9, 8, 8, 7, 7, 6, 6, 5, 5], (1, .5, .5)),
    "alone":   ("r11", 40.29, r(20, 6, 2), (1, .5, .5)),
}
def frames(raw, src, t, idx):
    c = cv2.VideoCapture(os.path.join(raw, SRC[src] + ".mp4")); f = c.get(5); s = round(t * f); lo, hi = int(min(idx)), int(np.ceil(max(idx))); c.set(1, s + lo); o = {}
    for i in range(lo, hi + 1):
        ok, im = c.read()
        if not ok: break
        o[i] = im
    return [o[int(i)] if i == int(i) else cv2.addWeighted(o[int(i)], 1 - i % 1, o[int(i) + 1], i % 1, 0) for i in idx]   # between two source frames: a mix of both
def affine(im, x, y, s, border):   # the picture's middle on (x, y), s output px for each source px
    h, w = im.shape[:2]; k = cv2.INTER_AREA if s < .8 else cv2.INTER_LANCZOS4
    if s < .8: im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); h, w = im.shape[:2]; s = 1
    return cv2.warpAffine(im, np.float32([[s, 0, x - s * w / 2], [0, s, y - s * h / 2]]), (W, H), flags=cv2.INTER_LANCZOS4, borderMode=border)
def cut(raw, name):
    src, t, idx, (z, fx, fy), o = (SHOTS[name] + ({},))[:5]; L = frames(raw, src, t, idx); d = os.path.join(OUT, name); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for j, im in enumerate(L):
        if o.get("flip"): im = im[:, ::-1]
        h, w = im.shape[:2]; cw = min(w, h * W / H) / z; ch = cw * H / W; s = W / cw
        x0, y0 = np.clip(fx * w - cw / 2, 0, w - cw), np.clip(fy * h - ch / 2, 0, h - ch)
        if name == "himself": out = affine(im, 1335, 640, 1.30, cv2.BORDER_REPLICATE)
        elif name == "fist": out = affine(im, 930, 560, 1.18, cv2.BORDER_REPLICATE)
        elif name == "alone": out = affine(im, 1330, 620, 1.0, cv2.BORDER_CONSTANT)
        else: out = affine(im, W / 2 - s * (x0 + cw / 2 - w / 2), H / 2 - s * (y0 + ch / 2 - h / 2), s, cv2.BORDER_REPLICATE)
        if s > 1.2 and name not in ("himself", "fist", "alone"): out = cv2.addWeighted(out, 1.45, cv2.GaussianBlur(out, (0, 0), 1.6), -.45, 0)
        if o.get("fit"): out = cv2.warpAffine(out, FIT, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
        if name == "sky":   # the letters in the clouds are soft anyway: the clip's own blocks smoothed out of them, he and his light left alone
            yy, xx = np.mgrid[:H, :W].astype(np.float32); m = np.clip((np.hypot(xx - 928, yy - 3075) - 2362) / 40, 0, 1); m *= 1 - np.exp(-.5 * (((xx - 930) / 62) ** 4 + ((yy - 690) / 62) ** 4)); q = 11 if j in (5, 6, 7, 8) else 4.5; b = cv2.GaussianBlur(cv2.medianBlur(out, 9), (0, 0), q).astype(np.float32); b = np.clip(b * 1.05 + 1.25 * (b - cv2.GaussianBlur(b, (0, 0), 75)), 0, 190)
            out = np.uint8(np.clip(out * (1 - m[..., None]) + b * m[..., None] + .5, 0, 255))
        cv2.imwrite(os.path.join(d, "%02d.webp" % j), out, [cv2.IMWRITE_WEBP_QUALITY, 88])
    return name, len(L)
FIT = np.float32([[.9715, 0, 9.33], [0, .9715, 9.72]])   # the unlit dome moved onto the lit one: circles fitted to both rims
if __name__ == "__main__":
    raw = sys.argv[1]; names = sys.argv[2:] or list(SHOTS)
    with ThreadPoolExecutor(4) as ex: R = list(ex.map(lambda n: cut(raw, n), names))
    print(len(R), "shots,", sum(n for _, n in R), "pictures")
