"""All plants for the 600 m highway preview: build(collection). Cutouts come from build_plants.py, notes in woods.md.
A small set of meshes is built once and copied. One mesh uses one picture, like a Roblox MeshPart."""
import math, os, random
import bpy, numpy as np
from mathutils import Matrix, Quaternion, Vector
import kit, land, layout as L
from structures import fence_x

MAPS = os.path.join(kit.HERE, "maps")
SEED = 11
SHEET_H = {"firs": 1024, "bares": 1024, "brush": 512, "far": 1024}  # all are 1024 wide

# name: (picture, left px, bottom px, wide px, tall px, wide m, tall m). The plant stands on the bottom edge, in the middle.
CELLS = {
    "fir_a0": ("firs", 0, 512, 192, 512, 7.275, 19.4), "fir_a1": ("firs", 192, 512, 192, 512, 7.275, 19.4),
    "fir_c0": ("firs", 384, 512, 192, 512, 7.275, 19.4), "fir_c1": ("firs", 576, 512, 192, 512, 7.275, 19.4),
    "fir_b0": ("firs", 0, 0, 224, 512, 6.3875, 14.6), "fir_b1": ("firs", 224, 0, 224, 512, 6.3875, 14.6),
    "fir_top0": ("firs", 768, 768, 256, 256, 7.0, 7.0), "fir_top1": ("firs", 768, 512, 256, 256, 6.6, 6.6),
    "fir_young0": ("firs", 448, 0, 256, 352, 5.0, 6.875), "fir_young1": ("firs", 704, 0, 256, 352, 5.0, 6.875),
    "fir_bark": ("firs", 960, 0, 64, 512, 1, 8),
    "bare_0": ("bares", 0, 512, 256, 512, 9.0, 18.0), "bare_1": ("bares", 256, 512, 256, 512, 9.0, 18.0), "bare_2": ("bares", 512, 512, 256, 512, 9.0, 18.0),
    "bare_young": ("bares", 768, 512, 256, 512, 3.7, 7.4),
    "limb_0": ("bares", 0, 256, 256, 256, 4.8, 4.8), "limb_1": ("bares", 256, 256, 256, 256, 4.8, 4.8), "limb_2": ("bares", 512, 256, 256, 256, 4.8, 4.8),
    "bare_top": ("bares", 768, 256, 256, 256, 10.0, 10.0),
    "shrub_0": ("bares", 0, 0, 256, 256, 3.2, 3.2), "shrub_1": ("bares", 256, 0, 256, 256, 3.2, 3.2), "beech": ("bares", 512, 0, 256, 256, 4.4, 4.4),
    "bare_bark": ("bares", 768, 0, 128, 256, 1, 2),
    "bramble_0": ("brush", 0, 256, 512, 256, 3.4, 1.7), "bramble_1": ("brush", 512, 256, 512, 256, 3.4, 1.7),
    "tuft_0": ("brush", 0, 0, 256, 256, 1.1, 1.1), "tuft_1": ("brush", 256, 0, 256, 256, 1.1, 1.1),
    "weeds_0": ("brush", 512, 0, 256, 256, 1.6, 1.6), "weeds_1": ("brush", 768, 0, 256, 256, 1.6, 1.6),
    **{f"far_{i}": ("far", 0, 256 * i, 1024, 256, 96.0, 24.0) for i in range(4)},
}
BRIGHT = {"firs": 2.5, "bares": 2.3, "brush": 4.2, "far": 2.0}  # the cutouts are stored dark, like the first trees
UP = Vector((0, 0, 1))
_alpha = {}


