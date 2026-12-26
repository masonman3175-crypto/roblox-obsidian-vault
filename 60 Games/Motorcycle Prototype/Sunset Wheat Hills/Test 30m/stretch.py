"""The 30 m test: wheat as real models, the crumbled road edge, weeds, stones and the surface of the field.
blender -b --factory-startup -P stretch.py -- <out folder> [look]
Makes stretch.glb, maps/wheat.png (colors of all plants), maps/crop.png (the field from above) and prints where each mesh goes.
look: also draws a few pictures, small and on the slow cores."""
import math, os, sys
import bpy, numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common import LONG, PAVED, edge, ground, wave

args = sys.argv[sys.argv.index("--") + 1:]
OUT, MAPS = args[0], os.path.join(HERE, "maps")
rng = np.random.default_rng(21)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# ---- one small picture with the colors of every plant. 16 columns = 16 plants that differ a bit.
# Bottom half: stem and leaves, from the root up. Top half: the grain head with its beard.
N, COLS = 512, 16
GREEN = (13, 14)  # columns for weeds
lin = lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
srgb = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-6) ** (1 / 2.4) - .055)


def palette():
    q = np.random.default_rng(3)
    a = np.zeros((N, N, 3))
    half, wide = N // 2, N // COLS
    t = (np.arange(half) + .5) / half
    ramp = lambda stops: np.stack([np.interp(t, [s[0] for s in stops], [s[1][i] for s in stops]) for i in range(3)], -1)
    # Dark at the root: there the plants stand in each other's shade.
    stem = lin(ramp([(0, (92, 70, 43)), (.25, (132, 100, 58)), (.55, (180, 141, 80)), (.8, (208, 168, 98)), (1, (218, 180, 108))]) / 255)
    head = lin(ramp([(0, (192, 150, 84)), (.2, (218, 176, 104)), (.55, (232, 194, 122)), (.62, (236, 203, 138)), (1, (244, 218, 164))]) / 255)
    weed = lin(ramp([(0, (84, 72, 44)), (.4, (122, 112, 62)), (.8, (150, 138, 80)), (1, (172, 154, 94))]) / 255)
    for c in range(COLS):
        x = slice(c * wide, (c + 1) * wide)
        tint = q.normal(1, .10) * (1 + q.normal(0, .035, 3))
        lo = weed if c in GREEN else stem
        fibre = 1 + .09 * q.standard_normal((1, wide, 1)) + .05 * q.standard_normal((half, wide, 1))
        a[:half, x] = lo[:, None] * tint * fibre
        u, v = np.meshgrid((np.arange(wide) + .5) / wide, t)
        row = v / .55 * 9  # nine rows of grain, left and right in turn, lighter in the middle of each
        grain = np.zeros_like(u)
        for s in (0, 1):
            du, dv = (u - (.28 + .44 * s)) / .30, ((row + .5 * s) % 1 - .5) / .52
            grain = np.maximum(grain, np.clip(1 - du ** 2 - dv ** 2, 0, 1))
        grain = np.where(v < .55, .52 + .62 * grain ** .6, 1.0)
        a[half:, x] = head[:, None] * tint * grain[..., None]
    return np.clip(srgb(np.clip(a, 0, 1)), 0, 1)


def picture(name, rgb):
    h, w = rgb.shape[:2]
    im = bpy.data.images.new(name, w, h)
    b = np.ones((h, w, 4), np.float32)
    b[..., :3] = rgb
    im.pixels.foreach_set(b.ravel())
    im.filepath_raw, im.file_format = os.path.join(MAPS, name + ".png"), "PNG"
    im.save()


picture("wheat", palette())


