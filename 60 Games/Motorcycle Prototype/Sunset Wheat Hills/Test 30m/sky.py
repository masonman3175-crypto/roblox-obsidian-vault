"""The sunset sky: a real photo of a real sunset, so the light in the clouds is right. Both from Poly Haven, 8k, CC0.
uv run --with opencv-python-headless --with numpy python sky.py <fire|heavy> <the_sky_is_on_fire.hdr | kloppenheim_06_puresky.hdr>
Turned until its brightest spot is where the game's sun is. Our own hazy hills hide the real horizon.
Makes sky/<name>/Skybox<Ft Bk Lf Rt Up Dn>.png and rider.jpg (the view from the seat)."""
import os, sys
import cv2, numpy as np

NAME = sys.argv[1]
# mirror, how much darker the dark parts get, colorfulness, tint, brightness, how far to stretch the sky down over buildings
MIRROR, PUNCH, RICH, TINT, LIGHT, COVER = {
    "fire": (True, .62, 1.22, (1.20, .955, .76), .125, True),
    "heavy": (False, .40, 1.25, (1.34, .93, .80), .150, False),
}[NAME]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sky", NAME)
os.makedirs(OUT, exist_ok=True)
FACE = 1024
SUN = (-17, 6.5)  # degrees right of straight ahead, degrees up
w, h = 8192, 2048  # the upper half
a = cv2.imread(sys.argv[2], cv2.IMREAD_UNCHANGED)[..., ::-1].astype(np.float32)
assert a.shape[:2] == (4096, 8192)
a = a[:2560, ::-1] if MIRROR else a[:2560]
LUM = np.array((.21, .72, .07), np.float32)
L = cv2.GaussianBlur(np.minimum(a @ LUM, 60), (0, 0), 14)[:2100]
i, j = np.unravel_index(L.argmax(), L.shape)
print("brightest spot was", round(90 - i / 4096 * 180, 1), "degrees up")
a = np.roll(a, round(w * (.5 + SUN[0] / 360)) - j, 1)

up = (90 - (np.arange(h) + .5) / h * 90)[:, None]  # row 0 = straight up
az = (((np.arange(w) + .5) / w - .5) * 360)[None]
start = 1.2 * np.ones_like(az)  # degrees. The photo's horizon goes under our hills
if COVER:  # behind you there are buildings: the sky above them is stretched down over them
    tall = ((-180, 15), (-125, 15), (-112, 11), (-86, 0), (52, 0), (82, 9.5), (118, 14), (131, 28.5), (151, 28.5), (168, 15), (180, 15))  # degrees: what stands there
    soft = np.interp(az[0], *zip(*tall))
    k = np.hanning(401)
    start = start + np.maximum(np.convolve(np.concatenate([soft[-200:], soft, soft[:200]]), k / k.sum(), "valid"), 0)[None]
yy = (90 - (start + np.maximum(up, 0) * (90 - start) / 90)) / 180 * 4096
yy = np.broadcast_to(yy, (h, w)).astype(np.float32)
sky = cv2.remap(a, np.broadcast_to(np.arange(w, dtype=np.float32), (h, w)).copy(), yy.copy(), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)

def st(p, q, v):
    t = np.clip((v - p) / (q - p), 0, 1)
    return t * t * (3 - 2 * t)

e, r, se = np.radians(up), np.radians(az - SUN[0]), np.radians(SUN[1])
ang = np.degrees(np.arccos(np.clip(np.sin(e) * np.sin(se) + np.cos(e) * np.cos(se) * np.cos(r), -1, 1))).astype(np.float32)

