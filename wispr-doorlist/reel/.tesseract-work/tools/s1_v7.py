# ================================================================== S1 · HOOK 0-89
# "Wispr Flow just acquired a college app that students use to get into parties."
# v7 note #14: frames 0-56 are ref_pacing 0:00-0:02.24 copied one to one, with our founder and in the serif
# (Newsreader SemiBold, not Inter). Frame for frame:
#   0-27   Tanay cut out on Wispr lilac in front of the giant Wispr symbol: a fast zoom-out through a mosaic resolve
#          (whole frame 0-8, then the person, then only the jacket until 22); eight white blocks step round a 3 x 3
#          grid, two frames on and one off (3-25, root layers); the name is stacked top left ("Wispr" on 2, "Flow"
#          on 9) and the small sub-line sits centred under it, re-centring as each word lands, as in the ref;
#   28-29  a white oval flash, the type ghosted;
#   30-40  the frame drops to a card on the light ground and shrinks (88 % -> 55 %, decelerating), the type black
#          off the card and Doorlist blue on it;
#   39-41  a one-frame negative strip wipes across in thirds (root layers, over the type too);
#   41     cut to Tanay's interview (B35, the Wispr wall behind him), dust drifting in front;
#   49     "that" replaces the sub-line and orange dots scatter in below it; the name leaves on 54; the dots draw
#          "students" with a target ring on its first letter; the letters turn solid left to right (63-67);
#   62-66  a quick push in on Tanay; 67-71 a whip (the camera pans right) onto the party, "students" centred.
# After 2.24 s (outside the note) the ref's structure carries on: the party shot under the letterbox, a tilt down
# onto the second party shot (v6 note #2: the camera moves, not the type), the negative frame and the white frame.
S1 = scene('S1 · Hook: ref_pacing 0:00-0:03.8 one to one with Tanay (serif type)', 0, 90)
HN = Style(NEWS_FAMILY, 'SemiBold', 120, 600, 72, -14, '#FFFFFF')   # cap 86 px, as the ref's name (85 px)
HS = Style(NEWS_FAMILY, 'SemiBold', 46, 600, 36, -6, '#FFFFFF')
N_LINES = [('Wispr', 168, 403, 2), ('Flow', 192, 500, WF[1])]      # the ref's name lines: x 168 / 192, baselines
N_RIGHT = max(x + HN.advance(t) for t, x, _, _ in N_LINES)
N_CX = (168 + N_RIGHT) / 2                                          # the sub-line centres under the name block
HS_BASE = 556
NAME_END = 54                                                       # ref: the name leaves as the dot word forms
SUBW = ['just', 'acquired', 'a', 'college', 'app']
SUB_IV = [(WF[2 + k], WF[3 + k] if k < 4 else WF[7], ' '.join(SUBW[:k + 1])) for k in range(5)] + \
         [(WF[7], NAME_END, 'that')]
SH_T = {"type": "dropShadow", "enabled": True, "blendMode": "normal", "blurRadius": 24, "color": [0, 0, 0, 0.32],
        "offset": [0, 3], "spreadRadius": 0}
SH_S = dict(SH_T, blurRadius=14, color=[0, 0, 0, 0.4], offset=[0, 2])
# the card (ref 0:01.20-0:01.60): 88 % on frame 30, decelerating to 55 % by 41 (measured on the ref)
CARD_K = [(0, 100, 'hold'), (30, 88, 'hold')] + fnp(30, 41, lambda t: 88 - 33 * (1 - (1 - t) ** 2.6))[1:]
CARD_C = (970, 540)


def hook_type(a, e, color='#FFFFFF', opacity=100, masked=None, name=None):
    """The hook's name block and sub-line for frames a..e (laid out as in the ref)."""
    G = b.group(name or f'Hook type · {color} {opacity}% · frames {a}-{e - 1}', TYPE, a, e, opacity=opacity)
    if masked is not None:
        m = b.rect('Card-shaped mask (follows the shrinking card)', G, a, e, (W, H), [1, 1, 1, 1], pos=CARD_C)
        b.keys_xy(m, 'scale', [(f, (v, v), c) for f, v, c in CARD_K if f >= a] or [(a, (100, 100), 'hold')], 'tm')
        b.mask(G, m, inverted=masked)
    white = color == '#FFFFFF'
    for t, x, base, f0 in N_LINES:
        f, g = max(f0, a), min(e, NAME_END)
        if f < g:
            lid = b.text(f'Name · {t}', G, f, g, t, HN.with_(color=color), (x, base))
            if white:
                b.effect(lid, SH_T)
    for f0, f1, txt in SUB_IV:
        f, g = max(f0, a), min(f1, e, NAME_END)
        if f < g:
            lid = b.text(f'Sub-line · {txt}', G, f, g, txt, HS.with_(color=color), (N_CX - HS.advance(txt) / 2, HS_BASE))
            if white:
                b.effect(lid, SH_S)
    return G


