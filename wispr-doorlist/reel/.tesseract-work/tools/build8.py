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
PAGE = hexc('#F4F3F1')    # the off-white page of 0:23 (S8's card and grid) -- v8: also S3 and S7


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


def big_counter(parent, vals, st, centre, pop, e, tight=GLOW_TIGHT_BIG, wide=GLOW_WIDE_BIG, drift=(-30, 0),
                breath=2.5, collapse=None, name=None):
    """v6 note #5: big_word's exact animation (glow pop, micro-life, drift, collapse) with the text counting:
    vals = [(frame, text)], each value re-centred on the final value's centre; the last value holds to e."""
    final = vals[-1][1]
    l, t, r, bt = st.ink(final)
    ch = st.cap()
    x_pen = centre[0] - (l + r) / 2
    base = centre[1] + ch / 2
    icx, icy = x_pen + (l + r) / 2, base - ch / 2
    G = b.group(name or f'Big counter · {final}', parent, pop, e, pos=(icx, icy), anchor=(icx, icy))
    gs = b.group(final + ' · sharp', G, pop, e)
    gt = b.group(final + f' · tight glow {tight}px', G, pop, e, opacity=85)
    et = b.blur(gt, tight)
    b.screen(gt)
    gw = b.group(final + f' · wide glow {wide}px', G, pop, e, opacity=55)
    ew = b.blur(gw, wide)
    b.screen(gw)
    for k, (f, txt) in enumerate(vals):
        f1 = vals[k + 1][0] if k + 1 < len(vals) else e
        x, bs = centred(st, txt, icx, icy)
        for g in (gs, gt, gw):
            b.text(txt, g, f, f1, txt, st, (x, bs))
    hold = collapse if collapse else e
    sc = [(pop, 112, 'settle'), (pop + 5, 100, 'settle'), (hold, 100 + breath, 'breath')]
    if collapse:
        sc.append((collapse + 4, 96, 'accel'))
        b.keys(G, 'opacity', [(collapse, 100, 'accel'), (collapse + 4, 0, 'accel')], 'col')
    b.keys_xy(G, 'scale', [(f, (v, v), c) for f, v, c in sc], 'pop')
    b.keys_xy(G, 'position', [(pop + 1, (icx, icy), 'glide'), (hold, (icx + drift[0], icy + drift[1]), 'glide')], 'dr')
    b.effect_keys(gt, et, 'blurriness', [(pop, blur_b(2 * tight), 'snapOut'), (pop + 6, blur_b(tight), 'snapOut')])
    b.effect_keys(gw, ew, 'blurriness', [(pop, blur_b(2 * wide), 'snapOut'), (pop + 6, blur_b(wide), 'snapOut')])
    return G


STAT_LABEL = Style(NEWS_FAMILY, 'Regular', 54, 400, 48, 0)


