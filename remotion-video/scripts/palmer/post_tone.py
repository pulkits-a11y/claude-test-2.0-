"""Lift the face/hardware library toward the reference's tone (lighter mids, black floor ~18, stronger cyan).
Idempotent: files already processed are listed in <lib>/tone_done.json.
usage: python3 -I post_tone.py <libdir>
"""
import sys, os, glob, json
import numpy as np, cv2
lib = sys.argv[1]
donef = f"{lib}/tone_done.json"
done = set(json.load(open(donef))) if os.path.exists(donef) else set()
x = np.arange(256) / 255.0
LUT_PH = np.clip((0.90 * x ** 0.80 + 0.07) * 255, 0, 255).astype(np.float32)
LUT_TR = np.clip((0.94 * x + 0.05) * 255, 0, 255).astype(np.float32)

def tone(bgr, photo):
    lut = LUT_PH if photo else LUT_TR
    out = lut[bgr]  # per channel
    b, g, r = out[..., 0], out[..., 1], out[..., 2]
    k = g - r
    gain = 1.35 if photo else 1.2
    r2 = np.clip(g - k * gain, 0, 255)
    gb = (g + b) / 2
    return np.dstack([gb, gb, r2]).clip(0, 255).astype(np.uint8)

n = 0
files = sorted(glob.glob(f"{lib}/faces/*.webp")) + sorted(glob.glob(f"{lib}/hw/*.jpg"))
for f in files:
    key = os.path.relpath(f, lib)
    if key in done or "_col." in f:
        continue
    photo = "_ph." in f
    if f.endswith(".webp"):
        a = cv2.imread(f, cv2.IMREAD_UNCHANGED)
        if a is None or a.ndim != 3:
            continue
        rgb = tone(a[..., :3], photo)
        out = np.dstack([rgb, a[..., 3]]) if a.shape[2] == 4 else rgb
        cv2.imwrite(f, out, [cv2.IMWRITE_WEBP_QUALITY, 84])
    else:
        a = cv2.imread(f)
        if a is None:
            continue
        cv2.imwrite(f, tone(a, photo), [cv2.IMWRITE_JPEG_QUALITY, 88])
    done.add(key)
    n += 1
json.dump(sorted(done), open(donef, "w"))
print("toned", n, "total", len(done))
