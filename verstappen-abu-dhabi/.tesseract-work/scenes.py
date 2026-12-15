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

# Reels the user supplied on 15 Dec (IG1-IG5 in broll/): only stretches with no captions, titles or
# watermark are used. Horizontal and square reels are letterboxed (full width, black bars above and
# below); IG2 (vertical) is cropped from x 210 to drop its F1 bug; IG4 (4:5) from y 110 to drop FOX/Kayo.
#   IG1 DgBrBZUgqPw  Las Vegas GP film (1916x1078, 23.976 fps)
#   IG2 DgnHhKVAjlg  Abu Dhabi: Max waves to the crowd, then breaks down (1080x1920, 50 fps)
#   IG3 DgnPgKytZAl  main reference: Max fan edit (1916x1080, 29.97 fps)
#   IG4 DgCYAkPGfkX  press conference (864x1080, 30 fps)
#   IG5 DgC1bnwK2e5  black-and-white edit (1080x1080, 60 fps)
# Frames: Scene 1 uses timeline frames. Scenes 2-9 sit in groups that start 10 frames late (the 0.5 s
# pause after "or-"), so their frames below are the timeline frame minus 10.
IG2_BOX = (210, 0, 1080, 1550)
IG4_BOX = (0, 110, 864, 1080)

SHOTS = [
    # ---- Scene 1 (Max's own audio) -----------------------------------------------------------
    dict(id="1.1", f0=0, f1=24, src="B02", in_=IN_11, sx=960, sy=428, tx=540, what="kid grey T-shirt"),
    dict(id="1.1b", scene=1, f0=24, f1=29, src="IG3", in_=31.31, letterbox=True, what="kid in his karting helmet"),
    dict(id="1.1c", scene=1, f0=29, f1=35, src="IG3", in_=31.48, letterbox=True, what="karting"),
    dict(id="1.1d", scene=1, f0=35, f1=41, src="IG3", in_=31.78, letterbox=True, what="kart onboard"),
    dict(id="1.1e", scene=1, f0=41, f1=47, src="IG3", in_=31.98, letterbox=True, what="two karts"),
    dict(id="1.1f", scene=1, f0=47, f1=60, src="IG3", in_=0.62, letterbox=True,
         what="champion: Max points to the sky, helmet in hand"),
    # No punch-in any more: the same take carries on at 100 %.
    dict(id="1.2", f0=60, f1=77, src="B02", in_=IN_11 + 24 / 30, sx=960, sy=428, tx=540,
         what="kid grey T-shirt (continues)"),
    dict(id="1.4", f0=80, f1=105, src="B02", in_=17.10, sx=1150, sy=470, tx=560, what="Jos close-up in the tent"),
    dict(id="1.5", f0=105, f1=118, src="B02", in_=20.60, sx=1010, sy=520, tx=540, what="wide in the tent"),
    dict(id="1.4b", scene=1, f0=118, f1=130, src="B02", in_=17.10 + 25 / 30, sx=1150, sy=470, tx=560,
         what="Jos close-up in the tent"),
    dict(id="1.5b", scene=1, f0=130, f1=140, src="B02", in_=20.60 + 13 / 30, sx=1010, sy=520, tx=540,
         what="wide in the tent"),
    dict(id="1.6", f0=140, f1=162, src="B02", in_=25.67, sx=1630, sy=450, tx=540, what="kid at the engine"),
    # ---- Scene 2 -----------------------------------------------------------------------------
    dict(id="2.1", f0=167, f1=188, src="B02", in_=61.20, sx=770, sy=430, tx=540, what="Jos at the fence"),
    dict(id="2.2", f0=188, f1=206, src="B07", in_=3.70, sx=1575, sy=710, tx=540,
         what="truck at night crossing under the lights"),
    dict(id="2.3", f0=206, f1=238, src="B06", in_=3.80, sx=1525, sy=540, tx=540, what="semi towards camera",
         push=[(206, 100, "linear"), (238, 106, "easeInQuad")]),
    # ---- Scene 3 -----------------------------------------------------------------------------
    dict(id="3.1", f0=238, f1=258, src="B08", in_=125.56, sx=600, sy=420, tx=540,
         what="Yas Marina from the air at dusk", push=[(238, 100, "linear"), (258, 103, "easeOutQuad")]),
    dict(id="3.1b", scene=3, f0=258, f1=268, src="IG3", in_=21.77, letterbox=True,
         what="Red Bull down a night straight"),
    dict(id="3.2", f0=268, f1=292, src="B14", in_=642.00, box=(0, 40, 1920, 860), sx=1040, sy=430, broadcast=True,
         what="Max in the cockpit, visor down (parc ferme arrival)"),
    dict(id="3.3", f0=292, f1=307, src="B14", in_=412.10, box=(0, 0, 1920, 925), sx=1150, sy=590, broadcast=True,
         what="RB side-on at speed under the lights"),
    dict(id="3.4", f0=307, f1=371, src="B44", in_=212.30, rate=0.76 / (64 / 30), sx=900, sy=290, tx=540,
         what="HAM hero 2016 podium close-up", place=False),
    # ---- Scene 4 -----------------------------------------------------------------------------
    dict(id="4.0", scene=4, f0=371, f1=385, src="IG1", in_=40.95, letterbox=True, what="start lights"),
    dict(id="4.1", f0=385, f1=394, src="B14", in_=234.30, sx=880, sy=430, broadcast=True,
         what="lone Red Bull on track, wide (lap 16)"),
    dict(id="4.2", f0=394, f1=416, src="B12", in_=57.40, box=(0, 90, 1920, 960), sx=1020, sy=600, broadcast=True,
         what="T-cam on the Red Bull (qualifying: no clean race T-cam)"),
    dict(id="4.3", f0=416, f1=432, src="B12", in_=82.85, box=(0, 90, 1920, 960), sx=920, sy=420, broadcast=True,
         what="Lambiase at the screens (no pit-wall shot in B14)"),
    dict(id="4.3b", scene=4, f0=432, f1=443, src="IG3", in_=27.04, letterbox=True,
         what="black and white: hands to the visor"),
    dict(id="4.4a", scene=4, f0=443, f1=461, src="IG4", in_=13.00, box=IG4_BOX, sx=432, sy=300,
         what="Max at a press conference"),
    dict(id="4.4", f0=461, f1=475, src="B15", in_=62.40, box=(0, 0, 1920, 900), sx=960, sy=195,
         what="Max at the press conference (muted)"),
    dict(id="4.5", f0=475, f1=503, src="B12", in_=227.30, box=(0, 60, 1920, 960), sx=700, sy=600, broadcast=True,
         what="lap 29: Antonelli passes the struggling Red Bull"),
    dict(id="4.6", f0=503, f1=519, src="B12", in_=235.30, box=(0, 250, 1920, 960), sx=1060, sy=680, broadcast=True,
         what="cockpit onboard, slowing (lap 29)"),
    dict(id="4.7", f0=519, f1=542, src="B12", in_=263.00, box=(0, 90, 1920, 960), sx=930, sy=500, broadcast=True,
         what="lap-34 stop onto softs, crew round the car",
         push=[(519, 100, "linear"), (536, 100, "hold"), (542, 112, "easeInQuart")]),
    # ---- Scene 5 cutaway ---------------------------------------------------------------------
    dict(id="T6", scene=5, f0=667, f1=694, src="B20", in_=119.40, sx=1040, sy=230, tx=540, broadcast=True,
         what="Antonelli lifted by his crew, champion", push=[(667, 100, "linear"), (694, 104, "easeOutQuad")]),
    # ---- Scene 7 -----------------------------------------------------------------------------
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
    dict(id="7.8a", f0=885, f1=891, src="B38", in_=12.00, box=(0, 0, 1920, 960), sx=1060, sy=370, broadcast=True,
         what="2020 post-race interview (no line-crossing in B38)"),
    dict(id="7.8b", f0=891, f1=898, src="B40", in_=353.10, box=(0, 0, 1920, 940), sx=1006, sy=800, broadcast=True,
         what="2022 crossing the line, gantry"),
    dict(id="7.8c", f0=898, f1=905, src="B41", in_=398.80, box=(0, 0, 1920, 930), sx=1100, sy=780, broadcast=True,
         what="2023 crossing the line, gantry"),
    dict(id="7.7", f0=862, f1=885, src="B14", in_=617.76, box=(0, 0, 1920, 915), sx=1100, sy=720, broadcast=True,
         what="chequered flag as Max arrives"),
    dict(id="7.8f", f0=905, f1=917, src="B14", in_=651.12, sx=900, sy=400, broadcast=True,
         what="2026 parc ferme: points to the sky, fireworks"),
    dict(id="7.9", f0=917, f1=936, src="B27", in_=270.00, box=(0, 0, 1920, 975), sx=875, sy=548, broadcast=True,
         what="2026 trophy lift", push=[(917, 100, "linear"), (936, 103, "easeOutQuad")]),
    dict(id="7.9b", scene=7, f0=936, f1=954, src="IG5", in_=14.78, letterbox=True,
         what="black and white: waving from the podium"),
    dict(id="7.10", f0=954, f1=968, src="B27", in_=0.40, sx=1250, sy=280, broadcast=True,
         what="Max greeted by Red Bull staff"),
    dict(id="7.10b", scene=7, f0=968, f1=978, src="IG3", in_=14.83, letterbox=True, what="arms up"),
    dict(id="7.10c", scene=7, f0=978, f1=986, src="IG3", in_=28.74, letterbox=True, what="arms out, white sky"),
    dict(id="7.10d", scene=7, f0=986, f1=990, src="IG3", in_=24.61, letterbox=True, what="arms out, dark"),
    dict(id="7.11", f0=990, f1=1012, src="B33", in_=249.80, sx=1350, sy=300, broadcast=True,
         what="2026 podium, trophy raised with the team"),
    # ---- Scene 8 (plain cuts, no stylised transitions) ---------------------------------------
    dict(id="8.1", f0=1012, f1=1030, src="B30", in_=54.40, box=(432, 250, 1488, 830), sx=940, sy=520,
         what="post-race interview close-up"),
    dict(id="8.2", f0=1030, f1=1046, src="IG2", in_=4.88, box=IG2_BOX, what="Abu Dhabi: waves to the crowd"),
    dict(id="8.3", f0=1046, f1=1063, src="IG2", in_=7.62, box=IG2_BOX, what="Abu Dhabi: hands over his face"),
    dict(id="8.4", f0=1063, f1=1081, src="IG2", in_=8.42, box=IG2_BOX, what="Abu Dhabi: hands over his face, fireworks"),
    dict(id="8.5", f0=1081, f1=1098, src="IG2", in_=10.55, box=IG2_BOX, what="Abu Dhabi: hand to his mouth"),
    # ---- Scene 9 -----------------------------------------------------------------------------
    dict(id="9.1", f0=1098, f1=1122, src="B02", in_=65.00, sx=960, sy=440, tx=540, what="kid red suit at the fence",
         push=[(1098, 100, "linear"), (1122, 103, "easeOutQuad")]),
    dict(id="9.2", f0=1122, f1=1154, src="B02", in_=B02_TAKE, sx=960, sy=428, tx=540,
         what="loop tail: grey T-shirt take before 1.1"),
]

