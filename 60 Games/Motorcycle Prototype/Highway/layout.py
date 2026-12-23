"""The shared map of the 600 m highway. Every build script reads this, nobody copies numbers out of it.
Meters. x = right, y = forward along the road, z = up. Road surface is z = 0. x = 0 is the line between player lanes 2 and 3.
Cross section: RQ 43.5, see ../Astra Roadside/Astra Answer.md."""
import numpy as np

Y0, Y1 = -150.0, 1000.0  # built length. The designed part is 0 to 600, the rest is only what you see past it.
X0, X1 = -420.0, 420.0  # detailed land. Beyond this only far silhouettes.

PAVED_L, PAVED_R = -30.0, 10.5  # outer asphalt edges
MEDIAN = (-11.75, -7.75)
BARRIER_X = -9.75
EDGE_LINES = (-27.0, -12.5, -7.0, 7.5)  # solid, 0.30 wide
DASH_LINES = (-23.25, -19.5, -16.0, -3.5, 0.0, 3.75)  # 0.15 wide, 6 m paint, 12 m gap
RAIL_L, RAIL_R = -30.5, 11.0
VERGE = 1.5
POST_EVERY = 50.0
RIDER_X = 1.875

BRIDGE_Y = 580.0
BRIDGE_X = (-35.75, 16.25)  # faces of the abutments, 52 m apart
BRIDGE_CLEAR, BRIDGE_DEPTH, BRIDGE_WIDTH = 5.2, 1.3, 11.0
BRIDGE_TOP = BRIDGE_CLEAR + BRIDGE_DEPTH


