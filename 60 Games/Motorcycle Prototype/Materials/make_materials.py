"""Superbike.blend -> cockpit texture maps, re-unwrapped cockpit GLB and before/after renders.
Run: blender -b <copy of Superbike.blend> -P make_materials.py -- <this folder> [samples]
Set A needs no mesh upload (repeating maps on the UVs in the game).
Set B is one shared atlas and needs CockpitAtlas.glb uploaded, because shadows in corners need their own UVs.
Source space: metres, Z up, front is -Y, rider's right is -X."""
import bpy, math, os, sys, random
import numpy as np
from mathutils import Vector as V, Matrix
from bpy_extras import mesh_utils

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT, SAMPLES = ARGS[0], int(ARGS[1]) if len(ARGS) > 1 else 32
BIKE = os.path.join(OUT, "..", "Bike")
SIZE, BIG, STRIP = 1024, 2048, .03  # the bottom 3% of the atlas holds plain swatches for faces nobody sees
AO_STRENGTH, AO_REACH = .6, .03
scene = bpy.context.scene

# The export replaces the 12-sided gas cap ring. Use the same function so the pieces match the game.
source = open(os.path.join(BIKE, "export_roblox.py")).read()
exec("import bmesh\n" + source[source.index("def round_gas_cap"):source.index("round_gas_cap()\nparts")])
round_gas_cap()

# Part colours read from Studio 2026-12-23 (sRGB)
LIVE = {"paint": (.1176, .1176, .1255), "satin": (.2118, .2118, .2275), "plastic": (.1843, .1843, .1961), "rubber": (.149, .149, .1569),
        "alloy": (.3843, .3882, .4078), "chrome": (.6902, .698, .7216), "steel": (.5176, .5216, .5412), "gold": (.6902, .502, .2118),
        "gunmetal": (.2431, .2431, .2588), "screen": (.1098, .1255, .1412), "leather": (.1647, .1608, .1608), "tire": (.1647, .1647, .1686)}
NEW = {**LIVE, "chrome": (.58, .588, .612), "satin": (.165, .165, .176)}
# atlas: roughness, broad variation, metal, streak stretch, bump height in metres, bump scale
SPEC = {"paint": (.58, .07, 0, (6, 6, 6), 0, 1), "plastic": (.74, .07, 0, (14, 14, 14), .00006, 500), "rubber": (.82, .06, 0, (20, 20, 20), .0001, 380),
        "satin": (.60, .07, 0, (12, 12, 12), 0, 1), "alloy": (.40, .06, 1, (40, 700, 700), .000015, 1), "chrome": (.17, .04, 1, (50, 50, 700), .000006, 1),
        "steel": (.35, .07, 1, (40, 700, 700), .000015, 1), "gold": (.32, .06, 1, (60, 60, 600), .00001, 1)}
ATLAS = ["body__paint_1", "body__paint_2", "body__plastic_1", "body__plastic_2", "body__satin_1", "bars__plastic_1", "bars__rubber_1",
         "bars__satin_1", "bars__alloy_1", "bars__chrome_1", "bars__steel_1", "bars__gold_1"]
kind = lambda o: o.name.split("__")[1].rsplit("_", 1)[0]
lin = lambda c: tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
objs = {n: bpy.data.objects[n] for n in ATLAS}
glass = bpy.data.objects["body__screen_1"]
for o in objs.values():  # Blender only exports tangents, which normal maps need, for triangles
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()


def save(name, a, srgb=False):
    """a: rows from the bottom up, 0-1, grey or RGB or RGBA, already in file values."""
    a = np.atleast_3d(np.clip(a, 0, 1)).astype(np.float32)
    h, w, c = a.shape
    rgba = np.ones((h, w, 4), np.float32)
    rgba[..., :3] = a[..., :3]
    if c == 4:
        rgba[..., 3] = a[..., 3]
    img = bpy.data.images.new(name, w, h, alpha=c == 4)
    img.colorspace_settings.name = "sRGB" if srgb else "Non-Color"
    img.alpha_mode = "CHANNEL_PACKED" if c == 4 else "NONE"
    img.pixels.foreach_set(rgba.ravel())
    img.filepath_raw, img.file_format = os.path.join(OUT, name + ".png"), "PNG"
    img.save()
    return img


