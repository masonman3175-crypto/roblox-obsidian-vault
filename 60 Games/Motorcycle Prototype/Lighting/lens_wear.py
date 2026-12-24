"""Second lens layer: glove wipes, hair scratches, dried specks and a curved glass edge that splits the light a little.
Run: blender -b --factory-startup -P lens_wear.py -- <out.png> [photo.jpg preview.png]"""
import bpy, sys, numpy as np

W, H = 1536, 864
rng = np.random.default_rng(21)
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
light, dark = np.zeros((H, W), np.float32), np.zeros((H, W), np.float32)
u, v = (x / W - .5) * 2, (y / H - .5) * 2  # -1 to 1, v up
out = np.hypot(u, v)
clear = np.clip((out - .35) / .5, 0, 1)  # nothing in the middle, that's where you look


def smooth(n, a, b):  # soft noise along one direction
    f = np.fft.rfft(rng.standard_normal(n)) * np.exp(-(np.fft.rfftfreq(n) * a) ** 2)
    s = np.fft.irfft(f, n)
    return s / s.std() * b


# Wipes: a gloved thumb dragged across, so arcs of many fine lines
for cx, cy, r, wide, a0, a1, power in ((2050, 1500, 900, 85, -2.75, -2.15, .24), (1750, -320, 700, 110, 1.8, 2.5, .15), (420, 1900, 1180, 70, -2.05, -1.6, .2)):
    d, a = np.hypot(x - cx, y - cy) - r, np.arctan2(y - cy, x - cx)
    lines = np.clip(.5 + smooth(4096, 22, .2) + smooth(4096, 90, .24), 0, 1)
    band = np.interp(d, np.arange(4096) / 8 - 256, lines) * np.exp(-(d / wide) ** 4)
    ends = np.clip((a - a0) / .14, 0, 1) * np.clip((a1 - a) / .2, 0, 1)
    light += power * band * ends * (.35 + .65 * clear)

# Hair scratches
for _ in range(16):
    cx, cy, a, bend, long = rng.random() * W, rng.random() * H, rng.uniform(0, np.pi), rng.uniform(-6e-4, 6e-4), rng.uniform(40, 190)
    p, q = (x - cx) * np.cos(a) + (y - cy) * np.sin(a), (y - cy) * np.cos(a) - (x - cx) * np.sin(a)
    light += rng.uniform(.18, .5) * np.exp(-((q - bend * p * p) / .8) ** 2) * np.clip(1 - np.abs(p) / long, 0, 1) * (.15 + .85 * clear)

# Dried specks: a small uneven dark blot with a pale ring
for _ in range(20):
    ang, far = rng.uniform(0, 2 * np.pi), rng.uniform(.55, 1.25)
    cx, cy, r = (np.cos(ang) * far / 2 + .5) * W, (np.sin(ang) * far / 2 + .5) * H, rng.uniform(2, 7.5)
    th = np.arctan2(y - cy, x - cx)
    d = np.hypot(x - cx, y - cy) - r * (1 + .22 * np.sin(2 * th + ang) + .1 * np.sin(3 * th + far * 9))
    dark += rng.uniform(.2, .5) * np.clip(.5 - d / 7, 0, 1)
    light += .05 * np.exp(-((d - 4) / 3.5) ** 2)

# Greasy haze, thicker near the edge
f = np.exp(-((np.fft.fftfreq(H)[:, None] * 260) ** 2 + (np.fft.rfftfreq(W)[None] * 340) ** 2))
haze = np.fft.irfft2(np.fft.rfft2(rng.standard_normal((H, W))) * f, (H, W))
light += .13 * np.clip(haze / haze.std() * .5 + .4, 0, 1) * clear

# The curved edge of the glass: dark rim, with warm and cool light split just inside it
edge = (np.abs(u) ** 2.6 + np.abs(v) ** 2.6) ** (1 / 2.6)
dark += .9 * np.clip((edge - 1.06) / .22, 0, 1) ** 1.3
warm, cool = .13 * np.exp(-((edge - 1.05) / .055) ** 2), .15 * np.exp(-((edge - 1.13) / .045) ** 2)

light, dark = np.clip(light, 0, .8), np.clip(dark, 0, .9)
total = light + dark + warm + cool
alpha = np.clip(1 - (1 - light) * (1 - dark) * (1 - warm) * (1 - cool), 0, 1)
rgb = sum(p[..., None] * np.array(c) for p, c in ((light, (.9, .93, 1)), (dark, (.03, .03, .03)), (warm, (1, .62, .38)), (cool, (.36, .55, 1)))) / np.maximum(total, 1e-4)[..., None]


def save(path, rgb, alpha):
    img = bpy.data.images.new("lens", rgb.shape[1], rgb.shape[0], alpha=True)
    img.alpha_mode = "STRAIGHT"
    img.pixels.foreach_set(np.dstack((rgb, alpha)).astype(np.float32).ravel())
    img.filepath_raw, img.file_format = path, "PNG"
    img.save()


args = sys.argv[sys.argv.index("--") + 1:]
save(args[0], rgb, alpha)
if len(args) > 1:
    img = bpy.data.images.load(args[1])
    img.scale(W, H)
    back = np.array(img.pixels[:], np.float32).reshape(H, W, 4)[..., :3]
    a = alpha[..., None] * float(args[3])
    save(args[2], back * (1 - a) + rgb * a, np.ones((H, W)))
