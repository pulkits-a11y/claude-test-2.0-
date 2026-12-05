"""BuffettOracle2's finish, applied to each rendered frame (float BGR 0-255 in, float out). Measured on the reel:
  - the money run (its 967-1008) carries a fine vertical-line texture over everything, the type too: a period of 4 px
    at 720p (6 px here), about +-7 % in all three channels, the same phase top to bottom (frames 975 and 1001);
  - the notes' portraits (its 990-1007) sit in a slipped film frame: a dark band across the top with a faint ghost of
    the picture, a frame line, a misregistered strip and a second dark line (rows 0-27 / 27 / 28-75 / 75-77 at 720p);
  - dark soft edges and fine grain on the footage, and a softness that matches the reel's 720p pictures;
  - whole-frame inverts: the opening strobe (0, 2, 4) and one inverted frame each side of the money run's section
    changes (165, 194, 195, 222, 223, 251). The collage's own inverts (120, 126) and its curved screen come from
    scripts/buffett/post_collage.py, applied to each sub-frame before averaging.
"""
import numpy as np, cv2

FPS = 30
FRAMES = 256
W, H = 1920, 1080
ZOOM_AT, B_START, C_START, D_START = 62, 111, 165, 195
INVERT = {0, 2, 4, 165, 194, 195, 222, 223, 251}
PORTRAITS = range(224, 251)  # the notes' close-ups, in the slipped film frame

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
R2 = ((xx / W * 2 - 1) ** 2 + (yy / H * 2 - 1) ** 2) / 2
STRIPES = (1 + 0.068 * np.cos(2 * np.pi * np.arange(W, dtype=np.float32) / 6))[None, :, None]


def vignette(x, amount, power=1.5):
    return x * (1 - amount * np.clip(R2, 0, 1) ** power)[..., None]


def soft(x, sigma):
    return cv2.GaussianBlur(x, (0, 0), sigma) if sigma > 0 else x


def grain(x, f, sigma):
    rng = np.random.default_rng(1000 + f)
    g = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 0.65) * (sigma * 1.9)
    # a little more in the mid-tones than in deep black or clipped white, like film
    L = x.mean(2, keepdims=True)
    return x + g[..., None] * (0.45 + 2.2 * L * (1 - L))


def gate(x):
    """the slipped film frame across the top of the portraits (the reel's 720p rows, scaled 1.5x)"""
    out = x.copy()
    ghost = np.roll(x[40:81], -26, axis=1)
    out[0:41] = x[0:41] * 0.2 + ghost * 0.12
    out[41:44] *= 0.15
    out[44:113] = np.roll(x[14:83], -30, axis=1) * 0.92
    out[113:117] *= 0.25
    return out


def post(img, f):
    """img: the averaged frame, float BGR 0-255"""
    x = np.clip(img / 255.0, 0, 1).astype(np.float32)
    if f < B_START:
        x = soft(x, 0.45)
        if f >= ZOOM_AT:
            x = vignette(x, 0.22)
        x = grain(x, f, 0.011)
    elif f < C_START:
        x = grain(x, f, 0.009)  # the collage's screen (post_collage.py) is already on
    elif f < D_START:
        x = vignette(soft(x, 0.5), 0.32)
        x = grain(x, f, 0.016)
    else:
        x = soft(x, 0.7)
        if f in PORTRAITS:
            x = vignette(gate(x), 0.45, 1.3)
        else:
            x = vignette(x, 0.2)
        x = x * STRIPES
        x = grain(x, f, 0.018)
    x = np.clip(x, 0, 1)
    if f in INVERT:
        x = 1 - x
    return x * 255.0
