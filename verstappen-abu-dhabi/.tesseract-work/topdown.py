"""TOPDOWN: the top-down cut-out race for Scenes 5-6 (frames 542-796, cutaway 667-694).

Structure (all native, editable):
  TOPDOWN (camera group: scale/anchor/position per framing, hard cuts = hold keys)
    Cars: C01..C05 groups (position keys, seeded rotation wiggle, white cut edge, drop shadow)
    Strip (scroll group, positionY keys, vertical directional blur)
      A05 floodlight pools (screen 60%), A04 tyre marks (multiply 70%), plates A01/A02/A03

Local space: Max's base position is (540, 960). Canvas positions from the plan are
converted with local = 540/960 + (canvas - camera_target) / scale.
"""
import math
from lib import Batch, rng, ms, xf, easing

F0, F1 = 542, 796
TOTAL = 1154   # groups span the whole timeline so child windows stay in absolute frames
MAXL = (540.0, 960.0)
PLATE_W, PLATE_H = 2160.0, 3838.0      # 941x1672 plates at 2x: track ~1150 px wide, so a 400 px car is to scale
PLATE_SCALE = 2160.0 / 941.0 * 100.0   # and the 55-64 % wide framings never show past the plate edges
PLATE_X = -540.0
SEAM = 240.0
SPEED = 50.0                           # px per frame at 100 %

# Camera framings: (f0, f1, scale keys [(f, s, ease)], target: canvas point Max's base sits on,
#                   target keys optional [(f, (x,y), ease)], strip ease)
FRAMINGS = [
    ("T1", 542, 565, [(542, 78, "hold"), (550, 85, "easeOutQuart")], (540, 1560), None, "easeInQuad"),
    ("T2", 565, 595, [(565, 140, "hold")], (540, 1350), None, "easeInQuad"),
    ("T3", 595, 618, [(595, 55, "hold")], (540, 1460), None, "easeOutQuad"),
    ("T4", 618, 636, [(618, 110, "hold")], (500, 1500), None, "easeOutQuad"),
    ("T5", 636, 667, [(636, 125, "hold")], (540, 1320), None, "easeInQuad"),
    ("CUT", 667, 694, [(667, 125, "hold")], (540, 1320), None, "easeInQuad"),
    ("T7", 694, 723, [(694, 140, "hold"), (723, 60, "easeInOutCubic")], (540, 1150),
     [(694, (540, 1150), "hold"), (723, (540, 1500), "easeInOutCubic")], "easeInQuad"),
    ("T8", 723, 748, [(723, 60, "hold"), (748, 64, "easeOutQuad")], (540, 1500), None, "easeInQuad"),
    ("T9", 748, 764, [(748, 110, "hold")], (540, 2000), None, "easeInQuad"),
    # T10 pushes about Piastri's car; its target is set from Piastri's local position below.
    ("T10", 764, 796, [(764, 110, "hold"), (796, 165, "easeInExpo")], None, None, "easeInQuad"),
]


def L(canvas, target, s):
    """Canvas point -> TOPDOWN local, for a framing whose Max-base maps to `target` at scale s%."""
    k = s / 100.0
    return (MAXL[0] + (canvas[0] - target[0]) / k, MAXL[1] + (canvas[1] - target[1]) / k)


