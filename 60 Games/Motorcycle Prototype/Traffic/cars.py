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
    image = picture(o.data.materials[0])
    a = pixels(image) if image else np.zeros((1, 1, 4))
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


def linked(mat, socket):
    """The picture behind one input of a material, also when it goes through other nodes."""
    todo = [l.from_node for l in next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs[socket].links]
    while todo:
        n = todo.pop()
        if n.type == "TEX_IMAGE":
            return n.image
        todo += [l.from_node for i in n.inputs for l in i.links]


# How rough each part of a car is. 0 = mirror, 1 = chalk. Roblox only takes this as a picture.
ROUGH = {"paint": .26, "trim": .65, "chrome": .2}


SHADING = .45  # how much of the shadow painted into the pictures stays. 1 = all of it (black doors turn into holes), 0 = none
def repaint(mat, name):
    """Color: painted parts become light gray and get alpha 1, so the game tints only them. Trim and chrome keep their color.
    Roughness: a small gray picture. The model's own surface map says what is paint (smooth, no metal), so black paint counts too."""
    a, surface = pixels(picture(mat)).copy(), pixels(linked(mat, "Roughness"))
    rough, metal = surface[..., 1] * 255, surface[..., 2] * 255
    paint = (abs(rough - 27) < 8) & (metal < 8)
    chrome = (rough < 8) & (metal > 200)
    top = a[..., :3].max(-1)
    bright = np.percentile(top[paint], 85)
    if bright < .3:  # black paint has very few steps of gray. Blur it a little inside the paint, or it shows bands.
        w = paint.astype(np.float32)
        t = top * w
        for _ in range(3):
            for axis in (0, 1):
                t, w = ((np.roll(q, 1, axis) + 2 * q + np.roll(q, -1, axis)) / 4 for q in (t, w))
        soft = t / np.maximum(w, .001)
        top = np.where(abs(soft - top) < .02, soft, top)  # panel gaps stay sharp
    gray = np.clip(top / bright, 0, 1.08) ** SHADING * .85
    # Light pixels touching the paint are leftovers of the old color. They would show as white lines on dark cars.
    edge, near = paint.copy(), gray * paint
    for _ in range(3):
        for axis in (0, 1):
            for step in (1, -1):
                new = np.roll(edge, step, axis) & ~edge & ~chrome & (top > .35)
                near = np.where(new, np.roll(near, step, axis), near)
                edge |= new
    for i in range(3):
        a[..., i] = np.where(edge, near, a[..., i])
    a[..., 3] = edge
    r = np.where(paint, ROUGH["paint"], np.where(chrome, ROUGH["chrome"], ROUGH["trim"]))
    r = np.repeat(r[::2, ::2, None], 4, 2).astype(np.float32)
    r[..., 3] = 1
    print("PAINT", name, "share", round(float(paint.mean()), 2), "was", round(float(bright), 2))
    return texture(a, name), texture(r, name + "_rough")


# --- Lamps. All cars share one lamp picture and one picture of what glows (the pack's own lamp photos, recolored).
# Cells as left, bottom, right, top, 0 to 1. How much of each lamp is lit is set here.
RED, AMBER, CLEAR, ROUND_RED = (.632, .152, .997, .34), (.632, .352, .997, .548), (.632, .555, .997, .752), (.35, .785, .553, .99)
MARKER = (.8, .015, .986, .14)
LIT_SPOT = (.115, .66, .155, .72)  # inside the bright middle of the big headlight
HEAD = {"big": (.012, .56, .385, .83), "slant": (.008, .41, .39, .555), "slim": (.008, .343, .39, .405), "twin": (.008, .217, .39, .34), "deep": (.006, .008, .39, .213), "dome": (.396, .375, .621, .595), "round": (.4, .148, .622, .37)}
HOUSING, LENS, RUNNING, BRAKING = (68, 10, 12), (125, 18, 20), (235, 35, 23), (150, 21, 20)
FRONT_HOUSING, REFLECTOR = (50, 53, 58), (135, 139, 143)


