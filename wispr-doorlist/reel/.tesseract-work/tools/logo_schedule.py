"""Choose the RawCanvas logo colour per screen from a render WITHOUT the logo.

usage: python3 logo_schedule.py RENDER.mp4   -> writes build/logo_schedule.json [[a, e, 'white'|'black'], ...]
Mean luminance of the area behind the wordmark (padded); black logo when the ground is light. A lone frame (a flash
or a negative) takes its neighbours' colour; segments shorter than 4 frames merge into their neighbour.
"""
import json, subprocess, sys
import numpy as np

src = sys.argv[1]
W, H = 1280, 720
k = W / 1920
x0, x1, y0, y1 = int(40 * k), int(300 * k), int(36 * k), int(92 * k)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                     capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)[:, y0:y1, x0:x1].astype(np.float32) / 255
lum = (0.2126 * fr[..., 0] + 0.7152 * fr[..., 1] + 0.0722 * fr[..., 2])
m = lum.mean(axis=(1, 2))
p90 = np.percentile(lum.reshape(len(lum), -1), 90, axis=1)
light = (0.65 * m + 0.35 * p90) > 0.5
n = len(light)
med = light.copy()
for i in range(1, n - 1):                      # a lone frame (flash, negative) takes its neighbours' colour
    if med[i - 1] == light[i + 1] != light[i]:
        med[i] = med[i - 1]
segs = []
for i, v in enumerate(med):
    if segs and segs[-1][2] == v:
        segs[-1][1] = i + 1
    else:
        segs.append([i, i + 1, v])
changed = True
while changed and len(segs) > 1:
    changed = False
    for j, (a, e, v) in enumerate(segs):
        if e - a < 4:
            if j == 0:
                segs[1][0] = a
            else:
                segs[j - 1][1] = e
            segs.pop(j)
            changed = True
            break
    merged = []
    for sg in segs:
        if merged and merged[-1][2] == sg[2]:
            merged[-1][1] = sg[1]
        else:
            merged.append(list(sg))
    segs = merged
END = 988
segs[-1][1] = END
out = [[int(a), int(e), 'black' if v else 'white'] for a, e, v in segs]
# v10: hand overrides for steady motion-graphics grounds the 0.5 luminance threshold gets wrong
# (distribution.png under the S8 grid sits at 0.46, mid-grey with blind shadows: black has ~5x the contrast of white)
OVERRIDES = []                 # v11: S8's page is dark now (was [(584, 620, 'black')])
for oa, oe, ov in OVERRIDES:
    res = []
    for a, e, v in out:
        if e <= oa or a >= oe:
            res.append([a, e, v])
            continue
        if a < oa:
            res.append([a, oa, v])
        if e > oe:
            res.append([oe, e, v])
    res.append([oa, oe, ov])
    res.sort()
    out = []
    for sg in res:
        if out and out[-1][2] == sg[2] and out[-1][1] == sg[0]:
            out[-1][1] = sg[1]
        else:
            out.append(sg)
json.dump(out, open('/home/user/claude-test-2.0-/wispr-doorlist/reel/.tesseract-work/build/logo_schedule.json', 'w'))
for a, e, v in out:
    print(f'{a:4d}-{e - 1:4d} {v:5s}  mean lum {m[a:e].mean():.2f}')
