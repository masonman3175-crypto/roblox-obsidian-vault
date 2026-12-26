"""What the road edge pictures and the models of the 30 m test both need to know. d = m from the end of the asphalt (6.3 m from the middle), y = m along the road."""
import numpy as np

LONG, PAVED = 30.0, 6.3


def wave(y, seed, waves, sharp=1.0):
    """A random line that repeats every 30 m, so stretches fit together. About -1 to 1."""
    q = np.random.default_rng(seed)
    out = np.zeros_like(np.asarray(y, float))
    for k in range(1, waves + 1):
        out += q.normal() / k ** (.5 / sharp) * np.sin(2 * np.pi * k * y / LONG + q.uniform(0, 6.283))
    return out / np.sqrt(sum(.5 / k ** (1 / sharp) for k in range(1, waves + 1))) / 1.6


BITES = {1: ((6.2, .55, .13), (17.4, 1.1, .15), (26.3, .45, .11)), -1: ((3.1, .7, .14), (12.8, .5, .12), (21.5, 1.2, .16))}  # broken spots: y, half length, depth


def edge(y, side):
    """Where the asphalt really ends, d in m. Mostly a few cm of wobble, three spots with a piece missing."""
    out = .012 + .026 * wave(y, 10 + side, 70) + .014 * wave(y, 20 + side, 260, 2)
    for at, half, deep in BITES[side]:
        gone = np.clip(1 - (np.abs(y - at) / half) ** 2, 0, 1) ** .6
        out = out - gone * deep * (1 + .30 * wave(y, 30 + side, 200, 2))
    return np.clip(out, -.21, .07)


SLOPE = ((-9, 0), (0, 0), (.15, -.04), (.5, -.10), (.85, -.18), (1.25, -.14), (1.5, -.09), (2.2, -.03), (3.2, .02), (4.7, .08), (6.7, .15), (8.7, .22))


def ground(d, y, side):
    """Height of the land beside the road. The ditch gets a bit deeper toward the end."""
    d, y = np.broadcast_arrays(np.asarray(d, float), np.asarray(y, float))
    z = np.interp(d, *zip(*SLOPE))
    ditch = np.exp(-((d - .9) / .38) ** 2)
    z = z - ditch * (.05 * np.exp(-((y - 24) / 4.5) ** 2) + .02 * wave(y, 40 + side, 9))
    rise = np.clip((d - 8.7) / 12, 0, 1)
    z = z + rise ** 2 * (3 - 2 * rise) * (.25 if side > 0 else -.05)
    if side > 0:  # the same slow rise the land pieces have at their ends (land.py, shared)
        t = np.clip((d - 12) / 58, 0, 1)
        return z + 3.2 * t * t * (3 - 2 * t)
    t = np.clip((d - 12) / 48, 0, 1)
    return z + 1.1 * t * t * (3 - 2 * t)