hook_type(0, 28)
hook_type(28, 30, '#000000', 14, name='Hook type · ghost in the flash')
hook_type(30, 41, BLUE, masked=False, name='Hook type · Doorlist blue where it crosses the card')
hook_type(30, 41, '#000000', masked=True, name='Hook type · black off the card')
hook_type(41, NAME_END, name='Hook type · white over the interview')

# "students": the ref's dot-matrix word, left under the name (x 90), built from orange dots; letters turn solid left to
# right; it rides the whip out with the interview. A centred copy arrives with the party (below).
ST_DOT = Style(NEWS_FAMILY, 'SemiBold', 230, 600, 72, -20, '#FFFFFF')
SW = 'students'
DOT_X, DOT_BASE = 90, 712
WHIP = (67, 71)
whip_out = fnp(WHIP[0], WHIP[1], lambda t: -1920 * io_expo(t))
whip_in = fnp(WHIP[0], WHIP[1], lambda t: 1920 * (1 - io_expo(t)))
DW = b.group('Dot word · "students" (rides the whip out with the interview)', TYPE, WF[7], WHIP[1])
b.keys(DW, 'positionX', [(WF[7], 0, 'hold')] + whip_out, 'dwx')
b.motion_blur(DW)
f_d = WF[7]                                            # 49: the dots scatter in with "that" (ref: with "of")
d1 = b.group('Dot word · orange dots scatter in', DW, f_d, 55)
dots_fx(d1, 12, 4.0, 0, 7, [(f_d, 2.8, 'enter'), (55, 0.6, 'enter')], [(f_d, 0.8, 'enter'), (55, 0.35, 'enter')])
b.text('students (dot source)', d1, f_d, 55, SW, ST_DOT, (DOT_X, DOT_BASE))
d2 = b.group('Dot word · dotted outline forms', DW, 55, 63)
dots_fx(d2, 9, 3.1, 1, 9, [(55, 0.45, 'enter'), (62, 0.0, 'enter')], [(55, 0.25, 'enter'), (62, 0.0, 'enter')])
b.text('students (dot source)', d2, 55, 63, SW, ST_DOT, (DOT_X, DOT_BASE))
for k, f in enumerate(range(63, 67)):                 # letters turn solid white left to right, two per frame
    pre = SW[:2 * (k + 1)]
    wpre = ST_DOT.advance(pre)
    dg = b.group(f'Dot word · dotted remainder (frame {f})', DW, f, f + 1)
    dots_fx(dg, 9, 3.1, 1, 9 + k, 0.0, 0.0)
    b.text('students (dot source)', dg, f, f + 1, SW, ST_DOT, (DOT_X, DOT_BASE))
    mk = b.rect(f'mask · letters already solid ({pre})', DW, f, f + 1, (wpre + 10, 420), [1, 1, 1, 1],
                pos=(DOT_X + (wpre + 10) / 2 - 5, DOT_BASE - 150))
    b.mask(dg, mk, inverted=True)
    sl = b.text(f'"{pre}" solid (frame {f})', DW, f, f + 1, pre, ST_DOT, (DOT_X, DOT_BASE))
    b.effect(sl, SH_T)
sl = b.text('students · solid', DW, 67, WHIP[1], SW, ST_DOT, (DOT_X, DOT_BASE))
b.effect(sl, SH_T)
# the target ring on the first letter (ref 0:02.16-0:02.40: an orange reticle on the "O")
s_box = ST_DOT.ink('s')
RC = (DOT_X + (s_box[0] + s_box[2]) / 2, DOT_BASE + (s_box[1] + s_box[3]) / 2)
RT = b.group('Target ring on the first letter (orange, ref 0:02.2)', DW, 54, 61, pos=RC, anchor=RC)
b.keys_xy(RT, 'scale', [(54, (60, 60), 'enter'), (57, (100, 100), 'enter')], 'rt')
b.keys(RT, 'opacity', [(54, 0, 'enter'), (56, 100, 'enter'), (59, 100, 'exit'), (61, 0, 'exit')], 'rto')
ORANGE = [1.0, 0.42, 0.1, 1]
for r_, w_ in [(92, 3.0), (60, 2.2)]:
    b.shape(f'ring r{r_}', RT, 54, 61, [], stroke=(ORANGE, w_, []), ellipse=(RC, (2 * r_, 2 * r_)))
