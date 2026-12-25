"""One picture from the rider's seat. blender -b --factory-startup -P shot.py -- <work folder> <out.png> <scale> <samples>
Work folder needs sky.hdr (Poly Haven Qwantani Sunset Pure Sky, CC0). The bike is added afterwards by add_bike.py."""
import math, os, sys
import bpy, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PROTO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from fields import fields, ground, noise

WORK, OUT, SCALE, SAMPLES = sys.argv[-4], sys.argv[-3], float(sys.argv[-2]), int(sys.argv[-1])
SUN_LEFT, SUN_U = 19.0, .59985  # degrees left of straight ahead, where the sun sits in the picture
CAM, DOWN, FOV = (1.9, 0.0, 1.18), 13.2, 102.1  # the game's own rider camera
SPEED, SHUTTER = 78.0, 1 / 150  # meters per second, seconds
sc = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)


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
    e[0].position, e[0].color = .45, (.50, .42, .42, 1)
    e[1].position, e[1].color = 1.0, (4.0, 2.35, .95, 1)
    m = e.new(.88); m.color = (1.45, .93, .52, 1)
    l.new(dot.outputs["Value"], ramp.inputs[0])
    em, mix, path, mul = n.new("ShaderNodeEmission"), n.new("ShaderNodeMixShader"), n.new("ShaderNodeLightPath"), n.new("ShaderNodeMath")
    l.new(ramp.outputs[0], em.inputs[0])
    mul.operation = "MULTIPLY"
    l.new(amt.outputs[0], mul.inputs[0]); l.new(path.outputs["Is Camera Ray"], mul.inputs[1])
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


# ---------- land
near, crop = painted("near fields", -420, -20, 840, 4096)
far, _ = painted("far fields", -4500, -500, 9000, 4096)
r = np.concatenate([np.arange(10.6, 60, .8), np.arange(60, 420, 2.5), [420]])
grid("land right", r, np.arange(-20, 822, 2.0), near)
grid("land left", np.concatenate([[-420], np.arange(-418, -60, 2.5), np.arange(-60, -30.1, 1.0), [-30.1]]), np.arange(-20, 822, 2.0), near)
grid("far right", np.arange(420, 4500, 14.0), np.arange(-500, 8500, 14.0), far)
grid("far left", np.arange(-4500, -419, 14.0)[:-1].tolist() + [-420], np.arange(-500, 8500, 14.0), far)
grid("far ahead right", np.linspace(10.6, 420, 60), np.arange(820, 8500, 14.0), far)
grid("far ahead left", np.linspace(-420, -30.1, 60), np.arange(820, 8500, 14.0), far)

grid("ridge 1", np.arange(-7000, 7001, 60.0), np.arange(5200, 7600, 60.0), far, lambda x, y: (95 + 60 * noise(x, y * .2, 1300, 31) + 14 * noise(x, y, 420, 32)) * np.exp(-((y - 6400) / 700) ** 2) - 6)
grid("ridge 2", np.arange(-11000, 11001, 90.0), np.arange(8500, 12000, 90.0), far, lambda x, y: (250 + 120 * noise(x, y * .2, 2300, 33) + 26 * noise(x, y, 700, 34)) * np.exp(-((y - 10300) / 900) ** 2) - 8)

# ---------- road, paint, wall, rail
RM = os.path.join(PROTO, "Road", "maps")
asphalt = mat("asphalt", rough=.72, spec=.22)
n, l = asphalt.node_tree.nodes, asphalt.node_tree.links
t, wear, mul = tex(asphalt, os.path.join(RM, "asphalt_color.png"), 4.0), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeVectorMath")
c, mp = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping")
mp.inputs["Scale"].default_value = (.9, .025, 1)
wear.inputs["Scale"].default_value, wear.inputs["Detail"].default_value = 1.0, 4
l.new(c.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], wear.inputs["Vector"])
mr = n.new("ShaderNodeMapRange")
mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = .3, .7, .75, 1.25
l.new(wear.outputs[0], mr.inputs[0])
mul.operation = "MULTIPLY"
l.new(t.outputs[0], mul.inputs[0]); l.new(mr.outputs[0], mul.inputs[1])
warm = n.new("ShaderNodeVectorMath")
warm.operation, warm.inputs[1].default_value = "MULTIPLY", (.27, .30, .315)
l.new(mul.outputs[0], warm.inputs[0]); l.new(warm.outputs[0], bsdf(asphalt).inputs["Base Color"])
nm = n.new("ShaderNodeNormalMap")
nm.inputs["Strength"].default_value = .8
l.new(tex(asphalt, os.path.join(RM, "asphalt_normal.png"), 4.0, True).outputs[0], nm.inputs["Color"]); l.new(nm.outputs[0], bsdf(asphalt).inputs["Normal"])
haze(asphalt)
road = grid("road", np.array([-30.1, -12, -7.6, 10.6]), np.arange(-20, 8500, 40.0), asphalt, lambda x, y: x * 0.0)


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


