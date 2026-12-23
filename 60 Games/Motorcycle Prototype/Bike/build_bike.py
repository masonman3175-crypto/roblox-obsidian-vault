# Builds the detailed cockpit, gloves and arms. Original design, no real brand.
# Run: blender -b -P build_bike.py -- <output folder>
# Everything is written in the game's own space (meters: right +X, up +Y, forward -Z),
# and each piece is made around the same moving frame BikeModel uses, so it drops straight in.
import bpy, bmesh, json, math, os, sys
from mathutils import Matrix, Vector, noise

OUT = sys.argv[sys.argv.index("--") + 1]
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
rad = math.radians
V = Vector
TO_BLENDER = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))


def T(x=0, y=0, z=0, rx=0, ry=0, rz=0):
    return (Matrix.Translation((x, y, z)) @ Matrix.Rotation(rad(rx), 4, "X")
            @ Matrix.Rotation(rad(ry), 4, "Y") @ Matrix.Rotation(rad(rz), 4, "Z"))


def basis(x, y, z, at):
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = at
    return m


# --- the moving frames, same numbers as BikeModel ---
PIVOT = T(0, 0.93, -0.40, -24)
GRIP = {"R": T(0.315, -0.035, 0.015, 0, -16, -7), "L": T(-0.315, -0.035, 0.015, 0, 16, 7)}
UPPER, FORE = 0.31, 0.30
FRAMES = {"body": T(), "bars": PIVOT, "frontWheel": T(0, 0.32, -0.73), "rearWheel": T(0, 0.32, 0.70),
          "frontFork": T(0, 0.32, -0.73), "rearFork": T(0, 0.32, 0.70)}
FRAMES["brakeLever"] = PIVOT @ GRIP["R"] @ T(-0.075, -0.004, -0.062, 0, 2)
FRAMES["clutchLever"] = PIVOT @ GRIP["L"] @ T(0.075, -0.004, -0.062, 0, -2)
EYE = T(0, 1.24, 0.22, -12)


def between(a, b):
    x = (b - a).normalized()
    z = x.cross(V((0, 1, 0))).normalized()
    return basis(x, z.cross(x), z, (a + b) / 2)


for side, m in (("R", 1), ("L", -1)):
    hand = PIVOT @ GRIP[side] @ T(0, 0, 0, 8)
    FRAMES["hand" + side] = FRAMES["fingers" + side] = hand
    shoulder = EYE @ V((m * 0.20, -0.25, 0.10))
    wrist = hand @ V((m * 0.026, -0.006, 0.105))
    reach = wrist - shoulder
    dist = min(reach.length, (UPPER + FORE) * 0.985)
    along = reach.normalized()
    d = (UPPER ** 2 - FORE ** 2 + dist ** 2) / (2 * dist)
    hint = V((m * 0.8, -0.75, 0.1))
    out = (hint - along * hint.dot(along)).normalized() * math.sqrt(max(UPPER ** 2 - d * d, 0))
    elbow = shoulder + along * d + out
    FRAMES["upper" + side] = between(shoulder, elbow)
    FRAMES["fore" + side] = between(elbow, wrist)
    FRAMES["elbow" + side] = Matrix.Translation(elbow)

# --- materials: name -> (color, roughness, metal). Colors are sRGB 0-255. ---
MATS = {
    "Paint": ((26, 33, 50), 0.22, 0.0), "Carbon": ((20, 21, 23), 0.34, 0.0), "Plastic": ((23, 24, 26), 0.55, 0.0),
    "Rubber": ((17, 17, 18), 0.82, 0.0), "Alloy": ((158, 161, 166), 0.30, 1.0), "DarkAlloy": ((52, 54, 58), 0.42, 1.0),
    "Bronze": ((150, 106, 56), 0.30, 1.0), "Red": ((176, 26, 22), 0.45, 0.0), "Amber": ((205, 124, 30), 0.45, 0.0),
    "Glass": ((130, 142, 156), 0.05, 0.0), "Mirror": ((150, 160, 172), 0.03, 1.0), "Screen": ((5, 6, 8), 0.12, 0.0),
    "Leather": ((30, 31, 34), 0.58, 0.0), "LeatherGrey": ((47, 49, 54), 0.52, 0.0), "Stretch": ((15, 15, 17), 0.88, 0.0),
    "Fluid": ((92, 84, 66), 0.15, 0.0), "Tire": ((20, 20, 21), 0.88, 0.0),
}