def leaf_material(sheet):
    """Cutout, times the object's own color. land.look adds the distance haze, so plants and ground fade alike."""
    name = "wood_" + sheet
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = land.look(name, name, alpha=True, roughness=1)
    n, l, p = m.node_tree.nodes, m.node_tree.links, kit.shader(m)
    p.inputs["Specular IOR Level"].default_value = 0
    who, bright = n.new("ShaderNodeObjectInfo"), n.new("ShaderNodeVectorMath")
    bright.operation, bright.inputs[1].default_value = "MULTIPLY", (BRIGHT[sheet],) * 3
    l.new(who.outputs["Color"], bright.inputs[0])
    picture = next(x for x in n if x.type == "TEX_IMAGE")
    l.new(bright.outputs[0], picture.outputs["Color"].links[0].to_node.inputs[1])
    # Seen from behind, Cycles turns a card's normal around and lights it from below. Turn it back.
    face, sign, keep = n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeMath"), n.new("ShaderNodeVectorMath")
    sign.operation, sign.inputs[1].default_value, sign.inputs[2].default_value = "MULTIPLY_ADD", -2, 1
    keep.operation = "SCALE"
    l.new(face.outputs["Backfacing"], sign.inputs[0])
    l.new(face.outputs["Normal"], keep.inputs[0])
    l.new(sign.outputs[0], keep.inputs["Scale"])
    l.new(keep.outputs[0], p.inputs["Normal"])
    return m


def alpha(cell):
    sheet, px, py, pw, ph = CELLS[cell][:5]
    if sheet not in _alpha:
        img = bpy.data.images.load(os.path.join(MAPS, f"wood_{sheet}.png"), check_existing=True)
        a = np.empty(len(img.pixels), np.float32)
        img.pixels.foreach_get(a)
        _alpha[sheet] = a.reshape(SHEET_H[sheet], 1024, 4)[..., 3]
    return _alpha[sheet][py:py + ph, px:px + pw] > 0.12


def outline(cell, bands):
    """The card cut tight around the plant: [(v, left, right)], all 0 to 1 inside the cell. Less empty card = less to draw."""
    a = alpha(cell)
    top = np.where(a.any(1))[0][-1] + 1
    cuts = np.linspace(0, top, bands + 1).astype(int)
    ends = []
    for lo, hi in zip(cuts[:-1], cuts[1:]):
        xs = np.where(a[lo:hi].any(0))[0]
        ends.append((xs[0], xs[-1] + 1))
    rows = []
    for k, c in enumerate(cuts):
        near = ends[max(k - 1, 0):k + 1]
        rows.append((c / a.shape[0], min(e[0] for e in near) / a.shape[1], max(e[1] for e in near) / a.shape[1]))
    return rows


class Shape:
    """Collects cards and trunks of one picture into one mesh."""

    def __init__(self, name, sheet):
        self.name, self.sheet, self.v, self.f, self.uv, self.n, self.cards = name, sheet, [], [], [], [], 0

    def uv_at(self, cell, u, v):
        _, px, py, pw, ph = CELLS[cell][:5]
        return ((px + u * pw) / 1024, (py + v * ph) / SHEET_H[self.sheet])

    def card(self, cell, at, across, up=UP, scale=1.0, bands=1, heart=None):
        """A standing cutout. Normals point up and away from the heart, so crossed cards are lit the same."""
        assert CELLS[cell][0] == self.sheet
        wide, tall = CELLS[cell][5] * scale, CELLS[cell][6] * scale
        at, heart, first = Vector(at), Vector(heart if heart is not None else at), len(self.v)
        for v, left, right in outline(cell, bands):
            for u in (left, right):
                p = at + across * (u - 0.5) * wide + up * v * tall
                self.v.append(p)
                self.uv.append(self.uv_at(cell, u, v))
                out = p - heart
                self.n.append((Vector((out.x, out.y, 0)) / max(wide, 0.1) + UP * 0.9).normalized())
        self.f += [(first + 2 * k, first + 2 * k + 1, first + 2 * k + 3, first + 2 * k + 2) for k in range(bands)]
        self.cards += 1

    def crown(self, cell, at, size, droop, turn, sides=6):
        """A drooping whorl of branches: the plant seen from above, on a shallow cone."""
        first, at = len(self.v), Vector(at)
        self.v.append(at)
        self.uv.append(self.uv_at(cell, 0.5, 0.5))
        self.n.append(UP)
        for k in range(sides):
            a = 2 * math.pi * k / sides
            self.v.append(at + Vector((math.cos(a + turn) * size / 2, math.sin(a + turn) * size / 2, -droop)))
            self.uv.append(self.uv_at(cell, 0.5 + 0.49 * math.cos(a), 0.5 + 0.49 * math.sin(a)))
            self.n.append((Vector((math.cos(a + turn), math.sin(a + turn), 0)) * 0.5 + UP).normalized())
        self.f += [(first, first + 1 + k, first + 1 + (k + 1) % sides) for k in range(sides)]
        self.cards += 1

    def tube(self, cell, pts, radii, sides):
        first = len(self.v)
        for i, (p, r) in enumerate(zip(pts, radii)):
            way = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            a = way.orthogonal().normalized()
            b = way.cross(a)
            for k in range(sides + 1):
                t = 2 * math.pi * k / sides
                out = a * math.cos(t) + b * math.sin(t)
                self.v.append(p + out * r)
                self.uv.append(self.uv_at(cell, 0.03 + 0.94 * k / sides, 0.01 + 0.98 * i / (len(pts) - 1)))
                self.n.append(out)
        w = sides + 1
        self.f += [(first + i * w + k, first + i * w + k + 1, first + (i + 1) * w + k + 1, first + (i + 1) * w + k) for i in range(len(pts) - 1) for k in range(sides)]

    def done(self):
        ob = kit.mesh(self.name, self.v, self.f, leaf_material(self.sheet), self.uv, smooth=True)
        ob.data.normals_split_custom_set_from_vertices(self.n)
        ob["cards"] = self.cards
        for c in ob.users_collection:
            c.objects.unlink(ob)  # only the copies are shown
        return ob


