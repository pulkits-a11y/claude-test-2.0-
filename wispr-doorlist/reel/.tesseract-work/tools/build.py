"""Generate the Tesseract action batch for the Wispr Flow x Doorlist reel.

Inputs: .tesseract-work/timeline.json (plan cuts re-timed to the processed VO),
.tesseract-work/selects/selects.json + stills.json (25 fps selects), build/map.json.
Output: .tesseract-work/build/actions.json, assets.json, blend.json.

Every frame number below is a composition frame at 25 fps; blib converts to each
layer's local clock. Plan frame numbers are noted as "plan NNN" where they help.

Root layer order (top -> bottom), plan section 6:
  logo placeholder > white flashes > film finish (grain 0.12 + vignette) > type
  > glitch micro-cuts > scene visuals.
"""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blib import *
from tl import TL, END, WF, SHOT, SCENE, win, scene_vis

WORK = ROOT + '/.tesseract-work'
OUT = WORK + '/build'
os.makedirs(OUT, exist_ok=True)
SEL = json.load(open(WORK + '/selects/selects.json'))
STILLS = json.load(open(WORK + '/selects/stills.json'))
MAP = json.load(open(OUT + '/map.json'))

b = Builder()
A = b.A
rnd = random.Random(20261202)
ASSETS = []


def asset(aid, kind, path):
    if aid not in [x[0] for x in ASSETS]:
        ASSETS.append((aid, kind, path))
    return aid


# Shots whose caption band is light after the dim (measured on the selects: band luma > 0.5).
# Plan section 9: captions "on grey or white: #111111, no shadow"; these take the dark caption
# and the plan's lowest dim (0.15) so the dark caption keeps its contrast.
LIGHT_SHOTS = {16, 20, 22, 24, 26, 36, 44}
LIGHT_RANGES = sorted(win(n) for n in LIGHT_SHOTS)


def light_at_frame(f):
    return any(a <= f < e for a, e in LIGHT_RANGES)


P = lambda n, d, lo, hi, v: {"name": n, "description": d, "min": lo, "max": hi, "default": v}

# =================================================================== media helpers


def fit_custom(src_w, src_h, box_w, box_h, focus=None, zoom=1.0):
    """Cover the box with the source scaled by `zoom`, centred on `focus` (source px)."""
    s = max(box_w / src_w, box_h / src_h) * zoom
    fx, fy = focus if focus else (src_w / 2, src_h / 2)
    cx = box_w / 2 + (src_w / 2 - fx) * s
    cy = box_h / 2 + (src_h / 2 - fy) * s
    hw, hh = src_w * s / 2, src_h * s / 2
    cx = min(max(cx, box_w - hw), hw)
    cy = min(max(cy, box_h - hh), hh)
    return {"custom": {"scale": [s, s], "contentCenter": [cx, cy]}}


def footage(n, parent, box=(W, H), pos=(960, 540), focus=None, zoom=1.0, look=None, name=None, a=None, e=None,
            rot=0, scale=(100, 100), opacity=100, ref=None):
    """Video layer of shot n's select framed into `box` (layer-local), centred at `pos`.
    The select's handle marks frame `ref` (default: the shot's first visual frame)."""
    sel = SEL[str(n)]
    a0, e0 = win(n)
    a = a0 if a is None else a
    e = e0 if e is None else e
    ref = a0 if ref is None else ref
    src_in = sel['handle_ms'] + ms(a) - ms(ref)
    dur = ms(e) - ms(a)
    assert src_in >= 0 and src_in + dur <= sel['dur_ms'], (n, src_in, dur, sel['dur_ms'])
    bw, bh = box
    lid = b.nid()
    b._base("createFxVideoLayer", lid, name or f"Shot {n} · {sel['src']}", parent, a, e,
            {"transform": xf(pos, (bw / 2, bh / 2), scale, rot, opacity),
             "sourceRange": {"start": int(src_in), "duration": dur},
             "sourceIntrinsicDuration": int(sel['dur_ms']), "volume": 0.0,
             "source": {"assetId": sel['asset'], "fit": fit_custom(sel['w'], sel['h'], bw, bh, focus, zoom),
                        "sourceRect": {"x": 0.0, "y": 0.0, "width": float(bw), "height": float(bh)}}})
    L = dict(seed=n * 7 + 3, dim=0.15 if n in LIGHT_SHOTS else sel['dim'], grain=0.18)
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


def black(parent, a, e):
    return ground(parent, a, e, [0, 0, 0, 1], 'Black ground #000000')


def grey(parent, a, e):
    return ground(parent, a, e, hexc('#C8C6C8'), 'Grey ground #C8C6C8')


def radial_glow(parent, a, e, pos=(960, 540), width=900, alpha=0.06):
    return b.rect('Radial glow #FFFFFF 6%, 900 px', parent, a, e, (width, width), [1, 1, 1, 0], pos=pos,
                  gradient=radial((width, width), alpha))


def mosaic(parent, a, px, name):
    lid = b.adjust(name, parent, a, a + 1)
    b.effect(lid, {"type": "mosaic", "horizontalBlocks": max(1, round(W / px)), "verticalBlocks": max(1, round(H / px)),
                   "sharpColors": True})
    return lid


def pixel_resolve(parent, a, name='Pixel resolve'):
    """Plan section 8: mosaic 64 -> 32 -> 16 -> 8 -> 4 -> 0 px, one step per frame (stepped by design)."""
    for k, px in enumerate([64, 32, 16, 8, 4]):
        mosaic(parent, a + k, px, f'{name} · {px} px (frame {a + k})')


def card_footage(n, parent, a, e, width, pos, radius=6, border=None, shadow=None, glow=None, max_h=860,
                 name=None, look=None, ref=None, height=None, focus=None, zoom=1.0):
    """Footage as a card: rounded mask, optional 1 px border, glow copy and soft shadow."""
    sel = SEL[str(n)]
    h = height or min(max_h, round(width * sel['h'] / sel['w']))
    G = b.group(name or f'Shot {n} · {sel["src"]} card', parent, a, e, pos=pos, anchor=pos)
    if border:
        b.rect('Card border 1 px', G, a, e, (width, h), [1, 1, 1, 0], pos=pos, radius=radius, fill=False,
               stroke=(border, 1))
    m = b.rect('Card mask', G, a, e, (width, h), [1, 1, 1, 1], pos=pos, radius=radius)
    v = footage(n, G, box=(width, h), pos=pos, a=a, e=e, look=look, ref=ref, focus=focus, zoom=zoom)
    b.mask(v, m)
    if glow:
        g = b.rect(f'Card tight glow {glow}%', G, a, e, (width, h), [1, 1, 1, 1], pos=pos, radius=radius, opacity=glow)
        b.blur(g, GLOW_TIGHT)
        b.screen(g)
    if shadow:
        dy, sig, al = shadow
        s = b.rect(f'Card shadow 0 {dy} {2 * sig} rgba(0,0,0,{al})', G, a, e, (width, h), [0, 0, 0, al],
                   pos=(pos[0], pos[1] + dy), radius=radius)
        b.blur(s, sig)
    return G, h, v


