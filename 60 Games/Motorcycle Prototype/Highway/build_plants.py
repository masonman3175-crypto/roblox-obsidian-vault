# blender -b raw/fir_tree_01/fir_tree_01.blend -P build_plants.py -- [only,these,atlases]
# Renders the plant cutouts into four 1k pictures, maps/wood_*.png. What sits where is woods.CELLS.
# Firs: Poly Haven fir_tree_01 (CC0). Bark: Poly Haven (CC0). Every leafless tree, shrub, bramble and grass is grown here.
import bpy, math, os, random, sys
import numpy as np
from mathutils import Quaternion, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from woods import CELLS, MAPS, SHEET_H

only = sys.argv[sys.argv.index("--") + 1].split(",") if "--" in sys.argv else ["firs", "bares", "brush", "far"]
sc = bpy.context.scene
firs = {}
for o in list(bpy.data.objects):
    if o.type == "MESH" and o.name.endswith("LOD1") and o.dimensions.z > 8:
        firs[o.name[len("fir_tree_01_")]] = o
        o.location = (0, 0, 0)
        o.hide_render = True
    else:
        bpy.data.objects.remove(o)
print("FIRS", {k: tuple(round(d, 1) for d in o.dimensions) for k, o in firs.items()})


def flat(name, color):
    return kit.material("plant_" + name, tint=color, roughness=1)


BARK = flat("bark", (0.075, 0.062, 0.052))
TWIG = flat("twig", (0.085, 0.060, 0.047))
LEAF = [flat("leaf1", (0.13, 0.062, 0.028)), flat("leaf2", (0.095, 0.052, 0.028)), flat("leaf3", (0.16, 0.088, 0.042))]
STRAW = [flat("straw1", (0.20, 0.145, 0.082)), flat("straw2", (0.26, 0.195, 0.118)), flat("straw3", (0.13, 0.092, 0.052)), flat("straw4", (0.085, 0.085, 0.043))]


class Plant:
    """Thin tapered tubes and small leaves, collected into one mesh."""

    def __init__(self, seed):
        self.rnd, self.v, self.f, self.m = random.Random(seed), [], [], []

    def tube(self, pts, radii, mat):
        base = len(self.v)
        for i, (p, r) in enumerate(zip(pts, radii)):
            way = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            a = way.orthogonal().normalized()
            b = way.cross(a)
            self.v += [p + (a * math.cos(t) + b * math.sin(t)) * r for t in (0, 2.094, 4.189)]
        for i in range(len(pts) - 1):
            for k in range(3):
                q, n = base + i * 3, (k + 1) % 3
                self.f.append((q + k, q + n, q + 3 + n, q + 3 + k))
                self.m.append(mat)

    def leaf(self, at, size, mat):
        a = Vector([self.rnd.gauss(0, 1) for _ in range(3)]).normalized() * size
        b = a.orthogonal().normalized() * size * 0.5
        n = len(self.v)
        self.v += [at, at + a * 0.5 + b, at + a, at + a * 0.5 - b]
        self.f.append((n, n + 1, n + 2, n + 3))
        self.m.append(mat)

    def grow(self, at, way, length, radius, kids, wobble=0.1, lift=0.07, spread=(28, 58), start=0.2, thin=0.0045, leaves=0.0):
        """kids: how many side branches on this level, then the next. Same idea as Roadside/build_trees.py."""
        rnd, n = self.rnd, 8 if len(kids) > 2 else 5
        pts = [at.copy()]
        for _ in range(n):
            way = (way + Vector([rnd.gauss(0, wobble) for _ in range(3)]) + Vector((0, 0, lift))).normalized()
            pts.append(pts[-1] + way * length / n)
        self.tube(pts, [max(radius * (1 - 0.85 * i / n), thin) for i in range(n + 1)], 0 if radius > 0.02 else 1)
        if len(kids) < 2 and leaves:
            for p in pts[1:]:
                if rnd.random() < leaves:
                    self.leaf(p, rnd.uniform(0.05, 0.1), 2 + rnd.randrange(3))
        if not kids:
            return
        for _ in range(kids[0]):
            t = rnd.uniform(start, 1)
            j = min(int(t * n), n - 1)
            way = (pts[j + 1] - pts[j]).normalized()
            axis = way.cross(Vector([rnd.gauss(0, 1) for _ in range(3)])).normalized()
            turned = Quaternion(axis, math.radians(rnd.uniform(*spread))) @ way
            self.grow(pts[j].lerp(pts[j + 1], t * n - j), turned, length * rnd.uniform(0.28, 0.5) * (1.2 - 0.6 * t),
                      radius * (1 - 0.8 * t) * 0.6 + 0.002, kids[1:], wobble * 1.25, lift, spread, 0.2, thin, leaves)

    def blade(self, x, y, tall, lean, wide, mat, yaw):
        n, c, s = len(self.v), math.cos(yaw), math.sin(yaw)
        for k in range(6):
            t = k / 5
            r, z, w = lean * tall * t * t, tall * t * (1 - 0.35 * min(abs(lean), 1.6) * t), wide * (1 - 0.9 * t)
            self.v += [Vector((x + r * c - w, y + r * s, z)), Vector((x + r * c + w, y + r * s, z))]
        for k in range(5):
            self.f.append((n + 2 * k, n + 2 * k + 1, n + 2 * k + 3, n + 2 * k + 2))
            self.m.append(mat)

    def done(self, mats=None):
        me = bpy.data.meshes.new("plant")
        me.from_pydata(self.v, [], self.f)
        for m in mats or [BARK, TWIG, *LEAF]:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", self.m)
        ob = bpy.data.objects.new("plant", me)
        ob.hide_render = True
        sc.collection.objects.link(ob)
        return ob