class Build:
    """Collects triangles for one mesh."""
    def __init__(self):
        self.v, self.f, self.uv, self.n = [], [], [], []

    def add(self, pts, uvs, faces, normals):
        k = len(self.v)
        self.v += [tuple(map(float, p)) for p in pts]
        self.uv += [tuple(map(float, q)) for q in uvs]
        self.n += [tuple(map(float, q)) for q in normals]
        self.f += [tuple(k + i for i in q) for q in faces]

    def make(self, name, note="", move=(0, 0, 0)):
        me = bpy.data.meshes.new(name)
        v = np.array(self.v) - np.array(move)
        me.from_pydata(v.tolist(), [], self.f)
        idx = np.empty(len(me.loops), np.int32)
        me.loops.foreach_get("vertex_index", idx)
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array(self.uv, np.float32)[idx].ravel())
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
        n = np.array(self.n)
        me.normals_split_custom_set_from_vertices((n / np.linalg.norm(n, axis=1, keepdims=True)).tolist())
        o = bpy.data.objects.new(name, me)
        sc.collection.objects.link(o)
        lo, hi = v.min(0), v.max(0)
        mid, size = (lo + hi) / 2, hi - lo
        tris = sum(len(p) - 2 for p in self.f)
        assert tris < 20000 and (np.abs(n).sum(1) > 0).all(), (name, tris)
        print("MESH", name, tris, "offset", *(round(float(q), 4) for q in (mid[0], mid[2], -mid[1])), "size", *(round(float(q), 4) for q in (size[0], size[2], size[1])), note)
        return o


def st(a, b, x):
    t = min(max((x - a) / (b - a), 0), 1)
    return t * t * (3 - 2 * t)


SUNNY = np.array((-.10, .30, .95))  # plants are lit mostly from above, or every stem gets one black side


