"""Makes the traffic cars game-ready. Sources, all Sketchfab, CC Attribution (credit them in the game):
  "Generic passenger car pack" by comrade1280 (20f9af9b8a404d5cb022ac6fe87f21f5), made to look like no real car
  "Mercedes Benz Sprinter 2006" by Max-5532 (f69de1315bb049c8946d57f6006acd73), badges and plate removed here
  "Truck" by roy.gearloft.in (eda924f23ba04cd5b1e5160abf2320fa)
Run: blender -b --factory-startup -P cars.py -- <folder with the three .glb files> <output folder>
Result: front is -y, meters, wheels on z = 0. One mesh per look, named Kind_Look."""
import json, math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector

SRC, OUT = (os.path.abspath(a) for a in sys.argv[-2:])
os.makedirs(OUT, exist_ok=True)
PACK, VAN, TRUCK = (os.path.join(SRC, i + ".glb") for i in ("20f9af9b8a404d5cb022ac6fe87f21f5", "f69de1315bb049c8946d57f6006acd73", "eda924f23ba04cd5b1e5160abf2320fa"))
CARS = {"Sedan": "Sedan Body", "Wagon": "Wagon Body", "Hatchback": "Hatchback Body", "Compact": "Compact Body", "Coupe": "Coupe Body", "Minivan": "minivan body", "Suv": "SUV Body"}
TRUCK_LOOKS = {"head_paint": "Paint", "bodycolour": "Box", "windglass": "Glass", "glass": "Glass", "full_glass": "Glass", "light_emit": "White", "signal_light": "Pale", "signal_light.001": "Red", "full_glossy": "Pale", "wheel_hub": "Pale", "Material.003": "Pale"}
result, info = [], {}


def load(path):
    old = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in old]
    meshes = [o for o in new if o.type == "MESH"]
    for o in meshes:
        m = o.matrix_world.copy()
        o.data = o.data.copy()
        o.parent = None
        o.data.transform(m)
        if m.determinant() < 0:
            o.data.flip_normals()
        o.matrix_world = Matrix()
    for o in new:
        if o.type != "MESH":
            bpy.data.objects.remove(o)
    return meshes


def picture(mat):
    """The color picture of a material as an array, or None."""
    shader = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    for l in shader.inputs["Base Color"].links:
        if l.from_node.type == "TEX_IMAGE":
            return l.from_node.image
    return None


def pixels(image):
    a = np.empty(image.size[0] * image.size[1] * 4, np.float32)
    image.pixels.foreach_get(a)
    return a.reshape(image.size[1], image.size[0], 4)


def split(o, looks):
    """Cuts a mesh into one per look. looks: a list with a name (or None = throw away) per face."""
    out = {}
    for look in set(looks) - {None}:
        c = o.copy()
        c.data = o.data.copy()
        bpy.context.scene.collection.objects.link(c)
        b = bmesh.new()
        b.from_mesh(c.data)
        b.faces.ensure_lookup_table()
        bmesh.ops.delete(b, geom=[f for f in b.faces if looks[f.index] != look], context="FACES")
        b.to_mesh(c.data)
        b.free()
        out[look] = c
    return out


def by_color(o, pick):
    a = pixels(picture(o.data.materials[0]))
    uv = o.data.uv_layers.active.data
    looks = []
    for p in o.data.polygons:
        u = sum((uv[i].uv for i in p.loop_indices), Vector((0, 0))) / len(p.loop_indices)
        looks.append(pick(a[int(u.y % 1 * a.shape[0]) % a.shape[0], int(u.x % 1 * a.shape[1]) % a.shape[1]], p))
    return split(o, looks)


def save(kind, groups, keep=()):
    """Joins the pieces of each look, names them and notes where they sit."""
    info[kind] = {}
    for look, pieces in groups.items():
        pieces = [p for p in pieces if len(p.data.polygons)]
        if not pieces:
            continue
        bpy.ops.object.select_all(action="DESELECT")
        for p in pieces:
            p.select_set(True)
        bpy.context.view_layer.objects.active = pieces[0]
        if len(pieces) > 1:
            bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active
        o.name = o.data.name = f"{kind}_{look}"
        if look not in keep:
            m = bpy.data.materials.get(look) or bpy.data.materials.new(look)
            o.data.materials.clear()
            o.data.materials.append(m)
            o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
        v = np.array([v.co for v in o.data.vertices])
        lo, hi = v.min(0), v.max(0)
        tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
        assert tris < 20000, (kind, look, tris)
        info[kind][look] = {"at": [round(float(x), 4) for x in (lo + hi) / 2], "size": [round(float(x), 3) for x in hi - lo], "tris": tris}
        result.append(o)
    print("CAR", kind, sum(i["tris"] for i in info[kind].values()), {l: (i["tris"], i["size"]) for l, i in info[kind].items()})


