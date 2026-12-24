"""The other objects.   python objects.py <outdir> <scale> <samples> envelope | box | phone | calendar[:first-last]
envelope: seal side and address side, flat; box: kraft with the logo, seen from the front; phone: three angles, with the corners of its screen in phone.json;
calendar: one tear-off block for each date the camera passes"""
import datetime, json, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from bpy_extras.object_utils import world_to_camera_view
OUT, SC, N = os.path.abspath(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]); os.makedirs(OUT, exist_ok=True)
DATES = [datetime.date(*d) for d in [(2024, 7, 1), (2024, 7, 2), (2024, 7, 3), (2024, 7, 4), (2024, 7, 5), (2024, 7, 6), (2024, 7, 7), (2024, 8, 19), (2024, 10, 31), (2024, 12, 25), (2025, 2, 14), (2025, 4, 22), (2025, 7, 9), (2025, 9, 27), (2025, 12, 16), (2026, 3, 5), (2026, 5, 18), (2026, 6, 28), (2026, 6, 29), (2026, 6, 30)]]


def paper(name, color, scale=9., amount=.05, bump=.02, rough=.92):
    m = mat(name, color, rough); t = m.node_tree; b = t.nodes["Principled BSDF"]; co = t.nodes.new("ShaderNodeTexCoord"); n = t.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 9; n.inputs["Roughness"].default_value = .72
    f = t.nodes.new("ShaderNodeTexNoise"); f.inputs["Scale"].default_value = scale * 14; f.inputs["Detail"].default_value = 3; mx = t.nodes.new("ShaderNodeMath"); mx.operation = "ADD"; r = t.nodes.new("ShaderNodeMapRange"); c = lin(color)
    t.links.new(co.outputs["Object"], n.inputs["Vector"]); t.links.new(co.outputs["Object"], f.inputs["Vector"]); t.links.new(n.outputs[0], mx.inputs[0]); t.links.new(f.outputs[0], mx.inputs[1]); t.links.new(mx.outputs[0], r.inputs[0]); r.inputs[1].default_value = .6; r.inputs[2].default_value = 1.4; r.inputs[3].default_value = 1 - amount * 2; r.inputs[4].default_value = 1 + amount * 2
    v = t.nodes.new("ShaderNodeVectorMath"); v.operation = "SCALE"; v.inputs[0].default_value = c[:3]; t.links.new(r.outputs[0], v.inputs["Scale"]); t.links.new(v.outputs[0], b.inputs["Base Color"]); bp = t.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .35; bp.inputs["Distance"].default_value = bump; t.links.new(mx.outputs[0], bp.inputs["Height"]); t.links.new(bp.outputs[0], b.inputs["Normal"]); return m


def soft(P, r):      # a polygon with rounded corners
    O = []
    for i, p in enumerate(P):
        a, b = Vector(P[i - 1]), Vector(P[(i + 1) % len(P)]); p = Vector(p); u, v = (a - p).normalized(), (b - p).normalized(); k = r[i] if isinstance(r, (list, tuple)) else r
        for j in range(9): t = j / 8; O.append(tuple(p + u * k * (1 - t) ** 2 + v * k * t ** 2))
    return O


def plate(P, m, y, depth, bev=.006): o = flat([[(x, -z) for x, z in P]], 1., m, depth, None, (0, y, 1.6)); o.data.bevel_depth = bev; o.data.bevel_resolution = 2; return o