def flat(a):
    return Vector((math.cos(a), math.sin(a), 0))


# ---------- the plants ----------
def fir(k):
    s, tall = Shape("fir_" + k, "firs"), alpha(f"fir_{k}0").any(1).nonzero()[0][-1] / 512 * CELLS[f"fir_{k}0"][6]
    s.tube("fir_bark", [Vector((0, 0, -0.5)), Vector((0, 0, 0.5)), Vector((0, 0, tall * 0.8))], [0.27, 0.19, 0.06], 6)
    for i in range(3):
        s.card(f"fir_{k}{i % 2}", (0, 0, 0), flat(i * math.pi / 3 + 0.2) * (-1 if i == 2 else 1), bands=4)
    whorls = ((0.72, 0.45), (0.88, 0.3)) if k == "c" else ((0.5, 1.0), (0.66, 0.92), (0.8, 0.7), (0.92, 0.42))  # c is a thin tree
    for t, size in whorls:
        s.crown("fir_top0" if k != "b" else "fir_top1", (0, 0, tall * t + 0.5), 6.4 * size, 1.1 * size, t * 20)
    return s.done()


def fir_young(i):
    s = Shape(f"fir_young{i}", "firs")
    for k in range(3):
        s.card(f"fir_young{(i + k) % 2}", (0, 0, -0.15), flat(k * math.pi / 3 + 0.5), bands=3)
    for t, size in ((0.22, 0.75), (0.55, 0.5)):
        s.crown(f"fir_top{i}", (0, 0, 6.7 * t + 0.5), 6 * size, 1.0 * size, t * 9)
    return s.done()


def bare(i):
    """Real trunk and limbs, and every limb carries two crossed twig cards. No two views look the same."""
    rnd, s = random.Random(300 + i), Shape(f"bare_{i}", "bares")
    tall, limbs, low, spread = ((17, 19, 0.36, (24, 46)), (14.5, 18, 0.26, (40, 68)), (18.5, 21, 0.22, (22, 42)))[i]
    pts, way = [Vector((0, 0, -0.5))], UP.copy()
    for _ in range(8):
        way = (way + Vector((rnd.gauss(0, 0.05), rnd.gauss(0, 0.05), 0.06))).normalized()
        pts.append(pts[-1] + way * tall * 0.86 / 8)
    s.tube("bare_bark", pts, [tall * 0.0135 * (1 - 0.85 * k / 8) for k in range(9)], 6)
    turn = rnd.uniform(0, 6.28)
    for n in range(limbs):
        t = low + (0.99 - low) * (n / (limbs - 1)) ** 0.9
        turn += 2.4 + rnd.gauss(0, 0.35)
        j = min(int(t * 8), 7)
        at = pts[j].lerp(pts[j + 1], t * 8 - j)
        tilt = math.radians(rnd.uniform(*spread)) * (1.1 - 0.75 * max(t - 0.4, 0))
        out = (flat(turn) * math.sin(tilt) + UP * math.cos(tilt)).normalized()
        length = tall * rnd.uniform(0.27, 0.37) * (1.12 - 0.62 * t)
        side = out.orthogonal().normalized()
        side = Quaternion(out, rnd.uniform(0, 3.1)) @ side
        s.tube("bare_bark", [at, at + out * length * 0.5], [tall * 0.0048 * (1.25 - t), 0.012], 3)
        for q in (side, out.cross(side)):
            s.card(f"limb_{rnd.randrange(3)}", at, q, out, length / 4.3, heart=(0, 0, at.z))
    return s.done()


