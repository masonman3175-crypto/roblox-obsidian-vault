"""The middle wall (20 m long picture, one per 20 m piece) and the worn road line (36 m).
Big stains, so they still show when smeared. Writes Speed/maps/wall0-3.png, line.png and rail.png.
blender -b --factory-startup -P Speed/build_wall.py"""
import os
import bpy, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, LONG, TALL = 2048, 256, 20, 1.4
rng = np.random.default_rng(5)


def load(path):
    img = bpy.data.images.load(path)
    img.colorspace_settings.name = "Non-Color"
    w, h = img.size
    return np.array(img.pixels[:], np.float32).reshape(h, w, 4)


def save(name, a):
    if a.shape[2] == 3:
        a = np.dstack([a, np.ones(a.shape[:2])])
    img = bpy.data.images.new(name, a.shape[1], a.shape[0], alpha=True)
    img.alpha_mode = "CHANNEL_PACKED"
    img.pixels.foreach_set(np.clip(a, 0, 1).astype(np.float32).ravel())
    img.filepath_raw, img.file_format = os.path.join(HERE, "maps", name + ".png"), "PNG"
    img.save()


def linear(a):
    return np.where(a <= 0.04045, a / 12.92, ((np.maximum(a, 0) + 0.055) / 1.055) ** 2.4)


def screen(a):
    a = np.clip(a, 0, 1)
    return np.where(a <= 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055)


def smear(a, meters, d):
    f = np.fft.fftfreq(a.shape[1], 1 / a.shape[1]) * d / meters
    return np.fft.ifft(np.fft.fft(a, axis=1) * np.sinc(f)[None, :, None], axis=1).real


def wavy(w, waves):  # smooth, wraps around, about -1 to 1
    f = np.fft.rfftfreq(w, 1 / w)
    a = np.fft.irfft(np.fft.rfft(rng.standard_normal(w)) * np.exp(-(f / waves) ** 2) * (f > 0), w)
    return a / a.std() / 2


def fade(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# Our photo concrete, the real pores of it only: its own stains are flattened, the new ones are bigger
photo = linear(load(os.path.join(os.path.dirname(HERE), "Highway/maps/struct_wall.png"))[..., :3])
h, w = photo.shape[:2]
high = np.arange(H)[:, None] / H * TALL  # m from the foot
along = np.arange(W)[None] / W * LONG
yy = (np.arange(H) / H * TALL / 4 * h).astype(int) % h
xx = (np.arange(W) / W * 5 * w).astype(int) % w
grain = photo[yy[:, None], xx[None]].mean(2)
grain = grain / grain.mean()
grain = 1 + 0.55 * (grain - 1)

dark = np.ones((H, W))
for k in range(4):  # every 5 m cast on its own, so never quite the same gray
    dark[:, k * W // 4:(k + 1) * W // 4] *= (1.0, 0.9, 1.05, 0.95)[k]
dark *= 1 - 0.24 * np.clip(wavy(W, 5) + 0.2, 0, 1)[None]  # broad weathering
dark *= 1 - 0.06 * np.clip(wavy(W, 14), 0, 1)[None]
for k in range(4):  # dirt beside the joints
    d = np.abs((along - 0.02 - k * 5 + LONG / 2) % LONG - LONG / 2)
    dark *= 1 - (0.10 + 0.12 * rng.random()) * np.exp(-(d / rng.uniform(0.18, 0.4)) ** 2) * fade(high, -0.6, 1.3)
for _ in range(22):  # rain runs down from the top
    x, wide, deep = rng.uniform(0, LONG), rng.uniform(0.06, 0.26), rng.uniform(0.45, 1.25)
    d = np.abs((along - x + LONG / 2) % LONG - LONG / 2)
    dark *= 1 - rng.uniform(0.08, 0.24) * np.exp(-(d / wide) ** 2) * fade(high, TALL - deep - 0.25, TALL - deep + 0.35)
for _ in range(5):  # wide damp stains, big enough to see at 200 mph
    x, wide, deep = rng.uniform(0, LONG), rng.uniform(0.5, 1.3), rng.uniform(0.7, 1.3)
    d = np.abs((along - x + LONG / 2) % LONG - LONG / 2) * (1 + 0.25 * wavy(W, 30)[None])
    dark *= 1 - rng.uniform(0.16, 0.3) * fade(d, wide, wide * 0.4) * fade(high, TALL - deep - 0.2, TALL - deep + 0.3)
for _ in range(4):  # tires that rubbed along it
    x, long, y = rng.uniform(0, LONG), rng.uniform(1.2, 4.5), rng.uniform(0.42, 0.62)
    d = np.abs((along - x + LONG / 2) % LONG - LONG / 2)
    rub = fade(d, long / 2, long / 2 * 0.4) * np.exp(-((high - y - 0.02 * wavy(W, 20)[None]) / 0.045) ** 2)
    dark *= 1 - rng.uniform(0.25, 0.42) * rub
foot = 0.42 + 0.07 * wavy(W, 9)[None]  # the lowest 25 cm of the mesh is under the road
dark *= 1 - 0.36 * fade(high, foot + 0.16, foot - 0.12)
dark *= 1 + 0.09 * fade(high, TALL - 0.07, TALL - 0.04)
wall = (0.32 * grain * dark)[..., None] * np.array([1.0, 0.985, 0.95])
mud = np.array([0.15, 0.13, 0.10])
m = (0.35 * fade(high, foot + 0.05, foot - 0.15))[..., None]
wall = wall * (1 - m) + mud * m
for k in range(4):
    d = np.abs((along - 0.02 - k * 5 + LONG / 2) % LONG - LONG / 2)
    wall *= (1 - 0.72 * fade(d, 0.02, 0.008))[..., None] * np.ones((H, 1, 1))
save("wall0", screen(wall))
for i, d in enumerate((0.1, 0.35, 1.2), 1):
    save(f"wall{i}", screen(smear(wall, LONG, d)))

# ---- the road line: 36 m long, 0.15 m wide. White, the game colors it. ----
W, H = 2048, 32
worn = np.clip(0.55 + 0.35 * wavy(W, 6) + 0.3 * wavy(W, 40), 0, 1)[None]
chips = np.array([[wavy(W, 400)] for _ in range(H)])[:, 0]
for _ in range(2):
    chips = (chips + np.roll(chips, 1, 0) + np.roll(chips, -1, 0)) / 3
edge = np.minimum(np.arange(H), H - 1 - np.arange(H))[:, None] / H * 0.15 + 0.006 * wavy(W, 250)[None]
alpha = fade(edge, 0.001, 0.009) * (1 - 0.75 * fade(chips / chips.std() * 0.5 - 1.15 + 0.5 * worn, 0, 0.25))
alpha *= 1 - 0.18 * worn
tone = 1 - 0.09 * np.clip(0.5 + wavy(W, 9), 0, 1)[None] + 0.03 * chips / chips.std()
line = np.dstack([tone] * 3 + [alpha])
line = smear(line, 36, 0.12)  # nobody rides slow enough to see single chips
save("line", line)
# ---- guardrail steel, 2 m tile: dull zinc, smeared along the rail so no grain is seen when it rushes past ----
steel = linear(load(os.path.join(os.path.dirname(HERE), "Highway/maps/struct_steel.png"))[..., :3]).mean(2)
steel = steel / steel.mean()
steel = 1 + 1.2 * (smear(steel[..., None], 2, 0.9)[..., 0] - 1)
save("rail", screen((0.42 * steel)[..., None] * np.array([0.97, 1.0, 1.03])))
print("LINE cover", alpha.mean(), "WALL mean", screen(wall).mean((0, 1)) * 255)
