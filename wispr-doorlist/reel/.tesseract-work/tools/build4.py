"""v4 of the Wispr Flow x Doorlist reel: the second Frame.io review (15 notes) plus the HUD request.

Built on v3's caption engine and helpers. New in v4: baked motion-curves keys (stretch zoom, overshoot-
twice settles, whip moves with anticipation), one-shot 3D motion graphics in place of cut chains
(wristbands -> QR -> phone, funding cards -> Wispr, the single-canvas camera move, the ECG track), the
match-cut voice-AI montage, the doubling video grid, the light-traced Doorlist logo, full-number counters
and ref_type's HUD tracking overlay sprinkled over footage.

Inputs: .tesseract-work/timeline.json (VO word frames), selects/v3_clips.json (clips3.py),
build/map.json (US campus map). Output: build/actions.json, assets.json, blend.json (run make.py next).
All times are composition frames at 25 fps.
"""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blib import *
from tl import TL, END, WF

WORK = ROOT + '/.tesseract-work'
OUT = WORK + '/build'
os.makedirs(OUT, exist_ok=True)
CL = json.load(open(WORK + '/selects/v3_clips.json'))
MAP = json.load(open(OUT + '/map.json'))

b = Builder()
A = b.A
rnd = random.Random(20261202)
ASSETS = []
P = lambda n, d, lo, hi, v: {"name": n, "description": d, "min": lo, "max": hi, "default": v}
DARK = '#111111'
BLUE = '#0148FF'          # Doorlist blue (B06)
LILAC = '#E0ACFF'         # Wispr lilac (B04)


def asset(aid, kind, path):
    if aid not in [x[0] for x in ASSETS]:
        ASSETS.append((aid, kind, path))
    return aid


# =================================================================== media
_seed = [11]


def fit_custom(src_w, src_h, box_w, box_h, focus=None, zoom=1.0):
    s = max(box_w / src_w, box_h / src_h) * zoom
    fx, fy = focus if focus else (src_w / 2, src_h / 2)
    cx = box_w / 2 + (src_w / 2 - fx) * s
    cy = box_h / 2 + (src_h / 2 - fy) * s
    hw, hh = src_w * s / 2, src_h * s / 2
    cx = min(max(cx, box_w - hw), hw)
    cy = min(max(cy, box_h - hh), hh)
    return {"custom": {"scale": [s, s], "contentCenter": [cx, cy]}}


def clip(cid, parent, a, e, box=(W, H), pos=(960, 540), off=0, focus=None, zoom=1.0, look=None, name=None,
         scale=(100, 100), rot=0, opacity=100):
    """Video layer of a v3 clip. `off` = frames after the clip's in-point shown on frame a."""
    c = CL[cid]
    asset(c['asset'], 'video', c['path'])
    src_in = c['handle_ms'] + ms(off)
    dur = ms(e) - ms(a)
    assert src_in >= 0 and src_in + dur <= c['dur_ms'], (cid, src_in, dur, c['dur_ms'])
    bw, bh = box
    lid = b.nid()
    b._base("createFxVideoLayer", lid, name or f"{cid} · {c['src']} {c['in']:.2f}s", parent, a, e,
            {"transform": xf(pos, (bw / 2, bh / 2), scale, rot, opacity),
             "sourceRange": {"start": int(src_in), "duration": dur},
             "sourceIntrinsicDuration": int(c['dur_ms']), "volume": 0.0,
             "source": {"assetId": c['asset'], "fit": fit_custom(c['w'], c['h'], bw, bh, focus, zoom),
                        "sourceRect": {"x": 0.0, "y": 0.0, "width": float(bw), "height": float(bh)}}})
    _seed[0] += 7
    L = dict(seed=_seed[0] % 997, dim=0.3, grain=0.15)
    L.update(look or {})
    b.footage_look(lid, **L)
    return lid


def still(name, parent, a, e, aid, src_wh, box, pos, focus=None, zoom=1.0, rot=0, scale=(100, 100), opacity=100):
    bw, bh = box
    lid = b.nid()
    return b._base("createFxImageLayer", lid, name, parent, a, e,
                   {"transform": xf(pos, (bw / 2, bh / 2), scale, rot, opacity),
                    "source": {"assetId": aid, "fit": fit_custom(src_wh[0], src_wh[1], bw, bh, focus, zoom),
                               "sourceRect": {"x": 0.0, "y": 0.0, "width": float(bw), "height": float(bh)}}})


def push(lid, a, e, s0=100, s1=104, curve='glide'):
    b.keys_xy(lid, 'scale', [(a, (s0, s0), curve), (e, (s1, s1), curve)], 'push')


def ground(parent, a, e, color, name):
    return b.rect(name, parent, a, e, (W, H), color, pos=(960, 540))


def grad_radial(size, inner, outer, mid=None):
    w, h = size
    stops = [{"offset": 0.0, "color": inner}]
    if mid:
        stops.append({"offset": 0.5, "color": mid})
    stops.append({"offset": 1.0, "color": outer})
    return {"type": "gradient", "gradientType": "radial", "start": [w / 2, h / 2], "end": [w, h / 2],
            "stops": stops}


def vignette_ground(parent, a, e, centre, edge, name):
    """Brand-colour or grey ground with the refs' oval vignette (light centre, darker corners)."""
    return b.rect(name, parent, a, e, (2400, 2400), centre, pos=(960, 540), scale=(100, 56),
                  gradient=grad_radial((2400, 2400), centre, edge))


def grey_ground(parent, a, e, name='Light grey vignette ground (ref_pacing card shrink)'):
    g = b.group(name, parent, a, e)
    w = b.rect('White oval centre', g, a, e, (1700, 1700), [1, 1, 1, 1], pos=(960, 540), scale=(100, 58), opacity=95)
    b.blur(w, 70)
    ground(g, a, e, hexc('#C9C7C9'), 'Grey #C9C7C9')
    return g


def mosaic(parent, a, e, px, name, mask=None):
    lid = b.adjust(name, parent, a, e)
    b.effect(lid, {"type": "mosaic", "horizontalBlocks": max(1, round(W / px)), "verticalBlocks": max(1, round(H / px)),
                   "sharpColors": True})
    if mask is not None:
        b.mask(lid, mask)
    return lid


def invert(parent, a, e, x0=0.0, x1=1.0, y0=0.0, y1=1.0, name=None):
    lid = b.adjust(name or f'Negative · frames {a}-{e - 1}', parent, a, e)
    b.shader(lid, 'invertRegion', 'Negative inside a rectangle (uv units): ref_pacing strip wipes and '
                                  'ref_type negative flash frames.', 'invert_region.wgsl',
             [P('animationTime', 'Engine clock in seconds.', 0, 3600, 0), P('amount', 'Negative mix.', 0, 1, 1.0),
              P('x0', 'Left (uv).', 0, 1, x0), P('x1', 'Right (uv).', 0, 1, x1), P('y0', 'Top (uv).', 0, 1, y0),
              P('y1', 'Bottom (uv).', 0, 1, y1), P('_pad0', 'Unused.', 0, 1, 0), P('_pad1', 'Unused.', 0, 1, 0)])
    return lid


def glitch(parent, a, e, seed, slices=5, smin=40, smax=150, rgb=8, name=None):
    lid = b.adjust(name or f'Glitch slices · frames {a}-{e - 1}', parent, a, e)
    b.shader(lid, 'glitchSlices', 'Horizontal slices shifted sideways with an RGB split (ref_type line exits).',
             'glitch_slices.wgsl',
             [P('animationTime', 'Engine clock in seconds.', 0, 3600, 0), P('seed', 'Per-cut seed.', 0, 1000, seed),
              P('slices', 'Number of slices.', 0, 8, slices), P('shiftMin', 'Smallest shift (px).', 0, 400, smin),
              P('shiftMax', 'Largest shift (px).', 0, 400, smax), P('rgbSplit', 'RGB split (px).', 0, 40, rgb),
              P('_pad0', 'Unused.', 0, 1, 0), P('_pad1', 'Unused.', 0, 1, 0)])
    return lid


def dots_fx(G, cell, radius, outline, seed, scatter, drop, rgb=(1.0, 0.42, 0.1), ring=0):
    """Dot-matrix shader on a group (ref_pacing orange dot word). scatter/drop: float or [(f, v, curve)]."""
    eid = b.shader(G, 'dotMatrix', 'Redraws the group as round dots; scatter and drop re-seed every frame.',
                   'dot_matrix.wgsl',
                   [P('animationTime', 'Engine clock in seconds.', 0, 3600, 0), P('cell', 'Grid pitch (px).', 1, 64, cell),
                    P('radius', 'Dot radius (px).', 0, 32, radius),
                    P('scatter', 'Dot jitter (cells).', 0, 3, scatter if not isinstance(scatter, list) else scatter[0][1]),
                    P('drop', 'Share of dots hidden.', 0, 1, drop if not isinstance(drop, list) else drop[0][1]),
                    P('outline', '1 = only edge dots.', 0, 1, outline), P('seed', 'Seed.', 0, 1000, seed),
                    P('ring', '1 = ring dots.', 0, 1, ring), P('r', 'Red.', 0, 1, rgb[0]), P('g', 'Green.', 0, 1, rgb[1]),
                    P('b', 'Blue.', 0, 1, rgb[2]), P('_pad0', 'Unused.', 0, 1, 0)])
    if isinstance(scatter, list):
        b.effect_keys(G, eid, 'scatter', scatter)
    if isinstance(drop, list):
        b.effect_keys(G, eid, 'drop', drop)
    return eid


def letterbox(parent, a, e, h=110, slide=None, curve='glide', name='Letterbox bars'):
    """Cinematic bars. slide=(f0, f1): bars travel in from off-frame between f0 and f1."""
    G = b.group(f'{name} · {h} px', parent, a, e)
    top = b.rect('Bar top', G, a, e, (W, h), [0, 0, 0, 1], pos=(960, h / 2))
    bot = b.rect('Bar bottom', G, a, e, (W, h), [0, 0, 0, 1], pos=(960, H - h / 2))
    if slide:
        f0, f1 = slide
        b.keys(top, 'positionY', [(f0, -h / 2, curve), (f1, h / 2, curve)], 'lb')
        b.keys(bot, 'positionY', [(f0, H + h / 2, curve), (f1, H - h / 2, curve)], 'lb')
    return G


def card(parent, a, e, size, pos, content, radius=22, border=0.35, shadow=0.45, name='Card'):
    """Rounded card: content(G, box, pos) draws the media; mask, 2 px border and soft shadow."""
    G = b.group(name, parent, a, e, pos=pos, anchor=pos)
    if border:
        b.rect('Card border 2 px', G, a, e, size, [1, 1, 1, 0], pos=pos, radius=radius, fill=False,
               stroke=([1, 1, 1, border], 2))
    m = b.rect('Card mask', G, a, e, size, [1, 1, 1, 1], pos=pos, radius=radius)
    lid = content(G, size, pos)
    b.mask(lid, m)
    if shadow:
        s = b.rect('Card shadow', G, a, e, size, [0, 0, 0, shadow], pos=(pos[0], pos[1] + 30), radius=radius)
        b.blur(s, 30)
    return G


def rise(G, a, pos, dist=900, dur=7):
    """Card rises from below the frame to its place (note 4): position on settle, motion blur."""
    b.keys(G, 'positionY', [(a, pos[1] + dist, 'snapOut'), (a + dur, pos[1], 'settle')], 'rise')
    b.motion_blur(G)


# =================================================================== type
CAP = Style(NEWS_FAMILY, 'Regular', 60, 400, 24, 0, '#FFFFFF')
SANS_BEAT = Style(INTER_FAMILY, 'Bold', 64, 700, 32, 10, '#FFFFFF')
LINES = []


def halo(lid, st, strength=1.0, shadow=False):
    """ref_type: soft white halo round every caption word; `shadow` adds a soft dark shadow so white
    words stay readable over light grey grounds."""
    if st.color == '#FFFFFF':
        b.effect(lid, {"type": "dropShadow", "enabled": True, "blendMode": "normal", "blurRadius": 14,
                       "color": [1, 1, 1, 0.5 * strength], "offset": [0, 0], "spreadRadius": 0})
        if shadow:
            b.effect(lid, {"type": "dropShadow", "enabled": True, "blendMode": "normal", "blurRadius": 18,
                           "color": [0, 0, 0, 0.55], "offset": [0, 2], "spreadRadius": 0})


def word(parent, f, e, txt, st, pos, entry=True, shadow=False, opacity=100, name=None):
    """One caption word from frame f: appears grey (45%) and blurred (sigma 3), sharpens and brightens
    to white over 3 frames (ref_type)."""
    lid = b.text(name or txt, parent, f, e, txt, st, pos, opacity=opacity)
    halo(lid, st, shadow=shadow)
    if entry and e - f > 1:
        b.keys(lid, 'opacity', [(f, 45 * opacity / 100, 'glide'), (min(f + 3, e), opacity, 'glide')], 'w')
        eid = b.blur(lid, 3)
        b.effect_keys(lid, eid, 'blurriness', [(f, blur_b(3), 'glide'), (min(f + 3, e), 0.0, 'glide')])
    return lid


def pill(parent, f, x, base, st, w, e, name=None):
    """Emphasis flare (ref_type 'companies'): a solid glowing rounded pill covers the word's slot for
    2 frames, then dissolves over 2 frames to reveal the word."""
    ch = st.cap()
    h = 1.3 * ch
    pw = w + 0.45 * ch
    cx, cy = x + w / 2, base - ch / 2
    a0 = max(f - 1, b.start[parent])
    e0 = min(f + 3, e)
    G = b.group(name or 'Pill flare', parent, a0, e0)
    fill = hexc(st.color)
    for sig, op in ([(None, 100), (GLOW_TIGHT, 90), (GLOW_WIDE * 0.6, 60)] if st.color == '#FFFFFF' else [(None, 100)]):
        lid = b.rect('pill' + (f' · glow {sig:g}px' if sig else ''), G, a0, e0, (pw, h), fill, pos=(cx, cy),
                     radius=h / 2, opacity=op)
        if sig:
            b.blur(lid, sig)
            b.screen(lid)
    if e0 - (f + 1) >= 1:
        b.keys(G, 'opacity', [(f + 1, 100, 'glide'), (e0, 0, 'glide')], 'pf')
    return G


def flicker(parent, f, e, txt, st, x, base, shadow=False, n=5):
    """ref_type line start: single letters of the word flash in random order ('u', 'o', 'y u', 'yo')
    for n frames, then the whole word holds."""
    lock = min(f + n, e)
    G = b.group(f'Letter flicker · {txt}', parent, f, lock)
    idx = [k for k, c in enumerate(txt) if c != ' ']
    shown = {k: [] for k in idx}
    for fr in range(f, lock):
        for k in rnd.sample(idx, min(len(idx), rnd.choice([1, 1, 2]))):
            shown[k].append(fr)
    for k, frs in shown.items():
        runs = []
        for fr in frs:
            if runs and runs[-1][1] == fr:
                runs[-1][1] = fr + 1
            else:
                runs.append([fr, fr + 1])
        for r0, r1 in runs:
            lid = b.text(f'"{txt[k]}" frames {r0}-{r1 - 1}', G, r0, r1, txt[k], st, (x + st.advance(txt[:k]), base))
            halo(lid, st, shadow=shadow)
    if lock < e:
        word(parent, lock, e, txt, st, (x, base), entry=False, shadow=shadow)


def bloom(parent, f, e, txt, st, x, base, w, shadow=False):
    """ref_type 'servers': the word fills the frame in heavy white bloom for 3 frames, the frame clears
    for 1, the word lands in its slot glowing hard for 2 frames, then settles as a caption word."""
    probe = st.with_(size=100)
    size = min(560, 1700 / probe.advance(txt) * 100)
    big = st.with_(size=size, color='#FFFFFF')
    l, t, r, bt = big.ink(txt)
    ch = big.cap()
    cy = base - st.cap() / 2
    bx, bb = 960 - (l + r) / 2, cy + ch / 2
    e1 = min(f + 3, e)
    G = b.group(f'Bloom · {txt} (frame-filling)', parent, f, e1, pos=(960, cy), anchor=(960, cy))
    b.text(f'{txt} · sharp', G, f, e1, txt, big, (bx, bb))
    for sig, op in [(18, 100), (70, 90)]:
        g = b.text(f'{txt} · bloom {sig}px', G, f, e1, txt, big, (bx, bb), opacity=op)
        b.blur(g, sig)
        b.screen(g)
    band = b.rect('Bloom light band', G, f, e1, (2200, ch * 1.6), [1, 1, 1, 0.35], pos=(960, cy))
    b.blur(band, 60)
    b.screen(band)
    if e1 - f > 1:
        b.keys(G, 'positionX', [(f, 940, 'glide'), (e1, 990, 'glide')], 'bl')
        b.keys_xy(G, 'scale', [(f, (100, 100), 'glide'), (e1, (104, 104), 'glide')], 'bls')
    if f + 4 < e:
        e2 = min(f + 6, e)
        G2 = b.group(f'Bloom · {txt} (lands in slot, hard glow)', parent, f + 4, e2)
        b.text(f'{txt} · sharp', G2, f + 4, e2, txt, st, (x, base))
        for sig, op in [(10, 100), (28, 90)]:
            g = b.text(f'{txt} · glow {sig}px', G2, f + 4, e2, txt, st, (x, base), opacity=op)
            b.blur(g, sig)
            b.screen(g)
        if e2 < e:
            word(parent, e2, e, txt, st, (x, base), entry=False, shadow=shadow)


