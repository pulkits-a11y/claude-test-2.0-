"""Write index.html and compositions/*.html from scripts/edl.py.

    python3 -I scripts/build.py

The generated files are ordinary HyperFrames compositions: every clip, caption group and graphic
is written in the HTML with its own id, so Studio edits them directly. Re-running this script
rewrites them from the EDL (edit the EDL, or edit the HTML and stop using the script).
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import edl  # noqa: E402

ROOT = os.path.dirname(HERE)
COMP = os.path.join(ROOT, "compositions")
os.makedirs(COMP, exist_ok=True)
FPS = edl.FPS
DUR = edl.DUR_F / FPS


def ts(f):
    """frame -> seconds, rounded down to the microsecond so the frame itself is inside the clip"""
    return f"{math.floor(f / FPS * 1e6) / 1e6:.6f}"


def tsec(f):
    return math.floor(f / FPS * 1e6) / 1e6


RED = "#d20002"  # the reel's keyword red
DEEP = "#820001"  # its caption box
NAMERED = "#da080a"  # its name-card red
PINK = "#f69ca1"
YELLOW = "#fee103"
GREY = "#e7e7e7"

FONTS = """
@font-face { font-family: "PA Sans"; src: url("assets/fonts/FreeSansBold-latin.woff2") format("woff2"); font-weight: 700; font-style: normal; }
@font-face { font-family: "PA Serif"; src: url("assets/fonts/LiberationSerif-Bold-latin.woff2") format("woff2"); font-weight: 700; font-style: normal; }
@font-face { font-family: "PA Serif"; src: url("assets/fonts/LiberationSerif-Italic-latin.woff2") format("woff2"); font-weight: 400; font-style: italic; }
@font-face { font-family: "PA Display"; src: url("assets/fonts/InstrumentSerif-Regular.woff2") format("woff2"); font-weight: 400; font-style: normal; }
@font-face { font-family: "PA Display"; src: url("assets/fonts/InstrumentSerif-Italic.woff2") format("woff2"); font-weight: 400; font-style: italic; }
"""

# media treatments (the canonical data-color-grading payload, see media-use/references/media-treatments.md)
# (g2, g3 and l1 are baked black and white in prep.py: the shader desaturates after it splits channels)
CA = {"adjust": {"contrast": 0.08}, "effects": {"chromaticAberration": 0.4, "chromaticAngle": 0}}
GLITCH = {"effects": {"digitalGlitch": 0.85, "digitalGlitchColorSplit": 0.7, "digitalGlitchLineTear": 0.7,
                      "digitalGlitchPixelate": 0.2, "digitalGlitchBlockAmount": 0.6,
                      "digitalGlitchBlockDisplacement": 0.55, "digitalGlitchBlockOpacity": 0, "digitalGlitchSpeed": 0.6}}
TREAT = {"l1": CA}
# bright daylight shots under the white captions, pulled down toward the reel's darker footage so the words read
DIM = {"adjust": {"exposure": -0.35, "highlights": -0.5, "whites": -0.3}}
for _v in ("c6", "d1", "e2", "e4", "h2", "h3", "h4", "h5", "h6"):
    TREAT[_v] = DIM
# the captions' soft shadow: invisible on dark footage, it keeps the white words off bright skies, sand and spray
CAP_SH = "0 0 22px rgba(0,0,0,0.38), 0 1px 3px rgba(0,0,0,0.3)"

SHOT = {s["id"]: s for s in edl.SHOTS}


def scene_doc(sid, css, body, js):
    return f"""<template>
  <style>
{FONTS}
    #root {{ position: absolute; inset: 0; overflow: hidden; background: #000; }}
    #root video.full {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; object-fit: cover; }}
{css}
  </style>
  <div id="root" data-composition-id="{sid}" data-width="1920" data-height="1080">
{body}
  </div>
  <script>
    window.__timelines = window.__timelines || {{}};
    const tl = gsap.timeline({{ paused: true }});
{js}
    window.__timelines["{sid}"] = tl;
  </script>
</template>
"""


def video(sid, vid, cls="full", style="", z=1, media_start=0.0, f0=None, f1=None, extra=""):
    s = SHOT[vid]
    a, b = (s["f0"] if f0 is None else f0), (s["f1"] if f1 is None else f1)
    s0 = edl.SCENES[sid][0]
    grade = TREAT.get(vid)
    g = f" data-color-grading='{json.dumps(grade)}'" if grade else ""
    ms = f' data-media-start="{media_start:.6f}"' if media_start else ""
    st = f' style="z-index:{z};{style}"'
    return (f'    <video id="{sid}-{vid}{extra}" class="clip {cls}" src="assets/clips/{vid}.mp4" muted playsinline'
            f' data-start="{ts(a - s0)}" data-duration="{ts(b - a)}" data-hf-media-start-basis="local"{ms} data-track-index="{z}"{g}{st}></video>')


def rel(sid, f):
    return tsec(f - edl.SCENES[sid][0])


def fx_layers(sid, inv=(), vig=(), warm=(), blur=(), blur_target=None, inv_spans=()):
    """The reel's frame-level events inside one scene, so they blend with its own pictures:
    inv  - frames shown inverted (a white layer in difference mode over everything in the scene)
    vig  - frames darkened at the edges;  warm - frames tinted amber (multiply)
    blur - (frame, px) the scene's content defocused on that frame (blur_target: its wrapper)"""
    body, js = [], []
    if vig:
        body.append(f'    <div id="{sid}-vig" class="fxl" style="z-index:60;background:radial-gradient(ellipse at center, rgba(0,0,0,0) 28%, rgba(0,0,0,0.88) 100%)"></div>')
    if warm:
        body.append(f'    <div id="{sid}-warm" class="fxl" style="z-index:61;background:#ffc861;mix-blend-mode:multiply"></div>')
    if inv or inv_spans:
        body.append(f'    <div id="{sid}-inv" class="fxl" style="z-index:62;background:#fff;mix-blend-mode:difference"></div>')
    for a, b in inv_spans:
        js.append(f'    tl.set("#{sid}-inv", {{ opacity: 1 }}, {rel(sid, a)});')
        js.append(f'    tl.set("#{sid}-inv", {{ opacity: 0 }}, {rel(sid, b)});')
    for name, frames in (("vig", vig), ("warm", warm), ("inv", inv)):
        for f in frames:
            js.append(f'    tl.set("#{sid}-{name}", {{ opacity: 1 }}, {rel(sid, f)});')
            js.append(f'    tl.set("#{sid}-{name}", {{ opacity: 0 }}, {rel(sid, f + 1)});')
    for f, px in blur:
        js.append(f'    tl.set("{blur_target}", {{ filter: "blur({px}px)" }}, {rel(sid, f)});')
        js.append(f'    tl.set("{blur_target}", {{ filter: "blur(0px)" }}, {rel(sid, f + 1)});')
    css = "    .fxl { position: absolute; inset: 0; opacity: 0; pointer-events: none; }\n"
    return css, body, js


