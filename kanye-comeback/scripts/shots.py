#!/usr/bin/env python3
"""Cuts every clip of the montage into 1920x1080 pictures at 24 a second (assets/seq/<shot>/NN.webp).
usage: python3 -I scripts/shots.py <raw folder of kanye-edit> [shot ...]
A shot: source, second, pictures, crop (zoom, x, y of the middle of the part kept), options. Pictures as a number: that many, at the clip's
own speed; as a list: those source frames after that second. hold: the camera's own slide and zoom are taken out, measured on everything but
the boxes given (x0, y0, x1, y1 as parts of the frame: the person walking through); keep: how much of them stays."""
import cv2, numpy as np, os, sys, shutil
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "../assets/seq"); W, H = 1920, 1080
SRC = dict(raw="new_rawvision", bol="new_bolqiaaa", iss="new_issa_rho", r01="reel01_DhDyvA4NmrM", r03="reel03_DZDtl_mP_88", r08="reel08_DaO-tPxRHvO", r09="reel09_De_lUvFPlVi", r11="reel11_DboIyQ_MIoO",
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
    "himself": ("r01", 22.75, 17, (1, .5, .5), {"hold": []}),
    # the cities: six long shots, one for each thing the voice says
    "fill":    ("r01", 26.58, [0, 1, 2, 3, 2, 1, 0, 1, 2, 3, 3, 4, 5] + [6 + .72 * i for i in range(19)], (1, .5, .52)),
    "bean":    ("sp", 101.10, 10, (1.40, .5, .42), {"hold": [(.45, .25, .72, 1)]}),
    "chicago": ("sp", 100.47, 14, (1.33, .5, 0), {"order": [0, 1, 1, 2, 2] + r(9, 3)}),  # 12 frames is all there is: held where the red word blinks
    "walkout": ("r08", 8.47, 14, (1, .5, .5), {"hold": [(.40, .2, .66, 1)], "even": 2}),   # from just after a camera flash
    "field":   ("abc", 6.90, 15, (1.05, .5, .47), {"hold": [], "keep": .4}),
    "night1":  ("r11", 28.12, 8, (1, .5, .5), {"hold": []}),
    "night2":  ("raw", 3.28, 8, (1, .5, .5)),
    # Beyonce's record, 2009 and now
    "vma":     ("vma", 14.50, 12, (1.32, .40, .40), {"hold": [(.4, 0, 1, 1)], "even": 0}),
    "bey":     ("vma", 16.02, 10, (1.30, .42, .40), {"hold": []}),
    "rain":    ("raw", 4.50, 6, (1, .5, .5), {"hold": []}),
    "rocket":  ("raw", 18.60, 6, (1.12, .5, .45)),
    "pyro":    ("r09", 24.00, 5, (1.1, .5, .6), {"hold": []}),
    # the answer: the same arm in the air, 2005 and now
    "grammy":  ("gr", 44.30, 16, (1.29, .42, .388), {"patch": (.77, .08, .95, .44)}),   # held on the letters of the wall
    "arm":     ("r03", 11.24, 12, (1, .5, .5), {"hold": [], "even": 0}),
    "alone":   ("r11", 40.54, 20, (1, .5, .5)),
}
def frames(raw, src, t, idx):
    c = cv2.VideoCapture(os.path.join(raw, SRC[src] + ".mp4")); f = c.get(5); s = round(t * f); lo, hi = int(min(idx)), int(np.ceil(max(idx))); c.set(1, s + lo); o = {}
    for i in range(lo, hi + 1):
        ok, im = c.read()
        if not ok: break
        o[i] = im
    return [o[int(i)] if i == int(i) else cv2.addWeighted(o[int(i)], 1 - i % 1, o[int(i) + 1], i % 1, 0) for i in idx]   # between two source frames: a mix of both
def own(raw, src, t, n, order=None):   # n pictures, 24 a second, at the clip's own speed: real frames only
    c = cv2.VideoCapture(os.path.join(raw, SRC[src] + ".mp4")); f = c.get(5); c.set(1, round(t * f)); F = []
    for _ in range(int(n * f / 24 * 1.3) + 3):
        ok, im = c.read()
        if not ok: break
        F.append(im)
    st = f / 24 if f > 29 else 1.
    if f > 29:                    # a film stored at 30 a second repeats every fifth frame or so: without the repeats it is 24 again
        g = [cv2.resize(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY), (480, 270), interpolation=cv2.INTER_AREA).astype(np.float32) for x in F]; d = [np.abs(x - y).mean() for x, y in zip(g, g[1:])]; new = [True] + [x > .25 * np.median(d) for x in d]
        if new.count(False) * 8 > len(new): F = [x for x, k in zip(F, new) if k]; st = 1.
    return [F[i] for i in (order or [int(i * st + .5) for i in range(n)])]
