"""BuffettFlow's per-frame finish, shared by render_flow.py (the Remotion render) and finish_hf.py --flow (the
HyperFrames render): BuffettV2's highlight shoulder, halation and 24p grain (post_v2.py), plus a lens: the frame goes
soft toward its edges (a blur that starts 60% of the way out and is full in the corners, like the reel's big type
melting toward the frame edges), a little more on the final push into "$150 billion".
"""
import numpy as np, cv2
from post_v2 import GRAIN_LUT, LUMA, shoulder

FRAMES = 256
FPS = 30
_yy, _xx = np.mgrid[0:1080, 0:1080].astype(np.float32)
_r = np.hypot((_xx - 539.5) / 540, (_yy - 539.5) / 540)  # 1 at the middle of each edge, 1.41 in the corners
_e = np.clip((_r - 0.6) / 0.7, 0, 1)
EDGE = (_e * _e * (3 - 2 * _e))[..., None]


def _ss(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def post(img, f):
    """img: float32 BGR 0-255 of composition frame f -> shoulder, lens, halation, grain"""
    img = shoulder(img)
    sigma = 3.0 + 2.5 * _ss((f - 214) / 30)
    img = img + (cv2.GaussianBlur(img, (0, 0), sigma) - img) * EDGE
    lum = img @ LUMA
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
    amp = GRAIN_LUT[np.clip(local, 0, 255).astype(np.uint8)] * 0.9
    return img + (n * amp)[..., None]