def lamp_pictures(photo):
    n = photo.shape[0]
    a, glow = photo.copy(), np.zeros((n, n), np.float32)
    v, u = (np.mgrid[0:n, 0:n] + .5) / n
    def cell(box):
        x, y = (u - box[0]) / (box[2] - box[0]), (v - box[1]) / (box[3] - box[1])
        inside = (x >= 0) & (x < 1) & (y >= 0) & (y < 1)
        return inside, x, y, np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y))
    def fill(where, color, detail, amount):
        """A flat color with the photo's ribs and reflections on top."""
        d = photo[..., :3].max(-1)
        d = np.clip(d / np.maximum(d[where].mean(), .01), .3, 2.2) if detail else np.ones_like(d)
        for i in range(3):
            a[..., i] = np.where(where, np.clip(color[i] / 255 * (1 + (d - 1) * amount), 0, 1), a[..., i])
    def light(where, value, strength):
        glow[where] = np.maximum(glow[where], (value * strength)[where])
    soft = lambda e, w: np.clip(e / w, 0, 1)
    for box, disc in ((RED, False), (ROUND_RED, True)):
        inside, x, y, edge = cell(box)
        if disc:
            edge = .5 - np.hypot(x - .5, y - .5)
            inside &= edge > -.02
        fill(inside, HOUSING, False, 0)
        fill(inside & (edge > .07), LENS, True, .45)
        if disc:
            strip, brake = edge - .2, np.minimum(edge - .1, .19 - edge)
        else:
            strip = np.minimum(np.minimum(y - .3, .68 - y), np.minimum(x - .07, .93 - x) * 2)
            brake = np.minimum(np.minimum(y - .73, .92 - y), np.minimum(x - .07, .93 - x) * 2)
        ribs = .82 + .18 * np.cos(x * 2 * np.pi * 14)
        for part, amount, color in ((strip, 1, RUNNING), (brake, .06, BRAKING)):  # the brake part hardly glows until the game turns the glow up
            on = inside & (part > 0)
            fill(on, color, True, .25)
            light(on, soft(part, .05) * ribs, amount)
    fill(cell(MARKER)[0], LENS, True, .4)
    for box in (AMBER, CLEAR):  # indicators and reversing lights are off
        inside, x, y, edge = cell(box)
        fill(inside, (120, 62, 16) if box is AMBER else (150, 151, 145), True, .5)
        fill(inside & (edge < .05), (52, 28, 12) if box is AMBER else FRONT_HOUSING, False, 0)
    for name, box in HEAD.items():
        inside, x, y, edge = cell(box)
        wide = (box[2] - box[0]) / (box[3] - box[1])
        lit = photo[..., :3].max(-1) > .06  # the photo is black around the lamp
        fill(inside, FRONT_HOUSING, False, 0)
        if name in ("dome", "round"):
            edge = .5 - np.hypot(x - .5, y - .5)
            lit = edge > .05
        fill(inside & lit & (edge > .05), REFLECTOR, True, .6)
        for cx in ((.5,) if name in ("dome", "round") else (.27,) if name == "twin" else (.3, .7) if name == "slim" else (.33,)):
            # a round reflector with a bright middle
            r = np.hypot((x - cx) * wide, y - .52)
            size = .27 if name in ("dome", "round") else .3
            core = inside & lit & (r < size)
            fill(core, (225, 225, 225), True, .2)
            light(core, soft(size - r, .16), 1)
            ring = inside & lit & (r >= size) & (r < size + .06)
            fill(ring, FRONT_HOUSING, True, .3)
    a[..., 3] = 1
    g = np.repeat(glow[..., None], 4, 2)
    g[..., 3] = 1
    small = lambda q: q.reshape(n // 2, 2, n // 2, 2, 4).mean((1, 3)).astype(np.float32)
    for name, box in (("tail light", RED), ("truck tail light", ROUND_RED), *HEAD.items()):
        inside = cell(box)[0]
        print("LIT", name, round(float((glow[inside] > .4).mean()), 2))
    return texture(small(a), "Lamps"), texture(small(g), "Lamps_glow")


def lay(o, faces, box, along, level=False):
    """Lays faces flat onto one cell of the lamp picture. along: point -> how far around the lamp it is.
    level: straightens a slanted lamp first, so its middle lands in the middle of the picture."""
    uv = o.data.uv_layers.active.data
    loops = [i for p in faces for i in p.loop_indices]
    at = [o.data.vertices[o.data.loops[i].vertex_index].co for i in loops]
    x, z = np.array([along(c) for c in at]), np.array([c.z for c in at])
    if level:
        z = z - np.polyfit(x, z, 1)[0] * x
    x, z = (x - x.min()) / max(np.ptp(x), .001), (z - z.min()) / max(np.ptp(z), .001)
    if level:  # the bright spot of the headlight pictures is at .33, .52
        x, z = np.clip(x + .33 - np.median(x), 0, 1), np.clip(z + .52 - np.median(z), 0, 1)
    for i, a, b in zip(loops, x, z):
        uv[i].uv = (box[0] + (box[2] - box[0]) * (.01 + .98 * a), box[1] + (box[3] - box[1]) * (.01 + .98 * b))


def islands(o):
    """Faces that touch, as lists. Points in the same place count as touching."""
    root, spot = list(range(len(o.data.vertices))), {}
    def top(i):
        while root[i] != i:
            i = root[i]
        return i
    for v in o.data.vertices:
        root[v.index] = top(spot.setdefault(tuple(round(c, 3) for c in v.co), v.index))
    for p in o.data.polygons:
        for i in p.vertices[1:]:
            root[top(i)] = top(p.vertices[0])
    out = {}
    for p in o.data.polygons:
        out.setdefault(top(p.vertices[0]), []).append(p)
    return list(out.values())


around = lambda c: abs(c.x) - c.y  # from the middle of the car out and around the corner


def rear(o):
    """The red parts of a car's tail lights, laid out again so the lit strip runs level."""
    uv = o.data.uv_layers.active.data
    for faces in islands(o):
        red = [p for p in faces if np.mean([uv[i].uv.y for i in p.loop_indices]) < .347 and np.mean([uv[i].uv.x for i in p.loop_indices]) > .62]
        if red:
            lay(o, red, RED, around)


def texture(a, name):
    new = bpy.data.images.new(name, a.shape[1], a.shape[0], alpha=True)  # without alpha it saves the untinted parts black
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


def ends(c, p):
    return "Rear" if p.center.y > 0 else "Front"


bpy.ops.wm.read_factory_settings(use_empty=True)
pack = load(PACK)
lamps, glow = lamp_pictures(pixels(next(picture(o.data.materials[0]) for o in pack if "_Optics" in o.name)))
lamps = textured("Lamps", lamps)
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
    groups = {k: [] for k in ("Body", "Wheels", "Glass", "Rear", "Front")}
    for o in list(pack):
        near = np.array([v.co for v in o.data.vertices]).mean(0)
        if o.name.startswith("Cylinder") or (Vector(near) - c).to_2d().length > 2.6:
            continue
        if not (o.name.startswith(body) or o.name.startswith("Wheel_")):
            continue
        pack.remove(o)
        o.data.transform(move)
        if "_Optics" in o.name:
            for look, piece in by_color(o, ends).items():
                if look == "Rear":
                    rear(piece)
                groups[look].append(piece)
        elif "_Glass" in o.name:
            if kind != "Compact":
                groups["Glass"].append(o)
                continue
            # The covers over this one's headlights were black glass. They get the headlight picture instead.
            for look, piece in by_color(o, lambda c, p: "Front" if p.center.y < -1 and p.center.z < .85 else "Glass").items():
                if look == "Front":
                    for side in (-1, 1):
                        lay(piece, [p for p in piece.data.polygons if p.center.x * side > 0], HEAD["big"], around, True)
                groups[look].append(piece)
        elif o.name.startswith("Wheel_"):
            if "_Body_" not in o.name:
                groups["Wheels"].append(o)
        else:
            image, rough = repaint(o.data.materials[0], kind)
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
    for look in ("Rear", "Front"):
        for piece in groups[look]:
            piece.data.materials.clear()
            piece.data.materials.append(lamps)
    save(kind, groups, ("Body", "Wheels", "Rear", "Front"))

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
groups["Rear"], groups["Front"] = groups.pop("Red"), groups.pop("White")
for o in groups["Rear"]:
    for side in (-1, 1):
        main = [p for p in o.data.polygons if p.center.x * side > .5 and p.center.z < 1.75]
        if main:
            lay(o, main, RED, around)
    rest = [p for p in o.data.polygons if abs(p.center.x) <= .5 or p.center.z >= 1.75]
    if rest:
        lay(o, rest, MARKER, lambda c: c.x)
for o in groups["Front"]:
    for side in (-1, 1):
        faces = [p for p in o.data.polygons if p.center.x * side > 0]
        if faces:
            lay(o, faces, HEAD["big"], around)
for o in groups["Rear"] + groups["Front"]:
    o.data.materials.clear()
    o.data.materials.append(lamps)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -2.68, .95), scale=(.36, .06, .3))  # closes the grille where the badge was
