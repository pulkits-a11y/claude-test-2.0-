"""HAM_COLLAGE (Scene 3, frames 307-371): colour hero, black-and-white heads behind him,
a blurred trophy in front, and three jagged shards of his own face that stutter in.

Layers, top to bottom inside the HAM_COLLAGE group:
  C09 trophy (blur 12)
  HERO group (pull-back 128 -> 102 -> 100): shards S1-S3 above the matted hero
  hero before 325 (own background, 128 -> 129)
  C07 (930, 840) sharp, C08 (1000, 560) blur 2, C06 (190, 760) blur 4  - black and white
  backdrop: blurred, darkened copy of the hero from 325
"""
from lib import Batch, rng, ms, xf
import footage as fo

F0, F1, FX = 307, 371, 325
TOTAL = 1154

# Shard on-windows [start, end) from the plan's frame table.
WINDOWS = {
    "S1": [(325, 328), (346, 352), (352, 371)],
    "S2": [(328, 331), (340, 346), (349, 352), (352, 371)],
    "S3": [(334, 337), (343, 346), (352, 371)],
}
SHARD_LOOK = {  # scale %, offset (x, y), brightness
    "S1": (112, (0, -14), 6),
    "S2": (118, (18, 10), 0),
    "S3": (115, (22, -6), 0),
}

JITTER_JS = """
// Settled jitter: +/-2 px, a new seeded value every 2 frames (stepped, no interpolation).
const seed = %d;
const step = Math.floor(input.time.seconds * 15);
const x = Math.sin((step + 1) * 12.9898 + seed * 78.233) * 43758.5453;
return %f + ((x - Math.floor(x)) * 2 - 1) * 2;
"""


def fill_white():
    return [{"paint": {"type": "solid", "color": [1, 1, 1, 1]}, "fillRule": "nonZeroWinding",
             "blendMode": "normal", "opacity": 1}]


def poly(pts):
    c = [{"type": "moveTo", "x": pts[0][0], "y": pts[0][1]}]
    c += [{"type": "lineTo", "x": x, "y": y} for x, y in pts[1:]]
    return {"commands": c + [{"type": "close"}]}


def hero_video(b, hero, parent, f0, f1, name, effects=(), idx=0, transform=None):
    rect, k, x0 = fo.frame_rect(hero)
    lid = b.nid()
    off = round((hero["handle"] + (f0 - hero["f0"]) / 30) * 1000)
    b.add({"type": "createFxVideoLayer", "layerId": lid, "name": name, "parentLayerId": parent, "insertIndex": idx,
           "activeRange": rng(f0, f1), "sourceRange": {"start": off, "duration": ms(f1) - ms(f0)},
           "sourceIntrinsicDuration": hero["durMs"], "volume": 0.0, "transform": transform or xf(),
           "source": {"assetId": hero["asset"], "fit": "cover", "sourceRect": rect}})
    for e in effects:
        b.effect(lid, e)
    return lid


def cutout_still(b, parent, name, c, target, height, blur, bw, f0, fade_start=None, matte=False):
    """Place a still cut-out: centre of its box at target, box height = height px."""
    g = b.group(name, 0, TOTAL, parent=parent, index=0)
    x0, y0, x1, y1 = c["box"]
    sc = height / (y1 - y0) * 100
    inner = b.group(name + " (frame)", 0, TOTAL, parent=g,
                    transform=xf(((x0 + x1) / 2, (y0 + y1) / 2), target, sc))
    img = b.nid()
    b.add({"type": "createFxImageLayer", "layerId": img, "name": name + " still", "parentLayerId": inner,
           "activeRange": rng(f0, F1), "transform": xf(), "source": {"assetId": c["asset"]}})
    if matte:
        b.effect(img, {"type": "personMatte", "emptyFallback": "hide"})
    if c.get("mask"):
        m = b.nid()
        b.add({"type": "createFxShapeLayer", "layerId": m, "name": name + " mask", "parentLayerId": inner,
               "insertIndex": 0, "activeRange": rng(f0, F1), "transform": xf(),
               "shape": {"path": poly(c["mask"]), "fills": fill_white()}})
        b.add({"type": "setFxLayerMasks", "layerId": img, "masks": [
            {"id": b.nid(), "mode": "add", "opacity": 1, "inverted": False, "expansion": 0,
             "feather": c.get("feather", [2, 2]), "layer": m}]})
    if bw:
        b.effect(g, {"type": "hueSaturation", "hue": 0, "saturation": -100, "lightness": 0})
        b.effect(g, {"type": "brightnessContrast", "brightness": 0, "contrast": 15})
    if blur:
        b.effect(g, {"type": "gaussianBlur", "blurriness": blur})
    if fade_start is not None:
        b.keys(g, "opacity", [(fade_start, 0, "hold"), (fade_start + 4, 100, "easeOutQuad")], 0)
    return g


