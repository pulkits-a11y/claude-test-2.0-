"""Builder library for the Wispr x Doorlist reel (Tesseract action batches).

Every time argument is a composition frame (25 fps). The library converts to
each layer's local clock: a child's activeRange and every keyframe's layerTime
are measured from the start of the layer's parent / the layer itself.

Keyframes always carry a named curve from plan section 10 (the first key of a
track repeats the curve of the second key; Tesseract ignores the first key's
easing). Stepped changes are made with separate layers or activeRange windows,
never with hold or linear keys.
"""
import json, math, os, random
from PIL import ImageFont
from tess import CURVES, FPS, shader_src

ROOT = '/home/user/claude-test-2.0-/wispr-doorlist/reel'
FONTS = ROOT + '/source/fonts/'
NEWS = FONTS + 'Newsreader-VariableFont_opsz,wght.ttf'
INTER = FONTS + 'Inter-VariableFont_opsz,wght.ttf'
NEWS_FAMILY = 'Newsreader 16pt'
ANTON_FAMILY = 'Anton'
STATIC_FONTS = {'Anton': FONTS + 'Anton-Regular.ttf', 'Bebas Neue': FONTS + 'BebasNeue-Regular.ttf'}
INTER_FAMILY = 'Inter'
C = 'main'
W, H = 1920, 1080


def ms(f):
    return int(round(f * 1000 / FPS))


def ease(name):
    if name == "hold":
        return {"type": "hold"}
    x1, y1, x2, y2 = CURVES[name]
    return {"type": "cubicBezier", "x1": x1, "y1": y1, "x2": x2, "y2": y2}


def blur_b(sigma):
    """Plan blur (CSS px = Gaussian sigma) -> Tesseract gaussianBlur blurriness.
    Measured on this build: sigma ~= 0.32 * (blurriness - 8)."""
    return round(sigma / 0.32 + 8, 1)


def hexc(h, a=1.0):
    h = h.lstrip('#')
    return [int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a]


# ---------------------------------------------------------------- fonts
_fcache = {}


def pil_font(family, size, wght, opsz):
    key = (family, size, wght, opsz)
    if key in _fcache:
        return _fcache[key]
    if family in STATIC_FONTS:
        f = ImageFont.truetype(STATIC_FONTS[family], size)
        _fcache[key] = f
        return f
    path = NEWS if family == NEWS_FAMILY else INTER
    f = ImageFont.truetype(path, size)
    axes = f.get_variation_axes()
    vals = []
    for a in axes:
        n = a['name'] if isinstance(a['name'], str) else a['name'].decode()
        vals.append(wght if n.lower().startswith('weight') else opsz)
    f.set_variation_by_axes(vals)
    _fcache[key] = f
    return f


class Style:
    def __init__(self, family, style, size, wght, opsz, tracking=0, color='#FFFFFF', alpha=1.0, shadow=False):
        self.family, self.style, self.size, self.wght, self.opsz = family, style, size, wght, opsz
        self.tracking = tracking          # 1/1000 em
        self.color, self.alpha, self.shadow = color, alpha, shadow

    def font(self):
        return pil_font(self.family, self.size, self.wght, self.opsz)

    def advance(self, text):
        f = self.font()
        return f.getlength(text) + self.tracking * self.size / 1000.0 * len(text)

    def ink(self, text):
        """Ink box (l, t, r, b) relative to the pen origin on the baseline."""
        l, t, r, b = self.font().getbbox(text, anchor='ls')
        r += self.tracking * self.size / 1000.0 * (len(text) - 1)
        return l, t, r, b

    def cap(self):
        l, t, r, b = self.font().getbbox('H', anchor='ls')
        return -t

    def with_(self, **kw):
        s = Style(self.family, self.style, self.size, self.wght, self.opsz, self.tracking, self.color, self.alpha, self.shadow)
        for k, v in kw.items():
            setattr(s, k, v)
        return s


