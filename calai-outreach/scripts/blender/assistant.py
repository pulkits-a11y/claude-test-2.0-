"""A toy assistant behind a laptop with Cal AI's apple on its lid.   python assistant.py <outdir> <size> <samples> <name:look:pose> ...
look 0-24 picks hair, skin, headset; pose 0-5 is one moment of the typing"""
import os, random, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
SKIN = ["#f1c7a8", "#e3a982", "#c98a62", "#a0663f", "#6f4329", "#f6d6bf"]; HAIR = ["#1c1512", "#3a2417", "#6b4022", "#a8703a", "#d9b26a", "#8c8a88", "#7a2e1c"]
#        hair      colour skin glasses extra
LOOKS = [("curly", 2, 0, 0), ("long", 0, 2, 0), ("crop", 0, 4, 1), ("bun", 1, 1, 0), ("quiff", 3, 5, 0), ("curly", 0, 3, 0), ("bob", 6, 5, 1), ("beanie", 1, 0, 0), ("crop", 5, 1, 1), ("long", 4, 5, 0), ("afro", 0, 4, 0), ("quiff", 1, 2, 0), ("bun", 0, 3, 1),
         ("bob", 0, 1, 0), ("crop", 2, 0, 0), ("curly", 6, 5, 0), ("cap", 1, 3, 0), ("long", 1, 0, 1), ("quiff", 0, 4, 0), ("bun", 4, 5, 0), ("crop", 1, 2, 0), ("afro", 1, 3, 1), ("bob", 2, 0, 0), ("beanie", 0, 1, 1), ("long", 0, 4, 0)]
POSE = [(0, 0, 0, 0), (3, -4, .03, .10), (1, -7, -.02, -.08), (-2, -2, .02, .12), (2, 5, -.03, -.10), (4, 3, .01, .06)]     # head: nod, turn (degrees), bob; the hands' beat