def layout(toks, y, regular, emph, x_left=None, cx=960):
    """Word slots of one line: [(x_pen, baseline, style, width)], centred on cx (or left-aligned at
    x_left), cap-height centre on y, emphasis words on the same baseline."""
    sp = regular.advance(' ')
    sts = [emph if e else regular for _, _, e in toks]
    widths = [st.advance(t) for (_, t, _), st in zip(toks, sts)]
    total = sum(widths) + sp * (len(toks) - 1)
    x = cx - total / 2 if x_left is None else x_left
    base = y + regular.cap() / 2
    out = []
    for st, w in zip(sts, widths):
        out.append((x, base, st, w))
        x += w + sp
    return out


def parse3(spec):
    """'idx:word *idx:emph !idx:bloom idx@frame:word' -> [(idx, frame, text, emph, bloom)]"""
    out = []
    for tok in spec.split():
        head, txt = tok.split(':', 1)
        mark = ''
        if head[0] in '*!':
            mark, head = head[0], head[1:]
        if '@' in head:
            i, fr = head.split('@')
            i, fr = int(i), int(fr)
        else:
            i = int(head)
            fr = WF[i]
        out.append((i, fr, txt.replace('_', ' '), mark == '*', mark == '!'))
    return out


def cap(spec, a, e, y=540, x_left=None, dark=False, flick=False, shadow=False, size=60, esize=76, parent=None,
        name=None, drift=-12, cx=960):
    """One caption line, ref_type: the line is laid out in its final position; words appear in place
    on their VO frames; the whole line drifts ~12 px left over its life; it ends on a hard cut at e."""
    toks = parse3(spec)
    reg = CAP.with_(size=size, color=DARK if dark else '#FFFFFF')
    em = reg.with_(size=esize)
    slots = layout([(i, t, emph) for i, fr, t, emph, bl in toks], y, reg, em, x_left, cx)
    nm = name or ('Caption · ' + ' '.join(t for _, _, t, _, _ in toks))
    G = b.group(nm, parent or TYPE, a, e)
    LINES.append((parent or TYPE, y, a, e, nm))
    if drift and e - a > 2:
        b.keys(G, 'positionX', [(a, 0, 'glide'), (e, drift, 'glide')], 'drift')
    for k, ((i, fr, t, emph, bl), (x, base, st, w)) in enumerate(zip(toks, slots)):
        f = max(fr, a)
        if f >= e:
            continue
        if bl:
            bloom(G, f, e, t, st, x, base, w, shadow)
        elif flick and k == 0:
            flicker(G, f, e, t, st, x, base, shadow)
        elif emph:
            pill(G, f, x, base, st, w, e, f'Pill flare · {t}')
            word(G, f, e, t, st, (x, base), entry=False, shadow=shadow)
        else:
            word(G, f, e, t, st, (x, base), shadow=shadow)
    return G, slots


def beat(spec, a, e, y=540, parent=None):
    """Bold sans beat line on black (ref_type 'and the bill is coming due'): hard on, word by word."""
    toks = parse3(spec)
    slots = layout([(i, t, False) for i, fr, t, _, _ in toks], y, SANS_BEAT, SANS_BEAT)
    G = b.group('Beat · ' + ' '.join(t for _, _, t, _, _ in toks), parent or TYPE, a, e)
    for (i, fr, t, _, _), (x, base, st, w) in zip(toks, slots):
        f = max(fr, a)
        if f < e:
            lid = b.text(t, G, f, e, t, st, (x, base))
            halo(lid, st, 0.7)
    return G


def centred(st, txt, cx, cy):
    l, t, r, bt = st.ink(txt)
    return cx - (l + r) / 2, cy + st.cap() / 2


def glow_copies(parent, a, e, make, tight, wide, name, tight_op=85, wide_op=55):
    G = b.group(name, parent, a, e)
    sharp = make(G, name + ' · sharp', 100)
    t = make(G, name + f' · tight glow {tight}px', tight_op)
    et = b.blur(t, tight)
    b.screen(t)
    w = ew = None
    if wide:
        w = make(G, name + f' · wide glow {wide}px', wide_op)
        ew = b.blur(w, wide)
        b.screen(w)
    return G, (sharp, t, w), (et, ew)


def text_maker(a, e, txt, st, pos):
    return lambda parent, name, op: b.text(name, parent, a, e, txt, st, pos, opacity=op)


def big_word(parent, txt, st, centre, pop, e, tight=GLOW_TIGHT_BIG, wide=GLOW_WIDE_BIG, drift=(-30, 0), breath=2.5,
             collapse=None, name=None):
    """Big glowing stat word (kept from v2's 400+): glow pop, micro-life, optional collapse."""
    l, t, r, bt = st.ink(txt)
    ch = st.cap()
    x_pen = centre[0] - (l + r) / 2
    base = centre[1] + ch / 2
    icx, icy = x_pen + (l + r) / 2, base - ch / 2
    G = b.group(name or f'Big word · {txt}', parent, pop, e, pos=(icx, icy), anchor=(icx, icy))
    _, lids, effs = glow_copies(G, pop, e, text_maker(pop, e, txt, st, (x_pen, base)), tight, wide, txt)
    hold = collapse if collapse else e
    sc = [(pop, 112, 'settle'), (pop + 5, 100, 'settle'), (hold, 100 + breath, 'breath')]
    if collapse:
        sc.append((collapse + 4, 96, 'accel'))
        b.keys(G, 'opacity', [(collapse, 100, 'accel'), (collapse + 4, 0, 'accel')], 'col')
    b.keys_xy(G, 'scale', [(f, (v, v), c) for f, v, c in sc], 'pop')
    b.keys_xy(G, 'position', [(pop + 1, (icx, icy), 'glide'), (hold, (icx + drift[0], icy + drift[1]), 'glide')], 'dr')
    b.effect_keys(lids[1], effs[0], 'blurriness', [(pop, blur_b(2 * tight), 'snapOut'), (pop + 6, blur_b(tight), 'snapOut')])
    if effs[1]:
        b.effect_keys(lids[2], effs[1], 'blurriness', [(pop, blur_b(2 * wide), 'snapOut'), (pop + 6, blur_b(wide), 'snapOut')])
    return G, (x_pen, base), (l, t, r, bt)


STAT_LABEL = Style(NEWS_FAMILY, 'Regular', 54, 400, 48, 0)


def stat_label(parent, txt, f, y, end, cx=960):
    x, base = centred(STAT_LABEL, txt, cx, y)
    G, lids, effs = glow_copies(parent, f, end, text_maker(f, end, txt, STAT_LABEL, (x, base)), GLOW_TIGHT, None,
                                f'Stat label · {txt}')
    b.keys(G, 'opacity', [(f, 35, 'glide'), (f + 3, 100, 'glide')], 'lab')
    return G


def counter(parent, frames_vals, st, cx, cy, e, name, glow=(20, 70), last_hold=True):
    """Counting number: one text layer per frame (values eased by the caller), centred on (cx, cy),
    with the big-word glow; the final value holds to e."""
    G = b.group(name, parent, frames_vals[0][0], e)
    groups = [b.group(name + ' · sharp', G, frames_vals[0][0], e)]
    for sig, op in zip(glow, (85, 55)):
        g = b.group(name + f' · glow {sig}px', G, frames_vals[0][0], e, opacity=op)
        b.blur(g, sig)
        b.screen(g)
        groups.append(g)
    for k, (f, txt) in enumerate(frames_vals):
        f1 = frames_vals[k + 1][0] if k + 1 < len(frames_vals) else e
        x, base = centred(st, txt, cx, cy)
        for g in groups:
            b.text(txt, g, f, f1, txt, st, (x, base))
    return G


def ease_out(t, p=3):
    return 1 - (1 - t) ** p


# =================================================================== logos
def wispr_bars(parent, a, e, height, centre, color=(1, 1, 1, 1), name='Wispr symbol (5 bars, B05)', glow=None):
    """The Wispr symbol drawn as vectors from B05's measured bars (icon px, 400 px icon)."""
    bars = [(80, 113, 82, 317), (132, 164, 190, 293), (183, 216, 121, 276), (235, 267, 190, 293), (286, 319, 82, 316)]
    s = height / 236.0
    G = b.group(name, parent, a, e, pos=centre, anchor=centre)
    for sig, op in ([(glow, 70)] if glow else []) + [(None, 100)]:
        Gs = b.group('glow' if sig else 'bars', G, a, e, opacity=op)
        for k, (x0, x1, y0, y1) in enumerate(bars):
            w, h = (x1 - x0 + 1) * s, (y1 - y0 + 1) * s
            cx = centre[0] + ((x0 + x1) / 2 - 200) * s
            cy = centre[1] + ((y0 + y1) / 2 - 199.5) * s
            b.rect(f'bar {k + 1}', Gs, a, e, (w, h), list(color), pos=(cx, cy), radius=w / 2)
        if sig:
            b.blur(Gs, sig)
            b.screen(Gs)
    return G


def doorlist_icon(parent, a, e, size, pos, name='Doorlist icon (B06)', glow=True):
    asset('img-b06', 'image', ROOT + '/source/broll/B06.png')
    G = b.group(name, parent, a, e, pos=pos, anchor=pos)
    s = size / 428.0
    fitc = {"custom": {"scale": [s, s], "contentCenter": [size / 2, size / 2]}}
    for nm, sig, op in [('sharp', None, 100)] + ([('glow', GLOW_TIGHT, 70)] if glow else []):
        m = b.rect(f'mask ({nm})', G, a, e, (size, size), [1, 1, 1, 1], pos=pos, radius=0.22 * size)
        lid = b._base("createFxImageLayer", b.nid(), f'Doorlist icon ({nm})', G, a, e,
                      {"transform": xf(pos, (size / 2, size / 2), (100, 100), 0, op),
                       "source": {"assetId": "img-b06", "fit": fitc,
                                  "sourceRect": {"x": 0.0, "y": 0.0, "width": float(size), "height": float(size)}}})
        b.mask(lid, m)
        if sig:
            b.blur(lid, sig)
            b.screen(lid)
    return G


def pop_in(G, f, s0=80, dur=6):
    b.keys_xy(G, 'scale', [(f, (s0, s0), 'settle'), (f + dur, (100, 100), 'settle')], 'pop')
    b.keys(G, 'opacity', [(f, 0, 'glide'), (f + 2, 100, 'glide')], 'popo')




# =================================================================== v4 motion helpers (motion-curves)
def catmull(vals, t):
    """Catmull-Rom through evenly spaced samples `vals`, t = 0..1."""
    n = len(vals) - 1
    x = min(max(t, 0.0), 1.0) * n
    i = min(int(x), n - 1)
    u = x - i
    p0, p1, p2, p3 = vals[max(i - 1, 0)], vals[i], vals[i + 1], vals[min(i + 2, n)]
    return 0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)


def tbl(f0, vals, step=0.5):
    """Per-frame samples from f0 -> linear keys every `step` frames (Catmull-Rom in between)."""
    f1 = f0 + len(vals) - 1
    n = int(round((f1 - f0) / step)) + 1
    return [(f0 + (f1 - f0) * k / (n - 1), catmull(vals, k / (n - 1)), 'linear') for k in range(n)]


def fnp(f0, f1, fn, step=0.5):
    """fn(t), t = 0..1 over f0..f1 -> linear keys every `step` frames."""
    n = max(2, int(round((f1 - f0) / step)) + 1)
    return [(f0 + (f1 - f0) * k / (n - 1), fn(k / (n - 1)), 'linear') for k in range(n)]


def io_expo(t):
    if t <= 0:
        return 0.0
    if t >= 1:
        return 1.0
    return 2 ** (20 * t - 10) / 2 if t < 0.5 else (2 - 2 ** (-20 * t + 10)) / 2


def io_back(t, c1=1.70158):
    """easeInOutBack: anticipation before the move and an overshoot after it."""
    c2 = c1 * 1.525
    if t < 0.5:
        return ((2 * t) ** 2 * ((c2 + 1) * 2 * t - c2)) / 2
    return ((2 * t - 2) ** 2 * ((c2 + 1) * (t * 2 - 2) + c2) + 2) / 2


def out_twice(t):
    """motion-curves 'overshoot and settle': two overshoots, the second smaller."""
    pts = [(0, 0.0), (0.42, 1.09), (0.66, 0.97), (0.84, 1.015), (1.0, 1.0)]
    for (t0, v0), (t1, v1) in zip(pts[:-1], pts[1:]):
        if t <= t1:
            u = (t - t0) / (t1 - t0)
            u = u * u * (3 - 2 * u) if t0 > 0 else 1 - (1 - u) ** 3
            return v0 + (v1 - v0) * u
    return 1.0


def lerp(a, b_, t):
    return a + (b_ - a) * t


def stretch_xy(lid, frames, u, r, step=0.5, tag='sxy'):
    """Uniform scale samples u and X/Y stretch ratios r (one per frame from frames[0]):
    scaleX = u*sqrt(r), scaleY = u/sqrt(r) (squash and stretch, volume kept)."""
    f0 = frames
    sx = [a * math.sqrt(c) for a, c in zip(u, r)]
    sy = [a / math.sqrt(c) for a, c in zip(u, r)]
    return tbl(f0, sx, step), tbl(f0, sy, step)


def flash(f, op=30, name=None, parent=None):
    """Subtle 1-frame white flash over everything (cut accent)."""
    b.rect(name or f'White flash {op}% · frame {f}', parent or FLASH, f, f + 1, (W, H), [1, 1, 1, op / 100], pos=(960, 540))


def M(x, y):
    return {"type": "moveTo", "x": float(x), "y": float(y)}


def Ln(x, y):
    return {"type": "lineTo", "x": float(x), "y": float(y)}


def Cu(c1, c2, p):
    return {"type": "cubicTo", "c1x": float(c1[0]), "c1y": float(c1[1]), "c2x": float(c2[0]), "c2y": float(c2[1]),
            "x": float(p[0]), "y": float(p[1])}


# =================================================================== HUD (ref_type 0:04.8-0:06.3)
HUD_ST = Style(INTER_FAMILY, 'Medium', 17, 500, 14, 30, '#FFFFFF')


def bracket_cmds(cx, cy, w, h, l=None):
    l = l or min(w, h) * 0.3
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
    c = []
    for (x, y, dx, dy) in [(x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)]:
        c += [M(x + dx * l, y), Ln(x, y), Ln(x, y + dy * l)]
    return c


def chevron(parent, f, e, x, y, dx, dy, size=9, name='chevron', op=90):
    n = math.hypot(dx, dy) or 1
    ux, uy = dx / n, dy / n
    px, py = -uy, ux
    tip = (x + ux * size * 0.5, y + uy * size * 0.5)
    a_ = (x - ux * size * 0.5 + px * size * 0.6, y - uy * size * 0.5 + py * size * 0.6)
    c_ = (x - ux * size * 0.5 - px * size * 0.6, y - uy * size * 0.5 - py * size * 0.6)
    return b.shape(name, parent, f, e, [M(*a_), Ln(*tip), Ln(*c_)], stroke=([1, 1, 1, 1], 2.4, []), opacity=op)


def bez(p0, c1, c2, p1, t):
    mt = 1 - t
    x = mt ** 3 * p0[0] + 3 * mt * mt * t * c1[0] + 3 * mt * t * t * c2[0] + t ** 3 * p1[0]
    y = mt ** 3 * p0[1] + 3 * mt * mt * t * c1[1] + 3 * mt * t * t * c2[1] + t ** 3 * p1[1]
    return x, y


def hud(parent, a, e, marks, links=(), orbits=(), seed=1, drift=(0, 0), op=92, name=None, label=True, tick=3):
    """ref_type HUD tracking overlay. marks: [(x, y, kind)] with kind 'box' (corner brackets + centre dot)
    or 'pin' (small square + centre dot); links: [(i, j, bend)] dotted curves between marks with a chevron;
    orbits: [(cx, cy, w, h, rot)] dotted ellipses. Paths draw on (trim) and their dots march; labels
    'x: 1464  y: 744' tick every `tick` frames; markers pop in one after another."""
    rr = random.Random(seed)
    G = b.group(name or f'HUD tracking overlay (ref_type 0:05) · frames {a}-{e - 1}', parent, a, e, opacity=op)
    if drift != (0, 0) and e - a > 2:
        b.keys(G, 'positionX', [(a, 0, 'breath'), (e, drift[0], 'breath')], 'hd')
        b.keys(G, 'positionY', [(a, 0, 'breath'), (e, drift[1], 'breath')], 'hd')
    for k, (x, y, kind) in enumerate(marks):
        f = min(a + 1 + 2 * k, e - 1)
        Gm = b.group(f'{kind} marker {k + 1}', G, f, e, pos=(x, y), anchor=(x, y))
        if e - f > 3:
            b.keys_xy(Gm, 'scale', [(f, (175, 175), 'snapOut'), (f + 3, (100, 100), 'snapOut')], 'hm')
        if kind == 'box':
            w, h = 116, 66
            b.shape('corner brackets', Gm, f, e, bracket_cmds(x, y, w, h), stroke=([1, 1, 1, 1], 2.4, []))
        else:
            w, h = 16, 16
            b.rect('square', Gm, f, e, (w, h), [1, 1, 1, 0], pos=(x, y), fill=False, stroke=([1, 1, 1, 1], 2.2))
        b.rect('centre dot', Gm, f, e, (6, 6), [1, 1, 1, 1], pos=(x, y), radius=3)
        if label:
            lx, ly = x - w / 2, y - h / 2 - 9
            vx, vy = int(x * 1.0 + rr.randint(-40, 40)), int(y + rr.randint(-30, 30))
            for t0 in range(f, e, tick):
                t1 = min(t0 + tick, e)
                b.text(f'label x {vx} y {vy}', Gm, t0, t1, f'x: {vx}  y: {vy}', HUD_ST, (lx, ly), opacity=95)
                vx += rr.randint(-7, 9)
                vy += rr.randint(-5, 6)
    for k, (i, j, bend) in enumerate(links):
        p0, p1 = marks[i][:2], marks[j][:2]
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        n = math.hypot(dx, dy) or 1
        nx, ny = -dy / n * bend, dx / n * bend
        c1 = (p0[0] + dx / 3 + nx, p0[1] + dy / 3 + ny)
        c2 = (p0[0] + 2 * dx / 3 + nx, p0[1] + 2 * dy / 3 + ny)
        f = min(a + 2 + 2 * k, e - 1)
        ln = b.shape(f'dotted link {i + 1}->{j + 1}', G, f, e, [M(*p0), Cu(c1, c2, p1)],
                     stroke=([1, 1, 1, 0.9], 2.6, [0.01, 9]), trim=(0, 0, 0))
        b.keys(ln, 'trimEnd', [(f, 0, 'glide'), (min(f + 6, e), 100, 'glide')], 'ht')
        b.keys(ln, 'strokeDashOffset', [(f, 0, 'linear'), (e, -4.0 * (e - f), 'linear')], 'hdo')
        if e - (f + 3) > 0:
            for tt in (0.42, 0.78):
                q0, q1 = bez(p0, c1, c2, p1, tt - 0.02), bez(p0, c1, c2, p1, tt + 0.02)
                px_, py_ = bez(p0, c1, c2, p1, tt)
                chevron(G, f + 3, e, px_, py_, q1[0] - q0[0], q1[1] - q0[1])
    for k, (cx, cy, w, h, rot) in enumerate(orbits):
        f = min(a + 1 + 2 * k, e - 1)
        Go = b.group(f'dotted orbit {k + 1}', G, f, e, pos=(cx, cy), anchor=(cx, cy), rot=rot)
        el = b.shape('orbit', Go, f, e, None, stroke=([1, 1, 1, 0.85], 2.4, [0.01, 9]), ellipse=((cx, cy), (w, h)),
                     trim=(0, 0, 0))
        b.keys(el, 'trimEnd', [(f, 0, 'glide'), (min(f + 8, e), 100, 'glide')], 'ot')
        b.keys(el, 'strokeDashOffset', [(f, 0, 'linear'), (e, -3.0 * (e - f), 'linear')], 'odo')
        if e - (f + 4) > 0:
            for th in (0.6, 2.4, 4.2):
                px_, py_ = cx + w / 2 * math.cos(th), cy + h / 2 * math.sin(th)
                chevron(Go, f + 4, e, px_, py_, -w / 2 * math.sin(th), h / 2 * math.cos(th))
    return G