UP = Vector((0, 0, 1))


def bare_tree(seed, height, kids, spread, start, wobble):
    p = Plant(seed)
    p.grow(Vector((0, 0, -0.2)), UP, height * 0.88, height * 0.0125, kids, wobble, 0.09, spread, start, 0.0075)
    return p.done()


def limb(seed, leaves=0.0):
    p = Plant(seed)
    p.grow(Vector((0, 0, 0)), UP, 4.0, 0.035, (13, 7, 5, 3), 0.045, 0.03, (28, 55), 0.12, 0.006, leaves)
    return p.done()


def shrub(seed, height, stems, leaves=0.0, lean=0.55):
    p = Plant(seed)
    for _ in range(stems):
        a, out = p.rnd.uniform(0, 6.28), p.rnd.uniform(0.05, lean)
        way = Vector((math.cos(a) * out, math.sin(a) * out, 1)).normalized()
        p.grow(Vector((math.cos(a) * 0.12, math.sin(a) * 0.12, -0.05)), way, height * p.rnd.uniform(0.6, 0.98), 0.014, (8, 5, 3), 0.09, 0.05, (20, 50), 0.15, 0.0045, leaves)
    return p.done()


def bramble(seed):
    """Arching stems that fall back down, a few dead leaves, dry grass in the feet."""
    p = Plant(seed)
    rnd = p.rnd
    for _ in range(95):
        a, x = rnd.uniform(0, 6.28), rnd.gauss(0, 0.42)
        reach, top = rnd.uniform(0.4, 1.0), rnd.uniform(0.35, 1.15) * math.exp(-x * x * 0.8)
        pts = []
        for k in range(9):
            t = k / 8
            pts.append(Vector((x + math.cos(a) * reach * t + rnd.gauss(0, 0.015), math.sin(a) * reach * t, top * math.sin(math.pi * min(t * 0.93 + 0.02, 1)) + rnd.gauss(0, 0.012))))
        p.tube(pts, [0.0075 * (1 - 0.5 * k / 8) for k in range(9)], 1)
        for q in pts[2:]:
            for _ in range(3):
                if rnd.random() < 0.6:
                    p.leaf(q + Vector([rnd.gauss(0, 0.05) for _ in range(3)]), rnd.uniform(0.05, 0.1), 2 + rnd.randrange(3))
    for _ in range(420):
        p.blade(rnd.gauss(0, 0.62), rnd.gauss(0, 0.3), rnd.uniform(0.1, 0.45), rnd.gauss(0, 0.8), 0.004, 5 + rnd.randrange(4), rnd.uniform(0, 6.28))
    return p.done([BARK, TWIG, *LEAF, *STRAW])


