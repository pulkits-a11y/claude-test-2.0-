#!/usr/bin/env python3
"""Build the Palantir reel as a native, editable Tesseract project from Palantir-Reel-Edit-Plan.md.

Run:  python3 build_reel.py
Re-running rebuilds Palantir-Reel.tsrct from scratch: this script is the source of truth for every
timing, position and effect value. Frames are at 30 fps; frame N starts at N/30 s.
"""
import json, math, os, random, subprocess
from PIL import ImageFont

ROOT = '/home/user/claude-test-2.0-/palantir-reel/Palantir-Reel-Build'
T = '/root/.local/share/Tesseract/bin/tsrct'
PROJ = f'{ROOT}/Palantir-Reel.tsrct'
WORK = f'{ROOT}/.tesseract-work'
SRC = f'{ROOT}/source'
FPS = 30
TOTAL_F = 1115
W, H = 1080, 1920
RED = [0.867, 0.067, 0.165, 1.0]          # #DD112A
CAP_WHITE = [0.949, 0.949, 0.949, 1.0]   # #F2F2F2


def ms(f):
    """Frame -> ms, rounded down, so a layer starting on frame N is already active at N/30 s."""
    return int(math.floor(f * 1000 / FPS + 1e-6))


def run(args):
    r = subprocess.run([T] + args, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout[-3000:], r.stderr[-3000:])
        raise SystemExit('tsrct failed: ' + ' '.join(args[:3]))
    out = [l for l in r.stdout.strip().splitlines() if l.startswith('{')]
    return json.loads(out[-1]) if out else {}


# ---------------------------------------------------------------- project + assets
if os.path.exists(PROJ):
    os.remove(PROJ)
run(['project', 'create', '--project', PROJ, '--width', str(W), '--height', str(H)])

FONT_FILES = {'InterLight': 'Inter-Light.ttf', 'InterRegular': 'Inter-Regular.ttf', 'InterMedium': 'Inter-Medium.ttf',
              'InterBold': 'Inter-Bold.ttf', 'ArchivoBlack': 'ArchivoBlack-Regular.ttf', 'SpaceMono': 'SpaceMono-Regular.ttf'}
FONT = {}
for k, f in FONT_FILES.items():
    r = run(['project', 'import-font', '--project', PROJ, '--file', f'{SRC}/fonts/{f}'])
    FONT[k] = (r['fontFamily'], r['fontStyle'], f'{SRC}/fonts/{f}')

# The Drive files A01-A06 are named in a different order from the plan's IDs; mapped by content.
DRIVE_FILE = {'A01': 'A04', 'A02': 'A02', 'A03': 'A01', 'A04': 'A03', 'A05': 'A06', 'A06': 'A05'}
for i in range(1, 28):
    pid = f'A{i:02d}'
    run(['project', 'import-asset', '--project', PROJ, '--file', f'{SRC}/A/{DRIVE_FILE.get(pid, pid)}.png',
         '--asset-id', pid.lower(), '--kind', 'image'])
for b in ['B01', 'B08', 'B11']:
    run(['project', 'import-asset', '--project', PROJ, '--file', f'{SRC}/B/{b}.png', '--asset-id', b.lower(), '--kind', 'image'])
B12 = run(['project', 'import-video', '--project', PROJ, '--file', f'{SRC}/B/B12.mp4', '--asset-id', 'b12'])
run(['project', 'import-asset', '--project', PROJ, '--file', f'{SRC}/audio/VO_processed_110.wav', '--asset-id', 'vo', '--kind', 'audio'])
VO_MS = 37163

WORDS = json.load(open(f'{SRC}/audio/VO_timing_110.json'))['words']
for w in WORDS:
    w['f'] = round(w['start'] * FPS)


def tw(fk, size, text):
    return ImageFont.truetype(FONT[fk][2], size).getlength(text)


def capH(fk, size):
    b = ImageFont.truetype(FONT[fk][2], size).getbbox('H')
    return b[3] - b[1]


# ---------------------------------------------------------------- action helpers
A = []          # create actions (in emit order)
POST = []       # effects, animators, keyframes, mattes, masks, group updates
BLEND = {}      # layer id -> blend mode (patched into the document JSON afterwards)
_ids = [0]
_eids = [5000]
_mid = [90000]


def nid():
    _ids[0] += 1
    return _ids[0]


def neid():
    _eids[0] += 1
    return _eids[0]


def TF(x=0, y=0, ax=0, ay=0, s=100, o=100, rot=0):
    return {"anchorPoint": [ax, ay], "position": [x, y], "scale": [s, s], "rotation": rot, "opacity": o}


# easeOutExpo, easeInOutExpo, easeInOutCirc only (the plan's easing rule)
EASE = ("const cl=x=>Math.min(1,Math.max(0,x));"
        "const eOE=x=>x>=1?1:1-Math.pow(2,-10*x);"
        "const eIOE=x=>x<=0?0:x>=1?1:x<0.5?Math.pow(2,20*x-10)/2:(2-Math.pow(2,-20*x+10))/2;"
        "const eIOC=x=>x<0.5?(1-Math.sqrt(1-Math.pow(2*x,2)))/2:(Math.sqrt(1-Math.pow(-2*x+2,2))+1)/2;"
        "const t=input.time.seconds;")


def prop_js(lid, ptype, body):
    POST.append({"type": "setFxPropertyAnimator", "compositionId": "main",
                 "property": {"layerId": lid, "propertyType": ptype}, "dependencies": [],
                 "animator": {"type": "jsScript", "layerTimeJsCode": EASE + body}})


def effect(lid, eff, scripts=None):
    e = neid()
    POST.append({"type": "addFxLayerEffect", "compositionId": "main", "layerId": lid, "effectId": e, "effect": eff})
    for pname, body in (scripts or {}).items():
        POST.append({"type": "setFxLayerEffectParamAnimator", "compositionId": "main", "layerId": lid, "effectId": e,
                     "paramName": pname, "dependencies": [],
                     "animator": {"type": "jsScript", "layerTimeJsCode": EASE + body}})
    return e


_kfid = [0]


def keyframes(lid, ptype, kfs):
    """kfs: list of (layerTimeMs, value_dict, easing_dict); easing applies from the previous key to this one."""
    out = []
    for t, v, ez in kfs:
        _kfid[0] += 1
        out.append({"id": f"k{lid}-{ptype}-{_kfid[0]}", "layerTime": int(t), "value": v, "easing": ez})
    POST.append({"type": "setFxPropertyKeyframes", "compositionId": "main",
                 "property": {"layerId": lid, "propertyType": ptype}, "keyframes": out})


def mask(layer, guide, inverted=False, feather=0):
    """Vector mask on `layer` whose outline comes from the sibling Rect/Shape `guide` (guides do not render)."""
    _mid[0] += 1
    POST.append({"type": "setFxLayerMasks", "compositionId": "main", "layerId": layer.id,
                 "masks": [{"id": _mid[0], "mode": "add", "opacity": 1, "inverted": inverted, "expansion": 0,
                            "feather": [feather, feather], "layer": guide.id}]})


def track_matte(layer, matte):
    POST.append({"type": "setFxLayerTrackMatte", "compositionId": "main", "layerId": layer.id,
                 "matteLayerId": matte.id, "mode": "luma"})


HOLD = {"type": "hold"}
LIN = {"type": "linear"}
OUTEXPO = {"type": "cubicBezier", "x1": 0.16, "y1": 1.0, "x2": 0.3, "y2": 1.0}
INOUTCIRC = {"type": "cubicBezier", "x1": 0.85, "y1": 0.0, "x2": 0.15, "y2": 1.0}


def fval(v):
    return {"type": "float", "value": float(v)}


def sval(v):
    return {"type": "string", "value": v}


