"""Real clouds for the sky: takes a photo with big thick clouds and lights them like golden hour.
blender -b --factory-startup -P sky_photo.py -- <photo.hdr> <out.npy> <how far to turn it, degrees>
The shapes and shading stay as in the photo, only the light gets colored. sky_faces.py does the rest.
Photo: Poly Haven Table Mountain 2 (Pure Sky), CC0."""
import sys
import bpy, numpy as np

src, out, turn = sys.argv[-3:]
W, H = 4096, 1024
im = bpy.data.images.load(src)
w, h = im.size
a = np.empty(w * h * 4, np.float32)
im.pixels.foreach_get(a)
a = a.reshape(h, w, 4)[h // 2:, :, :3]
if w != W:
    k = w // W
    a = a[:H * k, :W * k].reshape(H, k, W, k, 3).mean((1, 3))
L = a @ np.array((.3, .55, .15), np.float32)
hot = np.unravel_index(np.argmax(L), L.shape)
print("SUN in photo: degrees right", (hot[1] / W - .5) * 360, "up", hot[0] / H * 90)
shift = round((float(turn) - 17) / 360 * W - (hot[1] - W / 2))
a, L = np.roll(a, shift, 1), np.roll(L, shift, 1)
el = np.broadcast_to(((np.arange(H) + .5) / H * 90)[:, None], L.shape)
az = np.broadcast_to((((np.arange(W) + .5) / W - .5) * 360)[None], L.shape)


def st(p, q, v):
    t = np.clip((v - p) / (q - p), 0, 1)
    return t * t * (3 - 2 * t)


gray = a[..., 0] / np.maximum(a[..., 2], 1e-4)  # blue sky is low, clouds are near 1
cloud = st(.45, .92, gray) * st(2, 11, el)
e, r, se = np.radians(el), np.radians(az + 17), np.radians(6.5)
ang = np.degrees(np.arccos(np.clip(np.sin(e) * np.sin(se) + np.cos(e) * np.cos(se) * np.cos(r), -1, 1)))
# How bright each spot is next to other clouds as far from the sun, so the photo's own sun glow doesn't count
v = np.log2(np.maximum(L, 1e-4))
q = np.arange(0, 181, 6.0)
usual = np.array([np.median(v[(cloud > .8) & (np.abs(ang - m) < 9)]) if ((cloud > .8) & (np.abs(ang - m) < 9)).sum() > 500 else np.nan for m in q])
ok = ~np.isnan(usual)
usual = np.convolve(np.pad(np.interp(q, q[ok], usual[ok]), 2, mode="edge"), np.ones(5) / 5, "valid")
lit = v - np.interp(ang, q, usual)
print("LIT", np.percentile(lit[cloud > .5], (2, 10, 25, 50, 75, 90, 98)).round(2))
lit = np.clip(.5 + .36 * lit, 0, 1)
near = np.exp(-(ang / 60) ** 1.5)[..., None]


def ramp(v, stops):
    p = [q[0] for q in stops]
    return np.stack([np.interp(v, p, [q[1][i] for q in stops]) for i in range(3)], -1).astype(np.float32)


gold = ramp(lit, [(0, (.21, .125, .15)), (.25, (.40, .20, .19)), (.5, (.86, .40, .22)), (.75, (1.35, .68, .32)), (1, (1.6, .95, .52))])
pink = ramp(lit, [(0, (.14, .11, .17)), (.25, (.24, .155, .21)), (.5, (.47, .25, .26)), (.75, (.76, .40, .32)), (1, (.95, .56, .43))])
c = gold * near + pink * (1 - near)
b = np.ones((H, W, 4), np.float32)
b[..., :3], b[..., 3] = c * cloud[..., None], cloud
np.save(out, b)  # not a picture file: those brighten the see-through edges
