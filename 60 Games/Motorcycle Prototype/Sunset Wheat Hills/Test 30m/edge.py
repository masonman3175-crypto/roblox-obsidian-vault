"""Pictures of the crumbled road edge and of the wear on the asphalt, for the 30 m test.
uv run --with pillow --with numpy python edge.py <folder with rocky_trail_*.jpg> <farm_soil_col.jpg>
Edge: asphalt -> broken stones -> gravel and dust -> dry dirt. 7.5 m x 2.6 m each (Roblox shrinks anything longer than 1024). Scans: Poly Haven Rocky Trail and Farm Soil (CC0) and our asphalt."""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import LONG, edge, wave

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "maps")
H, WD = 4096, 512  # along, across
D0, D1 = -.35, 2.25
lin = lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
srgb = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-6) ** (1 / 2.4) - .055)


def load(p):
    return np.asarray(Image.open(p).convert("RGB"), np.float32) / 255


def tiled(a, size, d, y, off=0.0):  # size m per tile
    h, w = a.shape[:2]
    return a[(np.floor((-y / size) * h).astype(int)) % h, (np.floor((d / size + off) * w).astype(int)) % w]


rng = np.random.default_rng(4)


def noise(size, seed, stretch=1.0):  # smooth random picture that repeats along the road
    q = np.random.default_rng(seed).standard_normal((H, WD * 2))
    fy, fx = np.fft.fftfreq(H, LONG / H)[:, None], np.fft.fftfreq(WD * 2, (D1 - D0) / WD)[None]
    a = np.fft.ifft2(np.fft.fft2(q) * np.exp(-((fy * size * stretch) ** 2 + (fx * size) ** 2) * 2)).real[:, :WD]
    return (a - a.mean()) / a.std()


def st(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def write(name, a):
    Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(OUT, name + ".png"))