def camera(F, boxes):             # what carries each picture onto the middle one: slide, turn and zoom of everything outside the boxes
    k = 2 if F[0].shape[1] > 1000 else 1; G = [cv2.createCLAHE(3, (8, 8)).apply(cv2.cvtColor(cv2.resize(x, None, fx=1 / k, fy=1 / k, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)) for x in F]; n = len(F); m = n // 2; h, w = G[0].shape; see = np.full((h, w), 255, np.uint8)
    for x0, y0, x1, y1 in boxes: see[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)] = 0
    def go(p, q):
        a = cv2.goodFeaturesToTrack(p, 700, .006, 6, mask=see)
        if a is None or len(a) < 10: return np.eye(3)
        L = dict(winSize=(25, 25), maxLevel=4); b, ok, _ = cv2.calcOpticalFlowPyrLK(p, q, a, None, **L); c, _, _ = cv2.calcOpticalFlowPyrLK(q, p, b, None, **L); g = (ok.ravel() == 1) & (np.linalg.norm((c - a).reshape(-1, 2), axis=1) < .6)
        M = cv2.estimateAffinePartial2D(a[g], b[g], ransacReprojThreshold=1.2, maxIters=4000)[0] if g.sum() > 7 else None; return np.eye(3) if M is None else np.vstack([M, [0, 0, 1]])
    T = [np.eye(3) for _ in F]
    for i in range(m + 1, n): T[i] = T[i - 1] @ np.linalg.inv(go(G[i - 1], G[i]))
    for i in range(m - 1, -1, -1): T[i] = T[i + 1] @ go(G[i], G[i + 1])
    for i in range(n):            # once more against the middle picture itself, so that small errors don't add up
        E = go(G[m], cv2.warpAffine(G[i], T[i][:2], (w, h), borderMode=cv2.BORDER_REPLICATE)); d = np.abs(E - np.eye(3))
        if i != m and d[:2, :2].max() < .03 and d[:2, 2].max() < 14: T[i] = np.linalg.inv(E) @ T[i]
    K = np.diag([k, k, 1.]); return [K @ t @ np.linalg.inv(K) for t in T]
def even(T, deg):                 # the camera's path as one smooth curve: where things stand at many depths, single steps are not to be trusted
    i = np.arange(len(T)); V = np.array([[np.log(np.hypot(t[0, 0], t[1, 0])), np.arctan2(t[1, 0], t[0, 0]), t[0, 2], t[1, 2]] for t in T]); O = []
    for v in V.T:
        if not deg: O.append(np.convolve(np.pad(v, 1, "edge"), np.ones(3) / 3, "valid")); continue   # 0: only the single steps rounded off
        ok = np.ones(len(v), bool)
        for _ in range(3): c = np.polyfit(i[ok], v[ok], deg); e = np.abs(np.polyval(c, i) - v); ok = e <= max(np.percentile(e, 75), 1e-9)
        O.append(np.polyval(c, i))
    return [np.array([[np.exp(a) * np.cos(b), -np.exp(a) * np.sin(b), x], [np.exp(a) * np.sin(b), np.exp(a) * np.cos(b), y], [0, 0, 1]]) for a, b, x, y in zip(*O)]
def slide(F, box):                # only the slide, measured on one patch of the background
    x0, y0, x1, y1 = [int(v * q) for v, q in zip(box, (F[0].shape[1], F[0].shape[0]) * 2)]; g = [cv2.GaussianBlur(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (0, 0), 2) for f in F]; m = len(F) // 2; t = g[m][y0:y1, x0:x1]; o = []
    for q in g: a, b = max(0, x0 - 160), max(0, y0 - 160); z = cv2.minMaxLoc(cv2.matchTemplate(q[b:y1 + 160, a:x1 + 160], t, cv2.TM_CCOEFF_NORMED))[3]; o.append(np.array([[1, 0, x0 - a - z[0]], [0, 1, y0 - b - z[1]], [0, 0, 1.]]))
    return o
def part(t, keep):
    s, a = np.hypot(t[0, 0], t[1, 0]) ** (1 - keep), np.arctan2(t[1, 0], t[0, 0]) * (1 - keep); return np.array([[s * np.cos(a), -s * np.sin(a), t[0, 2] * (1 - keep)], [s * np.sin(a), s * np.cos(a), t[1, 2] * (1 - keep)], [0, 0, 1]])
def crop(size, T, z, fx, fy):     # the part kept, inside every picture once they lie still
    w, h = size; q = np.array([t @ np.array([[0, w, 0, w], [0, 0, h, h], [1, 1, 1, 1]], float) for t in T]); x0, y0 = q[:, 0, [0, 2]].max() + 2, q[:, 1, [0, 1]].max() + 2; x1, y1 = q[:, 0, [1, 3]].min() - 2, q[:, 1, [2, 3]].min() - 2
    if len(T) == 1 or all(np.allclose(t, np.eye(3)) for t in T): x0, y0, x1, y1 = 0, 0, w, h
    cw = min(min(w, h * W / H) / z, x1 - x0, (y1 - y0) * W / H); ch = cw * H / W; cx, cy = np.clip(fx * w, x0 + cw / 2, x1 - cw / 2), np.clip(fy * h, y0 + ch / 2, y1 - ch / 2); s = W / cw; return np.array([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy], [0, 0, 1]])
