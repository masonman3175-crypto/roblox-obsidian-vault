"""Road and shaped land for the highway preview. preview.py calls build(collection). Notes: land.md.
Rebuild the maps (needs raw/land/*.jpg, see land.md): blender -b --factory-startup -P land.py -- maps
Nothing here uses vertex colors: Roblox may ignore them under PBR maps. Blending is done with ragged see-through patches laid on the land."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, kit
from layout import *

MAPS = os.path.join(kit.HERE, "maps")
ROAD = os.path.join(kit.PROTO, "Road", "maps")
GRASS = os.path.join(kit.PROTO, "Roadside", "maps")
END = 1400.0  # past Y1 the same land goes on, coarser, until the hills take over
HAZE = 1700.0
LIMIT = 20000

# Resurfaced pieces: x0, x1, y0, y1, brightness
PATCHES = (
    (3.75, 7.5, 62, 148, 0.86), (-3.5, 0, 212, 243, 0.8), (0, 3.75, 318, 396, 1.1), (-7.75, 10.5, 462, 505, 0.84),
    (-30, -23.25, 96, 262, 0.88), (-19.5, -16, 14, 78, 1.1), (-16, -11.75, 372, 520, 0.85), (-7.75, 0, 640, 760, 1.08),
)
# Blocks of farm fields: x0, x1, y0, y1, columns, rows, lean (m sideways per m forward)
FIELDS = (
    (40, 420, 190, 420, 3, 2, -0.10), (95, 420, -150, 176, 3, 2, 0.06), (70, 420, 440, 556, 3, 1, 0.05),
    (60, 420, 606, 1000, 3, 3, -0.04), (55, 420, 1020, 1400, 3, 2, 0.03),
    (-420, -70, 432, 556, 3, 1, 0.08), (-420, -62, 606, 1000, 3, 3, 0.05), (-420, -60, 1020, 1400, 3, 2, -0.05),
)


# ---------- small math ----------
def noise(x, y, size, seed):
    """Smooth random bumps, 0 to 1, one bump about every `size` meters."""
    x, y = np.asarray(x, float) / size, np.asarray(y, float) / size
    i, j = np.floor(x), np.floor(y)
    u, v = x - i, y - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    h = lambda a, b: np.modf(np.abs(np.sin(a * 127.1 + b * 311.7 + seed * 74.7) * 43758.5453))[0]
    return (h(i, j) * (1 - u) + h(i + 1, j) * u) * (1 - v) + (h(i, j + 1) * (1 - u) + h(i + 1, j + 1) * u) * v


def outside(x):
    return np.where(x > (PAVED_L + PAVED_R) / 2, x - PAVED_R, PAVED_L - x)


def up(x, y):
    """Smooth surface direction of the land, eased toward straight up: the full tilt turns black where the eye just grazes a crest."""
    e = 0.4
    n = np.stack([ground(x - e, y) - ground(x + e, y), ground(x, y - e) - ground(x, y + e), np.full(np.shape(x), 3.4 * e)], -1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


def clip(poly, planes):
    """Cut a flat polygon (rows x, y, z) down to where a*x + b*y + c >= 0 for every plane."""
    for a, b, c in planes:
        out, s = [], [a * p[0] + b * p[1] + c for p in poly]
        for k in range(len(poly)):
            p, q, sp, sq = poly[k - 1], poly[k], s[k - 1], s[k]
            if (sp >= 0) != (sq >= 0):
                t = sp / (sp - sq)
                out.append([p[i] + (q[i] - p[i]) * t for i in range(3)])
            if sq >= 0:
                out.append(q)
        poly = out
        if len(poly) < 3:
            return []
    return poly


def hull(corners):
    """Planes of a convex shape."""
    c = np.asarray(corners, float)
    if np.sum(c[:, 0] * np.roll(c[:, 1], -1) - np.roll(c[:, 0], -1) * c[:, 1]) < 0:
        c = c[::-1]
    return [(p[1] - q[1], q[0] - p[0], (q[1] - p[1]) * p[0] - (q[0] - p[0]) * p[1]) for p, q in zip(c, np.roll(c, -1, 0))]


def turned(cx, cy, w, h, turn):
    """A rectangle's corners plus the function that maps it to one 0..1 picture."""
    c, s = np.cos(turn), np.sin(turn)
    corners = [(cx + a * w * c - b * h * s, cy + a * w * s + b * h * c) for a, b in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))]
    return corners, lambda x, y: (((x - cx) * c + (y - cy) * s) / w + .5, (-(x - cx) * s + (y - cy) * c) / h + .5)


def tiles(size, turn=0.0):
    c, s = np.cos(turn), np.sin(turn)
    return lambda x, y: ((x * c + y * s) / size, (-x * s + y * c) / size)


