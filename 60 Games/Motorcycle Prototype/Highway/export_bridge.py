"""Packs the overpass for Roblox: the bridge from structures.py, plus earth banks shaped like real ones
(rounded top, uneven slope that flattens out at the foot) with one big painted ground picture, so nothing repeats.
Middle = under the bridge, on the median wall. Run here: blender -b --factory-startup -P export_bridge.py -- <output folder> [preview]"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
import kit, layout as L

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT = os.path.abspath(ARGS[0])
os.makedirs(OUT, exist_ok=True)
MAPS, ROADMAPS, GRASS = os.path.join(kit.HERE, "maps"), os.path.join(kit.PROTO, "Road", "maps"), os.path.join(kit.PROTO, "Roadside", "maps")
TOP, CREST, HALF = L.BRIDGE_TOP, L.BRIDGE_WIDTH / 2 + 1.0, 26.0  # HALF: middle to the abutment line
NEAR, FAR, SIDE = (-4.5, 60.0), (60.0, 150.0), 28.0  # m behind the abutment line, m to each side
SPREAD = 2.85  # foot of the bank = this many times its height away from the crest
rng = np.random.default_rng(4)


# ---------- shape ----------
def noise(x, y, size, seed):
    """Smooth random, about -1 to 1."""
    g = np.random.default_rng(seed).normal(0, 0.55, (64, 64))
    u, v = np.asarray(x) / size + 31.7, np.asarray(y) / size + 17.3
    i, j = np.floor(u).astype(int), np.floor(v).astype(int)
    a, b = u - i, v - j
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    p = lambda m, n: g[m % 64, n % 64]
    return (p(i, j) * (1 - a) + p(i + 1, j) * a) * (1 - b) + (p(i, j + 1) * (1 - a) + p(i + 1, j + 1) * a) * b


def cloud(x, y, size, seed):
    return sum(noise(x, y, size / 2 ** k, seed + k) / 2 ** k for k in range(4)) / 1.6


def bank(off, y):
    """Height of the earth. off = m behind the abutment line, y = m to the side of the small road."""
    back = np.maximum(off, 0.4)
    d = np.maximum(np.abs(y) - CREST, 0)
    top = TOP - (TOP + 2.2) * L.smooth(14, 150, back)
    wing = top - d / 1.7 - 0.05  # what the wing walls are cut for
    side = np.where(y > 0, 1, 2)
    wide = SPREAD * np.maximum(top, 0.8) * (1 + 0.20 * noise(back, side * 40, 23, 5) + 0.12 * noise(back, side * 40, 9, 6))
    t = d / wide
    # Soft shoulder, straight middle, long foot. Past the foot it dives under the land.
    fall = np.interp(t, [0, .06, .14, .26, .5, .7, .85, 1, 1.15, 3], [0, .02, .085, .22, .56, .80, .93, 1, 1.05, 1.6])
    base = -0.4
    shape = top - (top - base) * fall
    slope = np.clip(d / 3, 0, 1) * np.clip((back - 3) / 8, 0, 1)
    shape = shape + slope * (0.55 * cloud(back, y, 11, 21) + 0.10 * cloud(back, y, 2.6, 33))
    runs = np.maximum(noise(back, y * 0.12, 2.3, 44), 0) ** 2  # where rain ran down
    shape = shape - slope * 0.32 * runs * np.clip(1.2 - t, 0, 1)
    z = wing + (shape - wing) * L.smooth(2.0, 15.0, back)
    return z - np.maximum(0.4 - off, 0) * 0.4  # in front of the wing walls it rolls off toward the road


def line(lo, hi, fine):
    return np.linspace(lo, hi, int(round((hi - lo) / fine)) + 1)


def bank_mesh(name, span, mat):
    # The small road covers the crest, so that needs no detail. The slopes get small triangles.
    ys = np.concatenate([line(-SIDE, -CREST, 0.62), line(-CREST, CREST, 2.6)[1:-1], line(CREST, SIDE, 0.62)])
    xs = line(*span, 0.75 if span is NEAR else 1.25)
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    Z = bank(X, Y)
    n, m = X.shape
    index = np.arange(n * m).reshape(n, m)
    faces = []
    for i in range(n - 1):
        for j in range(m - 1):
            x1, low = xs[i + 1], min(abs(ys[j]), abs(ys[j + 1]))
            if x1 <= 0.3 and low < CREST + 10.3:
                continue  # the walls and their stone fill are here
            if Z[i:i + 2, j:j + 2].max() < -1.6:
                continue  # deep under the land
            faces.append((index[i, j], index[i + 1, j], index[i + 1, j + 1], index[i, j + 1]))
    uv = np.stack([(X - span[0]) / (span[1] - span[0]), (Y + SIDE) / (2 * SIDE)], -1).reshape(-1, 2)
    ob = kit.mesh(name, np.stack([X, Y, Z], -1).reshape(-1, 3), faces, mat, uv, smooth=True)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.delete_loose()
    bpy.ops.object.mode_set(mode="OBJECT")
    ob.select_set(False)
    return ob


# ---------- its picture ----------
def load(path, color=True):
    im = bpy.data.images.load(path, check_existing=True)
    if not color:
        im.colorspace_settings.name = "Non-Color"
    a = np.empty(len(im.pixels), np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(im.size[1], im.size[0], 4)[..., :3]


def tile(src, X, Y, meters, turn, per_m):
    """The ground scan laid out over X, Y. First shrunk to the detail the big picture can hold."""
    k = max(1, int(src.shape[0] / meters / per_m))
    n = src.shape[0] // k
    small = src[:n * k, :n * k].reshape(n, k, n, k, 3).mean((1, 3))
    c, s = math.cos(turn), math.sin(turn)
    u, v = ((X * c - Y * s) / meters) % 1 * n, ((X * s + Y * c) / meters) % 1 * n
    i, j = u.astype(int) % n, v.astype(int) % n
    a, b = (u % 1)[..., None], (v % 1)[..., None]
    return (small[j, i] * (1 - a) + small[j, (i + 1) % n] * a) * (1 - b) + (small[(j + 1) % n, i] * (1 - a) + small[(j + 1) % n, (i + 1) % n] * a) * b


def save(name, a, color=True):
    im = bpy.data.images.new(name, a.shape[1], a.shape[0])
    if not color:
        im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(np.dstack([np.clip(a, 0, 1), np.ones(a.shape[:2])]).astype(np.float32).ravel())
    im.filepath_raw, im.file_format = os.path.join(OUT, name + ".png"), "PNG"
    im.save()
    return im.filepath_raw


def paint(name, span, size=2048):
    xs = np.linspace(*span, size, dtype=np.float32)
    ys = np.linspace(-SIDE, SIDE, size, dtype=np.float32)
    X, Y = np.meshgrid(xs, ys)
    per = size / max(span[1] - span[0], 2 * SIDE)
    scans = {k: load(p) for k, p in dict(dry=f"{MAPS}/land_dry.png", green=f"{MAPS}/land_green.png", soil=f"{MAPS}/land_soil_patch.png", leaf=f"{MAPS}/land_forest.png").items()}
    # Same tints as the land in the game, so the bank belongs to it
    tint = dict(dry=(171, 179, 152), green=(215, 196, 158), soil=(205, 196, 180), leaf=(225, 218, 192))

    def ground(k, meters, seed):
        """Two layouts of the same scan mixed by patches, so its repeat can't be seen."""
        mix = np.clip(cloud(X, Y, 5, seed) * 2.5 + .5, 0, 1)[..., None]
        return (tile(scans[k], X, Y, meters, .3 + seed, per) * mix + tile(scans[k], X + 3.1, Y + 1.7, meters * 1.37, 1.9 + seed, per) * (1 - mix)) * np.array(tint[k]) / 255

    d = np.maximum(np.abs(Y) - CREST, 0)
    high = np.clip(bank(X, Y) / TOP, 0, 1)
    ragged = cloud(X, Y, 1.4, 71) * .35
    edge = lambda v, soft=.18: np.clip(v / soft + .5, 0, 1)[..., None]
    c = ground("dry", 3.1, 1)
    c = c + (ground("green", 4.3, 2) - c) * edge(cloud(X, Y, 13, 51) + ragged + .25 * (.5 - high)) * .85  # greener where it stays wet, near the foot
    runs = np.maximum(noise(X, Y * .12, 2.3, 44), 0) ** 2
    worn = edge(runs * .9 + cloud(X, Y, 3.2, 81) * .8 + ragged - .62, .3) * np.clip(d / 2, 0, 1)[..., None]
    c = c + (ground("soil", 3.7, 3) - c) * worn * .7  # bare earth where rain ran down
    c = c + (ground("leaf", 3.9, 4) - c) * edge(cloud(X, Y, 7, 91) + ragged - .42, .3) * .6
    crest = edge(1.3 - np.abs(np.abs(Y) - 5.0) + ragged, .8)
    c = c + (ground("soil", 2.6, 5) * 1.1 - c) * crest * .75  # the gravel edge of the small road
    c = c * (1 + .16 * cloud(X, Y, 19, 11) + .13 * cloud(X, Y, 4.5, 12) + .12 * cloud(X, Y, .9, 13))[..., None]  # clumps and old growth
    bump = tile(load(f"{MAPS}/land_green_normal.png", False), X, Y, 4.3, 0, per)
    clump = cloud(X, Y, .9, 13) + .6 * cloud(X, Y, .35, 14)
    gy, gx = np.gradient(clump * .11, (ys[1] - ys[0]), (xs[1] - xs[0]))
    n = np.dstack([(bump[..., 0] * 2 - 1) - gx, (bump[..., 1] * 2 - 1) - gy, np.maximum(bump[..., 2] * 2 - 1, .2)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return save(name, c), save(name + "_normal", n * .5 + .5, False)


# ---------- materials glTF understands ----------
def material(name, color, normal=None, rough=None, factor=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l, p = m.node_tree.nodes, m.node_tree.links, kit.shader(m)
    p.inputs["Roughness"].default_value = factor

    def image(path, data):
        t = n.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(path, check_existing=True)
        t.image.colorspace_settings.name = "Non-Color" if data else "sRGB"
        return t.outputs["Color"]

    l.new(image(color, False), p.inputs["Base Color"])
    if normal:
        k = n.new("ShaderNodeNormalMap")
        l.new(image(normal, True), k.inputs["Color"])
        l.new(k.outputs["Normal"], p.inputs["Normal"])
    if rough:
        s = n.new("ShaderNodeSeparateColor")
        l.new(image(rough, True), s.inputs["Color"])
        l.new(s.outputs["Green"], p.inputs["Roughness"])
    return m


bpy.ops.wm.read_factory_settings(use_empty=True)
struct = lambda n, normal=True: (f"{MAPS}/struct_{n}.png", f"{MAPS}/struct_{n}_normal.png" if normal else None, f"{MAPS}/struct_{n}_rough.png")
M = {
    "wall": material("Wall", *struct("wall")), "concrete": material("Concrete", *struct("concrete")), "barrier": material("Edge", *struct("barrier")),
    "steel": material("Steel", *struct("steel", False)), "paving": material("Paving", *struct("concrete")),
    "asphalt": material("Road", f"{ROADMAPS}/asphalt_color.png", f"{ROADMAPS}/asphalt_normal.png"),
    "rubber": material("Rubber", *struct("steel", False)),
}
import structures
col = kit.collection("bridge")
structures.bridge(M, col)

# Everything of one material becomes one mesh, with the middle under the bridge.
bpy.context.view_layer.update()
groups = {}
for o in list(col.objects):
    me = o.data.copy()
    me.transform(o.matrix_world)
    for v in me.vertices:
        v.co.x -= L.BARRIER_X
        v.co.y -= L.BRIDGE_Y
    if o.name.startswith("BridgeDeck"):  # pillars no thicker than the game's median wall, or they stick into your lane
        for v in me.vertices:
            if abs(v.co.x) < 0.45 and v.co.z < 4.27:
                mid = min((-3.3, 0, 3.3), key=lambda y: abs(y - v.co.y))
                if math.hypot(v.co.x, v.co.y - mid) < 0.43:
                    v.co.x *= 0.7
                    v.co.y = mid + (v.co.y - mid) * 0.7
                    v.co.z -= 0.5 if v.co.z < 2 else 0
    groups.setdefault(me.materials[0].name, []).append(me)
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
keep = []
for name, parts in groups.items():
    obs = [bpy.data.objects.new(name, me) for me in parts]
    for o in obs:
        bpy.context.scene.collection.objects.link(o)
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    if len(obs) > 1:
        bpy.ops.object.join()
    obs[0].name = "Bridge_" + name
    obs[0].select_set(False)
    keep.append(obs[0])

# The small road carries on over the bank
xs = line(-0.3, 128, 2.0)
v = [(x, y, float(bank(np.array(max(x, .4)), np.array(0.0))) + 0.09 - 0.012 * abs(y)) for x in xs for y in (-3.7, 0, 3.7)]
f = [(3 * i + k, 3 * i + 3 + k, 3 * i + 4 + k, 3 * i + 1 + k) for i in range(len(xs) - 1) for k in (0, 1)]
keep.append(kit.mesh("Bank_Road", v, f, M["asphalt"], [(p[0] / 2, p[1] / 2) for p in v], smooth=True))
for name, span in (("Bank_Near", NEAR), ("Bank_Far", FAR)):
    keep.append(bank_mesh(name, span, material(name, *paint(name, span))))

# Bushes and weeds: { kind, off, side, height, size, turn }. In clumps, more of them low down.
plants = []
spots = [(rng.uniform(4, 100), rng.choice((-1, 1)) * (CREST + rng.uniform(1.5, 15) ** 1.0)) for _ in range(26)]
for k in range(190):
    cx, cy = spots[int(len(spots) * rng.random() ** 1.3)]
    x, y = cx + rng.normal(0, 3.2), cy + rng.normal(0, 2.0)
    if not (3.5 < x < 115 and CREST + 0.8 < abs(y) < 24):
        continue
    kind = rng.choice(["bramble_0", "bramble_1", "shrub_0", "shrub_1", "grass_a", "grass_b", "weeds_a", "sapling"], p=[.12, .12, .07, .08, .25, .14, .19, .03])
    plants.append([str(kind), round(x, 2), round(y, 2), round(float(bank(np.array(x), np.array(y))) - .06, 2), round(rng.uniform(.55, 1.25), 2), round(rng.uniform(0, 6.28), 2)])

info = {"plants": plants, "rail": [[round(float(x), 1), round(float(bank(np.array(x), np.array(4.4))), 2)] for x in np.arange(0, 121, 20)]}
bpy.ops.object.select_all(action="DESELECT")
for o in keep:
    p = np.array([v.co for v in o.data.vertices])
    lo, hi = p.min(0), p.max(0)
    mid, size = (lo + hi) / 2, hi - lo
    tris = sum(len(q.vertices) - 2 for q in o.data.polygons)
    assert 0 < tris < 20000, (o.name, tris)
    info[o.name] = {"at": [round(float(q), 4) for q in (mid[0], mid[2], -mid[1])], "size": [round(float(q), 4) for q in (size[0], size[2], size[1])], "tris": tris}
    o.select_set(True)
    print("PACK", o.name, info[o.name])
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "Bridge.glb"), use_selection=True, export_yup=True, export_animations=False, export_image_format="JPEG", export_image_quality=90)
json.dump(info, open(os.path.join(OUT, "bridge.json"), "w"), indent=1)
print("PLANTS", len(plants), "GLB MB", os.path.getsize(os.path.join(OUT, "Bridge.glb")) / 1e6)

if "preview" in ARGS:
    for o in list(keep):
        if o.name.startswith("Bank"):
            o.location.x = HALF
            c = kit.copy(o, (-HALF, 0, 0), math.pi)
    paved = kit.mesh("floor", [(-20.25, -200, 0), (20.25, -200, 0), (20.25, 200, 0), (-20.25, 200, 0)], [(0, 1, 2, 3)], M["asphalt"], [(-10, -100), (10, -100), (10, 100), (-10, 100)])
    kit.mesh("land", [(-400, -400, -.2), (400, -400, -.2), (400, 400, -.2), (-400, 400, -.2)], [(0, 1, 2, 3)], M["paving"], [(0, 0), (90, 0), (90, 90), (0, 90)])
    kit.sky()
    for i, (place, turn, down, fov) in enumerate((((11.6, -45, 1.3), 0, 0, 60), ((18, -14, 1.6), 62, -4, 62), ((30, -75, 22), 5, 14, 55))):
        kit.camera(place, turn, down, fov)
        kit.render(os.path.join(OUT, f"look {i + 1}.png"), 1100, 700, 24)
