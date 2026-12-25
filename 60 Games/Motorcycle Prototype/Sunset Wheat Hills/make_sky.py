"""Repaints a real cloud photo into golden hour. blender -b --factory-startup -P make_sky.py -- in.hdr out.hdr preview.jpg
Keeps the real cloud shapes, changes only the colors, and adds a low sun. Photo: Poly Haven, CC0."""
import sys
import bpy, numpy as np

src, out, prev = sys.argv[-3:]
SUN_U, SUN_EL = .640, 6.5
im = bpy.data.images.load(src)
w, h = im.size
a = np.empty(w * h * 4, np.float32)
im.pixels.foreach_get(a)
a = a.reshape(h, w, 4)[..., :3]
el = ((np.arange(h) + .5) / h - .5)[:, None] * 180
az = ((np.arange(w) + .5) / w - SUN_U)[None] * 360


def st(p, q, v):
    t = np.clip((v - p) / (q - p), 0, 1)
    return t * t * (3 - 2 * t)


def ramp(v, stops):
    p = [s[0] for s in stops]
    return np.stack([np.interp(v, p, [s[1][i] for s in stops]) for i in range(3)], -1)


L = a @ np.array((.3, .55, .15), np.float32)
near = np.exp(-(((az + 540) % 360 - 180) / 60) ** 2)  # the part of the sky the rider looks at
row = (L * near).sum(1, keepdims=True) / near.sum(1, keepdims=True)
k = np.hanning(91); k /= k.sum()
row = np.convolve(np.pad(row[:, 0], 45, mode="edge"), k, "valid")[:, None]
cloud = st(.68, 1.02, a[..., 0] / np.maximum(a[..., 2], 1e-4))
lit = st(.55, 1.45, L / row)
e, r = np.radians(el), np.radians(az)
se = np.radians(SUN_EL)
cosang = np.sin(e) * np.sin(se) + np.cos(e) * np.cos(se) * np.cos(r)
ang = np.degrees(np.arccos(np.clip(cosang, -1, 1)))
warm = np.exp(-(ang / 48) ** 1.5)
gap = ramp(np.broadcast_to(el, L.shape), [(-2, (1.15, .56, .20)), (4, (1.25, .68, .27)), (14, (.88, .62, .34)), (28, (.42, .41, .38)), (50, (.17, .22, .30)), (90, (.09, .13, .22))])
gap *= (.42 + .95 * warm)[..., None]
puff = ramp(lit, [(0, (.17, .095, .115)), (.35, (.36, .18, .165)), (.7, (.92, .37, .15)), (1, (1.60, .74, .27))])
puff *= (.50 + 1.15 * warm)[..., None]
sky = gap * (1 - cloud[..., None]) + puff * cloud[..., None]
glow = 1.9 * np.exp(-(ang / 9) ** 1.2) + .55 * np.exp(-(ang / 26) ** 1.4)
sky += glow[..., None] * np.array((1.5, .78, .28), np.float32)
sky += (np.clip((.75 - ang) / .3, 0, 1) * 90)[..., None] * np.array((1.0, .74, .42), np.float32)
low = st(-4, 0, el)
sky = sky * low[..., None] + np.array((.16, .10, .06), np.float32) * (1 - low[..., None])
buf = np.ones((h, w, 4), np.float32)
buf[..., :3] = sky
o = bpy.data.images.new("o", w, h, float_buffer=True)
o.colorspace_settings.name = "Linear Rec.709"
o.pixels.foreach_set(buf.ravel())
o.filepath_raw, o.file_format = out, "HDR"
o.save()
v = buf.copy(); v[..., :3] = np.clip(1 - np.exp(-1.1 * sky), 0, 1) ** .4545
p = bpy.data.images.new("p", w, h)
p.pixels.foreach_set(v.ravel()); p.scale(1600, 800)
p.filepath_raw, p.file_format = prev, "JPEG"
p.save()
print("SKY", out)