# ---------- materials ----------
def sky_low():
    """Average color just above the horizon of the sky in use, so far land melts into it."""
    if "low" not in sky_low.__dict__:
        im = bpy.data.images.load(os.path.join(kit.PROTO, "Sky", "pano.png"))
        im.scale(64, 64)
        c = np.array(im.pixels[:]).reshape(64, 64, 4)[33:35, :, :3].mean((0, 1))
        bpy.data.images.remove(im)
        sky_low.low = tuple(np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4))
    return sky_low.low


def look(name, color, normal=None, rough=None, tint=1.0, alpha=False, roughness=0.95, folder=MAPS):
    old = bpy.data.materials.get(name)
    if old:
        return old
    file = lambda f: f and os.path.join(folder, f + ".png")
    m = kit.material(name, file(color), file(normal), file(rough), (tint,) * 3 if np.isscalar(tint) else tint, alpha, roughness)
    m["overlay"] = alpha
    n, l, p = m.node_tree.nodes, m.node_tree.links, kit.shader(m)
    # Preview only: far things fade to the sky color, as Roblox Atmosphere will do. keep = e^-((distance / HAZE)^1.3)
    cam, a, b, c = n.new("ShaderNodeCameraData"), n.new("ShaderNodeMath"), n.new("ShaderNodeMath"), n.new("ShaderNodeMath")
    a.operation, b.operation, c.operation = "DIVIDE", "POWER", "POWER"
    a.inputs[1].default_value, b.inputs[1].default_value, c.inputs[0].default_value = HAZE, 1.3, 1 / np.e
    l.new(cam.outputs["View Distance"], a.inputs[0])
    l.new(a.outputs[0], b.inputs[0])
    l.new(b.outputs[0], c.inputs[1])
    keep, lost = n.new("ShaderNodeVectorMath"), n.new("ShaderNodeMath")
    keep.operation, lost.operation = "SCALE", "SUBTRACT"
    lost.inputs[0].default_value = 1
    base = p.inputs["Base Color"]
    if base.links:
        l.new(base.links[0].from_socket, keep.inputs[0])
    else:
        keep.inputs[0].default_value = base.default_value[:3]
    l.new(c.outputs[0], keep.inputs["Scale"])
    l.new(c.outputs[0], lost.inputs[1])
    l.new(keep.outputs[0], base)
    p.inputs["Emission Color"].default_value = (*sky_low(), 1)
    l.new(lost.outputs[0], p.inputs["Emission Strength"])
    return m


def surface(name, tint=1.0):
    """The land's opaque tiling grounds."""
    key = f"land {name} {tint}"
    if name == "dry":
        return look(key, "land_dry", "../../Roadside/maps/grass_normal", "../../Roadside/maps/grass_rough", tint)
    return look(key, f"land_{name}", f"land_{name}_normal", None, tint)


def patch(name, tint=1.0):
    return look(f"land {name} patch {tint}", f"land_{name}_patch", f"land_{name}_patch_normal", None, tint, True)


def edge_gravel():
    return look("land edge", "land_edge", "land_edge_normal", None, alpha=True)


def asphalt(level=1.0):
    return look(f"asphalt {level}", "asphalt_color", "asphalt_normal", "asphalt_rough", tuple(level * c / 255 for c in (156, 149, 139)), folder=ROAD)


# ---------- meshes ----------
class Batch:
    """Collects polygons that share one material and one 100 m piece, then makes one mesh of them."""

    def __init__(self, target):
        self.target, self.items = target, {}

    def add(self, name, mat, polys, uv, lift=0.0, flat=False):
        if not polys:
            return
        v, f, uvs, flats = self.items.setdefault((name, mat.name), ([], [], [], []))
        for poly in polys:
            f.append(range(len(v), len(v) + len(poly)))
            v.extend((p[0], p[1], p[2] + lift) for p in poly)
            uvs.extend(uv(p[0], p[1]) for p in poly)
            flats.extend([flat] * len(poly))

    def finish(self):
        for (name, mat), (v, f, uvs, flats) in self.items.items():
            part, first, tris = 0, 0, 0
            for k in range(len(f) + 1):
                if k == len(f) or tris + len(f[k]) - 2 > LIMIT - 1000:
                    a, b = f[first][0], f[k - 1][-1] + 1
                    ob = kit.mesh(f"{name} {part}" if part else name, v[a:b], [[i - a for i in q] for q in f[first:k]], bpy.data.materials[mat], uvs[a:b], self.target, True)
                    xy = np.array(v[a:b])
                    n = np.where(np.array(flats[a:b])[:, None], (0, 0, 1), up(xy[:, 0], xy[:, 1]))
                    ob.data.normals_split_custom_set_from_vertices(n)
                    if bpy.data.materials[mat].get("overlay"):  # thin layers must not shade the ground under them
                        ob.visible_shadow = ob.visible_diffuse = False
                    part, first, tris = part + 1, k, 0
                if k < len(f):
                    tris += len(f[k]) - 2


