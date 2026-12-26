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


# The 13 wheat plants from pale to dark: bleached straw, plain gold, still a bit green, ripe brown, old and gray.
TONES = ((1.30, 1.36, 1.62), (1.20, 1.24, 1.42), (1.16, 1.14, 1.12), (1.06, 1.05, 1.0), (1.0, 1.0, 1.0), (.92, .95, .80), (.98, .93, .84),
         (.92, .84, .70), (.82, .82, .62), (.86, .72, .56), (.74, .60, .46), (.72, .69, .72), (.60, .47, .36))
PATCH = rng.uniform(0, 6.283, 4)


def tone(x, y):
    """Which of them grows here. Neighbors look alike, with strangers in between."""
    p = .62 * math.sin(x * 2.1 + PATCH[0] + 1.3 * math.sin(y * 1.1)) + .62 * math.sin(y * 2.5133 + PATCH[1] + math.sin(x * 1.7))
    return int(min(max(round(5.4 + 3.4 * p + rng.normal(0, 2.6)), 0), 12))


def palette():
    q = np.random.default_rng(3)
    a = np.zeros((N, N, 3))
    half, wide = N // 2, N // COLS
    t = (np.arange(half) + .5) / half
    ramp = lambda stops: np.stack([np.interp(t, [s[0] for s in stops], [s[1][i] for s in stops]) for i in range(3)], -1)
    # Dark at the root: there the plants stand in each other's shade.
    stem = lin(ramp([(0, (104, 78, 42)), (.25, (142, 109, 58)), (.55, (184, 146, 76)), (.8, (207, 170, 92)), (1, (218, 183, 102))]) / 255)
    head = lin(ramp([(0, (190, 148, 76)), (.2, (218, 177, 96)), (.55, (232, 195, 113)), (.62, (232, 198, 122)), (1, (236, 206, 138))]) / 255)
    weed = lin(ramp([(0, (84, 72, 44)), (.4, (122, 112, 62)), (.8, (150, 138, 80)), (1, (172, 154, 94))]) / 255)
    for c in range(COLS):
        x = slice(c * wide, (c + 1) * wide)
        tint = q.normal(1, .07) * (1 + q.normal(0, .035, 3)) * (1 if c in GREEN else np.array(TONES[min(c, 12)]))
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
    """One wheat plant: thin stem, slim grain head, long beard that goes on in the same direction.
    detail 3 = about 32 triangles, 2 = 10, 1 = 7, 0 = 2 (only the tip)."""
    col = tone(x, y) if wild == 0 else GREEN[int(rng.integers(0, 2))]
    u = lambda s: (col + .12 + .76 * s) / COLS
    a = (.6 if lean_to is None else lean_to) + .7 * math.sin(y * 1.9 + x * 1.3 + PATCH[2]) + rng.normal(0, .9)  # neighbors lean about the same way: the wind did that
    kind = rng.random()
    lean = math.radians(rng.uniform(0, 7) if kind < .56 else rng.uniform(6, 16) if kind < .90 else rng.uniform(18, 38))
    kind = rng.random()  # upright, bowed, or snapped and hanging
    droop = math.radians(rng.uniform(2, 24) if kind < .52 else rng.uniform(26, 70) if kind < .93 else rng.uniform(95, 140))
    to = np.array((math.cos(a), math.sin(a), 0))
    side = np.array((-to[1], to[0], 0))
    root = np.array((x, y, z - .02))
    # straight for the lower half, most of the bend is higher up
    at = lambda t: root + np.array((0, 0, h * t)) + to * h * math.tan(lean) * (.45 * t + .55 * t ** 3)
    top = at(1.0)
    first = (top - at(.93)) / np.linalg.norm(top - at(.93))
    way = first * math.cos(droop) + to * math.sin(droop)
    way /= np.linalg.norm(way)
    s2 = np.cross(way, side)
    out = lambda d: SUNNY * .85 + d * .6
    w = rng.uniform(.0045, .0065) / 2 * (1 if detail == 3 else 1.25 if detail == 2 else 1.7)
    none = to * 0
    if detail == 3:
        turn = rng.uniform(0, 6.283)
        pts, uvs, nor = [], [], []
        for t, ww in ((0, w * 1.2), (.65, w)):
            for k in range(3):
                q = math.cos(turn + k * 2.0944) * side + math.sin(turn + k * 2.0944) * to
                pts.append(at(t) + q * ww)
                uvs.append((u(k / 2), t * .49))
                nor.append(out(q))
        b.add(pts + [top - side * w * .6, top + side * w * .6], uvs + [(u(.3), .49), (u(.7), .49)], [(k, (k + 1) % 3, 3 + (k + 1) % 3) for k in range(3)] + [(k, 3 + (k + 1) % 3, 3 + k) for k in range(3)] + [(3, 4, 7), (4, 5, 6), (5, 3, 7), (4, 6, 7), (5, 7, 6)], nor + [out(none)] * 2)
    elif detail:
        for d in ((side + to) * .7071,):
            t = .0 if detail == 2 else .3
            b.add([at(t) - d * w, at(t) + d * w, at(.65) + d * w * .8, at(.65) - d * w * .8, top + d * w * .5, top - d * w * .5], [(u(.1), t * .49), (u(.9), t * .49), (u(.8), .32), (u(.2), .32), (u(.7), .49), (u(.3), .49)], [(0, 1, 2), (0, 2, 3), (3, 2, 4), (3, 4, 5)], [out(none)] * 6)
    if detail == 3 and rng.random() < .75:  # a dry leaf: narrow, up along the stem, then hanging
        t, r = rng.uniform(.10, .55), rng.uniform(0, 6.283)
        o = np.array((math.cos(r), math.sin(r), 0))
        c = np.array((-o[1], o[0], 0)) * rng.uniform(.003, .0055)
        ln = rng.uniform(.14, .28)
        p, v = at(t), t * .49
        q = p + o * ln * .28 + np.array((0, 0, ln * .55))
        e = q + o * ln * .38 - np.array((0, 0, ln * rng.uniform(.1, .5)))
        b.add([p, q + c, q - c, e], [(u(.5), v), (u(.9), v + .08), (u(.1), v + .08), (u(.5), v + .04)], [(0, 1, 2), (1, 3, 2)], [out(o * .2)] * 4)
    grow = (2.0, 1.35, 1.12, 1.0)[detail]  # the few far ones stand for more
    big = min(max(rng.normal(1, .22), .55), 1.5)  # a thin young head up to a fat ripe one
    long, fat = .102 * big * rng.uniform(.85, 1.15) * grow, .0148 * big ** .7 * rng.uniform(.8, 1.2) / 2 * grow
    awn = (rng.uniform(.015, .035) if rng.random() < .16 else rng.uniform(.05, .15)) * grow  # some lost their beard
    p0, tip = top - way * .004, top + way * long
    bend = lambda t: to * long * .10 * t * t - np.array((0, 0, long * .10 * t * t)) * math.sin(droop)  # the head itself bows a little too
    if detail == 3:
        ring = [side, to * .0 + s2 * .8, -side, -s2 * .8]
        lo, hi = top + way * long * .20 + bend(.2), top + way * long * .74 + bend(.74)
        end = tip + bend(1)
        b.add([p0] + [lo + q * fat for q in ring] + [hi + q * fat * .85 for q in ring] + [end],
              [(u(.5), .505)] + [(u(k), .56) for k in (0, .5, 1, .5)] + [(u(k), .72) for k in (0, .5, 1, .5)] + [(u(.5), .775)],
              [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1)] + [(1 + k, 1 + (k + 1) % 4, 5 + (k + 1) % 4) for k in range(4)] + [(1 + k, 5 + (k + 1) % 4, 5 + k) for k in range(4)] + [(5 + k, 5 + (k + 1) % 4, 9) for k in range(4)],
              [out(none)] + [out(q) for q in ring] * 2 + [out(way)])
        for g in range(4):  # bristles start all along the head and fan out only a little
            s0 = .15 + .22 * g
            d = side * (1 if g % 2 else -1) + s2 * rng.normal(0, .8)
            m = top + way * long * s0 + bend(s0) + d * fat * .7
            e = m + way * (awn + long * (1 - s0) * .55) + d * rng.uniform(.010, .026) + bend(1)
            c = s2 * .0013
            b.add([m - c, m + c, e], [(u(.3), .82), (u(.7), .82), (u(.5), .99)], [(0, 1, 2)], [out(d * .2)] * 3)
        return
    for d in (side, s2)[:2 if detail else 1]:
        mid = top + way * long * .5 + bend(.5)
        b.add([p0, mid + d * fat, tip + bend(1) + way * awn * .25, mid - d * fat], [(u(.5), .505), (u(1), .64), (u(.5), .80), (u(0), .64)], [(0, 1, 2), (0, 2, 3)][:2 if detail != 1 or d is side else 1], [out(none)] * 4)
    if detail == 2:
        for g in (-1, 1):
            m = top + way * long * .4 + side * g * fat * .6
            b.add([m - s2 * .0018, m + s2 * .0018, tip + way * awn + side * g * .018 + bend(1)], [(u(.3), .82), (u(.7), .82), (u(.5), .99)], [(0, 1, 2)], [out(none)] * 3)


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
    return 1.16 + .11 * wave(y, 50, 7) + .07 * math.sin(x * 1.9 + 2.1 * wave(y, 51, 4))


