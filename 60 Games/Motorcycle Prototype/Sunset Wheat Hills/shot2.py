"""Second look: two lane road through tall grass at golden hour.
blender -b --factory-startup -P shot2.py -- <work folder> <out.png> <scale> <samples> <ride|still>
Work folder: sky.hdr from make_sky.py, tree.blend (Poly Haven Jacaranda Tree, CC0). The bike goes on top afterwards with add_bike2.py."""
import math, os, sys
import bpy, numpy as np
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
PROTO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from fields import fields as farmland, noise, smooth, hill

WORK, OUT, SCALE, SAMPLES, MODE = sys.argv[-5], sys.argv[-4], float(sys.argv[-3]), int(sys.argv[-2]), sys.argv[-1]
SUN_LEFT, SUN_U, SUN_EL = 17.0, .640, 6.5
CAM, DOWN, FOV = (1.85, 0.0, 1.18), 13.2, 102.1  # the game's own rider camera
SPEED, SHUTTER = 65.0, 1 / 600
LANE, PAVED = 3.7, 6.3  # lane width, and where the asphalt ends: 2.6 m of empty shoulder to ride on
sc = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
rng = np.random.default_rng(5)


def climb(y):
    """Flat where you ride. Far off the road dips and runs up a ridge, which the game can fake as a backdrop."""
    y = np.asarray(y, float)
    return -5 * np.sin(np.pi * np.clip((y - 800) / 700, 0, 1)) ** 2 + 118 * smooth(1350, 3300, y) - 40 * smooth(3300, 4200, y)


def ground(x, y):
    x, y = np.asarray(x, np.float32), np.asarray(y, np.float32)
    right, d = x > 0, np.maximum(np.abs(x) - PAVED, 0)
    wx, wy = x + 45 * noise(x, y, 260, 1), y + 45 * noise(x, y, 260, 2)
    z = 2.6 * noise(wx, wy, 95, 4) + 7 * noise(wx, wy, 230, 3) * smooth(60, 260, d)
    z = z + np.where(right, .085 * np.minimum(d, 60), .022 * np.minimum(d, 25))
    z = z + hill(wx, wy, 235, 300, 34, 150, 260, .1) + hill(wx, wy, 210, 860, 40, 150, 260, -.2)
    z = z - np.where(right, 0, 1) * (3.5 * smooth(25, 120, d) * (1 - smooth(130, 420, d)) - 9 * smooth(170, 620, d))
    z = z + hill(wx, wy, -760, 900, 60, 300, 420, -.3)
    far = smooth(700, 3200, np.hypot(x, y))
    z = z + far * (55 * noise(wx, wy * .7, 900, 6) + 28 * noise(wx, wy, 380, 5)) * smooth(20, 500, d)
    dip = -.28 * np.sin(np.pi * np.clip((d - .4) / 4.5, 0, 1)) ** 2
    return np.where(d <= 0, -.04, dip + z * smooth(1.5, 45, d) - .04) + climb(y)