class Node:
    """A layer to create. start/end are absolute frames; the parent sets the clock."""

    def __init__(self, kind, name, start, end, spec, children=None):
        self.kind, self.name, self.start, self.end, self.spec = kind, name, start, end, spec
        self.children = children or []
        self.id = nid()

    def emit(self, parent=None):
        # absolute edges rounded down, then made parent-relative (keeps every layer on its frame)
        p0 = ms(parent.start) if parent else 0
        s0 = max(0, ms(self.start) - p0)
        e0 = ms(self.end) - p0
        if parent:
            e0 = min(e0, parent.dur_ms)
        self.dur_ms = e0 - s0
        act = dict(self.spec)
        act.update({"type": self.kind, "compositionId": "main", "layerId": self.id, "name": self.name,
                    "activeRange": {"start": s0, "duration": e0 - s0}})
        if parent:
            act["parentLayerId"] = parent.id
        A.append(act)
        for c in self.children:   # children listed top to bottom; each new layer goes below its siblings
            c.emit(self)


def group(name, start, end, children, tf=None):
    return Node("createFxGroupLayer", name, start, end, {"transform": tf or TF()}, children)


def image(asset, name, start, end, tf=None, rect=None, fit="cover"):
    rect = rect or {"x": 0, "y": 0, "width": W, "height": H}
    return Node("createFxImageLayer", name, start, end,
                {"transform": tf or TF(), "source": {"assetId": asset, "fit": fit, "sourceRect": rect}})


def rect(name, start, end, x, y, w, h, fill, stroke=None, sw=0, dashes=None, o=100, fill_paint=None):
    r = {"size": [w, h], "fillColor": fill, "fillEnabled": fill[3] > 0}
    if stroke:
        r.update({"strokeEnabled": True, "strokeColor": stroke, "strokeWidth": sw})
        if dashes:
            r["strokeDashes"] = dashes
    if fill_paint:
        r["fillPaint"] = fill_paint
        r["fillEnabled"] = True
    return Node("createFxRectLayer", name, start, end, {"transform": TF(x, y, o=o), "rect": r})


def shape(name, start, end, commands=None, ellipse=None, stroke=None, sw=4, dashes=None, fill=None, trim_end=100,
          tf=None, cap="round"):
    s = {"path": {"commands": commands or []}, "fills": [], "strokes": []}
    if ellipse:
        s["ellipse"] = {"position": ellipse[0], "size": ellipse[1]}
    if stroke:
        st = {"paint": {"type": "solid", "color": stroke}, "width": sw, "cap": cap, "join": "round",
              "miterLimit": 4, "blendMode": "normal", "opacity": 1}
        if dashes:
            st["dashes"] = dashes
            st["cap"] = "butt"
        s["strokes"].append(st)
    if fill:
        s["fills"].append({"paint": {"type": "solid", "color": fill}, "fillRule": "nonZeroWinding",
                           "blendMode": "normal", "opacity": 1})
    s["trim"] = {"start": 0, "end": trim_end, "mode": "simultaneously"}
    return Node("createFxShapeLayer", name, start, end, {"transform": tf or TF(), "shape": s})


def text(name, start, end, txt, fk, size, x, y, color=None, just="center", anchor=(0, 0)):
    """Point text; (x, y) is where the anchor lands. Anchor (0,0) is the baseline start (left) or centre."""
    return Node("createFxTextLayer", name, start, end,
                {"transform": TF(x, y, anchor[0], anchor[1]),
                 "sourceText": {"text": txt, "fontFamily": FONT[fk][0], "fontStyle": FONT[fk][1],
                                "fontSize": size, "fillColor": color or [1, 1, 1, 1], "strokeWidth": 0,
                                "justification": just, "disableAutoWrap": True}})


def adjustment(name, start, end):
    return Node("createFxAdjustmentLayer", name, start, end, {"transform": TF()})


def M(x, y):
    return {"type": "moveTo", "x": float(x), "y": float(y)}


def L(x, y):
    return {"type": "lineTo", "x": float(x), "y": float(y)}


def CL():
    return {"type": "close"}


def rect_path(x0, y0, x1, y1):
    return [M(x0, y0), L(x1, y0), L(x1, y1), L(x0, y1), CL()]


def poly_path(pts):
    return [M(*pts[0])] + [L(*p) for p in pts[1:]] + [CL()]


def glare(name, start, end):
    """15% screen glare: a white diagonal gradient in screen space (inside a corner-pinned group)."""
    return rect(name, start, end, 0, 0, W, H, [1, 1, 1, 0],
                fill_paint={"type": "gradient", "gradientType": "linear", "start": [0, 0], "end": [760, 1250],
                            "stops": [{"offset": 0, "color": [1, 1, 1, 0.15]}, {"offset": 1, "color": [1, 1, 1, 0]}]})


# ---------------------------------------------------------------- text effects
def soft_shadow(n):
    effect(n.id, {"type": "dropShadow", "blendMode": "normal", "blurRadius": 8, "color": [0, 0, 0, 0.5],
                  "enabled": True, "offset": [0, 2], "spreadRadius": 0})


def red_glow(n):
    effect(n.id, {"type": "outerGlow", "blendMode": "screen", "color": [0.867, 0.067, 0.165, 0.75],
                  "enabled": True, "range": 50, "size": 18, "spread": 0})


def blur_in(n, frames=6, amount=30):
    effect(n.id, {"type": "gaussianBlur", "blurriness": 0},
           {"blurriness": f"return t<{frames/FPS:.4f}?{amount}*(1-eOE(cl(t/{frames/FPS:.4f}))):0;"})


def pop_in(n, frames=5, s0=70):
    body = f"return {s0}+{100 - s0}*eOE(cl(t/{frames/FPS:.4f}));"
    prop_js(n.id, "scaleX", body)
    prop_js(n.id, "scaleY", body)


def words_on_line(prefix, words, fk, size, cx, cy, start_end, color=None, anchor_mid=True):
    """One text layer per word, laid out as one centred line (cx, cy = line centre). Returns nodes."""
    line = " ".join(w for w, _ in words)
    lw = tw(fk, size, line)
    x0 = cx - lw / 2
    ch = capH(fk, size)
    nodes = []
    for i, (wd, f0) in enumerate(words):
        pre = " ".join(x for x, _ in words[:i]) + (" " if i else "")
        left = x0 + tw(fk, size, pre)
        wdw = tw(fk, size, wd)
        n = text(f"{prefix} '{wd}'", f0, start_end, wd, fk, size, left + wdw / 2, cy, color, "left",
                 (wdw / 2, -ch / 2))
        nodes.append(n)
    return nodes


