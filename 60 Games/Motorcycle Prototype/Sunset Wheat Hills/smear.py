"""The roadside plants as a camera sees them when they rush past: rows of real plants from cards.py, smeared along the road.
blender -b --factory-startup -P smear.py -- <folder with tall.npy and low.npy> <out folder>
speed_tall1-4.png and speed_low1-4.png: 27 m long, 1.6 m high, smeared by LEVELS meters.
shadow1-3.png: the shadow those plants throw across the shoulder on the sunny side, 3.6 m wide.
long_shadow.png: the shadow behind a car. All turned a quarter, because a Beam runs up along its picture."""
import os, sys
import bpy, numpy as np

SRC, OUT = sys.argv[-2:]
LONG, LEVELS = 27.0, (.25, .6, 1.1, 1.8)
UP, SIDE = np.radians(6.5), np.radians(17)  # the sun: how high, how far left of the road


def box(a, meters):
    """Smears along the road. The ends fit together."""
    n = max(1, round(meters / LONG * a.shape[1]))
    c = np.cumsum(np.concatenate([a[:, -n:], a], 1), 1, dtype=np.float64)
    return np.roll((c[:, n:] - c[:, :-n]) / n, -(n // 2), 1).astype(np.float32)


def small(a, w=1024):
    i = np.linspace(0, a.shape[1], w + 1).round().astype(int)
    return np.stack([a[:, p:q].mean(1) for p, q in zip(i[:-1], i[1:])], 1)


def save(rgb, solid, name):
    a = np.concatenate([np.clip(rgb, 0, 1), np.clip(solid, 0, 1)[..., None]], -1).astype(np.float32)
    a = np.ascontiguousarray(np.rot90(a))
    im = bpy.data.images.new(name, a.shape[1], a.shape[0], alpha=True)
    im.alpha_mode = "STRAIGHT"
    im.pixels.foreach_set(a.ravel())
    im.filepath_raw, im.file_format = os.path.join(OUT, name + ".png"), "PNG"
    im.save()


rows = {n: np.load(os.path.join(SRC, n + ".npy")) for n in ("tall", "low")}
luck = {n: np.random.default_rng(q).uniform(.7, 1.35, 27) for q, n in enumerate(rows)}
for name, a in rows.items():
    for i, m in enumerate(LEVELS, 1):
        s = small(box(a, m))
        k = s[..., 3]
        c = s[..., :3] / np.maximum(k, 1e-3)[..., None]
        # where nothing grows, the color of the plants below it, or the edges turn dark
        for y in range(1, len(c)):
            c[y] = np.where(k[y][:, None] > .02, c[y], c[y - 1])
        # The bottom melts into the soil, higher in some places than in others. A straight dark edge looked like a guardrail.
        foot = np.interp(np.arange(1024) / 1024 * 27, np.arange(28), luck[name][np.arange(28) % 27])
        up = np.arange(len(c))[:, None] / len(c) * 1.6
        melt = np.clip((up - .05) / (foot * (.75 if name == "tall" else .5)), 0, 1)
        melt = melt * melt * (3 - 2 * melt)
        save(c ** (1 / 2.2), np.clip(k * 1.25, 0, 1) * melt, f"speed_{name}{i}")

wide, px = 3.6, 128
a = rows["tall"][..., 3]
a = np.clip(a * 1.3, 0, 1)
h, w = a.shape
out = np.arange(px)[:, None] / px * wide  # m from the first plants toward the road
light = np.ones((px, w), np.float32)
for n, back in enumerate((0, .8, 1.7, 2.9)):  # rows of plants behind each other
    high = (out + back) * np.tan(UP) / np.sin(SIDE)
    y = np.clip(high / 1.6 * h, 0, h - 1).astype(int)
    x = (np.arange(w)[None] + (high / np.tan(UP) * np.cos(SIDE) / LONG * w).astype(int) + n * 977) % w
    light *= 1 - .8 * np.where(high < 1.6, a[y, x], 0)
dark = 1 - light
dark = (dark + np.roll(dark, 1, 0) + np.roll(dark, -1, 0)) / 3
dark *= np.clip((wide - out) / 1.2, 0, 1) * np.clip(out / .15, 0, 1)
for i, m in enumerate((.08, .5, 1.6), 1):
    s = small(box(dark[..., None], m))[..., 0]
    save(np.zeros((*s.shape, 3)), s, f"shadow{i}")

y, x = np.meshgrid((np.arange(256) + .5) / 256, np.abs((np.arange(128) + .5) / 64 - 1), indexing="ij")
soft = .06 + .5 * y  # y: 0 at the car, 1 at the far end. The edge gets softer away from the car.
s = np.clip((1 - x) / soft, 0, 1)
s = s * s * (3 - 2 * s) * (1 - y) ** .8
im = np.zeros((128, 256, 3)); save(im, s.T, "long_shadow")
print("DONE")
