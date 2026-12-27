"""Dead winter grass for the roadside: three clumps of turf that lie on the ground, and how each looks when it rushes past.
blender -b --factory-startup --disable-autoexec -t 3 -P build_turf.py -- <folder with the two .blend downloads>
Scans: Poly Haven Grass Medium 01 and 02 (CC0), with their dry pictures.
Makes maps/turf.png, Turf.glb and maps/turf_<clump><smear>.png."""
import math, os, random, sys
import bpy, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SRC, OUT = sys.argv[sys.argv.index("--") + 1], os.path.join(HERE, "maps")
SMEARS = {2: 1.0, 3: 2.2}  # picture number: m. MotionBlur's LEVELS
rnd = random.Random(5)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
lin = lambda a: np.where(a <= .04045, a / 12.92, ((np.maximum(a, 0) + .055) / 1.055) ** 2.4)
srgb = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-6) ** (1 / 2.4) - .055)

pieces = {}
for name in ("grass_medium_01", "grass_medium_02"):
    with bpy.data.libraries.load(os.path.join(SRC, name, name + ".blend")) as (have, want):
        want.objects = [o for o in have.objects if "geo" not in o and (name[-1] == "2" or o.endswith("LOD1"))]
    for o in want.objects:
        pieces[o.name.replace("grass_medium_", "").replace("_LOD1", "")] = o.data


def dead(name, tint, green):
    """The scan's dry picture, a bit of the living one mixed in, less color."""
    tex = lambda kind, data: next(bpy.data.images.load(os.path.join(SRC, name, "textures", f)) for f in sorted(os.listdir(os.path.join(SRC, name, "textures"))) if f"_{name[-2:]}_{kind}" in f)
    m = bpy.data.materials.new("dead")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    out, mix, see, col = n.new("ShaderNodeOutputMaterial"), n.new("ShaderNodeMixShader"), n.new("ShaderNodeBsdfTransparent"), n.new("ShaderNodeBsdfDiffuse")
    both, gray, tone, dry, wet, al = n.new("ShaderNodeMixRGB"), n.new("ShaderNodeHueSaturation"), n.new("ShaderNodeMixRGB"), n.new("ShaderNodeTexImage"), n.new("ShaderNodeTexImage"), n.new("ShaderNodeTexImage")
    dry.image, wet.image, al.image = tex("dry_diff", 0), tex("diff", 0), tex("alpha", 0)
    al.image.colorspace_settings.name = "Non-Color"
    both.inputs[0].default_value, gray.inputs["Saturation"].default_value = green, .5
    tone.blend_type, tone.inputs[0].default_value, tone.inputs[2].default_value = "MULTIPLY", 1, (*tint, 1)
    l.new(dry.outputs[0], both.inputs[1]); l.new(wet.outputs[0], both.inputs[2])
    l.new(both.outputs[0], gray.inputs["Color"]); l.new(gray.outputs[0], tone.inputs[1]); l.new(tone.outputs[0], col.inputs[0])
    l.new(al.outputs[0], mix.inputs[0]); l.new(see.outputs[0], mix.inputs[1]); l.new(col.outputs[0], mix.inputs[2]); l.new(mix.outputs[0], out.inputs[0])
    return m


TINTS = {"straw": ((1.5, 1.42, 1.25), .0), "gray": ((1.15, 1.12, 1.08), .1), "olive": ((1.25, 1.2, .95), .30), "brown": ((.85, .72, .58), .0)}
mats = {(s, t): dead("grass_medium_" + s, *TINTS[t]) for s in ("01", "02") for t in TINTS}


def plant(kind, x, y, size, tone, lie=0.0):
    o = bpy.data.objects.new("p", pieces[kind].copy())
    sc.collection.objects.link(o)
    o.data.materials.clear()
    o.data.materials.append(mats[kind[:2], tone])
    o.location, o.scale = (x, y, 0), (size,) * 3
    o.rotation_euler = (rnd.gauss(0, .12) + lie * rnd.uniform(-1, 1), rnd.gauss(0, .12) + lie * rnd.uniform(-1, 1), rnd.uniform(0, 6.283))


