"""Paints the open sky behind the 3D clouds and cuts it into Roblox's six sky pictures.
blender -b --factory-startup -P sky_faces.py -- <clouds.npy from sky_photo.py> <high cloud photo.hdr> <out folder>
(clouds.exr from clouds.py works too, those were the first ones.) High thin clouds: Poly Haven Table Mountain 1 (Pure Sky), CC0. The big clouds are ours, see clouds.py."""
import os, sys
import bpy, numpy as np

src, photo, out = sys.argv[-3:]
S = 1024
SUN = (-17, 6.5)  # degrees right of straight ahead, degrees up


def load(p):
    im = bpy.data.images.load(p)
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(h, w, 4)


def st(p, q, v):
    t = np.clip((v - p) / (q - p), 0, 1)
    return t * t * (3 - 2 * t)


def ramp(v, stops):
    p = [s[0] for s in stops]
    return np.stack([np.interp(v, p, [s[1][i] for s in stops]) for i in range(3)], -1).astype(np.float32)


puffs = np.load(src) if src.endswith(".npy") else load(src)
h, w = puffs.shape[:2]
el = np.broadcast_to(((np.arange(h) + .5) / h * 90)[:, None], (h, w))
az = np.broadcast_to((((np.arange(w) + .5) / w - .5) * 360)[None], (h, w))
e, r, se = np.radians(el), np.radians(az - SUN[0]), np.radians(SUN[1])
ang = np.degrees(np.arccos(np.clip(np.sin(e) * np.sin(se) + np.cos(e) * np.cos(se) * np.cos(r), -1, 1)))

near = ramp(el, [(0, (1.35, .55, .20)), (5, (1.25, .58, .25)), (13, (.92, .49, .32)), (26, (.52, .36, .37)), (45, (.25, .23, .36)), (90, (.12, .13, .26))])
away = ramp(el, [(0, (.74, .33, .27)), (5, (.70, .34, .31)), (13, (.52, .30, .34)), (26, (.32, .24, .35)), (45, (.18, .18, .31)), (90, (.11, .12, .25))])
k = np.exp(-(ang / 62) ** 1.6)[..., None]
sky = near * k + away * (1 - k)

