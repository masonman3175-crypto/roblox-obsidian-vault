# blender -b <fir_tree_01.blend> -P build_trees.py -- <overcast .hdr> <out folder>
# Renders tree cutouts and one seamless treeline. Firs: Poly Haven fir_tree_01. Bare trees: grown here.
import bpy, sys, math, random, numpy as np
from mathutils import Vector, Quaternion

HDR, OUT = sys.argv[sys.argv.index("--") + 1:]
LINE_W, LINE_H = 70.0, 17.5  # m, one treeline tile. 8 of them make the 560 m loop.
sc = bpy.context.scene
firs = [o for o in bpy.data.objects if o.type == "MESH" and o.name.endswith("LOD1") and o.dimensions.z > 8]
for o in list(bpy.data.objects):
    if o not in firs:
        bpy.data.objects.remove(o)

bark = bpy.data.materials.new("bare")
bark.use_nodes = True
p = next(n for n in bark.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
p.inputs["Base Color"].default_value = (0.045, 0.038, 0.032, 1)
p.inputs["Roughness"].default_value = 1


def bare(seed, height):
    """A leafless tree: every branch is a thin curve that splits a few times."""
    rnd = random.Random(seed)
    cu = bpy.data.curves.new(f"bare{seed}", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", 1, 1

    def grow(at, way, length, radius, depth):
        n = 9 if depth == 0 else 5
        pts = [at.copy()]
        for i in range(n):
            way = (way + Vector([rnd.gauss(0, 0.045 if depth == 0 else 0.10 + 0.04 * depth) for _ in range(3)]) + Vector((0, 0, 0.07))).normalized()
            pts.append(pts[-1] + way * length / n)
        sp = cu.splines.new("POLY")
        sp.points.add(n)
        for i, q in enumerate(pts):
            sp.points[i].co = (*q, 1)
            sp.points[i].radius = max(radius * (1 - 0.8 * i / n), 0.004)
        if depth == 5:
            return
        kids = (17, 8, 6, 5, 3)[depth]
        for k in range(kids):
            t = rnd.uniform(0.28 if depth == 0 else 0.2, 1.0)
            j = min(int(t * n), n - 1)
            spot = pts[j].lerp(pts[j + 1], t * n - j)
            axis = way.cross(Vector([rnd.gauss(0, 1) for _ in range(3)])).normalized()
            turned = Quaternion(axis, math.radians(rnd.uniform(28, 58))) @ way
            reach = length * rnd.uniform(0.28, 0.46) * (1.15 - 0.5 * t if depth == 0 else 1)
            grow(spot, turned, reach, radius * (1 - 0.8 * t) * 0.55 + 0.003, depth + 1)

    grow(Vector((0, 0, -0.2)), Vector((0, 0, 1)), height * 0.86, height * 0.014, 0)
    ob = bpy.data.objects.new(cu.name, cu)
    cu.materials.append(bark)
    sc.collection.objects.link(ob)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob)
    ob = bpy.data.objects.new(f"bare{seed}", me)
    sc.collection.objects.link(ob)
    return ob


bares = [bare(3, 12), bare(11, 13), bare(24, 10)]
for o in firs + bares:
    o.location = (0, 0, 0)
    o.hide_render = True

w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
n = w.node_tree.nodes
env = n.new("ShaderNodeTexEnvironment")
env.image = bpy.data.images.load(HDR)
bg = next(x for x in n if x.type == "BACKGROUND")
w.node_tree.links.new(env.outputs[0], bg.inputs[0])
bg.inputs[1].default_value = 0.8
sc.render.film_transparent = True
sc.view_settings.view_transform = "Standard"
sc.render.engine = "CYCLES"
sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.transparent_max_bounces = 48, False, 24
pr = bpy.context.preferences.addons["cycles"].preferences
for t in ("OPTIX", "CUDA", "HIP"):
    try:
        pr.compute_device_type = t
        pr.get_devices()
        if any(d.type == t for d in pr.devices):
            for d in pr.devices:
                d.use = d.type == t
            sc.cycles.device = "GPU"
            break
    except TypeError:
        pass
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
cam.data.type, cam.data.clip_end = "ORTHO", 500
sc.collection.objects.link(cam)
sc.camera = cam
cam.rotation_euler = (math.radians(90), 0, 0)


def shoot(name, width, height, pw, ph):
    cam.location, cam.data.ortho_scale = (0, -100, height / 2), max(width, height)
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = pw, ph, 100
    sc.render.image_settings.file_format, sc.render.image_settings.color_mode = "PNG", "RGBA"
    sc.render.filepath = f"{OUT}/{name}.png"
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(sc.render.filepath)
    a = np.array(img.pixels[:], np.float32).reshape(ph, pw, 4)
    # Fill the clear pixels with nearby tree color, or the edges get a pale outline in game.
    rgb, al = a[..., :3], a[..., 3:]
    fill = (rgb * al).sum((0, 1)) / al.sum()
    soft, weight = rgb * al, al.copy()
    for _ in range(12):
        soft = sum(np.roll(soft, s, (0, 1)) for s in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))
        weight = sum(np.roll(weight, s, (0, 1)) for s in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))
        big = max(weight.max(), 1)
        soft, weight = soft / big, weight / big
    near = np.where(weight > 1e-5, soft / np.maximum(weight, 1e-5), fill)
    rgb = np.where(al > 0.9, rgb, near)
    grey = rgb.mean(2, keepdims=True)
    a[..., :3] = (grey + (rgb - grey) * 0.5) * 0.8  # winter light: less green, darker
    save(name, a)
    return a