for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
    b.shape('tick', RT, 54, 61, [M(RC[0] + dx * 100, RC[1] + dy * 100), Ln(RC[0] + dx * 124, RC[1] + dy * 124)],
            stroke=(ORANGE, 3.0, []))

# the party: "students" centred (the ref's word after its glide), the sub-line under it, word by word
T_BASE, S_BASE = 700, 790
SUB = HS.with_(size=60, tracking=-8)
PT = b.group('Party type · "students" centred, sub-line (arrives with the whip)', TYPE, WHIP[0], 89)
b.keys(PT, 'positionX', whip_in, 'ptx')
b.motion_blur(PT)
sl = b.text('students · centred', PT, WHIP[0], 89, SW, ST_DOT, (960 - ST_DOT.advance(SW) / 2, T_BASE))
b.effect(sl, SH_T)
sw_ = ['use', 'to', 'get', 'into', 'parties']
sp_ = SUB.advance(' ')
x_ = 960 - (sum(SUB.advance(t) for t in sw_) + sp_ * 4) / 2
for t, i in zip(sw_, range(9, 14)):
    lid = b.text(f'Sub-line · {t}', PT, max(WF[i], 71), 89, t, SUB, (x_, S_BASE))
    b.effect(lid, SH_S)
    x_ += SUB.advance(t) + sp_

# visuals, top to bottom
invert(S1, 88, 89, name='Negative frame (ref_pacing 0:03.76)')
b.rect('White frame (ref_pacing 0:03.80)', FLASH, 89, 90, (W, H), [1, 1, 1, 1], pos=(960, 540))
letterbox(S1, 56, 89, 118, slide=(56, 60), curve='enter', name='Letterbox bars (ref_pacing 0:02.24)')


def light_oval(parent, a, e, name):
    """The ref's white oval: near-white centre, soft grey corners (flash frames and the card's ground)."""
    g = b.group(name, parent, a, e)
    w = b.rect('White oval centre', g, a, e, (1900, 1900), [1, 1, 1, 1], pos=(960, 540), scale=(100, 60))
    b.blur(w, 90)
    ground(g, a, e, hexc('#CFCDCD'), 'Grey #CFCDCD')
    return g


light_oval(S1, 28, 30, 'Flash · white oval (ref_pacing 0:01.12, two frames)')
# mosaic resolve (ref 0:00-0:00.9): whole frame, then the person, then only the jacket
mk_p = b.rect('mosaic mask · person', S1, 9, 15, (1150, 1080), [1, 1, 1, 1], pos=(1010, 560))
mk_j = b.rect('mosaic mask · jacket', S1, 15, 23, (1100, 500), [1, 1, 1, 1], pos=(1000, 840))
mosaic(S1, 0, 2, 48, 'Mosaic 48 px · whole frame (frames 0-1)')
mosaic(S1, 2, 5, 32, 'Mosaic 32 px · whole frame (frames 2-4)')
mosaic(S1, 5, 9, 22, 'Mosaic 22 px · whole frame (frames 5-8)')
mosaic(S1, 9, 15, 14, 'Mosaic 14 px · person (frames 9-14)', mk_p)
mosaic(S1, 15, 23, 9, 'Mosaic 9 px · jacket (frames 15-22)', mk_j)

# the card: masked to exactly the frame; after the flash it drops to 88 % and shrinks to 55 % (uniform, as the ref)
CARD = b.group('Hook card · the frame, then a card on the light ground (88 % -> 55 %)', S1, 0, 41, pos=CARD_C,
               anchor=(960, 540))
b.keys_xy(CARD, 'scale', [(f, (v, v), c) for f, v, c in CARD_K], 'card')
b.motion_blur(CARD)
cm = b.rect('Card mask (frame-sized)', CARD, 0, 41, (W, H), [1, 1, 1, 1], pos=(960, 540))
FACE6 = (1060, 340)                             # Tanay's face on the frame (hook6_frames)
ZOOM = b.group('Camera · fast zoom-out from Tanay\'s face (baked squash and stretch), then a slow breath', CARD,
               0, 41, pos=FACE6, anchor=FACE6)
b.mask(ZOOM, cm)
ZU = [262, 178, 134, 114, 104.5, 99.2, 97.4, 98.0, 99.3, 100.4, 100.6, 100.2, 100.0]
ZR = [1.34, 1.12, 0.84, 0.88, 0.95, 1.015, 1.03, 1.01, 0.995, 1.0, 1.0, 1.0, 1.0]
zx, zy = stretch_xy(None, 0, ZU, ZR)
b.keys(ZOOM, 'scaleX', zx + [(41, 101.6, 'breath')], 'zm')
b.keys(ZOOM, 'scaleY', zy + [(41, 101.6, 'breath')], 'zm')
b.motion_blur(ZOOM)
for k in range(41):
    aid = asset(f'img-t6{k + 1:03d}', 'image', ROOT + f'/source/cutouts/hook6_frames/h{k + 1:03d}.png')
    b.image(f'Tanay cut-out · B32 Voice Summit stage 89.0 s + {k} f', ZOOM, k, k + 1, aid, (0, 0, W, H))
