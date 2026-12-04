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


def warm(lid, temperature=0.3, saturation=0.0, tint=0.0):
    """v10: a warmer grade on a footage layer (native Primary Grade: temperature lifts red over blue)."""
    return b.effect(lid, {"type": "primaryGrade", "semanticVersion": 1, "temperature": temperature, "tint": tint,
                          "exposure": 0.0, "contrast": 0.0, "highlights": 0.0, "shadows": 0.0, "whites": 0.0,
                          "blacks": 0.0, "saturation": saturation, "vibrance": 0.0})


def silhouette(cid, parent, a, e, off=0, name=None, box=(W, H), opacity=100):
    """v10 #1: the people in a clip as a white silhouette on black, for a one-frame flicker.
    The CLI's native Person Matte could not fetch its segmentation model through this container's HTTPS proxy
    (the CLI only trusts its own certificate list), so the matte of that exact source frame is computed with
    MediaPipe's selfie multiclass segmenter (tools/person_matte.py) and imported as an image:
    source/mattes/<clip>_f<frame>_person_matte.png. NATIVE_MATTE=1 switches back to the native effect."""
    c = CL[cid]
    src_in = c['handle_ms'] + ms(off)
    dur = ms(e) - ms(a)
    assert src_in >= 0 and src_in + dur <= c['dur_ms'], (cid, src_in, dur, c['dur_ms'])
    if os.environ.get('NATIVE_MATTE') == '1':
        asset(c['asset'], 'video', c['path'])
        lid = b.nid()
        b._base("createFxVideoLayer", lid, name or f'{cid} · white silhouette (person matte)', parent, a, e,
                {"transform": xf((960, 540), (960, 540)),
                 "sourceRange": {"start": int(src_in), "duration": dur},
                 "sourceIntrinsicDuration": int(c['dur_ms']), "volume": 0.0,
                 "source": {"assetId": c['asset'], "fit": fit_custom(c['w'], c['h'], W, H),
                            "sourceRect": {"x": 0.0, "y": 0.0, "width": float(W), "height": float(H)}}})
        b.effect(lid, {"type": "personMatte", "emptyFallback": "hide"})
        return lid
    assert e - a == 1, 'image mattes cover one frame'
    fr = int(round(src_in / 40))
    aid = f'img-matte-{cid}-f{fr}'
    asset(aid, 'image', ROOT + f'/source/mattes/{cid}_f{fr}_person_matte.png')
    return still(name or f'{cid} · white silhouette (person matte of source frame {fr})', parent, a, e, aid,
                 (c['w'], c['h']), box, (960, 540), opacity=opacity)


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
    """Emphasis flare. v10 #25 (applies to the whole video): a square box, no rounded corners, and a
    single-frame flick on the word's first frame -- there and gone before the eye can settle on it."""
    ch = st.cap()
    h = 1.3 * ch
    pw = w + 0.45 * ch
    cx, cy = x + w / 2, base - ch / 2
    a0 = max(f, b.start[parent])
    e0 = min(a0 + 1, e)
    G = b.group(name or 'Box flare (1 frame)', parent, a0, e0)
    fill = hexc(st.color)
    for sig, op in ([(None, 100), (GLOW_TIGHT, 80)] if st.color == '#FFFFFF' else [(None, 100)]):
        lid = b.rect('box' + (f' · glow {sig:g}px' if sig else ''), G, a0, e0, (pw, h), fill, pos=(cx, cy),
                     radius=0, opacity=op)
        if sig:
            b.blur(lid, sig)
            b.screen(lid)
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

FLASH = b.group('White flash frames', None, 0, END)
# v11 note #6: the old hook's glitch blocks (3-25) and its flicker frame (64) are gone with it: the camera
# now whips into the party, there is no cut left to flicker over

# film finish: grain + vignette; vignette eases to 40% on light grounds
# v11 notes #1 #2 #3 #4: every motion-graphics ground is dark now, so no scene needs the light-ground vignette
LIGHT = []
FLAT = [(0, 67)]                       # v12: the hook wall: no vignette on its white blocks (the IG ref is flat)
INSERT = [(157, 211)]                   # v10 #16: the wristband insert: stronger grain to match the footage, full vignette
cuts = sorted({0, END} | {x for r in LIGHT + FLAT + INSERT for x in r})
for a, e in zip(cuts[:-1], cuts[1:]):
    light = any(r[0] <= a < r[1] for r in LIGHT)
    flat = any(r[0] <= a < r[1] for r in FLAT)
    ins = any(r[0] <= a < r[1] for r in INSERT)
    lid = b.adjust(f'Film finish · grain{" 20%" if ins else ""} + vignette{" 40%" if light else ""} · frames {a}-{e - 1}',
                   None, a, e)
    b.shader(lid, 'filmFinish', 'Film-wide grain (new seeded pattern each frame) and oval vignette.',
             'film_finish.wgsl',
             [P('animationTime', 'Engine clock in seconds.', 0, 3600, 0), P('seed', 'Grain seed.', 0, 1000, 5),
              P('grain', 'Grain overlay opacity.', 0, 1, 0.2 if ins else 0.12),
              P('vignette', 'Vignette strength.', 0, 1, 0.08 if flat else 0.4 if light else 1.0)])

# transitions over type and picture: glitch-slice exits and negative frames (ref_type)
# v5: the $2B (ref_type 0:50), the 4-card switch and the 1:24 caption cut hard in and out, as in the reference, so
# their glitch exits and negative frames are gone (778-780, 936-938, frames 642 and 800)
for k, (a, e) in enumerate([(113, 115), (209, 211), (305, 307), (467, 469), (522, 524), (961, 963)]):
    if a in (467, 305):
        continue                                   # v7 #12: no hard cut out of the montage; v10 #14: S5 opens like 0:22
    glitch(None, a, e, 37 * k + 11, slices=4 + k % 4)

TYPE = b.group('Type (captions)', None, 0, END)
HUDL = b.group('HUD tracking overlays (ref_type 0:05, sprinkled over footage)', None, 0, END)
VIS = b.group('Scenes', None, 0, END)


def scene(name, a, e):
    return b.group(name, VIS, a, e)


# ================================================================== S1 · HOOK 0-89
# "Wispr Flow just acquired a college app that students use to get into parties."
# v12 (the user's note): frames 0-66 remake the IG reference's 0:02-0:05 with our own B-roll and Tanay as its one
# subject, the way the reference builds everything round one person. Its beats, mapped onto our VO:
#   0-16  Tanay full frame (B35), the serif caption on top: "Wispr" on 1, "Flow" on 10. On "Flow" Tanay turns into a
#         solid white silhouette for one frame, then 60 % and 25 % (the reference's r3-r5).
#   17    black, only the centre panel white (r18).  18: the centre panel is Tanay at the mic, black either side (r19).
#   19-28 the wall builds: six tiles (464 x 356, black 6 px gutters) pop in out of order, some white for one frame
#         first (r20-r29); one 60 % white flash over everything on 21 (r22). The serif words take their final centred
#         slots: each shows as a white bar first, then the word (r20-r33): "just" (bar 18, word 20), "acquired"
#         (bar 21, word 23).  29: one tile goes white and changes (r44).
#   32-33 the topic switch (r68-r74): the line clears, "a" in bold sans; the centre panel white for two frames; on 34
#         the centre is the college (the Rotunda) and "college" lands; from 34 the Tanay tiles turn white one by one
#         and come back as the college: the Lawn, grads, the drone, FOUNDER stoles, a student porch party.
#   43-45 "app": bar, the centre white for a frame, then the Doorlist app scanning a ticket. 47: a tile -> a QR ticket.
#   49-54 "that" (the line clears, as r45), "students": bar and centre white 52-53, then a student pointing into the
#         lens, and the tiles turn into students and parties one by one.
#   62-66 the tiles flash white one after another, then the whole frame on 66, and the party lands on 67.
# The grid never moves (as the reference). Every ground is the film's #060608.
# From 67 (as v10/v11): the party under the letterbox, "use to get into parties" centred, the white silhouette
# flicker on 69, the negative frame on 88 and the white frame on 89; the shot drifts right.
S1 = scene('S1 · Hook: the IG reference\'s 0:02-0:05 video wall with Tanay (v12); the party from 67', 0, 90)
HN = Style(NEWS_FAMILY, 'SemiBold', 120, 600, 72, -14, '#FFFFFF')   # cap 86 px
HS = Style(NEWS_FAMILY, 'SemiBold', 46, 600, 36, -6, '#FFFFFF')
SH_T = {"type": "dropShadow", "enabled": True, "blendMode": "normal", "blurRadius": 24, "color": [0, 0, 0, 0.32],
        "offset": [0, 3], "spreadRadius": 0}
SH_S = dict(SH_T, blurRadius=14, color=[0, 0, 0, 0.4], offset=[0, 2])
SH_W = dict(SH_T, blurRadius=70, color=[0, 0, 0, 0.42], offset=[0, 4])   # a wide soft shade: legible on bright shots
GLOW_W = {"type": "dropShadow", "enabled": True, "blendMode": "normal", "blurRadius": 26, "color": [1, 1, 1, 0.55],
          "offset": [0, 0], "spreadRadius": 0}                               # the reference's soft white glow
CUT1 = 67                                      # the party lands
FLK2 = 69                                      # v10 #1: the club's people flash as a white silhouette (one frame)
HK_DARK = hexc('#060608')                      # the film's dark motion-graphics ground (v12: the 0:26 graph ground)
HK_END = 89
WHITE = [1, 1, 1, 1]

# visuals, top to bottom (layers made first sit on top): the negative frame and the letterbox over the party
invert(S1, 88, 89, name='Negative frame (ref_pacing 0:03.76)')
b.rect('White frame (ref_pacing 0:03.80)', FLASH, 89, 90, (W, H), WHITE, pos=(960, 540))
letterbox(S1, CUT1, 89, 118, name='Letterbox bars (cut in with the party on 67)')

# ---- the wall's geometry: two columns of three tiles, the centre panel between them, 6 px gutters
TW, TH = 464, 356
CW = 980                                       # centre panel x 470-1450, full height
SLOT = {'L1': (232, 178), 'L2': (232, 540), 'L3': (232, 902),
        'R1': (1688, 178), 'R2': (1688, 540), 'R3': (1688, 902), 'C': (960, 540)}
SLOT_WH = {k: ((CW, H) if k == 'C' else (TW, TH)) for k in SLOT}
WALL = b.group('Video wall (IG ref 0:02-0:05): Tanay, then the college app', S1, 0, CUT1)
FX = b.group('Wall · white blocks (a tile or the centre goes white for a frame before it changes)', WALL, 17, CUT1)
MEDIA = b.group('Wall · footage', WALL, 0, CUT1)

# one 60 % white flash over everything (r22) and the full white frame into the party
b.rect('Flash · 60 % white over the whole frame (IG ref r22)', FLASH, 21, 22, (W, H), [1, 1, 1, 0.6], pos=(960, 540))
b.rect('Flash · full white frame into the party', FLASH, 66, 67, (W, H), WHITE, pos=(960, 540))


def white(slot, f, n=1, why=''):
    """A tile (or the centre panel) solid white for n frames."""
    x, y = SLOT[slot]
    w, h = SLOT_WH[slot]
    lid = b.rect(f'White · {slot} · frame{"s" if n > 1 else ""} {f}{"-" + str(f + n - 1) if n > 1 else ""}'
                 + (f' ({why})' if why else ''), FX, f, f + n, (w, h), WHITE, pos=(x, y))
    return lid


def tile(slot, cid, a, e, what, focus=None, zoom=1.0, off=0, dim=0.16):
    x, y = SLOT[slot]
    return clip(cid, MEDIA, a, e, box=SLOT_WH[slot], pos=(x, y), off=off, focus=focus, zoom=zoom,
                look=dict(dim=dim, grade=0.5), name=f'{slot} · {what} · frames {a}-{e - 1}')


# -- phase A: Tanay full frame, the caption on top, the white silhouette on "Flow"
OP = b.group('Opener · Tanay full frame (B35), a slow push', MEDIA, 0, 17, pos=(960, 540), anchor=(960, 540))
b.keys_xy(OP, 'scale', [(0, (100, 100), 'state'), (17, (103, 103), 'state')], 'opz')
for f_, op_ in ((10, 100), (11, 60), (12, 25)):
    s_ = silhouette('w_open', OP, f_, f_ + 1, off=f_, opacity=op_,
                    name=f'Tanay as a white silhouette, {op_} % (frame {f_}, on "Flow"; IG ref r{f_ - 7})')
    b.screen(s_)
clip('w_open', OP, 0, 17, look=dict(dim=0.12, grade=0.5), name='w_open · B35 1989.60s · Tanay points into the lens')

# -- phase B: the Tanay wall
white('C', 17, why='black frame, only the centre white (IG ref r18)')
tile('C', 'w_t_mic', 18, 32, 'Tanay at the mic (B17)', dim=0.28)
tile('L1', 'w_t_stage1', 19, 29, 'Tanay on the Voice Summit stage (B32)', focus=(880, 400), zoom=1.8)
white('R3', 20)
tile('R3', 'w_t_name', 21, 35, 'Tanay, "CEO of Wispr Flow" (B17)')
tile('L3', 'w_t_event', 23, 36, 'Tanay at an event (B34)', focus=(900, 420), zoom=1.6)
tile('R1', 'w_t_tee', 24, 37, 'Tanay in a white tee (B34)', focus=(900, 400), zoom=1.6)
white('L2', 25)
tile('L2', 'w_t_lanyard', 26, 38, 'Tanay close, lanyard (B34)', focus=(980, 430), zoom=1.6)
white('R2', 27)
tile('R2', 'w_t_stage2', 28, 39, 'Tanay on stage, both hands (B32)', focus=(900, 400), zoom=1.8)
white('L1', 29, why='a tile changes (IG ref r44)')
tile('L1', 'w_t_close', 30, 34, 'Tanay close-up (B34)', focus=(780, 420), zoom=1.5)

# -- phase C: the topic switch, then the college app and its students
white('C', 32, 2, why='the topic switch (IG ref r68-r69)')
tile('C', 'rotunda', 34, 44, 'the Rotunda: the college (B07)', dim=0.3)
for slot, f_, cid, what, fo, z in [('L1', 34, 'lawn', 'the Lawn (B09)', None, 1.0),
                                   ('R3', 35, 'hk_steps', 'grads on the Rotunda steps (B49)', (960, 520), 1.0),
                                   ('L3', 36, 'uva_drone', 'the drone over the Rotunda (B08)', None, 1.0),
                                   ('R1', 37, 'hk_founder', 'grads in FOUNDER stoles (B49)', (960, 520), 1.0),
                                   ('L2', 38, 'w_porch', 'students partying on a porch (B10)', None, 1.0),
                                   ('R2', 39, 'grads', 'grads on the Lawn (B49)', None, 1.0)]:
    white(slot, f_, why='turns into the college (IG ref r69-r74)')
    end_ = {'L1': 56, 'R3': 55, 'L3': 58, 'R1': 47, 'L2': 54, 'R2': 57}[slot]
    tile(slot, cid, f_ + 1, end_, what, focus=fo, zoom=z)
white('C', 44, why='"app"')
tile('C', 'w_app', 45, 52, 'the Doorlist app scans a ticket (B12)', dim=0.2)
white('R1', 47)
tile('R1', 'w_qr', 48, 59, 'a Doorlist QR ticket (B12)')
white('C', 52, 2, why='"students"')
tile('C', 'hk_point', 54, 66, 'a student points into the lens (B49)', dim=0.28)
for slot, f_, cid, what, end_ in [('L2', 54, 'hk_pong', 'a UVA house party, beer pong (B03)', 65),
                                  ('R3', 55, 'party_cheer', 'a UVA crowd cheering (B03)', 63),
                                  ('L1', 56, 'w_block', 'students in the street (B10)', 62),
                                  ('R2', 57, 'cm01', 'the crowd, arms up (B03)', 65),
                                  ('L3', 58, 'w_street', 'the block party (B10)', 64),
                                  ('R1', 59, 'crowd_top', 'the crowd from above (B03)', 64)]:
    white(slot, f_, why='turns into students and parties')
    tile(slot, cid, f_ + 1, end_, what, focus=(960, 520) if cid.startswith(('hk_', 'party', 'cm', 'crowd')) else None)
for slot, f_ in [('L1', 62), ('R3', 63), ('L3', 64), ('R1', 64), ('L2', 65), ('R2', 65)]:
    white(slot, f_, CUT1 - 1 - f_, why='the wall whites out into the party')