# ---------- set A: repeating maps and glass ----------
rng = np.random.default_rng(11)


def noise(n, low, high, sx=1, sy=1):
    """Seamless noise with features between 1/high and 1/low of the picture."""
    f = np.fft.fftfreq(n) * n
    d = np.hypot(f[None] * sx, f[:, None] * sy)
    h = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * ((d >= low) & (d <= high)) / np.maximum(d, 1) ** .5).real
    return h / h.std()


# The tile is only 3 to 5 cm wide, so no big shapes in these or the repeat shows.
a_maps = {"paint": save("A_Paint_Roughness", .57 + .022 * noise(512, 5, 60)),
          "metal": save("A_Metal_Roughness", .37 + .035 * noise(512, 5, 120, 1, 9)),
          "chrome": save("A_Chrome_Roughness", .165 + .018 * noise(512, 4, 60))}

n = 512
v, u = np.mgrid[0:n, 0:n] / (n - 1)
x = np.sin(math.pi * (u - .5))  # across the glass in real width, -1 to 1
soft = noise(n, 1, 5)
away = smooth(.42, .72, np.hypot(x, (v - .6) * .8))  # 0 in the part the rider looks through
wipe = np.zeros((n, n))
for cx, cy, r in ((-1.5, -.2, 1.05), (1.6, -.1, 1.15), (-1.3, .1, 1.2)):  # arcs left by a cloth
    d = np.hypot(x - cx, v - cy) - r
    wipe += np.exp(-(d / .10) ** 2) * (.5 + .5 * np.sin(d * 260 + soft))
scratch = np.zeros((n, n))
for _ in range(16):
    x0, y0, a, long = .85 * rng.uniform(-1, 1), rng.uniform(.1, .95), rng.uniform(-.7, .7) + math.pi / 2 * rng.integers(0, 2), rng.uniform(.03, .11)
    dx, dy = (x - x0) / 2, v - y0
    along, across = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a) + 1.5 * (dx ** 2 + dy ** 2)
    scratch = np.maximum(scratch, np.exp(-(across * n / .7) ** 2) * smooth(long, long * .4, np.hypot(dx, dy)) * rng.uniform(.4, 1))
dust = sum(np.exp(-(((x - a) / 2) ** 2 + (v - b) ** 2) * (n / 1.6) ** 2) for a, b in ((-.78, .55), (.7, .36), (.83, .66)))
marks = np.clip(.010 * wipe * away + .10 * scratch * away + .16 * dust, 0, .2)
tint = .26 + .20 * smooth(.40, .98, np.abs(x)) + .10 * smooth(.16, 0, v)
alpha = tint + marks * (1 - tint)
light = (marks * (1 - tint) / alpha)[..., None]
glass_color = save("Windscreen_Color", np.dstack((np.array(LIVE["screen"]) * (1 - light) + np.array((.62, .65, .68)) * light, alpha)), True)
glass_rough = save("Windscreen_Roughness", .10 + .02 * soft * away + .05 * np.clip(wipe, 0, 1.5) * away + .25 * np.clip(scratch * away + dust, 0, 1))

gv, gu = np.mgrid[0:296, 0:512] / np.array([295, 511])[:, None, None]
sweep = gv + .28 * gu  # soft sky band, strongest top right, gone before it reaches the big numbers' middle
haze = .055 * smooth(.72, 1.22, sweep) + .025 * smooth(.93, .97, sweep) * smooth(1.09, 1.03, sweep) + .012
dash_glass = save("Dash_Glass", np.dstack((np.full_like(gu, .78), np.full_like(gu, .83), np.full_like(gu, .88), haze)), True)

