"""Color, glow, lens flare and the real bike. blender -b --factory-startup -P add_bike2.py -- view.exr bike_black.jpg bike_white.jpg out.png <bike 1 or 0>
All of this is a flat layer over the picture, so it can be tuned without rendering again."""
import math, sys
import bpy, numpy as np

view, black, white, out, BIKE = sys.argv[-5:]
W, H = 1724, 1080
SUN_LEFT, SUN_EL, DOWN, FOV = 17.0, 6.5, 13.2, 102.1
EXPOSURE = .50
if BIKE == "0":  # the stopped picture: camera turned 26 degrees left, 3 down
    SUN_LEFT, DOWN, FOV = SUN_LEFT - 26, 3.0, 66.0


def read(path):
    im = bpy.data.images.load(path)
    im.colorspace_settings.name = "Non-Color"
    if tuple(im.size) != (W, H):
        im.scale(W, H)
    a = np.empty(W * H * 4, np.float32)
    im.pixels.foreach_get(a)
    return np.nan_to_num(a.reshape(H, W, 4)[..., :3])


def blur(a, r):
    for ax in (0, 1):
        for _ in range(3):
            c = np.cumsum(np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in range(3)], mode="edge"), ax, dtype=np.float64)
            n = a.shape[ax]
            a = ((np.take(c, range(2 * r + 1, n + 2 * r + 1), ax) - np.take(c, range(0, n), ax)) / (2 * r + 1)).astype(np.float32)
    return a


# where the sun sits in the picture
az, el, dn = math.radians(-SUN_LEFT), math.radians(SUN_EL), math.radians(DOWN)
d = np.array((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
fwd, up = np.array((0, math.cos(dn), -math.sin(dn))), np.array((0, math.sin(dn), math.cos(dn)))
f = H / 2 / math.tan(math.radians(FOV / 2))
SX, SY = W / 2 + f * d[0] / (d @ fwd), H / 2 + f * (d @ up) / (d @ fwd)
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
rs = np.hypot(x - SX, y - SY)

v = read(view) * EXPOSURE
g = v.mean(2, keepdims=True)
v = np.clip(g + (v - g) * 1.28, 0, None) * np.array((1.17, .87, .80), np.float32)
bright = np.minimum(np.clip(v - .9, 0, None), 5)
v = v + .10 * blur(bright, 9) + .10 * blur(bright, 32) + .09 * blur(bright, 95)
if BIKE == "1":
    b, w = read(black), read(white)
    clear = np.clip((w - b).mean(2, keepdims=True) / .925, 0, 1)
    clear = np.where(clear > .985, 1, clear)
    bike = np.clip(b - .02 * clear, 0, 1) ** 2.2 * np.array((1.75, 1.32, .95), np.float32) * 1.15
    v = bike * (clear < 1) + v * clear

# lens: haze around the sun, a few long thin rays, one wide streak, soft ghosts on the line through the middle
orange = np.array((1.0, .55, .20), np.float32)
ang = np.arctan2(y - SY, x - SX)
flare = .36 * np.exp(-rs / 100) + .10 * np.exp(-rs / 420)
rays = (np.abs(np.cos(ang * 3 + .4)) ** 160 * .16 + np.abs(np.cos(ang * 4 + 1.1)) ** 260 * .10) * np.exp(-rs / 120)
streak = .20 * np.exp(-np.abs(y - SY) / 2.6) * np.exp(-np.abs(x - SX) / 330)
v = v + (flare + rays + streak)[..., None] * orange
for t, size, amount, tint in ((.45, 34, .040, (1, .6, .25)), (.78, 16, .060, (1, .75, .4)), (1.28, 70, .026, (.9, .45, .25)), (1.62, 28, .045, (.5, .7, .5)), (2.1, 120, .020, (1, .5, .3))):
    gx, gy = SX + (W / 2 - SX) * t, SY + (H / 2 - SY) * t
    g = np.hypot(x - gx, y - gy)
    disc = np.clip((size - g) / 4, 0, 1) * (.55 + .45 * (g / size) ** 3)
    v = v + (disc * amount)[..., None] * np.array(tint, np.float32)

# film curve per channel: keeps the oranges rich, lets only the sun go white
v = v * np.array((1.04, 1.0, .93), np.float32)
p = 1 - np.exp(-1.25 * np.clip(v, 0, None))
p = np.clip(p, 0, 1) ** (1 / 2.2)
p = p + .13 * (p - .5) * (1 - (2 * p - 1) ** 2) * 2 - .012
g = p.mean(2, keepdims=True)
p = g + (p - g) * 1.12
p *= (1 - .30 * (((x / W - .5) * 2) ** 2 + ((y / H - .5) * 2) ** 2) / 2)[..., None]
o = bpy.data.images.new("out", W, H)
o.colorspace_settings.name = "Non-Color"
buf = np.ones((H, W, 4), np.float32)
buf[..., :3] = np.clip(p, 0, 1)
o.pixels.foreach_set(buf.ravel())
o.filepath_raw, o.file_format = out, "PNG"
o.save()
print("SUN AT", SX, H - SY)
