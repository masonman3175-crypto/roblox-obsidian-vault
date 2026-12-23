# blender -b --factory-startup -P build_verge.py -- <folder with withered_grass jpgs as wg_diff, wg_ao, wg_nor_gl, wg_rough> <out folder>
# Dry grass ground, its speed smear, a strip of standing grass, and the guardrail mesh.
import bpy, bmesh, sys, math, random, numpy as np

SRC, OUT = sys.argv[sys.argv.index("--") + 1:]
N = 1024
rng = np.random.default_rng(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def load(kind):
    img = bpy.data.images.load(f"{SRC}/wg_{kind}.jpg")
    img.colorspace_settings.name = "Non-Color"
    return np.array(img.pixels[:], np.float32).reshape(2 * N, 2 * N, 4)[..., :3].reshape(N, 2, N, 2, 3).mean((1, 3))


def save(name, a):
    h, w = a.shape[:2]
    if a.shape[2] == 3:
        a = np.dstack([a, np.ones((h, w))])
    o = bpy.data.images.new(name, w, h, alpha=True)
    o.alpha_mode = "CHANNEL_PACKED"
    o.pixels.foreach_set(np.clip(a, 0, 1).astype(np.float32).ravel())
    o.filepath_raw, o.file_format = f"{OUT}/{name}.png", "PNG"
    o.save()


def noise(across, along):  # features in fractions of the tile, seamless
    fy, fx = np.fft.fftfreq(N)[:, None] * N, np.fft.fftfreq(N)[None, :] * N
    n = np.fft.ifft2(np.fft.fft2(rng.standard_normal((N, N))) * np.exp(-((fx * across) ** 2 + (fy * along) ** 2))).real
    return (n - n.mean()) / n.std()


color = load("diff") * load("ao")
print("GRASS average", (color.mean((0, 1)) * 255).round())
color = color / color.mean((0, 1)) * np.array([0.50, 0.42, 0.31])  # dry brown, like the video
save("grass_color", color)
save("grass_normal", load("nor_gl"))
save("grass_rough", load("rough"))
smear = 1 + 0.16 * noise(0.004, 0.3) + 0.10 * noise(0.03, 0.4)
save("grass_blur", smear[..., None] * color.mean((0, 1)))

# ---------- standing grass, 4 x 0.5 m, repeats sideways ----------
W, H = 4.0, 0.5
rnd = random.Random(2)
mats = []
for c in ((0.30, 0.21, 0.11), (0.38, 0.28, 0.16), (0.22, 0.15, 0.08), (0.17, 0.15, 0.07)):
    m = bpy.data.materials.new("g")
    m.use_nodes = True
    p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value = (*c, 1), 1
    mats.append(m)
me = bpy.data.meshes.new("blades")
verts, faces, which = [], [], []
for i in range(5200):
    x0, y0 = rnd.uniform(0, W), rnd.uniform(0, 0.3)
    tall, lean, wide = min(rnd.lognormvariate(-1.75, 0.45), 0.47), rnd.gauss(0, 0.45), rnd.uniform(0.0016, 0.0042)
    kind = rnd.randrange(4)
    for shift in (-W, 0, W):
        x = x0 + shift - W / 2
        if abs(x) > W / 2 + 0.3:
            continue
        base = len(verts)
        for k in range(5):
            t = k / 4
            cx, w = x + lean * tall * t * t, wide * (1 - t * 0.9)
            z = tall * t * (1 - 0.25 * abs(lean) * t)
            verts += [(cx - w, y0, z), (cx + w, y0, z)]
        for k in range(4):
            q = base + 2 * k
            faces.append((q, q + 1, q + 3, q + 2))
            which.append(kind)
me.from_pydata(verts, [], faces)
for m in mats:
    me.materials.append(m)
me.polygons.foreach_set("material_index", which)
ob = bpy.data.objects.new("blades", me)
sc.collection.objects.link(ob)
w = bpy.data.worlds.new("w")
sc.world, w.use_nodes = w, True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value, bg.inputs[1].default_value = (1, 1, 1, 1), 1.0
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
cam.data.type, cam.data.ortho_scale = "ORTHO", W
cam.location, cam.rotation_euler = (0, -5, H / 2), (math.radians(90), 0, 0)
sc.collection.objects.link(cam)
sc.camera = cam
sc.render.engine, sc.cycles.samples = "CYCLES", 32
sc.render.film_transparent, sc.view_settings.view_transform = True, "Standard"
sc.render.resolution_x, sc.render.resolution_y = 2048, 256
sc.render.image_settings.file_format, sc.render.image_settings.color_mode = "PNG", "RGBA"
sc.render.filepath = f"{OUT}/grass_strip.png"
bpy.ops.render.render(write_still=True)
a = np.array(bpy.data.images.load(sc.render.filepath).pixels[:], np.float32).reshape(256, 2048, 4)
al = a[..., 3:]
a[..., :3] = np.where(al > 0.5, a[..., :3], (a[..., :3] * al).sum((0, 1)) / al.sum())
save("grass_strip", a)
bpy.data.objects.remove(ob)

# ---------- guardrail, one 20 m piece, runs along Y ----------
L = 20.0
steel = bpy.data.materials.new("steel")


def solid(name, build):
    bm = bmesh.new()
    build(bm)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    mesh.materials.append(steel)
    o = bpy.data.objects.new(name, mesh)
    sc.collection.objects.link(o)
    print("MESH", name, sum(len(p.vertices) - 2 for p in mesh.polygons), "tris", [round(d, 3) for d in o.dimensions])
    return o


def beam(bm):
    # W shape, front side then back side 4 mm behind it. x = out toward the road, z = up.
    front = [(0.000, 0.44), (0.012, 0.455), (0.072, 0.485), (0.081, 0.505), (0.081, 0.535), (0.072, 0.555), (0.012, 0.58), (0.006, 0.595),
             (0.012, 0.61), (0.072, 0.635), (0.081, 0.655), (0.081, 0.685), (0.072, 0.705), (0.012, 0.735), (0.000, 0.75)]
    ring = front + [(x - 0.004, z) for x, z in reversed(front)]
    a = [bm.verts.new((x, -L / 2, z)) for x, z in ring]
    b = [bm.verts.new((x, L / 2, z)) for x, z in ring]
    for i in range(len(ring)):
        j = (i + 1) % len(ring)
        f = bm.faces.new((a[i], a[j], b[j], b[i]))
        f.smooth = True


def box(bm, x, y, z, sx, sy, sz):
    bmesh.ops.create_cube(bm, size=1, matrix=__import__("mathutils").Matrix.LocRotScale((x, y, z), None, (sx, sy, sz)))


def posts(bm):
    for i in range(10):
        y = -L / 2 + 1 + i * 2
        box(bm, -0.105, y, 0.30, 0.008, 0.10, 0.80)  # C-shaped post
        box(bm, -0.075, y - 0.046, 0.30, 0.06, 0.008, 0.80)
        box(bm, -0.075, y + 0.046, 0.30, 0.06, 0.008, 0.80)
        box(bm, -0.024, y, 0.595, 0.045, 0.12, 0.20)  # spacer
        box(bm, 0.010, y, 0.595, 0.012, 0.03, 0.03)  # bolt


objs = [solid("RailBeam", beam), solid("RailPosts", posts)]
bpy.ops.object.select_all(action="DESELECT")
for o in objs:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=f"{OUT}/Guardrail.glb", export_format="GLB", use_selection=True, export_yup=True)