scenes = {}

# ------------------------------------------------------------------------------------------- sA1..sA3
scenes["sA1"] = scene_doc("sA1", "", "\n".join(video("sA1", v) for v in ("a1", "a2", "a3")), "")

# name card: white page, the clip in a window sliding in from the right, the name flickering in
sid = "sA2"
body = ['    <div id="sA2-namewin">',
        f'      <video id="sA2-a4" class="clip" src="assets/clips/a4.mp4" muted playsinline data-start="0" data-duration="{ts(26)}" data-hf-media-start-basis="local" data-track-index="2"></video>',
        '    </div>',
        '    <div id="sA2-name"><div id="sA2-n1" class="nm">Mark</div><div id="sA2-n2" class="nm">Zuckerberg</div></div>']
css = f"""
    #root {{ background: #fff; }}
    #sA2-namewin {{ position: absolute; left: 470px; top: 258px; width: 614px; height: 560px; overflow: hidden; box-shadow: 0 18px 40px rgba(0,0,0,0.18); }}
    #sA2-namewin video {{ position: absolute; inset: 0; width: 614px; height: 560px; }}
    #sA2-name {{ position: absolute; left: 1150px; top: 430px; font: 700 98px/0.92 "PA Sans"; letter-spacing: -0.01em; color: {NAMERED}; }}
    .nm {{ opacity: 0; }}
"""
js = []
# slide in (2 blurred frames), then drift left and settle (the reel: +363 px -> 0 in 0.7 s)
js.append(f'    tl.fromTo("#sA2-namewin", {{ x: 760, filter: "blur(14px)" }}, {{ x: 330, filter: "blur(5px)", duration: {1/FPS:.6f}, ease: "none" }}, 0);')
js.append(f'    tl.to("#sA2-namewin", {{ x: 0, filter: "blur(0px)", duration: {tsec(22):.6f}, ease: "power3.out" }}, {rel(sid, 19)});')
# flicker in: on/off on alternate frames, three times, then hold (the reel's "Katsuhiro Otomo")
for el, f0 in (("#sA2-n1", 20), ("#sA2-n2", 22)):
    js.append(f'    tl.set("{el}", {{ opacity: 0.55, filter: "blur(3px)" }}, {rel(sid, f0)});')
    for k, on in enumerate((0, 1, 0, 1, 0, 1)):
        js.append(f'    tl.set("{el}", {{ opacity: {on}, filter: "blur(0px)" }}, {rel(sid, f0 + 1 + k)});')
scenes[sid] = scene_doc(sid, css, "\n".join(body), "\n".join(js))

# the WSJ card's line, highlighted: a yellow marker sweeps left to right, the words set black on it
sid = "sA3"
body = [video(sid, v) for v in ("a5", "a6", "a7", "a8", "a9")]
from PIL import ImageFont as _IF  # noqa: E402
_hlw = _IF.truetype("/usr/share/fonts/truetype/freefont/FreeSansBold.ttf", 92).getlength("Facebook Buys Oculus for $2 Billion")
_hlw = int(_hlw - 0.012 * 92 * 35 + 56)
body.append(f'    <div id="sA3-hl" class="clip" data-start="{ts(50 - 44)}" data-duration="{ts(78 - 50)}" data-track-index="5">'
            '<div id="sA3-hlbar"><div id="sA3-hltext">Facebook Buys Oculus for $2 Billion</div></div></div>')
css = f"""
    #sA3-hl {{ position: absolute; left: 150px; top: 690px; width: {_hlw}px; height: 150px; z-index: 5; }}
    #sA3-hlbar {{ position: absolute; inset: 0; background: {YELLOW}; clip-path: inset(0 100% 0 0); }}
    #sA3-hltext {{ position: absolute; left: 28px; top: 22px; font: 700 92px/1 "PA Sans"; letter-spacing: -0.012em; color: #111; white-space: nowrap; }}
"""
js = [f'    tl.fromTo("#sA3-hlbar", {{ clipPath: "inset(0 100% 0 0)" }}, {{ clipPath: "inset(0 0% 0 0)", duration: {tsec(11):.6f}, ease: "power1.inOut" }}, {rel(sid, 53)});']
c2, b2, j2 = fx_layers(sid, inv=(81, 83, 85))
scenes[sid] = scene_doc(sid, css + c2, "\n".join(body + b2), "\n".join(js + j2))

# ------------------------------------------------------------------------------------------- sB1, sB2
sid = "sB1"
body = [video(sid, "b1"),
        '    <div id="sB1-pip">',
        f'      <video id="sB1-b2" class="clip" src="assets/clips/b2.mp4" muted playsinline data-start="0" data-duration="{ts(24)}" data-hf-media-start-basis="local" data-track-index="3"></video>',
        '    </div>']
css = """
    #sB1-pip { position: absolute; left: 460px; top: 196px; width: 1000px; height: 562px; z-index: 3; box-shadow: 0 22px 60px rgba(0,0,0,0.45); }
    #sB1-pip video { position: absolute; inset: 0; width: 1000px; height: 562px; }
"""
scenes[sid] = scene_doc(sid, css, "\n".join(body), "")
sid = "sB2"
scenes[sid] = scene_doc(sid, "", video(sid, "b3"),
                        f'    tl.fromTo("#sB2-b3", {{ scale: 1.0 }}, {{ scale: 1.07, duration: {tsec(41):.6f}, ease: "none" }}, 0);')

