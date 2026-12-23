"""Turns "Sports Bike" by appsnation (Sketchfab, CC Attribution) into our bike:
no mirrors, fluid cup or logos, bigger windscreen with no line on top, small lit dash, heavy key tag, flat black with some chrome.
Run: blender -b -P remodel_bike.py -- <sports_bike.glb> <output folder>
Meshes come out named <moving group>__<material>_<n>.
Source space: metres, Z up, front is -Y, rider's right is -X."""
import bpy, bmesh, sys, os, math, json
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

SRC, OUT = sys.argv[sys.argv.index("--") + 1:][:2]
HERE = os.path.dirname(os.path.abspath(__file__))
LIMIT = 19500  # Roblox refuses meshes over 20,000 triangles
EYE = V((0, -.05, 1.27))
# name: base colour (linear), metallic, roughness, tiling texture, strength
MATS = {
    "paint": ((.0040, .0040, .0045), 0, .60, "grain", .10), "satin": ((.009, .009, .010), .4, .55, "grain", .15),
    "plastic": ((.0065, .0065, .007), 0, .64, "grain", .4), "rubber": ((.006, .006, .006), 0, .82, "grain", .8),
    "tire": ((.007, .007, .007), 0, .88, "grain", .5), "chrome": ((.58, .58, .60), 1, .20, None, 0),
    "steel": ((.20, .20, .21), 1, .36, "brushed", .25), "alloy": ((.035, .035, .038), .9, .45, "grain", .3),
    "gunmetal": ((.014, .014, .015), .7, .48, "grain", .25), "gold": ((.36, .20, .05), 1, .34, None, 0),
    "leather": ((.005, .005, .005), 0, .70, "leather", .9), "lens": ((.02, .022, .025), 0, .12, None, 0),
    "amber": ((.45, .11, .006), 0, .25, None, 0), "redLens": ((.35, .006, .006), 0, .2, None, 0),
    "btnRed": ((.50, .012, .010), 0, .45, None, 0), "btnWhite": ((.62, .62, .60), 0, .5, None, 0),
    "screen": ((.01, .012, .014), 0, .08, None, 0), "decals": (None, 0, .6, None, 0),
    "dash": (None, 0, .2, None, 0), "tag": (None, 0, .92, None, 0),
}
TILE = {"leather": .045, "grain": .03, "weave": .016, "brushed": .05}


# ---------- tiling textures, made here so there is nothing to license ----------
def save_normal(name, h, strength):
    dx, dy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength
    n = np.dstack((-dx, -dy, np.ones_like(h)))
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    img = bpy.data.images.new("n_" + name, h.shape[1], h.shape[0])
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(np.dstack((n * .5 + .5, np.ones_like(h))).astype(np.float32).ravel())
    img.filepath_raw, img.file_format = f"{OUT}/n_{name}.png", "PNG"
    img.save()
    return img


def save_image(name, rgb, srgb):
    if srgb:  # linear to sRGB, the way PNG colours are stored
        rgb = np.where(rgb <= .0031308, rgb * 12.92, 1.055 * np.maximum(rgb, 1e-9) ** (1 / 2.4) - .055)
    h, w = rgb.shape[:2]
    img = bpy.data.images.new(name, w, h)
    img.colorspace_settings.name = "sRGB" if srgb else "Non-Color"
    img.pixels.foreach_set(np.dstack((rgb, np.ones((h, w)))).astype(np.float32).ravel())
    img.filepath_raw, img.file_format = f"{OUT}/{name}.png", "PNG"
    img.save()
    return img


def fourier(rng, falloff, stretch=1):
    f = np.fft.fftfreq(512) * 512
    d = np.hypot(f[None, :] * stretch, f[:, None])
    h = np.fft.ifft2(np.fft.fft2(rng.standard_normal((512, 512))) * np.exp(-((d - falloff) / (falloff * .5)) ** 2)).real
    return h / h.std()