class Side:
    """The land on one side of the road for one 100 m piece, as triangles. Everything draped on it is cut out of these same
    triangles, so it can never sink in or float."""
    NEAR = np.array([-0.5, 0, .4, .8, 1.15, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 5.75, 6.4, 7.2, 8, 9, 10, 10.6, 11.4, 12.2, 13, 14, 15.5, 17, 19, 21.5, 24, 27, 30, 33, 36])
    MID = np.linspace(36, 114, 14)

    def __init__(self, sign, y0, steps):
        reach = X1 - PAVED_R if sign > 0 else PAVED_L - X0
        strips = [(self.NEAR, steps[0]), (self.MID, steps[1]), (np.linspace(114, reach, 18), steps[2])]
        self.verts, self.tris, n = [], [], 0
        for k, (ds, dy) in enumerate(strips):
            ys = np.linspace(y0, y0 + 100, round(100 / dy) + 1)
            d, y = np.meshgrid(ds, ys)
            x = PAVED_R + d if sign > 0 else PAVED_L - d
            z = ground(x, y)
            if k < 2:  # meet the coarser strip on its own straight edges, or there would be cracks
                coarse = np.linspace(y0, y0 + 100, round(100 / strips[k + 1][1]) + 1)
                z[:, -1] = np.interp(ys, coarse, ground(np.full(len(coarse), x[0, -1]), coarse))
            i = np.arange(len(ys) - 1)[:, None] * len(ds) + np.arange(len(ds) - 1) + n
            a, b, c, e = i.ravel(), i.ravel() + 1, i.ravel() + len(ds) + 1, i.ravel() + len(ds)
            t = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, e], 1)])
            self.verts.append(np.stack([x, y, z], -1).reshape(-1, 3))
            self.tris.append(t if sign > 0 else t[:, ::-1])
            n += x.size
        self.corner = np.concatenate(self.verts)[np.concatenate(self.tris)]  # triangles, 3 corners, xyz
        self.low, self.high = self.corner.min(1), self.corner.max(1)

    def cut(self, corners):
        """The land inside a convex shape, as polygons."""
        planes, c = hull(corners), np.asarray(corners, float)
        t = self.corner[np.all((self.high[:, :2] > c.min(0)) & (self.low[:, :2] < c.max(0)), 1)]
        if not len(t):
            return []
        side = np.stack([a * t[..., 0] + b * t[..., 1] + k for a, b, k in planes], -1)
        whole, gone = (side >= 0).all((1, 2)), (side < 0).all(1).any(1)
        polys = (tri if w else clip(tri, planes) for tri, w, g in zip(t.tolist(), whole, gone) if not g)
        return [p for p in polys if p]