# ------------------------------------------------------------------------------------------- sC .. sE (footage)
for sid, ids in (("sC", ("c1", "c2", "c3", "c4", "c5", "c6")), ("sD", ("d1", "d2")), ("sE", ("e1", "e2", "e3", "e4", "e5"))):
    body = [video(sid, v) for v in ids]
    js = []
    if sid == "sD":  # a slow push into the TIME cover's beach
        js.append(f'    tl.fromTo("#sD-d2", {{ scale: 1.0 }}, {{ scale: 1.06, duration: {tsec(26):.6f}, ease: "none" }}, {rel(sid, 356)});')
    scenes[sid] = scene_doc(sid, "", "\n".join(body), "\n".join(js))

# ------------------------------------------------------------------------------------------- sF timeline
sid = "sF"
css = f"""
    #root {{ background: {GREY}; }}
    #sF-cam {{ position: absolute; inset: 0; transform-origin: 50% 50%; }}
    .tl-line {{ position: absolute; left: -200px; width: 2600px; top: 560px; height: 4px; background: #2b2b2b; }}
    .tl-tick {{ position: absolute; top: 551px; width: 4px; height: 22px; background: #2b2b2b; }}
    .tl-dot {{ position: absolute; top: 551px; width: 22px; height: 22px; margin-left: -11px; border-radius: 50%; background: {YELLOW}; }}
    .pol {{ position: absolute; top: 236px; width: 392px; height: 290px; background: #fafafa; box-shadow: 0 10px 26px rgba(0,0,0,0.22); }}
    .pol video {{ position: absolute; left: 16px; top: 16px; width: 360px; height: 252px; }}
    .yr {{ position: absolute; top: 588px; width: 392px; text-align: left; font: 700 78px/1 "PA Serif"; color: #2f2f2f; letter-spacing: -0.01em; text-shadow: 0 2px 3px rgba(0,0,0,0.18); }}
    .yr span {{ display: inline-block; }}
    .box {{ position: absolute; top: 690px; width: 300px; height: 86px; background: {YELLOW}; }}
    .lab {{ position: absolute; left: 26px; top: 16px; font: italic 400 50px/1 "PA Serif"; color: #2a2a2a; white-space: nowrap; }}
    .lab span {{ opacity: 0; }}
"""
# entry 1 (2014, Oculus) on the left; entry 2 (2017, Anduril) typed in on the right
X1, X2 = 300, 980
lab2 = "".join(f'<span id="sF-l{k}">{c}</span>' for k, c in enumerate("Anduril"))
yr2 = "".join(f'<span id="sF-y{k}" style="opacity:0">{c}</span>' for k, c in enumerate("2017"))
body = [
    '    <div id="sF-cam">',
    '      <div class="tl-line"></div>',
] + [f'      <div class="tl-tick" style="left:{x}px"></div>' for x in range(X1 + 150, X2 + 900, 110)] + [
    f'      <div class="tl-dot" style="left:{X1 + 40}px"></div>',
    f'      <div class="tl-dot" style="left:{X2 + 40}px"></div>',
    f'      <div class="pol" style="left:{X1}px">',
    f'        <video id="sF-f1" class="clip" src="assets/clips/f1.mp4" muted playsinline data-start="0" data-duration="{ts(49)}" data-hf-media-start-basis="local" data-track-index="2"></video>',
    '      </div>',
    f'      <div id="sF-pol2" class="pol" style="left:{X2}px">',
    f'        <video id="sF-f2" class="clip" src="assets/clips/f2.mp4" muted playsinline data-start="0" data-duration="{ts(49)}" data-hf-media-start-basis="local" data-track-index="3"></video>',
    '      </div>',
    f'      <div class="yr" style="left:{X1}px">2014</div>',
    f'      <div class="yr" style="left:{X2}px">{yr2}</div>',
    f'      <div class="box" style="left:{X1}px"><div class="lab"><span style="opacity:1">Oculus</span></div></div>',
    f'      <div class="box" style="left:{X2}px"><div class="lab">{lab2}</div></div>',
    '    </div>',
]
js = [f'    tl.fromTo("#sF-cam", {{ x: 0, scale: 1.0 }}, {{ x: -170, scale: 1.045, duration: {tsec(49):.6f}, ease: "none" }}, 0);',
      f'    tl.fromTo("#sF-pol2", {{ opacity: 0 }}, {{ opacity: 1, duration: {tsec(9):.6f}, ease: "power1.out" }}, 0);']
for k, f in enumerate((515, 517, 519, 521)):  # "2017", one digit a voice-beat, each blurring in
    js.append(f'    tl.fromTo("#sF-y{k}", {{ opacity: 0.6, filter: "blur(6px)", y: 8 }}, {{ opacity: 1, filter: "blur(0px)", y: 0, duration: {tsec(3):.6f}, ease: "power2.out" }}, {rel(sid, f)});')
for k, f in enumerate((530, 532, 534, 536, 538, 540, 542)):  # "Anduril", typed letter by letter
    js.append(f'    tl.set("#sF-l{k}", {{ opacity: 1 }}, {rel(sid, f)});')
# out: defocused + darkened edges + inverted, sharp, inverted, sharp, cut (the reel, 39.94-40.14 s)
c2, b2, j2 = fx_layers(sid, inv=(546, 548, 550), vig=(546, 548), blur=((546, 9), (547, 5), (548, 9)), blur_target="#sF-cam")
scenes[sid] = scene_doc(sid, css + c2, "\n".join(body + b2), "\n".join(js + j2))

# ------------------------------------------------------------------------------------------- sG forge
sid = "sG"
body = [video(sid, v) for v in ("g1", "g2", "g3", "g4", "g5")]
# "broken": three frames of the same shot, torn by a digital glitch (a treatment on its own clip)
g3 = SHOT["g3"]
TREAT["g3"] = GLITCH  # only for the torn copy
body.append(video(sid, "g3", z=2, f0=610, f1=614, media_start=tsec(610 - g3["f0"]), extra="x"))
del TREAT["g3"]
body.append(f'    <div id="sG-title" class="clip" data-start="{ts(575 - 552)}" data-duration="{ts(597 - 575)}" data-track-index="5" style="position:absolute;left:0;right:0;top:470px;z-index:5;text-align:center;font:400 168px/1 \'PA Display\';color:#fff;letter-spacing:0.005em;white-space:nowrap">'
            '<span id="sG-t1" class="tw">Lord</span> <span id="sG-t2" class="tw">of</span> <span id="sG-t3" class="tw">the</span> <span id="sG-t4" class="tw">Rings</span></div>')
