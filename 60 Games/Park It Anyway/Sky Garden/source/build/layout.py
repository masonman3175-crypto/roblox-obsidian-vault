# Single source of truth for where every asset sits. Lobby coordinates (studs).
import math, json
from structure import EDGE, NO, resample, offset
P = []
def put(asset, x, y, z=0, rz=0, s=1, group="Structure", name=None): P.append(dict(asset=asset, x=round(x, 4), y=round(y, 4), z=round(z, 4), rz=round(rz, 4), s=s, group=group, name=name or asset))
SPAWN = (0, -26); CARS = (-21.5, 15.5, 27); FX = (22.5, 19.5, -27); ARCH = (28.6, -2.8, -45); TREE = (-37, -7); CAFE = (-43.5, 21.5)
def along(x, y, rz, dx, dy): c, s = math.cos(math.radians(rz)), math.sin(math.radians(rz)); return x + dx*c - dy*s, y + dx*s + dy*c
def make():
    P.clear()
    for a in ("Paving", "Inlays", "Crown", "Railing"): put(a, 0, 0)
    for i in range(24):
        phi = i*15; t = math.radians(phi - 90); put("CrownBay", 52*math.cos(t), 52*math.sin(t), 0, phi, group="Crown")
    E = resample(offset(EDGE, 0, True), 7.0, True)
    for p, ang in E: put("FasciaFan", p.x, p.y, 0, ang, group="Crown")
    for d in (-15, 0, 15): t = math.radians(90 + d); put("Bracket", 52*math.cos(t), 52*math.sin(t), 0, 180 + d, group="Crown")
    put("Cars", CARS[0], CARS[1], 0, CARS[2], group="Cars"); x, y = along(*CARS, 0, .6); put("DisplayCar", x, y, 13.35, CARS[2] - 24, group="Cars"); put("DisplayRing", x, y, 11.5, CARS[2], group="Cars")
    put("Effects", FX[0], FX[1], 0, FX[2], group="Effects")
    for i, n in enumerate(("SampleSwoosh", "SampleSparkle", "SampleChecker")): x, y = along(*FX, -3.45 + 3.45*i, -1.12); put(n, x, y, 5.8, FX[2], group="Effects")
    put("GoDrift", ARCH[0], ARCH[1], 0, ARCH[2], group="GoDrift"); put("DriftLanding", ARCH[0], ARCH[1], 0, ARCH[2], group="GoDrift")
    put("Tree", TREE[0], TREE[1], 2.6, 0, group="Garden"); put("TreeBench", TREE[0], TREE[1], 0, 10, group="Seating"); put("CafeSet", CAFE[0], CAFE[1], 0, 25, group="Seating")
    put("Viewer", 9.5, 57.3, 0, -12, group="Overlook"); put("GardenBench", 37, -30, 0, 58 + 180 - 180, group="Seating")
    put("RearScreen", 0, -48.6, 0, 180, group="Structure")
    # overlook shoulders: lantern piers + flower beds
    for s in (-1, 1):
        put("Pier", s*26.6, 48.6, group="Garden"); put("Lantern", s*26.6, 48.6, 3.98, group="Garden")
        put("PlanterLong", s*34.2, 45.7, 0, -s*24, group="Garden")
        for k, f in ((-2.1, "FlowersPink"), (2.1, "FlowersWhite")): x, y = along(s*34.2, 45.7, -s*24, k, 0); put(f, x, y, 1.95, -s*24, group="Garden")
        x, y = along(s*34.2, 45.7, -s*24, 0, -1.72); put("Trailing", x, y, 2.45, -s*24, group="Garden")
    put("PalmPot", 14.6, 33.4, 0, 20, 1.0, "Garden"); put("PalmPot", -14.8, 31.4, 0, 70, 1.0, "Garden")
    put("PalmPot", 34.0, 15.5, 0, 130, 1.1, "Garden")
    # side beds, following the parapet
    for x, y, rz, f in ((52.6, 19, 90, "FlowersPink"), (54.0, 5, 90, "FlowersWhite"), (54.0, -9, 90, "FlowersPink"), (50.5, -24, 68, "FlowersWhite"), (-54.0, 9.5, 90, "FlowersWhite"), (-53.6, -7, 90, "FlowersPink"), (-50.5, -24, -68, "FlowersPink"), (-47.8, 33.5, 52, "FlowersPink"), (46.6, 33.5, -52, "FlowersWhite")):
        put("PlanterLong", x, y, 0, rz, group="Garden")
        for k, g in ((-2.1, f), (2.1, "FlowersWhite" if f == "FlowersPink" else "FlowersPink")): u, v = along(x, y, rz, k, 0); put(g, u, v, 1.95, rz, group="Garden")
        side = -1 if (math.cos(math.radians(rz))*(-y) + math.sin(math.radians(rz))*x) > 0 else 1
        u, v = along(x, y, rz, 1.2, side*-1.72); put("Trailing", u, v, 2.45, rz + (180 if side < 0 else 0), group="Garden")
    for x, y in ((53.4, -16.5), (53.6, 12), (-53.6, 1.2), (-53.2, -15.6), (-51.6, 26), (50.6, 26.5)): put("Pier", x, y, group="Garden"); put("Lantern", x, y, 3.98, group="Garden")
    for s in (-1, 1):                               # rear corners frame the arrival
        put("PlanterShort", s*27.6, -45.6, 0, s*8, group="Garden"); put("FlowersWhite" if s < 0 else "FlowersPink", s*27.6, -45.6, 2.55, s*8, 1.1, "Garden")
        put("PalmPot", s*34.6, -41.8, 0, s*40, 1.2, "Garden"); put("Pier", s*22.6, -45.0, group="Garden"); put("Lantern", s*22.6, -45.0, 3.98, group="Garden")
        for k in (-9, 9): put("PlanterLong", k, -45.4, group="Garden") if s > 0 else None
    for k in (-9, 9):
        for d, f in ((-2.1, "FlowersPink"), (2.1, "FlowersWhite")): put(f, k + d, -45.4, 1.95, group="Garden")
    return P