ground(WALL, 0, CUT1, HK_DARK, 'Ground #060608 (the gutters; v12: the 0:26 graph ground)')

# ---- type: the reference's caption system
TOPC = HN.with_(size=160)                      # the caption on top of the opener (cap 115)
SERIF = HN.with_(size=140)                     # the name line: big serif with a glow ("Larry Fink" in the ref)
SANS = Style(INTER_FAMILY, 'Bold', 104, 700, 32, -20, '#FFFFFF')   # the follow-on line: bold sans ("the CEO of")
LINE_Y = 556                                   # cap centre of the wall lines (mid-frame, as the reference)


def hk_text(G, f, e, txt, st, x, base, glow=True):
    lid = b.text(f'{txt} (VO frame {f})', G, f, e, txt, st, (x, base))
    b.effect(lid, SH_W)
    b.effect(lid, SH_S)
    if glow:
        b.effect(lid, GLOW_W)
    return lid


def hk_bar(G, f, e, x, w, st, base, txt):
    """The reference's placeholder: a white bar where the next word will land, a frame or two before it."""
    ch = st.cap()
    G2 = b.group(f'Placeholder bar · {txt} · frames {f}-{e - 1}', G, f, e)
    b.rect('bar', G2, f, e, (w, 0.58 * ch), WHITE, pos=(x + w / 2, base - ch / 2))
    gl = b.rect('bar glow', G2, f, e, (w + 30, 0.58 * ch + 30), [1, 1, 1, 0.6], pos=(x + w / 2, base - ch / 2))
    b.blur(gl, 16)
    b.screen(gl)


def hk_line(name, st, cy, a, e, words, glow=True, dark=None):
    """words: [(text, word frame, bar frame or None)]: laid out centred in their final slots, each word appears in
    place (a white bar first where given), the line holds to e and cuts. dark={word: frame}: that word sits on a white
    block when it lands, so it is set in the dark ground colour (no shadow) until the frame given, then turns white."""
    G = b.group(f'Hook type · {name}', TYPE, a, e)
    sp = st.advance(' ')
    total = sum(st.advance(t) for t, _, _ in words) + sp * (len(words) - 1)
    x = 960 - total / 2
    base = cy + st.cap() / 2
    for t, fw, fb in words:
        w = st.advance(t)
        if fb is not None and fb < fw:
            hk_bar(G, fb, fw, x, w, st, base, t)
        if dark and t in dark:
            b.text(f'{t} (VO frame {fw}) · dark on the white block until {dark[t]}', G, fw, dark[t], t,
                   st.with_(color='#060608'), (x, base))
            fw = dark[t]
        hk_text(G, fw, e, t, st, x, base, glow)
        x += w + sp
    return G


hk_line('"Wispr Flow" on top of the opener (serif, glow)', TOPC, 150, 1, 17, [('Wispr', 1, None), ('Flow', 10, None)])
hk_line('"just acquired" (serif, glow; white bar, then the word)', SERIF, LINE_Y, 18, 32,
        [('just', 20, 18), ('acquired', 23, 21)])
hk_line('"a college app" (bold sans)', SANS, LINE_Y, 32, 49, [('a', 32, None), ('college', 34, None), ('app', 45, 43)],
        glow=False, dark={'a': 34})               # "a" lands on the topic switch's white centre (32-33)
hk_line('"that students" (bold sans)', SANS, LINE_Y, 49, 66, [('that', 49, None), ('students', 54, 52)], glow=False)

# ---- the party (from 67, as v10/v11): full frame, drifting right; centred type word by word on the VO
PARTY = b.group('Party · friends in a club (Mixkit 42292) · lands on 67, drifts right', S1, CUT1, HK_END,
                pos=(960, 540), anchor=(960, 540))
b.keys(PARTY, 'positionX', [(CUT1, 975, 'state'), (HK_END, 900, 'state')], 'pty')
box_ = (W + 160, H + 40)
s_ = silhouette('pb_selfie', PARTY, FLK2, FLK2 + 1, off=-10 + (FLK2 - 63), box=box_,
                name=f'Flicker · the club\'s people as a white silhouette over the shot (frame {FLK2})')
b.screen(s_)
clip('pb_selfie', PARTY, CUT1, HK_END, box=box_, off=-10 + (CUT1 - 63), look=dict(dim=0.42),
     name='Party · friends in a club (Mixkit 42292)')

SUB = HS.with_(size=76, tracking=-8)
PT = b.group('Party type · "use to get into parties" centred, word by word (from the landing on 67)', TYPE, CUT1, 89)
sw_ = ['use', 'to', 'get', 'into', 'parties']
sp_ = SUB.advance(' ')
x_ = 960 - (sum(SUB.advance(t) for t in sw_) + sp_ * 4) / 2
for t, i in zip(sw_, range(9, 14)):
    lid = b.text(f'Line · {t}', PT, max(WF[i], CUT1), 89, t, SUB, (x_, 540 + SUB.cap() / 2))
    b.effect(lid, SH_T)
    x_ += SUB.advance(t) + sp_

ground(S1, 0, HK_END, HK_DARK, 'Ground #060608 (v12: the 0:26 graph ground)')

# ================================================================== S2 · "It's called Doorlist." 90-114
# v8 note #5: a door in the dark. On "It's called" the door cracks open: light spills out onto the floor and, through the
# gap, the party (v11 note #5: one real house-party shot, a dancer in pink light, not 2-frame cut-ins).
# v9 notes #17 and #1: no burst to the B-roll. The shot stays on the door. Around "Doorlist" (100) the camera trucks right
# (96-110, state curve, 230 px), so the whole room slides left and opens space beside the door, and the official
# wordmark (the word, no icon) pops up there on 101. Hard glitch out to the Rotunda (113-115), as before.
S2 = scene('S2 · "It\'s called Doorlist": the door opens, the camera trucks right, the wordmark pops beside it', 90, 115)
DOOR_C = (1060, 560)
DOOR_W, DOOR_H = 390, 780
DL, DT = DOOR_C[0] - DOOR_W / 2, DOOR_C[1] - DOOR_H / 2
DB = DT + DOOR_H
OPEN = 100                                                      # "Doorlist"
TRUCK = 230                                                     # camera move right (px): keeps "It's called" in frame
TRUCK_F = (96, 110)
POP = OPEN + 1                                                  # inside "Door-list", once the camera has made room
truck_keys = [(90, 0, 'hold')] + fnp(TRUCK_F[0], TRUCK_F[1], lambda t: -TRUCK * CB_STATE(t))


def door_gap(f):
    """Width of the light gap (the door swings inward, hinge on the right): a crack on 91, ajar by 99, then it keeps
    easing open a little (80 -> 86 %) while the camera moves."""
    if f < 90.5:
        return 0.0
    if f < 91.5:
        return 16 * CB_ENTER((f - 90.5) / 1.0)
    if f < 99.5:
        return 16 + (DOOR_W * 0.80 - 16) * CB_STATE(min(1.0, (f - 91.5) / 8.0))
    return DOOR_W * (0.80 + 0.06 * CB_STATE(min(1.0, (f - 99.5) / 15.5)))


GAP_FS = [x * 0.5 for x in range(180, 2 * 115 + 1)]


def win_keys(lid, tag):
    """Key a 100 x 100 rect (anchor top-left) to the door gap."""
    b.keys(lid, 'positionX', [(f, DL, 'linear') for f in GAP_FS], tag + 'x')
    b.keys(lid, 'positionY', [(f, DT, 'linear') for f in GAP_FS], tag + 'y')
    b.keys(lid, 'scaleX', [(f, max(0.5, door_gap(f)), 'linear') for f in GAP_FS], tag + 'sx')
    b.keys(lid, 'scaleY', [(f, DOOR_H, 'linear') for f in GAP_FS], tag + 'sy')


# ---- v10 note #2's zoom into the wordmark was removed on request after review: the door shot holds as in v9 (the
# truck right, the wordmark pops beside the door), then the glitch out to the Rotunda
# ---- type camera: the type is part of the room, so it trucks with it
CAM2T = b.group('Type camera · trucks right with the room (96-110, state curve)', TYPE, 90, 115)
b.keys(CAM2T, 'positionX', truck_keys, 'c2tx')
b.motion_blur(CAM2T)
# "It's called" on the dark, left of the door (strong serif, white), each word arriving soft then sharp
IC_ST = Style(NEWS_FAMILY, 'SemiBold', 96, 600, 72, -10, '#FFFFFF')
IC_TXT = "It's called"
IC_R = DL - 70
IC_X = IC_R - IC_ST.advance(IC_TXT)
IC_BASE = DOOR_C[1] + IC_ST.cap() / 2
ICG = b.group('"It\'s called" · left of the door', CAM2T, 90, 115)
ic_x = IC_X
for t, i in [("It's", 14), ('called', 15)]:
    f = WF[i]
    lid = b.text(f'"{t}" (white, arrives soft)', ICG, f, 115, t, IC_ST, (ic_x, IC_BASE))
    b.keys(lid, 'opacity', fnp(f, f + 5, lambda u: 20 + 80 * CB_ENTER(u)), 'ico')
    eid = b.blur(lid, 4)
    b.effect_keys(lid, eid, 'blurriness', [(f, blur_b(4), 'enter'), (f + 5, 0.0, 'enter')])
    b.effect(lid, SH_T)
    ic_x += IC_ST.advance(t) + IC_ST.advance(' ')

# ---- the wordmark: pops up on "Doorlist" in the space the camera opens, right of the door (world-locked, so it rides
# the end of the move): opacity in 1.5 f, scale 84 -> 100 and a 28 px rise over 6 f, blur 8 -> 0 over 4 f (enter curve)
WMW2 = 660
WMH2 = WMW2 * LOGO_WH['doorlist_wordmark'][1] / LOGO_WH['doorlist_wordmark'][0]
WM_CX = DL + DOOR_W + 110 + WMW2 / 2                            # world x; on screen 1135-1795 once the camera stops
WM_CY = DOOR_C[1]
WMG = b.group('Doorlist wordmark (official, white) · pops up on "Doorlist" beside the door', CAM2T, POP, 115,
              pos=(WM_CX, WM_CY), anchor=(WM_CX, WM_CY))
b.keys_xy(WMG, 'scale', [(f, (v, v), c) for f, v, c in fnp(POP, POP + 6, lambda t: 84 + 16 * CB_ENTER(t))] +
          [(115, (101.5, 101.5), 'breath')], 'wms')
b.keys(WMG, 'positionY', fnp(POP, POP + 6, lambda t: WM_CY + 28 * (1 - CB_ENTER(t))), 'wmy')
b.keys(WMG, 'opacity', [(POP, 0, 'enter'), (POP + 1.5, 100, 'enter')], 'wmo')
wmk = logo_img(WMG, POP, 115, 'doorlist_wordmark', 'white', WMW2, (WM_CX, WM_CY),
               'Doorlist wordmark · sharp + soft glow (the door light)', glow=20, glow_op=42)
eid = b.blur(wmk, 8)
b.effect_keys(wmk, eid, 'blurriness', [(POP, blur_b(8), 'enter'), (POP + 4, 0.0, 'enter')])
b.effect(wmk, {"type": "dropShadow", "enabled": True, "blendMode": "normal", "blurRadius": 30,
               "color": [0, 0, 0, 0.45], "offset": [0, 5], "spreadRadius": 0})

# ---- the room camera: everything below trucks with it
CAM2 = b.group('Camera · trucks right 96-110 (state curve): the room slides 230 px left', S2, 90, 115)
b.keys(CAM2, 'positionX', truck_keys, 'c2x')
b.motion_blur(CAM2)

# the light: a glow around the gap, the bright moving door edge, and the spill on the floor (all keyed to the gap)
LG = b.group('Door light · glow round the gap, the bright edge, the spill on the floor', CAM2, 90, 115)
# v11 #5: the light is the party's (pink-tinted) and softer over the gap, so the dancer keeps their colour
gl = b.rect('Glow round the gap (screen, party pink)', LG, 90, 115, (100, 100), [1, 0.8, 0.93, 0.4], anchor=(0, 0))
win_keys(gl, 'gl')
b.blur(gl, 46)
b.screen(gl)
edge = b.rect('Door edge (bright line on the moving side of the gap)', LG, 90, 115, (6, DOOR_H), [1, 1, 1, 0.9],
              pos=(DL, DOOR_C[1]))
b.keys(edge, 'positionX', [(f, DL + door_gap(f), 'linear') for f in GAP_FS], 'edx')
b.blur(edge, 3)
b.screen(edge)
# floor spill: a trapezoid of light fanning from the door sill to the bottom of the frame, widening with the gap
spill = b.group('Floor spill (fans out from the sill, grows with the gap)', LG, 90, 115, pos=(DL, DB), anchor=(DL, DB))
b.keys(spill, 'scaleX', [(f, max(0.1, door_gap(f) / (DOOR_W * 0.8) * 100), 'linear') for f in GAP_FS], 'spx')
b.keys(spill, 'opacity', [(90, 0, 'enter'), (92, 100, 'enter')], 'spo')
sp = b.shape('Spill trapezoid', spill, 90, 115,
             [M(DL, DB), Ln(DL + DOOR_W * 0.8, DB), Ln(DL + DOOR_W * 0.8 + 520, 1110), Ln(DL - 260, 1110),
              {"type": "close"}], fill=[1, 0.84, 0.94, 0.32])
b.blur(sp, 18)
b.screen(sp)
# dust in the beam (drifting up through the light)
rd = random.Random(90)
for k in range(22):
    x0, y0 = rd.uniform(DL - 60, DL + DOOR_W * 0.9), rd.uniform(DT + 80, 1060)
    sz = rd.choice([2, 3, 3, 4])
    d = b.rect(f'dust {k}', LG, 92, 115, (sz, sz), [1, 1, 1, rd.uniform(0.25, 0.6)], pos=(x0, y0), radius=sz / 2)
    move(d, 'positionY', 92, 115, y0, y0 - rd.uniform(30, 70), CB_STATE, 'dsy')

# the party, seen through the gap (v11 #5: one real party shot)
MW = b.group('Party window (the door gap)', CAM2, 90, 115)
wm_ = b.rect('Window mask (keyed to the gap)', MW, 90, 115, (100, 100), [1, 1, 1, 1], anchor=(0, 0))
win_keys(wm_, 'wm')
MC2 = b.group('Party camera · a slow push through the gap (100 -> 106 %)', MW, 90, 115,
              pos=(DOOR_C[0], DOOR_C[1]), anchor=(DOOR_C[0], DOOR_C[1]))
b.mask(MC2, wm_)
b.keys_xy(MC2, 'scale', [(f, (v, v), c) for f, v, c in fnp(90, 115, lambda t: 100 + 6 * CB_STATE(t), step=1.0)], 'm2s')
# v11 note #5 ("an actual party video"): through the gap, one continuous house-party shot instead of the 2-frame
# cut-ins (door scans, crowds): Mixkit 46884, a dancer in pink light with friends all round, shifted 200 px
# left so the dancer stands in the gap as the door opens
clip('door_party', MC2, 90, 115, pos=(760, 540), off=0, look=dict(dim=0.04, grade=0.3, grain=0.12),
     name='door_party · a house party through the gap (Mixkit 46884 from 0.12 s, one shot)')
# the door frame: a faint outline on the dark, so the gap reads as a door
DF = b.rect('Door frame outline (white 22 %)', CAM2, 90, 115, (DOOR_W + 8, DOOR_H + 8), [0, 0, 0, 0],
            pos=DOOR_C, fill=False, stroke=([1, 1, 1, 0.22], 2))
b.keys(DF, 'opacity', fnp(90, 93, lambda t: 100 * CB_ENTER(t)), 'dfo')
VG_W = W + TRUCK + 160                                          # wide enough for the move (left edge at x -80)
vg = b.rect('Dark room (radial: a touch lighter near the door), wide for the camera move', CAM2, 90, 115, (VG_W, H),
            HK_DARK, pos=(-80 + VG_W / 2, 540))      # v12: flat #060608, the 0:26 graph ground

