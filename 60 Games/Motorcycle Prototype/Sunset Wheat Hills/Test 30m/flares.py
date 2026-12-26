"""Pictures for the lens flare of the 30 m test. White on see-through, the game gives them their color.
uv run --with pillow --with numpy python flares.py"""
import os
import numpy as np
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "maps")
N = 512
v, u = np.meshgrid(*[(np.arange(N) + .5) / N * 2 - 1] * 2, indexing="ij")
r, a = np.hypot(u, v), np.arctan2(v, u)
st = lambda lo, hi, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - lo) / (hi - lo), 0, 1))


def write(name, alpha, rgb=None, size=(N, N)):
    c = np.ones((*alpha.shape, 3)) if rgb is None else rgb
    im = np.dstack([np.clip(c, 0, 1), np.clip(alpha, 0, 1)])
    Image.fromarray((im * 255 + .5).astype(np.uint8), "RGBA").resize(size, Image.LANCZOS).save(os.path.join(OUT, name + ".png"))


# Rays: seven blades in the lens make 14 long ones, dust and scratches many thin short ones.
q = np.random.default_rng(5)
rays = np.zeros((N, N))
for i in range(14):
    d = np.angle(np.exp(1j * (a - i * np.pi / 7 - .13)))
    long = q.uniform(.55, .95)
    rays += np.exp(-(d * r / .008) ** 2) * (np.abs(d) < 1.2) * np.clip(1 - r / long, 0, 1) ** 1.8 * q.uniform(.5, 1)
for i in range(70):
    d = np.angle(np.exp(1j * (a - q.uniform(0, 2 * np.pi))))
    rays += np.exp(-(d * r / .004) ** 2) * (np.abs(d) < 1.2) * np.clip(1 - r / q.uniform(.2, .7), 0, 1) ** 2 * q.uniform(.08, .35)
write("flare_rays", rays * .8 * st(1, .8, r))
# The long flat streak of a cinema lens
write("flare_streak", (np.exp(-(v / .10) ** 2) * .55 + np.exp(-(v / .03) ** 2) * .45) * np.exp(-np.abs(u) * 3.2) * st(1, .7, np.abs(u)), size=(1024, 128))
# Ghosts: pictures of the seven blades, brighter at the rim, with a little color at the edge
seg = np.pi / 3.5
blade = r * np.cos((a + .2) % seg - seg / 2) / np.cos(seg / 2)
edge = lambda s: st(.80 * s, .76 * s, blade)
ghost = np.stack([edge(1.03), edge(1.0), edge(.97)], -1)
al = ghost.max(-1) * (.42 + .58 * st(.45, .80, blade))
write("flare_ghost", al, ghost / np.maximum(ghost.max(-1, keepdims=True), .01))
# A rainbow ring around the sun
ring = lambda c: np.exp(-((r - c) / .035) ** 2)
c = np.stack([ring(.86), ring(.81), ring(.75)], -1)
arc = .55 + .45 * np.sin(a * 2 + .6) * np.sin(a * 5)
write("flare_ring", c.max(-1) * arc * .8, c / np.maximum(c.max(-1, keepdims=True), .01))
