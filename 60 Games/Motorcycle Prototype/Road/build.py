# blender -b --factory-startup -P build.py -- <folder with the 2k clean_asphalt diff, ao, nor_gl, rough jpgs>
import bpy, numpy as np, os, sys

SRC = sys.argv[sys.argv.index("--") + 1]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "maps")
N, TILE, MACRO = 1024, 2.0, 112.0  # pixels, m per asphalt tile, m per streak tile
rng = np.random.default_rng(7)
fy, fx = np.fft.fftfreq(N)[:, None], np.fft.fftfreq(N)[None, :]


def load(kind):
    img = bpy.data.images.load(os.path.join(SRC, f"clean_asphalt_{kind}_2k.jpg"))
    img.colorspace_settings.name = "Non-Color"  # raw pixel values
    a = np.array(img.pixels[:], np.float32).reshape(2 * N, 2 * N, 4)[..., :3]
    return a.reshape(N, 2, N, 2, 3).mean((1, 3))


def save(name, a):
    if a.ndim == 2:
        a = np.dstack([a, a, a])
    if a.shape[2] == 3:
        a = np.dstack([a, np.ones((N, N))])
    img = bpy.data.images.new(name, N, N, alpha=True)
    img.pixels.foreach_set(np.clip(a, 0, 1).astype(np.float32).ravel())
    img.filepath_raw, img.file_format = os.path.join(OUT, name + ".png"), "PNG"
    img.save()


def noise(size, across, along):  # seamless; feature size in m
    k = N / size
    n = np.fft.ifft2(np.fft.fft2(rng.standard_normal((N, N))) * np.exp(-((fx * k * across) ** 2 + (fy * k * along) ** 2))).real
    return (n - n.mean()) / n.std()


# Roblox has no depth or AO slot, so the shadows between the stones go into the color.
color = load("diff") * load("ao")
lum = color @ np.array([0.2126, 0.7152, 0.0722])
low = np.fft.ifft2(np.fft.fft2(lum) * np.exp(-(fx**2 + fy**2) * (0.4 * N / TILE) ** 2)).real
print("SCAN average:", (color.mean((0, 1)) * 255).round(), "big blotches:", (low.std() * 255).round(2), "grain:", ((lum - low).std() * 255).round(2))
# Even out blotches over 40 cm (they give the repeat away), then lift to a light neutral grey. The game tints it down.
flat = color / low[..., None] * 0.62
flat = flat.mean(2, keepdims=True) * 0.65 + flat * 0.35
# Tone down the scan's white scratch, it would show as a stripe every 2 m.
g = flat.mean(2)
near = np.fft.ifft2(np.fft.fft2(g) * np.exp(-(fx**2 + fy**2) * (0.025 * N / TILE) ** 2)).real / g.mean()
flat *= np.minimum(1, 1.025 / near)[..., None]
flat = np.minimum(flat, g.mean() + 2.2 * g.std())
save("asphalt_color", flat / flat.mean((0, 1)) * 0.62)
save("asphalt_normal", load("nor_gl"))
save("asphalt_rough", load("rough")[..., 0])
print("ROUGH average:", load("rough")[..., 0].mean().round(3))

# Faint long wear streaks down the road plus soft patches.
m = noise(MACRO, 0.9, 40) * 0.6 + noise(MACRO, 5, 9) * 0.5
c = np.where(m > 0, 0.62, 0.05)
save("road_streaks", np.dstack([c, c, c, np.clip(np.abs(m) * 0.09, 0, 0.2)]))