def clear():
    for o in list(sc.collection.objects):
        if o.name[0] == "p":
            bpy.data.objects.remove(o)


w = bpy.data.worlds.new("w")
sc.world, w.use_nodes = w, True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value, bg.inputs[1].default_value = (1, 1, 1, 1), 1
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
cam.data.type = "ORTHO"
sc.collection.objects.link(cam)
sc.camera = cam
sc.render.engine, sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.transparent_max_bounces = "CYCLES", 20, False, 16
sc.render.film_transparent, sc.view_settings.view_transform = True, "Standard"
sc.render.image_settings.file_format, sc.render.image_settings.color_mode = "PNG", "RGBA"


def shoot(wide, px, py, at, tilt):
    sc.render.resolution_x, sc.render.resolution_y, cam.data.ortho_scale = px, py, wide
    cam.location, cam.rotation_euler = at, (tilt, 0, 0)
    sc.render.filepath = os.path.join(bpy.app.tempdir, "shot.png")
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(sc.render.filepath)
    im.alpha_mode = "STRAIGHT"
    a = np.array(im.pixels[:], np.float32).reshape(py, px, 4)  # row 0 = the bottom
    bpy.data.images.remove(im)
    return a


def save(name, a):
    h, wide = a.shape[:2]
    o = bpy.data.images.new(name, wide, h, alpha=True)
    o.alpha_mode = "CHANNEL_PACKED"
    o.pixels.foreach_set(np.clip(a, 0, 1).astype(np.float32).ravel())
    o.filepath_raw, o.file_format = os.path.join(OUT, name + ".png"), "PNG"
    o.save()
    return o


def bleed(a):  # give the see-through spots the color of the grass next to them, or they leave a dark rim
    c, al = lin(a[..., :3]) * a[..., 3:], a[..., 3:].copy()
    out = np.where(al > .5, lin(a[..., :3]), 0)
    done = al[..., 0] > .5
    for r in (1, 2, 4, 8, 16, 32, 64):
        s, t = c.copy(), al.copy()
        for ax in (0, 1):
            s = sum(np.roll(s, k, ax) for k in (-r, 0, r))
            t = sum(np.roll(t, k, ax) for k in (-r, 0, r))
        ok = ~done & (t[..., 0] > .02)
        out[ok] = (s / np.maximum(t, 1e-6))[ok]
        done |= ok
    out[~done] = c.sum((0, 1)) / al.sum()
    return np.dstack([srgb(out), a[..., 3]])