# ================================================================== S3 · 115-210
# "It started at the University of Virginia, swapping party wristbands for QR codes."
# v5 note #17: the user's own design for 160-210 on the light ground (supplied wristband and phone cut-outs).
S3 = scene('S3 · UVA, whip onto the wristbands (cinematic insert), the bands glitch into a phone, the QR glitches in', 115, 211)
# v10 note #5: the slide is back here: the lawn shot whips out left and the wristband insert whips in from the right
# (157-161), exactly the hook's old whip (ease-in-out expo, 1920 px, motion blur). The letterbox stays put through it.
WH3 = (157, 161)
whip_out3 = fnp(WH3[0], WH3[1], lambda t: -1920 * io_expo(t))
whip_in3 = fnp(WH3[0], WH3[1], lambda t: 1920 * (1 - io_expo(t)))
cap('17:It 18:started 19:at 20:the 21:University', 115, 144, flick=True)
WT3 = b.group('Caption whip · "of Virginia," leaves with the lawn (157-161)', TYPE, 144, WH3[1])
b.keys(WT3, 'positionX', [(144, 0, 'hold')] + whip_out3, 'wt3')
b.motion_blur(WT3)
cap('22:of !23:Virginia,', 144, WH3[1], parent=WT3)
hud(HUDL, 130, 144, [(960, 400, 'box'), (520, 760, 'pin'), (1420, 720, 'pin'), (1560, 300, 'pin')],
    [(1, 0, -70), (0, 2, -60), (2, 3, 40)], orbits=[(960, 400, 560, 190, -3)], seed=3, drift=(-14, 6))
hud(HUDL, 148, WH3[0], [(700, 520, 'pin'), (1250, 610, 'box')], [(0, 1, -80)], seed=5, drift=(10, 0))

WB = ROOT + '/source/wristbands/prepared/'
# v10 notes #24 #16 #15 #3 #4 (160-210): the wristband graphic is now a cinematic insert from the same film, not a
# slide. (v10 put it on the supplied QRcode.png; v11 note #3 replaces that with the dark ground below) Under the black letterbox
# bars that run on from the Rotunda; a very subtle fisheye over the whole composition, warm and slightly desaturated
# (Primary Grade), edge darkening, and finer, stronger film grain (film finish, root). The three supplied bands are
# untouched: level (no tilt once they land), evenly spaced 150 px apart, each with a contact shadow and a soft
# shadow falling to the lower right (light from the upper left). The title is centred (white since v11) and a touch smaller
# (80 px, emphasis 104 px). Only the bands glitch into the phone (the glitch adjustments sit inside the objects'
# group); the title animates as normal, word by word, and swaps lines on "for". No scan line over the QR.
letterbox(S3, 117, 211, 120, slide=(117, 141), curve='breath',
          name='Letterbox bars (slowly enter over the Rotunda, stay through the wristband insert; v10 #15 #16)')
OS = b.group('Wristband insert · whips in 157-161 (cinematic: dark ground, fisheye, grade, vignette; v10 #16, v11 #3)', S3, WH3[0], 211)
b.keys(OS, 'positionX', [(WH3[0], 1920, 'hold')] + whip_in3 + [(211, 0, 'hold')], 'os')
b.motion_blur(OS)
FE3 = b.adjust('Fisheye · very subtle, the whole insert (v10 #15 #16)', OS, WH3[0], 211)
b.effect(FE3, {"type": "fisheye", "amount": 16.0, "centerX": 0.5, "centerY": 0.5})
GR3 = b.adjust('Grade · warm, slightly desaturated (vintage; v10 #16)', OS, WH3[0], 211)
warm(GR3, temperature=0.14, saturation=-0.16)
b.rect('Edge darkening (vignette, subtle; v10 #16)', OS, WH3[0], 211, (2400, 2400), [0, 0, 0, 0], pos=(960, 540),
       scale=(100, 60), gradient={"type": "gradient", "gradientType": "radial", "start": [1200, 1200], "end": [2400, 1200],
                                  "stops": [{"offset": 0.0, "color": [0, 0, 0, 0]}, {"offset": 0.64, "color": [0, 0, 0, 0]},
                                            {"offset": 1.0, "color": [0.05, 0.03, 0.01, 0.30]}]})
S3C = CAP.with_(size=80, color='#FFFFFF')            # v11 #3: white on the dark ground (v10 #16: centred, 80 px)
S3E = S3C.with_(size=104)
CY3 = 292                                            # caption line: cap-height centre (clear of the top bar)
BANDS = [('band_all_access', 500, -2.6, 160, 'ALL ACCESS (black)'), ('band_vip_purple', 650, 2.0, 166, 'VIP (purple)'),
         ('band_vip_red', 800, -1.8, 172, 'VIP (red)')]
BW = 1100
BH = BW * 226 / 1945
SWAP = 189                                           # "for"
PCX, PCY = 960, 650                                  # the phone sits where the bands sat (centred on the middle band)
PLW, PLH = 1000, 500                                 # landscape footprint
PK = PLH / 887                                       # source px -> screen px
SCW, SCH = 1606 * PK, 719 * PK                       # the screen, landscape (inside the bezel)
SCR = 96 * PK
SHADOWS = [{"type": "dropShadow", "enabled": True, "blendMode": "normal", "blurRadius": 5,
            "color": [0.10, 0.06, 0.02, 0.42], "offset": [3, 6], "spreadRadius": 0},       # contact shadow
           {"type": "dropShadow", "enabled": True, "blendMode": "normal", "blurRadius": 30,
            "color": [0.10, 0.06, 0.02, 0.30], "offset": [18, 28], "spreadRadius": 0}]     # soft, to the lower right

# ---- captions (in the insert, NOT under the glitch: v10 #3): line 1 word by word, then line 2 from "for"
L1 = [(24, WF[24], 'Swapping', False), (25, WF[25], 'party', False), (26, WF[26], 'wristbands', True)]
L2 = [(27, WF[27], 'for', False), (28, WF[28], 'QR', True), (29, WF[29], 'codes', True)]


def s3_line(toks, a, e, name):
    G = b.group(name, OS, a, e)
    for (i, f, t, em), (x, base, st, w) in zip(toks, layout([(i, t, em) for i, f, t, em in toks], CY3, S3C, S3E)):
        f = max(f, a)
        if f >= e:
            continue
        if em:
            pill(G, f, x, base, st, w, e, f'Box flare · {t}')
        word(G, f, e, t, st, (x, base), entry=not em)
    return G


s3_line(L1, 160, SWAP, 'Line 1 · Swapping party wristbands (black, centred, word by word)')
s3_line(L2, SWAP, 211, 'Line 2 · for QR codes (word by word from "for"; no glitch on the type)')

# ---- the objects: only these glitch (the glitch adjustments are the first layers inside this group)
OBJ = b.group('Objects · the bands, then the phone (the only things that glitch; v10 #3)', OS, 160, 211)
A_ON = [(160, SWAP + 1), (SWAP + 2, SWAP + 3)]       # bands visible: 160-189 and 191
B_ON = [(SWAP + 1, SWAP + 2), (SWAP + 3, 211)]       # phone visible: 190 and 192-210
glitch(OBJ, SWAP - 1, SWAP, 188, slices=2, smin=6, smax=18, rgb=4, name='Swap · a twitch before "for" (frame 188)')
glitch(OBJ, SWAP, SWAP + 1, 189, slices=6, smin=40, smax=170, rgb=14, name='Swap · bands slice apart (frame 189)')
glitch(OBJ, SWAP + 1, SWAP + 2, 190, slices=5, smin=30, smax=140, rgb=12, name='Swap · the phone, sliced (frame 190)')
mosaic(OBJ, SWAP + 2, SWAP + 3, 26, 'Swap · bands, coarse pixels (frame 191)')
glitch(OBJ, SWAP + 3, SWAP + 4, 192, slices=3, smin=14, smax=60, rgb=8, name='Swap · the phone settles (frame 192)')

# ---- the phone (state B)
asset('img-qr-only', 'image', WB + 'qr_only.png')
asset('img-phone-noqr', 'image', WB + 'phone_no_qr.png')
QC = 300                                             # QR card (white, rounded) on the screen
QX, QY = PCX, PCY


def phone(a, e, full, name):
    G = b.group(name, OBJ, a, e, pos=(PCX, PCY), anchor=(PCX, PCY))
    if full:
        # the phone lands from the glitch a touch big and settles (enter curve): the object, not the camera
        b.keys_xy(G, 'scale', [(f, (v, v), c) for f, v, c in fnp(a, a + 7, lambda t: 104 - 4 * CB_ENTER(t))], 'phs')
        # v10 #16: no HUD callouts inside the insert (nothing added beyond the bands, the phone and the title)
        SC = b.group('Screen content (masked to the screen)', G, a, e)
        smk = b.rect('Screen mask (rounded, landscape)', SC, a, e, (SCW, SCH), [1, 1, 1, 1], pos=(PCX, PCY), radius=SCR)
        b.mask(SC, smk)
        # check badge on the right of the screen (on "codes")
        CKX = PCX + SCW / 2 - 150
        CK = b.group('Check badge · pops on "codes" (enter curve), the tick draws on', SC, 205, e, pos=(CKX, PCY),
                     anchor=(CKX, PCY))
        b.keys_xy(CK, 'scale', [(f, (v, v), c) for f, v, c in fnp(205, 210, lambda t: 55 + 45 * CB_ENTER(t))], 'cks')
        b.keys(CK, 'opacity', [(205, 0, 'enter'), (206.5, 100, 'enter')], 'cko')
        tk = b.shape('Tick (Doorlist blue)', CK, 205, e, [M(CKX - 24, PCY + 2), Ln(CKX - 7, PCY + 19), Ln(CKX + 26, PCY - 18)],
                     stroke=(hexc(BLUE), 9.0, []), trim=(0, 0, 0))
        b.keys(tk, 'trimEnd', fnp(206, 210, lambda t: 100 * CB_ENTER(t)), 'tk')
        b.shape('Badge (white disc)', CK, 205, e, [], fill=[1, 1, 1, 1], ellipse=((CKX, PCY), (104, 104)))
        # (v10 #4: the scan line that swept down the QR is gone)
        # the QR card glitches in on "QR"
        QG = b.group('QR card · glitches in on "QR" (slices, a dropped frame, coarse pixels, then a flash)', SC,
                     WF[28], e)
        qf = b.rect('QR flash (screen light)', QG, 197, 200, (QC * 1.25, QC * 1.25), [1, 1, 1, 0.75], pos=(QX, QY),
                    radius=40)
        b.blur(qf, 26)
        b.screen(qf)
        b.keys(qf, 'opacity', [(197, 100, 'exit'), (200, 0, 'exit')], 'qf')
        QSEG = [(193, 194, 'slices'), (195, 196, 'coarse'), (196, 197, 'slices'), (197, e, 'clean')]
        for f0, f1, kind in QSEG:
            if kind == 'slices':
                glitch(QG, f0, f1, 300 + f0, slices=6, smin=20, smax=80, rgb=10, name=f'QR glitch slices · frame {f0}')
            elif kind == 'coarse':
                mosaic(QG, f0, f1, 20, f'QR coarse pixels · frame {f0}')
        for f0, f1, kind in QSEG:
            qg = b.group(f'QR card · {kind} (frames {f0}-{f1 - 1})', QG, f0, f1)
            still('QR code', qg, f0, f1, 'img-qr-only', (496, 490), (QC - 34, (QC - 34) * 490 / 496), (QX, QY))
            b.rect('QR card (white)', qg, f0, f1, (QC, QC), [1, 1, 1, 1], pos=(QX, QY), radius=22)
        # the Doorlist wordmark, small, on the left of the screen
        WX = PCX - SCW / 2 + 165
        wl = logo_img(SC, 196, e, 'doorlist_wordmark', 'white', 200, (WX, PCY), 'Doorlist wordmark on the screen')
        b.keys(wl, 'opacity', fnp(196, 201, lambda t: 100 * CB_ENTER(t)), 'wlo')
        b.keys(wl, 'positionY', fnp(196, 201, lambda t: PCY + 12 * (1 - CB_ENTER(t))), 'wly')
        # the screen wakes to Doorlist blue on "QR" (a soft radial: brighter behind the QR)
        sw_ = b.rect('Screen · Doorlist blue (wakes on "QR")', SC, WF[28], e, (SCW, SCH), hexc(BLUE), pos=(PCX, PCY),
                     gradient={"type": "gradient", "gradientType": "radial", "start": [SCW / 2, SCH / 2],
                               "end": [SCW / 2 + SCW * 0.62, SCH / 2],
                               "stops": [{"offset": 0.0, "color": [0.16, 0.42, 1, 1]},
                                         {"offset": 1.0, "color": [0.0, 0.17, 0.72, 1]}]})
        b.keys(sw_, 'opacity', fnp(WF[28], WF[28] + 3, lambda t: 100 * CB_ENTER(t)), 'swo')
    ph = still('Phone cut-out (supplied), landscape', G, a, e, 'img-phone-noqr', (887, 1774), (PLH, PLW), (PCX, PCY),
               rot=-90)
    for sh in SHADOWS:                                  # grounded: contact + soft shadow to the lower right
        b.effect(ph, sh)
    return G


phone(SWAP + 1, SWAP + 2, False, 'Phone (landscape) · swap flicker (frame 190)')
phone(SWAP + 3, 211, True, 'Phone (landscape) · lands, the screen wakes, the QR glitches in, check')

# ---- the three supplied wristbands (state A): rise from below one by one (enter curve, 10 frames each, 6 apart) and
# settle level (v10 #16: horizontally aligned); a quiet (x, y) callout on each once it has landed; static copy for 191
HUD_X = [(1440, 0, 1690, -74), (480, 0, 240, -62), (1440, 0, 1700, 78)]   # (band pin x, dy, callout pin x, dy)


def bands(a, e, live, name):
    G = b.group(name, OBJ, a, e)
    for k, (fname, y, rot, f0, label) in list(enumerate(BANDS))[::-1]:
        aid = asset(f'img-{fname}', 'image', WB + fname + '.png')
        if live:
            Gb = b.group(f'Wristband · {label} · rises from the bottom, lands level (frames {f0}-{f0 + 9})', G, f0, e,
                         pos=(960, y), anchor=(960, y))
            move(Gb, 'positionY', f0, f0 + 10, y + 700, y, CB_ENTER, 'wby')
            b.keys(Gb, 'rotation', [(f0, rot, 'enter'), (f0 + 10, 0.0, 'enter')], 'wbr')
            b.motion_blur(Gb)
            # v10 #16: the band's HUD callout is gone (no added decorative elements in the insert)
            f_ = f0
        else:
            Gb = b.group(f'Wristband · {label} (static)', G, a, e, pos=(960, y), anchor=(960, y))
            f_ = a
        im = still(f'{label} band (supplied, untouched)', Gb, f_, e, aid, (1945, 226), (BW, BH), (960, y))
        for sh in SHADOWS:
            b.effect(im, sh)
    return G


bands(160, SWAP + 1, True, 'Wristbands · rise one by one (state A, 160-189)')
bands(SWAP + 2, SWAP + 3, False, 'Wristbands · swap flicker (frame 191)')
# v11 note #3: the beige QRcode.png wall is gone. The insert sits on the film's dark motion-graphics ground, lifted
# softly behind the bands and the phone (so the black ALL ACCESS band still reads)
b.rect('Ground #060608 (v12: the 0:26 graph ground, flat)', OS, WH3[0], 211, (W, H), HK_DARK, pos=(960, 540))
# 115-160: Rotunda full-screen, the drone over it, the lawn (which whips out 157-161)
WL3 = b.group('Lawn · whips out left 157-161 (v10 #5)', S3, 144, WH3[1])
b.keys(WL3, 'positionX', [(144, 0, 'hold')] + whip_out3, 'wl3')
b.motion_blur(WL3)
s = clip('lawn', WL3, 144, WH3[1])
push(s, 144, WH3[1], 100, 104.5)
s = clip('uva_drone', S3, 130, 144)
push(s, 130, 144, 104, 110)
s = clip('rotunda', S3, 115, 130)
b.keys_xy(s, 'scale', [(115, (110, 110), 'snap'), (117, (103, 103), 'snap'), (130, (107, 107), 'breath')], 'rt')
b.motion_blur(s)
flash(130, 22)