def crossed(name, sheet, cells, count, lean, scale=1.0, bands=1, sink=0.08):
    """Cards around one foot, each leaning a different way, so it has a body from above too."""
    rnd, s = random.Random(name), Shape(name, sheet)
    for k in range(count):
        a = math.pi * k / count + rnd.uniform(-0.2, 0.2)
        face = flat(a + math.pi / 2) * rnd.choice((-1, 1))
        up = (UP + face * math.tan(math.radians(rnd.uniform(0.3, 1) * lean))).normalized()
        s.card(cells[k % len(cells)], face * rnd.uniform(0, 0.12) - UP * sink, flat(a), up, scale * rnd.uniform(0.88, 1.05), bands, (0, 0, 0))
    return s.done()


def patch(name, cells, count, long, wide, size, sink=0.05):
    """A few clumps in one mesh, uneven spacing."""
    rnd, s = random.Random(name), Shape(name, "brush")
    for k in range(count):
        at = Vector((rnd.gauss(0, wide / 2.6), rnd.uniform(-long / 2, long / 2), -sink))
        a, big = rnd.uniform(0, 3.14), rnd.uniform(*size)
        for q in range(2):
            face = flat(a + q * 1.45 + math.pi / 2)
            s.card(cells[(k + q) % len(cells)], at, flat(a + q * 1.45), (UP + face * rnd.uniform(-0.25, 0.25)).normalized(), big)
    return s.done()


def cluster(i, kind):
    """5 trees as one piece for the deep woods: cheap from the road, still a real crown from above."""
    rnd, s = random.Random(500 + i), Shape(f"cluster_{kind}{i}", "firs" if kind == "fir" else "bares")
    spots = []
    while len(spots) < 5:
        p = Vector((rnd.uniform(-6.5, 6.5), rnd.uniform(-6.5, 6.5), 0))
        if all((p - q).length > 3.6 for q in spots):
            spots.append(p)
    for k, p in enumerate(spots):
        big, a = rnd.uniform(0.78, 1.18), rnd.uniform(0, 3.14)
        if kind == "fir":
            f = "abc"[(i + k) % 3]
            tall = (18.6 if f == "a" else 14) * big
            for q in range(2):
                s.card(f"fir_{f}{q}", p, flat(a + q * 1.57), UP, big, 3)
            s.crown(f"fir_top{k % 2}", p + UP * tall * 0.62, 6.4 * big, 1.6, a, 5)
            if f != "c":  # a thin tree, nothing to sit on up there
                s.crown(f"fir_top{k % 2}", p + UP * tall * 0.85, 4.0 * big, 1.0, a + 1, 5)
        else:
            for q in range(2):
                s.card(f"bare_{(i + k) % 3}", p, flat(a + q * 1.57), UP, big, 3)
            s.crown("bare_top", p + UP * 11 * big, 9 * big, 1.5, a, 5)
    if kind != "fir":
        for k in range(3):
            s.card(("shrub_0", "beech", "shrub_1")[k], flat(k * 2.1 + i) * 4 - UP * 0.1, flat(rnd.uniform(0, 3.1)))
    return s.done()


def far_strip(i):
    s = Shape(f"far_{i}", "far")
    s.card(f"far_{i}", (0, 0, 0), flat(0), bands=1)
    return s.done()


