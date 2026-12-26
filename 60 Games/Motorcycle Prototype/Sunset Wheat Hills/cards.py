"""Flat see-through pictures of the grass and the trees, for the game. Same grass as in shot2.py.
blender -b --factory-startup -P cards.py -- <wheat|trees|woods> <tree.blend> <out folder>"""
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


def ears(name, blades, heads, height, spread, bend, mats, wide=1.0):
    """Wheat: leaves low down, straight stems, each with one slim head and long bristles."""
    v, f, which = [], [], []
    for i in range(blades + heads):
        head = i >= blades
        base = np.array((*rng.normal(0, spread, 2), 0.0))
        h, a, q = height * (rng.uniform(.84, 1.08) if head else rng.uniform(.35, .85)), rng.uniform(0, 6.283), bend * rng.uniform(.5, 1.5)
        own = np.array((math.cos(a), math.sin(a), 0)) * (.07 if head else .26) * h
        blow = np.array((*WIND, 0)) * h * q
        path = lambda t: base + own * t + blow * t ** 2.4 + np.array((0, 0, h * (t - .3 * q * t ** 2.6)))
        s = np.array((-math.sin(a), math.cos(a), 0))
        n = len(f)
        ribbon(v, f, [path(t) for t in (0, .35, .7, 1.0)], np.array((.0035, .003, .0026, .0022) if head else (.005, .0055, .004, .0005)) * wide, s)
        which += [0] * (len(f) - n)
        if head:
            n, tip = len(f), path(1.0)
            way = path(1.0) - path(.93)
            way = way / np.linalg.norm(way)
            long = .10 * rng.uniform(.8, 1.25)
            for k in range(9):  # grains, left and right in turn, each with a bristle
                p0, out = tip + way * long * k / 9, s * (1 if k % 2 else -1)
                p1 = p0 + way * long * .22 + out * .008
                ribbon(v, f, [p0, p1, p1 + way * long * .12], np.array((.004, .0065, .002)) * wide, s)
                ribbon(v, f, [p1, p1 + (way + out * .22) * .085], np.array((.0013, .0004)) * wide, s)
            which += [1] * (len(f) - n)
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, p)) for p in v], [], f)
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", np.array(which, np.int32))
    return bpy.data.objects.new(name, me)


def shade(a, tall=1.6, root=.30, top=1.05):
    """Darker toward the ground: plants stand in each other's shade."""
    z = (np.arange(a.shape[0]) + .5)[:, None, None] / a.shape[0] * tall
    t = np.clip((z - .08) / (top - .08), 0, 1)
    a[..., :3] *= root + (1 - root) * t ** 1.3
    return a