# ================================================================== S4 · 211-306
# "Now it's on over four hundred campuses, with nearly three million users."
S4 = scene('S4 · Scale: aerials, US map 400+, 3,000,000+ counter', 211, 307)
# v10 note #14: S5 opens exactly like 0:22 (551-559): a coarse-pixel frame (305), a blue negative frame with the orange
# tint (306), then the card opens over the blurred last shot (S5, 307-313)
mosaic(S4, 305, 306, 40, 'Mosaic 40 px · frame 305 (as 551)')
invert(S4, 306, 307, name='Negative (blue) · frame 306 (as 552)')
b.rect('Orange tint (turns blue in the negative)', S4, 306, 307, (W, H), hexc('#FF9A3D', 0.5), pos=(960, 540))
# v12: letterbox bars on the footage. S3's bars run on over the aerials (no break at 211) and cut out with the cut to
# the US map; they cut back in with the crowd at 264 (0:11) and stay through the counter
letterbox(S4, 211, 234, 120, name='Letterbox bars (v12: run on from S3 over the aerials)')
letterbox(S4, 264, 305, 120, name='Letterbox bars (v12: the 0:11 crowd under the counter)')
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
CT = counter(TYPE, vals, NUMC, 960, N3Y, 305, 'Counter · 0 -> 3,000,000 (users), "400+" serif with glow',
             glow=(GLOW_TIGHT_BIG, GLOW_WIDE_BIG))
x3, b3 = centred(NUMC, '3,000,000', 960, N3Y)
plus_x = x3 + NUMC.advance('3,000,000') + 6
PG = b.group('Counter · "+" arrives', TYPE, 291, 305, pos=(plus_x + 60, N3Y), anchor=(plus_x + 60, N3Y))
glow_copies(PG, 291, 305, text_maker(291, 305, '+', NUMC, (plus_x, b3)), GLOW_TIGHT_BIG, GLOW_WIDE_BIG, '+')
b.keys_xy(PG, 'scale', fnp(291, 297, lambda t: 70 + 30 * CB_ENTER(t)), 'pp')
b.keys(PG, 'opacity', [(291, 0, 'enter'), (294, 100, 'enter')], 'ppo')
U_SIZE = 84
stat_label(TYPE, 'users', 296, b3 + 40 + STAT_LABEL.with_(size=U_SIZE).cap() / 2, 305, size=U_SIZE)
hud(HUDL, 266, 305, [(420, 330, 'pin'), (760, 860, 'box'), (1260, 300, 'pin'), (1560, 820, 'pin'), (1680, 520, 'pin')],
    [(0, 1, 50), (1, 3, -60), (2, 4, 40)], seed=13, drift=(16, -6), op=70)
# v8 note #16: from 274 the crowds match-cut every 3 frames under the counter, like the voice-AI title montage (S6):
# hard switches, no zoom, no flash, each crowd on the same horizon and bigger than the last -- a house party, the lawn,
# the Lighting of the Lawn at night, Final Exercises -- ending on the lit Rotunda over the whole crowd as "3,000,000+"
# lands. 10 crowds in 33 frames.
CM4 = [('cm01', 274, 277), ('cm02', 277, 280), ('cm03', 280, 283), ('cm04', 283, 286), ('cm05', 286, 289),
       ('cm06', 289, 292), ('cm07', 292, 295), ('cm08', 295, 298), ('cm09', 298, 301), ('cm10', 301, 307)]
# v10 note #19: the crowds behind the counter get a warmer grade (Primary Grade temperature +0.4, a touch of tint
# toward magenta), so they sit in the film's warm palette
for cid, a_, e_ in CM4[::-1]:
    s = clip(cid, S4, a_, e_, look=dict(dim=0.55 if cid not in ('cm08', 'cm10') else 0.35),
             name=f'Crowd match cut · {cid} ({CL[cid]["src"]} {CL[cid]["in"]:.1f}s) · frames {a_}-{e_ - 1} · warm')
    warm(s, 0.4, tint=-0.06)
s = clip('crowd_top', S4, 264, 274, look=dict(dim=0.55), name='crowd_top · warm')
warm(s, 0.4, tint=-0.06)
push(s, 264, 274, 100, 104)
# US map (kept from v2/v3)
a, e = 234, 264
G13 = b.group('US dot map · 400 campus dots', S4, a, e, pos=(960, 540), anchor=(960, 540))
push(G13, a, e, 100, 103)
pitch = MAP['pitch']


def barrel(w, h, bulge, cx=960, cy=540):
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
    return [M(x0, y0), Cu((x0 + w * 0.3, y0 - bulge), (x1 - w * 0.3, y0 - bulge), (x1, y0)), Ln(x1, y1),
            Cu((x1 - w * 0.3, y1 + bulge), (x0 + w * 0.3, y1 + bulge), (x0, y1)), {"type": "close"}]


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
    return b.shape(f'US dot grid ({len(cmds) // 2} dots, white {int(grid_op * 100)}%)', Gp, a, e, cmds,
                   stroke=([1, 1, 1, grid_op], 6, []))


us_map(G13, a, e, a + 2)
ground(G13, a, e, HK_DARK, 'Ground #060608 (v12: the 0:26 graph ground)')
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
# v9 note #8: the pinwheel is gone. New transition, driven by the product: the camera dives into the glass Wispr pill
# beside "dictation" (372-382, the sentence flies out of frame); its live waveform bars break out of the glass into a
# frame-high waveform (382-386, staggered out from the centre, on "Because"), then widen until the gaps close while
# the frame darkens (386-389), and the cut lands on the dark NOVA-3 shot (390).
# v9 note #11: the question's weight is back to Regular (nothing else about the type changes).
S5 = scene('S5 · The question: opens like 0:22 (barrel card), follow camera, glass pill, dive -> waveform wipe', 307, 390)
# v10 note #14: the opening of 0:22 (553-559): over the blurred last crowd shot, a barrel card (bulging top and bottom
# edges) opens from a thin band (scaleY 3 -> 100 %, 6 frames, enter curve) with "So" on it; v10 adds the one step
# 0:22 does later: the card then grows past the frame edges (315-322, state curve) and the page fills the screen.
BM5 = b.shape('Barrel card mask · opens 307-313, grows past the frame 315-322 (v10 #14)', S5, 307, 390,
              barrel(1300, 620, 44), fill=[1, 1, 1, 1], pos=(960, 540), anchor=(960, 540))
b.keys(BM5, 'scaleY', fnp(307, 313, lambda t: 3 + 97 * CB_ENTER(t)) +
       fnp(315, 322, lambda t: 100 + (1300 / 620 * 100 - 100) * CB_STATE(t))[1:], 'b5y')
b.keys(BM5, 'scaleX', [(307, 100, 'hold'), (315, 100, 'hold')] + fnp(315, 322, lambda t: 100 + 62 * CB_STATE(t))[1:], 'b5x')
# v11 #2: the card is dark now, over a dark shot: a faint white rim keeps its edge (the same opening keys)
RIM5 = b.shape('Barrel card rim (white 18 %)', S5, 307, 323, barrel(1300, 620, 44), stroke=([1, 1, 1, 0.18], 1.5, []),
               pos=(960, 540), anchor=(960, 540))
b.keys(RIM5, 'scaleY', fnp(307, 313, lambda t: 3 + 97 * CB_ENTER(t)) +
       fnp(315, 322, lambda t: 100 + (1300 / 620 * 100 - 100) * CB_STATE(t))[1:], 'r5y')
b.keys(RIM5, 'scaleX', [(307, 100, 'hold'), (315, 100, 'hold')] + fnp(315, 322, lambda t: 100 + 62 * CB_STATE(t))[1:], 'r5x')
S5IN = b.group('Page · the question (masked to the opening card)', S5, 307, 390)
b.mask(S5IN, BM5)
from vo_env import env as vo_env
# v8 note #8: the question is two lines now ("So why is a dictation" / "company betting on a party app?") in the
# stronger weight used elsewhere in the video (Newsreader SemiBold, the hook's weight) instead of Regular.
# v8 note #21: the glass pill sits right next to "dictation" (same entrance: it rises 18 px, scales 70 -> 100 and fades
# in on the enter curve), so the two lines stay tight.
Q_ST = Style(NEWS_FAMILY, 'Regular', 74, 400, 60, -6, '#FFFFFF')     # v9 #11 Regular; v11 #2: white on the dark page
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


DIVE = (372, 390)                              # v10 #7: the dive runs on to the cut, on a long tail: no stop
S_DIVE = 820.0                                 # (v9: 700 % reached on 382, then a dead hold)
CB_DIVE = cubic_bezier(0.6, 0, 0.12, 1)        # builds, then a long deceleration that is still moving at the cut


def _dive_t(f):
    return CB_DIVE(min(1.0, max(0.0, (f - DIVE[0]) / (DIVE[1] - DIVE[0]))))


def qcam_x(f):
    if f <= DIVE[0]:
        return _smooth(_cam_raw, f)
    return lerp(_smooth(_cam_raw, DIVE[0]), PX, _dive_t(f))


def qcam_y(f):
    if f <= DIVE[0]:
        return _smooth(_cam_rawy, f)
    return lerp(_smooth(_cam_rawy, DIVE[0]), PY, _dive_t(f))


def cam_s(f):
    """150 % on "So", easing to 140 % along line 1, out to 132 % to frame both lines (336-352), a slow push to 136 %,
    then into the cut on the exit curve (the outgoing shot keeps moving)."""
    if f <= 336:
        return 150 - 10 * CB_STATE((f - 307) / 29)
    if f <= 352:
        return 140 - 8 * CB_STATE((f - 336) / 16)
    if f <= DIVE[0]:
        return 132 + 4 * CB_STATE((f - 352) / 24)
    s0 = 132 + 4 * CB_STATE((DIVE[0] - 352) / 24)
    return s0 * (S_DIVE / s0) ** _dive_t(f)      # zoom in log space: an even dive, never a dead stop (v10 #7)


def camera(lid, a, e):
    b.keys(lid, 'positionX', fnp(a, e, lambda u: 960 - (qcam_x(a + (e - a) * u) - 960) * cam_s(a + (e - a) * u) / 100),
           'qcx')
    b.keys(lid, 'positionY', fnp(a, e, lambda u: 540 - (qcam_y(a + (e - a) * u) - 540) * cam_s(a + (e - a) * u) / 100),
           'qcy')
    # (v10 #7: no hold any more -- the camera is still creeping in when the bars take over)
    b.keys_xy(lid, 'scale', [(f, (v, v), c) for f, v, c in fnp(a, e, lambda u: cam_s(a + (e - a) * u))], 'qcs')
    b.motion_blur(lid)


# ---- the sentence, inside the camera
QCAM = b.group('Camera · type (starts zoomed in on the first words, follows them right; pushes into the cut)', S5IN,
               307, Q_E, pos=(960, 540), anchor=(960, 540))
camera(QCAM, 307, Q_E)
# ---- v10 notes #7 #6: the waveform wipe now lives in the camera's world, on the pill itself, so it starts growing
# while the dive is still decelerating (380.5, not after a stop on 382) and the camera keeps creeping in under it to the
# cut. The bars grow faster and non-linearly: heights on an expo ease-out (4 frames), the outward stagger itself
# eases out (the inner bars go almost together, the outer ones trail), then the gaps close on a sharp ease-in-out
# (3.5 frames). Each bar glows (lilac halo + a tight white core glow). World units: the pill's bars are 4.4 px wide,
# 9 px apart; 1/7 of the old screen sizes (the camera was at 700 % when v9's screen-space bars took over).
WV0 = 380.5                                     # growth starts as the dive starts to decelerate (~570 %)
WV_GROW, WV_CLOSE0, WV_CLOSE = 3.5, 384.0, 3.5
CB_POP = cubic_bezier(0.16, 1, 0.3, 1)          # expo ease-out
CB_SNAP = cubic_bezier(0.65, 0, 0.35, 1)        # sharp ease-in-out
WVR = b.group("Waveform wipe · the pill's bars grow out of the glass mid-dive, fill the frame, close (v10 #6 #7)", QCAM,
              int(WV0), Q_E)
NB_ = 17
BWD_, BGP_ = 4.4, 4.6


def _pill_bar_h(k, f):
    wk = math.sin(math.pi * (k + 0.5) / NB_) ** 0.8
    per, ph = 3.1 + 1.7 * ((k * 37) % 11) / 11, (k * 1.9) % (2 * math.pi)
    lv = max(0.16, vo_env(f - 1.5)) * (0.62 + 0.38 * math.sin(2 * math.pi * f / per + ph))
    return 4.2 + (30.0 - 4.2) * wk * lv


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
PILL_BAR = '#C7A6FF'                          # v11 #2: light lilac bars (the page is dark now)
bx0 = PX - (NB * BWD + (NB - 1) * BGP) / 2 + BWD / 2
for k in range(NB):
    wk = math.sin(math.pi * (k + 0.5) / NB) ** 0.8
    per, ph = 3.1 + 1.7 * ((k * 37) % 11) / 11, (k * 1.9) % (2 * math.pi)
    bar = b.rect(f'waveform bar {k + 1}', PILL, fd, Q_E, (BWD, BMAX), hexc(PILL_BAR), pos=(bx0 + k * (BWD + BGP), PY),
                 radius=BWD / 2)

    def hgt(u, wk=wk, per=per, ph=ph):
        f = fd + (Q_E - fd) * u
        lv = max(0.16, vo_env(f - 1.5)) * (0.62 + 0.38 * math.sin(2 * math.pi * f / per + ph))
        return 100 * (4.2 + (BMAX - 4.2) * wk * lv) / BMAX
    b.keys(bar, 'scaleY', fnp(fd, Q_E, hgt), 'wv')                  # loop-like motion: linear half-frame keys
lin = lambda w_, h_, c0, c1: {"type": "gradient", "gradientType": "linear", "start": [w_ / 2, 0], "end": [w_ / 2, h_],
                              "stops": [{"offset": 0.0, "color": c0}, {"offset": 1.0, "color": c1}]}
# v11 #2: glass on the dark page: a translucent frosted body, a bright rim, a soft lilac glow round it
b.rect('glass top sheen', PILL, fd, Q_E, (PWID - 14, PHT * 0.46), [1, 1, 1, 0.3], pos=(PX, PY - PHT * 0.22),
       radius=PHT * 0.23, gradient=lin(PWID - 14, PHT * 0.46, [1, 1, 1, 0.26], [1, 1, 1, 0.0]))
b.rect('glass rim (white)', PILL, fd, Q_E, (PWID, PHT), [0, 0, 0, 0], pos=(PX, PY), radius=PHT / 2, fill=False,
       stroke=([1, 1, 1, 0.6], 1.4))
gl = b.rect('frosted glass body', PILL, fd, Q_E, (PWID, PHT), [1, 1, 1, 0.12], pos=(PX, PY), radius=PHT / 2,
            gradient=lin(PWID, PHT, [1, 1, 1, 0.17], [1, 1, 1, 0.06]))
b.effect(gl, {"type": "dropShadow", "enabled": True, "blendMode": "normal", "blurRadius": 26,
              "color": hexc(LILAC, 0.28), "offset": [0, 0], "spreadRadius": 0})
for nm, col, (dx, dy), (ew, eh), per in [('lilac', hexc(LILAC, 0.5), (-38, 4), (118, 58), 46),
                                         ('blue', hexc(BLUE, 0.32), (46, -2), (92, 48), 58)]:
    ob = b.shape(f'colour orb behind the glass ({nm}), drifts', PILL, fd, Q_E, [], fill=col, pos=(PX, PY),
                 anchor=(PX, PY), ellipse=((PX + dx, PY + dy), (ew, eh)))
    b.blur(ob, 14)
    b.keys(ob, 'positionX', fnp(fd, Q_E, lambda u, per=per: PX + 10 * math.sin(2 * math.pi * (fd + (Q_E - fd) * u) / per)),
           'orb')
for i, t in Q_TOK:
    f = max(WF[i], 307)
    lid = b.text(t, QL, f, Q_E, t, Q_ST, (q_pos[i][0], q_pos[i][2]))
    halo(lid, Q_ST, 0.6)
    b.keys(lid, 'opacity', fnp(f, f + 8, lambda u: 28 + 72 * CB_ENTER(u)), 'qo')
    eid = b.blur(lid, 2.6)
    b.effect_keys(lid, eid, 'blurriness', [(f, blur_b(2.6), 'enter'), (f + 8, 0.0, 'enter')])
# ---- v10 #6 #7: the waveform bars (world space, inside the camera; see WVR above)
LENW_W = 1300.0 / 7                             # stroke path length, world (taller than the frame once grown)
W_CLOSE = 9.6                                   # final stroke width: wider than the 9 px pitch, so the gaps close
GLOW_LILAC = {"type": "dropShadow", "enabled": True, "blendMode": "normal", "blurRadius": 3.0,
              "color": hexc(LILAC, 0.95), "offset": [0, 0], "spreadRadius": 0}
GLOW_CORE = {"type": "dropShadow", "enabled": True, "blendMode": "normal", "blurRadius": 0.9,
             "color": [0.85, 0.78, 1.0, 0.9], "offset": [0, 0], "spreadRadius": 0}
