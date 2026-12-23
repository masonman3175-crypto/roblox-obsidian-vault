# Builds the road textures and the preview.
#   blender -b -P build.py            (add "-- nopreview" to skip the render)
# Run from anywhere. Reads source/, writes maps/ and preview.jpg next to this file.
import bpy, numpy as np, os, sys, math

HERE = os.path.dirname(os.path.abspath(__file__))
SRC, OUT = os.path.join(HERE, "source"), os.path.join(HERE, "maps")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)

TILE = 2.0  # m, one asphalt tile (the real size of the scan)
ROAD_W, ROAD_L = 16.0, 80.0  # m, one overlay tile
MACRO = 112.0  # m, one large-variation tile
SOLID_W, SOLID_L = 0.18, 5.6  # m, texture canvas, paint is 0.15 wide
DASH_W, DASH_L = 0.15, 4.0  # m, texture canvas, paint is 0.12 wide


def load(name, data=False):
    img = bpy.data.images.load(os.path.join(SRC, name))
    if data:
        img.colorspace_settings.name = "Non-Color"
    w, h = img.size
    return np.array(img.pixels[:], np.float32).reshape(h, w, 4)


def save(name, a):
    h, w = a.shape[:2]
    if a.ndim == 2:
        a = np.dstack([a, a, a])
    if a.shape[2] == 3:
        a = np.dstack([a, np.ones((h, w))])
    img = bpy.data.images.new(name, w, h, alpha=True)
    img.pixels.foreach_set(np.clip(a, 0, 1).astype(np.float32).ravel())
    img.filepath_raw, img.file_format = os.path.join(OUT, name + ".png"), "PNG"
    img.save()


def noise(h, w, size_h, size_w, scale):
    """Seamless noise, mean 0, spread 1. size in meters, scale = feature size in meters."""
    fy = np.fft.fftfreq(h, size_h / h)[:, None]
    fx = np.fft.fftfreq(w, size_w / w)[None, :]
    f = np.fft.fft2(rng.standard_normal((h, w))) * np.exp(-((fx**2 + fy**2) * scale**2))
    f[0, 0] = 0
    n = np.fft.ifft2(f).real
    return n / n.std()


def smooth(lo, hi, x):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


# ---------- asphalt ----------
diff = load("asphalt_track_diff_1k.jpg")[..., :3]
lum = diff @ np.array([0.2126, 0.7152, 0.0722])
# Take out anything bigger than ~25 cm, so no blotch gives the repeat away.
fy = np.fft.fftfreq(1024, TILE / 1024)[:, None]
fx = np.fft.fftfreq(1024, TILE / 1024)[None, :]
low = np.fft.ifft2(np.fft.fft2(lum) * np.exp(-((fx**2 + fy**2) * 0.25**2))).real
detail = lum - low
detail *= (13 / 255) / detail.std()  # stone contrast
grey = 74 / 255 + detail
color = grey[..., None] * np.array([0.98, 1.0, 1.035])
save("asphalt_color", color)
save("asphalt_normal", load("asphalt_track_nor_gl_1k.png", True)[..., :3])
rough = load("asphalt_track_rough_1k.png", True)[..., 0]
save("asphalt_rough", np.clip((rough - rough.mean()) + 0.86, 0.6, 1))

# ---------- road overlay: tire paths, patches, tar seams ----------
N = 1024
x = (np.arange(N) + 0.5) / N * ROAD_W - ROAD_W / 2
y = (np.arange(N) + 0.5) / N * ROAD_L
X, Y = np.meshgrid(x, y)
rgb, alpha = np.zeros((N, N, 3)), np.zeros((N, N))


def paint(mask, value):
    """Put a grey layer over the overlay."""
    global rgb, alpha
    out = mask + alpha * (1 - mask)
    top = np.array(value) / 255
    rgb = (top * mask[..., None] + rgb * (alpha * (1 - mask))[..., None]) / np.maximum(out, 1e-6)[..., None]
    alpha = out


def along(dy):
    return (dy + ROAD_L / 2) % ROAD_L - ROAD_L / 2  # shortest way round the repeat


speck = noise(N, N, ROAD_L, ROAD_W, 0.12)
blotch = noise(N, N, ROAD_L, ROAD_W, 1.5)
# tire paths: two per lane, a little darker and uneven
paths = 0
for lane in (-5.25, -1.75, 1.75, 5.25):
    for side in (-0.85, 0.85):
        paths = paths + np.exp(-(((X - lane - side) / 0.27) ** 2))
paint(np.clip(paths * (0.17 + 0.05 * blotch + 0.025 * speck), 0, 0.35), (22, 22, 24))
# faint oil line down each lane middle
for lane in (-5.25, -1.75, 1.75, 5.25):
    paint(np.exp(-(((X - lane) / 0.16) ** 2)) * np.clip(0.07 + 0.07 * blotch, 0, 0.2), (18, 17, 16))

