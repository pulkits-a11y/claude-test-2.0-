S7 = scene('S7 · Raising: the WER chart zooms out into a card, the camera goes down to the three glass funding cards, '
           'then right to the Wispr Flow logo', 458, 524)
# v7 note #12: no hard cut out of the montage. The WER chart (the montage's last shot) zooms smoothly out into a card
# on a plain dark page (ref_type 0:36: full-frame picture -> card on the page), then the camera goes down the page
# (477-488, state curve, motion blur) to the three glass funding cards. The blurred stage behind them is gone; the
# cards keep their own frosted glass. Each card trails the scroll a little (2 frames apart) and settles on the enter
# curve; the amounts count up as they land, on "money".
CAM7 = (495, 507)
SC7 = (477, 488)
W7 = b.group('World (camera moves right 495-507: the cards and their caption leave left, the logo and its caption arrive)',
             S7, 458, 524)
move(W7, 'positionX', CAM7[0], CAM7[1], 0, -1920, CB_STATE, 'w7')
b.motion_blur(W7)
cap('67:Or *68:raising 69:money', 469, CAM7[1], y=965, shadow=True, size=56, esize=70, parent=W7,
    name='Caption · Or raising money (in the world: leaves with the cards)')
cap('70:just 71:to 72:keep 73:up 74:with', 495, 524, y=300, shadow=True, parent=W7, cx=960 + 1920,
    name='Caption · just to keep up with (in the world: arrives with the logo)')
LGW = logo_img(W7, 495, 524, 'wispr_flow_logo', 'white', 900, (960 + 1920, 600),
               'Wispr Flow logo (official, full: symbol + "Flow"), white', glow=14, glow_op=40)
b.keys_xy(LGW, 'scale', [(f, (v, v), c) for f, v, c in fnp(CAM7[1], 524, lambda t: 100 + 3 * CB_STATE(t))], 'lgw')
PG7 = b.group('Page (the camera goes down 477-488: the WER card leaves up, the funding cards come into view)', W7,
              458, CAM7[1])
move(PG7, 'positionY', SC7[0], SC7[1], 0, -1080, CB_STATE, 'pg')
b.motion_blur(PG7)
FY = 1080                                               # the cards sit one screen below the WER card on the page
FUND = [('Series A', 19_000_000, '2023', (520, 640), (360, 440), 0, False),
        ('Series C', 180_000_000, '2025', (960, 610), (430, 520), 1, True),
        ('Series B', 80_000_000, '2024', (1400, 640), (360, 440), 2, False)]