paint = haze(mat("paint", (.62, .60, .55), .55))
lines = [(x - .15, x + .15, -20, 5000, 0, .006) for x in (-27.0, -12.5, -7.0, 7.5)]
lines += [(x - .08, x + .08, y + 5, y + 11, 0, .006) for x in (-23.25, -19.5, -16.0, -3.5, 0.0, 3.75) for y in range(-36, 1800, 18)]
boxes("paint", lines, paint)
dry = haze(mat("dry grass strip", (.30, .215, .10), .95))
boxes("median grass", [(-11.75, -7.75, -20, 5000, -.1, .02)], dry)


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


concrete = mat("wall", rough=.9)
cn, cl = concrete.node_tree.nodes, concrete.node_tree.links
ct, cr = cn.new("ShaderNodeTexNoise"), cn.new("ShaderNodeValToRGB")
ct.inputs["Scale"].default_value, ct.inputs["Detail"].default_value = 1.4, 8
cr.color_ramp.elements[0].position, cr.color_ramp.elements[0].color = .3, (.24, .225, .205, 1)
cr.color_ramp.elements[1].position, cr.color_ramp.elements[1].color = .7, (.37, .35, .32, 1)
cl.new(cn.new("ShaderNodeTexCoord").outputs["Object"], ct.inputs["Vector"]); cl.new(ct.outputs[0], cr.inputs[0]); cl.new(cr.outputs[0], bsdf(concrete).inputs["Base Color"])
haze(concrete)
zinc = haze(mat("zinc", (.50, .50, .50), .42, .85))
wall, rail = load("Speed/maps/Barrier.glb"), load("Roadside/maps/Guardrail.glb")
for o in wall + rail:
    o.data.materials.clear()
    o.data.materials.append(concrete if o in wall else zinc)
for k in range(-1, 90):
    put(wall, -9.75, k * 19.96)
    put(rail, 11.0, k * 20.0, math.pi)
    put(rail, -30.5, k * 20.0)
for o in wall + rail:
    bpy.data.objects.remove(o)

# ---------- traffic
cars = load("Traffic/exports/Traffic.glb")
semi = load("Traffic/exports/Semi.glb")
tail = mat("tail lamps", (.55, .012, .008), .3, glow=1.2)
glass = mat("car glass", (.012, .013, .015), .06, spec=.6)
black = mat("truck black", (.018, .018, .02), .5)
semi_look = {"Cab": mat("cab", (.028, .03, .036), .3), "Trailer": mat("trailer", (.17, .165, .16), .45), "Pale": mat("pale", (.19, .18, .17), .45),
    "Dark": black, "Glass": glass, "Chrome": mat("chrome", (.5, .5, .5), .25, 1.0), "Rear": tail, "Front": black}
for o in semi:
    o.data.materials.clear()
    o.data.materials.append(semi_look[o.name.split("_")[1].split(".")[0]])
for o in cars:
    part = o.name.split("_")[1].split(".")[0]
    if part == "Glass":
        o.data.materials.clear(); o.data.materials.append(glass)
    elif part == "Rear":
        o.data.materials.clear(); o.data.materials.append(tail)
for m in {s.material for o in cars + semi for s in o.material_slots if s.material}:
    haze(m)


def car(kind, x, y, back=False):
    return put([o for o in (semi if kind == "Semi" else cars) if o.name.startswith(kind)], x, y, 0 if back else math.pi)


same = car("Semi", 5.6, 46) + car("Sedan", -1.75, 27) + car("Suv", 1.9, 88) + car("Wagon", -5.25, 120) + car("Hatchback", 1.9, 230)
other = car("Suv", -14.2, 46, True) + car("Sedan", -17.8, 110, True) + car("Semi", -21.4, 170, True) + car("Wagon", -14.2, 260, True)
for o in cars + semi:
    bpy.data.objects.remove(o)