def cap(keep, m, grow=1.055, thick=.07, parent=None, lump=0.):
    """hair as a shell over the skull: the part of a sphere where keep(x, y, z) holds"""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=64, radius=1); bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(*f.calc_center_median())], context="FACES"); bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    for v in bm.verts: q = v.co.copy(); n = 1 + lump * noise.noise(q * 2.6); v.co = Vector((q.x * 1.02 * grow * n, q.y * .97 * grow * n, q.z * 1.03 * grow * n))
    me = bpy.data.meshes.new("h"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("h", me); bpy.context.scene.collection.objects.link(o); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = thick; s.offset = 1; d = o.modifiers.new("d", "SUBSURF"); d.levels = d.render_levels = 1; return add(o, m, parent=parent)


def laptop(at, tilt=14., tone="#c9cacd", logo="#141216"):
    al = mat("alu" + tone, tone, .36, .9); k = empty(at); slab((3.0, 2.05, .11), .12, al, (0, 1.03, .075), parent=k); h = empty((0, 0, .12), (math.radians(tilt), 0, 0), k)      # the hinge is the near edge; the lid leans towards us
    slab((3.0, .07, 2.02), .13, al, (0, 0, 1.0), edge="y", parent=h); flat([LOGO["apple"]], .0074, mat("logo" + logo, logo, .7, 0, spec=.12), .014, h, (0, -.043, 1.02)); return k


def cap_mouth(h):
    """an open smile: a dark half-moon with a row of teeth along its top"""
    P = [(.235 * math.cos(a), .235 * math.sin(a) * .92) for a in [math.pi + math.pi * i / 24 for i in range(25)]]; flat([[(x, -z) for x, z in P]], 1., mat("mouth", "#4a1719", .6), .05, h, (0, -.955, -.325), (math.radians(-13), 0, 0)); Q = [(.215, 0), (-.215, 0), (-.195, -.07), (.195, -.07)]; flat([[(x, -z) for x, z in Q]], 1., mat("teeth", "#f7f5f3", .4), .05, h, (0, -.965, -.325), (math.radians(-13), 0, 0))


def head(h, kind, hc, sk, glasses, R, headset=True, mouth="smile", brow=0.):
    skin = mat("skin%d" % sk, SKIN[sk], .52, sss=.12); hair = mat("hair%d" % hc, HAIR[hc], .55, coat=.15); dark = mat("dark", "#0d0c0f", .3, coat=.4)
    hd = ball((0, 0, 0), (1.0, .95, 1.01), skin, 64, h); c = hd.modifiers.new("c", "CAST"); c.cast_type = "CUBOID"; c.factor = .13; c.size = 1; ball((0, .02, -.72), (.36, .34, .5), skin, 32, h)
    for s in (-1, 1): ball((s * .345, -.905, .02), (.082, .055, .118), dark, 24, h); tube([(s * .23, -.93, .29 + brow), (s * .35, -.925, .335 + brow * .8), (s * .47, -.875, .30 + brow * .2)], .026, hair if hc != 4 else mat("hair3", HAIR[3], .55), h)
    ball((0, -.985, -.14), (.085, .07, .075), skin, 24, h); lip = mat("lip", "#5b2f28", .6)
    if mouth == "smile": tube([(-.19, -.935, -.36), (-.07, -.975, -.415), (.07, -.975, -.415), (.19, -.935, -.36)], .022, lip, h)
    else: m_ = cap_mouth(h)
    fr = lambda y: max(0., min(1., (-y - .05) / .75)); base = lambda x, y, z, f, b: z > b + (f - b) * fr(y) ** .8                        # hairline: f at the forehead, b behind
    if kind in ("crop", "quiff", "bun", "long", "bob", "curly", "afro"): cap({"crop": lambda x, y, z: base(x, y, z, .56, -.28), "quiff": lambda x, y, z: base(x, y, z, .52, -.30), "bun": lambda x, y, z: base(x, y, z, .56, -.42), "long": lambda x, y, z: base(x, y, z, .50, -.75) and not (y < -.35 and abs(x) < .62 and z < .5),
        "bob": lambda x, y, z: base(x, y, z, .44, -.75) and not (y < -.35 and abs(x) < .6 and z < .42), "curly": lambda x, y, z: base(x, y, z, .56, -.25), "afro": lambda x, y, z: base(x, y, z, .5, -.4)}[kind], hair, 1.05, .10 if kind != "crop" else .055, h, .05)
    if kind == "bun": ball((0, .30, 1.22), (.44, .44, .40), hair, 40, h)
    if kind == "quiff":
        for i in range(7): t = (i - 3) / 3; ball((t * .52, -.52 + .10 * abs(t), .98 - .13 * t * t + .06 * R.random()), (.27, .38, .22), hair, 28, h, (math.radians(-28), 0, math.radians(-t * 26 + 8)))
    if kind == "long":
        for s in (-1, 1): tube([(s * .92, -.10, .35), (s * 1.10, -.12, -.25), (s * 1.06, -.22, -.95), (s * .92, -.34, -1.45)], .235, hair, h); ball((s * .92, -.34, -1.45), .236, hair, 24, h)
        ball((0, .62, -.55), (.98, .42, 1.05), hair, 48, h)
    if kind == "bob":
        for s in (-1, 1): tube([(s * .93, -.18, .42), (s * 1.10, -.22, -.1), (s * 1.02, -.34, -.62)], .25, hair, h); ball((s * 1.02, -.34, -.62), .251, hair, 24, h)
        ball((0, .42, -.22), (1.06, .62, .74), hair, 48, h); tube([(-.62, -.80, .58), (-.2, -.98, .60), (.25, -.98, .57), (.66, -.76, .52)], .17, hair, h)
    if kind in ("curly", "afro"):
        big = kind == "afro"; n = 150 if big else 105; g = math.pi * (3 - math.sqrt(5))
        for i in range(n):
            z = 1 - 1.62 * (i + .5) / n; r = math.sqrt(max(0, 1 - z * z)); a = i * g; x, y = r * math.cos(a), r * math.sin(a)
            if not base(x, y, z, .50 if not big else .44, -.40): continue
            e = (1.24 if big else 1.07) + .05 * R.random(); ball((x * e, y * e * .96, z * e + (.05 if big else .02)), (.24 if big else .20) + .05 * R.random(), hair, 16, h)
    if kind in ("beanie", "cap"):
        wool = mat("wool" + kind, "#d8293f" if kind == "beanie" else "#f1f0f3", .9, sheen=.4); cap(lambda x, y, z: base(x, y, z, .34, .12), wool, 1.09, .07, h, .02); cap(lambda x, y, z: base(x, y, z, .56, -.4) and z < .3, hair, 1.03, .05, h)
        if kind == "beanie": tube([(1.10 * math.cos(a) * 1.0, 1.04 * math.sin(a), .20 + .11 * -math.sin(a)) for a in [2 * math.pi * i / 16 for i in range(16)]], .13, wool, h, True); ball((0, .05, 1.26), .17, wool, 24, h)
        else: ball((0, -1.12, .40), (.66, .52, .07), wool, 40, h, (math.radians(-10), 0, 0)); flat([LOGO["apple"]], .0042, mat("logob", "#141216", .5), .02, h, (0, -1.035, .74), (math.radians(-28), 0, 0))
    if glasses:
        for s in (-1, 1): tube([(s * .36 + .215 * math.cos(a), -1.02, .02 + .20 * math.sin(a)) for a in [2 * math.pi * i / 12 for i in range(12)]], .025, dark, h, True); tube([(s * .57, -1.0, .05), (s * .88, -.62, .06), (s * 1.0, -.1, .06)], .022, dark, h)
        tube([(-.15, -1.03, .05), (0, -1.05, .08), (.15, -1.03, .05)], .022, dark, h)
    if not headset: return h
    g = 1.36 if kind == "curly" else 1.24 if kind in ("bob", "long") else 1.55 if kind == "afro" else 1.12; w = mat("set", "#ecebf0", .35, coat=.4)                                     # the headset
    tube([(1.10 * math.cos(a) * (1 + (g - 1.12) * .62), .06, (g + .02) * math.sin(a) if math.sin(a) > 0 else 1.0 * math.sin(a)) for a in [math.pi * i / 12 for i in range(13)]], .055, w, h)
    for s in (-1, 1): ball((s * (1.10 + (g - 1.12) * .62), -.02, -.04), (.13, .29, .33), w, 32, h); ball((s * (1.01 + (g - 1.12) * .62), -.02, -.04), (.13, .33, .37), dark, 32, h)
    tube([(-1.13 - (g - 1.12) * .62, -.10, -.22), (-1.02, -.62, -.50), (-.62, -.98, -.53), (-.36, -1.08, -.50)], .03, w, h); ball((-.32, -1.09, -.49), (.085, .07, .07), dark, 20, h); return h




def figure(look, pose, at=(0, 0, 0)):
    kind, hc, sk, glasses = LOOKS[look % 25]; nod, turn, bob, beat = POSE[pose % 6]; R = random.Random(look * 7 + 3); skin = mat("skin%d" % sk, SKIN[sk], .52, sss=.12); hood = mat("hood", "#1d1b20", .9, sheen=.35); k = empty(at)
    big = look % 25 == 14; W = 1.24 if big else 1.      # one of them lifts
    lathe([(.98 * W, 0), (1.10 * W, .5), (1.14 * W, 1.1), (1.08 * W * (1.06 if big else 1), 1.7), (.86 * W * (1.12 if big else 1), 2.2), (.52, 2.5), (.36, 2.62), (.33, 2.8)], hood, .74, parent=k)
    ring = [(.66 * math.cos(a) * 1.02, .52 * math.sin(a) + .10, 2.50 + .17 * math.sin(a)) for a in [2 * math.pi * i / 14 for i in range(14)]]; tube(ring, .205, hood, k, True)                  # the hood lying round the neck
    for s in (-1, 1):
        tube([(s * .19, -.58, 2.42), (s * .20, -.80, 2.2), (s * .21, -.88, 1.7)], .026, mat("cord", "#efeef2", .6), k)
        tube([(s * .80 * W, .02, 2.12), (s * 1.22 * W, -.05, 1.75), (s * 1.46 * W, -.42 , 1.12 + s * beat * .5), (s * 1.08 * W, -1.05, .62), (s * .72, -1.35, .42 + s * beat)], .42 if big else .29, hood, k); ball((s * .80 * W, .02, 2.10), .50 if big else .292, hood, 24, k); ball((s * .66, -1.42, .38 + s * beat), (.2, .24, .16), skin, 24, k)
    h = empty((0, -.04, 3.62 + bob), (math.radians(4 + nod), math.radians(turn * .35), math.radians(turn)), k); head(h, kind, hc, sk, glasses, R); return k


def scene(look, pose, size, samples):
    studio(int(size * .84), size, samples); figure(look, pose); laptop((0, -2.72, 0), 14, ["#c9cacd", "#8d8f94", "#d8d2c6", "#c9cacd", "#55575d"][look % 5] if look else "#c9cacd", "#141216" if look % 5 != 4 or not look else "#f4f3f6"); camera((0, -1.0, 2.52), 30, 8.5, 0, 178)


if __name__ == "__main__":
    out, size, samples = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); os.makedirs(out, exist_ok=True)
    for a in sys.argv[4:]: n, l, p = a.split(":"); scene(int(l), int(p), size, samples); shoot(os.path.abspath(f"{out}/{n}.png"))
