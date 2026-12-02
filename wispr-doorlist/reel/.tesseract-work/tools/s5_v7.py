# ================================================================== S5 · 307-389
# "So why is a dictation company betting on a party app?"
# v5 note #18: ref_type 1:02 (one line of small near-black serif on white; each word arrives on its VO frame pale and
# soft and darkens/sharpens over 8 frames).
# v7 note #7: the screen now starts zoomed in on the words as they appear, then the camera moves right following
# them (a gentle zoom: 150 % easing back to 130 %); the paper texture rides the same camera, so it reads as a camera.
# v7 note #1: no underlines; as "dictation" comes in, a glassmorphic pill (frosted, rounded) rises in under it with
# a live waveform inside, driven by the VO's own loudness.
# v7 note #8: the pinwheel is now a real transition: the sentence and the camera keep moving under it (the ref's
# outgoing shot keeps moving), black wavy petals grow and spin out from the centre, a checker square opens, the next
# shot shows in negative inside a widening window with the blades still spinning over it, fills the frame, and flips
# to positive on the cut (ref_pacing 0:05.6-0:07, played about twice as fast).
S5 = scene('S5 · The question: zoomed-in follow camera, glass pill, pinwheel transition', 307, 390)
from vo_env import env as vo_env
Q_ST = Style(NEWS_FAMILY, 'Regular', 71, 400, 36, 0, '#1A1A1A')     # measured on ref_type 1:02 (1143 px line)
Q_TOK = [(42, 'So'), (43, 'why'), (44, 'is'), (45, 'a'), (46, 'dictation'), (47, 'company'), (48, 'betting'),
         (49, 'on'), (50, 'a'), (51, 'party'), (52, 'app?')]
Q_E = 390
q_sp = Q_ST.advance(' ')
q_tot = sum(Q_ST.advance(t) for _, t in Q_TOK) + q_sp * (len(Q_TOK) - 1)
q_base = 540 + Q_ST.cap() / 2
q_pos = {}
_x = 960 - q_tot / 2
for i, t in Q_TOK:
    q_pos[i] = (_x, Q_ST.advance(t))
    _x += Q_ST.advance(t) + q_sp


# ---- camera (one path for the type and the paper): c = world x at the frame centre, s = zoom
def _pchip(xs, ys):
    n = len(xs)
    h = [xs[k + 1] - xs[k] for k in range(n - 1)]
    d = [(ys[k + 1] - ys[k]) / h[k] for k in range(n - 1)]
    m = [d[0]] + [0.0 if d[k - 1] * d[k] <= 0 else 3 * (h[k - 1] + h[k]) / ((2 * h[k] + h[k - 1]) / d[k - 1] +
                                                                           (h[k] + 2 * h[k - 1]) / d[k])
                  for k in range(1, n - 1)] + [d[-1]]

    def f(x):
        x = min(max(x, xs[0]), xs[-1])
        k = max(j for j in range(n - 1) if xs[j] <= x) if x < xs[-1] else n - 2
        t = (x - xs[k]) / h[k]
        h00, h10, h01, h11 = 2 * t ** 3 - 3 * t ** 2 + 1, t ** 3 - 2 * t ** 2 + t, -2 * t ** 3 + 3 * t ** 2, t ** 3 - t ** 2
        return h00 * ys[k] + h10 * h[k] * m[k] + h01 * ys[k + 1] + h11 * h[k] * m[k + 1]
    return f


LEAD = 90                                     # the newest word sits a little right of centre (reading direction)
wc = {i: q_pos[i][0] + q_pos[i][1] / 2 for i, _ in Q_TOK}
CX = [(307, wc[42] - 40), (313, wc[42] - 40)] + [(WF[i] + 6, wc[i] - LEAD) for i, _ in Q_TOK[1:]] + \
     [(390, wc[52] - LEAD + 330)]
CX = [p for k, p in enumerate(CX) if k == 0 or p[0] > CX[k - 1][0]]
cam_x = _pchip([p[0] for p in CX], [max(p[1], CX[0][1]) for p in CX])
CAM_Y = 560
Z0, Z1, Z2 = 150, 130, 162


