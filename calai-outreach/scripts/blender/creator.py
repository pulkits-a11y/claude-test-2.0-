"""The influencers.   python creator.py <outdir> <size> <samples> <name:who:pose> ...
who: 0 bodybuilder, 1 the one with strawberries, 2 the cook, 3 bodybuilder (she), 4 the one filming himself, 5 the runner, 6 the one in the fur coat; pose 0-5 is one moment of a small loop"""
import os, random, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from assistant import head, cap, SKIN, HAIR
S6 = [math.sin(2 * math.pi * i / 6) for i in range(6)]


def fuse(objs, m, voxel=.045, parent=None, smooth=6):
    """several solids melted into one smooth vinyl body"""
    bpy.context.view_layer.update(); bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.convert(target="MESH"); bpy.ops.object.join(); o = bpy.context.object; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    r = o.modifiers.new("r", "REMESH"); r.mode = "VOXEL"; r.voxel_size = voxel; q = o.modifiers.new("q", "SMOOTH"); q.factor = .5; q.iterations = smooth; bpy.ops.object.convert(target="MESH"); o = bpy.context.object; o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    if parent: o.parent = parent
    return o


def cloth(body, keep, m, thick=.05, parent=None, off=.012):
    """a garment: the part of a body where keep(x, y, z) holds, a little outside it"""
    bm = bmesh.new(); bm.from_mesh(body.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(*f.calc_center_median())], context="FACES")
    for _ in range(5): bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update()
    for v in bm.verts: v.co += v.normal * off
    me = bpy.data.meshes.new("c"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("c", me); bpy.context.scene.collection.objects.link(o); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = thick; s.offset = 1; b = o.modifiers.new("b", "BEVEL"); b.width = .012; b.segments = 2; b.limit_method = "ANGLE"
    return add(o, m, parent=parent)


def limb(pts, r, m=None, parent=None):      # a chain of balls and bones, thickness by point
    m = m or mat("tmp", "#ffffff"); O = []
    for (a, ra), (b, rb) in zip(zip(pts, r), zip(pts[1:], r[1:])):
        a, b = Vector(a), Vector(b); n = max(2, int((b - a).length / .07))
        for i in range(n + 1): t = i / n; O.append(ball(tuple(a.lerp(b, t)), ra + (rb - ra) * t, m, 14, parent))
    return O


def device(at, rot, parent=None, screen=True):
    """a phone in a hand, Cal AI open on it"""
    k = empty(at, rot, parent); slab((.62, .075, 1.26), .11, mat("ph", "#17161a", .3, coat=.4), edge="y", parent=k)
    if screen: slab((.56, .012, 1.19), .085, mat("scr", "#f4f3f6", .5, emit=.35), (0, -.042, 0), edge="y", parent=k); flat([LOGO["apple"]], .0032, mat("pa", "#141216", .7, spec=.1), .008, k, (0, -.053, .10)); slab((.34, .01, .07), .03, mat("pa", "#141216", .7), (0, -.052, -.30), edge="y", parent=k)
    else:
        for z, r in ((.40, .10), (.16, .10)): ball((-.16, -.045, z), (r, .03, r), mat("lens", "#2c2b30", .15, coat=1.), 24, k)
    return k


def trim(o, *planes):
    """cut a body with planes (point, direction): what lies on the direction's side goes. The edges come out clean"""
    bm = bmesh.new(); bm.from_mesh(o.data)
    for co, no in planes: bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_outer=True)
    bm.to_mesh(o.data); bm.free(); t = o.modifiers.new("s", "SOLIDIFY"); t.thickness = .05; t.offset = -1; b = o.modifiers.new("b", "BEVEL"); b.width = .014; b.segments = 2; b.limit_method = "ANGLE"; b.angle_limit = math.radians(50); return o


def ring(c, axis, r, th, m, parent=None):
    q = Vector(axis).normalized().to_track_quat("Z", "Y"); return tube([tuple(Vector(c) + q @ Vector((r * math.cos(a), r * math.sin(a), 0))) for a in [2 * math.pi * i / 12 for i in range(12)]], th, m, parent, True)


