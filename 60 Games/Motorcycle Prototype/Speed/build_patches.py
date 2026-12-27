"""What makes the roadside uneven: faded straw, dark olive, bare dirt and shadow, laid over the ground beside the road.
14.5 m across (left = the rail) and 36 m along (up), repeats along the road. 0 = standing still, 1 and 2 = rushing past.
uv run --with pillow --with numpy python Speed/build_patches.py"""
import os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, WIDE, LONG = 512, 1024, 14.5, 36
rng = np.random.default_rng(8)
fx, fy = np.fft.fftfreq(W, WIDE / W)[None], np.fft.fftfreq(H, LONG / H)[:, None]


def noise(size, tilt=2.2, stretch=1):  # blobs of about `size` m, longer along the road by `stretch`
    a = np.fft.ifft2(np.fft.fft2(rng.standard_normal((H, W))) / (1 + (np.hypot(fx, fy * stretch) * size) ** tilt)).real
    return (a - a.mean()) / a.std()


def step(a, lo, hi):
    t = np.clip((a - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def linear(a):
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def screen(a):
    a = np.clip(a, 0, 1)
    return np.where(a <= 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055)


x = (np.arange(W) + 0.5)[None] / W * WIDE  # m from the asphalt
photo = linear(np.asarray(Image.open(os.path.join(HERE, "maps", "dry0_color.png")).convert("RGB")) / 255.0).mean(2)
fine = photo[(np.arange(H) * LONG / H / 2 * 1024).astype(int) % 1024][:, (np.arange(W) * WIDE / W / 2 * 1024).astype(int) % 1024]
fine = fine / fine.mean()
rail = np.exp(-((x - 0.7) / 0.8) ** 2)  # nobody mows under the rail, and dirt collects there
c, al = np.zeros((H, W, 3)), np.zeros((H, W, 1))
for color, much, field in (  # color, how solid, where
    ((132, 118, 90), 0.62, step(noise(3.2) + 0.35 * noise(0.5), 0.1, 1.3)),
    ((73, 68, 47), 0.60, step(noise(2.6) + 0.35 * noise(0.45) + 0.5 * rail, 0.35, 1.5)),
    ((80, 67, 53), 0.80, step(noise(1.7) + 0.45 * noise(0.3) + 0.6 * rail, 1.05, 1.9)),
    ((40, 37, 28), 0.50, step(noise(0.9) + 0.3 * noise(0.25), 1.0, 2.2)),
):
    a = (much * field)[..., None]
    k = linear(np.array(color) / 255) * np.clip(1 + 0.9 * (fine - 1), 0.4, 1.8)[..., None]
    c, al = k * a + c * (1 - a), a + al * (1 - a)
al = al * (step(x, 0, 0.35) * step(-x, -14.3, -11.5))[..., None]


def save(name, c, al):
    full = c.sum((0, 1)) / al.sum()
    rgb = np.where(al > 0.02, c / np.maximum(al, 0.02), full)
    Image.fromarray((np.dstack([screen(rgb), np.clip(al, 0, 1)]) * 255).round().astype(np.uint8)).save(os.path.join(HERE, "maps", name + ".png"))


base = c / np.maximum(al / np.maximum((step(x, 0, 0.35) * step(-x, -14.3, -11.5))[..., None], 1e-6), 1e-6) * al  # colors times see-through
save("patch0", base, al)
for i, d in ((1, 0.35), (2, 1.2)):
    slide = lambda a: np.fft.ifft(np.fft.fft(a, axis=0) * np.sinc(fy * d)[..., None], axis=0).real
    q, a = slide(base), np.clip(slide(al), 0, 1)
    # Single stems and gaps leave thin lines of uneven length. They keep it grass and not carpet.
    line = (noise(0.10, 3, 14 * d) + 0.6 * noise(0.35, 3, 8 * d))[..., None] / 1.2
    edge = (step(x, 0, 0.35) * step(-x, -14.3, -11.5))[..., None]
    dark, pale = np.clip(-line - 0.25, 0, 1.6) * 0.30 * edge, np.clip(line - 0.25, 0, 1.6) * 0.26 * edge
    for color, k in (((44, 42, 29), dark), ((136, 122, 92), pale)):
        q, a = linear(np.array(color) / 255) * k + q * (1 - k), k + a * (1 - k)
    save(f"patch{i}", q, a)
