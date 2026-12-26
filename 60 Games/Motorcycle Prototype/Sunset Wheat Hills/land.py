"""The land beside the road, in pieces of 270 m that fit together in any order. For the game.
blender -b --factory-startup -P land.py -- <folder with field.png and verge.png from cards.py> <out folder>
Makes land.glb (hills, the wheat standing on them, the plants beside the road), one color picture per piece,
and field.png and verge.png with ragged ends."""
import math, os, sys
import bpy, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from fields import fields as farmland, noise, smooth, hill

OUT = sys.argv[-1]
LONG, WIDE, PAVED = 270.0, 420.0, 6.3
SEAM = 45.0  # m. Every piece turns into the same shape and color this close to its ends
rng = np.random.default_rng(3)
D = np.concatenate([[0, .3, .7, 1.2, 1.8, 2.5, 3.3, 4.2, 5.3, 6.5], np.arange(8, 60, 4), np.arange(60, 200, 7), np.linspace(200, WIDE - PAVED, 22)])  # m from the asphalt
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
        gold = np.array((.270, .165, .056), np.float32) * (m * (1 + .16 * gust))[..., None]
        green = smooth(.25, .75, noise(x, yy, 70, 53))[..., None] * .38
        gold = gold * (1 - green) + np.array((.13, .115, .038), np.float32) * green
        if farm:
            col, _ = farmland(x.astype(np.float32), yy.astype(np.float32), step)
            k = smooth(26, 52, d + 14 * noise(x, yy, 45, 54))[..., None]
            speck = 1 + .16 * noise(x, yy, 1.1, 58) + .14 * noise(x, yy, 2.6, 59)  # stalks, seen from far
            col = col * speck[..., None]
            lush = np.clip((col[..., 1:2] - .92 * col[..., :1]) * 12, 0, 1)  # the green field: a dusty one, it's harvest time
            col = col * (1 - lush) + (col.mean(-1, keepdims=True) * np.array((1.15, 1.02, .55), np.float32)) * lush
            gold = gold * (1 - k) + col * np.array((1.0, .82, .80), np.float32) * .72 * k
        return gold
    near_end = np.where(y > LONG / 2, y - LONG, y)  # the same numbers on both sides of a seam
    e = smooth(4, SEAM, np.minimum(y, LONG - y))[..., None]
    c = one(near_end + 7000, False) * (1 - e) + one(y + o, True) * e
    bare = .55 + .45 * noise(x * 0, near_end + 7000, 13, 60)  # some stretches show more dirt than others
    gravel = (1 - smooth(.2, .9, d - bare + .35 * noise(x, near_end + 7000, 1.3, 55)))[..., None]
    c = c * (1 - gravel) + np.array((.115, .092, .070), np.float32) * (1 + .35 * noise(x, y, .5, 61) + .2 * noise(x, y, 1.7, 62))[..., None] * gravel
    under = 1 - .68 * (1 - smooth(20, 50, d)) * smooth(1.0, 2.6, d)  # it's darker between the stalks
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


CELLS = 8  # pictures in field.png: 4 rows of 2, each 3.2 x 1.6 m


def lit(v, count, seed):
    """Which way the pictures face the light: tops toward the sun, roots away from it, so the field is dark below. Uneven, like wind-blown."""
    x, y = v[:, :, 0], v[:, :, 1]
    q = .30 * noise(x, y, 9, seed) + .25 * noise(x, y, 28, seed + 1) + np.repeat(rng.normal(0, .12, count), 4).reshape(count, 4)
    n = np.empty((count, 4, 3))
    n[:, :2] = np.array((0, -.65, .76))
    n[:, 2:] = np.array((-.20, .50, .84))
    n[:, 2:, 1] += 1.1 * q[:, 2:]
    n = n.reshape(-1, 3)
    return n / np.linalg.norm(n, axis=1, keepdims=True)


