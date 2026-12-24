#!/usr/bin/env python3
"""Cal AI's logo as outlines (assets/logo.json): the apple and the wordmark traced from the company's own ad (calai-edit/raw/reel09, the end card),
twenty frames laid over each other to a fraction of a pixel. Units: the apple is 100 high; x to the right, y down, the apple's middle at 0, 0.
usage: python3 -I scripts/logo.py ../calai-edit/raw/reel09_DW-kmajjqiR.mp4"""
import cv2, json, os, sys, numpy as np
c = cv2.VideoCapture(sys.argv[1]); f = c.get(5); c.set(1, int(8.75 * f)); A = []
for _ in range(27): A.append(cv2.cvtColor(c.read()[1], cv2.COLOR_BGR2GRAY)[330:680, 660:1260].astype(np.float32))
R = A[-1]; S = 8; acc = 0; n = 0
for a in A:      # every frame moved onto the last one
    M = np.eye(2, 3, dtype=np.float32); (dx, dy), _ = cv2.phaseCorrelate(cv2.GaussianBlur(255 - R, (0, 0), 2).astype(np.float64), cv2.GaussianBlur(255 - a, (0, 0), 2).astype(np.float64)); M[0, 2], M[1, 2] = dx, dy
    try: cc, M = cv2.findTransformECC(255 - R, 255 - a, M, cv2.MOTION_AFFINE, (3, 80, 1e-6), None, 3)
    except cv2.error: continue
    if cc < .985: continue
    M[:, 2] += M[:, :2] @ np.array([.5 / S - .5] * 2) + (.5 - .5 / S) * 0; M[:, :2] /= S; acc = acc + cv2.warpAffine(a, M, (R.shape[1] * S, R.shape[0] * S), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE); n += 1
g = acc / n; g = (g - g.min()) / (np.percentile(g, 98) - g.min()); g = cv2.GaussianBlur(g, (0, 0), S * .22); m = (g < .5).astype(np.uint8); cs, h = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); L = []
def fair(p, s):      # smoothed along the outline, but not across corners
    n = len(p); d = 9 * S // 4; a = p - np.roll(p, d, 0); b = np.roll(p, -d, 0) - p; t = np.abs(np.angle(np.exp(1j * (np.arctan2(b[:, 1], b[:, 0]) - np.arctan2(a[:, 1], a[:, 0]))))); w = np.clip((t - .55) / .5, 0, 1)
    k = int(6 * s) | 1; e = np.exp(-.5 * ((np.arange(k) - k // 2) / s) ** 2); e /= e.sum(); q = np.stack([np.convolve(np.r_[p[-k:, i], p[:, i], p[:k, i]], e, "same")[k:-k] for i in (0, 1)], 1); w = cv2.GaussianBlur(w.astype(np.float32)[:, None], (1, 0), 2)[:, 0][:, None] if 0 else w[:, None]; return p * w + q * (1 - w)
for i, c_ in enumerate(cs):
    if cv2.contourArea(c_) < 250 * S * S / 8: continue
    q = fair(c_[:, 0].astype(float), S * 1.5) / S; e = cv2.approxPolyDP((q * 256).astype(np.int32)[:, None], 256 * .014, True)[:, 0] / 256; L.append((q[:, 0].min(), int(h[0][i][3] >= 0), e))
L.sort(key=lambda o: o[0]); a = L[0][2]; mx, my = (a.min(0) + a.max(0)) / 2; k = 100 / (a[:, 1].max() - a[:, 1].min())
J = dict(apple=np.round((a - [mx, my]) * k, 3).tolist(), word=[dict(hole=o, p=np.round((p - [mx, my]) * k, 3).tolist()) for _, o, p in L[1:]]); w = np.concatenate([p for _, _, p in L]); J["box"] = np.round(np.r_[(w.min(0) - [mx, my]) * k, (w.max(0) - [mx, my]) * k], 2).tolist()
json.dump(J, open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/logo.json"), "w")); print(n, "frames;", len(a), "points in the apple;", "box", J["box"])
if len(sys.argv) > 2:
    s = 9; W = int((J["box"][2] - J["box"][0] + 12) * s); im = np.full((int(112 * s), W), 255, np.uint8); T = lambda p: [np.round((np.array(p) - J["box"][:2] + 6) * s * 16).astype(np.int32)]; cv2.fillPoly(im, T(J["apple"]), 25, cv2.LINE_AA, 4)
    for o in J["word"]: cv2.fillPoly(im, T(o["p"]), 255 if o["hole"] else 25, cv2.LINE_AA, 4)
    cv2.imwrite(sys.argv[2], im)