# ---------- wheat and dry grass you can make out near the road
rng = np.random.default_rng(5)


def clump(name, stalks, height, spread, material, head):
    v, f, tint = [], [], []
    for _ in range(stalks):
        x, y = rng.normal(0, spread, 2)
        h, a, lean = height * rng.uniform(.8, 1.12), rng.uniform(0, 6.28), rng.uniform(.03, .2) * height
        dx, dy = math.cos(a), math.sin(a)
        w = .004 if head else .005
        pts = [(0, 0), (.45, .25), (.8, .65), (1.0, 1.0)]
        k = len(v)
        for q, (up, out) in enumerate(pts):
            ww = w * (1.0 if head else 1.3 - q * .4)
            v += [(x + dx * lean * out - dy * ww, y + dy * lean * out + dx * ww, h * up), (x + dx * lean * out + dy * ww, y + dy * lean * out - dx * ww, h * up)]
        f += [[k + 2 * q, k + 2 * q + 1, k + 2 * q + 3, k + 2 * q + 2] for q in range(3)]
        if head:  # the ear: a small tapered 4 sided spike that nods over
            k, tx, ty = len(v), x + dx * lean, y + dy * lean
            for up, r in ((0, .004), (.03, .009), (.07, .007), (.10, .001)):
                ox, oy = tx + dx * up * .5, ty + dy * up * .5
                v += [(ox + r, oy, h + up * .85), (ox, oy + r, h + up * .85), (ox - r, oy, h + up * .85), (ox, oy - r, h + up * .85)]
            f += [[k + 4 * q + s, k + 4 * q + (s + 1) % 4, k + 4 * q + 4 + (s + 1) % 4, k + 4 * q + 4 + s] for q in range(3) for s in range(4)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.materials.append(material)
    o = bpy.data.objects.new(name, me)
    return o


def straw(name, color):
    m = mat(name, color, .75, spec=.2)
    n, l, p = m.node_tree.nodes, m.node_tree.links, bsdf(m)
    tr, mix, info, hsv = n.new("ShaderNodeBsdfTranslucent"), n.new("ShaderNodeMixShader"), n.new("ShaderNodeObjectInfo"), n.new("ShaderNodeHueSaturation")
    mr = n.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = .7, 1.25
    l.new(info.outputs["Random"], mr.inputs[0]); l.new(mr.outputs[0], hsv.inputs["Value"])
    hsv.inputs["Color"].default_value = (*color, 1)
    l.new(hsv.outputs[0], p.inputs["Base Color"]); l.new(hsv.outputs[0], tr.inputs[0])
    mix.inputs[0].default_value = .4
    l.new(p.outputs[0], mix.inputs[1]); l.new(tr.outputs[0], mix.inputs[2])
    l.new(mix.outputs[0], next(x for x in n if x.type == "OUTPUT_MATERIAL").inputs[0])
    return haze(m)


def scatter(name, points, kinds, scale):
    """Thousands of copies through one geometry node setup, so memory stays small."""
    col = bpy.data.collections.new(name)
    for k in kinds:
        col.objects.link(k)
    me = bpy.data.meshes.new(name)
    me.from_pydata(points.tolist(), [], [])
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    g = bpy.data.node_groups.new(name, "GeometryNodeTree")
    g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    n, l = g.nodes, g.links
    i, out, inst, ci = n.new("NodeGroupInput"), n.new("NodeGroupOutput"), n.new("GeometryNodeInstanceOnPoints"), n.new("GeometryNodeCollectionInfo")
    ci.inputs[0].default_value = col
    ci.inputs["Separate Children"].default_value, ci.inputs["Reset Children"].default_value = True, True
    rot, sca = n.new("FunctionNodeRandomValue"), n.new("FunctionNodeRandomValue")
    rot.data_type = "FLOAT_VECTOR"
    next(s for s in rot.inputs if s.name == "Max" and s.type == "VECTOR").default_value = (.12, .12, 6.283)
    next(s for s in rot.inputs if s.name == "Min" and s.type == "VECTOR").default_value = (-.12, -.12, 0)
    next(s for s in sca.inputs if s.name == "Min" and s.type == "VALUE").default_value = scale[0]
    next(s for s in sca.inputs if s.name == "Max" and s.type == "VALUE").default_value = scale[1]
    inst.inputs["Pick Instance"].default_value = True
    l.new(i.outputs[0], inst.inputs["Points"]); l.new(ci.outputs[0], inst.inputs["Instance"])
    l.new(next(s for s in rot.outputs if s.type == "VECTOR"), inst.inputs["Rotation"])
    l.new(next(s for s in sca.outputs if s.type == "VALUE"), inst.inputs["Scale"])
    l.new(inst.outputs[0], out.inputs[0])
    o.modifiers.new(name, "NODES").node_group = g


def spots(count, x0, x1, y0, y1, want_crop, falloff):
    x, y = rng.uniform(x0, x1, count), y0 + (y1 - y0) * rng.uniform(0, 1, count) ** falloff
    i, j = ((y + 20) / 840 * 4096).astype(int).clip(0, 4095), ((x + 420) / 840 * 4096).astype(int).clip(0, 4095)
    ok = crop[i, j] if want_crop else ~crop[i, j]
    x, y = x[ok], y[ok]
    return np.stack([x, y, ground(x, y) - .02], -1)


gold, pale, brown = straw("wheat straw", (.50, .41, .20)), straw("dry grass", (.50, .37, .17)), straw("old grass", (.36, .25, .11))
wheat = [clump(f"wheat{i}", 42, .82, .17, gold, True) for i in range(5)]
grass = [clump(f"grass{i}", 46, .38, .13, (pale, brown)[i % 2], False) for i in range(6)]
scatter("wheat", spots(75000, 19.8, 31, 1, 240, True, 1.35), wheat, (.85, 1.2))
g = np.concatenate([spots(26000, 11.6, 20.5, 0, 170, False, 1.6), spots(9000, -39, -31, 0, 200, False, 1.5)])
g = g[noise(g[:, 0], g[:, 1], 2.3, 40) + .5 * noise(g[:, 0], g[:, 1], 9, 41) > -.25]
scatter("grass", g, grass, (.5, 1.35))
m = np.stack([rng.uniform(-11.5, -10.2, 1200), rng.uniform(0, 160, 1200), np.zeros(1200)], -1)
m2 = np.stack([rng.uniform(-9.3, -7.9, 2600), rng.uniform(0, 160, 2600), np.zeros(2600)], -1)
scatter("median tufts", np.concatenate([m, m2]), grass, (.25, .6))

# ---------- fence, silos, barn, farmhouse trees
wood = haze(mat("fence wood", (.16, .12, .085), .9))
posts = [(19.3 + .4 * math.sin(k), 19.42 + .4 * math.sin(k), y, y + .12, float(ground(19.3, y)) - .3, float(ground(19.3, y)) + 1.15 + .08 * math.sin(k * 2.7)) for k, y in enumerate(np.arange(4, 420, 4.5))]
boxes("fence", posts, wood)
wire = haze(mat("wire", (.2, .19, .18), .5, .8))
boxes("wires", [(19.36, 19.372, y, y + 4.5, float(ground(19.3, y)) + h, float(ground(19.3, y)) + h + .012) for y in np.arange(4, 300, 4.5) for h in (.45, .75, 1.02)], wire)
tin = mat("silo tin", (.66, .66, .66), .38, .8)
nn, ll = tin.node_tree.nodes, tin.node_tree.links
wv, bp, tc = nn.new("ShaderNodeTexWave"), nn.new("ShaderNodeBump"), nn.new("ShaderNodeTexCoord")
wv.bands_direction, wv.inputs["Scale"].default_value = "Z", 1.6
bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = .5, .06
ll.new(tc.outputs["Object"], wv.inputs[0]); ll.new(wv.outputs[1], bp.inputs["Height"]); ll.new(bp.outputs[0], bsdf(tin).inputs["Normal"])
haze(tin)
FARM = (-150, 262)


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

# round bales on the cut fields
hay = haze(mat("hay", (.42, .29, .12), .95))
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=.8, depth=1.5)
bale = bpy.context.object
bale.data.materials.append(hay)
s = np.concatenate([spots(26, 28, 170, 30, 420, False, 1), spots(26, -330, -60, 60, 520, False, 1)])
for x, y, z in s[(s[:, 0] < 0) | (s[:, 2] < 14)]:
    o = bpy.data.objects.new("bale", bale.data)
    o.location, o.rotation_euler = (x, y, z + .75), (math.pi / 2, 0, rng.uniform(0, 3))
    sc.collection.objects.link(o)