for k in range(-8, 25):
    x_ = bx0 + (BWD + BGP) * k
    dist = abs(k - 8)
    d_ = 1.6 * (dist / 16) ** 0.6                # outward stagger, itself easing out (frames)
    h0 = _pill_bar_h(k, WV0) if 0 <= k < NB else 0.0
    env_k = 0.38 + 0.62 * math.cos(min(1.0, dist / 17) * math.pi / 2) ** 1.4
    hw = H / 7 * (0.18 + 0.82 * env_k) * (0.78 + 0.22 * math.sin(k * 1.7 + 0.6))   # the giant waveform's shape
    a_ = WV0 if h0 > 0 else WV0 + d_
    ln = b.shape(f'Waveform bar {k + 9} (glowing)', WVR, a_, Q_E, [M(x_, PY - LENW_W / 2), Ln(x_, PY + LENW_W / 2)],
                 stroke=(hexc(PILL_BAR), BWD, []), trim=(50, 50, 0))
    b.effect(ln, GLOW_LILAC)
    b.effect(ln, GLOW_CORE)

    def u2f(f, d_=d_):
        return CB_SNAP(min(1.0, max(0.0, (f - WV_CLOSE0 - d_ * 0.5) / WV_CLOSE)))

    def hh(f, h0=h0, hw=hw, d_=d_):
        u1 = CB_POP(min(1.0, max(0.0, (f - WV0 - d_) / WV_GROW)))
        h = h0 + (hw - h0) * u1
        return h + (LENW_W + 6 - h) * u2f(f)

    def ww(f):
        return BWD + (W_CLOSE - BWD) * u2f(f)

    def pct(f):
        return max(0.0, (hh(f) - ww(f)) / LENW_W * 100)
    b.keys(ln, 'trimStart', fnp(a_, Q_E, lambda t: 50 - pct(a_ + (Q_E - a_) * t) / 2), 'wts')
    b.keys(ln, 'trimEnd', fnp(a_, Q_E, lambda t: 50 + pct(a_ + (Q_E - a_) * t) / 2), 'wte')
    b.keys(ln, 'strokeWidth', fnp(a_, Q_E, lambda t: ww(a_ + (Q_E - a_) * t)), 'wsw')
dk = b.rect('Darkens into the cut (exit curve; v10: screen space, over the wipe)', TYPE, 385, 390, (W, H),
            HK_DARK, pos=(960, 540))
b.keys(dk, 'opacity', fnp(385, 389.5, lambda t: 88 * CB_EXIT(t)), 'wdk')
# the paper texture: world-locked, on the same camera (v6 note #3 texture, v7 note #7 camera)
PCAM = b.group('Camera · page (same path as the type)', S5IN, 307, Q_E, pos=(960, 540), anchor=(960, 540))
camera(PCAM, 307, Q_E)
# v11 note #2: dictation.png is gone: the page is the film's dark ground, world-locked on the camera with a soft lift
# (so the follow camera still reads as a camera on the page)
b.rect('Page · ground #060608, world-locked (v12: the 0:26 graph ground, flat)', PCAM, 307, Q_E, (3200, 1800),
       HK_DARK, pos=(1100, 560))
# behind the opening card: the last crowd shot, blurred and dimmed, held still (as tanay_stage behind 0:22's card)
s_ = clip('cm10', S5, 307, 323, off=-4, look=dict(dim=0.35), name='cm10 · blurred, behind the opening card (v10 #14)')
warm(s_, 0.4, tint=-0.06)
b.blur(s_, 18)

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
# v9 notes #3 #6 #9: the full-screen type (495-523) is removed; the three-video screen holds still to 524. The caption is
# part of the page now: it sits under the three videos (locked to the page, no drift), pops up word by word on the
# VO -- "Or raising money", then "just to keep up with [Wispr Flow logo]" in the same place -- and rides the scroll
# with the videos ("Or" pops while it is still below the frame, as the note allows).
S7 = scene('S7 · Raising: WER chart -> plain panel on the light page, three funding clips held to 524, caption under them',
           458, 524)
SC7 = (477, 488)
CE = 524                                                # v9 #9: the three-video screen holds to the cut
F7 = SC7[0]
PG7 = b.group('Page (the camera goes down 477-488: the WER panel leaves up, the funding clips come into view)', S7,
              458, CE)
move(PG7, 'positionY', SC7[0], SC7[1], 0, -1080, CB_STATE, 'pg')
b.motion_blur(PG7)
FY = 1080                                               # one screen below the WER panel on the page
FW7, FH7, FG7 = 452, 565, 52                             # 4:5 panels, 52 px apart, centred on the frame (y 540)
# v11 note #8: footage of people raising money in place of the funding screenshots. INTERIM: YouTube refuses downloads
# from this container, so three Free-licence Mixkit clips stand in (pitch -> the room -> the deal) until the YouTube
# files arrive; swap the ids here and in clips3.py
FUND = [('fund_pitch', 'INTERIM · a founder pitches their numbers (Mixkit 42649)', 960 - FW7 - FG7, 0),
        ('fund_room', 'INTERIM · the pitch room, an investor\'s laptop (Mixkit 42643)', 960, 1),
        ('fund_deal', 'INTERIM · the term sheet, then the handshake (Mixkit 30010)', 960 + FW7 + FG7, 2)]
for cid, desc, cx, k in FUND:
    cy = 540
    Gc = b.group(f'Funding clip · {desc} · plain panel', PG7, F7, CE, pos=(cx, cy + FY), anchor=(cx, cy + FY))
    fs = SC7[1] + 2 * k                                  # each trails the scroll a little and settles 2 frames apart
    lag = 150 + 60 * k
    b.keys(Gc, 'positionY', fnp(F7, fs, lambda u, lag=lag, cy=cy: cy + FY + lag * (1 - CB_ENTER(u))), 'gcy')
    b.keys(Gc, 'rotationX', fnp(F7, fs, lambda u: 14 * (1 - CB_ENTER(u))), 'gcx')
    b.motion_blur(Gc)
    clip(cid, Gc, F7, CE, box=(FW7, FH7), pos=(cx, cy + FY), look=dict(dim=0.0, grain=0.08),
         name=f'{cid} · {CL[cid]["src"]} {CL[cid]["in"]:.1f}s')
    sh_ = b.rect('faint shadow', Gc, F7, CE, (FW7, FH7), [0, 0, 0, 0.13], pos=(cx, cy + FY + 12))
    b.blur(sh_, 22)
# v12: the 0:31 arrows here too: three down-chevrons under the zoomed-out WER panel (its bottom edge is at y 843 by
# 470 and settles at 788), pointing down the page to the three funding clips. Built exactly like 0:31's -- each drops
# 10 px and fades in on the enter curve, 45/70/95 % opacity, 2 frames apart -- and sized to match 0:31 on screen (that
# canvas sits at ~1.2x). They are on the page, so they ride the scroll (477-488) up and out, as 0:31's ride the tilt.
for k, yk in enumerate((880, 926, 972)):
    f_ = 470 + 2 * k
    Ga = b.group(f'Down arrow {k + 1} of 3 (v12: as 0:31)', PG7, f_, CE)
    b.keys(Ga, 'opacity', fnp(f_, f_ + 6, lambda t, o_=(45, 70, 95)[k]: o_ * CB_ENTER(t)), 'a7o')
    b.keys(Ga, 'positionY', fnp(f_, f_ + 6, lambda t: -10 * (1 - CB_ENTER(t))), 'a7y')
    b.shape('chevron (down)', Ga, f_, CE, [M(960 - 16, yk - 7), Ln(960, yk + 7), Ln(960 + 16, yk - 7)],
            stroke=([1, 1, 1, 1], 2.6, []))
# the WER chart: full frame (the montage's last shot, same fisheye lens), zooms out into a plain rectangle on the page
# while the lens flattens (463-476, state curve), then leaves up with the scroll
WC = b.group('WER chart (wer2) · zooms out into a plain panel on the page, leaves up with the scroll', PG7,
             458, 489, pos=(960, 540), anchor=(960, 540))
b.keys_xy(WC, 'scale', [(458, (100, 100), 'state'), (463, (102.5, 102.5), 'state')] +
          [(f, (v, v), c) for f, v, c in fnp(463, 476, lambda t: 102.5 - 56.5 * CB_STATE(t))][1:], 'wcs')
b.motion_blur(WC)
wbd = b.rect('hairline edge (white 16 %: the panel reads on the dark page)', WC, 464, 489, (1920, 1080), [0, 0, 0, 0],
             pos=(960, 540), fill=False, stroke=([1, 1, 1, 0.16], 2.6))
b.keys(wbd, 'opacity', fnp(464, 474, lambda t: 100 * CB_ENTER(t)), 'wbd')
wv = clip('wer2', WC, 458, 489, off=-10, look=dict(dim=0.12), name='wer2 · B22 word-error-rate bars (square corners)')
fe7 = b.effect(wv, {"type": "fisheye", "amount": FISH, "centerX": 0.5, "centerY": 0.5})
b.effect_keys(wv, fe7, 'amount', [(458, FISH, 'state'), (463, FISH, 'state'), (474, 0.0, 'state')])
wsh = b.rect('faint shadow (v8 #10: much lighter)', WC, 464, 489, (1920, 1080), [0, 0, 0, 0.16], pos=(960, 566))
b.blur(wsh, 34)
b.keys(wsh, 'opacity', fnp(464, 474, lambda t: 100 * CB_ENTER(t)), 'wsh')
# v10 note #21: the page is the supplied dictation.png. It sits behind the page content with a parallax: when the
# camera goes down (477-488) the content scrolls a full screen and the wall only 30 % of that (state curve), so it
# reads as depth rather than a pasted texture.
# v11 (with notes #1 #2): S7 shared S5's dictation.png, so it goes dark with it: the film's dark ground, a soft lift,
# the same 30 % parallax
BG7 = b.group('Background · the dark ground (v11: no dictation.png) · parallax 30 % of the scroll', S7, 458, CE)
move(BG7, 'positionY', SC7[0], SC7[1], 0, -324, CB_STATE, 'bg7')
b.motion_blur(BG7)
b.rect('Ground #060608 (v12: the 0:26 graph ground, flat)', BG7, 458, CE, (2496, 1404), HK_DARK, pos=(960, 540 + 162))

# ---- the caption, locked to the page under the three videos (v9 #6): screen y 905 once the page has scrolled
CY7 = FY + 905
cap('67:Or *68:raising 69:money', 469, 495, y=CY7, size=56, esize=70, parent=PG7, drift=0,
    name='Caption · Or raising money (white, locked to the page under the videos)')
R7 = CAP.with_(size=56, color='#FFFFFF')
E7 = R7.with_(size=70)
LG7_H = E7.cap() * 1.32
LG7_W = LG7_H * LOGO_WH['wispr_flow_logo'][0] / LOGO_WH['wispr_flow_logo'][1]
L7 = [('just', 70), ('to', 71), ('keep', 72), ('up', 73), ('with', 74)]
sp7 = R7.advance(' ')
x7 = 960 - (sum(R7.advance(t) for t, _ in L7) + sp7 * len(L7) + LG7_W) / 2
base7 = CY7 + R7.cap() / 2
G7 = b.group('Caption · just to keep up with [Wispr Flow logo] (white, locked to the page under the videos)', PG7, 495,
             CE)
LINES.append((PG7, CY7, 495, CE, 'Caption · just to keep up with [Wispr Flow logo]'))
for t, i in L7:
    word(G7, WF[i], CE, t, R7, (x7, base7))
    x7 += R7.advance(t) + sp7
pill(G7, WF[75], x7, base7, E7.with_(size=70 * 1.1), LG7_W, CE, 'Pill flare · Wispr Flow logo')
logo_img(G7, WF[75], CE, 'wispr_flow_logo', 'white', LG7_W, (x7 + LG7_W / 2, base7 - R7.cap() / 2),
         'Wispr Flow logo (official, white) in the caption')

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


PAGE = hexc('#F4F3F1')
BW0, BH0, BB0 = 1300, 620, 44
Z0, Z1 = 582, 590                                   # zoom to full frame (8 frames, state curve)


# the caption in the card: words in on the VO, out one by one (exit curve)
MS = CAP.with_(size=92, color='#FFFFFF')   # v11 #1: white on the dark card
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
# the barrel card (created after the grid so it sits under it): opens (enter curve), holds, then zooms with the bulge
# flattening (one shape per zoom frame).
# v11 note #1: distribution.png is gone: the card (and the page under the grid once it fills the frame) is the film's
# dark ground, a near-black card with a faint white rim so it still reads as a card over the blurred stage
CARD8 = HK_DARK                    # v12: the 0:26 graph ground (was #0E0E12)
BC = b.group('Barrel card (dark, v11 #1) · opens, then zooms to fill the frame (fisheye flattens)', S8, 553, 620)
BCC = b.group('Camera · card (same cut + push as the caption)', BC, 553, Z0, pos=(FX8, FY8), anchor=(FX8, FY8))
cam8(BCC, 553, Z0)
rim8 = b.shape('Barrel card rim (white 16 %)', BCC, 553, Z0, barrel(BW0, BH0, BB0), stroke=([1, 1, 1, 0.16], 1.5, []),
               pos=(960, 540), anchor=(960, 540))
bar = b.shape('Barrel card (dark) · open + hold', BCC, 553, Z0, barrel(BW0, BH0, BB0), fill=CARD8, pos=(960, 540),
              anchor=(960, 540))
for lid_ in (rim8, bar):
    b.keys(lid_, 'scaleY', fnp(553, 559, lambda t: 3 + 97 * CB_ENTER(t)) + [(Z0, 101.5, 'state')], 'bcy')
b.motion_blur(BCC)
for f in range(Z0, Z1):
    w, h, bl, zx, zy = zoom_wh(f + 0.5)
    b.shape(f'Barrel card rim · zoom frame {f}', BC, f, f + 1, barrel(w, h, bl, zx, zy),
            stroke=([1, 1, 1, 0.16 * (1 - (f - Z0) / (Z1 - Z0))], 1.5, []))
    b.shape(f'Barrel card (dark) · zoom frame {f} (bulge {bl:.0f} px)', BC, f, f + 1, barrel(w, h, bl, zx, zy),
            fill=CARD8)
b.rect('Page · dark (the card fills the frame)', BC, Z1, 620, (W, H), CARD8, pos=(960, 540))
# v11 note #10: the film's (x, y) lines at the end of the grid, very minimal: one box and one pin, linked. They are
# screen-locked like the hook's tracking box (the grid streams under them at 52 px a frame, which smears anything
# riding it to nothing), and their x labels read the camera's travel: they climb every frame, as the hook's label does
# on a whip. The box locks on (1.25x -> 1x, enter curve), the pin follows 6 frames later, the dotted link draws on.
HUD_SH8 = dict(SH_T, blurRadius=6, color=[0, 0, 0, 0.45], offset=[0, 1])    # reads on the bright tiles
HG8 = b.group('HUD · (x, y) lines over the grid (v11 #10, very minimal) · screen-locked, the labels read the camera',
              HUDL, 598, 620, opacity=85)
b.keys(HG8, 'opacity', [(598, 0, 'enter'), (602, 85, 'enter')], 'hg8o')


def hud8_label(parent, a, e, x0, y0, seed):
    spans, last = [], None
    for f in range(a, e):
        txt = f'x: {int(round(cam_x(f) + x0))}  y: {y0 + ((f + seed) * 7 % 3) - 1}'
        if txt != last:
            spans.append([f, f + 1, txt])
            last = txt
        else:
            spans[-1][1] = f + 1
    for f0, f1, txt in spans:
        b.effect(b.text(f'label {txt}', parent, f0, f1, txt, HUD_ST, (0, -9), opacity=95), HUD_SH8)


BX8, BY8, BW8, BH8 = 1180, 535, 116, 66
PX8, PY8 = 760, 675
s8 = lambda t: 125 - 25 * CB_ENTER(t)
Gb = b.group('box · corner brackets + centre dot (locks on)', HG8, 598, 620, pos=(BX8, BY8), anchor=(BX8, BY8))
b.keys_xy(Gb, 'scale', [(f, (v, v), c) for f, v, c in fnp(598, 602, s8)], 'hb8s')
b.effect(b.shape('corner brackets', Gb, 598, 620, bracket_cmds(BX8, BY8, BW8, BH8), stroke=([1, 1, 1, 1], 2.4, [])),
         HUD_SH8)
