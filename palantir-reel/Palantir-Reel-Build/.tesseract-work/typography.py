# In-scene typography that replaces the captions in the ranges the team flagged (0:00-0:03, 0:05, 0:12-0:30),
# plus the CIA (0:09) and IRS (0:10) lines they marked "typography can be better".
# Style follows the reference's "Using only a / Hotel TV." and the approved "one of its / first investors":
# a small lead-in line (Archivo 54) over a big key phrase (Archivo Light 118), words hard-cutting on as they
# are spoken at their final positions, placed in each shot's negative space. Exec'd by build_reel.py.

LEAD = ('Archivo', 54, -10)
KEY = ('ArchivoLight', 118, -20)
TAIL = ('ArchivoLight', 96, -18)
REDKEY = ('ArchivoBlack', 132, 0)
INK = [0.08, 0.08, 0.09, 1.0]
GAP = {LEAD: 40, KEY: 44, TAIL: 38, REDKEY: 46}     # previous baseline -> this line's cap top
TITLE_WORDS = []        # (frame, 'lead' | 'key') for the sound pass
TITLE_COVER = set()     # word frames shown as titles: no caption for them
SCREEN_TITLES = []      # title groups that span cuts (placed above the shots)


def tline_w(fk, size, txt, trk):
    return tw(fk, size, txt) + trk / 1000 * size * max(0, len(txt) - 1)


def title_nodes(name, lines, x, y_top, end, align='center', maxw=900, segs=None, scale=1.0, red=()):
    """lines: [(style, [(word, frame), ...])]. Returns (nodes, (x0, y0, x1, y1) block bounds)."""
    segs = segs or [(0, 10 ** 6, WHITE)]
    out = []
    y = y_top
    x0b, x1b = 1e9, -1e9
    for li, (st, words) in enumerate(lines):
        fk, size, trk = st
        size *= scale
        txt = " ".join(w for w, _ in words)
        wl = tline_w(fk, size, txt, trk)
        if wl > maxw * scale:
            size *= maxw * scale / wl
            wl = maxw * scale
        ch = capH(fk, size)
        y += ch if li == 0 else ch + GAP[st] * scale
        xl = {'center': x - wl / 2, 'left': x, 'right': x - wl}[align]
        x0b, x1b = min(x0b, xl), max(x1b, xl + wl)
        for i, (wd, f0) in enumerate(words):
            pre = " ".join(w for w, _ in words[:i]) + (" " if i else "")
            xw = xl + tw(fk, size, pre) + trk / 1000 * size * len(pre)
            TITLE_COVER.add(f0)
            TITLE_WORDS.append((f0, 'lead' if st in (LEAD,) else 'key'))
            for a, b, col in segs:
                s0, s1 = max(f0, a), min(end, b)
                if s1 <= s0:
                    continue
                c = RED if wd in red else col
                n = text(f"{name} '{wd}'", s0, s1, wd, fk, size, xw, y, c, "left", tracking=trk)
                if st is REDKEY:
                    fx_red(n)
                    pop(n)
                elif c is INK:
                    pass
                else:
                    fx_shadow(n, 14, 0.6, 3)
                    if wd in red:
                        fx_glow(n, RED, 12, 0.55)
                out.append(n)
    return out, (x0b, y_top, x1b, y)


def scrim(name, start, end, y0, y1, alpha):
    """Soft horizontal band that darkens busy picture behind a title (fades in over 4 frames)."""
    h = y1 - y0
    r = rect(name, start, end, 0, y0, W, h, [0, 0, 0, 0],
             fill_paint={"type": "gradient", "gradientType": "linear", "start": [CX, 0], "end": [CX, h],
                         "stops": [{"offset": 0, "color": [0, 0, 0, 0]}, {"offset": 0.5, "color": [0, 0, 0, alpha]},
                                   {"offset": 1, "color": [0, 0, 0, 0]}]})
    POSTFX.append(lambda r=r: prop_js(r.id, 'opacity', "return 100*rp(0,0.1333,'SETTLE');"))
    return r