def envelope():
    for side in ("front", "back"):
        studio(int(1000 * SC), int(700 * SC), N, 1.25, .5, False); ink = mat("ink", "#121014", .6, spec=.12); wh = mat("white", "#f6f4f7", .7); k = paper("kraft", "#bd9163", 5, .05); k2 = paper("kraft2", "#c4986a", 5, .05); slab((2.3, .03, 1.6), .05, k, (0, .02, 1.6), edge="y")
        if side == "front":
            for s in (-1, 1): plate(soft([(s * 1.14, .78), (s * .06, .02), (s * 1.14, -.78)], [.05, .10, .05]), k, -.006, .010)
            plate(soft([(-1.13, -.785), (1.13, -.785), (0, .10)], [.05, .05, .16]), k2, -.018, .012); plate(soft([(-1.14, .79), (0, -.24), (1.14, .79)], [.05, .20, .05]), k2, -.036, .014, .008)
            bpy.ops.mesh.primitive_cylinder_add(radius=.285, depth=.026, vertices=96, location=(0, -.058, 1.56), rotation=(math.radians(90), 0, 0)); o = add(bpy.context.object, ink, False); b = o.modifiers.new("b", "BEVEL"); b.width = .008; b.segments = 3; b.limit_method = "ANGLE"
            flat([LOGO["apple"]], .0036, wh, .006, None, (0, -.074, 1.565))
        else:
            n = 13; P = []; w, h, r = .43, .54, .017
            for (x0, z0), (x1, z1), q in (((-w / 2, h / 2), (w / 2, h / 2), n), ((w / 2, h / 2), (w / 2, -h / 2), n + 3), ((w / 2, -h / 2), (-w / 2, -h / 2), n), ((-w / 2, -h / 2), (-w / 2, h / 2), n + 3)):
                d = Vector((x1 - x0, z1 - z0)); nn = Vector((-d.y, d.x)).normalized()
                for i in range(q):
                    for j in range(5): a = math.pi * j / 4; c = Vector((x0, z0)) + d * ((i + .5) / q); P.append(tuple(c - d.normalized() * r * math.cos(a) + nn * -r * math.sin(a) * .9))
            o = flat([[(x, -z) for x, z in P]], 1., wh, .006, None, (.80, -.003, 2.02)); slab((.345, .006, .455), .008, ink, (.80, -.010, 2.02), edge="y"); flat([LOGO["apple"]], .0026, wh, .004, None, (.80, -.016, 2.02))
            for z, a, b in ((1.62, -.30, .42), (1.45, -.30, .30), (1.28, -.30, .10)): tube([(a, -.004, z), ((a + b) / 2, -.004, z + .012), (b, -.004, z - .006)], .012, ink)
            for z, a, b in ((2.20, -.98, -.52), (2.11, -.98, -.60)): tube([(a, -.004, z), (b, -.004, z)], .008, ink)
        camera((0, 0, 1.6), 10, 0, 0, 100, 2.36); shoot(f"{OUT}/envelope_{side}.png")


def box():
    studio(int(1700 * SC), int(980 * SC), N, .95, .6); k = paper("card", "#b98d60", 2.2, .045, .015); ink = mat("print", "#141215", .9, spec=.1); slab((7.6, 4.2, 3.86), .05, k, (0, 2.1, 1.93)); slab((7.72, 4.32, .62), .06, k, (0, 2.1, 3.62)); s = .0168; b = LOGO["box"]; cx = -(b[0] + b[2]) / 2 * s
    flat([LOGO["apple"]] + [o["p"] for o in LOGO["word"]], s, ink, .006, None, (cx, -.004, 1.72)); camera((0, 0, 2.02), 34, 6.5, 0, 142); shoot(f"{OUT}/box.png")


def phone():
    J = {}
    for name, yaw in (("0", 0), ("l", 15), ("r", -15)):
        s = studio(int(700 * SC), int(1200 * SC), N, .9, .7); ti = mat("ti", "#8e8b88", .3, .95); gl = mat("glass", "#050506", .07, coat=1.); k = empty((0, 0, 0), (0, 0, math.radians(-yaw))); W, H, D, R = 1.50, 3.12, .165, .245
        slab((W, D, H), R, ti, (0, 0, H / 2), edge="y", parent=k); slab((W - .05, .02, H - .05), R - .025, gl, (0, -D / 2 - .004, H / 2), edge="y", parent=k); slab((.02, .05, .34), .008, ti, (W / 2 + .006, 0, 2.16), edge="y", parent=k); slab((.02, .05, .22), .008, ti, (-W / 2 - .006, 0, 2.36), edge="y", parent=k); slab((.02, .05, .22), .008, ti, (-W / 2 - .006, 0, 2.06), edge="y", parent=k)
        c = camera((0, 0, H / 2), 26, 4., 0, 188); bpy.context.view_layer.update(); b = .068; J[name] = [[v.x * s.render.resolution_x / SC, (1 - v.y) * s.render.resolution_y / SC] for v in (world_to_camera_view(s, c, k.matrix_world @ Vector((x, -D / 2 - .016, z))) for x, z in ((-W / 2 + b, H - b), (W / 2 - b, H - b), (W / 2 - b, b), (-W / 2 + b, b)))]
        shoot(f"{OUT}/phone_{name}.png")
    json.dump(dict(size=[700, 1200], screen=[W - 2 * b, H - 2 * b, R - b * .8], corners=J), open(f"{OUT}/phone.json", "w"))