def steady(raw, name):
    src, t, n, (z, fx, fy), o = (SHOTS[name] + ({},))[:5]; F = own(raw, src, t, n, o.get("order")); h, w = F[0].shape[:2]; T = slide(F, o["patch"]) if "patch" in o else camera(F, o["hold"]) if "hold" in o else [np.eye(3)] * n
    if "even" in o: T = even(T, o["even"])
    T = [part(m, o.get("keep", 0)) for m in T]
    at = {"himself": (1335, 640, 1.30, cv2.BORDER_REPLICATE), "alone": (1330, 620, 1.0, cv2.BORDER_CONSTANT)}.get(name)   # these two stand to the right of their words
    S = np.array([[at[2], 0, at[0] - at[2] * w / 2], [0, at[2], at[1] - at[2] * h / 2], [0, 0, 1]]) if at else crop((w, h), T, z, fx, fy); d = os.path.join(OUT, name); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for j, (im, t) in enumerate(zip(F, T)):
        M = S @ t; big = max(1, w / 1920)
        if big > 1.3: im = cv2.resize(im, None, fx=1 / big, fy=1 / big, interpolation=cv2.INTER_AREA); M = M @ np.diag([big, big, 1])
        out = cv2.warpAffine(im, M[:2], (W, H), flags=cv2.INTER_LANCZOS4, borderMode=at[3] if at else cv2.BORDER_REPLICATE)
        if S[0, 0] > 1.2 and not at: out = cv2.addWeighted(out, 1.45, cv2.GaussianBlur(out, (0, 0), 1.6), -.45, 0)
        cv2.imwrite(os.path.join(d, "%02d.webp" % j), out, [cv2.IMWRITE_WEBP_QUALITY, 88])
    a, b = T[0], T[-1]; return name, n, "taken out: %3.0f px, %+.1f %% zoom; enlarged %.2f" % (np.hypot(*(a - b)[:2, 2]) / w * W, 100 * (a[0, 0] / b[0, 0] - 1), S[0, 0] * w / W)
def affine(im, x, y, s, border):   # the picture's middle on (x, y), s output px for each source px
    h, w = im.shape[:2]; k = cv2.INTER_AREA if s < .8 else cv2.INTER_LANCZOS4
    if s < .8: im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); h, w = im.shape[:2]; s = 1
    return cv2.warpAffine(im, np.float32([[s, 0, x - s * w / 2], [0, s, y - s * h / 2]]), (W, H), flags=cv2.INTER_LANCZOS4, borderMode=border)
def cut(raw, name):
    if isinstance(SHOTS[name][2], int): return steady(raw, name)
    src, t, idx, (z, fx, fy), o = (SHOTS[name] + ({},))[:5]; L = frames(raw, src, t, idx); d = os.path.join(OUT, name); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for j, im in enumerate(L):
        if o.get("flip"): im = im[:, ::-1]
        h, w = im.shape[:2]; cw = min(w, h * W / H) / z; ch = cw * H / W; s = W / cw
        x0, y0 = np.clip(fx * w - cw / 2, 0, w - cw), np.clip(fy * h - ch / 2, 0, h - ch)
        out = affine(im, W / 2 - s * (x0 + cw / 2 - w / 2), H / 2 - s * (y0 + ch / 2 - h / 2), s, cv2.BORDER_REPLICATE)
        if s > 1.2: out = cv2.addWeighted(out, 1.45, cv2.GaussianBlur(out, (0, 0), 1.6), -.45, 0)
        if o.get("fit"): out = cv2.warpAffine(out, FIT, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
        if name == "sky":   # the letters in the clouds are soft anyway: the clip's own blocks smoothed out of them, he and his light left alone
            yy, xx = np.mgrid[:H, :W].astype(np.float32); m = np.clip((np.hypot(xx - 928, yy - 3075) - 2362) / 40, 0, 1); m *= 1 - np.exp(-.5 * (((xx - 930) / 62) ** 4 + ((yy - 690) / 62) ** 4)); q = 11 if j in (5, 6, 7, 8) else 4.5; b = cv2.GaussianBlur(cv2.medianBlur(out, 9), (0, 0), q).astype(np.float32); b = np.clip(b * 1.05 + 1.25 * (b - cv2.GaussianBlur(b, (0, 0), 75)), 0, 190)
            out = np.uint8(np.clip(out * (1 - m[..., None]) + b * m[..., None] + .5, 0, 255))
        cv2.imwrite(os.path.join(d, "%02d.webp" % j), out, [cv2.IMWRITE_WEBP_QUALITY, 88])
    return name, len(L), ""
FIT = np.float32([[.9715, 0, 9.33], [0, .9715, 9.72]])   # the unlit dome moved onto the lit one: circles fitted to both rims
if __name__ == "__main__":
    raw = sys.argv[1]; names = sys.argv[2:] or list(SHOTS)
    with ThreadPoolExecutor(4) as ex: R = list(ex.map(lambda n: cut(raw, n), names))
    print("\n".join("%-8s %2d  %s" % x for x in R if x[2])); print(len(R), "shots,", sum(x[1] for x in R), "pictures")
