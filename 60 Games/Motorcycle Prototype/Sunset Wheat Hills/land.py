"""The land beside the road, in pieces of 270 m that fit together in any order. For the game.
blender -b --factory-startup -P land.py -- <grass.png from cards.py> <out folder>
Makes land.glb (hills and the grass standing on them) and one color picture per piece,
grass.png with ragged ends."""
import math, os, sys
import bpy, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from fields import fields as farmland, noise, smooth, hill

OUT = sys.argv[-1]
LONG, WIDE, PAVED = 270.0, 420.0, 6.3
SEAM = 45.0  # m. Every piece turns into the same shape and color this close to its ends
rng = np.random.default_rng(3)
D = np.concatenate([[0, .7, 1.6, 3, 5], np.arange(8, 60, 4), np.arange(60, 200, 7), np.linspace(200, WIDE - PAVED, 22)])  # m from the asphalt
# Where that is in the picture. Finer close to the road, and never at the very edge: there the other side shines through.
U = .015 + .97 * (D / D[-1]) ** .6


def shared(x, side):
    """The cross section all pieces have at their ends."""
    d = np.abs(x) - PAVED
    if side > 0:
        return 3.2 * smooth(12, 70, d) + 7.5 * smooth(50, 330, d)
    return 1.1 * smooth(12, 60, d) - 1.6 * smooth(50, 170, d) + 6.0 * smooth(190, 400, d)


def shape(kind, x, y, side):
    d = np.abs(x) - PAVED
    o = 1000 * kind + (500 if side > 0 else 0)
    wx, wy = x + 30 * noise(x, y + o, 160, 1), y + 30 * noise(x, y + o, 160, 2)
    z = shared(x, side) + (1.0 * noise(wx, wy + o, 45, 4) + 3.0 * noise(wx, wy + o, 120, 3)) * smooth(18, 120, d)
    away = smooth(8, 48, d)  # hills never reach the road, the grass that moves stands on flat ground
    if side > 0:
        z = z + away * [lambda: hill(wx, wy, 215, 135, 25, 150, 120, .1),
                 lambda: hill(wx, wy, 120, 95, 9, 62, 60, .2) + hill(wx, wy, 300, 170, 17, 120, 90, -.2),
                 lambda: hill(wx, wy, 330, 140, 13, 90, 130, 0) - 3.0 * np.exp(-((d - 120) / 60) ** 2)][kind]()
    else:
        z = z + away * [lambda: hill(wx, wy, -330, 140, 9, 110, 130, 0),
                 lambda: hill(wx, wy, -190, 165, 6.5, 80, 65, .3) + hill(wx, wy, -370, 90, 12, 90, 90, 0),
                 lambda: hill(wx, wy, -300, 120, 15, 130, 110, -.2)][kind]()
    end = smooth(0, SEAM, np.minimum(y, LONG - y))
    z = shared(x, side) * (1 - end) + z * end
    ditch = -.16 * np.sin(np.pi * np.clip((d - .3) / 5, 0, 1)) ** 2
    edge = smooth(385, 413, d)  # the last bit always ends a little above eye height, so there is no gap to the sky
    return -.04 + ditch + z * (1 - edge) + np.maximum(z, 4.5) * edge


def paint(kind, x, y, side, step):
    """Linear color. Gold grass near the road, farm fields and harvest lines further out."""
    o = 1000 * kind + (500 if side > 0 else 0)
    d = np.abs(x) - PAVED

    def one(yy, farm):
        m = 1 + .20 * noise(x, yy, 38, 50) + .17 * noise(x, yy, 11, 51) + .13 * noise(x, yy, 3.2, 52)
        gust = noise(x + .5 * yy, yy * .35, 16, 57)  # wind lying the grass down in long bands
        gold = np.array((.335, .190, .050), np.float32) * (m * (1 + .16 * gust))[..., None]
        green = smooth(.25, .75, noise(x, yy, 70, 53))[..., None] * .38
        gold = gold * (1 - green) + np.array((.13, .115, .038), np.float32) * green
        if farm:
            col, _ = farmland(x.astype(np.float32), yy.astype(np.float32), step)
            k = smooth(105, 165, d + 26 * noise(x, yy, 60, 54))[..., None]
            gold = gold * (1 - k) + col * np.array((1.0, .86, .72), np.float32) * .85 * k
        return gold
    near_end = np.where(y > LONG / 2, y - LONG, y)  # the same numbers on both sides of a seam
    e = smooth(4, SEAM, np.minimum(y, LONG - y))[..., None]
    c = one(near_end + 7000, False) * (1 - e) + one(y + o, True) * e
    gravel = (1 - smooth(.3, 1.0, d + .25 * noise(x, near_end + 7000, 1.3, 55)))[..., None]
    c = c * (1 - gravel) + np.array((.13, .10, .072), np.float32) * gravel
    under = 1 - .45 * (1 - smooth(60, 120, d)) * smooth(.8, 2.5, d)  # it's darker between the stalks
    return np.clip(c * under[..., None], 0, 1)