def printed(path, d, part):
    from PIL import Image, ImageDraw, ImageFont
    F = lambda s: ImageFont.truetype(os.environ["HEROS"], s); w, h = (1000, 210) if part == "head" else (1000, 960); im = Image.new("RGB", (w, h), (216, 41, 63) if part == "head" else (238, 236, 235)); q = ImageDraw.Draw(im); mid = lambda t, f, y, c: q.text(((w - q.textlength(t, font=f)) / 2, y), t, font=f, fill=c, anchor="ls")
    if part == "head": mid(d.strftime("%b %Y").upper(), F(132), 156, (255, 250, 250))
    else:
        t = str(d.day); f = F(690); x0, y0, x1, y1 = q.textbbox((0, 0), t, font=f, anchor="ls"); q.text(((w - (x1 - x0)) / 2 - x0, 640), t, font=f, fill=(27, 24, 27), anchor="ls"); mid(d.strftime("%A").lower(), F(118), 850, (27, 24, 27))
    im.save(path)


def image(name, path):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .85; i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(path); t.links.new(i.outputs[0], b.inputs["Base Color"]); return m


def sheet(w, h, y, z0, m, curl=0., seg=60):
    """a page hanging from z0 down, its lower right corner rolled up by `curl` (radius)"""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new(); V = []; a = Vector((w / 2 - .62, -h)); dr = Vector((1, 1)).normalized(); nr = Vector((1, -1)).normalized()
    for j in range(seg + 1):
        for i in range(seg + 1):
            p = Vector((-w / 2 + w * i / seg, -h * j / seg)); q = Vector((p.x, y, p.y))
            if curl:
                d = (p - a).dot(nr)
                if d > 0: t = d / curl; base = p - nr * d; e = curl * math.sin(t); q = Vector((base.x + nr.x * e, y - curl * (1 - math.cos(t)), base.y + nr.y * e))
            V.append((bm.verts.new((q.x, q.y, q.z + z0)), (i / seg, 1 - j / seg)))
    for j in range(seg):
        for i in range(seg):
            L = [V[j * (seg + 1) + i], V[(j + 1) * (seg + 1) + i], V[(j + 1) * (seg + 1) + i + 1], V[j * (seg + 1) + i + 1]]; f = bm.faces.new([v for v, _ in L]); f.smooth = True
            for l, (_, c) in zip(f.loops, L): l[uv].uv = c
    me = bpy.data.meshes.new("p"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("p", me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); return o


def calendar(a, b):
    import tempfile; tmp = tempfile.mkdtemp()
    for n in range(a, b + 1):
        d = DATES[n]; studio(int(560 * SC), int(640 * SC), N, .92, .6); W, H = 2.0, 1.92; pp = mat("pp", "#e6e4e2", .9)
        for i in range(9): slab((W - .01, .036, H - .012 * (i % 3)), .02, pp, (.006 * (i % 2), .10 + i * .041, H / 2 + .02), edge="y")
        for q in ("head", "page"): printed(f"{tmp}/{q}.png", d, q)
        printed(f"{tmp}/next.png", d + datetime.timedelta(1), "page"); sheet(W, H, .062, H + .02, image("next", f"{tmp}/next.png")); sheet(W, H, .045, H + .02, image("page", f"{tmp}/page.png"), .17 + .02 * (n % 3))
        red = mat("red", "#d8293f", .55); slab((W + .05, .52, .44), .045, red, (0, .25, H + .23), edge="y"); sheet(W - .04, .41, -.018, H + .435, image("head", f"{tmp}/head.png"))
        for s in (-1, 1): bpy.ops.mesh.primitive_cylinder_add(radius=.052, depth=.03, vertices=40, location=(s * .84, -.03, H + .23), rotation=(math.radians(90), 0, 0)); add(bpy.context.object, mat("steel", "#c9c9cc", .25, 1.), False)
        camera((0, 0, 1.2), 26, 7., 0, 288); shoot(f"{OUT}/cal_{n:02d}.png")


for w in sys.argv[4:]:
    if w.startswith("calendar"): a, b = map(int, (w.split(":")[1] if ":" in w else f"0-{len(DATES) - 1}").split("-")); calendar(a, b)
    else: globals()[w]()