def make_title(name, lines, x, y_top, end, align='center', segs=None, red=(), scrim_a=0, scrim_pad=170, scrim_end=None,
               ride_=None, maxw=900):
    """Builds the title as two nested groups: an outer one (rides with transitions) and an inner one that drifts
    slowly in scale about the block centre, so the type sits in the scene instead of being pasted on."""
    nodes, (bx0, by0, bx1, by1) = title_nodes(name, lines, x, y_top, end, align, maxw, segs, red=red)
    start = min(n.start for n in nodes)
    cxb, cyb = (bx0 + bx1) / 2, (by0 + by1) / 2
    inner = group(f"{name} (drift)", start, end, nodes, TF(cxb, cyb, cxb, cyb))
    dur = (end - start) / FPS
    POSTFX.append(lambda g=inner, d=dur: (prop_js(g.id, 'scaleX', f"return 100+2.5*rp(0,{d:.4f},'DRIFT');"),
                                          prop_js(g.id, 'scaleY', f"return 100+2.5*rp(0,{d:.4f},'DRIFT');")))
    vox(inner, 'title')
    kids = [inner]
    if scrim_a:
        kids.append(scrim(f"{name} scrim", start, scrim_end or end, by0 - scrim_pad, by1 + scrim_pad, scrim_a))
    outer = group(name, start, end, kids)
    if ride_:
        POSTFX.append(lambda g=outer, r=ride_: ride(g, r[0], r[1]))
    return outer


# ---- T01 (0:00.6-0:02.9) "Bloomberg described in / five words." white over the tower and bedroom, ink on the page
SCREEN_TITLES.append(make_title(
    "T01 title 'Bloomberg described in / five words.'",
    [(LEAD, [("Bloomberg", 19), ("described", 32), ("in", 48)]), (KEY, [("five", 56), ("words.", 66)])],
    CX, 300, 86, segs=[(0, 52, WHITE), (52, 86, INK)], scrim_a=0.42, scrim_end=52))

# ---- T02 (0:05) "It's run by" over the red "Alex Karp", tracked on the stage shot (plate px, zoom 1.12 at f152)
_z = cam_state(SH['S2a'], 152)[2]
_nb = 1050 - capH('ArchivoBlack', 64) / 2              # red name cap top (its anchor sits half a cap above the baseline)
_n2, _ = title_nodes("T02 lead 'It's run by'", [(LEAD, [("It's", 152), ("run", 155), ("by", 160)])], 470,
                     _nb - 16 / _z - capH('Archivo', 54 / _z), 215, scale=1 / _z)
_g2 = group("T02 lead 'It's run by' (tracked over the red name)", 152, 215, _n2)
vox(_g2, 'title')
TRACKED['S2a'].insert(0, _g2)

# ---- T03 (0:08.1-0:09.8) "was the / CIA's / venture fund." in the fog above the compound; CIA's in reference red type
TITLE_COVER.update({233, 241})
SCREENFX['S2c'].append(make_title(
    "T03 title 'was the / CIA's / venture fund.'",
    [(LEAD, [("was", 243), ("the", 243)]), (REDKEY, [("CIA's", 246)]), (TAIL, [("venture", 266), ("fund.", 272)])],
    CX, 268, 295))