def haze(mat):
    """Warm dust in the air: things fade toward the sky color by distance, brighter toward the sun."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    out = next(x for x in n if x.type == "OUTPUT_MATERIAL")
    src = out.inputs[0].links[0].from_socket
    cam, geo = n.new("ShaderNodeCameraData"), n.new("ShaderNodeNewGeometry")
    div, ex, amt = (n.new("ShaderNodeMath") for _ in range(3))
    div.operation, div.inputs[1].default_value = "DIVIDE", -2300.0
    ex.operation = "EXPONENT"
    amt.operation, amt.inputs[0].default_value = "SUBTRACT", 1.0
    l.new(cam.outputs["View Distance"], div.inputs[0]); l.new(div.outputs[0], ex.inputs[0]); l.new(ex.outputs[0], amt.inputs[1])
    dot = n.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    a = math.radians(SUN_LEFT)
    dot.inputs[1].default_value = (math.sin(a), -math.cos(a), -.10)
    l.new(geo.outputs["Incoming"], dot.inputs[0])
    ramp = n.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = .45, (.34, .20, .15, 1)
    e[1].position, e[1].color = 1.0, (2.6, 1.25, .42, 1)
    m = e.new(.88); m.color = (.95, .47, .20, 1)
    l.new(dot.outputs["Value"], ramp.inputs[0])
    em, mix, path, mul = n.new("ShaderNodeEmission"), n.new("ShaderNodeMixShader"), n.new("ShaderNodeLightPath"), n.new("ShaderNodeMath")
    l.new(ramp.outputs[0], em.inputs[0])
    mul.operation = "MULTIPLY"
    sep, low, far_, both, mx = n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeMapRange"), n.new("ShaderNodeMapRange"), n.new("ShaderNodeMath"), n.new("ShaderNodeMath")
    l.new(geo.outputs["Position"], sep.inputs[0]); l.new(sep.outputs[2], low.inputs[0]); l.new(cam.outputs["View Distance"], far_.inputs[0])
    low.inputs["From Min"].default_value, low.inputs["From Max"].default_value, low.inputs["To Min"].default_value, low.inputs["To Max"].default_value = 0, 16, 1, 0
    far_.inputs["From Min"].default_value, far_.inputs["From Max"].default_value, far_.inputs["To Max"].default_value = 90, 900, .30
    both.operation, mx.operation = "MULTIPLY", "MAXIMUM"
    l.new(low.outputs[0], both.inputs[0]); l.new(far_.outputs[0], both.inputs[1]); l.new(both.outputs[0], mx.inputs[0]); l.new(amt.outputs[0], mx.inputs[1])
    l.new(mx.outputs[0], mul.inputs[0]); l.new(path.outputs["Is Camera Ray"], mul.inputs[1])
    l.new(mul.outputs[0], mix.inputs[0]); l.new(src, mix.inputs[1]); l.new(em.outputs[0], mix.inputs[2]); l.new(mix.outputs[0], out.inputs[0])
    return mat


def mat(name, color=(.5, .5, .5), rough=.8, metal=0.0, image=None, spec=.3, glow=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value, p.inputs["Metallic"].default_value, p.inputs["Specular IOR Level"].default_value = rough, metal, spec
    if glow:
        p.inputs["Emission Color"].default_value, p.inputs["Emission Strength"].default_value = (*color, 1), glow
    if image:
        t = m.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(image, check_existing=True)
        m.node_tree.links.new(t.outputs[0], p.inputs["Base Color"])
    return m


def bsdf(m):
    return next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")


def tex(m, path, meters, data=False, coords="Object"):
    n, l = m.node_tree.nodes, m.node_tree.links
    c, s, t = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping"), n.new("ShaderNodeTexImage")
    s.inputs["Scale"].default_value = (1 / meters,) * 3
    t.image = bpy.data.images.load(path, check_existing=True)
    if data:
        t.image.colorspace_settings.name = "Non-Color"
    l.new(c.outputs[coords], s.inputs[0]); l.new(s.outputs[0], t.inputs[0])
    return t


def grid(name, xs, ys, material, z=ground):
    X, Y = np.meshgrid(xs, ys)
    Z = z(X, Y)
    v = np.stack([X, Y, Z], -1).reshape(-1, 3)
    w, h = len(xs), len(ys)
    i = (np.arange(h - 1)[:, None] * w + np.arange(w - 1)).ravel()
    me = bpy.data.meshes.new(name)
    me.from_pydata(v.tolist(), [], np.stack([i, i + 1, i + w + 1, i + w], -1).tolist())
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    me.materials.append(material)
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    return o


def painted(name, x0, y0, size, px):
    """Bake the fields into one big picture, the same way the game would use it."""
    s = size / px
    im = bpy.data.images.new(name, px, px, float_buffer=True)
    im.colorspace_settings.name = "Linear Rec.709"
    buf = np.ones((px, px, 4), np.float32)
    crop = np.zeros((px, px), bool)
    for a in range(0, px, 512):
        X, Y = np.meshgrid(x0 + (np.arange(px) + .5) * s, y0 + (np.arange(a, min(a + 512, px)) + .5) * s)
        buf[a:a + 512, :, :3], crop[a:a + 512] = fields(X.astype(np.float32), Y.astype(np.float32), s)
    im.pixels.foreach_set(buf.ravel())
    im.update()
    m = mat(name, rough=.95, spec=.12)
    n, l = m.node_tree.nodes, m.node_tree.links
    c, mp, t = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping"), n.new("ShaderNodeTexImage")
    mp.inputs["Location"].default_value, mp.inputs["Scale"].default_value = (-x0 / size, -y0 / size, 0), (1 / size,) * 3
    t.image, t.extension = im, "EXTEND"
    l.new(c.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], t.inputs[0])
    n1 = n.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value = (3.2 if s < 1 else .25), 6
    l.new(c.outputs["Object"], n1.inputs["Vector"])
    mr, mul = n.new("ShaderNodeMapRange"), n.new("ShaderNodeVectorMath")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = .3, .7, .72, 1.28
    mul.operation = "MULTIPLY"
    l.new(n1.outputs[0], mr.inputs[0]); l.new(t.outputs[0], mul.inputs[0]); l.new(mr.outputs[0], mul.inputs[1])
    l.new(mul.outputs[0], bsdf(m).inputs["Base Color"])
    b = n.new("ShaderNodeBump")
    b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = .7, .25 if s < 1 else 1.0
    l.new(n1.outputs[0], b.inputs["Height"]); l.new(b.outputs[0], bsdf(m).inputs["Normal"])
    return haze(m), crop




def meadow(X, Y, s):
    """Tall gold grass near the road, farm fields further out."""
    col, _ = farmland(X, Y, s)
    d = np.abs(X) - PAVED
    m = 1 + .20 * noise(X, Y, 38, 50) + .16 * noise(X, Y, 11, 51) + .12 * noise(X, Y, 3.2, 52)
    gold = np.array((.30, .185, .052), np.float32) * m[..., None]
    green = smooth(.25, .75, noise(X, Y, 70, 53))[..., None] * .45
    gold = gold * (1 - green) + np.array((.12, .115, .04), np.float32) * green
    k = smooth(170, 260, np.hypot(d, Y * .55) + 40 * noise(X, Y, 90, 54))[..., None]
    col = gold * (1 - k) + col * .8 * k
    gravel = (1 - smooth(.35, .9, d + .25 * noise(X, Y, 1.3, 55)))[..., None]
    return col * (1 - gravel) + np.array((.12, .098, .075), np.float32) * gravel


def fields(X, Y, s):
    return np.clip(meadow(X, Y, s), 0, 1), np.zeros(X.shape, bool)


near, _ = painted("near fields", -420, -20, 840, 4096)
far, _ = painted("far fields", -4500, -500, 9000, 2048)
r = np.concatenate([np.arange(PAVED, 60, .8), np.arange(60, 420, 3), [420]])
grid("land right", r, np.arange(-20, 822, 2.0), near)
grid("land left", -r[::-1], np.arange(-20, 822, 2.0), near)
for a, b in ((420, 4500), (-4500, -420)):
    grid("far side", np.linspace(a, b, 280), np.arange(-500, 8500, 15.0), far)
grid("far right", np.linspace(PAVED, 420, 60), np.arange(820, 8500, 15.0), far)
grid("far left", np.linspace(-420, -PAVED, 60), np.arange(820, 8500, 15.0), far)
grid("ridge 1", np.arange(-7000, 7001, 60.0), np.arange(5200, 7600, 60.0), far, lambda x, y: (250 + 110 * noise(x, y * .2, 1500, 31) + 24 * noise(x, y, 420, 32)) * np.exp(-((y - 6400) / 700) ** 2) - 6)
grid("ridge 2", np.arange(-12000, 12001, 90.0), np.arange(8500, 12000, 90.0), far, lambda x, y: (620 + 260 * noise(x, y * .2, 2600, 33) + 50 * noise(x, y, 700, 34)) * np.exp(-((y - 10300) / 900) ** 2) - 8)

# ---------- road like Cade's last photo: dark, solid and dashed yellow in the middle, white edges, wide shoulder
RM = os.path.join(PROTO, "Road", "maps")
asphalt = mat("asphalt", rough=.70, spec=.3)
n, l = asphalt.node_tree.nodes, asphalt.node_tree.links
t, mul = tex(asphalt, os.path.join(RM, "asphalt_color.png"), 4.0), n.new("ShaderNodeVectorMath")
c, mp, wear, mr = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeMapRange")
mp.inputs["Scale"].default_value = (1.1, .02, 1)
wear.inputs["Detail"].default_value, wear.inputs["Scale"].default_value = 4, 1.0
l.new(c.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], wear.inputs["Vector"]); l.new(wear.outputs[0], mr.inputs[0])
mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = .3, .7, .13, .27
mul.operation = "MULTIPLY"
l.new(t.outputs[0], mul.inputs[0]); l.new(mr.outputs[0], mul.inputs[1]); l.new(mul.outputs[0], bsdf(asphalt).inputs["Base Color"])
nm = n.new("ShaderNodeNormalMap")
l.new(tex(asphalt, os.path.join(RM, "asphalt_normal.png"), 4.0, True).outputs[0], nm.inputs["Color"]); l.new(nm.outputs[0], bsdf(asphalt).inputs["Normal"])
haze(asphalt)
ys = np.concatenate([np.arange(-20, 800, 40.0), np.arange(800, 4300, 10.0)])
grid("road", np.array([-PAVED - .1, 0, PAVED + .1]), ys, asphalt, lambda x, y: climb(y) + x * 0)
white, yellow = haze(mat("white paint", (.60, .58, .53), .5)), haze(mat("yellow paint", (.62, .33, .030), .5))


def strip(name, x0, x1, ya, yb, m):
    y = np.concatenate([np.arange(ya, min(yb, 800), 20.0), np.arange(800, yb, 10.0)]) if yb > 100 + ya else np.array([ya, yb])
    grid(name, np.array([x0, x1]), y, m, lambda x, y: climb(y) + .008 + .0004 * np.maximum(y, 0))


for x in (-LANE, LANE):
    strip("edge line", x - .065, x + .065, -20.0, 3300.0, white)
strip("solid yellow", -.20, -.08, -20.0, 3300.0, yellow)
def boxes(name, items, material):
    v, f = [], []
    for x0, x1, y0, y1, z0, z1 in items:
        k = len(v)
        v += [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        f += [[k + i for i in q] for q in ((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.materials.append(material)
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    return o



boxes("yellow dashes", [(.08, .20, y, y + 3.0, 0, .009) for y in np.arange(-9, 780, 12.0)], yellow)


def load(path):
    b = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(PROTO, path))
    return [o for o in set(bpy.data.objects) - b if o.type == "MESH"]


def put(objs, x, y, turn=0.0, hide=True):
    out = []
    for o in objs:
        c = bpy.data.objects.new(o.name, o.data)
        sc.collection.objects.link(c)
        from mathutils import Matrix
        c.matrix_world = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(turn, 4, "Z") @ o.matrix_world
        out.append(c)
    return out


cars, semi = load("Traffic/exports/Traffic.glb"), load("Traffic/exports/Semi.glb")
tail, head = mat("tail lamps", (.60, .012, .008), .3, glow=3.0), mat("head lamps", (1.0, .80, .55), .3, glow=9.0)
glass, black = mat("car glass", (.012, .013, .015), .06, spec=.6), mat("truck black", (.018, .018, .02), .5)
look = {"Cab": mat("cab", (.10, .018, .014), .3), "Trailer": mat("trailer", (.17, .165, .16), .45), "Pale": mat("pale", (.19, .18, .17), .45),
    "Dark": black, "Glass": glass, "Chrome": mat("chrome", (.5, .5, .5), .25, 1.0), "Rear": tail, "Front": head}
for o in semi + cars:
    part = o.name.split("_")[1].split(".")[0]
    if o in semi or part in ("Glass", "Rear", "Front"):
        o.data.materials.clear(); o.data.materials.append(look[part])
for m in {s.material for o in cars + semi for s in o.material_slots if s.material}:
    haze(m)


def car(kind, x, y, back=False):
    return put([o for o in (semi if kind == "Semi" else cars) if o.name.startswith(kind)], x, y, 0 if back else math.pi)


same = car("Suv", 1.95, 62) + car("Sedan", 1.8, 240)
other = car("Semi", -1.95, 118, True) + car("Wagon", -1.9, 330, True)
for o in cars + semi:
    bpy.data.objects.remove(o)

# ---------- tall grass, all of it leaning with the wind (left to right and a little toward you)
WIND = np.array((.93, -.36))


def ribbon(v, f, pts, widths, side):
    k = len(v)
    for p, w in zip(pts, widths):
        v += [tuple(p - side * w), tuple(p + side * w)]
    f += [[k + 2 * i, k + 2 * i + 1, k + 2 * i + 3, k + 2 * i + 2] for i in range(len(pts) - 1)]


def tuft(name, blades, plumes, height, spread, bend, mats, wide=1.0):
    v, f, which = [], [], []
    ts = np.array((0, .3, .55, .78, 1.0))
    for _ in range(blades):
        base = np.array((*rng.normal(0, spread, 2), 0.0))
        h, a, b = height * rng.uniform(.55, 1.05), rng.uniform(0, 6.283), bend * rng.uniform(.6, 1.4)
        own = np.array((math.cos(a), math.sin(a), 0)) * .22 * h
        blow = np.array((*WIND, 0)) * h * b
        pts = [base + own * t + blow * t ** 2.1 + np.array((0, 0, h * (t - .42 * b * t ** 2.6))) for t in ts]
        s = np.array((-math.sin(a), math.cos(a), 0))
        before = len(f)
        ribbon(v, f, pts, np.array((.0045, .0045, .0038, .0025, .0004)) * wide, s)
        which += [0] * (len(f) - before)
    for _ in range(plumes):
        base = np.array((*rng.normal(0, spread * .8, 2), 0.0))
        h, b = height * rng.uniform(1.05, 1.32), bend * rng.uniform(.7, 1.2)
        blow = np.array((*WIND, 0)) * h * b * .75
        path = lambda t: base + blow * t ** 2 + np.array((0, 0, h * (t - .22 * b * t ** 2.4)))
        a = rng.uniform(0, 6.283)
        s = np.array((-math.sin(a), math.cos(a), 0))
        before = len(f)
        ribbon(v, f, [path(t) for t in (0, .4, .75, 1.0)], np.array((.0035, .003, .0025, .001)) * wide, s)
        which += [0] * (len(f) - before)
        before = len(f)
        for q in range(34):  # feathery head: soft hairs that stream out downwind
            t0 = .76 + .24 * q / 33
            p0, ln, aa = path(t0), .17 * height * rng.uniform(.7, 1.15) * (1.15 - .5 * q / 33), rng.uniform(0, 6.283)
            out = np.array((*WIND, 0)) * .62 + np.array((math.cos(aa) * .30, math.sin(aa) * .30, .62))
            pts = [p0, p0 + out * ln * .55, p0 + out * ln + np.array((WIND[0], WIND[1], -.75)) * ln * .30]
            ribbon(v, f, pts, np.array((.0022, .0042, .0006)) * wide, np.array((-math.sin(aa), math.cos(aa), 0)))
        which += [1] * (len(f) - before)
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, p)) for p in v], [], f)
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", np.array(which, np.int32))
    return bpy.data.objects.new(name, me)


def straw(name, root, tip, through, height):
    """Dark at the root, bright at the tip, and light shines through it when the sun is behind."""
    m = mat(name, tip, .7, spec=.25)
    n, l, p = m.node_tree.nodes, m.node_tree.links, bsdf(m)
    tc, sep, rp, info, mr, hsv = (n.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeValToRGB", "ShaderNodeObjectInfo", "ShaderNodeMapRange", "ShaderNodeHueSaturation"))
    e = rp.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = .05, (*root, 1), .85, (*tip, 1)
    dv = n.new("ShaderNodeMath"); dv.operation, dv.inputs[1].default_value = "DIVIDE", height
    l.new(tc.outputs["Object"], sep.inputs[0]); l.new(sep.outputs[2], dv.inputs[0]); l.new(dv.outputs[0], rp.inputs[0])
    l.new(info.outputs["Random"], mr.inputs[0])
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = .72, 1.28
    l.new(mr.outputs[0], hsv.inputs["Value"]); l.new(rp.outputs[0], hsv.inputs["Color"])
    tr, mix = n.new("ShaderNodeBsdfTranslucent"), n.new("ShaderNodeMixShader")
    l.new(hsv.outputs[0], p.inputs["Base Color"]); l.new(hsv.outputs[0], tr.inputs[0])
    mix.inputs[0].default_value = through
    l.new(p.outputs[0], mix.inputs[1]); l.new(tr.outputs[0], mix.inputs[2])
    l.new(mix.outputs[0], next(x for x in n if x.type == "OUTPUT_MATERIAL").inputs[0])
    return haze(m)


def scatter(name, pts, kinds, scale, turn=.45):
    """Copies share one mesh. They only turn a little, so the whole field leans the same way, and gusts change the lean."""
    col = bpy.data.collections.new(name)
    for k in kinds:
        col.objects.link(k)
    me = bpy.data.meshes.new(name)
    me.from_pydata(pts.tolist(), [], [])
    gust = .5 + .5 * noise(pts[:, 0] + .4 * pts[:, 1], pts[:, 1], 13, 60) + .35 * noise(pts[:, 0], pts[:, 1], 4, 61)
    lean = np.clip(.02 + .34 * gust, -.05, .5)
    # tip over along the wind: turn about the level axis across it
    rot = np.stack([-WIND[1] * lean, WIND[0] * lean, rng.uniform(-turn, turn, len(pts))], -1)
    a = me.attributes.new("lean", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", rot.astype(np.float32).ravel())
    size = rng.uniform(*scale, len(pts)) * (1 + .22 * noise(pts[:, 0], pts[:, 1], 9, 62))
    a = me.attributes.new("size", "FLOAT", "POINT"); a.data.foreach_set("value", size.astype(np.float32))
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    g = bpy.data.node_groups.new(name, "GeometryNodeTree")
    g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    n, l = g.nodes, g.links
    i, out, inst, ci, ra, sa = (n.new(k) for k in ("NodeGroupInput", "NodeGroupOutput", "GeometryNodeInstanceOnPoints", "GeometryNodeCollectionInfo", "GeometryNodeInputNamedAttribute", "GeometryNodeInputNamedAttribute"))
    ci.inputs[0].default_value = col
    ci.inputs["Separate Children"].default_value, ci.inputs["Reset Children"].default_value = True, True
    ra.data_type, sa.data_type = "FLOAT_VECTOR", "FLOAT"
    ra.inputs[0].default_value, sa.inputs[0].default_value = "lean", "size"
    inst.inputs["Pick Instance"].default_value = True
    l.new(i.outputs[0], inst.inputs["Points"]); l.new(ci.outputs[0], inst.inputs["Instance"])
    l.new(ra.outputs[0], inst.inputs["Rotation"]); l.new(sa.outputs[0], inst.inputs["Scale"]); l.new(inst.outputs[0], out.inputs[0])
    o.modifiers.new(name, "NODES").node_group = g


def spots(per_m2, d0, d1, y0, y1):
    """Even cover on both sides of the road, skipping what the camera can not see."""
    out = []
    for side in (-1, 1):
        k = int(per_m2 * (d1 - d0) * (y1 - y0))
        x, y = side * (PAVED + rng.uniform(d0, d1, k)), rng.uniform(y0, y1, k)
        ok = np.abs(x) < 2.3 * (y + 4)
        out.append(np.stack([x[ok], y[ok]], -1))
    p = np.concatenate(out)
    return np.concatenate([p, (ground(p[:, 0], p[:, 1]) - .03)[:, None]], -1)


gold = straw("gold grass", (.10, .050, .014), (.56, .34, .095), .50, 1.0)
ochre = straw("ochre grass", (.075, .045, .014), (.46, .245, .060), .50, 1.0)
olive = straw("olive grass", (.045, .042, .014), (.27, .215, .070), .45, 1.0)
fluff = straw("plume", (.50, .36, .20), (.80, .62, .38), .68, 1.0)
near_kinds = [tuft(f"a{i}", 60, p, 1.0, .15, b, (m, fluff)) for i, (p, b, m) in enumerate(((0, .55, gold), (3, .5, gold), (0, .7, ochre), (5, .5, ochre), (1, .45, olive), (4, .6, gold)))]
mid_kinds = [tuft(f"b{i}", 70, p, 1.0, .34, b, (m, fluff), 2.0) for i, (p, b, m) in enumerate(((4, .55, gold), (7, .5, gold), (3, .6, ochre), (6, .5, olive)))]
far_kinds = [tuft(f"c{i}", 90, p, 1.0, .85, b, (m, fluff), 4.5) for i, (p, b, m) in enumerate(((9, .5, gold), (14, .5, gold), (7, .55, ochre)))]
low_kinds = [tuft(f"d{i}", 36, 0, .5, .10, .5, (m, fluff)) for i, m in enumerate((gold, olive, ochre))]
scatter("edge grass", spots(9, .45, 1.6, 0, 70), low_kinds, (.5, 1.0), 3.1)
scatter("near grass", spots(8, 1.0, 24, 0, 38), near_kinds, (.95, 1.35))
tall_kinds = [tuft(f"e{i}", 26, 11, 1.0, .11, b, (gold, fluff), 1.25) for i, b in enumerate((.5, .62, .42))]
p = spots(.55, .9, 26, 2, 130)
scatter("tall plumes", p[noise(p[:, 0], p[:, 1], 7, 80) > -.15], tall_kinds, (1.25, 1.62))
scatter("mid grass", np.concatenate([spots(2.4, 1.1, 70, 38, 120), spots(2.4, 24, 90, 5, 38)]), mid_kinds, (.95, 1.35))
scatter("far grass", np.concatenate([spots(.55, 1.4, 170, 120, 420), spots(.5, 70, 210, 30, 120)]), far_kinds, (1.0, 1.4))

# ---------- fence line, farm, trees
wood = haze(mat("fence wood", (.10, .075, .055), .9))
boxes("fence", [(s * 13.2 - .05, s * 13.2 + .05, y, y + .1, float(ground(s * 13.2, y)) - .3, float(ground(s * 13.2, y)) + 1.55 + .1 * math.sin(y * 2.7)) for s in (-1, 1) for y in np.arange(6, 500, 6.0)], wood)
tin = mat("silo tin", (.66, .66, .66), .38, .8)
nn, ll = tin.node_tree.nodes, tin.node_tree.links
wv, bp, tc = nn.new("ShaderNodeTexWave"), nn.new("ShaderNodeBump"), nn.new("ShaderNodeTexCoord")
wv.bands_direction, wv.inputs["Scale"].default_value = "Z", 1.6
bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = .5, .06
ll.new(tc.outputs["Object"], wv.inputs[0]); ll.new(wv.outputs[1], bp.inputs["Height"]); ll.new(bp.outputs[0], bsdf(tin).inputs["Normal"])
haze(tin)
FARM = (-300, 560)


def silo(x, y, r, h):
    z = float(ground(x, y)) - .5
    for kind, rr, rt, hh, zz in (("wall", r, r, h, z + h / 2), ("roof", r * 1.04, r * .12, r * .55, z + h + r * .275)):
        bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=rr, radius2=rt, depth=hh, location=(x, y, zz))
        o = bpy.context.object
        o.data.materials.append(tin)
        for p in o.data.polygons:
            p.use_smooth = len(p.vertices) == 4


silo(FARM[0], FARM[1], 4.2, 13); silo(FARM[0] + 10, FARM[1] + 3, 4.2, 13); silo(FARM[0] + 19, FARM[1] + 1, 3.1, 9)
red, roof = haze(mat("barn red", (.22, .035, .025), .85)), haze(mat("barn roof", (.45, .45, .46), .4, .7))
bx, by = FARM[0] - 24, FARM[1] + 14
bz = float(ground(bx, by)) - .6
boxes("barn", [(bx - 7, bx + 7, by - 11, by + 11, bz, bz + 6.5)], red)
me = bpy.data.meshes.new("barn top")
prof = [(-7.5, 6.3), (-5, 9.8), (0, 11.8), (5, 9.8), (7.5, 6.3)]
me.from_pydata([(bx + px, by + s * 11.6, bz + pz) for s in (-1, 1) for px, pz in prof], [], [[i, i + 1, i + 6, i + 5] for i in range(4)] + [[0, 1, 2, 3, 4], [5, 6, 7, 8, 9]])
me.materials.append(roof); me.materials.append(red)
for p in me.polygons:
    p.material_index = int(len(p.vertices) == 5)
sc.collection.objects.link(bpy.data.objects.new("barn top", me))


with bpy.data.libraries.load(os.path.join(WORK, "tree.blend")) as (src, dst):
    dst.objects = src.objects
big = next(o for o in dst.objects if o and o.type == "MESH")
for s in big.material_slots:
    m = s.material
    if "leaves" in m.name:  # autumn color, light through the leaves
        n, l, p = m.node_tree.nodes, m.node_tree.links, bsdf(m)
        link = p.inputs["Base Color"].links[0].from_socket
        bw, rp = n.new("ShaderNodeRGBToBW"), n.new("ShaderNodeValToRGB")
        e = rp.color_ramp.elements
        e[0].position, e[0].color, e[1].position, e[1].color = .02, (.10, .035, .008, 1), .30, (.62, .27, .045, 1)
        l.new(link, bw.inputs[0]); l.new(bw.outputs[0], rp.inputs[0]); l.new(rp.outputs[0], p.inputs["Base Color"])
    haze(m)
turned = big.matrix_world.to_3x3().to_4x4()


def tree(x, y, size, turn):
    o = bpy.data.objects.new("tree", big.data)
    sc.collection.objects.link(o)
    o.matrix_world = Matrix.Translation((x, y, float(ground(x, y)) - .2)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Diagonal((size, size, size * rng.uniform(.85, 1.15), 1)) @ turned


tree(-44, 88, .72, .6)
for k in range(300):  # loose woods far off on the left, in clumps
    x, y = rng.uniform(-520, -85), rng.uniform(170, 520)
    if noise(np.float32(x), np.float32(y), 105, 70) > -.12 and math.hypot(x + 290, y - 565) > 60 and abs(x / y + .306) > .07:
        tree(x, y, rng.uniform(.8, 1.45), rng.uniform(0, 6.28))
for x, y in ((-320, 585), (-333, 570), (-268, 590), (-345, 598)):
    tree(x, y, rng.uniform(.7, 1.0), rng.uniform(0, 6))
for k in range(46):
    x, y = rng.uniform(60, 700), rng.uniform(620, 1500)
    if noise(np.float32(x), np.float32(y), 150, 71) > .1:
        tree(x, y, rng.uniform(.5, .95), rng.uniform(0, 6.28))

# ---------- sky, sun, camera
w = bpy.data.worlds.new("sky")
sc.world = w
w.use_nodes = True
n, l = w.node_tree.nodes, w.node_tree.links
bg = next(x for x in n if x.type == "BACKGROUND")
c, mp, env = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping"), n.new("ShaderNodeTexEnvironment")
env.image = bpy.data.images.load(os.path.join(WORK, "sky.hdr"))
mp.inputs["Rotation"].default_value[2] = -math.radians((SUN_U - .25) * 360 + SUN_LEFT)
l.new(c.outputs["Generated"], mp.inputs[0]); l.new(mp.outputs[0], env.inputs[0]); l.new(env.outputs[0], bg.inputs[0])
lamp = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
lamp.data.energy, lamp.data.color, lamp.data.angle = 11.0, (1.0, .60, .27), math.radians(1.2)
lamp.rotation_euler = (math.radians(90 - SUN_EL - 1.5), 0, math.radians(180 + SUN_LEFT))
sc.collection.objects.link(lamp)
cam = bpy.data.objects.new("Rider", bpy.data.cameras.new("Rider"))
sc.collection.objects.link(cam)
cam.data.sensor_fit, cam.data.angle = "VERTICAL", math.radians(FOV)
cam.data.clip_start, cam.data.clip_end = .05, 16000
cam.location, cam.rotation_euler = CAM, (math.radians(90 - DOWN), 0, 0)
sc.camera = cam
if MODE == "still":  # stopped on the shoulder, looking over the grass
    cam.data.angle = math.radians(66)
    cam.location, cam.rotation_euler = (-5.4, 0, 1.45), (math.radians(90 - 3), 0, math.radians(26))


def moving(o, speed):
    y = o.location.y
    for fr, dt in ((0, -1), (2, 1)):
        o.location.y = y + speed * dt
        o.keyframe_insert("location", index=1, frame=fr)
    a = o.animation_data.action
    for layer in a.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for kp in fc.keyframe_points:
                        kp.interpolation = "LINEAR"


if MODE == "ride":
    sc.render.fps = 1  # one frame is one second, so the shutter is in seconds
    moving(cam, SPEED)
    for o in same:
        moving(o, 30.0)
    for o in other:
        moving(o, -30.0)
    sc.frame_set(1)
    sc.render.use_motion_blur, sc.render.motion_blur_shutter = True, SHUTTER

sc.render.engine = "CYCLES"
cy = sc.cycles
cy.samples, cy.use_denoising, cy.max_bounces, cy.sample_clamp_indirect, cy.transparent_max_bounces = SAMPLES, True, 5, 6, 12
pr = bpy.context.preferences.addons["cycles"].preferences
try:
    pr.compute_device_type = "METAL"
    pr.get_devices()
    for d in pr.devices:
        d.use = d.type == "METAL"
    cy.device = "GPU"
except TypeError:
    print("no metal, using the processor")
sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure = "Raw", "None", 0
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1724, 1080, int(SCALE * 100)
sc.render.image_settings.file_format, sc.render.filepath = "OPEN_EXR", OUT
bpy.ops.render.render(write_still=True)
print("DONE", OUT)
