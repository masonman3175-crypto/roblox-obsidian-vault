"""Faint dirt, soft light spots and dark corners for the camera lens. The middle stays clear.
Run: blender -b -P lens_dirt.py -- <out.png>"""
import bpy, sys, numpy as np

W, H = 1024, 576
rng = np.random.default_rng(5)
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
light, dark = np.zeros((H, W), np.float32), np.zeros((H, W), np.float32)


def step(d, soft):
    t = np.clip(.5 - d / soft, 0, 1)
    return t * t * (3 - 2 * t)


def spot():  # more likely near the edges
    while True:
        px, py = rng.random(2)
        away = np.hypot(px - .5, py - .5)
        if away > .33 and rng.random() < away:
            return px * W, py * H


for _ in range(34):  # out of focus light spots: flat discs with a slightly brighter rim
    cx, cy = spot()
    r = 9 + 38 * rng.random() ** 2
    d = np.hypot(x - cx, y - cy) - r
    light += rng.uniform(.12, .42) * (step(d, 5) * .75 + np.exp(-((d + 2.5) / 2.2) ** 2) * .4)
for _ in range(70):  # dust, too close to the lens to be sharp
    cx, cy = spot()
    a, r, s = rng.uniform(0, np.pi), rng.uniform(1.5, 4.5), rng.uniform(1, 2.2)
    u, v = (x - cx) * np.cos(a) + (y - cy) * np.sin(a), (y - cy) * np.cos(a) - (x - cx) * np.sin(a)
    (light if rng.random() < .5 else dark)[:] += rng.uniform(.08, .25) * step(np.hypot(u / s, v) - r, 6)
for _ in range(5):  # wiped smudges
    cx, cy = spot()
    a = rng.uniform(-.5, .5)
    u, v = (x - cx) * np.cos(a) + (y - cy) * np.sin(a), (y - cy) * np.cos(a) - (x - cx) * np.sin(a)
    streaks = .6 + .4 * np.sin(v * .55 + 1.5 * np.sin(v * .17))
    light += .2 * np.exp(-(u / 120) ** 2 - (v / 26) ** 2) * streaks
corner = np.clip(np.hypot((x / W - .5) * 1.15, y / H - .5) / .74 - .62, 0, 1) / .38
dark += .75 * np.clip(corner, 0, 1) ** 1.6
light, dark = np.clip(light, 0, .8), np.clip(dark, 0, .8)
alpha = light + dark - light * dark
tone = np.where(alpha > 1e-4, light / np.maximum(light + dark, 1e-4), 0)[..., None]
rgb = tone * np.array([.93, .95, 1.0]) + (1 - tone) * np.array([.02, .02, .025])
img = bpy.data.images.new("lens", W, H, alpha=True)
img.alpha_mode = "STRAIGHT"
img.pixels.foreach_set(np.dstack((rgb, alpha)).astype(np.float32).ravel())
img.filepath_raw, img.file_format = sys.argv[-1], "PNG"
img.save()