# ---------- set B: unwrap ----------
glass_uv = glass.data.uv_layers.new(name="Atlas")
assert len(glass.data.vertices) == 17 * 33
for loop in glass.data.loops:
    i, j = divmod(loop.vertex_index, 33)
    glass_uv.data[loop.index].uv = (1 - j / 32, i / 16)  # u runs left to right as the rider sees it
assert glass.data.vertices[8 * 33].co.x < glass.data.vertices[8 * 33 + 32].co.x

glass.hide_viewport = True
bpy.context.view_layer.update()
graph = bpy.context.evaluated_depsgraph_get()
seen = {n: set() for n in ATLAS}
for eye, pitch in (((0, -.03, 1.27), 19), ((.22, -.03, 1.22), 25), ((-.22, -.03, 1.22), 25), ((0, -.13, 1.17), 19), ((0, .02, 1.27), 45)):
    p, t = math.radians(pitch), math.tan(math.radians(44))
    f, r = V((0, -math.cos(p), -math.sin(p))), V((-1, 0, 0))
    up = r.cross(f)
    for py in range(360):
        for px in range(640):
            hit = scene.ray_cast(graph, V(eye), (f + r * ((px / 320 - 1) * t * 16 / 9) + up * ((1 - py / 180) * t)).normalized())
            if hit[0] and hit[4].name in seen:
                seen[hit[4].name].add(hit[3])
glass.hide_viewport = False

for o in objs.values():
    o.data.uv_layers.active = o.data.uv_layers.new(name="Atlas")


def select(obs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]


select(list(objs.values()))
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.reveal()
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0, scale_to_bounds=False)
bpy.ops.object.mode_set(mode="OBJECT")
kinds, hidden = list(SPEC), {}
for name, o in objs.items():
    me = o.data
    uv, hidden[name] = me.uv_layers["Atlas"].data, []
    flags = [False] * len(me.polygons)
    near = lambda island: min((V((0, -.03, 1.27)) - me.polygons[f].center).length for f in island)
    for island in mesh_utils.mesh_linked_uv_islands(me):
        loops = [l for f in island for l in me.polygons[f].loop_indices]
        area = sum(me.polygons[f].area for f in island)
        pts = [uv[l].uv.copy() for l in loops]
        flat = sum(abs((uv[ls[k]].uv - uv[ls[0]].uv).cross(uv[ls[k + 1]].uv - uv[ls[0]].uv)) / 2
                   for f in island for ls in [me.polygons[f].loop_indices] for k in range(1, len(ls) - 1))
        if not seen[name].isdisjoint(island) and area * min(1, .42 / near(island)) ** 2 > 4e-6:  # smaller than about 2 x 2 mm gets a plain swatch
            scale = math.sqrt(area / max(flat, 1e-12)) * min(1, .42 / near(island))
            for l, p in zip(loops, pts):
                uv[l].uv = p * scale
            for f in island:
                flags[f] = True
        else:
            hidden[name].append(loops)
    me.polygons.foreach_set("select", flags)
    print("UNWRAP", name, "seen faces", sum(flags), "of", len(flags))
scene.tool_settings.use_uv_select_sync = False
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION", margin=.0015)
bpy.ops.object.mode_set(mode="OBJECT")
for name, o in objs.items():
    uv, done = o.data.uv_layers["Atlas"].data, set()
    k = kinds.index(kind(o))
    for loops in hidden[name]:
        pts = np.array([uv[l].uv for l in loops])
        lo, span = pts.min(0), max(np.ptp(pts, axis=0).max(), 1e-9)
        for l, p in zip(loops, (pts - lo) / span):
            uv[l].uv = ((k * 28 + 8 + p[0] * 12) / SIZE, (8 + p[1] * 12) / SIZE)
        done.update(loops)
    for l in range(len(uv)):
        if l not in done:
            uv[l].uv.y = STRIP + (1 - STRIP) * uv[l].uv.y
            assert -.001 <= uv[l].uv.x <= 1.001 and uv[l].uv.y <= 1.001, (name, uv[l].uv[:])