css = """
    #sG-title { text-shadow: 0 0 18px rgba(255,255,255,0.45), 0 0 46px rgba(255,255,255,0.25); }
    .tw { display: inline-block; opacity: 0; }
"""
js = []
for el, f in (("#sG-t1", 575), ("#sG-t2", 582), ("#sG-t3", 585), ("#sG-t4", 588)):
    js.append(f'    tl.fromTo("{el}", {{ opacity: 0.5, filter: "blur(8px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: {tsec(5):.6f}, ease: "power2.out" }}, {rel(sid, f)});')
scenes[sid] = scene_doc(sid, css, "\n".join(body), "\n".join(js))

# ------------------------------------------------------------------------------------------- sH products
sid = "sH"
body = [video(sid, v) for v in ("h1", "h2", "h3", "h4", "h5", "h6", "h7", "h8", "h9", "h10", "h11", "h12", "h13")]
js = [f'    tl.fromTo("#sH-h12", {{ scale: 1.0 }}, {{ scale: 1.08, duration: {tsec(21):.6f}, ease: "power1.out" }}, {rel(sid, 848)});']
c2, b2, j2 = fx_layers(sid, inv_spans=((848, 869),))
scenes[sid] = scene_doc(sid, c2, "\n".join(body + b2), "\n".join(js + j2))

# ------------------------------------------------------------------------------------------- sI
sid = "sI"
# "hated" lands on the protesters' white sign: the shot plays as a negative (one plain frame flickered in,
# like the reel's invert strobes), so the white word sits on a dark sign
c2, b2, j2 = fx_layers(sid, inv=(930,), inv_spans=((932, 941),))
scenes[sid] = scene_doc(sid, c2, "\n".join([video(sid, v) for v in ("i1", "i2", "i3")] + b2), "\n".join(j2))

# ------------------------------------------------------------------------------------------- sJ1, sJ2 poster wall
scenes["sJ1"] = scene_doc("sJ1", "", "\n".join(video("sJ1", v) for v in ("j1", "j2")), "")
sid = "sJ2"
css = """
    #sJ2-wall { position: absolute; inset: 0; background: #e9dcc1 url("assets/tex/paper.jpg") center / cover; }
    #sJ2-grunge { position: absolute; inset: 0; background: url("assets/tex/grunge2.jpg") center / cover; mix-blend-mode: multiply; opacity: 0.22; }
    #sJ2-tint { position: absolute; inset: 0; background: #f2dfb6; mix-blend-mode: multiply; }
    .wc { position: absolute; padding: 12px; background: #f6f1e6; box-shadow: 0 8px 20px rgba(0,0,0,0.28); }
    .wc video { display: block; width: 330px; height: 220px; }
    #sJ2-poster { position: absolute; left: 686px; top: 92px; width: 548px; padding: 14px 14px 0; background: #f7f3ea; box-shadow: 0 24px 60px rgba(0,0,0,0.45); }
    #sJ2-poster video { position: absolute; left: 14px; top: 14px; width: 520px; height: 740px; }
    #sJ2-pframe { position: relative; width: 520px; height: 740px; background: #000; }
    #sJ2-plab { position: relative; height: 96px; }
    .pl { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; font: 700 38px/1 "PA Sans"; letter-spacing: 0.04em; color: #111; white-space: nowrap; opacity: 0; }
"""
cards = [("jw1", 70, 90, -6), ("jw2", 120, 420, 4), ("jw3", 60, 760, -3), ("jw4", 1430, 80, 5), ("jw5", 1470, 420, -4), ("jw6", 1400, 760, 3)]
body = ['    <div id="sJ2-fxw" style="position:absolute;inset:0">', '    <div id="sJ2-wall"></div>', '    <div id="sJ2-tint"></div>']
for vid, x, y, r in cards:
    body.append(f'    <div class="wc" style="left:{x}px;top:{y}px;transform:rotate({r}deg)">' + video(sid, vid, cls="", z=3).strip() + '</div>')
body.append('    <div id="sJ2-poster"><div id="sJ2-pframe"></div><div id="sJ2-plab">'
            '<div id="sJ2-pl1" class="pl">LOCKHEED MARTIN</div><div id="sJ2-pl2" class="pl">BOEING</div><div id="sJ2-pl3" class="pl">NORTHROP GRUMMAN</div></div>')
for vid in ("jp1", "jp2", "jp3"):
    body.append("      " + video(sid, vid, cls="", z=4).strip())
body.append('    </div>')
body.append('    <div id="sJ2-grunge"></div>')
body.append('    </div>')
js = []
for k, f in enumerate((1025, 1042, 1063), start=1):
    js.append(f'    tl.set(".pl", {{ opacity: 0 }}, {rel(sid, f)});')
    js.append(f'    tl.set("#sJ2-pl{k}", {{ opacity: 1 }}, {rel(sid, f)});')
    ir = "" if k == 1 else ", immediateRender: false"
    js.append(f'    tl.fromTo("#sJ2-poster", {{ scale: 1.07, rotation: {[-3.5, 2.5, -2.5][k-1]} }}, {{ scale: 1.0, rotation: {[-1.5, 1.0, -1.0][k-1]}, duration: {tsec(4):.6f}, ease: "power3.out"{ir} }}, {rel(sid, f)});')
js.append(f'    tl.fromTo("#sJ2-wall", {{ scale: 1.0 }}, {{ scale: 1.05, duration: {tsec(75):.6f}, ease: "none" }}, 0);')
# out: inverted + defocused, amber + defocused, inverted + defocused, amber + defocused (the reel, 28.53-28.66 s)
c2, b2, j2 = fx_layers(sid, inv=(1096, 1098), warm=(1097, 1099), blur=((1096, 10), (1097, 7), (1098, 10), (1099, 6)), blur_target="#sJ2-fxw")
scenes[sid] = scene_doc(sid, css + c2, "\n".join(body + b2), "\n".join(js + j2))

