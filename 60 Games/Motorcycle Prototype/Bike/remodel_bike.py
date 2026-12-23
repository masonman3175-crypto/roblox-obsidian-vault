"""Turns "Sports Bike" by appsnation (Sketchfab, CC Attribution) into our bike:
no mirrors, fluid cup or logos, bigger windscreen, red key tag, flat black, light enough for Roblox.
Run: blender -b -P remodel_bike.py -- <sports_bike.glb> <output folder>
Source space: metres, Z up, front is -Y, rider's right is -X."""
import bpy, bmesh, sys, math, json
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

SRC, OUT = sys.argv[sys.argv.index("--") + 1:][:2]
TAG_TEXT = "DON'T CRASH"
LIMIT = 19500  # Roblox refuses meshes over 20,000 triangles
# name: base colour (linear), metallic, roughness, share of triangles kept
MATS = {
    "carpaint_red": ((.0035, .0035, .004), 0, .42, .35), "paintRed": ((.004, .004, .0045), 0, .55, .3),
    "tire_sw": ((.006, .006, .006), 0, .85, .4), "chrome": ((.035, .035, .038), 1, .42, .1),
    "plastic_rough_grey": ((.006, .006, .0065), 0, .62, .5), "brakes": ((.12, .12, .12), 1, .4, .2),
    "metal_black": ((.012, .012, .013), .6, .5, .22), "metal_rough_plus": ((.02, .02, .022), .8, .45, .3),
    "metal_frey": ((.01, .01, .011), .6, .5, .45), "plasticOrange": ((.012, .012, .012), .5, .5, .4),
    "glass_clear": ((.02, .022, .025), 0, .12, .1), "leather_black": ((.004, .004, .004), 0, .7, .8),
    "glass_orange": ((.25, .06, .004), 0, .25, 1), "glass_red": ((.2, .004, .004), 0, .25, 1),
    "paintGoldSemi": ((.012, .012, .013), .8, .4, .6), "goldChrome": ((.02, .02, .02), .8, .4, 1),
    "plasticBrown": ((.01, .01, .01), 0, .5, 1), "metal_rough": ((.05, .05, .05), 1, .45, .6),
    "metal_blue": ((.35, .2, .05), 1, .35, 1), "plasticRed": ((.42, .012, .01), 0, .5, 1),
    "plastic_rough_black_plus": ((.004, .004, .004), 0, .5, 1), "decals": (None, 0, .6, 1),
    "nut": ((.5, .5, .52), 1, .3, 1), "screen": ((.01, .012, .014), 0, .08, 1),
    "tag": ((.33, .006, .008), 0, .8, 1), "tagText": ((.75, .73, .7), 0, .8, 1), "steel": ((.45, .45, .47), 1, .3, 1),
}


def material(name):
    color, metal, rough, _ = MATS[name]
    m = bpy.data.materials.get("bike_" + name) or bpy.data.materials.new("bike_" + name)
    m.use_nodes = True
    n = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    n.inputs["Base Color"].default_value = (*color, 1)
    n.inputs["Metallic"].default_value, n.inputs["Roughness"].default_value = metal, rough
    if name == "screen":
        n.inputs["Alpha"].default_value = .34
        m.surface_render_method = "BLENDED"
    return m


def obj(name, bm, mat):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def loose(bm):
    seen = set()
    for v in bm.verts:
        if v in seen:
            continue
        stack, part = [v], []
        seen.add(v)
        while stack:
            u = stack.pop()
            part.append(u)
            for e in u.link_edges:
                w = e.other_vert(u)
                if w not in seen:
                    seen.add(w)
                    stack.append(w)
        yield part


def verdict(mat, lo, hi):
    """What to do with one loose piece: drop it, or give it its own material."""
    mid = (lo + hi) / 2
    if hi.z > 1.0 and mid.y < -.5 and abs(mid.x) > .23:
        return "drop"  # mirrors
    if lo.x > -.155 and hi.x < -.05 and lo.y > -.48 and hi.y < -.42 and lo.z > .965:
        return "drop"  # brake fluid cup ("the bell") with its lid and bracket
    if mat == "decals":  # every logo goes, plain switch symbols stay
        return "keep" if lo.z > .92 and -.41 < lo.y and hi.y < -.32 else "drop"
    if mat == "glass_clear" and abs(mid.x) < .01 and hi.z > 1.1:
        return "drop"  # small stock windscreen, a bigger one is built below
    if mat == "glass_clear" and abs(mid.x) < .01 and -.65 < lo.y < -.62:
        return "drop"  # old gauge glass, ours goes there
    if mat in ("chrome", "metal_frey") and abs(mid.x) < .02 and -.48 < mid.y < -.36 and mid.z > .9 and hi.x - lo.x < .06:
        return "nut"
    return "keep"


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
source = [o for o in bpy.data.objects if o.type == "MESH"]
dropped, made = {}, []
for o in source:
    mat = o.data.materials[0].name
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.transform(o.matrix_world)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    groups = {}
    for part in loose(bm):
        lo, hi = (V(f(v.co[i] for v in part) for i in range(3)) for f in (min, max))
        what = verdict(mat, lo, hi)
        groups.setdefault(what, set()).update(part)
        if what == "drop":
            dropped[mat] = dropped.get(mat, 0) + 1
    for what, verts in groups.items():
        if what == "drop":
            continue
        piece = bm.copy()
        piece.verts.ensure_lookup_table()
        bm.verts.index_update()
        keep = {v.index for v in verts}
        bmesh.ops.delete(piece, geom=[v for v in piece.verts if v.index not in keep], context="VERTS")
        name = mat if what == "keep" else what
        made.append((name, obj(name, piece, o.data.materials[0] if name == "decals" else material(name))))
    bm.free()