def fields(rng):
    """Uneven four sided fields with a grass strip between them. (corners, crop, tint, row direction)"""
    out = []
    for x0, x1, y0, y1, nx, ny, lean in FIELDS:
        gx, gy = np.meshgrid(np.linspace(x0, x1, nx + 1), np.linspace(y0, y1, ny + 1))
        wide, long = (x1 - x0) / nx, (y1 - y0) / ny
        mid_x, mid_y = (gx > x0) & (gx < x1), (gy > y0) & (gy < y1)
        gx = gx + mid_x * (rng.uniform(-.22, .22, gx.shape) * wide + (gy - y0) * lean)
        gy = gy + mid_y * rng.uniform(-.16, .16, gy.shape) * long
        for j in range(ny):
            for i in range(nx):
                c = np.array([(gx[j + a, i + b], gy[j + a, i + b]) for a, b in ((0, 0), (0, 1), (1, 1), (1, 0))])
                mid = c.mean(0)
                c = mid + (c - mid) * (1 - rng.uniform(3, 7) / np.linalg.norm(c - mid, axis=1))[:, None]
                crop = ("plough", "wheat", "stubble", "green")[(i + 2 * j + len(out) // 5) % 4]
                rows = np.arctan2(c[3, 1] - c[0, 1], c[3, 0] - c[0, 0]) - np.pi / 2 + (np.pi / 2 if rng.random() < .35 else 0)
                out.append((c, crop, round(rng.uniform(.82, 1.0), 2), rows))
    return out


CROP_TILE = {"plough": 8.0, "wheat": 18.0, "stubble": 9.0, "green": 5.0}


def land(target):
    rng = np.random.default_rng(11)
    farm = fields(rng)
    batch = Batch(target)
    planes = [hull(f[0]) for f in farm]

    def in_field(x, y, pad):
        return any(all((a * x + b * y + c) / np.hypot(a, b) > -pad for a, b, c in p) for p in planes)

    by_bridge = lambda y0: y0 <= BRIDGE_Y + 20 and y0 + 100 >= BRIDGE_Y - 20
    starts = np.arange(Y0, END, 100)
    sides = {(sign, y0): Side(sign, y0, (1.25, 2.5, 5) if by_bridge(y0) else (2.5, 5, 10) if y0 < 700 else (5, 10, 20)) for y0 in starts for sign in (-1, 1)}
    label = lambda sign, y0: f"{'Right' if sign > 0 else 'Left'} {y0:.0f}"

    for y0 in starts:
        near_bridge = by_bridge(y0)
        for sign in (-1, 1):
            s, tag = sides[sign, y0], label(sign, y0)
            batch.add("Land " + tag, surface("dry"), s.corner[outside(s.corner[..., 0]).min(1) >= -1e-6].tolist(), tiles(3.0))
            for corners, crop, tint, rows in farm:
                batch.add(f"Field {tag}", surface(crop, tint), s.cut(corners), tiles(CROP_TILE[crop], rows), 0.03)

            count = [0]

            def lay(group, kind, tint, corners, uv, base):
                """Each patch lies a little higher than the last so overlapping ones never flicker."""
                count[0] += 1
                low, high = min(c[1] for c in corners), max(c[1] for c in corners)
                for y in starts[(starts < high) & (starts + 100 > low)]:  # a patch can lie across two pieces
                    batch.add(f"{group} {kind} {label(sign, y)}", patch(kind, tint), sides[sign, y].cut(corners), uv, base + 0.002 * (count[0] % 15))

            def spot(kind, x, y, w, h=None, tint=1.0, base=0.05):
                lay("Patch", kind, tint, *turned(x, y, w, h or w, rng.uniform(0, 6.3)), base)

            def place(d):
                return PAVED_R + d if sign > 0 else PAVED_L - d

            # Woods: dark leaf litter with a ragged edge.
            wooded = sign < 0 and y0 < WOODS_LEFT_END
            if wooded:
                stop = min(y0 + 100, WOODS_LEFT_END)
                for y in np.arange(y0, stop, 10):
                    e0, e1 = woods_edge_left(y) + 2, woods_edge_left(y + 10) + 2
                    corners = [(PAVED_L - e0, y), (PAVED_L - e1, y + 10), (X0, y + 10), (X0, y)]
                    batch.add("Woods floor " + tag, surface("forest"), s.cut(corners), tiles(4.0), 0.03)
                for y in np.arange(y0 + 1.5, stop, 3.0):
                    spot("forest", PAVED_L - woods_edge_left(y) - rng.uniform(-1.5, 2.5), y, rng.uniform(6, 11), tint=rng.choice((.85, 1.0)))
                if stop == WOODS_LEFT_END:
                    for x in np.arange(X0, PAVED_L - woods_edge_left(WOODS_LEFT_END), 7.0):
                        spot("forest", x, WOODS_LEFT_END + rng.uniform(-3, 4), rng.uniform(14, 24))
            for cx, cy, rx, ry, _, _ in COPSES:
                if (cx > 0) == (sign > 0) and y0 <= cy < y0 + 100:
                    size = max(7.0, 0.45 * (rx + ry) / 2)
                    for _ in range(int(3.2 * rx * ry * np.pi / size**2) + 3):
                        a, r, w, h, turn = rng.uniform(0, 6.3), np.sqrt(rng.random()), *rng.uniform(.9, 1.5, 2) * size, rng.uniform(0, 6.3)
                        lay("Patch", "forest", 1.0, *turned(cx + rx * r * np.cos(a), cy + ry * r * np.sin(a), w, h, turn), 0.085)

            # Short green grass along the verge, never the same width.
            for y in np.arange(y0, y0 + 100, 4.5):
                if rng.random() < .85:
                    spot("green", place(rng.uniform(1.6, 3.4)), y + rng.uniform(-2, 2), rng.uniform(4.5, 8), tint=rng.choice((.8, 1.0)), base=0.016)
            # Mixed ground on the banks and behind them.
            woods = woods_edge_left(np.clip(y0 + 50, Y0, 400)) if wooded else 999
            for reach, big, number in ((26, (5, 12), 34), (110, (12, 28), 26), (380, (30, 70), 18)):
                for _ in range(number):
                    d, y = rng.uniform(4, reach), rng.uniform(y0, y0 + 100)
                    if d > woods + 4 or in_field(place(d), y, 1.0):
                        continue
                    kind = rng.choice(("green", "dry", "soil"), p=(.5, .38, .12))
                    tint = {"green": (.75, .9, 1.0), "dry": (.62, .75, 1.25), "soil": (.9, 1.1, 1.3)}[kind][rng.integers(3)]
                    size = rng.uniform(*big) * (.5 if kind == "soil" else 1)
                    spot(kind, place(d), y, size, size * rng.uniform(.55, 1.3), tint)
            # Wet, dark ditch bottoms: only where the ground really dips.
            for y in np.arange(y0 + 1, y0 + 100, 3.0):
                d = np.arange(1.6, 16, .2)
                dip = (ground(place(d - 1.2), y) + ground(place(d + 1.2), y)) / 2 - ground(place(d), y)
                k = dip.argmax()
                if dip[k] > .12 and abs(y - BRIDGE_Y) > 14 and noise(sign * 50, y, 17, 9) > .45:
                    lay("Ditch", "soil", rng.choice((.8, 1.0)), *turned(place(d[k] + rng.uniform(-.7, .7)), y, rng.uniform(1.8, 4.2), rng.uniform(4, 9), rng.uniform(-.2, .2)), 0.08)
            # Bare earth on the bridge ramps.
            if near_bridge:
                for _ in range(26):
                    y = BRIDGE_Y + rng.choice((-1, 1)) * rng.uniform(7.5, 15)
                    spot(rng.choice(("soil", "green", "dry")), place(5.75 + rng.uniform(2, 90)), y, rng.uniform(4, 8))
            # Loose gravel over the edge of the asphalt. 10 m repeats, so pieces match.
            corners = [(place(-.4), y0), (place(1.6), y0), (place(1.6), y0 + 100), (place(-.4), y0 + 100)]
            batch.add("Edge " + tag, edge_gravel(), s.cut(corners), lambda x, y: ((outside(x) + .4) / 2, y / 10), 0.012)
    batch.finish()


def road(target):
    batch = Batch(target)
    quad = lambda x0, x1, y0, y1, z=0.0: [[x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z]]
    rng = np.random.default_rng(4)
    lines = sorted({PAVED_L, *MEDIAN, PAVED_R, *EDGE_LINES, *DASH_LINES})
    for y0 in np.arange(Y0, END, 100):
        cuts = sorted({y0, y0 + 100, *(v for p in PATCHES for v in p[2:4] if y0 < v < y0 + 100)})
        for a, b in zip(lines, lines[1:]):
            mid = (a + b) / 2
            if MEDIAN[0] < mid < MEDIAN[1]:
                batch.add(f"Median {y0:.0f}", surface("gravel", .8), [quad(a, b, y0, y0 + 100)], tiles(2.0), 0, True)
                continue
            shoulder = mid < EDGE_LINES[0] or mid > EDGE_LINES[-1] or EDGE_LINES[1] < mid < EDGE_LINES[2]
            for c, e in zip(cuts, cuts[1:]):
                level = next((p[4] for p in PATCHES if p[0] < mid < p[1] and p[2] < (c + e) / 2 < p[3]), 1.05 if shoulder else 1.0)
                shift = 0.0 if level in (1.0, 1.05) else level * 7
                batch.add(f"Road {'Player' if mid > BARRIER_X else 'Opposing'} {y0:.0f}", asphalt(level), [quad(a, b, c, e)], lambda x, y: ((x + shift) / 2, (y + shift) / 2), 0, True)
            if not shoulder:  # tire paths, one strip per lane
                batch.add(f"Wear {y0:.0f}", look("tire wear", "land_wear", alpha=True, roughness=.8), [quad(a, b, y0, y0 + 100)], lambda x, y: ((x - a) / (b - a), y / 50 + mid * .37), 0.003, True)
        # Low weeds and dirt in the median, never a clean line.
        flat = quad(MEDIAN[0] - .15, MEDIAN[1] + .15, y0, y0 + 100)
        for k in range(46):
            corners, uv = turned(BARRIER_X + rng.choice((-1, 1)) * rng.uniform(.5, 1.5), rng.uniform(y0, y0 + 100), rng.uniform(1.2, 2.4), rng.uniform(3, 9), rng.uniform(-.08, .08))
            piece = clip(flat, hull(corners))
            kind = rng.choice(("green", "dry", "soil"), p=(.45, .35, .2))
            batch.add(f"Median {kind} {y0:.0f}", patch(kind, rng.choice((.75, 1.0))), [piece] if piece else [], uv, .012 + .001 * k, True)
        for x, way in ((MEDIAN[0], -1), (MEDIAN[1], 1)):  # gravel spilling onto the inner edges
            strip = quad(*sorted((x + way * .4, x - way * 1.6)), y0, y0 + 100)
            batch.add(f"Edge median {y0:.0f}", edge_gravel(), [strip], lambda x_, y: ((.4 - way * (x_ - x)) / 2, y / 10 + .37), .009, True)
    tar = look("tar seam", None, tint=.018, roughness=.6)
    for x0, x1, a, b, _ in PATCHES:  # sealed joints around the resurfaced pieces
        for q in ((x0, x1, a - .015, a + .015), (x0, x1, b - .015, b + .015), (x0 - .02, x0 + .02, a, b), (x1 - .02, x1 + .02, a, b)):
            batch.add("Seams", tar, [quad(*q)], tiles(1), .005, True)
    paint = look("road paint", "land_paint", alpha=True, roughness=.7)
    for x in EDGE_LINES:
        for y in np.arange(Y0, END, 50):
            batch.add("Paint solid", paint, [quad(x - .15, x + .15, y, y + 50)], lambda x_, y_: ((x_ - x) / .3 + .5, y_ / 6.25), .01, True)
    for x in DASH_LINES:
        for y in np.arange(Y0, END, 18):
            skip = rng.random()
            batch.add("Paint dashes", paint, [quad(x - .075, x + .075, y, y + 6)], lambda x_, y_: ((x_ - x) / .15 + .5, (y_ - y) / 6 + skip), .01, True)
    batch.finish()


def bridge_road(target):
    """Small asphalt road up both ramps. Stays above the land, with gravel sides that run down into it."""
    for sign in (-1, 1):
        off = np.concatenate([np.arange(0, 200, 5), np.arange(200, 381, 15)])
        x = BRIDGE_X[1] + off if sign > 0 else BRIDGE_X[0] - off
        high = ground(x[:, None], BRIDGE_Y + np.linspace(-4.4, 4.4, 9)).max(1) + np.interp(off, (0, 6, 150, 200), (.01, .08, .08, .3))
        across, drop = (-5.2, -3.0, 3.0, 5.2), (-.75, 0, 0, -.75)
        for k in range(3):
            v = [(px, BRIDGE_Y + across[c], h + drop[c]) for px, h in zip(x, high) for c in (k, k + 1)]
            f = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1)[::sign] for i in range(len(x) - 1)]
            kit.mesh(f"Bridge road {'R' if sign > 0 else 'L'}{k}", v, f, asphalt(.82) if k == 1 else surface("gravel", .8), [(p[0] / 2, p[1] / 2) for p in v], target, True)