wob_x = noise(N, N, ROAD_L, ROAD_W, 0.5) * 0.035 + noise(N, N, ROAD_L, ROAD_W, 0.12) * 0.012
# patches: center x, center y, width, length, grey
for cx, cy, w, l, g in ((1.75, 11, 2.6, 4.5, 50), (-5.25, 29, 3.1, 7.0, 92), (-1.4, 47, 1.3, 1.8, 44),
                        (5.6, 58, 2.0, 3.2, 56), (2.3, 73, 1.1, 1.4, 90)):
    d = np.maximum(np.abs(X - cx + wob_x * 0.6) - w / 2, np.abs(along(Y - cy) + wob_x) - l / 2)
    paint(smooth(0.02, -0.02, d) * np.clip(0.42 + 0.05 * speck, 0, 1), (g, g, g + 2))
    paint(smooth(0.035, 0.012, np.abs(d)) * 0.8, (20, 20, 22))  # sealed border

gaps = noise(N, N, ROAD_L, ROAD_W, 2.5)
# long seams near the lane joints, broken up
for sx in (-3.78, 0.31, 3.82):
    d = np.abs(X - sx + wob_x + noise(N, N, ROAD_L, ROAD_W, 2.0) * 0.03)
    paint(smooth(0.028, 0.008, d) * smooth(-0.5, 0.2, gaps) * 0.82, (19, 19, 21))
# cross seams: y, from x, to x, slant. The wobble depends on x only, so a seam stays one line.
bend = noise(1, N, 1.0, ROAD_W, 0.3)[0] * 0.05 + noise(1, N, 1.0, ROAD_W, 0.08)[0] * 0.025
for sy, a, b, slant in ((4.5, -8, 8, 0.2), (19, -3.6, 3.6, -0.1), (37.5, -8, 1.2, 0.3), (55, 0.2, 8, -0.25), (66, -8, 8, 0.1)):
    d = np.abs(along(Y - sy - X / 8 * slant + np.roll(bend, int(sy * 13))))
    paint(smooth(0.085, 0.035, d) * smooth(a - 0.1, a + 0.1, X) * smooth(b + 0.1, b - 0.1, X) * 0.75, (19, 19, 21))

alpha *= smooth(8.0, 6.9, np.abs(X))  # fade out at the sides
save("road_overlay", np.dstack([rgb, alpha]))

# ---------- large variation ----------
m = noise(N, N, MACRO, MACRO, 6.0) * 0.6 + noise(N, N, MACRO, MACRO, 2.0) * 0.4
macro_a = np.clip(np.abs(m) * 0.075, 0, 0.17)
macro_c = np.where(m > 0, 135 / 255, 12 / 255)
save("road_macro", np.dstack([macro_c, macro_c, macro_c, macro_a]))


# ---------- lane lines ----------
def line(name, canvas_w, canvas_l, paint_w, dashed):
    w, h = 128, 1024
    u = (np.arange(w) + 0.5) / w * canvas_w - canvas_w / 2
    v = (np.arange(h) + 0.5) / h * canvas_l
    U, V = np.meshgrid(u, v)

    def n(scale):
        return noise(h, w, canvas_l, canvas_w, scale)

    half = paint_w / 2
    edge = half + n(0.045) * 0.0032 + n(0.008) * 0.0022  # ragged edges
    a = smooth(0.003, -0.003, np.abs(U) - edge)
    if dashed:
        end = np.minimum(V, canvas_l - V)
        a *= smooth(0.0, 0.012, end - 0.012 + n(0.02) * 0.006)
    a *= 1 - 0.55 * smooth(0.6, 1.8, n(0.18))  # thin spots
    a *= 1 - 0.75 * smooth(1.5, 2.3, n(0.009))  # stone tops poking through
    # small cracks: short jagged lines, mostly across the line
    crack = np.zeros_like(a)
    for _ in range(int(canvas_l * 5)):
        cu, cv = rng.uniform(-half, half), rng.uniform(0, canvas_l)
        ang = rng.normal(0, 0.6) + (0 if rng.random() < 0.75 else math.pi / 2)
        length = rng.uniform(0.04, 0.14)
        du, dv = U - cu, (V - cv + canvas_l / 2) % canvas_l - canvas_l / 2
        near = (np.abs(du) < length) & (np.abs(dv) < length)
        t = du[near] * math.cos(ang) + dv[near] * math.sin(ang)
        s = -du[near] * math.sin(ang) + dv[near] * math.cos(ang) + 0.004 * np.sin(t * 190)
        crack[near] = np.maximum(crack[near], smooth(0.0045, 0.001, np.abs(s)) * (np.abs(t) < length / 2))
    a *= 1 - 0.8 * crack
    a *= np.abs(U) < canvas_w / 2 - 0.004  # clear side margin
    shade = np.clip(0.93 + n(0.3) * 0.035 + n(0.006) * 0.04 - 0.12 * smooth(0.3, 1.6, n(0.1)), 0, 1)
    # keep the clear pixels paint colored, so mipmaps don't darken the edges
    save(name, np.dstack([shade, shade, shade * 0.99, a * 0.97]))