def tuft(seed, count, tall, wide):
    p = Plant(seed)
    rnd = p.rnd
    for _ in range(count):
        x = rnd.gauss(0, wide)
        p.blade(x, rnd.gauss(0, wide), min(rnd.lognormvariate(math.log(tall * 0.55), 0.35), tall * 1.05), rnd.gauss(x * 1.6, 0.42), rnd.uniform(0.0018, 0.0042), rnd.choice((0, 0, 1, 1, 2, 2, 3)), rnd.uniform(-0.6, 0.6))
    return p.done(STRAW)


def weeds(seed, heads):
    """Tall dead stalks with seed heads, like dock, tansy and hogweed in winter."""
    p = Plant(seed)
    rnd = p.rnd
    for _ in range(heads):
        x, h = rnd.gauss(0, 0.2), rnd.uniform(0.6, 1.3)
        pts = [Vector((x + rnd.gauss(0, 0.012) * k + x * 0.25 * k / 7, rnd.gauss(0, 0.02), h * k / 7)) for k in range(8)]
        p.tube(pts, [0.006 * (1 - 0.06 * k) for k in range(8)], rnd.choice((0, 2)))
        for q in pts[3:]:
            for _ in range(2):
                tip = q + Vector((rnd.uniform(-0.16, 0.16), rnd.uniform(-0.1, 0.1), rnd.uniform(0.07, 0.2)))
                p.tube([q, tip], [0.003, 0.003], 2)
                for _ in range(16):
                    p.leaf(tip + Vector([rnd.gauss(0, 0.022) for _ in range(3)]), rnd.uniform(0.014, 0.034), rnd.choice((0, 2, 2)))
    for _ in range(330):
        p.blade(rnd.gauss(0, 0.2), rnd.gauss(0, 0.12), rnd.uniform(0.12, 0.55), rnd.gauss(0, 0.5), 0.0032, rnd.randrange(4), rnd.uniform(-0.6, 0.6))
    return p.done(STRAW)


# ---------- renderer ----------
w = bpy.data.worlds.new("w")
sc.world, w.use_nodes = w, True
n = w.node_tree.nodes
env = n.new("ShaderNodeTexEnvironment")
env.image = bpy.data.images.load(os.path.join(kit.RAW, "overcast_soil_puresky_2k.hdr"))
bg = next(x for x in n if x.type == "BACKGROUND")
w.node_tree.links.new(env.outputs[0], bg.inputs[0])
bg.inputs[1].default_value = 0.8
sc.render.film_transparent = True
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
cam.data.type, cam.data.clip_end = "ORTHO", 500
sc.collection.objects.link(cam)
sc.camera = cam
TMP = os.path.join(bpy.app.tempdir, "cell.png")
sheets = {}


