# Run by stretch.py ("look"). First the picture of the field from above, made of the same wheat. Then views of the test stretch.
sc.render.engine = "CYCLES"
sc.cycles.device, sc.cycles.use_denoising = "CPU", True
sc.cycles.max_bounces, sc.cycles.diffuse_bounces, sc.cycles.glossy_bounces = 4, 2, 2
sc.view_settings.view_transform = "Standard"
sc.render.image_settings.file_format = "PNG"
img = lambda n, data=False: (lambda im: (setattr(im.colorspace_settings, "name", "Non-Color") if data else None, im)[1])(bpy.data.images.load(os.path.join(MAPS, n + ".png"), check_existing=True))


def mat(name, color=None, normal=None, rough=None, flat=.8, scale=None, tint=None, alpha=False, box=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    p = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Roughness"].default_value = flat
    p.inputs["Specular IOR Level"].default_value = .3
    where = None
    if scale:
        g, k = t.nodes.new("ShaderNodeTexCoord"), t.nodes.new("ShaderNodeMapping")
        k.inputs["Scale"].default_value = scale
        t.links.new(g.outputs["Object"], k.inputs[0])
        where = k.outputs[0]

    def tex(n, data):
        q = t.nodes.new("ShaderNodeTexImage")
        q.image = img(n, data)
        if where:
            t.links.new(where, q.inputs[0])
        return q
    if color:
        q = tex(color, False)
        out = q.outputs[0]
        if tint:
            x = t.nodes.new("ShaderNodeMix")
            x.data_type, x.blend_type = "RGBA", "MULTIPLY"
            x.inputs[0].default_value = 1
            x.inputs[7].default_value = (*tint, 1)
            t.links.new(out, x.inputs[6])
            out = x.outputs[2]
        t.links.new(out, p.inputs["Base Color"])
        if alpha:
            t.links.new(q.outputs[1], p.inputs["Alpha"])
    elif tint:
        p.inputs["Base Color"].default_value = (*tint, 1)
    if normal:
        k = t.nodes.new("ShaderNodeNormalMap")
        t.links.new(tex(normal, True).outputs[0], k.inputs[1])
        t.links.new(k.outputs[0], p.inputs["Normal"])
    if rough:
        t.links.new(tex(rough, True).outputs[0], p.inputs["Roughness"])
    return m


wheat = mat("wheat", "wheat", flat=.75)
for o in bpy.data.objects:
    o.data.materials.clear()
    if o.name.split("_")[0] in ("front", "back", "weeds"):
        o.data.materials.append(wheat)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
sc.camera = cam
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sc.collection.objects.link(sun)
world = bpy.data.worlds.new("w")
sc.world, world.use_nodes = world, True
back = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")

# ---- the field from above: 4 x 5 m, repeats in both directions
made = list(bpy.data.objects)
hidden = [o for o in made if o not in (cam, sun)]
for o in hidden:
    o.hide_render = True
b = []
keep = rng
rng = np.random.default_rng(77)
patch = Build()
for i in range(60 * 75):
    x, y = (i % 60 + rng.random()) / 60 * 4, (i // 60 + rng.random()) / 75 * 5
    wide, long = math.sin(x * 1.5708) * math.cos(y * 1.2566), math.sin(y * 2.5133 + x * 1.5708)
    lean = .6 + .5 * wide
    h = 1.12 + .07 * wide + .05 * long + rng.normal(0, .06)
    for ox in (-4, 0, 4):
        for oy in (-5, 0, 5):
            if -.35 < x + ox < 4.35 and -.35 < y + oy < 5.35:
                state = rng.bit_generator.state
                r0 = np.random.default_rng(i)
                rng, old = r0, rng
                stalk(patch, x + ox, y + oy, 0, h, 3, lean_to=lean)
                rng = old
rng = keep
# too many for one game mesh, but this one stays here
me = bpy.data.meshes.new("patch")
me.from_pydata(patch.v, [], patch.f)
idx = np.empty(len(me.loops), np.int32)
me.loops.foreach_get("vertex_index", idx)
me.uv_layers.new().data.foreach_set("uv", np.array(patch.uv, np.float32)[idx].ravel())
me.materials.append(wheat)
o = bpy.data.objects.new("patch", me)
sc.collection.objects.link(o)
bpy.ops.mesh.primitive_plane_add(size=20, location=(2, 2.5, .25))
floor = bpy.context.object
floor.data.materials.append(mat("floor", tint=(.16, .105, .045)))
back.inputs[0].default_value, back.inputs[1].default_value = (1, .95, .88, 1), .9
sun.data.energy, sun.data.color, sun.rotation_euler = 1.6, (1, .93, .82), (math.radians(35), 0, math.radians(20))
cam.data.type, cam.data.ortho_scale, cam.location, cam.rotation_euler = "ORTHO", 5, (2, 2.5, 20), (0, 0, 0)
sc.render.resolution_x, sc.render.resolution_y, sc.cycles.samples = 819, 1024, 10
if not (os.path.exists(os.path.join(MAPS, "crop.png")) and "again" not in args):
    p = os.path.join(OUT, "crop_raw.png")
    sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(p)
    a = np.empty(im.size[0] * im.size[1] * 4, np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(im.size[1], im.size[0], 4)[..., :3]
    xs = np.clip((np.arange(1024) + .5) / 1024 * 819 - .5, 0, 818)
    i0 = xs.astype(int)
    i1, fx = np.minimum(i0 + 1, 818), (xs - i0)[None, :, None]
    a = a[:, i0] * (1 - fx) + a[:, i1] * fx
    print("CROP average", (a.mean((0, 1)) * 255).round())
    picture("crop", np.clip(a * 1.25, 0, 1))
if not (os.path.exists(os.path.join(MAPS, "wall.png")) and "again" not in args):  # the same wheat from the side, 4 x 1.15 m
    floor.location.z = 0
    bpy.ops.mesh.primitive_plane_add(size=12, location=(2, 5.6, 0), rotation=(math.pi / 2, 0, 0))  # no sky between the stems
    behind = bpy.context.object
    behind.data.materials.append(floor.data.materials[0])
    cam.data.ortho_scale, cam.location, cam.rotation_euler = 4, (2, -3, .575), (math.pi / 2, 0, 0)
    sc.render.resolution_x, sc.render.resolution_y, sc.cycles.samples = 1024, 294, 12
    p = os.path.join(OUT, "wall_raw.png")
    sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(p)
    a = np.empty(im.size[0] * im.size[1] * 4, np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(294, 1024, 4)[..., :3]
    a = a[np.clip(((np.arange(256) + .5) / 256 * 294).astype(int), 0, 293)]
    bpy.data.objects.remove(behind)
    picture("wall", np.clip(a * np.linspace(.60, 1.15, 256)[:, None, None], 0, 1))
bpy.data.objects.remove(o)
bpy.data.objects.remove(floor)
for q in hidden:
    q.hide_render = False

# ---- the whole stretch, put together like in the game
crop, wall = mat("crop", "crop", flat=.85), mat("wall", "wall", flat=.9)
stone = mat("stone", tint=(.17, .155, .14), flat=.85)
wood = mat("wood", tint=(.075, .055, .042), flat=.9)
for q in hidden:
    kind, *rest = q.name.split("_")
    if kind == "crop":
        q.data.materials.append(crop)
    elif kind == "wall":
        q.data.materials.append(wall)
    elif kind == "stones":
        q.data.materials.append(stone)
    elif kind == "post":
        q.data.materials.append(wood)
    elif kind == "edge":
        q.data.materials.append(mat(q.name, f"{q.name}_color", f"{q.name}_normal", f"{q.name}_rough"))
pieces = [bpy.data.objects[f"front_{k}"] for k in range(6)]
posts = [bpy.data.objects[f"post_{k}"] for k in range(3)]
for side in (1, -1):
    order = [(i * 5 + (2 if side < 0 else 0) + i // 6) % 6 for i in range(12)]
    for i, k in enumerate(order):
        c = bpy.data.objects.new("f", pieces[k].data)
        c.location, c.rotation_euler = (side * (PAVED + FRONT), 1.25 + 2.5 * i, 0), (0, 0, 0 if side > 0 else math.pi)
        sc.collection.objects.link(c)
    for i in range(5):
        c = bpy.data.objects.new("p", posts[i % 3].data)
        d, y = 1.3, 3 + 6 * i
        c.location, c.rotation_euler = (side * (PAVED + d), y, float(ground(d, y, side))), (0, 0, i * 1.7)
        sc.collection.objects.link(c)
        if i < 4:
            for z in (.72, 1.12):
                bpy.ops.mesh.primitive_cylinder_add(radius=.004, depth=6, vertices=5, location=(side * (PAVED + d), y + 3, z - .1), rotation=(math.pi / 2, 0, 0))
                bpy.context.object.data.materials.append(wood)
for q in pieces + posts:
    q.hide_render = True


def sheet(x0, x1, z, m, y0=0.0, y1=LONG, turn=False):
    me = bpy.data.meshes.new("s")
    me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)])
    me.uv_layers.new().data.foreach_set("uv", (0, 0, 1, 0, 1, 1, 0, 1))
    me.materials.append(m)
    o = bpy.data.objects.new("s", me)
    sc.collection.objects.link(o)


road = tuple(float(lin(np.float64(c / 255))) for c in (102, 101, 104))
sheet(-5.96, 5.96, 0, mat("road", "wheat_asphalt0_color", "wheat_asphalt0_normal", "wheat_asphalt0_rough", scale=(1 / 3, 1 / 3, 1), tint=road))
sheet(-6.3, 6.3, .003, mat("wear", "wear", alpha=True, flat=.7))
for x, c in ((3.7, (195, 192, 180)), (-3.7, (195, 192, 180)), (-.14, (211, 155, 44))):
    m = mat("paint", "paint", alpha=True, flat=.55, tint=tuple(float(lin(np.float64(q / 255))) for q in c))
    for part in (0, 15):
        sheet(x - .085, x + .085, .006, m, part, part + 15)
for i in range(3):
    m = mat("dash", "paint", alpha=True, flat=.55, tint=tuple(float(lin(np.float64(q / 255))) for q in (211, 155, 44)))
    sheet(.14 - .085, .14 + .085, .006, m, 2 + 12 * i, 5 + 12 * i)
for side in (1, -1):  # dark dirt under the wheat, and something behind the test so it doesn't float
    sheet(side * 8.5, side * 47, -.09, mat("d", tint=(.045, .032, .022)))

# the new sky, from its six pictures: here simply the panorama
sun.data.energy, sun.data.color, sun.data.angle = 3.4, (1, .60, .32), math.radians(1.2)
sun.rotation_euler = Vector((math.sin(math.radians(-17)) * math.cos(math.radians(6.5)), math.cos(math.radians(-17)) * math.cos(math.radians(6.5)), math.sin(math.radians(6.5)))).to_track_quat("Z", "Y").to_euler()
t = world.node_tree
env = t.nodes.new("ShaderNodeTexEnvironment")
env.image = bpy.data.images.load(os.path.join(OUT, "pano.png"))
co, mp = t.nodes.new("ShaderNodeTexCoord"), t.nodes.new("ShaderNodeMapping")
mp.inputs["Rotation"].default_value = (0, 0, math.radians(-90))
t.links.new(co.outputs["Generated"], mp.inputs[0])
t.links.new(mp.outputs[0], env.inputs[0])
t.links.new(env.outputs[0], back.inputs[0])
back.inputs[1].default_value = 1.15
cam.data.type, cam.data.sensor_fit = "PERSP", "VERTICAL"
sc.cycles.samples = 20


def shot(name, at, to, fov, w=800, h=500):
    if "only" in args and name not in args:
        return
    cam.location = at
    cam.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    cam.data.angle = math.radians(fov)
    cam.data.clip_start = .02
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)


shot("seat", (4.6, .6, 1.25), (4.6, 5.6, .05), 90)
shot("side", (5.4, 13, 1.25), (9, 15.2, .75), 60)
shot("ground", (5.3, 14.2, .75), (6.9, 18.0, -.1), 60)
shot("heads", (6.9, 9.0, 1.15), (8.6, 10.6, 1.0), 45)
