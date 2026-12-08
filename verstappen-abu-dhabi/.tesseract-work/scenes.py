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
    dict(id="2.2", f0=195, f1=216, src="B07", in_=3.70, sx=1575, sy=710, tx=540,
         what="truck at night crossing under the lights"),
    dict(id="2.3", f0=216, f1=238, src="B06", in_=3.80, sx=1525, sy=540, tx=540, what="semi towards camera",
         push=[(216, 100, "linear"), (238, 106, "easeInQuad")]),
    dict(id="3.1", f0=238, f1=271, src="B08", in_=125.56, sx=600, sy=420, tx=540,
         what="Yas Marina from the air at dusk", push=[(238, 100, "linear"), (271, 104, "easeInOutQuad")]),
    dict(id="3.2", f0=271, f1=292, src="B14", in_=642.00, box=(0, 40, 1920, 860), sx=1040, sy=430, broadcast=True,
         what="Max in the cockpit, visor down (parc ferme arrival)"),
    dict(id="3.3", f0=292, f1=307, src="B14", in_=412.10, box=(0, 0, 1920, 925), sx=1150, sy=590, broadcast=True,
         what="RB side-on at speed under the lights"),
    # ---- Scene 3: HAM_COLLAGE hero (placed by ham.build_ham, not as a plain shot) -----------
    # B46 (2019) has no helmet-off close-up; B44 212.28-213.08 (2016 podium) is the only real one.
    # 0.76 s of it fills 64 frames at 0.356x with optical-flow frame blending.
    dict(id="3.4", f0=307, f1=371, src="B44", in_=212.30, rate=0.76 / (64 / 30), sx=900, sy=290, tx=540,
         what="HAM hero 2016 podium close-up", place=False),
    # ---- Scene 4 ---------------------------------------------------------------------------
    # B12 is a YouTube recap: the box drops its top strip, subtitles and the position ladder.
    dict(id="4.1", f0=371, f1=394, src="B14", in_=233.90, sx=880, sy=430, broadcast=True,
         what="lone Red Bull on track, wide (lap 16)"),
    dict(id="4.2", f0=394, f1=416, src="B12", in_=57.40, box=(0, 90, 1920, 960), sx=1020, sy=600, broadcast=True,
         what="T-cam on the Red Bull (qualifying: no clean race T-cam)"),
    dict(id="4.3", f0=416, f1=447, src="B12", in_=82.85, box=(0, 90, 1920, 960), sx=920, sy=420, broadcast=True,
         what="Lambiase at the screens (no pit-wall shot in B14)",
         push=[(416, 100, "linear"), (447, 103, "easeInOutQuad")]),
    dict(id="4.4", f0=447, f1=475, src="B15", in_=62.40, box=(0, 0, 1920, 900), sx=960, sy=195,
         what="Max at the press conference (muted)"),
    # B13's every frame carries burned-in titles across the picture; B12 has the lap-29 pass instead.
    dict(id="4.5", f0=475, f1=503, src="B12", in_=227.30, box=(0, 60, 1920, 960), sx=700, sy=600, broadcast=True,
         what="lap 29: Antonelli passes the struggling Red Bull"),
    dict(id="4.6", f0=503, f1=519, src="B12", in_=235.30, box=(0, 250, 1920, 960), sx=1060, sy=680, broadcast=True,
         what="cockpit onboard, slowing (lap 29)"),
    dict(id="4.7", f0=519, f1=542, src="B12", in_=263.00, box=(0, 90, 1920, 960), sx=930, sy=500, broadcast=True,
         what="lap-34 stop onto softs, crew round the car",
         push=[(519, 100, "linear"), (536, 100, "hold"), (542, 112, "easeInQuart")]),
    # ---- Scene 5 cutaway ---------------------------------------------------------------------
    # T6: B19 turned out to be a still photo in an explainer; B20 has Antonelli lifted by his crew (2026).
    dict(id="T6", scene=5, f0=667, f1=694, src="B20", in_=119.40, sx=1040, sy=230, tx=540, broadcast=True,
         what="Antonelli lifted by his crew, champion", push=[(667, 100, "linear"), (694, 104, "easeOutQuad")]),
    # ---- Scene 7 ---------------------------------------------------------------------------
    # The vertical Shorts carry burned-in titles; "box" crops to the clean picture only.
    dict(id="7.1", f0=796, f1=800, src="B21", in_=2.50, box=(0, 340, 608, 1080), sx=200, sy=530, broadcast=True,
         what="grandstand: closing on the McLaren"),
    dict(id="7.2", f0=800, f1=804, src="B17", in_=4.87, box=(0, 372, 608, 706), sx=330, sy=450, broadcast=True,
         what="onboard, McLaren ahead"),
    dict(id="7.3", f0=804, f1=809, src="B21", in_=4.00, box=(0, 340, 608, 1080), sx=372, sy=700, broadcast=True,
         what="side by side under the Lenovo boards"),
    dict(id="7.4", f0=809, f1=815, src="B17", in_=5.20, box=(0, 372, 608, 706), sx=304, sy=540, broadcast=True,
         what="onboard, pulling out to pass"),
    dict(id="7.5", f0=815, f1=851, src="B14", in_=580.44, box=(0, 0, 1920, 925), sx=810, sy=420, tx=540,
         broadcast=True, what="THE PASS: Turn 9, lap 57, alongside and through"),
    dict(id="7.6", f0=851, f1=862, src="B17", in_=7.50, box=(0, 372, 608, 706), sx=304, sy=540, broadcast=True,
         what="onboard after the pass, empty track"),
    # 7.8: past Abu Dhabi wins. 2021 and 2025 have no source (B42 not supplied; B39 is the 2023 feed again),
    # so the run is 2020 / 2022 / 2023 / 2026. Boxes crop the broadcast name tags and the interview credit.
    dict(id="7.8a", f0=885, f1=891, src="B38", in_=12.00, box=(0, 0, 1920, 960), sx=1060, sy=370, broadcast=True,
         what="2020 post-race interview (no line-crossing in B38)"),
    dict(id="7.8b", f0=891, f1=898, src="B40", in_=353.10, box=(0, 0, 1920, 940), sx=1006, sy=800, broadcast=True,
         what="2022 crossing the line, gantry"),
    dict(id="7.8c", f0=898, f1=905, src="B41", in_=398.80, box=(0, 0, 1920, 930), sx=1100, sy=780, broadcast=True,
         what="2023 crossing the line, gantry"),
    dict(id="7.7", f0=862, f1=885, src="B14", in_=617.76, box=(0, 0, 1920, 915), sx=1100, sy=720, broadcast=True,
         what="chequered flag as Max arrives: framed on his car, like the 2022/2023 gantry shots after it"),
    dict(id="7.8f", f0=905, f1=917, src="B14", in_=651.12, sx=900, sy=400, broadcast=True,
         what="2026 parc ferme: points to the sky, fireworks"),
    dict(id="7.9", f0=917, f1=954, src="B27", in_=270.00, box=(0, 0, 1920, 975), sx=875, sy=548, broadcast=True,
         what="2026 trophy lift", push=[(917, 100, "linear"), (954, 104, "easeOutQuad")]),
    dict(id="7.10", f0=954, f1=990, src="B27", in_=0.40, sx=1250, sy=280, broadcast=True,
         what="Max greeted by Red Bull staff (B28/B26 are a meme edit and a still)"),
    dict(id="7.11", f0=990, f1=1012, src="B33", in_=249.80, sx=1350, sy=300, broadcast=True,
         what="2026 podium, trophy raised with the team (B26 cockpit clip not usable)"),
    # ---- Scene 8 (grade only) ----------------------------------------------------------------
    dict(id="8.1", f0=1012, f1=1058, src="B30", in_=54.40, box=(432, 250, 1488, 830), sx=940, sy=520,
         what="post-race interview close-up (box inside the broadcast frame)"),
    dict(id="8.2", f0=1058, f1=1098, src="B31", in_=87.70, box=(1072, 300, 1820, 730), sx=1420, sy=400,
         what="press conference, emotional (PiP box, low resolution)"),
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
    ay = rect["y"] + s.get("sy", s["h"] / 2) * k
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
                                effects=([{"type": "brightnessContrast", "brightness": 75, "contrast": 0}]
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