def shoot(cell, things, yaw=0.0, top=False, floor=0.0, bright=0.8):
    """Render things into their cell. floor cuts everything below that height (for young firs made of a fir's tip)."""
    sheet, px, py, pw, ph, wide, tall = CELLS[cell]
    a = sheets.setdefault(sheet, np.zeros((SHEET_H[sheet], 1024, 4), np.float32))
    for o in things:
        o.hide_render, o.rotation_euler[2] = False, o.rotation_euler[2] + yaw
    cam.data.sensor_fit = "HORIZONTAL"
    cam.data.ortho_scale = wide
    cam.location, cam.rotation_euler = ((0, 0, 100), (0, 0, 0)) if top else ((0, -100, floor + tall / 2), (math.radians(90), 0, 0))
    sc.render.image_settings.color_mode = "RGBA"
    kit.render(TMP, pw, ph, 64)
    for o in things:
        o.hide_render, o.rotation_euler[2] = True, o.rotation_euler[2] - yaw
    img = bpy.data.images.load(TMP)
    c = np.array(img.pixels[:], np.float32).reshape(ph, pw, 4)
    bpy.data.images.remove(img)
    rgb, al = c[..., :3], c[..., 3:]
    # Fill the clear pixels with nearby plant color, or the edges get a pale outline.
    fill = (rgb * al).sum((0, 1)) / al.sum()
    soft, weight = rgb * al, al.copy()
    for _ in range(10):
        soft = sum(np.roll(soft, s, (0, 1)) for s in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))
        weight = sum(np.roll(weight, s, (0, 1)) for s in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))
        big = max(weight.max(), 1)
        soft, weight = soft / big, weight / big
    rgb = np.where(al > 0.9, rgb, np.where(weight > 1e-4, soft / np.maximum(weight, 1e-4), fill))
    grey = rgb.mean(2, keepdims=True)
    c[..., :3] = (grey + (rgb - grey) * 0.6) * bright
    al = np.clip(al * 1.25, 0, 1)
    al[:, :2] = al[:, -2:] = al[-2:] = 0  # clear border, so neighbours on the sheet never bleed in
    c[..., 3:] = al
    a[py:py + ph, px:px + pw] = c
    used = np.where(al[..., 0].max(0) > 0.1)[0]
    print("CELL", cell, "alpha", round(float(al.mean()), 3), "used width m", round((used[-1] - used[0]) / pw * wide, 2), "top m", round(np.where(al[..., 0].max(1) > 0.1)[0][-1] / ph * tall, 2))


