"""HAM_COLLAGE (Scene 3, frames 307-371): colour hero, black-and-white heads behind him,
a blurred trophy in front, and three jagged shards of his own face that stutter in.

Layers, top to bottom inside the HAM_COLLAGE group:
  C09 trophy (blur 12)
  HERO group (pull-back): shards S1-S3 above the person-matted hero
  hero before 325 (own background)
  C08 (1000, 560) blur 2, C06 (190, 760) blur 4  - black and white (C07 left out: the hero is 2016 too)
  backdrop: blurred, darkened copy of the hero from 325

The hero (B44, 2016) is a tighter close-up than the plan assumed, and only 0.76 s long:
- it plays at 0.356x with optical-flow frame blending to fill the 64 frames;
- every hero scale is the plan's value x HERO_C (100/128), so 128 % fills the frame exactly and
  the pull-back ends at 78 %, leaving room for the heads. The backdrop keeps the plan's values.
Cut-outs are native shape masks (outlines traced on the frames, refined with GrabCut). personMatte
was the plan, but its model download fails TLS behind this environment's proxy, so it cannot render here.
"""
from lib import Batch, rng, ms, xf
import footage as fo

F0, F1, FX = 307, 371, 325
TOTAL = 1154
HERO_C = 100 / 128
HERO_END = 60.0   # hero scale at 349 (the plan's 102 %): deeper, so the heads show round this tighter close-up