def stalk(b, x, y, z, h, detail, wild=0.0, lean_to=None):
    """One wheat plant. detail 3 = 17 triangles, 2 = 8, 1 = 4 (only the top half), 0 = 2 (only the tip)."""
    col = int(rng.integers(0, 13)) if wild == 0 else GREEN[int(rng.integers(0, 2))]
    u = lambda s: (col + .12 + .76 * s) / COLS
    a = (.6 if lean_to is None else lean_to) + rng.normal(0, .95)  # neighbors lean about the same way: the wind did that
    kind = rng.random()
    lean = math.radians(rng.uniform(1, 5) if kind < .65 else rng.uniform(4, 9) if kind < .87 else rng.uniform(5, 10) if kind < .98 else rng.uniform(18, 32))
    droop = math.radians(rng.uniform(6, 20) if kind < .80 else rng.uniform(28, 55))
    to = np.array((math.cos(a), math.sin(a), 0))
    root = np.array((x, y, z - .02))
    side = np.array((-to[1], to[0], 0))
    # straight for the lower half, most of the bend is higher up
    at = lambda t: root + np.array((0, 0, h * t)) + to * h * math.tan(lean) * (.45 * t + .55 * t ** 3)
    w = rng.uniform(.0055, .0080) / 2
    top, before = at(1.0), at(.93)
    way = (top - before) / np.linalg.norm(top - before)
    way = way * math.cos(droop) + to * math.sin(droop)
    way /= np.linalg.norm(way)
    long, fat = rng.uniform(.095, .135), rng.uniform(.021, .029) / 2
    s2 = np.cross(way, side)
    s2 /= np.linalg.norm(s2)
    out = lambda d: SUNNY * .8 + d * .75
    turn = rng.uniform(0, 6.283)
    ring = lambda k, n: math.cos(turn + k * 6.283 / n) * side + math.sin(turn + k * 6.283 / n) * to
    if detail == 3:
        pts, uvs, nor = [], [], []
        for t, ww in ((0, w * 1.15), (.62, w), ):
            for k in range(3):
                pts.append(at(t) + ring(k, 3) * ww)
                uvs.append((u(k / 2), t * .5 * .98))
                nor.append(out(ring(k, 3)))
        pts.append(top)
        uvs.append((u(.5), .49))
        nor.append(out(to * 0))
        b.add(pts, uvs, [(k, (k + 1) % 3, 3 + (k + 1) % 3) for k in range(3)] + [(3 + k, 3 + (k + 1) % 3, 6) for k in range(3)], nor)
        for _ in range(1):  # a leaf: up, then hanging over
            t, r = rng.uniform(.12, .62), rng.uniform(0, 6.283)
            o = np.array((math.cos(r), math.sin(r), 0))
            c = np.array((-o[1], o[0], 0))
            ln, wd = rng.uniform(.18, .34), rng.uniform(.009, .018) / 2
            p, q = at(t), at(t) + o * ln * .55 + np.array((0, 0, ln * rng.uniform(.15, .55)))
            e = q + o * ln * .5 - np.array((0, 0, ln * rng.uniform(.05, .6)))
            v = t * .5
            b.add([p, q + c * wd, q - c * wd, e], [(u(.5), v), (u(.9), v + .06), (u(.1), v + .06), (u(.5), v + .02)], [(0, 1, 2), (1, 3, 2)], [out(o * .3)] * 4)
    elif detail == 2:
        for d in (side, to):
            b.add([at(.12) - d * w, at(.12) + d * w, top], [(u(.1), .06), (u(.9), .06), (u(.5), .49)], [(0, 1, 2)], [out(d * 0)] * 3)
            # one more bit keeps it from looking like a needle: a leaf
        r = rng.uniform(0, 6.283)
        o = np.array((math.cos(r), math.sin(r), 0))
        c = np.array((-o[1], o[0], 0)) * .007
        p = at(rng.uniform(.35, .65))
        b.add([p - c, p + c, p + o * .24 + np.array((0, 0, .06))], [(u(.1), .25), (u(.9), .25), (u(.5), .34)], [(0, 1, 2)], [out(o * .3)] * 3)
    elif detail == 1:
        d = side
        b.add([at(.45) - d * w * 1.2, at(.45) + d * w * 1.2, top], [(u(.1), .22), (u(.9), .22), (u(.5), .49)], [(0, 1, 2)], [out(d * 0)] * 3)
    grow = 1.0 if detail == 3 else 1.12 if detail == 2 else 1.35 if detail == 1 else 1.7  # the few far ones stand for more
    long, fat = long * grow, fat * grow
    p0, p1, p2 = top - way * .004, top + way * long * .42, top + way * long
    V0, V1, V2 = .505, .60, .765
    if detail >= 2:
        n = 4 if detail == 3 else 2
        if n == 4:
            r = [side, s2 * .8, -side, -s2 * .8]
            b.add([p0] + [p1 + q * fat for q in r] + [p2], [(u(.5), V0)] + [(u(k), V1) for k in (0, .5, 1, .5)] + [(u(.5), V2)],
                  [(0, 1 + (k + 1) % 4, 1 + k) for k in range(4)] + [(5, 1 + k, 1 + (k + 1) % 4) for k in range(4)], [out(way * 0)] + [out(q) for q in r] + [out(way)])
        else:
            for d in (side, s2):
                b.add([p0, p1 + d * fat, p2 + way * .05, p1 - d * fat], [(u(.5), V0), (u(1), V1), (u(.5), .86), (u(0), V1)], [(0, 1, 2), (0, 2, 3)][:2 if d is side else 1], [out(d * 0)] * 4)
        if detail == 3:
            for g in (-1, 0, 1):  # the beard: three long thin bristles that fan out
                ln, d = rng.uniform(.07, .12), side * g + s2 * rng.normal(0, .5)
                m = p1 + way * long * (.35 if g == 0 else .1)
                b.add([m - s2 * .0022 + side * g * fat * .5, m + s2 * .0022 + side * g * fat * .5, p2 + way * ln + d * .028], [(u(.2), .80), (u(.8), .80), (u(.5), .99)], [(0, 1, 2)], [out(d * 0)] * 3)
    else:
        d = side
        faces = [(0, 1, 2), (0, 2, 3)]
        b.add([p0, p1 + d * fat, p2 + way * .05 * grow, p1 - d * fat], [(u(.5), V0), (u(1), V1), (u(.5), .86), (u(0), V1)], faces, [out(d * 0)] * 4)
        if detail == 1:
            b.add([p0, p1 + s2 * fat, p2], [(u(.5), V0), (u(1), V1), (u(.5), V2)], [(0, 1, 2)], [out(d * 0)] * 3)


