"""Makes the American 18-wheeler. The truck is "Semi Truck" by Burhan3D (0b777f18e4e64173a4a8b69b65023581), Sketchfab, CC Attribution
(credit it in the game). The 53 foot trailer and its picture are our own, made here.
Run: blender -b --factory-startup -P semi.py -- <folder with the .glb file> <output folder>
Result: Semi.glb, Trailer.png, Cab.png and Cab_rough.png. Front is -y, meters, wheels on z = 0. One mesh per look, named Semi_Look."""
import os
here = os.path.dirname(os.path.abspath(__file__))
# shortcut: borrows the helpers from the top of cars.py, give them their own file if a third script needs them
exec(open(os.path.join(here, "cars.py"), encoding="utf8").read().split("bpy.ops.wm.read_factory_settings")[0])

SCALE = .425
LONG, WIDE, FLOOR, TOP = 16.15, 2.6, 1.2, 4.1  # the trailer
START = 1.2  # where the trailer begins, behind the cab
END = START + LONG
PANEL = LONG / 4  # one picture covers a quarter of the side
CELLS = {"side": (0, .5, 1, 1), "back": (0, 0, .5, .5), "front": (.5, .125, 1, .5), "tape": (.5, 0, 1, .06)}
rng = np.random.default_rng(7)


def noise(h, w, cells_h, cells_w):
    """Soft random spots that repeat sideways."""
    g = rng.random((cells_h + 1, cells_w))
    y, x = np.linspace(0, cells_h - 1e-3, h), np.linspace(0, cells_w, w, endpoint=False)
    yi, xi = y.astype(int), x.astype(int)
    fy, fx = (t * t * (3 - 2 * t) for t in ((y - yi)[:, None], (x - xi)[None]))
    a, b = g[yi][:, xi], g[yi][:, (xi + 1) % cells_w]
    c, d = g[yi + 1][:, xi], g[yi + 1][:, (xi + 1) % cells_w]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def tape(a, y0, y1, step):
    """Red and white reflective tape. Keeps its own colors (alpha 0 = the game does not tint it)."""
    w = a.shape[1]
    red = (np.arange(w) % step) < step * .6
    a[y0:y1, :, :3] = np.where(red[:, None], (.42, .05, .05), (.72, .72, .7))
    a[y0:y1, :, 3] = 0