def shrink(o, ratio):
    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=.0005)
    b.to_mesh(o.data)
    b.free()
    m = o.modifiers.new("d", "DECIMATE")
    m.ratio = ratio
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier="d")


def repaint(image, name):
    """Turns the painted parts light gray, so the game can tint them. Black trim and chrome stay."""
    a = pixels(image).copy()
    top, low = a[..., :3].max(-1), a[..., :3].min(-1)
    paint = (top - low) / np.maximum(top, .001) > .35
    bright = np.percentile(top[paint], 60) if paint.mean() > .1 else 0
    if bright:
        gray = np.clip(top / bright, 0, 1.08) * .85
        for i in range(3):
            a[..., i] = np.where(paint, gray, a[..., i])
    print("PAINT", name, round(float(paint.mean()), 2), round(float(bright), 2))
    return texture(a, name)


def texture(a, name):
    new = bpy.data.images.new(name, a.shape[1], a.shape[0])
    new.pixels.foreach_set(a.ravel())
    new.filepath_raw, new.file_format = os.path.join(OUT, name + ".png"), "PNG"
    new.save()
    return new


def textured(name, image):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n = m.node_tree.nodes.new("ShaderNodeTexImage")
    n.image = image
    shader = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    m.node_tree.links.new(n.outputs["Color"], shader.inputs["Base Color"])
    return m


def lamp(c, p):
    if p.center.y > 0:  # the whole tail light glows
        return "Red"
    return "Lamp" if c[0] > c[1] * 1.4 else "White"


bpy.ops.wm.read_factory_settings(use_empty=True)
pack = load(PACK)
middle = {}
for kind, body in CARS.items():
    o = next(o for o in pack if o.name.startswith(body + "_Body"))
    v = np.array([v.co for v in o.data.vertices])
    middle[kind] = Vector((v.min(0) + v.max(0)) / 2)
for kind, body in CARS.items():
    c = middle[kind]
    # They stand in a ring, 36 degrees apart, noses in. Turn each one so its nose points at -y.
    turn = math.radians(round((math.degrees(math.atan2(c.y, c.x)) + 90) / 36) * 36)
    move = Matrix.Rotation(math.pi - turn, 4, "Z") @ Matrix.Translation((-c.x, -c.y, 0))
    groups = {k: [] for k in ("Body", "Wheels", "Glass", "Red", "Lamp", "White")}
    for o in list(pack):
        near = np.array([v.co for v in o.data.vertices]).mean(0)
        if o.name.startswith("Cylinder") or (Vector(near) - c).to_2d().length > 2.6:
            continue
        if not (o.name.startswith(body) or o.name.startswith("Wheel_")):
            continue
        pack.remove(o)
        o.data.transform(move)
        if "_Optics" in o.name:
            for look, piece in by_color(o, lamp).items():
                groups[look].append(piece)
        elif "_Glass" in o.name:
            groups["Glass"].append(o)
        elif o.name.startswith("Wheel_"):
            if "_Body_" not in o.name:
                groups["Wheels"].append(o)
        else:
            image = repaint(picture(o.data.materials[0]), kind)
            o.data.materials.clear()
            o.data.materials.append(textured(kind, image))
            groups["Body"].append(o)
    wheel = groups["Wheels"][0].data.materials[0]
    w = bpy.data.materials.get("W_" + wheel.name)
    if not w:
        w = textured("W_" + wheel.name, texture(pixels(picture(wheel))[::2, ::2], "W_" + wheel.name))
    for o in groups["Wheels"]:
        o.data.materials.clear()
        o.data.materials.append(w)
    save(kind, groups, ("Body", "Wheels"))