# ------------------------------------------------------------------------------------------- sK
sid = "sK"
c2, b2, j2 = fx_layers(sid, inv=(1100,))
scenes[sid] = scene_doc(sid, c2, "\n".join([video(sid, v) for v in ("k1", "k2")] + b2),
                        "\n".join([f'    tl.fromTo("#sK-k2", {{ scale: 1.0 }}, {{ scale: 1.05, duration: {tsec(48):.6f}, ease: "power1.out" }}, {rel(sid, 1133)});'] + j2))

# ------------------------------------------------------------------------------------------- sL Thiel, the title card
sid = "sL"
css = f"""
    #sL-script {{ position: absolute; left: 300px; top: 560px; z-index: 5; color: #fff; font-family: "PA Display"; font-style: italic; text-shadow: 0 2px 14px rgba(0,0,0,0.45); }}
    #sL-s1 {{ font-size: 78px; line-height: 1; margin-left: 120px; }}
    #sL-s2 {{ font-size: 170px; line-height: 0.9; }}
    #sL-card {{ position: absolute; inset: 0; background: #050505; z-index: 6; }}
    #sL-glyph {{ position: absolute; left: 0; right: 0; top: -80px; text-align: center; font: 700 1150px/1 "PA Sans"; color: #2a2a2a; }}
    #sL-ff {{ position: absolute; left: 0; right: 0; top: 330px; text-align: center; font: 700 232px/0.86 "PA Sans"; letter-spacing: -0.02em; color: #c4060c;
             -webkit-mask-image: url("assets/tex/grunge.jpg"); mask-image: url("assets/tex/grunge.jpg"); -webkit-mask-size: cover; mask-size: cover; mask-mode: luminance; }}
"""
body = [video(sid, "l1"), video(sid, "l2"),
        f'    <div id="sL-script" class="clip" data-start="0" data-duration="{ts(1201 - 1181)}" data-track-index="5"><div id="sL-s1">Peter</div><div id="sL-s2">Thiel</div></div>',
        f'    <div id="sL-card" class="clip" data-start="{ts(1201 - 1181)}" data-duration="{ts(1218 - 1201)}" data-track-index="6" data-layout-allow-overlap data-layout-allow-overflow><div id="sL-glyph">$</div><div id="sL-ff">FOUNDERS<br>FUND</div></div>']
js = [f'    tl.fromTo("#sL-s1", {{ opacity: 0, filter: "blur(6px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: {tsec(4):.6f} }}, 0);',
      f'    tl.fromTo("#sL-s2", {{ opacity: 0, filter: "blur(6px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: {tsec(4):.6f} }}, {rel(sid, 1185)});',
      f'    tl.fromTo("#sL-l1", {{ scale: 1.0 }}, {{ scale: 1.06, duration: {tsec(20):.6f}, ease: "none" }}, 0);',
      f'    tl.fromTo("#sL-ff", {{ scale: 1.04 }}, {{ scale: 1.0, duration: {tsec(17):.6f}, ease: "power2.out" }}, {rel(sid, 1201)});']
scenes[sid] = scene_doc(sid, css, "\n".join(body), "\n".join(js))

# ------------------------------------------------------------------------------------------- sM contracts, the money
sid = "sM"
body = [video(sid, "m1"), video(sid, "m2"), video(sid, "m3"),
        video(sid, "m4", z=2, style="mix-blend-mode:difference;opacity:0.5")]
scenes[sid] = scene_doc(sid, "", "\n".join(body),
                        f'    tl.fromTo("#sM-m3", {{ scale: 1.0 }}, {{ scale: 1.06, duration: {tsec(45):.6f}, ease: "none" }}, {rel(sid, 1280)});')

# ------------------------------------------------------------------------------------------- sN
sid = "sN"
scenes[sid] = scene_doc(sid, "", video(sid, "n1"),
                        f'    tl.fromTo("#sN-n1", {{ scale: 1.0 }}, {{ scale: 1.05, duration: {tsec(32):.6f}, ease: "none" }}, 0);')

# ------------------------------------------------------------------------------------------- sO window on white
sid = "sO"
css = """
    #root { background: #fff; }
    #sO-win { position: absolute; left: 280px; top: 112px; width: 1360px; height: 620px; overflow: hidden; background: #000; }
    #sO-win video { position: absolute; inset: 0; width: 1360px; height: 620px; }
    #sO-credit { position: absolute; left: 0; right: 0; top: 774px; text-align: center; font: 700 34px/1 "PA Sans"; letter-spacing: -0.005em; color: #2a2a2a; }
"""
body = ['    <div id="sO-win">'] + ["  " + video(sid, v, cls="") for v in ("o1", "o2", "o3", "o4")] + ['    </div>',
        f'    <div id="sO-credit" class="clip" data-start="0" data-duration="{ts(1446 - 1357)}" data-track-index="6">EagleEye — Anduril × Meta</div>']
scenes[sid] = scene_doc(sid, css, "\n".join(body), "")

for sid, doc in scenes.items():
    with open(os.path.join(COMP, sid + ".html"), "w") as fh:
        fh.write(doc)

# =========================================================================================== captions
# Every caption group is one timed element; its words are spans whose entrances GSAP plays.
groups, gjs = [], []
gid = 0


def word_spans(words, cls="w"):
    return "".join(f'<span id="cw{gid}-{k}" class="{cls}">{w}</span>' for k, (w, _f) in enumerate(words))


SPANS = []  # (first frame, end frame, label) of every caption group, to check they never overlap


