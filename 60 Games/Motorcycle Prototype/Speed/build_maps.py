"""Smeared copies of our own textures, for the motion blur test. A camera with its shutter open while the bike
moves `d` meters sees every spot averaged over `d` meters along the road. That average is done here, once.
blender -b --factory-startup -P Speed/build_maps.py"""
import math, os, sys
import bpy, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT, OUT = os.path.dirname(HERE), os.path.join(HERE, "maps")
LEVELS = (0.1, 0.35, 1.2)  # m of travel, for things that run along the road
PLANT_LEVELS = (0.4, 1.0, 2.2)  # plants are further away, so small smears do not show
sys.path.insert(0, os.path.join(ROOT, "Highway"))
import woods


def load(*path):
    img = bpy.data.images.load(os.path.join(ROOT, *path))
    img.colorspace_settings.name = "Non-Color"
    img.alpha_mode = "CHANNEL_PACKED"
    w, h = img.size
    return np.array(img.pixels[:], np.float32).reshape(h, w, 4)


def save(name, a):
    h, w = a.shape[:2]
    if a.shape[2] == 3:
        a = np.dstack([a, np.ones((h, w))])
    img = bpy.data.images.new(name, w, h, alpha=True)
    img.alpha_mode = "CHANNEL_PACKED"
    img.pixels.foreach_set(np.clip(a, 0, 1).astype(np.float32).ravel())
    img.filepath_raw, img.file_format = os.path.join(OUT, name + ".png"), "PNG"
    img.save()


def linear(a):
    return np.where(a <= 0.04045, a / 12.92, ((np.maximum(a, 0) + 0.055) / 1.055) ** 2.4)


def screen(a):
    a = np.clip(a, 0, 1)
    return np.where(a <= 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055)


def smear(a, meters, d, axis):  # average over d meters along the axis. The picture is `meters` long and wraps around.
    f = np.fft.fftfreq(a.shape[axis], 1 / a.shape[axis]) * d / meters
    shape = [1, 1, 1]
    shape[axis] = -1
    return np.fft.ifft(np.fft.fft(a, axis=axis) * np.sinc(f).reshape(shape), axis=axis).real


def cutout(name, a, meters, d):  # sideways smear of a see-through picture, a in linear light
    al = a[..., 3:]
    both = np.dstack([a[..., :3] * al, al])
    if d:
        both = np.clip(smear(both, meters, d, 1), 0, 1)
    al = both[..., 3:]
    mean = both[..., :3].sum((0, 1)) / al.sum()
    color = np.where(al > 0.02, both[..., :3] / np.maximum(al, 0.02), mean)
    save(name, np.dstack([screen(color), al]))
    return al.sum()


# Self-check: smearing moves light around but never adds or loses any.
t = np.random.default_rng(1).random((4, 64, 3))
assert abs(smear(t, 2, 0.7, 1).mean() - t.mean()) < 1e-9 and np.allclose(smear(t, 2, 2, 1).std(1), 0, atol=1e-9)

# ---- asphalt, 2 m tile. The road runs up the picture. ----
color, normal, rough = (load("Road", "maps", f"asphalt_{k}.png")[..., :3] for k in ("color", "normal", "rough"))
for i, d in enumerate(LEVELS, 1):
    save(f"asphalt{i}_color", screen(smear(linear(color), 2, d, 0)))
    n = smear(normal * 2 - 1, 2, d, 0)
    n[..., 2] = np.sqrt(np.maximum(1 - (n[..., :2] ** 2).sum(2), 0))
    save(f"asphalt{i}_normal", n / 2 + 0.5)
save("asphalt_blur_rough", smear(rough, 2, 0.35, 0))

# ---- dry grass ground, 2 m tile ----
grass = linear(load("Roadside", "maps", "grass_color.png")[..., :3])
for i, d in ((2, 0.35), (3, 1.2)):
    save(f"grass{i}_color", screen(smear(grass, 2, d, 0)))