def linear(c):
    c /= 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def material(name):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    color, rough, metal = MATS[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    b = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*[linear(c) for c in color], 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if name == "Glass":
        b.inputs["Alpha"].default_value = 0.13
    grain = {"Leather": (420, 0.10), "LeatherGrey": (420, 0.10), "Stretch": (900, 0.25), "Plastic": (1400, 0.05), "Rubber": (900, 0.08)}.get(name)
    if grain:  # preview only: shows the surface the game texture will have
        tex = tree.nodes.new("ShaderNodeTexVoronoi" if "Leather" in name else "ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = grain[0]
        co = tree.nodes.new("ShaderNodeTexCoord")
        bump = tree.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = grain[1]
        bump.inputs["Distance"].default_value = 0.001
        tree.links.new(co.outputs["Object"], tex.inputs["Vector"])
        tree.links.new(tex.outputs[0], bump.inputs["Height"])
        tree.links.new(bump.outputs[0], b.inputs["Normal"])
    return mat


PIECES = []


def bake(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
    ob.modifiers.clear()
    ob.data = me


def emit(group, mat, bm, bevel=0, subsurf=0, smooth=40, segments=2, solid=0):
    """bm is in the group's own space, meters."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(group + "_" + mat)
    bm.to_mesh(me)
    bm.free()
    me.transform(TO_BLENDER)
    ob = bpy.data.objects.new(me.name, me)
    bpy.context.collection.objects.link(ob)
    ob.matrix_world = TO_BLENDER @ FRAMES[group] @ TO_BLENDER.inverted()
    me.materials.append(material(mat))
    if solid:
        mod = ob.modifiers.new("solid", "SOLIDIFY")
        mod.thickness, mod.offset = solid, 0
    if bevel:
        mod = ob.modifiers.new("bevel", "BEVEL")
        mod.width, mod.segments, mod.limit_method, mod.angle_limit = bevel, segments, "ANGLE", rad(35)
    if subsurf:
        mod = ob.modifiers.new("sub", "SUBSURF")
        mod.levels = mod.render_levels = subsurf
    bake(ob)
    for p in ob.data.polygons:
        p.use_smooth = True
    ob.data.set_sharp_from_angle(angle=rad(smooth))
    ob["group"], ob["mat"] = group, mat
    PIECES.append(ob)
    return ob


def box(size, at=T()):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1, matrix=at @ Matrix.Diagonal((*size, 1)))
    return bm


def ball(at, size):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1, matrix=at @ Matrix.Diagonal((*size, 1)))
    return bm


def skin(bm, rings, caps):
    for a, b in zip(rings, rings[1:]):
        n = max(len(a), len(b))
        for i in range(n):
            j = (i + 1) % n
            if len(a) == 1:
                bm.faces.new((a[0], b[i], b[j]))
            elif len(b) == 1:
                bm.faces.new((a[i], a[j], b[0]))
            else:
                bm.faces.new((a[i], a[j], b[j], b[i]))
    if caps:
        for ring in (rings[0], rings[-1]):
            if len(ring) > 2:
                bm.faces.new(ring)


def lathe(profile, at=T(), seg=32):
    """profile: (along X, radius) pairs, spun around X."""
    bm = bmesh.new()
    rings = []
    for x, r in profile:
        if r < 1e-5:
            rings.append([bm.verts.new(at @ V((x, 0, 0)))])
        else:
            rings.append([bm.verts.new(at @ V((x, r * math.cos(a), r * math.sin(a))))
                          for a in (2 * math.pi * i / seg for i in range(seg))])
    skin(bm, rings, False)
    return bm


def smooth_path(points, per=6):
    """Catmull-Rom through the points (any size of tuple)."""
    pts = [V(p) for p in points]
    pts = [2 * pts[0] - pts[1]] + pts + [2 * pts[-1] - pts[-2]]
    out = []
    for i in range(1, len(pts) - 2):
        a, b, c, d = pts[i - 1:i + 3]
        for k in range(per):
            t = k / per
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(pts[-2])
    return out


def tube(points, radius, at=T(), seg=12, per=6, flat=1.0, up=(0, 1, 0)):
    """points: (x, y, z) or (x, y, z, radius). flat squashes it along `up`."""
    pts = smooth_path([p if len(p) == 4 else (*p, radius) for p in points], per)
    bm = bmesh.new()
    rings = []
    for i, p in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        d = (b.xyz - a.xyz).normalized()
        side = d.cross(V(up))
        side = side.normalized() if side.length > 1e-3 else V((1, 0, 0))
        top = side.cross(d)
        rings.append([bm.verts.new(at @ (p.xyz + p.w * (side * math.cos(t) + top * math.sin(t) * flat)))
                      for t in (2 * math.pi * k / seg for k in range(seg))])
    skin(bm, rings, True)
    return bm


def plate(outline, thick, at=T(), holes=()):
    """Flat shape in XZ with a thickness in Y. holes: (x, z, radius)."""
    bm = bmesh.new()

    def loop(pts):
        vs = [bm.verts.new((x, 0, z)) for x, z in pts]
        return [bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
    edges = loop(outline)
    for x, z, r in holes:
        edges += loop([(x + r * math.cos(a), z + r * math.sin(a)) for a in (2 * math.pi * k / 28 for k in range(28))])
    bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=True, edges=edges)
    res = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    bmesh.ops.translate(bm, vec=(0, thick, 0), verts=[v for v in res["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.translate(bm, vec=(0, -thick / 2, 0), verts=bm.verts)
    bm.transform(at)
    return bm


def loft(rows, closed=True, at=T()):
    bm = bmesh.new()
    rings = [[bm.verts.new(at @ V(p)) for p in row] for row in rows]
    if closed:
        skin(bm, rings, True)
    else:
        for a, b in zip(rings, rings[1:]):
            for i in range(len(a) - 1):
                bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    return bm


def power(v, n):
    return math.copysign(abs(v) ** n, v)


def bolt(group, at, r=0.0045, mat="Alloy"):
    """Socket cap bolt. Head faces +Y of `at`."""
    emit(group, mat, lathe([(-0.002, r), (0.0028, r), (0.0036, r * 0.86), (0.0036, r * 0.5), (0.0012, r * 0.46), (0.0012, 0)],
                           at @ T(rz=90), 14))


UPRIGHT = T(rz=90)  # turns a lathe so it stands up

# ================= TANK =================


def lerp_table(t, x):
    for a, b in zip(t, t[1:]):
        if x <= b[0]:
            k = max(0, (x - a[0]) / (b[0] - a[0]))
            k = k * k * (3 - 2 * k)
            return [p + (q - p) * k for p, q in zip(a[1:], b[1:])]
    return list(t[-1][1:])


# z: half width, top height, bottom height, knee cut (0 to 1)
TANK = [(-0.405, 0.110, 0.845, 0.72, 0.0), (-0.36, 0.165, 0.880, 0.69, 0.0), (-0.24, 0.205, 0.915, 0.67, 0.10),
        (-0.10, 0.200, 0.915, 0.66, 0.42), (0.04, 0.160, 0.880, 0.66, 0.62), (0.15, 0.118, 0.825, 0.66, 0.55),
        (0.235, 0.085, 0.770, 0.67, 0.3)]


def tank_point(z, a, grow=0.0):
    w, top, bot, knee = lerp_table(TANK, z)
    x, y = power(math.cos(a), 0.8), power(math.sin(a), 0.8)
    mid = bot + (top - bot) * 0.52
    yy = mid + y * ((top - mid) if y > 0 else (mid - bot))
    low = max(0, min(1, (mid + 0.045 - yy) / 0.10))  # the knee side is scooped in
    xx = x * w * (1 - knee * 0.38 * low)
    if y > 0.5 and -0.36 < z < 0.1:
        yy -= 0.012 * max(0, 1 - abs(xx) / 0.055)  # center groove
    return V((xx, yy, z)) + V((xx, (yy - mid) * 1.2, 0)).normalized() * grow


Z0, Z1 = -0.405, 0.235
emit("body", "Paint", loft([[tank_point(Z0 + (Z1 - Z0) * i / 30, 2 * math.pi * k / 48) for k in range(48)] for i in range(31)]), subsurf=1, smooth=60)
# Black grip pads on the knee scoops and a carbon cover over the airbox end
for m in (1, -1):
    rows = []
    for i in range(12):
        squeeze = 1 - abs(i / 5.5 - 1) ** 4
        angles = [0.12 + 0.36 * squeeze * k / 7 for k in range(8)]
        rows.append([tank_point(-0.10 + 0.24 * i / 11, -a if m > 0 else math.pi + a, 0.0022) for a in angles])
    emit("body", "Rubber", loft(rows, closed=False), solid=0.003, smooth=50)
rows = [[tank_point(-0.404 + 0.121 * i / 9, rad(24) + rad(132) * k / 20, 0.0028) for k in range(21)] for i in range(10)]
emit("body", "Carbon", loft(rows, closed=False), solid=0.003, smooth=50)

# Filler cap, set into the top
CAP = T(0, 0.9075, -0.13, 5)
emit("body", "DarkAlloy", lathe([(-0.012, 0), (-0.012, 0.050), (0.003, 0.050), (0.0062, 0.0475), (0.0062, 0.0395), (0.002, 0.0385), (0.002, 0)], CAP @ UPRIGHT, 56))
emit("body", "Alloy", lathe([(0, 0.0375), (0.0072, 0.0372), (0.0086, 0.0355), (0.0086, 0.024), (0.0072, 0.0225), (0.0072, 0)], CAP @ UPRIGHT, 56))
for k in range(7):
    a = 2 * math.pi * k / 7
    bolt("body", CAP @ T(0.0435 * math.sin(a), 0.0050, 0.0435 * math.cos(a)), 0.0030)
emit("body", "DarkAlloy", box((0.021, 0.0045, 0.034), CAP @ T(0, 0.0088, 0.003)), bevel=0.0018)
emit("body", "Alloy", lathe([(0, 0.0072), (0.0028, 0.0070), (0.0032, 0.0060), (0.0032, 0)], CAP @ T(0, 0.0105, 0.008, rz=90), 20))
emit("body", "Plastic", box((0.0013, 0.001, 0.0085), CAP @ T(0, 0.0138, 0.008)))
emit("body", "Alloy", tube([(-0.011, 0, 0), (0.011, 0, 0)], 0.0028, CAP @ T(0, 0.0085, -0.024)))

# ================= FRAME, SEAT, TAIL, ENGINE =================
for m in (1, -1):
    path = [(m * 0.055, 0.86, -0.42), (m * 0.125, 0.80, -0.36), (m * 0.165, 0.71, -0.20), (m * 0.155, 0.60, 0.04), (m * 0.125, 0.50, 0.20)]
    emit("body", "Alloy", tube(path, 0.032, seg=8, flat=1.35), bevel=0.004, smooth=35)
    for y, z in ((0.735, -0.245), (0.655, -0.085)):
        bolt("body", T(m * 0.197, y, z, 0, 0, -90 * m), 0.008)
emit("body", "DarkAlloy", lathe([(-0.055, 0), (-0.055, 0.036), (0.050, 0.036), (0.055, 0.031), (0.055, 0)], PIVOT @ T(0, -0.10, 0.03, rz=90), 28))
emit("body", "DarkAlloy", box((0.30, 0.34, 0.40), T(0, 0.43, -0.10, 8)), bevel=0.02)
rows = []
for i in range(15):
    t = i / 14
    w = 0.085 + 0.065 * math.sin(min(t * 1.5, 1) * math.pi / 2)
    y = 0.765 - 0.030 * math.sin(t * math.pi) + 0.045 * max(0, t - 0.75) / 0.25
    rows.append([(math.cos(a) * w, y + (0.026 if math.sin(a) > 0 else 0.05) * power(math.sin(a), 0.5), 0.21 + 0.36 * t) for a in (2 * math.pi * k / 28 for k in range(28))])
emit("body", "Stretch", loft(rows), smooth=50)
rows = []
for i in range(12):
    t = i / 11
    w, h = 0.135 * (1 - 0.72 * t ** 1.4), 0.07 * (1 - 0.7 * t)
    rows.append([(math.cos(a) * w, 0.80 + 0.13 * t + h * power(math.sin(a), 0.7), 0.55 + 0.42 * t) for a in (2 * math.pi * k / 28 for k in range(28))])
emit("body", "Paint", loft(rows), smooth=50)

# ================= FAIRING =================
# z, half width, top, bottom
NOSE = [(-1.045, 0.035, 0.735, 0.665), (-1.02, 0.085, 0.79, 0.625), (-0.96, 0.145, 0.850, 0.585), (-0.88, 0.190, 0.900, 0.55),
        (-0.79, 0.222, 0.935, 0.53), (-0.70, 0.240, 0.945, 0.52)]
rows = []
for i in range(17):  # each row goes from the bottom edge, up and over to the other side
    z = -1.045 + 0.345 * i / 16
    w, top, bot = lerp_table(NOSE, z)
    mid = bot + (top - bot) * 0.42
    row = []
    for k in range(33):
        a = rad(-38) + rad(256) * k / 32
        y = power(math.sin(a), 0.87)
        row.append((power(math.cos(a), 0.87) * w, mid + y * ((top - mid) if y > 0 else (mid - bot)), z))
    rows.append(row)
emit("body", "Paint", loft(rows, closed=False), solid=0.004, smooth=60)
# Side panels sweep back from the nose past the rider's knees
for m in (1, -1):
    outer, inner = [], []
    for i in range(19):
        t = i / 18
        top, bot = 0.905 - 0.20 * t ** 1.5, 0.52 - 0.16 * t
        x = 0.236 + 0.020 * math.sin(t * math.pi) - 0.012 * t
        row = []
        for k in range(13):
            s = k / 12
            belly = 0.028 * math.sin(s * math.pi) - 0.050 * s ** 2 - 0.016 * max(0, 1 - s * 7)
            row.append((m * (x + belly), top + (bot - top) * s, -0.705 + 0.50 * t))
        outer.append(row)
        inner.append([(px - m * 0.012, py - 0.004, pz) for px, py, pz in row[:8]])
    emit("body", "Paint", loft(outer, closed=False), solid=0.004, smooth=60)
    emit("body", "Carbon", loft(inner, closed=False), solid=0.002, smooth=60)
    # rolled edge you see from the seat
    emit("body", "Plastic", tube([(r[0][0], r[0][1] + 0.001, r[0][2]) for r in outer[::3]], 0.0042, seg=8), smooth=60)
    for z in (-0.62, -0.40):
        row = min(outer, key=lambda r: abs(r[0][2] - z))
        bolt("body", T(row[2][0] + m * 0.002, row[2][1], z, 0, 0, -78 * m), 0.0055, "DarkAlloy")
    # inner cover: closes the gap between screen, dash and sides
    rows = []
    for i in range(9):
        t = i / 8
        z = -0.86 + 0.30 * t
        start = 0.055 + 0.02 * t
        x1, y1 = lerp_table(NOSE, z)[0] * 0.97, 0.845 + 0.045 * math.sin(t * math.pi)
        rows.append([(m * (start + (x1 - start) * s), 0.872 - 0.05 * math.sin(s * math.pi) * (0.4 + t) + (y1 - 0.872) * s, z) for s in (k / 10 for k in range(11))])
    emit("body", "Carbon", loft(rows, closed=False), solid=0.003, smooth=60)

# Windscreen: one curved double-bubble sheet
rows = []
for i in range(20):
    t = i / 19  # bottom to top
    row = []
    for k in range(37):
        s = k / 36 * 2 - 1
        curve = 1 - math.cos(s * 1.15)
        bubble = 0.022 * math.sin(t * math.pi) * math.exp(-(s / 0.45) ** 2)
        lip = 0.010 * max(0, t - 0.86) / 0.14
        row.append((math.sin(s * 1.15) / math.sin(1.15) * (0.182 - 0.045 * t ** 2.2),
                    0.905 + 0.215 * t ** 0.9 - curve * (0.13 - 0.02 * t) + bubble + lip, -0.905 + 0.315 * t + curve * 0.10))
    rows.append(row)
emit("body", "Glass", loft(rows, closed=False), smooth=80)
emit("body", "Plastic", tube([rows[0][k] for k in range(0, 37, 4)], 0.0045, seg=8), smooth=60)
for k in (3, 10, 26, 33):
    p = V(rows[1][k])
    n = (V(rows[1][k + 1]) - p).cross(V(rows[2][k]) - p).normalized()
    n = n if n.y > 0 else -n
    x = n.cross(V((0, 0, 1))).normalized()
    bolt("body", basis(x, n, x.cross(n), p), 0.0055, "DarkAlloy")

# ================= DASH =================
DASH = T(0, 0.985, -0.565, 48)
outline = [(-0.108, -0.052), (-0.096, -0.064), (0.096, -0.064), (0.108, -0.052), (0.104, 0.046), (0.090, 0.060), (-0.090, 0.060), (-0.104, 0.046)]
emit("body", "Plastic", plate(outline, 0.020, DASH @ T(0, -0.004, 0)), bevel=0.0045, segments=3)
emit("body", "Screen", box((0.182, 0.0016, 0.102), DASH @ T(0, 0.0064, -0.004)), bevel=0.0006)
for x in (-0.030, 0.0, 0.030):
    emit("body", "Rubber", box((0.018, 0.004, 0.0055), DASH @ T(x, 0.0068, 0.0535)), bevel=0.0016)
emit("body", "DarkAlloy", box((0.05, 0.012, 0.12), T(0, 0.945, -0.625, 20)), bevel=0.003)
for m in (1, -1):  # stay that holds the dash and mirrors
    emit("body", "DarkAlloy", tube([(m * 0.03, 0.935, -0.63), (m * 0.10, 0.915, -0.69), (m * 0.17, 0.925, -0.735), (m * 0.205, 0.945, -0.745)], 0.0075), smooth=60)

# ================= MIRRORS =================
for m in (1, -1):
    head = T(m * 0.385, 1.062, -0.705, 4, m * -12, m * 7)
    emit("body", "Plastic", tube([(m * 0.205, 0.950, -0.745, 0.017), (m * 0.225, 0.978, -0.742, 0.0115), (m * 0.275, 1.015, -0.728, 0.0095), (m * 0.330, 1.045, -0.708, 0.0125)], 0.01, flat=0.7, seg=16), smooth=60)
    rim = []
    for k in range(44):
        a = 2 * math.pi * k / 44
        x = power(math.cos(a), 0.55) * 0.088
        rim.append((x, power(math.sin(a), 0.6) * (0.050 + 0.008 * x * m / 0.088)))
    rows = [[(x * scale, y * scale, depth) for x, y in rim]
            for depth, scale in ((-0.034, 0.30), (-0.030, 0.62), (-0.018, 0.88), (0.0, 1.0), (0.010, 1.0), (0.012, 0.965), (0.008, 0.94))]
    emit("body", "Paint", loft(rows, at=head), smooth=45)
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(head @ V((x * 0.935, y * 0.935, 0.0092))) for x, y in rim])
    emit("body", "Mirror", bm)

# ================= BARS =================
half = [(0.0, -0.040), (0.045, -0.038), (0.075, -0.034), (0.105, -0.038), (0.132, -0.026), (0.138, 0.0), (0.130, 0.026), (0.105, 0.036),
        (0.078, 0.030), (0.052, 0.040), (0.030, 0.058), (0.0, 0.062)]
outline = half + [(-x, z) for x, z in reversed(half[1:-1])]
emit("bars", "DarkAlloy", plate(outline, 0.024, holes=[(0.105, 0, 0.0262), (-0.105, 0, 0.0262), (0.052, 0, 0.013), (-0.052, 0, 0.013)]), bevel=0.003, segments=3)
for m in (1, -1):
    top = T(m * 0.105, 0, 0, rz=90)
    emit("bars", "Alloy", lathe([(-0.52, 0), (-0.52, 0.0255), (0.0145, 0.0255), (0.0165, 0.0235), (0.0165, 0.0205), (0.013, 0.0195), (0.013, 0)], top, 40))
    emit("bars", "Bronze", lathe([(0.010, 0.0190), (0.0195, 0.0186), (0.0210, 0.0170), (0.0210, 0.0110), (0.0175, 0.0100), (0.0175, 0)], top, 6))
    emit("bars", "Red" if m > 0 else "DarkAlloy", lathe([(0.017, 0.0085), (0.0240, 0.0082), (0.0252, 0.0070), (0.0252, 0)], top, 24))
    emit("bars", "Plastic", box((0.0014, 0.0008, 0.011), T(m * 0.105, 0.0254, 0, 0, 30 * m)))
    bolt("bars", T(m * 0.105, 0, 0.0385, 90), 0.0052)
emit("bars", "Alloy", lathe([(0.008, 0.0215), (0.0185, 0.0215), (0.0205, 0.0195), (0.0205, 0.0115), (0.009, 0.0105), (0.009, 0)], T(0, 0, 0.030, rz=90), 6), bevel=0.0008)
# Ignition barrel with a plain key
KEY = T(0, 0.010, -0.052, 6)
emit("bars", "Plastic", lathe([(-0.03, 0), (-0.03, 0.021), (0.010, 0.021), (0.0135, 0.0185), (0.0135, 0.011), (0.011, 0.010), (0.011, 0)], KEY @ UPRIGHT, 32))
emit("bars", "Alloy", box((0.0022, 0.016, 0.0085), KEY @ T(0, 0.017, 0)), bevel=0.0006)
emit("bars", "Plastic", box((0.0065, 0.024, 0.021), KEY @ T(0, 0.034, 0)), bevel=0.0028, segments=3)

for side, m in (("R", 1), ("L", -1)):
    g = GRIP[side]  # in here x * m is outboard
    # clip-on clamp around the fork leg, bar, bar end
    emit("bars", "DarkAlloy", lathe([(-0.046, 0.0258), (-0.046, 0.0345), (-0.018, 0.0345), (-0.018, 0.0258)], T(m * 0.105, 0, 0, rz=90), 40), bevel=0.0015)
    emit("bars", "DarkAlloy", box((0.034, 0.026, 0.020), T(m * 0.105, -0.032, 0.036)), bevel=0.003)
    for x in (-0.009, 0.009):
        bolt("bars", T(m * 0.105 + x, -0.032, 0.0465, 90), 0.0042)
    clamp = g.inverted() @ V((m * 0.128, -0.032, 0.004))
    emit("bars", "DarkAlloy", tube([tuple(clamp), (m * -0.12, 0, 0), (m * 0.112, 0, 0)], 0.0112, g, seg=20))
    ribs = [(-0.052, 0.0118), (-0.052, 0.0205), (-0.047, 0.0215), (-0.044, 0.0175)]
    for i in range(17):
        x = -0.040 + i * 0.0080
        ribs += [(x, 0.0160), (x + 0.0012, 0.0172), (x + 0.0055, 0.0172), (x + 0.0067, 0.0160)]
    ribs += [(0.0975, 0.0160), (0.099, 0.0185), (0.1015, 0.0185), (0.1025, 0.0118)]
    emit("bars", "Rubber", lathe([(m * x, r) for x, r in ribs], g, 28), smooth=30)
    emit("bars", "Alloy", lathe([(m * x, r) for x, r in ((0.103, 0), (0.103, 0.0165), (0.107, 0.0185), (0.126, 0.0185), (0.131, 0.0160), (0.131, 0.0075), (0.127, 0.0065), (0.127, 0))], g, 36))
    # switch box
    pod = g @ T(m * -0.074, 0.002, 0.001, -14)
    emit("bars", "Plastic", box((0.034, 0.044, 0.046), pod), bevel=0.009, segments=4)
    emit("bars", "Rubber", box((0.0352, 0.0012, 0.0465), pod @ T(0, -0.002, 0)), bevel=0.0004)
    for y in (-0.014, 0.012):
        bolt("bars", pod @ T(m * -0.008, y, 0.0222, 90), 0.0026, "DarkAlloy")
    if side == "R":
        emit("bars", "Red", box((0.017, 0.010, 0.014), pod @ T(0.001, 0.0235, 0.006, 12)), bevel=0.0025, segments=3)
        emit("bars", "Plastic", lathe([(0, 0.0072), (0.005, 0.0070), (0.006, 0.0058), (0.006, 0)], pod @ T(0.002, 0.001, 0.021, ry=-90), 24))
        emit("bars", "Amber", lathe([(0, 0.0048), (0.0045, 0.0046), (0.0052, 0.0036), (0.0052, 0)], pod @ T(0.004, -0.0115, 0.021, ry=-90), 20))
    else:
        emit("bars", "Amber", box((0.014, 0.0065, 0.010), pod @ T(-0.001, 0.001, 0.0245)), bevel=0.0022, segments=3)
        emit("bars", "Plastic", box((0.013, 0.008, 0.010), pod @ T(0, 0.0135, 0.0225, -14)), bevel=0.002, segments=3)
        emit("bars", "Rubber", lathe([(0, 0.0064), (0.0055, 0.0062), (0.0065, 0.0050), (0.0065, 0)], pod @ T(0, -0.0125, 0.020, ry=-90), 20))
    # lever perch and what hangs off it
    perch = g @ T(m * -0.108)
    emit("bars", "DarkAlloy", lathe([(-0.010, 0.0112), (-0.010, 0.0180), (0.010, 0.0180), (0.010, 0.0112)], perch, 28), bevel=0.0012)
    emit("bars", "DarkAlloy", tube([(0, 0, -0.014), (m * 0.014, -0.001, -0.036), (m * 0.031, -0.004, -0.060)], 0.0105, perch, flat=0.75, seg=14))
    bolt("bars", g @ T(m * -0.075, 0.005, -0.062), 0.0062)
    if side == "R":  # radial brake pump and reservoir
        emit("bars", "DarkAlloy", lathe([(-0.030, 0), (-0.030, 0.0085), (-0.026, 0.0105), (0.016, 0.0105), (0.020, 0.0085), (0.020, 0)], perch @ T(-0.008, 0.004, -0.034, ry=72), 24))
        level = (PIVOT @ perch).to_quaternion().to_matrix().to_4x4().inverted()  # the cup stands straight up
        pot = perch @ T(-0.020, 0.044, -0.050) @ level @ Matrix.Scale(0.78, 4)
        emit("bars", "Fluid", lathe([(-0.020, 0), (-0.020, 0.0165), (0.017, 0.0180), (0.017, 0)], pot @ UPRIGHT, 32))
        emit("bars", "Plastic", lathe([(0.016, 0.0190), (0.024, 0.0190), (0.0265, 0.0170), (0.0265, 0)], pot @ UPRIGHT, 32))
        for x in (-0.010, 0.010):
            bolt("bars", pot @ T(x, 0.0255, 0), 0.0026)
        start, end = pot @ V((0, -0.019, 0)), perch @ V((-0.010, 0.013, -0.034))
        emit("bars", "Rubber", tube([tuple(start), tuple((start + end) / 2 + V((-0.010, -0.004, 0))), tuple(end)], 0.0042, seg=10))
        hose = perch @ V((-0.034, 0.004, -0.044))
    else:
        adjust = perch @ T(0.012, 0, -0.036, ry=22)
        emit("bars", "DarkAlloy", lathe([(0, 0.0085), (0.014, 0.0085), (0.016, 0.0070), (0.024, 0.0050), (0.024, 0)], adjust, 20))
        emit("bars", "Bronze", lathe([(0.003, 0.0105), (0.0085, 0.0105)], adjust, 14))
        hose = perch @ V((0.034, 0, -0.045))
    emit("bars", "Rubber", tube([tuple(hose), tuple(hose + V((-m * 0.035, 0.012, -0.020))), (m * 0.10, 0.030, -0.082), (m * 0.045, 0.004, -0.098), (m * 0.03, -0.09, -0.085)], 0.0036, seg=10, per=9))
    # wiring from the switch box
    wire = pod @ V((m * -0.012, -0.021, -0.006))
    emit("bars", "Plastic", tube([tuple(wire), tuple(wire + V((-m * 0.03, -0.018, -0.012))), (m * 0.15, -0.055, -0.035), (m * 0.07, -0.050, -0.062)], 0.0030, seg=8))
    # lever: dogleg blade with a ball end
    lever = [(-0.012, 0, 0.004, 0.0085), (0.010, 0, 0, 0.0085), (0.032, -0.001, -0.007, 0.0070), (0.055, -0.002, -0.008, 0.0072), (0.085, -0.003, -0.003, 0.0074), (0.120, -0.004, 0.001, 0.0070), (0.143, -0.004, 0, 0.0062), (0.150, -0.004, -0.001, 0.0045)]
    name = "brakeLever" if side == "R" else "clutchLever"
    emit(name, "Alloy", tube([(m * x, y, z, r) for x, y, z, r in lever], 0.007, flat=0.72, seg=14), smooth=60)
    emit(name, "Alloy", ball(T(m * 0.151, -0.004, -0.001), (0.0085, 0.0085, 0.0085)), smooth=60)
    emit(name, "Bronze", lathe([(-0.006, 0), (-0.006, 0.0078), (0.006, 0.0078), (0.006, 0)], T(m * 0.014, 0, -0.011, rz=90), 10))

# ================= WHEELS =================
for group, w in (("frontWheel", 0.060), ("rearWheel", 0.095)):
    tire = [(math.sin(a) * w, 0.255 + 0.065 * math.cos(a) ** 0.8) for a in (rad(-88 + 176 * k / 16) for k in range(17))]
    emit(group, "Tire", lathe([(-w * 0.8, 0.215)] + tire + [(w * 0.8, 0.215)], seg=56), smooth=50)
    emit(group, "DarkAlloy", lathe([(-w * 0.85, 0.222), (-w * 0.80, 0.212), (-w * 0.3, 0.198), (w * 0.3, 0.198), (w * 0.80, 0.212), (w * 0.85, 0.222)], seg=48))
    emit(group, "DarkAlloy", lathe([(-w, 0), (-w, 0.030), (w, 0.030), (w, 0)], seg=24))
    for k in range(5):
        emit(group, "DarkAlloy", tube([(0, 0.02, 0, 0.018), (0, 0.11, 0.015, 0.012), (0, 0.205, 0, 0.015)], 0.014, T(rx=72 * k), seg=8, up=(1, 0, 0)))
    for m in ((1, -1) if group == "frontWheel" else (1,)):
        emit(group, "Alloy", lathe([(m * 0.066, 0.105), (m * 0.071, 0.105), (m * 0.071, 0.160), (m * 0.066, 0.160), (m * 0.066, 0.105)], seg=48))
rows = []
for i in range(17):
    b = rad(-48 + 100 * i / 16)
    rows.append([(math.sin(a) * 0.078, math.cos(b) * (0.345 + 0.020 * math.cos(a)), -math.sin(b) * (0.345 + 0.020 * math.cos(a))) for a in (rad(-80 + 160 * k / 12) for k in range(13))])
emit("frontFork", "Paint", loft(rows, closed=False), solid=0.003, smooth=60)
for m in (1, -1):
    emit("frontFork", "Bronze", box((0.034, 0.070, 0.110), T(m * 0.088, 0.09, 0.105, 40)), bevel=0.008, segments=3)
    emit("rearFork", "Alloy", tube([(m * 0.125, 0, 0, 0.024), (m * 0.13, 0.05, -0.25, 0.032), (m * 0.11, 0.09, -0.46, 0.036)], 0.03, flat=1.3, seg=10))

# ================= GLOVES =================


def fuse(bms, voxel, smooth_steps, target):
    """Melt overlapping shapes into one skin."""
    bm = bmesh.new()
    for part in bms:
        tmp = bpy.data.meshes.new("t")
        bmesh.ops.recalc_face_normals(part, faces=part.faces)
        part.to_mesh(tmp)
        part.free()
        bm.from_mesh(tmp)
    me = bpy.data.meshes.new("fuse")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("fuse", me)
    bpy.context.collection.objects.link(ob)
    r = ob.modifiers.new("r", "REMESH")
    r.mode, r.voxel_size = "VOXEL", voxel
    s = ob.modifiers.new("s", "SMOOTH")
    s.factor, s.iterations = 0.5, smooth_steps
    bake(ob)
    d = ob.modifiers.new("d", "DECIMATE")
    d.ratio = min(1, target / (len(ob.data.polygons) * 2))
    bake(ob)
    out = bmesh.new()
    out.from_mesh(ob.data)
    bpy.data.objects.remove(ob)
    return out


# x across the hand (pinky outboard), thickness, length
FING = [(0.0625, 0.0098, 0.95), (0.0405, 0.0106, 1.02), (0.0180, 0.0110, 1.06), (-0.0045, 0.0106, 1.0)]
for side, m in (("R", 1), ("L", -1)):
    hand, fingers = "hand" + side, "fingers" + side
    groups = {hand: [], fingers: []}
    for i, (x, r, k) in enumerate(FING):
        far = m * (x + (i - 1.5) * -0.0012)
        # knuckle, middle joint, last joint, tip, wrapped around the bar
        path = [(m * x, 0.026, 0.040, r * 1.10), (m * x, 0.0385 * k, 0.012, r * 1.16), (m * x, 0.0370 * k, -0.012, r), (far, 0.0270, -0.0335 * k, r * 1.08),
                (far, 0.0040, -0.0375 * k, r * 0.97), (far, -0.0150, -0.0290, r * 0.98), (far, -0.0255, -0.0130, r * 0.88), (far, -0.0270, -0.0040, r * 0.62)]
        name = fingers if i >= 2 else hand
        groups[name].append(tube(path, r, seg=14, per=5, up=(1, 0, 0)))
        # hard slider on the first finger bone, stitched pad on the second
        emit(name, "Carbon", box((0.0150, 0.0050, 0.0200), T(m * x, 0.0370 * k + r * 0.93, -0.016, -14)), bevel=0.0024, segments=3)
        emit(name, "LeatherGrey", box((0.0135, 0.0034, 0.0150), T(far, 0.0165, -0.0345 * k - r * 0.95, 96)), bevel=0.0016)
    palm = groups[hand]
    palm.append(ball(T(m * 0.030, 0.0215, 0.040, 22), (0.0450, 0.0170, 0.0420)))
    palm.append(ball(T(m * 0.052, 0.0100, 0.052, 24), (0.0225, 0.0230, 0.0400)))
    palm.append(ball(T(m * 0.028, 0.0060, 0.074, 14), (0.0360, 0.0230, 0.0350)))
    palm.append(tube([(m * 0.028, 0.004, 0.070, 0.0290), (m * 0.027, -0.001, 0.092, 0.0275), (m * 0.026, -0.006, 0.112, 0.0300), (m * 0.026, -0.010, 0.128, 0.0325)], 0.03, flat=0.84, seg=20))
    palm.append(tube([(m * 0.006, 0.004, 0.074, 0.0170), (m * -0.016, 0, 0.050, 0.0155), (m * -0.029, -0.0080, 0.026, 0.0125), (m * -0.032, -0.0190, 0.006, 0.0115), (m * -0.027, -0.0260, -0.012, 0.0098), (m * -0.024, -0.0275, -0.020, 0.0066)], 0.013, seg=14))
    emit(hand, "Leather", fuse(palm, 0.0019, 5, 9000), smooth=80)
    emit(fingers, "Leather", fuse(groups[fingers], 0.0019, 4, 4500), smooth=80)
    # one-piece knuckle guard: four domes joined by a bridge
    domes = [ball(T(m * x, 0.0385 * k + 0.0085, 0.0135, 10), (0.0100, 0.0070, 0.0150)) for x, r, k in FING]
    domes.append(box((0.078, 0.0070, 0.0150), T(m * 0.029, 0.0445, 0.0215, 20)))
    emit(hand, "Carbon", fuse(domes, 0.0014, 3, 2600), smooth=80)
    # back-of-hand panel, wrist strap, cuff
    rows = []
    for i in range(9):
        t = i / 8
        w = 0.034 - 0.009 * t
        rows.append([(m * (0.029 + w * s), 0.0425 - 0.0145 * t - 0.0085 * s * s, 0.034 + 0.044 * t) for s in (j / 5 - 1 for j in range(11))])
    emit(hand, "LeatherGrey", loft(rows, closed=False), solid=0.0040, smooth=60)
    emit(hand, "Stretch", lathe([(-0.0095, 0.0285), (-0.0095, 0.0318), (0.0095, 0.0322), (0.0095, 0.0290)], T(m * 0.0268, -0.002, 0.096, -10, 90) @ Matrix.Diagonal((1, 0.86, 1, 1)), 36), bevel=0.001)
    emit(hand, "LeatherGrey", box((0.026, 0.0030, 0.0155), T(m * 0.031, 0.0258, 0.0945, 12)), bevel=0.0013)
    for off in (-0.45, 0.45):  # stitched lines down the back panel
        emit(hand, "Stretch", tube([tuple(V(r[5]).lerp(V(r[0 if off < 0 else 10]), 0.45) + V((0, 0.0022, 0))) for r in rows[::2]], 0.0011, seg=6), smooth=60)
    # ball at the wrist, so it never shows a gap when it rolls
    emit(hand, "Leather", ball(T(m * 0.026, -0.008, 0.118), (0.0375, 0.0375, 0.0375)), smooth=80)

# ================= ARMS =================


def sleeve(length, r0, r1, folds, seed, count=64, seg=44):
    """Leather sleeve along X. folds: (where 0-1, how wide, how deep)."""
    rows = []
    for i in range(count + 1):
        t = i / count
        x = (t - 0.5) * length
        row = []
        for k in range(seg):
            a = 2 * math.pi * k / seg
            r = r0 + (r1 - r0) * t
            wobble = noise.noise(V((math.cos(a) * 1.2, math.sin(a) * 1.2, seed + t * 3)))
            for at, wide, deep in folds:
                r += deep * math.exp(-((t - at) / wide) ** 2) * math.sin(t * 58 + 5.2 * wobble + math.sin(a + seed) * 1.4)
            r += 0.0026 * noise.noise(V((math.cos(a) * 1.6 + seed, math.sin(a) * 1.6, x * 22)))
            row.append((x, math.cos(a) * r, math.sin(a) * r))
        rows.append(row)
    return loft(rows)


for side, m in (("R", 1), ("L", -1)):
    seed = 3.1 if m > 0 else 8.4
    fore, upper = "fore" + side, "upper" + side
    around = lambda x: 0.0530 + (0.0365 - 0.0530) * (x / (FORE * 0.90) + 0.5)  # sleeve radius at x
    emit(fore, "Leather", sleeve(FORE * 0.90, 0.0530, 0.0365, [(0.06, 0.16, 0.0030), (0.88, 0.13, 0.0020)], seed), smooth=80)
    # forearm armor under a grey panel, stretch ribs, cuff
    rows = []
    for i in range(20):
        t = i / 19
        x = -0.095 + 0.150 * t
        r = around(x) + 0.0036 + 0.0030 * math.sin(t * math.pi)
        wide = 0.78 * math.sin(math.pi * (0.16 + 0.68 * t)) ** 0.5
        rows.append([(x, math.cos(a) * r, math.sin(a) * r) for a in (wide * (j / 7 - 1) for j in range(15))])
    emit(fore, "LeatherGrey", loft(rows, closed=False), solid=0.0034, smooth=60)
    for edge in (0, -1):  # piping around the panel, then raised ridges down the middle
        emit(fore, "Stretch", tube([r[edge] for r in rows[::3]] + [rows[-1][edge]], 0.0021, seg=6), smooth=60)
    for i in range(5):
        ring = rows[4 + i * 3]
        emit(fore, "Leather", tube([(p[0], p[1] * 1.03, p[2] * 1.03) for p in ring[3:12]], 0.0032, seg=8, per=2), smooth=60)
    ribs = []
    for i in range(9):
        x = 0.070 + i * 0.0042
        ribs += [(x, around(x) + 0.0010), (x + 0.0021, around(x) + 0.0031)]
    emit(fore, "Stretch", lathe(ribs, seg=36), smooth=60)
    emit(fore, "Leather", lathe([(0.108, 0.0370), (0.110, 0.0410), (0.150, 0.0418), (0.158, 0.0400), (0.160, 0.0380), (0.152, 0.0350)], seg=40), smooth=50)
    emit(upper, "Leather", sleeve(UPPER, 0.0660, 0.0560, [(0.92, 0.16, 0.0036), (0.10, 0.15, 0.0030)], seed + 2), smooth=80)
    emit("elbow" + side, "Leather", ball(T(), (0.0565, 0.0565, 0.0565)), smooth=80)
    emit("elbow" + side, "Carbon", ball(T(m * 0.012, -0.018, 0.012), (0.0480, 0.0480, 0.0480)), smooth=80)

# ================= JOIN: one mesh per moving frame and material =================
bpy.context.view_layer.update()
manifest = []
kinds = list(dict.fromkeys((o["group"], o["mat"]) for o in PIECES))
for group, mat in kinds:
    parts = [o for o in PIECES if o["group"] == group and o["mat"] == mat]
    PIECES = [o for o in PIECES if o not in parts]
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    ob = bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1:
        bpy.ops.object.join()
    ob.name = ob.data.name = f"{group}_{mat}"
    co = [TO_BLENDER.inverted() @ v.co for v in ob.data.vertices]
    lo = [min(c[i] for c in co) for i in range(3)]
    hi = [max(c[i] for c in co) for i in range(3)]
    tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    manifest.append({"name": ob.name, "group": group, "mat": mat, "tris": tris,
                     "center": [round((a + b) / 2, 5) for a, b in zip(lo, hi)], "size": [round(b - a, 5) for a, b in zip(lo, hi)]})
with open(os.path.join(OUT, "manifest.json"), "w") as f:
    json.dump(manifest, f, indent=1)
print("MESHES", len(manifest), "TRIS", sum(p["tris"] for p in manifest))
for p in sorted(manifest, key=lambda p: -p["tris"])[:8]:
    print("  ", p["name"], p["tris"], "TOO BIG FOR ROBLOX" if p["tris"] >= 20000 else "")

bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "Bike.glb"), export_format="GLB", export_apply=True)

# ================= PREVIEW =================
scene = bpy.context.scene
world = scene.world = bpy.data.worlds.new("w")
world.use_nodes = True
wt = world.node_tree
bg = next(n for n in wt.nodes if n.type == "BACKGROUND")
bg.inputs[1].default_value = 0.9
split, ramp, co = wt.nodes.new("ShaderNodeSeparateXYZ"), wt.nodes.new("ShaderNodeValToRGB"), wt.nodes.new("ShaderNodeTexCoord")
wt.links.new(co.outputs["Generated"], split.inputs[0])
wt.links.new(split.outputs[2], ramp.inputs[0])
wt.links.new(ramp.outputs[0], bg.inputs[0])
ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (0.20, 0.24, 0.29, 1), (0.75, 0.80, 0.86, 1)
bpy.ops.mesh.primitive_plane_add(size=400)
road = bpy.data.materials.new("Road")
road.use_nodes = True
next(n for n in road.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (0.07, 0.072, 0.078, 1)
bpy.context.object.data.materials.append(road)
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy, sun.data.angle = 2.2, rad(12)
sun.rotation_euler = (rad(38), rad(18), rad(-30))
scene.collection.objects.link(sun)
cam = scene.camera = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
cam.data.clip_start = 0.01
cam.data.sensor_fit = "VERTICAL"
scene.render.engine = "CYCLES"
scene.cycles.samples = 32
scene.cycles.use_denoising = True
scene.render.resolution_x, scene.render.resolution_y = 1280, 800


def shot(name, frame=None, eye=None, look=None, fov=72):
    cam.data.angle = rad(fov)
    if frame is not None:
        cam.matrix_world = TO_BLENDER @ frame
    else:
        e, l = TO_BLENDER @ V(eye), TO_BLENDER @ V(look)
        cam.matrix_world = Matrix.Translation(e) @ (l - e).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    scene.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)


shot("rider", EYE)
shot("hand", eye=(0.18, 1.12, -0.12), look=(0.31, 0.90, -0.40), fov=42)
shot("tucked", T(0, 1.03, -0.04, -5))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "Bike.blend"))