def bark(cell, path, bright):
    sheet, px, py, pw, ph = CELLS[cell][:5]
    img = bpy.data.images.load(path)
    s = np.array(img.pixels[:], np.float32).reshape(img.size[1], img.size[0], 4)
    s = s[:ph * (img.size[1] // ph), :pw * 2].reshape(ph, img.size[1] // ph, pw, 2, 4).mean((1, 3))
    grey = s[..., :3].mean(2, keepdims=True)
    s[..., :3] = (grey + (s[..., :3] - grey) * 0.6) * bright
    s[..., 3] = 1
    sheets[sheet][py:py + ph, px:px + pw] = s


def save(sheet):
    o = bpy.data.images.new("wood_" + sheet, 1024, SHEET_H[sheet], alpha=True)
    o.alpha_mode = "CHANNEL_PACKED"
    o.pixels.foreach_set(np.clip(sheets[sheet], 0, 1).ravel())
    o.filepath_raw, o.file_format = os.path.join(MAPS, f"wood_{sheet}.png"), "PNG"
    o.save()
    print("SAVED", sheet)


os.makedirs(MAPS, exist_ok=True)
if "firs" in only:
    for k in "abc":
        shoot("fir_" + k + "0", [firs[k]])
        shoot("fir_" + k + "1", [firs[k]], math.pi / 2)
    shoot("fir_top0", [firs["a"]], top=True)
    shoot("fir_top1", [firs["b"]], top=True)
    shoot("fir_young0", [firs["a"]], 0.7, floor=firs["a"].dimensions.z - 5.6)
    shoot("fir_young1", [firs["c"]], 2.0, floor=firs["c"].dimensions.z - 5.6)
    bark("fir_bark", os.path.join(kit.RAW, "fir_tree_01/textures/fir_tree_01_bark_diff_1k.png"), 0.45)
    save("firs")
if "bares" in only:
    bares = [bare_tree(41, 17, (20, 8, 6, 5), (24, 46), 0.3, 0.04), bare_tree(7, 15, (18, 9, 6, 5), (38, 66), 0.22, 0.055), bare_tree(29, 17, (26, 7, 6, 4), (22, 40), 0.18, 0.035)]
if "bares" in only:
    for i, o in enumerate(bares):
        shoot(f"bare_{i}", [o])
    shoot("bare_young", [bare_tree(63, 7, (18, 7, 5), (24, 48), 0.15, 0.05)])
    for i in range(3):
        shoot(f"limb_{i}", [limb(100 + i, 0.05 if i == 2 else 0)])
    shoot("bare_top", [bares[1]], top=True)
    shoot("shrub_0", [shrub(5, 2.7, 15)])
    shoot("shrub_1", [shrub(17, 2.2, 22, 0.12, 0.8)])
    shoot("beech", [shrub(23, 3.6, 5, 0.75, 0.3)])
    bark("bare_bark", os.path.join(kit.RAW, "fir_tree_01/textures/fir_tree_01_bark_diff_1k.png"), 0.4)
    save("bares")
if "brush" in only:
    for i in range(2):
        shoot(f"bramble_{i}", [bramble(51 + i)])
        shoot(f"tuft_{i}", [tuft(61 + i, 420 - 120 * i, 0.8 - 0.15 * i, 0.09 + 0.05 * i)])
        shoot(f"weeds_{i}", [weeds(71 + i, 9 + 7 * i)])
    save("brush")
if "far" in only:
    # Far woods, pasted from the finished cutouts: separate groups with thin, low ends, so a strip never stops in a straight cut.
    def read(sheet):
        img = bpy.data.images.load(os.path.join(MAPS, f"wood_{sheet}.png"))
        return np.array(img.pixels[:], np.float32).reshape(SHEET_H[sheet], 1024, 4)

    stock = {s: read(s) for s in ("firs", "bares")}
    rnd, out = random.Random(80), np.zeros((1024, 1024, 4), np.float32)
    for i in range(4):
        _, px, py, pw, ph, wide, tall = CELLS[f"far_{i}"]
        strip, scale, crowd = np.zeros((ph, pw, 4), np.float32), pw / wide, []  # color here is already times alpha
        while len(crowd) < 230:
            x = rnd.uniform(-1, 1)
            body = (1 - abs(x) ** 3) * (0.62 + 0.38 * math.sin(x * (4 + i) + i * 2.1))
            if rnd.random() < body + 0.08:
                crowd.append((rnd.random(), x, body))
        for depth, x, body in sorted(crowd, reverse=True):  # back to front
            low = rnd.random() < 0.35
            green = rnd.random() < (0.85 if math.sin(x * 5 + i * 1.9) > (-0.5, 0.1, -0.2, 0.4)[i] else 0.15)
            name = rnd.choice(("shrub_0", "shrub_1", "beech", "bare_young", "fir_young0")) if low else rnd.choice(("fir_a0", "fir_a1", "fir_b0", "fir_b1") if green else ("bare_0", "bare_1", "bare_2"))
            sheet, cx, cy, cw, ch, cwide, ctall = CELLS[name]
            big = rnd.uniform(0.8, 1.6) if low else rnd.uniform(0.75, 1.15) * (0.62 + 0.38 * min(body * 1.6, 1))
            w, h = max(int(cwide * big * scale), 2), min(int(ctall * big * scale), ph - 3)
            src = stock[sheet][cy:cy + ch, cx:cx + cw][:, ::rnd.choice((-1, 1))]
            src = np.dstack([src[..., :3] * src[..., 3:], src[..., 3:]])
            ys, xs = ((np.arange(h * 4) + 0.5) * ch / h / 4).astype(int), ((np.arange(w * 4) + 0.5) * cw / w / 4).astype(int)
            s = src[ys][:, xs].reshape(h, 4, w, 4, 4).mean((1, 3))
            s[..., :3] *= 0.85 + 0.35 * depth
            left = int(pw / 2 + x * (pw / 2 - 45) - w / 2)
            a, b = max(left, 2), min(left + w, pw - 2)
            s = s[:, a - left:b - left]
            strip[:h, a:b] = s + strip[:h, a:b] * (1 - s[..., 3:])
        al = strip[..., 3:]
        fill = strip[..., :3].sum((0, 1)) / al.sum()
        out[py:py + ph, px:px + pw] = np.dstack([np.where(al > 0.02, strip[..., :3] / np.maximum(al, 0.02), fill), al])
    sheets["far"] = out
    save("far")