# ---- concrete barrier, 10 m long picture, and standing grass, 12 m long ----
barrier = linear(load("Highway", "maps", "struct_barrier.png")[..., :3])
blades = load("Roadside", "maps", "grass_strip.png")
blades[..., :3] = linear(blades[..., :3])
# Mowed roadside grass: the 4 m strip three times, every spot squashed to its own height, about a third left bare.
blades = np.tile(blades, (1, 3, 1))[:, ::3]
own = np.random.default_rng(12)
tall, long = blades.shape[:2]
f = np.fft.rfftfreq(long, 1 / long)
bumps = [np.fft.irfft(np.fft.rfft(own.standard_normal(long)) * np.exp(-(f / k) ** 2), long) for k in (7, 28)]
bumps = bumps[0] / bumps[0].std() + 0.5 * bumps[1] / bumps[1].std()
grow = np.clip((bumps - np.quantile(bumps, 0.3)) / 1.6, 0, 1) ** 0.6
rows = np.arange(tall)[:, None] / np.maximum(grow, 0.02)[None]  # row 0 = the ground
blades = np.where((rows < tall - 1)[..., None], blades[np.minimum(rows, tall - 1).astype(int), np.arange(long)[None]], 0)
blades[..., 3] *= np.clip((tall - np.arange(tall)) / (tall * 0.25), 0, 1)[:, None] * np.clip(grow * 6, 0, 1)
assert 0.25 < (grow < 0.02).mean() < 0.4
save("barrier0", screen(barrier))
cutout("blades0", blades, 12, 0)
for i, d in enumerate(LEVELS, 1):
    save(f"barrier{i}", screen(smear(barrier, 10, d, 1)))
    cutout(f"blades{i}", blades, 12, d)

# ---- plants, one per picture. Smeared pictures are wider by the smear. ----
for name, cell in (("fir", "fir_a0"), ("bare", "bare_0"), ("shrub", "shrub_0"), ("bramble", "bramble_0")):
    sheet, x, y, w, h, wide, tall = woods.CELLS[cell]
    a = load("Highway", "maps", f"wood_{sheet}.png")[y:y + h, x:x + w].copy()
    a[..., :3] = linear(a[..., :3]) * woods.BRIGHT[sheet]
    if name == "fir":  # the game's haze takes the green out of the real ones, so take it out here too
        a[..., :3] += 0.7 * (a[..., :3].mean(2, keepdims=True) - a[..., :3])
    whole = None
    for i, d in enumerate((0,) + PLANT_LEVELS):
        pad = math.ceil(d / 2 / wide * w)
        empty = np.zeros((h, pad, 4), np.float32)
        b = np.concatenate([empty, a, empty], 1)
        total = cutout(f"{name}{i}", b, wide * b.shape[1] / w, d)
        whole = whole or total
        assert abs(total / whole - 1) < 0.02, (name, i, total / whole)
        print("PLANT", name, i, b.shape[1::-1], "m", round(wide * b.shape[1] / w, 2), tall)
# ---- far trees: never smeared, only brightened for the game ----
far = load("Highway", "maps", "wood_far.png")[256:512]
far[..., :3] = linear(far[..., :3]) * woods.BRIGHT["far"]
cutout("far", far, 96, 0)

# ---- ragged edge of the asphalt, 10 m long, 2 m wide, seen from above. Bottom = grass, top = road.
# The asphalt ends EDGE meters up. Drawn at double size, then halved. ----
LONG, WIDE, EDGE = 10, 2, 1.0
W, H = 2048, 512
rng = np.random.default_rng(7)
px = W / LONG


def wavy(waves, tilt, w=W, h=None):  # smooth noise that wraps around, about -1 to 1. waves = bumps along the picture
    if h is None:
        f = np.fft.rfftfreq(w, 1 / w)
        a = np.fft.irfft(np.fft.rfft(rng.standard_normal(w)) * np.where(f > 0, 1 / (1 + (f / waves) ** tilt), 0), w)
    else:
        fy, fx = np.fft.fftfreq(h, 1 / h)[:, None] * W / H, np.fft.rfftfreq(w, 1 / w)[None]
        a = np.fft.irfft2(np.fft.rfft2(rng.standard_normal((h, w))) / (1 + (np.hypot(fx, fy) / waves) ** tilt), (h, w))
    return (a - a.mean()) / a.std() / 2