print("DROPPED", json.dumps(dropped))
for o in source:
    bpy.data.objects.remove(o)

# Slim down
total = 0
for i, (name, ob) in enumerate(made):
    ob.data.calc_loop_triangles()
    before = len(ob.data.loop_triangles)
    ratio = min(MATS[name][3], LIMIT / before) if before > 1500 else 1
    bpy.context.view_layer.objects.active = ob
    if ratio < 1:
        d = ob.modifiers.new("slim", "DECIMATE")
        d.ratio = ratio
        bpy.ops.object.modifier_apply(modifier="slim")
    ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
    with bpy.context.temp_override(active_object=ob, selected_objects=[ob], object=ob):
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38))

# What the key tag lies on
bpy.context.view_layer.update()
bm = bmesh.new()
for name, ob in made:
    if name not in ("screen", "decals", "glass_clear"):
        bm.from_mesh(ob.data)
surface = BVHTree.FromBMesh(bm)
bm.free()


def top(x, y):
    hit = surface.ray_cast(V((x, y, 1.3)), V((0, 0, -1)))[0]
    return hit.z if hit else .9


def tube(points, r, closed=False, seg=10):
    bm, rings = bmesh.new(), []
    for i, p in enumerate(points):
        n = len(points)
        a = points[(i - 1) % n] if closed or i else p
        b = points[(i + 1) % n] if closed or i < n - 1 else p
        d = (b - a).normalized()
        u = d.orthogonal().normalized() if not rings else (u - d * u.dot(d)).normalized()
        w = d.cross(u)
        rings.append([bm.verts.new(p + (u * math.cos(k * math.tau / seg) + w * math.sin(k * math.tau / seg)) * r) for k in range(seg)])
    for i in range(len(rings) if closed else len(rings) - 1):
        a, b = rings[i], rings[(i + 1) % len(rings)]
        for k in range(seg):
            bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    if not closed:
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


# Bigger windscreen: bottom edge follows the nose, top is a tall rounded bubble
ROWS, COLS = 16, 32
bm, grid = bmesh.new(), []
for i in range(ROWS + 1):
    t, row = i / ROWS, []
    for j in range(COLS + 1):
        a = j / COLS * 2 - 1
        base = V((.142 * a, -.765 + .20 * a * a, 0))
        base.z = top(base.x, base.y) - .004
        tip = V((.165 * a, -.500 + .075 * a * a, 1.245 - .15 * abs(a) ** 2.6))
        p = base.lerp(tip, t)
        bulge = math.sin(math.pi * t)
        row.append(bm.verts.new(p + V((.012 * a, -.022 * (1 - a * a * .6), .012)) * bulge))
    grid.append(row)
for i in range(ROWS):
    for j in range(COLS):
        bm.faces.new((grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]))
rim = [grid[i][0].co.copy() for i in range(ROWS)] + [v.co.copy() for v in grid[-1]] + [grid[i][-1].co.copy() for i in range(ROWS - 1, -1, -1)]
made.append(("screen", obj("windscreen", bm, material("screen"))))
made[-1][1].data.polygons.foreach_set("use_smooth", [True] * ROWS * COLS)
made.append(("plastic_rough_black_plus", obj("screenRim", tube(rim, .0022, seg=8), material("plastic_rough_black_plus"))))

# Key, ring and tag
KEY = V((.050, -.428, .958))
made.append(("metal_frey", obj("keyLock", tube([V((KEY.x, KEY.y, top(KEY.x, KEY.y) - .01)), V((KEY.x, KEY.y, KEY.z))], .013, seg=24), material("metal_frey"))))
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1)
for v in bm.verts:
    v.co = V((v.co.x * .007, v.co.y * .020, v.co.z * .034)) + KEY + V((0, 0, .015))
bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.0022, segments=2, affect="EDGES")
made.append(("plastic_rough_black_plus", obj("keyHead", bm, material("plastic_rough_black_plus"))))
c = KEY + V((.006, .012, .026))
made.append(("steel", obj("keyRing", tube([c + V((.012 * math.cos(a), .009 * math.sin(a), .006 * math.cos(a))) for a in [k * math.tau / 28 for k in range(28)]], .0011, True), material("steel"))))