b.rect('centre dot', Gb, 598, 620, (6, 6), [1, 1, 1, 1], pos=(BX8, BY8), radius=3)
Gbl = b.group('box label (rides the top-left corner)', HG8, 598, 620)
b.keys(Gbl, 'positionX', fnp(598, 602, lambda t: BX8 - s8(t) / 100 * BW8 / 2), 'hb8x')
b.keys(Gbl, 'positionY', fnp(598, 602, lambda t: BY8 - s8(t) / 100 * BH8 / 2), 'hb8y')
hud8_label(Gbl, 598, 620, BX8, BY8, 0)
Gp = b.group('pin · small square + centre dot', HG8, 604, 620, pos=(PX8, PY8), anchor=(PX8, PY8))
b.keys_xy(Gp, 'scale', [(604, (88, 88), 'enter'), (610, (100, 100), 'enter')], 'hp8s')
b.keys(Gp, 'opacity', [(604, 0, 'enter'), (610, 100, 'enter')], 'hp8o')
b.effect(b.rect('square', Gp, 604, 620, (16, 16), [1, 1, 1, 0], pos=(PX8, PY8), fill=False, stroke=([1, 1, 1, 1], 2.2)),
         HUD_SH8)
b.rect('centre dot', Gp, 604, 620, (6, 6), [1, 1, 1, 1], pos=(PX8, PY8), radius=3)
Gpl = b.group('pin label', Gp, 604, 620, pos=(PX8 - 8, PY8 - 8))
hud8_label(Gpl, 604, 620, PX8, PY8, 1)
dx8, dy8 = PX8 - BX8, PY8 - BY8
n8 = math.hypot(dx8, dy8)
nx8, ny8 = -dy8 / n8 * 40, dx8 / n8 * 40
c18 = (BX8 + dx8 / 3 + nx8, BY8 + dy8 / 3 + ny8)
c28 = (BX8 + 2 * dx8 / 3 + nx8, BY8 + 2 * dy8 / 3 + ny8)
ln8 = b.shape('dotted link box -> pin', HG8, 607, 620, [M(BX8, BY8), Cu(c18, c28, (PX8, PY8))],
              stroke=([1, 1, 1, 0.9], 2.6, [0.01, 9]), trim=(0, 0, 0))
b.effect(ln8, HUD_SH8)
b.keys(ln8, 'trimEnd', fnp(607, 616, lambda t: 100 * CB_STATE(t)), 'hl8')
b.keys(ln8, 'strokeDashOffset', [(607, 0, 'linear'), (620, -1.2 * 13, 'linear')], 'hl8d')   # the slow dash march: a loop
# the caption above the grid drifts left at 40 % of the camera speed and is nearly out of frame by the cut
CG, _ = cap('83@583:and 84:doubling 85:down 86:on *87:distribution', 583, 620, y=190, size=62, esize=78,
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
letterbox(S9, 620, 643, 120, name='Letterbox bars (v12: the Wispr office under $2B)')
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
#   710      "acquire": corner brackets lock onto the empty slot beside it (scale 118 -> 100 % on the enter curve);
#            v11 #9: borders only (no x/y readout), green like the ECG line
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

# the target lock on "acquire": the HUD's corner brackets.
# v10 note #12: the HUD link between the two windows (its arrow and the dots at both ends) is gone.
# v11 note #9: the x, y readout (and the centre dot) are gone too: only the borders remain, and they are green like the
# heart-rate (ECG) line under this section: the same #46FF8C, with the same kind of glow (8 px + a wide soft one,
# screen)
ECG_GREEN = hexc('#46FF8C')                              # = ECG_G of S10 (the heart-rate line)
GT = b.group('Target lock on "acquire": green corner brackets on the empty slot (v11 #9: borders only)', CANV, 711,
             758, pos=(DXa, PWY), anchor=(DXa, PWY), opacity=0)
b.keys_xy(GT, 'scale', [(f, (v, v), c) for f, v, c in fnp(711, 718, lambda t: 118 - 18 * CB_ENTER(t))] +
          [(f, (v, v), c) for f, v, c in fnp(753, 758, lambda t: 100 + 6 * CB_EXIT(t))][1:], 'tl')
b.keys(GT, 'opacity', fnp(711, 716, lambda t: 100 * CB_ENTER(t)) + fnp(753, 758, lambda t: 100 * (1 - CB_EXIT(t))),
       'tlo')
for sig, op in [(None, 100), (8, 100), (22, 60)]:
    br_ = b.shape('corner brackets (green)' + (f' glow {sig}px' if sig else ''), GT, 711, 758,
                  bracket_cmds(DXa, PWY, PWW + 36, PWH + 36, 46), stroke=(ECG_GREEN, 3.0, []), opacity=op)
    if sig:
        b.blur(br_, sig)
        b.screen(br_)

GWp = pane_group('Wispr Flow window (product): the dictation pill in use', WXa, WXb, 700)
s_ = clip('wf_dict', GWp, 700, CE, box=(PWW, PWH), pos=(WXa, PWY), focus=(1010, 540), look=dict(dim=0.12),
          name='Wispr Flow ad (B04 26.55 s): the pill types "Nice job, Daveed!"')
warm(s_, 0.4, tint=-0.06)                            # v10 note #17: warm grade on both windows' B-roll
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
    s_ = clip(cid_, GDc, f0, f1, box=(PWW, PWH), pos=(DXa, PWY), off=off_, look=dict(dim=0.16),
              name=f'{cid_} · frames {f0}-{f1 - 1}')
    warm(s_, 0.4, tint=-0.06)                        # v10 note #17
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
# v10 note #10: the dotted drop and reach lines are gone; the pin and its x, y readout still ride the head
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
# v10 notes #10 #11: the dotted background is gone; the canvas is the plain dark ground
b.rect('Canvas ground (ends on the tilt: S10 holds the same ground)', CANV, CA, 780, (7000, 5000), HK_DARK,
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

ROW = b.group('Card row (four columns, in colour: v10 note #18 removed the black-and-white filter)', SC10, 780, E10)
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
# v10 note #11: the dotted background under the columns is gone too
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
ground(WHIP10, 780, E10, HK_DARK, 'Ground #060608 (the same ground as the pairing above it)')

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
# v9 notes #12 #13: the camera's last glide now comes to rest where v8's camera was on frame 868 (the end of the green
# line on the left, the clock on the right) and pauses there, still (no drift, so no motion blur), to the end of the
# shot. No push into the clock, no spin, no ring tunnel: the clock stays at 70 %, only its hands keep turning. The
# caption "a year or two" sits in the box drawn on the note (bottom centre, x 693-1467, y 822-1080).
TA0 = TR0                                       # v8 #3: the track arrives on the travel (815)
S11 = scene('S11 · Competitors: one camera track right along an ECG line, stopping between the line and the clock', TA0, 890)
WHIP11 = b.group('Travel in from the right (815-829) along the green line: the track arrives as the four columns leave', S11, TA0, 890)
b.keys(WHIP11, 'positionX', fnp(TR0, 829, lambda t: 1920 * (1 - CB_TRAVEL(t))), 'wh11')
b.motion_blur(WHIP11)
cap('115:Raising 116:money', 823, 838, y=112, flick=True, shadow=True, parent=WHIP11,
    name='Caption · Raising money (arrives with the whip)')
cap('117:can 118:keep 119:a', 838, 848, y=112, shadow=True)
cap('120:competitor *121:alive', 848, 870, y=112, shadow=True)
# v10 note #8: "a year or two" fills the distance between the end of the green line (screen x 217, y 1000) and the
# clock: one line from x 245 to 1108 (150 px, "year" 190 px), sitting on the line's level (baseline y 1000), so the
# line runs into the words and the words run into the clock. Nothing is placed around the clock's rings any more.
CAP11 = 150
cap('123:a *124:year 125:or 126:two', WF[123], 890, y=1000 - CAP.with_(size=CAP11).cap() / 2, x_left=245,
    size=CAP11, esize=CAP11 * 76 / 60, shadow=True, drift=0,
    name='Caption · a year or two (fills the gap from the end of the line to the clock, once the camera has stopped)')
TA, TE = 823, 890
KX, VX, PX, CLX = 960, 2900, 4800, 6700
DRIFT = 2.5
CB_TRACK = cubic_bezier(.45, 0, .12, 1)
X_STOP = 5965                                   # v8's camera on frame 868 (note #12: "stop here")
MOVES = [(831, 845), (848, 861), (862.5, 872)]
HOLDS = [(829, KX), (846.5, VX), (862, PX), (872, X_STOP)]
DRIFT_END = MOVES[-1][0]                        # the slow drift ends as the last glide starts; then a full stop
x0_ = KX - DRIFT * (HOLDS[0][0] - TA)
DIST = []
for (fh, xh), (m0, m1) in zip(HOLDS[1:], MOVES):
    DIST.append(xh - (x0_ + DRIFT * (min(fh, DRIFT_END) - TA) + sum(DIST)))


def track_x(f):
    return x0_ + DRIFT * (min(f, DRIFT_END) - TA) + sum(d * CB_TRACK(min(1.0, max(0.0, (f - m0) / (m1 - m0))))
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
CLK = b.group('Clock (70 %, still: v9 #12 no zoom into it), arrow hands turning', TRK, CA11, TE,
              pos=(CLX, 520), anchor=(CLX, 520), scale=(70, 70), rot=-8)


# v11 note #11: new hands and a new centre. The thin arrow hands and the small hub (which sat UNDER the hands, so their
# tails crossed it) are gone. Dauphine hands instead: a long tapered blade with a lit and a shaded facet and a short
# counterweight tail, a faint glow in the ECG green and a soft shadow that keeps one light direction as they turn; the
# minute hand rides over the hour hand, and a domed centre cap with an ECG-green jewel sits on top of both.
def dauphine(L, wb, tail, side=0):
    """A dauphine hand pointing up from the hub (world units): side -1 = left facet, +1 = right facet, 0 = the whole
    silhouette (for the glow and the shadow)."""
    wt = wb * 0.5
    if side:
        pts = [(0, tail), (side * wt / 2, tail), (side * wb / 2, 0), (0, -L)]
    else:
        pts = [(-wt / 2, tail), (-wb / 2, 0), (0, -L), (wb / 2, 0), (wt / 2, tail)]
    return [M(CLX + pts[0][0], 520 + pts[0][1])] + [Ln(CLX + x_, 520 + y_) for x_, y_ in pts[1:]] + [{"type": "close"}]


HANDS = [('minute', (268, 13, 44), 1.2), ('hour', (176, 18, 32), 0.3)]
hand_rot = lambda turns: fnp(CA11, 889, lambda t, n_=turns: 360 * n_ * CB_STATE(t))
# the centre cap first (created first = on top of the hands)
b.rect('centre jewel (ECG green)', CLK, CA11, TE, (9, 9), ECG_G[:3] + [1], pos=(CLX, 520), radius=4.5)
b.rect('centre cap (domed: white -> pale grey)', CLK, CA11, TE, (26, 26), [1, 1, 1, 1], pos=(CLX, 520), radius=13,
       gradient=grad_radial((26, 26), [1, 1, 1, 1], [0.78, 0.82, 0.80, 1]))
csh = b.rect('centre cap shadow', CLK, CA11, TE, (28, 28), [0, 0, 0, 0.5], pos=(CLX + 2, 523), radius=14)
b.blur(csh, 4)
for hand, (L, wb, tail), turns in HANDS:
    hg = b.group(f'{hand} hand (dauphine)', CLK, CA11, TE, pos=(CLX, 520), anchor=(CLX, 520))
    b.shape(f'{hand} hand · lit facet', hg, CA11, TE, dauphine(L, wb, tail, -1), fill=[1, 1, 1, 0.97])
    b.shape(f'{hand} hand · shaded facet', hg, CA11, TE, dauphine(L, wb, tail, 1), fill=[0.78, 0.83, 0.80, 0.97])
    gl_ = b.shape(f'{hand} hand · glow (ECG green)', hg, CA11, TE, dauphine(L, wb, tail), fill=ECG_G[:3] + [0.5])
    b.blur(gl_, 9)
    b.screen(gl_)
    b.keys(hg, 'rotation', hand_rot(turns), 'hand')
for hand, (L, wb, tail), turns in HANDS:          # the shadows under both hands, offset in the clock's own space
    hs = b.group(f'{hand} hand shadow', CLK, CA11, TE, pos=(CLX + 3, 525), anchor=(CLX, 520))
    sh_ = b.shape(f'{hand} hand shadow', hs, CA11, TE, dauphine(L, wb, tail), fill=[0, 0, 0, 0.55])
    b.blur(sh_, 5)
    b.keys(hs, 'rotation', hand_rot(turns), 'hands')
# the three Roman numeral rings (v9 #12: no tunnel push any more; they stay where they are)
RING_PUSH = [(300, 44, 80), (520, 64, 55), (820, 96, 35)]
for ring, (rad, size, op) in enumerate(RING_PUSH):
    RG = b.group(f'ring {ring + 1} (r {rad})', CLK, CA11, TE, pos=(CLX, 520), anchor=(CLX, 520))
    st = Style(NEWS_FAMILY, 'Regular', size, 400, 36, 0, '#46FF8C')
    for k, rn in enumerate(ROMAN):
        th = math.radians(k * 30 - 90 + ring * 15)
        x, y = CLX + rad * math.cos(th), 520 + rad * math.sin(th)
        tx, tb = centred(st, rn, x, y)
        b.text(f'ring {ring + 1} · {rn}', RG, CA11, TE, rn, st, (tx, tb), opacity=op)
    b.rect(f'ring {ring + 1} circle', RG, CA11, TE, (2 * rad + 120, 2 * rad + 120), [1, 1, 1, 0], pos=(CLX, 520),
           radius=rad + 60, fill=False, stroke=(hexc('#46FF8C')[:3] + [op / 300], 3))   # v11 #11: 2 -> 3 px
# v7 note #13: the clock is no longer golden: its glow, numerals and rings take the ECG line's green (#46FF8C)
b.rect('Green glow (the ECG green)', TRK, CA11, TE, (1600, 1600), ECG_G[:3] + [0], pos=(CLX, 520),
       gradient=grad_radial((1600, 1600), ECG_G[:3] + [0.20], ECG_G[:3] + [0.0]))
# v10 notes #10 #11: no dotted pattern here either (the canvas, the columns and the track are one ground)
b.rect('Track ground #060608 (v12: the 0:26 graph ground)', TRK, TA0, TE, (12400, 3000), HK_DARK, pos=(2400, 520))

# ================================================================== S12 · 890-987
S12 = scene('S12 · Payoff: grads, the Wispr team under a ref_type 1:24 caption, the campus map keeps lighting, Lawn at night',
            890, END)
# v12: letterbox bars on the payoff footage (they cut out for the campus map, 938-962, and back in for the Lawn)
letterbox(S12, 890, 938, 120, name='Letterbox bars (v12: grads, the Wispr team)')
letterbox(S12, 963, END, 120, name='Letterbox bars (v12: the class walks the Lawn)')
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
# v10 note #9: no white flashes. The map forms out of dots instead. Over the team shot, white dots start to appear
# one by one across the frame (924-934, scattered further out than the map they belong to). From 929 they fly in to
# their places in the US grid on the state curve, each drawn as a short streak of its last quarter frame (motion blur),
# and they land 937-944, so the US takes shape as the map shot arrives (938). Then the rest of the grid fades in
# under them as they dim to it, and the campuses light up, the UVA node pops and the arcs fan out, as before.
FM_C = (960, 520)                                     # world point the swarm converges on (the map's middle)
rr9 = random.Random(9)
GRID = []
for (y, x0, x1) in MAP['rows']:
    for k in range(int(round((x1 - x0) / pitch)) + 1):
        GRID.append((x0 + k * pitch, y))
FDOTS = []
for (tx, ty) in rr9.sample(GRID, 1100):
    sx = FM_C[0] + (tx - FM_C[0]) * 1.7 + rr9.uniform(-240, 240)
    sy = FM_C[1] + (ty - FM_C[1]) * 1.7 + rr9.uniform(-200, 200)
    fa = 924 + rr9.random() * 10                      # appears
    fs = max(fa + 3, 929 + rr9.random() * 5)          # starts to fly
    fl = fs + 8 + rr9.random() * 2.5                  # lands
    FDOTS.append((sx, sy, tx, ty, fa, fs, fl))
FM_LAST = math.ceil(max(d[6] for d in FDOTS))


def fdot_at(d, t):
    sx, sy, tx, ty, fa, fs, fl = d
    u = min(1.0, max(0.0, (t - fs) / (fl - fs)))
    pre = 0.06 * CB_STATE(min(1.0, max(0.0, (t - fa) / max(1.0, fs - fa))))   # a slow lean before the flight
    m = pre + (1 - pre) * CB_STATE(u)
    return lerp(sx, tx, m), lerp(sy, ty, m)


FPRE = b.group('Map forming · dots over the team shot (924-937)', S12, 924, 938, pos=(1100, 540), anchor=(1100, 520))
GLOW_FM = {"type": "dropShadow", "enabled": True, "blendMode": "screen", "blurRadius": 8, "color": [1, 1, 1, 0.55],
           "offset": [0, 0], "spreadRadius": 0}
b.effect(FPRE, GLOW_FM)


def fdots_frame(parent, f):
    """One frame of the swarm: appearing dots (small, pale), flying/holding dots (streaks), landed dots (grid size,
    dimming to the grid)."""
    small, mid, land = [], [], []
    for d in FDOTS:
        sx, sy, tx, ty, fa, fs, fl = d
        if f < fa:
            continue
        x1_, y1_ = fdot_at(d, f)
        if f >= fl:
            land += [M(tx, ty), Ln(tx + 0.01, ty)]
            continue
        x0_, y0_ = fdot_at(d, f - 0.25)               # a quarter-frame streak: motion blur, not warp lines
        if abs(x1_ - x0_) + abs(y1_ - y0_) < 0.02:
            x0_ = x1_ - 0.01
        (small if f < fa + 2 else mid).extend([M(x0_, y0_), Ln(x1_, y1_)])
    if small:
        b.shape(f'appearing dots · frame {f}', parent, f, f + 1, small, stroke=([1, 1, 1, 1], 2.6, []), opacity=60)
    if mid:
        b.shape(f'dots in flight (streak = their last quarter frame) · frame {f}', parent, f, f + 1, mid,
                stroke=([1, 1, 1, 1], 4.4, []), opacity=82)
    if land:
        op_ = 90 * (1 - CB_EXIT(min(1.0, max(0.0, (f - 940) / 8))))
        b.shape(f'landed dots (dim into the grid) · frame {f}', parent, f, f + 1, land, stroke=([1, 1, 1, 1], 6, []),
                opacity=op_)


for f in range(924, 938):
    fdots_frame(FPRE, f)
MP = b.group('US campus map callback: campuses keep lighting, arcs fan out from UVA', S12, 938, 963, pos=(960, 540),
             anchor=(1100, 520))
b.keys_xy(MP, 'scale', [(938, (100, 100), 'glide'), (963, (112, 112), 'glide')], 'mpz')
b.keys(MP, 'positionX', [(938, 1100, 'glide'), (963, 1060, 'glide')], 'mpx')
FPOST = b.group('Map forming · dots land in the US (938-948)', MP, 938, 949)
b.effect(FPOST, GLOW_FM)
for f in range(938, 949):
    fdots_frame(FPOST, f)
# v9 note #7: the map no longer tilts (its -1.5 -> 1 degree rotation is gone); the slow push stays
UVA = (1407, 502)
camp = [p for batch in MAP['campus_batches'] for p in batch]
rr2 = random.Random(5)
targets = rr2.sample(camp, 14)
for k, (tx, ty) in enumerate(targets):
    f = 944 + k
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
pop_in(UG, 943, 300, 5)
gd_ = us_map(MP, 938, 963, 942, per=1, col=(1, 1, 1, 1), grid_op=0.16)
b.keys(gd_, 'opacity', fnp(940, 947, lambda t: 100 * CB_ENTER(t)), 'gdo')       # the grid fills in under the swarm
ground(S12, 938, 963, HK_DARK, 'Ground #060608 (v12: the 0:26 graph ground; the lilac wash is gone)')
# v10 note #13: "for years to come" is now UVA's graduating class walking down the Lawn toward camera (B49 79.2 s,
# Final Exercises): the next class of the same students the story is about, on the same Lawn
s = clip('grads_lawn', S12, 963, END, look=dict(dim=0.4), name='grads_lawn (B49 79.2 s): the class walks the Lawn')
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
# ================================================================== SOUND (v13): Thunderstruck + SFX
# v13 (the user's notes): the BGM is "Thunderstruck" (instrumental), edited with breaks, risers, dims, filters and
# fades; every v12 effect the user flagged is replaced or removed, and the whole palette is now real camera shutters,
# clean whooshes, booms with subs on the drops, and risers (Epidemic Sound). Everything is a native Audio layer with
# native mixer effects and automation, so it stays editable. Sources are in source/audio/ (kept out of git).
# Times are composition frames (25 fps); a cue whose anchor is X ms into its file starts X ms before its frame.
AUD = ROOT + '/source/audio/'
END_MS = ms(END)


def _env(path):
    """Duration, onset (-30 dB), peak (10 ms RMS) and peak level of a sound file (cached)."""
    import subprocess as sp_, numpy as np_
    raw = sp_.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'],
                  capture_output=True).stdout                  # v13: full band (16 kHz missed a shutter's top)
    x = np_.frombuffer(raw, np_.float32)
    n = len(x) // 480
    env = np_.sqrt((x[:n * 480].reshape(n, 480) ** 2).mean(1) + 1e-12)
    db = 20 * np_.log10(env)
    dur = float(sp_.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path]))
    return {"dur": int(dur * 1000) - 1, "on": int(np_.argmax(db > db.max() - 30)) * 10,
            "pk": int(np_.argmax(env)) * 10, "pkdb": round(float(db.max()), 2)}