CO = Style(INTER_FAMILY, 'SemiBold', 30, 600, 32, 10, '#FFFFFF')
RND = Style(NEWS_FAMILY, 'Regular', 46, 400, 36, 0, '#FFFFFF')
AMT = Style(INTER_FAMILY, 'Bold', 52, 700, 32, -20, '#FFFFFF')
YR = Style(INTER_FAMILY, 'Medium', 24, 500, 32, 30, '#FFFFFF')
CE = CAM7[1]
F7 = SC7[0]
for rnd_, amt, yr, (cx, cy), (cw, ch), k, hi in sorted(FUND, key=lambda q: not q[6]):
    Gc = b.group(f'Glass card · XYZ Company {rnd_} ${amt:,} ({yr})' + (' · highlighted' if hi else ''), PG7, F7, CE,
                 pos=(cx, cy + FY), anchor=(cx, cy))
    fs = SC7[1] + 2 * k                                  # settles 2 frames after its left neighbour
    lag = 150 + 60 * k
    b.keys(Gc, 'positionY', fnp(F7, fs, lambda u, lag=lag: cy + FY + lag * (1 - CB_ENTER(u))), 'gcy')
    b.keys(Gc, 'rotationX', fnp(F7, fs, lambda u: 18 * (1 - CB_ENTER(u))), 'gcx')
    b.keys(Gc, 'positionX', [(fs, cx, 'state'), (CAM7[0], cx + (cx - 960) * 0.03, 'state')], 'gcd')
    b.motion_blur(Gc)
    top, lx = cy - ch / 2, cx - cw / 2 + 34
    b.text('company', Gc, F7, CE, 'XYZ COMPANY', CO, (lx, top + 66), opacity=70)
    b.text('round', Gc, F7, CE, rnd_, RND, (lx, top + 136))
    c0 = fs - 2                                           # every amount counts up from $0 as its card settles
    vals = [(c0 + j, '${:,}'.format(int(round(amt * ease_out(j / 10, 4), -4 if j < 10 else 0)))) for j in range(11)]
    Gn = b.group(f'amount · counts $0 -> ${amt:,}', Gc, F7, CE)
    b.text('amount $0', Gn, F7, c0, '$0', AMT, (lx, top + 300))
    for j, (f, v) in enumerate(vals):
        b.text(f'amount {v}', Gn, f, vals[j + 1][0] if j + 1 < len(vals) else CE, v, AMT, (lx, top + 300))
    if hi:
        gl = b.group('amount glow', Gc, c0 + 10, CE, opacity=80)
        b.text('amount glow', gl, c0 + 10, CE, '${:,}'.format(amt), AMT, (lx, top + 300))
        b.blur(gl, 12)
        b.screen(gl)
    b.text('year', Gc, F7, CE, yr, YR, (lx, top + ch - 40), opacity=60)
    b.rect('divider', Gc, F7, CE, (cw - 68, 2), [1, 1, 1, 0.25], pos=(cx, top + 190))
    b.rect('border', Gc, F7, CE, (cw, ch), [1, 1, 1, 0], pos=(cx, cy), radius=28, fill=False,
           stroke=([1, 1, 1, 0.95 if hi else 0.38], 3 if hi else 2))
    if hi:
        hg = b.rect('highlight glow', Gc, F7, CE, (cw, ch), [1, 1, 1, 0], pos=(cx, cy), radius=28, fill=False,
                    stroke=([1, 1, 1, 1], 6), opacity=80)
        b.blur(hg, 14)
        b.screen(hg)
    b.rect('glass sheen', Gc, F7, CE, (cw, ch), [1, 1, 1, 0.05], pos=(cx, cy), radius=28,
           gradient={"type": "gradient", "gradientType": "linear", "start": [0, 0], "end": [cw * 0.6, ch],
                     "stops": [{"offset": 0.0, "color": [1, 1, 1, 0.26 if hi else 0.16]},
                               {"offset": 1.0, "color": [1, 1, 1, 0.03]}]})
    gm = b.rect('glass mask', Gc, F7, CE, (cw, ch), [1, 1, 1, 1], pos=(cx, cy), radius=28)
    gb = clip('summit', Gc, F7, CE, off=-8, look=dict(dim=0.15), name='frosted glass (summit, blurred, inside the card only)')
    b.blur(gb, 34)
    b.mask(gb, gm)
    sh_ = b.rect('card shadow', Gc, F7, CE, (cw, ch), [0, 0, 0, 0.55], pos=(cx, cy + 40), radius=28)
    b.blur(sh_, 36)
# the WER chart: full frame (the montage's last shot, same fisheye lens), zooms out into a rounded card on the page
# while the lens flattens (463-476, state curve), then leaves up with the scroll
WC = b.group('WER chart (wer2) · zooms out into a card on the page (ref_type 0:36), leaves up with the scroll', PG7,
             458, 490, pos=(960, 540), anchor=(960, 540))
b.keys_xy(WC, 'scale', [(458, (100, 100), 'state'), (463, (102.5, 102.5), 'state')] +
          [(f, (v, v), c) for f, v, c in fnp(463, 476, lambda t: 102.5 - 56.5 * CB_STATE(t))][1:], 'wcs')
b.motion_blur(WC)
wmk = b.rect('card mask (rounded corners)', WC, 458, 490, (1920, 1080), [1, 1, 1, 1], pos=(960, 540), radius=44)
b.keys_xy(wmk, 'scale', [(458, (112, 112), 'state'), (463, (112, 112), 'state'), (468, (100, 100), 'state')], 'wmk')
wv = clip('wer2', WC, 458, 490, off=-10, look=dict(dim=0.12), name='wer2 · B22 word-error-rate bars')
b.mask(wv, wmk)
fe7 = b.effect(wv, {"type": "fisheye", "amount": FISH, "centerX": 0.5, "centerY": 0.5})
b.effect_keys(wv, fe7, 'amount', [(458, FISH, 'state'), (463, FISH, 'state'), (474, 0.0, 'state')])
wsh = b.rect('card shadow', WC, 464, 490, (1920, 1080), [0, 0, 0, 0.7], pos=(960, 580), radius=44)
b.blur(wsh, 50)
b.keys(wsh, 'opacity', fnp(464, 474, lambda t: 100 * CB_ENTER(t)), 'wsh')
# one screen to the right, the blurred Wispr team behind the logo (feathered left edge into the dark page)
bm = b.rect('team plate mask (feathered left edge)', W7, 495, 524, (2400, 1400), [1, 1, 1, 1], pos=(960 + 1920 + 300, 540))
bt = clip('wispr_team', W7, 495, 524, pos=(960 + 1920, 540), scale=(118, 118), look=dict(dim=0.7),
          name='wispr_team · B33 (behind the logo, blurred)')
b.blur(bt, 22)
b.mask(bt, bm, feather=260)
ground(S7, 458, 524, hexc('#101012'), 'Plain dark page (v7 #12: the stage backdrop is gone)')