def save(name, a):
    h, wd = a.shape[:2]
    o = bpy.data.images.new(name, wd, h, alpha=True)
    o.alpha_mode = "CHANNEL_PACKED"
    o.pixels.foreach_set(np.clip(a, 0, 1).astype(np.float32).ravel())
    o.filepath_raw, o.file_format = f"{OUT}/{name}.png", "PNG"
    o.save()


for name, o in (("tree_bare1", bares[0]), ("tree_bare2", bares[1]), ("tree_fir", firs[0])):
    o.hide_render = False
    top = max(v.co.z for v in o.data.vertices)
    wide = max(abs(v.co.x) for v in o.data.vertices) * 2
    size = max(top, wide * 2 + 0.2)  # the cutout is size/2 wide and size tall
    shoot(name, size / 2, size, 512, 1024)
    print("SPRITE", name, "height", round(size, 2))
    o.hide_render = True

rnd = random.Random(5)
for i in range(520):
    # 170 trees, then bare bushes that close the gaps between the trunks
    bush = i >= 170
    kind = rnd.choice(bares if bush else firs + firs + bares)
    x, y = rnd.uniform(0, LINE_W), rnd.uniform(0, 45)
    s = rnd.uniform(0.16, 0.42) if bush else rnd.uniform(0.55, 0.9)
    turn = rnd.uniform(0, 6.28)
    for shift in (-1.5, -0.5, 0.5):  # copies past both ends make it seamless
        px = x + shift * LINE_W
        if abs(px) < LINE_W / 2 + 6:
            c = bpy.data.objects.new("t", kind.data)
            c.location, c.scale, c.rotation_euler = (px, y, -0.2), (s, s, s), (0, 0, turn)
            sc.collection.objects.link(c)
a = shoot("treeline", LINE_W, LINE_H, 2048, 512)

# The same treeline smeared sideways, for speed.
pre = a[..., :3] * a[..., 3:]
f = np.fft.fftfreq(2048, LINE_W / 2048)[None, :, None]
k = np.exp(-((f * 5.5) ** 2) * 2)
blur = lambda q: np.fft.ifft(np.fft.fft(q, axis=1) * k, axis=1).real
al = np.clip(blur(a[..., 3:]), 0, 1)
save("treeline_blur", np.dstack([blur(pre) / np.maximum(al, 0.02), al]).reshape(512, 1024, 2, 4).mean(2))
print("SEAM", float(np.abs(a[:, 0] - a[:, -1]).mean()), "vs neighbours", float(np.abs(a[:, 1] - a[:, 2]).mean()))