# ---------------------------------------------------------------- shots
# k, asset, group start gs / nominal end ne / group end ge (frames), push target (ax, ay), push % (plan),
# transition in/out, dim opacity, grade
SHOTS = [
    # Scene 1
    dict(k='S1a', a='a01', gs=0, ne=26, ge=30, ax=527, ay=823, push=10, tin='hard', tout='zoom', dim=0.10, grade='cold'),
    dict(k='S1b', a='a02', gs=30, ne=52, ge=60, ax=600, ay=960, push=8, tin='zoomland', tout='pushup', dim=0.15, grade='warm'),
    dict(k='S1c', a='b01', gs=52, ne=86, ge=86, ax=540, ay=700, push=6, tin='pushup', tout='hard', dim=0.0, grade=None),
    dict(k='S1d', a='a03', gs=86, ne=149, ge=149, ax=645, ay=1015, push=10, tin='hard', tout='hard', dim=0.45, grade='cold'),
    # Scene 2
    dict(k='S2a', a='a04', gs=149, ne=207, ge=215, ax=443, ay=787, push=8, tin='hard', tout='whip', dim=0.15, grade='cold'),
    dict(k='S2b', a='a05', gs=207, ne=243, ge=243, ax=360, ay=740, push=6, tin='whip', tout='hard', dim=0.20, grade='cold'),
    dict(k='S2c', a='a06', gs=243, ne=285, ge=295, ax=590, ay=860, push=8, tin='redflash', tout='curvedstay', dim=0.15, grade='cold'),
    # Scene 3
    dict(k='S3a', a='a08', gs=285, ne=317, ge=317, ax=536, ay=733, push=8, tin='curved', tout='hard', dim=0.10, grade='cold'),
    dict(k='S3b', a='a07', gs=317, ne=372, ge=380, ax=640, ay=860, push=10, tin='hard', tout='pushup', dim=0.20, grade='cold'),
    dict(k='S3c', a='a09', gs=372, ne=425, ge=425, ax=555, ay=650, push=8, tin='pushup', tout='hard', dim=0.25, grade='warm'),
    # Scene 4 (restraint)
    dict(k='S4a', a='a10', gs=425, ne=458, ge=458, ax=540, ay=960, push=6, tin='hard', tout='hard', dim=0.15, grade='cold'),
    dict(k='S4b', a='a11', gs=458, ne=530, ge=530, ax=537, ay=1067, push=6, tin='hard', tout='hard', dim=0.10, grade='cold'),
    dict(k='S4c', a='a12', gs=530, ne=577, ge=577, ax=800, ay=1440, push=6, tin='hard', tout='hard', dim=0.20, grade='cold'),
    # Scene 5
    dict(k='S5a', a='a13', gs=577, ne=619, ge=627, ax=547, ay=720, push=8, tin='hard', tout='whip', dim=0.15, grade='cold'),
    dict(k='S5b', a='a15', gs=619, ne=639, ge=639, ax=486, ay=1000, push=6, tin='whip', tout='hard', dim=0.20, grade='cold'),
    dict(k='S5c', a='a14', gs=639, ne=664, ge=664, ax=830, ay=930, push=8, tin='hard', tout='hard', dim=0.20, grade='cold'),
    # Scene 6 (restraint)
    dict(k='S6a', a='a16', gs=664, ne=703, ge=703, ax=440, ay=600, push=6, tin='hard', tout='hard', dim=0.20, grade='neutral'),
    dict(k='S6b', a='b11', gs=703, ne=737, ge=737, ax=540, ay=780, push=4, tin='hard', tout='hard', dim=0.0, grade=None),
    dict(k='S6c', a='a17', gs=737, ne=757, ge=757, ax=540, ay=960, push=6, tin='hard', tout='hard', dim=0.30, grade='cold'),
    dict(k='S6d', a='a18', gs=757, ne=784, ge=784, ax=535, ay=986, push=6, tin='hard', tout='hard', dim=0.15, grade='cold'),
    # Scene 7
    dict(k='S7a', a='a19', gs=784, ne=828, ge=838, ax=518, ay=985, push=8, tin='redflash', tout='curvedstay', dim=0.10, grade='stone'),
    dict(k='S7b', a='a21', gs=828, ne=893, ge=893, ax=540, ay=1000, push=6, tin='curved', tout='hard', dim=0.15, grade='stone'),
    dict(k='S7c', a='a20', gs=893, ne=923, ge=929, ax=628, ay=800, push=10, tin='hard', tout='pullback', dim=0.25, grade='stone',
         pull_to=(537, 918), pull_scale=0.40, circle=880),
    # Scene 8
    dict(k='S8a', a='a23', gs=923, ne=967, ge=967, ax=537, ay=918, push=6, tin='hard', tout='hard', dim=0.20, grade='cold'),
    dict(k='S8b', a='a22', gs=967, ne=989, ge=997, ax=540, ay=960, push=0, tin='hard', tout='pushup', dim=0.0, grade=None),
    # Scene 9
    dict(k='S9a', a='a24', gs=989, ne=1022, ge=1022, ax=750, ay=600, push=8, tin='pushup', tout='hard', dim=0.15, grade='warm'),
    dict(k='S9b', a='a27', gs=1022, ne=1055, ge=1055, ax=560, ay=1056, push=8, tin='hard', tout='hard', dim=0.15, grade='stone'),
    dict(k='S9c', a='a25', gs=1055, ne=1086, ge=1086, ax=560, ay=1580, push=6, tin='hard', tout='hard', dim=0.15, grade='warm'),
    dict(k='S9d', a='a26', gs=1086, ne=1110, ge=1110, ax=540, ay=1000, push=8, tin='hard', tout='hard', dim=0.45, grade='cold',
         reverse=True),
]
SH = {s['k']: s for s in SHOTS}

GRADE = {
    'cold': {"temperature": -0.12, "tint": 0.0, "saturation": -0.05, "contrast": 0.05},
    'warm': {"temperature": 0.10, "tint": 0.0, "saturation": -0.03, "contrast": 0.05},
    'stone': {"temperature": 0.0, "tint": 0.0, "saturation": 0.05, "contrast": 0.08},
    'neutral': {"temperature": 0.03, "tint": 0.0, "saturation": -0.03, "contrast": 0.05},
}


def grade_effect(lid, g):
    p = {"type": "primaryGrade", "semanticVersion": 1, "exposure": 0, "contrast": 0, "blacks": 0, "whites": 0,
         "highlights": 0, "shadows": 0, "saturation": 0, "vibrance": 0, "temperature": 0, "tint": 0}
    p.update(GRADE[g])
    effect(lid, p)


def bloom(lid):
    effect(lid, {"type": "halation", "threshold": 0.8, "radius": 40, "intensity": 0.3,
                 "tintRed": 1.0, "tintGreen": 0.92, "tintBlue": 0.85})


def shot_group(s, extra_children=(), page=None):
    """Group for one shot: red flash overlay, extras (callouts/inserts), dim, then the plate (or a page)."""
    gs, ne, ge = s['gs'], s['ne'], s['ge']
    kids = []
    red_overlay = None
    if s['tin'] in ('zoomland', 'redflash') or s['tout'] == 'zoom':
        red_overlay = rect(f"{s['k']} red flash", gs, ge, 0, 0, W, H, RED)
        BLEND[red_overlay.id] = 'color'
        kids.append(red_overlay)
    kids += list(extra_children)
    base = []
    if s['dim'] > 0:
        base.append(rect(f"{s['k']} dim", gs, ge, 0, 0, W, H, [0, 0, 0, s['dim']]))
    if page is not None:
        base += page
    else:
        plate = image(s['a'], f"{s['k']} {s['a'].upper()}", gs, ge)
        base.append(plate)
        s['plate'] = plate
    if s.get('circle'):
        # the plate sits in a sub-group masked by a circle that shrinks with the pull-back into the next stone
        sub = group(f"{s['k']} eye, masked to a circle for the pull-back", gs, ge, base)
        guide = shape(f"{s['k']} circle (mask guide)", gs, ge, ellipse=([0, 0], [s['circle'], s['circle']]),
                      fill=[1, 1, 1, 1], tf=TF(s['ax'], s['ay']))
        s['circle_guide'] = guide
        POSTFX.append(lambda sub=sub, guide=guide: mask(sub, guide, feather=30))
        kids += [guide, sub]
    else:
        kids += base
    g = group(f"{s['k']} shot {s['a'].upper()}", gs, ge, kids, TF(s['ax'], s['ay'], s['ax'], s['ay']))
    s['group'] = g
    s['red_overlay'] = red_overlay
    return g


