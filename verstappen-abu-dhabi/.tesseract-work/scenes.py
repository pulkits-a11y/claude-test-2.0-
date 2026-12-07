"""Shot table for every footage shot, plus Scene 1's special looks (dip to black, glitch).

Source times are seconds in the original files in broll/. sx/sy = the subject (eyes or
face) in source pixels; tx = where its x lands on the canvas. push = scale keys
[(frame, value, ease_into_key)].
"""
from lib import Batch, rng, ms, xf
import footage as fo

# B02 take for the loop: kid in the grey T-shirt runs 10.28-13.84 s. Shot 9.2 plays the 32 frames
# just before 1.1's in-point, so 1.1 starts at 10.28 + 32/30 = 11.347 s. 1.1 + 1.2 then need
# 2.567 s but only 2.493 s remain, so 1.2 plays at 92 % speed (hidden by the punch-in and the dip).
B02_TAKE = 10.28
IN_11 = B02_TAKE + 32 / 30

SHOTS = [
    # ---- Scene 1 ---------------------------------------------------------------------------
    dict(id="1.1", f0=0, f1=47, src="B02", in_=IN_11, sx=960, sy=428, tx=540, what="kid grey T-shirt",
         push=[(0, 100, "linear"), (47, 104, "easeInOutQuad")]),
    dict(id="1.2", f0=47, f1=77, src="B02", in_=IN_11 + 47 / 30, rate=0.92, sx=960, sy=428, tx=540, ty=700,
         what="kid punch-in", scale0=118, push=[(47, 118, "linear"), (72, 120, "easeOutQuad")]),
    dict(id="1.4", f0=80, f1=130, src="B02", in_=17.10, sx=1150, sy=470, tx=560, what="Jos close-up in the tent",
         push=[(80, 100, "linear"), (130, 105, "easeInOutCubic")]),
    dict(id="1.5", f0=130, f1=150, src="B02", in_=20.60, sx=1010, sy=520, tx=540, what="wide in the tent"),
    dict(id="1.6", f0=150, f1=162, src="B02", in_=26.00, sx=1630, sy=450, tx=540, what="kid at the engine"),
    # ---- Scene 2 ---------------------------------------------------------------------------
    dict(id="2.1", f0=167, f1=195, src="B02", in_=61.20, sx=770, sy=430, tx=540, what="Jos at the fence",
         push=[(167, 100, "linear"), (195, 103, "easeOutQuad")]),
    # ---- Scene 9 ---------------------------------------------------------------------------
    dict(id="9.1", f0=1098, f1=1122, src="B02", in_=65.00, sx=960, sy=440, tx=540, what="kid red suit at the fence",
         push=[(1098, 100, "linear"), (1122, 103, "easeOutQuad")]),
    dict(id="9.2", f0=1122, f1=1154, src="B02", in_=B02_TAKE, sx=960, sy=428, tx=540,
         what="loop tail: grey T-shirt take before 1.1"),
]


def shot(id_):
    for s in SHOTS:
        if s["id"] == id_:
            return s
    raise KeyError(id_)


def prep_all(project):
    for s in SHOTS:
        s["in"] = s.pop("in_") if "in_" in s else s["in"]
        fo.make_select(s)
        fo.import_select(project, s)


# ---------------------------------------------------------------------------
def still_layer(b: Batch, s, frame, src_t, parent, name, dx=0.0, scale=None, blend=None, effects=()):
    """A one-frame Video layer showing source time src_t of shot s (a held frame)."""
    rect, k, x0 = fo.frame_rect(s)
    lid = b.nid()
    off = round((s["handle"] + (src_t - s["in"])) * 1000)
    ax = x0 + s.get("sx", s["w"] / 2) * k
    ay = s.get("sy", s["h"] / 2) * k
    b.add({"type": "createFxVideoLayer", "layerId": lid, "name": name, "parentLayerId": parent, "insertIndex": 0,
           "activeRange": rng(frame, frame + 1), "sourceRange": {"start": off, "duration": ms(frame + 1) - ms(frame)},
           "sourceIntrinsicDuration": s["durMs"], "volume": 0.0,
           "transform": xf((ax, ay), (ax + dx, s.get("ty", ay)), scale or 100),
           "source": {"assetId": s["asset"], "fit": "cover", "sourceRect": rect}})
    if blend:
        b.add({"type": "updateLayerField", "layerId": lid, "propertyName": "blendMode", "value": blend})
    for e in effects:
        b.effect(lid, e)
    return lid


