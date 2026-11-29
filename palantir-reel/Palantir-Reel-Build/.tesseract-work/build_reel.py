#!/usr/bin/env python3
"""Palantir reel, revision 4: the motion system rebuilt after the user's notes (reference: Video-24290.mp4),
then revised after the first critic round (Outfit for titles, NVIDIA-style wall desktops, ID card, one caption line).

Run:  python3 build_reel.py      (rebuilds Palantir-Reel.tsrct from scratch; this file is the source of truth)

MOTION SPEC (every movement uses one of these cubic-bezier curves; nothing moves linearly)
  DRIFT   cubic-bezier(0.37, 0.00, 0.63, 1.00)  camera drifts between focus points (sine in-out)
  PUNCH   cubic-bezier(0.40, 0.00, 0.10, 1.00)  camera re-focus onto a subject (quick, long settle)
  FOCUS   cubic-bezier(0.83, 0.00, 0.17, 1.00)  snap moves: reticles, pull-back reveal (quint in-out)
  SETTLE  cubic-bezier(0.16, 1.00, 0.30, 1.00)  arrivals: landings after a transition, UI pop-ins (expo out)
  LAUNCH  cubic-bezier(0.70, 0.00, 0.84, 0.00)  exits: zoom-through acceleration (expo in)
  WHIP    cubic-bezier(0.87, 0.00, 0.13, 1.00)  whips and pushes; motion blur follows the curve's velocity
  DRAW    cubic-bezier(0.65, 0.00, 0.35, 1.00)  line draw-ons, highlighter sweeps (cubic in-out)
  SLIDE   cubic-bezier(0.22, 1.00, 0.36, 1.00)  panels, cards, bottom sheets (quint out)
  HOLD    step                                   all display type and captions: hard cut on the spoken frame
Camera: every shot sits on a 3D camera rig (focus point, zoom, roll, X/Y tilt) that is already moving on the
shot's first frame, plus seeded handheld shake (2-7 px, 0.07-0.25 deg). The whole picture steps at 20 fps
(Posterize Time), like the reference (every third frame repeats).
AVOID: linear moves, opacity fade-ins on type, uniform slow pushes, bounce/overshoot/elastic, cross-dissolves,
rising/stacking word animations, Inter (titles and labels use Outfit; heavy type Archivo Black / Anton).
"""
import json, math, os, random, subprocess
from PIL import ImageFont

ROOT = '/home/user/claude-test-2.0-/palantir-reel/Palantir-Reel-Build'
T = '/root/.local/share/Tesseract/bin/tsrct'
DEBUG_COVERAGE = os.environ.get('DEBUG_COVERAGE') == '1'   # magenta background, no finish: exposes any uncovered edge
PROJ = f'{ROOT}/Palantir-Reel.tsrct' if not DEBUG_COVERAGE else '/tmp/claude-0/-home-user-claude-test-2-0-/a3ac5fc5-1c4d-5c1c-9efa-35e66899473b/scratchpad/coverage-debug.tsrct'
WORK = f'{ROOT}/.tesseract-work'
SRC = f'{ROOT}/source'
FPS = 30
TOTAL_F = 1115
W, H = 1080, 1920
CX, CY = 540, 960
RED = [0.89, 0.08, 0.12, 1.0]
WHITE = [0.93, 0.93, 0.93, 1.0]
CAP_WHITE = [0.949, 0.949, 0.949, 1.0]
GREEN = [0.36, 1.0, 0.50, 1.0]
GREEN_DIM = [0.14, 0.46, 0.24, 1.0]
CYAN = [0.36, 0.90, 0.98, 1.0]
CYAN_DIM = [0.10, 0.36, 0.42, 1.0]
UI_WHITE = [0.90, 0.92, 0.94, 1.0]
UI_GREY = [0.46, 0.49, 0.52, 1.0]


def ms(f):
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

FONT_FILES = {'Anton': 'Anton-Regular.ttf', 'ArchivoBlack': 'ArchivoBlack-Regular.ttf',
              'OutfitLight': 'Outfit-Light.ttf', 'Outfit': 'Outfit-Regular.ttf', 'OutfitSemi': 'Outfit-SemiBold.ttf',
              'OutfitXB': 'Outfit-ExtraBold.ttf', 'Mono': 'JetBrainsMono-Regular.ttf', 'MonoBold': 'JetBrainsMono-Bold.ttf',
              'MonoXB': 'JetBrainsMono-ExtraBold.ttf', 'SpaceMono': 'SpaceMono-Regular.ttf'}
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

_fc = {}


def _font(fk):
    if fk not in _fc:
        _fc[fk] = ImageFont.truetype(FONT[fk][2], 200)
    return _fc[fk]


def tw(fk, size, text):
    return _font(fk).getlength(text) * size / 200


def capH(fk, size):
    b = _font(fk).getbbox('H')
    return (b[3] - b[1]) * size / 200


# ---------------------------------------------------------------- easing
EASES = {'DRIFT': (0.37, 0.0, 0.63, 1.0), 'PUNCH': (0.40, 0.0, 0.10, 1.0), 'FOCUS': (0.83, 0.0, 0.17, 1.0),
         'SETTLE': (0.16, 1.0, 0.30, 1.0), 'LAUNCH': (0.70, 0.0, 0.84, 0.0), 'WHIP': (0.87, 0.0, 0.13, 1.0),
         'DRAW': (0.65, 0.0, 0.35, 1.0), 'SLIDE': (0.22, 1.0, 0.36, 1.0)}


def bezier(x1, y1, x2, y2):
    cx, cy = 3 * x1, 3 * y1
    bx, by = 3 * (x2 - x1) - cx, 3 * (y2 - y1) - cy
    ax, ay = 1 - cx - bx, 1 - cy - by
    X = lambda u: ((ax * u + bx) * u + cx) * u
    Y = lambda u: ((ay * u + by) * u + cy) * u
    D = lambda u: (3 * ax * u + 2 * bx) * u + cx

    def f(p):
        if p <= 0:
            return 0.0
        if p >= 1:
            return 1.0
        u = p
        for _ in range(8):
            e, d = X(u) - p, D(u)
            if abs(e) < 1e-6 or abs(d) < 1e-6:
                break
            u -= e / d
        if abs(X(u) - p) > 1e-4:
            lo, hi = 0.0, 1.0
            for _ in range(30):
                u = (lo + hi) / 2
                if X(u) < p:
                    lo = u
                else:
                    hi = u
        return Y(u)
    return f


EZ = {k: bezier(*v) for k, v in EASES.items()}

JS_BZ = ("const bz=(x1,y1,x2,y2)=>{const cx=3*x1,bx=3*(x2-x1)-cx,ax=1-cx-bx,cy=3*y1,by=3*(y2-y1)-cy,ay=1-cy-by;"
         "const X=u=>((ax*u+bx)*u+cx)*u,Y=u=>((ay*u+by)*u+cy)*u,D=u=>(3*ax*u+2*bx)*u+cx;"
         "return p=>{if(p<=0)return 0;if(p>=1)return 1;let u=p;for(let i=0;i<8;i++){const e=X(u)-p,d=D(u);"
         "if(Math.abs(e)<1e-6||Math.abs(d)<1e-6)break;u-=e/d;}if(Math.abs(X(u)-p)>1e-4){let lo=0,hi=1;"
         "for(let i=0;i<30;i++){u=(lo+hi)/2;if(X(u)<p)lo=u;else hi=u;}}return Y(u);};};")
JS_HELP = {
    'cl': "const cl=x=>Math.min(1,Math.max(0,x));",
    'seg': "const seg=(T,V,K,x)=>{const n=T.length;if(x<=T[0])return V[0];for(let i=0;i<n-1;i++){if(x<T[i+1]){"
           "const p=(x-T[i])/(T[i+1]-T[i]);return V[i]+(V[i+1]-V[i])*E[K[i+1]](p);}}return V[n-1];};",
    'rp': "const rp=(a,b,k)=>E[k](cl((t-a)/(b-a)));",
    'vl': "const vl=(a,b,k)=>{const p=(t-a)/(b-a);if(p<=0||p>=1)return 0;const d=0.02;"
          "return (E[k](Math.min(1,p+d))-E[k](Math.max(0,p-d)))/(Math.min(1,p+d)-Math.max(0,p-d));};",
    'sk': "const sk=(A,f,h)=>A*(0.55*Math.sin(6.2832*f[0]*t+h[0])+0.30*Math.sin(6.2832*f[1]*t+h[1])+0.15*Math.sin(6.2832*f[2]*t+h[2]));",
}


def jsfull(body):
    """Lean per-script prelude: only the easing curves and helpers the body uses."""
    names = [k for k in EASES if f"'{k}'" in body or f'"{k}"' in body or f"E.{k}" in body]
    use = {h: (h + '(') in body for h in ('seg', 'rp', 'vl', 'sk')}
    use['cl'] = 'cl(' in body or use['rp']
    out = "const t=input.time.seconds;"
    if names:
        out += JS_BZ + "const E={" + ",".join(f"{k}:bz({a},{b},{c},{d})" for k, (a, b, c, d) in EASES.items() if k in names) + "};"
    for h in ('cl', 'seg', 'rp', 'vl', 'sk'):
        if use[h]:
            out += JS_HELP[h]
    return out + body


# ---------------------------------------------------------------- action helpers
A = []
POST = []
POSTFX = []
BLEND = {}
_ids = [0]
_eids = [5000]
_mid = [90000]
_kfid = [0]


def nid():
    _ids[0] += 1
    return _ids[0]


def neid():
    _eids[0] += 1
    return _eids[0]


def TF(x=0, y=0, ax=0, ay=0, s=100, o=100, rot=0):
    return {"anchorPoint": [ax, ay], "position": [x, y], "scale": [s, s], "rotation": rot, "opacity": o}


def prop_js(lid, ptype, body):
    POST.append({"type": "setFxPropertyAnimator", "compositionId": "main",
                 "property": {"layerId": lid, "propertyType": ptype}, "dependencies": [],
                 "animator": {"type": "jsScript", "layerTimeJsCode": jsfull(body)}})


def effect(lid, eff, scripts=None):
    e = neid()
    POST.append({"type": "addFxLayerEffect", "compositionId": "main", "layerId": lid, "effectId": e, "effect": eff})
    for pname, body in (scripts or {}).items():
        POST.append({"type": "setFxLayerEffectParamAnimator", "compositionId": "main", "layerId": lid, "effectId": e,
                     "paramName": pname, "dependencies": [],
                     "animator": {"type": "jsScript", "layerTimeJsCode": jsfull(body)}})
    return e


def keyframes(lid, ptype, kfs):
    out = []
    for t, v, ez in kfs:
        _kfid[0] += 1
        out.append({"id": f"k{lid}-{ptype}-{_kfid[0]}", "layerTime": int(t), "value": v, "easing": ez})
    POST.append({"type": "setFxPropertyKeyframes", "compositionId": "main",
                 "property": {"layerId": lid, "propertyType": ptype}, "keyframes": out})


def masks(layer, specs):
    out = []
    for guide, mode, inv, fe in specs:
        _mid[0] += 1
        out.append({"id": _mid[0], "mode": mode, "opacity": 1, "inverted": inv, "expansion": 0,
                    "feather": [fe, fe], "layer": guide.id})
    POST.append({"type": "setFxLayerMasks", "compositionId": "main", "layerId": layer.id, "masks": out})


def mask(layer, guide, inverted=False, feather=0):
    masks(layer, [(guide, "add", inverted, feather)])


def track_matte(layer, matte):
    POST.append({"type": "setFxLayerTrackMatte", "compositionId": "main", "layerId": layer.id,
                 "matteLayerId": matte.id, "mode": "luma"})


def kz(name):
    a, b, c, d = EASES[name]
    return {"type": "cubicBezier", "x1": a, "y1": b, "x2": c, "y2": d}


HOLD = {"type": "hold"}
LIN = {"type": "linear"}


def fval(v):
    return {"type": "float", "value": float(v)}


def sval(v):
    return {"type": "string", "value": v}


class Node:
    def __init__(self, kind, name, start, end, spec, children=None):
        self.kind, self.name, self.start, self.end, self.spec = kind, name, start, end, spec
        self.children = children or []
        self.id = nid()

    def emit(self, parent=None):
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
        for c in self.children:
            c.emit(self)


def group(name, start, end, children, tf=None):
    return Node("createFxGroupLayer", name, start, end, {"transform": tf or TF()}, children)


def image(asset, name, start, end, tf=None, rect=None, fit="cover"):
    rect = rect or {"x": 0, "y": 0, "width": W, "height": H}
    return Node("createFxImageLayer", name, start, end,
                {"transform": tf or TF(), "source": {"assetId": asset, "fit": fit, "sourceRect": rect}})


def rect(name, start, end, x, y, w, h, fill, stroke=None, sw=0, dashes=None, o=100, fill_paint=None, rnd=0):
    r = {"size": [w, h], "fillColor": fill, "fillEnabled": fill[3] > 0}
    if rnd:
        r["roundness"] = rnd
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


def text(name, start, end, txt, fk, size, x, y, color=None, just="center", anchor=(0, 0), tracking=0):
    st = {"text": txt, "fontFamily": FONT[fk][0], "fontStyle": FONT[fk][1], "fontSize": size,
          "fillColor": color or [1, 1, 1, 1], "strokeWidth": 0, "justification": just, "disableAutoWrap": True}
    if tracking:
        st["tracking"] = tracking
    return Node("createFxTextLayer", name, start, end, {"transform": TF(x, y, anchor[0], anchor[1]), "sourceText": st})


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


def smooth_path(pts, k=0.5):
    n = len(pts)
    cmds = [M(*pts[0])]
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) * k / 3, p1[1] + (p2[1] - p0[1]) * k / 3)
        c2 = (p2[0] - (p3[0] - p1[0]) * k / 3, p2[1] - (p3[1] - p1[1]) * k / 3)
        cmds.append({"type": "cubicTo", "c1x": float(c1[0]), "c1y": float(c1[1]), "c2x": float(c2[0]),
                     "c2y": float(c2[1]), "x": float(p2[0]), "y": float(p2[1])})
    cmds.append(CL())
    return cmds


# ---------------------------------------------------------------- type styles
VOX_WGSL = open(f'{WORK}/shaders/vox_type.wgsl').read()
# preset: (turbulent displace px, turbulence scale px, boil per second, displacement-map px, grain inside letters)
VOX = {'caption': (0.5, 16, 10, 0.8, 0.08), 'ui': (0.35, 14, 10, 0.5, 0.08), 'title': (1.0, 20, 10, 1.6, 0.13),
       'red': (1.1, 18, 10, 1.8, 0.12), 'impact': (1.6, 22, 10, 3.2, 0.16), 'grunge': (2.2, 26, 10, 5.5, 0.24)}
MAP_LAYER = []