def land(lid, a, pos_from, pos_to, rot_over=1.5, dur=6):
    """Landing on settle: position first, rotation trails by 2 frames with a 1-2 deg follow-through
    (plan section 10, 'making motion feel hand-made')."""
    b.keys_xy(lid, 'position', [(a, pos_from, 'settle'), (a + dur, pos_to, 'settle')], 'land')
    b.keys(lid, 'rotation', [(a + 2, 0, 'settle'), (a + 2 + dur // 2, rot_over, 'settle'), (a + 2 + dur, 0, 'settle')],
           'lrot')


# =================================================================== text helpers


def parse(spec):
    toks = []
    for tok in spec.split():
        idx, txt = tok.split(':', 1)
        toks.append((int(idx), txt.lstrip('*').replace('_', ' '), txt.startswith('*')))
    return toks


def layout(toks, y, regular, emph, x_left=None, cx=960):
    """Word slots of one caption line: [(x_pen, baseline, style, width)], centred on cx
    (or left-aligned at x_left), cap-height centre on y, emphasis on the same baseline."""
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


def pill(parent, f, x, base, st, width, t0, name):
    """Light pill (plan section 9, ref_type 0:09.33): a white rounded bar, 0.8 x cap height with a
    tight glow, sweeps across the word's slot over the 4 frames before the word lights: it grows
    in from the left for 2 frames, then retracts to the right, uncovering the word."""
    ch = st.cap()
    h = 0.8 * ch
    dark = st.color != '#FFFFFF'          # on grey / white grounds the pill takes the caption's #111111
    fill = hexc(st.color) if dark else [1, 1, 1, 1]
    y = base - ch / 2
    steps = [(f - 4, 'L', 55), (f - 3, 'L', 100), (f - 2, 'R', 62), (f - 1, 'R', 22)]
    steps = [s for s in steps if s[0] >= t0]
    if not steps:
        return
    G = b.group(name, parent, steps[0][0], f)
    for side in 'LR':
        seg = [s for s in steps if s[1] == side]
        if not seg:
            continue
        a0, e0 = seg[0][0], seg[-1][0] + 1
        ax, px = (0, x) if side == 'L' else (width, x + width)
        for sig, op in ([(None, 100)] if dark else [(None, 100), (GLOW_TIGHT, 85)]):
            lid = b.rect(f'pill {"in" if side == "L" else "out"}' + (' · tight glow' if sig else ''), G, a0, e0,
                         (width, h), fill, pos=(px, y), anchor=(ax, h / 2), radius=h / 2, opacity=op,
                         scale=(seg[0][2], 100))
            if sig:
                b.blur(lid, sig)
                b.screen(lid)
            if len(seg) == 2:
                b.keys(lid, 'scaleX', [(seg[0][0], seg[0][2], 'snapOut'), (seg[1][0], seg[1][2], 'snapOut')], 'pill')


def word_layer(parent, f, sa, sb, t, st, pos):
    """One caption word in [sa, sb): ghost (35%) before its frame f, then lights 35 -> 100 over
    3 frames on glide."""
    if sb <= f:
        return b.text(t, parent, sa, sb, t, st, pos, opacity=35)
    lid = b.text(t, parent, sa, sb, t, st, pos)
    if sa <= f:
        b.keys(lid, 'opacity', [(f, 35, 'glide'), (f + 3, 100, 'glide')], 'w')
    return lid


def split_light(segs):
    """Split caption segments where the footage under them turns light (LIGHT_SHOTS)."""
    out = []
    for sa, sb, dk in segs:
        cuts = sorted({sa, sb} | {x for r in LIGHT_RANGES for x in r if sa < x < sb})
        for u, v in zip(cuts, cuts[1:]):
            out.append((u, v, dk or light_at_frame(u)))
    merged = []
    for seg in out:
        if merged and merged[-1][2] == seg[2] and merged[-1][1] == seg[0]:
            merged[-1] = (merged[-1][0], seg[1], seg[2])
        else:
            merged.append(seg)
    return merged


LINES = []          # (parent, y, start, clear, name): checked for same-row overlaps at the end


def handoff(j):
    """Frame where the caption line ending on word j-1 hands over to the line starting on word j:
    the incoming line's 4-frame pre-roll, shortened so the outgoing last word stays lit for at
    least 3 frames. The outgoing line clears on this frame, so two lines never share the row."""
    return min(WF[j], max(WF[j - 1] + 3, WF[j] - 4))


def caption_line(parent, spec, y, clear, t0, line_pill=True, dark=False, dark_from=None, ghost_only=(),
                 x_left=None, regular=None, emph=None, name=None, light_at=None, handover=True):
    """Caption line (plan section 9): words sit in their final slots; each word ghosts 4 frames
    ahead and lights on its frame, or gets a light pill (line start, emphasis words); the line
    clears at `clear`. ghost_only: word indices a scene section gives ghost-then-light instead
    of a pill. dark_from: frame where the line switches to #111111 without shadow (cut to grey).
    light_at: {word index: frame} where a scene section moves a word's light frame.
    handover: when the line clears on the next word's frame, clear at handoff() instead (the next
    caption line takes the row there); False when a big word or beat line follows on that frame."""
    toks = parse(spec)
    light_at = light_at or {}
    first_i, last_i = toks[0][0], toks[-1][0]
    if handover and last_i + 1 < len(WF) and clear == WF[last_i + 1] and clear < b.end[parent]:
        clear = handoff(last_i + 1)

    def style(e, dk):
        if regular is not None:
            return emph if e else regular
        if dk:
            return EMPH_DARK if e else CAPTION_DARK
        return EMPH if e else CAPTION

    slots = layout(toks, y, style(False, dark), style(True, dark), x_left)
    first = light_at.get(first_i, WF[first_i])
    gstart = max(first - 4 if (first_i in light_at or first_i == 0) else handoff(first_i), t0)
    G = b.group(name or ('Caption · ' + ' '.join(t for _, t, _ in toks)), parent, gstart, clear)
    LINES.append((parent, y, gstart, clear, ' '.join(t for _, t, _ in toks)))
    for k, ((i, t, e), (x, base, _, w)) in enumerate(zip(toks, slots)):
        f = light_at.get(i, WF[i])
        use_pill = (e or (k == 0 and line_pill)) and i not in ghost_only
        if use_pill:
            dk_f = dark or (regular is None and light_at_frame(f)) or (dark_from is not None and f >= dark_from)
            pill(G, f, x, base, style(e, dk_f), w, gstart, f'Light pill · {t}')
            g0 = max(f - 2, gstart)
        else:
            g0 = max(f - 4, gstart)
        if dark_from is not None and g0 < dark_from < clear:
            segs = [(g0, dark_from, False), (dark_from, clear, True)]
        elif dark_from is not None and g0 >= dark_from:
            segs = [(g0, clear, True)]
        else:
            segs = [(g0, clear, dark)]
        if regular is None and not dark:
            segs = split_light(segs)
        for sa, sb, dk in segs:
            word_layer(G, f, sa, sb, t, style(e, dk), (x, base))
    return G, slots


def glow_copies(parent, a, e, make, tight, wide, name, tight_op=85, wide_op=55):
    """Sharp layer on top, tight then wide glow copies (blur, screen) underneath (plan section 6)."""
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


def big_word(parent, txt, st, centre, pop, e, tight=GLOW_TIGHT_BIG, wide=GLOW_WIDE_BIG, x_left=None,
             drift=(-30, 0), breath=2.5, collapse=None, name=None, tight_op=85, wide_op=55):
    """Big glowing word: glow pop at `pop` (scale 112 -> 100 over 5 frames on settle; glow radius
    2x -> 1x over 6 frames on snapOut), then micro-life (breath scale + glide drift) until it cuts
    or collapses (100 -> 96 + fade over 4 frames, accel)."""
    l, t, r, bt = st.ink(txt)
    ch = st.cap()
    x_pen = centre[0] - (l + r) / 2 if x_left is None else x_left - l
    base = centre[1] + ch / 2
    icx, icy = x_pen + (l + r) / 2, base - ch / 2
    G = b.group(name or f'Big word · {txt}', parent, pop, e, pos=(icx, icy), anchor=(icx, icy))
    _, lids, effs = glow_copies(G, pop, e, text_maker(pop, e, txt, st, (x_pen, base)), tight, wide, txt,
                                tight_op, wide_op)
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


def scramble(parent, txt, st, x_pen, base, a, lock):
    """Scramble in (plan section 9, ref_type 0:00-0:00.6): random lowercase letters in the same font
    swap every 2 frames for 8 frames, a 10 px blur clearing by frame 6, a small glowing white pill
    beside the word while it resolves; the real word locks in at `lock` (created by the caller)."""
    G = b.group(f'Scramble · {txt}', parent, a, lock)
    letters = 'abcdefghijklmnopqrstuvwxyz'
    for k in range(a, lock, 2):
        s = ''.join(c if c == ' ' else rnd.choice(letters) for c in txt.lower())
        b.text(f'scramble "{s}"', G, k, min(k + 2, lock), s, st, (x_pen, base))
    eid = b.blur(G, 10)
    b.effect_keys(G, eid, 'blurriness', [(a, blur_b(10), 'glide'), (min(a + 6, lock - 1), 0.0, 'glide')])
    ch = st.cap()
    ph, pw = 1.15 * ch, max(8.0, 0.24 * ch)
    px = x_pen - max(110.0, 2.6 * ch)
    py = base - ch / 2
    pa = min(a + 2, lock - 1)
    Pg = b.group('Scramble pill', parent, pa, lock)
    for sig, op in [(None, 100), (GLOW_TIGHT, 85), (GLOW_WIDE / 2, 55)]:
        lid = b.rect('pill' + (f' · glow {sig}px' if sig else ''), Pg, pa, lock, (pw, ph), [1, 1, 1, 1],
                     pos=(px, py), radius=pw / 2, opacity=op)
        if sig:
            b.blur(lid, sig)
            b.screen(lid)
    return G


def beat_line(parent, spec, y, end, color='#FFFFFF', name=None, a=None, starts=None):
    """Black-beat line (Inter Display SemiBold 44, tracking -1%): hard on, word by word."""
    toks = parse(spec)
    st = BEAT.with_(color=color)
    slots = layout(toks, y, st, st)
    a = WF[toks[0][0]] if a is None else a
    G = b.group(name or ('Black beat · ' + ' '.join(t for _, t, _ in toks)), parent, a, end)
    for (i, t, e), (x, base, s, w) in zip(toks, slots):
        f = max((starts or {}).get(i, WF[i]), a)
        if f < end:                      # words spoken after the line ends appear in the next one
            b.text(t, G, f, end, t, st, (x, base))
    return G


def stat_label(parent, spec, y, end, x_left=None, name=None, t0=None):
    """Big-stat label: Newsreader Regular 54 with a tight glow; words ghost then light."""
    toks = parse(spec)
    slots = layout(toks, y, STAT_LABEL, STAT_LABEL, x_left)
    first = WF[toks[0][0]]
    a = max(first - 4, t0 if t0 is not None else first - 4)
    G = b.group(name or ('Stat label · ' + ' '.join(t for _, t, _ in toks)), parent, a, end)
    for (i, t, e), (x, base, s, w) in zip(toks, slots):
        f = WF[i]
        g0 = max(f - 4, a)
        Gw, lids, effs = glow_copies(G, g0, end, text_maker(g0, end, t, STAT_LABEL, (x, base)), GLOW_TIGHT, None, t)
        b.keys(Gw, 'opacity', [(f, 35, 'glide'), (f + 3, 100, 'glide')], 'lab')
    return G


# =================================================================== cutout prep (PIL)


def prep_cutouts():
    """C07: B30 TechCrunch headline, cropped tight on 'Wispr raises $280M at $2B valuation'."""
    from PIL import Image, ImageFilter
    c07 = ROOT + '/source/cutouts/C07_headline_B30.png'
    if not os.path.exists(c07):
        im = Image.open(ROOT + '/source/broll/B30.png').convert('RGB')
        im = im.crop((822, 228, 1514, 617)).resize((1920, 1080), Image.LANCZOS)
        im = im.filter(ImageFilter.UnsharpMask(1.4, 50, 1))
        im.save(c07)
    return c07


# =================================================================== assets


def flat_b25():
    """B25.png has a transparent background: flatten it onto white (the chart's own page colour) and
    place the whole chart on a 1920 x 1080 page at 118% with a 53 px side margin (the 103% push stays
    inside the frame), 40 px down, so the centred caption falls between the 30% and 25% grid lines
    (B25 y 396 / 452 -> frame y 507 / 573)."""
    out = ROOT + '/source/cutouts/B25_chart_frame.png'
    if not os.path.exists(out):
        from PIL import Image
        im = Image.open(ROOT + '/source/broll/B25.png').convert('RGBA')
        bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
        flat = Image.alpha_composite(bg, im).convert('RGB').resize((1813, 944), Image.LANCZOS)
        page = Image.new('RGB', (1920, 1080), (255, 255, 255))
        page.paste(flat, (53, 40))
        page.save(out)
    return out

asset('vo', 'audio', ROOT + '/source/vo/VO_processed.wav')
asset('img-c01', 'image', ROOT + '/source/cutouts/C01_post_header.png')
asset('img-b05', 'image', ROOT + '/source/broll/B05.png')
asset('img-b06', 'image', ROOT + '/source/broll/B06.png')
asset('img-b25', 'image', flat_b25())
asset('img-c04', 'image', ROOT + '/source/cutouts/C04_screen_B38.png')
asset('img-c05', 'image', ROOT + '/source/cutouts/C05_screen_B43.png')
asset('img-c06', 'image', ROOT + '/source/cutouts/C06_screen_B40.png')
asset('img-c07', 'image', prep_cutouts())
asset('img-a01', 'image', ROOT + '/source/ai/A01.png')
asset('img-a02', 'image', ROOT + '/source/ai/A02.png')
for k, v in STILLS.items():
    asset(v['asset'], 'image', v['path'])
for k, v in SEL.items():
    asset(v['asset'], 'video', v['path'])

# =================================================================== root layers
A.append({"type": "updateFxComposition", "compositionId": C, "startTimeMs": 0, "durationMs": ms(END)})
A.append({"type": "setFxCompositionMotionBlur", "compositionId": C,
          "settings": {"enabled": True, "shutterAngle": 180.0, "shutterPhase": -90.0, "samplesPerFrame": 16.0,
                       "adaptiveSampleLimit": 128.0}})

LOGO = b.group('LOGO · logo.png was not supplied: put the RawCanvas logo here (top-left x 56, y 48, '
               '60 px tall, 100%, no animation; keep-out x 40-160, y 36-124)', None, 0, END)
b.rect('Logo slot (transparent placeholder over the keep-out box)', LOGO, 0, END, (120, 88), [1, 1, 1, 0],
       pos=(100, 80))

FLASH = b.group('White flash frames', None, 0, END)
for fl in TL['flashes']:
    f = fl['frame']
    b.rect(f'White flash · frame {f} (into shot {fl["shot"]})', FLASH, f, f + 1, (W, H), [1, 1, 1, 1], pos=(960, 540))

# Film finish and glitch micro-cuts are adjustment layers at the root: an adjustment layer only
# affects the layers below it inside its own parent, so they can't live in a folder of their own.
# Film finish: the vignette drops to 40% on grey / white scenes (plan section 6).
LIGHT = [win(9), (win(31)[0], win(32)[1]), (756, win(40)[1]), win(41)]
cuts = sorted({0, END} | {x for r in LIGHT for x in r})
for a, e in zip(cuts[:-1], cuts[1:]):
    light = any(r[0] <= a < r[1] for r in LIGHT)
    lid = b.adjust(f'Film finish · grain 0.12 + vignette{" 40% (light ground)" if light else ""} · frames {a}-{e - 1}',
                   None, a, e)
    b.shader(lid, 'filmFinish', 'Film-wide overlay grain 0.12 (seeded, new pattern every frame) and the '
                                'plan section 6 vignette.', 'film_finish.wgsl',
             [P('animationTime', 'Engine clock in seconds.', 0, 3600, 0), P('seed', 'Grain seed.', 0, 1000, 5),
              P('grain', 'Grain overlay opacity.', 0, 1, 0.12),
              P('vignette', 'Vignette strength (1 = plan values).', 0, 1, 0.4 if light else 1.0)])

TYPE = b.group('Type', None, 0, END)
for g in TL['glitches']:
    f0 = g['frames'][0]
    lid = b.adjust(f"Glitch micro-cut into shot {g['into_shot']} · frames {f0}-{f0 + 1}", None, f0, f0 + 2)
    b.shader(lid, 'glitchSlices', '4-7 horizontal slices shifted 40-120 px sideways with a 6 px RGB split '
                                  '(ref_pacing).', 'glitch_slices.wgsl',
             [P('animationTime', 'Engine clock in seconds.', 0, 3600, 0),
              P('seed', 'Per-cut seed.', 0, 1000, (g['into_shot'] * 37) % 997),
              P('slices', 'Number of slices.', 0, 8, 4 + (g['into_shot'] % 4)),
              P('shiftMin', 'Smallest shift (px).', 0, 400, 40), P('shiftMax', 'Largest shift (px).', 0, 400, 120),
              P('rgbSplit', 'RGB split (px).', 0, 40, 6), P('_pad0', 'Unused.', 0, 1, 0), P('_pad1', 'Unused.', 0, 1, 0)])

VIS = b.group('Scenes', None, 0, END)


def scene(k, title):
    ta, te = SCENE[k]['start'], SCENE[k]['end']
    va, ve = scene_vis(k)
    T = b.group(f'S{k} type · {title}', TYPE, ta, te)
    V = b.group(f'S{k} · {title}', VIS, va, ve)
    return T, V, ta, te, va, ve


def doorlist_icon(parent, a, e, size, pos, name='C02 · Doorlist icon (B06, 22% rounded square)', glow=True):
    """C02: the Doorlist icon cut from B06 (icon box 428 px at 386,101, i.e. centred in the
    1200 x 630 image) with a 22% rounded-square mask."""
    G = b.group(name, parent, a, e, pos=pos, anchor=pos)
    s = size / 428.0
    fitc = {"custom": {"scale": [s, s], "contentCenter": [size / 2, size / 2]}}
    for nm, sig, op in [('sharp', None, 100)] + ([('tight glow', GLOW_TIGHT, 85)] if glow else []):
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


def wispr_symbol(parent, a, e, size, pos, name='C03 · Wispr symbol (B05)', glow=True):
    G = b.group(name, parent, a, e, pos=pos, anchor=pos)
    for nm, sig, op in [('sharp', None, 100)] + ([('tight glow', GLOW_TIGHT, 85)] if glow else []):
        lid = still(f'Wispr symbol ({nm})', G, a, e, 'img-b05', (400, 400), (size, size), pos, opacity=op)
        if sig:
            b.blur(lid, sig)
            b.screen(lid)
    return G


# ================================================================== SCENE 1 · frames 0-89
T, V, ta, te, va, ve = scene(1, '"Wispr Flow just acquired a college app that students use to get into parties."')
# L1 on y 760 under the card: "Wispr Flow" scrambles 0-7, locks at 8; "just acquired a" ghost then light
toks = parse('0:Wispr 1:Flow 2:just 3:*acquired 4:a')
sl = layout(toks, 760, CAPTION, EMPH)
L1 = b.group('Caption · Wispr Flow just acquired a (y 760, under the card)', T, 0, WF[5])
scramble(L1, 'Wispr Flow', CAPTION, sl[0][0], sl[0][1], 0, 8)
for (i, t, e), (x, bs, st, w) in zip(toks, sl):
    if i in (0, 1):
        b.text(t, L1, 8, WF[5], t, st, (x, bs))
    else:
        word_layer(L1, WF[i], WF[i] - 4, WF[5], t, st, (x, bs))
caption_line(T, '5:college 6:app 7:that', 540, WF[8], win(2)[0])   # plan: light pill 33-36; not over the card
caption_line(T, '8:students 9:use 10:to', 540, WF[11], ta)
caption_line(T, '11:get 12:into 13:*parties.', 540, te, ta)
pixel_resolve(V, 0, 'Pixel resolve 0-5')
a, e = win(1)
S1 = b.group('Shot 1 · Post card over B04', V, a, e)
CARD = b.group('Post card (C01: header row + first line of the post)', S1, a, e, pos=(960, 470), anchor=(960, 470))
b.rect('Card border 1 px #FFFFFF 12%', CARD, a, e, (1240, 237), [1, 1, 1, 0], pos=(960, 470), radius=18, fill=False,
       stroke=([1, 1, 1, 0.12], 1))
m = b.rect('Card mask (18 px radius)', CARD, a, e, (1240, 237), [1, 1, 1, 1], pos=(960, 470), radius=18)
img = still('C01 · post header + first line', CARD, a, e, 'img-c01', (1240, 237), (1240, 237), (960, 470))
b.mask(img, m)
sh = b.rect('Card shadow 0 30 80 rgba(0,0,0,.6)', CARD, a, e, (1240, 237), [0, 0, 0, 0.6], pos=(960, 500), radius=18)
b.blur(sh, 40)
b.keys(CARD, 'positionY', [(a, 470, 'glide'), (e, 440, 'glide')], 'card')
b.keys(CARD, 'rotation', [(a + 2, -1.5, 'glide'), (e, 0, 'glide')], 'card')
bg = footage(1, S1, name='Shot 1 · B04 behind the card (blur 40 px, 60% black)')
b.blur(bg, 40)
s = footage(2, V)
push(s, *win(2), 100, 104)
footage(3, V)
s = footage(4, V)
push(s, *win(4), 100, 105)

# ================================================================== SCENE 2 · frames 90-114
T, V, ta, te, va, ve = scene(2, '"It\'s called Doorlist."')
caption_line(T, "14:It's 15:called", 300, te, ta, line_pill=False)
a, e = win(5)
G = b.group('Shot 5 · Glow Centerpiece (whole group drifts 20 px left)', V, a, e, pos=(960, 560), anchor=(960, 560))
b.keys(G, 'positionX', [(a, 960, 'glide'), (e, 940, 'glide')], 'g2')
ic_a = a + 1
icon = doorlist_icon(G, ic_a, e, 220, (960, 600))
b.keys(icon, 'opacity', [(ic_a, 0, 'glide'), (ic_a + 2, 100, 'glide')], 'ic')
land(icon, ic_a + 1, (960, 640), (960, 600), rot_over=1.5)       # plan: lands with settle from y 640
pop = WF[16]
Gw, (xp, bs), ink = big_word(G, 'Doorlist', BIG_SERIF, (960, 560), pop, e, drift=(0, 0))
scramble(G, 'Doorlist', BIG_SERIF, xp, bs, pop - 8, pop)          # plan: scramble 109-116, pop locks at 117
radial_glow(G, a, e, pos=(960, 560))
black(V, a, e)

# ================================================================== SCENE 3 · frames 115-210
T, V, ta, te, va, ve = scene(3, '"It started at the University of Virginia, swapping party wristbands for QR codes."')
caption_line(T, '17:It 18:started 19:at 20:the 21:University 22:of', 540, WF[23], ta, line_pill=False)
caption_line(T, '23:*Virginia,', 540, WF[24], ta, ghost_only=(23,))      # scene 3: ghost, then lights
caption_line(T, '24:swapping 25:party 26:wristbands', 540, WF[27], ta)
caption_line(T, '27:for', 300, WF[28], ta, handover=False)
# shot 10 · A01 Glow Centerpiece: phone in front of "QR codes"
a, e = win(10)
G10 = b.group('Shot 10 · A01 Glow Centerpiece ("QR codes" behind the phone)', V, a, e, pos=(960, 600), anchor=(960, 600))
push(G10, a, e, 100, 104)
sc = 0.75                                   # A01 1254 px square -> 940 px
a01c = (960, 600 - (590 - 627) * sc)        # phone body centre (627, 590) in A01 lands on (960, 600)
ph = (431, 204, 823, 975)
pcx = a01c[0] + ((ph[0] + ph[2]) / 2 - 627) * sc
pcy = a01c[1] + ((ph[1] + ph[3]) / 2 - 627) * sc
PH = b.group('Phone cutout (A01) · slow orbit 8 deg', G10, a, e, pos=(pcx, pcy), anchor=(pcx, pcy))
pm = b.rect('Phone cutout mask', PH, a, e, ((ph[2] - ph[0]) * sc + 4, (ph[3] - ph[1]) * sc + 4), [1, 1, 1, 1],
            pos=(pcx, pcy), radius=52 * sc)
pl = still('A01 phone', PH, a, e, 'img-a01', (1254, 1254), (1254 * sc, 1254 * sc), a01c)
b.mask(pl, pm)
b.keys(PH, 'rotationY', [(a, -4, 'glide'), (e, 4, 'glide')], 'orbit')
big_word(G10, 'QR codes', BIG_SERIF.with_(size=300), (960, 560), WF[28], e, drift=(-24, 0))
fm = b.rect('A01 feather mask', G10, a, e, (1254 * sc - 60, 1254 * sc - 60), [1, 1, 1, 1], pos=a01c)
bgl = still('A01 floor and mist', G10, a, e, 'img-a01', (1254, 1254), (1254 * sc, 1254 * sc), a01c)
b.mask(bgl, fm, feather=90)
black(G10, a, e)
# shot 9 · B11 card on grey (520 px, lands with settle rotating 3 -> 0)
a, e = win(9)
G9 = b.group('Shot 9 · B11 card on grey', V, a, e)
c9, h9, v9 = card_footage(9, G9, a, e, 520, (960, 540), radius=6, shadow=(20, 25, 0.25), max_h=920,
                          focus=(304, 591), zoom=1.1)     # phone sits above the centred caption (plan Don't)
b.keys_xy(c9, 'scale', [(a, (94, 94), 'settle'), (a + 6, (100, 100), 'settle')], 'c9')
b.keys(c9, 'rotation', [(a + 1, 3, 'settle'), (a + 7, 0, 'settle')], 'c9r')
grey(G9, a, e)
a, e = win(8)
s = footage(8, V, look=dict(grade=0, sepia=1.0, grain=0.35))
push(s, a, e, 100, 106)
footage(7, V)
a, e = win(6)
G6 = b.group('Shot 6 · Letterbox band 1920 x 540 (B07)', V, a, e)


def torn_band(y0, y1, seed):
    r = random.Random(seed)
    top, x = [], -24.0
    while x < W + 24:
        top.append((x, y0 + r.uniform(-4, 4) - 2))
        x += r.uniform(9, 30)
    bot, x = [], W + 24.0
    while x > -24:
        bot.append((x, y1 + r.uniform(-4, 4) + 2))
        x -= r.uniform(9, 30)
    pts = top + bot
    return [{"type": "moveTo", "x": pts[0][0], "y": pts[0][1]}] + \
        [{"type": "lineTo", "x": p[0], "y": p[1]} for p in pts[1:]] + [{"type": "close"}]


band = b.shape('Band mask (4-8 px torn edges)', G6, a, e, torn_band(270, 810, 6), fill=[1, 1, 1, 1])
v6 = footage(6, G6, box=(1990, 580), pos=(945, 540))
b.mask(v6, band)
b.keys(v6, 'positionX', [(a, 945, 'glide'), (e, 975, 'glide')], 'band')
black(G6, a, e)

# ================================================================== SCENE 4 · frames 211-306
T, V, ta, te, va, ve = scene(4, '"Now it\'s on over four hundred campuses, with nearly three million users."')
caption_line(T, "30:Now 31:it's", 540, WF[32], ta, line_pill=False)
caption_line(T, '32:on 33:over', 540, WF[34], ta, handover=False)
pop = WF[34]
coll = SHOT[14]['start'] - 4         # plan: collapse out 268-271, i.e. into the cut to shot 14
ST = b.group('Big stat · 400+ campuses', T, pop, coll + 4)
big_word(ST, '400+', STAT_NUM, (960, 500), pop, coll + 4, collapse=coll, drift=(-24, 0))
lab = stat_label(ST, '36:campuses', 690, coll + 4, t0=pop)
b.keys(lab, 'opacity', [(coll, 100, 'accel'), (coll + 4, 0, 'accel')], 'labc')
caption_line(T, '37:with 38:nearly', 540, WF[39], coll + 4, line_pill=False, handover=False)   # after 400+ collapses
pop = WF[39]
ST = b.group('Big stat · 3M users', T, pop, te)
big_word(ST, '3M', STAT_NUM, (960, 500), pop, te, drift=(-24, 0))
stat_label(ST, '41:users', 690, te, t0=pop)
a, e = win(15)
s = footage(15, V)
push(s, a, e, 100, 104)
footage(14, V)
a, e = win(13)
G13 = b.group('Shot 13 · Dotted US map (400 campus dots)', V, a, e, pos=(960, 540), anchor=(960, 540))
push(G13, a, e, 100, 103)
pitch = MAP['pitch']
for sig, op, nm in [(None, 100, 'dots'), (14, 85, 'glow 14 px')]:
    Gd = b.group(f'Campus {nm}', G13, a, e)
    if sig:
        b.blur(Gd, sig)
        b.screen(Gd)
    for k, pts in enumerate(MAP['campus_batches']):
        f = a + 2 + k                    # plan: 24 per frame from 2 frames into the shot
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
b.shape(f'US dot grid ({len(cmds) // 2} dots, 6 px on a {pitch:g} px lattice, #FFFFFF 18%)', G13, a, e, cmds,
        stroke=([1, 1, 1, 0.18], 6, []))
black(G13, a, e)
footage(12, V)
footage(11, V)

# ================================================================== SCENE 5 · frames 307-374
T, V, ta, te, va, ve = scene(5, '"So why is a dictation company betting on a party app?"')
caption_line(T, '42:So 43:why 44:is', 540, WF[45], ta, line_pill=False)
caption_line(T, '45:a 46:*dictation 47:company', 860, WF[48], ta)        # under the card
caption_line(T, '48:betting 49:on', 540, WF[50], ta, handover=False)
beat_line(T, '50:a 51:party 52:app?', 540, te)
a, e = win(19)
G19 = b.group('Shot 19 · Black beat', V, a, e)
radial_glow(G19, a, e)
black(G19, a, e)
footage(18, V)
a, e = win(17)
G17 = b.group('Shot 17 · B20 card on black', V, a, e, pos=(960, 500), anchor=(960, 500))
b.keys(G17, 'positionY', [(a + 7, 500, 'glide'), (e, 476, 'glide')], 'c17')       # drifts 24 px up
c17, h17, _ = card_footage(17, G17, a, e, 560, (960, 500), radius=6, border=[1, 1, 1, 0.10], glow=30, max_h=640,
                          focus=(292, 402), zoom=1.22)     # the phone body fills the card's width
b.keys(c17, 'opacity', [(a, 60, 'glide'), (a + 2, 100, 'glide')], 'c17o')
land(c17, a + 1, (960, 560), (960, 500), rot_over=1.2)
black(G17, a, e)
s = footage(16, V)
push(s, *win(16), 100, 104)

# ================================================================== SCENE 6 · frames 375-468
T, V, ta, te, va, ve = scene(6, '"Because the whole voice AI industry is racing to build a more accurate model."')
caption_line(T, '53:Because 54:the 55:whole', 540, WF[56], ta, line_pill=False)
caption_line(T, '56:voice 57:AI 58:industry', 540, WF[59], ta)
caption_line(T, '59:is 60:*racing', 540, WF[61], ta)
caption_line(T, '61:to 62:build 63:a', 540, WF[64], ta)
caption_line(T, '64:more 65:accurate', 540, WF[66], ta, handover=False)
a, e = win(25)
G25 = b.group('Shot 25 · A02 Glow Centerpiece ("model" behind the rack)', V, a, e, pos=(960, 540), anchor=(960, 540))
push(G25, a, e, 100, 105)
rack = [(836, 292), (861, 268), (1069, 266), (1073, 790), (836, 778)]
rm = b.shape('Rack cutout mask', G25, a, e,
             [{"type": "moveTo", "x": float(rack[0][0]), "y": float(rack[0][1])}] +
             [{"type": "lineTo", "x": float(x), "y": float(y)} for x, y in rack[1:]] + [{"type": "close"}],
             fill=[1, 1, 1, 1])
rl = still('A02 rack (cutout, in front)', G25, a, e, 'img-a02', (1672, 941), (W, H), (960, 540))
b.mask(rl, rm)
big_word(G25, 'model', BIG_SERIF.with_(size=320), (960, 540), WF[66], e, drift=(-24, 0))
still('A02 floor, mist and light', G25, a, e, 'img-a02', (1672, 941), (W, H), (960, 540))
# shot 24 · plan backup B25.png (B23 has no bars on screen): detail crop on the bars
a, e = win(24)
s = still('Shot 24 · B25 error-rate chart (whole chart, Before / After cards and bars)', V, a, e, 'img-b25',
          (1920, 1080), (W, H), (960, 540))      # caption sits between the 30% and 25% grid lines, between the bars
b.footage_look(s, seed=24 * 7 + 3, dim=0.15, grain=0.18)
push(s, a, e, 100, 103)
a, e = win(23)
s = footage(23, V, box=(W + 80, H + 45), pos=(980, 540))
b.keys(s, 'positionX', [(a, 980, 'glide'), (e, 940, 'glide')], 'drift')    # slow lateral drift 40 px
footage(22, V)
footage(21, V)
s = footage(20, V, focus=(1147, 540), zoom=1.3)   # caption lands on clear panel, right of the transcript bubbles
push(s, *win(20), 100, 104)

# ================================================================== SCENE 7 · frames 469-523
T, V, ta, te, va, ve = scene(7, '"Or raising money just to keep up with Wispr."')
caption_line(T, '67:Or 68:raising 69:*money', 540, WF[70], ta, line_pill=False)
caption_line(T, '70:just 71:to', 540, WF[72], ta)
caption_line(T, '72:keep 73:up', 540, WF[74], ta)
caption_line(T, '74:with 75:*Wispr.', 660, te, ta)                         # under the logo
a, e = win(29)
G29 = b.group('Shot 29 · Wispr symbol on black', V, a, e)
pixel_resolve(G29, a, 'Pixel resolve (plan 544-549)')
sym = wispr_symbol(G29, a, e, 200, (960, 470))
b.keys(sym, 'opacity', [(a, 0, 'glide'), (a + 1, 100, 'glide')], 'sy')
land(sym, a + 1, (960, 500), (960, 470), rot_over=1.5)
b.keys_xy(sym, 'scale', [(a + 8, (100, 100), 'breath'), (e, (102.5, 102.5), 'breath')], 'sbr')
radial_glow(G29, a, e, pos=(960, 560))
black(G29, a, e)
footage(28, V)
footage(27, V)
s = footage(26, V)
push(s, *win(26), 100, 105)

# ================================================================== SCENE 8 · frames 524-619
T, V, ta, te, va, ve = scene(8, '"While Wispr is making the smarter move and doubling down on distribution."')
caption_line(T, '76:While 77:Wispr 78:is', 540, WF[79], ta, line_pill=False)
caption_line(T, '79:making 80:the 81:*smarter', 860, WF[82], ta, dark=True)
caption_line(T, '82:move 83:and 84:doubling 85:down', 900, WF[86], ta, dark=True)
caption_line(T, '86:on', 160, WF[87], ta, line_pill=False, handover=False)
# shot 33 · three glass cards in front of the big glowing "distribution"
a, e = win(33)
G33 = b.group('Shot 33 · Glass UI cards + "distribution"', V, a, e)
pop = WF[87]
cards = [(960, 660, 'img-c05', 'C05 (B43)', 0), (620, 700, 'img-c04', 'C04 (B38)', 2), (1300, 700, 'img-c06', 'C06 (B40)', 4)]
SRCWH = {'img-c04': (391, 852), 'img-c05': (420, 914), 'img-c06': (404, 879)}
l_, t_, r_, b_ = BIG_SANS.ink('distribution')
wx, wb = 960 - (l_ + r_) / 2, 380 + BIG_SANS.cap() / 2
for (cx, cy, img_id, label, dl) in cards:
    ca = a + dl
    GC = b.group(f'Glass card · {label}', G33, ca, e, pos=(cx, cy), anchor=(cx, cy))
    b.motion_blur(GC)
    b.keys(GC, 'opacity', [(ca, 0, 'glide'), (ca + 2, 100, 'glide')], 'gco')
    land(GC, ca + 1, (cx, cy + 80), (cx, cy), rot_over=1.2, dur=7)
    b.rect('Border 1 px #FFFFFF 14%', GC, ca, e, (300, 620), [1, 1, 1, 0], pos=(cx, cy), radius=22, fill=False,
           stroke=([1, 1, 1, 0.14], 1))
    sm = b.rect('Screen mask', GC, ca, e, (272, 592), [1, 1, 1, 1], pos=(cx, cy), radius=14)
    scr = still(f'{label} app screen', GC, ca, e, img_id, SRCWH[img_id], (272, 592), (cx, cy))
    b.mask(scr, sm)
    b.rect('Glass #141414 85%', GC, ca, e, (300, 620), hexc('#141414', 0.85), pos=(cx, cy), radius=22)
    gl = b.rect('Tight glow 25%', GC, ca, e, (300, 620), [1, 1, 1, 1], pos=(cx, cy), radius=22, opacity=25)
    b.blur(gl, GLOW_TIGHT)
    b.screen(gl)
    # background blur 30 px: a blurred copy of the word seen through the glass (track matte = card shape)
    bf = max(ca, pop)
    mt_ = b.rect('Backdrop matte (card shape)', G33, bf, e, (300, 620), [1, 1, 1, 1], pos=(cx, cy), radius=22)
    if ca + 8 > bf:
        b.keys(mt_, 'positionY', [(ca + 1, cy + 80, 'settle'), (ca + 8, cy, 'settle')], 'mt')
    bw_ = b.text('Backdrop blur 30 px (distribution)', G33, bf, e, 'distribution', BIG_SANS, (wx, wb))
    b.blur(bw_, 30)
    b.matte(bw_, mt_)
big_word(G33, 'distribution', BIG_SANS, (960, 380), pop, e, drift=(-24, 0))
radial_glow(G33, a, e, pos=(960, 380))
black(G33, a, e)
# shot 32 · card split: B34 left -9 deg, B33 right +11 deg, apart 240 px each, 100 -> 118% (swing), then settle
a, e = win(32)
ref31 = win(31)[0]
G32 = b.group('Shot 32 · Card split on grey (B34 left, B33 right)', V, a, e)
split_end = a + 13
cw = 620
for (n, sgn, ang, nm) in [(31, -1, -9, 'B34 · Tanay walking'), (32, 1, 11, 'B33 · team on launch day')]:
    hh = round(cw * SEL[str(n)]['h'] / SEL[str(n)]['w'])
    c, h_, v = card_footage(n, G32, a, e, cw, (960, 524), radius=6, shadow=(20, 25, 0.25), name=f'Card · {nm}',
                            ref=(ref31 if n == 31 else None), height=hh)
    b.motion_blur(c)
    b.keys(c, 'positionX', [(a, 960, 'swing'), (split_end, 960 + sgn * 240, 'swing'),
                            (e, 960 + sgn * 252, 'glide')], 'spx')
    b.keys(c, 'positionY', [(a, 524, 'swing'), (split_end, 520 if n == 32 else 500, 'swing')], 'spy')
    b.keys_xy(c, 'scale', [(a, (100, 100), 'swing'), (split_end, (118, 118), 'swing'),
                           (split_end + 5, (116, 116), 'settle')], 'sps')
    b.keys(c, 'rotation', [(a + 2, 0, 'swing'), (split_end + 2, ang * 1.12, 'swing'), (split_end + 7, ang, 'settle')], 'spr')
grey(G32, a, e)
# shot 31 · B34 full frame shrinks to a 620 px card on grey over 12 frames (snapOut, motion blur), drifts 16 px up
a, e = win(31)
G31 = b.group('Shot 31 · Card shrink on grey (B34)', V, a, e)
k31 = cw / W * 100
CS = b.group('B34 card', G31, a, e, pos=(960, 540), anchor=(960, 540))
b.motion_blur(CS)
m31 = b.rect('Card mask (radius 6 px at card size)', CS, a, e, (W, H), [1, 1, 1, 1], pos=(960, 540), radius=0)
b.keys(m31, 'rectRoundness', [(a, 0, 'snapOut'), (a + 11, 6 / (k31 / 100), 'snapOut')], 'rr')
v31 = footage(31, CS, a=a, e=e)
b.mask(v31, m31)
sh31 = b.rect('Card shadow 0 20 50 rgba(0,0,0,.25)', CS, a, e, (W, H), [0, 0, 0, 0.25], pos=(960, 540 + 20 / (k31 / 100)))
b.blur(sh31, 25 / (k31 / 100))
b.keys_xy(CS, 'scale', [(a, (100, 100), 'snapOut'), (a + 11, (k31, k31), 'snapOut')], 'shr')
b.keys(CS, 'positionY', [(a + 11, 540, 'glide'), (e, 524, 'glide')], 'shy')
grey(G31, a, e)
s = footage(30, V)
push(s, *win(30), 100, 104)

# ================================================================== SCENE 9 · frames 620-779
T, V, ta, te, va, ve = scene(9, '"At Wispr\'s size, the fastest way to sustain and catalyze your growth is to acquire '
                                'a company whose distribution complements your product."')
e34 = win(34)[1]                     # $2B leaves with shot 34 (one frame before the glitch into 35 shows it)
ST = b.group("Big stat · $2B / At Wispr's size", T, ta, e34)
big_word(ST, '$2B', STAT_NUM, (0, 480), ta, e34, x_left=160, drift=(24, 0))
stat_label(ST, "88:At 89:Wispr's 90:size", 660, e34, x_left=160, t0=ta)
caption_line(T, '91:the 92:*fastest 93:way', 540, WF[94], e34, line_pill=False)
caption_line(T, '94:to 95:sustain 96:and', 540, WF[97], ta)
caption_line(T, '97:catalyze 98:your 99:*growth', 540, WF[100], ta)
caption_line(T, '100:is 101:to 102:*acquire', 540, WF[103], ta)
caption_line(T, '103:a 104:company 105:whose 106:distribution', 860, WF[107], ta)
ED_IN = 760                          # plan: "complements" lights as the page settles (plan 792)
caption_line(T, '107:*complements 108:your 109:product.', 540, te, ta, line_pill=False, x_left=160,
             regular=EDITORIAL, emph=EDITORIAL_EMPH, light_at={107: ED_IN},
             name='Editorial caption · complements your product.')
# shot 40 · curved white card opening (plan 786-791), then the editorial page
a, e = 755, win(40)[1]
G40 = b.group('Shot 40 · White editorial page (#F4F4F2) with photo cards', V, a, e)
PC = [('still-B03', (1310, 425), -2.0, 0), ('still-hallway', (1372, 532), 1.5, 3), ('still-B20', (1432, 636), -1.0, 6)]
for key, (px, py), ang, dl in PC:
    s0 = 757 + dl
    st_ = STILLS[key]
    GP = b.group(f'Photo card · {key} (380 x 250)', G40, s0, e, pos=(px + 900, py), anchor=(px, py), rot=ang)
    b.motion_blur(GP)
    b.keys(GP, 'positionX', [(s0, px + 900, 'glide'), (s0 + 6, px - 14, 'glide'), (s0 + 10, px, 'settle')], 'pcx')
    b.keys(GP, 'rotation', [(s0 + 2, ang - 3, 'glide'), (s0 + 8, ang + 0.8, 'glide'), (s0 + 12, ang, 'settle')], 'pcr')
    mk = b.rect('Photo mask (radius 6)', GP, s0, e, (380, 250), [1, 1, 1, 1], pos=(px, py), radius=6)
    pho = still(f'{key} · {st_["src"]} @ {st_["t"]}s', GP, s0, e, st_['asset'], (st_['w'], st_['h']), (380, 250), (px, py))
    b.mask(pho, mk)
    shd = b.rect('Shadow 0 16 50 rgba(0,0,0,.18)', GP, s0, e, (380, 250), [0, 0, 0, 0.18], pos=(px, py + 16), radius=6)
    b.blur(shd, 25)


def barrel_page():
    """Full-frame page whose top and bottom edges bow outwards (barrel)."""
    bulge = 46.0
    return [{"type": "moveTo", "x": -40.0, "y": 0.0},
            {"type": "cubicTo", "c1x": 600.0, "c1y": -bulge, "c2x": 1320.0, "c2y": -bulge, "x": 1960.0, "y": 0.0},
            {"type": "lineTo", "x": 1960.0, "y": 1080.0},
            {"type": "cubicTo", "c1x": 1320.0, "c1y": 1080 + bulge, "c2x": 600.0, "c2y": 1080 + bulge, "x": -40.0, "y": 1080.0},
            {"type": "close"}]


pg = b.shape('Curved white page (barrel edges) opening 0 -> full height', G40, 756, e, barrel_page(),
             fill=hexc('#F4F4F2'), pos=(960, 540), anchor=(960, 540), scale=(100, 14))
b.keys(pg, 'scaleY', [(756, 14, 'swing'), (758, 100, 'swing')], 'page')
ground(G40, 755, 759, hexc('#8A8A8A'), 'Flat #8A8A8A frame (plan 788), behind the opening page')
mosaic(V, 753, 32, 'Curved card 1/3 · 32 px pixelation of the outgoing shot (plan 786)')
inv = b.adjust('Curved card 2/3 · outgoing shot inverted + 60 px horizontal blur (plan 787)', V, 754, 755)
b.effect(inv, {"type": "levels", "inputBlack": 0, "inputWhite": 255, "gamma": 1.0, "outputBlack": 255, "outputWhite": 0})
b.effect(inv, {"type": "directionalBlur", "direction": 90.0, "blurLength": 60.0})
# shot 39 · node diagram (runs to 755 so the curved-card frames can break it up)
a, e = win(39)[0], 755
G39 = b.group('Shot 39 · Node diagram (Doorlist audience flows into Wispr)', V, a, e, pos=(960, 470), anchor=(960, 470))
b.keys_xy(G39, 'scale', [(a + 8, (100, 100), 'breath'), (e, (102.5, 102.5), 'breath')], 'nd')
b.keys(G39, 'positionX', [(a + 9, 960, 'glide'), (e, 936, 'glide')], 'ndx')


def glass_card(parent, a, e, pos, name):
    G = b.group(name, parent, a, e, pos=pos, anchor=pos)
    b.keys(G, 'opacity', [(a, 0, 'glide'), (a + 2, 100, 'glide')], 'gco')
    land(G, a + 1, (pos[0], pos[1] + 40), pos, rot_over=1.0)
    return G


def glass_body(G, a, e, size, pos):
    b.rect('Border 1 px #FFFFFF 14%', G, a, e, size, [1, 1, 1, 0], pos=pos, radius=22, fill=False,
           stroke=([1, 1, 1, 0.14], 1))
    b.rect('Glass #141414 85%', G, a, e, size, hexc('#141414', 0.85), pos=pos, radius=22)
    gl = b.rect('Tight glow 25%', G, a, e, size, [1, 1, 1, 1], pos=pos, radius=22, opacity=25)
    b.blur(gl, GLOW_TIGHT)
    b.screen(gl)


LX, RX, CY = 520, 1400, 470
GR = glass_card(G39, a, e, (RX, CY), 'Glass card · Doorlist · 3M students')
lab = 'Doorlist · 3M students'
b.text('Label · Doorlist · 3M students', GR, a, e, lab, UI_LABEL, (RX - UI_LABEL.advance(lab) / 2, CY + 98))
gx0, gy0, gp = RX + 56, CY - 64, 34
nodes = [(gx0 + c * gp, gy0 + rr * gp) for rr in range(3) for c in range(3)]
GRID = b.group('3 x 3 dot grid (lights node by node, plan 760)', GR, a, e)
for j, nidx in enumerate([4, 0, 8, 2, 6, 1, 5, 7, 3]):
    f = max(723 + 2 * j, a)
    x, y = nodes[nidx]
    lit = b.group(f'node {nidx + 1} lights (frame {f})', GRID, f, e, pos=(x, y), anchor=(x, y))
    for sig, op in [(None, 100), (GLOW_TIGHT, 85)]:
        d = b.rect('dot' + (' · glow' if sig else ''), lit, f, e, (14, 14), [1, 1, 1, 1], pos=(x, y), radius=7, opacity=op)
        if sig:
            b.blur(d, sig)
            b.screen(d)
    b.keys_xy(lit, 'scale', [(f, (40, 40), 'snapOut'), (f + 3, (100, 100), 'snapOut')], 'nd')
for x, y in nodes:
    b.rect('dot (unlit, 25%)', GRID, a, e, (14, 14), [1, 1, 1, 0.25], pos=(x, y), radius=7)
doorlist_icon(GR, a, e, 104, (RX - 110, CY - 30), name='C02 · Doorlist icon (104 px)')
glass_body(GR, a, e, (420, 260), (RX, CY))
la = a + 2
GLc = glass_card(G39, la, e, (LX, CY), 'Glass card · Flow · dictation')
lab = 'Flow · dictation'
b.text('Label · Flow · dictation', GLc, la, e, lab, UI_LABEL, (LX - UI_LABEL.advance(lab) / 2, CY + 98))
wispr_symbol(GLc, la, e, 104, (LX, CY - 30), name='C03 · Wispr symbol (104 px)')
glass_body(GLc, la, e, (420, 260), (LX, CY))
x_from, x_to = RX - 228, LX + 228
for j in range(3):
    f = 727 + 4 * j
    Gp = b.group(f'Light pulse {j + 1} right -> left (frames {f}-{f + 9})', G39, f, f + 10, pos=(x_from, CY),
                 anchor=(x_from, CY))
    b.motion_blur(Gp)
    for sig, op, sz in [(None, 100, 12), (GLOW_TIGHT, 85, 16), (GLOW_WIDE / 2, 55, 22)]:
        d = b.rect('pulse' + (f' · glow {sig}px' if sig else ''), Gp, f, f + 10, (sz, sz), [1, 1, 1, 1],
                   pos=(x_from, CY), radius=sz / 2, opacity=op)
        if sig:
            b.blur(d, sig)
            b.screen(d)
    b.keys(Gp, 'positionX', [(f, x_from, 'snapOut'), (f + 9, x_to, 'snapOut')], 'pl')
    b.keys(Gp, 'opacity', [(f + 6, 100, 'snapOut'), (f + 9, 0, 'snapOut')], 'plo')
b.shape('Dotted line', G39, a + 3, e, [{"type": "moveTo", "x": float(x_to), "y": float(CY)},
                                       {"type": "lineTo", "x": float(x_from), "y": float(CY)}],
        stroke=([1, 1, 1, 0.35], 5, [0.01, 15.99]))
radial_glow(G39, a, e, pos=(960, 860))
black(G39, a, e)
a, e = win(38)
inv = b.adjust('Invert flash (plan 735-736)', V, a, a + 2)
b.effect(inv, {"type": "levels", "inputBlack": 0, "inputWhite": 255, "gamma": 1.0, "outputBlack": 255, "outputWhite": 0})
s = footage(38, V)
push(s, a, e, 100, 103)
footage(37, V)
footage(36, V)
a, e = win(35)
# the headline sits above the centred caption ("the fastest way"): image lifted 265 px over a
# matching TechCrunch-green ground (C07 is flat #0A8935 below the headline)
hl = still('Shot 35 · B30 headline detail (C07)', V, a, e, 'img-c07', (1920, 1080), (W, H), (985, 275), scale=(104, 104))
b.keys(hl, 'positionX', [(a, 985, 'glide'), (e, 935, 'glide')], 'hl')
b.footage_look(hl, seed=35 * 7 + 3, dim=0.15, grain=0.18)
gg = ground(V, a, e, [10 / 255, 137 / 255, 53 / 255, 1], 'TechCrunch green ground #0A8935')
b.footage_look(gg, seed=35 * 7 + 3, dim=0.15, grain=0.18)
s = footage(34, V)
push(s, *win(34), 100, 103)

# ================================================================== SCENE 10 · frames 780-822
T, V, ta, te, va, ve = scene(10, '"That\'s exactly what Doorlist is."')
caption_line(T, "110:That's 111:exactly", 960, WF[112], ta, line_pill=False, dark=True)
caption_line(T, '112:what 113:*Doorlist 114:is.', 680, te, ta)
a, e = win(42)
G42 = b.group('Shot 42 · Doorlist icon on black', V, a, e)
pixel_resolve(G42, a, 'Pixel resolve (plan 824-829)')
ic = doorlist_icon(G42, a, e, 260, (960, 470), name='C02 · Doorlist icon 260 px')
b.keys_xy(ic, 'scale', [(a, (100, 100), 'breath'), (e, (103, 103), 'breath')], 'icb')
radial_glow(G42, a, e, pos=(960, 600))
black(G42, a, e)
a, e = win(41)
G41 = b.group('Shot 41 · B45 card on grey', V, a, e)
c41, h41, _ = card_footage(41, G41, a, e, 480, (960, 470), radius=6, shadow=(20, 25, 0.25), height=800)
b.keys(c41, 'rotation', [(a + 1, 2, 'settle'), (a + 7, 0, 'settle')], 'c41')
b.keys_xy(c41, 'scale', [(a, (95, 95), 'settle'), (a + 6, (100, 100), 'settle')], 'c41s')
grey(G41, a, e)

# ================================================================== SCENE 11 · frames 823-889
T, V, ta, te, va, ve = scene(11, '"Raising money can keep a competitor alive for a year or two."')
caption_line(T, '115:Raising 116:money', 540, WF[117], ta, line_pill=False)
caption_line(T, '117:can 118:keep 119:a', 540, WF[120], ta)
caption_line(T, '120:competitor 121:*alive', 540, WF[122], ta, handover=False)
PW_A = WF[122]                       # pinwheel wipe: plan 897-910 is 14 of the shot's 37 frames -> 8 here
PW_E = PW_A + 8                      # (keep in step with cut_selects.need(45))
BEATS = '122:for 123:a 124:year 125:or 126:two.'
SQ0, SQ1 = 420, 300                  # centre square: 420 px, grows to 300% (1260 px, full height): it never
                                     # fills the frame width, so the cut to the positive beat comes first
NEG = b.group('Black beat · negative, inside the pinwheel square', T, PW_A, PW_E)
sqm = b.rect('Square window (matte)', NEG, PW_A, PW_E, (SQ0, SQ0), [1, 1, 1, 1], pos=(960, 540))
b.keys_xy(sqm, 'scale', [(PW_A, (100, 100), 'swing'), (PW_E - 1, (SQ1, SQ1), 'swing')], 'sq')
NB = beat_line(NEG, BEATS, 540, PW_E, color='#000000', name='Beat words (black on white)', a=PW_A)
b.matte(NB, sqm)
e46 = win(46)[1]                     # one frame early: glitch micro-cut into shot 47
beat_line(T, BEATS, 540, e46, a=PW_E, name='Black beat · for a year or two. (positive, full frame)')
G46 = b.group('Shot 46 · Black beat', V, PW_E, e46)
radial_glow(G46, PW_E, e46)
black(G46, PW_E, e46)
PWG = b.group('Pinwheel wipe (plan 897-910)', V, PW_A, PW_E)
cell, half = 21, SQ0 // 2
sq_cmds = []
for i in range(-half // cell, half // cell):
    for (x, y) in [(i * cell, -half - cell), (i * cell, half), (-half - cell, i * cell), (half, i * cell)]:
        if i % 2 == 0:
            x0, y0 = 960.0 + x, 540.0 + y
            sq_cmds += [{"type": "moveTo", "x": x0, "y": y0}, {"type": "lineTo", "x": x0 + cell, "y": y0},
                        {"type": "lineTo", "x": x0 + cell, "y": y0 + cell}, {"type": "lineTo", "x": x0, "y": y0 + cell},
                        {"type": "close"}]
chk = b.shape('Checkerboard edge of the centre square', PWG, PW_A, PW_E, sq_cmds, fill=[1, 1, 1, 1],
              pos=(960, 540), anchor=(960, 540))
b.keys_xy(chk, 'scale', [(PW_A, (100, 100), 'swing'), (PW_E - 1, (SQ1, SQ1), 'swing')], 'sqc')
ww = b.rect('White window (the black beat in negative)', PWG, PW_A, PW_E, (SQ0, SQ0), [1, 1, 1, 1], pos=(960, 540))
b.keys_xy(ww, 'scale', [(PW_A, (100, 100), 'swing'), (PW_E - 1, (SQ1, SQ1), 'swing')], 'sqw')


def petals(R=600.0, n=6):
    cmds = []
    for k in range(n):
        a0 = 2 * math.pi * k / n
        a1 = a0 + 2 * math.pi / n * 0.62
        tip = (R * math.cos(a0 + 0.35), R * math.sin(a0 + 0.35))
        c1 = (R * 0.55 * math.cos(a0 - 0.25), R * 0.55 * math.sin(a0 - 0.25))
        c2 = (R * 0.95 * math.cos(a0 + 0.05), R * 0.95 * math.sin(a0 + 0.05))
        d1 = (R * 0.75 * math.cos(a1), R * 0.75 * math.sin(a1))
        d2 = (R * 0.35 * math.cos(a1 + 0.2), R * 0.35 * math.sin(a1 + 0.2))
        cmds += [{"type": "moveTo", "x": 960.0, "y": 540.0},
                 {"type": "cubicTo", "c1x": 960 + c1[0], "c1y": 540 + c1[1], "c2x": 960 + c2[0], "c2y": 540 + c2[1],
                  "x": 960 + tip[0], "y": 540 + tip[1]},
                 {"type": "cubicTo", "c1x": 960 + d1[0], "c1y": 540 + d1[1], "c2x": 960 + d2[0], "c2y": 540 + d2[1],
                  "x": 960.0, "y": 540.0},
                 {"type": "close"}]
    return cmds


pw = b.shape('Pinwheel · 6 black petals (grows, rotates 70 deg)', PWG, PW_A, PW_E, petals(), fill=[0, 0, 0, 1],
             pos=(960, 540), anchor=(960, 540), scale=(80, 80))
b.motion_blur(pw)
b.keys_xy(pw, 'scale', [(PW_A, (80, 80), 'swing'), (PW_E - 1, (330, 330), 'swing')], 'pws')
b.keys(pw, 'rotation', [(PW_A, 0, 'swing'), (PW_E - 1, 70, 'swing')], 'pwr')
a, e = win(45)[0], PW_E
s = footage(45, V, e=e, look=dict(grade=0, sepia=1.0, grain=0.35))
push(s, a, e, 100, 104)
footage(44, V)
s = footage(43, V, look=dict(grade=0, duotone=1.0))
push(s, *win(43), 100, 105)

# ================================================================== SCENE 12 · frames 890-987
T, V, ta, te, va, ve = scene(12, '"The distribution Wispr is buying today will keep paying off for years to come."')
caption_line(T, '127:The 128:*distribution', 540, WF[129], ta, line_pill=False)
caption_line(T, '129:Wispr 130:is 131:buying', 540, WF[132], ta)
caption_line(T, '132:today 133:will', 540, WF[134], ta)
caption_line(T, '134:keep 135:paying 136:off', 540, WF[137], ta)
toks = parse('137:for 138:years 139:to 140:come.')
sl = layout(toks, 540, LARGE_SERIF, LARGE_SERIF)
ls0 = handoff(137)
LS = b.group('Large serif · for years to come. (tight glow)', T, ls0, te)
LINES.append((T, 540, ls0, te, 'for years to come.'))
for (i, t, e_), (x, bs, st, w) in zip(toks, sl):
    f = WF[i]
    g0 = max(f - 4, ls0)
    Gw, lids, effs = glow_copies(LS, g0, te, text_maker(g0, te, t, LARGE_SERIF, (x, bs)), GLOW_TIGHT, None, t)
    b.keys(Gw, 'opacity', [(f, 35, 'glide'), (f + 3, 100, 'glide')], 'ls')
s = footage(51, V)
push(s, *win(51), 100, 106)          # still moving on the last frame (loop cut)
footage(50, V)
footage(49, V)
footage(48, V)
footage(47, V)

# ================================================================== audio: VO + master chain (house VO processing)
A.append({"type": "createFxAudioLayer", "compositionId": C, "layerId": 5, "name": "VO · VO_processed.wav",
          "activeRange": {"start": 0, "duration": 39492}, "sourceRange": {"start": 0, "duration": 39492},
          "sourceIntrinsicDuration": 39492, "volume": 1.0, "source": {"assetId": "vo"}})
A.append({"type": "addFxMixerEffect", "compositionId": C, "effect": {"id": 1, "enabled": True, "effect": {
    "type": "compressor", "thresholdDb": -26.0, "ratio": 2.5, "attackMs": 8.0, "releaseMs": 120.0, "kneeDb": 6.0,
    "makeupDb": 0.0, "detection": "rms"}}})
A.append({"type": "addFxMixerEffect", "compositionId": C, "effect": {"id": 2, "enabled": True, "effect": {
    "type": "limiter", "ceilingDb": -1.5, "inputDb": 9.5, "lookaheadMs": 5.0, "releaseMs": 80.0, "truePeak": True,
    "stereoLink": 1.0}}})

# caption rows: two lines in the same scene whose rows are closer than 60 px must not overlap in time
bad = [(n1, n2, max(s1, s2), min(c1, c2)) for i, (p1, y1, s1, c1, n1) in enumerate(LINES)
       for (p2, y2, s2, c2, n2) in LINES[i + 1:] if p1 == p2 and abs(y1 - y2) < 60 and max(s1, s2) < min(c1, c2)]
for x in bad:
    print('CAPTION OVERLAP', x)
assert not bad
json.dump(A, open(OUT + '/actions.json', 'w'))
json.dump(ASSETS, open(OUT + '/assets.json', 'w'), indent=1)
json.dump({str(k): v for k, v in b.blend_patch.items()}, open(OUT + '/blend.json', 'w'))
print('actions', len(A), 'layers', b._id - 100, 'assets', len(ASSETS), 'screen layers', len(b.blend_patch))