def legs(m, shoe, stance=.44, r=.36, top=1.45, parent=None, foot=1.):
    O = []
    for s in (-1, 1): O += limb([(s * stance * .9, .02, top), (s * stance, 0, .75), (s * stance, .02, .26)], [r * 1.08, r * .92, r * .80], m, parent); b = ball((s * stance * 1.04, -.16, .17), (.33 * foot, .52 * foot, .20), shoe, 32, parent); slab((.62 * foot, .98 * foot, .09), .28 * foot, mat("sole", "#f4f2f0", .6), (s * stance * 1.04, -.16, .055), parent=parent)
    return O


def bodybuilder(p, she=False):
    sk = 4 if she else 1; skin = mat("skin%d" % sk, SKIN[sk], .42, sss=.10, coat=.12); k = empty(); f = S6[p]; up = .10 * f; w = .84 if she else 1.0; kit = mat("kit" + str(she), "#6a4bd8" if she else "#d8293f", .75, sheen=.2); black = mat("trunk", "#17151a", .8)
    legs(skin, mat("shoeb" + str(she), "#f4f2f0" if she else "#17151a", .55), .52, .43 * w, 1.75, k); T = mat("tmp", "#ffffff"); B = []
    for z, rx, ry in ((1.55, .74, .52), (1.85, .66, .48), (2.15, .72, .50), (2.5, .98, .56), (2.85, 1.22, .60), (3.12, 1.20, .56), (3.32, .92, .46)): B.append(ball((0, .04, z), (rx * w, ry, .34), T, 32))
    for s in (-1, 1):
        B += [ball((s * .46 * w, -.40, 2.86), (.50 * w, .30, .34), T, 28), ball((s * .62 * w, .05, 3.40), (.44, .36, .28), T, 24), ball((s * 1.36 * w, .02, 3.12), (.50 * w, .47, .48), T, 28)]          # chest, neck muscle, shoulder
        for i in range(3): B.append(ball((s * .20 * w, -.46, 2.38 - .25 * i), (.19 * w, .12, .125), T, 16))                                                                                      # belly
    B.append(ball((0, .0, 3.55), (.36, .34, .42), T, 24))
    def arm(s, pose):
        if pose == "flex":
            e = (s * (2.42 * w + .02), -.06, 3.20 + up * .5); h = (s * (1.94 * w - .10 * f), -.22, 4.12 + up); u = Vector((s * 1.46 * w, 0, 3.14)); m_ = u.lerp(Vector(e), .52)
            return limb([tuple(u), tuple(m_), e], [.36 * w, .37 * w, .27 * w], T) + [ball((m_.x, m_.y - .03, m_.z + .20 * w + .03 * f), ((.44 + .035 * f) * w, .37 * w, (.35 + .05 * f) * w), T, 24), ball((m_.x, m_.y + .02, m_.z - .20 * w), (.38 * w, .32 * w, .24 * w), T, 20)] + limb([e, ((e[0] + h[0]) / 2 + s * .05, -.14, (e[2] + h[2]) / 2), h], [.28 * w, .315 * w, .19 * w], T), h
        e = (s * 1.86 * w, .10, 2.30); h = (s * .98 * w, -.38, 1.82); return limb([(s * 1.46 * w, 0, 3.10), e], [.40 * w, .29 * w], T) + [ball((s * 1.70 * w, -.06, 2.76), (.36 * w, .36 * w, .44 * w), T, 20)] + limb([e, h], [.29 * w, .20 * w], T), h
    hands = []
    for s in (-1, 1): q, h = arm(s, "hip" if she and s > 0 else "flex"); B += q; hands.append((s, h))
    body = fuse(B, skin, .042, k, 5)
    for s, h in hands:
        ball(h if h[2] > 3 else (h[0] - s * .04, h[1] - .06, h[2]), (.25 * w, .26 * w, .25 * w), skin, 24, k); e = Vector((s * (2.42 * w + .02), -.06, 3.20)) if h[2] > 3 else Vector((s * 1.86 * w, .10, 2.30)); v = Vector(h) - e; ring(Vector(h) - v * .30, v, .245 * w, .055, mat("band", "#eeebe8", .8), k)
    z0, z1 = (2.46, 2.98) if she else (1.46, 3.0); T2 = [(z, rx, ry) for z, rx, ry in ((1.48, .76, .54), (1.62, .72, .52), (1.76, .69, .50), (1.90, .67, .49), (2.04, .69, .49), (2.18, .74, .51), (2.32, .83, .53), (2.46, .94, .56), (2.60, 1.04, .58), (2.74, 1.13, .60), (2.88, 1.19, .60), (3.02, 1.20, .58)) if z > z0 - .2]
    top = fuse([ball((0, .04, z), (rx * w + .055, ry + .06, .30), T, 32) for z, rx, ry in T2] + [ball((s * .46 * w, -.40, 2.84), (.50 * w + .05, .30 + .06, .36), T, 28) for s in (-1, 1)] + ([] if she else [ball((s * .20, -.46, 2.38 - .25 * i), (.19 + .06, .12 + .075, .125 + .06), T, 16) for s in (-1, 1) for i in range(4)]), kit, .035, k, 9)
    trim(top, ((0, 0, z1), (0, 0, 1)), ((0, 0, z0), (0, 0, -1)), ((1.10 * w, 0, 2.9), (1, 0, .28)), ((-1.10 * w, 0, 2.9), (-1, 0, .28)))
    for s in (-1, 1): tube([(s * .50 * w, -.655, z1 - .10), (s * .54 * w, -.62, 3.22), (s * .60 * w, -.22, 3.66), (s * .60 * w, .22, 3.62), (s * .52 * w, .60, 3.0)], .095, kit, k)
    if not she: flat([LOGO["apple"]], .0060, mat("tl", "#f4f2f5", .7), .012, k, (0, -.735, 2.56), (math.radians(-7), 0, 0))
    B = [ball((0, .04, 1.52), (.80 * w, .58, .42), T, 32)] + legsolid(.52, .50 * w); fuse(B, black, .05, k, 6)
    h = empty((0, -.10, 4.62 + .04 * f), (math.radians(3 - 2 * f), 0, math.radians(3 * f)), k); head(h, "bun" if she else "crop", 0 if she else 1, sk, 0, random.Random(5), False, "grin", .03); tube([(1.045 * math.cos(a), 1.0 * math.sin(a), .47 - .10 * math.sin(a)) for a in [2 * math.pi * i / 16 for i in range(16)]], .085, mat("sweat" + str(she), "#fbd24a" if she else "#f4f2f0", .85), h, True); return k