def vox(n, preset):
    d, sc, boil, mp, nz = VOX[preset]
    POSTFX.append(lambda: effect(n.id, {
        "type": "customShader", "name": "voxTypeTexture",
        "description": "Vox-style type finish: turbulent displace (boiling fractal warp of the letter edges), a "
                       "displacement map from the grunge texture layer, and grain inside the letters.",
        "wgsl": VOX_WGSL,
        "params": [{"name": "animationTime", "description": "Engine clock in seconds (boil timing).", "min": 0, "max": 3600, "default": 0},
                   {"name": "displace", "description": "Turbulent displace distance in pixels.", "min": 0, "max": 20, "default": d},
                   {"name": "scale", "description": "Turbulence feature size in pixels.", "min": 2, "max": 200, "default": sc},
                   {"name": "boil", "description": "How many times a second the turbulence re-seeds.", "min": 0, "max": 30, "default": boil},
                   {"name": "mapAmount", "description": "Displacement-map distance in pixels.", "min": 0, "max": 20, "default": mp},
                   {"name": "noise", "description": "Grain inside the letters, 0..1.", "min": 0, "max": 1, "default": nz}],
        "textureInputs": [{"name": "map", "description": "Grunge texture (A22) used as the displacement map.",
                           "sourceLayerId": MAP_LAYER[0].id}]}))


def fx_red(n, strong=False):
    """Reference red type: inner bevel, a hard dark-red extrusion shadow, a soft drop shadow and a red glow.
    strong=True (for type over a busy plate): a heavier black shadow and a wider, brighter glow."""
    if strong:
        POSTFX.append(lambda: (
            effect(n.id, {"type": "bevelEmboss", "enabled": True, "style": "innerBevel", "technique": "smooth", "depth": 1.0,
                          "direction": "up", "size": 5, "soften": 2, "angle": 115, "altitude": 38,
                          "highlightColor": [1.0, 0.78, 0.78, 0.6], "shadowColor": [0.28, 0.0, 0.03, 0.7]}),
            effect(n.id, {"type": "dropShadow", "blendMode": "normal", "blurRadius": 0, "color": [0.30, 0.0, 0.03, 1.0],
                          "enabled": True, "offset": [0, 7], "spreadRadius": 0}),
            effect(n.id, {"type": "dropShadow", "blendMode": "normal", "blurRadius": 10, "color": [0, 0, 0, 0.95],
                          "enabled": True, "offset": [0, 10], "spreadRadius": 6}),
            effect(n.id, {"type": "outerGlow", "blendMode": "screen", "color": [1.0, 0.14, 0.16, 0.8],
                          "enabled": True, "range": 60, "size": 34, "spread": 0})))
        return
    POSTFX.append(lambda: (
        effect(n.id, {"type": "bevelEmboss", "enabled": True, "style": "innerBevel", "technique": "smooth", "depth": 1.0,
                      "direction": "up", "size": 5, "soften": 2, "angle": 115, "altitude": 38,
                      "highlightColor": [1.0, 0.72, 0.72, 0.55], "shadowColor": [0.28, 0.0, 0.03, 0.75]}),
        effect(n.id, {"type": "dropShadow", "blendMode": "normal", "blurRadius": 0, "color": [0.33, 0.01, 0.04, 1.0],
                      "enabled": True, "offset": [0, 6], "spreadRadius": 0}),
        effect(n.id, {"type": "dropShadow", "blendMode": "normal", "blurRadius": 14, "color": [0, 0, 0, 0.75],
                      "enabled": True, "offset": [0, 12], "spreadRadius": 0}),
        effect(n.id, {"type": "outerGlow", "blendMode": "screen", "color": [0.95, 0.10, 0.14, 0.62],
                      "enabled": True, "range": 60, "size": 26, "spread": 0})))


def fx_shadow(n, blur=14, alpha=0.6, dy=4):
    POSTFX.append(lambda: effect(n.id, {"type": "dropShadow", "blendMode": "normal", "blurRadius": blur,
                                        "color": [0, 0, 0, alpha], "enabled": True, "offset": [0, dy], "spreadRadius": 0}))


def fx_edge(n, size=4, alpha=0.9):
    """Tight dark edge (a spread shadow) so white type stays readable over white picture."""
    POSTFX.append(lambda: effect(n.id, {"type": "dropShadow", "blendMode": "normal", "blurRadius": 3, "color": [0, 0, 0, alpha],
                                        "enabled": True, "offset": [0, 0], "spreadRadius": size}))


def fx_glow(n, color, size=8, alpha=0.6):
    POSTFX.append(lambda: effect(n.id, {"type": "outerGlow", "blendMode": "screen", "color": color[:3] + [alpha],
                                        "enabled": True, "range": 50, "size": size, "spread": 0}))


def type_on(n, txt, f0, cps):
    """Terminal-style type-on: `cps` characters per frame from frame f0 (step keys)."""
    d = {}
    for c in range(1, len(txt) + 1):
        d[ms(f0 + (c - 1) / cps) - ms(f0)] = txt[:c]
    POSTFX.append(lambda: keyframes(n.id, 'textContent', [(t0, sval(s_), HOLD) for t0, s_ in sorted(d.items())]))


def pop(n, frames=4, s0=112):
    """Crisp arrival: scale s0% -> 100% on SETTLE (no overshoot)."""
    body = f"return {s0}-({s0}-100)*rp(0,{frames / FPS:.4f},'SETTLE');"
    prop_js(n.id, 'scaleX', body)
    prop_js(n.id, 'scaleY', body)


def ride(g, f_from, kind, off):
    """Screen-fixed type that travels with its shot's transition (same curve, timing and distance as the picture)."""
    rel = (f_from - g.start) / FPS
    if kind == 'pushup_out':
        prop_js(g.id, 'positionY', f"return -{off:.0f}*rp({rel:.4f},{rel + 8 / FPS:.4f},'WHIP');")
        effect(g.id, {"type": "directionalBlur", "blurLength": 0, "direction": 0},
                      {"blurLength": f"return Math.min(120,60*vl({rel:.4f},{rel + 8 / FPS:.4f},'WHIP')/5);"})
    if kind == 'whip_in':
        prop_js(g.id, 'positionX', f"return {off:.0f}*(1-rp({rel:.4f},{rel + 8 / FPS:.4f},'WHIP'));")
        effect(g.id, {"type": "directionalBlur", "blurLength": 0, "direction": 90},
                      {"blurLength": f"return Math.min(120,70*vl({rel:.4f},{rel + 8 / FPS:.4f},'WHIP')/5);"})


# ---------------------------------------------------------------- shots and camera paths
# Camera keys: (absolute frame, focus x, focus y, zoom, roll deg, tiltX deg, tiltY deg, easing INTO this key).
# Focus = the plate point held at frame centre. Keys before/after the shot keep it moving on its first/last frame.
SHOTS = [
    dict(k='S1a', a='a01', gs=0, ge=30, tin='hard', tout='zoom', shake=5, grade='cold',      # facade -> the warm window
         cam=[(-10, 470, 1250, 1.24, -1.5, 5, -4, 'DRIFT'), (22, 520, 880, 1.32, 0.6, 2, -1, 'DRIFT'),
              (40, 515, 865, 1.38, 0.9, 0, 0, 'DRIFT')]),
    dict(k='S1b', a='a02', gs=30, ge=52, tin='zoomland', tout='hard', shake=4, grade='warm',  # window -> the person on the bed
         cam=[(24, 760, 700, 1.26, 1.5, -6, 6, 'DRIFT'), (62, 590, 1010, 1.42, -1.0, 4, -3, 'DRIFT')]),
    dict(k='S1c', a='page_b01', gs=52, ge=86, tin='punch', tout='hard', shake=2.5, page=True,  # whole page -> the headline
         cam=[(50, 540, 930, 1.00, -0.6, 0, 0, 'DRIFT'), (74, 527, 850, 1.05, 0.2, 0, 0, 'DRIFT'),
              (92, 527, 840, 1.06, 0.4, 0, 0, 'DRIFT')]),
    dict(k='S1d', a='a03', gs=86, ge=150, tin='hard', tout='hard', shake=4, grade='cold', dim=0.30,  # cheek -> across the eye
         cam=[(80, 700, 1290, 1.50, -1.5, 7, -5, 'DRIFT'), (156, 600, 975, 1.66, 1.5, -3, 4, 'DRIFT')]),
    dict(k='S2a', a='a04', gs=150, ge=215, tin='hard', tout='whip', shake=4, grade='cold',    # body -> punch into the face
         cam=[(150, 545, 1150, 1.14, -1.5, -5, 6, 'DRIFT'), (157, 535, 1115, 1.18, -1.2, -4, 5, 'DRIFT'),
              (180, 480, 850, 1.42, 0.3, 2, -2, 'PUNCH'), (225, 465, 820, 1.50, 1.0, 4, -3, 'DRIFT')]),
    dict(k='S2b', a='a05', gs=207, ge=243, tin='whip', tout='hard', shake=4, grade='cold', dim=0.12,  # snow at his feet -> his face
         cam=[(200, 620, 1180, 1.26, 1.5, -6, -5, 'DRIFT'), (250, 480, 830, 1.42, -0.8, 3, 3, 'DRIFT')]),
    dict(k='S2c', a='a06', gs=243, ge=295, tin='redflash', tout='curvedstay', shake=4, grade='cold',  # forest road -> the building
         cam=[(240, 720, 1300, 1.26, -2.0, 7, -4, 'DRIFT'), (300, 600, 850, 1.45, 1.2, -2, 3, 'DRIFT')]),
    dict(k='S3a', a='a08', gs=285, ge=317, tin='curved', tout='hard', shake=4, grade='cold',  # desk -> the TV
         cam=[(285, 600, 990, 1.20, -1.2, 6, -5, 'DRIFT'), (325, 520, 735, 1.30, 0.6, -2, 2, 'DRIFT')]),
    dict(k='S3b', a='a07', gs=317, ge=380, tin='hard', tout='pushup', shake=4, grade='cold', dim=0.10,  # down the aisle
         cam=[(310, 470, 1400, 1.24, 2.0, 8, -5, 'DRIFT'), (385, 640, 860, 1.48, -1.5, -3, 3, 'DRIFT')]),
    dict(k='S3c', a='a09', gs=372, ge=425, tin='pushup', tout='hard', shake=4, grade='warm', dim=0.08,  # across the form
         cam=[(372, 420, 880, 1.26, -2.5, 7, -6, 'DRIFT'), (432, 610, 1150, 1.32, 1.0, -3, 3, 'DRIFT')]),
    dict(k='S4a', a='a10', gs=425, ge=458, tin='hard', tout='hard', shake=3, grade='cold',    # lit doorway -> the car
         cam=[(420, 330, 820, 1.36, 1.5, 6, 6, 'DRIFT'), (465, 700, 1060, 1.46, -1.5, -4, -3, 'DRIFT')]),
    dict(k='S4b', a='a11', gs=458, ge=530, tin='hard', tout='hard', shake=3, grade='cold',    # hand -> the screen, nudges on the pins
         nudges=[500, 504, 509, 515],
         cam=[(450, 610, 1110, 1.16, -1.5, -6, 5, 'DRIFT'), (540, 500, 1000, 1.24, 1.0, 4, -3, 'DRIFT')]),
    dict(k='S4c', a='a12', gs=530, ge=577, tin='hard', tout='hard', shake=3, grade='cold',    # door -> across the chairs to the clipboard
         cam=[(525, 380, 900, 1.26, -2.0, 6, 6, 'DRIFT'), (585, 770, 1340, 1.40, 1.5, -4, -3, 'DRIFT')]),
    dict(k='S5a', a='a13', gs=577, ge=627, tin='hard', tout='whip', shake=4, grade='cold',    # pan across the wall
         cam=[(570, 420, 905, 1.38, -1.5, 5, 6, 'DRIFT'), (632, 660, 830, 1.48, 1.0, -3, -3, 'DRIFT')]),
    dict(k='S5b', a='a15', gs=619, ge=639, tin='whip', tout='hard', shake=4, grade='cold',    # lit windows -> the ambulances
         cam=[(612, 420, 760, 1.30, 1.5, -6, 4, 'DRIFT'), (645, 790, 1090, 1.42, -1.0, 4, -2, 'DRIFT')]),
    dict(k='S5c', a='a14', gs=639, ge=664, tin='hard', tout='hard', shake=4, grade='cold',    # down the corridor
         cam=[(635, 580, 1320, 1.26, 1.5, 7, -5, 'DRIFT'), (670, 880, 900, 1.50, -1.5, -3, 3, 'DRIFT')]),
    dict(k='S6a', a='a16', gs=664, ge=703, tin='hard', tout='hard', shake=3, grade='neutral', # his hands -> his face
         cam=[(660, 560, 1160, 1.26, -1.5, -6, -5, 'DRIFT'), (710, 430, 680, 1.38, 1.0, 3, 3, 'DRIFT')]),
    dict(k='S6b', a='page_b11', gs=703, ge=737, tin='hard', tout='hard', shake=2.5, page=True,  # headline -> the quote
         cam=[(700, 540, 860, 1.00, -0.5, 0, 0, 'DRIFT'), (740, 540, 910, 1.08, 0.4, 0, 0, 'DRIFT')]),
    dict(k='S6c', a='a17', gs=737, ge=757, tin='hard', tout='hard', shake=3, grade='cold', dim=0.12,  # along the tracks to the target
         cam=[(733, 735, 1350, 1.70, 2.0, 7, -5, 'DRIFT'), (762, 700, 1040, 1.80, -1.0, -3, 3, 'DRIFT')]),
    dict(k='S6d', a='a18', gs=757, ge=784, tin='hard', tout='hard', shake=3, grade='cold',    # desk -> the laptop screen
         cam=[(752, 640, 1210, 1.42, -1.2, 6, -5, 'DRIFT'), (790, 520, 960, 1.40, 1.0, -3, 3, 'DRIFT')]),
    dict(k='S7a', a='a19', gs=784, ge=838, tin='redflash', tout='curvedstay', shake=4, grade='stone', lift=45,  # window -> the stone
         cam=[(780, 560, 560, 1.26, -1.2, 6, 4, 'DRIFT'), (840, 590, 1030, 1.36, 1.2, -3, -3, 'DRIFT')]),
    dict(k='S7b', a='a21', gs=828, ge=893, tin='curved', tout='hard', shake=4, grade='stone', lift=45,  # the hood -> the stone
         cam=[(828, 600, 540, 1.26, 1.0, -6, 4, 'DRIFT'), (898, 640, 1000, 1.40, -1.0, 4, -3, 'DRIFT')]),
    dict(k='S7c', a='a20', gs=893, ge=931, tin='hard', tout='pullback', shake=7, grade='stone', lift=45, dim=0.10,  # into the slit
         cam=[(888, 560, 1160, 1.22, -1.5, 6, -6, 'DRIFT'), (923, 628, 840, 1.55, 1.2, -2, 2, 'DRIFT'),
              (935, 628, 820, 1.60, 1.5, -2, 2, 'DRIFT')]),
    dict(k='S8a', a='a23', gs=923, ge=967, tin='hard', tout='hard', shake=3, grade='cold', lift=45,  # the stone -> the windows
         cam=[(923, 495, 905, 1.40, 0.0, 0, 0, 'DRIFT'), (931, 495, 900, 1.40, 0.2, 1, -1, 'DRIFT'),
              (972, 640, 640, 1.58, 1.5, 6, -4, 'DRIFT')]),
    dict(k='S8b', a='a22', gs=967, ge=997, tin='hard', tout='pushup', shake=2, grade=None, lift=0,
         cam=[(962, 520, 1000, 1.12, -0.6, 3, -3, 'DRIFT'), (1002, 570, 900, 1.20, 0.6, -2, 2, 'DRIFT')]),
    dict(k='S9a', a='a24', gs=989, ge=1022, tin='pushup', tout='hard', shake=4, grade='warm',  # lamp-lit desk -> the window
         cam=[(989, 300, 1150, 1.26, 1.5, -6, 5, 'DRIFT'), (1028, 720, 720, 1.38, -1.0, 4, -3, 'DRIFT')]),
    dict(k='S9b', a='a27', gs=1022, ge=1055, tin='hard', tout='hard', shake=4, grade='stone', lift=45,  # down to the stone
         cam=[(1018, 760, 720, 1.30, -1.2, 6, 5, 'DRIFT'), (1060, 560, 1080, 1.45, 1.0, -3, -3, 'DRIFT')]),
    dict(k='S9c', a='a25', gs=1055, ge=1086, tin='hard', tout='hard', shake=4, grade='warm',  # window -> the phone on the bed
         cam=[(1050, 720, 720, 1.28, 1.2, 6, -4, 'DRIFT'), (1090, 520, 1260, 1.40, -1.0, -3, 3, 'DRIFT')]),
    dict(k='S9d', a='a26', gs=1086, ge=1110, tin='hard', tout='hard', shake=3, grade='cold', dim=0.32, lift=60,  # pull up and out
         cam=[(1086, 540, 1260, 1.42, 1.5, 7, -4, 'DRIFT'), (1112, 540, 900, 1.22, -0.5, -2, 2, 'DRIFT')]),
]
SH = {s['k']: s for s in SHOTS}


