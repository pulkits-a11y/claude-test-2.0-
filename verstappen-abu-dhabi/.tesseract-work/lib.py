"""Helpers for generating the Verstappen reel as a Tesseract action batch.

Timeline is 30 fps. Frame f maps to floor(f * 1000 / 30) ms, so a window
[f0, f1) contains exactly frames f0..f1-1 whether the renderer samples exact or
rounded frame times.
"""
import math

FPS = 30
W, H = 1080, 1920
COMP = "main"

# Named eases from the plan (cubic-bezier control points).
EASE = {
    "linear": None,
    "easeInOutQuad": (0.45, 0, 0.55, 1),
    "easeOutQuad": (0.5, 1, 0.89, 1),
    "easeInOutSine": (0.37, 0, 0.63, 1),
    "easeInQuad": (0.11, 0, 0.5, 0),
    "easeInOutCubic": (0.65, 0, 0.35, 1),
    "easeInCubic": (0.32, 0, 0.67, 0),
    "easeOutCubic": (0.33, 1, 0.68, 1),
    "easeInQuart": (0.5, 0, 0.75, 0),
    "easeOutQuart": (0.25, 1, 0.5, 1),
    "easeInExpo": (0.7, 0, 0.84, 0),
    "easeOutExpo": (0.16, 1, 0.3, 1),
}


def ms(frame):
    return math.floor(frame * 1000 / FPS)


def rng(f0, f1):
    return {"start": ms(f0), "duration": ms(f1) - ms(f0)}


def easing(name):
    if name == "hold":
        return {"type": "hold"}
    if name == "linear" or name is None:
        return {"type": "linear"}
    x1, y1, x2, y2 = EASE[name]
    return {"type": "cubicBezier", "x1": x1, "y1": y1, "x2": x2, "y2": y2}


def xf(anchor=(0, 0), pos=(0, 0), scale=100, rot=0, opacity=100):
    s = scale if isinstance(scale, (list, tuple)) else (scale, scale)
    return {"anchorPoint": list(anchor), "position": list(pos), "scale": list(s),
            "rotation": rot, "opacity": opacity}


class Batch:
    def __init__(self):
        self.actions = []
        self.next_id = 1000
        self.kf_seq = 0

    def nid(self):
        self.next_id += 1
        return self.next_id

    def add(self, a):
        a.setdefault("compositionId", COMP)
        self.actions.append(a)
        return a

    # ---- keyframes -------------------------------------------------------
    def keys(self, layer, prop, keys, layer_start_frame=0):
        """keys: list of (frame_absolute, value, ease_into_this_key).

        Tesseract applies a keyframe's easing to the segment that ENDS at it ("easing belongs to the
        destination key", tesseract-motion motion.md), so each key carries its own ease. Keys on the
        same frame are merged (later value, earlier ease).
        """
        merged = []
        for f, v, e in sorted(keys, key=lambda k: k[0]):
            if merged and merged[-1][0] == f:
                merged[-1] = (f, v, merged[-1][2])
            else:
                merged.append((f, v, e))
        kfs = []
        for i, (f, v, e) in enumerate(merged):
            out = e if i > 0 else "linear"
            self.kf_seq += 1
            kfs.append({"id": f"k{self.kf_seq}", "layerTime": ms(f) - ms(layer_start_frame),
                        "value": {"type": "float", "value": float(v)}, "easing": easing(out)})
        self.add({"type": "setFxPropertyKeyframes", "property": {"layerId": layer, "propertyType": prop},
                  "keyframes": kfs})

    def scale_keys(self, layer, keys, layer_start_frame=0):
        self.keys(layer, "scaleX", keys, layer_start_frame)
        self.keys(layer, "scaleY", keys, layer_start_frame)

    def effect_keys(self, layer, effect_id, param, keys, layer_start_frame=0):
        """Keyframes on one effect parameter: keys as in keys()."""
        kfs = []
        for i, (f, v, e) in enumerate(sorted(keys, key=lambda k: k[0])):
            self.kf_seq += 1
            kfs.append({"id": f"k{self.kf_seq}", "layerTime": ms(f) - ms(layer_start_frame),
                        "value": {"type": "float", "value": float(v)}, "easing": easing(e if i else "linear")})
        self.add({"type": "setFxLayerEffectParamAnimator", "layerId": layer, "effectId": effect_id, "paramName": param,
                  "dependencies": [], "animator": {"type": "keyframes", "enabled": True, "keyframes": kfs}})

    def effect(self, layer, eff, eid=None):
        eid = eid or self.nid()
        self.add({"type": "addFxLayerEffect", "layerId": layer, "effectId": eid, "effect": eff})
        return eid

    def group(self, name, f0, f1, parent=None, index=None, transform=None, lid=None):
        lid = lid or self.nid()
        a = {"type": "createFxGroupLayer", "layerId": lid, "name": name, "activeRange": rng(f0, f1),
             "transform": transform or xf()}
        if parent is not None:
            a["parentLayerId"] = parent
        if index is not None:
            a["insertIndex"] = index
        self.add(a)
        return lid