# ---------- where things grow ----------
def blobs(x, y, seed, size):
    """Uneven patches, about -1 to 1. size is roughly the patch width in m."""
    rnd, out = random.Random(seed), 0.0
    for _ in range(6):
        a, n = rnd.uniform(0, 6.28), size * rnd.uniform(1.4, 3.6)
        out = out + np.sin((x * math.cos(a) + y * math.sin(a)) * 2 * math.pi / n + rnd.uniform(0, 6.28))
    return out / 3.2


def outside(x):
    """Meters outside the asphalt, negative on the road."""
    return np.maximum(np.asarray(x) - L.PAVED_R, L.PAVED_L - np.asarray(x))


def spread(rnd, tries, area, keep, gap):
    """Random spots inside area (x0, x1, y0, y1) where keep(x, y) is a chance 0 to 1, never closer than gap(x, y)."""
    x, y = rnd.uniform(area[0], area[1], tries), rnd.uniform(area[2], area[3], tries)
    hit = rnd.random(tries) < keep(x, y)
    x, y = x[hit], y[hit]
    gaps = np.broadcast_to(gap(x, y) if callable(gap) else gap, x.shape)
    cell, grid, out = max(float(gaps.max(initial=1)), 0.5), {}, []
    for px, py, g in zip(x.tolist(), y.tolist(), gaps.tolist()):
        i, j = int(px // cell), int(py // cell)
        if all((px - a) ** 2 + (py - b) ** 2 > g * g for m in (i - 1, i, i + 1) for n in (j - 1, j, j + 1) for a, b in grid.get((m, n), ())):
            grid.setdefault((i, j), []).append((px, py))
            out.append((px, py))
    return np.array(out).reshape(-1, 2)


def build(collection):
    rnd = np.random.default_rng(SEED)
    placed = []  # (kind, x, y)

    def put(kinds, spots, size, shade=(0.8, 1.15), lean=0.0, lie=False, turn=None, sink=0.0, low=False, squash=1.0):
        """kinds: list of meshes, or a function of (x, y) that picks one. lie: follow the slope of the ground."""
        spots = np.asarray(spots, float).reshape(-1, 2)
        if not len(spots):
            return
        x, y = spots.T
        # Hard rule: nothing on the road, median barrier or bridge road, only low grass by the guardrails.
        d = outside(x)
        fine = ~((np.abs(x) > L.BRIDGE_X[1] - 6) & L.on_bridge_road(x, y, 0.5 if low else 2.0))
        fine &= (d > 0.75) | (low & (np.abs(x - L.BARRIER_X) > 0.6) & (np.abs(x - L.BARRIER_X) < 1.65)) if low else d > 2.6
        if not lie:
            fine &= (x < 0) | (y > 552) | (np.abs(x - fence_x(y)) > 1.0)
        x, y = x[fine], y[fine]
        z = np.where((np.abs(x) > L.X1) | (y > land.END), land.far_height(x, y), L.ground(x, y))
        gx, gy = (L.ground(x + 0.6, y) - L.ground(x - 0.6, y)) / 1.2, (L.ground(x, y + 0.6) - L.ground(x, y - 0.6)) / 1.2
        for i in range(len(x)):
            ob = kinds(x[i], y[i]) if callable(kinds) else kinds[rnd.integers(len(kinds))]
            s = rnd.uniform(*size)
            c = kit.copy(ob, (x[i], y[i], z[i] - sink), 0, (s, s, s * squash * rnd.uniform(0.92, 1.08)), collection)
            spin = Matrix.Rotation(rnd.uniform(0, 6.283) if turn is None else turn + rnd.normal(0, 0.12), 3, "Z")
            if lie:
                tip = UP.rotation_difference(Vector((-gx[i], -gy[i], 1)).normalized()).to_matrix()
            else:
                tip = Matrix.Rotation(math.radians(rnd.normal(0, lean)), 3, "X") @ Matrix.Rotation(math.radians(rnd.normal(0, lean)), 3, "Y")
            c.rotation_euler = (tip @ spin).to_euler()
            v = float(rnd.uniform(*shade))
            c.color = (v * rnd.uniform(0.97, 1.05), v, v * rnd.uniform(0.93, 1.03), 1)
            placed.append((ob, x[i], y[i]))

    firs, bares = [fir(k) for k in "abc"], [bare(i) for i in range(3)]
    young_fir = [fir_young(i) for i in range(2)]
    sapling = [crossed("sapling", "bares", ["bare_young"], 3, 6, bands=3), crossed("beech", "bares", ["beech"], 4, 14)]
    shrubs = [crossed("shrub_0", "bares", ["shrub_0"], 4, 24), crossed("shrub_1", "bares", ["shrub_1", "shrub_0"], 5, 32)]
    brambles = [crossed(f"bramble_{i}", "brush", [f"bramble_{i}", f"bramble_{1 - i}"], 4, 38) for i in range(2)]
    grass = [patch("grass_a", ["tuft_0", "tuft_1"], 7, 3.4, 2.2, (0.6, 1.0)), patch("grass_b", ["tuft_1"], 5, 2.4, 1.8, (0.6, 1.1))]
    verge = [patch("verge", ["tuft_1", "tuft_0"], 6, 4.2, 0.5, (0.55, 0.85))]
    weeds = [patch("weeds_a", ["weeds_0", "weeds_1"], 4, 2.4, 1.6, (0.7, 1.1)), patch("weeds_b", ["weeds_1"], 3, 1.8, 1.2, (0.7, 1.0))]
    deep_fir, deep_bare = [cluster(i, "fir") for i in range(3)], [cluster(i, "bare") for i in range(2)]
    far = [far_strip(i) for i in range(4)]

    # ---- left woods. inside = meters past the uneven edge ----
    def inside(x, y):
        return np.where(np.asarray(y) < L.WOODS_LEFT_END + 12, L.PAVED_L - x - L.woods_edge_left(y), -99)

    def back(y):
        return 132 + 14 * L.wave(y, 21, 130, 57, 31)

    ramp = lambda a, b, v: np.clip((v - a) / (b - a), 0, 1)
    end = lambda x, y: (L.PAVED_L - x < back(y)) * 1.0
    dark = lambda x, y: blobs(x, y, 31, 34)  # > 0: firs, < 0: leafless trees
    gaps = lambda x, y: blobs(x, y, 32, 20)
    area = (L.PAVED_L - 160, L.PAVED_L - 4, L.Y0, L.WOODS_LEFT_END + 12)

    def pick(near_fir, near_bare):
        def one(x, y):
            chance = 0.5 + 0.75 * float(dark(x, y)) + 0.10 * min(float(inside(x, y)) / 20 - 1, 1)
            group = near_fir if rnd.random() < chance else near_bare
            return group[rnd.integers(len(group))]
        return one

    s = lambda x, y: inside(x, y)
    front = spread(rnd, 9000, area, lambda x, y: ramp(1, 9, s(x, y)) * (s(x, y) < 32) * end(x, y) * np.clip(1.15 + 1.5 * gaps(x, y), 0.04, 1), lambda x, y: 4.6 - 1.5 * gaps(x, y))
    put(pick(firs, bares), front, (0.72, 1.24), (0.75, 1.15), lean=2.2)
    deep = spread(rnd, 9000, area, lambda x, y: (s(x, y) >= 34) * end(x, y) * np.clip(1.4 + 1.6 * gaps(x, y), 0.1, 1), lambda x, y: 9.6 - 1.4 * gaps(x, y))
    put(pick(deep_fir, deep_bare), deep, (0.85, 1.2), (0.5, 0.85), lie=True, sink=0.25)
    put(sapling + sapling + young_fir, spread(rnd, 5000, area, lambda x, y: ramp(-3, 3, s(x, y)) * (1 - ramp(12, 34, s(x, y))) * np.clip(0.35 + 0.9 * blobs(x, y, 33, 15), 0, 1), 2.6), (0.5, 1.12), (0.8, 1.2), lean=3)
    put(shrubs, spread(rnd, 6000, area, lambda x, y: ramp(-6, 1, s(x, y)) * (1 - 0.8 * ramp(8, 30, s(x, y))) * (s(x, y) < 40) * np.clip(0.4 + 0.9 * blobs(x, y, 34, 12), 0, 1), 1.9), (0.5, 1.15), (0.8, 1.2), lean=4)
    put(brambles, spread(rnd, 6000, area, lambda x, y: ramp(-8, -1, s(x, y)) * (1 - ramp(5, 24, s(x, y))) * np.clip(0.35 + 1.0 * blobs(x, y, 35, 13), 0, 1), 2.0), (0.6, 1.25), (0.75, 1.1), lie=True)
    put(grass + weeds, spread(rnd, 5000, area, lambda x, y: ramp(-16, -3, s(x, y)) * (1 - ramp(1, 8, s(x, y))) * np.clip(0.3 + 0.9 * blobs(x, y, 36, 14), 0, 0.9), 2.2), (0.7, 1.25), (0.8, 1.15), lie=True)

    # ---- separate groups of trees ----
    for n, (cx, cy, rx, ry, per, kind) in enumerate(L.COPSES):
        distant = cx > 150 or cy > 640 or cx < -120
        want = math.pi * rx * ry * per / 100

        def body(x, y):
            r = np.hypot((x - cx) / rx, (y - cy) / ry) + 0.28 * blobs(x, y, 60 + n, max(rx, 10) * 0.8)
            return 1 - ramp(0.7, 1.15, r)

        box = (cx - rx * 1.3, cx + rx * 1.3, cy - ry * 1.3, cy + ry * 1.3)
        main, other = (firs, bares) if kind == "fir" else (bares, firs + young_fir)
        deep_main, deep_other = (deep_fir, deep_bare) if kind == "fir" else (deep_bare, deep_fir)
        choose = lambda a, b: lambda x, y: (a if rnd.random() < 0.82 else b)[rnd.integers(2)]
        if distant:
            spots = spread(rnd, 3000, box, body, 8.5)[:max(int(want / 4.2), 3)]
            put(choose(deep_main, deep_other), spots, (0.72, 1.15), (0.6, 0.95), lie=True, sink=0.2)
        else:
            put(choose(main, other), spread(rnd, 700, box, body, 3.4)[:max(round(want), 3)], (0.6, 1.12), (0.8, 1.15), lean=2.5)
        if cy < 640:
            put(shrubs + sapling + brambles, spread(rnd, 500, box, lambda x, y: body(x, y) * 0.8, 2.4)[:int(6 + want * 0.8)], (0.45, 1.05), (0.8, 1.15), lean=3)
            put(grass + weeds, spread(rnd, 500, box, lambda x, y: body(x, y) * 0.8, 2.2)[:int(8 + want * 0.6)], (0.7, 1.2), lie=True)

    # ---- right bank, ditches, ramps ----
    d = outside
    right = (L.PAVED_R + 1, L.PAVED_R + 60, -40, 215)
    put(bares + sapling, spread(rnd, 260, right, lambda x, y: ramp(9, 20, d(x)) * np.clip(0.15 + 0.8 * blobs(x, y, 41, 30), 0, 1), lambda x, y: 6)[:16], (0.55, 1.0), lean=3)
    put(shrubs + brambles + sapling[1:], spread(rnd, 900, right, lambda x, y: ramp(5, 11, d(x)) * np.clip(0.75 * blobs(x, y, 42, 17), 0, 1), 2.1)[:90], (0.4, 1.0), lean=3)
    put(grass + weeds, spread(rnd, 3000, right, lambda x, y: ramp(1.5, 4, d(x)) * (1 - ramp(22, 50, d(x))) * np.clip(0.35 + 0.85 * blobs(x, y, 43, 13), 0, 1), 1.7)[:620], (0.6, 1.2), lie=True)

    def ditch(x0, x1, y0, y1, seed, tries, bushes, tufts):
        box = (x0, x1, y0, y1)
        put(shrubs + brambles, spread(rnd, tries, box, lambda x, y: np.clip(-0.1 + 0.9 * blobs(x, y, seed, 22), 0, 1), 2.0)[:bushes], (0.35, 0.95), lean=3)
        put(weeds + grass, spread(rnd, tries * 2, box, lambda x, y: np.clip(0.2 + 0.9 * blobs(x, y, seed + 1, 12), 0, 1), 1.7)[:tufts], (0.6, 1.25), lie=True)

    ditch(L.PAVED_R + 9, L.PAVED_R + 19, 205, 480, 44, 800, 60, 170)
    ditch(L.PAVED_R + 3.5, L.PAVED_R + 24, 470, 640, 46, 800, 55, 130)
    ditch(L.PAVED_L - 22, L.PAVED_L - 6, 330, 660, 48, 1100, 80, 200)
    for sign in (-1, 1):  # sides of the earth ramps that carry the bridge road
        cx = L.BRIDGE_X[1] if sign > 0 else L.BRIDGE_X[0]
        a, b = sorted((cx + sign * 5, cx + sign * 95))
        put(shrubs + brambles + sapling, spread(rnd, 700, (a, b, L.BRIDGE_Y - 26, L.BRIDGE_Y + 26), lambda x, y: (np.abs(y - L.BRIDGE_Y) > 9) * np.clip(0.1 + 0.9 * blobs(x, y, 50 + sign, 16), 0, 1), 2.4)[:55], (0.45, 1.05), lean=3)
        put(grass, spread(rnd, 700, (a, b, L.BRIDGE_Y - 22, L.BRIDGE_Y + 22), lambda x, y: np.clip(0.2 + 0.9 * blobs(x, y, 52 + sign, 12), 0, 1), 2.0)[:80], (0.7, 1.2), lie=True)

    # ---- low grass by the guardrails and in the median, in uneven runs ----
    run = lambda seed: lambda x, y: np.clip(0.05 + 0.9 * blobs(x * 3, y, seed, 19), 0, 1)
    along = (-60, 760)
    put(verge, spread(rnd, 1500, (L.PAVED_R + 0.95, L.PAVED_R + 2.3, *along), run(54), 1.5)[:270], (0.7, 1.05), lie=True, turn=0, low=True, squash=0.62)
    put(verge, spread(rnd, 1500, (L.PAVED_L - 2.3, L.PAVED_L - 0.95, *along), run(55), 1.9)[:150], (0.7, 1.05), lie=True, turn=0, low=True, squash=0.62)
    for side in (-1, 1):
        a, b = sorted((L.BARRIER_X + side * 0.75, L.BARRIER_X + side * 1.4))
        put(verge, spread(rnd, 900, (a, b, *along), run(56 + side), 2.2)[:95], (0.5, 0.85), lie=True, turn=0, low=True, squash=0.6)

    # ---- far woods: uneven groups, all with their own distance, direction and height ----
    strips = [(-250, 520, 40), (-330, 330, 75), (-300, 690, 15), (-345, 120, 100), (-210, 960, -20), (-120, 1130, 12), (-340, 1010, 35), (-60, 1420, -8), (-230, 1320, 18),
              (355, 250, -80), (330, 520, -50), (395, 90, -95), (250, 700, -28), (370, 760, -48), (215, 1010, 14), (95, 1180, -10), (330, 1100, -30), (170, 1440, 10), (30, 1650, 4), (-420, 1500, 25), (430, 1480, -25)]
    for i, (x, y, turn) in enumerate(strips):
        for k in range(2):  # two loose layers, so the group has some depth when you pass it
            px, py = x + rnd.normal(0, 16) + k * 22, y + rnd.normal(0, 14) + k * 30
            put([far[(i + 2 * k) % 4]], [(px, py)], (0.62, 1.15) if y < 1000 else (0.9, 1.6), (0.75, 1.0), turn=math.radians(turn) + rnd.normal(0, 0.15), sink=0.6)

    # ---- check and report ----
    meshes = {ob.name: ob for ob, _, _ in placed}
    tris = {k: sum(len(p.vertices) - 2 for p in ob.data.polygons) for k, ob in meshes.items()}
    assert max(tris.values()) < 20000
    xs, ys = np.array([(x, y) for _, x, y in placed]).T
    on_road = (outside(xs) <= 0) & ((xs < L.MEDIAN[0]) | (xs > L.MEDIAN[1]))
    assert not on_road.any()
    many = {k: sum(ob.name == k for ob, _, _ in placed) for k in meshes}
    print("WOODS objects", len(placed), "meshes", len(meshes), "triangles", sum(tris[k] * many[k] for k in meshes), "cards", sum(meshes[k]["cards"] * many[k] for k in meshes))
    for k in meshes:
        print("  ", k, "x", many[k], "tris", tris[k], "cards", meshes[k]["cards"])