def shot_motion(s):
    """Push, transition offsets and transition effects on the shot group (editable scripts)."""
    g = s['group']
    D = (s['ne'] - s['gs']) / FPS
    head = f"const D={D:.4f};const Te={D:.4f};"
    amt = s.get('push', 8)
    # easeInOutCirc push that is already moving on the shot's first frame and lands exactly on the plan's %
    pp = "const P=0.5;const pp=x=>eIOC(cl((x+P)/(D+2*P)));const e0=pp(0),e1=pp(D);const u=(pp(t)-e0)/(e1-e0);"
    if s.get('reverse'):
        ps = pp + f"const ps={100 + amt}-{amt}*u;"
    else:
        ps = pp + f"const ps=100+{amt}*u;"
    m = "let m=1;"
    if s['tin'] == 'zoomland':
        m += "m*=1+0.12*(1-eOE(cl(t/(4/30))));"
    if s['tout'] == 'zoom':
        m += "if(t>=Te){m*=1+2.6*eIOE(cl((t-Te)/(4/30)));}"
    if s['tout'] == 'pullback':
        m += f"if(t>=Te){{m*=1-{1 - s['pull_scale']:.3f}*eOE(cl((t-Te)/(6/30)));}}"
    body = head + ps + m + "return ps*m;"
    prop_js(g.id, 'scaleX', body)
    prop_js(g.id, 'scaleY', body)
    # position
    ox, oy = "0", "0"
    if s['tin'] == 'pushup':
        oy = "1920*(1-eIOE(cl(t/(8/30))))"
    if s['tin'] == 'whip':
        ox = "1080*(1-eIOE(cl(t/(8/30))))"
    if s['tin'] == 'curved':
        oy = "-1920*(1-eIOE(cl(t/(10/30))))"
    if s['tout'] == 'pushup':
        oy = f"({oy})-(t>=Te?1920*eIOE(cl((t-Te)/(8/30))):0)"
    if s['tout'] == 'whip':
        ox = f"({ox})-(t>=Te?1080*eIOE(cl((t-Te)/(8/30))):0)"
    px, py = f"{s['ax']}+({ox})", f"{s['ay']}+({oy})"
    if s['tout'] == 'pullback':
        tx, ty = s['pull_to']
        px = f"{s['ax']}+(t>=Te?({tx}-{s['ax']})*eOE(cl((t-Te)/(6/30))):0)"
        py = f"{s['ay']}+(t>=Te?({ty}-{s['ay']})*eOE(cl((t-Te)/(6/30))):0)"
        prop_js(g.id, 'opacity', head + "return t>=Te+4/30?100*(1-eIOE(cl((t-Te-4/30)/(2/30)))):100;")
        guide = s.get('circle_guide')
        if guide is not None:
            # 300% covers the whole frame; shrinks to 100% (the stone's size) in step with the pull-back
            gsb = head + "return t<Te?300:300-200*eOE(cl((t-Te)/(6/30)));"
            prop_js(guide.id, 'scaleX', gsb)
            prop_js(guide.id, 'scaleY', gsb)
    prop_js(g.id, 'positionX', head + f"return {px};")
    prop_js(g.id, 'positionY', head + f"return {py};")
    # plate grade + bloom
    if s.get('plate') is not None and s['grade']:
        grade_effect(s['plate'].id, s['grade'])
        bloom(s['plate'].id)
    # transition effects on the group
    if s['tin'] == 'redflash':
        # B&W regaining colour on the plate only, so the red flash and the halo stay red
        effect(s['plate'].id, {"type": "hueSaturation", "hue": 0, "lightness": 0, "saturation": -100},
               {"saturation": head + "return t<0.2?-100:-100*(1-eIOC(cl((t-0.2)/(D-0.2))));"})
        effect(g.id, {"type": "gaussianBlur", "blurriness": 0},
               {"blurriness": "return t<0.2?40*(1-eIOE(cl(t/0.2))):0;"})
    if s['tin'] == 'zoomland' or s['tout'] == 'zoom':
        cx, cy = SH['S1a']['ax'] / W, SH['S1a']['ay'] / H
        rb = "0"
        if s['tin'] == 'zoomland':
            rb = "35*(1-eOE(cl(t/(4/30))))"
            cx, cy = 0.5, 0.5
        if s['tout'] == 'zoom':
            rb = "(t>=Te?35*eIOE(cl((t-Te)/(4/30))):0)"
        effect(g.id, {"type": "radialBlur", "amount": 0, "centerX": cx, "centerY": cy},
               {"amount": head + f"return {rb};"})
    if s['tin'] in ('pushup', 'whip') or s['tout'] in ('pushup', 'whip'):
        horiz = 'whip' in (s['tin'], s['tout'])
        peak = 60 if horiz else 30
        parts = []
        if s['tin'] in ('pushup', 'whip'):
            parts.append(f"(t<8/30?{peak}*Math.sin(Math.PI*cl(t/(8/30))):0)")
        if s['tout'] in ('pushup', 'whip'):
            parts.append(f"(t>=Te?{peak}*Math.sin(Math.PI*cl((t-Te)/(8/30))):0)")
        effect(g.id, {"type": "directionalBlur", "blurLength": 0, "direction": 90 if horiz else 0},
               {"blurLength": head + "return " + "+".join(parts) + ";"})
    if s['tin'] == 'curved':
        effect(g.id, {"type": "bulge", "bulgeHeight": 0, "centerX": 0.5, "centerY": 1.0,
                      "horizontalRadius": 0.8, "verticalRadius": 0.14, "pinning": False},
               {"bulgeHeight": "return 1.0*(1-eIOE(cl(t/(10/30))));"})
    # red overlay opacity
    ro = s.get('red_overlay')
    if ro is not None:
        if s['tin'] == 'zoomland':
            ob = "85*(1-eOE(cl(t/(4/30))))"
        elif s['tin'] == 'redflash':
            ob = "85*(1-eIOE(cl(t/0.2)))"
        else:  # zoom out
            ob = "(t>=Te?85*eIOE(cl((t-Te)/(4/30))):0)"
        prop_js(ro.id, 'opacity', head + f"return {ob};")


# ---------------------------------------------------------------- per-shot extras
EX = {k: [] for k in SH}
PAGES = {}
POSTFX = []   # callables run after emit (they need layer ids)


def pin(g, q):
    effect(g.id, {"type": "cornerPin",
                  "upperLeftX": q[0][0] / W, "upperLeftY": q[0][1] / H, "upperRightX": q[1][0] / W,
                  "upperRightY": q[1][1] / H,
                  "lowerLeftX": q[2][0] / W, "lowerLeftY": q[2][1] / H, "lowerRightX": q[3][0] / W,
                  "lowerRightY": q[3][1] / H})


def edge_blur(prefix, start, end):
    """The plan's soft 40 px edge blur on full-frame pages: a blur adjustment masked to the frame border."""
    adj = adjustment(f"{prefix} soft edge blur", start, end)
    guide = rect(f"{prefix} edge blur area (mask guide)", start, end, 50, 50, W - 100, H - 100, [1, 1, 1, 1])
    POSTFX.append(lambda: (effect(adj.id, {"type": "gaussianBlur", "blurriness": 14}),
                           mask(adj, guide, inverted=True, feather=40)))
    return [adj, guide]


# S1a: red tracked type, corner-pinned on the facade, words pop on f0, f7, f9.
# The plan's 96 px line is 996 px wide (past the x 72-940 safe area), so it is set at 74 px.
RT_SIZE = 74
rt_nodes = words_on_line("S1a red type", [("There's", 0), ("a", 7), ("company", 9)], 'ArchivoBlack', RT_SIZE,
                         520, 700, 30, RED)
for n in rt_nodes:
    POSTFX.append(lambda n=n: (red_glow(n), pop_in(n)))
rt_grp = group("S1a red type (corner-pinned to the facade)", 0, 30, rt_nodes)
# facade perspective: vertical lines converge downward (measured on A01); the line keeps its width at y 700
def _keystone(x, y, cx=527, y0=700, a=0.000148):
    u, v = x - cx, y - y0
    w = 1 + a * v
    return (cx + u / w, y0 + v / w)


FACADE_Q = [_keystone(0, 0), _keystone(W, 0), _keystone(0, H), _keystone(W, H)]
POSTFX.append(lambda: pin(rt_grp, FACADE_Q))
EX['S1a'].append(rt_grp)

# S1b: dashed red tracking box around the person, draws on f38-46 and rides the push
box = shape("S1b red tracking box", 38, 60, rect_path(450, 740, 760, 1200), stroke=RED, sw=4, dashes=[18, 10],
            trim_end=0)
EX['S1b'].append(box)
POSTFX.append(lambda: keyframes(box.id, 'trimEnd', [(0, fval(0), LIN), (ms(8), fval(100), OUTEXPO)]))


