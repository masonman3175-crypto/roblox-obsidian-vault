"""Turns "Sports Bike" by appsnation (Sketchfab, CC Attribution) into our bike:
no mirrors, fluid cup or logos, frameless screen on side mounts, lit dash, cloth key tag, gloves and sleeves.
Run: blender -b -P remodel_bike.py -- <sports_bike.glb> <output folder>
Source space: metres, Z up, front is -Y, rider's right is -X."""
import bpy, bmesh, sys, os, math, json
import numpy as np
from mathutils import Vector as V, Matrix, noise
from mathutils.bvhtree import BVHTree

SRC, OUT = sys.argv[sys.argv.index("--") + 1:][:2]
HERE = os.path.dirname(os.path.abspath(__file__))
LIMIT = 19500  # Roblox refuses meshes over 20,000 triangles
EYE = V((0, -.05, 1.27))
# name: base colour (linear), metallic, roughness, tiling texture, strength
MATS = {
    "paint": ((.003, .003, .0034), 0, .36, None, 0), "satin": ((.007, .007, .008), .2, .45, "grain", .15),
    "plastic": ((.010, .010, .011), 0, .58, "grain", .55), "rubber": ((.008, .008, .008), 0, .82, "grain", .8),
    "tire": ((.010, .010, .010), 0, .88, "grain", .5), "chrome": ((.62, .62, .64), 1, .16, None, 0),
    "steel": ((.36, .36, .37), 1, .32, "brushed", .25), "alloy": ((.20, .20, .21), 1, .42, "grain", .3),
    "gunmetal": ((.055, .055, .060), 1, .40, "grain", .25), "gold": ((.50, .27, .06), 1, .28, None, 0),
    "leather": ((.007, .007, .007), 0, .56, "leather", .9), "pad": ((.018, .018, .019), 0, .5, "leather", .6),
    "carbon": ((.009, .009, .010), 0, .48, "grain", .4), "stretch": ((.010, .010, .010), 0, .85, "weave", .8),
    "cloth": ((.010, .010, .011), 0, .90, "weave", 1.0), "lens": ((.05, .055, .06), 0, .08, None, 0),
    "amber": ((.45, .11, .006), 0, .25, None, 0), "redLens": ((.35, .006, .006), 0, .2, None, 0),
    "btnRed": ((.50, .012, .010), 0, .45, None, 0), "btnWhite": ((.62, .62, .60), 0, .5, None, 0),
    "screen": ((.035, .04, .045), 0, .05, None, 0), "decals": (None, 0, .6, None, 0),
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
    if color:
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
        n.inputs["Alpha"].default_value = .13
        m.surface_render_method = "BLENDED"
    if name == "paint":
        n.inputs["Coat Weight"].default_value, n.inputs["Coat Roughness"].default_value = .35, .12
    return m


# ---------- helpers ----------
def obj(name, bm):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def add(mat, ob, smooth=38):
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
    made.append((mat, ob))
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
            key = (what, seen, len(made) + len(groups) if seen and len(part) > 1500 else 0)
            groups.setdefault(key, set()).update(part)
    bm.verts.index_update()
    for (what, seen, _), verts in groups.items():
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
        add(what, ob)
    bm.free()
    bpy.data.objects.remove(o)

bm = bmesh.new()
for mat, ob in made:
    if mat not in ("decals", "lens"):
        bm.from_mesh(ob.data)
surface = BVHTree.FromBMesh(bm)
bm.free()


def top(x, y):
    hit = surface.ray_cast(V((x, y, 1.3)), V((0, 0, -1)))[0]
    return hit.z if hit else .9


# ---------- windscreen: no frame, held by two side mounts ----------
ROWS, COLS = 18, 40
bm, grid = bmesh.new(), []
for i in range(ROWS + 1):
    row = []
    for j in range(COLS + 1):
        q = (j / COLS - .5) * math.pi
        s, t = math.sin(q), i / ROWS
        base = V((.156 * s, -.765 + .185 * s * s, 0))
        base.z = min(top(base.x, base.y), .955) - .004
        tip = V((.184 * s, -.490 - .075 * s * s, .985 + .245 * max(0, math.cos(q)) ** .95))
        row.append(bm.verts.new(base.lerp(tip, t) + V((.010 * s, -.026 * (1 - s * s * .6), .010)) * math.sin(math.pi * t)))
    grid.append(row)
for i in range(ROWS):
    for j in range(COLS):
        bm.faces.new((grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]))
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=.0028)
add("screen", obj("windscreen", bm), 60)