def textures():
    rng = np.random.default_rng(7)
    p = rng.random((700, 2)) * 512
    yy, xx = np.mgrid[0:512, 0:512]
    f1, f2 = np.full((512, 512), 1e9), np.full((512, 512), 1e9)
    for x, y in p:
        dx, dy = np.abs(xx - x), np.abs(yy - y)
        d = np.hypot(np.minimum(dx, 512 - dx), np.minimum(dy, 512 - dy))
        f2 = np.minimum(np.maximum(f1, d), f2)
        f1 = np.minimum(f1, d)
    cells = np.clip((f2 - f1) / 5, 0, 1) ** .6
    u, v = xx / 512 * math.tau * 16, yy / 512 * math.tau * 16
    over = np.sign(np.sin(u) * np.sin(v))
    weave = np.where(over > 0, np.abs(np.sin(u)), np.abs(np.sin(v))) + .12 * fourier(rng, 60)
    return {"leather": save_normal("leather", cells + .1 * fourier(rng, 50), 1.6), "grain": save_normal("grain", fourier(rng, 70), .16),
            "weave": save_normal("weave", weave, 1.5), "brushed": save_normal("brushed", fourier(rng, 70, 14), .10)}


def principled(m):
    m.use_nodes = True
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def material(name):
    if "bike_" + name in bpy.data.materials:
        return bpy.data.materials["bike_" + name]
    color, metal, rough, tex, strength = MATS[name]
    m = bpy.data.materials.new("bike_" + name)
    n, nodes, links = principled(m), m.node_tree.nodes, m.node_tree.links
    n.inputs["Metallic"].default_value, n.inputs["Roughness"].default_value = metal, rough
    if color and name not in ("screen", "lens"):
        spots = np.clip(SPOTS, -2.5, 2.5)[..., None]
        packed = np.dstack((np.ones_like(SPOTS), np.clip(rough * (1 + .10 * SPOTS), .05, 1), np.full_like(SPOTS, metal)))
        for kind, rgb in (("color", np.array(color) * (1 + .07 * spots)), ("orm", packed)):
            img = nodes.new("ShaderNodeTexImage")
            img.image = save_image(f"{kind}_{name}", rgb, kind == "color")
            if kind == "color":
                links.new(img.outputs[0], n.inputs["Base Color"])
            else:
                split = nodes.new("ShaderNodeSeparateColor")
                links.new(img.outputs[0], split.inputs[0])
                links.new(split.outputs[1], n.inputs["Roughness"])
                links.new(split.outputs[2], n.inputs["Metallic"])
    elif color:
        n.inputs["Base Color"].default_value = (*color, 1)
    if name in ("dash", "tag"):
        img = nodes.new("ShaderNodeTexImage")
        img.image = bpy.data.images.load(f"{HERE}/{'Dash Screen' if name == 'dash' else 'Tag Not Real'}.png")
        links.new(img.outputs[0], n.inputs["Base Color"])
        if name == "dash":
            links.new(img.outputs[0], n.inputs["Emission Color"])
            n.inputs["Emission Strength"].default_value = 1.6
    if tex:
        img, nm = nodes.new("ShaderNodeTexImage"), nodes.new("ShaderNodeNormalMap")
        img.image, nm.inputs["Strength"].default_value = TEX[tex], strength
        links.new(img.outputs[0], nm.inputs["Color"])
        links.new(nm.outputs[0], n.inputs["Normal"])
    if name == "screen":
        n.inputs["Alpha"].default_value = .34
        m.surface_render_method = "BLENDED"
    return m


# ---------- helpers ----------
def obj(name, bm):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def add(mat, ob, smooth=38, group="body"):
    """Register a finished piece: material, shading, tiling UVs."""
    me = ob.data
    if mat != "decals":
        me.materials.clear()
        me.materials.append(material(mat))
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(smooth))
    if mat not in ("decals", "dash", "tag"):
        while me.uv_layers:
            me.uv_layers.remove(me.uv_layers[0])
        uv, size = me.uv_layers.new(name="UVMap").data, TILE.get(MATS[mat][3], .05)
        for f in me.polygons:
            k = max(range(3), key=lambda i: abs(f.normal[i]))
            i, j = [(1, 2), (0, 2), (0, 1)][k]
            for li in f.loop_indices:
                c = me.vertices[me.loops[li].vertex_index].co
                uv[li].uv = (c[i] / size, c[j] / size)
    made.append((mat, ob, group))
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