# S1c: the Bloomberg page. Headline scaled to 900 px wide, tilted 2 degrees, push 100->106%,
# hand-drawn red ellipse around "Knows Everything About You" over f62-76.
def hand_ellipse(cx, cy, rx, ry, start=200, sweep=395, n=120, tilt=-2.5, seed=3):
    rnd = random.Random(seed)
    ph1, ph2 = rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)
    pts = []
    a = math.radians(tilt)
    for i in range(n + 1):
        u = i / n
        th = math.radians(start + sweep * u)
        grow = 1 + 0.05 * u                     # spirals out slightly so the end overshoots the start
        rxx = rx * grow * (1 + 0.02 * math.sin(3 * th + ph1))
        ryy = ry * grow * (1 + 0.06 * math.sin(2 * th + ph2))
        x, y = rxx * math.cos(th), ryy * math.sin(th)
        pts.append((cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)))
    return [M(*pts[0])] + [L(*p) for p in pts[1:]]


B01_S = 900 / 754                      # headline is 754 px wide in the screenshot (x 591-1345)
B01_L = 540 - 968 * B01_S              # headline centred on x 540
B01_T = 700 - 227 * B01_S              # headline line on y 700
kx0, kx1 = B01_L + 760 * B01_S, B01_L + 1345 * B01_S      # "Knows ... You"
ky0, ky1 = B01_T + 205 * B01_S, B01_T + 250 * B01_S
ell = shape("S1c red circle (hand-drawn)", 62, 86,
            hand_ellipse((kx0 + kx1) / 2 + 6, (ky0 + ky1) / 2, (kx1 - kx0) / 2 + 16, (ky1 - ky0) / 2 + 26, start=190),
            stroke=RED, sw=6, trim_end=0)
POSTFX.append(lambda: keyframes(ell.id, 'trimEnd', [(0, fval(0), LIN), (ms(14), fval(100), INOUTCIRC)]))
B01_RECT = {"x": 0, "y": 0, "width": 1897, "height": 892}
body_top, body_bot = B01_T + 146 * B01_S, B01_T + 835 * B01_S     # article body below the nav bar, minus the promo box
b01_img = image('b01', "S1c B01 Bloomberg article (real screenshot)", 52, 86, tf=TF(B01_L, B01_T, s=B01_S * 100),
                rect=B01_RECT, fit="stretch")
b01_crop = rect("S1c article crop (mask guide)", 52, 86, -800, body_top, 2700, body_bot - body_top, [1, 1, 1, 1])
# the masthead (logo + nav, y 0-146 of the screenshot) at 90%, so the Bloomberg logo stays in frame
HS = 0.9
head_top = body_top - 146 * HS
b01_head = image('b01', "S1c B01 Bloomberg masthead (real screenshot)", 52, 86,
                 tf=TF(92 - 308 * HS, head_top, s=HS * 100), rect=B01_RECT, fit="stretch")
b01_head_crop = rect("S1c masthead crop (mask guide)", 52, 86, -800, head_top, 2700, body_top - head_top, [1, 1, 1, 1])
POSTFX.append(lambda: (mask(b01_img, b01_crop), mask(b01_head, b01_head_crop)))
b01_page = group("S1c page (tilted 2 degrees)", 52, 86,
                 [ell, b01_crop, b01_img, b01_head_crop, b01_head,
                  rect("S1c page white below", 52, 86, -300, body_bot - 40, W + 600, H, [1, 1, 1, 1]),
                  rect("S1c black above the masthead", 52, 86, -300, -300, W + 600, head_top + 310, [0, 0, 0, 1])],
                 TF(540, 700, 540, 700, rot=2))
PAGES['S1c'] = edge_blur("S1c", 52, 86) + [b01_page]

# S2a: red corner brackets around Karp's face (f166-174) and a 3 px line to the ID card (f170-176)
fx0, fy0, fx1, fy1, arm = 370, 660, 535, 925, 34
br_cmds = [M(fx0, fy0 + arm), L(fx0, fy0), L(fx0 + arm, fy0),
           M(fx1 - arm, fy0), L(fx1, fy0), L(fx1, fy0 + arm),
           M(fx1, fy1 - arm), L(fx1, fy1), L(fx1 - arm, fy1),
           M(fx0 + arm, fy1), L(fx0, fy1), L(fx0, fy1 - arm)]
brk = shape("S2a red brackets", 166, 215, br_cmds, stroke=RED, sw=4, trim_end=0)
lin = shape("S2a red line to card", 170, 215, [M(fx1, fy0 + 10), L(590, 560)], stroke=RED, sw=3, trim_end=0)
EX['S2a'] += [brk, lin]
POSTFX.append(lambda: keyframes(brk.id, 'trimEnd', [(0, fval(0), LIN), (ms(8), fval(100), OUTEXPO)]))
POSTFX.append(lambda: keyframes(lin.id, 'trimEnd', [(0, fval(0), LIN), (ms(6), fval(100), OUTEXPO)]))

# S2c: floating label under the building, riding the push: "the CIA's" f246 / "venture" f266 "fund." f272
fl_nodes = words_on_line("S2c label", [("the CIA's", 246)], 'InterRegular', 64, 540, 1060, 295)
fl_nodes += words_on_line("S2c label", [("venture", 266), ("fund.", 272)], 'InterRegular', 64, 540, 1140, 295)
for n in fl_nodes:
    POSTFX.append(lambda n=n: (soft_shadow(n), blur_in(n)))
EX['S2c'] += fl_nodes

