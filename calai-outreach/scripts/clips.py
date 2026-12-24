#!/usr/bin/env python3
"""The moving pictures, one for each of the film's 16 steps a second, every clip at its own speed.
  assets/seq/crowd/NN.webp   48 creators at one moment, 2080 x 1296: 24 tiles of 208 x 432 (ten to a row), then 24 of 104 x 216 beside the last four
  assets/seq/hero/NN.webp    the creator the crowd shot starts on, large;   seq/signed, seq/alfie: the phone that stays, Alfie talking
usage: python3 -I scripts/clips.py <calai-edit/raw> <stock dir> [crowd] [hero] [signed] [alfie]       (scripts/fetch_stock.sh downloads the stock clips)"""
import cv2, glob, os, shutil, sys
import numpy as np
from concurrent.futures import ThreadPoolExecutor
RAW, STOCK = sys.argv[1:3]; SEQ = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/seq"); STEPS = 58
# name (a Drive reel or a Mixkit number): the second it starts at. The first 24 are the ones that come close to the camera
NEAR = [("reel07", 0.05), ("reel02", 0.0), ("42323", 11.4), ("52082", 3.4), ("reel08", 0.1), ("41332", 6.4), ("42319", 10.0), ("reel06", 0.2), ("42305", 0.4), ("12165", 7.6), ("51183", 3.8), ("40788", 2.6), ("reel03", 0.0), ("51772", 1.6), ("51255", 3.6), ("42306", 0.4),
        ("44599", 6.6), ("40274", 0.2), ("reel01", 3.3), ("34487", 0.9), ("40157", 1.0), ("42320", 2.0), ("52080", 6.8), ("reel05", 9.6)]
FAR = [("43391", 1.8), ("40776", 5.6), ("42309", 1.8), ("41016", 0.2), ("51771", 1.4), ("40028", 0.4), ("41333", 8.6), ("26097", 0.6), ("41358", 0.6), ("42540", 1.6), ("43394", 1.4), ("41336", 4.8), ("51292", 1.6), ("43555", 0.8), ("42316", 2.8), ("52079", 0.8), ("4954", 5.0), ("42304", 0.6), ("40246", 0.4), ("43270", 0.7), ("40787", 1.6), ("41355", 9.6), ("5057", 7.8), ("5065", 0.6)]
path = lambda n: sorted(glob.glob(f"{RAW}/{n}*") if n.startswith(("reel", "pod")) else [f"{STOCK}/{n}.mp4"])[0]


def take(name, t, n, w, h, fx=.5, fy=.5, z=1.):
    """n pictures, 16 a second, filled into w x h; a clip that ends goes back the way it came"""
    c = cv2.VideoCapture(path(name)); f = c.get(5); c.set(1, round(t * f)); at = [round(i * f / 16) for i in range(n)]; F = {}
    for i in range(at[-1] + 1):
        ok, im = c.read()
        if not ok: break
        if i in at: H, W = im.shape[:2]; s = max(w / W, h / H) * z; cw, ch = w / s, h / s; x = np.clip(fx * W - cw / 2, 0, W - cw); y = np.clip(fy * H - ch / 2, 0, H - ch); F[i] = cv2.warpAffine(cv2.GaussianBlur(im, (0, 0), .45 / s) if s < .7 else im, np.float32([[s, 0, -x * s], [0, s, -y * s]]), (w, h), flags=cv2.INTER_LINEAR)
    k = sorted(F); return [F[a] if a in F else F[k[max(0, 2 * len(k) - 2 - j) if j < 2 * len(k) else 0]] for j, a in enumerate(at)]


def save(name, L, q):
    d = os.path.join(SEQ, name); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i, im in enumerate(L): cv2.imwrite(f"{d}/{i:02d}.webp", im, [cv2.IMWRITE_WEBP_QUALITY, q])
    print(f"{name:7s} {len(L)} pictures {L[0].shape[1]}x{L[0].shape[0]}  {sum(os.path.getsize(p) for p in glob.glob(d + '/*')) / 1e6:.1f} MB", flush=True)


def lift(L):      # dark clips lose themselves on small screens: their middle tones come up to a common level
    m = np.mean([cv2.cvtColor(x, cv2.COLOR_BGR2GRAY).mean() for x in L[::8]]); g = np.clip(np.log(104 / 255) / np.log(max(m, 20) / 255), .62, 1.08); t = (255 * (np.arange(256) / 255) ** g).astype(np.uint8); return [cv2.LUT(x, t) for x in L]


W = sys.argv[3:] or ["crowd", "hero", "signed", "alfie"]
if "crowd" in W:
    with ThreadPoolExecutor(3) as ex: A = list(ex.map(lambda a: lift(take(*a, STEPS, 208, 432)), NEAR)); B = list(ex.map(lambda a: lift(take(*a, STEPS, 104, 216)), FAR))
    O = []
    for i in range(STEPS):
        s = np.zeros((1296, 2080, 3), np.uint8)
        for j in range(24): y, x = divmod(j, 10); s[y * 432:y * 432 + 432, x * 208:x * 208 + 208] = A[j][i]; y, x = divmod(j, 12); s[864 + y * 216:1080 + y * 216, 832 + x * 104:936 + x * 104] = B[j][i]
        O.append(s)
    save("crowd", O, 66)
if "hero" in W: save("hero", take("reel07", .05, 22, 416, 864), 84)
if "signed" in W: save("signed", take("reel07", 6.1, 36, 416, 864, .52), 84)
if "alfie" in W: save("alfie", take("pod_marketing_genius", 492.6, 30, 1000, 562, .5, .5), 86)