def cam_s(f):
    if f <= 376:
        return Z0 + (Z1 - Z0) * CB_STATE((f - 307) / 69)
    return Z1 + (Z2 - Z1) * CB_EXIT((f - 376) / 14)          # the outgoing shot keeps moving into the cut


def camera(lid, a, e):
    b.keys(lid, 'positionX', fnp(a, e, lambda u: 960 - (cam_x(a + (e - a) * u) - 960) * cam_s(a + (e - a) * u) / 100),
           'qcx')
    b.keys(lid, 'positionY', fnp(a, e, lambda u: 540 - (CAM_Y - 540) * cam_s(a + (e - a) * u) / 100), 'qcy')
    b.keys_xy(lid, 'scale', [(f, (v, v), c) for f, v, c in fnp(a, e, lambda u: cam_s(a + (e - a) * u))], 'qcs')
    b.motion_blur(lid)


# ---- pinwheel (created first: it sits above the sentence and the paper)
PW = b.group('Pinwheel transition over the moving sentence (ref_pacing 0:05.6-0:07), 371-389', S5, 371, 390)


def petals(R, w, r0):
    cmds = []
    for k in range(6):
        th = math.radians(k * 60)
        c, s_ = math.cos(th), math.sin(th)
        rot = lambda x, y: (960 + x * c - y * s_, 540 + x * s_ + y * c)
        pts = [(r0, 0), (0.35 * R, -w), (0.7 * R, 0.25 * w), (R, -0.1 * w), (R * 1.02, 0.2 * w), (0.7 * R, 1.15 * w),
               (0.35 * R, 0.25 * w), (r0, 0.3 * w)]
        q = [rot(*p) for p in pts]
        cmds += [{"type": "moveTo", "x": q[0][0], "y": q[0][1]},
                 {"type": "cubicTo", "c1x": q[1][0], "c1y": q[1][1], "c2x": q[2][0], "c2y": q[2][1], "x": q[3][0], "y": q[3][1]},
                 {"type": "lineTo", "x": q[4][0], "y": q[4][1]},
                 {"type": "cubicTo", "c1x": q[5][0], "c1y": q[5][1], "c2x": q[6][0], "c2y": q[6][1], "x": q[7][0], "y": q[7][1]},
                 {"type": "close"}]
    return cmds


pthin = b.shape('Petals · star, then thin and wavy (frames 373-378)', PW, 373, 379, petals(300, 26, 0),
                fill=[0, 0, 0, 1], pos=(960, 540), anchor=(960, 540))
b.keys_xy(pthin, 'scale', [(f, (v, v), c) for f, v, c in fnp(373, 378, lambda t: 9 + 91 * CB_ENTER(t))], 'pt')
b.keys(pthin, 'rotation', fnp(373, 379, lambda t: 70 * t), 'ptr')                       # constant spin (loop)
b.motion_blur(pthin)
pthick = b.shape('Petals · thick, spinning past the frame (frames 379-389)', PW, 379, 390, petals(700, 120, 150),
                 fill=[0, 0, 0, 1], pos=(960, 540), anchor=(960, 540))
b.keys_xy(pthick, 'scale', [(f, (v, v), c) for f, v, c in fnp(379, 390, lambda t: 46 + 190 * CB_STATE(t))], 'pk')
b.keys(pthick, 'rotation', fnp(379, 390, lambda t: 70 + 150 * t), 'pkr')
b.keys(pthick, 'opacity', [(379, 100, 'hold'), (386, 100, 'hold')] + fnp(386, 389, lambda t: 100 - 100 * CB_EXIT(t))[1:],
       'pko')