if WHAT == "wheat":
    sun((-.45, .85, .40), 5, (1, .80, .54))
    sun((.5, -.8, .7), 1.2, (1, .80, .66))
    b.inputs[0].default_value, b.inputs[1].default_value = (.85, .80, .82, 1), .8
    WIND = np.array((1.0, 0.0))
    gold = straw("gold", (.05, .026, .010), (.60, .36, .115), .45, 1.0)
    pale = straw("pale", (.06, .036, .016), (.66, .47, .21), .45, 1.0)
    ochre = straw("ochre", (.035, .020, .009), (.38, .205, .07), .4, 1.0)
    olive = straw("olive", (.026, .025, .010), (.21, .18, .07), .4, 1.0)
    brown = straw("brown", (.022, .014, .008), (.21, .125, .06), .35, 1.0)
    grain = straw("grain", (.50, .33, .12), (.80, .56, .24), .5, 1.0)
    husk = straw("husk", (.34, .22, .09), (.56, .37, .16), .45, 1.0)
    fluff = straw("plume", (.42, .28, .14), (.74, .54, .31), .55, 1.0)

    crop = [ears(f"c{i}", 26, n, 1.0, .15, q, (m, g), 1.5) for i, (n, q, m, g) in enumerate(((22, .16, gold, grain), (26, .10, gold, grain), (18, .24, gold, husk), (24, .14, pale, grain)))]
    ripe = [ears(f"r{i}", 22, n, .94, .16, q, (m, g), 1.5) for i, (n, q, m, g) in enumerate(((24, .30, pale, grain), (20, .22, pale, husk), (22, .38, ochre, husk)))]
    thin = [ears(f"t{i}", 44, n, .85, .17, q, (m, g), 1.5) for i, (n, q, m, g) in enumerate(((7, .20, olive, husk), (9, .28, ochre, husk), (5, .15, olive, grain)))]
    weeds = [tuft(f"w{i}", n, p, 1.0, .11, q, (m, fluff), 1.35) for i, (n, p, q, m) in enumerate(((34, 4, .34, ochre), (40, 2, .42, brown), (30, 6, .28, gold), (36, 1, .5, olive)))]
    dry = [tuft(f"d{i}", n, 0, 1.0, .13, q, (m, fluff), 1.6) for i, (n, q, m) in enumerate(((46, .35, brown), (40, .55, ochre), (50, .25, olive)))]

    def row(wide, count, kinds, size, deep=.35, gaps=0.0):
        made = []
        dip = np.convolve(rng.normal(0, 1, count), np.ones(9) / 9 * 2, "same")  # groups that are taller or lower
        for i in range(count):
            if rng.random() < gaps:
                continue
            k = kinds[rng.integers(len(kinds))]
            x, y, t = (i + rng.uniform(-.5, .5)) / count * wide - wide / 2, rng.uniform(-deep, deep), rng.uniform(-.4, .4)
            s = rng.uniform(*size) * (1 + .10 * dip[i])
            for shift in (-wide, 0, wide):  # so the right side fits the left side
                o = bpy.data.objects.new("t", k.data)
                o.matrix_world = Matrix.Translation((x + shift, y, -.03)) @ Matrix.Rotation(t, 4, "Z") @ Matrix.Scale(s, 4)
                sc.collection.objects.link(o)
                made.append(o)
        return made

    def clear(made):
        for o in made:
            bpy.data.objects.remove(o)

    # 1. the field: 4 rows of 6.4 m, cut in 8 different pictures by land.py
    rows = []
    for name, kinds, size, count in (("crop", crop, (.98, 1.16), 52), ("ripe", ripe + crop[:1], (.92, 1.15), 50), ("thin", thin + crop[:1], (.85, 1.12), 48), ("wild", weeds + ripe[:2] + dry[:1], (.75, 1.18), 50)):
        r = row(6.4, count, kinds, size)
        rows.append(shade(shoot(name, 6.4, 1.6, 1024)))
        clear(r)
    finish(np.concatenate(rows), "field")

    # 2. the roadside: 8 single plants of 0.8 m wide, 4 beside each other. Bottom row tall, top row short.
    cells = []
    for i, (k, s) in enumerate(((weeds[0], .98), (crop[0], 1.08), (weeds[2], .92), (ripe[0], 1.05), (dry[0], .50), (dry[1], .58), (thin[0], .72), (dry[2], .42))):
        o = bpy.data.objects.new("t", k.data)
        o.matrix_world = Matrix.Translation((-.13, 0, -.02)) @ Matrix.Scale(s, 4)
        sc.collection.objects.link(o)
        cells.append(shade(shoot(f"plant{i}", .8, 1.6, 256), top=.95 * s, root=.34))
        bpy.data.objects.remove(o)
    finish(np.concatenate([np.concatenate(cells[:4], 1), np.concatenate(cells[4:], 1)]), "verge")

    # 3. the same plants in rows of 27 m, smeared along the road for riding fast, and the shadow they throw on the road
    LONG = 27.0
    for name, kinds, size, count, gaps in (("tall", crop + ripe + thin[:1] + weeds, (.82, 1.2), 185, .07), ("low", dry + dry + thin + weeds[:1], (.32, .72), 150, .25)):
        r = row(LONG, count, kinds, size, .3, gaps)
        a = shade(shoot(name, LONG, 1.6, 4320))
        clear(r)
        h = a.shape[0]
        np.save(os.path.join(OUT, name + ".npy"), a)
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
