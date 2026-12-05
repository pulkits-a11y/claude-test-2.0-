"""BuffettOracle3's finish, applied to each rendered frame (float BGR 0-255 in, float out).
  0-32    the title card (reel DgfQe49vPsF's 551-577): a little softness, a soft dark edge and fine grain
  33-83   "was the greatest investor": the same reel's opening, black and white: softness, a darker edge, grain, and its
          white flash (its 8-9, our 43-44): the whole picture blown out towards white, with a bloom
  84-110  the article cutout: barely soft, a faint edge, light grain
  111-164 the collage: BuffettOracle2's curved screen (scripts/buffett/post_collage.py, applied to each sub-frame by
          render_oracle3.py), then its grain
  165-255 the meeting (reel DgieV0Zvmvn's opening): its vignette and inverts are in the component (Meeting.tsx), under
          and over the words; here the halation round the highlights (white hair, shirt, the words), a little softness,
          the fine horizontal scanlines (a 3 px period on the reel's 720 px picture: 8 px here, about 2-3 % deep) and
          grain. The reel has no real RGB split: its colour fringes are its encoder's chroma, measured on the words'
          edges (channels aligned to 0.06 px).
"""
import numpy as np, cv2

FPS = 30
FRAMES = 256
W, H = 1920, 1080
G_START, NEWS_START, B_START, M_START = 33, 84, 111, 165
FLASH = {42: 1.6, 43: 4.6, 44: 3.4}  # 1 - (1 - x) ** k: how far each frame is blown out towards white

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
R2 = ((xx / W * 2 - 1) ** 2 + (yy / H * 2 - 1) ** 2) / 2
SCAN = (1 + 0.028 * np.cos(2 * np.pi * np.arange(H, dtype=np.float32) / 8))[:, None, None]
WARM = np.array([0.82, 0.93, 1.0], np.float32)  # BGR: the halation's slight warmth


def vignette(x, amount, power=1.5):
    return x * (1 - amount * np.clip(R2, 0, 1) ** power)[..., None]


def soft(x, sigma):
    return cv2.GaussianBlur(x, (0, 0), sigma) if sigma > 0 else x


def grain(x, f, sigma):
    rng = np.random.default_rng(3000 + f)
    g = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 0.65) * (sigma * 1.9)
    L = x.mean(2, keepdims=True)  # a little more in the mid-tones than in deep black or clipped white, like film
    return x + g[..., None] * (0.45 + 2.2 * L * (1 - L))


def glow(x, threshold, sigma, amount, tint=None):
    """light from what is brighter than threshold, spread by sigma and added back (screen)"""
    hi = np.clip(x - threshold, 0, None) / (1 - threshold)
    b = cv2.GaussianBlur(hi, (0, 0), sigma) * amount
    if tint is not None:
        b = b * tint
    return 1 - (1 - x) * (1 - np.clip(b, 0, 1))


def post(img, f):
    """img: the averaged frame, float BGR 0-255"""
    x = np.clip(img / 255.0, 0, 1).astype(np.float32)
    if f < G_START:
        x = soft(x, 0.5)
        x = vignette(x, 0.25)
        x = grain(x, f, 0.012)
    elif f < NEWS_START:
        x = soft(x, 0.55)
        if f in FLASH:
            k = FLASH[f]
            x = 1 - (1 - x) ** k
            x = glow(x, 0.75, 40, 0.8)
        x = vignette(x, 0.3)
        x = grain(x, f, 0.015)
    elif f < B_START:
        x = soft(x, 0.45)
        x = vignette(x, 0.1)
        x = grain(x, f, 0.009)
    elif f < M_START:
        x = grain(x, f, 0.009)  # the collage's screen (post_collage.py) is already on
    else:
        x = glow(x, 0.62, 16, 0.55, WARM)
        x = soft(x, 0.75)
        x = x * SCAN
        x = grain(x, f, 0.016)
    return np.clip(x, 0, 1) * 255.0
