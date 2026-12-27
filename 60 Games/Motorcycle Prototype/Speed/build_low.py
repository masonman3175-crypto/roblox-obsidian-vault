"""Ground pictures for Outskirts that still look right on Roblox's lowest graphics (2026-12-27).
There the sky's reflection on the ground is gone and pictures get blurry: dark blotches turn into long streaks and
the grass turns orange. So: blotches evened out, a bit grayer. uv run --with pillow --with numpy python Speed/build_low.py"""
import os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
FROM, OUT = os.path.join(HERE, "..", "Roadside", "maps"), os.path.join(HERE, "maps")
METERS = 2  # one picture on the ground
EVEN, BLOTCH = 0.85, 0.10  # how much of the blotches goes, and from which size on (m)
GRAY = 0.30


def linear(a):
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def screen(a):
    a = np.clip(a, 0, 1)
    return np.where(a <= 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055)


def smear(a, d):  # d meters along the road, wraps around
    f = np.fft.fftfreq(a.shape[0]) * a.shape[0] * d / METERS
    return np.fft.ifft(np.fft.fft(a, axis=0) * np.sinc(f)[:, None, None], axis=0).real


def even(a):
    light = a.mean(2)
    fy, fx = (np.fft.fftfreq(n) * n / METERS for n in light.shape)
    soft = np.fft.ifft2(np.fft.fft2(light) * np.exp(-2 * (np.pi * BLOTCH) ** 2 * (fy[:, None] ** 2 + fx[None] ** 2))).real
    a = a * ((light.mean() / soft) ** EVEN)[..., None]
    a = a + GRAY * (a.mean(2, keepdims=True) - a)
    return a * light.mean() / a.mean()  # as bright as before


a = even(linear(np.asarray(Image.open(os.path.join(FROM, "grass_color.png")).convert("RGB")) / 255.0))
for i, d in ((0, 0), (2, 0.35), (3, 1.2)):
    Image.fromarray((screen(smear(a, d) if d else a) * 255).round().astype(np.uint8)).save(os.path.join(OUT, f"dry{i}_color.png"))
