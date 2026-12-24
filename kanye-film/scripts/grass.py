"""The three grounds of "Back in 2002": a field by day, the same field at dusk with one band of sun, a lawn seen from above. Every blade is grown here
(Blender's Cycles through the bpy module).        usage: python grass.py <out.png> <day|dusk|lawn> <width> <samples>"""
import bpy, math, os, random, sys
import numpy as np
from mathutils import Vector, Euler
OUT, SHOT, W, N = os.path.abspath(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); WIDE = 1.1666 if SHOT != "lawn" else 1.; H = round(W / WIDE * 9 / 16)      # the fields are wider than the frame: they slide in
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = N; S.cycles.use_denoising = True; S.cycles.max_bounces = 6; S.cycles.diffuse_bounces = 3; S.cycles.transmission_bounces = 3; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .02
S.render.resolution_x, S.render.resolution_y = W, H; S.view_settings.view_transform = "Standard"; S.render.image_settings.file_format = "PNG"; col = S.collection; R = random.Random(7); G = np.random.default_rng(7)
lin = lambda h: tuple(((c / 255) / 12.92 if c / 255 <= .04045 else ((c / 255 + .055) / 1.055) ** 2.4) for c in bytes.fromhex(h.lstrip("#")))


def blade_material(greens, dry):
    """root to tip from dark to light, each blade its own green, large soft patches of drier grass over the ground"""
    m = bpy.data.materials.new("blade"); m.use_nodes = True; t = m.node_tree; n, l = t.nodes, t.links; b = n["Principled BSDF"]; out = n["Material Output"]
    at = n.new("ShaderNodeAttribute"); at.attribute_name = "tone"; sep = n.new("ShaderNodeSeparateColor"); l.new(at.outputs["Color"], sep.inputs[0])      # r: which green, g: height along the blade
    ra = n.new("ShaderNodeValToRGB"); e = ra.color_ramp.elements; e[0].position, e[0].color = 0, (*lin(greens[0]), 1); e[1].position, e[1].color = 1, (*lin(greens[-1]), 1)
    for i, g in enumerate(greens[1:-1]): q = e.new((i + 1) / (len(greens) - 1)); q.color = (*lin(g), 1)
    l.new(sep.outputs[0], ra.inputs[0]); geo = n.new("ShaderNodeNewGeometry"); no = n.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = .55; no.inputs["Detail"].default_value = 3; sc = n.new("ShaderNodeMapping"); sc.inputs["Scale"].default_value = (1, .55, 1); l.new(geo.outputs["Position"], sc.inputs[0]); l.new(sc.outputs[0], no.inputs[0])
    mr = n.new("ShaderNodeMapRange"); mr.inputs[1].default_value, mr.inputs[2].default_value = .47, .80; l.new(no.outputs[0], mr.inputs[0]); mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; l.new(mr.outputs[0], mx.inputs["Factor"]); l.new(ra.outputs[0], mx.inputs["A"]); mx.inputs["B"].default_value = (*lin(dry), 1)
    sh = n.new("ShaderNodeMapRange"); sh.inputs[3].default_value, sh.inputs[4].default_value = .22, 1.18; l.new(sep.outputs[1], sh.inputs[0]); mu = n.new("ShaderNodeMix"); mu.data_type = "RGBA"; mu.blend_type = "MULTIPLY"; mu.inputs["Factor"].default_value = 1; l.new(mx.outputs["Result"], mu.inputs["A"]); cc = n.new("ShaderNodeCombineColor"); [l.new(sh.outputs[0], cc.inputs[i]) for i in range(3)]; l.new(cc.outputs[0], mu.inputs["B"])
    l.new(mu.outputs["Result"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .55; b.inputs["Specular IOR Level"].default_value = .3; tr = n.new("ShaderNodeBsdfTranslucent"); l.new(mu.outputs["Result"], tr.inputs[0]); ms = n.new("ShaderNodeMixShader"); ms.inputs[0].default_value = .42; l.new(b.outputs[0], ms.inputs[1]); l.new(tr.outputs[0], ms.inputs[2]); l.new(ms.outputs[0], out.inputs[0]); return m


def patch(name, m, size, n, height, width, lean, tuft=0.):
    """n blades on a square: each a curved strip of four pieces that narrows to its tip"""
    K = 5; t = np.linspace(0, 1, K); x, y = G.uniform(-.5, .5, (2, n)) * size
    if tuft: c = G.uniform(-.5, .5, (2, n // 26)) * size; j = G.integers(0, n // 26, n); q = G.random(n) < .75; x = np.where(q, c[0][j] + G.normal(0, tuft, n), x); y = np.where(q, c[1][j] + G.normal(0, tuft, n), y)
    h = height * G.lognormal(0, .28, n); w = width * G.uniform(.6, 1.35, n); az = G.uniform(0, 2 * np.pi, n); be = lean * G.uniform(.25, 1.5, n); fa = az + np.pi / 2 + G.normal(0, .5, n); P = np.zeros((n, K, 2, 3)); tone = np.zeros((n, K, 2, 4)); r = G.random(n)
    for i, u in enumerate(t):
        out = h * np.sin(be * u) * u * .9; up = h * u * np.cos(be * u * .8); cx, cy = x + np.cos(az) * out, y + np.sin(az) * out; ww = w * (1 - u ** 1.6) * .5 + 1e-5
        for s in (0, 1): sg = 2 * s - 1; P[:, i, s] = np.stack([cx + sg * ww * np.cos(fa), cy + sg * ww * np.sin(fa), up], 1); tone[:, i, s] = np.stack([r, np.full(n, u), 0 * r, 0 * r + 1], 1)
    base = np.arange(n)[:, None] * K * 2; F = np.concatenate([np.stack([base[:, 0] + 2 * i, base[:, 0] + 2 * i + 1, base[:, 0] + 2 * i + 3, base[:, 0] + 2 * i + 2], 1) for i in range(K - 1)]); me = bpy.data.meshes.new(name); me.from_pydata(P.reshape(-1, 3).tolist(), [], F.tolist()); a = me.color_attributes.new("tone", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", tone.reshape(-1)); me.materials.append(m); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); return me


def lay(P, xr, yr, size):
    y = yr[0]
    while y < yr[1]:
        x = xr[0]
        while x < xr[1]:
            o = bpy.data.objects.new("p", R.choice(P)); o.location = (x + R.uniform(-.08, .08) * size, y + R.uniform(-.08, .08) * size, 0); p = .5 + .25 * math.sin(x * .9 + 1.7 * math.sin(y * .5)) + .25 * math.sin(y * 1.1 + 1.3 * math.sin(x * .6 + 2)); o.scale = (1.14, 1.14, .72 + .56 * p); o.rotation_euler = (0, 0, R.uniform(0, 6.283)); col.objects.link(o); x += size * .8
        y += size * .8


def ground(size, c): bpy.ops.mesh.primitive_plane_add(size=size); m = bpy.data.materials.new("g"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*lin(c), 1); b.inputs["Roughness"].default_value = 1; bpy.context.object.data.materials.append(m)
def cam(loc, look, lens, dof=None):
    c = bpy.data.cameras.new("c"); o = bpy.data.objects.new("c", c); col.objects.link(o); o.location = loc; o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); c.lens = lens; c.sensor_width = 36; S.camera = o
    if dof: c.dof.use_dof = True; c.dof.focus_distance = dof[0]; c.dof.aperture_fstop = dof[1]
def sun(elev, az, power, color, angle=1.): l = bpy.data.lights.new("s", "SUN"); l.energy = power; l.color = color; l.angle = math.radians(angle); o = bpy.data.objects.new("s", l); col.objects.link(o); o.rotation_euler = Euler((math.radians(90 - elev), 0, math.radians(az)))
def sky(color, power): w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (*color, 1); b.inputs[1].default_value = power


if SHOT in ("day", "dusk"):      # a slope that fills the frame, 7.4 m across where he sits
    m = blade_material(["#3f6a22", "#557f2c", "#6d9436", "#86a544", "#9fae52"], "#98974a" if SHOT == "day" else "#8d8f45"); ground(80, "#22300f"); P = [patch(f"p{i}", m, 1.3, 30000, .078, .0062, .95, .03) for i in range(3)]; lay(P, (-6.4, 6.6), (-8.5, 16), 1.3); cam((0, -21, 8.6), (0, 1.0, .35), 116 / WIDE)
    if SHOT == "day": sun(40, -40, 3.6, (1., .95, .82), 8); sky((.66, .76, .80), 1.0)
    else:
        sun(9, 101, 12.5, (1., .45, .12), 4.5); sky((.10, .22, .17), .50); W2 = lambda x, y, z, sx, sy, rz: (bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, z)), setattr(bpy.context.object, "rotation_euler", (math.radians(90), 0, math.radians(rz))), setattr(bpy.context.object, "scale", (sx, sy, 1)), setattr(bpy.context.object, "visible_camera", False)); W2(24, 14.6, 3, 17, 9, 101 - 90 + 90); W2(24, -4.6, 3, 15.2, 9, 101 - 90 + 90)      # clouds that leave one band of light
else:      # straight down on a lawn, 1.9 m across
    m = blade_material(["#2f5a1b", "#447524", "#5f8f30", "#7fa640", "#a3b957"], "#8fa046"); ground(8, "#141f0a"); P = [patch(f"p{i}", m, .5, 5200, .095, .0082, 1.5, .017) for i in range(4)]; lay(P, (-1.3, 1.35), (-.85, .9), .5); cam((0, -.12, 4.2), (0, 0, 0), 80, (4.12, 1.6)); sun(44, 35, 4.6, (1., .96, .80), 3); sky((.45, .62, .55), .55)
S.render.filepath = OUT; bpy.ops.render.render(write_still=True); print("done", OUT)
