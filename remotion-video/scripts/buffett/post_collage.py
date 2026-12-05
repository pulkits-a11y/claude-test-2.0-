"""The reference's screen on the collage frames (111-163), applied to each rendered sub-frame before motion-blur averaging.
Measured on the reel's frames 198-244: the board bends like a curved screen (horizontal lines strongly while it builds,
almost flat on the hold), radial RGB fringes, fine vertical RGB stripes, bloom, soft dark frame edges, whole-frame
inverts and an inverted strip; from its frame 233 it sits inside a grey TV bezel, and at 241-242 the picture pulls back
with mirrored edges while the bezel bends inward; then two dark-grey frames.
BuffettOracle2 calls process(img, t, light=True): the bezel as the reel draws it from its frame 234, light grey plastic
out to the frame's edge with a thin dark line and a soft inner shadow round the picture (the default, for BuffettOracle,
is the dark surround with a light ring the reel shows on its first bezel frame, 233). bend(m, t) is the same bend
alone, for a layer drawn over the finished picture (BuffettOracle3's words).
usage: python3 -I post_collage.py < list      (each line: <png path> <t in frames>; files are rewritten in place)
"""
import sys
import numpy as np, cv2

W, H = 1920, 1080


def keys(k, t):
    if t <= k[0][0]:
        return k[0][1]
    for (a, va), (b, vb) in zip(k, k[1:]):
        if t <= b:
            return va + (vb - va) * (t - a) / (b - a)
    return k[-1][1]


# CY bends horizontal lines (a function of x), CX bends vertical lines (a function of y)
CY = [(111, 0.22), (118, 0.2), (124, 0.12), (128, 0.05), (134, 0.02), (159.5, 0.02), (160, 0.07), (161, 0.12), (161.5, 0.14)]
CX = [(111, 0.09), (118, 0.08), (124, 0.05), (128, 0.025), (134, 0.01), (159.5, 0.01), (160, 0.03), (161, 0.05), (161.5, 0.06)]
ZOOM = [(159.5, 1.0), (160, 1.06), (161, 1.18), (161.5, 1.22)]  # the curve-away: the picture pulls back, mirrored edges
CA = [(111, 4), (118, 6), (128, 4), (159.5, 4), (161.5, 14)]  # px of radial red/blue split at the frame edge
CA_SPIKE = {114: 14, 120: 12, 126: 12}
INVERT = {120, 126}
STRIPS = {129: (0.19, 0.29, 0.06, 0.52)}  # inverted band: y0, y1, x0, x1 (fractions)
BEZEL_FROM = 145.5
EXIT_DARK = 161.5
INSET, RING, RADIUS = 16.0, 9.0, 44.0  # bezel ring: distance in from the frame edge, thickness, corner radius (px)
# the light bezel (the reel's 234-242 at 720p, scaled): ~28 px of grey at the sides on the hold, ~3 px at the top and
# bottom (the screen's bend adds ~10 px at the middle of each side, hence the negative inset), a ~5 px dark line, a short
# inner shadow; grey 0.42-0.47 after the vignette, a little warm
LIGHT_INSET = (18.0, -8.0)
LINE = 5.0
SHADE = 14.0
EDGE_SOFT = 110.0  # px over which the picture goes soft towards the bezel, like the reel's screen edges
GREY = np.array([0.47, 0.49, 0.51], np.float32)  # BGR, before finish() (its vignette takes ~10 % off at the sides)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
U = xx / W * 2 - 1
V = yy / H * 2 - 1
R2 = (U * U + V * V) / 2
col = (np.arange(W) % 3)[None, :]
STRIPE = [np.where(col == c, 1.07, 0.955).astype(np.float32) for c in (2, 1, 0)]  # BGR: aperture-grille stripes
VIG = (1 - 0.3 * np.clip(R2, 0, 1) ** 1.6).astype(np.float32)[..., None]
ex = np.minimum(xx, W - 1 - xx) / (0.022 * W)
ey = np.minimum(yy, H - 1 - yy) / (0.03 * H)
e = np.clip(np.minimum(ex, ey), 0, 1)
EDGE = (0.22 + 0.78 * e * e * (3 - 2 * e)).astype(np.float32)[..., None]  # the board's soft dark rim on the hold


def smooth(a, b, x):
    s = np.clip((x - a) / (b - a), 0, 1)
    return s * s * (3 - 2 * s)