def cam_state(s, fr):
    keys = s['cam']
    if fr <= keys[0][0]:
        return keys[0][1:7]
    for a, b in zip(keys[:-1], keys[1:]):
        if fr < b[0]:
            p = EZ[b[7]]((fr - a[0]) / (b[0] - a[0]))
            return tuple(a[i] + (b[i] - a[i]) * p for i in range(1, 7))
    return keys[-1][1:7]


DP = 1480.0      # Tesseract's perspective distance in the tilted layer's own pixels (measured with a marker plate)
# The rig: the CAMERA group is 2D only (focus, zoom, roll, shake). The picture layer tilts itself (X then Y) about the
# focus point, and the overlays sit in a TILT group with the same values. A tilted *group* is clipped to the screen
# before it is tilted, which pulls its receding edges into the frame; a tilted *image layer* is not clipped.


def cam_project(cs, px, py, ox=0.0, oy=0.0, droll=0.0):
    """Screen position of plate point (px, py) under camera state cs = (fx, fy, zoom, roll, tiltX, tiltY)."""
    fx, fy, z, roll, tx, ty = cs
    x, y = px - fx, py - fy
    a_, b_ = math.radians(tx), math.radians(ty)
    y1, z1 = y * math.cos(a_), y * math.sin(a_)
    x2, z2 = x * math.cos(b_) + z1 * math.sin(b_), -x * math.sin(b_) + z1 * math.cos(b_)
    f = DP / (DP + z2)
    x2, y1 = x2 * f * z, y1 * f * z
    r = math.radians(roll + droll)
    return CX + ox + x2 * math.cos(r) - y1 * math.sin(r), CY + oy + x2 * math.sin(r) + y1 * math.cos(r)


def plate_extent(s, fr):
    """Screen bounds (min x, max x, min y, max y) of the picture's projected quad at frame fr."""
    if s.get('page'):
        return 0, W, 0, H
    cs = cam_state(s, fr)
    q = [cam_project(cs, px, py) for px, py in ((0, 0), (W, 0), (W, H), (0, H))]
    return min(p[0] for p in q), max(p[0] for p in q), min(p[1] for p in q), max(p[1] for p in q)


def screen_to_plate(s, fr, sx_, sy_):
    """Inverse of cam_project at frame fr (no shake): the plate point that lands on screen point (sx_, sy_)."""
    cs = cam_state(s, fr)
    fx, fy, z, rot = cs[:4]
    r = math.radians(-rot)
    px = fx + ((sx_ - CX) * math.cos(r) - (sy_ - CY) * math.sin(r)) / z
    py = fy + ((sx_ - CX) * math.sin(r) + (sy_ - CY) * math.cos(r)) / z
    for _ in range(60):
        qx, qy = cam_project(cs, px, py)
        ex, ey = sx_ - qx, sy_ - qy
        if abs(ex) + abs(ey) < 0.01:
            break
        px += (ex * math.cos(r) - ey * math.sin(r)) / z
        py += (ex * math.sin(r) + ey * math.cos(r)) / z
    return px, py


def local_scale(s, fr, px, py):
    """Screen pixels per plate pixel at a plate point (zoom times the local perspective factor)."""
    cs = cam_state(s, fr)
    a_, b_ = cam_project(cs, px, py), cam_project(cs, px + 10, py)
    return math.hypot(b_[0] - a_[0], b_[1] - a_[1]) / 10


def _inside(quad, p):
    sgn = 0
    for i in range(4):
        (x0, y0), (x1, y1) = quad[i], quad[(i + 1) % 4]
        c = (x1 - x0) * (p[1] - y0) - (y1 - y0) * (p[0] - x0)
        if abs(c) < 1e-9:
            continue
        if sgn == 0:
            sgn = 1 if c > 0 else -1
        elif (c > 0) != (sgn > 0):
            return False
    return True


def covered(s, fr, margin=4):
    cs = cam_state(s, fr)
    A_ = s.get('shake', 4)
    frame = [(-margin, -margin), (W + margin, -margin), (W + margin, H + margin), (-margin, H + margin)]
    for dr in (-A_ * 0.035, A_ * 0.035):
        for ox, oy in ((-A_, -A_), (A_, -A_), (A_, A_), (-A_, A_)):
            quad = [cam_project(cs, px, py, ox, oy, dr) for px, py in ((0, 0), (W, 0), (W, H), (0, H))]
            if not all(_inside(quad, c) for c in frame):
                return False
    return True


def fix_coverage(s):
    """Keep the plate covering the frame at every zoom, roll, tilt (with perspective) and shake: clamp each key's
    focus point, then raise the zoom of the keys around any frame that would show an edge."""
    if s.get('page'):
        return
    keys = s['cam']
    for i, k in enumerate(keys):
        fr, fx, fy, z, rot, tx, ty, ez = k
        hx, hy = 540 / z * 1.04, 960 / z * 1.04
        keys[i] = (fr, min(max(fx, hx), W - hx), min(max(fy, hy), H - hy), z, rot, tx, ty, ez)
    for _round in range(200):
        bad = None
        for fr in range(s['gs'] - 2, s['ge'] + 3):
            if not covered(s, fr):
                bad = fr
                break
        if bad is None:
            return
        keys = s['cam']
        j = next((i for i in range(len(keys) - 1) if keys[i][0] <= bad < keys[i + 1][0]), None)
        idx = [0] if bad < keys[0][0] else ([len(keys) - 1] if j is None else [j, j + 1])
        for i in idx:
            k = keys[i]
            # zoom up a little and pull the focus a little toward the plate centre
            nfx, nfy = k[1] + (CX - k[1]) * 0.04, k[2] + (CY - k[2]) * 0.04
            keys[i] = (k[0], nfx, nfy, k[3] * 1.012, k[4], k[5], k[6], k[7])
    raise SystemExit(f"coverage could not be fixed for {s['k']}")


for s in SHOTS:
    fix_coverage(s)

GRADE = {
    'cold': {"temperature": -0.06, "tint": 0.0, "saturation": 0.0, "contrast": 0.10},
    'warm': {"temperature": 0.08, "tint": 0.0, "saturation": 0.03, "contrast": 0.10},
    'stone': {"temperature": 0.0, "tint": 0.0, "saturation": 0.08, "contrast": 0.10},
    'neutral': {"temperature": 0.03, "tint": 0.0, "saturation": 0.0, "contrast": 0.10},
}
PLATE_STATS = {'a01': (35.5, 162.5), 'a02': (19.3, 171.5), 'a03': (15.6, 81.1), 'a04': (8.9, 156.4),
               'a05': (24.4, 148.9), 'a06': (23.7, 87.9), 'a07': (27.2, 173.4), 'a08': (23.4, 189.5),
               'a09': (24.0, 209.3), 'a10': (14.4, 150.2), 'a11': (17.7, 166.8), 'a12': (26.1, 247.6),
               'a13': (19.2, 142.9), 'a14': (41.0, 205.1), 'a15': (19.1, 192.3), 'a16': (18.1, 245.0),
               'a17': (127.8, 149.9), 'a18': (27.2, 197.3), 'a19': (11.9, 113.7), 'a20': (11.2, 157.9),
               'a21': (10.0, 114.0), 'a22': (15.5, 34.2), 'a23': (19.5, 138.3), 'a24': (9.9, 73.9),
               'a25': (11.1, 119.3), 'a26': (14.1, 98.4), 'a27': (9.4, 56.5)}
LIFT_SCALE = {"S1a": 0.933, "S1b": 0.876, "S2a": 0.82, "S2c": 0.936, "S3a": 0.938, "S3b": 0.944, "S3c": 0.824,
              "S4a": 0.878, "S4c": 0.956, "S5b": 0.908, "S5c": 0.951, "S6a": 0.906, "S6d": 0.932, "S9a": 0.868,
              "S9c": 0.859}


def lift_curve(s):
    target = s.get('lift', 70) * LIFT_SCALE.get(s['k'], 1.0)
    if not target or s['a'] not in PLATE_STATS:
        return None
    med, p995 = PLATE_STATS[s['a']]
    iw = max(120.0, min(255.0, p995))
    r = med / iw
    if r >= target / 255:
        return None
    g = math.log(r) / math.log(target / 255)
    return round(max(1.0, min(2.6, g)), 3), round(iw, 1)


def grade_plate(s, plate):
    lc = lift_curve(s)
    if lc:
        effect(plate.id, {"type": "levels", "gamma": lc[0], "inputBlack": 0, "inputWhite": lc[1],
                          "outputBlack": 0, "outputWhite": 255})
    if s.get('grade'):
        p = {"type": "primaryGrade", "semanticVersion": 1, "exposure": 0, "contrast": 0, "blacks": 0, "whites": 0,
             "highlights": 0, "shadows": 0, "saturation": 0, "vibrance": 0, "temperature": 0, "tint": 0}
        p.update(GRADE[s['grade']])
        effect(plate.id, p)
        effect(plate.id, {"type": "halation", "threshold": 0.8, "radius": 40, "intensity": 0.3,
                          "tintRed": 1.0, "tintGreen": 0.92, "tintBlue": 0.85})


# ---------------------------------------------------------------- per-shot content
TRACKED = {k: [] for k in SH}      # overlays inside the camera (they move with the picture), top first
SCREENFX = {k: [] for k in SH}     # screen-space layers inside the shot (above the camera)
PAGES = {}

# ---- S1a: red type on the tower (tracked), words hard-cut on f0, f7, f9 with a 4-frame SETTLE pop
RT = 52
rt_words = [("There's", 0), ("a", 7), ("company", 9)]
x0 = 515 - tw('ArchivoBlack', RT, "There's a company") / 2
rch = capH('ArchivoBlack', RT)
for i, (wd, f0) in enumerate(rt_words):
    pre = " ".join(x for x, _ in rt_words[:i]) + (" " if i else "")
    left = x0 + tw('ArchivoBlack', RT, pre)
    wdw = tw('ArchivoBlack', RT, wd)
    n = text(f"S1a red type '{wd}'", f0, 30, wd, 'ArchivoBlack', RT, left + wdw / 2, 740, RED, "left", (wdw / 2, -rch / 2))
    fx_red(n)
    pop(n)
    vox(n, 'red')
    TRACKED['S1a'].append(n)

# ---- S1b: dashed red tracking box with glow, draws on f38-46 (DRAW), tracked
box = shape("S1b red tracking box", 38, 52, rect_path(452, 742, 760, 1196), stroke=RED, sw=4, dashes=[20, 10], trim_end=0)
POSTFX.append(lambda: keyframes(box.id, 'trimEnd', [(0, fval(0), LIN), (ms(46) - ms(38), fval(100), kz('DRAW'))]))
fx_glow(box, RED, 10, 0.7)
TRACKED['S1b'].append(box)

# ---- Page helper: one crop of a real screenshot, placed and scaled on the page (an image layer masked by a guide)
def page_crop(asset, size, name, start, end, src, dst, sc):
    sx0, sy0, sx1, sy1 = src
    img = image(asset, name, start, end, tf=TF(dst[0] - sx0 * sc, dst[1] - sy0 * sc, s=sc * 100),
                rect={"x": 0, "y": 0, "width": size[0], "height": size[1]}, fit="stretch")
    guide = rect(f"{name} (crop guide)", start, end, dst[0], dst[1], (sx1 - sx0) * sc, (sy1 - sy0) * sc, [1, 1, 1, 1])
    POSTFX.append(lambda: mask(img, guide))
    return [img, guide]


def highlighter(name, start, end, x, y, w, h, f0, frames):
    hl_ = rect(name, f0, end, x, y, w, h, [1.0, 0.84, 0.08, 1], rnd=4)
    BLEND[hl_.id] = 'multiply'
    POSTFX.append(lambda: prop_js(hl_.id, 'scaleX', f"return 100*rp(0,{frames / FPS:.4f},'DRAW');"))
    return hl_


# ---- S1c: the Bloomberg article (B01, the real screenshot) recomposed as a mobile page: masthead, "EXCLUSIVE", the
# headline in three big lines, the dek and byline reflowed at their word gaps. The highlighter marks all five words,
# line by line (f58-73), and the whole marked headline holds to the cut at f86.
B01S = (1897, 892)
pg = []
pg += page_crop('b01', B01S, "S1c masthead bar (Bloomberg logo)", 52, 86, (238, 0, 1102, 100), (0, 250), 1.25)
pg += page_crop('b01', B01S, "S1c section bar", 52, 86, (238, 100, 1102, 148), (0, 375), 1.25)
pg += page_crop('b01', B01S, "S1c 'EXCLUSIVE'", 52, 86, (589, 174, 685, 192), (120, 466), 2.2)
HS = 2.6
HL = [((590, 205, 898, 252), "Palantir Knows"), ((906, 205, 1127, 252), "Everything"), ((1134, 205, 1347, 252), "About You")]
for i, (src, words_) in enumerate(HL):
    pg += page_crop('b01', B01S, f"S1c headline line {i + 1} '{words_}'", 52, 86, src, (120, 516 + i * 122), HS)
DS = 1.9
R1, R2 = (271, 294), (295, 318)
DEK = [[((590, R1[0], 912, R1[1]), 0)], [((913, R1[0], 1248, R1[1]), 0)],
       [((1248, R1[0], 1340, R1[1]), 0), ((588, R2[0], 828, R2[1]), 3)], [((829, R2[0], 1205, R2[1]), 0)]]
for i, parts in enumerate(DEK):
    x = 120
    for j, (src, gap) in enumerate(parts):
        x += gap
        pg += page_crop('b01', B01S, f"S1c dek line {i + 1} part {j + 1}", 52, 86, src, (x, 900 + i * 46), DS)
        x += (src[2] - src[0]) * DS
for i, src in enumerate([(590, 337, 901, 361), (901, 337, 1093, 361)]):
    pg += page_crop('b01', B01S, f"S1c byline line {i + 1}", 52, 86, src, (120, 1100 + i * 46), DS)