def car_plan():
    """Per-car local position keys [(frame, (x, y), ease)] built from the plan's canvas positions."""
    P = {c: [] for c in ("max", "rus", "ant", "nor", "pia")}
    def put(car, f, canvas, target, s, e="hold"):
        P[car].append((f, L(canvas, target, s), e))

    # T1 (scale 85 once settled): Max (540,1560), Russell (560,1040) drifting to y 1200.
    t = (540, 1560)
    put("max", 542, (540, 1560), t, 85)
    put("rus", 542, (560, 1040), t, 85); put("rus", 565 - 1, (560, 1200), t, 85, "easeInOutQuad")
    put("ant", 542, (580, -900), t, 85); put("nor", 542, (480, -2000), t, 85); put("pia", 542, (600, -2600), t, 85)
    # T2 (140): Russell just ahead, slides down and out of the bottom; Max swings out and back.
    t = (540, 1350)
    put("max", 565, (540, 1350), t, 140)
    put("max", 577, (540 - 150, 1350), t, 140, "easeInOutCubic")
    put("max", 585, (540 - 150, 1350), t, 140, "easeInOutCubic")
    put("max", 595 - 1, (540, 1350), t, 140, "easeInOutCubic")
    put("rus", 565, (575, 830), t, 140); put("rus", 595 - 1, (575, 2500), t, 140, "easeInQuad")
    put("ant", 565, (580, -400), t, 140)
    # T3 (55): all four cars of the stint, band y 720-920 kept clear for "four cars".
    t = (540, 1460)
    put("max", 595, (540, 1460), t, 55)
    put("pia", 595, (600, 380), t, 55); put("nor", 595, (480, 600), t, 55)
    put("ant", 595, (580, 1080), t, 55)
    put("rus", 595, (500, 1800), t, 55); put("rus", 618 - 1, (500, 2050), t, 55, "easeInQuad")
    # T4 (110): through the corner, Antonelli ahead at (600,760), Max closes 1500 -> 1300.
    t = (500, 1500)
    put("max", 618, (500, 1500), t, 110); put("max", 636 - 1, (500, 1300), t, 110, "easeInOutQuad")
    put("ant", 618, (600, 760), t, 110)
    put("nor", 618, (480, -1400), t, 110); put("pia", 618, (600, -2200), t, 110)
    # T5 (125): the fight. Max draws alongside on the inside (-130 px), noses level at 647;
    # Antonelli drops 120 px (647-655), fights back 80 px (655-659), then falls out the bottom.
    t = (540, 1320)
    put("max", 636, (540, 1320), t, 125)
    put("max", 647, (410, 1320), t, 125, "easeInOutCubic")
    put("max", 659, (410, 1320), t, 125, "easeInOutCubic")
    put("max", 667 - 1, (540, 1320), t, 125, "easeInOutCubic")
    put("ant", 636, (660, 1060), t, 125); put("ant", 647, (660, 1320), t, 125, "easeInOutQuad")
    put("ant", 655, (660, 1440), t, 125, "easeInOutQuad"); put("ant", 659, (660, 1360), t, 125, "easeOutQuad")
    put("ant", 667 - 1, (660, 2400), t, 125, "easeInQuad")
    # T7 (140 -> 60): camera rises off Max; Norris behind him falls away; empty track ahead.
    t = (540, 1150)
    put("max", 694, (540, 1150), t, 140)
    put("nor", 694, (520, 1150 + 590), t, 140); put("nor", 723 - 1, (520, 1150 + 2600), t, 140, "easeInQuad")
    put("ant", 694, (560, 5000), t, 140); put("rus", 694, (500, 6000), t, 140)
    pia_local = L((560, 420), (540, 1500), 60)       # T8 position, ahead by ~1800 local px
    P["pia"].append((694, pia_local, "hold"))
    # T8 (60 -> 64): Piastri (560,420), Max (540,1500); nothing between.
    # T9 (110): Max's nose at the bottom (centre y 2000), Piastri at (560,700) sliding down 140 px.
    t = (540, 2000)
    put("pia", 748, (560, 700), t, 110); put("pia", 764 - 1, (560, 840), t, 110, "easeInOutQuad")
    # T10: the camera pushes about Piastri, who holds where T9 left him.
    return P


def plates_layout():
    """Content y of each plate (top edge), bottom to top, A03 (the corner) placed under T4."""
    total = SPEED * (F1 - F0) + 4000
    y = 1920.0 + 600 - PLATE_H
    tiles = []
    i = 0
    while y > -total:
        tiles.append(y)
        y -= PLATE_H - SEAM        # overlap at each seam
        i += 1
    return tiles


def scroll_keys():
    """Strip positionY keys: each framing travels 50 px/frame, eased as the plan says."""
    keys = []
    pos = 0.0
    keys.append((F0, pos, "hold"))
    for name, f0, f1, *_rest, ease in FRAMINGS:
        pos += SPEED * (f1 - f0)
        keys.append((f1, pos, ease))
    return keys


def scroll_at(frame):
    ks = scroll_keys()
    for (fa, pa, _), (fb, pb, _) in zip(ks, ks[1:]):
        if fa <= frame <= fb:
            return pa + (pb - pa) * (frame - fa) / (fb - fa)
    return ks[-1][1]


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------
WIGGLE_JS = """
// Seeded shaped wiggle: +/-0.6 deg, smooth value noise at ~1.2 Hz (motion-curves shaped-wiggle recipe).
const seed = %d;
function h(n){ const x = Math.sin(n * 127.1 + seed * 311.7) * 43758.5453; return x - Math.floor(x); }
const t = input.time.seconds * 1.2;
const i = Math.floor(t), f = t - i;
const s = f * f * (3 - 2 * f);
const v = h(i) * (1 - s) + h(i + 1) * s;
return %f + (v * 2 - 1) * 0.6;
"""