LEN, HALF, N = .150, .0145, 60
start, way = V((.054, -.410)), V((.05, .999)).normalized()
line = []
for i in range(N + 1):
    p = start + way * (LEN * i / N)
    line.append(V((p.x, p.y, max(top(p.x + dx, p.y) for dx in (-HALF, 0, HALF)) + .004)))
line[0].z = max(line[0].z, c.z - .008)
for _ in range(600):  # cloth bridges small dips instead of following them
    for i in range(1, N):
        line[i].z = max(line[i].z, (line[i - 1].z + line[i + 1].z) / 2)
dist = [0]
for a, b in zip(line, line[1:]):
    dist.append(dist[-1] + (b - a).length)
total_len = dist[-1]


def on_tag(u, v, lift=0):
    """u = metres along the tag from the key, v = metres across."""
    u = min(max(u, 0), total_len - 1e-6)
    i = next(i for i in range(N) if dist[i + 1] >= u)
    d = (line[i + 1] - line[i]).normalized()
    side = d.cross(V((0, 0, 1))).normalized()
    up = side.cross(d)
    ripple = .0012 * math.sin(u * 70) + .0016 * (v / HALF) * math.sin(u * 38 + 1)
    return line[i].lerp(line[i + 1], (u - dist[i]) / (dist[i + 1] - dist[i])) + side * v + up * (lift + ripple)


def strip(u0, u1, v0, v1, lift, nu, thick=0):
    bm = bmesh.new()
    g = [[bm.verts.new(on_tag(u0 + (u1 - u0) * i / nu, v0 + (v1 - v0) * j / 4, lift)) for j in range(5)] for i in range(nu + 1)]
    for i in range(nu):
        for j in range(4):
            bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum(f.normal.z for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    if thick:
        bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=thick)
    return bm


made.append(("tag", obj("tag", strip(.001, total_len, -HALF, HALF, .001, 60, .0014), material("tag"))))
for s in (-1, 1):
    made.append(("tagText", obj("tagEdge", strip(.004, total_len - .003, s * (HALF - .0022), s * (HALF - .0014), .0030, 50), material("tagText"))))
eye = on_tag(.0055, 0, .003)
made.append(("steel", obj("tagEyelet", tube([eye + V((.0034 * math.cos(a), .0034 * math.sin(a), 0)) for a in [k * math.tau / 20 for k in range(20)]], .0009, True, 8), material("steel"))))

curve = bpy.data.curves.new("tagText", "FONT")
curve.body, curve.size = TAG_TEXT.replace(" ", "  "), .02
curve.font = bpy.data.fonts.load("C:/Windows/Fonts/impact.ttf")
curve.align_x, curve.resolution_u = "LEFT", 3
t = bpy.data.objects.new("t", curve)
bpy.context.scene.collection.objects.link(t)
bpy.context.view_layer.update()
bm = bmesh.new()
bm.from_mesh(t.to_mesh())
bpy.data.objects.remove(t)
lo, hi = (V(f(v.co[i] for v in bm.verts) for i in range(3)) for f in (min, max))
for k in range(1, 60):
    x = lo.x + (hi.x - lo.x) * k / 60
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(x, 0, 0), plane_no=(1, 0, 0))
for v in bm.verts:
    a, b = (v.co.x - lo.x) / (hi.x - lo.x), (v.co.y - lo.y) / (hi.y - lo.y) - .5
    v.co = on_tag(.013 + a * (total_len - .020), -b * .0175, .0034)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
if sum(f.normal.z for f in bm.faces) < 0:
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
made.append(("tagText", obj("tagLetters", bm, material("tagText"))))

# Join by material, check the limit, export
report = []
for name in dict.fromkeys(n for n, _ in made):
    obs = [o for n, o in made if n == name]
    chunks, room = [[]], LIMIT
    for o in obs:
        o.data.calc_loop_triangles()
        n = len(o.data.loop_triangles)
        if n > room:
            chunks.append([])
            room = LIMIT
        chunks[-1].append(o)
        room -= n
    for k, chunk in enumerate(c for c in chunks if c):
        bpy.ops.object.select_all(action="DESELECT")
        for o in chunk:
            o.select_set(True)
        bpy.context.view_layer.objects.active = chunk[0]
        if len(chunk) > 1:
            bpy.ops.object.join()
        o = chunk[0]
        o.name = f"{name}_{k + 1}"
        o.data.calc_loop_triangles()
        report.append((o.name, len(o.data.loop_triangles)))
        assert report[-1][1] < 20000, report[-1]
print("MESHES", len(report), "TRIS", sum(n for _, n in report), report)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(filepath=OUT + "/Superbike.glb", use_selection=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT + "/Superbike.blend")
