"""Shape of the wheat hills and the painted fields on them. Meters: x right, y ahead, z up. Road is z = 0."""
import numpy as np


def smooth(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def noise(x, y, size, seed):
    """Soft random bumps, -1 to 1, about `size` meters apart."""
    g = np.random.default_rng(seed).uniform(-1, 1, (256, 256)).astype(np.float32)
    u, v = x / size + 1000.0, y / size + 1000.0
    i, j = np.floor(u).astype(int), np.floor(v).astype(int)
    a, b = (u - i).astype(np.float32), (v - j).astype(np.float32)
    a, b = a * a * a * (a * (a * 6 - 15) + 10), b * b * b * (b * (b * 6 - 15) + 10)
    i, j, k, l = i % 256, j % 256, (i + 1) % 256, (j + 1) % 256
    return (g[i, j] * (1 - a) + g[k, j] * a) * (1 - b) + (g[i, l] * (1 - a) + g[k, l] * a) * b


def hill(x, y, cx, cy, high, across, along, turn=0.0):
    """One long uneven shoulder, steeper on its far side like wind-made hills."""
    c, s = np.cos(turn), np.sin(turn)
    u, v = ((x - cx) * c + (y - cy) * s) / across, (-(x - cx) * s + (y - cy) * c) / along
    u = np.where(u > 0, u * 1.35, u)
    return high * np.exp(-(np.abs(u) ** 2.2 + np.abs(v) ** 2.2))


def ground(x, y):
    x, y = np.asarray(x, np.float32), np.asarray(y, np.float32)
    right = x > -9.75
    d = np.maximum(np.where(right, x - 11.0, -30.5 - x), 0)
    wx, wy = x + 45 * noise(x, y, 260, 1), y + 45 * noise(x, y, 260, 2)
    roll = 9 * noise(wx, wy, 190, 3) + 3.0 * noise(wx, wy, 82, 4)
    far = smooth(500, 2600, np.hypot(x, y))
    big = (24 + 62 * far) * noise(wx * .8, wy, 520, 5) + 40 * far * (noise(wx, wy * .7, 1150, 6) + .35)
    z = roll + big * smooth(150, 700, d)
    # The hero hill on the right, then one that steps in behind it. The left falls into an open valley.
    z = z + hill(wx, wy, 215, 175, 40, 150, 210, .10) + hill(wx, wy, 150, 560, 36, 105, 190, -.15) + hill(wx, wy, 330, 420, 34, 130, 200, .3)
    z = z - 13 * smooth(20, 190, d) * (1 - smooth(420, 1000, d)) * (~right)
    z = z + hill(wx, wy, -470, 640, 78, 230, 330, -.35) + hill(wx, wy, -175, 330, 25, 115, 150, .2) + hill(wx, wy, -300, 1350, 62, 230, 330, .3)
    ditch = -.7 * np.sin(np.pi * np.clip((d - 1.5) / 5, 0, 1)) ** 2
    lift = np.where(right, 1.0, 0.0) * 1.5 * smooth(6, 13, d)
    return np.where(d <= 0, -.03, ditch + lift + z * smooth(5, np.where(right, 80, 150), d) - .03)


# kind: color of the crop in linear light, how strong the mowing stripes are, tractor tracks
KINDS = {
    "wheat": ((.47, .335, .075), .26, 1.0), "ripe": ((.54, .395, .10), .22, 1.0), "stubble": ((.55, .435, .175), .30, .25),
    "cut": ((.45, .335, .115), .42, .2), "soil": ((.165, .105, .066), .16, .0), "green": ((.215, .215, .075), .10, .7),
}
ORDER = ["wheat", "stubble", "ripe", "cut", "wheat", "soil", "ripe", "stubble", "wheat", "green", "cut", "ripe"]


def fields(x, y, fine):
    """Color of the farmland (linear RGB) and how much standing crop there is. fine = meters per pixel."""
    wx = x + 60 * noise(x, y, 310, 11) + 14 * noise(x, y, 90, 12)
    wy = y + 60 * noise(x, y, 310, 13) + 14 * noise(x, y, 90, 14)
    size = np.array((135.0, 185.0))
    cx, cy = np.floor(wx / size[0]).astype(int), np.floor(wy / size[1]).astype(int)
    rng = np.random.default_rng(21)
    jit, pick, turn = rng.uniform(.12, .88, (64, 64, 2)), rng.permutation(4096).reshape(64, 64), rng.uniform(-.7, .7, (64, 64))
    best, second = np.full(x.shape, 1e9, np.float32), np.full(x.shape, 1e9, np.float32)
    who = np.zeros(x.shape, int)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            a, b = (cx + i) % 64, (cy + j) % 64
            px, py = (cx + i + jit[a, b, 0]) * size[0], (cy + j + jit[a, b, 1]) * size[1]
            r = np.hypot(wx - px, (wy - py) * .8).astype(np.float32)
            near = r < best
            second = np.where(near, best, np.minimum(second, r))
            who = np.where(near, a * 64 + b, who)
            best = np.where(near, r, best)
    kind = pick.ravel()[who] % len(ORDER)
    # The big hill on the right is mostly standing wheat, with one mown field and one bare strip for contrast.
    hero = (x > 11) & (x < 420) & (y < 520)
    kind = np.where(hero, np.array([0, 1, 2, 3, 0, 1, 5, 2])[pick.ravel()[who] % 8], kind)
    base = np.array([KINDS[k][0] for k in ORDER], np.float32)[kind]
    stripe = np.array([KINDS[k][1] for k in ORDER], np.float32)[kind]
    track = np.array([KINDS[k][2] for k in ORDER], np.float32)[kind]
    t = turn.ravel()[who].astype(np.float32)
    # Rows bend with the land: a straight direction plus the height of the hill.
    row = x * np.cos(t) + y * np.sin(t) + .75 * ground(x, y) + 34 * noise(x, y, 240, 15)
    band = np.sin(2 * np.pi * row / 18.0)
    band = np.clip(band * 5, -1, 1)
    out = base * (1 + stripe * band * .5 * (1 + .4 * noise(x, y, 35, 16)))[..., None]
    if fine < 1:
        p = np.mod(row, 27.0)
        line = np.exp(-((p - 12.4) / .55) ** 2) + np.exp(-((p - 14.6) / .55) ** 2)
        out *= (1 - .55 * np.clip(line * track, 0, 1))[..., None]
        out *= (1 + .10 * np.sin(2 * np.pi * row / 1.1))[..., None]
    mottle = .13 * noise(x, y, 60, 17) + .10 * noise(x, y, 17, 18) + .07 * noise(x, y, 5, 19)
    out *= (1 + mottle)[..., None]
    out *= np.stack([1 + .05 * noise(x, y, 130, 20), np.ones_like(x), 1 + .16 * noise(x, y, 130, 22)], -1)
    edge = 1 - smooth(1.2, 3.2, (second - best) + .8 * noise(x, y, 6, 23))
    out = out * (1 - edge[..., None]) + np.array((.27, .20, .09), np.float32) * edge[..., None]
    # Dry grass between the road and the first field.
    d = np.where(x > -9.75, x - 11.0, -30.5 - x)
    verge = 1 - smooth(8.0, 9.5, d + .7 * noise(x, y, 7, 24))
    grass = np.array((.36, .265, .125), np.float32) * (1 + .22 * noise(x, y, 3.1, 25) + .16 * noise(x, y, 11, 26))[..., None]
    crop = np.isin(kind, [i for i, k in enumerate(ORDER) if k in ("wheat", "ripe")]) & (edge < .4) & (verge < .3)
    if fine < 1:
        crop = crop & (line * track < .5)
    return np.clip(out * (1 - verge[..., None]) + grass * verge[..., None], 0, 1), crop