def build_ham(b: Batch, parent, hero, heads, trophy, shards):
    """hero: shot dict (B46 close-up, placed 307-371). heads: {C06,C07,C08: cutout dicts}.
    trophy: cutout dict. shards: {S1,S2,S3: polygon points in canvas space at 100 %}."""
    ham = b.group("HAM_COLLAGE", 0, TOTAL, parent=parent, index=0)
    # Pivot for the hero's scale: the face centre (canvas).
    rect, k, x0 = fo.frame_rect(hero)
    fx, fy = x0 + hero["sx"] * k, hero["sy"] * k

    # Backdrop from 325: blurred 30 px, darkened.
    bd = hero_video(b, hero, ham, FX, F1, "backdrop: hero blurred + darkened",
                    effects=[{"type": "gaussianBlur", "blurriness": 30, "repeatEdgePixels": True},
                             {"type": "brightnessContrast", "brightness": -45, "contrast": 0}],
                    transform=xf((fx, fy), (fx, fy), 128))
    b.scale_keys(bd, [(FX, 128, "linear"), (349, 102, "easeInOutCubic"), (355, 102, "linear"),
                      (F1, 100, "easeOutQuad")], FX)

    # Heads (behind the hero), in black and white, fading in on 325 / 327 / 329, pulling back 112 -> 100.
    heads_g = b.group("B&W heads (parallax)", 0, TOTAL, parent=ham, index=0,
                      transform=xf((540, 960), (540, 960), 112))
    b.scale_keys(heads_g, [(FX, 112, "hold"), (349, 100, "easeInOutCubic")], 0)
    cutout_still(b, heads_g, "C06 Hamilton 2014", heads["C06"], (190, 760), 620, 4, True, FX, fade_start=325, matte=True)
    cutout_still(b, heads_g, "C08 Hamilton 2018", heads["C08"], (1000, 560), 440, 2, True, FX, fade_start=329, matte=True)
    cutout_still(b, heads_g, "C07 Hamilton 2019", heads["C07"], (930, 840), 560, 0, True, FX, fade_start=327, matte=True)

    # Hero before 325: own background, 128 -> 129 (easeOutQuad).
    h0 = hero_video(b, hero, ham, F0, FX, "hero 307-325 (own background)", idx=0,
                    transform=xf((fx, fy), (fx, fy), 128))
    b.scale_keys(h0, [(F0, 128, "linear"), (FX, 129, "easeOutQuad")], F0)

    # Hero group from 325: person-matted hero with the shards riding its pull-back.
    hg = b.group("HERO (matted) + shards", 0, TOTAL, parent=ham, index=0, transform=xf((fx, fy), (fx, fy), 128))
    b.scale_keys(hg, [(FX, 128, "hold"), (349, 102, "easeInOutCubic"), (355, 102, "linear"), (F1, 100, "easeOutQuad")], 0)
    hero_video(b, hero, hg, FX, F1, "hero 325-371 (person matte)",
               effects=[{"type": "personMatte", "emptyFallback": "white"}])
    seed = 1
    for sname, wins in WINDOWS.items():
        pts = shards[sname]
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        sc, (ox, oy), bright = SHARD_LOOK[sname]
        sg = b.group(f"shard {sname}", 0, TOTAL, parent=hg, index=0, transform=xf((cx, cy), (cx + ox, cy + oy), sc))
        b.effect(sg, {"type": "stroke", "enabled": True, "color": [1, 1, 1, 0.55], "width": 2,
                      "position": "center", "blendMode": "normal"})
        b.effect(sg, {"type": "dropShadow", "enabled": True, "color": [0, 0, 0, 0.4], "offset": [0, 8],
                      "blurRadius": 14, "spreadRadius": 0, "blendMode": "normal"})
        # Arrival smear: 6 px vertical directional blur on the first frame of each appearance only.
        arrivals = sorted({a for a, _ in wins if a not in {w2[1] for w2 in wins}})
        db = b.effect(sg, {"type": "directionalBlur", "direction": 0, "blurLength": 0})
        kfs = [{"id": f"{sname}-blur-base", "layerTime": 0, "value": {"type": "float", "value": 0}, "easing": {"type": "hold"}}]
        for a in arrivals:
            kfs.append({"id": f"{sname}-blur-{a}", "layerTime": ms(a), "value": {"type": "float", "value": 6}, "easing": {"type": "hold"}})
            kfs.append({"id": f"{sname}-blur-{a}-off", "layerTime": ms(a + 1), "value": {"type": "float", "value": 0}, "easing": {"type": "hold"}})
        b.add({"type": "setFxLayerEffectParamAnimator", "layerId": sg, "effectId": db, "paramName": "blurLength",
               "dependencies": [], "animator": {"type": "keyframes", "keyframes": kfs}})
        for wa, wb in wins:
            v = hero_video(b, hero, sg, wa, wb, f"shard {sname} picture {wa}-{wb}",
                           effects=([{"type": "brightnessContrast", "brightness": bright, "contrast": 0}] if bright else ()))
            m = b.nid()
            b.add({"type": "createFxShapeLayer", "layerId": m, "name": f"shard {sname} mask {wa}-{wb}", "parentLayerId": sg,
                   "insertIndex": 0, "activeRange": rng(wa, wb), "transform": xf(),
                   "shape": {"path": poly(pts), "fills": fill_white()}})
            b.add({"type": "setFxLayerMasks", "layerId": v, "masks": [
                {"id": b.nid(), "mode": "add", "opacity": 1, "inverted": False, "expansion": 0, "feather": [0, 0], "layer": m}]})
        # Settled jitter from 355: +/-2 px every 2 frames.
        for prop, base in (("positionX", cx + ox), ("positionY", cy + oy)):
            seed += 1
            b.add({"type": "setFxPropertyAnimator", "property": {"layerId": sg, "propertyType": prop},
                   "animator": {"type": "jsScript", "layerTimeJsCode":
                                ("if (input.time.seconds < %f) return %f;\n" % (355 / 30, base)) + JITTER_JS % (seed, base)},
                   "dependencies": []})

    # Trophy in front, out of focus, from 325.
    cutout_still(b, ham, "C09 trophy (2019)", trophy, (150, 1480), 720, 12, False, FX)
    return ham