def smooth(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def wave(v, seed, *lengths):
    """Smooth uneven curve, about -1 to 1."""
    out = 0.0
    for i, n in enumerate(lengths):
        out = out + np.sin(2 * np.pi * v / n + seed * 1.7 + i * 2.3) / (i + 1)
    return out / sum(1 / (i + 1) for i in range(len(lengths)))


def _ditch(d, a, b, depth):
    return -depth * np.sin(np.pi * np.clip((d - a) / (b - a), 0, 1)) ** 2


def _rolling(x, y):
    return 1.1 * wave(x + 0.35 * y, 3, 310, 137) + 0.7 * wave(y - 0.2 * x, 5, 270, 96)


def _cutting(d, y, height):
    """Verge, ditch, bank at 1:2 or gentler, then uneven ground behind the top."""
    run = np.maximum(height * 2.6, 6.0)
    return _ditch(d, 1.5, 4.5, 0.55) + height * smooth(4.5, 4.5 + run, d) + 0.03 * np.clip(d - 4.5 - run, 0, 120)


def _raised(d, y, drop):
    """Verge, bank down, channel, then fields below the road."""
    return -drop * smooth(1.5, 1.5 + np.maximum(drop * 3.0, 7.0), d) + _ditch(d, 10.5, 14.0, 0.5)


def ground(x, y):
    """Land height. Works on arrays. Exactly 0 on the paving and median."""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    right = x > (PAVED_L + PAVED_R) / 2
    d = np.where(right, x - PAVED_R, PAVED_L - x)  # distance outside the asphalt
    d = np.maximum(d, 0)

    # Right: grassy cutting, then high above the fields, then level ground by the bridge.
    r_cut = _cutting(d, y, 2.9 + 0.9 * wave(y, 1, 170, 61))
    r_low = _raised(d, y, 3.1 + 0.6 * wave(y, 2, 220, 83))
    r_end = _cutting(d, y, 1.0 + 0.5 * wave(y, 4, 150, 57))
    a, b = smooth(165, 240, y), smooth(395, 490, y)
    zr = r_cut * (1 - a) + (r_low * (1 - b) + r_end * b) * a

    # Left: tall wooded cutting that slowly falls away to a shallow dip, then a low rise.
    l_cut = _cutting(d, y, 5.1 + 1.7 * wave(y, 7, 190, 73))
    l_low = _raised(d, y, 1.3 + 0.4 * wave(y, 8, 180, 66))
    l_end = _cutting(d, y, 2.0 + 0.7 * wave(y, 9, 160, 59))
    a, b = smooth(285, 390, y), smooth(430, 520, y)
    zl = l_cut * (1 - a) + (l_low * (1 - b) + l_end * b) * a

    z = np.where(right, zr, zl) + _rolling(x, y) * smooth(16, 70, d)

    # Earth ramps that carry the small road up to the bridge.
    off = np.where(x > 0, x - BRIDGE_X[1], BRIDGE_X[0] - x)  # distance behind the abutment face
    top = BRIDGE_TOP * (1 - smooth(25, 190, off)) + z * smooth(25, 190, off)
    side = np.maximum(np.abs(y - BRIDGE_Y) - (BRIDGE_WIDTH / 2 + 1.0), 0)
    front = np.maximum(-off, 0)
    # 1:1.7 earth on the sides. Toward the highway it drops within 2 m: concrete walls must cover that step.
    ramp = top - side / 1.7 - front / 0.3
    z = np.where(d > VERGE, np.maximum(z, ramp * (d > VERGE)), z)
    return np.where(d <= 0, 0.0, z * smooth(0.0, 1.5, d))


# Where the woods start, meters outside the asphalt. None = no woods there. Straight lines between points are smoothed.
WOODS_LEFT = ((-150, 20), (-60, 14), (0, 25), (40, 18), (80, 12), (120, 15), (160, 30), (200, 44), (240, 22), (280, 15), (320, 38), (360, 70), (400, 120))
WOODS_LEFT_END = 400.0


def woods_edge_left(y):
    ys, ds = zip(*WOODS_LEFT)
    y = np.asarray(y, float)
    return sum(np.interp(y + k, ys, ds) for k in (-12, -6, 0, 6, 12)) / 5 + 2.5 * wave(y, 12, 47, 19, 11)


# Smaller separate groups: (x, y, radius across, radius along, trees per 100 m2, main kind)
COPSES = (
    (34, 30, 9, 26, 1.0, "bare"), (47, 118, 13, 22, 1.6, "bare"), (30, 176, 6, 12, 1.2, "bare"),
    (120, 262, 16, 30, 2.2, "bare"), (205, 335, 34, 24, 3.0, "fir"), (78, 398, 8, 13, 1.4, "bare"),
    (-92, 470, 20, 34, 2.4, "fir"), (-64, 545, 12, 14, 2.0, "bare"), (36, 520, 8, 20, 1.6, "bare"),
    (-75, 660, 26, 45, 3.0, "fir"), (62, 690, 24, 50, 2.6, "fir"), (-150, 820, 60, 80, 3.0, "fir"), (140, 860, 70, 70, 3.0, "fir"),
)


def on_bridge_road(x, y, pad=0.0):
    """True where the small road over the bridge runs. Keep trees and fences off it."""
    return np.abs(np.asarray(y) - BRIDGE_Y) < BRIDGE_WIDTH / 2 + 1.0 + pad


if __name__ == "__main__":
    xs, ys = np.meshgrid(np.arange(X0, X1, 0.5), np.arange(0, 600, 1.0))
    z = ground(xs, ys)
    paved = (xs >= PAVED_L) & (xs <= PAVED_R)
    assert np.all(z[paved] == 0)
    slope = np.degrees(np.arctan(np.hypot(np.diff(z, axis=1)[:-1] / 0.5, np.diff(z, axis=0)[:, :-1] / 1.0)))
    print("height", z.min().round(1), z.max().round(1), "steepest", slope.max().round(1), "99.9%", np.percentile(slope, 99.9).round(1))
    for y in (50, 150, 300, 450, 550, 580):
        print(y, "left", [float(ground(-30 - d, y).round(1)) for d in (1, 3, 8, 15, 30, 80)], "right", [float(ground(10.5 + d, y).round(1)) for d in (1, 3, 8, 15, 30, 80)], "woods", woods_edge_left(y).round(1))
    assert abs(ground(BRIDGE_X[0] - 5, BRIDGE_Y) - BRIDGE_TOP) < 0.3 and abs(ground(BRIDGE_X[1] + 5, BRIDGE_Y) - BRIDGE_TOP) < 0.3
    near_wall = (np.abs(xs - BRIDGE_X[0]) < 3) | (np.abs(xs - BRIDGE_X[1]) < 3)
    near_wall &= np.abs(ys - BRIDGE_Y) < 20
    worst = np.where(near_wall[:-1, :-1], 0, slope)
    i, j = np.unravel_index(worst.argmax(), worst.shape)
    print('steepest away from the bridge walls', worst.max().round(1), 'at', xs[i, j], ys[i, j])
    assert worst.max() < 40