def cam_group(name, parent, a, e, look_pts, zoom_pts, mb=True):
    """Camera over a world group: the screen centre looks at world point look(t) at zoom(t)%.
    look_pts / zoom_pts: lists of (frame, value(s), curve) for anchorPoint (x, y) and uniform scale."""
    G = b.group(name, parent, a, e, pos=(960, 540), anchor=look_pts[0][1])
    b.keys(G, 'anchorPointX', [(f, v[0], c) for f, v, c in look_pts], 'camx')
    b.keys(G, 'anchorPointY', [(f, v[1], c) for f, v, c in look_pts], 'camy')
    b.keys(G, 'scaleX', zoom_pts, 'camz')
    b.keys(G, 'scaleY', zoom_pts, 'camz')
    if mb:
        b.motion_blur(G)
    return G


def cam_path(stops, step=0.5):
    """stops: [(frame, (x, y), zoom)] holds and whips. Between consecutive stops the look point moves
    on io_expo (fast middle, long tails) and the zoom pulls out mid-move (dip) then lands with
    out_twice. Returns (look_pts, zoom_pts) as baked linear keys."""
    look, zoom = [], []
    for (f0, p0, z0), (f1, p1, z1) in zip(stops[:-1], stops[1:]):
        dist = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        dip = min(0.55, dist / 5200)
        for k, (f, v, c) in enumerate(fnp(f0, f1, lambda t: t, step)):
            if look and k == 0:
                continue
            t = (f - f0) / (f1 - f0)
            m = io_expo(t) if dist > 1 else t
            look.append((f, (lerp(p0[0], p1[0], m), lerp(p0[1], p1[1], m)), 'linear'))
            zb = lerp(z0, z1, out_twice(t) if dist > 1 else t * t * (3 - 2 * t))
            zoom.append((f, zb * (1 - dip * math.sin(math.pi * t) ** 2), 'linear'))
    return look, zoom


# =================================================================== root layers
A.append({"type": "updateFxComposition", "compositionId": C, "startTimeMs": 0, "durationMs": ms(END)})
A.append({"type": "setFxCompositionMotionBlur", "compositionId": C,
          "settings": {"enabled": True, "shutterAngle": 180.0, "shutterPhase": -90.0, "samplesPerFrame": 16.0,
                       "adaptiveSampleLimit": 128.0}})

LOGO = b.group('LOGO · no logo file was supplied: drop it in here (top-left x 56, y 48, 60 px tall)', None, 0, END)
b.rect('Logo slot (transparent placeholder)', LOGO, 0, END, (120, 88), [1, 1, 1, 0], pos=(100, 80))

FLASH = b.group('White flash frames and hook glitch blocks', None, 0, END)
# ref_pacing 0:00-0:01: white glitch blocks stepping round a 3 x 3 grid, 2 frames each (faster in v4)
for (f0, x0, x1, y0, y1) in [(2, 420, 1440, 0, 330), (4, 1340, 1920, 0, 330), (6, 0, 590, 330, 700),
                             (8, 600, 1270, 330, 720), (10, 1270, 1920, 345, 725), (12, 0, 710, 700, 1080),
                             (14, 640, 1270, 710, 1080), (16, 1270, 1920, 710, 1080), (19, 1200, 1920, 0, 300),
                             (21, 0, 640, 360, 700), (24, 700, 1500, 760, 1080)]:
    r = b.rect(f'Hook glitch block · frames {f0}-{f0 + 1}', FLASH, f0, f0 + 2, (x1 - x0, y1 - y0), [1, 1, 1, 0.93],
               pos=((x0 + x1) / 2, (y0 + y1) / 2))
    b.blur(r, 2)

# film finish: grain + vignette; vignette eases to 40% on light grounds
LIGHT = [(27, 39), (102, 115), (307, 390), (553, 620)]
cuts = sorted({0, END} | {x for r in LIGHT for x in r})
for a, e in zip(cuts[:-1], cuts[1:]):
    light = any(r[0] <= a < r[1] for r in LIGHT)
    lid = b.adjust(f'Film finish · grain + vignette{" 40%" if light else ""} · frames {a}-{e - 1}', None, a, e)
    b.shader(lid, 'filmFinish', 'Film-wide grain (new seeded pattern each frame) and oval vignette.',
             'film_finish.wgsl',
             [P('animationTime', 'Engine clock in seconds.', 0, 3600, 0), P('seed', 'Grain seed.', 0, 1000, 5),
              P('grain', 'Grain overlay opacity.', 0, 1, 0.12),
              P('vignette', 'Vignette strength.', 0, 1, 0.4 if light else 1.0)])

# transitions over type and picture: glitch-slice exits and negative frames (ref_type)
for k, (a, e) in enumerate([(88, 90), (209, 211), (305, 307), (467, 469), (522, 524), (778, 780), (936, 938),
                            (961, 963)]):
    glitch(None, a, e, 37 * k + 11, slices=4 + k % 4)
for f in (642, 800):
    invert(None, f, f + 1, name=f'Negative flash frame · {f}')

TYPE = b.group('Type (captions)', None, 0, END)
HUDL = b.group('HUD tracking overlays (ref_type 0:05, sprinkled over footage)', None, 0, END)
VIS = b.group('Scenes', None, 0, END)


def scene(name, a, e):
    return b.group(name, VIS, a, e)


# ================================================================== S1 · HOOK 0-89
# "Wispr Flow just acquired a college app that students use to get into parties."
# Note #3: stretch zoom-out on a non-linear curve, no gap under Tanay, bigger type, faster.
S1 = scene('S1 · Hook: stretch zoom-out, card shrink, party montage (ref_pacing 0:00-0:02)', 0, 90)
TITLE = Style(INTER_FAMILY, 'Bold', 230, 700, 32, -45, '#FFFFFF')
SUB = Style(INTER_FAMILY, 'Bold', 100, 700, 32, -30, '#FFFFFF')
TX = 96
TITLE_W = [('Wispr', 0, (TX, 470)), ('Flow', 9, (TX + 8, 690))]
SUBL = [[('just', 17), ('acquired', 22)], [('a', 31), ('college', 33), ('app', 44)]]
SUB_Y = [812, 926]

# card shrink 27-34 (baked): fast first frames, overshoot below 56 % and back, a short stretch
CARD_U = [100, 82, 66, 59, 56.6, 55.6, 56.1, 56.0]
CARD_R = [1.0, 1.08, 1.035, 0.985, 1.0, 1.0, 1.0, 1.0]
CSX, CSY = stretch_xy(None, 27, CARD_U, CARD_R)
CSX += [(39, 54.5, 'breath')]
CSY += [(39, 54.5, 'breath')]


def title_set(a, e, color='#FFFFFF', opacity=100, sub=True, that=False, name=None, masked=None, flow=True):
    G = b.group(name or f'Hook title · {color} {opacity}% · frames {a}-{e - 1}', TYPE, a, e, opacity=opacity)
    if masked is not None:
        m = b.rect('Card-shaped mask (follows the shrinking card)', G, a, e, (W, H), [1, 1, 1, 1], pos=(960, 540))
        b.keys(m, 'scaleX', [p for p in CSX if a <= p[0] <= e + 2] or [(a, 100, 'glide')], 'tm')
        b.keys(m, 'scaleY', [p for p in CSY if a <= p[0] <= e + 2] or [(a, 100, 'glide')], 'tm')
        b.mask(G, m, inverted=masked)
    st, ss = TITLE.with_(color=color), SUB.with_(color=color)
    for txt, f, pos in TITLE_W:
        if (flow or txt == 'Wispr') and max(f, a) < e:
            lid = b.text(txt, G, max(f, a), e, txt, st, pos)
            if color == '#FFFFFF':
                b.effect(lid, {"type": "dropShadow", "enabled": True, "blendMode": "normal", "blurRadius": 22,
                               "color": [0, 0, 0, 0.28], "offset": [0, 3], "spreadRadius": 0})
            if f == max(f, a) and f >= a and e - f > 3 and masked is None and opacity == 100:
                # each word slams in: 1-frame overscale + blur, settle (motion-curves overshoot)
                b.keys_xy(lid, 'scale', [(f, (112, 112), 'snap'), (f + 3, (100, 100), 'snap')], 'tw')
    if sub:
        for line, y in zip(SUBL, SUB_Y):
            x = TX + 10
            for t, f in line:
                if max(f, a) < e:
                    lid = b.text(t, G, max(f, a), e, t, ss, (x, y))
                    if color == '#FFFFFF':
                        b.effect(lid, {"type": "dropShadow", "enabled": True, "blendMode": "normal", "blurRadius": 14,
                                       "color": [0, 0, 0, 0.3], "offset": [0, 2], "spreadRadius": 0})
                x += ss.advance(t + ' ')
    if that:
        b.text('that', G, a, e, 'that', ss, (TX + 10, SUB_Y[0]))
    return G


title_set(0, 27)
title_set(27, 28, opacity=30, name='Hook title · ghost in the flash')
title_set(28, 37, color=BLUE, masked=False, name='Hook title · Doorlist blue where it sits on the card')
title_set(28, 37, color='#000000', masked=True, name='Hook title · black off the card')
title_set(37, 38, name='Hook title · white on the black panel')
title_set(38, 39, opacity=40, name='Hook title · ghost on the negative frame')
title_set(39, 49)
title_set(49, 54, sub=False, that=True, name='Hook title · "that"')

# dot-matrix "students" (ref_pacing "of OpenAI"): scramble -> dotted outline -> solid white, big
ST_DOT = Style(INTER_FAMILY, 'Bold', 250, 700, 32, -35, '#FFFFFF')
d1 = b.group('Dot-matrix "students" · scramble', TYPE, 54, 57)
dots_fx(d1, 12, 4.0, 0, 7, [(54, 2.4, 'glide'), (57, 0.8, 'glide')], [(54, 0.62, 'glide'), (57, 0.3, 'glide')])
b.text('students (dot source)', d1, 54, 57, 'students', ST_DOT, (TX, 700))
d2 = b.group('Dot-matrix "students" · dotted outline', TYPE, 57, 60)
dots_fx(d2, 9, 3.1, 1, 9, [(57, 0.4, 'glide'), (60, 0.0, 'glide')], [(57, 0.2, 'glide'), (60, 0.0, 'glide')])
b.text('students (dot source)', d2, 57, 60, 'students', ST_DOT, (TX, 700))
sol = b.text('students', TYPE, 60, 64, 'students', ST_DOT, (TX, 700))
halo(sol, ST_DOT)
b.keys_xy(sol, 'scale', [(60, (104, 104), 'snap'), (63, (100, 100), 'snap')], 'sol')

cap('9@64:use 10:to 11:get 12:into !13:parties', 64, 90, x_left=96, y=880, size=104, esize=136, shadow=True)

# visuals, top to bottom
invert(S1, 39, 40, 0.667, 1.0, name='Negative strip x 0.67-1 (frame 39, the cut lands)')
invert(S1, 38, 39, 0.333, 0.667, name='Negative strip x 0.33-0.67 (frame 38)')
invert(S1, 22, 23, 0.0, 1.0, 0.36, 0.64, name='Negative band on "acquired" (frame 22)')
glitch(S1, 22, 24, 501, slices=5, smin=60, smax=220, rgb=14, name='Glitch slices on "acquired" (frames 22-23)')
letterbox(S1, 64, 90, 100, slide=(64, 69), curve='snapOut')
G = b.group('Frame 37 · black panel + Doorlist-blue bar', S1, 37, 38)
b.rect('Blue bar', G, 37, 38, (193, 595), hexc(BLUE), pos=(537, 527))
b.rect('Black panel x 0-614', G, 37, 38, (614, H), [0, 0, 0, 1], pos=(307, 540))
G = b.group('Frame 27 · flash (light oval)', S1, 27, 28)
grey_ground(G, 27, 28, 'Flash ground')
mk1 = b.rect('mosaic mask · person', S1, 2, 4, (1100, 900), [1, 1, 1, 1], pos=(1068, 600))
mk2 = b.rect('mosaic mask · face and body', S1, 4, 6, (760, 700), [1, 1, 1, 1], pos=(1068, 700))
mk3 = b.rect('mosaic mask · lower body', S1, 6, 8, (700, 360), [1, 1, 1, 1], pos=(1000, 900))
mosaic(S1, 0, 2, 48, 'Mosaic 48 px · whole frame (frames 0-1)')
mosaic(S1, 2, 4, 30, 'Mosaic 30 px · person (frames 2-3)', mk1)
mosaic(S1, 4, 6, 20, 'Mosaic 20 px · face and body (frames 4-5)', mk2)
mosaic(S1, 6, 8, 12, 'Mosaic 12 px · lower body (frames 6-7)', mk3)

# the card: masked to exactly the frame so Tanay's body always reaches its bottom edge (no gap)
CARD = b.group('Hook card · masked to the frame (shrinks to a card on grey, baked squash and stretch)', S1, 0, 37,
               pos=(960, 540), anchor=(960, 540))
b.keys(CARD, 'scaleX', [(0, 100, 'glide'), (27, 100, 'glide')] + CSX[1:], 'card')
b.keys(CARD, 'scaleY', [(0, 100, 'glide'), (27, 100, 'glide')] + CSY[1:], 'card')
b.motion_blur(CARD)
cm = b.rect('Card mask (frame-sized)', CARD, 0, 37, (W, H), [1, 1, 1, 1], pos=(960, 540))
ZOOM = b.group('Stretch zoom-out on Tanay (baked: squash wide, stretch tall, overshoot twice)', CARD, 0, 37,
               pos=(1068, 430), anchor=(1068, 430))
b.mask(ZOOM, cm)
ZU = [262, 178, 134, 114, 104.5, 99.2, 97.4, 98.0, 99.3, 100.4, 100.6, 100.2, 100.0]
ZR = [1.34, 1.12, 0.84, 0.88, 0.95, 1.015, 1.03, 1.01, 0.995, 1.0, 1.0, 1.0, 1.0]
zx, zy = stretch_xy(None, 0, ZU, ZR)
PUNCH = tbl(17, [100, 107.5, 103.2, 100.4, 99.6, 100.0])   # "just": hard punch, two-step settle
zx += PUNCH + [(26, 101.4, 'breath')]
zy += PUNCH + [(26, 101.4, 'breath')]
b.keys(ZOOM, 'scaleX', zx, 'zm')
b.keys(ZOOM, 'scaleY', zy, 'zm')
b.motion_blur(ZOOM)
for k in range(37):
    aid = asset(f'img-h{k + 1:03d}', 'image', ROOT + f'/source/cutouts/hook_frames/h{k + 1:03d}.png')
    b.image(f'Tanay cutout · B34 354.6s + {k} f', ZOOM, k, k + 1, aid, (0, 0, W, H))
wispr_bars(ZOOM, 0, 37, 760, (1130, 380), name='Wispr symbol, giant, white (behind Tanay)')
vignette_ground(ZOOM, 0, 37, hexc('#B98DF2'), hexc('#5A3494'), 'Wispr lilac ground with oval vignette')
grey_ground(S1, 28, 37)

# party montage 39-89: a cut every 4-8 frames, punch-in on each clip, subtle flashes
MONT = [('party_cheer', 39, 45, 0), ('lights3', 45, 49, 0), ('party_arms', 49, 54, 0), ('crowd2', 54, 60, 0),
        ('lights2', 60, 64, 0), ('party_lights', 64, 72, 0), ('crowd3', 72, 78, 0), ('party_arms', 78, 84, 12),
        ('party_cheer', 84, 90, 8)]