def add_group(f0, f1, words, style, css_extra="", kind="line"):
    """A caption line: words land on their frames (blur-in where they sit, or rise into place)."""
    global gid
    gid += 1
    SPANS.append((f0, f1, " ".join(w for w, _f in words)))
    color = RED if "red" in style else "#fff"
    groups.append(f'    <div id="cg{gid}" class="clip cap {kind}" data-start="{ts(f0)}" data-duration="{ts(f1 - f0)}" data-track-index="1"'
                  f' style="color:{color};{css_extra}">{word_spans(words)}</div>')
    for k, (w, f) in enumerate(words):
        el = f"#cw{gid}-{k}"
        if "rise" in style:  # appears 45 px low, holds a frame, rises 0.3 s power3.out; blurred while it moves
            n = max(1, min(9, f1 - f - 1))  # a word that arrives late in its group lands before the group ends
            gjs.append(f'    tl.set("{el}", {{ opacity: 1 }}, {tsec(f)});')
            gjs.append(f'    tl.fromTo("{el}", {{ y: 45, filter: "blur(0px)" }}, {{ y: 0, duration: {tsec(n):.6f}, ease: "power3.out" }}, {tsec(f + 1)});')
            gjs.append(f'    tl.fromTo("{el}", {{ filter: "blur(5px)" }}, {{ filter: "blur(0px)", duration: {tsec(min(5, n)):.6f}, ease: "power2.out" }}, {tsec(f + 1)});')
        else:  # blur-in where it lands: 4.5 px -> 0 in 0.2 s, no fade, no move
            n = max(1, min(6, f1 - f))
            gjs.append(f'    tl.set("{el}", {{ opacity: 1 }}, {tsec(f)});')
            gjs.append(f'    tl.fromTo("{el}", {{ filter: "blur(4.5px)" }}, {{ filter: "blur(0px)", duration: {tsec(n):.6f}, ease: "power1.out" }}, {tsec(f)});')
    return gid


for f0, f1, words, style in edl.CAPTIONS:
    add_group(f0, f1, words, style)

# keyword lines: the reel's colour accents
# "At 21," : "21" typed digit by digit in pink (the reel's "1954")
gid += 1
groups.append(f'    <div id="cg{gid}" class="clip cap line" data-start="{ts(3)}" data-duration="{ts(18 - 3)}" data-track-index="1">'
              f'<span id="cw{gid}-0" class="w">At</span><span id="cw{gid}-1" class="w kwp">'
              f'<span id="cw{gid}-d0" class="d">2</span><span id="cw{gid}-d1" class="d">1,</span></span></div>')
gjs.append(f'    tl.set("#cw{gid}-0", {{ opacity: 1 }}, {tsec(3)});')
gjs.append(f'    tl.fromTo("#cw{gid}-0", {{ filter: "blur(4.5px)" }}, {{ filter: "blur(0px)", duration: {tsec(6):.6f}, ease: "power1.out" }}, {tsec(3)});')
gjs.append(f'    tl.set("#cw{gid}-1", {{ opacity: 1 }}, {tsec(7)});')
for k, f in enumerate((7, 10)):
    gjs.append(f'    tl.fromTo("#cw{gid}-d{k}", {{ opacity: 0.4, filter: "blur(5px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: {tsec(4):.6f} }}, {tsec(f)});')
gjs.append(f'    tl.fromTo("#cw{gid}-1", {{ color: "#e8505a" }}, {{ color: "{PINK}", duration: {tsec(10):.6f}, ease: "none" }}, {tsec(7)});')

# "2 Billion Dollars." : big red, "Billion" and "Dollars." strobing in (the reel's "Atomic Bombs")
gid += 1
kw2 = gid
groups.append(f'    <div id="cg{gid}" class="clip cap big2" data-start="{ts(83)}" data-duration="{ts(137 - 83)}" data-track-index="1">'
              f'<span id="cw{gid}-0" class="w">2</span><span id="cw{gid}-1" class="w">Billion</span><span id="cw{gid}-2" class="w">Dollars.</span></div>')
gjs.append(f'    tl.set("#cw{gid}-0", {{ opacity: 1 }}, {tsec(83)});')
for k, f0 in ((1, 89), (2, 106)):
    for j, on in enumerate((1, 0, 1, 0, 1)):
        gjs.append(f'    tl.set("#cw{gid}-{k}", {{ opacity: {on} }}, {tsec(f0 + j)});')
gjs.append(f'    tl.set("#cg{gid}", {{ textShadow: "0 0 26px rgba(210,0,2,0.55)" }}, {tsec(111)});')
for f in (83, 85):  # inverted frames: the red reads cyan
    gjs.append(f'    tl.set("#cg{gid}", {{ color: "#2dfffd" }}, {tsec(f)});')
    gjs.append(f'    tl.set("#cg{gid}", {{ color: "{RED}" }}, {tsec(f + 1)});')
gjs.append(f'    tl.set("#cg1", {{ color: "#000", textShadow: "none" }}, {tsec(81)});')  # "for" on the inverted frame
gjs.append(f'    tl.set("#cg1", {{ color: "#fff", textShadow: "{CAP_SH}" }}, {tsec(82)});')

# "24, rich," : the big number (the reel's "30 years")
gid += 1
groups.append(f'    <div id="cg{gid}" class="clip cap num" data-start="{ts(203)}" data-duration="{ts(244 - 203)}" data-track-index="1">'
              f'<span id="cw{gid}-0" class="w n">24,</span><span id="cw{gid}-1" class="w r">rich,</span></div>')
gjs.append(f'    tl.set("#cw{gid}-0", {{ opacity: 1 }}, {tsec(203)});')
gjs.append(f'    tl.set("#cw{gid}-1", {{ opacity: 1 }}, {tsec(229)});')
gjs.append(f'    tl.fromTo("#cw{gid}-1", {{ filter: "blur(5px)" }}, {{ filter: "blur(0px)", duration: {tsec(6):.6f}, ease: "power1.out" }}, {tsec(229)});')


def keyword_line(f0, f1, words, kw_index, kw_class, fade_to_white=True, fade_frames=20):
    """A plain line whose kw_index word is a coloured keyword that fades to white (the reel's "radiation")."""
    g = add_group(f0, f1, words, "blur")
    groups[-1] = groups[-1].replace(f'id="cw{g}-{kw_index}" class="w"', f'id="cw{g}-{kw_index}" class="w {kw_class}"')
    if fade_to_white:
        fk = words[kw_index][1]
        gjs.append(f'    tl.fromTo("#cw{g}-{kw_index}", {{ color: "#f73843", textShadow: "0 0 22px rgba(247,56,67,0.6), 0 1px 3px rgba(0,0,0,0)" }}, '
                   f'{{ color: "#ffffff", textShadow: "{CAP_SH}", duration: {tsec(fade_frames):.6f}, ease: "power1.in" }}, {tsec(fk)});')
    return g


keyword_line(416, 445, [("into", 416), ("the", 422), ("Pentagon", 426)], 2, "kw")
# "weapons." : red, strobing in
gid += 1
groups.append(f'    <div id="cg{gid}" class="clip cap big2 small" data-start="{ts(475)}" data-duration="{ts(503 - 475)}" data-track-index="1">'
              f'<span id="cw{gid}-0" class="w">weapons.</span></div>')