b.motion_blur(pthick)
# the negative window: opens out of the checker square as a band, widens to full width, then fills the frame
WIN = [(381, 340, 340), (383, 1100, 380), (386, 1600, 500), (388, 1920, 640), (389, 1920, 1080)]
WN = b.group('Negative window onto the next shot (checker -> band -> full frame)', PW, 381, 390)
wm = b.rect('window mask', WN, 381, 390, (1920, 1080), [1, 1, 1, 1], pos=(960, 540))
b.keys(wm, 'scaleX', [(f, w_ / 19.2, 'enter') for f, w_, h_ in WIN], 'wmx')
b.keys(wm, 'scaleY', [(f, h_ / 10.8, 'enter') for f, w_, h_ in WIN], 'wmy')
b.mask(WN, wm)
cells = []
for (cx_, cy_) in [(480, 380), (1440, 380), (960, 700), (0, 700), (1920, 700)]:
    cells += rrect_path(cx_ - 240, cy_ - 160, 480, 320, 0)
cm = b.shape('black checker cells over the negative (frames 381-385)', WN, 381, 386, cells, fill=[0, 0, 0, 1],
             pos=(960, 540), anchor=(960, 540))
b.keys(cm, 'rotation', fnp(381, 386, lambda t: 6 * t), 'cmr')
clip('nova3', WN, 381, 390, focus=(960, 640), zoom=1.25, look=dict(invert=1.0, dim=0.0),
     name='nova3 · negative (B22 7.6 s)')
CK = b.group('Checker square (4 x 4), opens at the centre', PW, 377, 382, pos=(960, 540), anchor=(960, 540))
b.keys_xy(CK, 'scale', [(f, (v, v), c) for f, v, c in fnp(377, 381, lambda t: 24 + 76 * CB_ENTER(t))], 'ck')
b.keys(CK, 'rotation', fnp(377, 382, lambda t: 25 * t), 'ckr')
for i in range(4):
    for j in range(4):
        if (i + j) % 2 == 0:
            b.rect(f'cell {i},{j}', CK, 377, 382, (85, 85), [0, 0, 0, 1], pos=(960 - 127.5 + i * 85, 540 - 127.5 + j * 85))
b.rect('checker white', CK, 377, 382, (340, 340), [1, 1, 1, 1], pos=(960, 540))
b.rect('small black square (ref: before the star)', PW, 371, 373, (44, 44), [0, 0, 0, 1], pos=(960, 545))

# ---- the sentence, inside the camera
QCAM = b.group('Camera · type (starts zoomed in on the first words, follows them right; pushes into the cut)', S5,
               307, Q_E, pos=(960, 540), anchor=(960, 540))
camera(QCAM, 307, Q_E)
QL = b.group('Sentence · So why is a dictation company betting on a party app? (ref_type 1:02)', QCAM, 307, Q_E)
# the glass pill under "dictation" (created before the words so it sits above the paper and under nothing)
fd = WF[46]
PX = wc[46]
PY = q_base + 54
PWID, PHT = 176, 48
PILL = b.group('Glass pill · Wispr-style dictation bubble with a live waveform (rises in on "dictation")', QL, fd,
               Q_E, pos=(PX, PY), anchor=(PX, PY))
b.keys(PILL, 'positionY', fnp(fd, fd + 9, lambda u: PY + 18 * (1 - CB_ENTER(u))), 'ply')
b.keys_xy(PILL, 'scale', [(f, (v, v), c) for f, v, c in fnp(fd, fd + 9, lambda u: 70 + 30 * CB_ENTER(u))], 'pls')
b.keys(PILL, 'opacity', fnp(fd, fd + 6, lambda u: 100 * CB_ENTER(u)), 'plo')
b.motion_blur(PILL)
NB, BWD, BGP, BMAX = 15, 4.2, 4.6, 26.0
bx0 = PX - (NB * BWD + (NB - 1) * BGP) / 2 + BWD / 2
for k in range(NB):
    wk = math.sin(math.pi * (k + 0.5) / NB) ** 0.8
    per, ph = 3.1 + 1.7 * ((k * 37) % 11) / 11, (k * 1.9) % (2 * math.pi)
    bar = b.rect(f'waveform bar {k + 1}', PILL, fd, Q_E, (BWD, BMAX), hexc('#5B3BC4'), pos=(bx0 + k * (BWD + BGP), PY),
                 radius=BWD / 2)

    def hgt(u, wk=wk, per=per, ph=ph):
        f = fd + (Q_E - fd) * u
        lv = max(0.16, vo_env(f - 1.5)) * (0.62 + 0.38 * math.sin(2 * math.pi * f / per + ph))
        return 100 * (4.2 + (BMAX - 4.2) * wk * lv) / BMAX
    b.keys(bar, 'scaleY', fnp(fd, Q_E, hgt), 'wv')                  # loop-like motion: linear half-frame keys