bpy.context.object.data.transform(bpy.context.object.matrix_world)
bpy.context.object.matrix_world = Matrix()
groups["Dark"].append(bpy.context.object)
save("Van", groups, ("Rear", "Front"))

groups = {k: [] for k in ("Paint", "Box", "Dark", "Glass", "Red", "White", "Pale")}
for o in load(TRUCK):
    name = o.data.materials[0].name
    look = TRUCK_LOOKS.get(name, "Pale" if name.startswith("wheels") else "Dark")
    slim = look == "White"  # the daylight strips beside the headlights
    o.data.transform(Matrix.Scale(.9, 4) @ Matrix.Translation((0, 0, 2.29)))
    if len(o.data.polygons) > 600:
        shrink(o, .4 if name.startswith("wheels") else .7)
    if look == "Glass":  # its headlights are dark glass too
        parts = split(o, ["White" if p.center.z < 1.45 and p.center.y < -6 else "Glass" for p in o.data.polygons])
    else:
        parts = {look: o}
    for look, piece in parts.items():
        piece["slim"] = slim
        groups[look].append(piece)
groups["Rear"], groups["Front"] = groups.pop("Red"), groups.pop("White")
for o in groups["Rear"]:
    for faces in islands(o):
        lay(o, faces, ROUND_RED, lambda c: c.x)