# Exposure and mood: dark cloud bodies, the light itself stays as it was photographed.
sky = np.minimum(sky, 80)
view = (slice(1250, 1960), slice(w // 2 - 1300, w // 2 + 1300))
sky = sky / np.median((sky @ LUM)[view])
sky = sky * np.maximum(sky @ LUM, 1e-3)[..., None] ** PUNCH
g = (sky @ LUM)[..., None]
sky = np.maximum(g + (sky - g) * RICH, 0) * np.array(TINT, np.float32) * LIGHT
g = (sky @ LUM)[..., None]
sky = sky / (1 + .55 * g)  # the brightest parts keep their color and shape
hot = np.clip((g - .6) / 2.5, 0, 1)
sky = sky * (1 - hot * .7) + (g / (1 + .55 * g)) * np.array((1.35, .92, .52), np.float32) * hot * .7
sky += (.30 * np.exp(-(ang / 6) ** 1.2) + .05 * np.exp(-(ang / 20) ** 1.4))[..., None] * np.array((1.5, .74, .27), np.float32)

def ridge(seed, high):
    q = np.random.default_rng(seed)
    t = np.radians(az)
    return high * (1 + sum(q.uniform(.25, .55) / k ** .6 * np.sin(k * t + q.uniform(0, 6.28)) for k in (2, 3, 5, 8, 13, 21)))

near = np.exp(-(ang / 55) ** 1.5)[..., None]
haze = np.array((.95, .46, .20), np.float32) * near * .8 + np.array((.17, .11, .13), np.float32) * (1 - near)
low = np.exp(-up / 2.6)[..., None] * .6
sky = sky * (1 - low) + haze * low
for seed, high, mix in ((1, 2.6, .72), (2, 1.6, .46), (3, .8, .25)):  # back to front, how much haze is over it
    on = st(-.05, .05, ridge(seed, high) - up)[..., None]
    sky = sky * (1 - on) + (haze * mix * .8 + np.array((.14, .085, .07), np.float32) * (1 - mix)) * on
x = np.clip((sky * (2.51 * sky + .03)) / (sky * (2.43 * sky + .59) + .14), 0, 1) ** (1 / 2.2)
pano = np.empty((2 * h, w, 3), np.float32)
pano[:h] = x
down = np.linspace(0, 90, h)[:, None, None]
pano[h:] = x[-1:] * (1 - st(0, 7, down)) + np.array((.33, .24, .19), np.float32) * st(0, 7, down)
pano = np.concatenate([pano[:, -8:], pano, pano[:, :8]], 1)

def look(d, soft=True):
    d = d / np.linalg.norm(d, axis=2, keepdims=True)
    px = ((np.degrees(np.arctan2(d[..., 0], d[..., 2])) / 360 + .5) % 1) * w - .5 + 8
    py = np.clip((90 - np.degrees(np.arcsin(np.clip(d[..., 1], -1, 1)))) / 180 * 2 * h - .5, 0, 2 * h - 1)
    return cv2.remap(pano, px.astype(np.float32), py.astype(np.float32), cv2.INTER_LINEAR)

def flat(turn):
    t = np.radians(turn)
    return np.array([np.sin(t), 0, np.cos(t)])

def save(name, rgb, *more):
    cv2.imwrite(os.path.join(OUT, name), (np.clip(rgb, 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8), *more)

UP = np.array([0., 1, 0])  # the same faces as sky_faces.py
FACES = {n: (flat(A - 90), flat(A), UP) for n, A in (("Rt", 0), ("Ft", 90), ("Lf", 180), ("Bk", 270))}
FACES["Up"], FACES["Dn"] = (UP, flat(0), flat(90)), (-UP, flat(0), flat(-90))
F = {}
for n, (f, rt, upw) in FACES.items():
    k = 2  # drawn twice as big, then averaged, so nothing flickers
    q = np.linspace(-1, 1, FACE)
    s = .5 / FACE
    U, V = np.meshgrid(q, -q)
    F[n] = sum(look(f + np.clip(U + dx, -1, 1)[..., None] * rt + np.clip(V + dy, -1, 1)[..., None] * upw) for dx in (-s, s) for dy in (-s, s)) / 4
    save(f"Skybox{n}.png", F[n])
T, D, L_, R = (lambda c: c[0]), (lambda c: c[-1]), (lambda c: c[:, 0]), (lambda c: c[:, -1])
PAIRS = [("Ft", L_, "Rt", R, 1), ("Ft", R, "Lf", L_, 1), ("Lf", R, "Bk", L_, 1), ("Bk", R, "Rt", L_, 1),
         ("Up", T, "Lf", T, -1), ("Up", D, "Rt", T, 1), ("Up", L_, "Bk", T, 1), ("Up", R, "Ft", T, -1),
         ("Dn", T, "Rt", D, 1), ("Dn", D, "Lf", D, -1), ("Dn", L_, "Bk", D, -1), ("Dn", R, "Ft", D, 1)]
print("WORST SEAM", max(float(np.abs(p(F[m]) - q(F[n])[::s]).max()) * 255 for m, p, n, q, s in PAIRS))
yy, xx = np.meshgrid(np.linspace(1, -1, 810), np.linspace(-1.6, 1.6, 1296), indexing="ij")
f, p = np.tan(np.radians(48)), np.radians(-13)
save("rider.jpg", look(np.stack([xx * f, yy * f * np.cos(p) + np.sin(p), np.cos(p) - yy * f * np.sin(p)], -1)))
save("all_around.jpg", cv2.resize(pano[:h + 100, 8:-8], (2400, 630), interpolation=cv2.INTER_AREA))
v = (x[900:1900] @ LUM).ravel() * 255
print("dark, middle, bright:", np.percentile(v, (5, 50, 95)).round())
if os.environ.get("PANO"):  # for the previews in look.py
    cv2.imwrite(os.environ["PANO"], (np.clip(cv2.resize(pano[:, 8:-8], (4096, 2048), interpolation=cv2.INTER_AREA), 0, 1)[..., ::-1] * 255).astype(np.uint8))