# ---- the picture: 4 clumps from the side, 1 x .5 m, seen a bit from above so they have no straight bottom,
# and 2 mats of flattened grass from above, 1.1 m wide ----
SIDE = [  # (pieces, how many, size), tones
    (["02_c", "02_d", "02_e", "01_tall_a"], 26, (.8, 1.15), ("straw", "straw", "gray", "brown")),
    (["02_b", "02_c", "01_mid_a", "01_mid_b", "01_tall_c"], 34, (.7, 1.1), ("straw", "gray", "olive", "brown")),
    (["01_large_a", "01_mid_c", "02_a", "01_small_a"], 34, (.8, 1.2), ("olive", "gray", "olive", "brown")),
    (["02_e", "01_tall_a", "01_tall_b", "02_a"], 17, (.8, 1.3), ("straw", "gray", "straw", "brown")),
]
atlas = np.zeros((1024, 1024, 4), np.float32)
TILT = math.radians(76)
for i, (kinds, many, size, tones) in enumerate(SIDE):
    for _ in range(many):
        x = max(-.36, min(.36, rnd.gauss(0, .2)))
        plant(rnd.choice(kinds), x, rnd.uniform(-.16, .16), rnd.uniform(*size) * (1 - .9 * abs(x)), rnd.choice(tones))
    # bottom of the picture = 6 cm below the middle of the roots
    up, back = np.array((0, math.cos(TILT), math.sin(TILT))), np.array((0, -math.sin(TILT), math.cos(TILT)))
    a = shoot(1, 512, 256, tuple(up * .19 + back * 3), TILT)
    atlas[(i // 2) * 256:(i // 2) * 256 + 256, (i % 2) * 512:(i % 2) * 512 + 512] = bleed(a)
    clear()
for i, tones in enumerate((("straw", "gray", "gray", "brown"), ("olive", "gray", "brown", "olive"))):
    for _ in range(190):
        t = rnd.uniform(0, 6.283)
        r = .46 * math.sqrt(rnd.random()) * rnd.uniform(.4, 1) * (.8 + .25 * math.sin(3 * t + i) * math.sin(2 * t))
        plant(rnd.choice(["01_large_a", "01_large_b", "01_mid_a", "01_mid_c", "02_c", "02_d", "01_tall_b"]), r * math.cos(t) * 1.1, r * math.sin(t), rnd.uniform(.5, .85), rnd.choice(tones), 1.1)
    a = shoot(1.1, 512, 512, (0, 0, 3), 0)
    a[..., :3] = srgb(np.clip(lin(a[..., :3]) * 2.6, 0, 1))  # packed this tight they shade each other almost black
    atlas[512:, i * 512:i * 512 + 512] = bleed(a)
    clear()
sheet = save("turf", atlas)

# ---- the clumps ----
mat = bpy.data.materials.new("turf")
mat.use_nodes = True
n, l = mat.node_tree.nodes, mat.node_tree.links
p, t = next(x for x in n if x.type == "BSDF_PRINCIPLED"), n.new("ShaderNodeTexImage")
t.image = sheet
l.new(t.outputs[0], p.inputs["Base Color"]); l.new(t.outputs[1], p.inputs["Alpha"])
p.inputs["Roughness"].default_value = 1
KINDS = {  # mats, cards, how far they spread, height of a card, which side pictures
    "turf_mid": (4, 15, .95, (.30, .50), (0, 1, 1, 3)),
    "turf_low": (5, 14, 1.05, (.16, .30), (1, 2, 2, 1)),
    "turf_tall": (3, 13, .8, (.42, .72), (0, 3, 0, 1)),
}
clumps = {}
for name, (mats_, cards, far, tall, faces) in KINDS.items():
    verts, polys, uvs = [], [], []

    def quad(corners, u0, v0, u1, v1):
        k = len(verts)
        verts.extend(corners)
        polys.append((k, k + 1, k + 2, k + 3))
        uvs.extend(((u0, v0), (u1, v0), (u1, v1), (u0, v1)))

    for i in range(mats_):
        x, y, r, h, s = rnd.gauss(0, far * .42), rnd.gauss(0, far * .42), rnd.uniform(0, 6.283), .012 + .009 * i, rnd.uniform(.5, .8)
        c = [(x + s * math.cos(r + k * math.pi / 2), y + s * math.sin(r + k * math.pi / 2), h) for k in range(4)]
        m = i % 2
        quad(c, m * .5 + .002, .502, m * .5 + .498, .998)
    for i in range(cards):
        a, d = i * 2.4 + rnd.uniform(-.4, .4), far * math.sqrt((i + .5) / cards) * rnd.uniform(.75, 1.1)  # spread like seeds in a sunflower
        x, y, yaw = d * math.cos(a), d * math.sin(a), rnd.uniform(0, math.pi)
        h = rnd.uniform(*tall) * (1.1 - .45 * d / far)
        wide, back, f = h * rnd.uniform(1.7, 2.3), h * rnd.gauss(0, .22), faces[i % 4]
        cx, cy, nx, ny = math.cos(yaw) * wide / 2, math.sin(yaw) * wide / 2, -math.sin(yaw) * back, math.cos(yaw) * back
        low = -.10 * h
        u, v = (f % 2) * .5, (f // 2) * .25
        if rnd.random() < .5:
            cx, cy = -cx, -cy
        quad([(x - cx, y - cy, low), (x + cx, y + cy, low), (x + cx + nx, y + cy + ny, low + h), (x - cx + nx, y - cy + ny, low + h)], u + .002, v + .002, u + .498, v + .248)
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], polys)
    layer = me.uv_layers.new(name="uv")
    layer.data.foreach_set("uv", [q for uv in uvs for q in uv])
    me.materials.append(mat)
    # Lit like the ground it grows from. Real card normals turn the shaded ones blue.
    me.normals_split_custom_set([(0, 0, 1)] * len(me.loops))
    o = clumps[name] = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    v = np.array(verts)
    mid = (v.min(0) + v.max(0)) / 2
    print("TURF", name, len(polys) * 2, "tris, size", (v.max(0) - v.min(0)).round(3), "middle x y z", mid.round(3))
# Every card goes out twice, once for each side. Roblox's DoubleSided lights the back from below, that made half of them blue.
bpy.ops.object.select_all(action="DESELECT")
single = {}
for name, o in clumps.items():
    o.select_set(True)
    me = single[name] = o.data
    k, uv = len(me.vertices), [tuple(q.uv) for q in me.uv_layers[0].data]
    two = bpy.data.meshes.new(name + "_two")
    two.from_pydata([tuple(q.co) for q in me.vertices] * 2, [], [tuple(p.vertices) for p in me.polygons] + [tuple(q + k for q in reversed(p.vertices)) for p in me.polygons])
    back = [uv[i] for p in me.polygons for i in reversed(p.loop_indices)]
    two.uv_layers.new(name="uv").data.foreach_set("uv", [q for pair in uv + back for q in pair])
    two.materials.append(mat)
    two.normals_split_custom_set([(0, 0, 1)] * len(two.loops))
    o.data = two
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, "Turf.glb"), export_format="GLB", use_selection=True, export_yup=True)
for name, o in clumps.items():
    o.data = single[name]

