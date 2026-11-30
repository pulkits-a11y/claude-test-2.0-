# Surveillance HUDs (exec'd by build_reel.py before the shots are assembled).
#  S4a (0:14.2-0:15.3): the aerial street becomes an ICE drone feed (team note "visuals can be changed").
#  S6c (0:25.0-0:25.3): the shelled field gets the same targeting language: contrast lift + red reticle on a crater.
HUD_W = [0.86, 0.95, 0.90, 1.0]       # slightly green-white HUD ink
HUD_DIM = [0.86, 0.95, 0.90, 0.80]
HUD_RED = [1.0, 0.16, 0.16, 1.0]
S4A0, S4A1 = 425, 458


def hud_text(name, start, end, txt, x, y, size=26, color=None, just="left", fk='Mono'):
    n = text(name, start, end, txt, fk, size, x, y, color or HUD_W, just, tracking=40)
    return n


def line_seg(name, start, end, x0, y0, x1, y1, color, w=2):
    return shape(name, start, end, [M(x0, y0), L(x1, y1)], stroke=color, sw=w, cap="butt")


def brackets_cmds(x0, y0, x1, y1, arm):
    return [M(x0, y0 + arm), L(x0, y0), L(x0 + arm, y0), M(x1 - arm, y0), L(x1, y0), L(x1, y0 + arm),
            M(x1, y1 - arm), L(x1, y1), L(x1 - arm, y1), M(x0 + arm, y1), L(x0, y1), L(x0, y1 - arm)]


# ---- S4a picture: night-vision grade (desaturated, lifted, green-white), scanlines, sensor flicker
SH['S4a']['nv'] = True
nv_tint = rect("S4a night-vision tint (colour blend)", S4A0, S4A1, 0, 0, W, H, [0.50, 0.92, 0.66, 1])
BLEND[nv_tint.id] = 'color'
nv_tint.spec["transform"]["opacity"] = 62
_scan = []
for yy in range(0, H, 6):
    _scan += [M(0, yy), L(W, yy)]
scan = shape("S4a scanlines", S4A0, S4A1, _scan, stroke=[0, 0, 0, 0.28], sw=2, cap="butt")
POSTFX.append(lambda: prop_js(nv_tint.id, 'opacity', "return 62+6*Math.sin(t*47.0)*Math.sin(t*13.0);"))

# ---- S4a HUD (screen space)
hud = []
hud.append(shape("S4a HUD frame corners", S4A0, S4A1, brackets_cmds(100, 136, 980, 1500, 70), stroke=HUD_W, sw=4, cap="butt"))
for (x0, y0, x1, y1) in [(540, 900, 540, 940), (540, 980, 540, 1020), (480, 960, 520, 960), (560, 960, 600, 960)]:
    hud.append(line_seg("S4a HUD crosshair", S4A0, S4A1, x0, y0, x1, y1, HUD_W, 3))
hud.append(shape("S4a HUD centre ring", S4A0, S4A1, ellipse=([540, 960], [36, 36]), stroke=HUD_W, sw=2))
for i, (txt, dy) in enumerate([("ICE  //  AIR UNIT 04", 0), ("ALT  1,240 FT", 34), ("HDG  274°", 68)]):
    hud.append(hud_text(f"S4a HUD tl {i}", S4A0, S4A1, txt, 92, 150 + dy, 24, HUD_DIM if i else HUD_W))
rec_dot = shape("S4a HUD REC dot", S4A0, S4A1, ellipse=([846, 185], [20, 20]), fill=HUD_RED)
POSTFX.append(lambda: prop_js(rec_dot.id, 'opacity', "return (Math.floor(t*3)%2)?25:100;"))
hud.append(rec_dot)
hud.append(hud_text("S4a HUD REC", S4A0, S4A1, "REC", 940, 196, 29, HUD_W, "right", fk='MonoBold'))
tc = hud_text("S4a HUD timecode", S4A0, S4A1, "02:14:37:00", 940, 236, 29, HUD_W, "right", fk='MonoBold')
POSTFX.append(lambda: keyframes(tc.id, 'textContent', [(ms(f) - ms(S4A0), sval(f"02:14:{37 + (f // 30) % 60:02d}:{f % 30:02d}"), HOLD)
                                                        for f in range(S4A0, S4A1, 2)]))
hud.append(tc)
zm = hud_text("S4a HUD zoom", S4A0, S4A1, "ZOOM 4.0x", 940, 276, 29, HUD_W, "right", fk='MonoBold')
POSTFX.append(lambda: keyframes(zm.id, 'textContent', [(0, sval("ZOOM 4.0x"), HOLD), (ms(437) - ms(S4A0), sval("ZOOM 6.2x"), HOLD),
                                                        (ms(439) - ms(S4A0), sval("ZOOM 8.0x"), HOLD)]))
hud.append(zm)
hud.append(hud_text("S4a HUD coords", S4A0, S4A1, "N 39°44.218'   W 104°59.031'", 92, 1600, 24, HUD_DIM))
hud.append(hud_text("S4a HUD mode", S4A0, S4A1, "IR  WHT-HOT", 990, 1600, 24, HUD_DIM, "right"))
lock_txt = hud_text("S4a HUD target lock", 441, S4A1, "TGT VEH-01  //  LOCKED", 92, 1566, 26, HUD_RED)
POSTFX.append(lambda: prop_js(lock_txt.id, 'opacity', "return (Math.floor(t*10)%2)?100:35;"))
hud.append(lock_txt)
for n in hud:
    if n.kind == "createFxTextLayer":
        vox(n, 'ui')