# ---------- set B: bake ----------
def nodes_of(m):
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    out = t.nodes.new("ShaderNodeOutputMaterial")
    return t.nodes, t.links, out


def bake_material(what):
    rough, spread, metal, stretch, height, fine = SPEC[what]
    m = bpy.data.materials.new("bake_" + what)
    N, L, out = nodes_of(m)
    bsdf, pos, scale = N.new("ShaderNodeBsdfPrincipled"), N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeVectorMath")
    scale.operation, scale.inputs[1].default_value = "MULTIPLY", stretch
    big, broad = N.new("ShaderNodeTexNoise"), N.new("ShaderNodeTexNoise")
    big.inputs["Scale"].default_value, broad.inputs["Scale"].default_value = 1, 9
    big.inputs["Detail"].default_value = 3
    mix, value = N.new("ShaderNodeMath"), N.new("ShaderNodeMapRange")
    L.new(pos.outputs["Position"], scale.inputs[0])
    L.new(scale.outputs[0], big.inputs["Vector"])
    L.new(pos.outputs["Position"], broad.inputs["Vector"])
    mix.operation = "ADD"
    L.new(big.outputs[0], mix.inputs[0])
    L.new(broad.outputs[0], mix.inputs[1])
    L.new(mix.outputs[0], value.inputs["Value"])
    value.inputs["From Min"].default_value, value.inputs["From Max"].default_value = .7, 1.3
    value.inputs["To Min"].default_value, value.inputs["To Max"].default_value = rough - spread, rough + spread
    L.new(value.outputs[0], bsdf.inputs["Roughness"])
    bevel = N.new("ShaderNodeBevel")
    bevel.samples, bevel.inputs["Radius"].default_value = 8, .0006
    normal = bevel.outputs[0]
    if height:
        bump, tiny = N.new("ShaderNodeBump"), N.new("ShaderNodeTexNoise")
        tiny.inputs["Scale"].default_value = fine
        L.new(pos.outputs["Position"] if fine > 1 else scale.outputs[0], tiny.inputs["Vector"])
        bump.inputs["Distance"].default_value = height
        L.new(tiny.outputs[0], bump.inputs["Height"])
        L.new(normal, bump.inputs["Normal"])
        normal = bump.outputs[0]
    L.new(normal, bsdf.inputs["Normal"])
    glow = N.new("ShaderNodeEmission")
    glow.inputs["Color"].default_value = (metal, metal, metal, 1)
    target = N.new("ShaderNodeTexImage")
    N.active = target
    return m, target, bsdf, glow, out, L


scene.render.engine = "CYCLES"
scene.cycles.samples, scene.cycles.use_denoising = 48, False
if scene.world is None:
    scene.world = bpy.data.worlds.new("World")
scene.world.light_settings.distance = AO_REACH
scene.render.bake.margin, scene.render.bake.use_clear = 0, False
baker = {k: bake_material(k) for k in SPEC}
for o in objs.values():
    o.data.materials.clear()
    o.data.materials.append(baker[kind(o)][0])