lin = lambda w_, h_, c0, c1: {"type": "gradient", "gradientType": "linear", "start": [w_ / 2, 0], "end": [w_ / 2, h_],
                              "stops": [{"offset": 0.0, "color": c0}, {"offset": 1.0, "color": c1}]}
b.rect('glass top sheen', PILL, fd, Q_E, (PWID - 14, PHT * 0.46), [1, 1, 1, 0.5], pos=(PX, PY - PHT * 0.22),
       radius=PHT * 0.23, gradient=lin(PWID - 14, PHT * 0.46, [1, 1, 1, 0.62], [1, 1, 1, 0.0]))
b.rect('glass rim (white)', PILL, fd, Q_E, (PWID, PHT), [0, 0, 0, 0], pos=(PX, PY), radius=PHT / 2, fill=False,
       stroke=([1, 1, 1, 0.95], 1.6))
b.rect('glass edge (hairline, reads on the paper)', PILL, fd, Q_E, (PWID + 3, PHT + 3), [0, 0, 0, 0], pos=(PX, PY),
       radius=PHT / 2 + 1.5, fill=False, stroke=([0.16, 0.14, 0.24, 0.20], 1.0))
gl = b.rect('frosted glass body', PILL, fd, Q_E, (PWID, PHT), [1, 1, 1, 0.45], pos=(PX, PY), radius=PHT / 2,
            gradient=lin(PWID, PHT, [1, 1, 1, 0.66], [1, 1, 1, 0.30]))
b.effect(gl, {"type": "dropShadow", "enabled": True, "blendMode": "normal", "blurRadius": 22,
              "color": [0.12, 0.06, 0.25, 0.16], "offset": [0, 9], "spreadRadius": 0})
for nm, col, (dx, dy), (ew, eh), per in [('lilac', hexc(LILAC, 0.95), (-38, 4), (118, 58), 46),
                                         ('blue', hexc(BLUE, 0.42), (46, -2), (92, 48), 58)]:
    ob = b.shape(f'colour orb behind the glass ({nm}), drifts', PILL, fd, Q_E, [], fill=col, pos=(PX, PY),
                 anchor=(PX, PY), ellipse=((PX + dx, PY + dy), (ew, eh)))
    b.blur(ob, 14)
    b.keys(ob, 'positionX', fnp(fd, Q_E, lambda u, per=per: PX + 10 * math.sin(2 * math.pi * (fd + (Q_E - fd) * u) / per)),
           'orb')
for i, t in Q_TOK:
    f = max(WF[i], 307)
    lid = b.text(t, QL, f, Q_E, t, Q_ST, (q_pos[i][0], q_base))
    b.keys(lid, 'opacity', fnp(f, f + 8, lambda u: 28 + 72 * CB_ENTER(u)), 'qo')
    eid = b.blur(lid, 2.6)
    b.effect_keys(lid, eid, 'blurriness', [(f, blur_b(2.6), 'enter'), (f + 8, 0.0, 'enter')])
# the paper texture: world-locked, on the same camera (v6 note #3 texture, v7 note #7 camera)
asset('img-paper', 'image', ROOT + '/source/textures/paper.png')
PCAM = b.group('Camera · paper (same path as the type)', S5, 307, Q_E, pos=(960, 540), anchor=(960, 540))
camera(PCAM, 307, Q_E)
still('Paper texture (source/textures/paper.png)', PCAM, 307, Q_E, 'img-paper', (2200, 1240), (3200, 1800), (1100, 560))