hls = []
for i, ((sx0, sy0, sx1, sy1), words_) in enumerate(HL):
    f0, fr_ = [(58, 6), (64, 4), (68, 5)][i]
    hls.append(highlighter(f"S1c yellow highlighter line {i + 1} '{words_}'", 52, 86, 112, 516 + i * 122 + 10,
                           (sx1 - sx0) * HS + 16, 100, f0, fr_))
PAGES['S1c'] = hls + pg + [rect("S1c page white", 52, 86, -1200, -1200, 3480, 4320, [0.985, 0.985, 0.98, 1])]

# ---- S1d -> S2a: white silhouette flicker of Karp, cut from A04 itself (a luma key of his hair, face and hands, joined to
# the traced outline of his dark jacket), placed exactly where he lands after the cut. The flicker uses the 20 fps
# picture slots: before the cut at f144 (offset) and f149 (with a white flash); after it at f150, f153 and f157.
BODY = [(180, 1920), (197, 1337), (226, 1166), (269, 1080), (326, 1009), (390, 973), (432, 936), (500, 918), (576, 909),
        (611, 909), (711, 951), (783, 994), (840, 1023), (911, 1123), (954, 1223), (969, 1309), (954, 1366), (960, 1920)]
HEAD_OUT = [(369, 909), (290, 823), (283, 723), (304, 651), (369, 609), (469, 594), (554, 616), (604, 680), (611, 766),
            (590, 851), (576, 909), (470, 930)]
HEAD = [(450 + (x - 450) * 0.86, 760 + (y - 760) * 0.86) for x, y in HEAD_OUT]
s2a = SH['S2a']


def shake_params(s):
    rnd_ = random.Random(sum(ord(c) * 31 ** i for i, c in enumerate(s['k'])) % 100000)
    fq = [[round(1.1 + rnd_.uniform(0, 0.4), 3), round(2.6 + rnd_.uniform(0, 0.8), 3), round(5.9 + rnd_.uniform(0, 1.2), 3)] for _ in range(3)]
    ph = [[round(rnd_.uniform(0, 6.28), 2) for _ in range(3)] for _ in range(3)]
    return fq, ph


def sk_py(A_, f, h, t):
    return A_ * (0.55 * math.sin(6.2832 * f[0] * t + h[0]) + 0.30 * math.sin(6.2832 * f[1] * t + h[1]) + 0.15 * math.sin(6.2832 * f[2] * t + h[2]))


def silhouette(name, start, end, op, dx=0):
    key_img = image('a04', f"{name}: key (A04 luma, used as the matte)", start, end)
    white = rect(f"{name}: white through the key", start, end, 0, 0, W, H, [1, 1, 1, 1])
    body = shape(f"{name}: jacket (traced outline)", start, end, smooth_path(BODY), fill=[1, 1, 1, 1])
    POSTFX.append(lambda: (effect(key_img.id, {"type": "levels", "gamma": 1, "inputBlack": 34, "inputWhite": 46,
                                                "outputBlack": 0, "outputWhite": 255}),
                           track_matte(white, key_img)))
    head = shape(f"{name}: head (solid, under the hair)", start, end, smooth_path(HEAD), fill=[1, 1, 1, 1])
    return group(name, start, end, [white, key_img, head, body], TF(dx, 0, 0, 0, o=op))


# before the cut: an exact copy of the S2a camera at f150 (focus, zoom, roll, tilt and the shake at that instant)
fq2, ph2 = shake_params(s2a)
A2 = s2a.get('shake', 4)
f0x, f0y, z0, r0, tx0, ty0 = cam_state(s2a, 150)
rep_tilt = group("Silhouette flicker before the cut (S2a tilt at f150, copied)", 144, 150,
                 [silhouette("Silhouette flicker f144 (offset)", 144, 145.5, 100, dx=12),
                  silhouette("Silhouette flicker f149", 148.5, 150, 100)], TF(f0x, f0y, f0x, f0y))
rep_cam = group("Silhouette flicker before the cut (S2a camera at f150, copied)", 144, 150, [rep_tilt],
                TF(CX + sk_py(A2, fq2[0], ph2[0], 0), CY + sk_py(A2, fq2[1], ph2[1], 0), f0x, f0y, s=z0 * 100,
                   rot=r0 + sk_py(A2 * 0.035, fq2[2], ph2[2], 0)))
POSTFX.append(lambda: (prop_js(rep_tilt.id, 'rotationX', f"return {tx0:.4f};"), prop_js(rep_tilt.id, 'rotationY', f"return {ty0:.4f};")))
SCREENFX['S1d'] += [rep_cam, rect("Silhouette flash (white 35%) f149", 148.5, 150, 0, 0, W, H, [1, 1, 1, 0.35])]
# after the cut: inside the S2a camera, so it sits on him
TRACKED['S2a'] += [silhouette("Silhouette flicker f150 on Karp", 150, 151.5, 100),
                   silhouette("Silhouette flicker f153 on Karp (offset)", 153, 154.5, 70, dx=9)]

# ---- S2a: brackets, connector, ID card and the red name (all tracked; the camera punches into the face)
fx0_, fy0_, fx1_, fy1_, arm = 368, 694, 606, 982, 40
br_cmds = [M(fx0_, fy0_ + arm), L(fx0_, fy0_), L(fx0_ + arm, fy0_), M(fx1_ - arm, fy0_), L(fx1_, fy0_), L(fx1_, fy0_ + arm),
           M(fx1_, fy1_ - arm), L(fx1_, fy1_), L(fx1_ - arm, fy1_), M(fx0_ + arm, fy1_), L(fx0_, fy1_), L(fx0_, fy1_ - arm)]
brk = shape("S2a red brackets", 166, 215, br_cmds, stroke=RED, sw=3, trim_end=0)
POSTFX.append(lambda: keyframes(brk.id, 'trimEnd', [(0, fval(0), LIN), (ms(172) - ms(166), fval(100), kz('DRAW'))]))
fx_glow(brk, RED, 9, 0.8)
cz = cam_state(s2a, 196)[2]
# Card after the reference: above-right of the face, 360 x 372 px on screen, B&W head-and-shoulders photo,
# three 30 px mono rows, a red box behind "Company:" only. It pops from its bottom-left corner (SETTLE).
cx_p, cy_p = screen_to_plate(s2a, 196, 730, 430)
k_ = 1 / local_scale(s2a, 196, cx_p, cy_p)
CW, CHh = 360 * k_, 372 * k_
cl_, ct_ = cx_p - CW / 2, cy_p - CHh / 2
card_kids = []
rows = [("Name: Alex Karp", 181), ("Company: Palantir", 186), ("Role: CEO", 191)]
rs = 30 * k_
row_b = [ct_ + 284 * k_, ct_ + 318 * k_, ct_ + 352 * k_]
for i, (txt_, f0) in enumerate(rows):
    n = text(f"ID card row '{txt_.split(':')[0]}'", f0, 215, txt_[0], 'Mono', rs, cl_ + 16 * k_, row_b[i], UI_WHITE, "left")
    type_on(n, txt_, f0, 3)
    vox(n, 'ui')
    card_kids.append(n)
comp_w = tw('Mono', rs, "Company:")
card_kids.append(rect("ID card red box behind 'Company:'", 189, 215, cl_ + 11 * k_, row_b[1] - 0.84 * rs, comp_w + 10 * k_, 1.14 * rs, RED))
ph_x0, ph_y0, ph_w, ph_h = cl_ + 14 * k_, ct_ + 14 * k_, CW - 28 * k_, 228 * k_
photo_frame = rect("ID card photo frame (white)", 174, 215, ph_x0 - 2 * k_, ph_y0 - 2 * k_, ph_w + 4 * k_, ph_h + 4 * k_,
                   [0, 0, 0, 0], stroke=[0.92, 0.92, 0.92, 1], sw=2 * k_)
photo = image('a04', "ID card photo (B&W head and shoulders from A04)", 174, 215,
              tf=TF(ph_x0 + ph_w / 2, ph_y0 + ph_h / 2, 488, 790, s=(ph_w / 560) * 100))
# wipe from the right edge, clipped to the photo frame: the guide grows leftward from the frame's right edge
photo_guide = rect("ID card photo wipe (mask guide)", 174, 215, ph_x0 + ph_w, ph_y0, ph_w, ph_h, [1, 1, 1, 1])
photo_guide.spec["transform"]["anchorPoint"] = [ph_w, 0]
POSTFX.append(lambda: (
    mask(photo, photo_guide),
    prop_js(photo_guide.id, 'scaleX', f"return 100*rp(0,{8 / FPS:.4f},'SLIDE');"),
    effect(photo.id, {"type": "hueSaturation", "hue": 0, "lightness": 0, "saturation": -100}),
    effect(photo.id, {"type": "levels", "gamma": 1.35, "inputBlack": 8, "inputWhite": 185, "outputBlack": 0, "outputWhite": 255})))
card_kids += [photo_frame, photo_guide, photo]
card_frame = shape("ID card red frame", 172, 215, rect_path(cl_, ct_, cl_ + CW, ct_ + CHh), stroke=RED, sw=2.5 * k_, trim_end=0)
POSTFX.append(lambda: keyframes(card_frame.id, 'trimEnd', [(0, fval(0), LIN), (ms(178) - ms(172), fval(100), kz('DRAW'))]))
fx_glow(card_frame, RED, 10, 0.85)
card_kids.append(card_frame)
card_kids.append(rect("ID card panel", 172, 215, cl_, ct_, CW, CHh, [0.015, 0.015, 0.02, 0.86]))
card = group("S2a ID card (tracked, pops from its corner)", 172, 215, card_kids, TF(cl_, ct_ + CHh, cl_, ct_ + CHh))
pop(card, 5, 88)
lin = shape("S2a red connector line", 170, 215, [M(fx1_, fy0_), L(cl_ + 200 * k_, ct_ + CHh)], stroke=RED, sw=2, trim_end=0)
POSTFX.append(lambda: keyframes(lin.id, 'trimEnd', [(0, fval(0), LIN), (ms(176) - ms(170), fval(100), kz('DRAW'))]))
fx_glow(lin, RED, 8, 0.8)
TRACKED['S2a'] = TRACKED['S2a'] + [card, lin, brk]

# ---- S3a: IRS analysis desktop on the wall TV (frontal; TV screen x108-964, y504-962)
def tv_ui():
    X0, Y0, WW, HH = 108, 504, 856, 458
    s_, e_ = 285, 317
    kids = []
    for i in range(13):
        col = GREEN if i == 6 else [0.32, 0.35, 0.38, 1]
        kids.append(rect(f"TV dock icon {i+1}", s_, e_, X0 + 236 + i * 30, Y0 + HH - 34, 20, 20, col, rnd=5))
    kids.append(rect("TV dock", s_, e_, X0 + 224, Y0 + HH - 42, 404, 36, [0.10, 0.11, 0.12, 0.92], rnd=10))
    RX, RY, RW, RH = X0 + 486, Y0 + 40, 356, 360
    pct = text("TV progress percent", 292, e_, "0%", 'Mono', 14, RX + RW - 20, RY + 340, GREEN, "right")
    steps = {}
    for fr in range(292, e_ + 1):
        steps[ms(fr) - ms(292)] = f"{int(round(97 * EZ['DRIFT']((fr - 292) / (e_ - 292))))}%"
    POSTFX.append(lambda: keyframes(pct.id, 'textContent', [(t0, sval(v), HOLD) for t0, v in sorted(steps.items())]))
    fill = rect("TV progress fill", 292, e_, RX + 20, RY + 326, RW - 110, 10, GREEN)
    POSTFX.append(lambda: prop_js(fill.id, 'scaleX', f"return 97*rp(0,{(e_ - 292) / FPS:.4f},'DRIFT');"))
    track = rect("TV progress track", 292, e_, RX + 20, RY + 326, RW - 110, 10, [0.12, 0.16, 0.14, 1])
    lab = text("TV 'Analyzing tax returns...'", 291, e_, "Analyzing tax returns...", 'Mono', 16, RX + 20, RY + 310, UI_WHITE, "left")
    irs = text("TV 'IRS' wordmark", 289, e_, "IRS", 'ArchivoBlack', 118, RX + RW / 2, RY + 196, UI_WHITE, "center",
               (0, -capH('ArchivoBlack', 118) / 2))
    irs_sub = text("TV 'INTERNAL REVENUE SERVICE'", 289, e_, "INTERNAL REVENUE SERVICE", 'OutfitSemi', 13, RX + RW / 2,
                   RY + 252, UI_GREY, "center", tracking=180)
    pop(irs, 4, 108)
    vox(irs, 'ui')
    kids += [pct, fill, track, lab, irs, irs_sub]
    kids.append(rect("TV right window title bar", 289, e_, RX, RY, RW, 22, [0.08, 0.10, 0.09, 1]))
    kids.append(rect("TV right window", 289, e_, RX, RY, RW, RH, [0.02, 0.03, 0.025, 0.97], stroke=GREEN_DIM, sw=1.5))
    LX, LY, LW, LH = X0 + 14, Y0 + 40, 462, 360
    lines = [("analyst@gotham:~$ ingest --source irs/returns", 288, GREEN), ("[+] connecting to data lake ........ ok", 291, GREEN_DIM),
             ("[+] parsing tax returns ............ ok", 294, GREEN_DIM), ("[+] linking entities ............... ok", 297, GREEN_DIM),
             ("[+] scoring accounts ............... run", 300, GREEN_DIM), ("[+] building case files ............ run", 303, GREEN_DIM),
             ("analyst@gotham:~$ analyze --all", 306, GREEN)]
    for i, (ln, f0, col) in enumerate(lines):
        kids.append(text(f"TV terminal line {i+1}", f0, e_, ln, 'Mono', 13, LX + 14, LY + 46 + i * 21, col, "left"))
    cur = rect("TV cursor", 306, e_, LX + 14 + tw('Mono', 13, "analyst@gotham:~$ analyze --all "), LY + 46 + 6 * 21 - 11, 8, 14, GREEN)
    POSTFX.append(lambda: prop_js(cur.id, 'opacity', "return (Math.floor(t*4)%2==0)?100:0;"))
    kids.append(cur)
    kids.append(text("TV terminal title", 287, e_, "Terminal - analyst@gotham", 'Mono', 11, LX + LW / 2, LY + 15, UI_GREY, "center"))
    for j, c in enumerate([[0.9, 0.3, 0.3, 1], [0.9, 0.75, 0.3, 1], [0.35, 0.8, 0.4, 1]]):
        kids.append(rect(f"TV window button {j+1}", 287, e_, LX + 10 + j * 16, LY + 6, 10, 10, c, rnd=5))
    kids.append(rect("TV terminal title bar", 287, e_, LX, LY, LW, 22, [0.08, 0.10, 0.09, 1]))
    kids.append(rect("TV terminal window", 287, e_, LX, LY, LW, LH, [0.01, 0.02, 0.015, 0.97], stroke=GREEN_DIM, sw=1.5))
    kids.append(text("TV top bar clock", s_, e_, "Tue 22:17", 'Mono', 11, X0 + WW - 12, Y0 + 15, UI_WHITE, "right"))
    kids.append(text("TV top bar menu", s_, e_, "Applications   Places   Terminal", 'Mono', 11, X0 + 12, Y0 + 15, UI_WHITE, "left"))
    kids.append(rect("TV top bar", s_, e_, X0, Y0, WW, 22, [0.06, 0.07, 0.07, 1]))
    kids.append(rect("TV desktop", s_, e_, X0, Y0, WW, HH, [0.015, 0.02, 0.02, 1]))
    g = group("S3a TV screen UI (IRS analysis desktop)", s_, e_, kids)
    fx_glow(g, GREEN, 6, 0.25)
    return g