# ---- T05 (0:12.6-0:14.2) on the tax form itself: typed lead "to analyze" and a red rubber stamp "TAX RETURNS."
_pa = math.degrees(math.atan2(PAPER[1][1] - PAPER[0][1], PAPER[1][0] - PAPER[0][0]))      # paper top edge, about -8.4 deg
_u = (math.cos(math.radians(_pa)), math.sin(math.radians(_pa)))
_v = (-_u[1], _u[0])
_pc = (sum(p[0] for p in PAPER) / 4, sum(p[1] for p in PAPER) / 4)
_at = lambda du, dv: (_pc[0] + du * _u[0] + dv * _v[0], _pc[1] + du * _u[1] + dv * _v[1])
_lx, _ly = _at(-10, -250)
_ls = 46
_lw = tline_w('Mono', _ls, "to analyze", 0)
_lead = [text("T05 typed lead 'to'", 379, 425, "to", 'Mono', _ls, -_lw / 2, 0, INK, "left"),
         text("T05 typed lead 'analyze'", 387, 425, "analyze", 'Mono', _ls, -_lw / 2 + tw('Mono', _ls, "to "), 0, INK, "left")]
_g5a = group("T05 typed 'to analyze' (on the paper)", 379, 425, _lead, TF(_lx, _ly, 0, 0, rot=_pa))
_g5a.spec["transform"]["opacity"] = 88
vox(_g5a, 'ui')
_ss = 470 / tw('Anton', 100, "TAX RETURNS.") * 100
_sw, _sch = tw('Anton', _ss, "TAX RETURNS."), capH('Anton', _ss)
_pad = 26
RED_INK = [0.78, 0.06, 0.09, 1.0]
_st_kids = [text("T05 stamp 'TAX'", 397, 425, "TAX", 'Anton', _ss, -_sw / 2, _sch / 2, RED_INK, "left"),
            text("T05 stamp 'RETURNS.'", 408, 425, "RETURNS.", 'Anton', _ss, -_sw / 2 + tw('Anton', _ss, "TAX "), _sch / 2, RED_INK, "left"),
            rect("T05 stamp inner rule", 397, 425, -_sw / 2 - _pad + 12, -_sch / 2 - _pad + 12, _sw + 2 * _pad - 24, _sch + 2 * _pad - 24,
                 [0, 0, 0, 0], stroke=RED_INK, sw=3, rnd=4),
            rect("T05 stamp border", 397, 425, -_sw / 2 - _pad, -_sch / 2 - _pad, _sw + 2 * _pad, _sch + 2 * _pad, [0, 0, 0, 0],
                 stroke=RED_INK, sw=8, rnd=8)]
_sx, _sy = _at(10, -70)
_g5b = group("T05 red stamp 'TAX RETURNS.' (on the paper)", 397, 425, _st_kids, TF(_sx, _sy, 0, 0, rot=_pa - 5.5))
_g5b.spec["transform"]["opacity"] = 90
BLEND[_g5b.id] = 'multiply'
BLEND[_g5a.id] = 'multiply'
POSTFX.append(lambda: (prop_js(_g5b.id, 'scaleX', "return 118-18*rp(0,0.1,'SETTLE');"),
                       prop_js(_g5b.id, 'scaleY', "return 118-18*rp(0,0.1,'SETTLE');")))
vox(_g5b, 'grunge')
TRACKED['S3c'] = [_g5b, _g5a] + TRACKED['S3c']
TITLE_COVER.update({379, 387, 397, 408})
TITLE_WORDS += [(379, 'lead'), (387, 'lead')]

# ---- T06 (0:14.2-0:16.2) "The ICE uses a / Palantir app" from the drone feed into the car
SCREEN_TITLES.append(make_title(
    "T06 title 'The ICE uses a / Palantir app'",
    [(LEAD, [("The", 427), ("ICE", 429), ("uses", 439), ("a", 458)]), (KEY, [("Palantir", 464), ("app", 479)])],
    CX, 300, 486, scrim_a=0.38, scrim_pad=140, scrim_end=458))

# ---- T07 (0:16.2-0:17.7) "that finds / people to deport," over the windscreen; deport, in red
SCREENFX['S4b'].append(make_title(
    "T07 title 'that finds / people to deport,'",
    [(LEAD, [("that", 486), ("finds", 491)]), (KEY, [("people", 500), ("to", 509), ("deport,", 515)])],
    CX, 262, 530, red=("deport,",), scrim_a=0.45, scrim_pad=150, maxw=840))