ph = load(photo)
ph = ph[ph.shape[0] // 2:, :, :3][:h, :w]
ph = np.roll(ph, round(w * (.5 + SUN[0] / 360 - .637)) + w // 3, 1)
thin = st(.62, 1.0, ph[..., 0] / np.maximum(ph[..., 2], 1e-4)) * st(9, 26, el) * .8
light = ramp(ang, [(0, (1.6, .85, .42)), (35, (1.15, .55, .38)), (75, (.78, .36, .38)), (180, (.42, .25, .34))])
sky = sky * (1 - thin[..., None]) + light * thin[..., None]

glow = 1.5 * np.exp(-(ang / 7) ** 1.15) + .42 * np.exp(-(ang / 24) ** 1.4)
sky += glow[..., None] * np.array((1.5, .72, .24), np.float32)
sky += (np.clip((.62 - ang) / .3, 0, 1) * 30)[..., None] * np.array((1, .8, .5), np.float32)

a = puffs[..., 3:]
body = puffs[..., :3]
g = body @ np.array((.3, .55, .15), np.float32)
body = np.maximum(g[..., None] + (body - g[..., None]) * 1.1, 0) * np.array((1.16, .92, 1.0), np.float32)  # less yellow, more pink
g = body @ np.array((.3, .55, .15), np.float32)
body *= (np.maximum(g / np.maximum(a[..., 0], .05), .02) / .42)[..., None] ** .35  # deeper shadows
clear = 1 - .72 * np.exp(-el / 4.5)  # far clouds sink into the haze
body = body * clear[..., None] + (near * .6 * k + away * (1 - k)) * (1 - clear[..., None]) * a
sky = sky * (1 - a) + body  # already multiplied by how solid it is
sky += (.55 * np.exp(-(ang / 9) ** 1.1) * a[..., 0])[..., None] * np.array((1.5, .75, .28), np.float32)


# Hazy hills all the way around, further than the real land goes
def ridge(seed, high):
    q = np.random.default_rng(seed)
    t = np.radians(az)
    return high * (1 + sum(q.uniform(.25, .55) / k ** .6 * np.sin(k * t + q.uniform(0, 6.28)) for k in (2, 3, 5, 8, 13, 21)))


for seed, high, mix in ((1, 1.75, .80), (2, 1.15, .55), (3, .6, .30)):  # back to front. mix: how much haze is over it
    on = st(-.07, .07, ridge(seed, high) - el)[..., None]
    hazy = (near * 1.0 + glow[..., None] * np.array((1.2, .6, .2), np.float32)) * k + away * .9 * (1 - k)
    col = hazy * mix + np.array((.42, .21, .07), np.float32) * (.5 + .8 * k) * (1 - mix)
    sky = sky * (1 - on) + col * on
x = sky * .52
x = np.clip((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0, 1)
pano = np.empty((2 * h, w, 3), np.float32)
pano[:h] = (x ** (1 / 2.2))[::-1]  # row 0 = straight up
ground = np.array((.40, .27, .17), np.float32)
low = np.linspace(0, 90, h)[:, None, None]
pano[h:] = pano[h - 1:h] * (1 - st(0, 7, low)) + ground * st(0, 7, low)
H = 2 * h


def save(rgb, path, kind="PNG"):
    y, z = rgb.shape[:2]
    b = np.ones((y, z, 4), np.float32)
    b[..., :3] = np.clip(rgb, 0, 1)
    o = bpy.data.images.new("o", z, y)
    o.pixels.foreach_set(b[::-1].ravel())
    o.filepath_raw, o.file_format = path, kind
    o.save()


def look(d):
    az = np.degrees(np.arctan2(d[..., 0], d[..., 2]))
    up = np.degrees(np.arcsin(np.clip(d[..., 1], -1, 1)))
    px, py = ((az / 360 + .5) % 1) * w - .5, np.clip((90 - up) / 180 * H - .5, 0, H - 1)
    x0, y0 = np.floor(px).astype(int), np.floor(py).astype(int)
    fx, fy = (px - x0)[..., None], (py - y0)[..., None]
    x0, x1, y1 = x0 % w, (x0 + 1) % w, np.minimum(y0 + 1, H - 1)
    return ((pano[y0, x0] * (1 - fx) + pano[y0, x1] * fx) * (1 - fy) + (pano[y1, x0] * (1 - fx) + pano[y1, x1] * fx) * fy).astype(np.float32)


def flat(turn):
    t = np.radians(turn)
    return np.array([np.sin(t), 0, np.cos(t)])


UP = np.array([0., 1, 0])
FACES = {n: (flat(A - 90), flat(A), UP) for n, A in (("Rt", 0), ("Ft", 90), ("Lf", 180), ("Bk", 270))}  # Ft = straight ahead
FACES["Up"] = (UP, flat(0), flat(90))
FACES["Dn"] = (-UP, flat(0), flat(-90))
t = np.linspace(-1, 1, S)
U, V = np.meshgrid(t, -t)
F = {}
os.makedirs(out, exist_ok=True)
for n, (f, rt, up) in FACES.items():
    d = f + U[..., None] * rt + V[..., None] * up
    F[n] = look(d / np.linalg.norm(d, axis=2, keepdims=True))
    save(F[n], f"{out}/Skybox{n}.png")
T, D, L, R = (lambda c: c[0]), (lambda c: c[-1]), (lambda c: c[:, 0]), (lambda c: c[:, -1])
PAIRS = [("Ft", L, "Rt", R, 1), ("Ft", R, "Lf", L, 1), ("Lf", R, "Bk", L, 1), ("Bk", R, "Rt", L, 1),
         ("Up", T, "Lf", T, -1), ("Up", D, "Rt", T, 1), ("Up", L, "Bk", T, 1), ("Up", R, "Ft", T, -1),
         ("Dn", T, "Rt", D, 1), ("Dn", D, "Lf", D, -1), ("Dn", L, "Bk", D, -1), ("Dn", R, "Ft", D, 1)]
print("WORST SEAM", max(float(np.abs(p(F[m]) - q(F[n])[::s]).max()) * 255 for m, p, n, q, s in PAIRS))
save(pano[:h][::2, ::2], f"{out}/pano.jpg", "JPEG")
# What the rider sees: 96 degrees up and down, 13 down
yy, xx = np.meshgrid(np.linspace(1, -1, 810), np.linspace(-1.6, 1.6, 1296), indexing="ij")
f = np.tan(np.radians(48))
p = np.radians(-13)
y, z = yy * f * np.cos(p) + np.sin(p), np.cos(p) - yy * f * np.sin(p)
d = np.stack([xx * f, y, z], -1)
save(look(d / np.linalg.norm(d, axis=2, keepdims=True)), f"{out}/rider.jpg", "JPEG")