REFRAME = {'crowd3': dict(focus=(800, 540), zoom=1.2)}   # crop the speaker stack off the right edge
for cid, a, e, off in MONT:
    s = clip(cid, S1, a, e, off=off, look=dict(dim=0.38), **REFRAME.get(cid, {}))
    b.keys_xy(s, 'scale', [(a, (112, 112), 'snap'), (a + 2, (103, 103), 'snap'), (e, (107, 107), 'breath')], 'pm')
    b.motion_blur(s)
for f, op in [(45, 28), (54, 32), (64, 26), (72, 22), (84, 22)]:
    flash(f, op)

# ================================================================== S2 · "It's called Doorlist." 90-114
# Note #4: phone much bigger (key focus), captions arrive left to right with the VO, Doorlist logo on the right.
S2 = scene('S2 · Doorlist reveal (ref_type laptop reveal, as a phone)', 90, 115)
cap("14:It's 15:called", 90, 115, x_left=110, y=540, flick=True, shadow=True, size=74, drift=-8,
    name="Caption · It's called (left, word by word)")
LG2 = b.group('Doorlist logo (B06 app icon) lands right on "Doorlist"', TYPE, 99, 115, pos=(1600, 540),
              anchor=(1600, 540))
FL = b.group('Logo flare (glowing rounded square, 2 frames)', LG2, 99, 102)
for sig, op in [(None, 100), (12, 90), (40, 70)]:
    r = b.rect('flare' + (f' · glow {sig}px' if sig else ''), FL, 99, 102, (250, 250), [1, 1, 1, 1], pos=(1600, 540),
               radius=56, opacity=op)
    if sig:
        b.blur(r, sig)
        b.screen(r)
b.keys(FL, 'opacity', [(100, 100, 'glide'), (102, 0, 'glide')], 'fl')
ic = doorlist_icon(LG2, 100, 115, 250, (1600, 540), glow=True)
b.keys_xy(ic, 'scale', fnp(100, 108, lambda t: 100 * (0.7 + 0.3 * out_twice(t))), 'icn')
ring = b.shape('Halo ring', LG2, 100, 109, None, stroke=([1, 1, 1, 1], 3, []), ellipse=((1600, 540), (300, 300)),
               pos=(1600, 540), anchor=(1600, 540))
b.keys_xy(ring, 'scale', [(100, (90, 90), 'snapOut'), (109, (170, 170), 'snapOut')], 'rg')
b.keys(ring, 'opacity', [(100, 100, 'glide'), (109, 0, 'glide')], 'rgo')
lsh = b.rect('logo shadow', LG2, 101, 115, (250, 250), [0, 0, 0, 0.25], pos=(1600, 560), radius=56)
b.blur(lsh, 24)

BIG = b.group('Device reveal, scaled 140 % (phone is the key focus)', S2, 90, 115, pos=(960, 600), anchor=(960, 600),
              scale=(140, 140))
G = b.group('Glitch shapes (frames 90-91)', S2, 90, 92)
b.rect('white pill', G, 90, 92, (330, 46), [1, 1, 1, 1], pos=(925, 455), radius=23)
for x in (760, 1160):
    b.rect('ring', G, 90, 92, (34, 14), [1, 1, 1, 0], pos=(x, 500), radius=7, fill=False, stroke=([1, 1, 1, 1], 4))


def trap(wt, wb, h, cy=735, parts=('top', 'left', 'right', 'bottom')):
    tl, tr = (960 - wt / 2, cy - h / 2), (960 + wt / 2, cy - h / 2)
    bl, br = (960 - wb / 2, cy + h / 2), (960 + wb / 2, cy + h / 2)
    segs = {'top': (tl, tr), 'left': (tl, bl), 'right': (tr, br), 'bottom': (bl, br),
            'top_l': (tl, (tl[0] + wt * 0.3, tl[1])), 'top_r': ((tr[0] - wt * 0.3, tr[1]), tr),
            'left2': ((tl[0] + 26, tl[1]), (bl[0] + 40, bl[1])), 'right2': ((tr[0] - 26, tr[1]), (br[0] - 40, br[1]))}
    cmds = []
    for p in parts:
        (x0, y0), (x1, y1) = segs[p]
        cmds += [M(x0, y0), Ln(x1, y1)]
    return cmds


LA = b.group('Line-art phone (flickers, widens, sides spread)', BIG, 92, 97)
for f, (wt, wb, h, parts) in zip(range(92, 97), [
        (60, 74, 42, ('top', 'left', 'right')), (120, 140, 46, ('top', 'left', 'right')),
        (150, 180, 50, ('top_l', 'top_r', 'left', 'right')), (190, 250, 52, ('top_l', 'left', 'right', 'right2')),
        (250, 340, 56, ('left', 'left2', 'right', 'right2'))]):
    for sig, op in [(None, 100), (8, 80)]:
        s = b.shape(f'frame {f}' + (' · glow' if sig else ''), LA, f, f + 1, trap(wt, wb, h, parts=parts),
                    stroke=([1, 1, 1, 1], 6, []), opacity=op)
        if sig:
            b.blur(s, sig)
            b.screen(s)
SL = b.group('Glowing slab: the phone tilts up from flat (frames 97-100)', BIG, 97, 101)
for sig, op in [(None, 100), (10, 100), (36, 90)]:
    r = b.rect('slab' + (f' · glow {sig}px' if sig else ''), SL, 97, 101, (360, 150), hexc('#3D86FF'),
               pos=(960, 742), anchor=(180, 150), radius=18, opacity=op)
    b.keys(r, 'scaleY', [(97, 10, 'snapOut'), (100, 52, 'snapOut')], 'slab')
    if sig:
        b.blur(r, sig)
        b.screen(r)
fl = b.rect('slab floor glow', SL, 97, 101, (620, 40), hexc('#1E5BFF', 0.8), pos=(960, 752))
b.blur(fl, 16)
b.screen(fl)

asset('img-c05', 'image', ROOT + '/source/cutouts/C05_screen_B43.png')
PH = b.group('Doorlist phone (B43 home screen) · rises out of the box', BIG, 101, 115, pos=(960, 560), anchor=(960, 560))
b.keys(PH, 'positionY', tbl(101, [700, 600, 548, 528, 534, 540, 538]) + [(115, 532, 'breath')], 'ph')
b.keys(PH, 'rotationY', [(101, -22, 'snapOut'), (108, -8, 'snapOut'), (115, -5, 'breath')], 'phr')
b.keys(PH, 'rotationX', [(101, 24, 'snapOut'), (108, 4, 'snapOut'), (115, 2, 'breath')], 'phx')
b.motion_blur(PH)
sm = b.rect('screen mask', PH, 101, 115, (318, 680), [1, 1, 1, 1], pos=(960, 560), radius=40)
sc = still('B43 screen', PH, 101, 115, 'img-c05', (420, 914), (318, 692), (960, 560))
b.mask(sc, sm)
b.rect('phone rim', PH, 101, 115, (340, 702), [0, 0, 0, 0], pos=(960, 560), radius=50, fill=False,
       stroke=(hexc('#3A3F4C'), 3))
b.rect('phone body', PH, 101, 115, (340, 702), hexc('#07080B'), pos=(960, 560), radius=50)
glowp = b.rect('screen glow (blue)', PH, 101, 106, (340, 702), hexc('#2E6BFF'), pos=(960, 560), radius=50)
b.blur(glowp, 40)
b.screen(glowp)
b.keys(glowp, 'opacity', [(101, 100, 'glide'), (106, 0, 'glide')], 'pg')
shd = b.rect('floor shadow', BIG, 102, 115, (520, 60), [0, 0, 0, 0.45], pos=(960, 900))
b.blur(shd, 22)
b.keys_xy(shd, 'scale', [(102, (40, 40), 'glide'), (108, (100, 100), 'glide')], 'shd')
b.keys(shd, 'opacity', [(102, 0, 'glide'), (107, 100, 'glide')], 'shdo')
box = b.rect('Box behind the phone (dark, then Doorlist blue, fades)', BIG, 101, 108, (760, 640), hexc('#0B1230'),
             pos=(960, 600))
b.keys(box, 'opacity', [(103, 100, 'glide'), (108, 0, 'glide')], 'box')
box2 = b.rect('Box tint · Doorlist blue', BIG, 102, 108, (760, 640), hexc(BLUE, 0.85), pos=(960, 600))
b.keys(box2, 'opacity', [(102, 0, 'glide'), (104, 100, 'glide'), (108, 0, 'glide')], 'box2')
lt = b.rect('Light blue-grey ground', S2, 102, 115, (2400, 2400), hexc('#C4CEE6'), pos=(960, 540),
            scale=(100, 56), gradient=grad_radial((2400, 2400), hexc('#A9B6D8'), hexc('#6F7FAE')))
b.keys(lt, 'opacity', [(102, 0, 'glide'), (105, 100, 'glide')], 'lt')
vignette_ground(S2, 101, 105, hexc('#0D3BB8'), hexc('#020615'), 'Deep blue glow ground')
ground(S2, 90, 101, [0, 0, 0, 1], 'Black')

# ================================================================== S3 · 115-210
# "It started at the University of Virginia, swapping party wristbands for QR codes."
# Notes #1/#2: 160-210 is one seamless 3D motion graphic (no transitions).
S3 = scene('S3 · UVA, then wristbands -> QR -> phones as one 3D move', 115, 211)
cap('17:It 18:started 19:at 20:the 21:University', 115, 144, flick=True)
cap('22:of !23:Virginia,', 144, 160)
cap('24:swapping 25:party *26:wristbands', 160, 189, y=190)
cap('27:for 28:QR 29:codes.', 189, 211, y=150)
hud(HUDL, 130, 144, [(960, 400, 'box'), (520, 760, 'pin'), (1420, 720, 'pin'), (1560, 300, 'pin')],
    [(1, 0, -70), (0, 2, -60), (2, 3, 40)], orbits=[(960, 400, 560, 190, -3)], seed=3, drift=(-14, 6))
hud(HUDL, 148, 160, [(700, 520, 'pin'), (1250, 610, 'box')], [(0, 1, -80)], seed=5, drift=(10, 0))

OS = b.group('One-shot 3D graphic: wristbands sweep in, the camera pushes into a band, it flips into the QR '
             'code, the QR shrinks into the phone screen, side phones swing in (no cuts)', S3, 160, 211)
# side phones swing in on 3D arcs
asset('img-b40', 'image', ROOT + '/source/broll/B40.jpg')
gR = card(OS, 201, 211, (330, 587), (1400, 650),
          lambda G, box, pos: still('B40 · Replace Wristbands & run the door', G, 201, 211, 'img-b40', (600, 1298), box,
                                    pos, focus=(300, 533)), name='Right phone · B40 app screen (swings in)')
gL = card(OS, 199, 211, (330, 587), (520, 650),
          lambda G, box, pos: clip('scan_valid', G, 199, 211, box=box, pos=pos, look=dict(dim=0.05)),
          name='Left phone · B11 VALID (swings in)')
for g_, f0, x0, x1, ry0, ry1, rz0, rz1 in [(gL, 199, 60, 520, 72, 16, -10, -3), (gR, 201, 1860, 1400, -72, -16, 10, 3)]:
    b.keys(g_, 'positionX', fnp(f0, f0 + 8, lambda t, x0=x0, x1=x1: lerp(x0, x1, out_twice(t))), 'sw')
    b.keys(g_, 'positionY', fnp(f0, f0 + 8, lambda t: 650 - 150 * math.sin(math.pi * min(t * 1.1, 1))), 'swy')
    b.keys(g_, 'rotationY', [(f0, ry0, 'snapOut'), (f0 + 8, ry1, 'snapOut'), (211, ry1 * 0.8, 'breath')], 'swr')
    b.keys(g_, 'rotation', [(f0, rz0, 'snapOut'), (f0 + 8, rz1, 'snapOut')], 'swz')
    b.motion_blur(g_)
# QR tile flips in, then shrinks into the centre phone's screen
QRG = b.group('QR tile (encodes "DOORLIST"): flips in from the band, shrinks into the phone screen', OS, 191, 203,
              pos=(960, 560), anchor=(960, 560))
asset('img-qr', 'image', ROOT + '/source/cutouts/qr_doorlist.png')
still('QR code', QRG, 191, 203, 'img-qr', (500, 500), (430, 430), (960, 560))
b.rect('QR card', QRG, 191, 203, (520, 520), [1, 1, 1, 1], pos=(960, 560), radius=34)
qg = b.rect('QR card glow', QRG, 191, 203, (520, 520), [1, 1, 1, 1], pos=(960, 560), radius=34, opacity=55)
b.blur(qg, 40)
b.screen(qg)
b.keys(QRG, 'rotationX', [(191, -86, 'snapOut'), (195, 0, 'settle')], 'qrx')
b.keys_xy(QRG, 'scale', [(191, (100, 100), 'glide'), (195, (100, 100), 'glide')] +
          [(f, (v, v), c) for f, v, c in fnp(195, 202, lambda t: lerp(100, 30, io_expo(t * 0.92)))], 'qrs')
b.keys(QRG, 'positionY', [(195, 560, 'glide'), (202, 600, 'glide')], 'qry')
b.keys(QRG, 'opacity', [(200, 100, 'glide'), (203, 0, 'glide')], 'qro')
b.motion_blur(QRG)
# centre phone: the camera pulls back from inside its screen
gC = card(OS, 195, 211, (400, 711), (960, 640),
          lambda G, box, pos: clip('scan_qr', G, 195, 211, box=box, pos=pos, look=dict(dim=0.05)),
          name='Centre phone · B11 QR scan (camera pulls back out of its screen)')
b.keys_xy(gC, 'scale', [(f, (v, v), c) for f, v, c in fnp(195, 203, lambda t: lerp(330, 100, 1 - (1 - t) ** 3))] +
          [(211, (103, 103), 'breath')], 'cs')
b.keys(gC, 'rotationX', [(195, 12, 'snapOut'), (203, 0, 'snapOut')], 'csx')
b.motion_blur(gC)
b.rect('Doorlist-blue glow', OS, 189, 211, (1600, 1000), hexc(BLUE, 0.0), pos=(960, 620),
       gradient=grad_radial((1600, 1000), hexc(BLUE, 0.38), hexc(BLUE, 0.0)))
# camera over the wristbands: holds, then pushes into the cyan band (whip with motion blur)
lk, zm = cam_path([(160, (960, 560), 100), (181, (1000, 600), 106), (189, (1180, 760), 285)])
CAMB = cam_group('Camera over the wristbands (pushes into the cyan band)', OS, 160, 191, lk, zm)
BANDS = b.group('Wristbands (3D, flip away about X on "for")', CAMB, 160, 191, pos=(960, 680), anchor=(960, 680))
b.keys(BANDS, 'rotationX', [(160, 22, 'glide'), (189, 14, 'glide'), (191, 88, 'accel')], 'bfx')
b.motion_blur(BANDS)


def band(parent, a, color, tab, ink, y, rot, from_x, ry0, name):
    G = b.group(name, parent, a, 191, pos=(960, y), anchor=(960, y), rot=rot)
    b.keys(G, 'positionX', fnp(a, a + 7, lambda t: lerp(from_x, 960, out_twice(t))) +
           [(191, 960 - 30 * (1 if from_x > 960 else -1), 'glide')], 'bd')
    b.keys(G, 'rotationY', [(a, ry0, 'snapOut'), (a + 7, ry0 * 0.15, 'snapOut'), (191, 0, 'glide')], 'bry')
    b.keys(G, 'rotation', [(a, rot * 3, 'snapOut'), (a + 7, rot, 'snapOut')], 'brz')
    b.motion_blur(G)
    t = Style(INTER_FAMILY, 'Bold', 54, 800, 32, 40, ink)
    txt = 'PARTY  ·  ADMIT ONE  ·  PARTY  ·  ADMIT ONE'
    b.text('print', G, a, 191, txt, t, (1500 - t.advance(txt), y + 20))
    for k in range(3):
        b.rect(f'snap {k + 1}', G, a, 191, (22, 22), [1, 1, 1, 0.85], pos=(1610 + k * 40, y), radius=11)
    b.rect('gloss', G, a, 191, (1560, 40), [1, 1, 1, 0.16], pos=(960, y - 40), radius=20)
    b.rect('tab', G, a, 191, (210, 130), hexc(tab), pos=(1650, y), radius=22)
    b.rect('band', G, a, 191, (1640, 130), hexc(color), pos=(960, y), radius=26)
    sh = b.rect('shadow', G, a, 191, (1640, 130), [0, 0, 0, 0.5], pos=(960, y + 26), radius=26)
    b.blur(sh, 20)
    return G


band(BANDS, 178, '#21D4FD', '#0FA3C7', '#06212B', 760, -3, 2900, -60, 'Wristband 3 · cyan ("wristbands")')
band(BANDS, 171, '#C6FF3D', '#9BD11E', '#1B2600', 680, 7, -1000, 60, 'Wristband 2 · lime ("party")')
band(BANDS, 160, '#FF2E88', '#D11C6B', '#2A0013', 600, -9, 2900, -60, 'Wristband 1 · hot pink')
bg = clip('party_hands', OS, 160, 190, look=dict(dim=0.62), name='party_hands · B03 104.6s (blurred party behind)')
b.blur(bg, 26)
b.keys_xy(bg, 'scale', [(160, (100, 100), 'glide'), (182, (104, 104), 'glide'), (189, (130, 130), 'accel')], 'bgz')
ground(OS, 189, 211, hexc('#05070D'), 'Near-black')
# 115-159: Rotunda full-screen, the drone over it, the lawn; bars slowly enter (v3 note 23)
letterbox(S3, 117, 160, 120, slide=(117, 141), curve='breath', name='Letterbox bars (slowly enter over full-screen footage)')
s = clip('lawn', S3, 144, 160)
push(s, 144, 160, 100, 104)
s = clip('uva_drone', S3, 130, 144)
push(s, 130, 144, 104, 110)
s = clip('rotunda', S3, 115, 130)
b.keys_xy(s, 'scale', [(115, (110, 110), 'snap'), (117, (103, 103), 'snap'), (130, (107, 107), 'breath')], 'rt')
b.motion_blur(s)
flash(130, 22)

