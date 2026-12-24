"""Damp road: one long see-through picture over the asphalt, wet parts dark and smooth, dry parts left alone.
Also a duller roughness for the asphalt itself, so the dry parts really look dry. No standing water.
blender -b --factory-startup -P Road/build_wet.py"""
import os, bpy, numpy as np

MAPS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "maps")
WIDE, LONG = 18.25, 108.0  # m, one side of the highway. 108 fits 5 times in the 540 m loop
N = 1024
BASE = 0.0866  # how bright the finished asphalt is, linear
rng = np.random.default_rng(5)
u, v = (np.arange(N) + 0.5) / N * WIDE, (np.arange(N) + 0.5) / N * LONG  # u = m from the middle barrier


def noise(across, along):  # wraps around, average 0, spread 1
    fx, fy = np.fft.fftfreq(N, WIDE / N)[None], np.fft.fftfreq(N, LONG / N)[:, None]
    n = np.fft.ifft2(np.fft.fft2(rng.standard_normal((N, N))) * np.exp(-((fx * across) ** 2 + (fy * along) ** 2) * 2)).real
    return (n - n.mean()) / n.std()


def step(a, lo, hi):
    t = np.clip((a - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def save(name, rgb, alpha=None):
    if rgb.ndim == 2:
        rgb = np.dstack([rgb] * 3)
    h, w = rgb.shape[:2]
    a = np.dstack([rgb, np.ones((h, w)) if alpha is None else alpha])
    img = bpy.data.images.new(name, w, h, alpha=True)
    img.alpha_mode = "CHANNEL_PACKED"
    img.pixels.foreach_set(np.clip(a, 0, 1).astype(np.float32).ravel())
    img.filepath_raw, img.file_format = os.path.join(MAPS, name + ".png"), "PNG"
    img.save()


# ---- how wet: 0 dry, 1 dark and damp ----
tracks = sum(np.exp(-((u - c - side) / 0.42) ** 2) for c in (2.55, 6.0, 9.7, 13.35) for side in (-0.8, 0.8))
lanes = np.interp(u, (0, 1.0, 4.0, 4.5, 7.5, 8.0, 11.2, 11.7, 15.0, 15.6, 18.25), (0.2, 0, 0, 0.05, 0.05, -0.04, -0.04, 0.08, 0.08, 0.22, 0.3))
wet = 0.36 + 0.17 * noise(1.1, 14) + 0.13 * noise(3.5, 30) + 0.05 * noise(0.12, 0.9) + 0.13 * tracks[None] + lanes[None]
wet = step(wet, 0.12, 0.95)
# The dark spots Cade likes: along the wheel tracks and the shoulder, 3 to 13 m long.
near = np.clip(tracks + step(u, 14.8, 15.6), 0, 1)
spots = step(noise(0.55, 5) + 0.25 * noise(0.15, 1.2), 0.7, 2.3) * near[None]
wet = np.maximum(wet, spots)

rough = np.interp(wet, (0, 0.5, 1), (0.80, 0.4, 0.16))  # Astra's 0.55 and 0.38 hardly showed, the dry road shows through the picture
alpha = 0.8 * wet + 0.08 * spots
bright = np.interp(wet, (0, 0.5, 1), (1, 0.87, 0.77)) * (1 - 0.35 * spots)  # Astra's 0.9 and 0.82 were too faint to notice
c = np.clip(BASE * (bright - (1 - alpha)) / np.maximum(alpha, 0.05), 0.004, BASE)
c = np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
save("wet_color", np.dstack([c * 1.01, c, c * 0.99]), alpha)
save("wet_rough", rough)
print("WET average", wet.mean().round(2), "dry part", (wet < 0.15).mean().round(2), "soaked part", (wet > 0.8).mean().round(2), "spots", (spots > 0.5).mean().round(3))

for src, name in ((("maps", "asphalt_rough"), "dry_rough"), (("..", "Speed", "maps", "asphalt_blur_rough"), "dry_blur_rough")):
    img = bpy.data.images.load(os.path.abspath(os.path.join(MAPS, "..", *src) + ".png"))
    img.colorspace_settings.name = "Non-Color"
    r = np.array(img.pixels[:], np.float32).reshape(img.size[1], img.size[0], 4)[..., 0]
    save(name, r - r.mean() + 0.80)

