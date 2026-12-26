"""Asphalt for Sunset Wheat Hills: Poly Haven Asphalt 02 (CC0, 3 m), without the slow tilt that made a dark stripe at every repeat.
uv run --with pillow --with numpy python road.py <folder with Diffuse, AO, nor_gl, Rough .jpg>
Makes maps/wheat_asphalt<0-4>_color/normal/rough.png. 0 = sharp, then smeared by BLUR meters along the road (up the picture)."""
import os, sys
import numpy as np
from PIL import Image

SRC, OUT = sys.argv[1], os.path.join(os.path.dirname(os.path.abspath(__file__)), "maps")
N, TILE = 1024, 3.0
BLUR = (0, .035, .10, .25, .50)  # m
fy, fx = np.fft.fftfreq(N, TILE / N)[:, None], np.fft.fftfreq(N, TILE / N)[None]  # waves per m


def load(k):
    im = Image.open(os.path.join(SRC, k + ".jpg")).convert("RGB")
    a = np.asarray(im, np.float32) / 255
    s = a.shape[0] // N
    return a.reshape(N, s, N, s, 3).mean((1, 3))


def over(a, f):
    return np.fft.ifft2(np.fft.fft2(a, axes=(0, 1)) * (f[..., None] if a.ndim == 3 else f), axes=(0, 1)).real


def low(a, size):  # only what is bigger than about `size` m. Wraps around, so the tile stays seamless
    return over(a, np.exp(-(fx ** 2 + fy ** 2) * size ** 2))


def smear(a, d):
    return over(a, np.broadcast_to(np.sinc(fy * d), (N, N))) if d else a


lin = lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
srgb = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-6) ** (1 / 2.4) - .055)


def save(name, a):
    if a.ndim == 2:
        a = np.dstack([a] * 3)
    Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(OUT, name + ".png"))


# The scan's cracks would come back every 3 m. They sit in two strips, those get whole asphalt from the strip between them.
raw = {k: load(k) for k in ("Diffuse", "AO", "nor_gl", "Rough")}
px = (np.arange(N) + .5) / N
for lo, hi, right, up in ((.055, .165, .125, .37), (.485, .835, -.325, .59)):  # from, to, where the whole piece is
    on = (np.clip((px - lo) / .012, 0, 1) * np.clip((hi - px) / .012, 0, 1))[None, :, None]
    for k, a in raw.items():
        raw[k] = a * (1 - on) + np.roll(a, (round(up * N), -round(right * N)), (0, 1)) * on
load = raw.get

c = lin(load("Diffuse")) * (.4 + .6 * load("AO"))
g = c.mean(2)
c = c / low(g, .45)[..., None]  # patches bigger than half a meter give the repeat away. Those come from the wear picture
c = c.mean(2, keepdims=True) * .7 + c * .3  # nearly neutral gray
c = np.minimum(c, 1 + 3.2 * c.mean(2).std())
c = c / c.mean((0, 1)) * lin(np.float32(.62))  # as bright as the old one, so Config.Wheat.Road still fits

n = load("nor_gl") * 2 - 1
xy = n[..., :2] / np.maximum(n[..., 2:], .2)
xy = xy - low(xy, .45)  # this tilt was the dark stripe
r = load("Rough")[..., 0]
r = r - low(r, .45)
q = np.random.default_rng(8).standard_normal((N, N))
blot = low(q, .16) - low(q, .5)  # polished and dull spots, or the sun lies on it like on plastic
r = .80 + r / r.std() * .06 + blot / blot.std() * .055
for i, d in enumerate(BLUR):
    save(f"wheat_asphalt{i}_color", srgb(smear(c, d)))
    s = smear(xy, d)
    s = s * (1 + .35 * min(i, 3))  # a little of the grain always stays, or the road turns to plastic
    q = np.dstack([s, np.ones((N, N))])
    q /= np.linalg.norm(q, axis=2, keepdims=True)
    save(f"wheat_asphalt{i}_normal", q / 2 + .5)
    save(f"wheat_asphalt{i}_rough", np.clip(smear(r, d), .52, .97))
    print(i, d, "color std", (srgb(smear(c, d)).mean(2).std() * 255).round(2), "normal std", (q[..., 1].std() * 127).round(2))