# ================================================================== S4 · 211-306
# "Now it's on over four hundred campuses, with nearly three million users."
S4 = scene('S4 · Scale: aerials, US map 400+, 3,000,000+ counter', 211, 307)
cap("30:Now 31:it's 32:on 33:over", 211, 234, flick=True)
cap('37:with 38:nearly', 265, 277)
hud(HUDL, 211, 234, [(640, 420, 'box'), (1180, 560, 'pin'), (1500, 380, 'pin'), (860, 780, 'pin')],
    [(0, 1, 60), (1, 2, -50), (0, 3, -70)], orbits=[(1000, 560, 900, 300, 4)], seed=11, drift=(-20, 0))
STG = b.group('Big stat · 400+ campuses', TYPE, 234, 264)
big_word(STG, '400+', STAT_NUM, (960, 500), 234, 264, collapse=260, drift=(-24, 0))
lab = stat_label(STG, 'campuses', 249, 690, 264)
b.keys(lab, 'opacity', [(260, 100, 'accel'), (264, 0, 'accel')], 'labc')
# note #14: the whole number, counting 0 -> 3,000,000, then "+" (ref_pacing "$10,000,000,000")
NUMC = Style(INTER_FAMILY, 'Bold', 236, 700, 32, -40, '#FFFFFF')
vals = []
for f in range(277, 291):
    t = (f - 277) / 13
    v = 3_000_000 * ease_out(t, 4)
    vals.append((f, '{:,}'.format(int(round(v, -3 if f < 290 else 0)))))
CT = counter(TYPE, vals, NUMC, 960, 470, 307, 'Counter · 0 -> 3,000,000 (users), full number')
x3, b3 = centred(NUMC, '3,000,000', 960, 470)
plus_x = x3 + NUMC.advance('3,000,000') + 4
PG = b.group('Counter · "+" pops', TYPE, 291, 307, pos=(plus_x + 60, 470), anchor=(plus_x + 60, 470))
glow_copies(PG, 291, 307, text_maker(291, 307, '+', NUMC, (plus_x, b3)), 20, 70, '+')
b.keys_xy(PG, 'scale', [(f, (v, v), c) for f, v, c in fnp(291, 297, lambda t: 100 * (0.3 + 0.7 * out_twice(t)))], 'pp')
stat_label(TYPE, 'users', 296, 690, 307)
hud(HUDL, 266, 306, [(420, 330, 'pin'), (760, 860, 'box'), (1260, 300, 'pin'), (1560, 820, 'pin'), (1680, 520, 'pin')],
    [(0, 1, 50), (1, 3, -60), (2, 4, 40)], seed=13, drift=(16, -6), op=70)
s = clip('crowd_top', S4, 290, 307, off=26, look=dict(dim=0.55))
push(s, 290, 307, 102, 108)
s = clip('crowd_lawn', S4, 277, 290, look=dict(dim=0.55))
push(s, 277, 290, 100, 106)
s = clip('crowd_top', S4, 264, 277, look=dict(dim=0.55))
push(s, 264, 277, 100, 105)
flash(277, 24)
flash(290, 20)
# US map (kept from v2/v3)
a, e = 234, 264
G13 = b.group('US dot map · 400 campus dots', S4, a, e, pos=(960, 540), anchor=(960, 540))
push(G13, a, e, 100, 103)
pitch = MAP['pitch']


def us_map(Gp, a, e, start, per=1, col=(1, 1, 1, 1), grid_op=0.18):
    for sig, op, nm in [(None, 100, 'dots'), (14, 85, 'glow 14 px')]:
        Gd = b.group(f'Campus {nm}', Gp, a, e)
        if sig:
            b.blur(Gd, sig)
            b.screen(Gd)
        for k, pts in enumerate(MAP['campus_batches']):
            f = start + k * per
            if f >= e:
                f = e - 1
            cmds = []
            for (x, y) in pts:
                cmds += [M(x, y), Ln(x + 0.01, y)]
            d = b.shape(f'campus batch {k + 1} (frame {f})', Gd, f, e, cmds, stroke=(list(col), 6, []), opacity=op)
            if e - f > 3:
                b.keys(d, 'strokeWidth', [(f, 0, 'snapOut'), (f + 3, 6, 'snapOut')], 'dot')
    cmds = []
    for (y, x0, x1) in MAP['rows']:
        for k in range(int(round((x1 - x0) / pitch)) + 1):
            x = x0 + k * pitch
            cmds += [M(x, y), Ln(x + 0.01, y)]
    b.shape(f'US dot grid ({len(cmds) // 2} dots, white {int(grid_op * 100)}%)', Gp, a, e, cmds,
            stroke=([1, 1, 1, grid_op], 6, []))


us_map(G13, a, e, a + 2)
ground(G13, a, e, [0, 0, 0, 1], 'Black')
clip('aerial3', S4, 227, 234)
clip('aerial2', S4, 219, 227)
s = clip('aerial1', S4, 211, 219)
push(s, 211, 219, 100, 103)
flash(219, 20)
flash(227, 20)

# ================================================================== S5 · 307-389
# "So why is a dictation company betting on a party app?"
# Note #5: the beat is condensed caps (Anton, ref_pacing "YOU'RE NOT A KILLER") on the hook's light grey ground.
S5 = scene('S5 · The question: Anton beat on grey, card shrink, card split, pinwheel', 307, 390)
ANT = Style(ANTON_FAMILY, 'Regular', 300, 400, 32, 10, '#111111')
BEAT_W = [('SO', 307, 0), ('WHY', 316, 0), ('IS', 322, 1), ('A', 324, 1)]
BT = b.group('Beat · SO WHY IS A (Anton caps, word by word)', TYPE, 307, 328, pos=(960, 540), anchor=(960, 540))
b.keys_xy(BT, 'scale', [(307, (100, 100), 'glide'), (325, (103, 103), 'glide'), (328, (88, 88), 'accel')], 'bts')
b.motion_blur(BT)
lines = {0: ['SO', 'WHY'], 1: ['IS', 'A']}
gap = ANT.advance(' ') * 0.9
for ln_, words in lines.items():
    total = sum(ANT.advance(w_) for w_ in words) + gap * (len(words) - 1)
    x = 960 - total / 2
    base = 520 if ln_ == 0 else 830
    for w_ in words:
        f = [q[1] for q in BEAT_W if q[0] == w_][0]
        wid = ANT.advance(w_)
        Gw = b.group(f'"{w_}" slams in · frame {f}', BT, f, 328, pos=(x + wid / 2, base - 110), anchor=(x + wid / 2, base - 110))
        b.text(w_, Gw, f, 328, w_, ANT, (x, base))
        b.keys_xy(Gw, 'scale', [(ff, (v, v), c) for ff, v, c in fnp(f, f + 5, lambda t: 100 * (1.35 - 0.35 * out_twice(t)))], 'sl')
        b.keys(Gw, 'positionY', fnp(f, f + 4, lambda t, y0=base - 110: y0 - 40 * (1 - out_twice(t))), 'sly')
        b.motion_blur(Gw)
        x += wid + gap
cap('46@328:dictation *47:company', 328, 349, shadow=True)
cap('48:betting 49:on 50:a *51:party 52:app', 349, 375, shadow=True)
cap('53:Because 54:the 55:whole', 375, 393, shadow=True)
# pinwheel (ref_pacing 5.56-7.0 s): star -> wavy petals spin out -> checker -> negative window widens
PW = b.group('Pinwheel transition (ref_pacing 0:05.6-0:07)', S5, 356, 390)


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


pthin = b.shape('Petals · thin, wavy (frames 360-366)', PW, 360, 367, petals(300, 26, 0), fill=[0, 0, 0, 1],
                pos=(960, 540), anchor=(960, 540))
b.keys_xy(pthin, 'scale', [(360, (12, 12), 'snapOut'), (366, (100, 100), 'snapOut')], 'pt')
b.keys(pthin, 'rotation', [(360, 0, 'glide'), (367, 55, 'glide')], 'ptr')
b.motion_blur(pthin)
pthick = b.shape('Petals · thick, past the frame (frames 367-389)', PW, 367, 390, petals(700, 120, 150), fill=[0, 0, 0, 1],
                 pos=(960, 540), anchor=(960, 540))
b.keys_xy(pthick, 'scale', [(367, (62, 62), 'glide'), (373, (110, 110), 'glide'), (381, (165, 165), 'glide'),
                            (390, (230, 230), 'glide')], 'pk')
b.keys(pthick, 'rotation', [(367, 55, 'glide'), (390, 170, 'glide')], 'pkr')
b.motion_blur(pthick)
WIN_KEYS = [(373, 35), (374, 48), (375, 58), (376, 67), (377, 73), (378, 80), (379, 87), (380, 95), (381, 100)]
WN = b.group('Negative window onto the next shot (widens, then full width)', PW, 373, 390)
wm = b.rect('window mask', WN, 373, 390, (1920, 640), [1, 1, 1, 1], pos=(960, 540))
b.keys(wm, 'scaleX', [(f, v, 'glide') for f, v in WIN_KEYS], 'wm')
b.mask(WN, wm)
cells = []
for (cx_, cy_) in [(240, 380), (1200, 380), (720, 700), (1680, 700)]:
    cells += rrect_path(cx_ - 240, cy_ - 160, 480, 320, 0)
cm = b.shape('checker cells (positive)', WN, 373, 381, cells, fill=[1, 1, 1, 1], pos=(960, 540), anchor=(960, 540))
b.keys(cm, 'scaleX', [(f, v, 'glide') for f, v in WIN_KEYS if f <= 381], 'cm')
pos_v = clip('nova3', WN, 373, 381, focus=(960, 640), zoom=1.25, name='nova3 · positive cells')
b.mask(pos_v, cm)
clip('nova3', WN, 373, 390, focus=(960, 640), zoom=1.25, look=dict(invert=1.0, dim=0.0), name='nova3 · negative (B22 7.6 s)')
CK = b.group('Checker square (4 x 4)', PW, 366, 373, pos=(960, 540), anchor=(960, 540))
b.keys_xy(CK, 'scale', [(366, (30, 30), 'snapOut'), (369, (75, 75), 'snapOut'), (373, (100, 100), 'glide')], 'ck')
for i in range(4):
    for j in range(4):
        if (i + j) % 2 == 0:
            b.rect(f'cell {i},{j}', CK, 366, 373, (85, 85), [0, 0, 0, 1], pos=(960 - 127.5 + i * 85, 540 - 127.5 + j * 85))
b.rect('checker white', CK, 366, 373, (340, 340), [1, 1, 1, 1], pos=(960, 540))
b.rect('small black square', PW, 356, 360, (64, 64), [0, 0, 0, 1], pos=(960, 545))
# card shrink (ref_pacing 3.76-4.6 s) and split into two tilted cards (4.6-5.8 s)
SPL = b.group('Card split: Wispr left, party right (tilted, drifting apart)', S5, 349, 367)
for cid, x1, x2, rz, ry, off in [('dictate', 560, -260, -6, 22, 21), ('party_hands', 1360, 2180, 6, -22, 0)]:
    Gc = b.group(f'Tilted card · {cid}', SPL, 349, 367, pos=(960, 560), anchor=(960, 560), scale=(55, 55))
    b.keys(Gc, 'positionX', [(349, 960, 'snapOut'), (356, x1, 'snapOut'), (367, x2, 'accel')], 'sx')
    b.keys_xy(Gc, 'scale', [(349, (55, 55), 'snapOut'), (356, (46, 46), 'snapOut')], 'ss')
    b.keys(Gc, 'rotation', [(349, 0, 'snapOut'), (356, rz, 'snapOut')], 'sr')
    b.keys(Gc, 'rotationY', [(349, 0, 'snapOut'), (356, ry, 'snapOut')], 'sy')
    b.motion_blur(Gc)
    clip(cid, Gc, 349, 367, pos=(960, 560), off=off, look=dict(dim=0.1))
CS = b.group('Card shrink: Wispr Flow ad (B04) shrinks to a card', S5, 328, 349, pos=(960, 560), anchor=(960, 560))
b.keys_xy(CS, 'scale', [(328, (90, 90), 'snapOut'), (336, (58, 58), 'snapOut'), (349, (55, 55), 'glide')], 'cs')
b.motion_blur(CS)
clip('dictate', CS, 328, 349, pos=(960, 560), look=dict(dim=0.12))
grey_ground(S5, 307, 390)

# ================================================================== S6 · 390-468
# "Because the whole voice AI industry is racing to build a more accurate model."
# Note #6: a faster switch that reads as a match cut (every source is a centred title on the same spot),
# more B-roll (14 sources in 43 frames), a subtle white flash on the switches.
S6 = scene('S6 · Voice-AI race: match-cut title montage, GPUs, accuracy charts', 390, 469)
cap('56:voice *57:AI 58:industry', 393, 418, y=860, shadow=True)
cap('59:is !60:racing 61:to 62:build', 418, 441, y=860, shadow=True)
cap('63:a 64:more !65:accurate 66:model.', 441, 469, y=860, shadow=True)
# (clip, a, e, title centre in the source, zoom so every title sits on the same spot at a similar size)
MC = [('mc_nova', 390, 393, (960, 520), 1.0), ('mc_scribe', 393, 396, (960, 540), 1.9),
      ('mc_speech', 396, 399, (960, 528), 1.25), ('mc_capture', 399, 402, (960, 516), 1.3),
      ('mc_greek', 402, 405, (960, 540), 1.35), ('mc_industry', 405, 409, (960, 530), 1.3),
      ('mc_global', 409, 412, (960, 538), 1.9), ('mc_challenge', 412, 415, (960, 535), 1.05),
      ('mc_2x', 415, 418, (960, 520), 1.0), ('mc_wave1', 418, 421, (960, 540), 1.0),
      ('mc_wave2', 421, 424, (960, 540), 1.05), ('mc_transcribe', 424, 427, (960, 540), 1.1),
      ('mc_nwn', 427, 430, (960, 540), 1.0), ('mc_d', 430, 433, (960, 520), 1.25)]
for k, (cid, a, e, foc, z) in enumerate(MC):
    s = clip(cid, S6, a, e, focus=foc, zoom=z, look=dict(dim=0.12))
    b.keys_xy(s, 'scale', [(a, (104, 104), 'snap'), (e, (100, 100), 'glide')], 'mc')   # each title pulls back a touch
    if k:
        flash(a, 18 if k % 2 else 32)
s = clip('wer2', S6, 458, 469, look=dict(dim=0.12))
push(s, 458, 469, 100, 106)
s = clip('acc2', S6, 449, 458, look=dict(dim=0.12))
push(s, 449, 458, 104, 100)
s = clip('fanwall', S6, 441, 449, look=dict(dim=0.45))
push(s, 441, 449, 100, 110)
s = clip('rack_nv', S6, 433, 441, look=dict(dim=0.3))
b.keys_xy(s, 'scale', [(433, (118, 118), 'snap'), (436, (104, 104), 'snap'), (441, (100, 100), 'glide')], 'rk')
b.motion_blur(s)
for f, op in [(433, 30), (441, 22), (449, 26), (458, 22)]:
    flash(f, op)
hud(HUDL, 434, 441, [(820, 470, 'box'), (1300, 640, 'pin')], [(0, 1, -50)], seed=17)

# ================================================================== S7 · 469-523
# "Or raising money just to keep up with Wispr."
# Note #7: replaced with ref_type 0:06.7 ("Renting": giant glowing word, three glass pricing cards rising in front,
# the centre one highlighted), and one seamless move into the dot-matrix Wispr.
S7 = scene('S7 · Raising: glass funding cards before a giant glowing word, the camera swings to Wispr (one move)',
           469, 524)
cap('67:Or *68:raising 69:money', 469, 495, y=965, shadow=True, size=56, esize=70)
cap('70:just 71:to 72:keep 73:up 74:with', 495, 524, y=300)
WD = Style(INTER_FAMILY, 'Bold', 330, 700, 32, -35, '#FFFFFF')
x, bs = centred(WD, 'Wispr', 960, 640)
w1 = b.group('Dot-matrix "Wispr" · scramble', TYPE, 499, 506)
dots_fx(w1, 13, 4.5, 0, 21, [(499, 2.2, 'glide'), (506, 0.6, 'glide')], [(499, 0.65, 'glide'), (506, 0.25, 'glide')])
b.text('Wispr (dot source)', w1, 499, 506, 'Wispr', WD, (x, bs))
w2 = b.group('Dot-matrix "Wispr" · dotted outline', TYPE, 506, 513)
dots_fx(w2, 10, 3.4, 1, 23, [(506, 0.35, 'glide'), (511, 0.0, 'glide')], [(506, 0.15, 'glide'), (511, 0.0, 'glide')])
b.text('Wispr (dot source)', w2, 506, 513, 'Wispr', WD, (x, bs))
WG = b.group('"Wispr" · solid white Inter, glow pop', TYPE, 513, 524, pos=(960, 640), anchor=(960, 640))
glow_copies(WG, 513, 524, text_maker(513, 524, 'Wispr', WD, (x, bs)), 16, 60, 'Wispr')
b.keys_xy(WG, 'scale', [(f, (v, v), c) for f, v, c in fnp(513, 519, lambda t: 100 * (1.12 - 0.12 * out_twice(t)))] +
          [(524, (102, 102), 'breath')], 'wg')
