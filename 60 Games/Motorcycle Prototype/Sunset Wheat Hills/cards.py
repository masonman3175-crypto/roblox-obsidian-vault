"""Flat see-through pictures of the grass and the trees, for the game. Same grass as in shot2.py.
blender -b --factory-startup -P cards.py -- <grass|rows|trees|woods> <tree.blend> <out folder>"""
import math, os, sys
import bpy, numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WHAT, TREE, OUT = sys.argv[-3:]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
rng = np.random.default_rng(5)
src = open(os.path.join(HERE, "shot2.py")).read()
haze = lambda m: m
cut = lambda a, b: src[src.index(a):src.index(b)]
exec(cut("def mat(name", "def tex(m") + cut("WIND = np", "def scatter(") )
sc.render.engine = "CYCLES"
# On the slow CPU cores on purpose: the graphics chip is what draws Cade's screen, and his laptop has no fan.
sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising = "CPU", 24, False
sc.cycles.max_bounces = 4
sc.render.use_persistent_data = True
sc.cycles.transparent_max_bounces = 32
sc.render.film_transparent = True
sc.view_settings.view_transform = "Standard"
sc.render.image_settings.file_format, sc.render.image_settings.color_depth = "OPEN_EXR", "16"
sc.render.image_settings.color_mode = "RGBA"
w = bpy.data.worlds.new("w")
sc.world, w.use_nodes = w, True
b = next(x for x in w.node_tree.nodes if x.type == "BACKGROUND")
b.inputs[0].default_value, b.inputs[1].default_value = (1.0, .72, .52, 1), 1.0


def sun(way, power, color):
    o = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN"))
    o.data.energy, o.data.color = power, color
    o.rotation_euler = Vector(way).to_track_quat("Z", "Y").to_euler()
    sc.collection.objects.link(o)


cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.type = "ORTHO"
cam.rotation_euler = (math.pi / 2, 0, 0)


