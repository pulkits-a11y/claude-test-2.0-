"""Portraits for PalmerVR's "click, click, click" card: Palmer Luckey across the years, in colour (since v6), each matted
onto card 1's grey studio backdrop and framed like it (OpenCV's YuNet face detector finds the eyes and the face box; each photo is
scaled so the face is card 1's size and its eyes land where card 1's are, then nudged so the photo still covers the
card), so only he changes from photo to photo.

usage (from remotion-video/):
  python3 -I scripts/palmer_vr/prep_portraits.py <palmer-edit dir> <isnet-general-use.onnx> <face_detection_yunet_2023mar.onnx>
    the YuNet model (MIT) is OpenCV Zoo's, also on Hugging Face (opencv/face_detection_yunet)
writes public/palmer_vr/img/portrait_1.jpg ... portrait_11.jpg (1100 x 1375, like card1.jpg); camera.json "clicks"
"pick" says which the card shows
"""
import os, sys
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "public/palmer_vr/img")
PE, ISNET, YUNET = sys.argv[1:4]
CW, CH = 1100, 1375

# 2014 -> 2026, then the user's studio portrait; the card returns to the official headshot (card1.jpg) after the picks
PICKS = [
    "closeups/05_Palmer_Luckey_SVVR_2014_closeup_with_microphone.jpg",
    "closeups/07_Palmer_Luckey_Oculus_era_smiling_with_Rift_on_forehead.jpg",
    "closeups/02_Palmer_Luckey_Oculus_era_holding_Touch_looking_at_camera.jpg",
    "closeups/06_Palmer_Luckey_Web_Summit_2015_closeup_light_blue_shirt.jpg",
    "closeups/08_Palmer_Luckey_Web_Summit_2018_Hawaiian_shirt_closeup.jpg",
    "closeups/09_Palmer_Luckey_Web_Summit_2018_red_Hawaiian_shirt_closeup.jpg",
    "final_palmer/10_luckey_Palmer_Luckey_Web_Summit_2018_profile_closeup.jpg",
    "final_palmer/16_luckey_Palmer_Luckey_Collision_2019_closeup.jpg",
    "closeups/03_Palmer_Luckey_CES_2026_closeup_Hawaiian_shirt.jpg",
    "closeups/10_Palmer_Luckey_CES_2026_seated_closeup.jpg",
    # added in v7: a studio portrait the user supplied in chat (tan jacket, blue backdrop), saved under photos/user/
    "user/01_Palmer_Luckey_studio_portrait_tan_jacket.png",
]

def tone(L, black, white, gamma=1.0):
    L = np.clip(L, 0, 1) ** gamma
    s = L * L * (3 - 2 * L)
    L = 0.55 * L + 0.45 * s
    return black + (white - black) * L

def colour_print(img, black, white, gamma=1.0, sat=1.0):
    """card 1's grade in colour (as prep_assets.py): the faded-print curve on the lightness, the colours kept"""
    lab = cv2.cvtColor(img.astype(np.float32) / 255.0, cv2.COLOR_BGR2Lab)
    lab[..., 0] = tone(lab[..., 0] / 100.0, black, white, gamma) * 100.0
    lab[..., 1:] *= sat
    return np.clip(cv2.cvtColor(lab, cv2.COLOR_Lab2BGR), 0, 1)

def grain(shape, amount, seed):
    r = np.random.default_rng(seed)
    n = cv2.GaussianBlur(r.normal(0, 1, shape[:2]).astype(np.float32), (0, 0), 0.7)
    return (n / (n.std() + 1e-6) * amount)[..., None]

_sess = None
def matte(img):
    global _sess
    import onnxruntime as ort
    if _sess is None:
        _sess = ort.InferenceSession(ISNET, providers=["CPUExecutionProvider"])
    x = cv2.resize(img[..., ::-1], (1024, 1024), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
    x = ((x - 0.5) / 1.0).transpose(2, 0, 1)[None]
    m = _sess.run(None, {_sess.get_inputs()[0].name: x})[0][0, 0]
    m = (m - m.min()) / max(1e-6, m.max() - m.min())
    return cv2.resize(m, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_CUBIC).clip(0, 1)

def face(img):
    """(eye midpoint x, eye midpoint y, face box height) of the largest face, from YuNet."""
    h, w = img.shape[:2]
    s = 1024 / max(h, w)
    small = cv2.resize(img, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
    det = cv2.FaceDetectorYN.create(YUNET, "", (small.shape[1], small.shape[0]), 0.6, 0.3, 50)
    _, faces = det.detect(small)
    if faces is None or len(faces) == 0:
        return None
    f = max(faces, key=lambda r: r[2] * r[3])
    ex, ey = (f[4] + f[6]) / 2, (f[5] + f[7]) / 2  # right eye (4,5), left eye (6,7)
    return np.array([ex, ey, f[3]], np.float32) / s

def backdrop():
    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
    r = np.sqrt(((xx - CW * 0.55) / (CW * 0.75)) ** 2 + ((yy - CH * 0.30) / (CH * 0.80)) ** 2)
    return 0.50 - 0.13 * np.clip(r, 0, 1.4) ** 1.6 + cv2.GaussianBlur(np.random.default_rng(3).normal(0, 1, (CH, CW)).astype(np.float32), (0, 0), 40) * 0.012

# card 1's face, the target
card1 = cv2.imread(os.path.join(OUT, "card1.jpg"))
tf = face(card1)
if tf is None:
    raise SystemExit("no face found in card1.jpg")
tex, tey, tfh = tf
print(f"card1: eyes at ({tex:.0f}, {tey:.0f}), face box {tfh:.0f} px high")
BACK = backdrop()
for i, rel in enumerate(PICKS, 1):
    src = cv2.imread(os.path.join(PE, "photos", rel))
    if src is None:
        raise SystemExit(f"missing {rel}")
    f = face(src)
    if f is None:
        raise SystemExit(f"no face found in {rel}")
    ex, ey, fh = f
    sh, sw = src.shape[:2]
    k = max(tfh / fh, CW / sw, CH / sh)  # card px per source px: card 1's face size, but always covering the card
    x0 = float(np.clip(ex - tex / k, 0, sw - CW / k))  # the eyes where card 1's are, nudged to stay inside the photo
    y0 = float(np.clip(ey - tey / k, 0, sh - CH / k))
    M = np.float32([[k, 0, -k * x0], [0, k, -k * y0]])
    img = cv2.warpAffine(src, M, (CW, CH), flags=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    m = matte(img)
    m = cv2.GaussianBlur(m, (0, 0), 1.2)
    m = np.clip((m - 0.08) / 0.84, 0, 1)
    C = colour_print(img, 0.05, 0.93, 0.95)
    out = C * m[..., None] + np.dstack([BACK] * 3) * (1 - m[..., None])
    out = out + grain(out.shape, 0.014, 20 + i)
    cv2.imwrite(os.path.join(OUT, f"portrait_{i}.jpg"), (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
    print(f"wrote portrait_{i}.jpg  <- {rel}  (scale {k:.3f}, eyes at ({k * (ex - x0):.0f}, {k * (ey - y0):.0f}))")