_envp = OUT + '/sfx_env48.json'
ENV = json.load(open(_envp)) if os.path.exists(_envp) else {}


def env_of(rel):
    if rel not in ENV:
        ENV[rel] = _env(AUD + rel)
    return ENV[rel]


def vol_keys(lid, pts, tag='av'):
    """Channel-volume automation of an audio layer: pts [(layer ms, linear gain, curve)]; replaces the static volume."""
    kf = []
    for i, (t, v, cv) in enumerate(pts):
        kf.append({"id": b.kid(tag), "layerTime": int(round(t)), "value": {"type": "float", "value": float(v)},
                   "easing": {"type": "hold"} if cv == 'hold' else {"type": "linear"} if cv == 'linear' else ease(cv)})
    A.append({"type": "setFxAutomationKeyframes", "compositionId": C, "layerId": lid,
              "control": {"type": "channel", "propertyType": "volume"}, "keyframes": kf})


def audio_layer(name, rel, aid, start_ms, src_ms, length, gain):
    e = env_of(rel)
    lid = b.nid()
    A.append({"type": "createFxAudioLayer", "compositionId": C, "layerId": lid, "name": name,
              "activeRange": {"start": int(start_ms), "duration": int(length)},
              "sourceRange": {"start": int(src_ms), "duration": int(length)},
              "sourceIntrinsicDuration": e['dur'], "volume": float(gain), "source": {"assetId": aid}})
    asset(aid, 'audio', AUD + rel)
    return lid


CUES = []
SFX_TRIM = -4.0                                      # every cue, relative to its listed level (mix balance)