# ---------- far away ----------
FAR = (-2100.0, 2100.0, -1650.0, 3400.0)


def far_woods(x, y):
    return smooth(.5, .58, .65 * noise(x, y, 420, 31) + .35 * noise(x, y, 150, 32))


def far_height(x, y):
    out = np.hypot(np.maximum(np.abs(x) - X1, 0), np.maximum(np.maximum(Y0 - y, y - END), 0))
    hills = 6 + 46 * noise(x, y, 640, 21) ** 1.5 + 16 * noise(x, y, 260, 22) + 50 * smooth(900, 1700, out) * noise(x, y, 900, 23)
    return ground(x, y) * (1 - smooth(0, 500, out)) + smooth(60, 800, out) * hills + smooth(120, 300, out) * 9 * far_woods(x, y)


def far(target):
    """Hills out to the horizon with one baked color map, plus ragged tree lines standing on them."""
    x0, x1, y0, y1 = FAR
    gx, gy = np.arange(x0, x1 + 1, 60), np.arange(y0, y1 + 1, 50)
    m = look("land far", "land_far")
    for i0 in range(0, len(gx) - 1, 35):
        for j0 in range(0, len(gy) - 1, 34):
            xs, ys = np.meshgrid(gx[i0:i0 + 36], gy[j0:j0 + 35])
            w = xs.shape[1]
            f = [(j * w + i, j * w + i + 1, j * w + w + i + 1, j * w + w + i) for j in range(xs.shape[0] - 1) for i in range(w - 1)
                 if not (X0 <= xs[j, i] < X1 and Y0 <= ys[j, i] < END)]
            v = np.stack([xs, ys, far_height(xs, ys)], -1).reshape(-1, 3)
            kit.mesh(f"Far land {i0} {j0}", v, f, m, np.stack([(v[:, 0] - x0) / (x1 - x0), (v[:, 1] - y0) / (y1 - y0)], 1), target, True)
    rng = np.random.default_rng(5)
    dark = look("far trees", None, tint=(.022, .025, .021), roughness=1)
    v, f = [], []
    for _ in range(900):
        x, y = rng.uniform(-1900, 1900), rng.uniform(-900, 3000)
        out = max(abs(x) - X1, Y0 - y, y - END)
        if not 130 < out < 1500 or not .3 < far_woods(x, y) < .97:
            continue
        turn, n = np.arctan2(y - 500, x) + np.pi / 2 + rng.normal(0, .35), rng.integers(16, 60)
        step = np.cumsum(rng.uniform(2.5, 6, n))
        bend = turn + np.linspace(-.3, .3, n) * rng.uniform(-1, 1)
        px, py = x + step * np.cos(bend), y + step * np.sin(bend)
        ends = np.minimum(np.minimum(np.arange(n), np.arange(n)[::-1]) / 4, 1)
        top = (rng.uniform(11, 17) + 3 * np.sin(step / 23 + turn) + rng.uniform(-3.5, 3.5, n)) * (.25 + .75 * ends)
        base, k = far_height(px, py), len(v)
        v += list(zip(px, py, base - 6)) + list(zip(px, py, base + top))
        f += [(k + i, k + i + 1, k + n + i + 1, k + n + i) for i in range(n - 1)]
        if len(f) > 9000:
            kit.mesh("Far trees", v, f, dark, None, target)
            v, f = [], []
    kit.mesh("Far trees", v, f, dark, None, target)


