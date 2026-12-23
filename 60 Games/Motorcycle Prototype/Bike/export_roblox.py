"""Rider.blend -> three GLBs for Roblox plus a list of where every part goes.
Run: blender -b Rider.blend -P export_roblox.py -- <folder with tag.json, arms.json> <export folder>
Game space: right +X, up +Y, forward -Z, metres.
Add part names after the export folder to export only those, as SuperbikeFix.glb."""
import bpy, bmesh, sys, json, math
from mathutils import Matrix, Vector as V

SRC, OUT, *ONLY = sys.argv[sys.argv.index("--") + 1:]
TURN = Matrix.Rotation(math.pi, 4, "Z")  # so the exporter's axes come out as game axes
SKIP = ("body__dash", "tag__tag")  # the screen is live in the game, the tag gets its own file


def round_gas_cap():
    """The source model's gas cap ring is a chrome 12-sided shape. Make it round and flat black."""
    chrome, satin = bpy.data.objects["body__chrome_1"].data, bpy.data.objects["body__satin_1"].data
    bm = bmesh.new()
    bm.from_mesh(chrome)
    old = [v for v in bm.verts if v.co.x ** 2 + (v.co.y + .132) ** 2 < .062 ** 2 and 1.01 < v.co.z < 1.024]
    assert len(old) == 47, len(old)
    bmesh.ops.delete(bm, geom=old, context="VERTS")
    bm.to_mesh(chrome)
    bm.free()
    bm = bmesh.new()
    bm.from_mesh(satin)
    uv, N = bm.loops.layers.uv.active, 72
    shape = [(.0585, 1.0100), (.0585, 1.0185), (.0572, 1.0201), (.0550, 1.0207), (.0445, 1.0207), (.0425, 1.0195), (.0420, 1.0110)]
    rings = [[bm.verts.new((r * math.cos(a), -.132 + r * math.sin(a), z)) for r, z in shape] for a in (2 * math.pi * i / N for i in range(N))]
    for i in range(N):
        for k in range(len(shape) - 1):
            f = bm.faces.new((rings[i][k], rings[(i + 1) % N][k], rings[(i + 1) % N][k + 1], rings[i][k + 1]))
            f.smooth = True
            for loop in f.loops:
                loop[uv].uv = (loop.vert.co.x * 8, loop.vert.co.y * 8)
    bm.to_mesh(satin)
    bm.free()


round_gas_cap()
parts = {}
bike, arms = [], []
for ob in [o for o in bpy.data.objects if o.type == "MESH" and "__" in o.name]:
    if ob.name.startswith(SKIP):
        continue
    ob.data.transform(TURN)
    ob.name = ob.name.replace(".", "_")
    ob.data.name = ob.name
    cs = [V((v.co.x, v.co.z, -v.co.y)) for v in ob.data.vertices]
    lo, hi = (V([f(c[i] for c in cs) for i in range(3)]) for f in (min, max))
    ob.data.calc_loop_triangles()
    parts[ob.name] = {"at": [round(x, 6) for x in (lo + hi) / 2], "size": [round(x, 6) for x in hi - lo], "tris": len(ob.data.loop_triangles)}
    assert parts[ob.name]["tris"] < 20000, ob.name
    (arms if "__arms" in ob.name else bike).append(ob)


def export(name, obs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.gltf(filepath=f"{OUT}/{name}.glb", use_selection=True, export_animations=False, export_yup=True)


# Each arm is one mesh that bends on five bones. The game moves the bones.
joints = json.load(open(SRC + "/arms.json"))
for ob in list(arms):
    m = 1 if ob.name.startswith("armR") else -1
    rig = bpy.data.objects.new(ob.name[:4] + "Rig", bpy.data.armatures.new(ob.name[:4] + "Bones"))
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for name, at in (("Hand", "wrist"), ("Wrist", "wrist"), ("Fore", "elbow"), ("Elbow", "elbow"), ("Upper", "shoulder")):
        x, y, z = joints[at]
        b = rig.data.edit_bones.new(name + ob.name[3])  # the importer mixes up arms whose bones share names
        b.head = V((m * x, -z, y))
        b.tail = b.head + V((0, 0, .02))
    bpy.ops.object.mode_set(mode="OBJECT")
    for g in ob.vertex_groups:
        g.name += ob.name[3]
    ob.parent = rig
    ob.modifiers.new("rig", "ARMATURE").object = rig
    arms.append(rig)

if ONLY:
    export("SuperbikeFix", [o for o in bike + arms if o.name in ONLY])
    print("PARTS", {n: parts[n] for n in ONLY})
    sys.exit()

# Straight tag with a row of bones, bent live in the game. Runs backwards (+Z) from the ring.
info = json.load(open(SRC + "/tag.json"))
LEN, HALF, THICK, BONES, ROWS = info["length"], info["half"], info["thick"], 10, 60
edge = [(-1, .30), (-.95, .08), (-.80, 0), (.80, 0), (.95, .08), (1, .30), (1, .70), (.95, .92), (.80, 1), (.4, 1), (0, 1), (-.4, 1), (-.80, 1), (-.95, .92), (-1, .70)]
bm = bmesh.new()
uv, skin = bm.loops.layers.uv.new("UVMap"), bm.verts.layers.deform.verify()
rows = []
for i in range(ROWS + 1):
    end = min(i, ROWS - i)
    squash, narrow = (.45, .97) if end == 0 else (.85, .995) if end == 1 else (1, 1)
    row = []
    for a, b in edge:  # exporter flips: game (x, y, z) is Blender (x, -z, y)
        v = bm.verts.new((a * HALF * narrow, -LEN * i / ROWS, (b - .5) * THICK * squash))
        t = i / ROWS * (BONES - 1)
        k = min(int(t), BONES - 2)
        v[skin][k], v[skin][k + 1] = 1 - (t - k), t - k
        row.append(v)
    rows.append(row)
K = len(edge)
for i in range(ROWS):
    for k in range(K):
        q = (k + 1) % K
        f = bm.faces.new((rows[i][k], rows[i][q], rows[i + 1][q], rows[i + 1][k]))
        f.smooth = True
        for loop, (r, e) in zip(f.loops, ((i, k), (i, q), (i + 1, q), (i + 1, k))):
            loop[uv].uv = (.004 + .992 * r / ROWS, .5 - edge[e][0] * .49)
for r, u in ((rows[0], .004), (rows[-1], .996)):
    for loop in bm.faces.new(r).loops:
        loop[uv].uv = (u, .5)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new("tag")
bm.to_mesh(me)
me.materials.append(bpy.data.materials["bike_tag"])
tag = bpy.data.objects.new("tag", me)
arm = bpy.data.armatures.new("TagBones")
rig = bpy.data.objects.new("TagRig", arm)
for o in (tag, rig):
    bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
for i in range(BONES):
    b = arm.edit_bones.new(f"T{i}")
    y = -LEN * i / (BONES - 1)
    b.head, b.tail = (0, y, 0), (0, y, .01)
bpy.ops.object.mode_set(mode="OBJECT")
for i in range(BONES):
    tag.vertex_groups.new(name=f"T{i}")
tag.parent = rig
tag.modifiers.new("rig", "ARMATURE").object = rig

export("SuperbikeBody", bike)
export("SuperbikeArms", arms)
export("SuperbikeTag", [rig, tag])
json.dump({"parts": parts, "tag": info, "arms": json.load(open(SRC + "/arms.json"))}, open(OUT + "/layout.json", "w"), separators=(",", ":"))
print("PARTS", len(parts), "TRIS", sum(p["tris"] for p in parts.values()))
