# blender -b --factory-startup -P build_sky.py -- <overcast_soil_puresky 4k .hdr> <output folder>
import bpy, sys
import numpy as np

src, out = sys.argv[sys.argv.index('--') + 1:]
S, YAW = 1024, -140.4  # YAW: degrees to spin the sky before baking
GROUND = np.array([0.30, 0.31, 0.32], np.float32)  # lower half, so undersides don't reflect bright sky

im = bpy.data.images.load(src)
im.scale(4096, 2048)
a = np.empty(4096 * 2048 * 4, np.float32)
im.pixels.foreach_get(a)
pano = a.reshape(2048, 4096, 4)[::-1, :, :3]  # row 0 = straight up
# Colored to match the Limitless video: darker, a bit more saturated, bluer. Then linear light -> normal image.
grey = (pano @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
pano = np.clip((grey + (pano - grey) * 1.2) * 0.3 * np.array([0.86, 1.0, 1.28], np.float32), 0, 1)
pano = np.where(pano <= 0.0031308, pano * 12.92, 1.055 * np.maximum(pano, 1e-6) ** (1 / 2.4) - 0.055)

def save(rgb, path):
    h, w = rgb.shape[:2]
    rgba = np.ones((h, w, 4), np.float32)
    rgba[..., :3] = np.clip(rgb, 0, 1)
    o = bpy.data.images.new('o', w, h, alpha=True)
    o.pixels.foreach_set(rgba[::-1].ravel())
    o.filepath_raw, o.file_format = path, 'PNG'
    o.save()

def flat(az):  # az turns to the right
    r = np.radians(az)
    return np.array([np.sin(r), 0, np.cos(r)])

UP = np.array([0.0, 1, 0])
# (centre, image right, image up). Matches the edges of Roblox's default sky512 files.
FACES = {n: (flat(A), flat(A + 90), UP) for n, A in (('Rt', 0), ('Ft', 90), ('Lf', 180), ('Bk', 270))}
FACES['Up'] = (UP, flat(90), flat(180))
FACES['Dn'] = (-UP, flat(90), flat(0))

def render(f, r, u):
    t = np.linspace(-1, 1, S)  # edge pixels sit exactly on the cube edge, so neighbours agree
    U, V = np.meshgrid(t, -t)
    d = f + U[..., None] * r + V[..., None] * u
    d /= np.linalg.norm(d, axis=2, keepdims=True)
    az = np.degrees(np.arctan2(d[..., 0], d[..., 2])) + YAW
    el = np.degrees(np.arcsin(np.clip(d[..., 1], -1, 1)))
    x = ((az / 360 + 0.5) % 1) * 4096 - 0.5
    y = np.clip((90 - el) / 180 * 2048 - 0.5, 0, 2047)
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = (x - x0)[..., None], (y - y0)[..., None]
    x0, x1, y1 = x0 % 4096, (x0 + 1) % 4096, np.minimum(y0 + 1, 2047)
    c = (pano[y0, x0] * (1 - fx) + pano[y0, x1] * fx) * (1 - fy) + (pano[y1, x0] * (1 - fx) + pano[y1, x1] * fx) * fy
    el = el[..., None]
    g = np.clip(-el / 8, 0, 1)
    return (c * (1 - g) + GROUND * g).astype(np.float32)

F = {n: render(*b) for n, b in FACES.items()}
for n, c in F.items():
    save(c, f'{out}/faces/Skybox{n}.png')

# Self-check: the 12 edge pairs that match in Roblox's own default sky must match here too.
T = lambda c: c[0]; B = lambda c: c[-1]; L = lambda c: c[:, 0]; R = lambda c: c[:, -1]
PAIRS = [('Ft', L, 'Rt', R, 1), ('Ft', R, 'Lf', L, 1), ('Lf', R, 'Bk', L, 1), ('Bk', R, 'Rt', L, 1),
         ('Up', T, 'Lf', T, -1), ('Up', B, 'Rt', T, 1), ('Up', L, 'Bk', T, 1), ('Up', R, 'Ft', T, -1),
         ('Dn', T, 'Rt', B, 1), ('Dn', B, 'Lf', B, -1), ('Dn', L, 'Bk', B, -1), ('Dn', R, 'Ft', B, 1)]
worst = max(float(np.abs(e(F[m]) - k(F[n])[::s]).max()) * 255 for m, e, n, k, s in PAIRS)
print(f'WORST SEAM (0-255): {worst:.2f}')
assert worst < 3

# Preview: top row Lf Ft Rt Bk in turning order is Rt Ft Lf Bk; Up and Dn hang off Rt.
sheet = np.full((3 * S, 4 * S, 3), 1.0, np.float32)
for i, n in enumerate(['Bk', 'Rt', 'Ft', 'Lf']):
    sheet[S:2 * S, i * S:(i + 1) * S] = F[n]
sheet[:S, S:2 * S] = F['Up']
sheet[2 * S:, S:2 * S] = F['Dn']
save(sheet.reshape(1536, 2, 2048, 2, 3).mean((1, 3)), f'{out}/preview.png')
lum = np.concatenate([F[n][:S // 2] for n in ('Rt', 'Ft', 'Lf', 'Bk')]).mean(axis=(0, 1)) * 255
print('SKY RGB above horizon:', lum.round(), 'UP:', (F['Up'].mean((0, 1)) * 255).round())