src, soilp = sys.argv[1:3]
asph, asphn = load(f"{OUT}/wheat_asphalt0_color.png"), load(f"{OUT}/wheat_asphalt0_normal.png")
rock, rockn = load(f"{src}/rocky_trail_Diffuse.jpg"), load(f"{src}/rocky_trail_nor_gl.jpg")
soil = load(soilp)[::2, ::2]
y = ((np.arange(H) + .5) / H * LONG)[:, None] * np.ones((1, WD))
d = (D0 + (np.arange(WD) + .5) / WD * (D1 - D0))[None] * np.ones((H, 1))
ROAD = lin(np.float32(102 / 255)) * np.array((1, .98, 1.04))  # Config.Wheat.Road
for side, letter in ((1, "R"), (-1, "L")):
    s = 100 * (side + 2)
    line = edge(y[:, 0], side)[:, None]
    fine, mid, big = noise(.018, s + 1), noise(.09, s + 2), noise(.5, s + 3, .5)
    a = lin(tiled(asph, 3.0, d + 6.3, y)) * ROAD
    out = d - line  # m past the end of the asphalt
    old = st(-.30, -.02, out + .05 * mid)  # paler and dustier toward the edge
    dust = np.array((.170, .140, .108))
    a = a * (1 + .35 * old[..., None])
    into = np.clip(.11 + .09 * big + .05 * mid, .015, .34)  # how far dust comes onto the road
    k = (st(-1, 0, out / into + .35 * fine) * .62)[..., None]
    a = a * (1 - k) + dust * (.7 + .6 * lin(tiled(rock, 1.6, d, y)).mean(-1, keepdims=True) / .15) * k
    crumb = st(-.05, .0, out + .012 * fine)[..., None]  # broken, darker, stony lip
    r = lin(tiled(rock, 1.5, d, y, .37))
    r = r.mean(-1, keepdims=True) * .55 + r * .45  # grayer stones: they come from the road
    gray = r * np.array((1.0, .93, .86)) * .78
    a = a * (1 - crumb) + gray * crumb
    lip = np.exp(-((out - .012) / .016) ** 2)[..., None]
    a = a * (1 - .38 * lip * np.clip(.5 + .5 * mid + .3 * fine, 0, 1)[..., None])
    dirt = lin(tiled(rock, 2.1, d, y, .11)) 
    dirt = (dirt.mean(-1, keepdims=True) * .45 + dirt * .55) * np.array((.76, .69, .62))
    k = st(.18, .62, out + .10 * big + .05 * mid)[..., None]
    a = a * (1 - k) + dirt * k
    dark = lin(tiled(soil, 2.0, d, y, .2)) 
    dark = (dark.mean(-1, keepdims=True) * .4 + dark * .6) * np.array((1.15, 1.12, 1.08)) + .008
    k = st(.75, 1.7, out + .22 * big + .07 * mid)[..., None]
    a = a * (1 - k) + dark * k
    shade = st(.80, 1.55, d + .10 * big + .05 * mid)  # the wheat keeps the light out
    a = a * (1 - .42 * shade)[..., None]
    damp = np.exp(-((d - .88) / .22) ** 2)  # the bottom of the ditch
    a = a * (1 - .22 * damp)[..., None] * (1 + .10 * np.clip(mid, -2, 2) * st(0, .2, out))[..., None]
    na, nr = tiled(asphn, 3.0, d + 6.3, y) * 2 - 1, tiled(rockn, 1.5, d, y, .37) * 2 - 1
    n = na * (1 - crumb) + nr * crumb
    n[..., :2] *= (1 - .45 * st(.75, 1.7, out))[..., None]
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    rough = np.clip(.82 + .05 * mid, .6, .95) * (1 - crumb[..., 0]) + .90 * crumb[..., 0] + .12 * old * (1 - crumb[..., 0])
    f = np.abs(np.fft.fftfreq(H, LONG / H))[:, None, None]  # the same, smeared 1.2 m along the road, for speed
    gone = np.fft.ifft(np.fft.fft(a, axis=0) * np.sinc(f * 1.2) * np.exp(-(f * .35) ** 2 * 6), axis=0).real
    fx = np.fft.fftfreq(WD, (D1 - D0) / WD)[None, :, None]
    soft_ = np.fft.ifft(np.fft.fft(gone, axis=1) * np.exp(-(fx * .06) ** 2 * 6), axis=1).real
    gone = np.maximum(soft_ + (gone - soft_) * 3 + soft_ * (.10 * noise(.012, s + 5, 160))[..., None], .004)  # single stones leave thin lines
    half = np.fft.ifft(np.fft.fft(a, axis=0) * np.sinc(f * .3) * np.exp(-(f * .09) ** 2 * 6), axis=0).real  # and 0.3 m, for in between
    for part in range(4):  # row 0 of a picture = its far end
        cut = slice(part * H // 4, (part + 1) * H // 4)
        flip = lambda q: q[cut][::-1]
        write(f"edge_{letter}{part}_color", srgb(flip(a)))
        write(f"edge_{letter}{part}_fast", srgb(flip(gone))[::4, ::2])
        write(f"edge_{letter}{part}_mid", srgb(flip(half))[::2])
        write(f"edge_{letter}{part}_normal", flip(n) / 2 + .5)
        write(f"edge_{letter}{part}_rough", flip(rough))

# ---- wear on the asphalt, 12.6 x 30 m, laid over it. See-through where nothing happened ----
h, w = 2048, 1024
x = ((np.arange(w) + .5) / w - .5) * 12.6
yy = ((np.arange(h) + .5) / h * LONG)[:, None]


def soft(size, seed, stretch=1.0):
    q = np.random.default_rng(seed).standard_normal((h, w))
    fy, fx = np.fft.fftfreq(h, LONG / h)[:, None], np.fft.fftfreq(w, 12.6 / w)[None]
    a = np.fft.ifft2(np.fft.fft2(q) * np.exp(-((fy * size * stretch) ** 2 + (fx * size) ** 2) * 2)).real
    return a / a.std()


X = np.broadcast_to(x, (h, w))
paths = np.zeros((h, w))
for i, c in enumerate((-2.63, -1.07, 1.07, 2.63)):
    paths = np.maximum(paths, np.exp(-((X - c - .09 * wave(yy, 60 + i, 4)) / .24) ** 2) * (.72 + .28 * wave(yy, 70 + i, 6)))
blot, small = soft(1.1, 5, 2.5), soft(.12, 6)
grit = soft(.03, 7)
black = .17 * paths + .07 * np.clip(blot, 0, 2) + .035 * np.clip(small, 0, 2) + .02 * np.clip(grit, 0, 2)
dusty = st(3.8, 6.3, np.abs(X) + .45 * blot + .12 * small)
white = .05 * np.clip(-blot, 0, 2) + dusty * (.17 + .05 * small + .05 * grit) + .05 * st(.7, 0, np.abs(X)) * np.clip(1 + small, 0, 2)


def box(cx, cy, wide, long, seed):  # a repaired patch with an uneven outline, and the tar around it. m inside its edge
    e = .02 * soft(.35, seed)
    return np.minimum(wide / 2 - np.abs(X - cx), long / 2 - np.abs(yy - cy)) + e


p = box(2.35, 15.2, 1.1, 2.8, 8)
black = np.maximum(black, st(0, .015, p) * (.24 + .03 * small))
tar = np.exp(-(p / .020) ** 2) * .62
crack = 3.0 + .30 * wave(yy, 81, 6) + .06 * wave(yy, 82, 60, 2)  # one sealed crack, slowly wandering over the rider's lane
on = st(17.5, 18.5, yy) * (1 - st(27, 28.5, yy))
tar = np.maximum(tar, np.exp(-((X - crack + (yy - 23) * .17) / .017) ** 4) * .66 * on)
cross = 9.2 + .22 * wave(X * 2.4, 83, 7) + .05 * wave(X * 2.4, 84, 60, 2)
tar = np.maximum(tar, np.exp(-((yy - cross) / .012) ** 2) * .45 * st(-3.7, -3.2, X) * (1 - st(.6, 1.2, X)))
black = np.maximum(black, tar)
for i in range(16):  # old oil spots, most of them in the middle of a lane
    q = np.random.default_rng(90 + i)
    cx, cy, r = q.choice((-1.85, 1.85)) + q.normal(0, .25), q.uniform(1, 29), q.uniform(.05, .2)
    black = np.maximum(black, .15 * np.exp(-(((X - cx) ** 2 + ((yy - cy) / 1.5) ** 2) / r ** 2) ** 1.5))
net = black - white * (tar < .2)
alpha = np.clip(np.abs(net), 0, .8)
c = np.where((net >= 0)[..., None], np.array((.055, .052, .055)), np.array((.62, .57, .50)))
write("wear", np.dstack([c, alpha])[::-1])

# ---- worn paint, 0.17 m wide, 15 m long. White: the game gives it its color ----
h, w = 2048, 64
q = np.random.default_rng(12)
fy, fx = np.fft.fftfreq(h, 15 / h)[:, None], np.fft.fftfreq(w, .17 / w)[None]
f = lambda size: (lambda a: a / a.std())(np.fft.ifft2(np.fft.fft2(q.standard_normal((h, w))) * np.exp(-((fy * size) ** 2 + (fx * size) ** 2) * 2)).real)
fine, mid, long = f(.006), f(.03), f(.9)
xx = np.abs((np.arange(w) + .5) / w - .5) * .17
inside = np.clip((.065 + .0035 * mid[:, :1] + .002 * fine - xx) / .003, 0, 1)
gone = st(1.75, 2.1, .75 * fine + .55 * mid + .85 * np.clip(long[:, :1], 0, 2))
print("paint gone: %.1f%%" % (100 * gone[:, 14:50].mean()))
shade = np.clip(.90 + .05 * mid + .05 * fine, .6, 1)
write("paint", np.dstack([shade, shade, shade, inside * (1 - .92 * gone)]))