def tube(points, r, closed=False, seg=10):
    bm, rings, n = bmesh.new(), [], len(points)
    for i, p in enumerate(points):
        a = points[(i - 1) % n] if closed or i else p
        b = points[(i + 1) % n] if closed or i < n - 1 else p
        d = (b - a).normalized()
        u = d.orthogonal().normalized() if not rings else (u - d * u.dot(d)).normalized()
        w = d.cross(u)
        rings.append([bm.verts.new(p + (u * math.cos(k * math.tau / seg) + w * math.sin(k * math.tau / seg)) * r) for k in range(seg)])
    for i in range(n if closed else n - 1):
        a, b = rings[i], rings[(i + 1) % n]
        for k in range(seg):
            bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    if not closed:
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def slab(outline, place, thick, bevel):
    """Flat outline (a, b) pushed through place(a, b, depth) with rounded edges."""
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new((a, b, 0)) for a, b in outline])
    top_ = bmesh.ops.extrude_face_region(bm, geom=[f])["geom"]
    bmesh.ops.translate(bm, verts=[g for g in top_ if isinstance(g, bmesh.types.BMVert)], vec=(0, 0, thick))
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=3, affect="EDGES")
    xs = [v.co.x for v in bm.verts]
    for k in range(1, 14):
        x = min(xs) + (max(xs) - min(xs)) * k / 14
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(x, 0, 0), plane_no=(1, 0, 0))
    for v in bm.verts:
        v.co = place(*v.co)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


# ---------- sort every loose piece of the bought model ----------
def moves(mat, lo, hi):
    """Which moving part of the bike a piece belongs to."""
    mid, wide = (lo + hi) / 2, max(abs(lo.x), abs(hi.x))
    if mat == "metal_black" and hi.x - lo.x > .17 and lo.z > .9 and hi.z < .96:
        return "brakeLever" if mid.x < 0 else "clutchLever"
    if mat == "paintGoldSemi" and lo.y < -.6:
        return "bars"  # upper fork tubes
    if lo.z > .86 and lo.y > -.53 and hi.y < -.30:
        return "body" if wide < .062 and lo.y > -.411 else "bars"
    for wheel, y, z in (("frontWheel", -.7285, .2965), ("rearWheel", .7455, .3165)):
        reach = math.hypot(max(abs(lo.y - y), abs(hi.y - y)), max(abs(lo.z - z), abs(hi.z - z)))
        centred = math.hypot(mid.y - y, mid.z - z) < .02
        if mat in ("tire_sw", "paintRed") and centred:
            return wheel
        if wheel == "frontWheel" and wide < .0645 and reach < .24 and mat != "metal_frey":
            return wheel
        if wheel == "rearWheel" and (centred and wide < .177 or lo.x > .1 and wide < .145 and reach < .15):
            return wheel
    if hi.y < -.49 and hi.z < .63 and wide < .14 and math.hypot(mid.y + .7285, mid.z - .2965) < .34 and mat != "plastic_rough_grey":
        return "frontFork"
    if mid.y > .42 and hi.y > .5 and lo.z < .57 and hi.z < .6 and wide < .215 and mat != "metal_rough":
        return "rearFork"
    return "body"