def stat_label(parent, txt, f, y, end, cx=960, size=None):
    st = STAT_LABEL.with_(size=size) if size else STAT_LABEL
    x, base = centred(st, txt, cx, y)
    G, lids, effs = glow_copies(parent, f, end, text_maker(f, end, txt, st, (x, base)), GLOW_TIGHT, None,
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


LOGOS = ROOT + '/source/logos/'
LOGO_WH = {'doorlist_wordmark': (2400, 532), 'wispr_flow_logo': (2400, 673)}


def logo_img(parent, a, e, key, variant, width, centre, name=None, glow=None, glow_op=60):
    """Official logo PNG (rendered from the company's own SVG, source/logos/) as a group centred on
    `centre`, `width` px wide; optional soft glow copy (screen)."""
    sw, sh = LOGO_WH[key]
    aid = asset(f'img-{key}-{variant}', 'image', LOGOS + f'{key}_{variant}.png')
    box = (width, width * sh / sw)
    G = b.group(name or f'{key} ({variant})', parent, a, e, pos=centre, anchor=centre)
    still(f'{key} · sharp', G, a, e, aid, (sw, sh), box, centre)
    if glow:
        g = still(f'{key} · glow {glow}px', G, a, e, aid, (sw, sh), box, centre, opacity=glow_op)
        b.blur(g, glow)
        b.screen(g)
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


def cubic_bezier(x1, y1, x2, y2):
    """CSS cubic-bezier(x1, y1, x2, y2) as a function t -> progress (Newton + bisection on x)."""
    def bx(u):
        return 3 * x1 * u * (1 - u) ** 2 + 3 * x2 * u * u * (1 - u) + u ** 3

    def by(u):
        return 3 * y1 * u * (1 - u) ** 2 + 3 * y2 * u * u * (1 - u) + u ** 3

    def f(t):
        if t <= 0:
            return 0.0
        if t >= 1:
            return 1.0
        lo, hi = 0.0, 1.0
        for _ in range(40):
            mid = (lo + hi) / 2
            if bx(mid) < t:
                lo = mid
            else:
                hi = mid
        return by((lo + hi) / 2)
    return f


# the user's easing rules (Frame.io v5 notes #11/#15): never linear except loops
CB_ENTER = cubic_bezier(0.22, 1, 0.36, 1)     # entering the screen (exponential ease-out)
CB_EXIT = cubic_bezier(0.32, 0, 0.67, 0)      # exiting (fast ease-in)
CB_STATE = cubic_bezier(0.4, 0, 0.2, 1)       # on-screen state changes
CB_SPRING = cubic_bezier(0.34, 1.56, 0.64, 1)  # slight overshoot


def move(lid, prop, f0, f1, v0, v1, fn=CB_STATE, tag='mv', step=0.5):
    """Baked move of one property from v0 to v1 over f0..f1 on the curve fn (keys every half frame)."""
    return b.keys(lid, prop, fnp(f0, f1, lambda t: v0 + (v1 - v0) * fn(t), step), tag)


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


def chevron(parent, f, e, x, y, dx, dy, size=9, name='chevron', op=90, col=(1, 1, 1)):
    n = math.hypot(dx, dy) or 1
    ux, uy = dx / n, dy / n
    px, py = -uy, ux
    tip = (x + ux * size * 0.5, y + uy * size * 0.5)
    a_ = (x - ux * size * 0.5 + px * size * 0.6, y - uy * size * 0.5 + py * size * 0.6)
    c_ = (x - ux * size * 0.5 - px * size * 0.6, y - uy * size * 0.5 - py * size * 0.6)
    return b.shape(name, parent, f, e, [M(*a_), Ln(*tip), Ln(*c_)], stroke=(list(col) + [1], 2.4, []), opacity=op)


def bez(p0, c1, c2, p1, t):
    mt = 1 - t
    x = mt ** 3 * p0[0] + 3 * mt * mt * t * c1[0] + 3 * mt * t * t * c2[0] + t ** 3 * p1[0]
    y = mt ** 3 * p0[1] + 3 * mt * mt * t * c1[1] + 3 * mt * t * t * c2[1] + t ** 3 * p1[1]
    return x, y


def hud(parent, a, e, marks, links=(), orbits=(), seed=1, drift=(0, 0), op=92, name=None, label=True, tick=6,
        gap=8, ink=None):
    """ref_type HUD tracking overlay, v5 (notes #11, #21): slow, curated, point by point. Marks appear one
    after another every `gap` frames (320 ms): each fades in and settles from 88 % on the enter curve over
    6 frames, no burst. A dotted link draws on (state curve, 10 frames) only once both of its points are
    there, then its chevrons fade in. Labels change slowly by a few units every `tick` frames. The dash
    march is the only linear motion (a continuous loop) and is slow. Marks that do not fit the window at
    that pace are left out rather than sped up.
    marks: [(x, y, kind)] kind 'box' (corner brackets + centre dot) or 'pin' (small square + centre dot);
    links: [(i, j, bend)]; orbits: [(cx, cy, w, h, rot)]. ink: hex colour for light grounds (v6), white by default."""
    rr = random.Random(seed)
    col = hexc(ink)[:3] if ink else [1.0, 1.0, 1.0]
    lst = HUD_ST.with_(color=ink) if ink else HUD_ST
    n_fit = max(1, min(len(marks), int((e - a - 7) // gap) + 1))
    marks = list(marks)[:n_fit]
    links = [l for l in links if l[0] < n_fit and l[1] < n_fit]
    G = b.group(name or f'HUD tracking overlay (ref_type 0:05) · frames {a}-{e - 1}', parent, a, e, opacity=op)
    if drift != (0, 0) and e - a > 2:
        b.keys(G, 'positionX', [(a, 0, 'state'), (e, drift[0], 'state')], 'hd')
        b.keys(G, 'positionY', [(a, 0, 'state'), (e, drift[1], 'state')], 'hd')
    born = []
    for k, (x, y, kind) in enumerate(marks):
        f = min(a + 1 + gap * k, e - 1)
        born.append(f)
        Gm = b.group(f'{kind} marker {k + 1}', G, f, e, pos=(x, y), anchor=(x, y))
        if e - f > 6:
            b.keys_xy(Gm, 'scale', [(f, (88, 88), 'enter'), (f + 6, (100, 100), 'enter')], 'hm')
            b.keys(Gm, 'opacity', [(f, 0, 'enter'), (f + 6, 100, 'enter')], 'hmo')
        if kind == 'box':
            w, h = 116, 66
            b.shape('corner brackets', Gm, f, e, bracket_cmds(x, y, w, h), stroke=(col + [1], 2.4, []))
        else:
            w, h = 16, 16
            b.rect('square', Gm, f, e, (w, h), col + [0], pos=(x, y), fill=False, stroke=(col + [1], 2.2))
        b.rect('centre dot', Gm, f, e, (6, 6), col + [1], pos=(x, y), radius=3)
        if label:
            lx, ly = x - w / 2, y - h / 2 - 9
            vx, vy = int(x * 1.0 + rr.randint(-40, 40)), int(y + rr.randint(-30, 30))
            dx, dy = rr.choice([-1, 1]), rr.choice([-1, 1])
            for t0 in range(f, e, tick):
                t1 = min(t0 + tick, e)
                b.text(f'label x {vx} y {vy}', Gm, t0, t1, f'x: {vx}  y: {vy}', lst, (lx, ly), opacity=95)
                vx += dx * rr.randint(1, 3)
                vy += dy * rr.randint(0, 2)
    for k, (i, j, bend) in enumerate(links):
        p0, p1 = marks[i][:2], marks[j][:2]
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        n = math.hypot(dx, dy) or 1
        nx, ny = -dy / n * bend, dx / n * bend
        c1 = (p0[0] + dx / 3 + nx, p0[1] + dy / 3 + ny)
        c2 = (p0[0] + 2 * dx / 3 + nx, p0[1] + 2 * dy / 3 + ny)
        f = min(max(born[i], born[j]) + 3, e - 1)
        ln = b.shape(f'dotted link {i + 1}->{j + 1}', G, f, e, [M(*p0), Cu(c1, c2, p1)],
                     stroke=(col + [0.9], 2.6, [0.01, 9]), trim=(0, 0, 0))
        if e - f > 2:
            b.keys(ln, 'trimEnd', fnp(f, min(f + 10, e), lambda t: 100 * CB_STATE(t)), 'ht')
            b.keys(ln, 'strokeDashOffset', [(f, 0, 'linear'), (e, -1.2 * (e - f), 'linear')], 'hdo')
        if e - (f + 10) > 3:
            for tt in (0.42, 0.78):
                q0, q1 = bez(p0, c1, c2, p1, tt - 0.02), bez(p0, c1, c2, p1, tt + 0.02)
                px_, py_ = bez(p0, c1, c2, p1, tt)
                ch = chevron(G, f + 10, e, px_, py_, q1[0] - q0[0], q1[1] - q0[1], col=col)
                b.keys(ch, 'opacity', [(f + 10, 0, 'enter'), (f + 14, 90, 'enter')], 'hco')
    for k, (cx, cy, w, h, rot) in enumerate(orbits):
        f = min(a + 2 + gap * k, e - 1)
        Go = b.group(f'dotted orbit {k + 1}', G, f, e, pos=(cx, cy), anchor=(cx, cy), rot=rot)
        el = b.shape('orbit', Go, f, e, None, stroke=(col + [0.85], 2.4, [0.01, 9]), ellipse=((cx, cy), (w, h)),
                     trim=(0, 0, 0))
        if e - f > 2:
            b.keys(el, 'trimEnd', fnp(f, min(f + 14, e), lambda t: 100 * CB_STATE(t)), 'ot')
            b.keys(el, 'strokeDashOffset', [(f, 0, 'linear'), (e, -1.0 * (e - f), 'linear')], 'odo')
        if e - (f + 14) > 3:
            for th in (0.6, 2.4, 4.2):
                px_, py_ = cx + w / 2 * math.cos(th), cy + h / 2 * math.sin(th)
                ch = chevron(Go, f + 14, e, px_, py_, -w / 2 * math.sin(th), h / 2 * math.cos(th), col=col)
                b.keys(ch, 'opacity', [(f + 14, 0, 'enter'), (f + 18, 90, 'enter')], 'oco')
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

# v7: the RawCanvas wordmark, top-left corner, above everything (house position x 56, y 48; the wordmark is wide, so it
# is 30 px tall, 226 px wide). It is white or black depending on the screen: build/logo_schedule.json lists the
# segments, chosen by measuring the luminance behind the logo on a render without it (tools/logo_schedule.py; one-frame
# flashes and negatives do not flip it).
LOGO_H = 30
LOGO_W = LOGO_H * 603 / 80
LOGO_C = (56 + LOGO_W / 2, 48 + LOGO_H / 2)
_ls = OUT + '/logo_schedule.json'
LOGO_SEG = json.load(open(_ls)) if os.path.exists(_ls) else [[0, END, 'white']]
if os.environ.get('NOLOGO'):          # measuring render for logo_schedule.py: no logo at all
    LOGO_SEG = []
LOGO = b.group('LOGO · RawCanvas wordmark (top-left x 56, y 48, 30 px tall) · white or black per screen', None, 0, END)
for v_ in ('white', 'black'):
    asset(f'img-rawcanvas-{v_}', 'image', ROOT + f'/source/logos/rawcanvas_wordmark_{v_}.png')
for a_, e_, v_ in LOGO_SEG:
    still(f'RawCanvas wordmark ({v_}) · frames {a_}-{e_ - 1}', LOGO, a_, e_, f'img-rawcanvas-{v_}', (603, 80),
          (LOGO_W, LOGO_H), LOGO_C)

FLASH = b.group('White flash frames and hook glitch blocks', None, 0, END)
# v7 note #14: ref_pacing 0:00-0:01 exactly: eight white blocks step round a 3 x 3 grid in reading order, two frames
# on and one off (measured frame by frame on the ref); they cover the type too, as in the ref
for (f0, x0, x1, y0, y1) in [(3, 420, 1440, 0, 290), (6, 1380, 1920, 0, 310), (9, 0, 590, 330, 720),
                             (12, 612, 1260, 350, 710), (15, 1260, 1920, 350, 710), (18, 0, 630, 720, 1080),
                             (21, 630, 1260, 710, 1080), (24, 1260, 1920, 710, 1080)]:
    r = b.rect(f'Hook glitch block · frames {f0}-{f0 + 1}', FLASH, f0, f0 + 2, (x1 - x0, y1 - y0), [0.97, 0.97, 0.96, 1],
               pos=((x0 + x1) / 2, (y0 + y1) / 2))
    b.blur(r, 2)
# v7 note #14: ref_pacing 0:01.56-0:01.64: a negative strip wipes across in thirds, one frame each, over the type too
# (the black type turns white, the card's colour flips)
for f, x0, x1 in [(39, 0.0, 0.333), (40, 0.333, 0.667), (41, 0.667, 1.0)]:
    invert(None, f, f + 1, x0, x1, name=f'Hook negative strip x {x0:.2f}-{x1:.2f} (frame {f})')

# film finish: grain + vignette; vignette eases to 40% on light grounds
LIGHT = [(28, 41), (160, 211), (307, 390), (463, 524), (553, 620)]
FLAT = [(307, 390)]                     # ref_type 1:02 is flat white: almost no vignette (v7: through the pinwheel, no pop)
cuts = sorted({0, END} | {x for r in LIGHT + FLAT for x in r})
for a, e in zip(cuts[:-1], cuts[1:]):
    light = any(r[0] <= a < r[1] for r in LIGHT)
    flat = any(r[0] <= a < r[1] for r in FLAT)
    lid = b.adjust(f'Film finish · grain + vignette{" 40%" if light else ""} · frames {a}-{e - 1}', None, a, e)
    b.shader(lid, 'filmFinish', 'Film-wide grain (new seeded pattern each frame) and oval vignette.',
             'film_finish.wgsl',
             [P('animationTime', 'Engine clock in seconds.', 0, 3600, 0), P('seed', 'Grain seed.', 0, 1000, 5),
              P('grain', 'Grain overlay opacity.', 0, 1, 0.12),
              P('vignette', 'Vignette strength.', 0, 1, 0.08 if flat else 0.4 if light else 1.0)])

# transitions over type and picture: glitch-slice exits and negative frames (ref_type)
# v5: the $2B (ref_type 0:50), the 4-card switch and the 1:24 caption cut hard in and out, as in the reference, so
# their glitch exits and negative frames are gone (778-780, 936-938, frames 642 and 800)
for k, (a, e) in enumerate([(113, 115), (209, 211), (305, 307), (467, 469), (522, 524), (961, 963)]):
    if a == 467:
        continue                                   # v7 note #12: no hard cut out of the montage any more
    glitch(None, a, e, 37 * k + 11, slices=4 + k % 4)

TYPE = b.group('Type (captions)', None, 0, END)
HUDL = b.group('HUD tracking overlays (ref_type 0:05, sprinkled over footage)', None, 0, END)
VIS = b.group('Scenes', None, 0, END)


def scene(name, a, e):
    return b.group(name, VIS, a, e)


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
CARD_K = [(0, 100, 'hold'), (29.5, 100, 'hold'), (29.6, 88.5, 'hold')] + \
         fnp(29.6, 41, lambda t: 88.5 - 33.5 * (1 - (1 - t) ** 2.6))[1:]   # the jump sits inside the flash
CARD_C = (970, 540)


def card_v(f):
    return 100 if f < 29.6 else 88.5 - 33.5 * (1 - (1 - min(1, (f - 29.6) / 11.4)) ** 2.6)


def hook_type(a, e, color='#FFFFFF', opacity=100, masked=None, name=None):
    """The hook's name block and sub-line for frames a..e (laid out as in the ref)."""
    G = b.group(name or f'Hook type · {color} {opacity}% · frames {a}-{e - 1}', TYPE, a, e, opacity=opacity)
    if masked is not None:
        m = b.rect('Card-shaped mask (follows the shrinking card)', G, a, e, (W, H), [1, 1, 1, 1], pos=CARD_C)
        b.keys_xy(m, 'scale', [(a, (card_v(a), card_v(a)), 'linear')] +
                  [(f, (v, v), c) for f, v, c in CARD_K if f > a], 'tm')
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
ST_DOT = Style(NEWS_FAMILY, 'SemiBold', 200, 600, 72, -20, '#FFFFFF')   # x 90-876: clear of his face
SW = 'students'
DOT_X, DOT_BASE = 90, 700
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

# the party (v8 notes #19, #20): the centred "students" is gone (the word was already said over Tanay) and the house-party
# shot it sat on is cut out; the whip lands straight on the club shot and the rest of the line, "use to get into
# parties", is the centred caption, word by word on the VO
T_BASE, S_BASE = 700, 790
SUB = HS.with_(size=76, tracking=-8)
PT = b.group('Party type · "use to get into parties" centred, word by word (arrives with the whip)', TYPE, WHIP[0], 89)
b.keys(PT, 'positionX', whip_in, 'ptx')
b.motion_blur(PT)
sw_ = ['use', 'to', 'get', 'into', 'parties']
sp_ = SUB.advance(' ')
x_ = 960 - (sum(SUB.advance(t) for t in sw_) + sp_ * 4) / 2
for t, i in zip(sw_, range(9, 14)):
    lid = b.text(f'Line · {t}', PT, max(WF[i], WHIP[0]), 89, t, SUB, (x_, 540 + SUB.cap() / 2))
    b.effect(lid, SH_T)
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

# the party (v8 note #20: the house-party shot A and the tilt are removed): the whip lands on the club shot, which
# the camera pushes into until the negative frame
PWD = b.group('Party world · whips in from the right 67-71', S1, WHIP[0], 89)
b.keys(PWD, 'positionX', whip_in, 'pwx')
b.motion_blur(PWD)
CAM1 = b.group('Camera · slow push on the club shot (state curve)', PWD, WHIP[0], 89, pos=(960, 540), anchor=(960, 540))
b.keys_xy(CAM1, 'scale', [(f, (v, v), c) for f, v, c in fnp(WHIP[0], 89, lambda t: 100 + 6 * CB_STATE(t))], 'c1s')
b.motion_blur(CAM1)
clip('pb_selfie', CAM1, WHIP[0], 89, off=-6, look=dict(dim=0.42),
     name='Party · friends in a club (Mixkit 42292)')
ground(S1, 41, 89, [0, 0, 0, 1], 'Black (under the shots and the whip)')

# ================================================================== S2 · "It's called Doorlist." 90-114
# v8 note #5: a dramatic introduction for Doorlist, built from fast cuts of the party footage. The name is the idea: a
# door in the dark. On "It's called" the door cracks open: light spills out onto the floor and, through the gap, the
# party flickers past in 2-frame cuts (the door scan, the crowds). On "Doorlist" the door bursts open to the full frame
# (white flash), the official wordmark slams in, big and white, and the party keeps cutting behind it every 2 frames
# while the camera pushes in. A quiet (x, y) HUD box locks onto the wordmark. Hard glitch out to the Rotunda.
S2 = scene('S2 · "It\'s called Doorlist": the door opens on the party, the wordmark slams in over 2-frame cuts', 90, 115)
DOOR_C = (1060, 560)
DOOR_W, DOOR_H = 390, 780
DL, DT = DOOR_C[0] - DOOR_W / 2, DOOR_C[1] - DOOR_H / 2
DB = DT + DOOR_H
OPEN = 100                                                      # "Doorlist": the door bursts open
BURST = (OPEN, OPEN + 5)


def door_gap(f):
    """Width of the light gap (the door swings inward, hinge on the right): a crack on 91, ajar by 99."""
    if f < 90.5:
        return 0.0
    if f < 91.5:
        return 16 * CB_ENTER((f - 90.5) / 1.0)
    return 16 + (DOOR_W * 0.80 - 16) * CB_STATE(min(1.0, (f - 91.5) / 8.0))


def win_keys(lid, tag):
    """Key a 100 x 100 rect (anchor top-left) to the door gap, then to the full frame on the burst."""
    fs = [x * 0.5 for x in range(180, 2 * OPEN + 1)]
    xs = [(f, DL, 'linear') for f in fs]
    ys = [(f, DT, 'linear') for f in fs]
    sx = [(f, max(0.5, door_gap(f)), 'linear') for f in fs]
    sy = [(f, DOOR_H, 'linear') for f in fs]
    for f, u, _ in fnp(BURST[0], BURST[1], lambda t: CB_ENTER(t))[1:]:
        xs.append((f, DL + (-40 - DL) * u, 'linear'))
        ys.append((f, DT + (-30 - DT) * u, 'linear'))
        sx.append((f, door_gap(OPEN) + (2000 - door_gap(OPEN)) * u, 'linear'))
        sy.append((f, DOOR_H + (1140 - DOOR_H) * u, 'linear'))
    b.keys(lid, 'positionX', xs, tag + 'x')
    b.keys(lid, 'positionY', ys, tag + 'y')
    b.keys(lid, 'scaleX', sx, tag + 'sx')
    b.keys(lid, 'scaleY', sy, tag + 'sy')
    b.motion_blur(lid)


# ---- type: "It's called" on the dark, left of the door (strong serif, white), each word arriving soft then sharp;
# it is blown outward by the burst
IC_ST = Style(NEWS_FAMILY, 'SemiBold', 96, 600, 72, -10, '#FFFFFF')
IC_TXT = "It's called"
IC_R = DL - 70
IC_X = IC_R - IC_ST.advance(IC_TXT)
IC_BASE = DOOR_C[1] + IC_ST.cap() / 2
ICG = b.group('"It\'s called" · left of the door, blown out left by the burst', TYPE, 90, OPEN + 2,
              pos=(DOOR_C[0], DOOR_C[1]), anchor=(DOOR_C[0], DOOR_C[1]))
b.keys_xy(ICG, 'scale', [(90, (100, 100), 'hold'), (OPEN, (104, 104), 'breath')] +
          [(f, (v, v), c) for f, v, c in fnp(OPEN, OPEN + 2, lambda t: 104 + 26 * CB_EXIT(t))[1:]], 'ics')
b.keys(ICG, 'positionX', [(90, DOOR_C[0], 'hold'), (OPEN, DOOR_C[0], 'hold')] +
       fnp(OPEN, OPEN + 2, lambda t: DOOR_C[0] - 420 * CB_EXIT(t))[1:], 'icx')
b.keys(ICG, 'opacity', [(OPEN, 100, 'exit'), (OPEN + 1.5, 0, 'exit')], 'ico')
b.motion_blur(ICG)
ic_x = IC_X
for t, i in [("It's", 14), ('called', 15)]:
    f = WF[i]
    lid = b.text(f'"{t}" (white, arrives soft)', ICG, f, OPEN + 2, t, IC_ST, (ic_x, IC_BASE))
    b.keys(lid, 'opacity', fnp(f, f + 5, lambda u: 20 + 80 * CB_ENTER(u)), 'ico')
    eid = b.blur(lid, 4)
    b.effect_keys(lid, eid, 'blurriness', [(f, blur_b(4), 'enter'), (f + 5, 0.0, 'enter')])
    b.effect(lid, SH_T)
    ic_x += IC_ST.advance(t) + IC_ST.advance(' ')

# ---- the wordmark: slams in on "Doorlist" (scale 132 -> 100, enter curve, blur 10 -> 0), glows, then a slow push
WMW2 = 1240
WMH2 = WMW2 * LOGO_WH['doorlist_wordmark'][1] / LOGO_WH['doorlist_wordmark'][0]
WMG = b.group('Doorlist wordmark (official, white) · slams in on "Doorlist", slow push', TYPE, OPEN, 115,
              pos=(960, 540), anchor=(960, 540))
b.keys_xy(WMG, 'scale', [(f, (v, v), c) for f, v, c in fnp(OPEN, OPEN + 5, lambda t: 132 - 32 * CB_ENTER(t))] +
          [(115, (104, 104), 'breath')], 'wms')
b.keys(WMG, 'opacity', [(OPEN, 0, 'enter'), (OPEN + 1.5, 100, 'enter')], 'wmo')
b.motion_blur(WMG)
hud(WMG, OPEN + 5, 115, [(960 - WMW2 / 2 - 10, 540 - WMH2 / 2 - 34, 'pin'), (960 + WMW2 / 2 + 10, 540 + WMH2 / 2 + 30, 'pin')],
    [(0, 1, 40)], seed=23, gap=4, op=62, name='HUD (x, y) · two pins lock onto the wordmark corners')
wmk = logo_img(WMG, OPEN, 115, 'doorlist_wordmark', 'white', WMW2, (960, 540),
               'Doorlist wordmark · sharp + glow', glow=28, glow_op=55)
eid = b.blur(wmk, 10)
b.effect_keys(wmk, eid, 'blurriness', [(OPEN, blur_b(10), 'enter'), (OPEN + 4, 0.0, 'enter')])
b.effect(wmk, {"type": "dropShadow", "enabled": True, "blendMode": "normal", "blurRadius": 40,
               "color": [0, 0, 0, 0.45], "offset": [0, 6], "spreadRadius": 0})
flash(OPEN, 70, 'Burst flash 70 % (the door opens)')
flash(OPEN + 1, 25, 'Burst flash 25 %')

# ---- the light: a glow around the gap, the bright moving door edge, and the spill on the floor (all keyed to the gap)
LG = b.group('Door light · glow round the gap, the bright edge, the spill on the floor', S2, 90, BURST[1] + 2)
b.keys(LG, 'opacity', [(OPEN, 100, 'exit'), (OPEN + 1.5, 0, 'exit')], 'lgo')
gl = b.rect('Glow round the gap (screen)', LG, 90, BURST[1] + 2, (100, 100), [1, 0.96, 0.9, 0.55], anchor=(0, 0))
win_keys(gl, 'gl')
b.blur(gl, 46)
b.screen(gl)
edge = b.rect('Door edge (bright line on the moving side of the gap)', LG, 90, OPEN, (6, DOOR_H), [1, 1, 1, 0.9],
              pos=(DL, DOOR_C[1]))
b.keys(edge, 'positionX', [(f, DL + door_gap(f), 'linear') for f in [x * 0.5 for x in range(180, 2 * OPEN + 1)]], 'edx')
b.blur(edge, 3)
b.screen(edge)
# floor spill: a trapezoid of light fanning from the door sill to the bottom of the frame, widening with the gap
spill = b.group('Floor spill (fans out from the sill, grows with the gap)', LG, 90, BURST[1] + 2,
                pos=(DL, DB), anchor=(DL, DB))
b.keys(spill, 'scaleX', [(f, max(0.1, door_gap(f) / (DOOR_W * 0.8) * 100), 'linear')
                         for f in [x * 0.5 for x in range(180, 2 * OPEN + 1)]], 'spx')
b.keys(spill, 'opacity', [(90, 0, 'enter'), (92, 100, 'enter')], 'spo')
sp = b.shape('Spill trapezoid', spill, 90, BURST[1] + 2,
             [M(DL, DB), Ln(DL + DOOR_W * 0.8, DB), Ln(DL + DOOR_W * 0.8 + 520, 1110), Ln(DL - 260, 1110),
              {"type": "close"}], fill=[1, 0.95, 0.88, 0.32])
b.blur(sp, 18)
b.screen(sp)
# dust in the beam (drifting up through the light)
rd = random.Random(90)
for k in range(22):
    x0, y0 = rd.uniform(DL - 60, DL + DOOR_W * 0.9), rd.uniform(DT + 80, 1060)
    sz = rd.choice([2, 3, 3, 4])
    d = b.rect(f'dust {k}', LG, 92, OPEN, (sz, sz), [1, 1, 1, rd.uniform(0.25, 0.6)], pos=(x0, y0), radius=sz / 2)
    move(d, 'positionY', 92, OPEN, y0, y0 - rd.uniform(20, 50), CB_STATE, 'dsy')

# ---- the montage, seen through the window (the gap, then the full frame): 2-frame cuts, the camera pushing through
MW = b.group('Montage window (the gap, then the whole frame)', S2, 90, 115)
wm_ = b.rect('Window mask (keyed to the gap; full frame from the burst)', MW, 90, 115, (100, 100), [1, 1, 1, 1],
             anchor=(0, 0))
win_keys(wm_, 'wm')
MC2 = b.group('Montage camera · pushes through the door (scale 112 -> 100 on the burst, then a slow push)', MW, 90, 115,
              pos=(960, 540), anchor=(960, 540))
b.mask(MC2, wm_)
b.keys_xy(MC2, 'scale', [(90, (100, 100), 'hold'), (OPEN, (106, 106), 'state')] +
          [(f, (v, v), c) for f, v, c in fnp(OPEN, BURST[1], lambda t: 112 - 12 * CB_ENTER(t))[1:]] +
          [(115, (106, 106), 'breath')], 'm2s')
b.motion_blur(MC2)
DOOR_BOX = (DOOR_W + 40, DOOR_H + 40)
bed = b.rect('Soft dark bed behind the wordmark (radial, 45 %)', MC2, OPEN, 115, (1900, 900), [0, 0, 0, 1], pos=(960, 540),
             gradient={"type": "gradient", "gradientType": "radial", "start": [950, 450], "end": [1900, 450],
                       "stops": [{"offset": 0.0, "color": [0, 0, 0, 0.45]}, {"offset": 1.0, "color": [0, 0, 0, 0]}]})
MONT = [('scan_qr', 90, 92, 4, 'door'), ('party_lights', 92, 94, 2, 'full'), ('scan_valid', 94, 96, 2, 'door'),
        ('crowd_porch', 96, 98, 0, 'full'), ('lights3', 98, 100, 2, 'full'),
        ('crowd_top', 100, 103, 10, 'full'), ('party_arms', 103, 105, 8, 'full'), ('crowd_night', 105, 107, 4, 'full'),
        ('party_cheer', 107, 109, 4, 'full'), ('lawn_night', 109, 111, 6, 'full'), ('party_hands', 111, 113, 10, 'full'),
        ('crowd_lawn', 113, 115, 4, 'full')]
for cid, f0, f1, off, kind in MONT:
    if kind == 'door':
        clip(cid, MC2, f0, f1, box=DOOR_BOX, pos=(DL + DOOR_BOX[0] / 2 - 20, DOOR_C[1]), off=off,
             look=dict(dim=0.0, grain=0.12), name=f'{cid} · door scan, through the gap (frames {f0}-{f1 - 1})')
    else:
        clip(cid, MC2, f0, f1, off=off, look=dict(dim=0.12 if f0 < OPEN else 0.5, grain=0.12),
             name=f'{cid} · party cut (frames {f0}-{f1 - 1})')
# the door frame: a faint outline on the dark, so the gap reads as a door
DF = b.rect('Door frame outline (white 22 %)', S2, 90, OPEN + 1, (DOOR_W + 8, DOOR_H + 8), [0, 0, 0, 0],
            pos=DOOR_C, fill=False, stroke=([1, 1, 1, 0.22], 2))
b.keys(DF, 'opacity', fnp(90, 93, lambda t: 100 * CB_ENTER(t)), 'dfo')
vg = b.rect('Dark room (radial: a touch lighter near the door)', S2, 90, 115, (W, H), [0, 0, 0, 1], pos=(960, 540),
            gradient={"type": "gradient", "gradientType": "radial", "start": [DOOR_C[0], DOOR_C[1]],
                      "end": [DOOR_C[0] + 1100, DOOR_C[1]],
                      "stops": [{"offset": 0.0, "color": [0.07, 0.065, 0.06, 1]}, {"offset": 1.0, "color": [0, 0, 0, 1]}]})

# ================================================================== S3 · 115-210
# "It started at the University of Virginia, swapping party wristbands for QR codes."
# v5 note #17: the user's own design for 160-210 on the light ground (supplied wristband and phone cut-outs).
S3 = scene('S3 · UVA, then the supplied wristbands rise, the camera moves right, the phone rises, the QR glitches in', 115, 211)
cap('17:It 18:started 19:at 20:the 21:University', 115, 144, flick=True)
cap('22:of !23:Virginia,', 144, 160)
hud(HUDL, 130, 144, [(960, 400, 'box'), (520, 760, 'pin'), (1420, 720, 'pin'), (1560, 300, 'pin')],
    [(1, 0, -70), (0, 2, -60), (2, 3, 40)], orbits=[(960, 400, 560, 190, -3)], seed=3, drift=(-14, 6))
hud(HUDL, 148, 160, [(700, 520, 'pin'), (1250, 610, 'box')], [(0, 1, -80)], seed=5, drift=(10, 0))

WB = ROOT + '/source/wristbands/prepared/'
OS = b.group('Wristbands -> phone -> QR: one camera move on the off-white page (v8 #4 #17 #18)', S3, 160, 211)
# v8 note #4: the background is now the off-white page of 0:23 (S8's card, #F4F3F1, with the light vignette); the dot
# grid and its "+" marks are gone; the quiet (x, y) HUD callouts stay.
# v8 note #17: "Swapping party / wristbands" is the highlight: two lines of the strong serif (Newsreader SemiBold, the
# hook's weight), each line exactly as wide as the wristbands (the second line, "wristbands", is the bigger one),
# centred above the bands; the scene is zoomed out (bands 1250 -> 1100 px) to make room.
# v8 note #18: "for QR / codes" in the same strong serif, much bigger, on the left half of the next screen; the phone
# takes the right half (bigger, 900 px tall).
CAM3 = (183, 193)
WORLD = b.group('World (the camera moves right 183-193: everything slides left, motion blur)', OS, 160, 211)
move(WORLD, 'positionX', CAM3[0], CAM3[1], 0, -1920, CB_STATE, 'cam')
b.motion_blur(WORLD)
BOLD = Style(NEWS_FAMILY, 'SemiBold', 100, 600, 72, -14, DARK)
TXW = 1100
L1, L2 = 'Swapping party', 'wristbands'
S_L1 = BOLD.with_(size=round(100 * TXW / BOLD.advance(L1), 1))
S_L2 = BOLD.with_(size=round(100 * TXW / BOLD.advance(L2), 1))
Y_L1 = 238
Y_L2 = Y_L1 + 222


def bold_word(parent, f, e, txt, st, pos, name):
    """A display word: arrives soft (pale, blurred, 14 px low) and sharpens on the enter curve (6 frames)."""
    g = b.group(name, parent, f, e, pos=pos, anchor=pos)
    b.keys(g, 'positionY', fnp(f, f + 6, lambda u: pos[1] + 14 * (1 - CB_ENTER(u))), 'bwy')
    lid = b.text(txt, g, f, e, txt, st, pos)
    b.keys(lid, 'opacity', fnp(f, f + 6, lambda u: 15 + 85 * CB_ENTER(u)), 'bwo')
    eid = b.blur(lid, 5)
    b.effect_keys(lid, eid, 'blurriness', [(f, blur_b(5), 'enter'), (f + 6, 0.0, 'enter')])
    return g


x1 = 960 - TXW / 2
bold_word(WORLD, WF[24], 211, 'Swapping', S_L1, (x1, Y_L1), '"Swapping" (line 1, strong serif)')
bold_word(WORLD, WF[25], 211, 'party', S_L1, (x1 + S_L1.advance('Swapping '), Y_L1), '"party" (line 1)')
bold_word(WORLD, WF[26], 211, 'wristbands', S_L2, (x1, Y_L2), '"wristbands" (line 2, as wide as the bands)')
# screen 2: "for QR / codes" left, the phone right
QX0 = 1920 + 150
S_QR = BOLD.with_(size=286)
Y_Q1, Y_Q2 = 470, 470 + 272
qx = QX0
for t, i in [('for', 27), ('QR', 28)]:
    bold_word(WORLD, WF[i], 211, t, S_QR, (qx, Y_Q1), f'"{t}" (strong serif, left half)')
    qx += S_QR.advance(t + ' ')
bold_word(WORLD, WF[29], 211, 'codes', S_QR, (QX0, Y_Q2), '"codes" (strong serif, left half)')
PHX, PHY, PHH = 1920 + 1450, 560, 900
PHW = PHH * 887 / 1774
# phone: rises from below once the camera has stopped (192-202), then the QR glitches in (201-205)
PHG = b.group('Phone cut-out (supplied) · rises from the bottom, right half', WORLD, 191, 211, pos=(PHX, PHY),
              anchor=(PHX, PHY))
move(PHG, 'positionY', 192, 202, PHY + 1000, PHY, CB_ENTER, 'phy')
b.keys_xy(PHG, 'scale', [(202, (100, 100), 'state'), (211, (102.5, 102.5), 'state')], 'phs')
b.motion_blur(PHG)
qs = PHH / 1774                                   # source px -> screen px
QW, QH = 496 * qs, 490 * qs
QX, QY = PHX + (196 + 248 - 443.5) * qs, PHY + (619 + 245 - 887) * qs
asset('img-qr-only', 'image', WB + 'qr_only.png')
asset('img-phone-noqr', 'image', WB + 'phone_no_qr.png')
# the quiet (x, y) HUD on the phone: a box locks onto the QR as it glitches in, a pin on the phone's top corner and a
# dotted link (dark ink on the light page, 60 %), carried by the phone
hud(PHG, 200, 211, [(QX, QY, 'box'), (PHX + PHW * 0.36, PHY - PHH * 0.41, 'pin')], [(0, 1, 36)], seed=41, gap=4,
    op=60, ink='#24242A', name='HUD (x, y) on the phone and QR · dark ink, subtle')
QG = b.group('QR code · glitches in over the phone (slices + RGB split, a dropped frame, a coarse frame)', PHG, 201, 211)
qf = b.rect('QR flash (screen light, 2 frames)', QG, 205, 207, (QW * 1.1, QH * 1.1), [1, 1, 1, 0.6], pos=(QX, QY))
b.blur(qf, 22)
b.screen(qf)
b.keys(qf, 'opacity', [(205, 100, 'exit'), (207, 0, 'exit')], 'qf')
QSEG = [(201, 202, 'slices'), (203, 204, 'mosaic'), (204, 205, 'slices'), (205, 211, 'clean')]
for f0, f1, kind in QSEG:                         # adjustments first: they sit above the QR frames they treat
    if kind == 'slices':
        glitch(QG, f0, f1, 300 + f0, slices=6, smin=20, smax=70, rgb=10, name=f'QR glitch slices · frame {f0}')
    elif kind == 'mosaic':
        mosaic(QG, f0, f1, 22, f'QR coarse pixels · frame {f0}')
for f0, f1, kind in QSEG:
    still(f'QR · {kind} (frames {f0}-{f1 - 1})', QG, f0, f1, 'img-qr-only', (496, 490), (QW, QH), (QX, QY))
still('Phone cut-out without the QR (supplied image, QR area blacked)', PHG, 191, 211, 'img-phone-noqr', (887, 1774),
      (PHW, PHH), (PHX, PHY))
psh = b.rect('Phone soft shadow', PHG, 191, 211, (PHW * 0.92, PHH * 0.96), [0, 0, 0, 0.30], pos=(PHX + 14, PHY + 26),
             radius=60)
b.blur(psh, 30)
# the three supplied wristbands rise from below one by one (enter curve, 10 frames each, 6 apart), as wide as the type
BW = TXW
BH = BW * 226 / 1945
BANDS = [('band_all_access', 598, -2.0, 160, 'ALL ACCESS (black)'), ('band_vip_purple', 748, 1.4, 166, 'VIP (purple)'),
         ('band_vip_red', 898, -1.2, 172, 'VIP (red)')]
# they stay where they landed in the world and all leave together with the camera move (183-193), each with a quiet
# (x, y) callout once it has landed
HUD_X = [(1440, 0, 1690, -74), (480, 0, 240, -62), (1440, 0, 1700, 78)]   # (band pin x, dy, callout pin x, dy)
BX = CAM3[1]
for k, (fname, y, rot, f0, label) in list(enumerate(BANDS))[::-1]:
    aid = asset(f'img-{fname}', 'image', WB + fname + '.png')
    Gb = b.group(f'Wristband · {label} · rises from the bottom (frames {f0}-{f0 + 9}), leaves with the camera',
                 WORLD, f0, BX, pos=(960, y), anchor=(960, y), rot=rot)
    move(Gb, 'positionY', f0, f0 + 10, y + 700, y, CB_ENTER, 'wby')
    b.keys(Gb, 'rotation', [(f0, rot * 2.2, 'enter'), (f0 + 10, rot, 'enter')], 'wbr')
    b.motion_blur(Gb)
    xa, ya, xb, yb = HUD_X[k]
    hud(Gb, f0 + 7, BX, [(xa, y + ya, 'pin'), (xb, y + yb, 'pin')], [(0, 1, -22)], seed=31 + k, gap=5, op=58,
        ink='#24242A', name=f'HUD (x, y) callout on the {label} band · dark ink, subtle')
    im = still(f'{label} band', Gb, f0, BX, aid, (1945, 226), (BW, BH), (960, y))
    b.effect(im, {"type": "dropShadow", "enabled": True, "blendMode": "normal", "blurRadius": 24,
                  "color": [0, 0, 0, 0.24], "offset": [0, 12], "spreadRadius": 0})
ground(OS, 160, 211, PAGE, 'Off-white page #F4F3F1 (the ground of 0:23)')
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
# v6 note #5: "400+" counts up from 0 (on "four hundred"); the pop, glow, drift and collapse are unchanged
V400 = [(234 + k, str(int(round(400 * ease_out(k / 11, 4))))) for k in range(11)] + [(245, '400+')]
big_counter(STG, V400, STAT_NUM, (960, 500), 234, 264, collapse=260, drift=(-24, 0), name='Big counter · 0 -> 400+')
lab = stat_label(STG, 'campuses', 249, 690, 264)
b.keys(lab, 'opacity', [(260, 100, 'accel'), (264, 0, 'accel')], 'labc')
# v5 note #1: the counter uses the same face and glow as "400+" (Newsreader serif, big-word glow); full number
NUMC = STAT_NUM.with_(size=290)
vals = []
for f in range(277, 291):
    t = (f - 277) / 13
    v = 3_000_000 * ease_out(t, 4)
    vals.append((f, '{:,}'.format(int(round(v, -3 if f < 290 else 0)))))
# v6 note #18: the number sits on the vertical centre of the frame; "users" is bigger and tucked 40 px under it
N3Y = 540
CT = counter(TYPE, vals, NUMC, 960, N3Y, 307, 'Counter · 0 -> 3,000,000 (users), "400+" serif with glow',
             glow=(GLOW_TIGHT_BIG, GLOW_WIDE_BIG))
x3, b3 = centred(NUMC, '3,000,000', 960, N3Y)
plus_x = x3 + NUMC.advance('3,000,000') + 6
PG = b.group('Counter · "+" arrives', TYPE, 291, 307, pos=(plus_x + 60, N3Y), anchor=(plus_x + 60, N3Y))
glow_copies(PG, 291, 307, text_maker(291, 307, '+', NUMC, (plus_x, b3)), GLOW_TIGHT_BIG, GLOW_WIDE_BIG, '+')
b.keys_xy(PG, 'scale', fnp(291, 297, lambda t: 70 + 30 * CB_ENTER(t)), 'pp')
b.keys(PG, 'opacity', [(291, 0, 'enter'), (294, 100, 'enter')], 'ppo')
U_SIZE = 84
stat_label(TYPE, 'users', 296, b3 + 40 + STAT_LABEL.with_(size=U_SIZE).cap() / 2, 307, size=U_SIZE)
hud(HUDL, 266, 306, [(420, 330, 'pin'), (760, 860, 'box'), (1260, 300, 'pin'), (1560, 820, 'pin'), (1680, 520, 'pin')],
    [(0, 1, 50), (1, 3, -60), (2, 4, 40)], seed=13, drift=(16, -6), op=70)
# v8 note #16: from 274 the crowds match-cut every 3 frames under the counter, like the voice-AI title montage (S6):
# hard switches, no zoom, no flash, each crowd on the same horizon and bigger than the last -- a house party, the lawn,
# the Lighting of the Lawn at night, Final Exercises -- ending on the lit Rotunda over the whole crowd as "3,000,000+"
# lands. 10 crowds in 33 frames.
CM4 = [('cm01', 274, 277), ('cm02', 277, 280), ('cm03', 280, 283), ('cm04', 283, 286), ('cm05', 286, 289),
       ('cm06', 289, 292), ('cm07', 292, 295), ('cm08', 295, 298), ('cm09', 298, 301), ('cm10', 301, 307)]
for cid, a_, e_ in CM4[::-1]:
    clip(cid, S4, a_, e_, look=dict(dim=0.55 if cid not in ('cm08', 'cm10') else 0.35),
         name=f'Crowd match cut · {cid} ({CL[cid]["src"]} {CL[cid]["in"]:.1f}s) · frames {a_}-{e_ - 1}')
s = clip('crowd_top', S4, 264, 274, look=dict(dim=0.55))
push(s, 264, 274, 100, 104)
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
# v8 note #8: the question is two lines now ("So why is a dictation" / "company betting on a party app?") in the
# stronger weight used elsewhere in the video (Newsreader SemiBold, the hook's weight) instead of Regular.
# v8 note #21: the glass pill sits right next to "dictation" (same entrance: it rises 18 px, scales 70 -> 100 and fades
# in on the enter curve), so the two lines stay tight.
Q_ST = Style(NEWS_FAMILY, 'SemiBold', 74, 600, 60, -6, '#1A1A1A')
Q_TOK = [(42, 'So'), (43, 'why'), (44, 'is'), (45, 'a'), (46, 'dictation'), (47, 'company'), (48, 'betting'),
         (49, 'on'), (50, 'a'), (51, 'party'), (52, 'app?')]
Q_L1 = [k for k, _ in Q_TOK if k <= 46]
Q_E = 390
q_sp = Q_ST.advance(' ')
PWID, PHT = 196, 54
P_GAP = 24
Q_LEAD = 100                                        # baseline to baseline
q_cap = Q_ST.cap()
q_base1 = 540 - Q_LEAD / 2 + q_cap / 2
q_base2 = q_base1 + Q_LEAD
q_pos = {}
for line, base, extra in [([kt for kt in Q_TOK if kt[0] in Q_L1], q_base1, P_GAP + PWID),
                          ([kt for kt in Q_TOK if kt[0] not in Q_L1], q_base2, 0)]:
    tot = sum(Q_ST.advance(t) for _, t in line) + q_sp * (len(line) - 1) + extra
    _x = 960 - tot / 2
    for i, t in line:
        q_pos[i] = (_x, Q_ST.advance(t), base)
        _x += Q_ST.advance(t) + q_sp
q_base = q_base1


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
PX = q_pos[46][0] + q_pos[46][1] + P_GAP + PWID / 2      # the pill's centre: right of "dictation"
PY = q_base1 - q_cap * 0.42
Y1C, YM = q_base1 - q_cap / 2, 540
# camera targets (world point at the frame centre): line 1 word by word, then the two-line block, then a drift right
CX = [(307, wc[42] - 40), (313, wc[42] - 40)] + [(WF[i] + 6, wc[i] - LEAD) for i in (43, 44, 45, 46)] + \
     [(336, PX - 160), (352, 960), (376, 1000), (390, 1030)]
CY = [(307, Y1C), (338, Y1C), (352, YM), (390, YM)]
CX = [p for k, p in enumerate(CX) if k == 0 or p[0] > CX[k - 1][0]]
_cam_raw = _pchip([p[0] for p in CX], [max(p[1], CX[0][1]) for p in CX])
_cam_rawy = _pchip([p[0] for p in CY], [p[1] for p in CY])
# the word targets arrive in bursts ("is a dictation" in 6 frames), so the follow is low-passed (gaussian, sigma 6
# frames, edges held): the camera glides at an even pace instead of jumping word to word
_SIG = 6.0


def _smooth(fn, f):
    ws = [(math.exp(-0.5 * (d / _SIG) ** 2), fn(min(max(f + d, 307), 390))) for d in [k * 0.5 for k in range(-36, 37)]]
    return sum(w_ * v for w_, v in ws) / sum(w_ for w_, _ in ws)


def qcam_x(f):
    return _smooth(_cam_raw, f)


def qcam_y(f):
    return _smooth(_cam_rawy, f)


def cam_s(f):
    """150 % on "So", easing to 140 % along line 1, out to 132 % to frame both lines (336-352), a slow push to 136 %,
    then into the cut on the exit curve (the outgoing shot keeps moving)."""
    if f <= 336:
        return 150 - 10 * CB_STATE((f - 307) / 29)
    if f <= 352:
        return 140 - 8 * CB_STATE((f - 336) / 16)
    if f <= 376:
        return 132 + 4 * CB_STATE((f - 352) / 24)
    return 136 + 26 * CB_EXIT((f - 376) / 14)


def camera(lid, a, e):
    b.keys(lid, 'positionX', fnp(a, e, lambda u: 960 - (qcam_x(a + (e - a) * u) - 960) * cam_s(a + (e - a) * u) / 100),
           'qcx')
    b.keys(lid, 'positionY', fnp(a, e, lambda u: 540 - (qcam_y(a + (e - a) * u) - 540) * cam_s(a + (e - a) * u) / 100),
           'qcy')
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
QL = b.group('Sentence · two lines: So why is a dictation [pill] / company betting on a party app?', QCAM, 307, Q_E)
# the glass pill under "dictation" (created before the words so it sits above the paper and under nothing)
fd = WF[46]
PILL = b.group('Glass pill · Wispr-style dictation bubble with a live waveform (rises in on "dictation", right of the word)', QL, fd,
               Q_E, pos=(PX, PY), anchor=(PX, PY))
b.keys(PILL, 'positionY', fnp(fd, fd + 9, lambda u: PY + 18 * (1 - CB_ENTER(u))), 'ply')
b.keys_xy(PILL, 'scale', [(f, (v, v), c) for f, v, c in fnp(fd, fd + 9, lambda u: 70 + 30 * CB_ENTER(u))], 'pls')
b.keys(PILL, 'opacity', fnp(fd, fd + 6, lambda u: 100 * CB_ENTER(u)), 'plo')
b.motion_blur(PILL)
NB, BWD, BGP, BMAX = 17, 4.4, 4.6, 30.0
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
    lid = b.text(t, QL, f, Q_E, t, Q_ST, (q_pos[i][0], q_pos[i][2]))
    b.keys(lid, 'opacity', fnp(f, f + 8, lambda u: 28 + 72 * CB_ENTER(u)), 'qo')
    eid = b.blur(lid, 2.6)
    b.effect_keys(lid, eid, 'blurriness', [(f, blur_b(2.6), 'enter'), (f + 8, 0.0, 'enter')])
# the paper texture: world-locked, on the same camera (v6 note #3 texture, v7 note #7 camera)
asset('img-paper', 'image', ROOT + '/source/textures/paper.png')
PCAM = b.group('Camera · paper (same path as the type)', S5, 307, Q_E, pos=(960, 540), anchor=(960, 540))
camera(PCAM, 307, Q_E)
still('Paper texture (source/textures/paper.png)', PCAM, 307, Q_E, 'img-paper', (2200, 1240), (3200, 1800), (1100, 560))

# ================================================================== S6 · 390-468
# "Because the whole voice AI industry is racing to build a more accurate model."
# Note #6: a faster switch that reads as a match cut (every source is a centred title on the same spot),
# more B-roll (14 sources in 43 frames), a subtle white flash on the switches.
S6 = scene('S6 · Voice-AI race: match-cut title montage, GPUs, accuracy charts (fisheye)', 390, 458)
# v7 note #2: a fisheye lens over the whole match-cut montage, for depth (native Fisheye effect on an adjustment layer
# above every shot; the captions stay flat). The WER chart that ends the montage carries the same lens and flattens it
# as it zooms out into a card (S7).
FISH = 45.0                                           # native fisheye: 0-100 (tested: 50 = a clear barrel)
FE6 = b.adjust('Fisheye lens · the whole match-cut montage (390-457)', S6, 390, 458)
b.effect(FE6, {"type": "fisheye", "amount": FISH, "centerX": 0.5, "centerY": 0.5})
# v6 note #6: the "voice AI industry" caption is gone (the match-cut titles carry that line on their own)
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
    clip(cid, S6, a, e, focus=foc, zoom=z, look=dict(dim=0.12))   # v5 #2: a hard switch, no zoom, no flash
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
# v6 note #1: the v4 card design is back: frosted dark glass over the blurred summit stage, white type, the thin border
# and the highlighted Series C card. Kept from v5: the cards rise slowly one after another on the enter curve (no
# bounce), every amount counts up from $0, the company is "XYZ Company", and the giant "Raising" stays out.
# v6 note #7: the captions are part of the picture. Both lines sit in the same world as the cards and the logo, so
# "Or raising money" leaves with the cards and "just to keep up with" arrives with the Wispr Flow logo as the camera
# moves right (495-507, state curve, motion blur).
# v8 notes #1 #9 #10 #11 #12 #13 (the whole scene rebuilt):
#   #9   the page is light: the off-white of "doubling down on distribution" (#F4F3F1, light vignette);
#   #10  the WER chart zooms out into a plain rectangle: no rounded corners, and a much lighter shadow;
#   #11  no motion-graphic cards: three real funding clips (YouTube, already in the library: ElevenLabs' $180M Series C,
#        Cartesia's $100M, ElevenLabs' "this investment brings..."), as plain video panels -- no borders, no rounded
#        corners, a faint shadow -- centred on the frame vertically;
#   #12  no slide to the Wispr logo: a hard cut on "just";
#   #13  full-screen type: "Just to" / "Keep up with" / the Wispr Flow logo, each word landing on its VO frame; the
#        logo fades in on "Wispr" with no zoom.
S7 = scene('S7 · Raising: WER chart -> plain panel on the light page, three funding clips, hard cut to full-screen type',
           458, 524)
SC7 = (477, 488)
CE = 495                                                # "just": hard cut to the type
F7 = SC7[0]
PG7 = b.group('Page (the camera goes down 477-488: the WER panel leaves up, the funding clips come into view)', S7,
              458, CE)
move(PG7, 'positionY', SC7[0], SC7[1], 0, -1080, CB_STATE, 'pg')
b.motion_blur(PG7)
cap('67:Or *68:raising 69:money', 469, CE, y=968, dark=True, size=56, esize=70, parent=S7,
    name='Caption · Or raising money (dark on the page)')
FY = 1080                                               # one screen below the WER panel on the page
FW7, FH7, FG7 = 452, 565, 52                             # 4:5 panels, 52 px apart, centred on the frame (y 540)
FUND = [('fund_el', 'ElevenLabs · "has raised $180 million in a Series C funding round" (B27)', 960 - FW7 - FG7, 0),
        ('fund_ca', 'Cartesia · "$100M to build ... AI voice" (B28)', 960, 1),
        ('fund_el2', 'ElevenLabs · "This investment brings 11 Labs closer to a future" (B27)', 960 + FW7 + FG7, 2)]
for cid, desc, cx, k in FUND:
    cy = 540
    Gc = b.group(f'Funding clip · {desc} · plain panel', PG7, F7, CE, pos=(cx, cy + FY), anchor=(cx, cy + FY))
    fs = SC7[1] + 2 * k                                  # each trails the scroll a little and settles 2 frames apart
    lag = 150 + 60 * k
    b.keys(Gc, 'positionY', fnp(F7, fs, lambda u, lag=lag, cy=cy: cy + FY + lag * (1 - CB_ENTER(u))), 'gcy')
    b.keys(Gc, 'rotationX', fnp(F7, fs, lambda u: 14 * (1 - CB_ENTER(u))), 'gcx')
    b.keys_xy(Gc, 'scale', [(fs, (100, 100), 'state'), (CE, (101.5, 101.5), 'state')], 'gcs')
    b.motion_blur(Gc)
    clip(cid, Gc, F7, CE, box=(FW7, FH7), pos=(cx, cy + FY), look=dict(dim=0.0, grain=0.08),
         name=f'{cid} · {CL[cid]["src"]} {CL[cid]["in"]:.1f}s')
    sh_ = b.rect('faint shadow', Gc, F7, CE, (FW7, FH7), [0, 0, 0, 0.13], pos=(cx, cy + FY + 12))
    b.blur(sh_, 22)
# the WER chart: full frame (the montage's last shot, same fisheye lens), zooms out into a plain rectangle on the page
# while the lens flattens (463-476, state curve), then leaves up with the scroll
WC = b.group('WER chart (wer2) · zooms out into a plain panel on the page, leaves up with the scroll', PG7,
             458, 489, pos=(960, 540), anchor=(960, 540))
b.keys_xy(WC, 'scale', [(458, (100, 100), 'state'), (463, (102.5, 102.5), 'state')] +
          [(f, (v, v), c) for f, v, c in fnp(463, 476, lambda t: 102.5 - 56.5 * CB_STATE(t))][1:], 'wcs')
b.motion_blur(WC)
wv = clip('wer2', WC, 458, 489, off=-10, look=dict(dim=0.12), name='wer2 · B22 word-error-rate bars (square corners)')
fe7 = b.effect(wv, {"type": "fisheye", "amount": FISH, "centerX": 0.5, "centerY": 0.5})
b.effect_keys(wv, fe7, 'amount', [(458, FISH, 'state'), (463, FISH, 'state'), (474, 0.0, 'state')])
wsh = b.rect('faint shadow (v8 #10: much lighter)', WC, 464, 489, (1920, 1080), [0, 0, 0, 0.16], pos=(960, 566))
b.blur(wsh, 34)
b.keys(wsh, 'opacity', fnp(464, 474, lambda t: 100 * CB_ENTER(t)), 'wsh')
ground(S7, 458, CE, PAGE, 'Off-white page #F4F3F1 (as "doubling down on distribution")')

# ---- 495-523: full-screen type on the page (hard cut in on "just")
BT = b.group('Full-screen type · Just to / Keep up with / Wispr Flow logo (word by word on the VO)', S7, CE, 524)
move(BT, 'positionX', CE, 524, 0, -18, CB_STATE, 'btx')
BIG7 = Style(NEWS_FAMILY, 'SemiBold', 100, 600, 72, -14, DARK)
BIG7 = BIG7.with_(size=round(100 * 1600 / BIG7.advance('Keep up with'), 1))
BX7 = 160
B7_1 = 150 + BIG7.cap()
B7_2 = B7_1 + 270
LOGO7_H = 240
LOGO7_W = LOGO7_H * LOGO_WH['wispr_flow_logo'][0] / LOGO_WH['wispr_flow_logo'][1]
xx = BX7
for t, i in [('Just', 70), ('to', 71)]:
    bold_word(BT, WF[i], 524, t, BIG7, (xx, B7_1), f'"{t}" (full-screen type, line 1)')
    xx += BIG7.advance(t + ' ')
xx = BX7
for t, i in [('Keep', 72), ('up', 73), ('with', 74)]:
    bold_word(BT, WF[i], 524, t, BIG7, (xx, B7_2), f'"{t}" (full-screen type, line 2)')
    xx += BIG7.advance(t + ' ')
f_w = WF[75]
LG7 = logo_img(BT, f_w, 524, 'wispr_flow_logo', 'dark', LOGO7_W, (BX7 + 6 + LOGO7_W / 2, B7_2 + 80 + LOGO7_H / 2),
               'Wispr Flow logo (official, dark) · fades in on "Wispr", no zoom')
b.keys(LG7, 'opacity', fnp(f_w, f_w + 5, lambda u: 100 * CB_ENTER(u)), 'lg7o')
eid = b.blur(LG7, 6)
b.effect_keys(LG7, eid, 'blurriness', [(f_w, blur_b(6), 'enter'), (f_w + 5, 0.0, 'enter')])
ground(S7, CE, 524, PAGE, 'Off-white page (full-screen type)')

# ================================================================== S8 · 524-619
# "While Wispr is making the smarter move and doubling down on distribution."
S8 = scene('S8 · Smarter move: stage, team, barrel card, doubling video grid', 524, 620)
# v8 note #14: "Wispr" is the official Wispr Flow logo (the waveform symbol + "Flow"), set in the line like the
# emphasis word it replaces (same flare, same slot height), white with the captions' soft shadow
R8 = CAP.with_(size=60)
E8 = R8.with_(size=76)
LG8_H = E8.cap() * 1.32
LG8_W = LG8_H * LOGO_WH['wispr_flow_logo'][0] / LOGO_WH['wispr_flow_logo'][1]
sp8 = R8.advance(' ')
w_wh, w_is = R8.advance('While'), R8.advance('is')
x8 = 960 - (w_wh + sp8 + LG8_W + sp8 + w_is) / 2
base8 = 540 + R8.cap() / 2
G8 = b.group('Caption · While [Wispr Flow logo] is', TYPE, 524, 551)
LINES.append((TYPE, 540, 524, 551, 'Caption · While [Wispr Flow logo] is'))
b.keys(G8, 'positionX', [(524, 0, 'glide'), (551, -12, 'glide')], 'drift')
flicker(G8, WF[76], 551, 'While', R8, x8, base8, False)
xl8 = x8 + w_wh + sp8
pill(G8, WF[77], xl8, base8, E8.with_(size=76 * 1.1), LG8_W, 551, 'Pill flare · Wispr Flow logo')
lg8 = logo_img(G8, WF[77], 551, 'wispr_flow_logo', 'white', LG8_W, (xl8 + LG8_W / 2, base8 - R8.cap() / 2),
               'Wispr Flow logo (official, white) in the caption')
b.effect(lg8, {"type": "dropShadow", "enabled": True, "blendMode": "normal", "blurRadius": 12,
               "color": [0, 0, 0, 0.45], "offset": [0, 2], "spreadRadius": 0})
word(G8, WF[78], 551, 'is', R8, (xl8 + LG8_W + sp8, base8))
hud(HUDL, 525, 534, [(930, 430, 'box'), (1320, 700, 'pin')], [(0, 1, 60)], orbits=[(930, 470, 420, 150, -6)], seed=19)
# v5 notes #8 + #7, one seamless move: the barrel card opens; "making the smarter move" arrives word by word and
# fades out word by word; the card zooms to fill the frame while its barrel bulge (fisheye) flattens to zero; inside
# it the video grid is already in its final state, and the camera travels right along an endless stream of clips
# while the caption above drifts out to the left.


def avail(cid):
    c = CL[cid]
    return int((c['dur_ms'] - c['handle_ms']) * FPS / 1000) - 1


# usable offsets (frames after the in-point) for the two phone-scan screen recordings: scan_valid fades to a blank
# screen after its green VALID frames and scan_qr opens on an empty card, so tiles only show the readable part
WIN = {'scan_valid': (3, 19), 'scan_qr': (3, 30)}


def win(cid):
    return WIN.get(cid, (0, avail(cid)))


def barrel(w, h, bulge, cx=960, cy=540):
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
    return [M(x0, y0), Cu((x0 + w * 0.3, y0 - bulge), (x1 - w * 0.3, y0 - bulge), (x1, y0)), Ln(x1, y1),
            Cu((x1 - w * 0.3, y1 + bulge), (x0 + w * 0.3, y1 + bulge), (x0, y1)), {"type": "close"}]


PAGE = hexc('#F4F3F1')
BW0, BH0, BB0 = 1300, 620, 44
Z0, Z1 = 582, 590                                   # zoom to full frame (8 frames, state curve)


# the caption in the card: words in on the VO, out one by one (exit curve)
MS = CAP.with_(size=92, color=DARK)
MSE = MS.with_(size=120)
toks = [(79, 553, 'making', False), (80, WF[80], 'the', False), (81, WF[81], 'smarter', True), (82, WF[82], 'move', False)]
slots = layout([(i, t, em) for i, f, t, em in toks], 540, MS, MSE)
# v7 note #3: on "move" a quick white flicker (572-573), then a cut (574) to a closer framing, which keeps pushing in a
# little (state curve) until the card opens onto the grid.
# v8 note #15: "making the" no longer drops out at the cut (it left a blank before "smarter move"): the closer framing
# is centred on the whole line, so all four words stay, and they fade out word by word, left to right, as the card
# fills the frame.
CUT8 = 574
FX8 = (slots[0][0] + slots[3][0] + slots[3][3]) / 2
FY8 = 540
S8A, S8B = 132, 141


def cam8(lid, a, e):
    b.keys(lid, 'positionX', [(a, FX8, 'hold'), (CUT8, 960, 'hold')], 'c8x')
    b.keys(lid, 'positionY', [(a, FY8, 'hold'), (CUT8, 540, 'hold')], 'c8y')
    b.keys_xy(lid, 'scale', [(a, (100, 100), 'hold'), (CUT8, (S8A, S8A), 'hold')] +
              [(f, (v, v), c) for f, v, c in fnp(CUT8, Z0, lambda t: S8A + (S8B - S8A) * CB_STATE(t))][1:], 'c8s')


flash(572, 85, 'White flicker 85% · frame 572 (v7 #3)')
flash(573, 30, 'White flicker 30% · frame 573 (v7 #3)')
MGC = b.group('Camera · caption (cut to a closer framing on "smarter move" at 574, pushes in)', TYPE, 553, Z0 + 4,
              pos=(FX8, FY8), anchor=(FX8, FY8))
cam8(MGC, 553, Z0 + 4)
MG = b.group('Caption in the card · making the smarter move (in word by word, out word by word)', MGC, 553, Z0 + 4)
move(MG, 'positionX', 553, CUT8, 0, -10, CB_STATE, 'mgd')
for k, ((i, f, t, em), (x, base, st, w)) in enumerate(zip(toks, slots)):
    fo = Z0 - 4 + k                                  # fade-outs left to right: making 578, the 579, smarter 580, move 581
    if em:
        pill(MG, f, x, base, st, w, fo + 4, f'Pill flare · {t}')
        lid = word(MG, f, fo + 4, t, st, (x, base), entry=False)
    else:
        lid = word(MG, f, fo + 4, t, st, (x, base))
    b.keys(lid, 'opacity', [(max(fo, f + 4), 100, 'exit'), (fo + 4, 0, 'exit')], 'mfo')
# the card's geometry when it starts to fill the frame: the camera's framing at Z0
C1X, C1Y = 960 + (960 - FX8) * S8B / 100, 540 + (540 - FY8) * S8B / 100


def zoom_wh(f):
    t = CB_STATE(min(max((f - Z0) / (Z1 - Z0), 0), 1))
    k = S8B / 100
    return (lerp(BW0 * k, 2010, t), lerp(BH0 * k, 1170, t), BB0 * k * (1 - t) ** 1.6, lerp(C1X, 960, t),
            lerp(C1Y, 540, t))
# the grid world, revealed through the card (rect mask follows the card's straight edges)
GM = b.rect('Grid mask · follows the card', S8, Z0, 620, (BW0, BH0), [1, 1, 1, 1], pos=(960, 540))
b.keys(GM, 'scaleX', fnp(Z0, Z1, lambda t: 100 * zoom_wh(Z0 + t * (Z1 - Z0))[0] / BW0), 'gmx')
b.keys(GM, 'scaleY', fnp(Z0, Z1, lambda t: 100 * zoom_wh(Z0 + t * (Z1 - Z0))[1] / BH0), 'gmy')
b.keys(GM, 'positionX', fnp(Z0, Z1, lambda t: zoom_wh(Z0 + t * (Z1 - Z0))[3]), 'gmpx')
b.keys(GM, 'positionY', fnp(Z0, Z1, lambda t: zoom_wh(Z0 + t * (Z1 - Z0))[4]), 'gmpy')
CAM0, ACC, VMAX = 584, 8, 52.0                       # camera: accelerates over 8 frames, then cruises right


def cam_x(f):
    t = f - CAM0
    if t <= 0:
        return 0.0
    if t <= ACC:
        return VMAX * t * t / (2 * ACC)
    return VMAX * ACC / 2 + VMAX * (t - ACC)


GRID = b.group('Video grid (final state) · the camera travels right along an endless stream of clips', S8, Z0, 620)
b.keys(GRID, 'positionX', fnp(CAM0, 620, lambda t: -cam_x(CAM0 + t * (620 - CAM0))), 'gx')
b.keys(GRID, 'opacity', [(Z0, 0, 'enter'), (Z0 + 3, 100, 'enter')], 'go')
b.motion_blur(GRID)
b.mask(GRID, GM)
POOL = ['party_cheer', 'scan_valid', 'aerial1', 'crowd_lawn', 'party_lights', 'pa_varsity', 'aerial2', 'crowd_porch',
        'rotunda', 'crowd_night', 'scan_qr', 'aerial3', 'party_arms', 'pb_selfie', 'lawn', 'crowd_top', 'party_hands',
        'lawn_night', 'grads', 'uva_drone', 'lights3', 'crowd2', 'crowd3', 'lights2']
COLS_W, ROWS, GX0, GY0, GY1, GG = 227, 4, 24, 330, 880, 8
TH = (GY1 - GY0 - GG * (ROWS - 1)) / ROWS
travel = cam_x(620)
ncol = int((W + travel - GX0) // (COLS_W + GG)) + 2
rr = random.Random(77)
kk = 0
for j in range(ncol):
    wx = GX0 + COLS_W / 2 + j * (COLS_W + GG)
    # on-screen window of this column
    vis = [f for f in range(Z0, 620) if -COLS_W < wx - cam_x(f) < W + COLS_W]
    if not vis:
        continue
    fa, fe = vis[0], vis[-1] + 1
    for i in range(ROWS):
        cy = GY0 + TH / 2 + i * (TH + GG)
        f = fa
        while f < fe:
            cid = POOL[kk % len(POOL)]
            kk += 1
            lo, hi = win(cid)
            seg = min(fe - f, max(4, hi - lo))
            off = rr.randint(lo, max(lo, hi - seg))
            clip(cid, GRID, f, f + seg, box=(COLS_W, round(TH)), pos=(wx, cy), off=off, zoom=1.0 + 0.2 * rr.random(),
                 look=dict(dim=0.04, grain=0.08), name=f'tile c{j + 1} r{i + 1} · {cid}')
            f += seg
# the barrel card (created after the grid so it sits under it): opens (enter curve), holds, then zooms with the bulge flattening (one shape per zoom frame)
BC = b.group('White barrel card · opens, then zooms to fill the frame (fisheye flattens)', S8, 553, 620)
BCC = b.group('Camera · card (same cut + push as the caption)', BC, 553, Z0, pos=(FX8, FY8), anchor=(FX8, FY8))
cam8(BCC, 553, Z0)
bar = b.shape('Barrel card (open + hold)', BCC, 553, Z0, barrel(BW0, BH0, BB0), fill=PAGE, pos=(960, 540), anchor=(960, 540))
b.keys(bar, 'scaleY', fnp(553, 559, lambda t: 3 + 97 * CB_ENTER(t)) + [(Z0, 101.5, 'state')], 'bcy')
b.motion_blur(bar)
for f in range(Z0, Z1):
    w, h, bl, zx, zy = zoom_wh(f + 0.5)
    b.shape(f'Barrel card · zoom frame {f} (bulge {bl:.0f} px)', BC, f, f + 1, barrel(w, h, bl, zx, zy), fill=PAGE)
b.rect('Page (card fills the frame)', BC, Z1, 620, (W, H), PAGE, pos=(960, 540))
# the caption above the grid drifts left at 40 % of the camera speed and is nearly out of frame by the cut
CG, _ = cap('83@583:and 84:doubling 85:down 86:on *87:distribution', 583, 620, dark=True, y=190, size=62, esize=78,
            drift=0, name='Caption · and doubling down on distribution (drifts out left with the camera)')
b.keys(CG, 'positionX', fnp(583, 620, lambda t: -0.4 * cam_x(583 + t * 37)), 'cgx')
b.motion_blur(CG)
mosaic(S8, 551, 552, 40, 'Mosaic 40 px · frame 551')
invert(S8, 552, 553, name='Negative (blue) · frame 552')
b.rect('Orange tint (turns blue in the negative)', S8, 552, 553, (W, H), hexc('#FF9A3D', 0.5), pos=(960, 540))
letterbox(S8, 524, 553, 110)
s = clip('meeting', S8, 534, 553, look=dict(dim=0.35))
push(s, 534, 553, 100, 106)
s2 = clip('tanay_stage', S8, 553, Z1, off=27, look=dict(dim=0.35), name='tanay_stage · blurred, behind the card (static: v7 #5)')
b.blur(s2, 18)
s = clip('tanay_stage', S8, 524, 534, look=dict(dim=0.35))
b.keys_xy(s, 'scale', [(524, (108, 108), 'snap'), (526, (102, 102), 'snap'), (534, (105, 105), 'breath')], 'ts')
b.motion_blur(s)
flash(534, 24)

# ================================================================== S9 · 620-779
S9 = scene('S9 · $2B over the Wispr office (ref_type 0:50), then one canvas: growth chart -> Wispr Flow + Doorlist',
           620, 798)
# v5 notes #9 #10 #16: ref_type 0:50 one to one (measured on the reference). The number scrambles through glyphs that
# step down into "$2B" (decelerating, like the ref's 5S 3Q 1O 0N 9M) under a heavy bloom, rising ~90 px into place on
# the enter curve; the bloom eases off once it lands; "valuation" blurs in just under it (baseline 92 px below the
# number's, as in the ref); the block keeps drifting up slowly; hard cut out. No zoom on the text.
NUM2 = Style(NEWS_FAMILY, 'Regular', 375, 400, 72, -10, '#FFFFFF')       # cap height ~268 px, as the ref's "9M"
VAL = Style(NEWS_FAMILY, 'Regular', 77, 400, 36, 0, '#FFFFFF')           # ref subline ~77 px
N_CY = 474
N_BASE = N_CY + NUM2.cap() / 2
G2B = b.group('$2B valuation (TechCrunch, B30) · ref_type 0:50 glyph scramble', TYPE, 620, 643)
b.keys(G2B, 'positionY', fnp(620, 643, lambda t: 90 - 108 * CB_ENTER(t)), 'g2b')
SCR = [(620, 'S0J'), (621, '58H'), (622, '$7G'), (623, '$6F'), (624, '$5E'), (625, '$4D'), (626, '$3C'), (627, '$2B')]
NG = b.group('$2B · glyphs step down into the number', G2B, 620, 643)
for nm, sig, op0, op1 in [('sharp', None, 100, 100), ('tight bloom 14 px', 14, 100, 50),
                          ('wide bloom 52 px', 52, 95, 26)]:
    g = b.group(f'$2B · {nm}', NG, 620, 643)
    if sig:
        b.blur(g, sig)
        b.screen(g)
        b.keys(g, 'opacity', [(620, op0, 'linear')] + fnp(627, 632, lambda t, a_=op0, c_=op1: a_ + (c_ - a_) * CB_STATE(t)),
               'bl')
    else:
        eid = b.blur(g, 5)
        b.effect_keys(g, eid, 'blurriness', [(f, blur_b(5 * (1 - v)), c) for f, v, c in fnp(620, 627, CB_ENTER)])
    for k, (f, txt) in enumerate(SCR):
        f1 = SCR[k + 1][0] if k + 1 < len(SCR) else 643
        x, base = centred(NUM2, txt, 960, N_CY)
        b.text(txt, g, f, f1, txt, NUM2, (x, base))
xv = centred(VAL, 'valuation', 960, 0)[0]
GV = b.group('valuation · blurs in under the number', G2B, 623, 643)
glow_copies(GV, 623, 643, text_maker(623, 643, 'valuation', VAL, (xv, N_BASE + 92)), 8, None, 'valuation', 40)
b.keys(GV, 'opacity', fnp(623, 630, lambda t: 100 * CB_ENTER(t)), 'vo')
eid = b.blur(GV, 6)
b.effect_keys(GV, eid, 'blurriness', [(f, blur_b(6 * (1 - v)), c) for f, v, c in fnp(623, 630, CB_ENTER)])
hud(HUDL, 620, 643, [(420, 840, 'box'), (1500, 830, 'box'), (1660, 280, 'pin')], [(0, 1, 70), (1, 2, -60)], seed=23,
    drift=(-12, 0), op=75)
clip('office_move', S9, 620, 643, look=dict(dim=0.5))

# 643-779: one canvas. v5 #12: no dot pattern or dotted lines, "Growth" in the caption serif (muted), a wider card with
# tight side margins, one dot at the start of the line only, a thin line that tapers to a point at both ends.
# #13: one smooth camera: it rides the head of the line, then pulls out to the whole card on the state curve (no
# overshoot, no repeated zoom). #14: then a single glide right (motion blur) to a minimal pairing: the Wispr Flow logo,
# the Doorlist wordmark joining it, a hairline between them, muted labels on their VO words.
# v6 #9: no cut into the four columns. The pairing and the four columns share one dark ground, one screen apart
# vertically, and the camera tilts down between them (774-796) on a smooth custom ease-in-out (cubic-bezier
# .62,0,.18,1: a gentle start and a long settle; motion blur). The pairing and its caption leave upward; the caption
# and the four columns of S10 arrive from below, each column settling a beat after the one before it.
T9A, T9B = 774, 796
CB_TILT = cubic_bezier(.62, 0, .18, 1)
TILT9 = b.group('Vertical camera (tilts down 774-796: the pairing and its caption leave upward)', S9, 643, 798)
b.keys(TILT9, 'positionY', fnp(T9A, T9B, lambda t: -1080 * CB_TILT(t)), 'tilt')
b.motion_blur(TILT9)
# v7 note #4: the captions on the whole graph canvas are display type: much bigger (112 px, emphasis 134 px), taking
# a big chunk of the top of the frame; same serif, same weight (bold in presence, not in font weight)
DSP = dict(y=172, size=112, esize=134)
cap('91:the *92:fastest 93:way 94:to', 643, 665, **DSP)
cap('95:sustain 96:and 97:catalyze', 665, 692, **DSP)
cap('98:your *99:growth', 692, 704, **DSP)
cap('100:is 101:to *102:acquire 103:a 104:company', 704, 731, **DSP)
cap('105:whose *106:distribution', 731, 753, **DSP)
cap('*107:complements 108:your 109:product', 753, 798, parent=TILT9,
    name='Caption · complements your product (rides the tilt up with the pairing)', **DSP)
CA, CE = 643, 798
LX0, LX1, LY0, LY1 = 200, 1720, 820, 300            # line foot and head (card 100-1820 x 180-900)
_gp = [(LX0 + (LX1 - LX0) * (k / 600), LY0 - (LY0 - LY1) * ((k / 600) ** 2.4)) for k in range(601)]
_cum = [0.0]
for (x0_, y0_), (x1_, y1_) in zip(_gp[:-1], _gp[1:]):
    _cum.append(_cum[-1] + math.hypot(x1_ - x0_, y1_ - y0_))
LTOT = _cum[-1]


def at_len(L):
    """Point and unit tangent at arc length L along the growth line."""
    L = min(max(L, 0.0), LTOT)
    lo, hi = 1, len(_cum) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if _cum[mid] >= L:
            hi = mid
        else:
            lo = mid + 1
    k = lo
    seg = max(1e-6, _cum[k] - _cum[k - 1])
    u = (L - _cum[k - 1]) / seg
    (xa, ya), (xb, yb) = _gp[k - 1], _gp[k]
    return lerp(xa, xb, u), lerp(ya, yb, u), (xb - xa) / seg, (yb - ya) / seg


def draw_r(f):
    return CB_STATE(min(1.0, max(0.0, (f - 645) / 52)))


def taper_cmds(Lv, W=3.2, Lt=300.0, Lh=240.0, n=150):
    """Closed outline of the drawn part of the line: full width W in the middle, smoothly thinning to a point
    over Lt px at the foot and Lh px at the head (so it reads like a pen stroke, not a uniform stroke)."""
    def sm(v):
        v = min(1.0, max(0.0, v))
        return v * v * (3 - 2 * v)
    side_a, side_b = [], []
    for k in range(n + 1):
        s = Lv * k / n
        x, y, tx, ty = at_len(s)
        h = max(0.06, W * (sm(s / Lt) ** 0.8) * (sm((Lv - s) / Lh) ** 0.8) / 2)
        side_a.append((x - ty * h, y + tx * h))
        side_b.append((x + ty * h, y - tx * h))
    poly = side_a + side_b[::-1]
    return [M(*poly[0])] + [Ln(*p) for p in poly[1:]] + [{"type": "close"}]


def ride(f):
    x, y, _, _ = at_len(draw_r(f) * LTOT)
    return x + 120, y - 40                        # lead the head slightly (room to travel into)


lk, zm = [], []
for f, _, _ in fnp(643, 698, lambda t: t):
    z_ride = 250 - 35 * CB_STATE(min(1.0, (f - 643) / 41))
    w = CB_STATE(min(1.0, max(0.0, (f - 684) / 14)))
    rx, ry = ride(f)
    lk.append((f, (lerp(rx, 960, w), lerp(ry, 520, w)), 'linear'))
    zm.append((f, lerp(z_ride, 100, w), 'linear'))
lk.append((704, (960, 520), 'linear'))
lk += [(f, (lerp(960, 3025, v), 520), 'linear') for f, v, _ in fnp(704, 714, CB_STATE)][1:]
lk += [(f, (lerp(3025, 3065, v), 520), 'linear') for f, v, _ in fnp(714, 780, CB_STATE)][1:]
zm.append((780, 100, 'linear'))
CANV = cam_group('Canvas camera (rides the line, pulls out, glides right; motion blur)', TILT9, CA, CE, lk, zm)

# --- the pairing (world x ~3045). v8 note #6 (712-774 "style consistency | too basic"): no longer two logos on black.
# It is built from the video's own language: two footage windows with square corners (as v8 #10/#11 asked of the
# B-roll), the (x, y) tracking marks, the crowd match cut of S4, and the type above.
#   704-714  the camera glides right from the chart onto the Wispr Flow window: the ad's dictation close-up, where
#            the pill types "Nice job, Daveed!" while the VO runs (product = the thing in use)
#   710      "acquire": corner brackets lock onto the empty slot beside it (scale 118 -> 100 % on the enter curve),
#            with an x/y readout and a dotted link from Wispr Flow to the slot
#   723      "company": the Doorlist window wipes open inside the brackets, from its left edge (state curve)
#   736      "distribution": a fast cut through crowds (3 frames each), landing on the crowd from above; the
#            Doorlist wordmark and its "Distribution" label come up under it
#   753      "complements": the brackets let go, the two windows slide together and lock edge to edge (state curve),
#            a hairline draws down the join and a soft light sweeps across both
PY = 520
PLAB = Style(NEWS_FAMILY, 'Regular', 40, 400, 36, 0, '#FFFFFF')
PWW, PWH = 700, 438                       # each window, 16:10
PCX, PWY = 3045, 545                      # centre of the pair (camera lands at 3025 and drifts to 3065)
PG0 = 56                                  # gap before "complements"
WXa, DXa = PCX - (PWW + PG0) / 2, PCX + (PWW + PG0) / 2
WXb, DXb = PCX - PWW / 2, PCX + PWW / 2
LOCK = (753, 762)
LOGO_CY = PWY + PWH / 2 + 66
LAB_B = PWY + PWH / 2 + 146


def muted_label(parent, f, e, txt, cx):
    Gl = b.group(f'label {txt} (caption serif, muted)', parent, f, e)
    x_, b_ = centred(PLAB, txt, cx, 0)
    b.text(txt, Gl, f, e, txt, PLAB, (x_, LAB_B), opacity=50)
    b.keys(Gl, 'opacity', fnp(f, f + 6, lambda t: 100 * CB_ENTER(t)), 'lo')
    b.keys(Gl, 'positionY', fnp(f, f + 6, lambda t: 14 * (1 - CB_ENTER(t))), 'ly')
    return Gl


def pane_group(name, x0, x1, a):
    G = b.group(name, CANV, a, CE, pos=(x0, PWY), anchor=(x0, PWY))
    b.keys(G, 'positionX', fnp(*LOCK, lambda t: lerp(x0, x1, CB_STATE(t))), 'lock')
    return G


# the light that sweeps across both windows as they lock (masked to the locked pair)
GLS = b.group('Soft light sweeping across the locked pair ("complements")', CANV, 755, 770)
b.screen(GLS)
gm = b.rect('sweep mask (the locked pair)', GLS, 755, 770, (2 * PWW, PWH), [1, 1, 1, 1], pos=(PCX, PWY))
b.mask(GLS, gm)
gb = b.rect('sweep band', GLS, 755, 770, (150, PWH * 1.8), [1, 1, 1, 0.16], pos=(PCX - PWW - 200, PWY), rot=14)
b.blur(gb, 34)
b.keys(gb, 'positionX', fnp(755, 770, lambda t: lerp(PCX - PWW - 200, PCX + PWW + 200, CB_STATE(t))), 'sw')
SEAM = b.rect('Hairline down the join', CANV, 755, CE, (2, PWH), [1, 1, 1, 0.5], pos=(PCX, PWY - PWH / 2),
              anchor=(1, 0))
b.keys(SEAM, 'scaleY', fnp(755, 762, lambda t: 100 * CB_ENTER(t)), 'sm')

# the target lock on "acquire" (the HUD's corner brackets, white, 70 %)
GT = b.group('Target lock on "acquire": brackets on the empty slot', CANV, 711, 758, pos=(DXa, PWY),
             anchor=(DXa, PWY), opacity=0)
b.keys_xy(GT, 'scale', [(f, (v, v), c) for f, v, c in fnp(711, 718, lambda t: 118 - 18 * CB_ENTER(t))] +
          [(f, (v, v), c) for f, v, c in fnp(753, 758, lambda t: 100 + 6 * CB_EXIT(t))][1:], 'tl')
b.keys(GT, 'opacity', fnp(711, 716, lambda t: 70 * CB_ENTER(t)) + fnp(753, 758, lambda t: 70 * (1 - CB_EXIT(t))),
       'tlo')
b.shape('corner brackets', GT, 711, 758, bracket_cmds(DXa, PWY, PWW + 36, PWH + 36, 46),
        stroke=([1, 1, 1, 1], 2.4, []))
b.rect('centre dot', GT, 711, 723, (6, 6), [1, 1, 1, 1], pos=(DXa, PWY), radius=3)
for t0 in range(711, 758, 6):
    b.text(f'readout {t0}', GT, t0, min(t0 + 6, 758), f'x: {int(DXa) + (t0 - 711) // 6 * 2}  y: {PWY - (t0 - 711) // 6}',
           HUD_ST, (DXa - PWW / 2 - 18, PWY - PWH / 2 - 30), opacity=95)
hud(CANV, 716, 753, [(WXa + PWW / 2 - 40, PWY - PWH / 2 - 44, 'pin'), (DXa - PWW / 2 + 40, PWY - PWH / 2 - 44, 'pin')],
    [(0, 1, -34)], seed=67, gap=5, op=55, label=False, name='HUD link: Wispr Flow -> the slot (dotted, 55 %)')

GWp = pane_group('Wispr Flow window (product): the dictation pill in use', WXa, WXb, 700)
clip('wf_dict', GWp, 700, CE, box=(PWW, PWH), pos=(WXa, PWY), focus=(1010, 540), look=dict(dim=0.12),
     name='Wispr Flow ad (B04 26.55 s): the pill types "Nice job, Daveed!"')
logo_img(GWp, 700, CE, 'wispr_flow_logo', 'white', 250, (WXa, LOGO_CY), name='Wispr Flow logo (white)')
muted_label(GWp, 716, CE, 'Product', WXa)

GDp = pane_group('Doorlist window (distribution): wipes open on "company", crowds on "distribution"', DXa, DXb, 723)
dm = b.rect('wipe mask (opens from the left edge)', GDp, 723, CE, (PWW, PWH), [1, 1, 1, 1],
            pos=(DXa - PWW / 2, PWY), anchor=(0, PWH / 2))
b.keys(dm, 'scaleX', fnp(723, 731, lambda t: 100 * CB_STATE(t)), 'wp')
GDc = b.group('Doorlist window footage', GDp, 723, CE)
b.mask(GDc, dm)
DSEQ = [('party_arms', 723, 736, 2), ('cm01', 736, 739, 0), ('cm03', 739, 742, 0), ('cm05', 742, 745, 0),
        ('cm07', 745, 748, 0), ('cm09', 748, 751, 0), ('crowd_top', 751, CE, 4)]
for cid_, f0, f1, off_ in DSEQ:
    clip(cid_, GDc, f0, f1, box=(PWW, PWH), pos=(DXa, PWY), off=off_, look=dict(dim=0.16),
         name=f'{cid_} · frames {f0}-{f1 - 1}')
GDl = b.group('Doorlist wordmark + label (come up on "distribution")', GDp, 736, CE)
b.keys(GDl, 'opacity', fnp(736, 743, lambda t: 100 * CB_ENTER(t)), 'dlo')
b.keys(GDl, 'positionY', fnp(736, 743, lambda t: 16 * (1 - CB_ENTER(t))), 'dly')
logo_img(GDl, 736, CE, 'doorlist_wordmark', 'white', 236, (DXa, LOGO_CY), name='Doorlist wordmark (white)')
muted_label(GDl, 738, CE, 'Distribution', DXa)

# v8 note #2: between the pairing and the four columns below it, three minimal arrows pointing down (a column of
# small chevrons, brighter toward the bottom) come up one after another just before the camera tilts down past them
# (on the canvas, so above its ground; world y = screen y - 20 before the tilt; x 3065 = the screen centre once the
# camera's drift has settled at 780)
for k, yk in enumerate((1038, 1078, 1118)):
    f_ = 766 + 3 * k
    Ga = b.group(f'Down arrow {k + 1} of 3', CANV, f_, CE)
    b.keys(Ga, 'opacity', fnp(f_, f_ + 6, lambda t, o_=(45, 70, 95)[k]: o_ * CB_ENTER(t)), 'ao')
    b.keys(Ga, 'positionY', fnp(f_, f_ + 6, lambda t: -10 * (1 - CB_ENTER(t))), 'ay')
    b.shape('chevron (down)', Ga, f_, CE, [M(3065 - 13, yk - 6), Ln(3065, yk + 6), Ln(3065 + 13, yk - 6)],
            stroke=([1, 1, 1, 1], 2.2, []))

# --- growth chart card (ref_type 1:09-1:12)
GC = b.group('Growth chart: one thin tapered line draws up from the start dot, the origin of its X and Y axes', CANV,
             CA, 716)
SD = b.group('Start dot (the only dot on the line)', GC, 644, 716, pos=(LX0, LY0), anchor=(LX0, LY0))
b.keys_xy(SD, 'scale', [(f, (v, v), c) for f, v, c in fnp(644, 650, lambda t: 50 + 50 * CB_ENTER(t))], 'sd')
b.keys(SD, 'opacity', fnp(644, 649, lambda t: 100 * CB_ENTER(t)), 'sdo')
for sig, op in [(None, 100), (8, 70)]:
    d = b.rect('dot' + (' glow' if sig else ''), SD, 644, 716, (14, 14), [1, 1, 1, 1], pos=(LX0, LY0), radius=7,
               opacity=op)
    if sig:
        b.blur(d, sig)
        b.screen(d)
for nm, sig, op in [('Line (tapered, 3.2 px at its widest)', None, 100), ('Line glow 6 px', 6, 60)]:
    CV = b.group(nm, GC, 646, 716, opacity=op)
    if sig:
        b.blur(CV, sig)
        b.screen(CV)
    for f in range(646, 698):
        e_ = f + 1 if f < 697 else 716
        b.shape(f'line · frame {f}', CV, f, e_, taper_cmds(draw_r(f) * LTOT), fill=[1, 1, 1, 1])
# v6 #8: "Growth" in Inter, tightly tracked, dimmer
GLAB = Style(INTER_FAMILY, 'SemiBold', 42, 600, 32, -45, '#FFFFFF')
b.text('label Growth (Inter, tight, dim)', GC, CA, 716, 'Growth', GLAB, (LX0 + 26, 262), opacity=32)
# v6 #22: no card. An X axis and a Y axis draw out of the start dot, which is their origin (0, 0); small ticks land
# as each axis passes them; then the (x, y) tracking lines: a dotted drop line and a dotted reach line from the head
# of the growth line to each axis, and a pin with an "x: y:" readout measured from the origin, riding the head.
AX_X1, AX_Y1 = 1790, 214
AXC = [1, 1, 1, 0.36]
GAX = b.group('Axes: X and Y out of the origin (the start dot)', GC, 645, 716)
p_ax = lambda f: CB_ENTER(min(1.0, max(0.0, (f - 645) / 14)))
for nm, cmds in [('X axis', [M(LX0, LY0), Ln(AX_X1, LY0)]), ('Y axis', [M(LX0, LY0), Ln(LX0, AX_Y1)])]:
    ax = b.shape(nm, GAX, 645, 716, cmds, stroke=(AXC, 2, []), trim=(0, 0, 0))
    b.keys(ax, 'trimEnd', fnp(645, 659, lambda t: 100 * CB_ENTER(t)), 'ax')
for nm, (x_, y_), (dx_, dy_) in [('X axis arrow', (AX_X1 - 2, LY0), (1, 0)), ('Y axis arrow', (LX0, AX_Y1 + 2), (0, -1))]:
    ch = chevron(GAX, 657, 716, x_, y_, dx_, dy_, size=10, name=nm, op=0)
    b.keys(ch, 'opacity', [(657, 0, 'enter'), (662, 45, 'enter')], 'axa')
ticks = [('x', LX0 + 130 * k, LY0, (LX0 + 130 * k - LX0) / (AX_X1 - LX0)) for k in range(1, 12)] + \
        [('y', LX0, LY0 - 118 * k, 118 * k / (LY0 - AX_Y1)) for k in range(1, 6)]
for axn, x_, y_, q in ticks:
    f_ = next(f / 2 for f in range(2 * 645, 2 * 716) if p_ax(f / 2) >= q)
    cmd = [M(x_, y_), Ln(x_, y_ + 9)] if axn == 'x' else [M(x_, y_), Ln(x_ - 9, y_)]
    tk = b.shape(f'{axn} tick', GAX, f_, 716, cmd, stroke=([1, 1, 1, 0.3], 2, []))
    b.keys(tk, 'opacity', [(f_, 0, 'enter'), (f_ + 3, 100, 'enter')], 'tk')
for t_, (x_, y_) in [('x', (AX_X1 + 16, LY0 + 6)), ('y', (LX0 - 5, AX_Y1 - 16))]:
    lb = b.text(f'axis label {t_}', GAX, 659, 716, t_, HUD_ST, (x_, y_), opacity=0)
    b.keys(lb, 'opacity', [(659, 0, 'enter'), (665, 55, 'enter')], 'axl')
HD = lambda f: at_len(draw_r(f) * LTOT)[:2]
GXY = b.group('(x, y) tracking lines on the head of the line (HUD, 60 %)', GC, 648, 716, opacity=60)
b.keys(GXY, 'opacity', fnp(648, 655, lambda t: 60 * CB_ENTER(t)), 'xyo')
frames_ = [f for f, _, _ in fnp(648, 698, lambda t: t)]
drop = b.shape('drop line to the X axis (dotted)', GXY, 648, 716, [M(0, LY0), Ln(0, AX_Y1)],
               stroke=([1, 1, 1, 0.8], 2.2, [0.01, 9]), trim=(0, 0, 0))
b.keys(drop, 'positionX', [(f, HD(f)[0], 'linear') for f in frames_], 'dpx')
b.keys(drop, 'trimEnd', [(f, 100 * (LY0 - HD(f)[1]) / (LY0 - AX_Y1), 'linear') for f in frames_], 'dpt')
reach = b.shape('reach line to the Y axis (dotted)', GXY, 648, 716, [M(LX0, 0), Ln(AX_X1, 0)],
                stroke=([1, 1, 1, 0.8], 2.2, [0.01, 9]), trim=(0, 0, 0))
b.keys(reach, 'positionY', [(f, HD(f)[1], 'linear') for f in frames_], 'rpy')
b.keys(reach, 'trimEnd', [(f, 100 * (HD(f)[0] - LX0) / (AX_X1 - LX0), 'linear') for f in frames_], 'rpt')
PIN = b.group('pin + readout (rides the head)', GXY, 648, 716)
b.keys(PIN, 'positionX', [(f, HD(f)[0], 'linear') for f in frames_], 'pnx')
b.keys(PIN, 'positionY', [(f, HD(f)[1], 'linear') for f in frames_], 'pny')
b.rect('pin square', PIN, 648, 716, (16, 16), [1, 1, 1, 0], pos=(0, 0), fill=False, stroke=([1, 1, 1, 1], 2.2))
for f in range(648, 699):
    hx, hy = HD(f)
    b.text(f'readout {f}', PIN, f, f + 1 if f < 698 else 716, f'x: {int(hx - LX0)}  y: {int(LY0 - hy)}', HUD_ST,
           (18, 34), opacity=95)
# v7 notes #9 #10: a super subtle dotted background on the canvas (white dots, 10 %, 40 px apart), world-locked: it
# rides every camera move (the ride, the pull-out, the glide right, the tilt down) as part of the place. It stops at
# the canvas's lower edge, where S10's own grid takes over in the same phase (no seam on the tilt).
asset('img-dots-canvas', 'image', ROOT + '/source/textures/dotgrid_white_canvas_4640x1380.png')
still('Dotted background (world-locked, source/textures/dotgrid_white_canvas_4640x1380.png)', CANV, CA, CE,
      'img-dots-canvas', (4640, 1380), (4640, 1380), (2000, 370))
b.rect('Canvas ground (ends on the tilt: S10 holds the same ground)', CANV, CA, 780, (7000, 5000), hexc('#060608'),
       pos=(2000, 1100))


# ================================================================== S10 · 780-822
# v5 #20: ref_type 0:51 card switch one to one, with four columns. A row of portrait cards on #111 rises into place on a
# long exponential ease-out; inside each card the picture switches on a fast 2-3 frame grid (100 ms), every card on its
# own beats, one card holding still (as in the ref); a small white six-point star at the centre of each card; black and
# white like the ref; hard cut in and out, no HUD. The pictures are Doorlist's world: its App Store screens (B38-B43),
# door scans, VALID screens, parties and campus crowds. Caption above the cards, with the Doorlist wordmark in place of
# the word "Doorlist"; no big icon.
# v6 #9: the caption and the columns arrive from below with the tilt (see S9), on the same ground.
# v6 #10: on "Doorlist" (806) a very quick white flash and flicker, and the picture jumps to a closer framing (110 %),
# then keeps a slow push. v6 #11: out of it, one whip right (817-829, ease-in-out expo, motion blur) that carries
# straight into the S11 track, which only ever moves right.
E10 = 829
S10 = scene('S10 · "That\'s exactly what [doorlist] is": four-card picture switch (ref_type 0:51)', 780, E10)
# v8 note #3: the move out is now a travel along the green line (815-829, cubic-bezier .5,0,.15,1: it builds,
# then decelerates onto the Cartesia card), not an expo whip
TR0 = 815
CB_TRAVEL = cubic_bezier(.5, 0, .15, 1)
WHIP10 = b.group('Travel right along the green line (815-829): the four columns leave left as the track arrives',
                 S10, 780, E10)
b.keys(WHIP10, 'positionX', fnp(TR0, E10, lambda t: -1920 * CB_TRAVEL(t)), 'wh10')
b.motion_blur(WHIP10)
CAM10 = b.group('Camera: arrives from below with the tilt, punch-in on "Doorlist"', WHIP10, 780, E10, pos=(960, 540),
                anchor=(960, 540))
b.keys(CAM10, 'positionY', [(f, 540 + 1080 * (1 - CB_TILT((f - T9A) / (T9B - T9A))), 'linear')
                            for f, _, _ in fnp(780, T9B, lambda t: t)], 'tl10')
b.keys_xy(CAM10, 'scale', [(780, (100, 100), 'linear'), (806, (110, 110), 'hold'), (E10, (112.5, 112.5), 'state')], 'pz10')
b.motion_blur(CAM10)
flash(806, 75, 'White flash 75 % on "Doorlist" (punch-in)')
flash(808, 30, 'White flicker 30 % (after the punch-in)')
CW10, CH10, CG10, CY10 = 286, 405, 15, 612
CXS = [960 + (k - 1.5) * (CW10 + CG10) for k in range(4)]
CAP10 = CAP.with_(size=60)
Y10 = 300
LW10 = 214
LH10 = LW10 * 532 / 2400
toks10 = [("That's", WF[110]), ('exactly', WF[111]), ('what', WF[112]), (None, WF[113]), ('is.', WF[114])]
sp10 = CAP10.advance(' ')
w10 = [CAP10.advance(t) if t else LW10 for t, _ in toks10]
x10 = 960 - (sum(w10) + sp10 * (len(w10) - 1)) / 2
base10 = Y10 + CAP10.cap() / 2
nm10 = "Caption · That's exactly what [doorlist wordmark] is."
# v8 note #7: the whole scene (caption + four columns) is 1.34x bigger: one uniform scale, so the spacing and the
# animation inside it are unchanged; it now spans 1593 px of the frame (was 1189). The dotted ground is not scaled.
SC10 = b.group('Scene scale x1.34 (v8 #7): caption + columns, spacing and motion unchanged', CAM10, 780, E10,
               pos=(960, 548), anchor=(960, 542), scale=(134, 134))
G10 = b.group(nm10, SC10, 780, E10)
LINES.append((CAM10, 548 + (Y10 - 542) * 1.34, 780, E10, nm10))
b.keys(G10, 'positionX', [(780, 0, 'glide'), (E10, -12, 'glide')], 'drift')
for (t, f), w_ in zip(toks10, w10):
    if t:
        word(G10, f, E10, t, CAP10, (x10, base10))
    else:
        cy_ = base10 - LH10 * 0.98 + LH10 / 2
        GL = logo_img(G10, f, E10, 'doorlist_wordmark', 'white', LW10, (x10 + LW10 / 2, cy_),
                      name='Doorlist wordmark in place of the word "Doorlist"')
        b.effect(GL, {"type": "dropShadow", "enabled": True, "blendMode": "normal", "blurRadius": 14,
                      "color": [1, 1, 1, 0.5], "offset": [0, 0], "spreadRadius": 0})
        b.keys(GL, 'opacity', [(f, 45, 'glide'), (f + 3, 100, 'glide')], 'w')
        eid = b.blur(GL, 3)
        b.effect_keys(GL, eid, 'blurriness', [(f, blur_b(3), 'glide'), (f + 3, 0.0, 'glide')])
    x10 += w_ + sp10

ROW = b.group('Card row (four columns, black and white)', SC10, 780, E10)
b.effect(ROW, {"type": "hueSaturation", "hue": 0.0, "saturation": -100.0, "lightness": 0.0})
COLS = []
for k in range(4):                     # follow-through: each column trails the camera a little, settling in turn
    Gk = b.group(f'Column {k + 1} (settles {2 * k} frames after column 1)', ROW, 780, E10)
    b.keys(Gk, 'positionY', fnp(784 + 2 * k, 800 + 2 * k, lambda t, d_=70 + 30 * k: d_ * (1 - CB_ENTER(t))), 'col')
    COLS.append(Gk)


def star6(cx, cy, r0=11.0, r1=2.3):
    pts = []
    for k in range(12):
        a_ = math.radians(-90 + 30 * k)
        r_ = r0 if k % 2 == 0 else r1
        pts.append((cx + r_ * math.cos(a_), cy + r_ * math.sin(a_)))
    return [M(*pts[0])] + [Ln(*p) for p in pts[1:]] + [{"type": "close"}]


for k, cx_ in enumerate(CXS):
    b.shape(f'Star · card {k + 1}', COLS[k], 780, E10, star6(cx_, CY10), fill=[1, 1, 1, 0.95])
APP = {'B38': 'Invite via iMessage', 'B39': 'Notify guests', 'B40': 'Replace wristbands, run the door',
       'B41': 'Host free or paid events', 'B42': 'Track RSVPs', 'B43': 'See what your friends are up to'}
for n_ in APP:
    asset(f'img-{n_}', 'image', ROOT + f'/source/broll/{n_}.jpg')
STILLS10 = {'st_crowd': 'Party crowd', 'st_dance': 'Party, hands up', 'st_lights': 'Glow party', 'st_porch': 'Porch party'}
for n_ in STILLS10:
    asset(f'img-{n_}', 'image', ROOT + f'/source/selects_v3/stills/{n_}.png')
CLIPS10 = ['party_cheer', 'scan_qr', 'party_hands', 'scan_valid', 'party_arms', 'crowd_night', 'party_lights',
           'pa_varsity', 'crowd_top', 'pb_selfie', 'crowd_lawn', 'crowd_porch', 'crowd2', 'crowd3']
SRC10 = ([('app', n_) for n_ in APP if n_ != 'B40'] + [('still', n_) for n_ in STILLS10] +
         [('clip', c_) for c_ in CLIPS10])
beats10 = [780]
while beats10[-1] < E10:
    beats10.append(beats10[-1] + (2 if len(beats10) % 2 else 3))
beats10 = [f for f in beats10 if f < E10] + [E10]
rr10 = random.Random(2026)
showing = {}
for k, cx_ in enumerate(CXS):
    if k == 1:          # the ref keeps one card still the whole shot: Doorlist's door-scan screen
        still(f'Card {k + 1} · B40 Doorlist app: replace wristbands, run the door (holds)', COLS[k], 780, E10, 'img-B40',
              (600, 1298), (CW10, CH10), (cx_, CY10), focus=(300, 760))
        continue
    segs = []
    for f0, f1 in zip(beats10[:-1], beats10[1:]):
        if segs and rr10.random() < 0.25 and f1 - segs[-1][0] <= 5:
            segs[-1][1] = f1                    # this card skips a beat (each card switches on its own)
        else:
            segs.append([f0, f1])
    for f0, f1 in segs:
        busy = {showing.get((j, f0)) for j in range(4)}
        pick = rr10.choice([s_ for s_ in SRC10 if s_ not in busy])
        for f_ in range(f0, f1):
            showing[(k, f_)] = pick
        kind, nm_ = pick
        if kind == 'app':
            still(f'Card {k + 1} · {nm_} Doorlist app: {APP[nm_]} · frames {f0}-{f1 - 1}', COLS[k], f0, f1, f'img-{nm_}',
                  (600, 1298), (CW10, CH10), (cx_, CY10), focus=(300, 760))
        elif kind == 'still':
            still(f'Card {k + 1} · {STILLS10[nm_]} · frames {f0}-{f1 - 1}', COLS[k], f0, f1, f'img-{nm_}', (960, 540),
                  (CW10, CH10), (cx_, CY10), focus=(480 + rr10.randint(-150, 150), 270))
        else:
            lo, hi = win(nm_)
            off = rr10.randint(lo, max(lo, hi - (f1 - f0) - 1))
            clip(nm_, COLS[k], f0, f1, box=(CW10, CH10), pos=(cx_, CY10), off=off, look=dict(dim=0.12),
                 focus=(CL[nm_]['w'] / 2 + rr10.randint(-200, 200) * CL[nm_]['w'] / 1920, CL[nm_]['h'] / 2),
                 name=f'Card {k + 1} · {nm_} · frames {f0}-{f1 - 1}')
# v7 note #11: the same super subtle dotted background under the four columns, carried by the camera (it arrives
# with the tilt, in phase with the canvas grid above it, and takes the punch-in and the whip)
asset('img-dots-s10', 'image', ROOT + '/source/textures/dotgrid_white_s10_2320x1200.png')
still('Dotted background (world-locked, source/textures/dotgrid_white_s10_2320x1200.png)', CAM10, 780, E10,
      'img-dots-s10', (2320, 1200), (2320, 1200), (960, 600))
# v8 note #3: the green ECG line appears here, under the columns: it draws on from the left edge (798-809, enter
# curve) with a bright head, then the camera travels along it to the right into S11, where it continues
ECG_SY = 1000                                        # its screen y, shared with S11
ECG_G = hexc('#46FF8C')
EL10 = b.group('Green ECG line: draws on from the left (798-809), then carries the travel into S11', WHIP10, 798, E10)
l10 = [M(-40, ECG_SY), Ln(1380, ECG_SY), Ln(1410, ECG_SY - 24), Ln(1440, ECG_SY + 10), Ln(1462, ECG_SY),
       Ln(1920, ECG_SY)]
for sig, op in [(None, 100), (8, 100), (26, 70)]:
    s_ = b.shape('ecg (S10)' + (f' glow {sig}px' if sig else ''), EL10, 798, E10, l10, stroke=(ECG_G, 5, []),
                 opacity=op, trim=(0, 0, 0))
    b.keys(s_, 'trimEnd', fnp(798, 809, lambda t: 100 * CB_ENTER(t)), 'e10')
    if sig:
        b.blur(s_, sig)
        b.screen(s_)
HDG = b.group('line head (bright dot riding the draw-on)', EL10, 798, 811)
b.keys(HDG, 'positionX', fnp(798, 809, lambda t: -40 + 1980 * CB_ENTER(t)), 'hx')
b.keys(HDG, 'opacity', [(798, 100, 'enter'), (806, 100, 'exit'), (811, 0, 'exit')], 'ho')
b.rect('head', HDG, 798, 811, (12, 12), [1, 1, 1, 1], pos=(0, ECG_SY), radius=6)
hg_ = b.rect('head glow', HDG, 798, 811, (60, 60), ECG_G[:3] + [0.9], pos=(0, ECG_SY), radius=30)
b.blur(hg_, 14)
b.screen(hg_)
ground(WHIP10, 780, E10, hexc('#060608'), 'Ground #060608 (the same ground as the pairing above it)')

# ================================================================== S11 · 823-889
# v5 #15: the same idea (one track along a green ECG line: Cartesia -> The Verge -> the AI Pin -> the clock), but the
# camera now only ever moves right: each move is a state-curve glide (cubic-bezier .4,0,.2,1) with motion blur, laid
# over a slow constant drift so it never stops dead or jumps back; no zoom bumps, no card flips, no cut into the clock
# (the clock sits further along the same line and the camera glides onto it before its tunnel push).
# v6 #11: the track arrives on the S10 whip (817-829, the same ease-in-out expo), so the two shots are one move right.
# v6 #12: the glides are longer (13-14 frames instead of 6-7) on a slower curve with a long deceleration tail
# (cubic-bezier .45,0,.12,1), so each one drags out the "becoming slow" part. v6 #13: the ECG line simply stops after
# the AI Pin; it no longer runs on into the clock, and the clock's green ring is gone. v6 #19: arrow hands, thinner;
# the three numeral rings push at their own speeds one after another (outer first) for a tunnel feel. v6 #14: "for a
# year or two" sits in four spots on the corners of a square, appearing top left, top right, bottom left, bottom right.
TA0 = TR0                                       # v8 #3: the track arrives on the travel (815)
S11 = scene('S11 · Competitors: one camera track right along an ECG line into the clock tunnel', TA0, 890)
WHIP11 = b.group('Travel in from the right (815-829) along the green line: the track arrives as the four columns leave', S11, TA0, 890)
b.keys(WHIP11, 'positionX', fnp(TR0, 829, lambda t: 1920 * (1 - CB_TRAVEL(t))), 'wh11')
b.motion_blur(WHIP11)
cap('115:Raising 116:money', 823, 838, y=112, flick=True, shadow=True, parent=WHIP11,
    name='Caption · Raising money (arrives with the whip)')
cap('117:can 118:keep 119:a', 838, 848, y=112, shadow=True)
cap('120:competitor *121:alive', 848, 870, y=112, shadow=True)
SQ = 330                                        # half side of the square the four spots sit on
QSP = [('122:for 123:a', 960 - SQ, 540 - SQ), ('*124:year', 960 + SQ, 540 - SQ), ('125:or', 960 - SQ, 540 + SQ),
       ('126:two', 960 + SQ, 540 + SQ)]
QSG = b.group('Caption · for a year or two: four spots on a square (TL, TR, BL, BR)', TYPE, 870, 890)
for spec_, qx, qy in QSP:
    words_ = ' '.join(t for _, _, t, _, _ in parse3(spec_))
    Gs_ = b.group(f'spot ({qx}, {qy}) · {words_}', QSG, 870, 890)
    cap(spec_, 870, 890, y=qy, cx=qx, shadow=True, drift=0, parent=Gs_, name=f'Caption · {words_}')
TA, TE = 823, 890
KX, VX, PX, CLX = 960, 2900, 4800, 6700
DRIFT = 2.5
CB_TRACK = cubic_bezier(.45, 0, .12, 1)
MOVES = [(831, 845), (848, 861), (863, 876)]
HOLDS = [(829, KX), (846.5, VX), (862, PX), (880, CLX)]
x0_ = KX - DRIFT * (HOLDS[0][0] - TA)
DIST = []
for (fh, xh), (m0, m1) in zip(HOLDS[1:], MOVES):
    DIST.append(xh - (x0_ + DRIFT * (fh - TA) + sum(DIST)))


def track_x(f):
    return x0_ + DRIFT * (f - TA) + sum(d * CB_TRACK(min(1.0, max(0.0, (f - m0) / (m1 - m0))))
                                       for d, (m0, m1) in zip(DIST, MOVES))


lk = [(f, (track_x(f), 520), 'linear') for f, _, _ in fnp(TA0, TE, lambda t: t)]
zm = [(TA0, 100, 'linear'), (TE, 100, 'linear')]
TRK = cam_group('Track camera (always moving right: long-tail glides on a slow drift, motion blur)', WHIP11, TA0, TE,
                lk, zm)


def seen(xw, half):
    fs_ = [f for f in range(TA0, TE) if abs(track_x(f) - xw) < 960 + half + 40 or abs(track_x(f + 1) - xw) < 960 + half + 40]
    return fs_[0], fs_[-1] + 1


ECG_Y = ECG_SY - 20                             # world y (the track camera looks at y 520 = screen 540)
ECG_X0 = track_x(TR0) - 960                     # meets the S10 line's right end exactly as the travel starts
ecg = [(ECG_X0, 0), (1500, 0), (1560, -26), (1600, 0), (2000, 0), (2050, 40), (2090, -120), (2130, 60), (2170, 0),
       (3500, 0), (3560, -26), (3600, 0), (PX - 150, 0), (PX - 110, 34), (PX - 70, -300), (PX - 20, 170), (PX + 30, 0),
       (PX + 140, 0), (PX + 190, -50), (PX + 250, 0), (PX + 420, 0)]          # v6 #13: stops after the Pin
ecmd = [M(ecg[0][0], ECG_Y)] + [Ln(x_, ECG_Y + y_) for x_, y_ in ecg[1:]]
x_total = ecg[-1][0] - ecg[0][0]


_ecum = [0.0]
for (xa_, ya_), (xb_, yb_) in zip(ecg[:-1], ecg[1:]):
    _ecum.append(_ecum[-1] + math.hypot(xb_ - xa_, yb_ - ya_))


def head_pct(xw):
    """Trim percentage (by arc length) that puts the line's head at world x xw."""
    if xw <= ecg[0][0]:
        return 0.0
    for k in range(1, len(ecg)):
        if xw <= ecg[k][0]:
            u = (xw - ecg[k - 1][0]) / max(1e-6, ecg[k][0] - ecg[k - 1][0])
            return 100 * (_ecum[k - 1] + u * (_ecum[k] - _ecum[k - 1])) / _ecum[-1]
    return 100.0


EL = b.group('ECG line (green, glowing): its head runs just ahead of the camera, then stops after the Pin', TRK, TA0,
             TE)
for sig, op in [(None, 100), (8, 100), (26, 70)]:
    s_ = b.shape('ecg' + (f' glow {sig}px' if sig else ''), EL, TA0, TE, ecmd, stroke=(hexc('#46FF8C'), 5, []), opacity=op,
                 trim=(0, 0, 0))
    b.keys(s_, 'trimEnd', [(f, head_pct(v[0] + 700), 'linear') for f, v, c in lk], 'ecg')
    if sig:
        b.blur(s_, sig)
        b.screen(s_)
CARDLBL = Style(INTER_FAMILY, 'Medium', 26, 500, 32, 30, '#FFFFFF')


def track_card(cid, size, x_, label, rad=22):
    a, e = seen(x_, size[0] / 2)
    off = max(-10, min(0, avail(cid) - (e - a)))
    g_ = card(TRK, a, e, size, (x_, 520), lambda G, box, pos: clip(cid, G, a, e, box=box, pos=pos, off=off, look=dict(dim=0.1)),
              radius=rad, name=f'Track card · {label}')
    b.text('label ' + label, TRK, a, e, label, CARDLBL, (x_ - size[0] / 2, 520 + size[1] / 2 + 46), opacity=70)
    return g_


track_card('pin', (400, 711), PX, 'HUMANE AI PIN', 18)
track_card('verge', (470, 659), VX, 'THE VERGE', 18)
track_card('cartesia', (1080, 608), KX, 'CARTESIA · $100,000,000')
hud(TRK, 852, 866, [(PX - 240, 300, 'box'), (PX + 260, 700, 'pin')], [(0, 1, 160)], orbits=[(PX, 520, 900, 300, -6)],
    seed=47, op=75)
hud(TRK, 824, 836, [(KX - 520, 230, 'pin'), (KX + 520, 800, 'box')], [(0, 1, -120)], seed=53, op=70)
ROMAN = ['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']
# the clock (ref_pacing 0:57) further along the track: no ring joins it to the line any more (v6 #13); the tunnel push
CA11, CE11 = seen(CLX, 760)
CLK = b.group('Clock tunnel: Roman numeral rings push in at their own speeds, arrow hands spin', TRK, CA11, TE,
              pos=(CLX, 520), anchor=(CLX, 520))
b.keys_xy(CLK, 'scale', [(CA11, (70, 70), 'linear')] + [(f, (v, v), c) for f, v, c in
                                                         fnp(871, 889, lambda t: 70 + 140 * CB_EXIT(t))], 'clk')
b.keys(CLK, 'rotation', fnp(871, 889, lambda t: -8 + 30 * CB_STATE(t)), 'clr')


def arrow_hand(L, w, hw, hl, tail):
    """Slim arrow pointing up from the hub: a thin shaft, a notched arrowhead and a short counterweight tail."""
    y_join = -(L - hl * 0.72)
    pts = [(-w / 2, tail), (-w / 2, y_join), (-hw / 2, -(L - hl)), (0, -L), (hw / 2, -(L - hl)), (w / 2, y_join),
           (w / 2, tail)]
    return [M(CLX + pts[0][0], 520 + pts[0][1])] + [Ln(CLX + x_, 520 + y_) for x_, y_ in pts[1:]] + [{"type": "close"}]


for hand, (L, w, hw, hl, tail), turns in [('hour', (172, 4.2, 20, 38, 30), 0.6), ('minute', (262, 2.6, 16, 34, 40), 2.2)]:
    hg = b.group(f'{hand} hand (arrow)', CLK, CA11, TE, pos=(CLX, 520), anchor=(CLX, 520))
    b.shape(f'{hand} hand', hg, CA11, TE, arrow_hand(L, w, hw, hl, tail), fill=[1, 1, 1, 0.95])
    sh_ = b.shape(f'{hand} hand shadow', hg, CA11, TE, arrow_hand(L, w, hw, hl, tail), fill=[0, 0, 0, 0.6],
                  pos=(3, 4))
    b.blur(sh_, 4)
    b.keys(hg, 'rotation', fnp(CA11, 889, lambda t, n_=turns: 360 * n_ * CB_STATE(t)), 'hand')
b.rect('hub pin', CLK, CA11, TE, (7, 7), hexc('#050806'), pos=(CLX, 520), radius=3.5)
b.rect('hub', CLK, CA11, TE, (18, 18), [1, 1, 1, 1], pos=(CLX, 520), radius=9)
b.rect('hub ring', CLK, CA11, TE, (30, 30), [1, 1, 1, 0], pos=(CLX, 520), radius=15, fill=False,
       stroke=([1, 1, 1, 0.5], 1.5))
# v6 #19: each ring pushes out at its own speed, one after another (outer first, it is nearest), on an ease-in-out,
# with a slight counter-turn of its own; subtle on top of the clock's single push
RING_PUSH = [(300, 44, 80, 875, 0.08, 3.0), (520, 64, 55, 873, 0.16, -4.0), (820, 96, 35, 871, 0.26, 5.0)]
CB_RING = cubic_bezier(.55, 0, .25, 1)
for ring, (rad, size, op, r0, amp, turn) in enumerate(RING_PUSH):
    RG = b.group(f'ring {ring + 1} (r {rad}): pushes +{int(amp * 100)} % from frame {r0}', CLK, CA11, TE,
                 pos=(CLX, 520), anchor=(CLX, 520))
    b.keys_xy(RG, 'scale', [(CA11, (100, 100), 'linear')] +
              [(f, (v, v), c) for f, v, c in fnp(r0, 890, lambda t, a_=amp: 100 * (1 + a_ * CB_RING(t)))], 'rgs')
    b.keys(RG, 'rotation', [(CA11, 0, 'linear')] + fnp(r0, 890, lambda t, d_=turn: d_ * CB_RING(t)), 'rgr')
    st = Style(NEWS_FAMILY, 'Regular', size, 400, 36, 0, '#46FF8C')
    for k, rn in enumerate(ROMAN):
        th = math.radians(k * 30 - 90 + ring * 15)
        x, y = CLX + rad * math.cos(th), 520 + rad * math.sin(th)
        tx, tb = centred(st, rn, x, y)
        b.text(f'ring {ring + 1} · {rn}', RG, CA11, TE, rn, st, (tx, tb), opacity=op)
    b.rect(f'ring {ring + 1} circle', RG, CA11, TE, (2 * rad + 120, 2 * rad + 120), [1, 1, 1, 0], pos=(CLX, 520),
           radius=rad + 60, fill=False, stroke=(hexc('#46FF8C')[:3] + [op / 300], 2))
# v7 note #13: the clock is no longer golden: its glow, numerals and rings take the ECG line's green (#46FF8C)
b.rect('Green glow (the ECG green)', TRK, CA11, TE, (1600, 1600), ECG_G[:3] + [0], pos=(CLX, 520),
       gradient=grad_radial((1600, 1600), ECG_G[:3] + [0.20], ECG_G[:3] + [0.0]))
tg = []
for y_ in range(-400, 1500, 90):
    for x_ in range(-800, 6000, 90):
        tg += [M(x_, y_), Ln(x_ + 0.01, y_)]
b.shape('Track dot grid (world)', TRK, TA0, TE, tg, stroke=([1, 1, 1, 0.08], 4, []))
b.rect('Track ground', TRK, TA0, TE, (12400, 3000), hexc('#050806'), pos=(2400, 520))

# ================================================================== S12 · 890-987
S12 = scene('S12 · Payoff: grads, the Wispr team under a ref_type 1:24 caption, the campus map keeps lighting, Lawn at night',
            890, END)
cap('127:The *128:distribution', 890, 908, flick=True)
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
# v5 #21: no logo lock-up or its impact (flash, halo rings, mosaic hits) over the team; the B-roll stays. The caption is
# ref_type 1:24 one to one, centred: serif ~92 px, each word rises ~36 px out of a blur into place on the enter curve as
# it is spoken, the two halves ("That Wispr" | "is buying today?") drift apart, accelerating, until a hard cut. White
# with a soft shadow because it sits on footage (the ref's is near-black on flat white). The HUD tracks the team slowly,
# point by point.
Q24 = Style(NEWS_FAMILY, 'Regular', 92, 400, 36, 0, '#FFFFFF')
H1 = [('That', 908), ('Wispr', 910)]
H2 = [('is', WF[130]), ('buying', WF[131]), ('today?', WF[132])]
sp24 = Q24.advance(' ')
w1 = sum(Q24.advance(t) for t, _ in H1) + sp24 * (len(H1) - 1)
w2 = sum(Q24.advance(t) for t, _ in H2) + sp24 * (len(H2) - 1)
gap24 = 1.6 * sp24
xs24 = 960 - (w1 + gap24 + w2) / 2
base24 = 540 + Q24.cap() / 2
nm24 = 'Caption (ref_type 1:24) · That Wispr is buying today?'
G24 = b.group(nm24, TYPE, 908, 938)
LINES.append((TYPE, 540, 908, 938, nm24))
for half, words, x_start, a_, dx in [(1, H1, xs24, 908, -95), (2, H2, xs24 + w1 + gap24, WF[130], 70)]:
    Gh = b.group(f'half {half} · ' + ' '.join(t for t, _ in words), G24, a_, 938)
    b.keys(Gh, 'positionX', fnp(a_, 938, lambda t, d_=dx: d_ * CB_EXIT(t)), 'h24')
    x_ = x_start
    for t, f in words:
        Gw = b.group(t, Gh, f, 938)
        lid = b.text(t, Gw, f, 938, t, Q24, (x_, base24))
        b.effect(lid, {"type": "dropShadow", "enabled": True, "blendMode": "normal", "blurRadius": 22,
                       "color": [0, 0, 0, 0.55], "offset": [0, 3], "spreadRadius": 0})
        b.keys(Gw, 'opacity', fnp(f, f + 9, lambda t_: 100 * CB_ENTER(t_)), 'q24o')
        b.keys(Gw, 'positionY', fnp(f, f + 9, lambda t_: 36 * (1 - CB_ENTER(t_))), 'q24y')
        eid = b.blur(Gw, 8)
        b.effect_keys(Gw, eid, 'blurriness', [(f_, blur_b(8 * (1 - v)), c) for f_, v, c in fnp(f, f + 9, CB_ENTER)])
        x_ += Q24.advance(t) + sp24
hud(HUDL, 909, 938, [(905, 400, 'box'), (1448, 420, 'box'), (1632, 470, 'pin')], [(0, 1, -40), (1, 2, 40)], seed=61,
    op=80, drift=(10, -6))
# note #13 (v4): drones replaced by the US campus map callback: campuses keep lighting, arcs fan out from UVA
# v6 #15: the map flickers in. On "today" the white silhouette of the US (the next shot's map, every dot white)
# flashes over the team for one frame (932); back to the team; the cut to the map (938); then the white silhouette
# flickers once more over the map (940) before it settles to the dim grid.
def map_flicker(f, name, black):
    Gf = b.group(name, S12, f, f + 1, pos=(1100, 540), anchor=(1100, 520), rot=-1.5)
    us_map(Gf, f, f + 1, f, per=0, col=(1, 1, 1, 1), grid_op=0.92)
    if black:
        b.rect('Black (the flicker frame)', Gf, f, f + 1, (2600, 1600), [0, 0, 0, 1], pos=(1100, 520))
    return Gf


map_flicker(932, 'Flicker 1 · white US silhouette over the team (1 frame)', True)
map_flicker(940, 'Flicker 2 · white US silhouette over the map (1 frame)', False)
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
s = clip('team2', S12, 908, 938, look=dict(dim=0.55))
b.keys_xy(s, 'scale', [(f, (v, v), c) for f, v, c in fnp(908, 938, lambda t: 100 + 6 * CB_STATE(t))], 'tm2')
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