for j, on in enumerate((1, 0, 1, 0, 1)):
    gjs.append(f'    tl.set("#cw{gid}-0", {{ opacity: {on} }}, {tsec(475 + j)});')
keyword_line(623, 662, [("and", 623), ("forged", 628), ("again.", 641)], 1, "kw", fade_frames=24)

# the product credits under the captions (the reel's "Akira (1988)")
for f0, f1, text in edl.CREDITS:
    gid += 1
    groups.append(f'    <div id="cg{gid}" class="clip credit" data-start="{ts(f0)}" data-duration="{ts(f1 - f0)}" data-track-index="2">{text}</div>')

# "and one brain running all of it." : scattered, glowing (the reel's "whenever storytelling was about to change.")
gid += 1
sc = [("and", 838, 300, 300, 46), ("one", 841, 470, 300, 46), ("brain", 847, 520, 520, 190), ("running", 868, 1240, 470, 74),
      ("all", 876, 380, 690, 58), ("of", 883, 760, 760, 40), ("it.", 888, 1020, 760, 210)]
groups.append(f'    <div id="cg{gid}" class="clip scat" data-start="{ts(838)}" data-duration="{ts(905 - 838)}" data-track-index="1">'
              + "".join(f'<span id="cw{gid}-{k}" class="sw" style="left:{x}px;top:{y}px;font-size:{s}px">{w}</span>' for k, (w, f, x, y, s) in enumerate(sc))
              + '</div>')
for k, (w, f, x, y, s) in enumerate(sc):
    gjs.append(f'    tl.set("#cw{gid}-{k}", {{ opacity: 1 }}, {tsec(f)});')
    gjs.append(f'    tl.fromTo("#cw{gid}-{k}", {{ filter: "blur(9px)" }}, {{ filter: "blur(1.2px)", duration: {tsec(7):.6f}, ease: "power1.out" }}, {tsec(f)});')

# "He beats all of them." : white on a dark red box that grows a word at a time (the reel's "Japan kept doing this.")
gid += 1
rb = [("He", 1133), ("beats", 1135), ("all", 1150), ("of", 1156), ("them.", 1160)]
groups.append(f'    <div id="cg{gid}" class="clip cap rbox" data-start="{ts(1133)}" data-duration="{ts(1181 - 1133)}" data-track-index="1">'
              f'<span class="rbi"><span id="cw{gid}-box" class="rbg"></span>' + word_spans(rb) + '</span></div>')
for k, (w, f) in enumerate(rb):
    gjs.append(f'    tl.set("#cw{gid}-{k}", {{ opacity: 1 }}, {tsec(f)});')
# the box's right edge follows the words; it reaches each word's end one frame before the word shows
RB = gid

# "And Zuckerberg?" : the name again, big, pink to white (the reel's closing "Japan")
gid += 1
groups.append(f'    <div id="cg{gid}" class="clip cap" data-start="{ts(1324)}" data-duration="{ts(1357 - 1324)}" data-track-index="1">'
              f'<span id="cw{gid}-0" class="w">And</span><span id="cw{gid}-1" class="w kwbig">Zuckerberg?</span></div>')
gjs.append(f'    tl.set("#cw{gid}-0", {{ opacity: 1 }}, {tsec(1324)});')
gjs.append(f'    tl.fromTo("#cw{gid}-0", {{ filter: "blur(4.5px)" }}, {{ filter: "blur(0px)", duration: {tsec(6):.6f} }}, {tsec(1324)});')
gjs.append(f'    tl.set("#cw{gid}-1", {{ opacity: 1 }}, {tsec(1333)});')
gjs.append(f'    tl.fromTo("#cw{gid}-1", {{ color: "#f73843", textShadow: "0 0 30px rgba(247,56,67,0.7), 0 1px 3px rgba(0,0,0,0)", filter: "blur(3px)" }}, '
           f'{{ color: "#ffffff", textShadow: "{CAP_SH}", filter: "blur(0px)", duration: {tsec(16):.6f}, ease: "power1.in" }}, {tsec(1333)});')

# the window's captions: rise into place inside the clip window
for f0, f1, words in ((1357, 1369, [("He", 1357), ("came", 1359), ("back", 1363)]),
                      (1369, 1394, [("to", 1369), ("build", 1372), ("military", 1381)]),
                      (1394, 1446, [("headsets", 1394), ("with", 1407), ("him.", 1414)])):
    add_group(f0, f1, words, "rise", kind="line win")

caps_css = f"""
    #root {{ position: absolute; inset: 0; overflow: visible; }}
    .cap {{ position: absolute; left: 0; right: 0; top: 540px; text-align: center; white-space: nowrap; overflow: visible;
           font: 700 69px/1 "PA Sans"; letter-spacing: -0.015em; color: #fff; text-shadow: {CAP_SH}; }}
    .cap .w {{ display: inline-block; margin: 0 0.21em; opacity: 0; }}
    .cap.win {{ top: 556px; font-size: 64px; }}
    .cap .kw {{ }}
    .cap .kwp {{ color: {PINK}; text-shadow: 0 0 16px rgba(240,80,90,0.45); }}
    .cap .d {{ display: inline-block; opacity: 0; }}
    .big2 {{ top: 500px; font-size: 140px; letter-spacing: -0.02em; color: {RED}; }}
    .big2.small {{ top: 520px; font-size: 120px; }}
    .num {{ top: 380px; }}
    .num .n {{ font-size: 300px; letter-spacing: -0.03em; vertical-align: baseline; }}
    .num .r {{ font-size: 120px; vertical-align: baseline; }}
    .cap .kwbig {{ font-size: 128px; letter-spacing: -0.02em; }}
    .credit {{ position: absolute; left: 0; right: 0; top: 650px; text-align: center; font: 700 30px/1 "PA Sans"; letter-spacing: -0.005em; color: #fff; opacity: 0.92; text-shadow: {CAP_SH}; }}
    .scat {{ position: absolute; inset: 0; }}
    .sw {{ position: absolute; font-family: "PA Sans"; font-weight: 700; letter-spacing: -0.02em; color: #fff; white-space: nowrap; opacity: 0;
          text-shadow: 0 0 14px rgba(255,255,255,0.75), 0 0 40px rgba(255,255,255,0.35); }}
    .rbox {{ top: 528px; text-shadow: none; }}
    .rbi {{ position: relative; display: inline-block; padding: 14px 0 16px; }}
    .rbg {{ position: absolute; left: 0; top: 0; bottom: 0; width: 0; background: {DEEP}; }}
    .rbox .w {{ position: relative; }}
"""
# the red box grows to each word's right edge, one frame early for the last word (the reel's box leads it);
# the edges come from the font's own advance widths (the same file the page draws with)
from PIL import ImageFont  # noqa: E402
_font = ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeSansBold.ttf", 69)
_em, _ls = 69.0, -0.015 * 69.0
_x, _edges = 0.0, []
for _w, _f in rb:
    _x += 0.21 * _em
    _x += _font.getlength(_w) + _ls * len(_w)
    _edges.append(_x)
    _x += 0.21 * _em