def sfx(rel, frame, target_db, what, align='pk', max_ms=None, fade_ms=60, src=0, at=None, fade_in_ms=0):
    """One effect, its anchor on `frame`, its 10 ms peak at target_db dBFS before the master.
    The anchor is the file's loudest 10 ms ('pk'), its onset ('on'), its start, or an explicit time `at` (ms into the
    file, e.g. a shutter's main click). `src` skips the start of the file; `max_ms` trims the tail with a short fade."""
    e = env_of(rel)
    anchor = (at if at is not None else {'pk': e['pk'], 'on': e['on'], 'start': 0}[align]) - src
    start = ms(frame) - anchor
    s_src = src
    if start < 0:
        s_src, start = s_src - start, 0
    length = e['dur'] - s_src
    if max_ms:
        length = min(length, max_ms)
    length = min(length, END_MS - start)
    gain = 10 ** ((target_db + SFX_TRIM - e['pkdb']) / 20)
    stem = rel.split('/')[-1].rsplit('.', 1)[0]
    lid = audio_layer(f'SFX · {what} · {stem} · frame {frame}', rel, 'sfx-' + stem, start, s_src, length, gain)
    trimmed = length < e['dur'] - s_src - 20
    fade_ms = min(fade_ms, max(4, (length - fade_in_ms) // 2))
    if trimmed or fade_in_ms:
        pts = [(0, 0.0 if fade_in_ms else gain, 'linear')]
        if fade_in_ms:
            pts.append((fade_in_ms, gain, 'linear'))
        if trimmed:
            pts += [(max(fade_in_ms, length - fade_ms), gain, 'linear'), (length, 0.0, 'linear')]
        vol_keys(lid, pts)
    CUES.append(frame)
    return lid


dB = lambda x: 10 ** (x / 20)

# ==================================================================================================== THE MUSIC
# v13: "Thunderstruck" (AC/DC, instrumental), supplied by the user. It is edited to the story, not laid under it:
# five pieces of the song, each joined inside a silence break so no join is heard, and four drops, each after a
# break, the way the reference reel does it. Hit times were measured in the decoded file (onsets, 10 ms resolution).
#   A  0-309      the intro riff (filtered, opening up) and the "thunder" hits: 29.30 s lands on the party (67),
#                 30.67 on the Doorlist wordmark (101), 32.46 on the whip to the wristbands (146), 35.16 on the
#                 aerials, 36.07 on the US map, 38.76 the last hit before the question (303.5); then it stops.
#   Q  330-374    the question: the riff creeps back, quiet and under a closed low-pass, opening towards "Because"
#   B  377-611    "Because": the full-band verse (52.28 s, the first full-band downbeat) to "distribution"
#   C  620-889    "$2B": the loudest pre-solo phrase (113.46 s); dips for the punchline, dims under the clock
#   D  890-978    "The distribution": the slam after the song's stop-time break (162.33 s)
#   E  980-end    "come": the song's own last chord (289.32 s)
MUS_REL = 'music/thunderstruck_instr.wav'
MUS_TRIM = -16.0                                     # the bed's level; the riff is lifted per segment


def ramp(f0, f1, d0, d1, curve=None, step=1.5):
    """Volume points (frame, dB) from d0 to d1 over f0-f1, sampled along a cubic-bezier (linear between samples)."""
    curve = curve or CB_STATE
    n = max(1, int((f1 - f0) / step))
    return [(f0 + (f1 - f0) * k / n, d0 + (d1 - d0) * curve(k / n)) for k in range(n + 1)]


def mus_seg(tag, what, start_f, src_s, end_f, pre_ms, trim=0.0):
    """One piece of the song: its hit (src_s) on start_f; the layer starts pre_ms earlier. EQ (low cut, a presence
    dip for the voice, a low-pass that the automation moves) and a compressor keyed by the VO (ducking)."""
    st = ms(start_f) - pre_ms
    length = ms(end_f) - st
    lid = audio_layer(f'Music {tag} · Thunderstruck (instrumental) · {what}', MUS_REL, 'bgm-thunderstruck', st,
                      int(round(src_s * 1000)) - pre_ms, length, 1.0)
    A.append({"type": "updateFxMixerChannel", "compositionId": C, "layerId": lid, "values": {"trimDb": MUS_TRIM + trim}})
    hc = b.neff()
    A.append({"type": "addFxMixerEffect", "compositionId": C, "layerId": lid, "effect": {"id": b.neff(), "enabled": True,
              "effect": {"type": "eq", "bands": [
                  {"id": b.neff(), "enabled": True, "shape": "lowCut", "frequencyHz": 35.0, "gainDb": 0.0, "q": 0.7,
                   "slopeDbPerOct": 12},
                  {"id": b.neff(), "enabled": True, "shape": "bell", "frequencyHz": 2800.0, "gainDb": -4.0, "q": 0.8},
                  {"id": hc, "enabled": True, "shape": "highCut", "frequencyHz": 20000.0, "gainDb": 0.0, "q": 0.7,
                   "slopeDbPerOct": 24}]}}})
    A.append({"type": "addFxMixerEffect", "compositionId": C, "layerId": lid, "effect": {"id": b.neff(), "enabled": True,
              "effect": {"type": "compressor", "thresholdDb": -24.0, "ratio": 2.0, "attackMs": 15.0,
                         "releaseMs": 400.0, "kneeDb": 6.0, "makeupDb": 0.0, "detection": "rms",
                         "sidechain": {"layerId": 5}}}})
    return lid, hc, st


def mvol(lid, st, pts, tag):
    """Volume automation from composition-frame points [(frame, dB or None for silence)], all linear segments
    (a jump is two points 2 ms apart)."""
    kf, last = [], -1
    for f, d in pts:
        t = max(0, int(round(ms(f) - st)))
        if t <= last:
            t = last + 1
        last = t
        kf.append((t, 0.0 if d is None else dB(d), 'linear'))
    vol_keys(lid, kf, tag)


def mlp(lid, hc, st, pts, tag):
    """Low-pass automation from composition-frame points [(frame, Hz)], linear between points; sweeps are sampled
    by octaves along the state curve with sweep()."""
    kf, last = [], -1
    for f, hz in pts:
        t = max(0, int(round(ms(f) - st)))
        if t <= last:
            t = last + 1
        last = t
        kf.append({"id": b.kid(tag), "layerTime": t, "value": {"type": "float", "value": float(hz)},
                   "easing": {"type": "linear"}})
    A.append({"type": "setFxAutomationKeyframes", "compositionId": C, "layerId": lid,
              "control": {"type": "item", "itemId": hc, "propertyName": "frequencyHz"}, "keyframes": kf})


def sweep(f0, f1, h0, h1, curve=None, step=1.5):
    curve = curve or CB_STATE
    n = max(1, int((f1 - f0) / step))
    return [(f0 + (f1 - f0) * k / n, h0 * (h1 / h0) ** curve(k / n)) for k in range(n + 1)]


J = 0.05                                             # 2 ms: the width of a jump
RIFF = 14.0                                          # the intro riff is ~13 dB under the full band: lift it
A_BODY = 5.0                                         # A after the door: riff + hits, still under the full band

# ---- A: the hook and the "thunder" hits (0-309)
MA, HA, STA = mus_seg('A', 'intro riff + the thunder hits; 29.30 s on the party (67), cut after the 38.76 s hit',
                      67, 29.304, 309, 2680)
mvol(MA, STA, [(0, None), (2, RIFF)] +                                   # in with the first frame, filtered
     [(63.5, RIFF), (64.5, None),                                         # BREAK: the riff stops on the white-out ...
      (66.9, None), (66.9 + J, A_BODY + 2.0)] +                           # ... and the hit lands on the party
     ramp(67, 80, A_BODY + 2.0, A_BODY)[1:] +
     [(89.5, A_BODY), (90, A_BODY + 3.0)] +                                           # behind the door: a little lift, muffled
     [(100.9, A_BODY + 3.0), (101.1, A_BODY + 2.0)] + ramp(101.1, 112, A_BODY + 2.0, A_BODY)[1:] +   # the door opens (30.67 s hit)
     [(303.6, A_BODY)] + ramp(303.6, 309, A_BODY, -40.0)[1:] + [(309, None)],  # STOP: the last hit rings out under "So"
     'mA')
mlp(MA, HA, STA, sweep(0, 58, 2200, 18000, CB_ENTER) +                    # the hook: the riff opens over the wall
    [(66.9, 18000), (66.9 + J, 20000), (89.9, 20000), (90, 420), (93, 420)] +   # the door: through a wall ...
    sweep(93, 101, 420, 20000) + [(309, 20000)], 'hA')                   # ... open on the wordmark

# ---- Q: under the question (330-374): the riff creeps back, closed down, and stops a breath before "Because"
MQ, HQ, STQ = mus_seg('Q', 'the question: the riff creeps back under a low-pass, stops before "Because"',
                      330, 12.0, 374, 0)
mvol(MQ, STQ, ramp(330, 368, -30.0, RIFF - 5.0, CB_ENTER) + [(372, RIFF - 5.0), (374, None)], 'mQ')
mlp(MQ, HQ, STQ, [(330, 300)] + sweep(336, 372, 300, 2400) + [(374, 2400)], 'hQ')

# ---- B: "Because" (377-611): the full band, a dim under "making the smarter" and open on the flash
MB, HB, STB = mus_seg('B', '"Because": the full-band verse from 52.28 s, to "distribution"', 377, 52.276, 611, 36)
mvol(MB, STB, [(377 - 1, 2.0)] + ramp(377, 395, 2.0, 0.0)[1:] +
     [(551, 0.0)] + ramp(551, 554, 0.0, -4.0)[1:] + [(571.9, -4.0), (572, 1.5)] + ramp(572, 584, 1.5, 0.0)[1:] +
     [(607, 0.0)] + ramp(607, 611, 0.0, -40.0, CB_EXIT)[1:] + [(611, None)], 'mB')     # BREAK 611-620
mlp(MB, HB, STB, [(377 - 1, 20000), (551, 20000)] + sweep(551, 555, 20000, 900) +    # "making the smarter": dimmed
    [(571.9, 900), (572, 20000), (611, 20000)], 'hB')                                 # open on the flash

# ---- C: "$2B" (620-889): full, the punchline dip, the serious line dimmed under the clock
MC_, HC_, STC = mus_seg('C', '"$2B": the loudest pre-solo phrase from 113.46 s; the punchline dip; the clock dim',
                        620, 113.456, 889, 30, trim=-2.0)
mvol(MC_, STC, [(620 - 1, 2.0)] + ramp(620, 640, 2.0, 0.0)[1:] +
     [(796, 0.0)] + ramp(796, 800, 0.0, -12.0)[1:] + [(805.9, -12.0), (806, 1.5)] +   # "what" ... "Doorlist"
     ramp(806, 820, 1.5, 0.0)[1:] +
     [(822, 0.0)] + ramp(822, 830, 0.0, -8.0)[1:] + [(862, -8.0)] + ramp(862, 887, -8.0, -3.0, CB_ENTER)[1:] +
     [(888, -3.0), (888.6, None), (889, None)], 'mC')                                 # BREAK 888.6-890
mlp(MC_, HC_, STC, [(620 - 1, 20000), (796, 20000)] + sweep(796, 800, 20000, 900) + [(805.9, 900), (806, 20000),
    (822, 20000)] + sweep(822, 830, 20000, 1000) + [(862, 1000)] + sweep(862, 888, 1000, 5000, CB_ENTER) +
    [(889, 5000)], 'hC')

# ---- D: "The distribution" (890-978): the slam after the stop-time break, a 2-frame break before the last chord
MD, HD, STD = mus_seg('D', '"The distribution": the slam at 162.33 s (after the song\'s stop-time break)',
                      890, 162.332, 978, 30)
mvol(MD, STD, [(890 - 1, 2.0)] + ramp(890, 905, 2.0, 0.0)[1:] + [(975, 0.0)] + ramp(975, 978, 0.0, -40.0, CB_EXIT)[1:] +
     [(978, None)], 'mD')
mlp(MD, HD, STD, [(890 - 1, 12000), (978, 12000)], 'hD')                    # a little softer at the top, under the VO

# ---- E: "come" (980-end): the song's own final chord
ME, HE, STE = mus_seg('E', '"come": the song\'s last chord (289.32 s), to the end', 980, 289.318, END, 28)
mvol(ME, STE, [(980 - 1, 2.0), (983, 2.0)] + ramp(983, END, 2.0, -30.0, CB_EXIT)[1:], 'mE')
mlp(ME, HE, STE, [(980 - 1, 20000), (END, 20000)], 'hE')

# ---- party ambience: a crowd under the party (67-89), muffled behind the door (90-100), gone in the glitch (113)
AMB = audio_layer('Ambience · party crowd (bar10) · under the party and through the door', 'sfx/bar10.mp3',
                  'amb-bar10', ms(67), 60000, ms(114) - ms(67), dB(-6))
AHC = b.neff()
A.append({"type": "addFxMixerEffect", "compositionId": C, "layerId": AMB, "effect": {"id": b.neff(), "enabled": True,
          "effect": {"type": "eq", "bands": [{"id": AHC, "enabled": True, "shape": "highCut", "frequencyHz": 20000.0,
                                              "gainDb": 0.0, "q": 0.7, "slopeDbPerOct": 24}]}}})
A.append({"type": "setFxAutomationKeyframes", "compositionId": C, "layerId": AMB,
          "control": {"type": "item", "itemId": AHC, "propertyName": "frequencyHz"},
          "keyframes": [{"id": b.kid('ahc'), "layerTime": t, "value": {"type": "float", "value": v},
                         "easing": {"type": "linear"}}
                        for t, v in [(0, 20000.0), (ms(89.9) - ms(67), 20000.0), (ms(90) - ms(67), 500.0),
                                     (ms(93) - ms(67), 500.0), (ms(101) - ms(67), 9000.0)]]})
vol_keys(AMB, [(0, 0.0, 'linear'), (60, dB(-6), 'linear'), (ms(108) - ms(67), dB(-6), 'linear'),
               (ms(114) - ms(67), 0.0, 'linear')], 'amb')

# ==================================================================================================== THE EFFECTS
# v13: one sound language, from the reference reel: real camera shutters on cuts, flashes and words popping up;
# a few clean air whooshes on the big camera moves; a low boom with a sub under each of the four drops; a riser
# into each drop. No glitch, beep, chime, pop or UI sounds anywhere (the v12 ones measured as tonal, "beepy").
# Sources: Epidemic Sound (source/audio/sfx_es/, see _manifest.tsv). A shutter's anchor is its main click.
ES = 'sfx_es/'
# short shutters for rapid cuts: (file, main click ms) - trimmed to the click and a little of its tail
SNAP = [(ES + 's_f4_02.wav', 90), (ES + 's_g2.wav', 54), (ES + 's_f4_03.wav', 80), (ES + 's_f4_01.wav', 114),
        (ES + 's_sony.wav', 236)]


def snap(frame, db, what, k=0, tail=130):
    f_, at_ = SNAP[k % len(SNAP)]
    return sfx(f_, frame, db, what, at=at_, src=max(0, at_ - 40), max_ms=40 + tail, fade_ms=50)


def shutter(name, frame, db, what, at, src=0, max_ms=None):
    return sfx(ES + name + '.wav', frame, db, what, at=at, src=src, max_ms=max_ms, fade_ms=90)


def boom(frame, db, what, kind='b_deep', sub_db=None, max_ms=1800):
    at_ = {'b_deep': 20, 'b_hard01': 28, 'b_distkick': 4, 'b_cinlow': 64}[kind]
    sfx(ES + kind + '.wav', frame, db, what + ' (boom)', at=at_, max_ms=max_ms, fade_ms=600)
    if sub_db is not None:
        sfx(ES + 'sub_short.wav', frame, sub_db, what + ' (sub drop)', at=126, max_ms=900, fade_ms=300)


def riser(frame, db, what, name='r_whfast1', lead=None):
    """A riser whose peak lands just before `frame` and is cut there (the drop follows). lead: frames of it to keep."""
    e = env_of(ES + name + '.wav')
    pk = e['pk']
    src = 0 if lead is None else max(0, pk - lead * 40)
    return sfx(ES + name + '.wav', frame - 0.15, db, what, at=pk, src=src, max_ms=pk - src + 4, fade_ms=12,
               fade_in_ms=120 if lead is not None else 0)


def whoosh(name, frame, db, what, max_ms=None):
    return sfx(ES + name + '.wav', frame, db, what, max_ms=max_ms, fade_ms=120)


# ---- the hook (0-66): a shutter on every white block, tile and flash (the user's note at 0:01)
shutter('s_g2', 0, -24, 'the first frame: a shutter', 54)
shutter('s_d7200', 10, -22, '"Flow": the white silhouette flashes (a two-part DSLR shutter)', 54, max_ms=500)
shutter('s_f4_01', 17, -25, 'the centre panel goes white', 114)
for k, f_ in enumerate([19, 22, 23, 24, 26, 28, 30]):
    snap(f_, -29 if k % 2 else -28, 'a tile pops in', k)
shutter('s_zenit01', 32, -23, 'the topic switch: the centre whites out (a heavier shutter)', 196, src=150)
shutter('s_f4_01', 34, -26, '"college": the Rotunda', 114)
for k, f_ in enumerate([35, 36, 37, 38, 39, 40]):
    snap(f_, -31, 'a tile turns into the college (motor-drive run)', k + 1, tail=60)
shutter('s_g2', 44, -24, 'the centre goes white for "app"', 54)
snap(48, -29, 'a tile turns into a QR ticket', 2)
shutter('s_sony', 52, -25, 'the centre goes white for "students"', 236, src=190)
shutter('s_f4_01', 54, -25, '"students": a student points into the lens', 114)
for k, f_ in enumerate([55, 56, 57, 58, 59, 60]):
    snap(f_, -31, 'a tile turns into a party (motor-drive run)', k + 3, tail=60)
for k, f_ in enumerate([62, 63, 64, 65]):
    snap(f_, -31 + 2 * k, 'the wall whites out, tile by tile', k)
riser(67, -21, 'riser under the white-out, into the party', 'r_whfast1', lead=26)
# DROP 1: the party (music A's first hit)
boom(67, -16, 'DROP 1: the party lands', 'b_deep', sub_db=-20)
shutter('s_eos5d', 89, -22, 'the white frame into the door (a big SLR shutter)', 478, src=350)
whoosh('w_office2', 96, -29, 'the camera trucks right beside the door')
boom(101, -19, '"Doorlist": the wordmark, on the 30.67 s hit', 'b_hard01', max_ms=1400)
whoosh('w_brightfast', 114, -26, 'the glitch out to the Rotunda (air, not a glitch sound)')
# ---- S3: UVA, the wristbands, the QR
whoosh('w_classic', 130, -25, 'whip')
whoosh('w_harshdry', 146, -26, 'whip onto the wristbands (on the 32.46 s hit)')
for f_ in (165, 171, 177):
    whoosh('w_office2', f_, -31, 'a wristband rises in')
shutter('s_zenit01', 189, -23, 'the bands turn into the phone (was a glitch: the user\'s note at 0:07)', 196, src=150)
snap(193, -28, '"QR": the screen wakes', 1)
shutter('s_g2', 198, -25, 'the QR lands (its flash)', 54)
# (205: the check badge's tick is removed, not replaced: the user's note at 0:08)
# ---- S4: scale
snap(219, -30, 'aerial cut', 0)
snap(227, -30, 'aerial cut', 2)
shutter('s_g2', 234, -26, 'the US map', 54)
for k, f_ in enumerate([274, 277, 280, 283, 286, 289, 292, 295, 298, 301]):
    if f_ == 292:
        shutter('s_d7200', f_, -25, '"3,000,000+" lands', 54, max_ms=500)
    else:
        snap(f_, -30, 'a crowd match cut under the counter', k)
shutter('s_eos5d', 306, -22, 'the negative flash into the question (two-part: the second click is "So")', 388,
        src=300)
# ---- S5: the question (the user's note at 0:12: a shutter for every word that pops up)
for k, (f_, w_) in enumerate([(316, 'why'), (322, 'is'), (324, 'a'), (327, 'dictation'), (340, 'company'),
                              (349, 'betting'), (355, 'on'), (358, 'a'), (361, 'party'), (370, 'app?')]):
    if w_ == 'dictation':
        shutter('s_d7200', f_, -25, f'word "{w_}" pops up (and the glass pill)', 54, max_ms=500)
    elif w_ == 'app?':
        shutter('s_zenit01', f_, -24, f'word "{w_}" pops up (the last word)', 196, src=150)
    else:
        snap(f_, -27 if w_ in ('party', 'company') else -28, f'word "{w_}" pops up', k, tail=170)
riser(377, -19, 'riser into "Because"', 'r_buildup', lead=50)
# DROP 2: "Because" (music B)
boom(377, -16, 'DROP 2: "Because"', 'b_deep', sub_db=-20)
whoosh('w_brightfast', 389, -25, 'the dive through the waveform wipe into NOVA-3')
# ---- S6: the voice-AI race: a shutter on every title switch (the user's note at 0:16)
for k, f_ in enumerate([393, 396, 399, 402, 405, 409, 412, 415, 418, 421, 424, 427, 430]):
    snap(f_, -29, 'a title match cut (motor-drive run)', k, tail=90)
shutter('s_d7200', 433, -24, 'the flash cut to the GPU rack', 54, max_ms=500)
shutter('s_g2', 441, -25, 'the flash cut to the fan wall', 54)
shutter('s_zenit01', 449, -23, '"accurate": the flash cut to the chart', 196, src=150)
# ---- S7: raising (the user's note at 0:18: the whoosh is replaced)
shutter('s_g2', 459, -25, 'the hard cut to the WER card', 54)
whoosh('w_office2', 467, -28, 'the WER card zooms out (a soft swish)')
for f_ in (470, 472, 474):
    sfx(ES + 'c_tech05.wav', f_, -31, 'a down arrow (a tiny click)', align='start')
whoosh('w_classic', 481, -25, 'the page scrolls up to the three videos')
shutter('s_f4_01', 513, -26, '"Wispr": the logo pops', 114)
# ---- S8: the smarter move (the user's notes at 0:21, 0:22, 0:23)
shutter('s_sony', 524, -24, 'the hard cut to the stage (replaces the 0:21 glitch + whip)', 236, src=190)
shutter('s_f4_03', 534, -25, 'the cut to the team', 80)
shutter('s_eos5d', 552, -22, 'the negative flash into the barrel card (as at 306)', 388, src=300)
snap(557, -29, 'word "the" pops up', 1, tail=170)
snap(562, -28, 'word "smarter" pops up', 2, tail=170)
shutter('s_zenit01', 572, -22, '"move": the white flash (replaces the 0:22 flash sound)', 196, src=150)
# (575-599: nothing, as asked: the 0:23 whoosh and HUD beeps are removed)
riser(620, -20, 'riser into the $2B', 'r_whfast1', lead=20)
# DROP 3: "$2B" (music C)
boom(620, -16, 'DROP 3: "$2B"', 'b_hard01', sub_db=-20)
# ---- S9: the canvas
whoosh('w_classic', 643, -27, 'onto the growth chart')
whoosh('w_brightfast', 708, -25, 'the whip to "acquire" (replaces the 0:28 transition sound)')
shutter('s_g2', 711, -24, 'the green brackets lock on Wispr Flow (a viewfinder)', 54)
shutter('s_f4_02', 722, -26, 'the brackets take Doorlist ("a company")', 90)
whoosh('w_office2', 730, -28, 'the camera moves to Wispr Flow + Doorlist')
for f_ in (766, 769, 772):
    sfx(ES + 'c_tech05.wav', f_, -31, 'a down arrow (a tiny click)', align='start')
whoosh('w_classic', 781, -25, 'the tilt into the four cards')
# ---- S10: the punchline
for k, f_ in enumerate([787, 790, 792, 795, 797, 800, 802]):
    snap(f_, -30, 'the cards switch pictures (motor-drive run)', k, tail=80)
boom(806, -17, '"Doorlist": the punch-in flash', 'b_distkick', max_ms=1400)
shutter('s_d7200', 806, -22, '"Doorlist": the flash', 54, max_ms=500)
# ---- S11: the competitor line, the clock
sfx('sfx/clock_tick.mp3', 829, -26, 'the clock ticks', align='start', src=1140, max_ms=2400, fade_ms=300)
riser(890, -20, 'riser into "The distribution"', 'r_whfast1', lead=22)
# DROP 4: "The distribution" (music D)
boom(890, -16, 'DROP 4: "The distribution"', 'b_deep', sub_db=-20)
# ---- S12: the payoff
shutter('s_f4_02', 908, -26, 'the cut to the Wispr team', 90)
whoosh('w_deeprev', 938, -26, 'the particles gather into the campus map')
for f_ in (944, 949, 954):
    sfx(ES + 'c_tech05.wav', f_, -31, 'a campus lights up (a tiny click)', align='start')
shutter('s_g2', 963, -25, 'the cut to the Lawn', 54)
boom(980, -17, '"come": the last chord', 'b_deep', max_ms=ms(END) - ms(980) + 1)
json.dump(ENV, open(_envp, 'w'), indent=1)
A.append({"type": "addFxMixerEffect", "compositionId": C, "effect": {"id": 1, "enabled": True, "effect": {
    "type": "compressor", "thresholdDb": -26.0, "ratio": 2.5, "attackMs": 8.0, "releaseMs": 120.0, "kneeDb": 6.0,
    "makeupDb": 0.0, "detection": "rms"}}})
A.append({"type": "addFxMixerEffect", "compositionId": C, "effect": {"id": 2, "enabled": True, "effect": {
    "type": "limiter", "ceilingDb": -2.0, "inputDb": 9.5, "lookaheadMs": 5.0, "releaseMs": 80.0, "truePeak": True,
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