ARM = [(.058, .990), (.090, 1.001), (.170, 1.003), (.232, 1.014), (.238, 1.006), (.226, .962), (.203, .955), (.190, .975), (.160, .983), (.118, .979), (.090, .966), (.058, .960)]
for m in (1, -1):
    sweep = lambda a, d: V((m * a, -.600 + 1.75 * a * a + d - .009, 0))
    add("satin", obj("arm", slab(ARM, lambda a, b, d: sweep(a, d) + V((0, 0, b)), .009, .0018)), 40)
    for a, z in ((.212, .984), (.140, .991), (.082, .983)):
        add("chrome", obj("bolt", tube([sweep(a, .007) + V((0, 0, z)), sweep(a, .0115) + V((0, 0, z))], .0042, seg=6)), 30)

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
KEY = V((.036, -.432, .955))
add("steel", obj("keyLock", tube([V((KEY.x, KEY.y, top(KEY.x, KEY.y) - .01)), KEY], .0105, seg=28)))
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1)
for v in bm.verts:
    v.co = V((v.co.x * .006, v.co.y * .019, v.co.z * .030)) + KEY + V((0, 0, .014))
bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.0024, segments=3, affect="EDGES")
add("plastic", obj("keyHead", bm))
c = KEY + V((0, .0165, .0150))  # ring hangs down from the hole in the key
add("chrome", obj("keyRing", tube([c + V((.0015 * math.sin(a), .0105 * math.cos(a), .0080 * math.sin(a) - .0035 * math.cos(a))) for a in [k * math.tau / 32 for k in range(32)]], .0010, True)))

# Cloth settled by hand: gravity, a little wind from the front, lying on a height map of the bike.
# shortcut: Blender's own cloth explodes at this size
LEN, HALF, NU, NV = .135, .0130, 54, 10
hang = np.array(c + V((0, .0100, -.0030)))
STEP, X0, Y0, NX, NY = .002, -.045, -.47, 80, 190
ground = np.array([[top(X0 + i * STEP, Y0 + j * STEP) for i in range(NX)] for j in range(NY)])
ground = np.maximum(ground, .915)
for _ in range(10):  # cloth spans small gaps
    pad = np.pad(ground, 1, mode="edge")
    ground = np.maximum(ground, (pad[:-2, 1:-1] + pad[2:, 1:-1] + pad[1:-1, :-2] + pad[1:-1, 2:]) / 4)


def floor(q):
    u, v = np.clip((q[..., 0] - X0) / STEP, 0, NX - 1.001), np.clip((q[..., 1] - Y0) / STEP, 0, NY - 1.001)
    i, j = u.astype(int), v.astype(int)
    u, v = u - i, v - j
    return (ground[j, i] * (1 - u) + ground[j, i + 1] * u) * (1 - v) + (ground[j + 1, i] * (1 - u) + ground[j + 1, i + 1] * u) * v


jj, ii = np.meshgrid(np.arange(NV + 1), np.arange(NU + 1))
pos = hang + np.dstack(((jj / NV - .5) * 2 * HALF, LEN * ii / NU, .012 * ii / NU + .0006 * np.sin(ii * .35 + jj * .3)))
old, held = pos.copy(), (ii == 0) & (np.abs(jj - NV / 2) < 4)
fixed = pos[held].copy()


def pull(di, dj, stiff):
    """Keep neighbours their woven distance apart, in passes that never share a point."""
    want = math.hypot(di * LEN / NU, dj * 2 * HALF / NV)
    for turn in (0, 1):
        axis = ii // di if di else jj // dj
        pick = (axis % 2 == turn) & (ii + di <= NU) & (jj + dj <= NV) & (jj + dj >= 0)
        a, b = (ii[pick], jj[pick]), (ii[pick] + di, jj[pick] + dj)
        gap = pos[b] - pos[a]
        size = np.linalg.norm(gap, axis=1, keepdims=True) + 1e-9
        move = gap * (1 - want / size) * .5 * stiff
        pos[a] += move
        pos[b] -= move


for step in range(900):
    gust = 3.2 + 1.5 * math.sin(step * .05)
    speed = np.clip((pos - old) * .975, -.002, .002)
    old = pos.copy()
    pos = pos + speed + np.array((0, gust, -9.8)) / 240 ** 2
    for _ in range(14):
        for di, dj, stiff in ((1, 0, 1), (0, 1, 1), (1, 1, .5), (1, -1, .5), (3, 0, .10), (0, 3, .35)):
            pull(di, dj, stiff)
        pos[held] = fixed
    low = floor(pos) + .0012
    under = pos[..., 2] < low
    old[under] += (pos[under] - old[under]) * .8  # friction
    pos[..., 2] = np.maximum(pos[..., 2], low)
bm = bmesh.new()
uv = bm.loops.layers.uv.new("UVMap")
g = [[bm.verts.new(pos[i, j]) for j in range(NV + 1)] for i in range(NU + 1)]
for i in range(NU):
    for j in range(NV):
        f = bm.faces.new((g[i][j], g[i][j + 1], g[i + 1][j + 1], g[i + 1][j]))
        for loop, (a, b) in zip(f.loops, ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))):
            loop[uv].uv = (a / NU, 1 - b / NV)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