letterbox(S7, 503, 524, 100, slide=(503, 509))
# the Wispr team plate swings in from the right as the stage swings out (same camera move)
TP = b.group('Wispr team plate (B33) swings in from the right', S7, 495, 524, pos=(960, 540), anchor=(960, 540))
b.keys(TP, 'positionX', fnp(495, 503, lambda t: lerp(2500, 960, io_back(t, 1.2))), 'tpx')
b.keys(TP, 'rotationY', [(495, 55, 'snapOut'), (503, 0, 'snapOut')], 'tpr')
b.keys_xy(TP, 'scale', [(495, (72, 72), 'snapOut'), (503, (100, 100), 'snapOut'), (524, (105, 105), 'breath')], 'tps')
b.motion_blur(TP)
clip('wispr_team', TP, 495, 524, look=dict(dim=0.55))
STAGE = b.group('Funding stage: giant "Raising" + three glass cards (swings out left on "just")', S7, 469, 503,
                pos=(960, 540), anchor=(960, 540))
b.keys(STAGE, 'positionX', fnp(495, 503, lambda t: lerp(960, -700, io_back(t, 1.2))), 'stx')
b.keys(STAGE, 'rotationY', [(495, 0, 'accel'), (503, -48, 'accel')], 'str')
b.keys_xy(STAGE, 'scale', [(469, (100, 100), 'glide'), (495, (104, 104), 'glide'), (503, (82, 82), 'accel')], 'sts')
b.motion_blur(STAGE)
FUND = [('Series A', '$19,000,000', '2023', (520, 640), (360, 440), 469, False),
        ('Series C', '$180,000,000', '2025', (960, 610), (430, 520), 472, True),
        ('Series B', '$80,000,000', '2024', (1400, 640), (360, 440), 475, False)]
CO = Style(INTER_FAMILY, 'SemiBold', 30, 600, 32, 10, '#FFFFFF')
RND = Style(NEWS_FAMILY, 'Regular', 46, 400, 36, 0, '#FFFFFF')
AMT = Style(INTER_FAMILY, 'Bold', 52, 700, 32, -20, '#FFFFFF')
YR = Style(INTER_FAMILY, 'Medium', 24, 500, 32, 30, '#FFFFFF')
for rnd_, amt, yr, (cx, cy), (cw, ch), f0, hi in sorted(FUND, key=lambda q: not q[6]):
    Gc = b.group(f'Glass card · ElevenLabs {rnd_} {amt} ({yr})' + (' · highlighted' if hi else ''), STAGE, f0, 503,
                 pos=(cx, cy), anchor=(cx, cy))
    b.keys(Gc, 'positionY', fnp(f0, f0 + 8, lambda t, cy=cy: lerp(cy + 900, cy, out_twice(t))) +
           [(495, cy - (14 if hi else 6), 'breath')], 'gcy')
    b.keys(Gc, 'rotationX', [(f0, 58, 'snapOut'), (f0 + 8, 8, 'snapOut'), (495, 4, 'breath')], 'gcx')
    b.motion_blur(Gc)
    top = cy - ch / 2
    b.text('company', Gc, f0, 503, 'ELEVENLABS', CO, (cx - cw / 2 + 34, top + 66), opacity=70)
    b.text('round', Gc, f0, 503, rnd_, RND, (cx - cw / 2 + 34, top + 136))
    if hi:
        cv = []
        for f in range(482, 494):
            t = (f - 482) / 11
            cv.append((f, '${:,}'.format(int(round(180e6 * ease_out(t, 4), -5)))))
        gx = cx - cw / 2 + 34
        Gn = b.group('amount · counts to $180,000,000', Gc, f0, 503)
        b.text('amount $0', Gn, f0, 482, '$0', AMT, (gx, top + 300))
        for k, (f, v) in enumerate(cv):
            b.text(f'amount {v}', Gn, f, cv[k + 1][0] if k + 1 < len(cv) else 503, v, AMT, (gx, top + 300))
        gl = b.group('amount glow', Gc, 493, 503, opacity=80)
        b.text('amount glow', gl, 493, 503, amt, AMT, (gx, top + 300))
        b.blur(gl, 12)
        b.screen(gl)
    else:
        b.text('amount', Gc, f0, 503, amt, AMT, (cx - cw / 2 + 34, top + 300))
    b.text('year', Gc, f0, 503, yr, YR, (cx - cw / 2 + 34, top + ch - 40), opacity=60)
    b.rect('divider', Gc, f0, 503, (cw - 68, 2), [1, 1, 1, 0.25], pos=(cx, top + 190))
    b.rect('border', Gc, f0, 503, (cw, ch), [1, 1, 1, 0], pos=(cx, cy), radius=28, fill=False,
           stroke=([1, 1, 1, 0.95 if hi else 0.38], 3 if hi else 2))
    if hi:
        hg = b.rect('highlight glow', Gc, f0, 503, (cw, ch), [1, 1, 1, 0], pos=(cx, cy), radius=28, fill=False,
                    stroke=([1, 1, 1, 1], 6), opacity=80)
        b.blur(hg, 14)
        b.screen(hg)
    b.rect('glass sheen', Gc, f0, 503, (cw, ch), [1, 1, 1, 0.05], pos=(cx, cy), radius=28,
           gradient={"type": "gradient", "gradientType": "linear", "start": [0, 0], "end": [cw * 0.6, ch],
                     "stops": [{"offset": 0.0, "color": [1, 1, 1, 0.26 if hi else 0.16]},
                               {"offset": 1.0, "color": [1, 1, 1, 0.03]}]})
    gm = b.rect('glass mask', Gc, f0, 503, (cw, ch), [1, 1, 1, 1], pos=(cx, cy), radius=28)
    gb = clip('summit', Gc, f0, 503, off=f0 - 469, look=dict(dim=0.15), name='frosted backdrop (summit, blurred)')
    b.blur(gb, 34)
    b.mask(gb, gm)
    sh_ = b.rect('card shadow', Gc, f0, 503, (cw, ch), [0, 0, 0, 0.5], pos=(cx, cy + 40), radius=28)
    b.blur(sh_, 36)
RS = Style(INTER_FAMILY, 'Bold', 400, 700, 32, -45, '#FFFFFF')
rx, rb = centred(RS, 'Raising', 960, 330)
GR = b.group('Giant glowing "Raising" behind the cards (ref_type "Renting")', STAGE, 480, 503, pos=(960, 330),
             anchor=(960, 330))
_, rl, re_ = glow_copies(GR, 480, 503, text_maker(480, 503, 'Raising', RS, (rx, rb)), 24, 90, 'Raising', 90, 70)
b.keys(GR, 'opacity', [(480, 0, 'snapOut'), (482, 100, 'snapOut')], 'gro')
b.keys_xy(GR, 'scale', [(480, (118, 118), 'snapOut'), (486, (100, 100), 'snapOut'), (503, (103, 103), 'breath')], 'grs')
b.effect_keys(rl[1], re_[0], 'blurriness', [(480, blur_b(70), 'snapOut'), (487, blur_b(24), 'snapOut')])
bd = clip('summit', STAGE, 469, 503, scale=(118, 118), look=dict(dim=0.72), name='summit · B32 (stage behind, blurred)')
b.blur(bd, 22)
ground(S7, 495, 503, [0, 0, 0, 1], 'Black (between the swing)')

# ================================================================== S8 · 524-619
# "While Wispr is making the smarter move and doubling down on distribution."
S8 = scene('S8 · Smarter move: stage, team, barrel card, doubling video grid', 524, 620)
cap('76:While *77:Wispr 78:is', 524, 551, flick=True)
cap('79@553:making 80:the *81:smarter 82:move', 553, 579, dark=True, size=92, esize=120, drift=-20)
cap('83:and 84:doubling 85:down 86:on *87:distribution', 579, 620, dark=True, y=190, size=62, esize=78)
hud(HUDL, 525, 534, [(930, 430, 'box'), (1320, 700, 'pin')], [(0, 1, 60)], orbits=[(930, 470, 420, 150, -6)], seed=19)
# note #15: "doubling down on distribution" = Doorlist's footage doubling on a plain page: 1, 2, 4, 8, 16, 32 videos
PGE = b.group('Doubling video grid on a plain page: 1 -> 2 -> 4 -> 8 -> 16 -> 32 Doorlist videos', S8, 579, 620)
POOL = ['party_cheer', 'scan_valid', 'aerial1', 'crowd_lawn', 'party_lights', 'scan_qr', 'aerial2', 'crowd_porch',
        'rotunda', 'crowd_night', 'aerial3', 'party_arms', 'lawn', 'crowd_top', 'party_hands', 'lawn_night', 'grads',
        'uva_drone', 'lights3', 'crowd2']


def avail(cid):
    c = CL[cid]
    return int((c['dur_ms'] - c['handle_ms']) * FPS / 1000) - 1


STAGES = [(583, 1, 1), (586, 2, 1), (589, 2, 2), (593, 4, 2), (597, 4, 4), (603, 8, 4)]
X0, X1, Y0, Y1, GAP = 24, 1896, 330, 880, 8
rr = random.Random(77)
k_all = 0
for si, (f, cols, rows) in enumerate(STAGES):
    e = STAGES[si + 1][0] if si + 1 < len(STAGES) else 620
    tw = (X1 - X0 - GAP * (cols - 1)) / cols
    th = (Y1 - Y0 - GAP * (rows - 1)) / rows
    Gs = b.group(f'{cols * rows} video{"s" if cols * rows > 1 else ""} · frames {f}-{e - 1}', PGE, f, e)
    need = e - f
    pool = [c for c in POOL if avail(c) >= need]
    for i in range(rows):
        for j in range(cols):
            cid = pool[k_all % len(pool)]
            k_all += 1
            off = rr.randint(0, max(0, avail(cid) - need))
            cx = X0 + tw / 2 + j * (tw + GAP)
            cy = Y0 + th / 2 + i * (th + GAP)
            s = clip(cid, Gs, f, e, box=(round(tw), round(th)), pos=(cx, cy), off=off, zoom=1.0 + 0.25 * rr.random(),
                     look=dict(dim=0.04, grain=0.08))
            d0 = (i + j) % 3
            if e - f > 3:
                b.keys_xy(s, 'scale', [(f, (86, 86), 'snap'), (f + 2 + d0 * 0.5, (100, 100), 'snap')], 'tile')
flash(603, 30)
ground(PGE, 579, 620, hexc('#F4F3F1'), 'Page #F4F3F1')
# barrel card opens (ref_pacing 21.6-22.8 s), then grows into the page


def barrel(w, h, bulge):
    x0, x1, y0, y1 = 960 - w / 2, 960 + w / 2, 540 - h / 2, 540 + h / 2
    return [M(x0, y0), Cu((x0 + w * 0.3, y0 - bulge), (x1 - w * 0.3, y0 - bulge), (x1, y0)), Ln(x1, y1),
            Cu((x1 - w * 0.3, y1 + bulge), (x0 + w * 0.3, y1 + bulge), (x0, y1)), {"type": "close"}]


BC = b.group('White barrel card opens vertically', S8, 553, 583)
bar = b.shape('Barrel card', BC, 553, 583, barrel(1300, 620, 44), fill=hexc('#F4F3F1'), pos=(960, 540), anchor=(960, 540))
b.keys(bar, 'scaleY', tbl(553, [3, 70, 104, 98, 101, 100]) + [(579, 103, 'glide'), (583, 200, 'snapOut')], 'bcy')
b.keys(bar, 'scaleX', [(553, 100, 'glide'), (579, 102, 'glide'), (583, 160, 'snapOut')], 'bcx')
b.motion_blur(bar)
mosaic(S8, 551, 552, 40, 'Mosaic 40 px · frame 551')
invert(S8, 552, 553, name='Negative (blue) · frame 552')
b.rect('Orange tint (turns blue in the negative)', S8, 552, 553, (W, H), hexc('#FF9A3D', 0.5), pos=(960, 540))
letterbox(S8, 524, 553, 110)
s = clip('meeting', S8, 534, 583, look=dict(dim=0.35)) if avail('meeting') >= 49 else None
if s is None:
    s = clip('meeting', S8, 534, 553, look=dict(dim=0.35))
    push(s, 534, 553, 100, 106)
    s2 = clip('tanay_stage', S8, 553, 583, off=29, look=dict(dim=0.35))
    eb = b.blur(s2, 18)
    push(s2, 553, 583, 100, 112)
else:
    push(s, 534, 583, 100, 108)
    eb = b.blur(s, 0)
    b.effect_keys(s, eb, 'blurriness', [(552, 0.0, 'snapOut'), (553, blur_b(18), 'snapOut')])
s = clip('tanay_stage', S8, 524, 534, look=dict(dim=0.35))
b.keys_xy(s, 'scale', [(524, (108, 108), 'snap'), (526, (102, 102), 'snap'), (534, (105, 105), 'breath')], 'ts')
b.motion_blur(s)
flash(534, 24)

# ================================================================== S9 · 620-779
S9 = scene('S9 · $2B over the Wispr office, then one canvas: growth chart -> Wispr Flow -> Doorlist', 620, 780)
# note #8: moving office video, no opening animation on $2B, "valuation" bigger, no caption on this shot
NUM2 = Style(NEWS_FAMILY, 'Regular', 330, 400, 72, -10, '#FFFFFF')
VAL = Style(NEWS_FAMILY, 'Regular', 132, 400, 72, -5, '#FFFFFF')
G2B = b.group('$2B valuation (TechCrunch, B30) · holds from the first frame', TYPE, 620, 643, pos=(960, 470),
              anchor=(960, 470))
b.keys_xy(G2B, 'scale', [(620, (100, 100), 'breath'), (643, (104, 104), 'breath')], 'g2b')
x2, b2 = centred(NUM2, '$2B', 960, 400)
glow_copies(G2B, 620, 643, text_maker(620, 643, '$2B', NUM2, (x2, b2)), 20, 90, '$2B')
xv, bv = centred(VAL, 'valuation', 960, 690)
glow_copies(G2B, 620, 643, text_maker(620, 643, 'valuation', VAL, (xv, bv)), 12, 50, 'valuation', 80, 45)
hud(HUDL, 620, 643, [(560, 760, 'box'), (1420, 720, 'box'), (1660, 300, 'pin')], [(0, 1, 70), (1, 2, -60)], seed=23,
    drift=(-12, 0), op=75)
s = clip('office_move', S9, 620, 643, look=dict(dim=0.5))
push(s, 620, 643, 100, 106)
# note #9: 643-779 is one canvas. A camera (motion blur, io_expo whips with a zoom dip, out_twice landings)
# travels growth chart -> Wispr Flow (product) -> Doorlist (distribution) -> pulls out as the two dock.
cap('91:the *92:fastest 93:way 94:to', 643, 665, y=130)
cap('95:sustain 96:and 97:catalyze', 665, 692, y=130)
cap('98:your *99:growth', 692, 704, y=130)
cap('100:is 101:to *102:acquire 103:a 104:company', 704, 731, y=130)
cap('105:whose *106:distribution', 731, 753, y=130)
cap('*107:complements 108:your 109:product', 753, 780, y=130)
CA, CE = 643, 780
STOPS = [(700, (960, 560), 100), (709, (3000, 420), 120), (726, (3020, 440), 126),
         (735, (3000, 1640), 116), (751, (3012, 1630), 122), (759, (3000, 1060), 54), (780, (3000, 1050), 60)]
# 643-700: the camera starts tight on the foot of the growth line and rides its head up the card as it
# draws (arc-length head position), then pulls out with an overshoot-twice landing on the whole card.
_gp = [(420 + 1080 * (k / 40), 840 - 400 * ((k / 40) ** 2.4)) for k in range(41)]
_cum = [0.0]
for (x0_, y0_), (x1_, y1_) in zip(_gp[:-1], _gp[1:]):
    _cum.append(_cum[-1] + math.hypot(x1_ - x0_, y1_ - y0_))


def head_at(r):
    L = r * _cum[-1]
    for k in range(1, len(_cum)):
        if _cum[k] >= L:
            u = (L - _cum[k - 1]) / max(1e-6, _cum[k] - _cum[k - 1])
            return lerp(_gp[k - 1][0], _gp[k][0], u), lerp(_gp[k - 1][1], _gp[k][1], u)
    return _gp[-1]


def draw_r(f):
    return 0.0 if f <= 645 else 1.0 if f >= 697 else ((f - 645) / 52) ** 1.45


lk, zm = [], []
for k in range(int((700 - 643) / 0.5) + 1):
    f = 643 + 0.5 * k
    hx, hy = head_at(draw_r(f))
    hx, hy = hx + 120, hy - 40                       # lead the head slightly (room to travel into)
    w = io_expo(min(1.0, max(0.0, (f - 684) / 13)))  # 684-697: pull out to the whole card
    lk.append((f, (lerp(hx, 960, w), lerp(hy, 560, w)), 'linear'))
    zin = 250 - 40 * min(1.0, (f - 643) / 41)        # 250 -> 210 while riding the line
    zm.append((f, lerp(zin, 100, out_twice(min(1.0, max(0.0, (f - 684) / 14)))), 'linear'))
lk2, zm2 = cam_path(STOPS)
lk += lk2[1:]
zm += zm2[1:]
CANV = cam_group('Canvas camera (one continuous move, motion blur)', S9, CA, CE, lk, zm)
# --- node B: Wispr Flow (product)
BX, BY = 3000, 420
NB = b.group('Node · Wispr Flow (PRODUCT) with the dictation clip', CANV, 700, CE, pos=(BX, BY), anchor=(BX, BY))
b.keys(NB, 'positionY', [(753, BY, 'snapOut'), (760, BY + 300, 'snapOut')], 'nby')
pop_in(NB, 702, 70, 7)
hud(NB, 710, CE, [(BX - 300, BY - 190, 'box'), (BX + 300, BY + 190, 'pin')], [(0, 1, -120)],
    orbits=[(BX, BY, 860, 520, -5)], seed=29, op=70)