def build_topdown(b: Batch, parent, cars, plate_assets, overlay_assets):
    """cars: dict key -> {asset, iw, ih, mask:[(x,y)...], cx, cy, length, heading}
    heading = degrees the nose points in the still (0 = up, clockwise positive)."""
    cam = b.group("TOPDOWN (camera)", 0, TOTAL, parent=parent, index=0)
    car_root = b.group("TOPDOWN cars", 0, TOTAL, parent=cam, index=0)
    strip = b.group("TOPDOWN strip (scrolls)", 0, TOTAL, parent=cam)
    # 10 px vertical directional blur on the strip; the cars stay sharp.
    b.effect(strip, {"type": "directionalBlur", "direction": 0, "blurLength": 10})
    b.keys(strip, "positionY", [(f, v, e) for f, v, e in scroll_keys()], 0)

    # Plates and overlays, stacked bottom to top. A03 sits under T4's view.
    tiles = plates_layout()
    t4_center = MAXL[1] - scroll_at(627)          # content y under Max's base mid-T4
    corner_idx = min(range(len(tiles)), key=lambda i: abs((tiles[i] + PLATE_H / 2) - (t4_center - 300)))
    order = []
    for i, y in enumerate(tiles):
        name = "A03" if i == corner_idx else ("A01" if (i % 2 == 0) else "A02")
        order.append((name, y))
    for i, (name, y) in enumerate(order):
        g = b.group(f"plate {i:02d} {name}", 0, TOTAL, parent=strip)
        img = b.nid()
        b.add({"type": "createFxImageLayer", "layerId": img, "name": f"{name} plate", "parentLayerId": g,
               "activeRange": rng(F0, F1), "transform": xf((0, 0), (PLATE_X, y), PLATE_SCALE),
               "source": {"assetId": plate_assets[name]}})
        if i > 0:
            # Feathered seam: the upper plate fades into the one below over the 120 px overlap.
            m = b.nid()
            b.add({"type": "createFxShapeLayer", "layerId": m, "name": f"seam mask {i:02d}", "parentLayerId": g,
                   "insertIndex": 0, "activeRange": rng(F0, F1), "transform": xf(),
                   "shape": {"path": rect_path(PLATE_X - 20, y + SEAM / 2, PLATE_W + 40, PLATE_H - SEAM / 2 + 20),
                             "fills": [{"paint": {"type": "solid", "color": [1, 1, 1, 1]},
                                        "fillRule": "nonZeroWinding", "blendMode": "normal", "opacity": 1}]}})
            b.add({"type": "setFxLayerMasks", "layerId": img, "masks": [
                {"id": b.nid(), "mode": "add", "opacity": 1, "inverted": False, "expansion": 0,
                 "feather": [0, SEAM / 2], "layer": m}]})
    # Overlays above the plates, moving with them.
    for i, (name, y) in enumerate(order):
        if i % 2 == 0:
            o = b.nid()
            b.add({"type": "createFxImageLayer", "layerId": o, "name": f"A04 tyre marks {i:02d}", "parentLayerId": strip,
                   "insertIndex": 0, "activeRange": rng(F0, F1), "transform": xf((0, 0), (PLATE_X, y), PLATE_SCALE, opacity=70),
                   "source": {"assetId": overlay_assets["A04"]}})
            b.add({"type": "updateLayerField", "layerId": o, "propertyName": "blendMode", "value": "multiply"})
        if i % 2 == 1:
            o = b.nid()
            b.add({"type": "createFxImageLayer", "layerId": o, "name": f"A05 floodlight pools {i:02d}", "parentLayerId": strip,
                   "insertIndex": 0, "activeRange": rng(F0, F1), "transform": xf((0, 0), (PLATE_X, y), PLATE_SCALE, opacity=60),
                   "source": {"assetId": overlay_assets["A05"]}})
            b.add({"type": "updateLayerField", "layerId": o, "propertyName": "blendMode", "value": "screen"})

    # Cars.
    plan = car_plan()
    names = {"max": "C01 Verstappen RB22", "rus": "C02 Russell W17 #63", "ant": "C03 Antonelli W17 #12",
             "nor": "C04 Norris MCL40 #1", "pia": "C05 Piastri MCL40 #81"}
    car_layers = {}
    for seed, key in enumerate(["pia", "nor", "ant", "rus", "max"]):
        c = cars[key]
        outer = b.group(names[key], 0, TOTAL, parent=car_root)
        inner = b.group(names[key] + " (still, nose up)", 0, TOTAL, parent=outer,
                        transform=xf((c["cx"], c["cy"]), (0, 0), 400.0 / c["length"] * 100, -c["heading"]))
        img = b.nid()
        b.add({"type": "createFxImageLayer", "layerId": img, "name": names[key] + " frame", "parentLayerId": inner,
               "activeRange": rng(F0, F1), "transform": xf(), "source": {"assetId": c["asset"]}})
        m = b.nid()
        b.add({"type": "createFxShapeLayer", "layerId": m, "name": names[key] + " cut-out mask", "parentLayerId": inner,
               "insertIndex": 0, "activeRange": rng(F0, F1), "transform": xf(),
               "shape": {"path": poly_path(c["mask"]),
                         "fills": [{"paint": {"type": "solid", "color": [1, 1, 1, 1]},
                                    "fillRule": "nonZeroWinding", "blendMode": "normal", "opacity": 1}]}})
        b.add({"type": "setFxLayerMasks", "layerId": img, "masks": [
            {"id": b.nid(), "mode": "add", "opacity": 1, "inverted": False, "expansion": 0, "feather": [0.6, 0.6], "layer": m}]})
        # Paper cut-out: 6 px white outer stroke and a drop shadow (0, 22), blur 28, 50 % black.
        b.effect(outer, {"type": "stroke", "enabled": True, "color": [1, 1, 1, 1], "width": 6,
                         "position": "outside", "blendMode": "normal"})
        b.effect(outer, {"type": "dropShadow", "enabled": True, "color": [0, 0, 0, 0.5], "offset": [0, 22],
                         "blurRadius": 28, "spreadRadius": 0, "blendMode": "normal"})
        keys = plan[key]
        b.keys(outer, "positionX", [(f, p[0], e) for f, p, e in keys], 0)
        b.keys(outer, "positionY", [(f, p[1], e) for f, p, e in keys], 0)
        b.add({"type": "setFxPropertyAnimator", "property": {"layerId": outer, "propertyType": "rotation"},
               "animator": {"type": "jsScript", "layerTimeJsCode": WIGGLE_JS % (seed * 7 + 3, 0.0)},
               "dependencies": []})
        car_layers[key] = outer
    # T9: Max's nose fills the bottom, out of focus (6 px), only in T9.
    blur = b.effect(car_layers["max"], {"type": "gaussianBlur", "blurriness": 0})
    b.add({"type": "setFxLayerEffectParamAnimator", "layerId": car_layers["max"], "effectId": blur,
           "paramName": "blurriness", "dependencies": [],
           "animator": {"type": "keyframes", "keyframes": [
               {"id": "maxblur0", "layerTime": ms(F0), "value": {"type": "float", "value": 0}, "easing": {"type": "hold"}},
               {"id": "maxblur1", "layerTime": ms(748), "value": {"type": "float", "value": 6}, "easing": {"type": "hold"}},
               {"id": "maxblur2", "layerTime": ms(764), "value": {"type": "float", "value": 0}, "easing": {"type": "hold"}}]}})

    # Camera: each framing is a scale + anchor/position of TOPDOWN; framings change on hard cuts.
    pia_T10 = plan["pia"][-1][1]
    sk, ax, ay, px, py = [], [], [], [], []
    for name, f0, f1, skeys, target, tkeys, _e in FRAMINGS:
        anchor = MAXL if name != "T10" else pia_T10
        tgt = target if name != "T10" else (540, 700)
        for f, s, e in skeys:
            sk.append((f, s, e))
        ax.append((f0, anchor[0], "hold")); ay.append((f0, anchor[1], "hold"))
        if tkeys:
            for f, p, e in tkeys:
                px.append((f, p[0], e)); py.append((f, p[1], e))
        else:
            px.append((f0, tgt[0], "hold")); py.append((f0, tgt[1], "hold"))
    b.scale_keys(cam, sk, 0)
    b.keys(cam, "anchorPointX", ax, 0); b.keys(cam, "anchorPointY", ay, 0)
    b.keys(cam, "positionX", px, 0); b.keys(cam, "positionY", py, 0)
    return cam


def rect_path(x, y, w, h):
    return {"commands": [{"type": "moveTo", "x": x, "y": y}, {"type": "lineTo", "x": x + w, "y": y},
                         {"type": "lineTo", "x": x + w, "y": y + h}, {"type": "lineTo", "x": x, "y": y + h},
                         {"type": "close"}]}


def poly_path(pts):
    cmds = [{"type": "moveTo", "x": round(pts[0][0], 1), "y": round(pts[0][1], 1)}]
    cmds += [{"type": "lineTo", "x": round(x, 1), "y": round(y, 1)} for x, y in pts[1:]]
    cmds.append({"type": "close"})
    return {"commands": cmds}