# ---- the wheat right beside you. Pieces of 2.5 x 1 m that sway. Same pieces left and right (turned around).
# In a piece, x = 0 is the side toward the road. Each stands on the ground at its own place, so the heights are in there.
FRONT, EVERY = 1.25, 2.5
slope = lambda d: float(np.interp(d, (1.25, 1.5, 2.2, 3.2), (-.14, -.09, -.03, .02)))
for k in range(6):
    b, made = Build(), 0
    fringe = rng.uniform(0, 6.283, 2)
    while made < 300:
        x, y = 1.6 * rng.random(), (rng.random() - .5) * EVERY
        # No straight border: a few loose plants first, then more and more. The line itself wanders in and out.
        start = .30 + .16 * math.sin(y * 2.5133 + fringe[0]) + .10 * math.sin(y * 7.54 + fringe[1])
        thick = .05 * (x > .05) + .95 * st(start - .12, start + .45, x)
        if rng.random() > thick:
            continue
        inside = st(start - .1, start + .55, x)
        clump = .09 * math.sin(y * 5.03 + fringe[1]) * math.sin(x * 3.7 + fringe[0])
        h = min(max(rng.normal(1.11, .115) + clump, .72), 1.42) * (rng.uniform(.5, .8) if rng.random() < .13 else 1) * (.66 + .34 * inside if rng.random() < .8 else 1)
        stalk(b, x, y, slope(FRONT + x), h, 3 if x < start + .12 else 2)
        made += 1
    for i in range(26):  # weeds and broken stems between the first plants
        x, y = rng.uniform(0, .75), (rng.random() - .5) * EVERY
        for _ in range(4):
            q, w = x + rng.normal(0, .03), y + rng.normal(0, .04)
            blade(b, q, w, slope(FRONT + q), rng.uniform(.12, .42), rng.uniform(.0025, .0045))
    b.make(f"front_{k}")