def add(name, v, f, uv, normals=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(v.tolist(), [], f.tolist())
    layer = me.uv_layers.new(name="UVMap")
    loop = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", loop)
    layer.data.foreach_set("uv", uv[loop].astype(np.float32).ravel())
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    if normals is not None:
        me.normals_split_custom_set_from_vertices(normals.tolist())
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    lo, hi = v.min(0), v.max(0)
    mid, size = (lo + hi) / 2, hi - lo
    # Blender x, y, z -> Roblox x, z, -y. The middle, because Roblox puts a mesh by its middle.
    print("MESH", name, sum(len(p) - 2 for p in f.tolist()), "offset", *(round(float(q), 4) for q in (mid[0], mid[2], -mid[1])), "size", *(round(float(q), 3) for q in (size[0], size[2], size[1])))


def quads(w, h):
    i = (np.arange(h - 1)[:, None] * w + np.arange(w - 1)).ravel()
    return np.stack([i, i + 1, i + w + 1, i + w], -1)


def land(name, kind, side):
    d = D
    y = np.linspace(0, LONG, 91)
    X, Y = np.meshgrid(side * (PAVED + d), y)
    v = np.stack([X, Y, shape(kind, X, Y, side)], -1).reshape(-1, 3)
    f = quads(len(d), len(y))
    f = f if side > 0 else f[:, ::-1]
    uv = np.stack([np.tile(U, (len(y), 1)), Y / LONG], -1).reshape(-1, 2)
    add(name, v, f, uv)


def grass(name, kind, side, d0, d1, count, wide, tall, thin):
    """Upright pictures of grass, most of them facing you. thin: how much fewer there are further out."""
    u = rng.random(count)
    d = d0 + (d1 - d0) * u ** thin
    y = rng.uniform(0, LONG, count)
    x = side * (PAVED + d)
    turn = np.clip(rng.normal(0, .38, count), -.7, .7)  # never sideways, those only look like dark splinters
    w = wide * rng.uniform(.8, 1.2, count)
    gust = noise(x + .5 * y, y * .35, 16, 57)
    h = tall * rng.uniform(.82, 1.18, count) * (1 + .16 * gust)
    ax, ay = np.cos(turn) * w / 2, np.sin(turn) * w / 2
    y = np.clip(y, abs(ay), LONG - abs(ay))
    lean = .16 * h
    v, uv = np.empty((count, 4, 3)), np.empty((count, 4, 2))
    rowy = rng.random(count) < .5  # which of the two rows in the picture
    for i, (s, t) in enumerate(((-1, 0), (1, 0), (1, 1), (-1, 1))):
        px, py = x + s * ax, y + s * ay
        v[:, i, 0], v[:, i, 1] = px + t * lean, py
        v[:, i, 2] = shape(kind, px, np.clip(py, 0, LONG), side) - .06 + t * h
        uv[:, i, 0] = .002 + (s + 1) / 2 * .996
        uv[:, i, 1] = np.where(rowy, .5, 0) + .004 + t * .488
    f = np.arange(count * 4).reshape(-1, 4)
    n = np.tile(np.array((-.25, .55, .80)), (count * 4, 1))  # all lit the same, like a soft field, not like boards
    add(name, v.reshape(-1, 3), f, uv.reshape(-1, 2), n / np.linalg.norm(n[0]))


for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
for side, letter in ((1, "R"), (-1, "L")):
    for kind in range(3):
        n = f"{letter}{kind}"
        land(f"land_{n}", kind, side)
        grass(f"near_{n}", kind, side, 6.6, 34, 6200, 3.2, 1.45, 1.25)
        grass(f"mid_{n}", kind, side, 32, 105, 4600, 5.6, 1.5, 1.3)
        px = 1024
        dd = PAVED + np.interp((np.arange(px) + .5) / px, U, D)
        X, Y = np.meshgrid(side * dd, (np.arange(px) + .5) / px * LONG)
        c = paint(kind, X, Y, side, .35)
        c = np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055)
        buf = np.ones((px, px, 4), np.float32)
        buf[..., :3] = c
        im = bpy.data.images.new(n, px, px)
        im.pixels.foreach_set(buf.ravel())
        im.filepath_raw, im.file_format = os.path.join(OUT, f"land_{n}.png"), "PNG"
        im.save()

