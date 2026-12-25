"""Clean concrete for the bridge, made from the stained maps (the raw scans are only on Cade's PC).
Takes the slow stains out and keeps the grain and the panel joints. Dirt only by the middle joint of the edge beam.
Run: blender -b --factory-startup -P clean_maps.py"""
import os
import bpy, numpy as np
MAPS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "maps")
rng = np.random.default_rng(8)


def load(name):
    im = bpy.data.images.load(os.path.join(MAPS, name + ".png"))
    im.colorspace_settings.name = "Non-Color"
    a = np.empty(len(im.pixels), np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(im.size[1], im.size[0], 4)[..., :3]


def save(name, a):
    im = bpy.data.images.new(name, a.shape[1], a.shape[0])
    im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(np.dstack([np.clip(a, 0, 1), np.ones(a.shape[:2])]).astype(np.float32).ravel())
    im.filepath_raw, im.file_format = os.path.join(MAPS, name + ".png"), "PNG"
    im.save()


def slow(a, px, py):
    """Only the big soft shapes: sizes in pixels, up and along."""
    pad = np.concatenate([a[::-1], a, a[::-1]])  # mirrored up and down, seamless along
    fy, fx = np.fft.fftfreq(pad.shape[0])[:, None], np.fft.fftfreq(pad.shape[1])[None, :]
    return np.fft.ifft2(np.fft.fft2(pad) * np.exp(-20 * ((fy * py) ** 2 + (fx * px) ** 2))).real[len(a):2 * len(a)]


def clean(a, sizes, grain, tint):
    g = a.mean(2)
    for along, high in sizes:
        g = g / np.maximum(slow(g, along, high), .02)
    g = np.clip(1 + (g - 1) * grain, .6, 1.25)
    return g[..., None] * np.array(tint)


wall = clean(load("struct_wall"), ((30, 30), (9, 90), (12, 12)), .7, (.615, .61, .59))
save("struct_wall_clean", wall)
concrete = clean(load("struct_concrete"), ((90, 90),), .5, (.60, .595, .575))
save("struct_concrete_clean", concrete)

# Edge beam, 13.16 m long, two rows. Bottom: clean. Top: drips by the middle joint of the bridge (u = 0).
W, ROW, LONG, TALL = 2048, 128, 13.16, .70


def lay(src):
    r = ((np.arange(ROW) + .5) / ROW * TALL / 2.5 * len(src)).astype(int) % len(src)
    c = ((np.arange(W) + .5) / W * LONG / 2.5 * len(src)).astype(int) % len(src)
    return src[r][:, c]


row = lay(concrete)
x, high = (np.arange(W) + .5) / W * LONG, ((np.arange(ROW) + .5) / ROW)[:, None]
dirty = np.zeros((ROW, W))
for at, wide, deep in [(.04, .05, 1.0), (.13, .03, .7), (.26, .05, .45), (.5, .03, .3), (.9, .04, .2)]:
    long = rng.uniform(.5, 1.1)
    dirty = np.maximum(dirty, deep * np.exp(-((x - at) / wide) ** 2)[None] * np.clip((high - 1 + long) / .5, 0, 1))
dirty *= .85 + .15 * rng.random((1, W))
save("struct_edge", np.concatenate([row, row * (1 - .42 * dirty[..., None])]))
n = lay(load("struct_concrete_normal"))
save("struct_edge_normal", np.concatenate([n, n]))
save("struct_flat_rough", np.full((64, 64, 3), .85))
print("CLEAN ok", wall.std(), concrete.std())