line("line_solid", SOLID_W, SOLID_L, 0.15, False)
line("line_dash", DASH_W, DASH_L, 0.12, True)

if "nopreview" in sys.argv:
    sys.exit(0)

# ---------- preview ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def material(name, layers, normal=None, roughness=None, own_uv=False, tint=(1, 1, 1)):
    """layers: (file, tile size u, tile size v); the first is the base, the rest go over it by alpha."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    geo = nt.nodes.new("ShaderNodeNewGeometry")

    def tex(file, su, sv, data=False):
        node = nt.nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(os.path.join(OUT, file + ".png"), check_existing=True)
        if data:
            node.image.colorspace_settings.name = "Non-Color"
        if not own_uv:  # tile by world position
            mapping = nt.nodes.new("ShaderNodeMapping")
            mapping.inputs["Scale"].default_value = (1 / su, 1 / sv, 1)
            mapping.inputs["Location"].default_value = (0.5, 0, 0)
            nt.links.new(geo.outputs["Position"], mapping.inputs["Vector"])
            nt.links.new(mapping.outputs["Vector"], node.inputs["Vector"])
        return node

    base = tex(*layers[0])
    out = base.outputs["Color"]
    for layer in layers[1:]:
        t = tex(*layer)
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        nt.links.new(t.outputs["Alpha"], mix.inputs[0])
        nt.links.new(out, mix.inputs[6])
        nt.links.new(t.outputs["Color"], mix.inputs[7])
        out = mix.outputs[2]
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
    mul.inputs[0].default_value = 1
    mul.inputs[7].default_value = (*tint, 1)
    nt.links.new(out, mul.inputs[6])
    nt.links.new(mul.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.6
    bsdf.inputs["Specular IOR Level"].default_value = 0.25
    if normal:
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(tex(normal, TILE, TILE, True).outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    if roughness:
        nt.links.new(tex(roughness, TILE, TILE, True).outputs["Color"], bsdf.inputs["Roughness"])
    if own_uv:
        nt.links.new(base.outputs["Alpha"], bsdf.inputs["Alpha"])
    return mat


def quad(cx, y0, y1, w, z, mat, world_uv=False):
    me = bpy.data.meshes.new("q")
    corners = [(cx - w / 2, y0, z), (cx + w / 2, y0, z), (cx + w / 2, y1, z), (cx - w / 2, y1, z)]
    me.from_pydata(corners, [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        # the ground needs UVs in tiles so the normal map has tangents
        uv.data[i].uv = (corners[i][0] / TILE, corners[i][1] / TILE) if world_uv else c
    me.materials.append(mat)
    scene.collection.objects.link(bpy.data.objects.new("q", me))


ground = material("ground", [("asphalt_color", TILE, TILE), ("road_macro", MACRO, MACRO), ("road_overlay", ROAD_W, ROAD_L)],
                  "asphalt_normal", "asphalt_rough")
quad(0, -20, 900, 600, 0, ground, True)
paint_color = (0.56, 0.58, 0.60)  # the game's line color, RGB 196 198 200, in linear light
solid = material("solid", [("line_solid", 1, 1)], own_uv=True, tint=paint_color)
dash = material("dash", [("line_dash", 1, 1)], own_uv=True, tint=paint_color)
for lx in (-7, 7):
    for i in range(-2, 90):
        quad(lx, i * SOLID_L, (i + 1) * SOLID_L, SOLID_W, 0.008, solid)
for lx in (-3.5, 0, 3.5):
    for i in range(-1, 40):
        quad(lx, i * 14 + 3, i * 14 + 3 + DASH_L, DASH_W, 0.012, dash)

cam = bpy.data.cameras.new("cam")
cam.sensor_fit, cam.angle_y, cam.clip_end = "VERTICAL", math.radians(72), 3000
cob = bpy.data.objects.new("cam", cam)
cob.location = (1.75, 0, 1.27)
cob.rotation_euler = (math.radians(90 - 19), 0, 0)
scene.collection.objects.link(cob)
scene.camera = cob
world = bpy.data.worlds.new("w")
scene.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.19, 0.22, 0.27, 1)
bg.inputs["Strength"].default_value = 1.6
sun = bpy.data.lights.new("sun", "SUN")
sun.energy, sun.angle = 1.4, math.radians(12)
so = bpy.data.objects.new("sun", sun)
so.rotation_euler = (math.radians(50), math.radians(30), 0)
scene.collection.objects.link(so)

scene.render.engine = "CYCLES"
scene.cycles.samples = 48
scene.cycles.transparent_max_bounces = 32
scene.view_settings.view_transform = "Standard"
scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 92
scene.render.filepath = os.path.join(HERE, "preview.jpg")
bpy.ops.render.render(write_still=True)