# ---- behind it, 10 m at a time: simpler plants, then only tops that stick out of the field
top = lambda d, y, side: float(ground(d, y, side)) + crop_height(d, y, side)


def crop_height(d, y, side):
    up = -.10 + .72 * st(3.7, 5.2, d) + .20 * st(4.6, 8, d) + .18 * st(8, 20, d)  # low and hidden between the real plants, only far out it is the field you see
    h = .90 + .055 * wave(y, 55 + side, 14) * math.cos(d * 1.7) + .05 * math.sin(d * 2.3 + 3 * wave(y, 57 + side, 5)) + .05 * wave(y + d * .6, 58, 8)
    for c in (14.0, 16.0, 34.0, 36.0):  # tractor tracks, seen from the side of the field
        h -= .22 * math.exp(-((d - c - .3 * math.sin(y * .2094)) / .30) ** 2)
    return h * up


for side, letter in ((1, "R"), (-1, "L")):
    for part in range(6):  # 5 m each, so no piece passes 20,000 triangles
        b = Build()
        y0 = part * 5
        for lo, hi, per, detail in ((2.75, 3.6, 62, 2), (3.6, 6, 48, 1), (6, 15, 8, 1), (15, 40, 1.4, 0)):
            count = round((hi - lo) * 5 * per)
            for i in range(count):
                d, y = rng.uniform(lo, hi), y0 + (i + rng.random()) / count * 5
                if d < 15:
                    stalk(b, side * (PAVED + d), y, float(ground(d, y, side)), (height(d, y) - .04) * min(max(rng.normal(1, .10), .72), 1.24), detail)
                else:
                    t = top(d, y, side)
                    h = rng.uniform(.95, 1.28)
                    stalk(b, side * (PAVED + d), y, t + rng.uniform(.10, .30) - h, h, detail)
        b.make(f"back_{letter}{part}", f"at {y0}")

    # ---- the field itself: an uneven surface at the height of the heads, so you never look through to the dirt
    for part in range(3):
        b = Build()
        ds = np.array([3.7, 4.0, 4.3, 4.6, 5.6, 6.8, 8.2, 10, 12, 13.6, 14, 14.4, 15, 15.6, 16, 16.4, 18, 20, 24, 28, 32, 34, 36, 40])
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

    # ---- the crumbled edge of the asphalt, 7.5 m per piece, and the dirt behind it up to the wheat
    for part in range(4):
        b = Build()
        ys = np.arange(0, 7.501, .25) + part * 7.5
        rows = []
        for y in ys:
            e = float(edge(y, side))
            lip = .016 + .016 * abs(float(wave(y, 35 + side, 90)))
            ds = [-.35, -.22, e, e + .012] + [q for q in (.15, .32, .5, .68, .85, 1.05, 1.25, 1.5, 1.85, 2.25, 2.8, 3.4, 4.0, 4.6)]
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
        uv = [(((d if d <= 2.25 else 4.5 - d) + .35) / 2.6, (y - part * 7.5) / 7.5) for r, y in zip(rows, ys) for d, z in r]
        b.add(P.reshape(-1, 3), uv, f, n.reshape(-1, 3))
        b.make(f"edge_{letter}{part}", f"at {part * 7.5}")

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
        for i in range(110):  # dry straw lying about, some of it on the shoulder
            d, y, a, ln = .05 + 1.2 * rng.random() ** 1.3 - (.3 if rng.random() < .28 else 0), y0 + rng.uniform(.3, 14.7), rng.uniform(0, 6.283), rng.uniform(.08, .30) / 2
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