def verdict(mat, lo, hi):
    """Which of our materials a loose piece gets, or drop."""
    mid, near = (lo + hi) / 2, lo.z > .9 and hi.y < -.25
    if hi.z > 1.0 and mid.y < -.5 and abs(mid.x) > .09 and hi.x - lo.x < .35 and mat != "carpaint_red":
        return "drop"  # mirrors
    if lo.x > -.155 and hi.x < -.05 and lo.y > -.48 and hi.y < -.42 and lo.z > .965:
        return "drop"  # brake fluid cup
    if mat == "decals":  # every logo goes, plain switch symbols stay
        return "decals" if lo.z > .92 and -.41 < lo.y and hi.y < -.32 else "drop"
    if abs(mid.x) < .08 and lo.y > -.68 and hi.y < -.575 and lo.z > .885:
        return "drop"  # stock gauge
    if mat == "glass_clear":
        return "drop" if abs(mid.x) < .01 and hi.z > 1.1 else "lens"
    if mat == "carpaint_red":
        return "paint"
    if mat == "chrome":
        return "chrome" if near or hi.x - lo.x > .02 else "steel"
    if mat == "metal_rough_plus":
        if near:
            return "steel" if hi.z - lo.z < .07 and hi.x - lo.x > .12 else "alloy"
        return "satin" if hi.x - lo.x > .37 and mid.y < -.4 else "alloy"
    if mat == "metal_frey":
        return "satin" if lo.z > .88 else "gunmetal"
    if mat == "metal_black":
        return "gunmetal"
    if mat == "plastic_rough_grey":
        if near and lo.x > .18 and hi.x < .215 and hi.x - lo.x < .021:
            return "btnRed" if lo.z < .93 else "btnWhite"
        return "rubber" if near and abs(mid.x) > .26 else "plastic"
    return {"paintRed": "gunmetal", "tire_sw": "tire", "brakes": "steel", "plasticOrange": "gold", "leather_black": "leather", "glass_orange": "amber",
            "glass_red": "redLens", "paintGoldSemi": "chrome", "goldChrome": "gunmetal", "plasticBrown": "plastic", "metal_rough": "steel",
            "metal_blue": "gold", "plasticRed": "btnRed", "plastic_rough_black_plus": "plastic"}[mat]


bpy.ops.wm.read_factory_settings(use_empty=True)
TEX, made = textures(), []
SPOTS = fourier(np.random.default_rng(3), 24)[::4, ::4]
bpy.ops.import_scene.gltf(filepath=SRC)
for o in [o for o in bpy.data.objects if o.type == "MESH"]:
    mat = o.data.materials[0].name
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.transform(o.matrix_world)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    groups = {}
    for part in loose(bm):
        lo, hi = (V(f(v.co[i] for v in part) for i in range(3)) for f in (min, max))
        what, seen = verdict(mat, lo, hi), hi.z > .86 and lo.y < -.22 and hi.y < .2
        if what != "drop":
            # seen from the seat keeps every triangle, big pieces go alone
            key = (what, moves(mat, lo, hi), seen, len(made) + len(groups) if seen and len(part) > 1500 else 0)
            groups.setdefault(key, set()).update(part)
    bm.verts.index_update()
    for (what, group, seen, _), verts in groups.items():
        keep = {v.index for v in verts}
        piece = bm.copy()
        piece.verts.ensure_lookup_table()
        bmesh.ops.delete(piece, geom=[v for v in piece.verts if v.index not in keep], context="VERTS")
        ob = obj(what, piece)
        if what == "decals":
            ob.data.materials.append(o.data.materials[0])
        ob.data.calc_loop_triangles()
        n = len(ob.data.loop_triangles)
        ratio = 1 if seen or n < 1200 else {"steel": .10, "chrome": .10, "gunmetal": .22, "alloy": .25, "lens": .08}.get(what, .35)
        ratio = min(ratio, LIMIT / n)
        if ratio < 1:
            bpy.context.view_layer.objects.active = ob
            ob.modifiers.new("slim", "DECIMATE").ratio = ratio
            bpy.ops.object.modifier_apply(modifier="slim")
        add(what, ob, group=group)
    bm.free()
    bpy.data.objects.remove(o)

bm = bmesh.new()
for mat, ob, _ in made:
    if mat not in ("decals", "lens"):
        bm.from_mesh(ob.data)
surface = BVHTree.FromBMesh(bm)
bm.free()


def top(x, y):
    hit = surface.ray_cast(V((x, y, 1.3)), V((0, 0, -1)))[0]
    return hit.z if hit else .9


