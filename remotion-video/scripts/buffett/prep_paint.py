"""Assets for the "a man worth around $150 billion" paint scene and the collage photos.
usage: python3 -I prep_paint.py <public_buffett_dir> <modnet.onnx> <photos_dir>
- seq/agm_matte/fNNN.png  : MODNet person matte of every meeting-plate frame (white, alpha = matte), 960x540
- paint/blue_NN.png, paint/orange_NN.png, paint/red_NN.png : growing paint-spill masks (white, alpha), 960x540
- tex/static_N.png        : TV static frames for the exit
- photos/*.jpg            : the Drive photos used as collage tiles (long side 1280)
"""
import sys, os, glob, shutil
import numpy as np, cv2

pub, modnet_path, photos_dir = sys.argv[1:4]
W, H = 960, 540
rng = np.random.default_rng(11)

# ---------------- person mattes ----------------
import onnxruntime as ort
sess = ort.InferenceSession(modnet_path, providers=["CPUExecutionProvider"])
inp = sess.get_inputs()[0].name
os.makedirs(f"{pub}/seq/agm_matte", exist_ok=True)
frames = sorted(glob.glob(f"{pub}/seq/agm/f*.jpg"))
for f in frames:
    im = cv2.imread(f)
    x = cv2.resize(im, (672, 384), interpolation=cv2.INTER_AREA)[:, :, ::-1].astype(np.float32)
    x = (x / 255.0 - 0.5) / 0.5
    m = sess.run(None, {inp: x.transpose(2, 0, 1)[None]})[0][0, 0]
    m = cv2.resize(m, (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 1)
    m = cv2.GaussianBlur(m, (0, 0), 0.8)
    out = np.dstack([np.full((H, W, 3), 255, np.uint8), (m * 255).astype(np.uint8)])
    cv2.imwrite(f"{pub}/seq/agm_matte/{os.path.basename(f)[:-4]}.png", out)
print("mattes", len(frames))


# ---------------- paint spills ----------------
def noise_field(h, w, scale, seed):
    r = np.random.default_rng(seed)
    small = r.random((max(2, h // scale), max(2, w // scale))).astype(np.float32)
    return cv2.resize(small, (w, h), interpolation=cv2.INTER_CUBIC)


def blob(cx, cy, rx, ry, seed, rough=0.28, drops=14):
    """an irregular paint splat: a noisy ellipse, a few lobes and spatter drops; returns a float mask"""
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
        px, py = cx + np.cos(a) * rx * dist, cy + np.sin(a) * ry * dist
        rad = r.uniform(2.5, 9)
        cv2.circle(m, (int(px), int(py)), int(rad), 1.0, -1, cv2.LINE_AA)
    return m


def grow(final, cx, cy, n, seed):
    """frames of a spill spreading from (cx, cy): the mask revealed inside a noisy expanding front"""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    dmax = float(d[final > 0.5].max()) if (final > 0.5).any() else 1.0
    nz = noise_field(H, W, 14, seed) * 0.35 * dmax
    out = []
    for i in range(n):
        p = (i + 1) / n
        p = 1 - (1 - p) ** 2.2  # fast splash, slow creep
        front = (d + nz) < p * (dmax * 1.35)
        m = final * front.astype(np.float32)
        out.append(cv2.GaussianBlur(m, (0, 0), 0.7))
    return out


def save_seq(prefix, frames_):
    os.makedirs(f"{pub}/paint", exist_ok=True)
    for i, m in enumerate(frames_):
        a = (m.clip(0, 1) * 255).astype(np.uint8)
        cv2.imwrite(f"{pub}/paint/{prefix}_{i:02d}.png", np.dstack([np.full((H, W, 3), 255, np.uint8), a]))


# blue: on the curtain between and behind them, around the label (label centre ~ (480, 205) at half size)
blue = np.clip(blob(480, 215, 245, 150, 3) + blob(430, 310, 150, 110, 4, drops=6) + blob(560, 120, 120, 80, 5, drops=6), 0, 1)
save_seq("blue", grow(blue, 470, 210, 14, 21))
# orange: the table band in front of them, two splashes and two round spots (like the painted podiums)
band = np.zeros((H, W), np.float32)
band[445:, :] = 1
orange = np.clip((blob(250, 500, 210, 80, 7) + blob(700, 505, 220, 80, 8)) * band + blob(170, 470, 34, 34, 9, rough=0.1, drops=0) + blob(790, 480, 30, 30, 10, rough=0.1, drops=0), 0, 1)
save_seq("orange", grow(orange, 300, 500, 14, 22))
# red: a streak along the bottom edge
red = np.zeros((H, W), np.float32)
pts = np.array([[0, 528], [W, 520], [W, 540], [0, 540]], np.int32)
cv2.fillPoly(red, [pts], 1.0)
red = np.clip(red * (noise_field(H, W, 6, 12) > 0.25) + blob(120, 532, 70, 10, 13, drops=0), 0, 1)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
save_seq("red", [red * (xx < (i + 1) / 8 * W * 1.1) for i in range(8)])
print("paint masks written")

# ---------------- TV static ----------------
os.makedirs(f"{pub}/tex", exist_ok=True)
for i in range(4):
    r = np.random.default_rng(100 + i)
    g = r.random((H // 2, W)).astype(np.float32)
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_NEAREST)
    rows = r.random(H).astype(np.float32)[:, None]
    streak = cv2.GaussianBlur(rows, (0, 0), 3)
    v = 0.55 * g + 0.45 * streak
    v = (v - v.min()) / (v.max() - v.min())
    v = (v * 205 + 25).astype(np.uint8)
    cv2.imwrite(f"{pub}/tex/static_{i}.png", cv2.merge([v, v, (v * 1.03).clip(0, 255).astype(np.uint8)]))
print("static written")

# ---------------- photos ----------------
PH = [
    "01_buffett_obama_oval_office_july_2011", "01_buffett_portrait_holding_dollar_safe_deposit_boxes",
    "01_buffett_portrait_1970s_office_phone_feet_on_desk", "01_buffett_private_jet_with_bill_gates",
    "03_berkshire_annual_meeting_2025_crowd", "03_berkshire_stock_certificate_buffett_holding",
    "04_buffett_driving_himself", "04_buffett_pouring_coca_cola", "01_buffett_portrait_yearbook_1947_woodrow_wilson_high",
    "01_buffett_portrait_baby_circa_1931", "01_buffett_portrait_outdoors_white_shirt_red_tie", "01_buffett_portrait_omaha_royals_baseball_jersey",
    "03_berkshire_hathaway_mill_sign_historic_photo", "03_berkshire_kiewit_plaza_omaha_headquarters", "04_cherry_coke_can_product",
    "01_buffett_portrait_nebraska_w_jacket", "02_munger_and_buffett_hug", "01_buffett_playing_bridge_cards",
]
os.makedirs(f"{pub}/photos", exist_ok=True)
for name in PH:
    im = cv2.imread(f"{photos_dir}/{name}.jpg")
    if im is None:
        print("missing", name)
        continue
    h, w = im.shape[:2]
    s = min(1.0, 1280 / max(h, w))
    im = cv2.resize(im, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
    short = name.split("_", 1)[1]
    cv2.imwrite(f"{pub}/photos/{short}.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 90])
print("photos", len(os.listdir(f"{pub}/photos")))