def cell(uv, i, s, t, which):
    uv[:, i, 0] = (which % 2) * .5 + .003 + (s + 1) / 2 * .494
    uv[:, i, 1] = (which // 2) * .25 + .003 + t * .244


def grass(name, kind, side):
    """Upright pictures of wheat, most of them facing you. Dense beside the road, open further up, none past 38 m,
    so you see the farmland. What grows where comes in patches too."""
    d = np.concatenate([rng.uniform(5.6, 19, 5200), 17 + 21 * rng.random(2300) ** 1.5, rng.uniform(34, 78, 2600)])
    y = rng.uniform(0, LONG, len(d))
    far = (d > 34) & (np.arange(len(d)) >= 7500)
    keep = ~far  # loose patches further out looked like hedges
    d, y = d[keep], y[keep]
    count = len(d)
    x = side * (PAVED + d)
    o = 700 * kind + 300 * side
    turn = np.clip(rng.normal(0, .38, count), -.7, .7)  # never sideways, those only look like dark splinters
    w = 3.0 * rng.uniform(.8, 1.2, count) * (1 + .5 * smooth(16, 40, d))
    patch = noise(x, y + o, 24, 64) + .35 * rng.normal(0, 1, count)
    which = np.select([patch < -.38, patch < .22, patch < .52], [2, 0, 1], 3) * 2 + rng.integers(0, 2, count)
    flat = smooth(.35, .6, noise(x, y + o, 11, 65))  # laid down by the wind
    h = 1.6 * rng.uniform(.84, 1.14, count) * (1 + .12 * noise(x + .5 * y, y * .35, 16, 57)) * (1 - .42 * flat) * (1 - .55 * smooth(24, 38, d))  # lower toward its end, so it melts into the farmland
    ax, ay = np.cos(turn) * w / 2, np.sin(turn) * w / 2
    y = np.clip(y, abs(ay), LONG - abs(ay))
    lean = (.05 + .35 * flat) * h
    v, uv = np.empty((count, 4, 3)), np.empty((count, 4, 2))
    for i, (s, t) in enumerate(((-1, 0), (1, 0), (1, 1), (-1, 1))):
        px, py = x + s * ax, y + s * ay
        v[:, i, 0], v[:, i, 1] = px + t * lean, py
        v[:, i, 2] = shape(kind, px, np.clip(py, 0, LONG), side) - .1 + t * h
        cell(uv, i, s, t, which)
    add(name, v.reshape(-1, 3), np.arange(count * 4).reshape(-1, 4), uv.reshape(-1, 2), lit(v, count, 70))


for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
for side, letter in ((1, "R"), (-1, "L")):
    for kind in range(3):
        n = f"{letter}{kind}"
        land(f"land_{n}", kind, side)
        grass(f"near_{n}", kind, side)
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
for side, letter, spots in ((-1, "L", ((-40, 132), (-250, 70), (-330, 200), (-105, 35))), (1, "R", ((70, 190), (250, 60), (330, 200), (125, 90)))):
    for kind in range(3):
        print("SPOT", f"{letter}{kind}", *(f"{x} {y} {float(shape(kind, np.array([float(x)]), np.array([float(y)]), side)[0]):.2f} |" for x, y in spots))

        print("ROADSIDE", f"{letter}{kind}", *(round(float(shape(kind, np.full(28, side * q), np.linspace(0, LONG, 28), side).max()), 2) for q in (7.6, 9.4, 13.8, 18)))

# The plants right beside the road, one mesh per row and side. These are the ones that really move in the wind.
# Each stands on the ground at its own row, so in the ditch they are lower. verge: single plants, crop: wheat.
ROWS = ((.65, "verge", 6, .22), (1.25, "verge", 9, .28), (2.0, "verge", 11, .34), (2.9, "crop", 6, .3), (4.2, "crop", 7, .45))
for side, letter in ((1, "R"), (-1, "L")):
    for r, (d, what, count, spread) in enumerate(ROWS, 1):
        for k in range(2):
            v, uv = np.empty((count, 4, 3)), np.empty((count, 4, 2))
            for c in range(count):
                x, y, a = rng.uniform(-spread, spread), ((c + rng.random()) / count - .5) * 2.0, rng.uniform(-.75, .75)
                if what == "verge":
                    low = r == 1 or (r == 2 and c % 2 == 0) or (r == 3 and c % 4 == 0)
                    q, scale = rng.integers(4, 8) if low else rng.integers(0, 4), rng.uniform(.75, 1.2)
                    w, h = .8 * scale * rng.choice((1, 1.15)), 1.6 * scale
                    u0, u1, v0, v1 = (q % 4) * .25 + .004, (q % 4) * .25 + .246, (q // 4) * .5 + .003, (q // 4) * .5 + .497
                else:
                    q, w, h = rng.choice((0, 1, 2, 3, 4, 6, 7)), rng.uniform(1.7, 2.5), 1.6 * rng.uniform(.82, 1.05)
                    u0, u1, v0, v1 = (q % 2) * .5 + .003, (q % 2) * .5 + .497, (q // 2) * .25 + .003, (q // 2) * .25 + .247
                ax, ay = math.cos(a) * w / 2, math.sin(a) * w / 2
                g = float(shape(0, np.array([side * (PAVED + d + side * x)]), np.array([135.]), side)[0]) if d < 5 else 0
                for i, (p, t) in enumerate(((-1, 0), (1, 0), (1, 1), (-1, 1))):
                    v[c, i] = (x + p * ax + t * .05 * h, y + p * ay, g - .07 + t * h)
                    uv[c, i] = (u0 + (p + 1) / 2 * (u1 - u0), v0 + t * (v1 - v0))
            add(f"{what}_{letter}{r}_{k}", v.reshape(-1, 3), np.arange(count * 4).reshape(-1, 4), uv.reshape(-1, 2), lit(v, count, 80))


def picture(name):
    im = bpy.data.images.load(os.path.join(sys.argv[-2], name + ".png"))
    im.alpha_mode = "STRAIGHT"
    a = np.empty(im.size[0] * im.size[1] * 4, np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(im.size[1], im.size[0], 4)


def keep(name, a):
    o = bpy.data.images.new(name, a.shape[1], a.shape[0], alpha=True)
    o.alpha_mode = "STRAIGHT"
    o.pixels.foreach_set(np.ascontiguousarray(a, np.float32).ravel())
    o.filepath_raw, o.file_format = os.path.join(OUT, name + ".png"), "PNG"
    o.save()


# The pictures get ragged ends and a ragged bottom, stalk by stalk, so you never see where a picture stops.
a = picture("field")
hh, ww = 256, 512
z = np.arange(hh)[:, None] / hh * 1.6
x = np.arange(ww)[None] / ww * 3.2
root = x - .10 * z - .10 * z * z  # about where the stalk in this pixel starts
for i in range(CELLS):
    luck = np.convolve(rng.random(400), (.25, .5, .25), "same")
    stalk = np.interp((root + 1) * 80, np.arange(400), luck)  # one number per 1.2 cm of ground
    edge = np.minimum(root, 2.95 - root) / .55
    on = np.clip((edge - stalk * .9) * 6, 0, 1) * np.clip((z - .02 - .10 * stalk) * 25, 0, 1)
    a[(i // 2) * hh:(i // 2 + 1) * hh, (i % 2) * ww:(i % 2 + 1) * ww, 3] *= on
keep("field", a)
a = picture("verge")
x = (np.arange(1024) % 256 + .5) / 256
a[..., 3] *= np.clip(np.minimum(x, 1 - x) / .07, 0, 1)[None]
a[..., 3] = np.clip(a[..., 3] * 1.3, 0, 1)
keep("verge", a)

bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "land.glb"), export_format="GLB", export_yup=True, export_materials="NONE")
print("DONE")