# Bigger windscreen: bottom edge follows the nose, top is a tall rounded bubble
ROWS, COLS = 16, 32
bm, grid = bmesh.new(), []
for i in range(ROWS + 1):
    t, row = i / ROWS, []
    for j in range(COLS + 1):
        a = math.sin((j / COLS - .5) * math.pi)
        base = V((.142 * a, -.765 + .20 * a * a, 0))
        base.z = top(base.x, base.y) - .004
        tip = V((.165 * a, -.500 + .075 * a * a, 1.055 + .19 * math.sqrt(max(0, 1 - abs(a) ** 2.8))))
        p = base.lerp(tip, t)
        bulge = math.sin(math.pi * t)
        row.append(bm.verts.new(p + V((.012 * a, -.022 * (1 - a * a * .6), .012)) * bulge))
    grid.append(row)
for i in range(ROWS):
    for j in range(COLS):
        bm.faces.new((grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]))
for j in (0, -1):
    side = [row[j].co.copy() for row in grid]
    n = len(side) - 1
    bm2 = tube(side, 1, seg=8)
    bm2.verts.ensure_lookup_table()
    for i, p in enumerate(side):
        size = .0026 * min(1, (n - i) / 5 + .12)
        for v in bm2.verts[i * 8:i * 8 + 8]:
            v.co = p + (v.co - p) * size
    add("plastic", obj("screenRim", bm2))
add("screen", obj("windscreen", bm), 180)

# ---------- dash: small lit screen ----------
W, H = .058, .0335
look = (EYE - V((0, -.612, .985))).normalized()
tilt = V((0, look.y, look.z * .9)).normalized()
right, up = V((-1, 0, 0)), V((0, -tilt.z, tilt.y))
face = lambda a, b, d: V((0, -.612, .987)) + right * a + up * b + tilt * d
c = .013
case = [(-W - .006 + c, -H - .006), (W + .006 - c, -H - .006), (W + .006, -H - .006 + c), (W + .006, H + .007 - c), (W + .006 - c, H + .007), (-W - .006 + c, H + .007), (-W - .006, H + .007 - c), (-W - .006, -H - .006 + c)]
add("plastic", obj("dashCase", slab(case, lambda a, b, d: face(a, b, d - .015), .0145, .0022)), 40)
bm = bmesh.new()
uv = bm.loops.layers.uv.new("UVMap")
c = .008
glass = [(-W + c, -H), (W - c, -H), (W, -H + c), (W, H - c), (W - c, H), (-W + c, H), (-W, H - c), (-W, -H + c)]
f = bm.faces.new([bm.verts.new(face(a, b, .0002)) for a, b in glass])
for loop, (a, b) in zip(f.loops, glass):
    loop[uv].uv = (a / W / 2 + .5, b / H / 2 + .5)
bm.normal_update()
if f.normal.dot(tilt) < 0:
    f.normal_flip()
add("dash", obj("dashScreen", bm))
add("satin", obj("dashStem", slab([(-.030, -.045), (.030, -.045), (.022, .01), (-.022, .01)], lambda a, b, d: face(a, b - .012, d - .040), .028, .003)))

# ---------- key, ring, tag ----------
KEY = V((.050, -.428, .958))
add("steel", obj("keyLock", tube([V((KEY.x, KEY.y, top(KEY.x, KEY.y) - .01)), KEY], .013, seg=28)), group="bars")
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1)
for v in bm.verts:
    v.co = V((v.co.x * .007, v.co.y * .020, v.co.z * .034)) + KEY + V((0, 0, .015))
bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.0022, segments=2, affect="EDGES")
add("plastic", obj("keyHead", bm), group="bars")
c = KEY + V((.006, .012, .026))
add("chrome", obj("keyRing", tube([c + V((.012 * math.cos(a), .009 * math.sin(a), .006 * math.cos(a))) for a in [k * math.tau / 32 for k in range(32)]], .0013, True)), group="bars")