# Transitions in the main reference's style (DgnPgKytZAl): white flashes, overexposed burn frames,
# orange light leaks and motion-blur whips. (kind, scene, frame, outgoing shot, incoming shot)
TRANSITIONS = [
    ("whip", 1, 24, "1.1", "1.1b"), ("flash", 1, 47), ("burn", 1, 118),
    ("whip", 2, 188, "2.1", "2.2"), ("leak", 2, 206),
    ("flash", 3, 238), ("whip", 3, 258, "3.1", "3.1b"),
    ("flash", 4, 371), ("burn", 4, 432), ("whip", 4, 443, "4.3b", "4.4a"), ("leak", 4, 475), ("burn", 4, 503),
    ("flash", 7, 917), ("leak", 7, 936), ("burn", 7, 968),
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


def freeze(b: Batch, parent, f0=167, f1=177):
    """The 0.5 s pause after "or-": shot 1.6's last frame held in black and white, silent."""
    s16 = shot("1.6")
    frozen = s16["in"] + (s16["f1"] - s16["f0"] - 1) / 30
    g = b.group(f"FREEZE {f0}-{f1} (pause after 'or-')", 0, 1164, parent=parent, index=0)
    for f in range(f0, f1):
        still_layer(b, s16, f, frozen, g, f"freeze {f}",
                    effects=[{"type": "hueSaturation", "hue": 0, "saturation": -100, "lightness": 0},
                             {"type": "brightnessContrast", "brightness": -12, "contrast": 25}])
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