# ---- the same clumps rushing past: seen from the side, averaged over the way they move ----
glow, see, mix = n.new("ShaderNodeEmission"), n.new("ShaderNodeBsdfTransparent"), n.new("ShaderNodeMixShader")
l.new(t.outputs[0], glow.inputs[0]); l.new(t.outputs[1], mix.inputs[0]); l.new(see.outputs[0], mix.inputs[1]); l.new(glow.outputs[0], mix.inputs[2])
l.new(mix.outputs[0], next(x for x in n if x.type == "OUTPUT_MATERIAL").inputs[0])
WIDE, TALL, PX = 2.8, .7, 1024  # m
tilt = math.radians(80)
up, back = np.array((0, math.cos(tilt), math.sin(tilt))), np.array((0, -math.sin(tilt), math.cos(tilt)))
for k, (name, o) in enumerate(clumps.items()):
    for q in clumps.values():
        q.hide_render = q is not o
    a = shoot(WIDE, PX, PX // 4, tuple(up * (TALL / 2 - .12) + back * 4), tilt)
    c, al = lin(a[..., :3]) * a[..., 3:], a[..., 3:]
    for i, d in SMEARS.items():
        pad = math.ceil(d / 2 / WIDE * PX)
        both = np.pad(np.dstack([c, al]), ((0, 0), (pad, pad), (0, 0)))
        f = np.fft.fftfreq(both.shape[1], 1 / both.shape[1]) * d / (WIDE * both.shape[1] / PX)
        both = np.clip(np.fft.ifft(np.fft.fft(both, axis=1) * np.sinc(f)[None, :, None], axis=1).real, 0, 1)
        A = both[..., 3:]
        color = np.where(A > .02, both[..., :3] / np.maximum(A, .02), both[..., :3].sum((0, 1)) / A.sum())
        foot = np.clip((np.arange(PX // 4) / (PX // 4) - .02) / .22, 0, 1)[:, None, None]  # melts into the ground
        b = np.dstack([srgb(color), np.clip(A * 1.7, 0, .95) * foot])  # a bit stronger than real, or the grass is gone at speed
        xs = ((np.arange(512) + .5) / 512 * b.shape[1]).astype(int)
        save(f"{name}{i}", b[:, xs])
print("DONE")