# plan section 9
CAPTION = Style(NEWS_FAMILY, 'Regular', 48, 400, 36, 0, '#FFFFFF', 1.0, True)
EMPH = Style(NEWS_FAMILY, 'Medium', 62, 500, 48, 0, '#FFFFFF', 1.0, True)
CAPTION_DARK = CAPTION.with_(color='#111111', shadow=False)
EMPH_DARK = EMPH.with_(color='#111111', shadow=False)
BIG_SERIF = Style(NEWS_FAMILY, 'SemiBold', 340, 600, 72, -20)
STAT_NUM = Style(NEWS_FAMILY, 'Regular', 320, 400, 72, 0)
STAT_LABEL = Style(NEWS_FAMILY, 'Regular', 54, 400, 48, 0)
LARGE_SERIF = Style(NEWS_FAMILY, 'Regular', 150, 400, 72, -10)
BIG_SANS = Style(INTER_FAMILY, 'Bold', 260, 700, 32, -30, '#E9E9E9')
BEAT = Style(INTER_FAMILY, 'SemiBold', 44, 600, 32, -10)
EDITORIAL = Style(NEWS_FAMILY, 'Regular', 46, 400, 36, 0, '#111111')
EDITORIAL_EMPH = Style(NEWS_FAMILY, 'Medium', 60, 500, 48, 0, '#111111')
UI_LABEL = Style(INTER_FAMILY, 'Medium', 30, 500, 32, 0, '#FFFFFF', 0.7)

# glow radii (sigma px, plan section 6)
GLOW_TIGHT, GLOW_WIDE = 10, 48
GLOW_TIGHT_BIG, GLOW_WIDE_BIG = 20, 96


