"""Puts the real bike from the game over the rendered view. blender -b --factory-startup -P add_bike.py -- view.png bike_black.jpg bike_white.jpg out.png
The bike was photographed in Studio on a black and on a white card, so the see-through parts come out exact."""
import sys
import bpy, numpy as np

view, black, white, out = sys.argv[-4:]
W, H = 1724, 1080


def read(path):
    im = bpy.data.images.load(path)
    im.colorspace_settings.name = "Non-Color"
    if tuple(im.size) != (W, H):
        im.scale(W, H)
    a = np.empty(W * H * 4, np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(H, W, 4)[..., :3]


def blur(a, r):
    for ax in (0, 1):
        for _ in range(3):
            c = np.cumsum(np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in range(3)], mode="edge"), ax, dtype=np.float64)
            n = a.shape[ax]
            a = ((np.take(c, range(2 * r + 1, n + 2 * r + 1), ax) - np.take(c, range(0, n), ax)) / (2 * r + 1)).astype(np.float32)
    return a


bg, b, w = read(view), read(black), read(white)
# Soft glow around the sun, like the game's bloom.
glow = blur(np.clip(bg - .80, 0, 1) * np.array((1.0, .80, .5), np.float32), 38)
bg = 1 - (1 - bg) * (1 - np.clip(glow * .9, 0, 1))
clear = np.clip((w - b).mean(2, keepdims=True) / .925, 0, 1)
clear = np.where(clear > .985, 1, clear)
bike = np.clip(b - .02 * clear, 0, 1) * np.array((1.30, 1.18, 1.05), np.float32)
bg = np.clip(bg * np.array((1.0, 1.025, .96), np.float32), 0, 1)
pic = bike * (clear < 1) + bg * clear
y, x = np.mgrid[0:H, 0:W]
pic *= (1 - .16 * (((x / W - .5) * 2) ** 2 + ((y / H - .5) * 2) ** 2) / 2)[..., None]
o = bpy.data.images.new("out", W, H)
o.colorspace_settings.name = "Non-Color"
buf = np.ones((H, W, 4), np.float32)
buf[..., :3] = np.clip(pic, 0, 1)
o.pixels.foreach_set(buf.ravel())
o.filepath_raw, o.file_format = out, "PNG"
o.save()