def legsolid(stance, r):
    O = []
    for s in (-1, 1): O += limb([(s * stance * .9, .02, 1.45), (s * stance, .0, 1.02)], [r, r * 1.02], mat("tmp", "#ffffff"))
    return O


def person(who, p):
    f = S6[p]; g = S6[(p + 2) % 6]; k = empty(); T = mat("tmp", "#ffffff"); P = {   # top, trousers, shoes, hair, hair colour, skin, glasses, mouth
        1: ("#6f8f6b", "#d9cfc0", "#8a5a3a", "curly", 1, 0, 0, "grin"), 2: ("#dfdcda", "#3b4a63", "#17151a", "crop", 2, 5, 0, "smile"), 4: ("#f4c63d", "#2f3f63", "#f4f2f0", "quiff", 0, 2, 0, "grin"), 5: ("#2f8fd8", "#17151a", "#ff6a3d", "curly", 0, 4, 0, "grin"), 6: ("#d9ccba", "#b9b2ac", "#5b3a29", "bob", 6, 5, 0, "smile")}[who]
    top, tr, sh = mat(f"top{who}", P[0], .85, sheen=.3), mat(f"tr{who}", P[1], .85), mat(f"sh{who}", P[2], .5); skin = mat("skin%d" % P[5], SKIN[P[5]], .5, sss=.12); arms = {1: ("cup", "phone"), 2: ("hip", "pan"), 4: ("wave", "self"), 5: ("up", "up"), 6: ("hip", "phone")}[who]
    legs(tr if who != 5 else skin, sh, .42, .36, 1.5, k); fuse([ball((0, .03, 1.62), (.76, .56, .46), T, 32)] + legsolid(.42, .43), tr, .05, k, 6); fur = who == 6
    prof = lambda z: (.80 + .12 * math.sin(max(0, min(1, (z - 1.7) / 1.3)) * math.pi * .62) - max(0, z - 2.88) * .95 + .14 * fur * (z < 2.9), .60 - max(0, z - 2.7) * .30 + .08 * fur)
    fuse([ball((0, .03, z), (*prof(z), .26), T, 32) for z in [1.72 - .32 * fur + i * .09 for i in range(int((3.12 - 1.72 + .32 * fur) / .09) + 1)]] + [ball((s * .80, .02, 2.92), (.34, .34, .32), T, 24) for s in (-1, 1)], top, .045, k, 7); ball((0, .0, 3.34), (.34, .32, .36), skin, 24, k)
    for s, a in zip((-1, 1), arms):
        u = (s * .92, 0, 2.90); e, h = {"cup": ((s * 1.30, -.42, 2.18), (s * .80, -1.05, 2.30 + .03 * f)), "phone": ((s * 1.46, -.30, 2.40), (s * 1.52, -.72, 3.30 + .06 * g)), "hip": ((s * 1.52, .10, 2.20), (s * .86, -.30, 1.86)), "pan": ((s * 1.44, -.34, 2.30), (s * 1.52, -.98, 2.72 + .10 * f)), "wave": ((s * 1.62, -.06, 2.86), (s * (1.92 + .14 * f), -.24, 3.72)), "self": ((s * 1.52, -.40, 2.62), (s * 1.70, -.95, 3.52 + .05 * g)), "up": ((s * 1.66, -.06, 3.26 + .05 * f), (s * 1.96, -.14, 4.22 + .10 * f))}[a]
        n = 1.0 if who in (1, 6) else .52; m_ = tuple(Vector(e).lerp(Vector(h), .35)); fuse(limb([u, e] + ([tuple(Vector(e).lerp(Vector(h), .78))] if n == 1 else [tuple(Vector(e).lerp(Vector(h), .10))]), [.32 + .06 * fur, .27 + .06 * fur, .25 + .07 * fur], T), top, .045, k, 4)
        for b in limb([e, h], [.215, .165], skin, k): pass
        ball(h, (.20, .20, .20), skin, 24, k)
        if a in ("phone", "self"): device((h[0] + s * .06, h[1] - .16, h[2] + .34), (math.radians(-6), math.radians(s * 7), math.radians(s * (8 if a == "phone" else -10))), k, True)
        if a == "cup":
            lathe([(.06, 0), (.30, .02), (.46, .20), (.52, .42), (.50, .43), (.40, .26)], mat("bowl", "#7fd0e6", .35, coat=.4), 1, (h[0] + .10, h[1] - .20, h[2] + .02), k)
            for i, (x, y, z) in enumerate(((-.2, 0, .46), (.12, -.14, .48), (.22, .12, .46), (-.04, .14, .50), (.0, -.02, .62), (-.12, -.2, .46))): ball((h[0] + .10 + x, h[1] - .20 + y, h[2] + z), (.15, .15, .17), mat("berry", "#d8293f", .35, coat=.4), 20, k); ball((h[0] + .10 + x, h[1] - .20 + y, h[2] + z + .14), (.09, .09, .03), mat("leaf", "#4f8f45", .6), 12, k)
        if a == "pan":
            q = empty((h[0], h[1], h[2]), (math.radians(4), math.radians(-6 * f), 0), k); iron = mat("iron", "#232126", .45, .3); tube([(0, 0, 0), (0, -.35, .04), (0, -.62, .06)], .07, iron, q); lathe([(.50, 0), (.60, .03), (.68, .20), (.64, .20), (.56, .06), (.10, .05)], iron, 1, (0, -1.18, .02), q); ball((.05, -1.16, .12), (.40, .36, .05), mat("egg", "#fbf9f5", .4, coat=.3), 32, q); ball((.10, -1.18, .16), (.16, .16, .09), mat("yolk", "#f6b21b", .3, coat=.5), 24, q)
    if who == 2:      # apron and hat
        ap = mat("apron", "#17151a", .85); slab((1.16, .05, 1.75), .16, ap, (0, -.68, 2.02), (math.radians(-3), 0, 0), "y", k); flat([LOGO["apple"]], .0056, mat("tl", "#fbfafc", .7), .012, k, (0, -.735, 2.28), (math.radians(-3), 0, 0))
        for s in (-1, 1): tube([(s * .46, -.62, 2.84), (s * .40, -.44, 3.14), (s * .34, -.1, 3.26)], .05, ap, k)
    if who == 5: slab((.86, .03, .60), .06, mat("bib", "#f7f5f3", .8), (0, -.655, 2.42), (math.radians(-2), 0, 0), "y", k); flat([LOGO["apple"]], .0042, mat("pa", "#141216", .7, spec=.1), .01, k, (0, -.69, 2.42), (math.radians(-2), 0, 0))
    if who == 6:      # fur: a coat of small tufts
        R = random.Random(9); fr = mat("fur", "#e2d5c2", .95, sheen=.5)
        for i in range(620):
            z = 1.30 + 1.80 * R.random(); a = 2 * math.pi * R.random(); w_, d_ = prof(max(1.5, z)); ball((w_ * 1.02 * math.cos(a), .03 + d_ * 1.02 * math.sin(a), z), (.10 + .06 * R.random(), .10 + .05 * R.random(), .13 + .08 * R.random()), fr, 10, k, (R.random(), R.random(), R.random()))
        for s, (u, e, h_) in ((-1, ((-.92, 0, 2.90), (-1.52, .10, 2.20), (-.98, -.24, 1.92))), (1, ((.92, 0, 2.90), (1.46, -.30, 2.40), (1.50, -.60, 3.0)))):
            for i in range(150):
                t = i / 75; q = Vector(u).lerp(Vector(e), t) if t < 1 else Vector(e).lerp(Vector(h_), t - 1); v = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized(); ball(tuple(q + v * .37), (.10 + .05 * R.random(),) * 3, fr, 10, k)
    h = empty((0, -.06, 4.22 + .035 * f), (math.radians(3 + 2 * g), 0, math.radians(5 * f)), k); head(h, P[3], P[4], P[5], P[6], random.Random(3 + who), False, P[7], .05)
    if who == 1:
        R = random.Random(2); hr = mat("hair1", HAIR[1], .55, coat=.15)
        for i in range(210):      # long curls, over the shoulders and down the back
            s = -1 if i % 2 else 1; t = R.random(); x = s * (.98 + .20 * math.sin(t * 2.4) + .12 * R.random() - .28 * max(0, t - .7)); y = -.32 + .95 * R.random(); z = .45 - 1.95 * t
            if y < -.12 and z > -.55: y = -.12 + .5 * R.random()
            ball((x, y, z), .17 + .06 * R.random(), hr, 14, h)
        for i in range(60): ball((-.8 + 1.6 * R.random(), .55 + .3 * R.random(), .3 - 1.6 * R.random()), .24, hr, 14, h)
    if who == 2: wt = mat("toque", "#e6e3e1", .85); lathe([(.86, 0), (.88, .30), (.84, .36)], wt, .95, (0, .02, .62), h); [ball((.52 * math.cos(a), .02 + .50 * math.sin(a), 1.22), (.50, .48, .42), wt, 28, h) for a in [2 * math.pi * i / 6 for i in range(6)]]
    if who == 5: tube([(1.13 * math.cos(a), 1.08 * math.sin(a), .52 - .10 * math.sin(a)) for a in [2 * math.pi * i / 16 for i in range(16)]], .10, mat("hb", "#ff6a3d", .85), h, True)
    return k


def scene(who, pose, size, samples):
    studio(int(size * 1.0), size, samples, .86, .6); (bodybuilder(pose, who == 3) if who in (0, 3) else person(who, pose)); camera((0, -.3, 2.98), 30, 7, 0, 152)


if __name__ == "__main__":
    out, size, samples = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); os.makedirs(out, exist_ok=True)
    for a in sys.argv[4:]: n, w, p = a.split(":"); scene(int(w), int(p), size, samples); shoot(os.path.abspath(f"{out}/{n}.png"))
