"""BuffettFlow's camera in Python, for the scripts that need to know how the picture moves: render_flow.py (how many
motion-blur sub-frames each frame gets) and mix_flow.py (whooshes on the moves, the air that follows the camera, pops
panned to where the dots are). The same monotone cubic (PCHIP) per channel through src/BuffettFlow/camera.json as
src/BuffettFlow/board.ts, zoom in log space, without board.ts's hand-held wobble of a px or two.
"""
import os, json, math

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def pchip(ts, ys):
    """Fritsch-Carlson monotone cubic through (ts, ys), held flat past the ends"""
    n = len(ts)
    h = [ts[i + 1] - ts[i] for i in range(n - 1)]
    de = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    d = [0.0] * n
    for i in range(1, n - 1):
        if de[i - 1] * de[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            d[i] = (w1 + w2) / (w1 / de[i - 1] + w2 / de[i])

    def end(h0, h1, d0, d1):
        v = ((2 * h0 + h1) * d0 - h0 * d1) / (h0 + h1)
        if math.copysign(1, v) != math.copysign(1, d0) or v == 0:
            return 0.0
        if math.copysign(1, d0) != math.copysign(1, d1) and abs(v) > abs(3 * d0):
            return 3 * d0
        return v

    d[0] = end(h[0], h[1], de[0], de[1])
    d[-1] = end(h[-1], h[-2], de[-1], de[-2])

    def f(t):
        if t <= ts[0]:
            return ys[0] + d[0] * (t - ts[0])
        if t >= ts[-1]:
            return ys[-1] + d[-1] * (t - ts[-1])
        i = 0
        while t > ts[i + 1]:
            i += 1
        s = (t - ts[i]) / h[i]
        return (2 * s**3 - 3 * s**2 + 1) * ys[i] + (s**3 - 2 * s**2 + s) * h[i] * d[i] + (-2 * s**3 + 3 * s**2) * ys[i + 1] + (s**3 - s**2) * h[i] * d[i + 1]

    return f


KEYS = json.load(open(os.path.join(ROOT, "src/BuffettFlow/camera.json")))["keys"]
_KT = [k[0] for k in KEYS]
CX, CY = pchip(_KT, [k[1] for k in KEYS]), pchip(_KT, [k[2] for k in KEYS])
LZ, ROT = pchip(_KT, [math.log(k[3]) for k in KEYS]), pchip(_KT, [k[4] for k in KEYS])
PROBE = [(x, y) for x in (0, 540, 1080) for y in (0, 540, 1080)]  # corners, edge middles and centre of the frame


def to_screen(t, wx, wy):
    """board point -> frame px at (fractional) frame t"""
    z, r = math.exp(LZ(t)), math.radians(ROT(t))
    dx, dy = (wx - CX(t)) * z, (wy - CY(t)) * z
    return 540 + dx * math.cos(r) - dy * math.sin(r), 540 + dx * math.sin(r) + dy * math.cos(r)


def to_board(t, sx, sy):
    """frame px -> board point at (fractional) frame t"""
    z, r = math.exp(LZ(t)), math.radians(ROT(t))
    dx, dy = sx - 540, sy - 540
    return CX(t) + (dx * math.cos(r) + dy * math.sin(r)) / z, CY(t) + (-dx * math.sin(r) + dy * math.cos(r)) / z


def smear(f, span):
    """px the farthest-moving point of frame f travels in `span` frames centred on f (span 1: its speed in px/frame)"""
    t0, t1 = f - span / 2, f + span / 2
    worst = 0.0
    for sx, sy in PROBE:
        wx, wy = to_board(f, sx, sy)
        p0, p1 = to_screen(t0, wx, wy), to_screen(t1, wx, wy)
        worst = max(worst, math.hypot(p1[0] - p0[0], p1[1] - p0[1]))
    return worst


def flow(f):
    """how the picture's middle moves at frame f, in px/frame on screen: (vx, vy)"""
    wx, wy = to_board(f, 540, 540)
    p0, p1 = to_screen(f - 0.5, wx, wy), to_screen(f + 0.5, wx, wy)
    return p1[0] - p0[0], p1[1] - p0[1]
