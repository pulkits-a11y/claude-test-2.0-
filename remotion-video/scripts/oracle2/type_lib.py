"""The reel's display type, drawn as images: a rounded heavy grotesque (Arial Rounded MT Bold's look, built from
Liberation Sans Bold, metric-compatible with Arial, whose convex corners are rounded by a morphological opening with a
disk), very tight tracking, rough stamp-like edges and speckles punched through the letters.
render_line() lays a line out glyph by glyph and returns each glyph's shape and its speckles separately; bake() turns
them into the two looks the reel uses:
  "white": the glowing lowercase over footage ("Participate", "75 billion dollars"): off-white letters whose speckles
           show dark (the dark soft shadow under the letters shows through the holes)
  "stamp": the black caps on the light canvas ("PARTICIPATE", "CYNICISM"): rougher edges, more and bigger speckles,
           which are holes the canvas shows through
Measured against the reel's frames 60 (PARTICIPATE: 734 px wide at 120 px) and 975 ("75 billion dollars": 703 px wide
at 104 px), both at 720p.
"""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"

# the two looks, tuned on the reel's frames (see the module docstring)
WHITE = dict(track=-0.085, space=0.16, round_r=0.05, grow=0.012, widen=1.0, rough=0.04, speck=1.6, speck_big=1.0, ragged=0.9)
STAMP = dict(track=-0.08, space=0.2, round_r=0.07, grow=0.022, widen=1.0, rough=0.055, speck=3.0, speck_big=1.45, ragged=0.35)


def disk(r):
    r = max(1, int(round(r)))
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def holes(h, w, size, density, seed, big=1.0, ragged=0.9):
    """speckles: irregular small blobs (1 = speckle); size = font px, density = speckles per em^2; ragged breaks
    their outlines with fine noise (high values also eat into their middles)"""
    rng = np.random.default_rng(seed)
    m = np.zeros((h, w), np.float32)
    n = int(density * (h * w) / (size * size))
    for _ in range(n):
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        r = size * (0.008 + 0.022 * rng.random() ** 2.2) * big  # mostly tiny, a few bigger
        a, b = r * rng.uniform(0.6, 1.4), r * rng.uniform(0.5, 1.2)
        cv2.ellipse(m, (int(x * 4), int(y * 4)), (max(1, int(a * 4)), max(1, int(b * 4))), rng.uniform(0, 180), 0, 360, 1.0, -1, cv2.LINE_AA, 2)
    nz = cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), max(0.6, size * 0.006))
    m = np.clip(m * (1.0 + ragged * nz / (nz.std() + 1e-6)), 0, 1)
    return np.clip((m - 0.35) / 0.3, 0, 1)


def roughen(alpha, size, amount, seed):
    """stamp-like edges: blur the shape, add band-limited noise, re-threshold (antialiased)"""
    rng = np.random.default_rng(seed + 7)
    s = max(0.8, size * 0.012)
    a = cv2.GaussianBlur(alpha, (0, 0), s)
    nz = cv2.GaussianBlur(rng.standard_normal(alpha.shape).astype(np.float32), (0, 0), max(0.7, size * 0.01))
    a = a + amount * nz / (nz.std() + 1e-6)
    edge = max(0.6, size * 0.004)  # antialias width in alpha units after the blur
    return np.clip((a - 0.5) / (0.12 * edge) * 0.5 + 0.5, 0, 1)


def render_line(text, size, track=-0.03, space=0.20, round_r=0.05, grow=0.02, widen=1.07, rough=0.05, speck=1.0, speck_big=1.0, ragged=0.9, seed=1, ss=2):
    """size: font px in the final frame; glyphs are drawn at ss x for crispness.
    Returns (glyphs, width, ascent, descent) with glyphs = [(char, word index, x, y, shape, speckles)]: x, y = the
    top-left of the glyph image in final-frame px, relative to the line's left end and baseline; shape and speckles are
    float32 arrays at ss x (0..1)."""
    S = size * ss
    font = ImageFont.truetype(BOLD, int(round(S)), layout_engine=ImageFont.Layout.RAQM)
    asc, desc = font.getmetrics()
    pad = int(S * 0.12)
    out = []
    x = 0.0
    word = 0
    prev = None
    for i, ch in enumerate(text):
        if ch == " ":
            if prev is not None:
                x += (font.getlength(prev) + S * grow * 2) * widen + S * track  # the last glyph's advance
            x += S * space * widen
            word += 1
            prev = None
            continue
        if prev is not None:
            pair = font.getlength(prev + ch) - font.getlength(ch)  # prev's advance with the kern to ch
            x += (pair + S * grow * 2) * widen + S * track
        w0 = int(font.getlength(ch)) + 2 * pad
        h = asc + desc + 2 * pad
        im = Image.new("L", (w0, h), 0)
        ImageDraw.Draw(im).text((pad + S * grow, pad), ch, font=font, fill=255)
        if ch == "$":
            # the face's dollar has only short stubs of its bar, which the rounding below melts into an S: draw the bar
            # through the whole letter, wide enough to survive the rounding
            ys, xs = np.nonzero(np.asarray(im) > 127)
            cx, bw = (xs.min() + xs.max()) / 2, S * 0.12
            ImageDraw.Draw(im).rounded_rectangle((cx - bw / 2, ys.min() - S * 0.03, cx + bw / 2, ys.max() + S * 0.03), radius=bw / 2, fill=255)
        a = np.asarray(im, np.float32) / 255
        if grow > 0:
            a = cv2.dilate(a, disk(S * grow))  # heavier, and the convex corners come out round
        a = cv2.morphologyEx(a, cv2.MORPH_OPEN, disk(S * round_r))
        w = int(round(w0 * widen))
        a = np.clip(cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC), 0, 1)
        if rough > 0:
            a = roughen(a, S, rough, seed * 101 + i)
        sp = holes(h, w, S, 6.0 * speck, seed * 977 + i, speck_big, ragged) if speck > 0 else np.zeros_like(a)
        out.append((ch, word, (x - pad) / ss, (-asc - pad) / ss, a, sp))
        prev = ch
    last = text.rstrip()[-1]
    width = (x + (font.getlength(last) + S * grow * 2) * widen) / ss
    return out, width, asc / ss, desc / ss


def bake(shape, speck, look, ss=2):
    """one glyph's RGBA (uint8, final-frame size) in the look "white" or "stamp" (see the module docstring)"""
    if look == "stamp":
        a = shape * (1 - speck)
        rgb = np.zeros(shape.shape + (3,), np.float32)
    else:
        sp = speck * shape
        a = shape * (0.97 - 0.2 * sp)  # the letters are a touch see-through; the speckles show the dark shadow
        v = 244 * (1 - sp) + 46 * sp
        rgb = np.repeat(v[..., None], 3, axis=2) / 255
    rgba = np.dstack([rgb * a[..., None], a])  # premultiplied, so the downscale doesn't fringe
    h, w = shape.shape
    rgba = cv2.resize(rgba, (max(1, w // ss), max(1, h // ss)), interpolation=cv2.INTER_AREA)
    out = np.zeros(rgba.shape, np.uint8)
    out[..., 3] = np.clip(rgba[..., 3] * 255 + 0.5, 0, 255)
    col = rgba[..., :3] / np.maximum(rgba[..., 3:4], 1e-4)  # back to straight colour for the PNG
    out[..., :3] = np.clip(col * 255 + 0.5, 0, 255)
    return out[..., [2, 1, 0, 3]]  # BGRA for cv2.imwrite