def blade(b, x, y, z, h, wide=.006, col=None, bow=.5):
    """Wild grass: one bent blade, 3 triangles."""
    c = col if col is not None else int(rng.choice((13, 14, 2, 5, 7, 9)))
    u = lambda s: (c + .15 + .7 * s) / COLS
    a = rng.uniform(0, 6.283)
    to = np.array((math.cos(a), math.sin(a), 0))
    s = np.array((-to[1], to[0], 0)) * wide
    r = np.array((x, y, z - .01))
    q = r + to * h * bow * .25 + np.array((0, 0, h * .62))
    e = r + to * h * bow + np.array((0, 0, h * rng.uniform(.8, 1)))
    b.add([r - s, r + s, q + s * .7, q - s * .7, e], [(u(0), .02), (u(1), .02), (u(1), .26), (u(0), .26), (u(.5), .46)], [(0, 1, 2), (0, 2, 3), (3, 2, 4)], [SUNNY + to * .3] * 5)


def height(x, y):
    """How tall the crop is here: slow waves, so no two places look the same."""
    return 1.17 + .07 * wave(y, 50, 5) + .05 * math.sin(x * 1.9 + 2.1 * wave(y, 51, 4))


# ---- the wheat right beside you. Pieces of 2.5 x 1 m that sway. Same pieces left and right (turned around).
# In a piece, x = 0 is the side toward the road. Each stands on the ground at its own place, so the heights are in there.
FRONT, DEEP, EVERY = 1.5, 1.0, 2.5
slope = lambda d: float(np.interp(d, (1.5, 2.2, 2.5), (-.09, -.03, -.016)))
for k in range(6):
    b = Build()
    spots = [(i, j) for i in range(9) for j in range(22)]
    rng.shuffle(spots)
    for i, j in spots[:190]:
        x, y = (i + rng.uniform(.02, .98)) / 9 * DEEP, ((j + rng.uniform(0, 1)) / 22 - .5) * EVERY
        x += .10 * math.sin(y * 2.5133 * 2 + k) * (1 - x)  # the front isn't a straight line
        h = rng.normal(1.17, .065) * (1 if rng.random() > .06 else 1.14)
        if x < .22:
            h *= rng.uniform(.80, 1)
        stalk(b, x, y, slope(FRONT + x), min(h, 1.48), 3)
    b.make(f"front_{k}")

# ---- behind it, 10 m at a time: simpler plants, then only tops that stick out of the field
top = lambda d, y, side: float(ground(d, y, side)) + crop_height(d, y, side)


def crop_height(d, y, side):
    up = .90 + .10 * st(2.3, 3.4, d)
    h = .90 + .055 * wave(y, 55 + side, 14) * math.cos(d * 1.7) + .05 * math.sin(d * 2.3 + 3 * wave(y, 57 + side, 5)) + .05 * wave(y + d * .6, 58, 8)
    for c in (14.0, 16.0, 34.0, 36.0):  # tractor tracks, seen from the side of the field
        h -= .22 * math.exp(-((d - c - .3 * math.sin(y * .2094)) / .30) ** 2)
    return h * up