TRACKED['S3a'].append(tv_ui())

# ---- S3c: red tracking box that follows the tilted form, draws on f394-402
PAPER = [(145, 682), (704, 599), (966, 1382), (285, 1505)]
pcx = sum(p[0] for p in PAPER) / 4
pcy = sum(p[1] for p in PAPER) / 4
quad = [(x + (x - pcx) / math.hypot(x - pcx, y - pcy) * 14, y + (y - pcy) / math.hypot(x - pcx, y - pcy) * 14) for x, y in PAPER]
box2 = shape("S3c red tracking box", 394, 425, poly_path(quad), stroke=RED, sw=4, dashes=[20, 10], trim_end=0)
POSTFX.append(lambda: keyframes(box2.id, 'trimEnd', [(0, fval(0), LIN), (ms(402) - ms(394), fval(100), kz('DRAW'))]))
fx_glow(box2, RED, 10, 0.7)
TRACKED['S3c'].append(box2)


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


def glare(name, x, y, w, h, start, end):
    return rect(name, start, end, x, y, w, h, [1, 1, 1, 0],
                fill_paint={"type": "gradient", "gradientType": "linear", "start": [x, y], "end": [x + w * 0.7, y + h * 0.8],
                            "stops": [{"offset": 0, "color": [1, 1, 1, 0.15]}, {"offset": 1, "color": [1, 1, 1, 0]}]})


# ---- S4b: phone UI (frontal; screen x342-731, y662-1472): the 404 Media article, then a dark-mode map app
def pin_path(sz=1.0):
    k = sz
    return [M(0, 0), {"type": "cubicTo", "c1x": -4.0 * k, "c1y": -8.0 * k, "c2x": -13.0 * k, "c2y": -14.0 * k, "x": -13.0 * k, "y": -24.0 * k},
            {"type": "cubicTo", "c1x": -13.0 * k, "c1y": -32.0 * k, "c2x": -7.0 * k, "c2y": -38.0 * k, "x": 0.0, "y": -38.0 * k},
            {"type": "cubicTo", "c1x": 7.0 * k, "c1y": -38.0 * k, "c2x": 13.0 * k, "c2y": -32.0 * k, "x": 13.0 * k, "y": -24.0 * k},
            {"type": "cubicTo", "c1x": 13.0 * k, "c1y": -14.0 * k, "c2x": 4.0 * k, "c2y": -8.0 * k, "x": 0.0, "y": 0.0}, CL()]


PIN_RED = [0.93, 0.16, 0.20, 1.0]


def phone_ui():
    X0, Y0, WW, HH = 342, 662, 389, 810
    s_, mid, e_ = 458, 491, 530
    kids = [glare("S4b phone glare 15%", X0, Y0, WW, HH, s_, e_)]
    kids.append(text("Phone status time", s_, e_, "9:41", 'OutfitSemi', 15, X0 + 40, Y0 + 30, UI_WHITE, "left"))
    for i in range(4):
        kids.append(rect(f"Phone signal bar {i+1}", s_, e_, X0 + WW - 92 + i * 6, Y0 + 30 - 4 - i * 3, 4, 4 + i * 3, UI_WHITE))
    kids.append(rect("Phone battery", s_, e_, X0 + WW - 58, Y0 + 19, 28, 13, [0, 0, 0, 0], stroke=UI_WHITE, sw=1.5, rnd=3))
    kids.append(rect("Phone battery level", s_, e_, X0 + WW - 55, Y0 + 22, 19, 7, UI_WHITE, rnd=1))
    app = []
    # results card: floats above the caption line, slides up on "deport," (f512)
    cx0, cy0, cw, ch = X0 + 12, Y0 + 416, WW - 24, 196
    ck = [text("Map app card title", mid + 21, e_, "4 locations in this area", 'OutfitSemi', 17, cx0 + 16, cy0 + 40, UI_WHITE, "left"),
          text("Map app card subtitle", mid + 21, e_, "Updated 2 min ago", 'Outfit', 12, cx0 + 16, cy0 + 58, UI_GREY, "left")]
    for i, (num, street, dist) in enumerate([("1482", "Maple Ave", "0.3 mi"), ("77", "W 8th St", "0.6 mi"), ("2310", "Grand Ave", "1.1 mi")]):
        by = cy0 + 92 + i * 36
        ck.append(shape(f"Map app card row {i+1} pin", mid + 21, e_, pin_path(0.42), fill=PIN_RED, tf=TF(cx0 + 24, by + 2)))
        ck.append(rect(f"Map app card row {i+1} redaction", mid + 21, e_, cx0 + 40, by - 14, tw('Outfit', 15, num) + 6, 18, [0.0, 0.0, 0.0, 1]))
        ck.append(text(f"Map app card row {i+1} address", mid + 21, e_, f"{num} {street}", 'Outfit', 15, cx0 + 43, by, [0.90, 0.90, 0.92, 1], "left"))
        ck.append(text(f"Map app card row {i+1} distance", mid + 21, e_, dist, 'Outfit', 14, cx0 + cw - 16, by, UI_GREY, "right"))
        if i < 2:
            ck.append(rect(f"Map app card row {i+1} divider", mid + 21, e_, cx0 + 40, by + 12, cw - 56, 1, [0.22, 0.23, 0.25, 1]))
    ck.append(rect("Map app card handle", mid + 21, e_, cx0 + cw / 2 - 20, cy0 + 8, 40, 4, [0.40, 0.42, 0.45, 1], rnd=2))
    ck.append(rect("Map app card", mid + 21, e_, cx0, cy0, cw, ch, [0.095, 0.10, 0.115, 0.97], stroke=[0.20, 0.21, 0.23, 1], sw=1, rnd=18))
    card_ = group("Map app results card (slides up)", mid + 21, e_, ck)
    POSTFX.append(lambda: prop_js(card_.id, 'positionY', f"return 240*(1-rp(0,{8 / FPS:.4f},'SLIDE'));"))
    app.append(card_)
    # pins drop on the words ("people" f500, f504, "to" f509, "deport," f515), each with a red pulse
    PINS = [(X0 + 96, Y0 + 276), (X0 + 272, Y0 + 300), (X0 + 178, Y0 + 366), (X0 + 322, Y0 + 400)]
    for i, ((px_, py_), f0) in enumerate(zip(PINS, [500, 504, 509, 515])):
        ring = shape(f"Map app pin {i+1} pulse", f0, e_, ellipse=([0, 0], [64, 64]), stroke=PIN_RED, sw=2.5, tf=TF(px_, py_))
        POSTFX.append(lambda ring=ring: (
            prop_js(ring.id, 'scaleX', "const p=(t%0.9)/0.9;return 25+125*E.SETTLE(p);"),
            prop_js(ring.id, 'scaleY', "const p=(t%0.9)/0.9;return 25+125*E.SETTLE(p);"),
            prop_js(ring.id, 'opacity', "const p=(t%0.9)/0.9;return 85*(1-E.SETTLE(p));")))
        pin = group(f"Map app pin {i+1} (drops in)", f0, e_, [
            shape(f"Map app pin {i+1} dot", f0, e_, ellipse=([0, -24], [9, 9]), fill=[1, 1, 1, 1]),
            shape(f"Map app pin {i+1} body", f0, e_, pin_path(), fill=PIN_RED),
            shape(f"Map app pin {i+1} shadow", f0, e_, ellipse=([0, 1], [16, 6]), fill=[0, 0, 0, 0.5])], TF(px_, py_))
        POSTFX.append(lambda pin=pin, py_=py_: (
            prop_js(pin.id, 'positionY', f"return {py_}-26*(1-rp(0,{5 / FPS:.4f},'SETTLE'));"),
            prop_js(pin.id, 'scaleX', f"return 70+30*rp(0,{5 / FPS:.4f},'SETTLE');"),
            prop_js(pin.id, 'scaleY', f"return 70+30*rp(0,{5 / FPS:.4f},'SETTLE');")))
        app += [pin, ring]
    scan = rect("Map app scan line", mid, mid + 15, X0, Y0 + 140, WW, 3, [0.75, 0.85, 1.0, 0.9])
    POSTFX.append(lambda: prop_js(scan.id, 'positionY', f"return {Y0 + 140}+300*rp(0,{14 / FPS:.4f},'DRIFT');"))
    fx_glow(scan, [0.75, 0.85, 1.0, 1], 10, 0.6)
    app.append(scan)
    # header
    app.append(text("Map app search text", mid, e_, "Search neighborhood", 'Outfit', 14, X0 + 46, Y0 + 112, UI_GREY, "left"))
    app.append(shape("Map app search icon", mid, e_, ellipse=([X0 + 30, Y0 + 107], [12, 12]), stroke=UI_GREY, sw=1.5))
    app.append(rect("Map app search field", mid, e_, X0 + 16, Y0 + 90, WW - 32, 34, [0.12, 0.13, 0.15, 1], rnd=10))
    app.append(text("Map app title", mid, e_, "Locations", 'OutfitSemi', 22, X0 + 20, Y0 + 72, UI_WHITE, "left"))
    app.append(rect("Map app header", mid, e_, X0, Y0, WW, 136, [0.05, 0.06, 0.07, 0.96]))
    # the map: rotated street grid with blocks, wider main roads, a park, a river, a highway and street labels
    ang = math.radians(-14)
    ca, sa = math.cos(ang), math.sin(ang)
    mx, my = X0 + WW / 2, Y0 + HH / 2
    C = 54

    def G(u, v):
        return (mx + u * ca - v * sa, my + u * sa + v * ca)
    blocks_a, blocks_b, parks, majors, labels = [], [], [], [], []
    rnd_ = random.Random(21)
    for i in range(-6, 6):
        for j in range(-10, 10):
            cxm, cym = G((i + 0.5) * C, (j + 0.5) * C)
            if not (X0 - 50 < cxm < X0 + WW + 50 and Y0 + 100 < cym < Y0 + HH + 50):
                continue
            il = 7 if i % 4 == 0 else 2.5
            ir = 7 if (i + 1) % 4 == 0 else 2.5
            jt = 7 if j % 4 == 0 else 2.5
            jb = 7 if (j + 1) % 4 == 0 else 2.5
            quad_ = [G(i * C + il, j * C + jt), G((i + 1) * C - ir, j * C + jt), G((i + 1) * C - ir, (j + 1) * C - jb),
                     G(i * C + il, (j + 1) * C - jb)]
            if (i, j) in ((1, -6), (2, -6), (1, -5), (2, -5)):
                parks += poly_path(quad_)
            elif rnd_.random() < 0.5:
                blocks_a += poly_path(quad_)
            else:
                blocks_b += poly_path(quad_)
    for i in range(-8, 9):
        if i % 4 == 0:
            p0, p1 = G(i * C, -12 * C), G(i * C, 12 * C)
            q0, q1 = G(-8 * C, i * C), G(8 * C, i * C)
            majors += [M(*p0), L(*p1), M(*q0), L(*q1)]
    river = shape("Map app river", mid, e_, [M(X0 - 30, Y0 + 228), {"type": "cubicTo", "c1x": X0 + 110.0, "c1y": Y0 + 168.0,
                                                                     "c2x": X0 + 250.0, "c2y": Y0 + 262.0, "x": X0 + WW + 30.0, "y": Y0 + 196.0}],
                  stroke=[0.07, 0.12, 0.19, 1], sw=30, cap="butt")
    hwy = shape("Map app highway", mid, e_, [M(X0 - 30, Y0 + 560), {"type": "cubicTo", "c1x": X0 + 140.0, "c1y": Y0 + 500.0,
                                                                    "c2x": X0 + 240.0, "c2y": Y0 + 380.0, "x": X0 + WW + 30.0, "y": Y0 + 330.0}],
                stroke=[0.48, 0.38, 0.16, 1], sw=10, cap="butt")
    for nm_, txt_, (u, v), col in [("Maple Ave", "MAPLE AVE", (0.5 * C, -2.45 * C), [0.62, 0.64, 0.68, 1]),
                                   ("W 8th St", "W 8TH ST", (-2.6 * C, 0.55 * C), [0.62, 0.64, 0.68, 1]),
                                   ("Grand Ave", "GRAND AVE", (2.3 * C, 4.0 * C), [0.62, 0.64, 0.68, 1]),
                                   ("river", "Harlow River", (-1.6 * C, -5.55 * C), [0.38, 0.52, 0.72, 1]),
                                   ("park", "Lincoln Park", (1.55 * C, -5.2 * C), [0.40, 0.62, 0.44, 1])]:
        lx, ly = G(u, v)
        lt = text(f"Map app label '{nm_}'", mid, e_, txt_, 'OutfitSemi', 11, lx, ly, col, "center", tracking=60)
        lt.spec["transform"]["rotation"] = -14
        labels.append(lt)
    app += labels + [hwy,
                     shape("Map app main roads", mid, e_, majors, stroke=[0.34, 0.35, 0.38, 1], sw=6, cap="butt"),
                     river,
                     shape("Map app park", mid, e_, parks, fill=[0.07, 0.15, 0.09, 1]),
                     shape("Map app blocks (light)", mid, e_, blocks_a, fill=[0.125, 0.13, 0.14, 1]),
                     shape("Map app blocks (dark)", mid, e_, blocks_b, fill=[0.105, 0.11, 0.12, 1]),
                     rect("Map app streets (base)", mid, e_, X0, Y0, WW, HH, [0.20, 0.21, 0.23, 1])]
    app_g = group("S4b phone: map app", mid, e_, app)
    S_HEAD, S_SUM = (WW - 40) / 1580, (WW - 40) / 775
    b08r = {"x": 0, "y": 0, "width": 2540, "height": 700}
    head = image('b08', "B08 headline block", s_, mid, tf=TF(X0 + 20, Y0 + 150, s=S_HEAD * 100), rect=b08r, fit="stretch")
    summ = image('b08', "B08 summary paragraph", s_, mid, tf=TF(X0 + 20 - 1721 * S_SUM, Y0 + 300 - 286 * S_SUM, s=S_SUM * 100), rect=b08r, fit="stretch")
    sc = group("B08 page (scrolls)", s_, mid, [head, summ])
    POSTFX.append(lambda: prop_js(sc.id, 'positionY', f"return -140*rp(0.2,{(mid - s_) / FPS:.4f},'DRIFT');"))
    url = text("Phone URL", s_, mid, "404media.co", 'Outfit', 15, X0 + WW / 2, Y0 + 84, UI_WHITE, "center")
    pagebar = rect("Phone URL bar", s_, mid, X0 + 16, Y0 + 62, WW - 32, 32, [0.14, 0.15, 0.17, 1], rnd=10)
    page_g = group("S4b phone: 404 Media article", s_, mid, [url, pagebar, sc, rect("Phone page bg", s_, mid, X0, Y0, WW, HH, [0.02, 0.02, 0.025, 1])])
    kids += [app_g, page_g]
    return group("S4b phone screen UI", s_, e_, kids)


s4b = SH['S4b']
phone_out = group("S4b phone screen (matted to the screen pixels)", 458, 530, [phone_ui()])
mt4 = screen_matte(s4b, "phone")
TRACKED['S4b'] += [phone_out, mt4]
POSTFX.append(lambda: track_matte(phone_out, mt4))