# S3a: "IRS" on the TV with a 6 x 4 grid of unbranded document thumbnails, 2 every ~2 frames f291-315
TVX0, TVY0, TVX1, TVY1 = 108, 504, 964, 962
tv = [rect("S3a TV screen base", 285, 317, TVX0, TVY0, TVX1 - TVX0, TVY1 - TVY0, [0.03, 0.07, 0.12, 1])]
cw, chh = (TVX1 - TVX0) / 6, (TVY1 - TVY0) / 4
thumbs = []
for i in range(24):
    r_, c_ = divmod(i, 6)
    f0 = 291 + round((i // 2) * 24 / 11)
    x = TVX0 + c_ * cw + 10
    y = TVY0 + r_ * chh + 10
    thumbs.append(rect(f"S3a doc thumb {i+1}", f0, 317, x, y, cw - 20, chh - 20, [0.20, 0.25, 0.30, 1]))
    thumbs.append(rect(f"S3a doc thumb {i+1} line", f0, 317, x + 10, y + 12, (cw - 20) * 0.6, 8, [0.42, 0.48, 0.54, 1]))
irs = words_on_line("S3a on screen", [("IRS", 289)], 'InterBold', 140, (TVX0 + TVX1) / 2, (TVY0 + TVY1) / 2, 317)[0]
EX['S3a'] += [irs] + thumbs[::-1] + tv
POSTFX.append(lambda: (soft_shadow(irs), pop_in(irs)))

# S3c: dashed red tracking box that follows the tilted form (corners measured on A09), f394-402
PAPER = [(145, 682), (704, 599), (966, 1382), (285, 1505)]
pcx = sum(p[0] for p in PAPER) / 4
pcy = sum(p[1] for p in PAPER) / 4
quad = []
for (x, y) in PAPER:
    d = math.hypot(x - pcx, y - pcy)
    quad.append((x + (x - pcx) / d * 12, y + (y - pcy) / d * 12))
box2 = shape("S3c red tracking box", 394, 425, poly_path(quad), stroke=RED, sw=4, dashes=[18, 10], trim_end=0)
EX['S3c'].append(box2)
POSTFX.append(lambda: keyframes(box2.id, 'trimEnd', [(0, fval(0), LIN), (ms(8), fval(100), OUTEXPO)]))


# screen matte: a copy of the plate turned into a luma matte of its own blue screen pixels
def screen_matte(s, name):
    mt = image(s['a'], f"{s['k']} {name} matte (blue screen pixels)", s['gs'], s['ge'])
    POSTFX.append(lambda: (
        effect(mt.id, {"type": "channelMixer", "semanticVersion": 1, "monochrome": True,
                       "red": {"red": -1.6, "green": -0.6, "blue": 2.0, "constant": 0},
                       "green": {"red": -1.6, "green": -0.6, "blue": 2.0, "constant": 0},
                       "blue": {"red": -1.6, "green": -0.6, "blue": 2.0, "constant": 0}}),
        effect(mt.id, {"type": "levels", "gamma": 1, "inputBlack": 60, "inputWhite": 110, "outputBlack": 0,
                       "outputWhite": 255})))
    return mt


def map_ui(prefix, start, end, seed, line_col, bg, dots=(), dot_frames=(), lines=14, drift=False):
    """Plain unbranded map drawn in 1080x1920 screen space (corner-pinned onto a screen)."""
    rnd = random.Random(seed)
    cmds = []
    for _ in range(lines):
        if rnd.random() < 0.5:
            y = rnd.uniform(80, 1840)
            cmds += [M(0, y), L(1080, y + rnd.uniform(-260, 260))]
        else:
            x = rnd.uniform(60, 1020)
            cmds += [M(x, 0), L(x + rnd.uniform(-200, 200), 1920)]
    major = []
    for _ in range(3):
        y = rnd.uniform(300, 1600)
        major += [M(0, y), L(1080, y + rnd.uniform(-400, 400))]
    kids = []
    for (dx, dy), f0 in zip(dots, dot_frames):
        dn = shape(f"{prefix} dot", f0, end, ellipse=([dx, dy], [44, 44]), fill=[1, 1, 1, 1])
        kids.append(dn)
        if drift:
            POSTFX.append(lambda dn=dn, ph=rnd.uniform(0, 6.28): (
                prop_js(dn.id, 'positionX', f"return 18*Math.sin(t*1.7+{ph:.2f});"),
                prop_js(dn.id, 'positionY', f"return 14*Math.cos(t*1.3+{ph:.2f});")))
        else:
            POSTFX.append(lambda dn=dn: pop_in(dn, 5, 40))
    kids += [shape(f"{prefix} main roads", start, end, major, stroke=line_col, sw=14, cap="butt"),
             shape(f"{prefix} streets", start, end, cmds, stroke=[c * 0.75 for c in line_col[:3]] + [1], sw=6, cap="butt"),
             rect(f"{prefix} map base", start, end, 0, 0, W, H, bg)]
    return kids


# S4b: phone screen. B08 laid out for a phone (headline block on top, the summary under it), scrolling
# slowly upward from f458; at f491 a plain map, 4 white dots at f500/503/506/509. 15% glare.
PH_Q = [(340, 662), (727, 662), (345, 1472), (734, 1472)]
s4b = SH['S4b']
S_HEAD = 1000 / 1580        # headline block (x 0-1580 of 2540) to 1000 px of screen width
S_SUM = 1000 / 775          # summary paragraph (x 1721-2496) to 1000 px
b08_rect = {"x": 0, "y": 0, "width": 2540, "height": 700}
head_img = image('b08', "S4b B08 headline block", 458, 491, tf=TF(40, 250, s=S_HEAD * 100), rect=b08_rect, fit="stretch")
sum_img = image('b08', "S4b B08 summary paragraph", 458, 491,
                tf=TF(40 - 1721 * S_SUM, 800 - 286 * S_SUM, s=S_SUM * 100), rect=b08_rect, fit="stretch")
scroll = group("S4b B08 page (scrolls up)", 458, 491, [head_img, sum_img])
POSTFX.append(lambda: prop_js(scroll.id, 'positionY', "return -160*eIOC(cl(t/1.1));"))
page_grp = group("S4b phone: 404 Media page", 458, 491, [scroll, rect("S4b phone page black", 458, 491, 0, 0, W, H, [0, 0, 0, 1])])
map_grp = group("S4b phone: map", 491, 530,
                map_ui("S4b map", 491, 530, 7, [0.55, 0.58, 0.6, 1], [0.05, 0.07, 0.09, 1],
                       dots=[(380, 760), (650, 980), (300, 1260), (760, 1460)], dot_frames=[500, 503, 506, 509]))
phone_in = group("S4b phone screen content (corner-pinned)", 458, 530,
                 [glare("S4b phone glare 15%", 458, 530), map_grp, page_grp])
phone_out = group("S4b phone screen (matted to the screen pixels)", 458, 530, [phone_in])
mt4 = screen_matte(s4b, "phone")
EX['S4b'] += [phone_out, mt4]
POSTFX.append(lambda: (pin(phone_in, PH_Q), track_matte(phone_out, mt4)))

# S5a: five wall screens with a built map interface (thin cyan lines, slow dots), screens out of sync
S5_Q = [
    [(316, 598), (780, 598), (318, 860), (778, 860)],
    [(28, 619), (272, 621), (36, 765), (276, 766)],
    [(825, 622), (1066, 620), (823, 767), (1060, 765)],
    [(825, 807), (1060, 806), (823, 951), (1057, 950)],
    [(38, 806), (282, 806), (36, 951), (280, 951)],
    [(347, 897), (712, 897), (347, 1010), (712, 1010)],
]
s5a = SH['S5a']
mt5 = screen_matte(s5a, "wall screens")
screens = []
for i, q in enumerate(S5_Q):
    off = [0, 3, 5, 8, 10, 13][i]
    g = group(f"S5a wall screen {i+1} content (corner-pinned)", 577 + off, 627,
              map_ui(f"S5a screen {i+1}", 577 + off, 627, 20 + i, [0.25, 0.75, 0.85, 1], [0.02, 0.07, 0.11, 1],
                     dots=[(300, 700), (700, 1100), (520, 1500)], dot_frames=[577 + off] * 3, lines=10, drift=True))
    screens.append(g)
    POSTFX.append(lambda g=g, q=q: pin(g, q))
walls = group("S5a wall screens (matted to the screen pixels)", 577, 627, screens)
EX['S5a'] += [walls, mt5]
POSTFX.append(lambda: track_matte(walls, mt5))

# S6b: the Reuters page, plain: headline ~870 px wide, tilted -2 degrees, slow push; quote above the captions
B11_S = 0.55
B11_L = 540 - 1796 * B11_S / 2
B11_T = 250 - 138 * B11_S
b11_page = group("S6b page (tilted 2 degrees)", 703, 737,
                 [image('b11', "S6b B11 Reuters page (real screenshot)", 703, 737, tf=TF(B11_L, B11_T, s=B11_S * 100),
                        rect={"x": 0, "y": 0, "width": 1796, "height": 2044}, fit="stretch"),
                  rect("S6b page white", 703, 737, -300, -300, W + 600, H + 600, [1, 1, 1, 1])],
                 TF(540, 780, 540, 780, rot=-2))
PAGES['S6b'] = edge_blur("S6b", 703, 737) + [b11_page]

# S6d: laptop screen plays B12 (Maven interface, 0:24.4-0:25.3), corner-pinned, 15% glare
LP_Q = [(230, 805), (836, 805), (226, 1167), (840, 1167)]
vid = Node("createFxVideoLayer", "S6d B12 Maven interface", 757, 784,
           {"transform": TF(), "source": {"assetId": "b12", "fit": "stretch",
                                          "sourceRect": {"x": 0, "y": 0, "width": W, "height": H}},
            "sourceIntrinsicDuration": int(B12['durationMs']),
            "sourceRange": {"start": 24400, "duration": ms(784 - 757)}})
laptop = group("S6d laptop screen (corner-pinned)", 757, 784,
               [glare("S6d laptop glare 15%", 757, 784), vid, rect("S6d screen black", 757, 784, 0, 0, W, H, [0, 0, 0, 1])])
EX['S6d'].append(laptop)
POSTFX.append(lambda: pin(laptop, LP_Q))

# S7a: red halo behind the stone (the stone's own circle is masked out), fades up with the colour f790-828
halo_shape = shape("S7a red halo glow", 790, 838, ellipse=([518, 985], [760, 760]), fill=RED)
halo = group("S7a red halo (behind the stone)", 790, 838, [halo_shape])
halo_guide = shape("S7a stone outline (mask guide)", 790, 838, ellipse=([518, 985], [556, 556]), fill=[1, 1, 1, 1])
EX['S7a'] += [halo, halo_guide]
BLEND[halo.id] = 'screen'
POSTFX.append(lambda: (effect(halo_shape.id, {"type": "gaussianBlur", "blurriness": 110}),
                       mask(halo, halo_guide, inverted=True, feather=6),
                       prop_js(halo.id, 'opacity', "return 45*eIOC(cl(t/(38/30)));")))

# ---------------------------------------------------------------- overlays (screen-fixed, under the finish)
OV = []

# captions: one word at a time from frame 372, except words shown as big type
BIG = {('L07', 'spy'), ('L07', 'on'), ('L07', 'people.'), ('L08', 'They'), ('L08', 'chose'), ('L08', 'it.'),
       ('L09', "I'd"), ('L09', 'take'), ('L09', 'the'), ('L09', 'hint.')}
CUT_ENDS = {('L03', 'returns.'): 425, ('L04', 'data.'): 577, ('L05', 'NHS.'): 664, ('L06', 'Ukraine.'): 784,
            ('L07', 'to'): 893, ('L08', 'them.'): 967, ('L09', 'name,'): 1086}
cap_size = 54
cap_capH = capH('SpaceMono', cap_size)
caps = []
for i, w in enumerate(WORDS):
    if w['f'] < 372 or (w['line'], w['word']) in BIG:
        continue
    nxt = WORDS[i + 1]['f'] if i + 1 < len(WORDS) else TOTAL_F
    end = CUT_ENDS.get((w['line'], w['word']), nxt)
    cy = 550 if w['f'] < 425 else 1363          # Scene 3 shot 3 keeps captions off the form
    t_ = text(f"caption '{w['word']}'", w['f'], end, w['word'], 'SpaceMono', cap_size, 540, cy + cap_capH / 2, CAP_WHITE)
    g = group(f"caption box '{w['word']}' {w['line']}", w['f'], end, [t_])
    caps.append((g, t_))
    POST_GROUP = {"type": "updateGroupLayer", "compositionId": "main", "layerId": g.id,
                  "values": {"paddingTop": 1, "paddingBottom": 11, "paddingLeft": 14, "paddingRight": 14,
                             "fillEnabled": True, "fillColor": [0, 0, 0, 0.55]}}
    POSTFX.append(lambda pg=POST_GROUP, t_=t_: (POST.append(pg), soft_shadow(t_)))
OV += [g for g, _ in caps]

# S2b two-tier title; baselines 400/520 (the plan's 470/590 would sit on Karp's head in A05)
tt_small = text("S2b title 'one of its'", 207, 243, "one of its", 'InterLight', 54, 540, 400)
big_w = tw('InterLight', 105, "first investors")
tx0 = 540 - big_w / 2
tt_first = text("S2b title 'first'", 209, 243, "first", 'InterLight', 105, tx0, 520, just="left")
tt_inv = text("S2b title 'investors'", 219, 243, "investors", 'InterLight', 105,
              tx0 + tw('InterLight', 105, "first "), 520, just="left")
OV += [tt_small, tt_first, tt_inv]
for n in (tt_small, tt_first, tt_inv):
    POSTFX.append(lambda n=n: (soft_shadow(n), blur_in(n)))

# S3b "over" (centred y 790) + letter-pop "$130 MILLION" (centred y 900): "$1" f328, "30" f341,
# then MILLION one letter every 2 frames f349-361
over = words_on_line("S3b", [("over", 320)], 'InterLight', 54, 540, 790, 372)[0]
OV.append(over)
POSTFX.append(lambda: (soft_shadow(over), blur_in(over)))
NUM = "$130 MILLION"
nfk, nsz = 'InterBold', 110
nx0 = 540 - tw(nfk, nsz, NUM) / 2
nch = capH(nfk, nsz)
pieces = [(0, 2, 328), (2, 4, 341), (5, 6, 349), (6, 7, 351), (7, 8, 353), (8, 9, 355), (9, 10, 357),
          (10, 11, 359), (11, 12, 361)]
for a_, b_, f0 in pieces:
    pc = NUM[a_:b_]
    left = nx0 + tw(nfk, nsz, NUM[:a_])
    pw = tw(nfk, nsz, pc)
    n = text(f"S3b number '{pc}' (of $130 MILLION)", f0, 372, pc, nfk, nsz, left + pw / 2, 900, None, "left",
             (pw / 2, -nch / 2))
    OV.append(n)
    POSTFX.append(lambda n=n: (soft_shadow(n), pop_in(n, 5, 60)))


# stacked words (newest biggest at the bottom; older words shrink ~15% and rise)
def stack(prefix, words, centre_y, newest, end):
    n = len(words)
    fk = 'InterMedium'
    capm = capH(fk, newest)
    gap = 14
    layouts = []
    for k in range(n):
        sizes = [newest * (0.85 ** (k - i)) for i in range(k + 1)]
        boxes = [z * 1.12 for z in sizes]
        Hh = sum(boxes) + gap * k
        top = centre_y - Hh / 2
        ys, acc = [], top
        for b in boxes:
            ys.append(acc + b / 2)
            acc += b + gap
        layouts.append((ys, [100 * z / newest for z in sizes]))
    nodes = []
    for j, (wd, f0) in enumerate(words):
        nd = text(f"{prefix} '{wd}'", f0, end, wd, fk, newest, 540, layouts[j][0][j], anchor=(0, -capm / 2))
        nodes.append(nd)
        T_ = [(words[k][1] - f0) / FPS for k in range(j, n)]
        Y_ = [layouts[k][0][j] for k in range(j, n)]
        S_ = [layouts[k][1][j] for k in range(j, n)]
        arr = f"const T={json.dumps(T_)};const Y={json.dumps(Y_)};const S={json.dumps(S_)};"
        pick = ("let i=0;for(let q=0;q<T.length;q++){if(t>=T[q])i=q;}"
                "const p=eOE(cl((t-T[i])/0.2));")
        ybody = arr + pick + "if(i==0)return Y[0]+40*(1-p);return Y[i-1]+(Y[i]-Y[i-1])*p;"
        sbody = arr + pick + "if(i==0)return S[0];return S[i-1]+(S[i]-S[i-1])*p;"
        POSTFX.append(lambda nd=nd, ybody=ybody, sbody=sbody: (
            prop_js(nd.id, 'positionY', ybody), prop_js(nd.id, 'scaleX', sbody), prop_js(nd.id, 'scaleY', sbody),
            prop_js(nd.id, 'opacity', "return 100*eOE(cl(t/0.2));"), soft_shadow(nd)))
    return nodes


# Scene 1 stack centred on y 490 (the plan's y 1180 would sit on the eye in A03)
OV += stack("S1d stack", [("Palantir", 89), ("knows", 101), ("everything", 110), ("about", 128), ("you.", 139)],
            490, 110, 149)
OV += stack("S9d stack", [("I'd", 1089), ("take", 1093), ("the", 1099), ("hint.", 1103)], 960, 120, 1110)

# S7c red heavy "spy on people." (Archivo Black 96, centred line on y 1400, below the slit)
for n in words_on_line("S7c red", [("spy", 896), ("on", 904), ("people.", 910)], 'ArchivoBlack', 96, 540, 1400, 923, RED):
    OV.append(n)
    POSTFX.append(lambda n=n: (red_glow(n), pop_in(n)))

# S8b heavy caps card "THEY / CHOSE IT." both lines justified to 760 px, block centred on y 900
fk = 'ArchivoBlack'
s1 = 760 / tw(fk, 100, "THEY") * 100
s2 = 760 / tw(fk, 100, "CHOSE IT.") * 100
c1, c2 = capH(fk, s1), capH(fk, s2)
gap = 22
top = 900 - (c1 + gap + c2) / 2
b1 = top + c1
b2 = b1 + gap + c2
they = text("S8b card 'THEY'", 970, 989, "THEY", fk, s1, 160, b1, [0.914, 0.914, 0.914, 1], "left")
chose = text("S8b card 'CHOSE'", 971, 989, "CHOSE", fk, s2, 160, b2, [0.914, 0.914, 0.914, 1], "left")
itx = text("S8b card 'IT.'", 979, 989, "IT.", fk, s2, 160 + tw(fk, s2, "CHOSE "), b2, [0.914, 0.914, 0.914, 1], "left")
OV += [they, chose, itx]
POSTFX.append(lambda: [(soft_shadow(n), blur_in(n)) for n in (they, chose, itx)])

# S2a ID card inside x 590-930, y 290-634 (slides in from the right f170-178; rows type on)
card_kids = []
rows = [("Name: Alex Karp", 178, 13), ("Company: Palantir", 192, 8), ("Role: CEO", 200, 5)]
row_y = [536, 574, 612]
for (txt_, f0, nfr), y in zip(rows, row_y):
    n = text(f"ID card row '{txt_}'", f0, 207, txt_[0], 'SpaceMono', 30, 606, y, [0.933, 0.933, 0.933, 1], "left")
    card_kids.append(n)
    steps_ = []
    L_ = len(txt_)
    for c in range(1, L_ + 1):
        fr = f0 + round((c - 1) * nfr / max(1, L_ - 1))
        steps_.append((ms(fr - f0), txt_[:c]))
    dedup = {}
    for t0, s_ in steps_:
        dedup[t0] = s_
    POSTFX.append(lambda n=n, d=dedup: keyframes(n.id, 'textContent', [(t0, sval(s_), HOLD) for t0, s_ in sorted(d.items())]))
card_kids.append(rect("ID card label box 'Company:'", 192, 207, 601, 549, 158, 34, RED))
photo = image('a04', "ID card photo (B&W crop of A04)", 170, 207, tf=TF(604 + 75, 304 + 95, 443, 787, s=60))
photo_mask = rect("ID card photo crop (mask guide)", 170, 207, 604, 304, 150, 190, [1, 1, 1, 1])
POSTFX.append(lambda: (
    mask(photo, photo_mask),
    effect(photo.id, {"type": "hueSaturation", "hue": 0, "lightness": 0, "saturation": -100}),
    effect(photo.id, {"type": "levels", "gamma": 1.1, "inputBlack": 18, "inputWhite": 215, "outputBlack": 0, "outputWhite": 255})))
card_kids += [photo_mask, photo, rect("ID card frame", 170, 207, 590, 290, 340, 344, [0, 0, 0, 0.6], stroke=RED, sw=3)]
card = group("S2a ID card", 170, 207, card_kids)
OV.append(card)
POSTFX.append(lambda: prop_js(card.id, 'positionX', "return 420*(1-eOE(cl(t/(8/30))));"))

# ---------------------------------------------------------------- assemble root (top -> bottom)
grain = adjustment("FINISH grain (per-frame)", 0, TOTAL_F)
halftone = adjustment("FINISH halftone dot screen", 0, TOTAL_F)
bottom = rect("FINISH bottom darkening", 0, TOTAL_F, 0, 0, W, H, [0, 0, 0, 0],
              fill_paint={"type": "gradient", "gradientType": "linear", "start": [540, 1150], "end": [540, 1920],
                          "stops": [{"offset": 0, "color": [0, 0, 0, 0]}, {"offset": 1, "color": [0, 0, 0, 0.35]}]})
vign = rect("FINISH vignette", 0, TOTAL_F, 0, 0, W, H, [0, 0, 0, 0],
            fill_paint={"type": "gradient", "gradientType": "radial", "start": [540, 960], "end": [540 + 1101, 960],
                        "stops": [{"offset": 0, "color": [0, 0, 0, 0]}, {"offset": 0.5, "color": [0, 0, 0, 0]},
                                  {"offset": 1, "color": [0, 0, 0, 0.30]}]})
lift = adjustment("FINISH lift (levels)", 0, TOTAL_F)
black_end = rect("END hard stop to black", 1110, TOTAL_F, 0, 0, W, H, [0, 0, 0, 1])

shot_groups = {}
for s in SHOTS:
    shot_groups[s['k']] = shot_group(s, EX[s['k']], PAGES.get(s['k']))
order = [s['k'] for s in SHOTS][::-1]
# the pull-back needs A20 (S7c) above A23 (S8a)
i7, i8 = order.index('S7c'), order.index('S8a')
order[i7], order[i8] = order[i8], order[i7]
root = [grain, halftone, bottom, vign, lift, black_end] + OV + [shot_groups[k] for k in order]
root.append(rect("BG black", 0, TOTAL_F, 0, 0, W, H, [0, 0, 0, 1]))
for n in root:
    n.emit()
vo = nid()
A.append({"type": "createFxAudioLayer", "compositionId": "main", "layerId": vo, "name": "VO processed 110%",
          "activeRange": {"start": 0, "duration": VO_MS}, "sourceRange": {"start": 0, "duration": VO_MS},
          "sourceIntrinsicDuration": VO_MS, "source": {"assetId": "vo"}, "volume": 1.0,
          "metadata": {"isAiEdit": False, "modality": "voiceover", "source": "uploaded", "sourceName": "VO_processed_110.wav"}})
A.append({"type": "updateFxComposition", "compositionId": "main", "startTimeMs": 0, "durationMs": 37167})

# finish effects
effect(grain.id, {"type": "grain", "amount": 0.35, "size": 1.3, "softness": 0.2, "seed": 1, "aspectRatio": 1},
       {"seed": "return Math.floor(t*30)%997+1;"})
wgsl = open(f'{WORK}/calib/halftone.wgsl').read()
effect(halftone.id, {"type": "customShader", "name": "halftoneScreen",
                     "description": "Fine dark round-dot screen over everything below, 7 px pitch at 1080 px wide; "
                                    "darker cells get larger dots, deep shadows fade the pattern out.",
                     "wgsl": wgsl,
                     "params": [{"name": "pitch", "description": "Dot pitch in pixels on a 1080-wide canvas.",
                                 "min": 2, "max": 40, "default": 7},
                                {"name": "strength", "description": "How dark the dots are, 0..1.", "min": 0, "max": 1,
                                 "default": 0.28}],
                     "textureInputs": []})
effect(lift.id, {"type": "levels", "gamma": 1, "inputBlack": 0, "inputWhite": 255, "outputBlack": 12, "outputWhite": 255})
for s in SHOTS:
    shot_motion(s)
for fn in POSTFX:
    fn()
# master: +2 dB into a true-peak limiter at -1.5 dBTP, so the voice lands in the -16..-14 LUFS delivery range
POST.append({"type": "addFxMixerEffect", "compositionId": "main",
             "effect": {"id": 7001, "enabled": True,
                        "effect": {"type": "limiter", "inputDb": 2.0, "ceilingDb": -1.5, "releaseMs": 80,
                                   "lookaheadMs": 5, "stereoLink": 1, "truePeak": True}}})

actions = A + POST
json.dump(actions, open(f'{WORK}/build-actions.json', 'w'))
print('actions', len(actions), 'layers', _ids[0])
r = subprocess.run([T, 'project', 'apply', '--project', PROJ, '--actions', f'{WORK}/build-actions.json'],
                   capture_output=True, text=True)
if r.returncode != 0:
    print(r.stdout[-4000:], r.stderr[-4000:])
    raise SystemExit('apply failed')
res = json.loads([l for l in r.stdout.splitlines() if l.startswith('{')][-1])
print('applied', res.get('appliedActions'), 'warnings', res.get('warnings'))

# blend modes live in the document JSON
ed = f'{WORK}/editable.json'
run(['project', 'checkout', '--project', PROJ, '--output', ed])
doc = json.load(open(ed))
BLEND = {str(k): v for k, v in BLEND.items()}
hit = [0]


def walk(o):
    if isinstance(o, dict):
        if 'id' in o and str(o.get('id')) in BLEND and 'transform' in o:
            o['blendMode'] = BLEND[str(o['id'])]
            hit[0] += 1
        for v in o.values():
            walk(v)
    elif isinstance(o, list):
        for v in o:
            walk(v)


walk(doc)
json.dump(doc, open(ed, 'w'))
run(['project', 'commit', '--project', PROJ, '--file', ed])
print('blend modes set', hit[0], 'of', len(BLEND))
print(json.dumps(run(['project', 'check', '--project', PROJ])))