def bake(pass_name, how, samples):
    scene.cycles.samples = samples
    img = bpy.data.images.new("bake_" + pass_name, BIG, BIG, alpha=True, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    img.generated_color = (0, 0, 0, 0)
    for m, target, bsdf, glow, out, L in baker.values():
        target.image = img
        L.new((glow if how == "EMIT" else bsdf).outputs[0], out.inputs["Surface"])
    for name, o in objs.items():
        # Bars turn on their own, so body and bars must not shade each other. The strap moves too.
        for other in scene.objects:
            if other.type == "MESH":
                other.hide_render = other.name.split("__")[0] != name.split("__")[0] or other.name.startswith(("body__screen", "tag"))
        select([o])
        o.data.uv_layers.active = o.data.uv_layers["Atlas"]
        bpy.ops.object.bake(type=how)
    a = np.empty(BIG * BIG * 4, np.float32)
    img.pixels.foreach_get(a)
    a = a.reshape(BIG, BIG, 4)
    mask = (a[..., 3] > 0).astype(np.float32)
    half = lambda z: z.reshape(SIZE, 2, SIZE, 2, -1).sum((1, 3))
    total, weight = half(a[..., :3] * mask[..., None]), half(mask)
    full = weight[..., 0] > 0
    print("BAKE", pass_name, "covers %.0f%%" % (full.mean() * 100))
    a = np.where(full[..., None], total / np.maximum(weight, 1), 0)
    for _ in range(10):  # grow the edges so filtering never pulls in empty pixels
        s, w = np.zeros_like(a), np.zeros((SIZE, SIZE))
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            s += np.roll(a * full[..., None], (dy, dx), (0, 1))
            w += np.roll(full, (dy, dx), (0, 1))
        new = ~full & (w > 0)
        a[new] = (s / np.maximum(w, 1)[..., None])[new]
        full = full | new
    return a, full


def swatches(a, values, empty, full):
    a[~full] = empty
    for k, what in enumerate(kinds):
        a[:28, k * 28:k * 28 + 28] = values(SPEC[what])
    return a


rough, full = bake("rough", "ROUGHNESS", 4)
atlas_rough = save("Cockpit_Roughness", swatches(rough, lambda s: s[0], .7, full)[..., 0])
metal, full = bake("metal", "EMIT", 1)
atlas_metal = save("Cockpit_Metalness", swatches(metal, lambda s: s[2], 0, full)[..., 0])
normal, full = bake("normal", "NORMAL", 32)
xy = normal[..., :2] * 2 - 1  # keep edges soft: no dents steeper than about 27 degrees
xy *= np.minimum(1, .45 / np.maximum(np.hypot(xy[..., 0], xy[..., 1]), 1e-6))[..., None]
normal = np.dstack((xy, np.sqrt(1 - (xy ** 2).sum(2)))) * .5 + .5
atlas_normal = save("Cockpit_Normal", swatches(normal, lambda s: (.5, .5, 1), (.5, .5, 1), full))
shade, full = bake("shade", "AO", 32)
dark = AO_STRENGTH * (1 - swatches(shade, lambda s: 1, 1, full)[..., 0])
atlas_shade = save("Cockpit_Shadow", np.dstack((np.zeros((SIZE, SIZE, 3)), dark)), True)
print("SHADOW mean", dark.mean(), "max", dark.max())
for o in scene.objects:
    o.hide_render = False


# ---------- looks for the renders ----------
def look(name, color, rough, metal, normal=None, shade=None, uvmap="UVMap", strength=1):
    m = bpy.data.materials.new(name)
    N, L, out = nodes_of(m)
    b, uv = N.new("ShaderNodeBsdfPrincipled"), N.new("ShaderNodeUVMap")
    uv.uv_map = uvmap
    L.new(b.outputs[0], out.inputs[0])

    def tex(img, channel=None):
        t = N.new("ShaderNodeTexImage")
        t.image = img
        L.new(uv.outputs[0], t.inputs[0])
        if channel is None:
            return t
        s = N.new("ShaderNodeSeparateColor")
        L.new(t.outputs[0], s.inputs[0])
        return s.outputs[channel]
    b.inputs["Base Color"].default_value = lin(color)
    for slot, what in (("Roughness", rough), ("Metallic", metal)):
        if isinstance(what, (int, float)):
            b.inputs[slot].default_value = what
        else:
            L.new(tex(*what), b.inputs[slot])
    if normal:
        nm = N.new("ShaderNodeNormalMap")
        nm.uv_map, nm.inputs["Strength"].default_value = uvmap, strength
        L.new(tex(normal).outputs[0], nm.inputs["Color"])
        L.new(nm.outputs[0], b.inputs["Normal"])
    if shade:
        mix, t = N.new("ShaderNodeMix"), tex(shade)
        mix.data_type = "RGBA"
        inputs = [s for s in mix.inputs if s.type == "RGBA"]
        inputs[0].default_value, inputs[1].default_value = lin(color), (0, 0, 0, 1)
        L.new(t.outputs["Alpha"], mix.inputs[0])
        L.new(next(s for s in mix.outputs if s.type == "RGBA"), b.inputs["Base Color"])
    return m


GRAIN, BRUSHED = bpy.data.images["n_grain"], bpy.data.images["n_brushed"]
WEAK = {"plastic": .4, "rubber": .8, "satin": .15, "alloy": .3, "gunmetal": .25, "steel": .25, "leather": .9, "tire": .5}
old, set_a, set_b = {}, {}, {}
for what in ("paint", "satin", "plastic", "rubber", "alloy", "chrome", "steel", "gold", "gunmetal", "leather", "tire"):
    orm = bpy.data.images["orm_" + what]
    bump = None if what in ("paint", "chrome", "gold") else BRUSHED if what == "steel" else GRAIN
    old[what] = look("old_" + what, LIVE[what], (orm, 1), (orm, 2), bump, strength=WEAK.get(what, 1))
    better = {"paint": "paint", "satin": "paint", "alloy": "metal", "steel": "metal", "gold": "metal", "chrome": "chrome"}.get(what)
    shiny = 1 if better in ("metal", "chrome") else 0 if better else (orm, 2)
    set_a[what] = look("a_" + what, NEW[what], (a_maps[better], 1) if better else (orm, 1), shiny, bump, strength=WEAK.get(what, 1))
    if what in SPEC:
        set_b[what] = look("b_" + what, NEW[what], (atlas_rough, 1), (atlas_metal, 1), atlas_normal, atlas_shade, "Atlas")


def glass_look(new):
    m = look("glass_" + str(new), LIVE["screen"], (glass_rough, 1) if new else .25, 0, uvmap="Atlas")
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    if new:
        t = m.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = glass_color
        m.node_tree.links.new(next(x for x in m.node_tree.nodes if x.type == "UVMAP").outputs[0], t.inputs[0])
        m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"])
        m.node_tree.links.new(t.outputs[1], b.inputs["Alpha"])
    else:
        b.inputs["Alpha"].default_value = .30
    return m


def dash_look(new):
    m = bpy.data.materials.new("dash_" + str(new))
    N, L, out = nodes_of(m)
    e, t = N.new("ShaderNodeEmission"), N.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(os.path.join(BIKE, "Dash Screen.png"), check_existing=True)
    L.new(e.outputs[0], out.inputs[0])
    L.new(t.outputs[0], e.inputs[0])
    if new:
        g, mix = N.new("ShaderNodeTexImage"), N.new("ShaderNodeMix")
        g.image, mix.data_type = dash_glass, "RGBA"
        sockets = [s for s in mix.inputs if s.type == "RGBA"]
        L.new(g.outputs[1], mix.inputs[0])
        L.new(t.outputs[0], sockets[0])
        L.new(g.outputs[0], sockets[1])
        L.new(next(s for s in mix.outputs if s.type == "RGBA"), e.inputs[0])
    return m


bpy.data.objects["body__dash_1"].visible_glossy = False  # Roblox only reflects the sky, so the lit dash must not mirror in the glass here
GLASS, DASH = {k: glass_look(k) for k in (False, True)}, {k: dash_look(k) for k in (False, True)}


def dress(which):
    for o in scene.objects:
        if o.type != "MESH" or "__" not in o.name:
            continue
        what = kind(o)
        if what == "screen":
            m = GLASS[which == "B"]
        elif what == "dash":
            m = DASH[which != "before"]
        elif which == "B" and o.name in objs:
            m = set_b[what]
        else:
            m = (old if which == "before" else set_a).get(what)
        if m:
            o.data.materials.clear()
            o.data.materials.append(m)


# Overcast sky, grey road. A real overcast sky is three times brighter overhead than at the horizon (CIE overcast sky).
scene.world.use_nodes = True
W = scene.world.node_tree
W.nodes.clear()
co, sep, ramp, cloud, mul, bg, out = (W.nodes.new(t) for t in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeValToRGB", "ShaderNodeTexNoise", "ShaderNodeMix", "ShaderNodeBackground", "ShaderNodeOutputWorld"))
W.links.new(co.outputs["Generated"], sep.inputs[0])
W.links.new(sep.outputs["Z"], ramp.inputs[0])
ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0, (.42, .45, .49, 1)
ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 1, (1, 1, 1, 1)
cloud.inputs["Scale"].default_value, cloud.inputs["Detail"].default_value = 2.2, 6
W.links.new(co.outputs["Generated"], cloud.inputs["Vector"])
mul.data_type, mul.blend_type = "RGBA", "OVERLAY"
mul.inputs[0].default_value = .6
s = [i for i in mul.inputs if i.type == "RGBA"]
W.links.new(ramp.outputs[0], s[0])
W.links.new(cloud.outputs[0], s[1])
W.links.new(next(o for o in mul.outputs if o.type == "RGBA"), bg.inputs[0])
bg.inputs[1].default_value = 1.3
W.links.new(bg.outputs[0], out.inputs[0])
road = bpy.data.meshes.new("road")
road.from_pydata([(-400, -400, 0), (400, -400, 0), (400, 400, 0), (-400, 400, 0)], [], [(0, 1, 2, 3)])
road.materials.append(look("road", (.27, .275, .285), .85, 0))
scene.collection.objects.link(bpy.data.objects.new("road", road))

cam = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
scene.collection.objects.link(cam)
scene.camera, cam.data.sensor_fit, cam.data.clip_start = cam, "VERTICAL", .01
scene.view_settings.view_transform = "Standard"
scene.cycles.samples, scene.cycles.use_denoising = SAMPLES, True
scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = 1280, 720, 100
scene.render.image_settings.file_format, scene.render.image_settings.quality = "JPEG", 92
VIEWS = {"eye": ((0, -.03, 1.27), 19, 72), "close": ((0, -.03, 1.27), 40, 38), "lean": ((.18, .03, 1.24), 30, 72)}
for which, label in (("before", "1 before"), ("A", "2 no mesh upload"), ("B", "3 cockpit atlas")):
    dress(which)
    for view, (at, pitch, fov) in VIEWS.items():
        cam.location, cam.data.angle = at, math.radians(fov)
        cam.rotation_euler = (math.radians(90 - pitch), 0, math.pi)
        scene.render.filepath = os.path.join(OUT, "Renders", f"{view} {label}.jpg")
        bpy.ops.render.render(write_still=True)

# ---------- the pieces, only their UVs changed ----------
pieces = list(objs.values()) + [glass]
for o in pieces:
    o.data.materials.clear()
    for layer in [l for l in o.data.uv_layers if l.name != "Atlas"]:
        o.data.uv_layers.remove(layer)
    assert len(o.data.uv_layers) == 1 and o.data.uv_layers[0].name == "Atlas"
    o.data.transform(Matrix.Rotation(math.pi, 4, "Z"))  # same turn as export_roblox.py
    o.data.name = o.name
select(pieces)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "CockpitAtlas.glb"), use_selection=True, export_animations=False, export_yup=True, export_tangents=True)
print("DONE")