for o in groups["Front"]:
    for side in (-1, 1):
        faces = [p for p in o.data.polygons if p.center.x * side > 0]
        if faces:
            lay(o, faces, LIT_SPOT if o["slim"] else HEAD["deep"], around, not o["slim"])
for o in groups["Rear"] + groups["Front"]:
    o.data.materials.clear()
    o.data.materials.append(lamps)
save("Truck", groups, ("Rear", "Front"))

for o in list(bpy.data.objects):
    if o not in result:
        bpy.data.objects.remove(o)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "Traffic.glb"), use_selection=True, export_yup=True, export_animations=False)
# Only what the game does not have yet: the lamps, and the glass that lost its headlight covers.
bpy.ops.object.select_all(action="DESELECT")
for o in result:
    o.select_set(o.name.endswith(("_Rear", "_Front")) or o.name in ("Compact_Glass", "Truck_Glass"))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "Lamps.glb"), use_selection=True, export_yup=True, export_animations=False, export_materials="NONE")
json.dump(info, open(os.path.join(OUT, "traffic.json"), "w"), indent=1)

# Preview: a row seen from behind and from the front.
s = bpy.context.scene
row = dict(zip(info, (-9, -6.6, -4.2, -1.8, .6, 3, 5.6, 8.4, 12)))
tints = {"Glass": (.01, .012, .014), "Dark": (.015, .015, .016), "Pale": (.4, .4, .4), "Paint": (.5, .5, .5), "Box": (.6, .6, .6)}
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
shader = next(n for n in lamps.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
mask = lamps.node_tree.nodes.new("ShaderNodeTexImage")
mask.image = glow
lamps.node_tree.links.new(next(n for n in lamps.node_tree.nodes if n.type == "TEX_IMAGE" and n != mask).outputs["Color"], shader.inputs["Emission Color"])
lamps.node_tree.links.new(mask.outputs["Color"], shader.inputs["Emission Strength"])
shots = [("back", (1, 17, 3), (1, 0, .9), 30), ("front", (1, -17, 3), (1, 0, .9), 30)]
for kind, x in row.items():
    for look, d in (("Rear", 1), ("Front", -1)):
        c = info[kind][look]["at"]
        shots.append((f"{kind} {look}", (x + 1.1, c[1] + d * 3.4, c[2] + .5), (x + .1, c[1], c[2]), 50))
for name, at, look, lens in shots:
    cam.data.lens = lens
    s.render.resolution_x, s.render.resolution_y = (1600, 620) if lens == 30 else (640, 300)
    cam.location = at
    cam.rotation_euler = (Vector(look) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    s.render.filepath = os.path.join(OUT, f"preview {name}.png")
    bpy.ops.render.render(write_still=True)