SCREENFX['S4a'] = hud + [scan, nv_tint] + SCREENFX['S4a']

# ---- S4a tracking boxes on the cars (plate px, ride with the drone camera)
CAR_B = (718, 770, 66, 124)       # white car, right lane
CAR_C = (745, 1130, 74, 150)      # dark sedan, the target
trk = []
for (cx_, cy_, w_, h_), f0, lab, end_ in [(CAR_B, 429, "VEH-02  TRK", S4A1), (CAR_C, 433, "VEH-01  TRK", 441)]:
    b = shape(f"S4a track box {lab}", f0, end_, brackets_cmds(cx_ - w_ / 2 - 12, cy_ - h_ / 2 - 12, cx_ + w_ / 2 + 12, cy_ + h_ / 2 + 12, 16),
              stroke=HUD_W, sw=3, cap="butt", trim_end=0)
    POSTFX.append(lambda b=b, f0=f0: keyframes(b.id, 'trimEnd', [(0, fval(0), LIN), (ms(f0 + 4) - ms(f0), fval(100), kz('DRAW'))]))
    trk.append(b)
    trk.append(text(f"S4a track label {lab}", f0 + 2, end_, lab, 'Mono', 18, cx_ - w_ / 2 - 12, cy_ - h_ / 2 - 20, HUD_W, "left", tracking=40))
# the target turns red and locks as the digital zoom lands (f441)
cx_, cy_, w_, h_ = CAR_C
lk = shape("S4a target lock box (red)", 441, S4A1, rect_path(cx_ - w_ / 2 - 12, cy_ - h_ / 2 - 12, cx_ + w_ / 2 + 12, cy_ + h_ / 2 + 12),
           stroke=HUD_RED, sw=3, cap="butt", tf=TF(cx_, cy_, cx_, cy_))
POSTFX.append(lambda: (prop_js(lk.id, 'scaleX', "return 100+60*(1-rp(0,0.1,'SETTLE'));"),
                       prop_js(lk.id, 'scaleY', "return 100+60*(1-rp(0,0.1,'SETTLE'));")))
fx_glow(lk, HUD_RED, 8, 0.7)
trk += [lk, text("S4a target lock label", 441, S4A1, "VEH-01  LOCK", 'Mono', 18, cx_ - w_ / 2 - 12, cy_ - h_ / 2 - 20, HUD_RED, "left",
                 tracking=40)]
for (x0, y0, x1, y1) in [(cx_, cy_ - h_ / 2 - 40, cx_, cy_ - h_ / 2 - 14), (cx_, cy_ + h_ / 2 + 14, cx_, cy_ + h_ / 2 + 40),
                         (cx_ - w_ / 2 - 40, cy_, cx_ - w_ / 2 - 14, cy_), (cx_ + w_ / 2 + 14, cy_, cx_ + w_ / 2 + 40, cy_)]:
    trk.append(line_seg("S4a target lock tick", 441, S4A1, x0, y0, x1, y1, HUD_RED, 3))
TRACKED['S4a'] = trk + TRACKED['S4a']

# ---- S6c: contrast lift on the shelled field and a red reticle snapping onto a crater (plate px)
SH['S6c']['levels'] = {"gamma": 0.85, "inputBlack": 92, "inputWhite": 178}
CRATER = (700, 1040)
rc = []
cx_, cy_ = CRATER
rc.append(shape("S6c reticle brackets", 750, 760, brackets_cmds(cx_ - 70, cy_ - 70, cx_ + 70, cy_ + 70, 22), stroke=HUD_RED, sw=4,
                cap="butt", tf=TF(cx_, cy_, cx_, cy_)))
rc.append(shape("S6c reticle ring", 750, 760, ellipse=([cx_, cy_], [44, 44]), stroke=HUD_RED, sw=2, tf=TF(cx_, cy_, cx_, cy_)))
for (x0, y0, x1, y1) in [(cx_, cy_ - 100, cx_, cy_ - 30), (cx_, cy_ + 30, cx_, cy_ + 100), (cx_ - 100, cy_, cx_ - 30, cy_),
                         (cx_ + 30, cy_, cx_ + 100, cy_)]:
    rc.append(line_seg("S6c reticle line", 750, 760, x0, y0, x1, y1, HUD_RED, 2))
rcg = group("S6c red reticle on the crater", 750, 760, rc + [text("S6c reticle label", 752, 760, "TGT 0749", 'Mono', 20, cx_ + 78, cy_ - 76,
                                                                    HUD_RED, "left", tracking=40)], TF(cx_, cy_, cx_, cy_))
POSTFX.append(lambda: (prop_js(rcg.id, 'scaleX', "return 100+45*(1-rp(0,0.1,'SETTLE'));"),
                       prop_js(rcg.id, 'scaleY', "return 100+45*(1-rp(0,0.1,'SETTLE'));")))
fx_glow(rcg, HUD_RED, 8, 0.6)
TRACKED['S6c'] = [rcg] + TRACKED['S6c']
