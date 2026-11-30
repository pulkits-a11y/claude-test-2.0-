#!/usr/bin/env python3
"""Palantir reel, revision 3: rebuilt motion system after the user's notes (reference: Video-24290.mp4).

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
rising/stacking word animations, Inter.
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
END_CUT = 1110          # hard cut to black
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
              'ArchivoLight': 'Archivo-Light.ttf', 'Archivo': 'Archivo-Regular.ttf', 'ArchivoSemi': 'Archivo-SemiBold.ttf',
              'Mono': 'JetBrainsMono-Regular.ttf', 'MonoBold': 'JetBrainsMono-Bold.ttf', 'SpaceMono': 'SpaceMono-Regular.ttf'}
FONT = {}
for k, f in FONT_FILES.items():
    r = run(['project', 'import-font', '--project', PROJ, '--file', f'{SRC}/fonts/{f}'])
    FONT[k] = (r['fontFamily'], r['fontStyle'], f'{SRC}/fonts/{f}')

# The Drive files A01-A06 are named in a different order from the plan's IDs; mapped by content.
DRIVE_FILE = {'A01': 'A04', 'A02': 'A02', 'A03': 'A01', 'A04': 'A03', 'A05': 'A06', 'A06': 'A05'}
# Replacement stills supplied by the user (revision 3 + new images)
NEW_PLATES = {'A05': 'new/A05-investors-v2', 'A16': 'new/A16-karp-interview-v2', 'A21': 'new/A21-hooded-figure-v2'}
for i in range(1, 28):
    pid = f'A{i:02d}'
    run(['project', 'import-asset', '--project', PROJ, '--file', f"{SRC}/A/{NEW_PLATES.get(pid, DRIVE_FILE.get(pid, pid))}.png",
         '--asset-id', pid.lower(), '--kind', 'image'])
for b in ['B01', 'B08', 'B11']:
    run(['project', 'import-asset', '--project', PROJ, '--file', f'{SRC}/B/{b}.png', '--asset-id', b.lower(), '--kind', 'image'])
run(['project', 'import-asset', '--project', PROJ, '--file', f'{SRC}/B/IRS-logo-white.png', '--asset-id', 'irs_logo', '--kind', 'image'])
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


def fx_red(n):
    """Reference red type: inner bevel, a hard dark-red extrusion shadow, a soft drop shadow and a red glow."""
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


def ride(g, f_from, kind):
    """Screen-fixed type that travels with its shot's transition (same curve and timing as the picture)."""
    rel = (f_from - g.start) / FPS
    if kind == 'pushup_out':
        prop_js(g.id, 'positionY', f"return -1920*rp({rel:.4f},{rel + 8 / FPS:.4f},'WHIP');")
        effect(g.id, {"type": "directionalBlur", "blurLength": 0, "direction": 0},
                      {"blurLength": f"return Math.min(120,60*vl({rel:.4f},{rel + 8 / FPS:.4f},'WHIP')/5);"})
    if kind == 'whip_in':
        prop_js(g.id, 'positionX', f"return 1080*(1-rp({rel:.4f},{rel + 8 / FPS:.4f},'WHIP'));")
        effect(g.id, {"type": "directionalBlur", "blurLength": 0, "direction": 90},
                      {"blurLength": f"return Math.min(120,70*vl({rel:.4f},{rel + 8 / FPS:.4f},'WHIP')/5);"})