print("TAG", pos.min((0, 1)).round(3), pos.max((0, 1)).round(3), "stretch", round(float(np.linalg.norm(np.diff(pos, axis=0), axis=2).sum(0).mean() / LEN), 3))
bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=.0009)
add("tag", obj("tag", bm), 70)
e = V(pos[2, NV // 2]) + V((0, 0, .0006))
add("chrome", obj("eyelet", tube([e + V((.0030 * math.cos(a), .0030 * math.sin(a), 0)) for a in [k * math.tau / 24 for k in range(24)]], .0008, True, 8)))

# ---------- gloves and sleeves ----------
with bpy.data.libraries.load(HERE + "/Gloves.blend") as (have, want):
    want.objects = have.objects
GLOVE = {"Leather": "leather", "LeatherGrey": "pad", "Carbon": "carbon", "Stretch": "stretch"}


def frame(x, y, z, at):
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = at
    return m


def sleeve(path, r0, r1, seed, folds):
    """Jacket sleeve along path with cloth folds gathered at folds = (where, width, depth)."""
    bm, rings, u = bmesh.new(), [], None
    for i, a in enumerate(path):
        t, ring = i / (len(path) - 1), []
        d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        u = d.orthogonal().normalized() if u is None else (u - d * u.dot(d)).normalized()
        w = d.cross(u)
        for k in range(48):
            q = k * math.tau / 48
            r = r0 + (r1 - r0) * t + .0035 * noise.noise(V((math.cos(q) * 1.3 + seed, math.sin(q) * 1.3, t * 5)))
            wob = noise.noise(V((math.cos(q) * 1.1, math.sin(q) * 1.1, seed + t * 4)))
            for at, wide, deep in folds:
                r += deep * math.exp(-((t - at) / wide) ** 2) * math.sin(t * 62 + 7 * wob + 1.6 * math.sin(q + seed))
            ring.append(bm.verts.new(a + (u * math.cos(q) + w * math.sin(q)) * (r if i else r * .86)))
        rings.append(ring)
    for p, q in zip(rings, rings[1:]):
        for k in range(48):
            bm.faces.new((p[k], p[(k + 1) % 48], q[(k + 1) % 48], q[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


for side, m in (("R", -1), ("L", 1)):
    out = V((m * .0655, .0295, -.013)).normalized()  # along the grip, away from the middle
    shoulder = EYE + V((m * .185, .13, -.23))
    grip = V((m * .284, -.3605, .9505)) - out * .022
    x = out if side == "R" else -out
    back = shoulder + V((m * .30, -.02, -.10)) - grip  # forearm runs back towards the elbow
    z = (back - x * back.dot(x)).normalized()
    hand = frame(x, z.cross(x), z, grip)
    s = 1 if side == "R" else -1
    for ob in [o for o in want.objects if o and o.name.split("_")[0][-1] == side]:
        bm = bmesh.new()  # the part of the glove hidden in the sleeve would poke through
        bm.from_mesh(ob.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > .108], context="VERTS")
        bm.to_mesh(ob.data)
        bm.free()
        ob.data.transform(hand)
        bpy.context.scene.collection.objects.link(ob)
        add(GLOVE[ob.name.split("_")[1].split(".")[0]], ob, 80)
    wrist = hand @ V((s * .026, -.006, .105))
    reach = shoulder - wrist
    dist = min(reach.length, .595)
    along = reach.normalized()
    hint = V((m, .1, -.30))
    elbow = wrist + along * dist / 2 + (hint - along * hint.dot(along)).normalized() * math.sqrt(max(.30 ** 2 - (dist / 2) ** 2, 0))
    cuff = hand @ V((s * .0265, -.003, .086))
    bend = cuff + z * .10
    path = [cuff] + [(cuff * (1 - t) + bend * t) * (1 - t) + (bend * (1 - t) + elbow * t) * t for t in (k / 90 for k in range(91))][1:]
    path[0], path[1] = cuff + z * .004, cuff + z * .0005  # rolled hem
    add("cloth", obj("fore" + side, sleeve(path, .0425, .0560, 3 + m, [(.14, .12, .0036), (.95, .2, .0045)])), 80)
    add("cloth", obj("upper" + side, sleeve([elbow.lerp(shoulder, k / 60) for k in range(61)], .0560, .0680, 9 + m, [(.05, .2, .0045)])), 80)
    ball = bmesh.new()
    bmesh.ops.create_icosphere(ball, subdivisions=4, radius=.0565, matrix=Matrix.Translation(elbow))
    add("cloth", obj("elbow" + side, ball), 80)

# ---------- join by material, check the limit, export ----------
report = []
for name in dict.fromkeys(n for n, _ in made):
    chunks, room = [[]], LIMIT
    for o in sorted((o for n, o in made if n == name), key=lambda o: -len(o.data.polygons)):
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
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT + "/Superbike.blend")