van = load(VAN)
groups = {k: [] for k in ("Paint", "Dark", "Glass", "Red", "White", "Pale")}
def shade(c, p):
    x, y, z = p.center
    if trim and abs(x) < .17 and (y > 2.82 and -.02 < z < .17 or y < -2.6 and -.6 < z < -.25):  # the badges
        return None
    if trim and y < -2.4:  # grille and bumper
        return "Dark"
    if trim and y > 2.5 and abs(x) > .74 and -.62 < z < -.15 and max(c[:3]) > .35:  # tail lights
        return "Red"
    r, g, b = c[:3]
    return "Red" if r > .25 and g < r * .5 else "Dark" if max(r, g, b) < .4 else "Pale" if max(r, g, b) < .6 else "Paint"
for o in van:
    if "Interieur" in o.name or "Interrieur" in o.name or o.name.endswith("__0") or "Porte_1__0" in o.name or "Porte_2__0" in o.name:
        continue
    if "Vitre" in o.name:
        # The clear covers of the headlights go, the glowing lamp sits right behind them.
        parts = by_color(o, lambda c, p: None if p.center.y < -2.2 and p.center.z < 0 else "Glass")
    elif "Phare" in o.name:
        parts = {"White": o}
    elif "Cylinder" in o.name:
        parts = by_color(o, lambda c, p: "Pale" if max(c[:3]) > .3 else "Dark")
    else:
        trim = "Autre" in o.name or "Chassis" in o.name
        parts = by_color(o, shade)
    for look, piece in parts.items():
        groups[look].append(piece)
for look, pieces in groups.items():
    for o in pieces:
        o.data.transform(Matrix.Translation((0, 0, 1.38)))
        if look != "Glass":
            shrink(o, .7)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -2.68, .95), scale=(.36, .06, .3))  # closes the grille where the badge was
bpy.context.object.data.transform(bpy.context.object.matrix_world)
bpy.context.object.matrix_world = Matrix()
groups["Dark"].append(bpy.context.object)
save("Van", groups)

groups = {k: [] for k in ("Paint", "Box", "Dark", "Glass", "Red", "White", "Pale")}
for o in load(TRUCK):
    name = o.data.materials[0].name
    look = TRUCK_LOOKS.get(name, "Pale" if name.startswith("wheels") else "Dark")
    o.data.transform(Matrix.Scale(.9, 4) @ Matrix.Translation((0, 0, 2.29)))
    if len(o.data.polygons) > 600:
        shrink(o, .4 if name.startswith("wheels") else .7)
    groups[look].append(o)
save("Truck", groups)

for o in list(bpy.data.objects):
    if o not in result:
        bpy.data.objects.remove(o)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "Traffic.glb"), use_selection=True, export_yup=True, export_animations=False)
json.dump(info, open(os.path.join(OUT, "traffic.json"), "w"), indent=1)

# Preview: a row seen from behind and from the front.
s = bpy.context.scene
row = dict(zip(info, (-9, -6.6, -4.2, -1.8, .6, 3, 5.6, 8.4, 12)))
tints = {"Glass": (.01, .012, .014), "Red": (.5, .01, .01), "White": (.9, .9, .85), "Dark": (.015, .015, .016), "Pale": (.4, .4, .4), "Paint": (.5, .5, .5), "Box": (.6, .6, .6), "Lamp": (.6, .25, .05)}
for name, c in tints.items():
    if name in bpy.data.materials:
        m = bpy.data.materials[name]
        m.use_nodes = True
        next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (*c, 1)
for o in result:
    o.location.x = row[o.name.split("_")[0]]
w = bpy.data.worlds.new("w")
s.world, w.use_nodes = w, True
next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (.75, .78, .8, 1)
bpy.ops.mesh.primitive_plane_add(size=200)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
s.collection.objects.link(cam)
s.camera = cam
s.render.engine = "CYCLES"
s.cycles.samples, s.cycles.use_denoising = 8, True
s.render.resolution_x, s.render.resolution_y = 1600, 620
cam.data.lens = 30
for name, at, look in (("back", (1, 17, 3), (1, 0, .9)), ("front", (1, -17, 3), (1, 0, .9)), ("van front", (9.6, -6.5, 1.8), (8.4, -1.5, 1.1)), ("van back", (9.8, 7, 1.8), (8.4, 1.5, 1.1))):
    cam.location = at
    cam.rotation_euler = (Vector(look) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    s.render.filepath = os.path.join(OUT, f"preview {name}.png")
    bpy.ops.render.render(write_still=True)
