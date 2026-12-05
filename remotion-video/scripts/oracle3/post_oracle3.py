"""BuffettOracle3's finish, applied to each rendered frame (float BGR 0-255 in, float out).
  0-32    the title card (reel DgfQe49vPsF's 551-577): its words drawn here from Title.tsx's two passes (the card
          without them, and their coverage) with the fills and the glow measured on the reel (src/BuffettOracle3/
          title.json): each word's fill over the card, then its glow, a wide white halo knocked out of its own letters;
          then a little softness, a soft dark edge and fine grain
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
import json, math, os
import numpy as np, cv2

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TITLE = json.load(open(os.path.join(ROOT, "src/BuffettOracle3/title.json")))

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


def reel_frame(f):
    """the reel frame the title shows at our frame f (Title.tsx's reelFrame: JavaScript's Math.round)"""
    return int(math.floor(TITLE["reel"]["first"] + TITLE["reel"]["perFrame"] * f + 0.5))


def _at(v, k):
    return v[min(max(k, 0), len(v) - 1)]


def title_glow(m):
    """the reel's glow round one word: sum of amp * Gaussian blur(coverage, sigma), sigma x1.5 for 1080p; the wide
    ones on a smaller copy (they are smooth), nothing reflected in from beyond the frame's edges"""
    out = np.zeros_like(m)
    for sig, amp in zip(TITLE["glow720"]["sigma"], TITLE["glow720"]["amp"]):
        s = sig * 1.5
        k = 1 if s < 12 else 2 if s < 40 else 8
        src = m if k == 1 else cv2.resize(m, (W // k, H // k), interpolation=cv2.INTER_AREA)
        b = cv2.GaussianBlur(src, (0, 0), s / k, borderType=cv2.BORDER_CONSTANT)
        out += amp * (b if k == 1 else cv2.resize(b, (W, H), interpolation=cv2.INTER_CUBIC))
    return out


TITLE_CHANNELS = (("warren", 2), ("subtitle", 0), ("buffett", 1))  # the mask pass's colours, BGR: Warren red, ...


def title(x, mask, f):
    """x: the card without the words (float BGR 0-1); mask: the words' coverage from Title.tsx's layer "mask" """
    n = reel_frame(f)
    glows = np.zeros((H, W), np.float32)
    for name, ch in TITLE_CHANNELS:
        w = TITLE["words"][name]
        k = n - w["start"]
        if k < 0:
            continue
        m = mask[..., ch]
        a = _at(w["fill"], k)
        g = w["gain"] * (_at(w["glow"], k) if w["glow"] else a)
        x = x * (1 - a * m[..., None]) + w["core"] * a * m[..., None]
        glows += g * title_glow(m) * (1 - m)
    return x + glows[..., None]


def post(img, f, mask=None):
    """img: the averaged frame, float BGR 0-255; mask: for the title, its words' coverage (float BGR 0-255)"""
    x = np.clip(img / 255.0, 0, 1).astype(np.float32)
    if f < G_START:
        if mask is not None:
            x = title(x, np.clip(mask / 255.0, 0, 1).astype(np.float32), f)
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