def grime(a, amount):
    """Road dirt: heavy at the bottom, thin streaks further up. Row 0 is the bottom."""
    h, w = a.shape[:2]
    up = np.linspace(0, 1, h)[:, None]
    streaks = noise(h, w, 3, w // 6) * .6 + noise(h, w, 5, 24) * .4
    d = np.clip(np.exp(-up * 5) * (.55 + .7 * streaks) + (streaks - .52) * .22, 0, 1) * amount
    a[..., :3] = a[..., :3] * (1 - d[..., None]) + np.array((.3, .27, .23)) * d[..., None]


def trailer_picture():
    n = 1024
    a = np.zeros((n, n, 4), np.float32)
    a[..., :3], a[..., 3] = .85, 1
    side = np.full((n // 2, n, 4), .85, np.float32)
    side[..., 3] = 1
    side[..., :3] *= (.97 + .05 * noise(n // 2, n, 4, 6))[..., None]
    x = np.arange(n)
    for i in range(4):  # four panels, each with a seam and a row of rivets on both sides of it
        at = i * n // 4
        near = (x - at + n // 2) % n - n // 2
        side[:, abs(near) <= 1, :3] *= .5
        side[:, (near >= 2) & (near <= 4), :3] *= 1.1
        for off in (-12, 12):
            for y in range(20, n // 2, 18):
                spot = np.ix_(np.arange(y, y + 4), (np.arange(4) + at + off - 2) % n)
                side[spot] *= .8
                side[y + 3, (at + off - 1) % n, :3] = .95
    grime(side, .55)
    a[n // 2:] = side
    back = np.full((n // 2, n // 2, 4), .85, np.float32)
    back[..., 3] = 1
    h = n // 2
    back[:, h // 2 - 2:h // 2 + 2, :3] *= .3  # the gap between the doors
    for edge in (slice(0, 5), slice(h - 5, h)):
        back[:, edge, :3] *= .55
        back[edge, :, :3] *= .55
    grime(back, .8)
    tape(back, 14, 26, 60)
    for x0, x1 in ((10, 60), (h - 60, h - 10)):  # white corners at the top
        back[h - 20:h - 10, x0:x1], back[h - 60:h - 10, (x0 if x0 < 99 else x1 - 10):(x0 + 10 if x0 < 99 else x1)] = (.72, .72, .7, 0), (.72, .72, .7, 0)
    a[:h, :h] = back
    front = a[n // 8:h, h:]
    grime(front, .3)
    a[n // 8:h, h:] = front
    strip = a[:int(n * .06), h:]
    tape(strip, 0, strip.shape[0], 85)
    a[:int(n * .06), h:] = strip
    return texture(np.clip(a, 0, 1), "Trailer")


def cab_pictures():
    """Paint with road dirt: thick low down and behind the front wheel, thin runs further up. The dirt is dull, the paint shines."""
    n = 512
    v, u = np.mgrid[0:n, 0:n] / n
    runs, spots = noise(n, n, 4, 90), noise(n, n, 14, 14)
    d = np.exp(-v * 7) * (.45 + .6 * spots) + np.exp(-((u - .36) / .1) ** 2 - (v / .28) ** 2) * .45 * (.5 + spots) + np.clip(runs - .62, 0, 1) * .5 * (1 - v)
    d = np.clip(d, 0, .8)
    a = np.ones((n, n, 4), np.float32)
    a[..., :3] = .87 * (1 - d[..., None]) + np.array((.3, .27, .23)) * d[..., None]
    r = np.repeat((.27 + .55 * d)[::2, ::2, None], 4, 2).astype(np.float32)
    r[..., 3] = 1
    texture(r, "Cab_rough")
    return texture(a, "Cab")


def mesh(name, faces, uvs=None):
    """faces: lists of corner points, counted so the outside faces you."""
    m = bpy.data.meshes.new(name)
    m.from_pydata([c for f in faces for c in f], [], [list(range(i * 4, i * 4 + 4)) for i in range(len(faces))])
    layer = m.uv_layers.new()
    if uvs:
        for i, uv in enumerate(u for f in uvs for u in f):
            layer.data[i].uv = uv
    o = bpy.data.objects.new(name, m)
    bpy.context.scene.collection.objects.link(o)
    return o


def box(x, y, z):
    """x, y, z are (from, to)."""
    p = lambda i, j, k: (x[i], y[j], z[k])
    return [[p(0, 0, 0), p(1, 0, 0), p(1, 0, 1), p(0, 0, 1)], [p(1, 1, 0), p(0, 1, 0), p(0, 1, 1), p(1, 1, 1)],
        [p(1, 0, 0), p(1, 1, 0), p(1, 1, 1), p(1, 0, 1)], [p(0, 1, 0), p(0, 0, 0), p(0, 0, 1), p(0, 1, 1)],
        [p(0, 0, 1), p(1, 0, 1), p(1, 1, 1), p(0, 1, 1)], [p(0, 1, 0), p(1, 1, 0), p(1, 0, 0), p(0, 0, 0)]]


def cell(name, u0=0, u1=1):
    l, b, r, t = CELLS[name]
    m = .002  # keeps neighbours in the picture from leaking in
    x = lambda u: l + m + (r - l - 2 * m) * u
    return [(x(u0), b + m), (x(u1), b + m), (x(u1), t - m), (x(u0), t - m)]


bpy.ops.wm.read_factory_settings(use_empty=True)
groups = {k: [] for k in ("Cab", "Trailer", "Chrome", "Pale", "Dark", "Glass", "Rear", "Front")}
LOOK = {"Back": "Cab", "Boxes": "Chrome", "Chassis": "Dark", "Connect": "Dark", "Exhaus": "Chrome", "Filters": "Chrome", "Front_Guard": "Chrome",
    "Guards": "Cab", "Ladders": "Chrome", "Mirrors": "Dark", "Mud_Guards": "Dark", "Pipes": "Chrome", "Tanks": "Chrome", "Mini_Lights": None, "Back_Lights": None, "Stupids": None}
wheel = None
for o in load(os.path.join(SRC, "0b777f18e4e64173a4a8b69b65023581.glb")):
    part = o.name.split("_Mat_")[0]
    o.data.transform(Matrix.Scale(SCALE, 4) @ Matrix.Translation((-.13, 0, 4.56)))
    if not o.data.uv_layers:
        o.data.uv_layers.new()
    v = np.array([c.co for c in o.data.vertices])
    if part.startswith("Wheel"):
        c = (v.min(0) + v.max(0)) / 2
        r = (v[:, 2].max() - v[:, 2].min()) / 2
        looks = ["Chrome" if math.hypot(p.center.y - c[1], p.center.z - c[2]) < r * .63 else "Dark" for p in o.data.polygons]
        for look, piece in split(o, looks).items():
            shrink(piece, .4)
            groups[look].append(piece)
            if part.startswith("Wheel_B_") and part.endswith("_1"):  # the trailer rolls on the same wheels
                for y in (END - 3.3, END - 2.05):
                    copy = piece.copy()
                    copy.data = piece.data.copy()
                    copy.data.transform(Matrix.Translation((0, y - c[1], 0)))
                    bpy.context.scene.collection.objects.link(copy)
                    groups[look].append(copy)
    elif part == "Middle":
        glass = lambda p: p.area > .3 * SCALE ** 2 and p.center.z > 4.66 * SCALE and max(o.data.vertices[i].co.z for i in p.vertices) < 5.57 * SCALE and max(o.data.vertices[i].co.y for i in p.vertices) < -4.3 * SCALE and abs(p.normal.z) < .5
        for look, piece in split(o, ["Glass" if glass(p) else "Cab" for p in o.data.polygons]).items():
            groups[look].append(piece)
    elif part == "Front":
        for look, piece in split(o, ["Dark" if p.normal.y < -.95 and p.area > .5 * SCALE ** 2 else "Cab" for p in o.data.polygons]).items():
            groups[look].append(piece)
    elif part == "Front_Lights":
        front = lambda p: p.center.y < -10.2 * SCALE and p.normal.y < -.5
        for look, piece in split(o, ["Front" if front(p) else "Chrome" for p in o.data.polygons]).items():
            groups[look].append(piece)
            if look == "Front":
                for s in (-1, 1):  # two square headlights and a turn signal on each side
                    for near, far, cell_ in ((0, .897, HEAD["round"]), (.897, 1.08, HEAD["round"]), (1.08, 9, AMBER)):
                        faces = [p for p in piece.data.polygons if near < p.center.x * s <= far]
                        if faces:
                            lay(piece, faces, cell_, lambda c: c.x)
    elif part == "Top_Lights":
        shrink(o, .25)
        lay(o, list(o.data.polygons), AMBER, lambda c: c.x)
        groups["Front"].append(o)
    elif LOOK[part]:
        if len(o.data.polygons) > 700:
            shrink(o, .45)
        groups[LOOK[part]].append(o)

w = WIDE / 2
# Grille: chrome slats and a surround.
g = [f for i in range(17) for f in box((-.5 + i * .0615, -.484 + i * .0615), (-4.40, -4.36), (1.08, 1.655))]
groups["Chrome"].append(mesh("grille", g))
# The big box. The sides are cut in four so each piece shows the whole picture once.
faces, uvs = [], []
for i in range(4):
    a, b = START + i * PANEL, START + (i + 1) * PANEL
    faces += [[(w, a, FLOOR), (w, b, FLOOR), (w, b, TOP), (w, a, TOP)], [(-w, b, FLOOR), (-w, a, FLOOR), (-w, a, TOP), (-w, b, TOP)]]
    uvs += [cell("side")] * 2
faces += [[(w, END, FLOOR), (-w, END, FLOOR), (-w, END, TOP), (w, END, TOP)], [(-w, START, FLOOR), (w, START, FLOOR), (w, START, TOP), (-w, START, TOP)], [(-w, START, TOP), (w, START, TOP), (w, END, TOP), (-w, END, TOP)]]
uvs += [cell("back"), cell("front"), cell("front")]
for i in range(8):  # reflective tape along the bottom rail, with gaps
    y = START + .5 + i * 2.05
    for s in (1, -1):
        q = [(s * (w + .024), y, 1.1), (s * (w + .024), y + 1.0, 1.1), (s * (w + .024), y + 1.0, 1.155), (s * (w + .024), y, 1.155)]
        faces.append(q if s > 0 else [q[1], q[0], q[3], q[2]])
        uvs.append(cell("tape"))
faces.append([(1.15, END + .031, .56), (-1.15, END + .031, .56), (-1.15, END + .031, .64), (1.15, END + .031, .64)])
uvs.append(cell("tape"))
box_mesh = mesh("trailer", faces, uvs)
box_mesh.data.materials.append(textured("Trailer", trailer_picture()))
groups["Trailer"].append(box_mesh)
# Rails, corner posts, door bars and hinges.
pale = box((-w - .02, w + .02), (START - .01, END + .01), (TOP - .08, TOP + .015))
for s in (-1, 1):
    side = sorted((s * (w - .1), s * (w + .02)))
    pale += box(side, (START, END), (1.08, 1.27))
    for y in ((START - .02, START + .09), (END - .09, END + .02)):
        pale += box(sorted((s * (w - .1), s * (w + .026))), y, (1.09, TOP + .02))
    for x in (.33, .93):
        pale += box((s * x - .02, s * x + .02), (END + .01, END + .055), (FLOOR + .05, TOP - .1))
        pale += box((s * x - .05, s * x + .05), (END + .01, END + .06), (1.75, 1.83))
    for z in (1.45, 2.3, 3.1, 3.85):
        pale += box(sorted((s * (w - .17), s * w)), (END + .01, END + .035), (z, z + .1))
groups["Pale"].append(mesh("rails", pale))
# Underneath: rear sill, crash bar, frame, axles, landing legs, mud flaps.
dark = box((-w, w), (START + .1, END - .02), (1.0, 1.1)) + box((-w, w), (END - .1, END + .03), (.98, 1.2)) + box((-1.15, 1.15), (END - .07, END + .03), (.55, .65))
for s in (-1, 1):
    dark += box((s * .55 - .05, s * .55 + .05), (END - .07, END + .02), (.6, 1.0)) + box((s * .5 - .06, s * .5 + .06), (END - 5, END - .3), (.72, 1.0))
    dark += box((s * .8 - .07, s * .8 + .07), (START + 3.1, START + 3.24), (.32, 1.0)) + box((s * .8 - .16, s * .8 + .16), (START + 3.0, START + 3.34), (.28, .33))
    dark += box((s * .95 - .28, s * .95 + .28), (END - 1.35, END - 1.33), (.25, .98))
for y in (END - 3.3, END - 2.05):
    dark += box((-1, 1), (y - .06, y + .06), (.46, .58))
groups["Dark"].append(mesh("under", dark))
# Three round lamps on each side of the sill, three small ones on top.
def lamp(x, z, r):
    return [(x + r, END + .034, z - r), (x - r, END + .034, z - r), (x - r, END + .034, z + r), (x + r, END + .034, z + r)]
def on(box):
    return [(box[0], box[1]), (box[2], box[1]), (box[2], box[3]), (box[0], box[3])]
big = [lamp(s * x, 1.09, .062) for s in (-1, 1) for x in (.75, .92, 1.09)]
small = [lamp(x, TOP - .035, .03) for x in (-.18, 0, .18, -1.2, 1.2)]
groups["Rear"].append(mesh("lamps", big + small, [on(ROUND_RED)] * len(big) + [on(ROUND_RED)] * len(small)))
lamps = textured("Lamps", bpy.data.images.load(os.path.join(here, "exports", "Lamps.png")))
for o in groups["Rear"] + groups["Front"]:
    o.data.materials.clear()
    o.data.materials.append(lamps)

cab = textured("Cab", cab_pictures())
for o in groups["Cab"]:  # the picture is laid on from the side: left to right is nose to back, bottom to top is .3 to 3.4 m
    uv = o.data.uv_layers.active.data
    for p in o.data.polygons:
        for i in p.loop_indices:
            c = o.data.vertices[o.data.loops[i].vertex_index].co
            uv[i].uv = ((c.y + 4.5) / 5.2 if abs(p.normal.y) < .8 else .5 + c.x / 5.2, (c.z - .3) / 3.1)
    o.data.materials.clear()
    o.data.materials.append(cab)

back = -(START + LONG + -4.41) / 2  # its middle goes to y = 0
for pieces in groups.values():
    for o in pieces:
        o.data.transform(Matrix.Translation((0, back, 0)))
save("Semi", groups, ("Cab", "Trailer", "Rear", "Front"))
bpy.ops.object.select_all(action="DESELECT")
for o in result:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "Semi.glb"), use_selection=True, export_yup=True, export_animations=False, export_materials="NONE")
json.dump(info, open(os.path.join(OUT, "semi.json"), "w"), indent=1)

# Preview.
for o in list(bpy.data.objects):
    if o not in result:
        bpy.data.objects.remove(o)
bpy.data.images["Trailer"].alpha_mode = "CHANNEL_PACKED"
s = bpy.context.scene
for name, c in {"Glass": (.01, .012, .014), "Dark": (.015, .015, .016), "Pale": (.4, .4, .4), "Chrome": (.55, .56, .58)}.items():
    m = bpy.data.materials[name]
    m.use_nodes = True
    shader = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Base Color"].default_value = (*c, 1)
    if name == "Chrome":
        shader.inputs["Metallic"].default_value, shader.inputs["Roughness"].default_value = 1, .15
world = bpy.data.worlds.new("w")
s.world, world.use_nodes = world, True
next(n for n in world.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (.75, .78, .8, 1)
bpy.ops.mesh.primitive_plane_add(size=200)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
s.collection.objects.link(cam)
s.camera, s.render.engine = cam, "CYCLES"
s.cycles.samples, s.cycles.use_denoising = 12, True
s.render.resolution_x, s.render.resolution_y = 1100, 620
for name, at, look, lens in (("front", (9, -17, 5), (0, -2, 1.7), 35), ("back", (8, 17, 3), (0, 5, 1.8), 32), ("side", (26, 0, 2), (0, 0, 2), 38), ("nose", (3.5, -15, 1.9), (0, -9, 1.7), 40)):
    cam.data.lens, cam.location = lens, at
    cam.rotation_euler = (Vector(look) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    s.render.filepath = os.path.join(OUT, f"semi {name}.png")
    bpy.ops.render.render(write_still=True)
