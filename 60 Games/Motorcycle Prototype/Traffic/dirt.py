"""Paints road dirt on the car pictures: a thin film low on the doors, more behind the wheels.
Needs numpy, so run it with Blender: blender -b --factory-startup -P dirt.py
Reads exports/Traffic.glb (where every spot of a picture sits on the car) and exports/softer/*.png, and exports/fixed/*.png for what may be painted.
Writes exports/dirty/*.png. See-through there = "don't color this with the paint color" (AlphaMode TintMask).
"""
import bpy, json, os, struct
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SRC, OUT = os.path.join(HERE, "exports/softer"), os.path.join(HERE, "exports/dirty")
DIRT = np.array([83, 78, 69]) / 255
LOW, WHEEL = .22, .45  # how strong: low on the body, right behind a wheel
KINDS = "Compact Coupe Hatchback Minivan Sedan Suv Wagon".split()
os.makedirs(OUT, exist_ok=True)

raw = open(os.path.join(HERE, "exports/Traffic.glb"), "rb").read()
size = struct.unpack("<I", raw[12:16])[0]
doc, blob = json.loads(raw[20:20 + size]), raw[28 + size:]


def data(index):
    a = doc["accessors"][index]
    v = doc["bufferViews"][a["bufferView"]]
    kind = {5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]
    wide = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[a["type"]]
    start = v.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(blob, kind, a["count"] * wide, start).reshape(-1, wide)


def mesh(name):
    node = next(n for n in doc["nodes"] if n.get("name") == name)
    p = doc["meshes"][node["mesh"]]["primitives"][0]
    return data(p["attributes"]["POSITION"]), data(p["attributes"]["TEXCOORD_0"]), data(p["indices"]).reshape(-1, 3)


def noise(points, scale):
    """Smooth random numbers 0..1 in space, so both sides of a seam match."""
    p = points / scale
    base = np.floor(p).astype(np.int64)
    f = p - base
    f = f * f * (3 - 2 * f)
    total = 0
    for corner in range(8):
        step = np.array([corner & 1, corner >> 1 & 1, corner >> 2 & 1])
        c = base + step
        h = np.sin(c[..., 0] * 127.1 + c[..., 1] * 311.7 + c[..., 2] * 74.7) * 43758.5453
        total = total + (h - np.floor(h)) * np.prod(np.where(step, f, 1 - f), axis=-1)
    return total


def fade(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def where(pos, uv, faces, n):
    """For every pixel: the spot on the car it covers."""
    spot, hit = np.zeros((n, n, 3)), np.zeros((n, n), bool)
    for face in faces:
        a, b, c = uv[face] * n - .5
        lo = np.floor(np.minimum(np.minimum(a, b), c)).astype(int) - 1
        hi = np.ceil(np.maximum(np.maximum(a, b), c)).astype(int) + 2
        area = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(area) < 1e-9 or (hi - lo).max() > 2 * n:
            continue
        x, y = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1]))
        v = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / area
        w = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / area
        slack = 1.5 / max(abs(area) ** .5, 1)  # paint a little past the edge, no clean seams
        ok = (v >= -slack) & (w >= -slack) & (v + w <= 1 + slack)
        i, j = y[ok] % n, x[ok] % n
        spot[i, j] = pos[face[0]] + v[ok][:, None] * (pos[face[1]] - pos[face[0]]) + w[ok][:, None] * (pos[face[2]] - pos[face[0]])
        hit[i, j] = True
    return spot, hit


def load(path):
    image = bpy.data.images.load(path)
    image.alpha_mode = "CHANNEL_PACKED"
    n = image.size[0]
    pixels = np.empty(n * n * 4, np.float32)
    image.pixels.foreach_get(pixels)
    return pixels.reshape(n, n, 4)[::-1].copy()  # Blender starts at the bottom


for kind in KINDS:
    pos, uv, faces = mesh(kind + "_Body")
    wheels = mesh(kind + "_Wheels")[0]
    floor, radius = wheels[:, 1].min(), (wheels[:, 1].max() - wheels[:, 1].min()) / 2
    pixels = load(os.path.join(SRC, kind + ".png"))
    n = len(pixels)
    fixed = load(os.path.join(HERE, "exports/fixed", kind + ".png"))
    mask = fixed[..., 3:]  # 0 = grille, chrome, trim: never painted
    pixels[..., :3] = np.where(mask == 0, fixed[..., :3], pixels[..., :3])  # the softer pictures lost those colors
    spot, hit = where(pos, uv, faces, n)
    high = spot[..., 1] - floor
    rough = .55 * noise(spot, .16) + .3 * noise(spot, .05) + .15 * noise(spot, .018)
    amount = LOW * (1 - fade(high + (rough - .5) * .3, .25, .62))
    for z in (wheels[:, 2].min() + radius, wheels[:, 2].max() - radius):
        back = z - spot[..., 2] - radius  # m behind the wheel. In the file the car drives toward +z
        spray = fade(back, -.12, .0) * (1 - fade(back + (rough - .5) * .3, .08, .62)) * (1 - fade(high + back * .35 + (rough - .5) * .35, .3, .8))
        amount = np.maximum(amount, WHEEL * spray)
    amount *= (.55 + .9 * rough) * hit
    amount = np.clip(amount, 0, .7)[..., None]
    pixels[..., :3] = pixels[..., :3] * (1 - amount) + DIRT * amount
    pixels[..., 3:] = mask * (1 - amount)
    assert (pixels[..., 3:][mask == 0] == 0).all()
    new = bpy.data.images.new(kind, n, n, alpha=True)
    new.alpha_mode = "CHANNEL_PACKED"  # or the color under see-through spots is lost
    new.pixels.foreach_set(pixels[::-1].astype(np.float32).ravel())
    new.filepath_raw, new.file_format = os.path.join(OUT, kind + ".png"), "PNG"
    new.save()
    print("DIRT", kind, "wheel radius %.2f" % radius, "covered %.2f" % hit.mean(), "dirty %.2f" % (amount > .05).mean(), "most %.2f" % amount.max(), "uv", uv.min(0), uv.max(0))
