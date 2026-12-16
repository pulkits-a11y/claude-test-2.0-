"""Transitions in the style of the main reference reel (DgnPgKytZAl), all native and editable.

flash: a warm-white solid on the cut, fading out (easeOutQuad).
burn:  two overexposed, washed-out frames on the cut (exposure + desaturate + contrast), then a soft flash.
leak:  an orange radial light leak (screen) sweeping across the cut.
whip:  motion blur and a sideways slide: the outgoing shot smears out, the incoming one settles in.
"""
from lib import Batch, rng, ms, xf, easing, W, H


def _effect_keys(b, layer, effect_id, param, keys, layer_start):
    kfs = []
    for i, (f, v, e) in enumerate(keys):
        b.kf_seq += 1
        kfs.append({"id": f"tk{b.kf_seq}", "layerTime": ms(f) - ms(layer_start),
                    "value": {"type": "float", "value": float(v)}, "easing": easing(e if i else "linear")})
    b.add({"type": "setFxLayerEffectParamAnimator", "layerId": layer, "effectId": effect_id, "paramName": param,
           "dependencies": [], "animator": {"type": "keyframes", "enabled": True, "keyframes": kfs}})


def flash(b: Batch, parent, f, n=4, peak=95):
    lid = b.nid()
    b.add({"type": "createFxRectLayer", "layerId": lid, "name": f"FLASH {f}", "parentLayerId": parent,
           "insertIndex": 0, "activeRange": rng(f, f + n), "transform": xf(),
           "rect": {"size": [W, H], "fillColor": [1.0, 0.97, 0.93, 1]}})
    b.keys(lid, "opacity", [(f, peak, "linear"), (f + n, 0, "easeOutQuad")], f)
    return lid


def burn(b: Batch, parent, f, n=2):
    a = b.nid()
    b.add({"type": "createFxAdjustmentLayer", "layerId": a, "name": f"BURN {f}", "parentLayerId": parent,
           "insertIndex": 0, "activeRange": rng(f, f + n), "transform": xf()})
    b.effect(a, {"type": "exposure", "exposure": 2.2, "gammaCorrection": 1.0, "offset": 0.0})
    b.effect(a, {"type": "hueSaturation", "hue": 0, "saturation": -70, "lightness": 0})
    b.effect(a, {"type": "brightnessContrast", "brightness": 0, "contrast": 45})
    flash(b, parent, f + n, n=3, peak=40)
    return a


def leak(b: Batch, parent, f, n=10, color=(1.0, 0.42, 0.08)):
    """Peaks on the cut at f: in over 3 frames before it, out over the rest."""
    lid = b.nid()
    f0, f1 = f - 3, f - 3 + n
    r = 950
    b.add({"type": "createFxShapeLayer", "layerId": lid, "name": f"LEAK {f}", "parentLayerId": parent,
           "insertIndex": 0, "activeRange": rng(f0, f1), "transform": xf(),
           "shape": {"path": {"commands": [
               {"type": "moveTo", "x": -500, "y": -300}, {"type": "lineTo", "x": 1580, "y": -300},
               {"type": "lineTo", "x": 1580, "y": 2220}, {"type": "lineTo", "x": -500, "y": 2220},
               {"type": "close"}]},
               "fills": [{"paint": {"type": "gradient", "gradientType": "radial", "start": [540, 900],
                                    "end": [540 + r, 900],
                                    "stops": [{"offset": 0, "color": [1.0, 0.88, 0.62, 1]},
                                              {"offset": 0.35, "color": [*color, 0.85]},
                                              {"offset": 1, "color": [*color, 0]}]},
                          "fillRule": "nonZeroWinding", "blendMode": "normal", "opacity": 1}]}})
    b.add({"type": "updateLayerField", "layerId": lid, "propertyName": "blendMode", "value": "screen"})
    b.keys(lid, "positionX", [(f0, -650, "linear"), (f1, 650, "easeInOutQuad")], f0)
    b.keys(lid, "opacity", [(f0, 0, "linear"), (f, 100, "easeOutQuad"), (f1, 0, "easeInQuad")], f0)
    return lid


def whip(b: Batch, out_shot, in_shot, f, dist=260, n_out=3, n_in=4):
    """Horizontal whip: blur 0 -> 140 px and slide left on the outgoing shot, 140 -> 0 settling in."""
    lo, li = out_shot["layer"], in_shot["layer"]
    eo = b.effect(lo, {"type": "directionalBlur", "direction": 90, "blurLength": 0})
    _effect_keys(b, lo, eo, "blurLength", [(f - n_out, 0, "linear"), (f, 140, "easeInQuad")], out_shot["f0"])
    ox = out_shot["pos"][0]
    b.keys(lo, "positionX", [(f - n_out, ox, "linear"), (f, ox - dist, "easeInCubic")], out_shot["f0"])
    ei = b.effect(li, {"type": "directionalBlur", "direction": 90, "blurLength": 140})
    _effect_keys(b, li, ei, "blurLength", [(f, 140, "linear"), (f + n_in, 0, "easeOutQuad")], in_shot["f0"])
    ix = in_shot["pos"][0]
    b.keys(li, "positionX", [(f, ix + dist, "linear"), (f + n_in, ix, "easeOutCubic")], in_shot["f0"])


def build(b: Batch, groups, shots, transitions):
    by_id = {s["id"]: s for s in shots}
    for t in transitions:
        kind, scene, f = t[0], t[1], t[2]
        if kind == "flash":
            flash(b, groups[scene], f)
        elif kind == "burn":
            burn(b, groups[scene], f)
        elif kind == "leak":
            leak(b, groups[scene], f)
        elif kind == "whip":
            whip(b, by_id[t[3]], by_id[t[4]], f)


def flicker(b: Batch, parent, f, peak=90):
    """A double strobe on the cut: on for 1 frame, off for 1, on again and fading over 3 (hold keys)."""
    lid = b.nid()
    b.add({"type": "createFxRectLayer", "layerId": lid, "name": f"FLICKER {f}", "parentLayerId": parent,
           "insertIndex": 0, "activeRange": rng(f, f + 6), "transform": xf(),
           "rect": {"size": [W, H], "fillColor": [1.0, 0.97, 0.93, 1]}})
    b.keys(lid, "opacity", [(f, peak, "linear"), (f + 1, 0, "hold"), (f + 2, peak * 0.8, "hold"),
                            (f + 6, 0, "easeOutQuad")], f)
    return lid
