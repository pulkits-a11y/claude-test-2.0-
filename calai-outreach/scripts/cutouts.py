#!/usr/bin/env python3
"""The Blender renders made ready for the canvas: trimmed, the wide soft shadow kept only close to the object, scaled, with where the object stands.
  assets/img/<name>.webp and assets/img/cut.json: name -> [width, height, x0, y0, x1, y1] of the object inside its picture
usage: python3 -I scripts/cutouts.py <render dir> [name prefix ...]"""
import cv2, glob, json, os, sys
import numpy as np
from concurrent.futures import ThreadPoolExecutor
SRC = sys.argv[1]; OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/img"); J = os.path.join(OUT, "cut.json"); os.makedirs(OUT, exist_ok=True)
#        height of the object in the picture that is saved (1080p pixels, a little above its largest use), shadow
SIZE = dict(as_=(420, 1), hero_=(700, 1), cr_=(500, 1), body_=(640, 1), cal_=(400, 1), envelope_=(420, 0), box=(460, 1), phone_=(760, 1))


def one(f):
    n = os.path.basename(f)[:-4]; k = next((k for k in SIZE if n.startswith(k)), None)
    if not k: return None
    H, sh = SIZE[k]; a = cv2.imread(f, cv2.IMREAD_UNCHANGED).astype(np.float32); al = a[..., 3] / 255; m = (al > .93).astype(np.uint8); c, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    keep = [i for i in range(1, c) if st[i, 4] > 60]; o = np.isin(lab, keep).astype(np.uint8); ys, xs = np.where(o); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; h = y1 - y0
    d = cv2.distanceTransform(1 - cv2.dilate(o, np.ones((3, 3), np.uint8)), cv2.DIST_L2, 5) / h; w = np.exp(-(d / .055) ** 1.25) if sh else (d < .004).astype(np.float32); yy = np.arange(a.shape[0])[:, None]; near = (d < .004).astype(np.float32); air = np.clip((yy - (y1 - .24 * h)) / (.17 * h), 0, 1); w = np.maximum(near, w * air * air * (3 - 2 * air) * np.clip((.112 - d) / .05, 0, 1))      # no shadow on the air above, none at the picture's edge
    edge = cv2.dilate(o, np.ones((5, 5), np.uint8)); al = np.where(edge > 0, al, al * w * .85); al[al < .012] = 0
    a[..., :3] = 255 * (a[..., :3] / 255) ** (1.32 if n.startswith("cal_") else 1.13)      # deeper blacks, a truer red
    p = int(.12 * h) if sh else 3; X0, X1, Y0, Y1 = max(0, x0 - p), min(a.shape[1], x1 + p), max(0, y0 - 4), min(a.shape[0], y1 + p); q = np.dstack([a[..., :3], al * 255])[Y0:Y1, X0:X1]; s = min(1., H / h); pm = q.copy(); pm[..., :3] *= q[..., 3:] / 255
    pm = cv2.resize(pm, (round(pm.shape[1] * s), round(pm.shape[0] * s)), interpolation=cv2.INTER_AREA); q = pm.copy(); q[..., :3] = np.where(pm[..., 3:] > .5, pm[..., :3] * 255 / np.maximum(pm[..., 3:], .5), 0); cv2.imwrite(f"{OUT}/{n}.webp", np.clip(q + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 92])
    if n.startswith("cr_"):      # the same figure in white plaster, for the 99 who did not sign
        g = cv2.cvtColor(np.clip(q[..., :3], 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32); g = np.where(q[..., 3] > 235, 214 + (g - 140) * .27, g); e = cv2.resize(np.dstack([g * 1.004, g * .996, g, q[..., 3]]), None, fx=.62, fy=.62, interpolation=cv2.INTER_AREA); cv2.imwrite(f"{OUT}/{n}_g.webp", np.clip(e, 0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 90])
    return n, [pm.shape[1], pm.shape[0]] + [round(float(v), 1) for v in ((x0 - X0) * s, (y0 - Y0) * s, (x1 - X0) * s, (y1 - Y0) * s)], (X0, Y0, s)


F = sorted(glob.glob(SRC + "/*.png")); F = [f for f in F if len(sys.argv) < 3 or os.path.basename(f).startswith(tuple(sys.argv[2:]))]
with ThreadPoolExecutor(4) as ex: R = [r for r in ex.map(one, F) if r]
C = json.load(open(J)) if os.path.exists(J) else {}; C.update({n: v for n, v, _ in R}); C.update({n + "_g": [round(x * .62, 1) for x in v] for n, v, _ in R if n.startswith("cr_")}); pj = SRC + "/phone.json"
if os.path.exists(pj):      # the corners of the phone's screen, in the trimmed picture
    P = json.load(open(pj)); sc = {n: t for n, _, t in R if n.startswith("phone_")}
    for n, (X0, Y0, s) in sc.items(): g = cv2.imread(f"{SRC}/{n}.png", -1).shape[1] / P["size"][0]; C["screen_" + n[6:]] = [[round((x * g - X0) * s, 2), round((y * g - Y0) * s, 2)] for x, y in P["corners"][n[6:]]]
json.dump(C, open(J, "w")); print(len(R), "cut out;", round(sum(os.path.getsize(p) for p in glob.glob(OUT + "/*.webp")) / 1e6, 1), "MB in all")
