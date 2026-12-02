"""v3 of the Wispr Flow x Doorlist reel: the Frame.io review rebuild.

Every caption copies ref_type (centred Newsreader with a soft white halo; each word appears in place,
grey and blurred, and sharpens to white over 3 frames; emphasis words flash a glowing pill; some line
starts flicker in letter by letter; bloom words fill the frame, then land in their slot). The hook copies
ref_pacing 0:00-0:02 frame for frame, the Doorlist reveal copies ref_type 0:00.5-0:01.3, and every
other screen is a ref concept (card shrink and split, pinwheel, dot-matrix word, barrel card, editorial
cascade, growth chart, node diagram, logo card, clock tunnel, letterbox bars, negative frames).

Inputs: .tesseract-work/timeline.json (VO word frames), selects/v3_clips.json (clips3.py),
build/map.json (US campus map, kept from v2). Output: build/actions.json, assets.json, blend.json
(run make.py next). All times are composition frames at 25 fps.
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


# =================================================================== root layers
A.append({"type": "updateFxComposition", "compositionId": C, "startTimeMs": 0, "durationMs": ms(END)})
A.append({"type": "setFxCompositionMotionBlur", "compositionId": C,
          "settings": {"enabled": True, "shutterAngle": 180.0, "shutterPhase": -90.0, "samplesPerFrame": 16.0,
                       "adaptiveSampleLimit": 128.0}})

LOGO = b.group('LOGO · no logo file was supplied: drop it in here (top-left x 56, y 48, 60 px tall)', None, 0, END)
b.rect('Logo slot (transparent placeholder)', LOGO, 0, END, (120, 88), [1, 1, 1, 0], pos=(100, 80))

FLASH = b.group('White flash frames and hook glitch blocks', None, 0, END)
for f in (327, 889):
    b.rect(f'White flash · frame {f}', FLASH, f, f + 1, (W, H), [1, 1, 1, 1], pos=(960, 540))
# ref_pacing 0:00-0:01: white glitch blocks stepping round a 3 x 3 grid, 2 frames each
for (f0, x0, x1, y0, y1) in [(3, 420, 1440, 0, 330), (6, 1340, 1920, 0, 330), (9, 0, 590, 330, 700),
                             (12, 600, 1270, 330, 720), (15, 1270, 1920, 345, 725), (18, 0, 710, 700, 1080),
                             (21, 640, 1270, 710, 1080), (24, 1270, 1920, 710, 1080)]:
    r = b.rect(f'Hook glitch block · frames {f0}-{f0 + 1}', FLASH, f0, f0 + 2, (x1 - x0, y1 - y0), [1, 1, 1, 0.93],
               pos=((x0 + x1) / 2, (y0 + y1) / 2))
    b.blur(r, 2)

# film finish: grain + vignette; vignette eases to 40% on light grounds
LIGHT = [(28, 41), (101, 115), (327, 390), (553, 620), (643, 704), (801, 823)]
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
for k, (a, e) in enumerate([(88, 90), (158, 160), (209, 211), (305, 307), (467, 469), (522, 524), (778, 780),
                            (936, 938), (961, 963)]):
    glitch(None, a, e, 37 * k + 11, slices=4 + k % 4)
for f in (196, 642, 800, 869):
    invert(None, f, f + 1, name=f'Negative flash frame · {f}')

TYPE = b.group('Type (captions)', None, 0, END)
VIS = b.group('Scenes', None, 0, END)


def scene(name, a, e):
    return b.group(name, VIS, a, e)


# ================================================================== S1 · HOOK 0-89 (ref_pacing 0:00-0:03.5)
# "Wispr Flow just acquired a college app that students use to get into parties."
S1 = scene('S1 · Hook (ref_pacing 0:00-0:02 copied frame for frame)', 0, 90)
TITLE = Style(INTER_FAMILY, 'Bold', 120, 700, 32, -35, '#FFFFFF')
SUB = Style(INTER_FAMILY, 'Bold', 40, 700, 32, -25, '#FFFFFF')
SUBW = [('just', 17), ('acquired', 22), ('a', 31), ('college', 33), ('app', 44)]


def title_set(a, e, color='#FFFFFF', opacity=100, sub=True, that=False, name=None, mask_keys=None, inverted=False):
    G = b.group(name or f'Hook title · {color} {opacity}% · frames {a}-{e - 1}', TYPE, a, e, opacity=opacity)
    if mask_keys is not None:
        m = b.rect('Card-shaped mask (follows the shrinking card)', G, a, e, (W, H), [1, 1, 1, 1], pos=(960, 540))
        b.keys_xy(m, 'scale', mask_keys, 'tm')
        b.mask(G, m, inverted=inverted)
    st, ss = TITLE.with_(color=color), SUB.with_(color=color)
    for txt, f, pos in [('Wispr', 2, (172, 405)), ('Flow', 9, (188, 505))]:
        if max(f, a) < e:
            lid = b.text(txt, G, max(f, a), e, txt, st, pos)
            if color == '#FFFFFF':
                b.effect(lid, {"type": "dropShadow", "enabled": True, "blendMode": "normal", "blurRadius": 16,
                               "color": [0, 0, 0, 0.25], "offset": [0, 2], "spreadRadius": 0})
    if sub:
        x = 188
        for t, f in SUBW:
            if max(f, a) < e:
                b.text(t, G, max(f, a), e, t, ss, (x, 560))
            x += ss.advance(t + ' ')
    if that:
        b.text('that', G, a, e, 'that', ss, (188, 560))
    return G


CARD_KEYS = [(30, (87, 87), 'snapOut'), (38, (56, 56), 'snapOut')]
title_set(0, 28)
title_set(28, 30, opacity=30, name='Hook title · ghost in the white flash')
title_set(30, 39, color=BLUE, mask_keys=CARD_KEYS, name='Hook title · Doorlist blue where it sits on the card')
title_set(30, 39, color='#000000', mask_keys=CARD_KEYS, inverted=True, name='Hook title · black off the card')
title_set(39, 40, name='Hook title · white on the black panel')
title_set(40, 41, opacity=40, name='Hook title · ghost on the negative frame')
title_set(41, 49)
title_set(49, 53, sub=False, that=True, name='Hook title · "that"')

# dot-matrix "students" (ref_pacing 0:01.9-0:02.5 "of OpenAI"): scrambles under the title, then dotted
# outline letters, then solid white Inter
ST_DOT = Style(INTER_FAMILY, 'Bold', 190, 700, 32, -30, '#FFFFFF')
d1 = b.group('Dot-matrix "students" · scramble', TYPE, 47, 53)
dots_fx(d1, 11, 3.6, 0, 7, [(47, 2.2, 'glide'), (53, 0.8, 'glide')], [(47, 0.62, 'glide'), (53, 0.3, 'glide')])
b.text('students (dot source)', d1, 47, 53, 'students', ST_DOT, (150, 790))
d2 = b.group('Dot-matrix "students" · dotted outline', TYPE, 53, 60)
dots_fx(d2, 9, 3.0, 1, 9, [(53, 0.4, 'glide'), (58, 0.0, 'glide')], [(53, 0.2, 'glide'), (58, 0.0, 'glide')])
b.text('students (dot source)', d2, 53, 60, 'students', ST_DOT, (150, 700))
sol = b.text('students', TYPE, 60, 64, 'students', ST_DOT, (150, 700))
halo(sol, ST_DOT)

cap('9@64:use 10:to 11:get 12:into !13:parties', 64, 90)

# visuals, top to bottom
invert(S1, 41, 42, 0.667, 1.0, name='Negative strip x 0.67-1 (frame 41, the wipe lands)')
invert(S1, 40, 41, 0.333, 0.667, name='Negative strip x 0.33-0.67 (frame 40)')
letterbox(S1, 54, 90, 100, slide=(54, 60))
G = b.group('Frame 39 · black panel + Doorlist-blue bar', S1, 39, 40)
b.rect('Blue bar', G, 39, 40, (193, 595), hexc(BLUE), pos=(537, 527))
b.rect('Black panel x 0-614', G, 39, 40, (614, H), [0, 0, 0, 1], pos=(307, 540))
G = b.group('Frames 28-29 · white flash (oval)', S1, 28, 30)
grey_ground(G, 28, 30, 'Flash ground')
mk1 = b.rect('mosaic mask · person', S1, 6, 15, (1000, 840), [1, 1, 1, 1], pos=(1068, 660))
mk2 = b.rect('mosaic mask · body', S1, 15, 20, (1000, 380), [1, 1, 1, 1], pos=(1068, 890))
mk3 = b.rect('mosaic mask · lower left body', S1, 20, 24, (460, 330), [1, 1, 1, 1], pos=(830, 915))
mosaic(S1, 0, 6, 40, 'Mosaic 40 px · whole frame (frames 0-5)')
mosaic(S1, 6, 15, 26, 'Mosaic 26 px · person (frames 6-14)', mk1)
mosaic(S1, 15, 20, 20, 'Mosaic 20 px · body (frames 15-19)', mk2)
mosaic(S1, 20, 24, 14, 'Mosaic 14 px · lower body (frames 20-23)', mk3)
H1 = b.group('Hook card · Tanay cutout + Wispr symbol on lilac (zooms out, then shrinks to a card)', S1, 0, 41,
             pos=(960, 540), anchor=(960, 540))
b.keys_xy(H1, 'scale', [(0, (175, 175), 'snapOut'), (5, (100, 100), 'snapOut'), (29, (100, 100), 'snapOut')] + CARD_KEYS,
          'h1')
b.motion_blur(H1)
for k in range(41):
    aid = asset(f'img-h{k + 1:03d}', 'image', ROOT + f'/source/cutouts/hook_frames/h{k + 1:03d}.png')
    b.image(f'Tanay cutout · B34 354.6s + {k} f', H1, k, k + 1, aid, (0, 0, W, H))
wispr_bars(H1, 0, 41, 760, (1080, 380), name='Wispr symbol, giant, white (behind Tanay)')
vignette_ground(H1, 0, 41, hexc('#B98DF2'), hexc('#5A3494'), 'Wispr lilac ground with oval vignette')
grey_ground(S1, 30, 41)
clip('party_lights', S1, 64, 90)
s = clip('party_cheer', S1, 41, 64, look=dict(dim=0.38))
push(s, 41, 64, 100, 106)

# ================================================================== S2 · "It's called Doorlist." 90-114
# ref_type 0:00.5-0:01.3: line-art box under the caption -> glowing slab opens -> screen in a dark box
# -> light blue-grey ground, the device rises out of the box, pill flare where the name lands.
S2 = scene('S2 · Doorlist reveal (ref_type 0:00.5-0:01.3 laptop reveal, as a phone)', 90, 115)
cap("14:It's 15:called", 90, 101, y=470, flick=True)
LEFT = cap("14@101:It's 15@101:called", 101, 115, x_left=250, y=560, drift=-8, shadow=True, name="Caption · It's called (ghost, left)")
b.keys(LEFT[0], 'opacity', [(101, 60, 'glide'), (115, 60, 'glide')], 'gh')
st_r = CAP.with_(size=66)
pill(TYPE, 103, 1330, 560 + st_r.cap() / 2, st_r, st_r.advance('Doorlist'), 106, 'Pill flare · Doorlist (right)')
bloom_land = b.group('Doorlist · lands with hard glow', TYPE, 104, 106)
for sig, op in [(None, 100), (10, 100), (28, 90)]:
    g = b.text('Doorlist' + (f' · glow {sig}px' if sig else ''), bloom_land, 104, 106, 'Doorlist', st_r,
               (1330, 560 + st_r.cap() / 2), opacity=op)
    if sig:
        b.blur(g, sig)
        b.screen(g)
wd = word(TYPE, 106, 115, 'Doorlist', st_r, (1330, 560 + st_r.cap() / 2), entry=False, shadow=True)

# glitch shapes over the caption (ref r0-1)
G = b.group('Glitch shapes over the caption (frames 90-91)', S2, 90, 92)
b.rect('white pill', G, 90, 92, (330, 46), [1, 1, 1, 1], pos=(925, 455), radius=23)
b.shape('white wedge', G, 90, 92, [{"type": "moveTo", "x": 900, "y": 495}, {"type": "lineTo", "x": 1020, "y": 495},
                                    {"type": "lineTo", "x": 960, "y": 530}, {"type": "close"}], fill=[1, 1, 1, 1])
for x in (760, 1160):
    b.rect('ring', G, 90, 92, (34, 14), [1, 1, 1, 0], pos=(x, 500), radius=7, fill=False, stroke=([1, 1, 1, 1], 4))


def trap(wt, wb, h, cy=735, parts=('top', 'left', 'right', 'bottom')):
    """Line-art device lying flat (perspective trapezoid), drawn as open strokes."""
    tl, tr = (960 - wt / 2, cy - h / 2), (960 + wt / 2, cy - h / 2)
    bl, br = (960 - wb / 2, cy + h / 2), (960 + wb / 2, cy + h / 2)
    segs = {'top': (tl, tr), 'left': (tl, bl), 'right': (tr, br), 'bottom': (bl, br),
            'top_l': (tl, (tl[0] + wt * 0.3, tl[1])), 'top_r': ((tr[0] - wt * 0.3, tr[1]), tr),
            'left2': ((tl[0] + 26, tl[1]), (bl[0] + 40, bl[1])), 'right2': ((tr[0] - 26, tr[1]), (br[0] - 40, br[1]))}
    cmds = []
    for p in parts:
        (x0, y0), (x1, y1) = segs[p]
        cmds += [{"type": "moveTo", "x": x0, "y": y0}, {"type": "lineTo", "x": x1, "y": y1}]
    return cmds


LA = b.group('Line-art phone under the caption (flickers, widens, sides spread)', S2, 93, 98)
for f, (wt, wb, h, parts) in zip(range(93, 98), [
        (60, 74, 42, ('top', 'left', 'right')), (120, 140, 46, ('top', 'left', 'right')),
        (150, 180, 50, ('top_l', 'top_r', 'left', 'right')), (190, 250, 52, ('top_l', 'left', 'right', 'right2')),
        (250, 340, 56, ('left', 'left2', 'right', 'right2'))]):
    for sig, op in [(None, 100), (8, 80)]:
        s = b.shape(f'frame {f}' + (' · glow' if sig else ''), LA, f, f + 1, trap(wt, wb, h, parts=parts),
                    stroke=([1, 1, 1, 1], 6, []), opacity=op)
        if sig:
            b.blur(s, sig)
            b.screen(s)
SL = b.group('Glowing slab: the phone tilts up from flat (frames 98-100)', S2, 98, 101)
for sig, op in [(None, 100), (10, 100), (36, 90)]:
    r = b.rect('slab' + (f' · glow {sig}px' if sig else ''), SL, 98, 101, (360, 150), hexc('#3D86FF'),
               pos=(960, 742), anchor=(180, 150), radius=18, opacity=op)
    b.keys(r, 'scaleY', [(98, 10, 'snapOut'), (100, 48, 'snapOut')], 'slab')
    if sig:
        b.blur(r, sig)
        b.screen(r)
fl = b.rect('slab floor glow', SL, 98, 101, (620, 40), hexc('#1E5BFF', 0.8), pos=(960, 752))
b.blur(fl, 16)
b.screen(fl)

asset('img-c05', 'image', ROOT + '/source/cutouts/C05_screen_B43.png')
PH = b.group('Doorlist phone (B43 home screen) · rises out of the box', S2, 101, 115, pos=(960, 560), anchor=(960, 560))
b.keys(PH, 'positionY', [(102, 560, 'settle'), (108, 470, 'settle'), (115, 458, 'glide')], 'ph')
b.keys(PH, 'rotationY', [(101, -16, 'glide'), (115, -9, 'glide')], 'phr')
b.keys(PH, 'rotationX', [(101, 10, 'glide'), (115, 5, 'glide')], 'phx')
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
shd = b.rect('floor shadow', S2, 102, 115, (520, 60), [0, 0, 0, 0.45], pos=(960, 900))
b.blur(shd, 22)
b.keys_xy(shd, 'scale', [(102, (40, 40), 'glide'), (108, (100, 100), 'glide')], 'shd')
b.keys(shd, 'opacity', [(102, 0, 'glide'), (107, 100, 'glide')], 'shdo')
box = b.rect('Box behind the phone (dark, then Doorlist blue, fades)', S2, 101, 108, (760, 640), hexc('#0B1230'),
             pos=(960, 600))
b.keys(box, 'opacity', [(103, 100, 'glide'), (108, 0, 'glide')], 'box')
box2 = b.rect('Box tint · Doorlist blue', S2, 102, 108, (760, 640), hexc(BLUE, 0.85), pos=(960, 600))
b.keys(box2, 'opacity', [(102, 0, 'glide'), (104, 100, 'glide'), (108, 0, 'glide')], 'box2')
lt = b.rect('Light blue-grey ground #B4BFDA', S2, 102, 115, (2400, 2400), hexc('#C4CEE6'), pos=(960, 540),
            scale=(100, 56), gradient=grad_radial((2400, 2400), hexc('#A9B6D8'), hexc('#6F7FAE')))
b.keys(lt, 'opacity', [(102, 0, 'glide'), (106, 100, 'glide')], 'lt')
vignette_ground(S2, 101, 106, hexc('#0D3BB8'), hexc('#020615'), 'Deep blue glow ground')
ground(S2, 90, 101, [0, 0, 0, 1], 'Black')

# ================================================================== S3 · 115-210
# "It started at the University of Virginia, swapping party wristbands for QR codes."
S3 = scene('S3 · UVA, wristbands -> QR codes', 115, 211)
cap('17:It 18:started 19:at 20:the 21:University', 115, 144, flick=True)
cap('22:of !23:Virginia,', 144, 160)
cap('24:swapping 25:party *26:wristbands', 160, 189, y=230)
cap('27:for 28:QR 29:codes.', 189, 211, y=230)

# 196-210: cards rise from below, one by one (note 4)
CR = b.group('Cards rise from below the frame, one by one (B11 scan, B11 valid, B40)', S3, 197, 211)
asset('img-b40', 'image', ROOT + '/source/broll/B40.jpg')
gR = card(CR, 203, 211, (330, 587), (1400, 650),
          lambda G, box, pos: still('B40 · Replace Wristbands & run the door', G, 203, 211, 'img-b40', (600, 1298), box,
                                    pos, focus=(300, 533)), name='Right card · B40 app screen')
rise(gR, 203, (1400, 650))
gL = card(CR, 200, 211, (330, 587), (520, 650),
          lambda G, box, pos: clip('scan_valid', G, 200, 211, box=box, pos=pos, look=dict(dim=0.05)),
          name='Left card · B11 VALID')
rise(gL, 200, (520, 650))
gC = card(CR, 197, 211, (400, 711), (960, 640),
          lambda G, box, pos: clip('scan_qr', G, 197, 211, box=box, pos=pos, look=dict(dim=0.05)),
          name='Centre card · B11 QR scan')
rise(gC, 197, (960, 640))
b.rect('Doorlist-blue glow', CR, 197, 211, (1600, 1000), hexc(BLUE, 0.0), pos=(960, 620),
       gradient=grad_radial((1600, 1000), hexc(BLUE, 0.38), hexc(BLUE, 0.0)))
ground(CR, 197, 211, hexc('#05070D'), 'Near-black')

# 160-196: party wristbands sweep in, pixelate and turn into a QR code
WB = b.group('Wristbands -> QR code (motion graphic)', S3, 160, 197)
for f, px in [(185, 12), (186, 24), (187, 40), (188, 64), (189, 64), (190, 40), (191, 24), (192, 12), (193, 6)]:
    mosaic(WB, f, f + 1, px, f'Mosaic {px} px · frame {f}')
QR = b.group('QR code card (encodes "DOORLIST")', WB, 189, 197, pos=(960, 600), anchor=(960, 600))
asset('img-qr', 'image', ROOT + '/source/cutouts/qr_doorlist.png')
still('QR code', QR, 189, 197, 'img-qr', (500, 500), (430, 430), (960, 600))
b.rect('QR card', QR, 189, 197, (520, 520), [1, 1, 1, 1], pos=(960, 600), radius=34)
qg = b.rect('QR card glow', QR, 189, 197, (520, 520), [1, 1, 1, 1], pos=(960, 600), radius=34, opacity=60)
b.blur(qg, 40)
b.screen(qg)
b.keys_xy(QR, 'scale', [(189, (100, 100), 'glide'), (197, (104, 104), 'glide')], 'qr')
BANDS = b.group('Wristbands', WB, 160, 189)


def band(parent, a, color, tab, ink, y, rot, from_x, name):
    G = b.group(name, parent, a, 189, pos=(960, y), anchor=(960, y), rot=rot)
    b.keys(G, 'positionX', [(a, from_x, 'snapOut'), (a + 6, 960, 'snapOut'), (189, 960 - 40 * (1 if from_x > 960 else -1), 'glide')], 'bd')
    b.motion_blur(G)
    t = Style(INTER_FAMILY, 'Bold', 54, 800, 32, 40, ink)
    txt = 'PARTY  ·  ADMIT ONE  ·  PARTY  ·  ADMIT ONE'
    b.text('print', G, a, 189, txt, t, (1500 - t.advance(txt), y + 20))
    for k in range(3):
        b.rect(f'snap {k + 1}', G, a, 189, (22, 22), [1, 1, 1, 0.85], pos=(1610 + k * 40, y), radius=11)
    b.rect('gloss', G, a, 189, (1560, 40), [1, 1, 1, 0.16], pos=(960, y - 40), radius=20)
    b.rect('tab', G, a, 189, (210, 130), hexc(tab), pos=(1650, y), radius=22)
    b.rect('band', G, a, 189, (1640, 130), hexc(color), pos=(960, y), radius=26)
    sh = b.rect('shadow', G, a, 189, (1640, 130), [0, 0, 0, 0.5], pos=(960, y + 26), radius=26)
    b.blur(sh, 20)
    return G


band(BANDS, 178, '#21D4FD', '#0FA3C7', '#06212B', 760, -3, 2900, 'Wristband 3 · cyan ("wristbands")')
band(BANDS, 171, '#C6FF3D', '#9BD11E', '#1B2600', 680, 7, -1000, 'Wristband 2 · lime ("party")')
band(BANDS, 160, '#FF2E88', '#D11C6B', '#2A0013', 600, -9, 2900, 'Wristband 1 · hot pink')
bg = clip('party_hands', WB, 160, 189, look=dict(dim=0.62), name='party_hands · B03 104.6s (blurred party behind)')
b.blur(bg, 26)
ground(WB, 189, 197, hexc('#05070D'), 'Near-black')
b.rect('Blue glow behind QR', WB, 189, 197, (1400, 1000), hexc(BLUE, 0.0), pos=(960, 600),
       gradient=grad_radial((1400, 1000), hexc(BLUE, 0.35), hexc(BLUE, 0.0)))
# 115-159: Rotunda full-screen, then the bars slowly enter (note 23); lawn
letterbox(S3, 117, 160, 120, slide=(117, 141), curve='breath', name='Letterbox bars (slowly enter over full-screen footage)')
s = clip('lawn', S3, 144, 160)
push(s, 144, 160, 100, 104)
s = clip('rotunda', S3, 115, 144, off=0)
push(s, 115, 144, 100, 108)

# ================================================================== S4 · 211-306
# "Now it's on over four hundred campuses, with nearly three million users."
S4 = scene('S4 · Scale: montage, US map 400+, 3M+ counter', 211, 307)
cap("30:Now 31:it's 32:on 33:over", 211, 234, flick=True)
cap('37:with 38:nearly', 265, 276)
# 400+ (kept from v2)
STG = b.group('Big stat · 400+ campuses', TYPE, 234, 264)
big_word(STG, '400+', STAT_NUM, (960, 500), 234, 264, collapse=260, drift=(-24, 0))
lab = stat_label(STG, 'campuses', 249, 690, 264)
b.keys(lab, 'opacity', [(260, 100, 'accel'), (264, 0, 'accel')], 'labc')
# 3M+ counter (note 9), ref_type "9M Monthly Active"
vals = []
for f in range(276, 290):
    t = (f - 276) / 13
    v = 0.2 + 2.8 * ease_out(t)
    vals.append((f, f'{v:.1f}M' if f < 289 else '3M'))
CT = counter(TYPE, vals, STAT_NUM, 960, 480, 307, 'Counter · 0.2M -> 3M (users)')
x3, b3 = centred(STAT_NUM, '3M', 960, 480)
plus_x = x3 + STAT_NUM.advance('3M') + 6
PG = b.group('Counter · "+" pops', TYPE, 290, 307, pos=(plus_x + 60, 480), anchor=(plus_x + 60, 480))
glow_copies(PG, 290, 307, text_maker(290, 307, '+', STAT_NUM, (plus_x, b3)), 20, 70, '+')
pop_in(PG, 290, 150, 5)
stat_label(TYPE, 'users', 296, 720, 307)
s = clip('crowd_top', S4, 264, 307, look=dict(dim=0.55))
push(s, 264, 307, 100, 107)
# US map (kept exactly from v2 shot 13)
a, e = 234, 264
G13 = b.group('US dot map · 400 campus dots (kept from v2)', S4, a, e, pos=(960, 540), anchor=(960, 540))
push(G13, a, e, 100, 103)
pitch = MAP['pitch']
for sig, op, nm in [(None, 100, 'dots'), (14, 85, 'glow 14 px')]:
    Gd = b.group(f'Campus {nm}', G13, a, e)
    if sig:
        b.blur(Gd, sig)
        b.screen(Gd)
    for k, pts in enumerate(MAP['campus_batches']):
        f = a + 2 + k
        cmds = []
        for (x, y) in pts:
            cmds += [{"type": "moveTo", "x": x, "y": y}, {"type": "lineTo", "x": x + 0.01, "y": y}]
        d = b.shape(f'campus batch {k + 1} (frame {f})', Gd, f, e, cmds, stroke=([1, 1, 1, 1], 6, []), opacity=op)
        b.keys(d, 'strokeWidth', [(f, 0, 'snapOut'), (f + 3, 6, 'snapOut')], 'dot')
cmds = []
for (y, x0, x1) in MAP['rows']:
    for k in range(int(round((x1 - x0) / pitch)) + 1):
        x = x0 + k * pitch
        cmds += [{"type": "moveTo", "x": x, "y": y}, {"type": "lineTo", "x": x + 0.01, "y": y}]
b.shape(f'US dot grid ({len(cmds) // 2} dots, #FFFFFF 18%)', G13, a, e, cmds, stroke=([1, 1, 1, 0.18], 6, []))
ground(G13, a, e, [0, 0, 0, 1], 'Black')
# montage under the persistent caption (ref_type CEO montage)
clip('aerial3', S4, 227, 234)
clip('aerial2', S4, 219, 227)
s = clip('aerial1', S4, 211, 219)
push(s, 211, 219, 100, 103)

# ================================================================== S5 · 307-389
# "So why is a dictation company betting on a party app?"
S5 = scene('S5 · The question: beat, card shrink, card split, pinwheel', 307, 390)
beat('42:So 43:why 44:is 45:a', 307, 327)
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
grey_ground(S5, 328, 390)
G = b.group('Black beat ground + radial glow', S5, 307, 328)
b.rect('Radial glow #FFFFFF 9%', G, 307, 328, (1300, 1300), [1, 1, 1, 0], pos=(960, 540),
       gradient=grad_radial((1300, 1300), [1, 1, 1, 0.09], [1, 1, 1, 0.0]))
ground(G, 307, 328, [0, 0, 0, 1], 'Black')

# ================================================================== S6 · 390-468
# "Because the whole voice AI industry is racing to build a more accurate model."
S6 = scene('S6 · Voice-AI race: montage, server-fan bloom', 390, 469)
cap('56:voice *57:AI 58:industry', 393, 418)
cap('59:is !60:racing 61:to 62:build', 418, 441)
cap('63:a 64:more !65:accurate 66:model.', 441, 469)
s = clip('fanwall', S6, 433, 469, look=dict(dim=0.45))
push(s, 433, 469, 100, 112)
s = clip('acc', S6, 426, 433, look=dict(invert=1.0, dim=0.05, grade=0.4))
clip('wer', S6, 419, 426)
clip('gpu', S6, 413, 419, look=dict(dim=0.35))
clip('openai', S6, 406, 413, look=dict(invert=1.0, dim=0.05, grade=0.4))
clip('scribe', S6, 399, 406, focus=(960, 410), zoom=1.3)
s = clip('nova3', S6, 390, 399, off=17, focus=(960, 640), zoom=1.25)
push(s, 390, 399, 104, 108)

# ================================================================== S7 · 469-523
# "Or raising money just to keep up with Wispr."
S7 = scene('S7 · Funding: $180,000,000 counter, dot-matrix Wispr', 469, 524)
cap('67:Or 68:raising 69:money', 469, 495, y=660)
cap('70:just 71:to 72:keep 73:up 74:with', 495, 524, y=300)
NUM = Style(INTER_FAMILY, 'Bold', 150, 700, 32, -25, '#FFFFFF')
vals = []
for f in range(469, 490):
    v = 180e6 * ease_out((f - 469) / 20, 4)
    vals.append((f, '${:,}'.format(int(v // 100000 * 100000))))
counter(TYPE, vals, NUM, 960, 400, 495, 'Counter · $180,000,000 (ElevenLabs Series C)', glow=(12, 50))
LBL = Style(INTER_FAMILY, 'Medium', 34, 500, 32, 0, '#FFFFFF')
x, bs = centred(LBL, 'ElevenLabs  ·  Series C', 960, 520)
lb = b.text('ElevenLabs · Series C', TYPE, 472, 495, 'ElevenLabs  ·  Series C', LBL, (x, bs), opacity=80)
b.keys(lb, 'opacity', [(472, 0, 'glide'), (476, 80, 'glide')], 'lbo')
WD = Style(INTER_FAMILY, 'Bold', 330, 700, 32, -35, '#FFFFFF')
x, bs = centred(WD, 'Wispr', 960, 640)
w1 = b.group('Dot-matrix "Wispr" · scramble', TYPE, 497, 506)
dots_fx(w1, 13, 4.5, 0, 21, [(497, 2.2, 'glide'), (506, 0.6, 'glide')], [(497, 0.65, 'glide'), (506, 0.25, 'glide')])
b.text('Wispr (dot source)', w1, 497, 506, 'Wispr', WD, (x, bs))
w2 = b.group('Dot-matrix "Wispr" · dotted outline', TYPE, 506, 513)
dots_fx(w2, 10, 3.4, 1, 23, [(506, 0.35, 'glide'), (511, 0.0, 'glide')], [(506, 0.15, 'glide'), (511, 0.0, 'glide')])
b.text('Wispr (dot source)', w2, 506, 513, 'Wispr', WD, (x, bs))
WG = b.group('"Wispr" · solid white Inter, glow pop', TYPE, 513, 524, pos=(960, 640), anchor=(960, 640))
glow_copies(WG, 513, 524, text_maker(513, 524, 'Wispr', WD, (x, bs)), 16, 60, 'Wispr')
b.keys_xy(WG, 'scale', [(513, (108, 108), 'settle'), (518, (100, 100), 'settle'), (524, (102, 102), 'breath')], 'wg')
letterbox(S7, 503, 524, 100, slide=(503, 509))
s = clip('wispr_team', S7, 495, 524, look=dict(dim=0.55))
push(s, 495, 524, 100, 105)
s = clip('summit', S7, 469, 495, look=dict(dim=0.58))
push(s, 469, 495, 100, 106)

# ================================================================== S8 · 524-619
# "While Wispr is making the smarter move and doubling down on distribution."
S8 = scene('S8 · Smarter move: barrel card, editorial cascade', 524, 620)
cap('76:While *77:Wispr 78:is', 524, 551, flick=True)
cap('79@553:making 80:the *81:smarter 82:move', 553, 579, dark=True)
cap('83:and 84:doubling 85:down 86:on *87:distribution', 579, 620, dark=True, x_left=140, size=56, esize=70)
# white page + photo cascade (ref_type 0:54-0:56)
PGE = b.group('White editorial page · campus photo cards cascade diagonally', S8, 579, 620)
STL = [('st_crowd', 'B03'), ('st_grads', 'B49'), ('st_aerial', 'B13'), ('st_lights', 'B50'), ('st_porch', 'B03'),
       ('st_rotunda', 'B49')]
for k in reversed(range(len(STL))):
    sid, src = STL[k]
    c = CL[sid]
    aid = asset(c['asset'], 'image', c['path'])
    f = 583 + 4 * k
    px, py = 1190 + 105 * k, 190 + 140 * k
    rz = [-3, 2, -1.5, 2.5, -2, 1.5][k]
    Gp = b.group(f'Photo card {k + 1} · {src} still', PGE, f, 620, pos=(px, py), anchor=(px, py), rot=rz)
    b.keys(Gp, 'positionY', [(f, py - 90, 'snapOut'), (f + 5, py, 'settle')], 'pc')
    b.keys(Gp, 'opacity', [(f, 0, 'glide'), (f + 2, 100, 'glide')], 'pco')
    b.motion_blur(Gp)
    still(f'{sid}', Gp, f, 620, aid, (c['w'], c['h']), (420, 280), (px, py))
    b.rect('white border', Gp, f, 620, (440, 300), [1, 1, 1, 1], pos=(px, py), radius=4)
    sh = b.rect('shadow', Gp, f, 620, (440, 300), [0, 0, 0, 0.28], pos=(px, py + 18), radius=4)
    b.blur(sh, 18)
ground(PGE, 579, 620, hexc('#F4F3F1'), 'Page #F4F3F1')
# barrel card opens (ref_pacing 21.6-22.8 s), then grows into the page
def barrel(w, h, bulge):
    x0, x1, y0, y1 = 960 - w / 2, 960 + w / 2, 540 - h / 2, 540 + h / 2
    return [{"type": "moveTo", "x": x0, "y": y0},
            {"type": "cubicTo", "c1x": x0 + w * 0.3, "c1y": y0 - bulge, "c2x": x1 - w * 0.3, "c2y": y0 - bulge, "x": x1, "y": y0},
            {"type": "lineTo", "x": x1, "y": y1},
            {"type": "cubicTo", "c1x": x1 - w * 0.3, "c1y": y1 + bulge, "c2x": x0 + w * 0.3, "c2y": y1 + bulge, "x": x0, "y": y1},
            {"type": "close"}]


BC = b.group('White barrel card opens vertically', S8, 553, 583)
bar = b.shape('Barrel card', BC, 553, 583, barrel(1300, 620, 44), fill=hexc('#F4F3F1'), pos=(960, 540), anchor=(960, 540))
b.keys(bar, 'scaleY', [(553, 3, 'snapOut'), (558, 100, 'snapOut'), (579, 103, 'glide'), (583, 200, 'snapOut')], 'bcy')
b.keys(bar, 'scaleX', [(553, 100, 'glide'), (579, 102, 'glide'), (583, 160, 'snapOut')], 'bcx')
b.motion_blur(bar)
mosaic(S8, 551, 552, 40, 'Mosaic 40 px · frame 551')
invert(S8, 552, 553, name='Negative (blue) · frame 552')
b.rect('Orange tint (turns blue in the negative)', S8, 552, 553, (W, H), hexc('#FF9A3D', 0.5), pos=(960, 540))
letterbox(S8, 524, 553, 110)
s = clip('tanay_stage', S8, 524, 579, look=dict(dim=0.35))
push(s, 524, 579, 100, 108)
eb = b.blur(s, 0)                    # behind the barrel card the stage blurs out
b.effect_keys(s, eb, 'blurriness', [(552, 0.0, 'snapOut'), (553, blur_b(18), 'snapOut')])

# ================================================================== S9 · 620-779
S9 = scene('S9 · Acquisition logic: $2B, growth chart, node diagram', 620, 780)
cap("88:At 89:Wispr's 90:size", 620, 643, y=870, flick=True)
STB = b.group('Big stat · $2B valuation (TechCrunch, B30)', TYPE, 624, 643)
big_word(STB, '$2B', STAT_NUM, (960, 450), 624, 643, drift=(-20, 0))
stat_label(STB, 'valuation', 627, 680, 643)
s = clip('office', S9, 620, 643, look=dict(dim=0.6))
push(s, 620, 643, 100, 105)
# growth chart (ref_type 1:09-1:12)
cap('91:the *92:fastest 93:way 94:to', 643, 665, y=300)
cap('95:sustain 96:and 97:catalyze', 665, 692, y=300)
cap('98:your *99:growth', 692, 704, y=300)
GC = b.group('Growth chart: black card on a white page, curve draws up', S9, 643, 704)
pts = []
for k in range(41):
    t = k / 40
    pts.append((420 + 1080 * t, 840 - 400 * (t ** 2.4)))
curve = [{"type": "moveTo", "x": pts[0][0], "y": pts[0][1]}] + [{"type": "lineTo", "x": x, "y": y} for x, y in pts[1:]]
rv = b.rect('curve reveal mask', GC, 643, 704, (1140, 560), [1, 1, 1, 1], pos=(390, 580), anchor=(0, 280))
b.keys(rv, 'scaleX', [(650, 0.5, 'glide'), (697, 100, 'glide')], 'rv')
dot = b.group('Curve end dot', GC, 696, 704, pos=(1500, 440), anchor=(1500, 440))
for sig, op in [(None, 100), (12, 90)]:
    d = b.rect('dot' + (' glow' if sig else ''), dot, 696, 704, (26, 26), [1, 1, 1, 1], pos=(1500, 440), radius=13, opacity=op)
    if sig:
        b.blur(d, sig)
        b.screen(d)
pop_in(dot, 696, 40, 5)
CV = b.group('Curve', GC, 643, 704)
for sig, op in [(None, 100), (9, 85)]:
    c_ = b.shape('curve' + (' glow' if sig else ''), CV, 643, 704, curve, stroke=([1, 1, 1, 1], 6, []), opacity=op)
    if sig:
        b.blur(c_, sig)
        b.screen(c_)
b.mask(CV, rv)
gd = []
for y in (480, 580, 680, 780):
    for x in range(420, 1520, 40):
        gd += [{"type": "moveTo", "x": x, "y": y}, {"type": "lineTo", "x": x + 0.01, "y": y}]
b.shape('grid dots 12%', GC, 643, 704, gd, stroke=([1, 1, 1, 0.12], 4, []))
crd = b.rect('Black rounded card', GC, 643, 704, (1340, 780), hexc('#0B0B0D'), pos=(960, 540), radius=40)
csh = b.rect('card shadow', GC, 643, 704, (1340, 780), [0, 0, 0, 0.35], pos=(960, 570), radius=40)
b.blur(csh, 30)
ground(GC, 643, 704, hexc('#F4F3F1'), 'White page')
# node diagram (ref_type 0:16-0:19, 0:31-0:33)
cap('100:is 101:to *102:acquire 103:a 104:company', 704, 731, y=200)
cap('105:whose *106:distribution', 731, 753, y=200)
cap('*107:complements 108:your 109:product', 753, 780, y=200)
ND = b.group('Node diagram: Wispr Flow (product) -> Doorlist (distribution), then they dock', S9, 704, 780)
LB = b.group('Box · Wispr Flow', ND, 704, 780, pos=(560, 610), anchor=(560, 610))
RB = b.group('Box · Doorlist', ND, 707, 780, pos=(1360, 610), anchor=(1360, 610))
pop_in(LB, 704, 92, 6)
pop_in(RB, 707, 92, 6)
b.keys(LB, 'positionX', [(753, 560, 'snapOut'), (760, 690, 'snapOut')], 'lbx')
b.keys(RB, 'positionX', [(753, 1360, 'snapOut'), (760, 1230, 'snapOut')], 'rbx')
NAME = Style(NEWS_FAMILY, 'Regular', 50, 400, 36, 0, '#FFFFFF')
SUBL = Style(INTER_FAMILY, 'Medium', 26, 500, 32, 20, '#FFFFFF')
wispr_bars(LB, 704, 780, 70, (420, 610), name='Wispr symbol')
b.text('Wispr Flow', LB, 704, 780, 'Wispr Flow', NAME, (480, 612))
b.text('product', LB, 704, 780, 'PRODUCT', SUBL, (482, 652), opacity=55)
b.rect('border', LB, 704, 780, (440, 280), [1, 1, 1, 0], pos=(560, 610), radius=26, fill=False, stroke=([1, 1, 1, 0.3], 2))
b.rect('fill', LB, 704, 780, (440, 280), hexc('#121217'), pos=(560, 610), radius=26)
nodes = [(1250 + i * 110, 650 + j * 60) for j in range(3) for i in range(3)]
order = [0, 1, 2, 5, 4, 3, 6, 7, 8]
for k, n in enumerate(order):
    f = 736 + 2 * k
    x, y = nodes[n]
    if k:
        px_, py_ = nodes[order[k - 1]]
        ln = b.shape(f'link {k}', RB, f, 780, [{"type": "moveTo", "x": px_, "y": py_}, {"type": "lineTo", "x": x, "y": y}],
                     stroke=([1, 1, 1, 0.55], 3, []))
        b.keys(ln, 'opacity', [(f, 0, 'glide'), (f + 2, 100, 'glide')], 'ln')
    Gn = b.group(f'node {k + 1} lights', RB, f, 780, pos=(x, y), anchor=(x, y))
    for sig, op in [(None, 100), (10, 90)]:
        r = b.rect('lit' + (' glow' if sig else ''), Gn, f, 780, (18, 18), [1, 1, 1, 1], pos=(x, y), radius=9, opacity=op)
        if sig:
            b.blur(r, sig)
            b.screen(r)
    pop_in(Gn, f, 200, 4)
for n in nodes:
    b.rect('node (unlit)', RB, 707, 780, (14, 14), [1, 1, 1, 0.25], pos=n, radius=7)
doorlist_icon(RB, 707, 780, 74, (1170, 520), glow=False)
b.text('Doorlist', RB, 707, 780, 'Doorlist', NAME, (1228, 530))
b.text('distribution', RB, 707, 780, 'DISTRIBUTION', SUBL, (1230, 568), opacity=55)
b.rect('border', RB, 707, 780, (520, 380), [1, 1, 1, 0], pos=(1360, 610), radius=26, fill=False, stroke=([1, 1, 1, 0.3], 2))
b.rect('fill', RB, 707, 780, (520, 380), hexc('#121217'), pos=(1360, 610), radius=26)
DK = b.group('Dock glow pulse', ND, 759, 768, pos=(960, 610), anchor=(960, 610))
for sig, op in [(None, 100), (16, 100), (60, 80)]:
    r = b.rect('pulse' + (f' {sig}px' if sig else ''), DK, 759, 768, (8, 300), [1, 1, 1, 1], pos=(960, 610), opacity=op)
    if sig:
        b.blur(r, sig)
        b.screen(r)
b.keys(DK, 'opacity', [(760, 100, 'glide'), (768, 0, 'glide')], 'dk')
b.keys_xy(DK, 'scale', [(759, (100, 20), 'snapOut'), (762, (100, 100), 'snapOut')], 'dks')
CN = b.group('Connector: packets travel Wispr Flow -> Doorlist on "acquire"', ND, 704, 753)
cd = []
for x in range(800, 1100, 22):
    cd += [{"type": "moveTo", "x": x, "y": 610}, {"type": "lineTo", "x": x + 0.01, "y": 610}]
b.shape('connector dots', CN, 704, 753, cd, stroke=([1, 1, 1, 0.3], 5, []))
for k, f in enumerate(range(710, 742, 4)):
    e_ = min(f + 9, 753)
    Gk = b.group(f'packet {k + 1}', CN, f, e_, pos=(800, 610), anchor=(800, 610))
    b.keys(Gk, 'positionX', [(f, 800, 'glide'), (f + 9, 1095, 'glide')], 'pk')
    b.motion_blur(Gk)
    for sig, op in [(None, 100), (8, 90)]:
        r = b.rect('packet' + (' glow' if sig else ''), Gk, f, e_, (16, 16), [1, 1, 1, 1], pos=(800, 610), radius=8, opacity=op)
        if sig:
            b.blur(r, sig)
            b.screen(r)
ground(ND, 704, 780, hexc('#060608'), 'Near-black #060608')

# ================================================================== S10 · 780-822
S10 = scene('S10 · Doorlist: montage, logo card', 780, 823)
cap("110:That's 111:exactly", 780, 801, flick=True)
cap('112:what *113:Doorlist 114:is.', 801, 823, dark=True, y=730)
LC = b.group('Logo card (ref_type "Ollama"): Doorlist icon on white', S10, 801, 823)
ic = doorlist_icon(LC, 802, 823, 250, (960, 430), glow=False)
pop_in(ic, 802, 80, 6)
sh = b.rect('icon shadow', LC, 802, 823, (250, 250), [0, 0, 0, 0.18], pos=(960, 450), radius=55)
b.blur(sh, 26)
ground(LC, 801, 823, hexc('#F4F3F1'), 'White')
clip('crowd3', S10, 795, 801, look=dict(dim=0.4))
clip('lights2', S10, 788, 795, look=dict(dim=0.4))
s = clip('crowd2', S10, 780, 788, look=dict(dim=0.4))

# ================================================================== S11 · 823-889
S11 = scene('S11 · Competitors: Cartesia $100M, The Verge, ECG, clock tunnel', 823, 890)
cap('115:Raising 116:money', 823, 838, y=700, flick=True, shadow=True)
cap('117:can 118:keep 119:a', 838, 848, shadow=True)
cap('120:competitor *121:alive', 848, 870)
cap('122:for 123:a *124:year 125:or 126:two', 870, 890)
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
# ECG heartbeat over the AI Pin close-up
EC = b.group('ECG line: heartbeat blip on "alive"', S11, 848, 870)
ecg = [(0, 0), (700, 0), (760, -20), (800, 0), (860, 0), (885, 30), (915, -190), (950, 110), (980, 0), (1040, 0),
       (1090, -36), (1150, 0), (1920, 0)]
cm_ = [{"type": "moveTo", "x": ecg[0][0], "y": 800}] + [{"type": "lineTo", "x": x, "y": 800 + y} for x, y in ecg[1:]]
er = b.rect('ECG reveal', EC, 848, 870, (1960, 500), [1, 1, 1, 1], pos=(-20, 800), anchor=(0, 250))
b.keys(er, 'scaleX', [(848, 1, 'glide'), (861, 51, 'glide'), (870, 100, 'glide')], 'er')
EL = b.group('ECG', EC, 848, 870)
for sig, op in [(None, 100), (8, 100), (24, 70)]:
    s_ = b.shape('ecg' + (f' glow {sig}px' if sig else ''), EL, 848, 870, cm_, stroke=(hexc('#46FF8C'), 5, []), opacity=op)
    if sig:
        b.blur(s_, sig)
        b.screen(s_)
b.mask(EL, er)
gP = card(S11, 848, 870, (520, 924), (960, 540), lambda G, box, pos: clip('pin', G, 848, 870, box=box, pos=pos,
                                                                           look=dict(dim=0.2)), radius=18,
          name='AI Pin close-up (B48) card')
bgp = clip('pin', S11, 848, 870, look=dict(dim=0.6), name='pin · blurred fill')
b.blur(bgp, 40)
# The Verge card
gV = card(S11, 838, 848, (470, 659), (960, 560), lambda G, box, pos: clip('verge', G, 838, 848, box=box, pos=pos,
                                                                          look=dict(dim=0.05)), radius=18,
          name='The Verge: Humane AI Pin (B48) card')
rise(gV, 838, (960, 560), dist=700, dur=5)
bgv = clip('verge', S11, 838, 848, look=dict(dim=0.7), name='verge · blurred fill')
b.blur(bgv, 40)
# Cartesia card
gK = card(S11, 823, 838, (1280, 720), (960, 540), lambda G, box, pos: clip('cartesia', G, 823, 838, box=box, pos=pos,
                                                                            look=dict(dim=0.12)), radius=22,
          name='Cartesia $100M (B28, headline cropped out) card')
rise(gK, 823, (960, 540), dist=800, dur=6)
bgk = clip('cartesia', S11, 823, 838, look=dict(dim=0.65), name='cartesia · blurred fill')
b.blur(bgk, 40)

# ================================================================== S12 · 890-987
S12 = scene('S12 · Payoff', 890, END)
cap('127:The *128:distribution', 890, 908, flick=True)
cap('129:Wispr 130:is 131:buying 132:today', 908, 938)
cap('133:will 134:keep 135:paying 136:off', 938, 963)
LS = Style(NEWS_FAMILY, 'Regular', 120, 400, 72, -10, '#FFFFFF')
toks = parse3('137:for 138:years 139:to 140:come.')
sl = layout([(i, t, False) for i, fr, t, _, _ in toks], 540, LS, LS)
LG = b.group('Large serif · for years to come.', TYPE, 963, END)
for (i, fr, t, _, _), (x, bs, st, w) in zip(toks, sl):
    Gw, lids, effs = glow_copies(LG, fr, END, text_maker(fr, END, t, LS, (x, bs)), GLOW_TIGHT, 40, t, 85, 40)
    b.keys(Gw, 'opacity', [(fr, 45, 'glide'), (fr + 3, 100, 'glide')], 'ls')
    eid = b.blur(Gw, 3)
    b.effect_keys(Gw, eid, 'blurriness', [(fr, blur_b(3), 'glide'), (fr + 3, 0.0, 'glide')])
LGO = b.group('Logos above the footage (ref_pacing 0:44)', S12, 908, 938)
wg = wispr_bars(LGO, 909, 938, 120, (850, 250), name='Wispr symbol (white)', glow=12)
pop_in(wg, 909, 70, 6)
dg = doorlist_icon(LGO, 914, 938, 140, (1070, 250))
pop_in(dg, 914, 70, 6)
s = clip('lawn_night', S12, 963, END, look=dict(dim=0.35))
push(s, 963, END, 100, 107)
s = clip('drones', S12, 938, 963, look=dict(dim=0.2))
push(s, 938, 963, 100, 105)
s = clip('team2', S12, 908, 938, look=dict(dim=0.5))
push(s, 908, 938, 100, 104)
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