NAME = Style(NEWS_FAMILY, 'Regular', 54, 400, 36, 0, '#FFFFFF')
SUBL2 = Style(INTER_FAMILY, 'Medium', 24, 500, 32, 30, '#FFFFFF')
wispr_bars(NB, 700, CE, 64, (BX - 230, BY - 120), name='Wispr symbol', glow=10)
b.text('Wispr Flow', NB, 700, CE, 'Wispr Flow', NAME, (BX - 180, BY - 100))
b.text('PRODUCT', NB, 700, CE, 'PRODUCT', SUBL2, (BX - 178, BY - 62), opacity=55)
vm = b.rect('clip mask', NB, 700, CE, (520, 220), [1, 1, 1, 1], pos=(BX, BY + 70), radius=16)
mid_ = 700 + min(avail('dictate'), 50)
vc = clip('dictate', NB, 700, mid_, box=(520, 293), pos=(BX, BY + 70), look=dict(dim=0.1),
          name='dictate · B04 Wispr Flow (dictation pill typing)')
b.mask(vc, vm)
vm2 = b.rect('clip mask 2', NB, mid_, CE, (520, 220), [1, 1, 1, 1], pos=(BX, BY + 70), radius=16)
vc2 = clip('dictate', NB, mid_, CE, box=(520, 293), pos=(BX, BY + 70), off=4, look=dict(dim=0.1),
           name='dictate · B04 (continues)')
b.mask(vc2, vm2)
b.rect('border', NB, 700, CE, (600, 380), [1, 1, 1, 0], pos=(BX, BY), radius=28, fill=False, stroke=([1, 1, 1, 0.35], 2))
b.rect('fill', NB, 700, CE, (600, 380), hexc('#121217'), pos=(BX, BY), radius=28)
gb_ = b.rect('lilac glow', NB, 700, CE, (900, 640), hexc(LILAC, 0.0), pos=(BX, BY),
             gradient=grad_radial((900, 640), hexc(LILAC, 0.22), hexc(LILAC, 0.0)))
# --- node C: Doorlist (distribution)
CX_, CY_ = 3000, 1640
NC = b.group('Node · Doorlist (DISTRIBUTION): node grid lights up, party clip', CANV, 724, CE, pos=(CX_, CY_),
             anchor=(CX_, CY_))
b.keys(NC, 'positionY', [(753, CY_, 'snapOut'), (760, CY_ - 300, 'snapOut')], 'ncy')
pop_in(NC, 727, 70, 7)
hud(NC, 736, CE, [(CX_ - 340, CY_ - 230, 'box'), (CX_ + 330, CY_ + 230, 'pin')], [(0, 1, 120)],
    orbits=[(CX_, CY_, 980, 600, 5)], seed=31, op=70)
doorlist_icon(NC, 724, CE, 70, (CX_ - 250, CY_ - 160), glow=False)
b.text('Doorlist', NC, 724, CE, 'Doorlist', NAME, (CX_ - 196, CY_ - 140))
b.text('DISTRIBUTION', NC, 724, CE, 'DISTRIBUTION', SUBL2, (CX_ - 194, CY_ - 102), opacity=55)
nodes = [(CX_ + 90 + i * 80, CY_ - 30 + j * 70) for j in range(3) for i in range(3)]
order = [0, 1, 2, 5, 4, 3, 6, 7, 8]
for k, n in enumerate(order):
    f = 737 + 2 * k
    x_, y_ = nodes[n]
    if k:
        px_, py_ = nodes[order[k - 1]]
        ln = b.shape(f'link {k}', NC, f, CE, [M(px_, py_), Ln(x_, y_)], stroke=([1, 1, 1, 0.55], 3, []), trim=(0, 0, 0))
        b.keys(ln, 'trimEnd', [(f, 0, 'glide'), (f + 2, 100, 'glide')], 'ln')
    Gn = b.group(f'node {k + 1} lights', NC, f, CE, pos=(x_, y_), anchor=(x_, y_))
    for sig, op in [(None, 100), (10, 90)]:
        r = b.rect('lit' + (' glow' if sig else ''), Gn, f, CE, (18, 18), [1, 1, 1, 1], pos=(x_, y_), radius=9, opacity=op)
        if sig:
            b.blur(r, sig)
            b.screen(r)
    pop_in(Gn, f, 200, 4)
for n in nodes:
    b.rect('node (unlit)', NC, 724, CE, (14, 14), [1, 1, 1, 0.25], pos=n, radius=7)
pm = b.rect('clip mask', NC, 724, CE, (300, 300), [1, 1, 1, 1], pos=(CX_ - 160, CY_ + 50), radius=16)
pc = clip('crowd_lawn', NC, 724, 740, box=(300, 300), pos=(CX_ - 160, CY_ + 50), look=dict(dim=0.15))
b.mask(pc, pm)
pm2 = b.rect('clip mask 2', NC, 740, CE, (300, 300), [1, 1, 1, 1], pos=(CX_ - 160, CY_ + 50), radius=16)
pc2 = clip('crowd_top', NC, 740, CE, box=(300, 300), pos=(CX_ - 160, CY_ + 50), look=dict(dim=0.15))
b.mask(pc2, pm2)
b.rect('border', NC, 724, CE, (700, 460), [1, 1, 1, 0], pos=(CX_, CY_), radius=28, fill=False, stroke=([1, 1, 1, 0.35], 2))
b.rect('fill', NC, 724, CE, (700, 460), hexc('#121217'), pos=(CX_, CY_), radius=28)
b.rect('blue glow', NC, 724, CE, (1000, 760), hexc(BLUE, 0.0), pos=(CX_, CY_),
       gradient=grad_radial((1000, 760), hexc(BLUE, 0.3), hexc(BLUE, 0.0)))
# dock pulse where the two meet ("complements")
DK = b.group('Dock glow pulse', CANV, 759, 770, pos=(3000, 1030), anchor=(3000, 1030))
for sig, op in [(None, 100), (16, 100), (60, 80)]:
    r = b.rect('pulse' + (f' {sig}px' if sig else ''), DK, 759, 770, (640, 8), [1, 1, 1, 1], pos=(3000, 1030), opacity=op)
    if sig:
        b.blur(r, sig)
        b.screen(r)
b.keys(DK, 'opacity', [(760, 100, 'glide'), (770, 0, 'glide')], 'dk')
b.keys_xy(DK, 'scale', [(759, (20, 100), 'snapOut'), (762, (100, 100), 'snapOut')], 'dks')
# links: chart -> Wispr Flow, Wispr Flow -> Doorlist (packets on "acquire")
L1 = b.shape('Link · chart end -> Wispr Flow (dotted)', CANV, 700, CE, [M(1500, 440), Cu((2000, 300), (2300, 300), (2700, 420))],
             stroke=([1, 1, 1, 0.5], 4, [0.01, 16]), trim=(0, 0, 0))
b.keys(L1, 'trimEnd', fnp(700, 709, lambda t: 100 * io_expo(t)), 'l1')
b.keys(L1, 'strokeDashOffset', [(700, 0, 'linear'), (CE, -240, 'linear')], 'l1d')
L2 = b.shape('Link · Wispr Flow -> Doorlist (dotted)', CANV, 712, 753, [M(3000, 610), Ln(3000, 1410)],
             stroke=([1, 1, 1, 0.5], 4, [0.01, 16]), trim=(0, 0, 0))
b.keys(L2, 'trimEnd', fnp(712, 735, lambda t: 100 * io_expo(t)), 'l2')
b.keys(L2, 'strokeDashOffset', [(712, 0, 'linear'), (753, -200, 'linear')], 'l2d')
for k, f in enumerate(range(712, 748, 4)):
    e_ = min(f + 10, 753)
    Gk = b.group(f'packet {k + 1}', CANV, f, e_, pos=(3000, 610), anchor=(3000, 610))
    b.keys(Gk, 'positionY', [(f, 610, 'glide'), (f + 10, 1410, 'glide')], 'pk')
    b.motion_blur(Gk)
    for sig, op in [(None, 100), (10, 90)]:
        r = b.rect('packet' + (' glow' if sig else ''), Gk, f, e_, (18, 18), [1, 1, 1, 1], pos=(3000, 610), radius=9, opacity=op)
        if sig:
            b.blur(r, sig)
            b.screen(r)
# --- node A: growth chart card (ref_type 1:09-1:12)
GC = b.group('Growth chart card: curve draws up', CANV, CA, CE)
pts = [(420 + 1080 * (k / 40), 840 - 400 * ((k / 40) ** 2.4)) for k in range(41)]
crv = [M(*pts[0])] + [Ln(x_, y_) for x_, y_ in pts[1:]]
dot = b.group('Curve end dot', GC, 696, CE, pos=(1500, 440), anchor=(1500, 440))
for sig, op in [(None, 100), (12, 90)]:
    d = b.rect('dot' + (' glow' if sig else ''), dot, 696, CE, (26, 26), [1, 1, 1, 1], pos=(1500, 440), radius=13, opacity=op)
    if sig:
        b.blur(d, sig)
        b.screen(d)
pop_in(dot, 696, 40, 5)
CV = b.group('Curve', GC, CA, CE)
for sig, op in [(None, 100), (9, 85), (28, 60)]:
    c_ = b.shape('curve' + (f' glow {sig}px' if sig else ''), CV, CA, CE, crv, stroke=([1, 1, 1, 1], 6, []), opacity=op,
                 trim=(0, 0, 0))
    b.keys(c_, 'trimEnd', [(643, 0, 'glide')] + fnp(645, 697, lambda t: 100 * (t ** 1.45)), 'cv')
    if sig:
        b.blur(c_, sig)
        b.screen(c_)
gd = []
for y_ in (480, 580, 680, 780):
    for x_ in range(420, 1520, 40):
        gd += [M(x_, y_), Ln(x_ + 0.01, y_)]
b.shape('grid dots 12%', GC, CA, CE, gd, stroke=([1, 1, 1, 0.12], 4, []))
GLAB = Style(INTER_FAMILY, 'Medium', 26, 500, 32, 30, '#FFFFFF')
b.text('label GROWTH', GC, CA, CE, 'GROWTH', GLAB, (440, 250), opacity=55)
b.rect('card border', GC, CA, CE, (1340, 780), [1, 1, 1, 0], pos=(960, 540), radius=40, fill=False,
       stroke=([1, 1, 1, 0.22], 2))
b.rect('Black rounded card', GC, CA, CE, (1340, 780), hexc('#0B0B0D'), pos=(960, 540), radius=40)
hud(GC, 650, 700, [(1500, 440, 'box'), (420, 840, 'pin')], [(1, 0, -160)], seed=37, op=65, label=True)
# world: dot grid across the canvas (gives the camera move parallax and speed)
wd = []
for y_ in range(-600, 2800, 90):
    for x_ in range(-600, 4600, 90):
        wd += [M(x_, y_), Ln(x_ + 0.01, y_)]
b.shape('Canvas dot grid (world)', CANV, CA, CE, wd, stroke=([1, 1, 1, 0.09], 4, []))
b.rect('Canvas ground', CANV, CA, CE, (7000, 5000), hexc('#060608'), pos=(2000, 1100))

# ================================================================== S10 · 780-822
# note #10: ref_pacing 0:25 (logo traced by glowing light streaks), then the real icon.
S10 = scene('S10 · Doorlist: party montage, light-traced logo', 780, 823)
cap("110:That's 111:exactly", 780, 801, flick=True)
cap('112:what *113:Doorlist 114:is.', 801, 823, y=860)


def glyph_paths(cx, cy, S):
    """Doorlist 'd' glyph centrelines, traced from B06 (860 px trace space)."""
    def p(x, y):
        return (cx + (x / 860 - 0.5) * S, cy + (y / 860 - 0.5) * S)
    return [
        ('stem and bowl', [M(*p(227, 372)), Ln(*p(227, 590)), Cu(p(227, 662), p(310, 692), p(400, 692)),
                           Cu(p(520, 692), p(620, 640), p(620, 560)), Ln(*p(620, 175)),
                           Cu(p(620, 160), p(610, 150), p(595, 150)), Ln(*p(520, 150)),
                           Cu(p(475, 150), p(452, 182), p(452, 240)), Ln(*p(452, 300))]),
        ('cylinder top', [M(*p(227, 372)), Cu(p(227, 318), p(300, 296), p(364, 296)),
                          Cu(p(430, 296), p(500, 320), p(500, 372)), Ln(*p(500, 552)),
                          Cu(p(500, 575), p(486, 592), p(464, 584))]),
        ('front rim', [M(*p(232, 562)), Cu(p(300, 528), p(420, 534), p(466, 584))]),
    ], 40 / 860 * S, p


LT = b.group('Light-traced Doorlist logo on black (ref_pacing 0:25)', S10, 801, 823)
ICX, ICY, ISZ = 960, 470, 420
paths, sw, gp = glyph_paths(ICX, ICY, ISZ)
ic2 = doorlist_icon(LT, 806, 823, ISZ, (ICX, ICY), glow=True, name='Doorlist icon (B06) resolves on "Doorlist"')
b.keys_xy(ic2, 'scale', [(f, (v, v), c) for f, v, c in fnp(806, 813, lambda t: 100 * (0.82 + 0.18 * out_twice(t)))] +
          [(823, (104, 104), 'breath')], 'ic2')
# light sweep across the icon
SWG = b.group('Light sweep across the icon', LT, 811, 818)
swm = b.rect('icon mask', SWG, 811, 818, (ISZ, ISZ), [1, 1, 1, 1], pos=(ICX, ICY), radius=0.22 * ISZ)
sw_ = b.rect('sweep band', SWG, 811, 818, (90, 900), [1, 1, 1, 0.55], pos=(ICX - 400, ICY), rot=20)
b.blur(sw_, 18)
b.keys(sw_, 'positionX', [(811, ICX - 420, 'glide'), (818, ICX + 420, 'glide')], 'swp')
b.mask(SWG, swm)
for k, (nm, cmds) in enumerate(paths):
    f0 = 801 + k
    TR = b.group(f'Trace · {nm}', LT, f0, 810)
    b.keys(TR, 'opacity', [(806, 100, 'glide'), (810, 0, 'glide')], 'tro')
    for sig, op, col, wdt in [(None, 100, [1, 1, 1, 1], sw * 0.55), (10, 100, hexc('#7FB0FF'), sw * 0.9),
                              (34, 85, hexc('#3D7BFF'), sw * 1.4)]:
        ln = b.shape('line' + (f' glow {sig}px' if sig else ''), TR, f0, 810, cmds, stroke=(col, wdt, []), opacity=op,
                     trim=(0, 0, 0))
        b.keys(ln, 'trimEnd', fnp(f0, f0 + 5, lambda t: 100 * (1 - (1 - t) ** 2.2)), 'lt')
        if sig:
            b.blur(ln, sig)
            b.screen(ln)
    # comet: a short bright streak racing ahead along the same path
    for sig, op in [(None, 100), (14, 100)]:
        cm_ = b.shape('comet' + (' glow' if sig else ''), TR, f0, f0 + 6, cmds, stroke=([1, 1, 1, 1], sw * 0.9, []),
                      opacity=op, trim=(0, 0, 0))
        b.keys(cm_, 'trimEnd', fnp(f0, f0 + 5, lambda t: min(100, 100 * (1 - (1 - t) ** 2.2) + 6)), 'ce')
        b.keys(cm_, 'trimStart', fnp(f0, f0 + 5, lambda t: max(0, 100 * (1 - (1 - t) ** 2.2) - 14)), 'cs')
        if sig:
            b.blur(cm_, sig)
            b.screen(cm_)
rg2 = b.shape('Halo ring', LT, 806, 816, None, stroke=([1, 1, 1, 1], 4, []), ellipse=((ICX, ICY), (ISZ * 1.2, ISZ * 1.2)),
              pos=(ICX, ICY), anchor=(ICX, ICY))
b.keys_xy(rg2, 'scale', [(806, (80, 80), 'snapOut'), (816, (175, 175), 'snapOut')], 'rg2')
b.keys(rg2, 'opacity', [(806, 100, 'glide'), (816, 0, 'glide')], 'rg2o')
flash(806, 35)
hud(HUDL, 808, 823, [(ICX - 330, ICY - 230, 'pin'), (ICX + 320, ICY + 220, 'box')], [(0, 1, -260)],
    orbits=[(ICX, ICY, 760, 300, -8)], seed=41, op=80)
b.rect('Blue floor glow', LT, 801, 823, (1500, 900), hexc(BLUE, 0.0), pos=(ICX, ICY + 60),
       gradient=grad_radial((1500, 900), hexc(BLUE, 0.3), hexc(BLUE, 0.0)))
ground(LT, 801, 823, hexc('#030409'), 'Black')
clip('crowd_night', S10, 794, 801, look=dict(dim=0.4))
clip('crowd_porch', S10, 787, 794, look=dict(dim=0.4))
s = clip('crowd2', S10, 780, 787, look=dict(dim=0.4))
for f in (787, 794):
    flash(f, 24)
hud(HUDL, 781, 800, [(700, 450, 'pin'), (1220, 620, 'box'), (1500, 330, 'pin')], [(0, 1, 50), (1, 2, -40)], seed=43,
    op=75)

# ================================================================== S11 · 823-889
# note #11: one horizontal camera track along a green ECG line: Cartesia -> The Verge -> AI Pin, the line spikes on
# "alive", then wraps into the clock face for "a year or two".
S11 = scene('S11 · Competitors: one camera track along an ECG line, then the clock tunnel', 823, 890)
cap('115:Raising 116:money', 823, 838, y=112, flick=True, shadow=True)
cap('117:can 118:keep 119:a', 838, 848, y=112, shadow=True)
cap('120:competitor *121:alive', 848, 870, y=112, shadow=True)
cap('122:for 123:a *124:year 125:or 126:two', 870, 890)
TA, TE = 823, 870
KX, VX, PX = 960, 2900, 4800
lk, zm = cam_path([(823, (KX, 520), 104), (835, (KX + 30, 520), 110), (841, (VX, 520), 104), (845, (VX + 20, 520), 108),
                   (851, (PX, 520), 100), (866, (PX, 520), 108), (870, (PX, 520), 150)])