# ---- S5a: six different desktops on the wall, each in the style of the user's example image (green on near-black):
# menu bar, a terminal printing a log, a window with a plain wordmark (no insignia) and a progress bar, and a dock.
# Layout alternates (terminal left / right), and every screen has its own wordmark, log, task and progress.
TERM_OK = [0.22, 0.72, 0.36, 1.0]
TERM_WHITE = [0.80, 0.85, 0.82, 1.0]
WALL = [
    # (box x, y, w, h), wordmark, task label, progress end %, terminal on the right, wordmark frame, log lines (text, kind)
    # (the wordmark window faces the middle of the wall on every screen)
    ((316, 598, 464, 262), "U.S. ARMY", "Fusing sensor feeds...", 78, False, 578,
     [("ops@army-node:~$ fuse --feeds all", 'p'), ("[+] radar ............... ok", 'o'), ("[+] drone video ......... ok", 'o'),
      ("[+] signals ............. ok", 'o'), ("[+] ground units ........ run", 'o'), ("FEED    SOURCE    STATUS", 'w'),
      ("4001    uav-07    live", 'w'), ("4002    sat-3     live", 'w'), ("ops@army-node:~$ track --live", 'p')]),
    ((28, 619, 248, 147), "MAVEN", "Tagging objects...", 64, False, 581,
     [("maven:~$ detect --stream uav-07", 'p'), ("[+] frames ........ 4,812", 'o'), ("[+] objects ........... 37", 'o'),
      ("[+] vehicles .......... 12", 'o'), ("[+] tagged ............ 29", 'o'), ("maven:~$ export --layer map", 'p')]),
    ((825, 622, 241, 145), "TITAN", "Uplinking...", 91, True, 583,
     [("titan:~$ link --sat 3 --ground", 'p'), ("[+] downlink .......... ok", 'o'), ("[+] decode ............ ok", 'o'),
      ("[+] geolocate ......... ok", 'o'), ("[+] relay to unit 4 ... run", 'o'), ("titan:~$ watch --area 09", 'p')]),
    ((825, 807, 235, 144), "VANTAGE", "Merging records...", 47, True, 585,
     [("vantage:~$ sync --units 1-40", 'p'), ("[+] personnel ......... ok", 'o'), ("[+] supply ............ ok", 'o'),
      ("[+] readiness ......... run", 'o'), ("UNIT    READY", 'w'), ("1-12    91%", 'w'), ("vantage:~$ report --daily", 'p')]),
    ((38, 806, 244, 145), "GOTHAM", "Linking entities...", 72, False, 580,
     [("gotham:~$ graph --expand 2", 'p'), ("[+] entities ...... 1,204", 'o'), ("[+] links ......... 3,977", 'o'),
      ("[+] watchlist hits ..... 6", 'o'), ("gotham:~$ open case 0417", 'p')]),
    ((347, 897, 365, 113), "AIP", "Planning routes...", 38, True, 587,
     [("aip:~$ plan --objective hold", 'p'), ("[+] options ........... 3", 'o'), ("[+] routes ............ 5", 'o'),
      ("aip:~$ rank --by risk", 'p')]),
]


def desktop(idx, box, word, label, pct_to, flip, fw, lines, s_=577, e_=627):
    x, y, w, h = box
    u, v = w / 100, h / 100
    nm = f"Wall {idx}"
    yi = y + 2.2 * v                            # inset from the screen's top edge (the matte trims the outer pixels)
    mb = max(8.0, 6.5 * v)                      # menu bar
    dock_h = max(8.0, 8.0 * v)
    top, bot = yi + mb + 3.5 * v, y + h - dock_h - 4.5 * v
    tx, tww = (x + 41 * u, 56 * u) if flip else (x + 3 * u, 55 * u)     # terminal window
    rx, rww = (x + 3 * u, 35 * u) if flip else (x + 61 * u, 36 * u)     # wordmark window
    tb = max(6.0, 6.0 * v)                      # window title bar
    ls = max(4.6, 3.2 * v)                      # terminal text size
    kids = []
    # dock
    dw = 46 * u
    dx0, dy0 = x + w / 2 - dw / 2, y + h - dock_h - 1.2 * v
    nic = 11
    isz = dock_h * 0.56
    gap_ = (dw - 2 * 2 * u - nic * isz) / (nic - 1)
    for i in range(nic):
        col = GREEN if i == (idx * 3) % nic else [0.32, 0.35, 0.38, 1]
        kids.append(rect(f"{nm} dock icon {i+1}", s_, e_, dx0 + 2 * u + i * (isz + gap_), dy0 + (dock_h - isz) / 2, isz, isz, col, rnd=isz * 0.25))
    kids.append(rect(f"{nm} dock", s_, e_, dx0, dy0, dw, dock_h, [0.10, 0.11, 0.12, 0.92], rnd=dock_h * 0.3))
    # wordmark window: plain wordmark, task label, progress bar and percent
    wh = bot - top
    ws = min(0.80 * rww / (tw('ArchivoBlack', 100, word) / 100), 0.24 * wh)
    wm = text(f"{nm} wordmark '{word}'", fw, e_, word, 'ArchivoBlack', ws, rx + rww / 2, top + 0.47 * wh, UI_WHITE, "center",
              (0, -capH('ArchivoBlack', ws) / 2))
    pop(wm, 4, 108)
    lab = text(f"{nm} task '{label}'", fw + 2, e_, label, 'Mono', ls * 1.05, rx + 3 * u, top + 0.73 * wh, UI_WHITE, "left")
    pct_w = tw('Mono', ls * 1.05, "100%") + 2.5 * u
    bx0, bw_ = rx + 3 * u, rww - 6 * u - pct_w
    bh = max(2.5, 2.4 * v)
    by0 = top + 0.80 * wh
    f1 = fw + 3
    fill = rect(f"{nm} progress fill", f1, e_, bx0, by0, bw_, bh, GREEN)
    POSTFX.append(lambda fill=fill, f1=f1, pct_to=pct_to: prop_js(fill.id, 'scaleX', f"return {pct_to}*rp(0,{(e_ - f1) / FPS:.4f},'DRIFT');"))
    pct = text(f"{nm} percent", f1, e_, "0%", 'Mono', ls * 1.05, rx + rww - 3 * u, by0 + bh, GREEN, "right")
    st = {ms(fr) - ms(f1): f"{int(round(pct_to * EZ['DRIFT']((fr - f1) / (e_ - f1))))}%" for fr in range(f1, e_ + 1)}
    POSTFX.append(lambda pct=pct, st=st: keyframes(pct.id, 'textContent', [(t0, sval(v_), HOLD) for t0, v_ in sorted(st.items())]))
    kids += [pct, fill, rect(f"{nm} progress track", f1, e_, bx0, by0, bw_, bh, [0.10, 0.17, 0.12, 1]), lab, wm]
    kids.append(rect(f"{nm} wordmark window", s_, e_, rx, top, rww, wh, [0.012, 0.022, 0.016, 0.97], stroke=GREEN, sw=max(1.0, 0.3 * u)))
    # terminal: one line prints every 2 frames, then a blinking cursor
    lh = ls * 1.5
    fit = int((wh - tb - ls) / lh)
    shown = lines[:fit]
    for i, (ln, kind) in enumerate(shown):
        col = GREEN if kind == 'p' else (TERM_OK if kind == 'o' else TERM_WHITE)
        kids.append(text(f"{nm} terminal line {i+1}", s_ + 1 + 2 * i + idx % 2, e_, ln, 'Mono', ls, tx + 2.5 * u, top + tb + ls * 1.35 + i * lh, col, "left"))
    last = shown[-1][0]
    cy_ = top + tb + ls * 1.35 + (len(shown) - 1) * lh
    cur = rect(f"{nm} cursor", s_ + 1 + 2 * len(shown) + idx % 2, e_, tx + 2.5 * u + tw('Mono', ls, last + " "), cy_ - ls * 0.8, ls * 0.55, ls * 0.95, GREEN)
    POSTFX.append(lambda cur=cur: prop_js(cur.id, 'opacity', "return (Math.floor(t*4)%2==0)?100:0;"))
    kids.append(cur)
    for j, c in enumerate([[0.9, 0.3, 0.3, 1], [0.9, 0.75, 0.3, 1], [0.35, 0.8, 0.4, 1]]):
        kids.append(rect(f"{nm} terminal button {j+1}", s_, e_, tx + 1.5 * u + j * tb * 0.75, top + tb * 0.28, tb * 0.45, tb * 0.45, c, rnd=tb * 0.25))
    kids.append(rect(f"{nm} terminal title bar", s_, e_, tx, top, tww, tb, [0.08, 0.10, 0.09, 1]))
    kids.append(rect(f"{nm} terminal window", s_, e_, tx, top, tww, wh, [0.008, 0.016, 0.012, 0.97], stroke=GREEN_DIM, sw=max(1.0, 0.3 * u)))
    # menu bar
    msz = max(4.4, mb * 0.52)
    kids.append(text(f"{nm} menu", s_, e_, "Applications   Places   Terminal", 'Mono', msz, x + 2.5 * u, yi + mb * 0.72, UI_WHITE, "left"))
    kids.append(text(f"{nm} clock", s_, e_, "Tue 22:17", 'Mono', msz, x + w - 2.5 * u, yi + mb * 0.72, UI_WHITE, "right"))
    kids.append(rect(f"{nm} menu bar", s_, e_, x, y, w, yi - y + mb, [0.055, 0.065, 0.06, 1]))
    kids.append(rect(f"{nm} desktop", s_, e_, x, y, w, h, [0.012, 0.018, 0.016, 1]))
    g = group(f"Wall screen {idx}: {word} desktop", s_, e_, kids)
    fx_glow(g, GREEN, 5, 0.22)
    return g


def wall_ui():
    return [desktop(i + 1, *cfg) for i, cfg in enumerate(WALL)]


s5a = SH['S5a']
mt5 = screen_matte(s5a, "wall screens")
walls = group("S5a wall screens (matted to the screen pixels)", 577, 627, wall_ui())
TRACKED['S5a'] += [walls, mt5]
POSTFX.append(lambda: track_matte(walls, mt5))

# ---- S6b: the Reuters/Euronews page (B11, the real screenshot) recomposed: the headline in three lines, the photo of Karp,
# then the article's first two lines with the quote marked by the highlighter as the voice says it (f710-724).
B11S_ = (1796, 2044)
rp_ = []
RH = 0.9
for i, (src, words_) in enumerate([((46, 128, 712, 230), "Ukraine is using"), ((722, 128, 1638, 230), "Palantir's software for"),
                                   ((44, 232, 895, 334), "'targeting,' CEO says")]):
    rp_ += page_crop('b11', B11S_, f"S6b headline line {i + 1} '{words_}'", 703, 737, src, (110, 250 + i * 95), RH)
rp_ += page_crop('b11', B11S_, "S6b photo of Karp", 703, 737, (48, 504, 1748, 1460), (115, 575), 0.5)
QS = 1.55
rp_ += page_crop('b11', B11S_, "S6b quote line 1 (article text)", 703, 737, (1092, 1872, 1530, 1917), (110, 1075), QS)
rp_ += page_crop('b11', B11S_, "S6b quote line 2 (article text)", 703, 737, (262, 1924, 594, 1969), (110, 1147), QS)
q1 = highlighter("S6b highlighter on the quote, line 1", 703, 737, 104, 1075 + 6, (1530 - 1092) * QS + 12, 58, 710, 8)
q2 = highlighter("S6b highlighter on the quote, line 2", 703, 737, 104, 1147 + 6, (594 - 262) * QS + 12, 58, 718, 6)
PAGES['S6b'] = [q1, q2] + rp_ + [rect("S6b page white", 703, 737, -1200, -1200, 3480, 4320, [0.985, 0.985, 0.98, 1])]

# ---- S6c: red targeting box on a trampled patch in the snow, drawn on "targeting" (f749-755), with inward ticks
TX0, TY0, TX1, TY1 = 650, 975, 805, 1100
tmx, tmy = (TX0 + TX1) / 2, (TY0 + TY1) / 2
tbox = shape("S6c red targeting box", 749, 757, rect_path(TX0, TY0, TX1, TY1), stroke=RED, sw=3, dashes=[14, 8], trim_end=0)
POSTFX.append(lambda: keyframes(tbox.id, 'trimEnd', [(0, fval(0), LIN), (ms(755) - ms(749), fval(100), kz('DRAW'))]))
fx_glow(tbox, RED, 10, 0.75)
ticks = shape("S6c targeting ticks", 752, 757, [M(tmx, TY0), L(tmx, TY0 + 18), M(tmx, TY1), L(tmx, TY1 - 18), M(TX0, tmy), L(TX0 + 18, tmy),
                                                 M(TX1, tmy), L(TX1 - 18, tmy)], stroke=RED, sw=3, cap="butt")
fx_glow(ticks, RED, 8, 0.7)
TRACKED['S6c'] += [ticks, tbox]

# ---- S6d: laptop screen plays B12 (Maven, 0:24.4-0:25.3), frontal, with glare
vid = Node("createFxVideoLayer", "S6d B12 Maven interface", 757, 784,
           {"transform": TF(228, 805), "source": {"assetId": "b12", "fit": "stretch",
                                                  "sourceRect": {"x": 0, "y": 0, "width": 612, "height": 362}},
            "sourceIntrinsicDuration": int(B12['durationMs']),
            "sourceRange": {"start": 24400, "duration": ms(784) - ms(757)}})
TRACKED['S6d'] += [glare("S6d laptop glare 15%", 228, 805, 612, 362, 757, 784), vid]

# ---- S7a: red light behind the stone (masked off stone and pedestal), rises with the colour f790-828
halo_shape = rect("S7a red halo glow", 790, 838, 518 - 520, 985 - 520, 1040, 1040, [0, 0, 0, 0],
                  fill_paint={"type": "gradient", "gradientType": "radial", "start": [520, 520], "end": [1040, 520],
                              "stops": [{"offset": 0, "color": RED[:3] + [1.0]}, {"offset": 0.5, "color": RED[:3] + [0.75]},
                                        {"offset": 0.78, "color": RED[:3] + [0.25]}, {"offset": 1, "color": RED[:3] + [0.0]}]})
halo = group("S7a red halo (behind the stone)", 790, 838, [halo_shape])
halo_guide = shape("S7a stone outline (mask guide)", 790, 838, ellipse=([518, 985], [556, 556]), fill=[1, 1, 1, 1])
pedestal_guide = rect("S7a pedestal (mask guide)", 790, 838, 120, 1200, 800, 800, [1, 1, 1, 1])
TRACKED['S7a'] += [halo, halo_guide, pedestal_guide]
BLEND[halo.id] = 'screen'
POSTFX.append(lambda: (masks(halo, [(halo_guide, "add", True, 6), (pedestal_guide, "intersect", True, 4)]),
                       prop_js(halo.id, 'opacity', f"return 55*rp(0,{38 / FPS:.4f},'DRIFT');")))

# ---- S8b: "THEY / CHOSE IT." heavy condensed grunge card, tracked so it rides out with the plate (f970, f971, f979)
TYPE_BLOCKS = []