class Builder:
    def __init__(self):
        self.A = []
        self._id = 100
        self._eff = 10000
        self._kf = 0
        self._fv = 50000
        self.start = {None: 0}     # layer id -> comp frame where its local clock starts
        self.end = {None: 10**9}   # layer id -> comp frame where it ends (exclusive)
        self.parent = {}
        self.names = {}
        self.screen_layers = []    # layers to patch to blendMode screen after apply
        self.blend_patch = {}

    # ---- ids
    def nid(self):
        self._id += 1
        return self._id

    def neff(self):
        self._eff += 1
        return self._eff

    def nfv(self):
        self._fv += 1
        return self._fv

    def kid(self, p):
        self._kf += 1
        return f"{p}{self._kf}"

    # ---- time helpers
    def rng(self, parent, a, b):
        s = self.start[parent]
        assert a >= s, ('starts before parent', self.names.get(parent), a, s)
        assert b <= self.end[parent], ('ends after parent', self.names.get(parent), b, self.end[parent])
        assert b > a, ('empty range', a, b)
        self._pending_end = b
        return {"start": ms(a) - ms(s), "duration": ms(b) - ms(a)}

    def _reg(self, lid, parent, a, name):
        self.end[lid] = self._pending_end
        self.start[lid] = a
        self.parent[lid] = parent
        self.names[lid] = name

    def _base(self, typ, lid, name, parent, a, b, extra):
        act = {"type": typ, "compositionId": C, "layerId": lid, "name": name,
               "activeRange": self.rng(parent, a, b), "insertIndex": {"type": "append"}}
        if parent is not None:
            act["parentLayerId"] = parent
        act.update(extra)
        self.A.append(act)
        self._reg(lid, parent, a, name)
        return lid

    # Layers are appended (placed below every current sibling), so callers
    # create layers top-to-bottom within each parent.
    def group(self, name, parent, a, b, pos=(0, 0), anchor=(0, 0), scale=(100, 100), rot=0, opacity=100):
        lid = self.nid()
        return self._base("createFxGroupLayer", lid, name, parent, a, b,
                          {"transform": xf(pos, anchor, scale, rot, opacity)})

    def adjust(self, name, parent, a, b):
        lid = self.nid()
        return self._base("createFxAdjustmentLayer", lid, name, parent, a, b, {"transform": xf()})

    def rect(self, name, parent, a, b, size, color, pos=(0, 0), anchor=None, radius=0, opacity=100, rot=0,
             stroke=None, fill=True, scale=(100, 100), gradient=None):
        lid = self.nid()
        if anchor is None:
            anchor = (size[0] / 2, size[1] / 2)
        r = {"size": [float(size[0]), float(size[1])], "fillColor": color, "roundness": float(radius)}
        if not fill:
            r["fillEnabled"] = False
        if stroke:
            r.update({"strokeEnabled": True, "strokeColor": stroke[0], "strokeWidth": float(stroke[1])})
        if gradient:
            r["fillPaint"] = gradient
        return self._base("createFxRectLayer", lid, name, parent, a, b,
                          {"transform": xf(pos, anchor, scale, rot, opacity), "rect": r})

    def shape(self, name, parent, a, b, commands, fill=None, stroke=None, pos=(0, 0), anchor=(0, 0),
              scale=(100, 100), rot=0, opacity=100, fill_rule="nonZeroWinding", trim=None, ellipse=None,
              cap="round"):
        """trim=(start%, end%, offset_deg[, mode]) adds a TrimPaths modifier (animate trimStart/trimEnd/
        trimOffset); ellipse=((cx, cy), (w, h)) uses the ellipse generator instead of `commands`."""
        lid = self.nid()
        fills = []
        if fill:
            fills.append({"paint": {"type": "solid", "color": fill}, "fillRule": fill_rule,
                          "blendMode": "normal", "opacity": 1.0})
        strokes = []
        if stroke:
            col, width, dashes = stroke
            strokes.append({"paint": {"type": "solid", "color": col}, "width": float(width), "cap": cap,
                            "join": "round", "miterLimit": 4.0, "blendMode": "normal", "opacity": 1.0,
                            "dashes": dashes, "dashOffset": 0.0})
        shp = {"path": {"commands": commands or []}, "fills": fills, "strokes": strokes}
        if ellipse:
            (ex, ey), (ew, eh) = ellipse
            shp["ellipse"] = {"position": [float(ex), float(ey)], "size": [float(ew), float(eh)], "reversed": False}
        if trim:
            t0, t1, toff = trim[:3]
            shp["trim"] = {"start": float(t0), "end": float(t1), "offset": float(toff),
                           "mode": trim[3] if len(trim) > 3 else "simultaneously"}
        return self._base("createFxShapeLayer", lid, name, parent, a, b,
                          {"transform": xf(pos, anchor, scale, rot, opacity), "shape": shp})

    def image(self, name, parent, a, b, asset, src_rect, pos=(960, 540), anchor=None, size=None, scale=(100, 100),
              rot=0, opacity=100):
        """Image layer. The layer content is the source rect fitted (cover) to the comp frame,
        so `size` (w, h) on screen is reached with scale = size/comp."""
        lid = self.nid()
        x, y, w, h = src_rect
        if anchor is None:
            anchor = (W / 2, H / 2)
        return self._base("createFxImageLayer", lid, name, parent, a, b,
                          {"transform": xf(pos, anchor, scale, rot, opacity),
                           "source": {"assetId": asset, "fit": "cover",
                                      "sourceRect": {"x": float(x), "y": float(y), "width": float(w), "height": float(h)}}})

    def video(self, name, parent, a, b, asset, src_in_ms, intrinsic_ms, src_rect, pos=(960, 540), anchor=(960, 540),
              scale=(100, 100), rot=0, opacity=100, fit="cover"):
        lid = self.nid()
        x, y, w, h = src_rect
        dur = ms(b) - ms(a)
        assert src_in_ms + dur <= intrinsic_ms, (name, src_in_ms, dur, intrinsic_ms)
        return self._base("createFxVideoLayer", lid, name, parent, a, b,
                          {"transform": xf(pos, anchor, scale, rot, opacity),
                           "sourceRange": {"start": int(src_in_ms), "duration": dur},
                           "sourceIntrinsicDuration": int(intrinsic_ms), "volume": 0.0,
                           "source": {"assetId": asset, "fit": fit,
                                      "sourceRect": {"x": float(x), "y": float(y), "width": float(w), "height": float(h)}}})

    def text(self, name, parent, a, b, txt, st, pos, opacity=100, justification='left', scale=(100, 100),
             anchor=(0, 0), rot=0, color=None, alpha=None):
        lid = self.nid()
        col = hexc(color or st.color, st.alpha if alpha is None else alpha)
        stx = {"text": txt, "fontFamily": st.family, "fontStyle": st.style, "fontSize": st.size,
               "fillColor": col, "justification": justification, "strokeWidth": 0,
               }
        if st.family not in STATIC_FONTS:
            stx["fontVariations"] = {"id": self.nfv(), "axes": {"opsz": st.opsz, "wght": st.wght}}
        if st.tracking:
            stx["tracking"] = st.tracking
        self._base("createFxTextLayer", lid, name, parent, a, b,
                   {"transform": xf(pos, anchor, scale, rot, opacity), "sourceText": stx})
        if st.shadow:
            self.effect(lid, {"type": "dropShadow", "enabled": True, "blendMode": "normal", "blurRadius": 12,
                              "color": [0, 0, 0, 0.45], "offset": [0, 2], "spreadRadius": 0})
        return lid

    # ---- effects
    def effect(self, lid, eff):
        eid = self.neff()
        self.A.append({"type": "addFxLayerEffect", "compositionId": C, "layerId": lid, "effectId": eid, "effect": eff})
        return eid

    def blur(self, lid, sigma):
        return self.effect(lid, {"type": "gaussianBlur", "blurriness": blur_b(sigma)})

    def shader(self, lid, name, desc, src, params):
        return self.effect(lid, {"type": "customShader", "name": name, "description": desc, "wgsl": shader_src(src),
                                 "params": params})

    def footage_look(self, lid, seed, grade=1.0, sepia=0.0, duotone=0.0, invert=0.0, dim=0.25, grain=0.18):
        P = lambda n, d, lo, hi, v: {"name": n, "description": d, "min": lo, "max": hi, "default": v}
        return self.shader(lid, "footageLook", "Plan section 6 grade, section 8 treatment, dim layer and clip grain.",
                           'footage_look.wgsl', [
                               P("animationTime", "Engine clock in seconds.", 0, 3600, 0),
                               P("seed", "Grain seed (fixed per clip).", 0, 1000, seed),
                               P("grade", "Warm cinematic grade mix.", 0, 1, grade),
                               P("sepia", "Sepia print mix.", 0, 1, sepia),
                               P("duotone", "Red-orange duotone mix.", 0, 1, duotone),
                               P("invert", "Negative mix.", 0, 1, invert),
                               P("dim", "Black dim layer opacity.", 0, 1, dim),
                               P("grain", "Clip grain overlay opacity.", 0, 1, grain),
                               P("_pad0", "Unused.", 0, 1, 0), P("_pad1", "Unused.", 0, 1, 0),
                               P("_pad2", "Unused.", 0, 1, 0), P("_pad3", "Unused.", 0, 1, 0)])

    def mask(self, lid, mask_lid, inverted=False, feather=0):
        self.A.append({"type": "setFxLayerMasks", "compositionId": C, "layerId": lid,
                       "masks": [{"id": self.neff(), "layer": mask_lid, "mode": "add", "inverted": inverted,
                                  "feather": [float(feather), float(feather)], "expansion": 0, "opacity": 1}]})

    def matte(self, lid, matte_lid, mode="alpha"):
        self.A.append({"type": "setFxLayerTrackMatte", "compositionId": C, "layerId": lid,
                       "matteLayerId": matte_lid, "mode": mode})

    def motion_blur(self, lid):
        self.A.append({"type": "setFxLayerMotionBlur", "compositionId": C, "layerId": lid, "enabled": True})

    def screen(self, lid):
        self.blend_patch[lid] = "screen"

    # ---- keyframes
    def keys(self, lid, prop, pts, tag='k'):
        """pts: [(comp_frame, value, curve), ...]; value float."""
        s = self.start[lid]
        pts = sorted(pts, key=lambda p: p[0])
        byt = {}
        for p in pts:                      # two keys on the same ms: the later one in the list wins
            byt[ms(p[0])] = p
        pts = [byt[t] for t in sorted(byt)]
        assert ms(pts[0][0]) >= ms(s), ('key before layer start', lid, prop, pts[0][0], s)
        kfs = []
        for i, (f, v, cv) in enumerate(pts):
            curve = cv if i > 0 else (pts[1][2] if len(pts) > 1 else cv)
            kfs.append({"id": self.kid(tag), "layerTime": ms(f) - ms(s),
                        "value": {"type": "float", "value": float(v)}, "easing": ease(curve)})
        self.A.append({"type": "setFxPropertyKeyframes", "compositionId": C,
                       "property": {"layerId": lid, "propertyType": prop}, "keyframes": kfs})

    def bake(self, lid, prop, f0, f1, fn, step=0.5, tag='bk'):
        """motion-curves bake: sample fn(t) (t = 0..1 over comp frames f0..f1) every `step` frames and
        write linear keys, so overshoot-twice, anticipation, stretch and decaying shapes survive exactly."""
        n = max(2, int(round((f1 - f0) / step)) + 1)
        pts = [(f0 + (f1 - f0) * k / (n - 1), fn(k / (n - 1)), 'linear') for k in range(n)]
        self.keys(lid, prop, pts, tag)

    def keys_xy(self, lid, which, pts, tag='k'):
        """which: 'position' | 'scale' | 'anchorPoint'; pts: [(frame, (x, y), curve)]"""
        names = {'position': ('positionX', 'positionY'), 'scale': ('scaleX', 'scaleY'),
                 'anchorPoint': ('anchorPointX', 'anchorPointY')}[which]
        pts = [(f, v if isinstance(v, (tuple, list)) else (v, v), c) for f, v, c in pts]
        self.keys(lid, names[0], [(f, v[0], c) for f, v, c in pts], tag)
        self.keys(lid, names[1], [(f, v[1], c) for f, v, c in pts], tag)

    def effect_keys(self, lid, eid, param, pts, tag='e'):
        s = self.start[lid]
        pts = sorted(pts, key=lambda p: p[0])
        kfs = []
        for i, (f, v, cv) in enumerate(pts):
            curve = cv if i > 0 else (pts[1][2] if len(pts) > 1 else cv)
            kfs.append({"id": self.kid(tag), "layerTime": ms(f) - ms(s),
                        "value": {"type": "float", "value": float(v)}, "easing": ease(curve)})
        self.A.append({"type": "setFxLayerEffectParamAnimator", "compositionId": C, "layerId": lid,
                       "effectId": eid, "paramName": param, "dependencies": [],
                       "animator": {"type": "keyframes", "enabled": True, "keyframes": kfs}})