TRK = cam_group('Track camera (whips along the ECG line, motion blur)', S11, TA, TE, lk, zm)
ECG_Y = 905
ecg = [(-600, 0), (1500, 0), (1560, -26), (1600, 0), (2000, 0), (2050, 40), (2090, -120), (2130, 60), (2170, 0),
       (3500, 0), (3560, -26), (3600, 0), (PX - 150, 0), (PX - 110, 34), (PX - 70, -300), (PX - 20, 170), (PX + 30, 0),
       (PX + 140, 0), (PX + 190, -50), (PX + 250, 0), (PX + 1400, 0)]
ecmd = [M(ecg[0][0], ECG_Y)] + [Ln(x_, ECG_Y + y_) for x_, y_ in ecg[1:]]
x_total = ecg[-1][0] - ecg[0][0]


def head_pct(xw):
    return max(0.0, min(100.0, 100 * (xw - ecg[0][0]) / x_total))


EL = b.group('ECG line (green, glowing): its head runs just ahead of the camera', TRK, TA, TE)
hx = [(f, (v[0] + 700) if f < 858 else (PX + 120 + (f - 858) * 60), c) for f, v, c in lk]
for sig, op in [(None, 100), (8, 100), (26, 70)]:
    s_ = b.shape('ecg' + (f' glow {sig}px' if sig else ''), EL, TA, TE, ecmd, stroke=(hexc('#46FF8C'), 5, []), opacity=op,
                 trim=(0, 0, 0))
    b.keys(s_, 'trimEnd', [(f, head_pct(x_), 'linear') for f, x_, c in hx if f <= TE], 'ecg')
    if sig:
        b.blur(s_, sig)
        b.screen(s_)
CARDLBL = Style(INTER_FAMILY, 'Medium', 26, 500, 32, 30, '#FFFFFF')


def track_card(cid, a, e, size, x_, label, ry_in, ry_out, f_in, f_out, rad=22, off=0):
    g_ = card(TRK, a, e, size, (x_, 520), lambda G, box, pos: clip(cid, G, a, e, box=box, pos=pos, off=off, look=dict(dim=0.1)),
              radius=rad, name=f'Track card · {label}')
    keys_ = [(a, ry_in, 'snapOut')]
    if f_in:
        keys_ = [(f_in[0], ry_in, 'snapOut'), (f_in[1], 0, 'snapOut')]
    if f_out:
        keys_ += [(f_out[0], 0, 'accel'), (f_out[1], ry_out, 'accel')]
    if len(keys_) > 1:
        b.keys(g_, 'rotationY', keys_, 'try')
    b.motion_blur(g_)
    b.text('label ' + label, TRK, a, e, label, CARDLBL, (x_ - size[0] / 2, 520 + size[1] / 2 + 46), opacity=70)
    return g_


track_card('pin', 841, TE, (400, 711), PX, 'HUMANE AI PIN', 40, 0, (845, 851), None, 18)
track_card('verge', 829, 851, (470, 659), VX, 'THE VERGE', 40, -40, (835, 841), (845, 851), 18, off=-2)
track_card('cartesia', 823, 841, (1080, 608), KX, 'CARTESIA · $100,000,000', 0, -40, None, (835, 841))
hud(TRK, 852, TE, [(PX - 240, 300, 'box'), (PX + 260, 700, 'pin')], [(0, 1, 160)], orbits=[(PX, 520, 900, 300, -6)],
    seed=47, op=75)
hud(TRK, 824, 836, [(KX - 520, 230, 'pin'), (KX + 520, 800, 'box')], [(0, 1, -120)], seed=53, op=70)
tg = []
for y_ in range(-400, 1500, 90):
    for x_ in range(-800, 6400, 90):
        tg += [M(x_, y_), Ln(x_ + 0.01, y_)]
b.shape('Track dot grid (world)', TRK, TA, TE, tg, stroke=([1, 1, 1, 0.08], 4, []))
b.rect('Track ground', TRK, TA, TE, (8800, 3000), hexc('#050806'), pos=(2800, 520))
# the line wraps into the clock face (screen space, 866-870)
WR = b.group('ECG wraps into the clock ring', S11, 865, 871)
for sig, op in [(None, 100), (10, 90)]:
    c_ = b.shape('ring' + (' glow' if sig else ''), WR, 865, 871, None, stroke=(hexc('#46FF8C'), 5, []), opacity=op,
                 ellipse=((960, 540), (720, 720)), trim=(0, 0, 0))
    b.keys(c_, 'trimEnd', fnp(865, 870, lambda t: 100 * (1 - (1 - t) ** 2)), 'wr')
    if sig:
        b.blur(c_, sig)
        b.screen(c_)
# clock tunnel (ref_pacing 0:57)
CLK = b.group('Clock tunnel: Roman numeral rings zoom in, hands spin', S11, 870, 890, pos=(960, 540), anchor=(960, 540))
b.keys_xy(CLK, 'scale', [(870, (70, 70), 'accel'), (889, (210, 210), 'accel')], 'clk')
b.keys(CLK, 'rotation', [(870, -8, 'glide'), (889, 22, 'glide')], 'clr')
b.motion_blur(CLK)
ROMAN = ['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']
for hand, ln, wdt, turns in [('hour', 170, 10, 0.6), ('minute', 250, 6, 2.2)]:
    hg = b.group(f'{hand} hand', CLK, 870, 890, pos=(960, 540), anchor=(960, 540))
    b.rect(hand, hg, 870, 890, (wdt, ln), [1, 1, 1, 0.9], pos=(960, 540 - ln / 2), radius=wdt / 2)
    b.keys(hg, 'rotation', [(870, 0, 'glide'), (889, 360 * turns, 'glide')], 'hand')
b.rect('hub', CLK, 870, 890, (22, 22), [1, 1, 1, 1], pos=(960, 540), radius=11)
for ring, (rad, size, op) in enumerate([(300, 44, 80), (520, 64, 55), (820, 96, 35)]):
    st = Style(NEWS_FAMILY, 'Regular', size, 400, 36, 0, '#FFFFFF')
    for k, rn in enumerate(ROMAN):
        th = math.radians(k * 30 - 90 + ring * 15)
        x, y = 960 + rad * math.cos(th), 540 + rad * math.sin(th)
        tx, tb = centred(st, rn, x, y)
        b.text(f'ring {ring + 1} · {rn}', CLK, 870, 890, rn, st, (tx, tb), opacity=op,
               rot=0)
    b.rect(f'ring {ring + 1} circle', CLK, 870, 890, (2 * rad + 120, 2 * rad + 120), [1, 1, 1, 0], pos=(960, 540),
           radius=rad + 60, fill=False, stroke=([1, 1, 1, op / 400], 2))
b.rect('Warm glow', S11, 870, 890, (1600, 1600), [1, 0.55, 0.2, 0], pos=(960, 540),
       gradient=grad_radial((1600, 1600), [1, 0.55, 0.2, 0.22], [1, 0.55, 0.2, 0.0]))
ground(S11, 870, 890, hexc('#060505'), 'Black')

# ================================================================== S12 · 890-987
S12 = scene('S12 · Payoff: grads, both logos lock together over the team, the campus map keeps lighting, Lawn at night',
            890, END)
cap('127:The *128:distribution', 890, 908, flick=True)
cap('129:Wispr 130:is 131:buying 132:today', 908, 938, y=880, shadow=True)
cap('133:will 134:keep 135:paying 136:off', 938, 963, y=930, shadow=True)
LS = Style(NEWS_FAMILY, 'Regular', 120, 400, 72, -10, '#FFFFFF')
toks = parse3('137:for 138:years 139:to 140:come.')
sl = layout([(i, t, False) for i, fr, t, _, _ in toks], 540, LS, LS)
LGS = b.group('Large serif · for years to come.', TYPE, 963, END)
for (i, fr, t, _, _), (x_, bs_, st_, w_) in zip(toks, sl):
    Gw, lids, effs = glow_copies(LGS, fr, END, text_maker(fr, END, t, LS, (x_, bs_)), GLOW_TIGHT, 40, t, 85, 40)
    b.keys(Gw, 'opacity', [(fr, 45, 'glide'), (fr + 3, 100, 'glide')], 'ls')
    eid = b.blur(Gw, 3)
    b.effect_keys(Gw, eid, 'blurriness', [(fr, blur_b(3), 'glide'), (fr + 3, 0.0, 'glide')])
hud(HUDL, 891, 907, [(640, 420, 'box'), (1180, 470, 'box'), (1520, 760, 'pin')], [(0, 1, -50), (1, 2, 60)], seed=59,
    drift=(-14, 0), op=80)
# note #12: the two logos fly in big in 3D, lock together with a flash and a halo ring, HUD tracks the team, push
LGO = b.group('Logos lock together above the Wispr team (ref_pacing 0:44, 3D fly-in)', TYPE, 908, 938, pos=(960, 300),
              anchor=(960, 300))
b.keys_xy(LGO, 'scale', [(917, (100, 100), 'snap'), (918, (108, 108), 'snap'), (921, (100, 100), 'snap'),
                         (938, (106, 106), 'breath')], 'lgo')
wg = wispr_bars(LGO, 908, 938, 240, (730, 300), name='Wispr symbol (white, glow) flies in from the left', glow=14)
b.keys(wg, 'positionX', fnp(908, 916, lambda t: lerp(-500, 730, io_back(t, 1.0))) + [(917, 748, 'snap'), (920, 730, 'snap')], 'wgx')
b.keys(wg, 'rotationY', [(908, 80, 'snapOut'), (916, 0, 'snapOut')], 'wgr')
b.keys_xy(wg, 'scale', [(908, (190, 190), 'snapOut'), (916, (100, 100), 'snapOut')], 'wgs')
b.motion_blur(wg)
dg = doorlist_icon(LGO, 909, 938, 270, (1190, 300), name='Doorlist icon flies in from the right')
b.keys(dg, 'positionX', fnp(909, 916, lambda t: lerp(2400, 1190, io_back(t, 1.0))) + [(917, 1172, 'snap'), (920, 1190, 'snap')], 'dgx')
b.keys(dg, 'rotationY', [(909, -80, 'snapOut'), (916, 0, 'snapOut')], 'dgr')
b.keys_xy(dg, 'scale', [(909, (190, 190), 'snapOut'), (916, (100, 100), 'snapOut')], 'dgs')
b.motion_blur(dg)
XS = Style(INTER_FAMILY, 'Medium', 120, 400, 32, 0, '#FFFFFF')
xx, xb = centred(XS, '×', 960, 300)
xg = b.group('"×" between the logos', LGO, 917, 938, pos=(960, 300), anchor=(960, 300))
glow_copies(xg, 917, 938, text_maker(917, 938, '×', XS, (xx, xb)), 10, None, '×')
pop_in(xg, 917, 40, 4)
for k, (d0, d1, w0) in enumerate([(917, 928, 4), (919, 932, 2.5)]):
    hr = b.shape(f'Halo ring {k + 1}', LGO, d0, d1, None, stroke=([1, 1, 1, 1], w0, []),
                 ellipse=((960, 300), (820, 420)), pos=(960, 300), anchor=(960, 300))
    b.keys_xy(hr, 'scale', [(d0, (70, 70), 'snapOut'), (d1, (190, 190), 'snapOut')], 'hr')
    b.keys(hr, 'opacity', [(d0, 100, 'glide'), (d1, 0, 'glide')], 'hro')
flash(917, 40)
hud(HUDL, 919, 938, [(905, 425, 'box'), (1250, 470, 'box'), (1448, 452, 'box'), (1632, 480, 'pin')],
    [(0, 1, -40), (1, 2, 40), (2, 3, -40)], seed=61, op=85, drift=(14, -10))
mosaic(S12, 908, 909, 40, 'Mosaic 40 px · frame 908')
mosaic(S12, 909, 910, 20, 'Mosaic 20 px · frame 909')
# note #13: drones replaced by the US campus map callback: campuses keep lighting, arcs fan out from UVA
MP = b.group('US campus map callback: campuses keep lighting, arcs fan out from UVA', S12, 938, 963, pos=(960, 540),
             anchor=(1100, 520))
b.keys_xy(MP, 'scale', [(938, (100, 100), 'glide'), (963, (112, 112), 'glide')], 'mpz')
b.keys(MP, 'positionX', [(938, 1100, 'glide'), (963, 1060, 'glide')], 'mpx')
b.keys(MP, 'rotation', [(938, -1.5, 'glide'), (963, 1.0, 'glide')], 'mpr')
UVA = (1407, 502)
camp = [p for batch in MAP['campus_batches'] for p in batch]
rr2 = random.Random(5)
targets = rr2.sample(camp, 14)
for k, (tx, ty) in enumerate(targets):
    f = 939 + k
    mx, my = (UVA[0] + tx) / 2, (UVA[1] + ty) / 2 - 0.35 * math.hypot(tx - UVA[0], ty - UVA[1])
    arc = b.shape(f'arc {k + 1} UVA -> campus', MP, f, 963, [M(*UVA), Cu((lerp(UVA[0], mx, 0.7), lerp(UVA[1], my, 0.7)),
                                                                         (lerp(tx, mx, 0.7), lerp(ty, my, 0.7)), (tx, ty))],
                  stroke=(hexc(LILAC, 0.85), 3, [0.01, 10]), trim=(0, 0, 0))
    b.keys(arc, 'trimEnd', [(f, 0, 'glide'), (min(f + 6, 962), 100, 'glide')], 'arc')
    b.keys(arc, 'strokeDashOffset', [(f, 0, 'linear'), (963, -60, 'linear')], 'arcd')
    Gp = b.group(f'campus ping {k + 1}', MP, min(f + 5, 961), 963, pos=(tx, ty), anchor=(tx, ty))
    pr = b.shape('ping ring', Gp, min(f + 5, 961), 963, None, stroke=([1, 1, 1, 1], 2, []), ellipse=((tx, ty), (30, 30)),
                 pos=(tx, ty), anchor=(tx, ty))
    b.keys_xy(pr, 'scale', [(min(f + 5, 961), (30, 30), 'snapOut'), (963, (160, 160), 'snapOut')], 'pr')
    b.keys(pr, 'opacity', [(min(f + 5, 961), 100, 'glide'), (963, 0, 'glide')], 'pro')
UG = b.group('UVA source node', MP, 938, 963, pos=UVA, anchor=UVA)
for sig, op in [(None, 100), (14, 100), (40, 80)]:
    r = b.rect('uva' + (f' glow {sig}px' if sig else ''), UG, 938, 963, (22, 22), [1, 1, 1, 1], pos=UVA, radius=11, opacity=op)
    if sig:
        b.blur(r, sig)
        b.screen(r)
pop_in(UG, 938, 300, 5)
us_map(MP, 938, 963, 938, per=1, col=(1, 1, 1, 1), grid_op=0.16)
b.rect('Lilac glow', MP, 938, 963, (1800, 1200), hexc(LILAC, 0.0), pos=(1100, 540),
       gradient=grad_radial((1800, 1200), hexc(LILAC, 0.16), hexc(LILAC, 0.0)))
ground(S12, 938, 963, [0, 0, 0, 1], 'Black')
s = clip('lawn_night', S12, 963, END, look=dict(dim=0.35))
push(s, 963, END, 100, 107)
s = clip('team2', S12, 908, 938, look=dict(dim=0.5))
b.keys_xy(s, 'scale', [(908, (100, 100), 'glide'), (938, (112, 112), 'glide')], 'tm2')
b.keys(s, 'rotation', [(908, -1.2, 'glide'), (938, 1.0, 'glide')], 'tm2r')
s = clip('grads', S12, 890, 908, look=dict(dim=0.35))
push(s, 890, 908, 100, 105)

# ================================================================== audio: VO + master chain
A.append({"type": "createFxAudioLayer", "compositionId": C, "layerId": 5, "name": "VO · VO_processed.wav",
          "activeRange": {"start": 0, "duration": 39492}, "sourceRange": {"start": 0, "duration": 39492},
          "sourceIntrinsicDuration": 39492, "volume": 1.0, "source": {"assetId": "vo"}})
asset('vo', 'audio', ROOT + '/source/vo/VO_processed.wav')
A.append({"type": "addFxMixerEffect", "compositionId": C, "effect": {"id": 1, "enabled": True, "effect": {
    "type": "compressor", "thresholdDb": -26.0, "ratio": 2.5, "attackMs": 8.0, "releaseMs": 120.0, "kneeDb": 6.0,
    "makeupDb": 0.0, "detection": "rms"}}})
A.append({"type": "addFxMixerEffect", "compositionId": C, "effect": {"id": 2, "enabled": True, "effect": {
    "type": "limiter", "ceilingDb": -1.5, "inputDb": 9.5, "lookaheadMs": 5.0, "releaseMs": 80.0, "truePeak": True,
    "stereoLink": 1.0}}})

bad = [(n1, n2) for i, (p1, y1, s1, c1, n1) in enumerate(LINES) for (p2, y2, s2, c2, n2) in LINES[i + 1:]
       if p1 == p2 and abs(y1 - y2) < 60 and max(s1, s2) < min(c1, c2)]
for x in bad:
    print('CAPTION OVERLAP', x)
assert not bad
json.dump(A, open(OUT + '/actions.json', 'w'))
json.dump(ASSETS, open(OUT + '/assets.json', 'w'), indent=1)
json.dump({str(k): v for k, v in b.blend_patch.items()}, open(OUT + '/blend.json', 'w'))
print('actions', len(A), 'layers', b._id - 100, 'assets', len(ASSETS), 'screen layers', len(b.blend_patch))