for side, letter in ((1, "R"), (-1, "L")):
    for part in range(3):
        b = Build()
        y0 = part * 10
        for lo, hi, per, detail in ((2.4, 5, 22, 2), (5, 15, 5, 1), (15, 40, .5, 0)):
            count = round((hi - lo) * 10 * per)
            for i in range(count):
                d, y = rng.uniform(lo, hi), y0 + (i + rng.random()) / count * 10
                if detail == 2:
                    stalk(b, side * (PAVED + d), y, float(ground(d, y, side)), height(d, y) * rng.uniform(.92, 1.1), 2)
                else:
                    t = top(d, y, side)
                    h = rng.uniform(.95, 1.28)
                    stalk(b, side * (PAVED + d), y, t + rng.uniform(.10, .30) - h, h, detail)
        b.make(f"back_{letter}{part}", f"at {y0}")

    # ---- the field itself: an uneven surface at the height of the heads, so you never look through to the dirt
    for part in range(3):
        b = Build()
        ds = np.array([2.3, 2.5, 2.8, 3.2, 3.8, 4.6, 5.6, 6.8, 8.2, 10, 12, 13.6, 14, 14.4, 15, 15.6, 16, 16.4, 18, 20, 24, 28, 32, 34, 36, 40])
        ys = np.linspace(part * 10, part * 10 + 10, 17)
        P = np.array([[(side * (PAVED + d), y, top(d, y, side) - (.35 * st(36, 40, d))) for d in ds] for y in ys])
        run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[8], axis=0), axis=1))])  # how far along the surface: no stretching on the steep front
        gy, gx = np.gradient(P, axis=0), np.gradient(P, axis=1)
        n = np.cross(gx, gy) * side
        n /= np.linalg.norm(n, axis=2, keepdims=True)
        n = n * .5 + np.array((0, .45, .6))  # a field of heads catches a low sun much better than flat ground
        w = len(ds)
        f = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(len(ys) - 1) for i in range(w - 1)]
        f = f if side > 0 else [q[::-1] for q in f]
        b.add(P.reshape(-1, 3), [(run[i] / 4 + .13 * part, y / 5) for y in ys for i in range(w)], f, n.reshape(-1, 3))
        b.make(f"crop_{letter}{part}", f"at {part * 10}")
        # inside the first plants the field gets a front: a wavy wall with the picture of a thousand stems, dark below
        b = Build()
        ys, up = np.linspace(part * 10, part * 10 + 10, 26), (0, .35, .75, 1)
        P = np.empty((26, 4, 3))
        for j, y in enumerate(ys):
            for i, t in enumerate(up):
                d = 2.18 + .10 * float(wave(y, 61 + side, 24)) * (1 - t * .6) + .12 * t * t
                lo, hi = float(ground(d, y, side)) - .03, top(2.3, y, side)
                P[j, i] = (side * (PAVED + d), y, lo + (hi - lo) * t)
        f = [(j * 4 + i, j * 4 + i + 1, j * 4 + i + 5, j * 4 + i + 4) for j in range(25) for i in range(3)]
        f = f if side > 0 else [q[::-1] for q in f]
        b.add(P.reshape(-1, 3), [(y / 4, .01 + .98 * t) for y in ys for t in up], f, [(-side * .35, .1, .4 + .5 * t) for y in ys for t in up])
        b.make(f"wall_{letter}{part}", f"at {part * 10}")

    # ---- the crumbled edge of the asphalt, 15 m per piece, and the dirt behind it up to the wheat
    for part in range(2):
        b = Build()
        ys = np.arange(0, 15.001, .25) + part * 15
        rows = []
        for y in ys:
            e = float(edge(y, side))
            lip = .016 + .016 * abs(float(wave(y, 35 + side, 90)))
            ds = [-.35, -.22, e, e + .012] + [q for q in (.15, .32, .5, .68, .85, 1.05, 1.25, 1.5, 1.85, 2.25)]
            ds[4] = max(ds[4], e + .06)
            zs = [0, 0, 0, -lip] + [float(ground(q, y, side)) + .010 * float(wave(y, 36 + i, 110)) for i, q in enumerate(ds[4:])]
            zs[4] = min(zs[4], -lip - .008)
            rows.append(list(zip(ds, zs)))
        P = np.array([[(side * (PAVED + d), y, z + .004 * (d < .001)) for d, z in r] for r, y in zip(rows, ys)])
        gy, gx = np.gradient(P, axis=0), np.gradient(P, axis=1)
        n = np.cross(gx, gy) * side
        n /= np.linalg.norm(n, axis=2, keepdims=True)
        n[:, :3] = (0, 0, 1)
        w = P.shape[1]
        f = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(len(ys) - 1) for i in range(w - 1)]
        f = f if side > 0 else [q[::-1] for q in f]
        uv = [((d + .35) / 2.6, (y - part * 15) / 15) for r, y in zip(rows, ys) for d, z in r]
        b.add(P.reshape(-1, 3), uv, f, n.reshape(-1, 3))
        b.make(f"edge_{letter}{part}", f"at {part * 15}")

    # ---- weeds, straw and loose stones, 15 m per piece
    for part in range(2):
        b, s = Build(), Build()
        lush = lambda y: .5 + .5 * float(wave(y, 44 + side, 12))
        y0 = part * 15
        for i in range(150):  # tufts of wild grass, more of them further out
            d, y = .34 + 1.45 * rng.random() ** .62, y0 + rng.uniform(.1, 14.9)
            if rng.random() > .35 + .65 * lush(y):
                continue
            tall = rng.uniform(.10, .26) if d < .75 else rng.uniform(.20, .48)
            tall *= 1.5 if rng.random() < .07 else 1
            for _ in range(rng.integers(5, 10)):
                q, w = d + rng.normal(0, .045), y + rng.normal(0, .06)
                blade(b, side * (PAVED + q), w, float(ground(q, w, side)), tall * rng.uniform(.55, 1.1), rng.uniform(.0035, .006))
        for i in range(12):  # wheat that seeded itself in the ditch
            d, y = rng.uniform(.95, 1.5), y0 + rng.uniform(.2, 14.8)
            stalk(b, side * (PAVED + d), y, float(ground(d, y, side)), rng.uniform(.55, .95), 3)
        for i in range(60):  # dry straw lying about, some of it on the shoulder
            d, y, a, ln = .05 + 1.2 * rng.random() ** 1.3 - (.3 if rng.random() < .15 else 0), y0 + rng.uniform(.3, 14.7), rng.uniform(0, 6.283), rng.uniform(.08, .30) / 2
            z = max(float(ground(d, y, side)), 0 if d < .02 else -9) + .012
            t, c = np.array((math.cos(a), math.sin(a), .04)) * ln, np.array((-math.sin(a), math.cos(a), 0)) * .003
            p = np.array((side * (PAVED + d), y, z))
            b.add([p - t - c, p - t + c, p + t], [(.02, .4), (.05, .4), (.035, .48)], [(0, 1, 2)], [SUNNY] * 3)
        b.make(f"weeds_{letter}{part}", f"at {y0}")
        spill = 4.0 + 7 * rng.random()
        for i in range(85):
            y = y0 + (rng.uniform(.1, 14.9) if i > 28 else np.clip(spill + rng.normal(0, .5), .1, 14.9))
            d = abs(rng.normal(0, .22)) + .02 if i > 28 else rng.uniform(-.30, .35)
            r = rng.uniform(.010, .026) if rng.random() < .88 else rng.uniform(.03, .05)
            if d < .05:
                r = min(r, .014)
            c = np.array((side * (PAVED + d), y, max(float(ground(d, y, side)), 0 if d < .01 else -9) + r * .35))
            q = np.array([(1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, .75), (0, 0, -.6)]) * r * rng.uniform(.65, 1.2, (6, 1))
            a = rng.uniform(0, 6.283)
            q = q @ np.array(((math.cos(a), -math.sin(a), 0), (math.sin(a), math.cos(a), 0), (0, 0, 1)))
            uu, vv = rng.random(2)
            s.add(c + q, [(uu + v[0] * 2, vv + v[1] * 2) for v in q], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], q / np.linalg.norm(q, axis=1, keepdims=True) + np.array((0, 0, .3)))
        s.make(f"stones_{letter}{part}", f"at {y0}")