wispr_bars(ZOOM, 0, 41, 820, (960, 470), name='Wispr symbol, giant, white (behind Tanay)')
vignette_ground(ZOOM, 0, 41, hexc('#B98DF2'), hexc('#5A3494'), 'Wispr lilac ground with oval vignette')
csh = b.rect('Card soft shadow', CARD, 30, 41, (W, H), [0, 0, 0, 0.32], pos=(960, 572))
b.blur(csh, 40)
light_oval(S1, 30, 41, 'Light ground under the card (white oval, grey corners)')

# Tanay's interview (B35, Wispr wall), then the whip out (the camera pans right onto the party)
FW = b.group('Interview world · Tanay (B35), dust in front; whips out left 67-71', S1, 41, WHIP[1])
b.keys(FW, 'positionX', [(41, 0, 'hold')] + whip_out, 'fwx')
b.motion_blur(FW)
DR = b.group('Dust specks drifting down (ref 0:01.7-0:02.7)', FW, 41, WHIP[1])
rd = random.Random(41)
for k in range(46):
    x0, y0 = rd.uniform(0, W), rd.uniform(-40, H)
    sz = rd.choice([3, 3, 4, 5, 6])
    d = b.rect(f'speck {k}', DR, 41, WHIP[1], (sz, sz), [1, 1, 1, rd.uniform(0.35, 0.8)], pos=(x0, y0),
               radius=sz / 2)
    move(d, 'positionY', 41, WHIP[1], y0, y0 + rd.uniform(26, 60), CB_STATE, 'dy')
    if sz > 4:
        b.blur(d, 1.2)
CAMF = b.group('Camera on Tanay · a quick push in (62-66, enter curve)', FW, 41, WHIP[1], pos=(1010, 400),
               anchor=(1010, 400))
b.keys_xy(CAMF, 'scale', [(41, (100, 100), 'hold'), (62, (100.8, 100.8), 'breath')] +
          [(f, (v, v), c) for f, v, c in fnp(62, 66, lambda t: 100.8 + 11.2 * CB_ENTER(t))[1:]] +
          [(WHIP[1], (113.5, 113.5), 'breath')], 'cfs')
b.motion_blur(CAMF)
clip('tanay_talk', CAMF, 41, WHIP[1], focus=(880, 520), zoom=1.08, look=dict(dim=0.3),
     name='Tanay · interview close-up, Wispr wall (B35 21:45)')

# the party: shot A then a tilt down onto shot B (one camera, motion blur); it whips in from the right 67-71
PWD = b.group('Party world · whips in from the right 67-71', S1, WHIP[0], 89)
b.keys(PWD, 'positionX', whip_in, 'pwx')
b.motion_blur(PWD)
CAM1 = b.group('Camera · push on shot A, tilt down onto shot B, push on B (motion blur)', PWD, WHIP[0], 89,
               pos=(960, 540), anchor=(960, 540))
b.keys_xy(CAM1, 'scale', [(f, (v, v), c) for f, v, c in
                          fnp(WHIP[0], 78, lambda t: 100 + 4 * CB_STATE(t)) + fnp(78, 84, lambda t: 104 - 3 * CB_STATE(t))[1:] +
                          fnp(84, 89, lambda t: 101 + 3 * CB_STATE(t))[1:]], 'c1s')
b.motion_blur(CAM1)
WLD1 = b.group('World · shot A above shot B', CAM1, WHIP[0], 89)
b.keys(WLD1, 'positionY', fnp(WHIP[0], 78, lambda t: -16 * CB_STATE(t)) +
       fnp(78, 84, lambda t: -16 - 1080 * CB_STATE(t))[1:] + fnp(84, 89, lambda t: -1096 - 12 * CB_STATE(t))[1:], 'w1y')
b.motion_blur(WLD1)
clip('pb_selfie', WLD1, 78, 89, pos=(960, 540 + 1080), look=dict(dim=0.42),
     name='Party shot B · friends in a club (Mixkit 42292) · under shot A')
clip('pa_varsity', WLD1, WHIP[0], 84, look=dict(dim=0.36), name='Party shot A · house party (Mixkit 46884)')
ground(S1, 41, 89, [0, 0, 0, 1], 'Black (under the shots and the whip)')