def step(a, lo, hi):
    t = np.clip((a - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


up = np.arange(H)[:, None] / px  # m from the grass side
line = EDGE + 0.16 * wavy(5, 2)[None] + 0.07 * wavy(30, 2)[None]  # where the dirt stops
inside = line - up + 0.09 * wavy(60, 2, h=H)
photo = linear(load("Roadside", "maps", "grass_color.png")[..., :3])
k = photo.shape[0]
yy, xx = np.meshgrid(np.arange(H) / px / 2 * k, np.arange(W) / px / 2 * k, indexing="ij")
turf = photo[yy.astype(int) % k, xx.astype(int) % k]
soil = np.array([0.075, 0.058, 0.042]) * (1 + 0.45 * wavy(90, 1.5, h=H) + 0.2 * wavy(400, 1.5, h=H))[..., None]
bare = step(inside + 0.12 * wavy(25, 2, h=H), 0.42, 0.12)[..., None]  # near the road the grass gives way to soil
pic = np.dstack([turf * (1 - bare) + soil * bare, step(inside, 0, 0.05)])
wash = 0.55 * step(inside + 0.1 * wavy(20, 2, h=H), -0.45, 0.02)  # thin dirt further out
al = np.maximum(pic[..., 3], wash)
pic[..., :3] = np.where((pic[..., 3] < 0.5)[..., None], soil, pic[..., :3])
pic[..., 3] = al


def over(y, x, color, a):  # paint on top, wrapping around lengthwise
    x = x % W
    ok = (y >= 0) & (y < H)
    y, x, a = y[ok], x[ok], a[ok][:, None]
    color = np.broadcast_to(color, (len(ok), 3))[ok]
    old = pic[y, x]
    new = a + old[:, 3:] * (1 - a)
    pic[y, x, :3] = (color * a + old[:, :3] * old[:, 3:] * (1 - a)) / np.maximum(new, 1e-6)
    pic[y, x, 3:] = new


for _ in range(5200):  # loose gravel, thinning out toward the road
    x = rng.uniform(0, W)
    y = (line[0, int(x)] + rng.exponential(0.16) - 0.14) * px
    r = min(0.9 + rng.exponential(0.9), 6)
    n = int(r) + 3
    gy, gx = np.mgrid[-n:n + 1, -n:n + 1]
    t, flat = rng.uniform(0, math.pi), rng.uniform(0.6, 1)
    u, v = gx * math.cos(t) + gy * math.sin(t), (gy * math.cos(t) - gx * math.sin(t)) / flat
    d = np.hypot(u, v) / r
    shade = rng.uniform(0.07, 0.26) * np.array([1, rng.uniform(0.9, 1), rng.uniform(0.78, 0.95)])
    light = np.clip(1 + 0.35 * v / r, 0.5, 1.4)
    yy, xx = (gy + int(y)).ravel(), (gx + int(x)).ravel()
    over(yy - 1, xx + 1, np.array([0.02, 0.018, 0.016]), 0.45 * step(d, 1.35, 0.7).ravel())  # its shadow
    over(yy, xx, shade * light.ravel()[:, None], step(d, 1.1, 0.8).ravel())

straw = np.array([[0.30, 0.22, 0.11], [0.22, 0.17, 0.08], [0.14, 0.13, 0.05], [0.36, 0.28, 0.15]])
thick = np.clip(wavy(9, 2) + 0.35, 0, 1.2)  # grass grows in tufts
for _ in range(9000):
    x = rng.uniform(0, W)
    if rng.random() > thick[int(x)]:
        continue
    y = (line[0, int(x)] - rng.uniform(0.02, 0.45)) * px
    long, way, bend = rng.uniform(0.08, 0.34) * px, rng.normal(math.pi / 2, 0.6), rng.normal(0, 0.9)
    t = np.linspace(0, 1, int(long) + 2)
    a = way + bend * t
    bx, by = x + np.cumsum(np.cos(a)) * long / len(t), y + np.cumsum(np.sin(a)) * long / len(t)
    color = straw[rng.integers(4)] * rng.uniform(0.5, 1.05) * (0.55 + 0.45 * t[:, None])
    for side in (0, 1):
        strength = (0.9 if side == 0 else 0.5) * step(1 - t, 0, 0.25)
        over(by.astype(int), bx.astype(int) + side, color, strength)

pic[..., 3:] *= step(up + 0.12 * wavy(20, 2, h=H), 0.1, 0.5)[..., None]  # melts into the grass
pic[-6:, :, 3] = 0
pre = np.dstack([pic[..., :3] * pic[..., 3:], pic[..., 3:]])
pre = pre.reshape(H // 2, 2, W // 2, 2, 4).mean((1, 3))
edge = np.dstack([pre[..., :3] / np.maximum(pre[..., 3:], 1e-4), pre[..., 3:]])
for i, d in enumerate((0,) + LEVELS):
    cutout(f"edge{i}", edge, LONG, d)

# ---- the concrete barrier as a mesh, one 20 m piece ----
import kit, structures
bpy.ops.wm.read_factory_settings(use_empty=True)
col = kit.collection("out")
s, half = structures.Shape(structures.barrier_uv), structures.PIECE / 2 - 0.015
s.loft(structures.ring(-half), structures.ring(half), caps=False)
s.face(structures.ring(-half))
s.face(structures.ring(half)[::-1])
s.make("Barrier", bpy.data.materials.new("concrete"), col)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "Barrier.glb"), export_format="GLB", export_yup=True)
print("DONE", len(os.listdir(OUT)))