def block_lines(prefix, lines, width, cy, fk, gap=0.14, end=None, red_words=(), cx=CX):
    """Justified block: every line set to the same width; each word hard-cuts in on its frame."""
    nodes = []
    sizes = [width / tw(fk, 100, " ".join(w for w, _ in ln)) * 100 for ln in lines]
    caps = [capH(fk, z) for z in sizes]
    total = sum(caps) + sum(c * gap for c in caps[1:])
    y = cy - total / 2
    for li, (ln, z) in enumerate(zip(lines, sizes)):
        y += caps[li] if li == 0 else caps[li] * (1 + gap)
        x = cx - width / 2
        for wd, f0 in ln:
            n = text(f"{prefix} '{wd}'", f0, end, wd, fk, z, x, y, RED if wd in red_words else WHITE, "left")
            nodes.append((n, wd in red_words))
            x += tw(fk, z, wd + " ")
    return nodes


s8b = SH['S8b']
card_nodes = []
c8x, c8y = screen_to_plate(s8b, 978, 506, 900)
z8 = local_scale(s8b, 978, c8x, c8y)
for n, _ in block_lines("S8b card", [[("THEY", 970)], [("CHOSE", 971), ("IT.", 979)]], 760 / z8, c8y, 'Anton', gap=0.10, end=997, cx=c8x):
    fx_shadow(n, 16, 0.6, 4)
    card_nodes.append(n)
card8 = group("S8b card type (grunge)", 970, 997, card_nodes)
vox(card8, 'grunge')
TRACKED['S8b'].append(card8)

# ---------------------------------------------------------------- shot groups
for s in SHOTS:
    s['red'] = s['tin'] in ('zoomland', 'redflash') or s['tout'] == 'zoom'


def build_shot(s):
    gs, ge = s['gs'], s['ge']
    cam_kids = []
    s['tilt_node'] = None
    if TRACKED[s['k']]:
        tg = group(f"{s['k']} TILT (overlays share the picture's tilt)", gs, ge, list(TRACKED[s['k']]), TF(CX, CY, CX, CY))
        cam_kids.append(tg)
        s['tilt_node'] = tg
    if s.get('dim', 0) > 0:
        cam_kids.append(rect(f"{s['k']} dim", gs, ge, -200, -200, W + 400, H + 400, [0, 0, 0, s['dim']]))
    if s['k'] in PAGES:
        cam_kids += PAGES[s['k']]
        s['plate'] = None
    else:
        plate = image(s['a'], f"{s['k']} {s['a'].upper()}", gs, ge)
        cam_kids.append(plate)
        s['plate'] = plate
    cam = group(f"{s['k']} CAMERA (focus, zoom, roll, shake)", gs, ge, cam_kids, TF(CX, CY, CX, CY))
    s['cam_node'] = cam
    kids = []
    if s['red']:
        ro = rect(f"{s['k']} red flash", gs, ge, 0, 0, W, H, RED)
        BLEND[ro.id] = 'color'
        kids.append(ro)
        s['red_overlay'] = ro
    kids += SCREENFX[s['k']]
    if s['tin'] == 'curved':
        sag = 190
        cmds = [M(-400, -1400), L(1480, -1400), L(1480, H - sag - 60), L(W, H - sag),
                {"type": "cubicTo", "c1x": 860.0, "c1y": 1985.0, "c2x": 220.0, "c2y": 1985.0, "x": 0.0, "y": float(H - sag)},
                L(-400, H - sag - 60), CL()]
        guide = shape(f"{s['k']} curved leading edge (mask guide)", gs, ge, cmds, fill=[1, 1, 1, 1])
        s['edge_guide'] = guide
        kids.append(guide)
    if s['tout'] == 'pullback':
        cg = shape(f"{s['k']} pull-back circle (mask guide)", gs, ge, ellipse=([0, 0], [412, 412]), fill=[1, 1, 1, 1],
                   tf=TF(CX, CY, s=600))
        s['circle_guide'] = cg
        kids.append(cg)
    if s['tin'] in ('whip', 'pushup', 'curved') or s['tout'] in ('whip', 'pushup'):
        fg = rect(f"{s['k']} frame (mask guide: the picture stops at its own frame edge)", gs, ge, 0, 0, W, H, [1, 1, 1, 1])
        kids.append(fg)
        POSTFX.append(lambda cam=cam, fg=fg: mask(cam, fg))
    kids.append(cam)
    g = group(f"{s['k']} SHOT {s['a'].upper()}", gs, ge, kids, TF(CX, CY, CX, CY))
    s['group'] = g
    return g


def camera_motion(s):
    cam = s['cam_node']
    gs = s['gs']
    keys = s['cam']
    Tk = [round((k[0] - gs) / FPS, 4) for k in keys]
    arr = lambda i: json.dumps([round(k[i], 3) for k in keys])
    head = f"const T={json.dumps(Tk)};const K={json.dumps([k[7] for k in keys])};"
    A_ = s.get('shake', 4)
    fq, ph = shake_params(s)
    prop_js(cam.id, 'anchorPointX', head + f"return seg(T,{arr(1)},K,t);")
    prop_js(cam.id, 'anchorPointY', head + f"return seg(T,{arr(2)},K,t);")
    zb = head + f"return 100*seg(T,{arr(3)},K,t);"
    if s.get('nudges'):
        # small zoom nudges on each pin drop: quick SETTLE in, DRIFT back out over 0.4 s
        nb = "+".join(f"nb({(n_ - gs) / FPS:.4f})" for n_ in s['nudges'])
        zb = head + ("const nb=(a)=>{const u=t-a;if(u<0||u>0.4)return 0;"
                     "return u<0.0667?E.SETTLE(u/0.0667):1-E.DRIFT((u-0.0667)/0.3333);};"
                     f"return 100*seg(T,{arr(3)},K,t)*(1+0.016*({nb}));")
    prop_js(cam.id, 'scaleX', zb)
    prop_js(cam.id, 'scaleY', zb)
    prop_js(cam.id, 'rotation', head + f"return seg(T,{arr(4)},K,t)+sk({A_ * 0.035:.3f},{json.dumps(fq[2])},{json.dumps(ph[2])});")
    if any(k[5] or k[6] for k in keys):
        for node in (s.get('plate'), s.get('tilt_node')):
            if node is None:
                continue
            for pt, i in (('anchorPointX', 1), ('positionX', 1), ('anchorPointY', 2), ('positionY', 2)):
                prop_js(node.id, pt, head + f"return seg(T,{arr(i)},K,t);")
            prop_js(node.id, 'rotationX', head + f"return seg(T,{arr(5)},K,t);")
            prop_js(node.id, 'rotationY', head + f"return seg(T,{arr(6)},K,t);")
    prop_js(cam.id, 'positionX', f"return {CX}+sk({A_},{json.dumps(fq[0])},{json.dumps(ph[0])});")
    prop_js(cam.id, 'positionY', f"return {CY}+sk({A_},{json.dumps(fq[1])},{json.dumps(ph[1])});")
    if s.get('plate') is not None:
        grade_plate(s, s['plate'])


def transition_offsets(s):
    """Whips move one frame width, push-ups and push-downs one frame height (each shot is clipped to its own frame)."""
    s['off_in'] = W if s['tin'] == 'whip' else (H if s['tin'] in ('pushup', 'curved') else None)
    s['off_out'] = W if s['tout'] == 'whip' else (H if s['tout'] == 'pushup' else None)


def transitions(s):
    g = s['group']
    D = (s['ge'] - s['gs']) / FPS
    head = f"const D={D:.4f};"
    To = {'zoom': 8, 'whip': 8, 'pushup': 8, 'pullback': 8}.get(s['tout'])
    if To:
        To = (s['ge'] - To - s['gs']) / FPS
    sc, px, py, rot, dblur = [], [], [], [], []
    if s['tin'] == 'zoomland':
        sc.append("(1+0.38*(1-rp(0,0.2,'SETTLE')))")
    if s['tin'] == 'punch':
        sc.append("(1+0.07*(1-rp(0,0.1667,'SETTLE')))")
    if s['tout'] == 'zoom':
        sc.append(f"(1+3.2*rp({To:.4f},{To + 8 / FPS:.4f},'LAUNCH'))")
    if s['tout'] == 'pullback':
        sc.append(f"(1-0.60*rp({To:.4f},{To + 8 / FPS:.4f},'SETTLE'))")
    if s['tin'] == 'whip':
        px.append(f"{s['off_in']:.0f}*(1-rp(0,0.2667,'WHIP'))")
        rot.append("-4*Math.sin(3.1416*rp(0,0.2667,'WHIP'))")
        dblur.append("70*vl(0,0.2667,'WHIP')/5")
    if s['tout'] == 'whip':
        px.append(f"-{s['off_out']:.0f}*rp({To:.4f},{To + 8 / FPS:.4f},'WHIP')")
        rot.append(f"-4*Math.sin(3.1416*rp({To:.4f},{To + 8 / FPS:.4f},'WHIP'))")
        dblur.append(f"70*vl({To:.4f},{To + 8 / FPS:.4f},'WHIP')/5")
    if s['tin'] == 'pushup':
        py.append(f"{s['off_in']:.0f}*(1-rp(0,0.2667,'WHIP'))")
        dblur.append("60*vl(0,0.2667,'WHIP')/5")
    if s['tout'] == 'pushup':
        py.append(f"-{s['off_out']:.0f}*rp({To:.4f},{To + 8 / FPS:.4f},'WHIP')")
        dblur.append(f"60*vl({To:.4f},{To + 8 / FPS:.4f},'WHIP')/5")
    if s['tin'] == 'curved':
        py.append(f"-{s['off_in']:.0f}*(1-rp(0,0.3333,'WHIP'))")
        dblur.append("60*vl(0,0.3333,'WHIP')/5")
    if sc:
        b = head + "return 100*" + "*".join(sc) + ";"
        prop_js(g.id, 'scaleX', b)
        prop_js(g.id, 'scaleY', b)
    if px:
        prop_js(g.id, 'positionX', head + f"return {CX}+" + "+".join(px) + ";")
    if py:
        prop_js(g.id, 'positionY', head + f"return {CY}+" + "+".join(py) + ";")
    if rot:
        prop_js(g.id, 'rotation', head + "return " + "+".join(rot) + ";")
    if dblur:
        horiz = 'whip' in (s['tin'], s['tout'])
        effect(g.id, {"type": "directionalBlur", "blurLength": 0, "direction": 90 if horiz else 0},
               {"blurLength": head + "return Math.min(120," + "+".join(dblur) + ");"})
    if s['tin'] == 'zoomland' or s['tout'] == 'zoom':
        rb = []
        if s['tin'] == 'zoomland':
            rb.append("38*(1-rp(0,0.2,'SETTLE'))")
        if s['tout'] == 'zoom':
            rb.append(f"40*rp({To:.4f},{To + 8 / FPS:.4f},'LAUNCH')")
        effect(g.id, {"type": "radialBlur", "amount": 0, "centerX": 0.5, "centerY": 0.5}, {"amount": head + "return " + "+".join(rb) + ";"})
    if s['tin'] == 'curved':
        effect(g.id, {"type": "bulge", "bulgeHeight": 0, "centerX": 0.5, "centerY": 1.0, "horizontalRadius": 0.8,
                      "verticalRadius": 0.14, "pinning": False}, {"bulgeHeight": "return 1.0*(1-rp(0,0.3333,'WHIP'));"})
        POSTFX.append(lambda g=g, gd=s['edge_guide']: (mask(g, gd, feather=3), prop_js(gd.id, 'positionY', "return t<0.3333?0:900;")))
    if s['tin'] == 'redflash' and s.get('plate') is not None:
        effect(s['plate'].id, {"type": "hueSaturation", "hue": 0, "lightness": 0, "saturation": -100},
               {"saturation": head + "return t<0.2?-100:-100*(1-rp(0.2,D,'DRIFT'));"})
        effect(g.id, {"type": "directionalBlur", "blurLength": 0, "direction": 0},
               {"blurLength": "return 80*(1-rp(0,0.2,'SETTLE'));"})
    if s['tout'] == 'pullback':
        cg = s['circle_guide']
        POSTFX.append(lambda g=g, cg=cg: (
            mask(g, cg, feather=24),
            prop_js(cg.id, 'scaleX', head + f"return 600-500*rp({To:.4f},{To + 8 / FPS:.4f},'SETTLE');"),
            prop_js(cg.id, 'scaleY', head + f"return 600-500*rp({To:.4f},{To + 8 / FPS:.4f},'SETTLE');")))
        prop_js(g.id, 'opacity', head + f"return t<{To + 5 / FPS:.4f}?100:100*(1-rp({To + 5 / FPS:.4f},{To + 8 / FPS:.4f},'DRAW'));")
    ro = s.get('red_overlay')
    if ro is not None:
        if s['tin'] == 'zoomland':
            ob = "88*(1-rp(0,0.2,'SETTLE'))"
        elif s['tin'] == 'redflash':
            ob = "92*(1-rp(0,0.2,'SETTLE'))"
        else:
            ob = f"88*rp({To:.4f},{To + 8 / FPS:.4f},'LAUNCH')"
        prop_js(ro.id, 'opacity', head + f"return {ob};")


# ---------------------------------------------------------------- display type (screen-fixed)
TYPE_IMPACT, TYPE_RED, CAPS = [], [], []

# Scene 1: "PALANTIR KNOWS / EVERYTHING / ABOUT YOU." hard cuts on the spoken words (f89, f101, f110, f128, f139)
for n, isred in block_lines("S1d block", [[("PALANTIR", 89), ("KNOWS", 101)], [("EVERYTHING", 110)], [("ABOUT", 128), ("YOU.", 139)]],
                            780, 570, 'ArchivoBlack', end=150, red_words=("YOU.",), cx=506):
    fx_edge(n)
    if isred:
        fx_red(n)
        TYPE_RED.append(n)
    else:
        fx_shadow(n, 22, 0.65, 6)
        TYPE_IMPACT.append(n)

# Scene 9: "I'D TAKE / THE HINT." cut on by line: "I'D TAKE" on "I'd" (f1089), "THE HINT." on "the" (f1099)
for n, isred in block_lines("S9d block", [[("I'D", 1089), ("TAKE", 1089)], [("THE", 1099), ("HINT.", 1099)]],
                            780, 940, 'ArchivoBlack', end=1110, red_words=("HINT.",), cx=506):
    if isred:
        fx_red(n)
        TYPE_RED.append(n)
    else:
        fx_shadow(n, 22, 0.65, 6)
        TYPE_IMPACT.append(n)

# Scene 3: "over" (f320) + "$130" on "hundred" (f328) + "MILLION" on "million" (f349), no partial figure; rides out with the push-up
NUM = "$130 MILLION"
nsz = 850 / tw('MonoXB', 100, NUM) * 100
over_ = text("S3b 'over'", 320, 380, "over", 'MonoBold', 60, 506 - 425, 800, WHITE, "left")
fx_shadow(over_, 14, 0.6, 3)
num_nodes = []
for a_, b_, f0 in [(0, 4, 328), (5, 12, 349)]:
    pc = NUM[a_:b_]
    n = text(f"S3b number '{pc}'", f0, 380, pc, 'MonoXB', nsz, 506 - 425 + tw('MonoXB', nsz, NUM[:a_]), 930, WHITE, "left")
    fx_shadow(n, 22, 0.7, 6)
    num_nodes.append(n)
g_num = group("S3b 'over $130 MILLION' (JetBrains Mono ExtraBold; rides out with the push-up)", 320, 380, [over_] + num_nodes)
vox(g_num, 'impact')
POSTFX.append(lambda: ride(g_num, 372, 'pushup_out', SH['S3b']['off_out']))