_pad = 22
gjs.append(f'    tl.set("#cw{RB}-box", {{ left: {0.21 * _em - _pad:.1f}, width: 0 }}, 0);')
for k, ((_w, f), e) in enumerate(zip(rb, _edges)):
    at = f - (1 if k == len(rb) - 1 else 0)
    gjs.append(f'    tl.set("#cw{RB}-box", {{ width: {e - 0.21 * _em + 2 * _pad:.1f} }}, {tsec(at)});')
caps_js = "\n".join(gjs)
SPANS += [(3, 18, "At 21,"), (83, 137, "2 Billion Dollars."), (203, 244, "24, rich,"), (475, 503, "weapons."),
          (838, 905, "and one brain running all of it."), (1133, 1181, "He beats all of them."), (1324, 1357, "And Zuckerberg?")]
SPANS.sort()
for (a0, a1, la), (b0, b1, lb) in zip(SPANS, SPANS[1:]):
    assert a1 <= b0, f"caption groups overlap: {la!r} [{a0},{a1}) and {lb!r} [{b0},{b1})"
caps_doc = f"""<template>
  <style>
{FONTS}
{caps_css}
  </style>
  <div id="root" data-composition-id="caps" data-width="1920" data-height="1080">
{chr(10).join(groups)}
  </div>
  <script>
    window.__timelines = window.__timelines || {{}};
    const tl = gsap.timeline({{ paused: true }});
{caps_js}
    window.__timelines["caps"] = tl;
  </script>
</template>
"""
with open(os.path.join(COMP, "caps.html"), "w") as fh:
    fh.write(caps_doc)

# =========================================================================================== fx: exact-frame flashes
# The reel's frame-level events, each on the 30 fps grid (two frames at 60 fps):
#   white  - a full white frame (the strobe into "24": W P W P W)
#   inv    - the whole picture, captions included, inverted (red reads cyan)
#   blur   - the picture defocused; with vig, darkened at the edges
FX = {"white": [203, 205, 207]}  # the strobe into "24": W P W P W (inverts and defocus live in their scenes)
fx_body = ['    <div id="fx-white" class="fxl" style="background:#fff"></div>']
fx_js = []
for f in FX["white"]:
    fx_js.append(f'    tl.set("#fx-white", {{ opacity: 1 }}, {tsec(f)});')
    fx_js.append(f'    tl.set("#fx-white", {{ opacity: 0 }}, {tsec(f + 1)});')
fx_doc = f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    .fxl {{ position: absolute; inset: 0; opacity: 0; }}
  </style>
  <div id="root" data-composition-id="fx" data-width="1920" data-height="1080">
{chr(10).join(fx_body)}
  </div>
  <script>
    window.__timelines = window.__timelines || {{}};
    const tl = gsap.timeline({{ paused: true }});
{chr(10).join(fx_js)}
    window.__timelines["fx"] = tl;
  </script>
</template>
"""
with open(os.path.join(COMP, "fx.html"), "w") as fh:
    fh.write(fx_doc)

# =========================================================================================== root
hosts = []
for k, (sid, (f0, f1)) in enumerate(edl.SCENES.items()):
    hosts.append(f'      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{ts(f0)}"'
                 f' data-duration="{ts(f1 - f0)}" data-track-index="0" data-track-kind="graphics" data-width="1920" data-height="1080" style="z-index:1"></div>')
index = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: 1920px; height: 1080px; background: #000; }}
    </style>
  </head>
  <body>
    <!-- Palmer Luckey, the later part (VO 32.25 s to the end, 48.2 s): "At 21, Zuckerberg buys the whole thing..."
         to "...build military headsets with him.", cut in the style of reel Db0cUUZhUAE.
         Scenes sA..sO hold the pictures and their graphics, caps every caption, fx the reel's exact-frame
         flashes (white frames, inverted frames, defocus flickers). Built by scripts/build.py from scripts/edl.py. -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="{ts(edl.DUR_F)}" data-width="1920" data-height="1080" data-fps="60">
{chr(10).join(hosts)}
      <div id="caps" data-composition-id="caps" data-composition-src="compositions/caps.html" data-start="0" data-duration="{ts(edl.DUR_F)}" data-track-index="1" data-track-kind="captions" data-width="1920" data-height="1080" style="z-index:5"></div>
      <div id="fx" data-composition-id="fx" data-composition-src="compositions/fx.html" data-start="0" data-duration="{ts(edl.DUR_F)}" data-track-index="2" data-track-kind="graphics" data-width="1920" data-height="1080" style="z-index:9"></div>
      <audio id="vo" class="clip" src="assets/audio/vo.m4a" data-start="0" data-duration="{ts(edl.DUR_F)}" data-track-index="3" data-volume="1"></audio>
      <audio id="music" class="clip" src="assets/audio/music.m4a" data-start="0" data-duration="{ts(edl.DUR_F)}" data-track-index="4" data-volume="1"></audio>
      <audio id="sfx" class="clip" src="assets/audio/sfx.m4a" data-start="0" data-duration="{ts(edl.DUR_F)}" data-track-index="5" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
with open(os.path.join(ROOT, "index.html"), "w") as fh:
    fh.write(index)
print("wrote index.html and", len(scenes) + 2, "compositions;", gid, "caption groups")