# ---- the same field for further than 60 m away. A pixel is 12 cm there, so: a wall with a picture, a closed field, and thick loose plants on top.
for side, letter in ((1, "R"), (-1, "L")):
    for part in range(2):
        y0 = part * 15
        b = Build()
        for lo, hi, per, detail in ((1.5, 6, 6, 1), (6, 38, .8, 0)):
            for i in range(round((hi - lo) * 15 * per)):
                d, y = rng.uniform(lo, hi), y0 + rng.uniform(0, 15)
                k = len(b.v)
                foot = np.array((side * (PAVED + d), y, float(ground(d, y, side))))
                stalk(b, *foot, height(d, y) * rng.uniform(.92, 1.12), detail)
                if detail:  # twice as thick, just as tall
                    mid = np.mean(b.v[k:], axis=0)
                    b.v[k:] = [(mid[0] + (p[0] - mid[0]) * 2.2, mid[1] + (p[1] - mid[1]) * 2.2, p[2]) for p in b.v[k:]]
        b.make(f"farback_{letter}{part}", f"at {y0}")
        b = Build()
        ys = np.linspace(y0, y0 + 15, 31)
        out = lambda y: 1.95 + .16 * float(wave(y, 61 + side, 24))
        P = [(side * (PAVED + out(y) + .25 * t), y, float(ground(out(y), y, side)) - .05 + t * (height(2, y) - .02)) for y in ys for t in (0, .5, 1)]
        f = [(j * 3 + i, j * 3 + i + 1, j * 3 + i + 4, j * 3 + i + 3) for j in range(30) for i in range(2)]
        f = f if side > 0 else [q[::-1] for q in f]
        b.add(P, [(y / 10, .02 + .84 * t) for y in ys for t in (0, .5, 1)], f, [(-side * .45, .15, .75)] * len(P))
        b.make(f"farwall_{letter}{part}", f"at {y0}")
        b = Build()
        ds = np.array([0, .8, 2, 4, 7, 11, 16, 22, 29, 36, 38])
        P = np.array([[(side * (PAVED + (out(y) + .2 if d == 0 else 2.2 + d)), y, float(ground(2.2 + d, y, side)) + height(2.2 + d, y) - .10 - .35 * st(34, 38, d)) for d in ds] for y in ys])
        w = len(ds)
        f = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(30) for i in range(w - 1)]
        f = f if side > 0 else [q[::-1] for q in f]
        b.add(P.reshape(-1, 3), [(d / 4, y / 5) for y in ys for d in ds], f, [(0, .45, .85)] * (w * 31))
        b.make(f"farcrop_{letter}{part}", f"at {y0}")

bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "stretch.glb"), export_format="GLB", export_yup=True, export_materials="NONE")
print("EXPORTED")
if "streaks" in args:
    exec(open(os.path.join(HERE, "streaks.py")).read())
if "look" in args:
    exec(open(os.path.join(HERE, "look.py")).read())
