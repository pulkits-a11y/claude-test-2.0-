# ================================================================== S2 · "It's called Doorlist." 90-114
# v7 note #15: ref_type 0:53 copied one to one (flat white; small serif words on the left, the first ones grey, the
# last one dark, each arriving pale and soft and sharpening in; photo cards of B-roll streaming in from the right edge,
# decelerating into an overlapping diagonal stack that keeps drifting up and left), with our content: party, QR-scan
# and crowd B-roll on the cards, and (the note's suggestion) the Doorlist phone preview on the left instead of text
# alone. "Doorlist" is the official wordmark (v5 note #22), in the ref's dark ink.
S2 = scene('S2 · "It\'s called Doorlist": ref_type 0:53 on white, phone left, B-roll cards right', 90, 115)
IC_ST = Style(NEWS_FAMILY, 'Regular', 72, 400, 36, 0, '#8A8A8A')     # ref: the first words grey, ~66-72 px
IC_X, IC_BASE = 560, 540 + IC_ST.cap() / 2
ic_x = IC_X
for t, i in [("It's", 14), ('called', 15)]:
    f = WF[i]
    lid = b.text(f'"{t}" (grey, arrives soft)', TYPE, f, 115, t, IC_ST, (ic_x, IC_BASE))
    b.keys(lid, 'opacity', fnp(f, f + 5, lambda u: 25 + 75 * CB_ENTER(u)), 'ico')
    eid = b.blur(lid, 3.2)
    b.effect_keys(lid, eid, 'blurriness', [(f, blur_b(3.2), 'enter'), (f + 5, 0.0, 'enter')])
    ic_x += IC_ST.advance(t) + IC_ST.advance(' ')
WMH = 70                                                         # wordmark height ~ the serif's ascender height
WMW = WMH * LOGO_WH['doorlist_wordmark'][0] / LOGO_WH['doorlist_wordmark'][1]
WM_C2 = (ic_x + 4 + WMW / 2, IC_BASE - IC_ST.cap() / 2 + 3)
f_dl = WF[16]
wm = logo_img(TYPE, f_dl, 115, 'doorlist_wordmark', 'dark', WMW, WM_C2,
              'Doorlist wordmark (official, dark) · arrives soft, sharpens (ref: the dark word)')
b.keys(wm, 'opacity', fnp(f_dl, f_dl + 6, lambda u: 20 + 80 * CB_ENTER(u)), 'wmo')
eid = b.blur(wm, 5)
b.effect_keys(wm, eid, 'blurriness', [(f_dl, blur_b(5), 'enter'), (f_dl + 6, 0.0, 'enter')])

# the phone preview (B43 home screen) on the left: rises in on the enter curve, then floats up a touch
asset('img-c05', 'image', ROOT + '/source/cutouts/C05_screen_B43.png')
PHC = (330, 540)
PH = b.group('Doorlist phone preview (B43 home screen) · rises in, floats', S2, 90, 115, pos=PHC, anchor=PHC,
             scale=(94, 94))
b.keys(PH, 'positionY', fnp(90, 99, lambda u: 700 - 160 * CB_ENTER(u)) + [(115, 532, 'breath')], 'ph')
b.keys(PH, 'opacity', fnp(90, 94, lambda u: 100 * CB_ENTER(u)), 'pho')
b.motion_blur(PH)
sm = b.rect('screen mask', PH, 90, 115, (318, 680), [1, 1, 1, 1], pos=PHC, radius=40)
sc = still('B43 screen', PH, 90, 115, 'img-c05', (420, 914), (318, 692), PHC)
b.mask(sc, sm)
b.rect('phone rim', PH, 90, 115, (340, 702), [0, 0, 0, 0], pos=PHC, radius=50, fill=False, stroke=(hexc('#3A3F4C'), 3))
b.rect('phone body', PH, 90, 115, (340, 702), hexc('#07080B'), pos=PHC, radius=50)
psh = b.rect('phone soft shadow', PH, 90, 115, (330, 690), [0, 0, 0, 0.28], pos=(PHC[0] + 10, PHC[1] + 34), radius=50)
b.blur(psh, 30)

# the B-roll cards: each slides in from beyond the right edge (enter curve, motion blur) into an overlapping diagonal
# stack, 2-3 frames apart; later cards sit on top; the whole stack drifts up and left (state curve), as in the ref
CW, CH = 500, 282
STACK = b.group('B-roll card stack · drifts up-left (ref_type 0:53)', S2, 92, 115)
move(STACK, 'positionX', 92, 115, 0, -40, CB_STATE, 'stx')
move(STACK, 'positionY', 92, 115, 0, -60, CB_STATE, 'sty')
CARDS = [('party_lights', 92, (1880, 300), (960, 480), 'dorm party, phone lights'),
         ('party_cheer', 94, (1500, 230), (960, 520), 'UVA crowd cheering'),
         ('scan_qr', 97, (1430, 480), (304, 600), 'phone scanning a QR code at the door'),
         ('crowd_night', 100, (1790, 700), (960, 540), 'crowd at night'),
         ('crowd_top', 103, (1400, 880), (960, 560), 'the crowd from above')]
for cid, f0, (cx, cy), foc, desc in CARDS[::-1]:          # created last-first: later cards sit on top
    G = b.group(f'Card · {desc} ({cid}) · slides in from the right on {f0}', STACK, f0, 115)
    b.keys(G, 'positionX', fnp(f0, f0 + 9, lambda u: 980 * (1 - CB_ENTER(u))), 'cx')
    b.keys(G, 'positionY', fnp(f0, f0 + 9, lambda u: 90 * (1 - CB_ENTER(u))), 'cy')
    b.motion_blur(G)
    zoom = 1.0 if CL[cid]['w'] >= 1280 else 1.0
    card(G, f0, 115, (CW, CH), (cx, cy),
         lambda Gc, size, pos, cid=cid, f0=f0, foc=foc: clip(cid, Gc, f0, 115, box=size, pos=pos, focus=foc,
                                                            look=dict(dim=0.05, grain=0.08)),
         radius=10, border=0, shadow=0.22, name=f'{cid} card')
ground(S2, 90, 115, hexc('#FBFBFA'), 'Flat white (ref_type 0:53)')