# How high the ground is where the game puts trees: { x, meters into the piece }
for side, letter, spots in ((-1, "L", ((-46, 150), (-250, 70), (-330, 200))), (1, "R", ((70, 190), (250, 60), (330, 200)))):
    for kind in range(3):
        print("SPOT", f"{letter}{kind}", *(f"{x} {y} {float(shape(kind, np.array([float(x)]), np.array([float(y)]), side)[0]):.2f} |" for x, y in spots))

        print("ROADSIDE", f"{letter}{kind}", *(round(float(shape(kind, np.full(28, side * q), np.linspace(0, LONG, 28), side).max()), 2) for q in (7.6, 9.4, 13.8, 18)))

# One clump for right beside the road. These are the ones that really move in the wind.
for i in range(3):
    count = 14
    v, uv = np.empty((count, 4, 3)), np.empty((count, 4, 2))
    for c in range(count):
        a, w, h = rng.uniform(-.6, .6), rng.uniform(1.9, 2.9), rng.uniform(1.1, 1.5)
        x, y = rng.uniform(-1.0, 1.0), rng.uniform(-1.1, 1.1)
        ax, ay, r = math.cos(a) * w / 2, math.sin(a) * w / 2, .5 * (c % 2)
        for k, (p, t) in enumerate(((-1, 0), (1, 0), (1, 1), (-1, 1))):
            v[c, k] = (x + p * ax + t * .16 * h, y + p * ay, -.06 + t * h)
            uv[c, k] = (.002 + (p + 1) / 2 * .996, r + .004 + t * .488)
    n = np.tile(np.array((-.25, .55, .80)), (count * 4, 1))
    add(f"clump_{i}", v.reshape(-1, 3), np.arange(count * 4).reshape(-1, 4), uv.reshape(-1, 2), n / np.linalg.norm(n[0]))

# The grass picture gets ragged ends and a ragged bottom, blade by blade, so you never see where a picture stops.
im = bpy.data.images.load(sys.argv[-2])
im.alpha_mode = "STRAIGHT"
px = im.size[0]
a = np.empty(px * px * 4, np.float32)
im.pixels.foreach_get(a)
a = a.reshape(px, px, 4)
half = px // 2
z = np.arange(half)[:, None] / half * 1.6
x = np.arange(px)[None] / px * 3.2
root = x - .25 * z - .22 * z * z  # about where the blade in this pixel starts
for row in range(2):
    luck = np.convolve(rng.random(400), (.25, .5, .25), "same")
    blade = np.interp((root + 1) * 80, np.arange(400), luck)  # one number per 1.2 cm of ground
    side = np.minimum(root, 2.45 - root) / .55
    keep = np.clip((side - blade * .9) * 6, 0, 1) * np.clip((z - .02 - .16 * blade) * 25, 0, 1)
    a[row * half:(row + 1) * half, :, 3] *= keep
for name, n, data in (("grass", px, a),):
    o = bpy.data.images.new(name, n, n, alpha=True)
    o.alpha_mode = "STRAIGHT"
    o.pixels.foreach_set(data.ravel())
    o.filepath_raw, o.file_format = os.path.join(OUT, name + ".png"), "PNG"
    o.save()

bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "land.glb"), export_format="GLB", export_yup=True, export_materials="NONE")
print("DONE")