# ---------------------------------------------------------------- shots and camera paths
# Camera keys: (absolute frame, focus x, focus y, zoom, roll deg, tiltX deg, tiltY deg, easing INTO this key).
# Focus = the plate point held at frame centre. Keys before/after the shot keep it moving on its first/last frame.
SHOTS = [
    # Each shot has its own camera language (team note: the uniform drift + shake felt repetitive).
    # move: what the camera does; shake: amplitude in px (0 = none); sstyle: 'hand' (handheld), 'float'
    # (slow gimbal sway), 'car' (in-car vibration). Tilt (rotationX/Y) is used on a few shots only.
    dict(k='S1a', a='a01', gs=0, ge=30, tin='hard', tout='zoom', shake=0, grade='cold', move='accelerating push into the window',
         cam=[(-6, 545, 1010, 1.16, 0, 0, 0, 'DRIFT'), (30, 527, 823, 1.46, 0, 0, 0, 'LAUNCH')]),
    dict(k='S1b', a='a02', gs=30, ge=52, tin='zoomland', tout='hard', shake=0, grade='warm', move='CCTV: locked, digital zoom step as the box locks',
         cam=[(30, 600, 1000, 1.20, 0, 0, 0, 'DRIFT'), (38, 600, 1000, 1.20, 0, 0, 0, 'DRIFT'), (43, 606, 972, 1.36, 0, 0, 0, 'PUNCH'),
              (60, 606, 970, 1.37, 0, 0, 0, 'DRIFT')]),
    dict(k='S1c', a='page_b01', gs=52, ge=86, tin='punch', tout='hard', shake=0, page=True, move='truck along the headline',
         cam=[(52, 400, 845, 1.30, 0, 0, 0, 'DRIFT'), (58, 410, 845, 1.31, 0, 0, 0, 'DRIFT'),
              (72, 760, 848, 1.34, 0, 0, 0, 'DRIFT'), (92, 560, 840, 1.12, 0, 0, 0, 'DRIFT')]),
    dict(k='S1d', a='a03', gs=86, ge=150, tin='hard', tout='hard', shake=1.5, sstyle='float', grade='cold', dim=0.30,
         move='slow push into the eye', cam=[(80, 655, 1050, 1.12, 0, 0, 0, 'DRIFT'), (156, 640, 1000, 1.26, 0, 0, 0, 'DRIFT')]),
    dict(k='S2a', a='a04', gs=150, ge=215, tin='hard', tout='whip', shake=3, sstyle='hand', grade='cold',
         move='handheld stage camera, punch-in on the face',
         cam=[(150, 520, 1080, 1.10, -0.6, 0, 0, 'DRIFT'), (157, 515, 1062, 1.12, -0.5, 0, 0, 'DRIFT'),
              (180, 478, 845, 1.42, 0.3, 0, 0, 'PUNCH'), (225, 470, 825, 1.48, 0.6, 0, 0, 'DRIFT')]),
    dict(k='S2b', a='a05', gs=207, ge=243, tin='whip', tout='hard', shake=0, grade='cold', dim=0.12, move='lateral truck across the table',
         cam=[(200, 612, 1080, 1.22, 0, 0, 0, 'DRIFT'), (250, 468, 1060, 1.22, 0, 0, 0, 'DRIFT')]),
    dict(k='S2c', a='a06', gs=243, ge=295, tin='redflash', tout='curvedstay', shake=0, grade='cold', move='slow aerial pull-out',
         cam=[(240, 560, 860, 1.42, 0, 0, 0, 'DRIFT'), (300, 540, 900, 1.16, 0, 0, 0, 'DRIFT')]),
    dict(k='S3a', a='a08', gs=285, ge=317, tin='curved', tout='hard', shake=0, grade='cold', move='locked frontal, slight push',
         cam=[(285, 536, 790, 1.14, 0, 0, 0, 'DRIFT'), (325, 536, 772, 1.20, 0, 0, 0, 'DRIFT')]),
    dict(k='S3b', a='a07', gs=317, ge=380, tin='hard', tout='pushup', shake=0, grade='cold', dim=0.10, move='dolly push down the aisle',
         cam=[(310, 640, 1000, 1.12, 0, 0, 0, 'DRIFT'), (385, 700, 960, 1.52, 0, 0, 0, 'DRIFT')]),
    dict(k='S3c', a='a09', gs=372, ge=425, tin='pushup', tout='hard', shake=0, grade='warm', dim=0.08, move='overhead slow rotation',
         cam=[(372, 540, 1060, 1.16, -3.0, 0, 0, 'DRIFT'), (432, 560, 1010, 1.28, 1.5, 0, 0, 'DRIFT')]),
    dict(k='S4a', a='a10', gs=425, ge=458, tin='hard', tout='hard', shake=0, grade=None, move='drone: slow orbit, digital zoom step',
         cam=[(420, 560, 980, 1.16, -1.5, 0, 0, 'DRIFT'), (436, 590, 1000, 1.18, -0.9, 0, 0, 'DRIFT'),
              (441, 690, 1085, 1.40, -0.6, 0, 0, 'PUNCH'), (465, 700, 1090, 1.44, 0.8, 0, 0, 'DRIFT')]),   # zoom step centres the target car
    dict(k='S4b', a='a11', gs=458, ge=530, tin='hard', tout='hard', shake=2.2, sstyle='car', grade='cold', move='in-car, slow push on the phone',
         cam=[(450, 537, 1110, 1.08, 0, 0, 0, 'DRIFT'), (540, 537, 1060, 1.17, 0, 0, 0, 'DRIFT')]),
    dict(k='S4c', a='a12', gs=530, ge=577, tin='hard', tout='hard', shake=0, grade='cold', move='lateral truck along the chairs',
         cam=[(525, 520, 1200, 1.40, 0, 0, 0, 'DRIFT'), (585, 680, 1200, 1.40, 0, 0, 0, 'DRIFT')]),
    dict(k='S5a', a='a13', gs=577, ge=627, tin='hard', tout='whip', shake=0, grade='cold', move='dolly push toward the screens',
         cam=[(570, 547, 820, 1.07, 0, 0, 0, 'DRIFT'), (632, 547, 770, 1.22, 0, 0, 0, 'DRIFT')]),
    dict(k='S5b', a='a15', gs=619, ge=639, tin='whip', tout='hard', shake=0, grade='cold', move='crane up the hospital',
         cam=[(612, 520, 1180, 1.25, 0, 0, 0, 'DRIFT'), (645, 520, 900, 1.25, 0, 0, 0, 'DRIFT')]),
    dict(k='S5c', a='a14', gs=639, ge=664, tin='hard', tout='hard', shake=0, grade='cold', move="locked one-point, snap zoom on 'NHS.'",
         cam=[(635, 700, 980, 1.12, 0, 0, 0, 'DRIFT'), (642, 700, 980, 1.12, 0, 0, 0, 'DRIFT'), (648, 760, 975, 1.34, 0, 0, 0, 'PUNCH'),
              (670, 762, 975, 1.36, 0, 0, 0, 'DRIFT')]),
    dict(k='S6a', a='a16', gs=664, ge=703, tin='hard', tout='hard', shake=0, grade='neutral', move='locked interview framing, slow push',
         cam=[(660, 600, 900, 1.10, 0, 0, 0, 'DRIFT'), (710, 620, 800, 1.20, 0, 0, 0, 'DRIFT')]),     # new Karp, face at (650, 700)
    dict(k='S6b', a='page_b11', gs=703, ge=749, tin='hard', tout='hard', shake=0, page=True, move='scroll down the page',
         cam=[(700, 540, 690, 1.00, 0, 0, 0, 'DRIFT'), (755, 540, 765, 1.06, 0, 0, 0, 'DRIFT')]),
    dict(k='S6c', a='a17', gs=749, ge=760, tin='hard', tout='hard', shake=0, grade='cold', dim=0.22, move='top-down drone, quick rotation',
         cam=[(745, 640, 1000, 1.24, -3.0, 0, 0, 'DRIFT'), (765, 640, 1000, 1.32, 2.0, 0, 0, 'DRIFT')]),   # reticle crater near centre
    dict(k='S6d', a='a18', gs=760, ge=784, tin='hard', tout='hard', shake=0, grade='cold', move='push toward the laptop screen',
         cam=[(755, 535, 1060, 1.10, 0, 0, 0, 'DRIFT'), (790, 535, 1000, 1.30, 0, 0, 0, 'DRIFT')]),
    dict(k='S7a', a='a19', gs=784, ge=838, tin='redflash', tout='curvedstay', shake=0, grade='stone', lift=45, move='slow orbit around the stone',
         cam=[(780, 470, 1060, 1.12, -2.2, 0, -4, 'DRIFT'), (840, 570, 1000, 1.24, 2.2, 0, 4, 'DRIFT')]),
    dict(k='S7b', a='a21', gs=828, ge=893, tin='curved', tout='hard', shake=2, sstyle='float', grade='stone', lift=45,
         move='slow push and tilt down to the hands', cam=[(828, 560, 960, 1.10, 0, 0, 0, 'DRIFT'), (898, 565, 1060, 1.32, 0, 0, 0, 'DRIFT')]),
    dict(k='S7c', a='a20', gs=893, ge=931, tin='hard', tout='pullback', shake=7, sstyle='hand', grade='stone', lift=45, dim=0.10,
         move='violent handheld push', cam=[(888, 620, 900, 1.15, -1.5, 3, -3, 'DRIFT'), (923, 628, 810, 1.55, 1.2, -2, 2, 'DRIFT'),
                                              (935, 628, 800, 1.60, 1.5, -2, 2, 'DRIFT')]),
    dict(k='S8a', a='a23', gs=923, ge=967, tin='hard', tout='hard', shake=0, grade='cold', lift=45, move='locked, almost still',
         cam=[(923, 537, 918, 1.06, 0, 0, 0, 'DRIFT'), (972, 537, 925, 1.10, 0, 0, 0, 'DRIFT')]),
    dict(k='S8b', a='a22', gs=967, ge=997, tin='hard', tout='pushup', shake=0, grade=None, lift=0, move='static card',
         cam=[(962, 540, 960, 1.07, 0, 0, 0, 'DRIFT'), (1002, 542, 956, 1.09, 0, 0, 0, 'DRIFT')]),
    dict(k='S9a', a='a24', gs=989, ge=1022, tin='pushup', tout='hard', shake=0, grade='warm', move='lateral truck to the phone glow',
         cam=[(989, 560, 900, 1.28, 0, 0, 0, 'DRIFT'), (1028, 690, 880, 1.28, 0, 0, 0, 'DRIFT')]),
    dict(k='S9b', a='a27', gs=1022, ge=1055, tin='hard', tout='hard', shake=1.5, sstyle='float', grade='stone', lift=45,
         move='push into the stone in the phone', cam=[(1018, 560, 1150, 1.10, 0, 0, 0, 'DRIFT'), (1060, 560, 1060, 1.34, 0, 0, 0, 'DRIFT')]),
    dict(k='S9c', a='a25', gs=1055, ge=1086, tin='hard', tout='hard', shake=0, grade='warm', move='tilt down to the phone',
         cam=[(1050, 560, 1080, 1.22, 0, 0, 0, 'DRIFT'), (1090, 560, 1250, 1.24, 0, 0, 0, 'DRIFT')]),
    dict(k='S9d', a='a26', gs=1086, ge=END_CUT, tin='hard', tout='hard', shake=0, grade='cold', dim=0.32, lift=60,
         move='slow pull-out under the end card', cam=[(1086, 540, 1000, 1.36, 0, 0, 0, 'DRIFT'), (END_CUT + 2, 540, 960, 1.08, 0, 0, 0, 'DRIFT')]),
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


def screen_to_plate(s, fr, sx_, sy_):
    fx, fy, z, rot = cam_state(s, fr)[:4]
    r = math.radians(-rot)
    dx, dy = (sx_ - CX) / z, (sy_ - CY) / z
    return fx + dx * math.cos(r) - dy * math.sin(r), fy + dx * math.sin(r) + dy * math.cos(r)


def need(z, rot, tilt):
    r = math.radians(abs(rot))
    m = 1.0 + 0.012 * tilt
    return (540 * math.cos(r) + 960 * math.sin(r)) / z * m, (540 * math.sin(r) + 960 * math.cos(r)) / z * m


def fix_coverage(s):
    """Keep the plate covering the frame: clamp each key's focus point, raise zoom where needed."""
    if s.get('page'):
        return
    for _round in range(40):
        bad = False
        keys = s['cam']
        for i, k in enumerate(keys):
            fr, fx, fy, z, rot, tx, ty, ez = k
            hx, hy = need(z, rot, max(abs(tx), abs(ty)))
            if 2 * hx > W - 16 or 2 * hy > H - 16:
                keys[i] = (fr, fx, fy, z * 1.02, rot, tx, ty, ez)
                bad = True
                continue
            nfx = min(max(fx, hx + 8), W - hx - 8)
            nfy = min(max(fy, hy + 8), H - hy - 8)
            if (nfx, nfy) != (fx, fy):
                keys[i] = (fr, nfx, nfy, z, rot, tx, ty, ez)
        for fr in range(s['gs'] - 2, s['ge'] + 3):
            fx, fy, z, rot, tx, ty = cam_state(s, fr)
            hx, hy = need(z, rot, max(abs(tx), abs(ty)))
            if fx - hx < 4 or fx + hx > W - 4 or fy - hy < 4 or fy + hy > H - 4:
                s['cam'] = [(k[0], k[1], k[2], k[3] * 1.015, k[4], k[5], k[6], k[7]) for k in s['cam']]
                bad = True
                break
        if not bad:
            return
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
               'a05': (16.2, 246.9), 'a06': (23.7, 87.9), 'a07': (27.2, 173.4), 'a08': (23.4, 189.5),
               'a09': (24.0, 209.3), 'a10': (14.4, 150.2), 'a11': (17.7, 166.8), 'a12': (26.1, 247.6),
               'a13': (19.2, 142.9), 'a14': (41.0, 205.1), 'a15': (19.1, 192.3), 'a16': (16.9, 180.0),
               'a17': (127.8, 149.9), 'a18': (27.2, 197.3), 'a19': (11.9, 113.7), 'a20': (11.2, 157.9),
               'a21': (14.0, 90.1), 'a22': (15.5, 34.2), 'a23': (19.5, 138.3), 'a24': (9.9, 73.9),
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
    if s.get('nv'):           # night-vision / IR feed: mono, lifted, contrasty (the green comes from a colour layer)
        effect(plate.id, {"type": "hueSaturation", "hue": 0, "lightness": 0, "saturation": -100})
        effect(plate.id, {"type": "levels", "gamma": 1.9, "inputBlack": 6, "inputWhite": 150, "outputBlack": 14, "outputWhite": 255})
        return
    if s.get('levels'):
        lv = s['levels']
        effect(plate.id, {"type": "levels", "gamma": lv['gamma'], "inputBlack": lv['inputBlack'], "inputWhite": lv['inputWhite'],
                          "outputBlack": 0, "outputWhite": 255})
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
RT = 50
rt_words = [("There's", 0), ("a", 7), ("company", 9)]
x0 = 527 - tw('ArchivoBlack', RT, "There's a company") / 2
rch = capH('ArchivoBlack', RT)
for i, (wd, f0) in enumerate(rt_words):
    pre = " ".join(x for x, _ in rt_words[:i]) + (" " if i else "")
    left = x0 + tw('ArchivoBlack', RT, pre)
    wdw = tw('ArchivoBlack', RT, wd)
    n = text(f"S1a red type '{wd}'", f0, 30, wd, 'ArchivoBlack', RT, left + wdw / 2, 700, RED, "left", (wdw / 2, -rch / 2))
    fx_red(n)
    pop(n)
    vox(n, 'red')
    TRACKED['S1a'].append(n)

# ---- S1b: dashed red tracking box with glow, draws on f38-46 (DRAW), tracked
box = shape("S1b red tracking box", 38, 52, rect_path(452, 742, 760, 1196), stroke=RED, sw=4, dashes=[20, 10], trim_end=0)
POSTFX.append(lambda: keyframes(box.id, 'trimEnd', [(0, fval(0), LIN), (ms(46) - ms(38), fval(100), kz('DRAW'))]))
fx_glow(box, RED, 10, 0.7)
TRACKED['S1b'].append(box)

# ---- S1c: Bloomberg article (flat), yellow highlighter sweeping over "Knows Everything About You" f58-70
B01R = {"x": 0, "y": 0, "width": 1897, "height": 892}
AS = 1.25
AX, AY = 68 - 591 * AS, 760 - 160 * AS
art = image('b01', "S1c B01 article block (real screenshot)", 52, 86, tf=TF(AX, AY, s=AS * 100), rect=B01R, fit="stretch")
art_crop = rect("S1c article crop (mask guide)", 52, 86, AX + 560 * AS, AY + 160 * AS, 840 * AS, 235 * AS, [1, 1, 1, 1])
mast = image('b01', "S1c B01 masthead (real screenshot)", 52, 86, tf=TF(120 - 307, 520), rect=B01R, fit="stretch")
mast_crop = rect("S1c masthead crop (mask guide)", 52, 86, -600, 520, 2400, 148, [1, 1, 1, 1])
POSTFX.append(lambda: (mask(art, art_crop), mask(mast, mast_crop)))
hx0, hx1 = AX + 752 * AS, AX + 1352 * AS
hy0, hy1 = AY + 203 * AS, AY + 252 * AS
hl = rect("S1c yellow highlighter", 58, 86, hx0, hy0, hx1 - hx0, hy1 - hy0, [1.0, 0.84, 0.08, 1], rnd=4)
BLEND[hl.id] = 'multiply'
POSTFX.append(lambda: prop_js(hl.id, 'scaleX', f"return 100*rp(0,{12 / FPS:.4f},'DRAW');"))
PAGES['S1c'] = [hl, art_crop, art, mast_crop, mast,
                rect("S1c page white", 52, 86, -1200, -1200, 3480, 4320, [0.985, 0.985, 0.98, 1])]

# ---- S1d -> S2a: white silhouette flicker of Karp (traced from A04) before and after the cut
KARP = [(180, 1920), (197, 1337), (226, 1166), (269, 1080), (326, 1009), (390, 973), (369, 909), (290, 823),
        (283, 723), (304, 651), (369, 609), (469, 594), (554, 616), (604, 680), (611, 766), (590, 851), (576, 909),
        (611, 909), (711, 951), (783, 994), (840, 1023), (911, 1123), (954, 1223), (969, 1309), (954, 1366),
        (960, 1920)]
s2a = SH['S2a']
f0x, f0y, z0, r0 = cam_state(s2a, 150)[:4]
for (a_, b_, op, dx) in [(141, 143, 70, 0), (145, 147, 90, 10), (148, 150, 100, 0)]:
    SCREENFX['S1d'].append(shape(f"Silhouette flicker {a_}-{b_} (white)", a_, b_, smooth_path(KARP), fill=[1, 1, 1, 1],
                                 tf=TF(CX + dx, CY, f0x, f0y, s=z0 * 100, o=op, rot=r0)))
SCREENFX['S1d'].append(rect("Silhouette flash (white 35%)", 148, 150, 0, 0, W, H, [1, 1, 1, 0.35]))
for (a_, b_, op, dx) in [(150, 152, 100, 0), (152, 154, 55, 0), (157, 160, 45, 8)]:
    TRACKED['S2a'].append(shape(f"Silhouette flicker {a_}-{b_} on Karp (white)", a_, b_, smooth_path(KARP),
                                fill=[1, 1, 1, 1], tf=TF(dx, 0, 0, 0, o=op)))

# ---- S6a (0:22): a quick white silhouette blip on Karp, traced from the new interview still (plate px)
KARP16 = [(0, 1920), (0, 1070), (80, 1010), (180, 975), (290, 945), (345, 905), (300, 860), (255, 805), (220, 745),
          (195, 680), (185, 605), (190, 530), (205, 460), (235, 395), (265, 345), (300, 295), (345, 250), (400, 212),
          (455, 182), (510, 162), (555, 145), (600, 175), (645, 205), (690, 245), (725, 295), (755, 345), (772, 400),
          (780, 460), (792, 505), (815, 522), (812, 556), (790, 600), (772, 680), (762, 780), (765, 870), (778, 950),
          (880, 990), (980, 1030), (1080, 1090), (1080, 1920)]
for (a_, b_, op) in [(669, 670.5, 100), (670.5, 672, 35)]:   # picture steps 22.30 s and 22.35 s
    TRACKED['S6a'].append(shape(f"Karp white flash {a_}-{b_} (0:22 blip)", a_, b_, smooth_path(KARP16),
                                fill=[1, 1, 1, 1], tf=TF(0, 0, 0, 0, o=op)))

# ---- S2a: brackets, connector, ID card and the red name (all tracked; the camera punches into the face)
fx0_, fy0_, fx1_, fy1_, arm = 368, 694, 606, 982, 40
br_cmds = [M(fx0_, fy0_ + arm), L(fx0_, fy0_), L(fx0_ + arm, fy0_), M(fx1_ - arm, fy0_), L(fx1_, fy0_), L(fx1_, fy0_ + arm),
           M(fx1_, fy1_ - arm), L(fx1_, fy1_), L(fx1_ - arm, fy1_), M(fx0_ + arm, fy1_), L(fx0_, fy1_), L(fx0_, fy1_ - arm)]
brk = shape("S2a red brackets", 166, 215, br_cmds, stroke=RED, sw=3, trim_end=0)
POSTFX.append(lambda: keyframes(brk.id, 'trimEnd', [(0, fval(0), LIN), (ms(172) - ms(166), fval(100), kz('DRAW'))]))
fx_glow(brk, RED, 9, 0.8)
cz = cam_state(s2a, 196)[2]
cx_p, cy_p = screen_to_plate(s2a, 196, 815, 430)
k_ = 1 / cz
CW, CHh = 350 * k_, 360 * k_
cl_, ct_ = cx_p - CW / 2, cy_p - CHh / 2
card_kids = []
rows = [("Name:    Alex Karp", 181), ("Company: Palantir", 186), ("Role:    CEO", 191)]
rs = 21 * k_
row_y0 = ct_ + 252 * k_
for i, (txt_, f0) in enumerate(rows):
    n = text(f"ID card row '{txt_.split(':')[0]}'", f0, 215, txt_[0], 'Mono', rs, cl_ + 16 * k_, row_y0 + i * 30 * k_, UI_WHITE, "left")
    type_on(n, txt_, f0, 3)
    vox(n, 'ui')
    card_kids.append(n)
card_kids.append(rect("ID card red highlight 'Company'", 186, 215, cl_ + 10 * k_, row_y0 + 30 * k_ - rs * 0.86, CW - 20 * k_, rs * 1.24, RED))
ph_x0, ph_y0, ph_w, ph_h = cl_ + 14 * k_, ct_ + 14 * k_, CW - 28 * k_, 200 * k_
photo_frame = rect("ID card photo frame (white)", 174, 215, ph_x0 - 2 * k_, ph_y0 - 2 * k_, ph_w + 4 * k_, ph_h + 4 * k_,
                   [0, 0, 0, 0], stroke=[0.92, 0.92, 0.92, 1], sw=2 * k_)
photo = image('a04', "ID card photo (B&W crop of A04)", 174, 215, tf=TF(ph_x0 + ph_w / 2, ph_y0 + ph_h / 2, 445, 760, s=(ph_w / 330) * 100))
photo_guide = rect("ID card photo wipe (mask guide)", 174, 215, ph_x0 + ph_w, ph_y0, ph_w, ph_h, [1, 1, 1, 1])
POSTFX.append(lambda: (
    mask(photo, photo_guide),
    prop_js(photo_guide.id, 'anchorPointX', f"return {ph_w:.2f}*rp(0,{8 / FPS:.4f},'SLIDE');"),
    effect(photo.id, {"type": "hueSaturation", "hue": 0, "lightness": 0, "saturation": -100}),
    effect(photo.id, {"type": "levels", "gamma": 1.35, "inputBlack": 8, "inputWhite": 185, "outputBlack": 0, "outputWhite": 255})))
card_kids += [photo_frame, photo_guide, photo]
card_frame = shape("ID card red frame", 172, 215, rect_path(cl_, ct_, cl_ + CW, ct_ + CHh), stroke=RED, sw=2.5 * k_, trim_end=0)
POSTFX.append(lambda: keyframes(card_frame.id, 'trimEnd', [(0, fval(0), LIN), (ms(180) - ms(172), fval(100), kz('DRAW'))]))
fx_glow(card_frame, RED, 10, 0.85)
card_kids.append(card_frame)
card_kids.append(rect("ID card panel", 172, 215, cl_, ct_, CW, CHh, [0.015, 0.015, 0.02, 0.82]))
card = group("S2a ID card (tracked)", 172, 215, card_kids)
lin = shape("S2a red connector line", 170, 215, [M(fx1_, fy0_), L(cl_, ct_ + CHh)], stroke=RED, sw=2, trim_end=0)
POSTFX.append(lambda: keyframes(lin.id, 'trimEnd', [(0, fval(0), LIN), (ms(177) - ms(170), fval(100), kz('DRAW'))]))
fx_glow(lin, RED, 8, 0.8)
tick = shape("S2a red tick line", 172, 215, [M(fx1_, fy0_ + 60), L(fx1_ + 70, fy0_ + 60)], stroke=RED, sw=2, trim_end=0)
POSTFX.append(lambda: keyframes(tick.id, 'trimEnd', [(0, fval(0), LIN), (ms(176) - ms(172), fval(100), kz('DRAW'))]))
fx_glow(tick, RED, 8, 0.8)
NS = 64
nm_x0 = 470 - tw('ArchivoBlack', NS, "Alex Karp") / 2
nch = capH('ArchivoBlack', NS)
red_name = []
for wd, f0, pre_ in [("Alex", 166, ""), ("Karp", 177, "Alex ")]:
    left = nm_x0 + tw('ArchivoBlack', NS, pre_)
    wdw = tw('ArchivoBlack', NS, wd)
    n = text(f"S2a red name '{wd}'", f0, 215, wd, 'ArchivoBlack', NS, left + wdw / 2, 1050, RED, "left", (wdw / 2, -nch / 2))
    fx_red(n)
    pop(n)
    vox(n, 'red')
    red_name.append(n)
TRACKED['S2a'] = TRACKED['S2a'] + red_name + [card, tick, lin, brk]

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
    LW_, LH_ = 300, 300 * 260 / 775          # the user's IRS logo (made white), its own aspect
    irs = image('irs_logo', "TV IRS logo (supplied, white)", 289, e_, tf=TF(RX + RW / 2, RY + 185, LW_ / 2, LH_ / 2),
                rect={"x": 0, "y": 0, "width": LW_, "height": LH_}, fit="stretch")
    BLEND[irs.id] = 'screen'                 # white-on-black logo, screened onto the dark window
    irs_sub = text("TV 'INTERNAL REVENUE SERVICE'", 289, e_, "INTERNAL REVENUE SERVICE", 'ArchivoSemi', 13, RX + RW / 2,
                   RY + 280, UI_GREY, "center", tracking=180)
    pop(irs, 4, 108)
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
# subtle glow: a wider, blurred copy of the dashed outline underneath, drawing on with it
box2g = shape("S3c red tracking box glow", 394, 425, poly_path(quad), stroke=RED, sw=12, dashes=[20, 10], trim_end=0)
POSTFX.append(lambda: (keyframes(box2g.id, 'trimEnd', [(0, fval(0), LIN), (ms(402) - ms(394), fval(100), kz('DRAW'))]),
                       effect(box2g.id, {"type": "gaussianBlur", "blurriness": 14})))
box2g.spec["transform"]["opacity"] = 75
BLEND[box2g.id] = 'screen'
TRACKED['S3c'] += [box2, box2g]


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


# ---- S4b: phone UI (frontal; screen x342-731, y662-1472): the 404 Media article, then the ELITE map app
def phone_ui():
    X0, Y0, WW, HH = 342, 662, 389, 810
    s_, mid, e_ = 458, 491, 530
    kids = [glare("S4b phone glare 15%", X0, Y0, WW, HH, s_, e_)]
    kids.append(text("Phone status time", s_, e_, "9:41", 'ArchivoSemi', 15, X0 + 40, Y0 + 30, UI_WHITE, "left"))
    for i in range(4):
        kids.append(rect(f"Phone signal bar {i+1}", s_, e_, X0 + WW - 92 + i * 6, Y0 + 30 - 4 - i * 3, 4, 4 + i * 3, UI_WHITE))
    kids.append(rect("Phone battery", s_, e_, X0 + WW - 58, Y0 + 19, 28, 13, [0, 0, 0, 0], stroke=UI_WHITE, sw=1.5, rnd=3))
    kids.append(rect("Phone battery level", s_, e_, X0 + WW - 55, Y0 + 22, 19, 7, UI_WHITE, rnd=1))
    app = []
    sh_k = [text("ELITE sheet title", mid + 21, e_, "4 locations in this area", 'ArchivoSemi', 17, X0 + 24, Y0 + HH - 150, UI_WHITE, "left")]
    for i in range(3):
        yy = Y0 + HH - 118 + i * 34
        sh_k.append(shape(f"ELITE sheet row {i+1} dot", mid + 21, e_, ellipse=([X0 + 32, yy], [12, 12]), fill=UI_WHITE))
        sh_k.append(rect(f"ELITE sheet row {i+1} bar", mid + 21, e_, X0 + 48, yy - 6, 150 + 40 * (i % 2), 11, [0.32, 0.35, 0.38, 1], rnd=4))
        sh_k.append(rect(f"ELITE sheet row {i+1} tag", mid + 21, e_, X0 + WW - 84, yy - 7, 56, 14, [0.22, 0.26, 0.30, 1], rnd=7))
    sh_k.append(rect("ELITE sheet handle", mid + 21, e_, X0 + WW / 2 - 22, Y0 + HH - 176, 44, 5, [0.45, 0.47, 0.5, 1], rnd=3))
    sh_k.append(rect("ELITE bottom sheet", mid + 21, e_, X0, Y0 + HH - 186, WW, 186, [0.07, 0.08, 0.09, 0.97], rnd=18))
    sheet = group("ELITE bottom sheet (slides up)", mid + 21, e_, sh_k)
    POSTFX.append(lambda: prop_js(sheet.id, 'positionY', f"return 200*(1-rp(0,{8 / FPS:.4f},'SLIDE'));"))
    app.append(sheet)
    DOTS = [(X0 + 120, Y0 + 300), (X0 + 250, Y0 + 400), (X0 + 95, Y0 + 520), (X0 + 290, Y0 + 585)]
    for i, ((dx, dy), f0) in enumerate(zip(DOTS, [500, 503, 506, 509])):
        ring = shape(f"ELITE pulse ring {i+1}", f0, e_, ellipse=([0, 0], [70, 70]), stroke=UI_WHITE, sw=2, tf=TF(dx, dy))
        POSTFX.append(lambda ring=ring: (
            prop_js(ring.id, 'scaleX', "const p=(t%0.9)/0.9;return 30+110*E.SETTLE(p);"),
            prop_js(ring.id, 'scaleY', "const p=(t%0.9)/0.9;return 30+110*E.SETTLE(p);"),
            prop_js(ring.id, 'opacity', "const p=(t%0.9)/0.9;return 90*(1-E.SETTLE(p));")))
        dot = shape(f"ELITE dot {i+1}", f0, e_, ellipse=([0, 0], [20, 20]), fill=UI_WHITE, tf=TF(dx, dy))
        pop(dot, 4, 220)
        app += [dot, ring]
    scan = rect("ELITE scan line", mid, mid + 15, X0, Y0 + 120, WW, 3, [0.75, 0.85, 1.0, 0.9])
    POSTFX.append(lambda: prop_js(scan.id, 'positionY', f"return {Y0 + 120}+520*rp(0,{14 / FPS:.4f},'DRIFT');"))
    fx_glow(scan, [0.75, 0.85, 1.0, 1], 10, 0.6)
    app.append(scan)
    app.append(text("ELITE search text", mid, e_, "Search neighborhood", 'Archivo', 14, X0 + 46, Y0 + 112, UI_GREY, "left"))
    app.append(shape("ELITE search icon", mid, e_, ellipse=([X0 + 30, Y0 + 107], [12, 12]), stroke=UI_GREY, sw=1.5))
    app.append(rect("ELITE search field", mid, e_, X0 + 16, Y0 + 90, WW - 32, 34, [0.12, 0.13, 0.15, 1], rnd=10))
    app.append(text("ELITE app title", mid, e_, "ELITE", 'ArchivoSemi', 20, X0 + 20, Y0 + 72, UI_WHITE, "left", tracking=260))
    app.append(rect("ELITE header", mid, e_, X0, Y0, WW, 136, [0.05, 0.06, 0.07, 0.96]))
    rnd_ = random.Random(11)
    a_ = math.radians(-14)
    ca, sa = math.cos(a_), math.sin(a_)
    mx, my = X0 + WW / 2, Y0 + HH / 2
    minor, major = [], []
    for kk in range(-14, 15):
        off = kk * 46
        for (dx, dy) in [(ca, sa), (-sa, ca)]:
            px, py = mx - dy * off, my + dx * off
            (major if kk % 4 == 0 else minor).extend([M(px - dx * 700, py - dy * 700), L(px + dx * 700, py + dy * 700)])
    blocks = []
    for i in range(16):
        bx, by = X0 + rnd_.uniform(0, WW), Y0 + rnd_.uniform(140, HH)
        blocks.append(shape(f"ELITE map block {i+1}", mid, e_, poly_path([(bx, by), (bx + 34 * ca, by + 34 * sa),
                                                                            (bx + 34 * ca - 34 * sa, by + 34 * sa + 34 * ca), (bx - 34 * sa, by + 34 * ca)]),
                            fill=[0.11, 0.12, 0.135, 1]))
    river = shape("ELITE map river", mid, e_, [M(X0 - 20, Y0 + 660), {"type": "cubicTo", "c1x": X0 + 120.0, "c1y": Y0 + 600.0,
                                                                       "c2x": X0 + 240.0, "c2y": Y0 + 760.0, "x": X0 + WW + 20.0, "y": Y0 + 690.0}],
                  stroke=[0.10, 0.15, 0.22, 1], sw=26, cap="butt")
    app += [shape("ELITE map main streets", mid, e_, major, stroke=[0.40, 0.43, 0.47, 1], sw=5, cap="butt"),
            shape("ELITE map streets", mid, e_, minor, stroke=[0.20, 0.22, 0.24, 1], sw=2, cap="butt"), river] + blocks
    app.append(rect("ELITE map base", mid, e_, X0, Y0, WW, HH, [0.055, 0.06, 0.07, 1]))
    app_g = group("S4b phone: ELITE map app", mid, e_, app)
    S_HEAD, S_SUM = (WW - 40) / 1580, (WW - 40) / 775
    b08r = {"x": 0, "y": 0, "width": 2540, "height": 700}
    head = image('b08', "B08 headline block", s_, mid, tf=TF(X0 + 20, Y0 + 150, s=S_HEAD * 100), rect=b08r, fit="stretch")
    summ = image('b08', "B08 summary paragraph", s_, mid, tf=TF(X0 + 20 - 1721 * S_SUM, Y0 + 300 - 286 * S_SUM, s=S_SUM * 100), rect=b08r, fit="stretch")
    sc = group("B08 page (scrolls)", s_, mid, [head, summ])
    POSTFX.append(lambda: prop_js(sc.id, 'positionY', f"return -140*rp(0.2,{(mid - s_) / FPS:.4f},'DRIFT');"))
    url = text("Phone URL", s_, mid, "404media.co", 'Archivo', 15, X0 + WW / 2, Y0 + 84, UI_WHITE, "center")
    pagebar = rect("Phone URL bar", s_, mid, X0 + 16, Y0 + 62, WW - 32, 32, [0.14, 0.15, 0.17, 1], rnd=10)
    page_g = group("S4b phone: 404 Media article", s_, mid, [url, pagebar, sc, rect("Phone page bg", s_, mid, X0, Y0, WW, HH, [0.02, 0.02, 0.025, 1])])
    kids += [app_g, page_g]
    return group("S4b phone screen UI", s_, e_, kids)


s4b = SH['S4b']
phone_out = group("S4b phone screen (matted to the screen pixels)", 458, 530, [phone_ui()])
mt4 = screen_matte(s4b, "phone")
TRACKED['S4b'] += [phone_out, mt4]
POSTFX.append(lambda: track_matte(phone_out, mt4))


# ---- S5a: six screens on the wall (frontal; each drawn in its own box), reworked after the team note
# "animation can be better": the screens power on in a staggered CRT sequence, scan bands sweep them, text is
# larger, and the story lands on "US Army": the main reticle locks red and the acquisition panel flips to ACQUIRED.
RED_UI = [1.0, 0.18, 0.18, 1.0]
CYAN_HI = [0.62, 1.0, 1.0, 1.0]
LOCK_F = 605          # "US"


def wall_ui():
    e_ = 627
    out = []
    boxes = [(316, 598, 464, 262), (28, 619, 248, 147), (825, 622, 241, 145), (825, 807, 235, 144), (38, 806, 244, 145),
             (347, 897, 365, 113)]
    boot = [578, 580, 582, 586, 584, 588]

    def frame_ui(name, x, y, w, h, f0, label, col=CYAN):
        return [text(f"{name} label", f0, e_, label, 'Mono', 13, x + 9, y + 17, col, "left", tracking=90),
                rect(f"{name} frame", f0, e_, x + 3, y + 3, w - 6, h - 6, [0, 0, 0, 0], stroke=CYAN_DIM, sw=1.5),
                rect(f"{name} bg", f0, e_, x, y, w, h, [0.01, 0.035, 0.045, 1])]

    def scan_band(name, x, y, w, h, f0, period):
        band = rect(f"{name} scan band", f0, e_, x, y - 40, w, 40, [0, 0, 0, 0],
                    fill_paint={"type": "gradient", "gradientType": "linear", "start": [0, 0], "end": [0, 40],
                                "stops": [{"offset": 0, "color": [0.6, 1, 1, 0]}, {"offset": 0.8, "color": [0.6, 1, 1, 0.22]},
                                          {"offset": 1, "color": [0.8, 1, 1, 0.5]}]})
        POSTFX.append(lambda b=band: prop_js(b.id, 'positionY', f"return {y - 40}+{h + 40}*((t%{period})/{period});"))
        return band

    def powered(name, i, kids):
        """CRT power-on at boot[i]: dark until then, a bright line opens to full height with a white flash."""
        x, y, w, h = boxes[i]
        fb = boot[i]
        flash = rect(f"{name} power-on flash", fb, e_, x, y, w, h, [0.85, 1, 1, 1])
        POSTFX.append(lambda fl=flash: prop_js(fl.id, 'opacity', "return 90*(1-rp(0,0.1667,'SETTLE'));"))
        on = group(f"{name} (powers on f{fb})", fb, e_, [flash] + kids, TF(x + w / 2, y + h / 2, x + w / 2, y + h / 2))
        POSTFX.append(lambda g=on: prop_js(g.id, 'scaleY', "return 3+97*rp(0,0.1,'SETTLE');"))
        off = rect(f"{name} off (dark glass)", 577, fb, x, y, w, h, [0.01, 0.02, 0.03, 1])
        return [on, off]

    # 1: targeting map: the reticle hunts across the terrain, then snaps red and locks on "US"
    x, y, w, h = boxes[0]
    f0 = boot[0]
    pts = [(x + 110, y + 160), (x + 300, y + 92), (x + 210, y + 190), (x + 330, y + 150)]
    tx_, ty_ = pts[-1]
    ret = group("Wall 1 reticle (hunting)", f0, LOCK_F, [
        shape("Wall 1 reticle ring", f0, LOCK_F, ellipse=([0, 0], [64, 64]), stroke=CYAN_HI, sw=2.4),
        shape("Wall 1 reticle cross", f0, LOCK_F, [M(-50, 0), L(-18, 0), M(18, 0), L(50, 0), M(0, -50), L(0, -18), M(0, 18), L(0, 50)],
              stroke=CYAN_HI, sw=2.4)], TF(pts[0][0], pts[0][1]))
    Tt = [0, 0.3, 0.6, (LOCK_F - 2 - f0) / FPS]
    Kf = json.dumps(['FOCUS'] * 4)
    POSTFX.append(lambda: (prop_js(ret.id, 'positionX', f"return seg({json.dumps(Tt)},{json.dumps([p[0] for p in pts])},{Kf},t);"),
                           prop_js(ret.id, 'positionY', f"return seg({json.dumps(Tt)},{json.dumps([p[1] for p in pts])},{Kf},t);")))
    lock = group("Wall 1 reticle (locked, red)", LOCK_F, e_, [
        shape("Wall 1 lock ring", LOCK_F, e_, ellipse=([0, 0], [56, 56]), stroke=RED_UI, sw=3),
        shape("Wall 1 lock box", LOCK_F, e_, [M(-46, -30), L(-46, -46), L(-30, -46), M(30, -46), L(46, -46), L(46, -30),
                                               M(46, 30), L(46, 46), L(30, 46), M(-30, 46), L(-46, 46), L(-46, 30)],
              stroke=RED_UI, sw=3, cap="butt"),
        shape("Wall 1 lock cross", LOCK_F, e_, [M(-64, 0), L(-22, 0), M(22, 0), L(64, 0), M(0, -64), L(0, -22), M(0, 22), L(0, 64)],
              stroke=RED_UI, sw=2.4)], TF(tx_, ty_))
    POSTFX.append(lambda: (prop_js(lock.id, 'scaleX', "return 100+70*(1-rp(0,0.1,'SETTLE'));"),
                           prop_js(lock.id, 'scaleY', "return 100+70*(1-rp(0,0.1,'SETTLE'));")))
    acq = text("Wall 1 TARGET ACQUIRED", LOCK_F + 1, e_, "TARGET ACQUIRED", 'MonoBold', 19, x + 12, y + h - 14, RED_UI, "left", tracking=60)
    POSTFX.append(lambda: prop_js(acq.id, 'opacity', "return (Math.floor(t*8)%2)?40:100;"))
    coord = text("Wall 1 coordinates", f0, e_, "GRID 4C-17", 'Mono', 15, x + w - 12, y + 20, CYAN, "right")
    steps = {0: "GRID 4C-17", ms(6): "GRID 4C-23", ms(13): "GRID 5D-02", ms(19): "GRID 5D-11", ms(LOCK_F - f0): "GRID 5D-14"}
    POSTFX.append(lambda: keyframes(coord.id, 'textContent', [(t0, sval(v), HOLD) for t0, v in sorted(steps.items())]))
    rnd_ = random.Random(5)
    cont = []
    for pk in range(3):
        ccx, ccy = x + rnd_.uniform(70, w - 70), y + rnd_.uniform(55, h - 45)
        ph = [rnd_.uniform(0, 6.28) for _ in range(2)]
        for ring_i in range(4):
            r0 = 18 + ring_i * 18
            ptsc = []
            for j in range(28):
                a_ = 2 * math.pi * j / 28
                rr = r0 * (1 + 0.2 * math.sin(2 * a_ + ph[0]) + 0.1 * math.sin(3 * a_ + ph[1]))
                ptsc.append((ccx + rr * 1.4 * math.cos(a_), ccy + rr * math.sin(a_)))
            cont += smooth_path(ptsc)
    grid = []
    for gx in range(int(x), int(x + w), 33):
        grid += [M(gx, y), L(gx, y + h)]
    for gy in range(int(y), int(y + h), 33):
        grid += [M(x, gy), L(x + w, gy)]
    k1 = [acq, lock, ret, coord, scan_band("Wall 1", x, y, w, h, f0, 0.7),
          shape("Wall 1 contours", f0, e_, cont, stroke=[0.25, 0.75, 0.82, 0.8], sw=1.6),
          shape("Wall 1 grid", f0, e_, grid, stroke=[0.08, 0.28, 0.32, 1], sw=1, cap="butt")]
    out += powered("Wall screen 1: targeting map", 0, k1 + frame_ui("Wall 1", x, y, w, h, f0, "SECTOR 09 // TRACK"))
    # 2: scrolling feed log
    x, y, w, h = boxes[1]
    f0 = boot[1]
    logl = ["> sync node 14 .... ok", "> pull feed 07 .... ok", "> match 3 records", "> geo-tag update", "> link: 2 entities",
            "> sync node 15 .... ok", "> pull feed 08 .... ok", "> match 5 records", "> route: SECTOR 09", "> flag: PRIORITY A",
            "> sync node 16 .... ok", "> pull feed 09 .... ok", "> lock: GRID 5D-14", "> notify: ops"]
    lg = [text(f"Wall 2 log line {i + 1}", f0, e_, ln, 'Mono', 13, x + 10, y + 42 + i * 18,
               RED_UI if 'PRIORITY' in ln or 'lock:' in ln else (CYAN if i % 4 else CYAN_HI), "left") for i, ln in enumerate(logl)]
    lgg = group("Wall 2 log (scrolls)", f0, e_, lg)
    POSTFX.append(lambda: prop_js(lgg.id, 'positionY', "return -18*Math.floor(t*9);"))
    clipg = rect("Wall 2 log clip (mask guide)", f0, e_, x + 4, y + 26, w - 8, h - 30, [1, 1, 1, 1])
    POSTFX.append(lambda: mask(lgg, clipg))
    out += powered("Wall screen 2: log", 1, [lgg, clipg] + frame_ui("Wall 2", x, y, w, h, f0, "FEED // LIVE"))
    # 3: signal bars
    x, y, w, h = boxes[2]
    f0 = boot[2]
    bars = []
    for i in range(12):
        bh = h - 46
        b = rect(f"Wall 3 bar {i + 1}", f0, e_, x + 14 + i * 18, y + h - 14 - bh, 11, bh, CYAN_HI if i in (4, 5) else CYAN)
        b.spec["transform"]["anchorPoint"] = [0, bh]
        b.spec["transform"]["position"] = [x + 14 + i * 18, y + h - 14]
        ph = i * 0.9
        POSTFX.append(lambda b=b, ph=ph: (
            prop_js(b.id, 'scaleY', f"const s=Math.floor(t*12);return 12+88*Math.abs(Math.sin(s*0.7+{ph:.2f}))*(0.5+0.5*Math.abs(Math.sin(s*0.31+{ph * 0.5:.2f})));")))
        bars.append(b)
    out += powered("Wall screen 3: signal", 2, bars + [scan_band("Wall 3", x, y, w, h, f0, 0.9)] +
                   frame_ui("Wall 3", x, y, w, h, f0, "SIGINT // BAND 4"))
    # 4: radar sweep (constant-rate rotation, as a radar turns); blips turn red on the lock
    x, y, w, h = boxes[3]
    f0 = boot[3]
    rcx, rcy, rr = x + w / 2, y + h / 2 + 8, 58
    sweep = shape("Wall 4 radar sweep", f0, e_, [M(0, 0), L(rr, 0)], stroke=CYAN_HI, sw=3, tf=TF(rcx, rcy))
    POSTFX.append(lambda: prop_js(sweep.id, 'rotation', "return (t*300)%360;"))
    blips = []
    for i, (bx, by, fb) in enumerate([(rcx + 30, rcy - 22, 590), (rcx - 24, rcy + 26, 597), (rcx + 10, rcy + 38, LOCK_F)]):
        col = RED_UI if fb == LOCK_F else CYAN_HI
        bl = shape(f"Wall 4 blip {i + 1}", fb, e_, ellipse=([bx, by], [12, 12]), fill=col)
        POSTFX.append(lambda bl=bl: prop_js(bl.id, 'opacity', "return 100*(1-0.6*rp(0,0.8,'SETTLE'));"))
        blips.append(bl)
    rings = [shape(f"Wall 4 ring {i + 1}", f0, e_, ellipse=([rcx, rcy], [rr * 2 * q, rr * 2 * q]), stroke=CYAN_DIM, sw=1.4)
             for i, q in enumerate([1, 0.66, 0.33])]
    out += powered("Wall screen 4: radar", 3, [sweep] + blips + rings + frame_ui("Wall 4", x, y, w, h, f0, "RADAR // 360"))
    # 5: imagery tiles with a jumping selection; glitch-switches to a red MATCH on the lock
    x, y, w, h = boxes[4]
    f0 = boot[4]
    rnd2 = random.Random(9)
    tiles = []
    for i in range(12):
        r_, c_ = divmod(i, 4)
        g_ = rnd2.uniform(0.10, 0.32)
        tiles.append(rect(f"Wall 5 tile {i + 1}", f0, e_, x + 10 + c_ * 57, y + 30 + r_ * 37, 52, 33, [g_ * 0.8, g_, g_ * 1.05, 1]))
    hlb = rect("Wall 5 highlight", f0, LOCK_F, x + 8, y + 28, 56, 37, [0, 0, 0, 0], stroke=CYAN_HI, sw=2.5)
    seq = [(0, 0), (2, 1), (1, 3), (2, 2), (0, 1), (1, 0)]
    POSTFX.append(lambda: (prop_js(hlb.id, 'positionX', f"const S={json.dumps([c * 57 for r, c in seq])};return {x + 8}+S[Math.floor(t*6)%{len(seq)}];"),
                           prop_js(hlb.id, 'positionY', f"const S={json.dumps([r * 37 for r, c in seq])};return {y + 28}+S[Math.floor(t*6)%{len(seq)}];")))
    mbox = rect("Wall 5 MATCH box", LOCK_F, e_, x + 8 + 2 * 57, y + 28 + 37, 56, 37, [0, 0, 0, 0], stroke=RED_UI, sw=3)
    mlab = text("Wall 5 MATCH label", LOCK_F, e_, "MATCH 97.2%", 'MonoBold', 15, x + w - 10, y + 17, RED_UI, "right", tracking=40)
    POSTFX.append(lambda: prop_js(mlab.id, 'opacity', "return (Math.floor(t*8)%2)?45:100;"))
    g5k = [mlab, mbox, hlb] + tiles
    out += powered("Wall screen 5: tiles", 4, g5k + frame_ui("Wall 5", x, y, w, h, f0, "IMAGERY // 12"))
    # 6: acquisition panel: fills to 100% just before "US", then flips to a red ACQUIRED
    x, y, w, h = boxes[5]
    f0 = boot[5]
    full_f = LOCK_F - 2
    pf = rect("Wall 6 progress fill", f0, LOCK_F, x + 14, y + 66, w - 110, 16, CYAN_HI)
    POSTFX.append(lambda: prop_js(pf.id, 'scaleX', f"return 100*rp(0,{(full_f - f0) / FPS:.4f},'DRIFT');"))
    pfr = rect("Wall 6 progress full (red)", LOCK_F, e_, x + 14, y + 66, w - 110, 16, RED_UI)
    pct = text("Wall 6 percent", f0, LOCK_F, "0%", 'MonoBold', 18, x + w - 14, y + 82, CYAN_HI, "right")
    st = {ms(fr) - ms(f0): f"{int(round(100 * EZ['DRIFT']((fr - f0) / (full_f - f0))))}%" for fr in range(f0, full_f + 1)}
    POSTFX.append(lambda: keyframes(pct.id, 'textContent', [(t0, sval(v), HOLD) for t0, v in sorted(st.items())]))
    ttl = text("Wall 6 title", f0, LOCK_F, "TARGET ACQUISITION", 'MonoBold', 18, x + 14, y + 50, [0.75, 1, 1, 1], "left", tracking=70)
    ttl_r = text("Wall 6 title ACQUIRED", LOCK_F, e_, "TARGET ACQUIRED", 'MonoBold', 18, x + 14, y + 50, RED_UI, "left", tracking=70)
    pct_r = text("Wall 6 percent 100", LOCK_F, e_, "100%", 'MonoBold', 18, x + w - 14, y + 82, RED_UI, "right")
    POSTFX.append(lambda: prop_js(ttl_r.id, 'opacity', "return (Math.floor(t*8)%2)?40:100;"))
    out += powered("Wall screen 6: acquisition", 5, [pf, pfr, pct, pct_r, ttl, ttl_r,
                                                     rect("Wall 6 progress track", f0, e_, x + 14, y + 66, w - 110, 16, CYAN_DIM)]
                   + frame_ui("Wall 6", x, y, w, h, f0, "STATUS"))
    for g in out:
        if g.kind == "createFxGroupLayer":
            fx_glow(g, CYAN, 7, 0.35)
    return out


s5a = SH['S5a']
mt5 = screen_matte(s5a, "wall screens")
walls = group("S5a wall screens (matted to the screen pixels)", 577, 627, wall_ui())
TRACKED['S5a'] += [walls, mt5]
POSTFX.append(lambda: track_matte(walls, mt5))

# ---- S6b: Reuters page (flat), camera travels from the headline down to Karp's quote
B11S = 0.53
_bx, _by = 540 - 1796 * B11S / 2, 330
_hl = []
for (sx0, sy0, sx1, sy1), f0, nf in [((48, 132, 1636, 226), 706, 9), ((48, 236, 893, 330), 715, 7)]:
    h_ = rect(f"S6b yellow highlighter on the headline f{f0}", f0, 749, _bx + sx0 * B11S - 4, _by + sy0 * B11S, (sx1 - sx0) * B11S + 8,
              (sy1 - sy0) * B11S, [1.0, 0.84, 0.08, 1], rnd=4)
    BLEND[h_.id] = 'multiply'
    POSTFX.append(lambda h_=h_, nf=nf: prop_js(h_.id, 'scaleX', f"return 100*rp(0,{nf / FPS:.4f},'DRAW');"))
    _hl.append(h_)
PAGES['S6b'] = _hl + [image('b11', "S6b B11 Reuters page (real screenshot)", 703, 749, tf=TF(540 - 1796 * B11S / 2, 330, s=B11S * 100),
                      rect={"x": 0, "y": 0, "width": 1796, "height": 2044}, fit="stretch"),
                rect("S6b page white", 703, 749, -1200, -1200, 3480, 4320, [0.985, 0.985, 0.98, 1])]

# ---- S6d: laptop screen plays B12 (Maven, 0:24.4-0:25.3), frontal, with glare
vid = Node("createFxVideoLayer", "S6d B12 Maven interface", 760, 784,
           {"transform": TF(228, 805), "source": {"assetId": "b12", "fit": "stretch",
                                                  "sourceRect": {"x": 0, "y": 0, "width": 612, "height": 362}},
            "sourceIntrinsicDuration": int(B12['durationMs']),
            "sourceRange": {"start": 24400, "duration": ms(784) - ms(760)}})
TRACKED['S6d'] += [glare("S6d laptop glare 15%", 228, 805, 612, 362, 760, 784), vid]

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


def block_lines(prefix, lines, width, cy, fk, gap=0.14, end=None, red_words=()):
    """Justified block: every line set to the same width; each word hard-cuts in on its frame."""
    nodes = []
    sizes = [width / tw(fk, 100, " ".join(w for w, _ in ln)) * 100 for ln in lines]
    caps = [capH(fk, z) for z in sizes]
    total = sum(caps) + sum(c * gap for c in caps[1:])
    y = cy - total / 2
    for li, (ln, z) in enumerate(zip(lines, sizes)):
        y += caps[li] if li == 0 else caps[li] * (1 + gap)
        x = CX - width / 2
        for wd, f0 in ln:
            n = text(f"{prefix} '{wd}'", f0, end, wd, fk, z, x, y, RED if wd in red_words else WHITE, "left")
            nodes.append((n, wd in red_words))
            x += tw(fk, z, wd + " ")
    return nodes


s8b = SH['S8b']
card_nodes = []
for n, _ in block_lines("S8b card", [[("THEY", 970)], [("CHOSE", 971), ("IT.", 979)]], 840, 900, 'Anton', gap=0.10, end=997):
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
    cam_kids = list(TRACKED[s['k']])
    if s.get('dim', 0) > 0:
        cam_kids.append(rect(f"{s['k']} dim", gs, ge, -200, -200, W + 400, H + 400, [0, 0, 0, s['dim']]))
    if s['k'] in PAGES:
        cam_kids += PAGES[s['k']]
        s['plate'] = None
    else:
        plate = image(s['a'], f"{s['k']} {s['a'].upper()}", gs, ge)
        cam_kids.append(plate)
        s['plate'] = plate
    cam = group(f"{s['k']} CAMERA (3D drift, focus, shake)", gs, ge, cam_kids, TF(CX, CY, CX, CY))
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
    rnd_ = random.Random(sum(ord(c) * 31 ** i for i, c in enumerate(s['k'])) % 100000)
    A_ = s.get('shake', 0)
    style = s.get('sstyle', 'hand')
    # shake frequency sets (Hz) per axis: x, y, roll
    if style == 'float':      # slow gimbal sway, no jitter
        fq = [[round(0.16 + rnd_.uniform(0, 0.08), 3), round(0.37 + rnd_.uniform(0, 0.1), 3), round(0.71 + rnd_.uniform(0, 0.1), 3)] for _ in range(3)]
        rk = 0.02
    elif style == 'car':      # in-car: low sway plus fine road vibration, mostly vertical
        fq = [[round(0.6 + rnd_.uniform(0, 0.2), 3), round(4.8 + rnd_.uniform(0, 0.8), 3), round(8.3 + rnd_.uniform(0, 1.0), 3)] for _ in range(3)]
        rk = 0.015
    else:                     # handheld
        fq = [[round(1.1 + rnd_.uniform(0, 0.4), 3), round(2.6 + rnd_.uniform(0, 0.8), 3), round(5.9 + rnd_.uniform(0, 1.2), 3)] for _ in range(3)]
        rk = 0.035
    ph = [[round(rnd_.uniform(0, 6.28), 2) for _ in range(3)] for _ in range(3)]
    ax_ = {'car': 0.45}.get(style, 1.0)       # horizontal share of the shake
    prop_js(cam.id, 'anchorPointX', head + f"return seg(T,{arr(1)},K,t);")
    prop_js(cam.id, 'anchorPointY', head + f"return seg(T,{arr(2)},K,t);")
    zb = head + f"return 100*seg(T,{arr(3)},K,t);"
    prop_js(cam.id, 'scaleX', zb)
    prop_js(cam.id, 'scaleY', zb)
    rot_shake = f"+sk({A_ * rk:.3f},{json.dumps(fq[2])},{json.dumps(ph[2])})" if A_ else ""
    if any(k[4] for k in keys) or A_:
        prop_js(cam.id, 'rotation', head + f"return seg(T,{arr(4)},K,t){rot_shake};")
    if any(k[5] or k[6] for k in keys):
        prop_js(cam.id, 'rotationX', head + f"return seg(T,{arr(5)},K,t);")
        prop_js(cam.id, 'rotationY', head + f"return seg(T,{arr(6)},K,t);")
    if A_:
        prop_js(cam.id, 'positionX', f"return {CX}+sk({A_ * ax_:.3f},{json.dumps(fq[0])},{json.dumps(ph[0])});")
        prop_js(cam.id, 'positionY', f"return {CY}+sk({A_},{json.dumps(fq[1])},{json.dumps(ph[1])});")
    if s.get('plate') is not None:
        grade_plate(s, s['plate'])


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
        px.append("1080*(1-rp(0,0.2667,'WHIP'))")
        rot.append("4*(1-rp(0,0.2667,'WHIP'))")
        dblur.append("70*vl(0,0.2667,'WHIP')/5")
    if s['tout'] == 'whip':
        px.append(f"-1080*rp({To:.4f},{To + 8 / FPS:.4f},'WHIP')")
        rot.append(f"-4*rp({To:.4f},{To + 8 / FPS:.4f},'WHIP')")
        dblur.append(f"70*vl({To:.4f},{To + 8 / FPS:.4f},'WHIP')/5")
    if s['tin'] == 'pushup':
        py.append("1920*(1-rp(0,0.2667,'WHIP'))")
        dblur.append("60*vl(0,0.2667,'WHIP')/5")
    if s['tout'] == 'pushup':
        py.append(f"-1920*rp({To:.4f},{To + 8 / FPS:.4f},'WHIP')")
        dblur.append(f"60*vl({To:.4f},{To + 8 / FPS:.4f},'WHIP')/5")
    if s['tin'] == 'curved':
        py.append("-1920*(1-rp(0,0.3333,'WHIP'))")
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

# Drone-feed and targeting HUDs (see hud.py), then the in-scene two-tier titles (see typography.py)
exec(open(f'{WORK}/hud.py').read())
exec(open(f'{WORK}/typography.py').read())

# Scene 1: "PALANTIR KNOWS / EVERYTHING / ABOUT YOU." hard cuts on the spoken words (f89, f101, f110, f128, f139)
for n, isred in block_lines("S1d block", [[("PALANTIR", 89), ("KNOWS", 101)], [("EVERYTHING", 110)], [("ABOUT", 128), ("YOU.", 139)]],
                            860, 560, 'Anton', end=150, red_words=("YOU.",)):
    if isred:
        fx_red(n)
        TYPE_RED.append(n)
    else:
        fx_shadow(n, 22, 0.65, 6)
        TYPE_IMPACT.append(n)

# Scene 9: "I'D TAKE / THE HINT." (f1089, f1093, f1099, f1103)
for n, isred in block_lines("S9d block", [[("I'D", 1089), ("TAKE", 1093)], [("THE", 1099), ("HINT.", 1103)]],
                            860, 940, 'Anton', end=END_CUT, red_words=("HINT.",)):
    if isred:
        fx_red(n)
        TYPE_RED.append(n)
    else:
        fx_shadow(n, 22, 0.65, 6)
        TYPE_IMPACT.append(n)

# Scene 3 (0:09.6-0:12.4): two-tier "The IRS has paid it over / $130 MILLION" above the TV, carried across the cut
# into the archive; the number pops letter by letter (hard cuts "$1" f328, "30" f341, M-I-L-L-I-O-N f349-361),
# and the whole block rides out with the push-up.
NUM = "$130 MILLION"
nsz = 880 / tw('Anton', 100, NUM) * 100
_ln4, (_, _, _, _l4y) = title_nodes("T04 lead", [(LEAD, [("The", 287), ("IRS", 289), ("has", 299), ("paid", 309), ("it", 316),
                                                         ("over", 320)])], CX, 300, 380)
num_base = _l4y + 46 + capH('Anton', nsz)
num_nodes = []
for a_, b_, f0 in [(0, 2, 328), (2, 4, 341), (5, 6, 349), (6, 7, 351), (7, 8, 353), (8, 9, 355), (9, 10, 357), (10, 11, 359), (11, 12, 361)]:
    pc = NUM[a_:b_]
    n = text(f"T04 number '{pc}'", f0, 380, pc, 'Anton', nsz, CX - 440 + tw('Anton', nsz, NUM[:a_]), num_base, WHITE, "left")
    fx_shadow(n, 22, 0.65, 6)
    num_nodes.append(n)
_g4l = group("T04 lead 'The IRS has paid it over'", 287, 380, _ln4)
vox(_g4l, 'title')
_g4n = group("T04 '$130 MILLION'", 328, 380, num_nodes)
vox(_g4n, 'impact')
g_num = group("T04 'The IRS has paid it over / $130 MILLION' (rides out with the push-up)", 287, 380, [_g4l, _g4n])
POSTFX.append(lambda: ride(g_num, 372, 'pushup_out'))

# Scene 2: "one of its / FIRST INVESTORS" in the "$130 MILLION" style (hard cuts f207, f209, f219), rides in with the whip
t_small = text("S2b title 'one of its'", 207, 243, "one of its", 'Archivo', 54, CX, 392, WHITE, "center", tracking=-10)
fx_shadow(t_small, 14, 0.6, 3)
_k2 = "FIRST INVESTORS"
_s2 = 880 / tw('Anton', 100, _k2) * 100
_b2 = 392 + 46 + capH('Anton', _s2)
t_first = text("S2b title 'FIRST'", 209, 243, "FIRST", 'Anton', _s2, CX - 440, _b2, WHITE, "left")
t_inv = text("S2b title 'INVESTORS'", 219, 243, "INVESTORS", 'Anton', _s2, CX - 440 + tw('Anton', _s2, "FIRST "), _b2, RED, "left")
fx_shadow(t_first, 22, 0.65, 6)
fx_red(t_inv)             # same red treatment as "HINT."
_g2l = group("S2b lead 'one of its'", 207, 243, [t_small])
vox(_g2l, 'title')
_g2k = group("S2b key 'FIRST INVESTORS'", 209, 243, [t_first, t_inv])
vox(_g2k, 'impact')
g_title = group("S2b two-tier title (rides in with the whip)", 207, 243, [_g2l, _g2k])

POSTFX.append(lambda: ride(g_title, 207, 'whip_in'))

# Scene 7: "spy on people." reference red type below the slit (f896, f904, f910), on a soft dark pad
SP = 104
sp_words = [("spy", 896), ("on", 904), ("people.", 910)]
sp_w = tw('ArchivoBlack', SP, "spy on people.")
spc = capH('ArchivoBlack', SP)
for i, (wd, f0) in enumerate(sp_words):
    pre_ = " ".join(x for x, _ in sp_words[:i]) + (" " if i else "")
    left = CX - sp_w / 2 + tw('ArchivoBlack', SP, pre_)
    wdw = tw('ArchivoBlack', SP, wd)
    n = text(f"S7c red '{wd}'", f0, 923, wd, 'ArchivoBlack', SP, left + wdw / 2, 1420, RED, "left", (wdw / 2, -spc / 2))
    fx_red(n)
    pop(n)
    TYPE_RED.append(n)
pad_w, pad_h = sp_w + 320, spc + 300
pad = rect("S7c soft dark pad under the red line", 896, 923, CX - pad_w / 2, 1420 - spc / 2 - pad_h / 2, pad_w, pad_h, [0, 0, 0, 0],
           fill_paint={"type": "gradient", "gradientType": "radial", "start": [pad_w / 2, pad_h / 2], "end": [pad_w / 2, 0],
                       "stops": [{"offset": 0, "color": [0, 0, 0, 0.82]}, {"offset": 0.55, "color": [0, 0, 0, 0.6]},
                                 {"offset": 1, "color": [0, 0, 0, 0]}]})

# ---------------------------------------------------------------- captions (Space Mono on the dark box)
SPECIAL = {('L01', "There's"), ('L01', 'a'), ('L01', 'company'), ('L01', 'Palantir'), ('L01', 'knows'), ('L01', 'everything'),
           ('L01', 'about'), ('L01', 'you.'), ('L02', 'Alex'), ('L02', 'Karp,'), ('L02', 'one'), ('L02', 'of'), ('L02', 'its'),
           ('L02', 'first'), ('L02', 'investors'), ('L02', 'the'), ('L02', "CIA's"), ('L02', 'venture'), ('L02', 'fund.'),
           ('L03', 'IRS'), ('L03', 'over'), ('L03', 'a'), ('L03', 'hundred'), ('L03', 'and'), ('L03', 'thirty'),
           ('L03', 'million'), ('L03', 'dollars'), ('L07', 'spy'), ('L07', 'on'), ('L07', 'people.'), ('L08', 'They'),
           ('L08', 'chose'), ('L08', 'it.'), ('L09', "I'd"), ('L09', 'take'), ('L09', 'the'), ('L09', 'hint.')}
CUTS = [52, 86, 150, 207, 243, 285, 317, 372, 425, 458, 530, 577, 619, 639, 664, 703, 749, 760, 784, 828, 893, 923, 967, 989,
        1022, 1055, 1086, END_CUT]


def cap_y(f):
    if 372 <= f < 425:
        return 550
    if 458 <= f < 530:
        return 380
    return 1363


def cap_box(f):
    return 0.86 if (52 <= f < 86 or 703 <= f < 737) else 0.55


cap_items = []
for i, w in enumerate(WORDS):
    if (w['line'], w['word']) in SPECIAL or w['f'] in TITLE_COVER or (w['line'], w['f']) == ('L02', 195):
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
black_end = rect("END hard stop to black", END_CUT, TOTAL_F, 0, 0, W, H, [0, 0, 0, 1])

g_caps = group("TYPE captions (Space Mono)", 0, TOTAL_F, CAPS)


def span_group(name, nodes, preset):
    gs_ = min(n.start for n in nodes)
    ge_ = max(n.end for n in nodes)
    g = group(name, gs_, ge_, nodes)
    vox(g, preset)
    return g


TYPE_GROUPS = [span_group("TYPE impact block, Scene 1 (Anton)", [n for n in TYPE_IMPACT if n.start < 300], 'impact'),
               span_group("TYPE impact block, Scene 9 (Anton)", [n for n in TYPE_IMPACT if n.start > 1000], 'impact'),
               span_group("TYPE red 'YOU.' (Anton)", [n for n in TYPE_RED if n.start < 300], 'red'),
               span_group("TYPE red 'spy on people.' (Archivo Black)", [n for n in TYPE_RED if 800 < n.start < 1000] + [pad], 'red'),
               span_group("TYPE red 'HINT.' (Anton)", [n for n in TYPE_RED if n.start > 1000], 'red')]

shot_groups = {s['k']: build_shot(s) for s in SHOTS}
order = [s['k'] for s in SHOTS][::-1]
i7, i8 = order.index('S7c'), order.index('S8a')
order[i7], order[i8] = order[i8], order[i7]
master_kids = [grain, halftone, vign, edge, bottom, lift, black_end] + TYPE_GROUPS + SCREEN_TITLES + [g_caps, g_num, g_title] + \
              [shot_groups[k] for k in order] + [rect("BG black", 0, TOTAL_F, 0, 0, W, H, [0, 0, 0, 1])]
master = group("MASTER (picture steps at 20 fps like the reference)", 0, TOTAL_F, master_kids)
for n in [master, map_layer]:
    n.emit()
vo = nid()
A.append({"type": "createFxAudioLayer", "compositionId": "main", "layerId": vo, "name": "VO processed 110%",
          "activeRange": {"start": 0, "duration": VO_MS}, "sourceRange": {"start": 0, "duration": VO_MS},
          "sourceIntrinsicDuration": VO_MS, "source": {"assetId": "vo"}, "volume": 1.0,
          "metadata": {"isAiEdit": False, "modality": "voiceover", "source": "uploaded", "sourceName": "VO_processed_110.wav"}})
A.append({"type": "updateFxComposition", "compositionId": "main", "startTimeMs": 0, "durationMs": ms(TOTAL_F)})

effect(master.id, {"type": "posterizeTime", "frameRate": 20})
effect(grain.id, {"type": "grain", "amount": 0.32, "size": 1.3, "softness": 0.2, "seed": 1, "aspectRatio": 1},
       {"seed": "return Math.floor(t*30)%997+1;"})
effect(halftone.id, {"type": "customShader", "name": "halftoneScreen",
                     "description": "Fine dark round-dot screen over everything below, 7 px pitch at 1080 px wide.",
                     "wgsl": open(f'{WORK}/calib/halftone.wgsl').read(),
                     "params": [{"name": "pitch", "description": "Dot pitch in pixels on a 1080-wide canvas.", "min": 2, "max": 40, "default": 7},
                                {"name": "strength", "description": "How dark the dots are, 0..1.", "min": 0, "max": 1, "default": 0.18}],
                     "textureInputs": []})
effect(edge.id, {"type": "customShader", "name": "edgeBlur",
                 "description": "Sharp centre, blur growing toward the frame edges on an elliptical falloff (13-tap disk).",
                 "wgsl": open(f'{WORK}/shaders/edge_blur.wgsl').read(),
                 "params": [{"name": "radius", "description": "Blur radius at the edges, pixels on a 1080-wide canvas.", "min": 0, "max": 40, "default": 13},
                            {"name": "inner", "description": "Ellipse distance where the blur starts (1 = sharp-area ellipse edge).", "min": 0, "max": 3, "default": 0.85},
                            {"name": "outer", "description": "Ellipse distance where the blur reaches full radius.", "min": 0, "max": 3, "default": 1.45}],
                 "textureInputs": []})
effect(lift.id, {"type": "levels", "gamma": 1, "inputBlack": 0, "inputWhite": 255, "outputBlack": 10, "outputWhite": 255})
for s in SHOTS:
    camera_motion(s)
    transitions(s)
for fn in POSTFX:
    fn()
POST.append({"type": "addFxMixerEffect", "compositionId": "main",
             "effect": {"id": 7001, "enabled": True,
                        "effect": {"type": "limiter", "inputDb": 2.7, "ceilingDb": -2.2, "releaseMs": 80,
                                   "lookaheadMs": 5, "stereoLink": 1, "truePeak": True}}})

# Music edit and sound effects (see sound_design.py)
exec(open(f'{WORK}/sound_design.py').read())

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