def finish(x):
    for c in range(3):
        x[..., c] *= STRIPE[c]
    blur = cv2.GaussianBlur(x, (0, 0), 14)
    x = 1 - (1 - x) * (1 - 0.16 * blur)  # bloom (screen)
    return cv2.GaussianBlur(x, (0, 0), 0.6) * VIG


def geometry(t):
    """the screen's bend at t: where each output pixel samples the picture (bu, bv in -1..1) and the zoom; with the
    bezel on, normalised so the bezel's corners stay in the frame's corners"""
    ay, ax, z = keys(CY, t), keys(CX, t), keys(ZOOM, t)
    bez = t >= BEZEL_FROM
    bu = U * (1 - ax * V * V) * (1 / (1 - ax) if bez else 1)
    bv = V * (1 - ay * U * U) * (1 / (1 - ay) if bez else 1)
    return bu, bv, z


def bend(m, t):
    """the screen's bend alone (no fringes, stripes, inverts or bezel) on a layer drawn over the finished picture, as
    the picture's green channel is bent: BuffettOracle3's words (their coverage, H x W x C); nothing on the board's
    dark frames (from EXIT_DARK)"""
    if t >= EXIT_DARK:
        return np.zeros_like(m)
    bu, bv, z = geometry(t)
    mx = ((bu * z + 1) * W / 2).astype(np.float32)
    my = ((bv * z + 1) * H / 2).astype(np.float32)
    return cv2.remap(m, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)


def process(img, t, light=False):
    f = int(np.floor(t + 0.5))
    if t >= EXIT_DARK:
        return (np.clip(finish(img.astype(np.float32) / 255), 0, 1) * 255 + 0.5).astype(np.uint8)
    bu, bv, z = geometry(t)  # screen space: the bend
    bez = t >= BEZEL_FROM
    k = CA_SPIKE.get(f, keys(CA, t)) / (W / 2)
    out = np.empty_like(img)
    for ch, kk in ((0, -k), (1, 0.0), (2, k)):  # B pulled in, R pushed out: radial fringes
        mx = ((bu * z * (1 + kk) + 1) * W / 2).astype(np.float32)
        my = ((bv * z * (1 + kk) + 1) * H / 2).astype(np.float32)
        out[..., ch] = cv2.remap(img[..., ch], mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    x = out.astype(np.float32) / 255
    if f in STRIPS:
        y0, y1, x0, x1 = STRIPS[f]
        sl = (slice(int(y0 * H), int(y1 * H)), slice(int(x0 * W), int(x1 * W)))
        x[sl] = 1 - x[sl]
    if f in INVERT:
        x = 1 - x
    if bez:
        light = light and t >= BEZEL_FROM + 1  # the reel's first bezel frame (its 233) is still dark outside the ring
        ix, iy = LIGHT_INSET if light else (INSET, INSET)
        # rounded-rect distance (px) to the bezel line, measured in the bent screen space so the bezel bends too
        px, py = np.abs(bu) * W / 2, np.abs(bv) * H / 2
        hx, hy = W / 2 - ix, H / 2 - iy
        qx, qy = px - (hx - RADIUS), py - (hy - RADIUS)
        d = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2) + np.minimum(np.maximum(qx, qy), 0) - RADIUS
        if light:
            m = smooth(-EDGE_SOFT, 0, d)[..., None]
            x = x * (1 - m) + cv2.GaussianBlur(x, (0, 0), 3.5) * m  # soft towards the edge
            x = x * (1 - 0.5 * smooth(-SHADE, 0, d))[..., None]  # the picture darkens into the line
            line = smooth(-0.8, 0.8, d)[..., None]
            out_a = smooth(LINE - 0.8, LINE + 0.8, d)[..., None]
            grey = GREY * (0.84 + 0.16 * smooth(LINE, LINE + 30, d))[..., None]  # brighter towards the frame's edge
            x = x * (1 - line) + line * (0.07 * (1 - out_a) + grey * out_a)
        else:
            outside = smooth(0, RING, d)[..., None]
            ring = (np.clip(1 - np.abs(d - RING * 0.5) / (RING * 0.5), 0, 1) ** 0.7)[..., None]
            x = x * (1 - 0.78 * outside)
            x = x * (1 - ring) + ring * np.array([0.7, 0.71, 0.72], np.float32)
    else:
        x = x * EDGE
    return (np.clip(finish(x), 0, 1) * 255 + 0.5).astype(np.uint8)


if __name__ == "__main__":
    n = 0
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        path, t = line.rsplit(" ", 1)
        img = cv2.imread(path)
        cv2.imwrite(path, process(img, float(t)))
        n += 1
    print("post", n)