def build(collection):
    road(collection)
    land(collection)
    bridge_road(collection)
    far(collection)
    for ob in collection.objects:
        tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
        assert tris < LIMIT, (ob.name, tris)
        if ob.name.startswith("Land "):  # the land may never come up through the asphalt
            x, y, z = np.array([p.co for p in ob.data.vertices]).T
            assert outside(x).min() > -1e-3 and np.abs(z[outside(x) < 1e-3]).max() < 1e-6, ob.name


# ---------- maps ----------
def make_maps():
    N = 1024
    rng = np.random.default_rng(3)
    fy, fx = np.fft.fftfreq(N)[:, None], np.fft.fftfreq(N)[None, :]
    os.makedirs(MAPS, exist_ok=True)

    def load(path):
        im = bpy.data.images.load(path)
        im.colorspace_settings.name = "Non-Color"
        w, h = im.size
        return np.array(im.pixels[:], np.float32).reshape(h, w, 4)[..., :3]

    def raw(name, kind):
        return load(os.path.join(kit.RAW, "land", f"{name}_{kind}.jpg"))

    def save(name, a, alpha=None):
        h, w = a.shape[:2]
        im = bpy.data.images.new(name, w, h, alpha=alpha is not None)
        im.pixels.foreach_set(np.clip(np.dstack([a, np.ones((h, w)) if alpha is None else alpha]), 0, 1).astype(np.float32).ravel())
        im.filepath_raw, im.file_format = os.path.join(MAPS, f"land_{name}.png"), "PNG"
        im.save()

    def blur(a, r):
        return np.fft.ifft2(np.fft.fft2(a) * np.exp(-(fx**2 + fy**2) * (np.pi * r) ** 2)).real

    def cloud(across, along=None):
        """Seamless noise, average 0, spread 1. Sizes in pixels."""
        n = np.fft.ifft2(np.fft.fft2(rng.standard_normal((N, N))) * np.exp(-((fx * across) ** 2 + (fy * (along or across)) ** 2) * 4)).real
        return (n - n.mean()) / n.std()

    def even(a, rgb, keep):
        """Remove big blotches (they give the repeat away), then set the average color. keep = how much of the scan's own color stays."""
        a = a / np.maximum(blur(a.mean(2), 110), .02)[..., None]
        grey = a.mean(2, keepdims=True)
        return (grey / grey.mean() * (1 - keep) + a / a.mean((0, 1)) * keep) * np.array(rgb) / 255

    def shrink(a, k):
        return np.tile(a.reshape(N // k, k, N // k, k, 3).mean((1, 3)), (k, k, 1))

    def half(a):
        return a.reshape(512, 2, 512, 2, 3).mean((1, 3))

    def bumps(h):  # height in pixels to a normal map (green = up)
        gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2
        n = np.dstack([-gx, -gy, np.ones((N, N))])
        return n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5

    v, u = np.mgrid[0:N, 0:N] / N
    scan = load(os.path.join(GRASS, "grass_color.png"))
    color = {"dry": even(scan, (122, 112, 86), .5), "green": even(raw("leafy_grass", "diff"), (100, 98, 74), .4),
             "soil": even(raw("brown_mud_02", "diff"), (88, 76, 62), .7), "forest": even(raw("forest_leaves_03", "diff"), (66, 55, 43), .75)}
    normal = {"dry": load(os.path.join(GRASS, "grass_normal.png")), "green": raw("leafy_grass", "nor"),
              "soil": raw("brown_mud_02", "nor"), "forest": raw("forest_leaves_03", "nor")}
    gravel = even(raw("gravel_stones", "diff"), (112, 108, 101), .6)
    save("dry", color["dry"])
    for name in ("green", "forest"):
        save(name, color[name])
        save(name + "_normal", normal[name])
    save("gravel", gravel)
    save("gravel_normal", raw("gravel_stones", "nor"))

    for name, tile in color.items():  # one ragged patch, the ground picture repeated 4 x 4 inside it
        c, r = shrink(tile, 4), np.hypot(u - .5, v - .5) * 2
        edge = 1.0 - r + .2 * cloud(260) + .1 * cloud(90) + .06 * cloud(30) + .5 * (c.mean(2) / c.mean() - 1)
        save(name + "_patch", c * (1 + .06 * cloud(120))[..., None], smooth(.12, .5, edge) * smooth(1.0, .88, r))
        n = shrink(normal[name], 4) * 2 - 1
        n[..., :2] *= 1.6  # shrunk normal maps go flat, bring some back
        save(name + "_patch_normal", half(n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5))

    # Plough: 8 m tile, 20 furrows, broken clods.
    clod = shrink(color["soil"], 4)
    h = (.5 + .5 * np.sin(2 * np.pi * (u * 20 + .08 * cloud(90, 300)))) * (1 + .25 * cloud(14)) + .22 * cloud(7)
    save("plough", clod * (.62 + .5 * np.clip(h, 0, 1.3))[..., None])
    save("plough_normal", bumps(h * 5))
    # Winter wheat: 18 m tile, 72 thin rows, one pair of tractor tracks.
    row = .5 + .5 * np.sin(2 * np.pi * (u * 72 + .06 * cloud(60, 200)))
    track = sum(np.exp(-((u - c + .0012 * cloud(40, 200)) / .011) ** 2) for c in (.45, .55))
    cover = np.clip(smooth(.1, .75, row) * .75 + .22 + .14 * cloud(70) + .12 * cloud(5), 0, 1) * (1 - .9 * np.clip(track, 0, 1))
    leaf = np.array((78, 92, 50)) / 255 * (1 + .12 * cloud(4))[..., None]
    save("wheat", clod * (1 - cover[..., None]) + leaf * cover[..., None])
    save("wheat_normal", bumps(cover * 2))
    # Stubble: 9 m tile, 60 rows of cut straw over soil.
    row = .5 + .5 * np.sin(2 * np.pi * (u * 60 + .05 * cloud(50, 160)))
    cover = np.clip(row * .6 + .3 + .05 * cloud(80) + .16 * cloud(4, 8), 0, 1)
    save("stubble", clod * (1 - cover[..., None]) + shrink(even(scan, (140, 126, 95), .4), 4) * cover[..., None])
    save("stubble_normal", bumps(cover * 2))

    # Gravel edge strip: 2 m across (0.4 m of it on the asphalt), 10 m long.
    along = lambda a: np.concatenate([a.reshape(N // 4, 4, N, 3).mean(1)] * 4)  # keeps the stones about round
    g = along(gravel)
    left, right = .2 + .045 * cloud(200, 70) + .02 * cloud(40, 14), .62 + .13 * cloud(200, 60) + .05 * cloud(50, 18)
    grain = .5 * (g.mean(2) / g.mean() - 1) + .16 * cloud(5, 2)
    alpha = smooth(-.05, .09, u - left + .1 * grain) * smooth(-.08, .25, right - u + .3 * grain) * smooth(0, .04, u) * smooth(1, .95, u)
    dirt = np.array((96, 86, 72)) / 255 * (g.mean(2) / g.mean())[..., None]
    mix = np.clip(.35 + .3 * cloud(160, 50) + .5 * (u - .4), 0, 1)[..., None]
    save("edge", (g * (1 - mix) + dirt * mix) * .92, alpha)
    save("edge_normal", half(along(raw("gravel_stones", "nor"))))

    # Tire paths: one lane wide, 50 m long. Two soft darker bands, thin long streaks, a faint oil line in the middle.
    bands = sum(np.exp(-((u - c + .012 * cloud(300, 200)) / .085) ** 2) for c in (.27, .73))
    a = .08 * bands * (1 + .3 * cloud(50, 300)) + .03 * np.exp(-((u - .5) / .06) ** 2) + .022 * cloud(16, 500)
    save("wear", np.full((N, N, 3), .1), np.clip(a, 0, .3) * smooth(0, .06, u) * smooth(1, .94, u))

    # Paint: 6 m long, slightly rubbed off, edges not perfectly sharp.
    side = u + .012 * cloud(150, 4)
    alpha = .93 * smooth(.35, .75, .9 + .13 * cloud(40, 1.5) + .2 * cloud(500, 40)) * smooth(0, .05, side) * smooth(1, .95, side)
    save("paint", np.array((186, 187, 183)) / 255 * (.97 + .04 * cloud(300, 12))[..., None], alpha)

    # Far land color: fields, hedges and woods seen from hundreds of meters away.
    x, y = FAR[0] + u * (FAR[1] - FAR[0]), FAR[2] + v * (FAR[3] - FAR[2])
    lx, ly = (x + .25 * y + 60 * noise(x, y, 500, 41)) / 210, (y - .2 * x + 60 * noise(x, y, 500, 42)) / 160
    i, j = np.floor(lx), np.floor(ly)
    crops = np.array([(122, 112, 86), (84, 72, 59), (92, 98, 62), (84, 90, 56), (130, 118, 90), (104, 102, 70)]) / 255
    c = crops[(i * 7 + j * 13 + i * j * 5).astype(int) % 6] * (.92 + .16 * noise(x, y, 45, 43))[..., None]
    hedge = np.minimum(.5 - np.abs(lx - i - .5), .5 - np.abs(ly - j - .5)) < .025
    c = np.where(hedge[..., None], np.array((60, 60, 42)) / 255, c)
    w = far_woods(x, y)[..., None]
    save("far", c * (1 - w) + np.array((44, 46, 37)) / 255 * w)


if __name__ == "__main__" and sys.argv[-1] == "maps":
    make_maps()
