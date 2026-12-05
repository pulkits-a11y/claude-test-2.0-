"""BuffettV2's per-frame finish, measured on the reel and shared by render_v2.py (the Remotion render) and
finish_hf.py (the HyperFrames render):
  - a highlight shoulder: whites roll off toward a cream ~243 instead of clipping at 255
  - halation: light bleeds out of the highlights into their surroundings (only the spread, so flat frames stay flat)
  - grain: monochrome, ~3 px grains, strongest in the mid-tones (std 6 at grey 115), none in the blacks or on the
    flat cream flashes; it changes on the reel's 24p cadence (the same grain on a duplicated frame)
"""
import numpy as np, cv2

FRAMES = 256
FPS = 30
# frames that are one flat colour or still (black, burnt-out and cream flash frames)
FLAT = set(range(0, 4)) | set(range(90, 97)) | {99, 137, 138, 194, 251, 252, 253, 254, 255}

# grain std (0-255 units) by local luminance, measured on the reel's flat areas
GRAIN = np.array([[0, 0], [10, 0.3], [30, 1.5], [65, 5.0], [115, 6.0], [165, 3.3], [205, 0.8], [235, 0.2], [255, 0]], np.float32)
GRAIN_LUT = np.interp(np.arange(256), GRAIN[:, 0], GRAIN[:, 1]).astype(np.float32)

# the reel's highlight roll-off: its whites never pass ~243 (cream), so luminance above a knee is compressed smoothly
# toward a ceiling (hue kept). Not on the flat flash frames (their colours are measured), the archive (its own grade) or
# the negatives (dark type on cream: halation would only grey the type, so they skip that too).
KNEE, CEIL = 228.0, 250.0
NEGATIVES = {24, 89}
SHOULDER_SKIP = FLAT | NEGATIVES | set(range(174, 194))
LUMA = np.array([0.0722, 0.7152, 0.2126], np.float32)  # BGR


def shoulder(img):
    lum = img @ LUMA
    over = np.maximum(lum - KNEE, 0)
    target = np.where(lum > KNEE, KNEE + (CEIL - KNEE) * (1 - np.exp(-over / (CEIL - KNEE))), lum)
    return img * (target / np.maximum(lum, 1e-3))[..., None]


def post(img, f):
    """img: float32 BGR 0-255 of composition frame f -> highlight shoulder, halation, grain"""
    if f not in SHOULDER_SKIP:
        img = shoulder(img)
    lum = img @ LUMA
    if f not in NEGATIVES:
        # halation: the highlights' light spread around them, warm; only the spread (blur minus the source) is added
        w = np.clip((lum - 170) / 60, 0, 1)[..., None]
        hl = img * w
        spread = np.clip(cv2.GaussianBlur(hl, (0, 0), 14) - hl, 0, None)
        img = img + 0.38 * spread * np.array([0.85, 0.95, 1.0], np.float32)  # BGR: warm
    # grain on the reel's 24p cadence
    rng = np.random.default_rng(1000 + (f * 24) // FPS)
    n = cv2.GaussianBlur(rng.standard_normal(img.shape[:2]).astype(np.float32), (0, 0), 1.1)
    n /= n.std() + 1e-6
    local = cv2.GaussianBlur(np.clip(lum, 0, 255), (0, 0), 4)
    amp = GRAIN_LUT[np.clip(local, 0, 255).astype(np.uint8)]
    return img + (n * amp)[..., None]