# ---- T08 (0:17.8-0:19.2) "partly through / Medicaid data." above the waiting-room chairs
SCREENFX['S4c'].append(make_title(
    "T08 title 'partly through / Medicaid data.'",
    [(LEAD, [("partly", 533), ("through", 542)]), (KEY, [("Medicaid", 550), ("data.", 561)])],
    CX, 290, 577))

# ---- T09 (0:19.3-0:20.9) "It also works for the / US Army" under the tent roof, rides out with the whip
SCREENFX['S5a'].append(make_title(
    "T09 title 'It also works for the / US Army'",
    [(LEAD, [("It", 578), ("also", 580), ("works", 589), ("for", 596), ("the", 602)]), (KEY, [("US", 605), ("Army", 613)])],
    CX, 290, 627))

# ---- T10 (0:20.7-0:22.1) "and Britain's / NHS." low in frame, rides in with the whip, across the cut to the corridor
SCREEN_TITLES.append(make_title(
    "T10 title 'and Britain's / NHS.'",
    [(LEAD, [("and", 622), ("Britain's", 629)]), (KEY, [("NHS.", 642)])],
    CX, 1180, 664, scrim_a=0.45, scrim_pad=150, ride_=(619, 'whip_in')))

# ---- T11 (0:22.2-0:23.4) "And Karp has said / Palantir" under his chin, right of his hand
SCREENFX['S6a'].append(make_title(
    "T11 title 'And Karp has said / Palantir'",
    [(LEAD, [("And", 665), ("Karp", 673), ("has", 677), ("said", 682)]), (KEY, [("Palantir", 688)])],
    640, 1300, 703))

# ---- T12 (0:23.5-0:24.9) "is responsible for / most of the" printed in ink on the Reuters page
SCREENFX['S6b'].append(make_title(
    "T12 title 'is responsible for / most of the' (ink)",
    [(LEAD, [("is", 706), ("responsible", 710), ("for", 721)]), (KEY, [("most", 732), ("of", 740), ("the", 746)])],
    CX, 300, 749, segs=[(0, 10 ** 6, INK)]))

# ---- T13 (0:25.0-0:26.1) "targeting / in Ukraine." from the shelled field into the Maven laptop
SCREEN_TITLES.append(make_title(
    "T13 title 'targeting / in Ukraine.'",
    [(KEY, [("targeting", 749)]), (TAIL, [("in", 760), ("Ukraine.", 769)])],
    CX, 330, 784, scrim_a=0.35, scrim_end=760))

# ---- T14 (0:26.2-0:27.6) "It's named after the / seeing stones" above the stone
SCREENFX['S7a'].append(make_title(
    "T14 title 'It's named after the / seeing stones'",
    [(LEAD, [("It's", 786), ("named", 791), ("after", 796), ("the", 804)]), (KEY, [("seeing", 811), ("stones", 820)])],
    CX, 300, 838, scrim_a=0.40))

# ---- T15 (0:27.6-0:28.5) "in / Lord of the Rings" over the hood; rides in with the curved push-down
SCREENFX['S7b'].append(make_title(
    "T15 title 'in / Lord of the Rings'",
    [(LEAD, [("in", 829)]), (KEY, [("Lord", 838), ("of", 842), ("the", 847), ("Rings", 850)])],
    CX, 300, 856))

# ---- T16 (0:28.5-0:29.8) "that the / dark lord / used to" leading into the red "spy on people."
SCREENFX['S7b'].append(make_title(
    "T16 title 'that the / dark lord / used to'",
    [(LEAD, [("that", 856), ("the", 863)]), (KEY, [("dark", 868), ("lord", 875)]), (LEAD, [("used", 882), ("to", 890)])],
    CX, 270, 893))