# Scene 2: two-tier title "one of its / first investors" (hard cuts f207, f209, f219), rides in with the whip
TS, TB = 60, 130
big_w = tw('OutfitXB', TB, "first investors")
t_small = text("S2b title 'one of its'", 207, 243, "one of its", 'OutfitSemi', TS, 506 - big_w / 2, 410, WHITE, "left")
t_first = text("S2b title 'first'", 209, 243, "first", 'OutfitXB', TB, 506 - big_w / 2, 548, WHITE, "left")
t_inv = text("S2b title 'investors'", 219, 243, "investors", 'OutfitXB', TB, 506 - big_w / 2 + tw('OutfitXB', TB, "first "), 548,
             WHITE, "left")
for n in (t_small, t_first, t_inv):
    fx_shadow(n, 18, 0.7, 4)
g_title = group("S2b two-tier title (Outfit; rides in with the whip)", 207, 243, [t_small, t_first, t_inv])
vox(g_title, 'impact')

# Scene 2: "the CIA's / venture fund." heavy label over the dark forest, cut on word by word (f246, f266, f272)
LB = 120
lab_nodes = []
for line_, y_ in [([("the CIA's", 246)], 1150), ([("venture", 266), ("fund.", 272)], 1288)]:
    lw = tw('OutfitXB', LB, " ".join(w for w, _ in line_))
    for i, (wd, f0) in enumerate(line_):
        pre_ = " ".join(x for x, _ in line_[:i]) + (" " if i else "")
        n = text(f"S2c label '{wd}'", f0, 285, wd, 'OutfitXB', LB, 506 - lw / 2 + tw('OutfitXB', LB, pre_), y_, WHITE, "left")
        fx_shadow(n, 18, 0.8, 4)
        lab_nodes.append(n)
lpw, lph = 1000, 420
lab_pad = rect("S2c soft dark pad under the label", 246, 285, 506 - lpw / 2, 1180 - lph / 2, lpw, lph, [0, 0, 0, 0],
               fill_paint={"type": "gradient", "gradientType": "radial", "start": [lpw / 2, lph / 2], "end": [lpw / 2, 0],
                           "stops": [{"offset": 0, "color": [0, 0, 0, 0.5]}, {"offset": 0.6, "color": [0, 0, 0, 0.3]},
                                     {"offset": 1, "color": [0, 0, 0, 0]}]})
g_label = group("S2c label 'the CIA's venture fund.' (Outfit ExtraBold)", 246, 285, lab_nodes + [lab_pad])
vox(g_label, 'impact')
POSTFX.append(lambda: ride(g_title, 207, 'whip_in', SH['S2b']['off_in']))

# Scene 7: "spy on people." reference red type below the slit (f896, f904, f910), brighter red on a near-black soft band
SP = 104
SP_RED = [1.0, 0.12, 0.15, 1.0]
sp_words = [("spy", 896), ("on", 904), ("people.", 910)]
sp_w = tw('ArchivoBlack', SP, "spy on people.")
spc = capH('ArchivoBlack', SP)
for i, (wd, f0) in enumerate(sp_words):
    pre_ = " ".join(x for x, _ in sp_words[:i]) + (" " if i else "")
    left = 506 - sp_w / 2 + tw('ArchivoBlack', SP, pre_)
    wdw = tw('ArchivoBlack', SP, wd)
    n = text(f"S7c red '{wd}'", f0, 923, wd, 'ArchivoBlack', SP, left + wdw / 2, 1420, SP_RED, "left", (wdw / 2, -spc / 2))
    fx_red(n, strong=True)
    pop(n)
    TYPE_RED.append(n)
band_h = spc + 300
band_top = 1426 - band_h / 2          # the text's cap-centre sits at y 1420 (its anchor)
pad = rect("S7c near-black soft band under the red line", 896, 923, -60, band_top, W + 120, band_h, [0, 0, 0, 0],
           fill_paint={"type": "gradient", "gradientType": "linear", "start": [(W + 120) / 2, 0], "end": [(W + 120) / 2, band_h],
                       "stops": [{"offset": 0, "color": [0, 0, 0, 0]}, {"offset": 0.28, "color": [0, 0, 0, 0.86]},
                                 {"offset": 0.72, "color": [0, 0, 0, 0.86]}, {"offset": 1, "color": [0, 0, 0, 0]}]})

# ---------------------------------------------------------------- captions (Space Mono on the dark box)
SPECIAL = {('L01', "There's"), ('L01', 'a'), ('L01', 'company'), ('L01', 'Palantir'), ('L01', 'knows'), ('L01', 'everything'),
           ('L01', 'about'), ('L01', 'you.'), ('L02', 'one'), ('L02', 'of'), ('L02', 'its'),
           ('L02', 'first'), ('L02', 'investors'), ('L02', 'the'), ('L02', "CIA's"), ('L02', 'venture'), ('L02', 'fund.'),
           ('L03', 'IRS'), ('L03', 'over'), ('L03', 'a'), ('L03', 'hundred'), ('L03', 'and'), ('L03', 'thirty'),
           ('L03', 'million'), ('L03', 'dollars'), ('L07', 'spy'), ('L07', 'on'), ('L07', 'people.'), ('L08', 'They'),
           ('L08', 'chose'), ('L08', 'it.'), ('L09', "I'd"), ('L09', 'take'), ('L09', 'the'), ('L09', 'hint.')}
CUTS = [52, 86, 150, 207, 243, 285, 317, 372, 425, 458, 530, 577, 619, 639, 664, 703, 737, 757, 784, 828, 893, 923, 967, 989,
        1022, 1055, 1086, 1110]


def cap_y(f):
    return 1363      # one caption line for the whole reel


def cap_box(f):
    return 0.86 if (52 <= f < 86 or 703 <= f < 737) else 0.55


cap_items = []
for i, w in enumerate(WORDS):
    if (w['line'], w['word']) in SPECIAL:
        continue
    cap_items.append(dict(f=w['f'], word=w['word'], line=w['line'], i=i))
for c in cap_items:
    nxt = WORDS[c['i'] + 1]['f'] if c['i'] + 1 < len(WORDS) else TOTAL_F
    end = nxt
    if c['i'] + 1 >= len(WORDS) or WORDS[c['i'] + 1]['line'] != c['line']:
        last = WORDS[c['i']]
        end = min(nxt, round(last['end'] * FPS) + 6)
    after = [k for k in CUTS if k > c['f']]
    if after and end > after[0] and cap_y(c['f']) != cap_y(after[0]):
        end = after[0]
    c['end'] = max(end, c['f'] + 2)
merged = []
k = 0
while k < len(cap_items):
    c = dict(cap_items[k])
    while (c['end'] - c['f'] < 5 and k + 1 < len(cap_items) and cap_items[k + 1]['line'] == c['line']
           and cap_items[k + 1]['i'] == cap_items[k]['i'] + 1 and cap_y(cap_items[k + 1]['f']) == cap_y(c['f'])):
        k += 1
        c['word'] = c['word'] + " " + cap_items[k]['word']
        c['end'] = cap_items[k]['end']
    merged.append(c)
    k += 1
cap_size = 54
cap_capH = capH('SpaceMono', cap_size)
for c in merged:
    cy = cap_y(c['f'])
    t_ = text(f"caption '{c['word']}'", c['f'], c['end'], c['word'], 'SpaceMono', cap_size, CX, cy + cap_capH / 2, CAP_WHITE)
    g = group(f"caption box '{c['word']}' {c['line']}", c['f'], c['end'], [t_])
    alpha = cap_box(c['f'])
    POSTFX.append(lambda g=g, alpha=alpha: POST.append({"type": "updateGroupLayer", "compositionId": "main", "layerId": g.id,
                                                        "values": {"paddingTop": 1, "paddingBottom": 11, "paddingLeft": 14,
                                                                   "paddingRight": 14, "fillEnabled": True, "fillColor": [0, 0, 0, alpha]}}))
    CAPS.append(g)

# ---------------------------------------------------------------- finish and assembly
map_layer = image('a22', "TEXTURE MAP for the type shader (A22; consumed, not painted)", 0, TOTAL_F)
MAP_LAYER.append(map_layer)
grain = adjustment("FINISH grain (steps at 20 fps)", 0, TOTAL_F)
halftone = adjustment("FINISH halftone dot screen", 0, TOTAL_F)
vign = rect("FINISH hard vignette", 0, TOTAL_F, 0, 0, W, H, [0, 0, 0, 0],
            fill_paint={"type": "gradient", "gradientType": "radial", "start": [CX, CY], "end": [CX + 1101, CY],
                        "stops": [{"offset": 0, "color": [0, 0, 0, 0]}, {"offset": 0.45, "color": [0, 0, 0, 0]},
                                  {"offset": 0.72, "color": [0, 0, 0, 0.38]}, {"offset": 1, "color": [0, 0, 0, 0.85]}]})
edge = adjustment("FINISH edge blur", 0, TOTAL_F)
bottom = rect("FINISH bottom darkening", 0, TOTAL_F, 0, 0, W, H, [0, 0, 0, 0],
              fill_paint={"type": "gradient", "gradientType": "linear", "start": [CX, 1250], "end": [CX, 1920],
                          "stops": [{"offset": 0, "color": [0, 0, 0, 0]}, {"offset": 1, "color": [0, 0, 0, 0.18]}]})
lift = adjustment("FINISH lift (levels)", 0, TOTAL_F)
black_end = rect("END hard stop to black", 1110, TOTAL_F, 0, 0, W, H, [0, 0, 0, 1])

g_caps = group("TYPE captions (Space Mono)", 0, TOTAL_F, CAPS)


def span_group(name, nodes, preset):
    gs_ = min(n.start for n in nodes)
    ge_ = max(n.end for n in nodes)
    g = group(name, gs_, ge_, nodes)
    vox(g, preset)
    return g


TYPE_GROUPS = [span_group("TYPE impact block, Scene 1 (Archivo Black)", [n for n in TYPE_IMPACT if n.start < 300], 'impact'),
               span_group("TYPE impact block, Scene 9 (Archivo Black)", [n for n in TYPE_IMPACT if n.start > 1000], 'impact'),
               span_group("TYPE red 'YOU.' (Archivo Black)", [n for n in TYPE_RED if n.start < 300], 'red'),
               span_group("TYPE red 'spy on people.' (Archivo Black)", [n for n in TYPE_RED if 800 < n.start < 1000] + [pad], 'red'),
               span_group("TYPE red 'HINT.' (Archivo Black)", [n for n in TYPE_RED if n.start > 1000], 'red')]

shot_groups = {s['k']: build_shot(s) for s in SHOTS}
order = [s['k'] for s in SHOTS][::-1]
i7, i8 = order.index('S7c'), order.index('S8a')
order[i7], order[i8] = order[i8], order[i7]
master_kids = [grain, halftone, vign, edge, bottom, lift, black_end] + TYPE_GROUPS + [g_caps, g_num, g_title, g_label] + \
              [shot_groups[k] for k in order] + [rect("BG black", 0, TOTAL_F, 0, 0, W, H, [1, 0, 1, 1] if DEBUG_COVERAGE else [0, 0, 0, 1])]
if DEBUG_COVERAGE:
    for n_ in (grain, halftone, vign, edge, bottom, lift, black_end):
        n_.spec["transform"]["opacity"] = 0
master = group("MASTER (picture steps at 20 fps like the reference)", 0, TOTAL_F, master_kids)
for n in [master, map_layer]:
    n.emit()
vo = nid()
A.append({"type": "createFxAudioLayer", "compositionId": "main", "layerId": vo, "name": "VO processed 110%",
          "activeRange": {"start": 0, "duration": VO_MS}, "sourceRange": {"start": 0, "duration": VO_MS},
          "sourceIntrinsicDuration": VO_MS, "source": {"assetId": "vo"}, "volume": 1.0,
          "metadata": {"isAiEdit": False, "modality": "voiceover", "source": "uploaded", "sourceName": "VO_processed_110.wav"}})
A.append({"type": "updateFxComposition", "compositionId": "main", "startTimeMs": 0, "durationMs": 37167})

effect(master.id, {"type": "posterizeTime", "frameRate": 20})
effect(grain.id, {"type": "grain", "amount": 0.32, "size": 1.3, "softness": 0.2, "seed": 1, "aspectRatio": 1},
       {"seed": "return Math.floor(t*30)%997+1;"})
PAGE_T = "const P=(t>=1.7333&&t<2.8667)||(t>=23.4333&&t<24.5667);"   # the two white article pages
effect(halftone.id, {"type": "customShader", "name": "halftoneScreen",
                     "description": "Fine dark round-dot screen over everything below, 7 px pitch at 1080 px wide.",
                     "wgsl": open(f'{WORK}/calib/halftone.wgsl').read(),
                     "params": [{"name": "pitch", "description": "Dot pitch in pixels on a 1080-wide canvas.", "min": 2, "max": 40, "default": 7},
                                {"name": "strength", "description": "How dark the dots are, 0..1.", "min": 0, "max": 1, "default": 0.18}],
                     "textureInputs": []}, {"strength": PAGE_T + "return P?0.06:0.18;"})
if not DEBUG_COVERAGE:
    prop_js(vign.id, 'opacity', PAGE_T + "return P?50:100;")
effect(edge.id, {"type": "customShader", "name": "edgeBlur",
                 "description": "Sharp centre, blur growing toward the frame edges on an elliptical falloff (13-tap disk).",
                 "wgsl": open(f'{WORK}/shaders/edge_blur.wgsl').read(),
                 "params": [{"name": "radius", "description": "Blur radius at the edges, pixels on a 1080-wide canvas.", "min": 0, "max": 40, "default": 13},
                            {"name": "inner", "description": "Ellipse distance where the blur starts (1 = sharp-area ellipse edge).", "min": 0, "max": 3, "default": 0.85},
                            {"name": "outer", "description": "Ellipse distance where the blur reaches full radius.", "min": 0, "max": 3, "default": 1.45}],
                 "textureInputs": []}, {"radius": PAGE_T + "return P?7:13;"})
effect(lift.id, {"type": "levels", "gamma": 1, "inputBlack": 0, "inputWhite": 255, "outputBlack": 10, "outputWhite": 255})
for s in SHOTS:
    transition_offsets(s)
for s in SHOTS:
    camera_motion(s)
    transitions(s)
for fn in POSTFX:
    fn()
POST.append({"type": "addFxMixerEffect", "compositionId": "main",
             "effect": {"id": 7001, "enabled": True,
                        "effect": {"type": "limiter", "inputDb": 2.0, "ceilingDb": -1.5, "releaseMs": 80,
                                   "lookaheadMs": 5, "stereoLink": 1, "truePeak": True}}})

actions = A + POST
json.dump(actions, open(f'{WORK}/build-actions.json', 'w'))
print('actions', len(actions), 'layers', _ids[0])
r = subprocess.run([T, 'project', 'apply', '--project', PROJ, '--actions', f'{WORK}/build-actions.json'], capture_output=True, text=True)
if r.returncode != 0:
    print(r.stdout[-4000:], r.stderr[-4000:])
    raise SystemExit('apply failed')
res = json.loads([l for l in r.stdout.splitlines() if l.startswith('{')][-1])
print('applied', res.get('appliedActions'), 'warnings', res.get('warnings'))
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