def xf(pos=(0, 0), anchor=(0, 0), scale=(100, 100), rot=0.0, opacity=100.0):
    return {"anchorPoint": [float(anchor[0]), float(anchor[1])],
            "position": [float(pos[0]), float(pos[1])],
            "scale": [float(scale[0]), float(scale[1])],
            "rotation": float(rot), "opacity": float(opacity)}


def radial(size, alpha):
    """Radial white gradient paint for a rect of `size`, alpha at centre -> 0 at the rect's half width."""
    w, h = size
    return {"type": "gradient", "gradientType": "radial", "start": [w / 2, h / 2], "end": [w, h / 2],
            "stops": [{"offset": 0.0, "color": [1, 1, 1, alpha]}, {"offset": 0.55, "color": [1, 1, 1, alpha * 0.45]},
                      {"offset": 1.0, "color": [1, 1, 1, 0.0]}]}


def rrect_path(x, y, w, h, r):
    """Rounded-rect path commands (cubic arcs)."""
    k = 0.5523 * r
    return [{"type": "moveTo", "x": x + r, "y": y},
            {"type": "lineTo", "x": x + w - r, "y": y},
            {"type": "cubicTo", "c1x": x + w - r + k, "c1y": y, "c2x": x + w, "c2y": y + r - k, "x": x + w, "y": y + r},
            {"type": "lineTo", "x": x + w, "y": y + h - r},
            {"type": "cubicTo", "c1x": x + w, "c1y": y + h - r + k, "c2x": x + w - r + k, "c2y": y + h, "x": x + w - r, "y": y + h},
            {"type": "lineTo", "x": x + r, "y": y + h},
            {"type": "cubicTo", "c1x": x + r - k, "c1y": y + h, "c2x": x, "c2y": y + h - r + k, "x": x, "y": y + h - r},
            {"type": "lineTo", "x": x, "y": y + r},
            {"type": "cubicTo", "c1x": x, "c1y": y + r - k, "c2x": x + r - k, "c2y": y, "x": x + r, "y": y},
            {"type": "close"}]
