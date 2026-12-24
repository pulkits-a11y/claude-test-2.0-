"""The studio every object of the piece is photographed in (Blender's Cycles, through the bpy module): soft light on white, transparent film, a shadow
that belongs to the object. Lengths are in units of about ten centimetres; the floor is z = 0 and the camera looks along +y."""
import bpy, bmesh, json, math, os
from mathutils import Vector, Matrix, noise
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); LOGO = json.load(open(os.path.join(ROOT, "assets/logo.json")))
lin = lambda c: tuple(((v / 12.92) if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in (c if not isinstance(c, str) else [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)])) + (1.,)


def studio(w, h, samples=64, key=1., world=.62, catcher=True):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; r = s.render; r.engine = "CYCLES"; c = s.cycles; c.device = "CPU"; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .02
    c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 6; r.film_transparent = True; r.resolution_x, r.resolution_y = w, h; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"; r.image_settings.color_depth = "8"
    s.view_settings.view_transform = "Standard"; s.view_settings.look = "None"; r.use_persistent_data = True; wd = bpy.data.worlds.new("w"); s.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes.get("Background") or wd.node_tree.nodes.new("ShaderNodeBackground"); bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = world
    for loc, size, e in (((-5.5, -7, 9.5), 6, 1000 * key), ((7, -6, 4.5), 7, 260 * key), ((1.5, 8, 8), 6, 420 * key)):
        l = bpy.data.lights.new("a", "AREA"); l.energy = e; l.size = size; o = bpy.data.objects.new("a", l); s.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector((0, 0, 1.6)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if catcher: bpy.ops.mesh.primitive_plane_add(size=60); p = bpy.context.object; p.is_shadow_catcher = True
    return s


def camera(look, dist, elev=8., yaw=0., lens=100., ortho=None):
    s = bpy.context.scene; d = bpy.data.cameras.new("c"); d.lens = lens; d.sensor_width = 36; o = bpy.data.objects.new("c", d); s.collection.objects.link(o); e, y = math.radians(elev), math.radians(yaw)
    o.location = Vector(look) + dist * Vector((math.sin(y) * math.cos(e), -math.cos(y) * math.cos(e), math.sin(e))); o.rotation_euler = (Vector(look) - o.location).to_track_quat("-Z", "Y").to_euler(); s.camera = o
    if ortho: d.type = "ORTHO"; d.ortho_scale = ortho
    return o


def shoot(path):
    bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)


def mat(name, color, rough=.5, metal=0., sss=0., coat=0., sheen=0., emit=0., spec=None):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; c = lin(color); b.inputs["Base Color"].default_value = c; b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if spec is not None: b.inputs["Specular IOR Level"].default_value = spec
    if sss: b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = (.25, .12, .07); b.inputs["Subsurface Scale"].default_value = .4
    if coat: b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .12
    if sheen: b.inputs["Sheen Weight"].default_value = sheen
    if emit: b.inputs["Emission Color"].default_value = c; b.inputs["Emission Strength"].default_value = emit
    return m


def add(o, m=None, smooth=True, parent=None):
    if m: o.data.materials.clear(); o.data.materials.append(m)
    if smooth and hasattr(o.data, "polygons"):
        for p in o.data.polygons: p.use_smooth = True
    if parent: o.parent = parent
    return o


def ball(loc, r, m, seg=40, parent=None, rot=(0, 0, 0)):
    r = (r, r, r) if isinstance(r, (int, float)) else r; bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg * 2 // 3, radius=1, location=loc, rotation=rot); o = bpy.context.object; o.scale = r; return add(o, m, parent=parent)


def tube(pts, r, m, parent=None, close=False, res=10):
    c = bpy.data.curves.new("t", "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 6; c.use_fill_caps = True; s = c.splines.new("NURBS"); s.points.add(len(pts) - 1); s.order_u = min(4, len(pts)); s.use_endpoint_u = not close; s.use_cyclic_u = close; s.resolution_u = res
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); c.materials.append(m)
    if parent: o.parent = parent
    return o


def slab(size, r, m, loc=(0, 0, 0), rot=(0, 0, 0), edge=None, parent=None):
    """a rounded slab: size x, y, z; r the radius of its outline (in x and z if edge is 'y', else in x and y), with a small bevel all round"""
    x, y, z = size; bm = bmesh.new(); n = 10; up = edge == "y"; w, h, t = (x, z, y) if up else (x, y, z); P = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(n + 1): a = math.radians(a0 + 90 * i / n); P.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    vs = [bm.verts.new((px, py, -t / 2)) for px, py in P]; f = bm.faces.new(vs); e = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, 0, t), verts=[v for v in e["geom"] if isinstance(v, bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if up: bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, "X"), verts=bm.verts)
    me = bpy.data.meshes.new("s"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("s", me); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; b = o.modifiers.new("b", "BEVEL"); b.width = min(t * .32, .03); b.segments = 3; b.limit_method = "ANGLE"; b.angle_limit = math.radians(50); b.harden_normals = False
    add(o, m, parent=parent); o.modifiers.new("n", "WEIGHTED_NORMAL"); return o


def flat(polys, scale, m, depth=.012, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    """outlines (x right, y down) as a thin plate standing in x-z, facing -y; every second ring of a list may be a hole"""
    c = bpy.data.curves.new("f", "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"; c.extrude = depth / 2; c.bevel_depth = 0
    for p in polys:
        s = c.splines.new("POLY"); s.points.add(len(p) - 1); s.use_cyclic_u = True
        for q, v in zip(s.points, p): q.co = (v[0] * scale, -v[1] * scale, 0, 1)
    o = bpy.data.objects.new("f", c); bpy.context.scene.collection.objects.link(o); c.materials.append(m); o.location = loc; o.rotation_euler = (math.radians(90) + rot[0], rot[1], rot[2])
    if parent: o.parent = parent
    return o


def empty(loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    o = bpy.data.objects.new("e", None); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
    if parent: o.parent = parent
    return o


def lathe(profile, m, sy=1., loc=(0, 0, 0), parent=None, n=64):
    bm = bmesh.new(); R = []
    for r, z in profile: R.append([bm.verts.new((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n) * sy, z)) for i in range(n)])
    for a, b in zip(R, R[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(R[0][::-1]); bm.faces.new(R[-1]); me = bpy.data.meshes.new("l"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("l", me); bpy.context.scene.collection.objects.link(o); o.location = loc; d = o.modifiers.new("s", "SUBSURF"); d.levels = d.render_levels = 2; return add(o, m, parent=parent)