RED_ONLY = {"type": "channelMixer", "semanticVersion": 1, "monochrome": False,
            "red": {"red": 1, "green": 0, "blue": 0, "constant": 0},
            "green": {"red": 0, "green": 0, "blue": 0, "constant": 0},
            "blue": {"red": 0, "green": 0, "blue": 0, "constant": 0}}
BLUE_ONLY = {"type": "channelMixer", "semanticVersion": 1, "monochrome": False,
             "red": {"red": 0, "green": 0, "blue": 0, "constant": 0},
             "green": {"red": 0, "green": 0, "blue": 0, "constant": 0},
             "blue": {"red": 0, "green": 0, "blue": 1, "constant": 0}}
SLICES = [(300, 420), (760, 940), (1180, 1240), (1500, 1680)]


def glitch(b: Batch, parent):
    """Frames 162-166: held values, one per frame, nothing interpolated (one-frame layers)."""
    s16, s21 = shot("1.6"), shot("2.1")
    frozen = s16["in"] + (s16["f1"] - s16["f0"] - 1) / 30     # shot 1.6's last frame
    plan = {
        162: (s16, frozen, 18, None, None),
        163: (s16, frozen, 28, [60, -120, 40, -80], None),
        164: (s16, frozen, 36, [-60, 120, -40, 80], 1),
        165: (s21, s21["in"], 20, [30, -60, 20, -40], None),
        166: (s16, frozen, 12, None, None),
    }
    g = b.group("GLITCH 162-167", 0, 1154, parent=parent, index=0)
    for f, (s, t, split, offs, bright_slice) in plan.items():
        still_layer(b, s, f, t, g, f"glitch {f} base")
        if offs:
            for i, ((y0, y1), dx) in enumerate(zip(SLICES, offs)):
                sg = b.group(f"glitch {f} slice {i + 1}", 0, 1154, parent=g, index=0, transform=xf((0, 0), (dx, 0)))
                v = still_layer(b, s, f, t, sg, f"glitch {f} slice {i + 1} picture",
                                effects=([{"type": "brightnessContrast", "brightness": 30, "contrast": 0}]
                                         if bright_slice == i else ()))
                m = b.nid()
                b.add({"type": "createFxShapeLayer", "layerId": m, "name": f"glitch {f} slice {i + 1} band",
                       "parentLayerId": sg, "insertIndex": 0, "activeRange": rng(f, f + 1), "transform": xf(),
                       "shape": {"path": {"commands": [
                           {"type": "moveTo", "x": -200, "y": y0}, {"type": "lineTo", "x": 1280, "y": y0},
                           {"type": "lineTo", "x": 1280, "y": y1}, {"type": "lineTo", "x": -200, "y": y1},
                           {"type": "close"}]},
                           "fills": [{"paint": {"type": "solid", "color": [1, 1, 1, 1]}, "fillRule": "nonZeroWinding",
                                      "blendMode": "normal", "opacity": 1}]}})
                b.add({"type": "setFxLayerMasks", "layerId": v, "masks": [
                    {"id": b.nid(), "mode": "add", "opacity": 1, "inverted": False, "expansion": 0,
                     "feather": [0, 0], "layer": m}]})
        # RGB split: a red-only and a blue-only copy, screened, pushed apart sideways.
        still_layer(b, s, f, t, g, f"glitch {f} red", dx=split / 2, blend="screen", effects=[RED_ONLY])
        still_layer(b, s, f, t, g, f"glitch {f} blue", dx=-split / 2, blend="screen", effects=[BLUE_ONLY])
    return g


def dip_and_card(b: Batch, parent):
    """Shot 1.2 fades to black 72-77 (easeInCubic); black card 77-80; Jos fades up 80-86 (easeOutQuad)."""
    s12, s14 = shot("1.2"), shot("1.4")
    b.keys(s12["layer"], "opacity", [(72, 100, "linear"), (77, 0, "easeInCubic")], s12["f0"])
    b.keys(s14["layer"], "opacity", [(80, 0, "linear"), (86, 100, "easeOutQuad")], s14["f0"])
    card = b.nid()
    b.add({"type": "createFxRectLayer", "layerId": card, "name": "1.3 black card", "parentLayerId": parent,
           "activeRange": rng(72, 86), "transform": xf(),
           "rect": {"size": [1080, 1920], "fillColor": [0, 0, 0, 1]}})
    return card