def shoot(name, wide, tall, px, z0=0.0):
    sc.render.resolution_x, sc.render.resolution_y = px, round(px * tall / wide)
    cam.data.ortho_scale = max(wide, tall)
    cam.location = (0, -200, z0 + tall / 2)
    cam.data.clip_end = 1000
    p = os.path.join(OUT, name + ".exr")
    sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(p)
    W, H = im.size
    a = np.empty(W * H * 4, np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(H, W, 4)


def finish(a, name, gain=1.0, solid=1.6):
    """Colors spread out under the see-through part, or the edges turn dark when it's far away."""
    c, k = a[..., :3].copy(), a[..., 3:].copy()
    full, weight = c.copy(), k.copy()
    size = 1
    for _ in range(9):
        for ax in (0, 1):
            full = full + np.roll(full, size, ax) + np.roll(full, -size, ax)
            weight = weight + np.roll(weight, size, ax) + np.roll(weight, -size, ax)
        m = weight.max()
        full, weight = full / m, weight / m
        c = np.where(k > .02, c, 0)
        size *= 2
        if size == 4:
            soft = full / np.maximum(weight, 1e-6)
    wide = full / np.maximum(weight, 1e-6)
    base = np.where(k > .05, a[..., :3] / np.maximum(k, .05), np.where(np.isfinite(soft) & (soft > 0), soft, wide))
    rgb = np.clip(base * gain, 0, 1)
    rgb = np.where(rgb <= .0031308, rgb * 12.92, 1.055 * np.maximum(rgb, 1e-6) ** (1 / 2.4) - .055)
    out = np.concatenate([rgb, np.clip(k * solid, 0, 1)], -1).astype(np.float32)
    save(out, name)
    return out


def save(out, name):
    H, W = out.shape[:2]
    o = bpy.data.images.new(name, W, H, alpha=True)
    o.alpha_mode = "STRAIGHT"
    o.pixels.foreach_set(out.ravel())
    o.filepath_raw, o.file_format = os.path.join(OUT, name + ".png"), "PNG"
    o.save()


if WHAT in ("grass", "rows"):
    sun((-.45, .85, .55), 5, (1, .78, .50))
    sun((.5, -.8, .7), 1.6, (1, .70, .50))
    WIND = np.array((1.0, 0.0))
    gold = straw("gold", (.055, .026, .008), (.62, .33, .085), .5, 1.0)
    ochre = straw("ochre", (.045, .024, .008), (.50, .24, .055), .5, 1.0)
    olive = straw("olive", (.035, .03, .010), (.30, .21, .060), .45, 1.0)
    fluff = straw("plume", (.55, .33, .15), (.92, .66, .36), .68, 1.0)

    def row(wide, count, kinds, size):
        made = []
        for i in range(count):
            k = kinds[i % len(kinds)]
            x, y, s, t = (i + rng.uniform(-.4, .4)) / count * wide - wide / 2, rng.uniform(-.35, .35), rng.uniform(*size), rng.uniform(-.4, .4)
            for shift in (-wide, 0, wide):  # so the right side fits the left side
                o = bpy.data.objects.new("t", k.data)
                o.matrix_world = Matrix.Translation((x + shift, y, -.03)) @ Matrix.Rotation(t, 4, "Z") @ Matrix.Scale(s, 4)
                sc.collection.objects.link(o)
                made.append(o)
        return made

    def clear(made):
        for o in made:
            bpy.data.objects.remove(o)
    plumy = [tuft(f"a{i}", 60, p, 1.0, .16, q, (m, fluff), 1.35) for i, (p, q, m) in enumerate(((5, .5, gold), (9, .55, gold), (4, .62, ochre), (7, .48, gold), (3, .5, olive)))]
    plain = [tuft(f"b{i}", 85, p, 1.0, .18, q, (m, fluff), 1.35) for i, (p, q, m) in enumerate(((1, .6, gold), (0, .7, ochre), (2, .55, gold), (1, .5, olive)))]
    if WHAT == "grass":
      r = row(3.2, 22, plumy, (.92, 1.12)); top = shoot("top", 3.2, 1.6, 1024); clear(r)
      r = row(3.2, 24, plain, (.70, .98)); low = shoot("low", 3.2, 1.6, 1024); clear(r)
      finish(np.concatenate([low, top]), "grass")
      sys.exit()
    r = row(12.8, 95, plumy + plain, (.80, 1.12)); long = shoot("long", 12.8, 1.6, 1024); clear(r)
    pic = finish(long, "row0")
    for n, meters in enumerate((.35, 1.2), 1):  # smeared sideways for riding fast
        k = max(1, round(meters / 12.8 * 1024))
        pre = np.concatenate([pic[..., :3] * pic[..., 3:], pic[..., 3:]], -1)
        out = sum(np.roll(pre, j - k // 2, 1) for j in range(k)) / k
        out[..., :3] /= np.maximum(out[..., 3:], 1e-4)
        save(np.clip(out, 0, 1).astype(np.float32), f"row{n}")
else:
    with bpy.data.libraries.load(TREE) as (a, b_):
        b_.objects = a.objects
    parts = [o for o in b_.objects if o and o.type == "MESH"]
    print("PARTS", [(o.name, len(o.data.polygons), [round(v, 1) for v in o.dimensions]) for o in parts])
    sun((-.35, .9, .22), 9, (1, .55, .22))
    sun((.6, -.7, .6), 1.2, (1, .55, .45))
    b.inputs[1].default_value = .55
    for o in parts:
        sc.collection.objects.link(o)
    bpy.context.view_layer.update()
    lo = np.min([[min((o.matrix_world @ Vector(c))[i] for c in o.bound_box) for i in range(3)] for o in parts], 0)
    hi = np.max([[max((o.matrix_world @ Vector(c))[i] for c in o.bound_box) for i in range(3)] for o in parts], 0)
    print("BOX", lo, hi)
    size, mid = max(hi[2] - lo[2], hi[0] - lo[0], hi[1] - lo[1]) * 1.02, (lo + hi) / 2
    root = [o.matrix_world.copy() for o in parts]
    for i, turn in enumerate((0, 2.2) if WHAT == "trees" else ()):
        for o, m in zip(parts, root):
            o.matrix_world = Matrix.Rotation(turn, 4, "Z") @ Matrix.Translation((-mid[0], -mid[1], -lo[2])) @ m
        finish(shoot(f"tree{i}", size, size, 1024), f"tree{i}", 1.0, 1.3)
    if WHAT == "trees":
        sys.exit()
    # a row of trees for the far tree lines, 110 m long
    for o in parts:
        sc.collection.objects.unlink(o)
    for i in range(30):
        s, x, y, t = rng.uniform(.65, 1.25), (i + rng.uniform(-.5, .5)) / 30 * 110 - 55, rng.uniform(-6, 6), rng.uniform(0, 6.28)
        for shift in (-110, 0, 110):
            for o, m in zip(parts, root):
                c = bpy.data.objects.new("c", o.data)
                c.matrix_world = Matrix.Translation((x + shift, y, -.6)) @ Matrix.Rotation(t, 4, "Z") @ Matrix.Scale(s * 9 / (hi[2] - lo[2]), 4) @ Matrix.Translation((-mid[0], -mid[1], -lo[2])) @ m
                sc.collection.objects.link(c)
    finish(shoot("woods", 110, 13.75, 1024), "woods", 1.0, 1.3)
print("DONE", WHAT)
