"""The "a man worth around $150 billion" plate: HBO's shot of Buffett at his office desk (Becoming Warren Buffett).
usage: python3 -I prep_desk.py <clips_dir> <public_buffett_dir> <modnet.onnx>
- seq/desk/      colour plate, 1920x1080, 30 fps (HBO bug removed)
- seq/desk_bw/   contrasty cool black and white (the reference's set look)
- seq/desk_matte/ Buffett's matte per frame (white, alpha), 960x540
- paint/d_blue_NN, d_orange_NN, d_red_NN : growing spills for this set, 960x540
"""
import sys, os, glob, shutil, subprocess
import numpy as np, cv2

src, pub, modnet_path = sys.argv[1:4]
W, H = 960, 540

for d in ("desk", "desk_bw", "desk_matte"):
    shutil.rmtree(f"{pub}/seq/{d}", ignore_errors=True)
    os.makedirs(f"{pub}/seq/{d}")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "8.74", "-t", "3.15", "-i", f"{src}/hbo_becoming.mp4",
                "-vf", "delogo=x=1098:y=612:w=180:h=107,delogo=x=1:y=638:w=120:h=80,scale=1920:1080:flags=lanczos,unsharp=5:5:0.6",
                "-q:v", "2", "-start_number", "0", f"{pub}/seq/desk/f%03d.jpg"], check=True)
frames = sorted(glob.glob(f"{pub}/seq/desk/f*.jpg"))

import onnxruntime as ort
sess = ort.InferenceSession(modnet_path, providers=["CPUExecutionProvider"])
inp = sess.get_inputs()[0].name
for f in frames:
    im = cv2.imread(f)
    name = os.path.basename(f)
    # black and white: contrasty, deep blacks, a touch cool, like the reference's debate set
    x = im.astype(np.float32) / 255
    l = 0.27 * x[..., 2] + 0.62 * x[..., 1] + 0.11 * x[..., 0]
    l = np.clip((l - 0.04) / 0.86, 0, 1)
    l = l * l * (3 - 2 * l) * 0.35 + l * 0.65  # s-curve
    bw = np.dstack([l * 1.02, l, l * 0.97])
    cv2.imwrite(f"{pub}/seq/desk_bw/{name}", (bw.clip(0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
    # Buffett's matte
    y = cv2.resize(im, (672, 384), interpolation=cv2.INTER_AREA)[:, :, ::-1].astype(np.float32)
    y = (y / 255.0 - 0.5) / 0.5
    m = sess.run(None, {inp: y.transpose(2, 0, 1)[None]})[0][0, 0]
    m = cv2.resize(m, (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 1)
    m[:, 470:] = 0  # only the man (the photos on the wall are not him)
    m = cv2.GaussianBlur(m, (0, 0), 0.8)
    cv2.imwrite(f"{pub}/seq/desk_matte/{name[:-4]}.png", np.dstack([np.full((H, W, 3), 255, np.uint8), (m * 255).astype(np.uint8)]))
print("desk plate", len(frames))


def noise_field(h, w, scale, seed):
    r = np.random.default_rng(seed)
    small = r.random((max(2, h // scale), max(2, w // scale))).astype(np.float32)
    return cv2.resize(small, (w, h), interpolation=cv2.INTER_CUBIC)


def blob(cx, cy, rx, ry, seed, rough=0.28, drops=14):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    ang = np.arctan2((yy - cy) / ry, (xx - cx) / rx)
    d = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
    r = np.random.default_rng(seed)
    wob = np.zeros_like(d)
    for k, a in ((3, 0.12), (5, 0.08), (9, 0.05), (17, 0.03)):
        wob += a * np.sin(k * ang + r.uniform(0, 6.28))
    edge = 1 + wob + rough * (noise_field(H, W, 9, seed) - 0.5)
    m = (d < edge).astype(np.float32)
    for _ in range(drops):
        a = r.uniform(0, 6.28)
        dist = r.uniform(1.0, 1.45)
        cv2.circle(m, (int(cx + np.cos(a) * rx * dist), int(cy + np.sin(a) * ry * dist)), int(r.uniform(2.5, 8)), 1.0, -1, cv2.LINE_AA)
    return m


def grow(final, cx, cy, n, seed):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    dmax = float(d[final > 0.5].max())
    nz = noise_field(H, W, 14, seed) * 0.35 * dmax
    out = []
    for i in range(n):
        p = 1 - (1 - (i + 1) / n) ** 2.2  # fast splash, slow creep
        out.append(cv2.GaussianBlur(final * ((d + nz) < p * dmax * 1.35).astype(np.float32), (0, 0), 0.7))
    return out


def save_seq(prefix, frames_):
    os.makedirs(f"{pub}/paint", exist_ok=True)
    for i, m in enumerate(frames_):
        cv2.imwrite(f"{pub}/paint/{prefix}_{i:02d}.png", np.dstack([np.full((H, W, 3), 255, np.uint8), (m.clip(0, 1) * 255).astype(np.uint8)]))


# blue: on the wall and shelves behind the label (label centre ~ (560, 205) at half size), reaching behind his shoulder
save_seq("d_blue", grow(np.clip(blob(565, 205, 205, 122, 31) + blob(450, 268, 95, 70, 32, drops=6) + blob(690, 140, 100, 62, 33, drops=5), 0, 1), 555, 210, 14, 41))
# orange: the desk top and front (the reference's painted podiums), two splashes and two round spots
desk = np.zeros((H, W), np.float32)
cv2.fillPoly(desk, [np.array([[0, 405], [370, 395], [700, 392], [W, 400], [W, H], [0, H]], np.int32)], 1.0)
orange = np.clip((blob(260, 455, 230, 70, 34) + blob(690, 450, 240, 70, 35)) * desk + blob(150, 500, 30, 30, 36, rough=0.1, drops=0) + blob(820, 492, 26, 26, 37, rough=0.1, drops=0), 0, 1)
save_seq("d_orange", grow(orange, 300, 455, 14, 42))
# red: a streak along the bottom edge
red = np.zeros((H, W), np.float32)
cv2.fillPoly(red, [np.array([[0, 526], [W, 518], [W, H], [0, H]], np.int32)], 1.0)
red = np.clip(red * (noise_field(H, W, 6, 43) > 0.25), 0, 1)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
save_seq("d_red", [red * (xx < (i + 1) / 8 * W * 1.1) for i in range(8)])
print("desk paint written")