# Tag: thick stitched webbing. It sags under its own weight and rests on the bike.
LEN, HALF, THICK, N = .135, .0135, .0034, 90
start, way = V((.054, -.410, 0)), V((.05, .999, 0)).normalized()
side = V((way.y, -way.x, 0))
low = []
for i in range(N + 1):
    p = start + way * (LEN * i / N)
    low.append(max(top(*(p + side * v).xy) for v in (-HALF, -HALF / 2, 0, HALF / 2, HALF)) + .0004)
z = low[:]
z[0] = max(low[0], c.z - .010)
for _ in range(4000):
    for i in range(1, N):
        z[i] = max(low[i], (z[i - 1] + z[i + 1]) / 2 - .000012)
    z[N] = max(low[N], 2 * z[N - 1] - z[N - 2] - .000012)
for _ in range(12):  # thick webbing can't fold sharply
    z = [z[0]] + [max(low[i], (z[i - 1] + 2 * z[i] + z[i + 1]) / 4) for i in range(1, N)] + [z[N]]
line = [start + way * (LEN * i / N) + V((0, 0, z[i])) for i in range(N + 1)]
EDGE = [(-1, .30), (-.95, .08), (-.80, 0), (.80, 0), (.95, .08), (1, .30), (1, .70), (.95, .92), (.80, 1), (.4, 1), (0, 1), (-.4, 1), (-.80, 1), (-.95, .92), (-1, .70)]
bm, rings = bmesh.new(), []
uv = bm.loops.layers.uv.new("UVMap")
for i, p in enumerate(line):
    d = (line[min(i + 1, N)] - line[max(i - 1, 0)]).normalized()
    lift = side.cross(d)
    if lift.z < 0:
        lift = -lift
    end = min(i, N - i)
    squash, narrow = (.45, .97) if end == 0 else (.85, .995) if end == 1 else (1, 1)
    rings.append([bm.verts.new(p + side * (a * HALF * narrow) + lift * ((b - .5) * THICK * squash + THICK / 2)) for a, b in EDGE])
K = len(EDGE)
for i in range(N):
    for k in range(K):
        q = (k + 1) % K
        f = bm.faces.new((rings[i][k], rings[i][q], rings[i + 1][q], rings[i + 1][k]))
        for loop, (row, e) in zip(f.loops, ((i, k), (i, q), (i + 1, q), (i + 1, k))):
            loop[uv].uv = (.004 + .992 * row / N, .5 - EDGE[e][0] * .49)
for ring, u in ((rings[0], .004), (rings[-1], .996)):
    for loop in bm.faces.new(ring).loops:
        loop[uv].uv = (u, .5)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
add("tag", obj("tag", bm), 60, "tag")
e = line[4] + V((0, 0, THICK + .0009))
add("chrome", obj("eyelet", tube([e + V((.0034 * math.cos(a), .0034 * math.sin(a), 0)) for a in [k * math.tau / 24 for k in range(24)]], .0009, True, 8)), group="tag")
print("TAG height at key, middle, end", *(round(z[i], 4) for i in (0, N // 2, N)), "resting on", sum(z[i] - low[i] < .0005 for i in range(N + 1)), "of", N + 1)

# ---------- join by material, check the limit, export ----------
report = []
for group, name in dict.fromkeys((g, n) for n, _, g in made):
    chunks, room = [[]], LIMIT
    for o in sorted((o for n, o, g in made if (g, n) == (group, name)), key=lambda o: -len(o.data.polygons)):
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
        o.name = f"{group}__{name}_{k + 1}"
        o.data.calc_loop_triangles()
        report.append((o.name, len(o.data.loop_triangles)))
        assert report[-1][1] < 20000, report[-1]
print("MESHES", len(report), "TRIS", sum(n for _, n in report), report)
json.dump({"start": [*start], "way": [*way], "floor": low, "rest": z, "length": LEN, "half": HALF, "thick": THICK,
           "dash": [[*face(0, 0, .0004)], [*right], [*up], [*tilt], W, H]}, open(OUT + "/tag.json", "w"))
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT + "/Superbike.blend")
