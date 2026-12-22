# Single source of truth for where every asset sits. Lobby coordinates (studs).
import math, json
from structure import EDGE, NO, resample, offset
from tower import TIERS
P = []
def put(asset, x, y, z=0, rz=0, s=1, group="Structure", name=None): P.append(dict(asset=asset, x=round(x, 4), y=round(y, 4), z=round(z, 4), rz=round(rz, 4), s=s, group=group, name=name or asset))
SPAWN = (0, -26); CARS = (-21.5, 15.5, 27); FX = (22.5, 19.5, -27); ARCH = (28.6, -2.8, -45); TREE = (-37, -7); CAFE = (-43.5, 21.5)
def along(x, y, rz, dx, dy): c, s = math.cos(math.radians(rz)), math.sin(math.radians(rz)); return x + dx*c - dy*s, y + dx*s + dy*c
from structure import rho
HALF = {"PlanterLong": (4.7, 1.8), "PlanterShort": (2.7, 1.8), "Pier": (1.65, 1.65), "PalmPot": (1.3, 1.3)}
def inside(x, y, rz, asset, s=1, margin=1.55):
    """Nearest spot toward the middle where every corner clears the parapet."""
    w, d = HALF[asset]; w *= s; d *= s
    for i in range(200):
        c = [along(x, y, rz, a*w, b*d) for a in (-1, 0, 1) for b in (-1, 1)]
        if all(math.hypot(u, v) + margin*1.06 <= rho(math.atan2(v, u)) for u, v in c): return x, y
        r = math.hypot(x, y); x -= x/r*.1; y -= y/r*.1
    raise ValueError(asset)
def make():
    P.clear()
    for a in ("Paving", "Inlays", "Crown", "Railing"): put(a, 0, 0)
    for i in range(24):
        phi = i*15; t = math.radians(phi - 90); put("CrownBay", 52*math.cos(t), 52*math.sin(t), 0, phi, group="Crown")
    E = resample(offset(EDGE, 0, True), 7.0, True)
    for p, ang in E: put("FasciaFan", p.x, p.y, 0, ang, group="Crown")
    put("Cars", CARS[0], CARS[1], 0, CARS[2], group="Cars"); x, y = along(*CARS, 0, .6); put("DisplayCar", x, y, 13.35, CARS[2] - 24, group="Cars"); put("DisplayRing", x, y, 11.5, CARS[2], group="Cars")
    put("Effects", FX[0], FX[1], 0, FX[2], group="Effects")
    for i, n in enumerate(("SampleSwoosh", "SampleSparkle", "SampleChecker")): x, y = along(*FX, -3.45 + 3.45*i, -1.12); put(n, x, y, 5.8, FX[2], group="Effects")
    put("GoDrift", ARCH[0], ARCH[1], 0, ARCH[2], group="GoDrift"); put("DriftLanding", ARCH[0], ARCH[1], 0, ARCH[2], group="GoDrift")
    put("Tree", TREE[0], TREE[1], 2.6, 0, group="Garden"); put("TreeBench", TREE[0], TREE[1], 0, 10, group="Seating"); put("CafeSet", CAFE[0], CAFE[1], 0, 25, group="Seating")
    put("Viewer", 9.5, 57.3, 0, -12, group="Overlook"); put("GardenBench", 37, -30, 0, 238, group="Seating")
    put("RearScreen", 0, -48.6, 0, 180, group="Structure")
    # the tower below: 8 sectors per tier (foot heights in studs above the street; deck top is 216)
    for name, (r, foot, h) in TIERS.items():
        for i in range(8): put(name, 0, 0, foot - 216, i*45, group="Tower")
    put("Podium", 0, 0, -216, 180, group="Tower"); put("GarageInside", 0, 0, -216, 180, group="Tower"); put("PodiumSides", 0, 0, -216, 180, group="Tower"); put("Leaderboard", 0, -47.7, 2.0, 180, group="Structure")
    def bed(x, y, rz, f1, f2, trail):
        x, y = inside(x, y, rz, "PlanterLong"); put("PlanterLong", x, y, 0, rz, group="Garden")
        for k, f in ((-2.1, f1), (2.1, f2)): u, v = along(x, y, rz, k, 0); put(f, u, v, 1.95, rz, group="Garden")
        side = -1 if (math.cos(math.radians(rz))*(-y) + math.sin(math.radians(rz))*x) > 0 else 1
        u, v = along(x, y, rz, trail, side*-1.72); put("Trailing", u, v, 2.45, rz + (180 if side < 0 else 0), group="Garden")
    def pier(x, y, rz=0):
        x, y = inside(x, y, rz, "Pier"); put("Pier", x, y, 0, rz, group="Garden"); put("Lantern", x, y, 3.98, rz, group="Garden")
    # overlook shoulders: lantern piers + flower beds
    for s in (-1, 1): pier(s*26.9, 48.4); bed(s*34.4, 46.6, -s*26, "FlowersPink", "FlowersWhite", 0)
    put("PalmPot", 14.6, 33.4, 0, 20, 1.0, "Garden"); put("PalmPot", -14.8, 31.4, 0, 70, 1.0, "Garden")
    put("PalmPot", 34.0, 15.5, 0, 130, 1.1, "Garden")
    # planter + lantern between spawn and EFFECTS, as in the reference
    put("PlanterShort", 13.6, 0.2, 0, -27, group="Garden"); put("FlowersPink", 13.6, 0.2, 2.55, -27, group="Garden")
    put("Pier", 9.2, 2.4, 0, -27, group="Garden"); put("Lantern", 9.2, 2.4, 3.98, -27, group="Garden")
    # side beds, following the parapet
    for x, y, rz, f in ((55, 19, 90, "FlowersPink"), (55, 4.4, 90, "FlowersWhite"), (55, -10.2, 90, "FlowersPink"), (52, -24.5, 68, "FlowersWhite"), (-55, 10.5, 90, "FlowersWhite"), (-55, -7, 90, "FlowersPink"), (-52, -24.5, -68, "FlowersPink"), (-48, 34.5, 52, "FlowersPink"), (48, 34.5, -52, "FlowersWhite")):
        bed(x, y, rz, f, "FlowersWhite" if f == "FlowersPink" else "FlowersPink", 1.2)
    for x, y in ((55, -17), (55, 11.7), (-55, 2.2), (-55, -15.8), (-54, 26), (54, 27)): pier(x, y)
    for s in (-1, 1):                               # rear corners frame the arrival
        put("PlanterShort", s*27.6, -45.6, 0, s*8, group="Garden"); put("FlowersWhite" if s < 0 else "FlowersPink", s*27.6, -45.6, 2.55, s*8, 1.1, "Garden")
        put("PalmPot", s*34.2, -41.0, 0, s*40, 1.2, "Garden"); pier(s*21.6, -45.0)
        for k in (-9, 9): put("PlanterLong", k, -44.4, group="Garden") if s > 0 else None
    for k in (-9, 9):
        for d, f in ((-2.1, "FlowersPink"), (2.1, "FlowersWhite")): put(f, k + d, -44.4, 1.95, group="Garden")
    return P