bpy.data.objects.remove(bale)

# ---------- sky, camera, blur
w = bpy.data.worlds.new("sky")
sc.world, w.use_nodes = w, True
n, l = w.node_tree.nodes, w.node_tree.links
bg = next(x for x in n if x.type == "BACKGROUND")
c, mp, env = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping"), n.new("ShaderNodeTexEnvironment")
env.image = bpy.data.images.load(os.path.join(WORK, "sky.hdr"))
# u = .25 of the picture is straight ahead (+y) when nothing is turned; bigger u is further right.
mp.inputs["Rotation"].default_value[2] = -math.radians((SUN_U - .25) * 360 + SUN_LEFT)
l.new(c.outputs["Generated"], mp.inputs[0]); l.new(mp.outputs[0], env.inputs[0]); 
# Push the photo toward a deeper, warmer evening: more contrast, warm near the horizon, blue kept up high.
gam, sep, warmth, tint, tcol = n.new("ShaderNodeGamma"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeValToRGB"), n.new("ShaderNodeVectorMath"), None
gam.inputs[1].default_value = 1.18
l.new(env.outputs[0], gam.inputs[0]); l.new(c.outputs["Generated"], sep.inputs[0]); l.new(sep.outputs[2], warmth.inputs[0])
we = warmth.color_ramp.elements
we[0].position, we[0].color = 0.0, (1.18, .84, .48, 1)
we[1].position, we[1].color = .75, (.50, .60, .82, 1)
k = we.new(.16); k.color = (1.05, .86, .62, 1)
k = we.new(.38); k.color = (.74, .77, .82, 1)
tint.operation = "MULTIPLY"
l.new(gam.outputs[0], tint.inputs[0]); l.new(warmth.outputs[0], tint.inputs[1]); 
# The light it casts is a bit warmer than the sky you see, so shaded wheat stays brown and does not turn green.
lp, mx, wm = n.new("ShaderNodeLightPath"), n.new("ShaderNodeMix"), n.new("ShaderNodeVectorMath")
mx.data_type, wm.operation, wm.inputs[1].default_value = "RGBA", "MULTIPLY", (1.10, 1.0, .86)
l.new(tint.outputs[0], wm.inputs[0]); l.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
rgb = [i for i in mx.inputs if i.type == "RGBA"]
l.new(wm.outputs[0], rgb[0]); l.new(tint.outputs[0], rgb[1]); l.new(next(o for o in mx.outputs if o.type == "RGBA"), bg.inputs[0])
lamp = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
lamp.data.energy, lamp.data.color, lamp.data.angle = 6.5, (1.0, .80, .52), math.radians(.9)
lamp.rotation_euler = (math.radians(90 - 9.0), 0, math.radians(180 + SUN_LEFT))
sc.collection.objects.link(lamp)

cam = bpy.data.objects.new("Rider", bpy.data.cameras.new("Rider"))
sc.collection.objects.link(cam)
cam.data.sensor_fit, cam.data.angle = "VERTICAL", math.radians(FOV)
cam.data.clip_start, cam.data.clip_end = .05, 12000
cam.location, cam.rotation_euler = CAM, (math.radians(90 - DOWN), 0, 0)
sc.camera = cam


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


sc.render.fps = 1  # one frame is one second, so the shutter below is in seconds
moving(cam, SPEED)
for o in same:
    moving(o, 33.0)
for o in other:
    moving(o, -33.0)
sc.frame_set(1)
sc.render.use_motion_blur, sc.render.motion_blur_shutter = True, SHUTTER

sc.render.engine = "CYCLES"
cy = sc.cycles
cy.samples, cy.use_denoising, cy.max_bounces, cy.sample_clamp_indirect = SAMPLES, True, 5, 6
pr = bpy.context.preferences.addons["cycles"].preferences
try:
    pr.compute_device_type = "METAL"
    pr.get_devices()
    for d in pr.devices:
        d.use = d.type == "METAL"
    cy.device = "GPU"
except TypeError:
    print("no metal, using the processor")
sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure = "AgX", "AgX - Punchy", -.55
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1724, 1080, int(SCALE * 100)
sc.render.image_settings.file_format, sc.render.filepath = "PNG", OUT
bpy.ops.render.render(write_still=True)
print("DONE", OUT)