# Shard on-windows [start, end) from the plan's frame table.
WINDOWS = {
    "S1": [(325, 328), (346, 352), (352, 371)],
    "S2": [(328, 331), (340, 346), (349, 352), (352, 371)],
    "S3": [(334, 337), (343, 346), (352, 371)],
}
SHARD_LOOK = {  # scale %, offset (x, y), brightness
    "S1": (112, (0, -14), 15),  # brightness +0.06 (AE units /250)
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


def rect_pts(r):
    x0, y0, x1, y1 = r
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def shape(b, parent, name, pts, f0, f1):
    m = b.nid()
    b.add({"type": "createFxShapeLayer", "layerId": m, "name": name, "parentLayerId": parent,
           "insertIndex": 0, "activeRange": rng(f0, f1), "transform": xf(),
           "shape": {"path": poly(pts), "fills": fill_white()}})
    return m


def set_masks(b, layer, masks):
    """masks: [(shape_layer, mode, feather)]"""
    b.add({"type": "setFxLayerMasks", "layerId": layer, "masks": [
        {"id": b.nid(), "mode": mode, "opacity": 1, "inverted": False, "expansion": 0,
         "feather": list(feather), "layer": m} for m, mode, feather in masks]})


def track_matte(b, layer, matte):
    b.add({"type": "setFxLayerTrackMatte", "layerId": layer, "matteLayerId": matte, "mode": "luma"})


def hero_video(b, hero, parent, f0, f1, name, effects=(), idx=0, transform=None):
    """A copy of the hero clip on [f0, f1), source-aligned with the shot (same rate)."""
    rect, k, x0 = fo.frame_rect(hero)
    rate = hero.get("rate", 1.0)
    lid = b.nid()
    off = round((hero["handle"] + (f0 - hero["f0"]) / 30 * rate) * 1000)
    b.add({"type": "createFxVideoLayer", "layerId": lid, "name": name, "parentLayerId": parent, "insertIndex": idx,
           "activeRange": rng(f0, f1), "sourceRange": {"start": off, "duration": round((ms(f1) - ms(f0)) * rate)},
           "sourceIntrinsicDuration": hero["durMs"], "volume": 0.0, "transform": transform or xf(),
           "source": {"assetId": hero["asset"], "fit": "cover", "sourceRect": rect}})
    if rate < 1:
        b.add({"type": "setFxVideoFrameBlending", "layerId": lid, "enabled": True, "mode": "opticalFlow"})
    for e in effects:
        b.effect(lid, e)
    return lid


def fade_matte(b, parent, layer, name, y_opaque, y_clear, rect, f0, f1):
    """Alpha track matte: opaque above y_opaque, fading to clear at y_clear (layer space)."""
    gm = b.nid()
    b.add({"type": "createFxShapeLayer", "layerId": gm, "name": name, "parentLayerId": parent, "insertIndex": 0,
           "activeRange": rng(f0, f1), "transform": xf(),
           "shape": {"path": poly(rect_pts(rect)), "fills": [{"paint": {
               "type": "gradient", "gradientType": "linear", "start": [0, y_opaque], "end": [0, y_clear],
               "stops": [{"offset": 0, "color": [1, 1, 1, 1]}, {"offset": 1, "color": [1, 1, 1, 0]}]},
               "fillRule": "nonZeroWinding", "blendMode": "normal", "opacity": 1}]}})
    b.add({"type": "setFxLayerTrackMatte", "layerId": layer, "matteLayerId": gm, "mode": "alpha"})
    return gm


def cutout_still(b, parent, name, c, target, height, blur, bw, f0, fade_start=None):
    """Place a still cut-out: centre of its box at target, box height = height px."""
    g = b.group(name, 0, TOTAL, parent=parent, index=0)
    x0, y0, x1, y1 = c["box"]
    sc = height / (y1 - y0) * 100
    inner = b.group(name + " (frame)", 0, TOTAL, parent=g,
                    transform=xf(((x0 + x1) / 2, (y0 + y1) / 2), target, sc))
    img = b.nid()
    b.add({"type": "createFxImageLayer", "layerId": img, "name": name + " still", "parentLayerId": inner,
           "insertIndex": 0, "activeRange": rng(f0, F1), "transform": xf(), "source": {"assetId": c["asset"]}})
    if c.get("mask"):
        set_masks(b, img, [(shape(b, inner, name + " outline", c["mask"], f0, F1), "add", c.get("feather", [2, 2]))])
    if c.get("fade"):
        # Soft bottom edge where the frame or a lower third cut the picture: a gradient alpha track matte.
        fy1 = c["fade"][3]
        fade_matte(b, inner, img, name + " bottom fade (matte)", fy1 - c["fade_feather"], fy1 + c["fade_feather"] * 0.2,
                   [-400, -400, 2400, 1500], f0, F1)
    if bw:
        b.effect(g, {"type": "hueSaturation", "hue": 0, "saturation": -100, "lightness": 0})
        b.effect(g, {"type": "brightnessContrast", "brightness": 0, "contrast": 45})  # plan: contrast 1.15
    if blur:
        b.effect(g, {"type": "gaussianBlur", "blurriness": blur})
    if fade_start is not None:
        b.keys(g, "opacity", [(fade_start, 0, "hold"), (fade_start + 4, 100, "easeOutQuad")], 0)
    return g


def track_at(track, f):
    """Linear interpolation of the face drift (dx, dy) at frame f."""
    for (fa, xa, ya), (fb, xb, yb) in zip(track, track[1:]):
        if fa <= f <= fb:
            u = (f - fa) / (fb - fa)
            return xa + (xb - xa) * u, ya + (yb - ya) * u
    return (track[0][1], track[0][2]) if f < track[0][0] else (track[-1][1], track[-1][2])


def build_ham(b: Batch, parent, hero, heads, trophy, shards, face_track, hero_mask):
    """hero: shot dict (B44 close-up, 307-371). heads: {C06,C07,C08}. trophy: cutout dict.
    shards: {S1,S2,S3: polygons in the hero's cover space}. face_track: [(frame, dx, dy)] vs frame 352."""
    ham = b.group("HAM_COLLAGE", 0, TOTAL, parent=parent, index=0)
    rect, k, x0 = fo.frame_rect(hero)
    fx, fy = x0 + hero["sx"] * k, hero["sy"] * k
    hc = lambda v: v * HERO_C

    # Backdrop from 325: blurred 30 px, darkened. Plan scales (it must always cover the frame).
    bd = hero_video(b, hero, ham, FX, F1, "backdrop: hero blurred + darkened",
                    effects=[{"type": "gaussianBlur", "blurriness": 30, "repeatEdgePixels": True},
                             ],
                    transform=xf((fx, fy), (fx, fy), 128))
    b.scale_keys(bd, [(FX, 128, "linear"), (349, 102, "easeInOutCubic"), (355, 102, "linear"),
                      (F1, 100, "easeOutQuad")], FX)
    dark = b.nid()
    b.add({"type": "createFxRectLayer", "layerId": dark, "name": "backdrop darken (black 60 %)", "parentLayerId": ham,
           "insertIndex": 0, "activeRange": rng(FX, F1), "transform": xf(opacity=60),
           "rect": {"size": [1080, 1920], "fillColor": [0, 0, 0, 1]}})

    # Heads (behind the hero), black and white, fading in on 325 / 327 / 329, pulling back 112 -> 100.
    heads_g = b.group("B&W heads (parallax)", 0, TOTAL, parent=ham, index=0,
                      transform=xf((540, 960), (540, 960), 112))
    b.scale_keys(heads_g, [(FX, 112, "hold"), (349, 100, "easeInOutCubic")], 0)
    cutout_still(b, heads_g, "C06 Hamilton 2014", heads["C06"], (190, 760), 620, 4, True, FX, fade_start=325)
    cutout_still(b, heads_g, "C08 Hamilton 2018", heads["C08"], (1000, 560), 440, 2, True, FX, fade_start=329)
    # C07 (2016) is left out: the hero substitute is the same 2016 podium (B44), and at the plan's spot it
    # sat hidden behind the hero's shoulder. The cut-out is kept in cutouts.json.

    # Hero before 325: own background, 128 -> 129 (x HERO_C), easeOutQuad.
    h0 = hero_video(b, hero, ham, F0, FX, "hero 307-325 (own background)", idx=0,
                    transform=xf((fx, fy), (fx, fy), hc(128)))
    b.scale_keys(h0, [(F0, hc(128), "linear"), (FX, hc(129), "easeOutQuad")], F0)

    # Hero group from 325: person-matted hero with the shards riding its pull-back.
    hg = b.group("HERO (matted) + shards", 0, TOTAL, parent=ham, index=0,
                 transform=xf((fx, fy), (fx, fy), hc(128)))
    # The pull-back goes deeper than the plan's 128 -> 102 (to 60 %) so the heads show around this
    # tighter close-up; the curve and timing are the plan's.
    b.scale_keys(hg, [(FX, hc(128), "hold"), (349, HERO_END, "easeInOutCubic"), (355, HERO_END, "linear"),
                      (F1, HERO_END * 100 / 102, "easeOutQuad")], 0)
    hp = hero_video(b, hero, hg, FX, F1, "hero 325-371 (cut out)")
    # Cut-out: the outline drawn on frame 352, moved with the face track (personMatte cannot load its
    # model in this render environment; on a machine that can, a person matte could replace it).
    om = shape(b, hg, "hero outline (follows the face)", hero_mask, FX, F1)
    frames = sorted({FX, F1} | {f for f, _, _ in face_track if FX < f < F1})
    b.keys(om, "positionX", [(f, track_at(face_track, f)[0], "linear") for f in frames], FX)
    b.keys(om, "positionY", [(f, track_at(face_track, f)[1], "linear") for f in frames], FX)
    set_masks(b, hp, [(om, "add", (3, 3))])
    # Soft bottom edge: the source frame ends at his chest once the hero is smaller than the canvas.
    fade_matte(b, hg, hp, "hero bottom fade (matte)", 1500, 1900, [-600, -600, 1680, 2200], FX, F1)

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
               "dependencies": [], "animator": {"type": "keyframes", "enabled": True, "keyframes": kfs}})
        for wa, wb in wins:
            v = hero_video(b, hero, sg, wa, wb, f"shard {sname} picture {wa}-{wb}",
                           effects=([{"type": "brightnessContrast", "brightness": bright, "contrast": 0}] if bright else ()))
            m = shape(b, sg, f"shard {sname} mask {wa}-{wb}", pts, wa, wb)
            # The window follows the face as it drifts during the slow motion.
            frames = sorted({wa, wb} | {f for f, _, _ in face_track if wa < f < wb})
            b.keys(m, "positionX", [(f, track_at(face_track, f)[0], "linear") for f in frames], wa)
            b.keys(m, "positionY", [(f, track_at(face_track, f)[1], "linear") for f in frames], wa)
            set_masks(b, v, [(m, "add", (0, 0))])
        # Settled jitter from 355: +/-2 px every 2 frames.
        for prop, base in (("positionX", cx + ox), ("positionY", cy + oy)):
            seed += 1
            b.add({"type": "setFxPropertyAnimator", "property": {"layerId": sg, "propertyType": prop},
                   "animator": {"type": "jsScript", "layerTimeJsCode":
                                ("if (input.time.seconds < %f) return %f;\n" % (355 / 30, base)) + JITTER_JS % (seed, base)},
                   "dependencies": []})

    # Trophy in front, out of focus, from 325. Placed 85 px lower than the plan's (150, 1480) so the
    # frame-cut base of the trophy sits below the canvas.
    cutout_still(b, ham, "C09 trophy (2019)", trophy, (150, 1565), 720, 12, False, FX)
    return ham