# ---- the fence: rough posts every 6 m
for k in range(3):
    b = Build()
    q = [(math.cos(i * 1.0472) * .055 * rng.uniform(.85, 1.1), math.sin(i * 1.0472) * .055 * rng.uniform(.85, 1.1)) for i in range(6)]
    tilt = rng.normal(0, .035, 2)
    for i in range(6):
        p, r = q[i], q[(i + 1) % 6]
        n = np.array((p[0] + r[0], p[1] + r[1], 0)) * 20
        t = lambda c, z: (c[0] * (1 - .08 * z) + tilt[0] * z, c[1] * (1 - .08 * z) + tilt[1] * z, z)
        b.add([t(p, -.25), t(r, -.25), t(r, 1.2 + .02 * (i % 3)), t(p, 1.2 + .02 * ((i - 1) % 3))], [(i / 6, 0), ((i + 1) / 6, 0), ((i + 1) / 6, 1), (i / 6, 1)], [(0, 1, 2, 3)], [n] * 4)
    b.add([(c[0] * .9 + tilt[0] * 1.2, c[1] * .9 + tilt[1] * 1.2, 1.215) for c in q], [(.5 + c[0] * 3, .5 + c[1] * 3) for c in q], [(0, 1, 2, 3, 4, 5)], [(0, 0, 1)] * 6)
    b.make(f"post_{k}")

bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "stretch.glb"), export_format="GLB", export_yup=True, export_materials="NONE")
print("EXPORTED")
if "look" in args:
    exec(open(os.path.join(HERE, "look.py")).read())
