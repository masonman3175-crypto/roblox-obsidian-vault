# Breakable trees and traffic lights, plus the garage hall and its roller door.
# Breakables: "<Kind>-<Piece>__<Colour>", same origin for every piece (same rule as the Street Props kit).
from base import *
def canopy(a, cols, blobs, seed):
    for i, (x, y, z, r) in enumerate(blobs): a.blob(cols[i % 3], (x, y, z), r, 2, .1, seed + i, (1, 1, .82)); q = random.Random(seed*7 + i); [a.blob(cols[(i + k) % 3], (x + r*.8*math.cos(g)*math.cos(e), y + r*.8*math.sin(g)*math.cos(e), z + r*.7*math.sin(e)), r*q.uniform(.34, .5), 1, .16, k, (1, 1, .8)) for k, (g, e) in enumerate([(q.uniform(0, 6.3), q.uniform(-.5, 1.3)) for _ in range(9)])]
def tree(kind, cols, petals):
    a = Kit(kind + ".Base"); 
    for s in (-1, 1): a.r("Iron", (0, s*2.4, .16), (5, .3, .3)); a.r("Iron", (s*2.4, 0, .16), (.3, 4.6, .3))
    a.r("Soil", (0, 0, .1), (4.7, 4.7, .16)); [a.r("IronL", (0, -2 + k*.8, .2), (4.6, .16, .1)) for k in range(6)]; a.lathe("Trunk", [(1.1, 0), (.72, .7), (.62, 1.5), (0, 1.4)], 9)
    for k in range(5): q = k*1.257; a.tube("TrunkD", [(.4*math.cos(q), .4*math.sin(q), .7), (1.7*math.cos(q), 1.7*math.sin(q), .15)], [.32, .1], 5)
    a.finish(); a = Kit(kind + ".Main")
    a.tube("Trunk", [(0, 0, 1.2), (.1, .05, 3.4), (-.12, .1, 5.6), (.1, 0, 7.6)], [.64, .55, .5, .42], 9)
    for k, (x, y, z) in enumerate(((3.0, .6, 9.8), (-2.8, 1.0, 9.6), (.4, -2.8, 10), (-.3, 2.8, 10.4), (.6, .4, 12))): a.tube("TrunkD" if k % 2 else "Trunk", [(0, 0, 5.4 + k*.4), (x*.45, y*.45, 7.6 + k*.2), (x, y, z)], [.36, .27, .14], 7)
    for k in range(4): a.tube("TrunkD", [(.5*math.cos(k*1.7), .5*math.sin(k*1.7), 1.6 + k*.9), (.44*math.cos(k*1.7), .44*math.sin(k*1.7), 3.2 + k*.9)], [.12, .06], 4)
    canopy(a, cols, ((0, 0, 12.6, 3.3), (1.0, -1.6, 10.8, 2.6), (-1.5, 1.4, 10.9, 2.7)), 1); a.finish()
    for n, bl, sd in (("CrownA", ((3.6, .4, 10.6, 2.6), (2.6, 2.4, 12, 2.0), (3.2, -1.9, 12.1, 1.8)), 11), ("CrownB", ((-3.5, .6, 10.5, 2.6), (-2.8, -2.0, 11.8, 2.1), (-2.2, 2.6, 12.4, 1.9)), 21), ("CrownC", ((.2, -3.4, 10.2, 2.2), (.4, 1.4, 14.7, 2.1), (.2, 3.5, 11.2, 2.2)), 31)):
        a = Kit(f"{kind}.{n}"); canopy(a, cols, bl, sd); r = random.Random(sd)
        for i in range(26 if petals else 12):
            x, y, z, q = bl[r.randrange(3)]; v = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(.3, .8))).normalized()*q*1.0; p = Vector((x, y, z)) + Vector((v.x, v.y, v.z*.84)); (a.flower(cols[(i + 1) % 3], T(*p) @ aim(v), .55) if petals else a.leaf(cols[i % 3], T(*p) @ aim(v, i), 1.0, .6))
        a.finish()
def head(a, M, lit):
    a.box("SigY", (0, 0, 0), (2.0, 1.5, 5.6), .22, 2, M)
    for s in (-1, 1):
        N = M @ T(rz=0 if s < 0 else 180); a.box("SigK", (0, -.82, 0), (2.7, .14, 6.3), .05, 1, N)
        for k, (c, on) in enumerate((("SigR", 1), ("SigA", 0), ("SigG", 0))):
            z = 1.75 - k*1.75; a.lathe("SigK", [(.76, 0), (.76, .2), (.6, .2)], 14, N @ T(0, -.86, z, rx=90)); a.lathe(c, [(.62, .1), (.4, .26), (0, .32)], 14, N @ T(0, -.86, z, rx=90)); pts = [(.8*math.cos(math.radians(q)), z + .8*math.sin(math.radians(q))) for q in range(-10, 191, 20)]
            for p, q in zip(pts, pts[1:]): a.poly("SigK", [(p[0], -.86, p[1]), (q[0], -.86, q[1]), (q[0], -1.75, q[1]), (p[0], -1.75, p[1])], N); a.poly("SigK", [(p[0], -1.75, p[1]), (q[0], -1.75, q[1]), (q[0], -.86, q[1]), (p[0], -.86, p[1])], N)
def signal():
    a = Kit("TrafficLight.Base"); a.prism("Iron", rrect(2.6, 2.6, .3), 0, .35, .06); a.lathe("IronL", [(1.0, .35), (.82, 1.2), (.7, 1.6), (0, 1.5)], 12); [a.lathe("Chrome", [(.16, 0), (.16, .3), (0, .36)], 6, T(x, y, .35)) for x in (-1, 1) for y in (-1, 1)]; a.finish()
    a = Kit("TrafficLight.Main"); a.lathe("Iron", [(.62, 1.3), (.5, 5), (.42, 12), (.36, 20.4), (.5, 20.5), (.5, 20.8), (0, 21.3)], 12); [a.lathe("IronL", [(.7, z), (.7, z + .35), (.5, z + .45)], 12) for z in (4.6, 18.2)]
    a.tube("Iron", [(0, 0, 18.4), (4, 0, 19.7), (10, 0, 20.1), (18.6, 0, 20.1)], [.34, .3, .26, .2], 8); a.tube("IronL", [(0, 0, 20.3), (9, 0, 20.15)], .1, 5); a.box("Iron", (9.8, 0, 19.2), (.3, .3, 1.8), .05); a.box("Iron", (17.4, 0, 19.2), (.3, .3, 1.8), .05)
    a.box("Green", (4.9, 0, 18.5), (5.4, .2, 1.4), .06); [a.text("Cream", "APEX PLAZA", .78, .06, T(4.9, s*.13, 18.5, 0 if s < 0 else 180)) for s in (-1, 1)]; a.box("IronL", (0, -.75, 7.8), (1.6, .9, 2.4), .12); a.box("ConcL", (0, -1.25, 9.6), (1.5, .12, 1.0), .04); a.finish()
    a = Kit("TrafficLight.HeadA"); head(a, T(17.4, 0, 15.8), 1); a.finish(); a = Kit("TrafficLight.HeadB"); head(a, T(9.8, 0, 15.8), 1); a.finish()
    a = Kit("TrafficLight.Walk"); a.box("SigY", (-.95, 0, 11.4), (1.0, 2.0, 2.4), .15, 2)
    a.box("SigK", (-1.5, 0, 11.4), (.12, 1.6, 2.0), .04); a.box("Beacon", (-1.58, 0, 11.3), (.08, .5, 1.1), .1); a.box("Beacon", (-1.58, 0, 12.05), (.08, .34, .3), .1); a.finish()
def hall():
    """Tower podium coordinates: opening half width 22.4, facade at y=-60, door at y=-50, back wall at y=9."""
    a = Kit("GarageHall"); r = random.Random(4); X, Y0, Y1, H = 21.5, -49.0, 9.0, 23.2; L = Y1 - Y0; cy = (Y0 + Y1)/2
    # door wall: stone frame, header with a coil housing behind it
    for s in (-1, 1):
        a.r("Limestone", (s*19.75, -50, 12.4), (5.5, 2.4, 24.8)); a.r("Bronze", (s*17.2, -50.6, 8.6), (.7, 1.8, 17.2)); a.r("StoneA", (s*19.9, -51.3, 1.4), (4.9, .8, 2.8)); a.r("LimeShade", (s*19.9, -51.3, 10), (2.6, .3, 12)); a.r("WarmLight", (s*19.9, -51.5, 10), (.5, .2, 9)); a.r("Iron", (s*17.0, -49.4, 8.6), (.5, 1.0, 17.2))
    a.r("Limestone", (0, -50, 20.9), (45, 2.4, 7.4)); a.r("Bronze", (0, -51.3, 17.5), (35, .5, .7)); a.r("BronzeDark", (0, -51.3, 20.6), (32, .3, 4.4)); a.text("Vanilla", "DRIFT GARAGE", 2.5, .3, T(0, -51.5, 20.6), spacing=1.1); [a.r("Brass", (0, -51.5, z), (31, .2, .2)) for z in (18.7, 22.5)]
    a.r("InkSoft", (0, -47.2, 19.6), (36, 3.4, 5.2)); a.r("Yellow", (0, -45.45, 17.4), (36, .1, .7)); [a.r("Ink", (-17 + k*2.4, -45.4, 17.4), (1.1, .1, .7)) for k in range(15)]
    # floor, walls, ceiling: sealed box
    a.r("InkSoft", (0, cy, .055), (2*X, L, .07)); a.r("LimeShade", (0, cy, H + .3), (2*X + 1, L, .6)); a.r("Vanilla", (0, Y1 + .4, H/2), (2*X + 1, .8, H))
    for s in (-1, 1): a.r("Vanilla", (s*(X + .4), cy, H/2), (.8, L, H)); a.r("Coral", (s*(X - .04), cy, 5.6), (.1, L, 1.0)); a.r("Mint", (s*(X - .04), cy, 2.6), (.1, L, 5.2)); a.r("Vanilla", (s*(X - .08), cy, 6.5), (.1, L, .3)); a.r("Ink", (s*(X - .1), cy, .4), (.3, L, .8))
    a.r("Mint", (0, Y1 - .04, 2.6), (2*X, .1, 5.2)); a.r("Coral", (0, Y1 - .04, 5.6), (2*X, .1, 1.0)); a.r("Ink", (0, Y1 - .1, .4), (2*X, .3, .8))
    for k in range(6):
        y = Y0 + 4.8 + k*9.7
        for s in (-1, 1): a.r("LimeShade", (s*(X - .7), y, H/2), (1.5, 1.8, H)); a.r("Yellow", (s*(X - .74), y, 2.6), (1.6, 1.9, 3.2)); [a.r("Ink", (s*(X - .76), y, 1.5 + j*1.1), (1.62, 1.94, .5)) for j in range(3)]; a.r("Bronze", (s*(X - 1.7), y, H - 2.2), (1.0, 1.4, 2.6))
        a.r("LimeShade", (0, y, H - .7), (2*X, 1.6, 1.5)); 
        if k < 5: [a.r("InkSoft", (x, y + 4.85, H - .35), (9.4, 1.2, .5)) or a.r("WarmLight", (x, y + 4.85, H - .66), (8.8, .8, .16)) for x in (-12, 0, 12)]
    a.tube("Steel", [(-15.5, Y0 + 5, H - 2.6), (-15.5, Y1 - 1, H - 2.6)], 1.2, 10); [a.lathe("Rim", [(1.3, 0), (1.3, .3)], 10, T(-15.5, Y0 + 9 + k*9, H - 2.6, rx=90)) for k in range(6)]; a.tube("RedDeep", [(15.6, Y0 + 5, H - 1.9), (15.6, Y1 - .5, H - 1.9)], .34, 7); a.tube("ToyBlue", [(16.8, Y0 + 5, H - 1.9), (16.8, Y1 - .5, H - 1.9)], .24, 7)
    # lane paint
    for x in (-18, -6, 6, 18): a.r("Yellow", (x, cy, .1), (.45, L - 4, .04))
    for i, x in enumerate((-12, 0, 12)): 
        for y in (-40,): a.text("White", str(i + 1), 4.6, .04, T(x, y, .11, 0, -90))
        for k in range(3): p = -26 + k*8; [a.poly("White", [(x + s*2.2, p + 1.6, .1), (x, p, .1), (x, p + 1.1, .1), (x + s*2.2, p + 2.7, .1)][::s]) for s in (-1, 1)]
    # back wall: big sign, workbench, pegboard, tyres, tool chests
    B = T(0, Y1, 0); a.w("Plum", 0, 14.6, 26, 9, .4, B); [a.w("Brass", 0, 14.6 + s*4.6, 26.4, .3, .6, B) for s in (-1, 1)]; a.text("FxPink", "DRIFT", 5.2, .3, B @ T(-5.6, -.6, 16.2), .18); a.text("Cyan", "CLUB", 4.4, .3, B @ T(6.8, -.6, 12.8), .18); a.r("FxAmber", (0, -.6, 10.9), (16, .2, .3), B)
    a.r("WoodDark", (-13, Y1 - 1.6, 3.1), (9, 2.6, .5)); [a.r("InkSoft", (-13 + q*4, Y1 - 1.6, 1.5), (.5, 2.2, 3)) for q in (-1, 1)]; a.r("Wood", (-13, Y1 - .3, 7.6), (9, .3, 3.4)); [a.r(r.choice(["Rim", "Red", "Ink", "Yellow", "ToyBlue"]), (-16.6 + k*.9, Y1 - .6, 7.6 + (k % 3)*.4), (.24, .2, r.uniform(1, 2.2))) for k in range(9)]; a.box("Red", (-11, Y1 - 1.6, 3.9), (2, 1.2, 1.0), .15); a.lathe("Rim", [(.5, 3.4), (.5, 4.4), (.3, 4.6), (0, 4.6)], 10, T(-15, Y1 - 1.4, 0))
    for x in (12, 15.6): a.box("Red", (x, Y1 - 1.6, 2.6), (3.3, 2.4, 4.4), .15); [a.r("Rim", (x, Y1 - 2.85, 1.1 + k*.8), (2.8, .1, .12)) or a.r("RedDeep", (x, Y1 - 2.82, 1.45 + k*.8), (2.9, .06, .08)) for k in range(5)]
    for s, ys in ((-1, (-36.5, -7.5)), (1, (-26.8,))):
        for y in ys:                                                    # tyre racks along the walls
            a.r("InkSoft", (s*20, y, 4.4), (2.2, 6.6, .3)); a.r("InkSoft", (s*20, y, .7), (2.2, 6.6, .3)); [a.r("InkSoft", (s*20, y + q*3.3, 3.6), (2.0, .3, 7)) for q in (-1, 1)]
            for z in (2.2, 5.9): [a.lathe("Tyre", [(.7, 0), (1.35, .05), (1.45, .4), (1.35, .75), (.7, .8)], 14, T(s*20, y - 2.8 + k*1.0, z, rx=-90)) for k in range(6)]
    for s, y, t, c in ((1, -36.5, "SLIDE\nWAYS", "Coral"), (-1, -26.8, "PARK IT\nANYWAY", "ToyBlue"), (1, -7.5, "NO\nBRAKES", "Plum"), (-1, -17.2, "FULL\nLOCK", "MintDeep"), (1, -17.2, "TEN\nTENTHS", "Terracotta")): M = T(s*X, y, 0, 90*s); a.w(c, 0, 12.6, 6.4, 7.6, .2, M); a.w("Vanilla", 0, 12.6, 5.8, 7.0, .08, M, .2); a.w(c, 0, 12.6, 5.4, 6.6, .06, M, .28); a.text("Vanilla", t, 1.5, .1, M @ T(0, -.4, 12.6))
    for y in (-37, -8): a.lathe("ToyBlue" if y < -20 else "Red", [(1.1, 0), (1.1, 1.3), (1.2, 1.4), (1.1, 1.5), (1.1, 2.8), (1.2, 2.9), (1.1, 3), (0, 3)], 16, T(20*(1 if y > -20 else 1), y - .4 + (7 if y < -20 else -3), 0))
    a.finish()
def door():
    a = Kit("GarageSlat"); a.r("Bronze", (0, 0, .85), (34.2, .5, 1.62)); a.r("BronzeDark", (0, 0, .04), (34.2, .4, .12)); [a.r("Brass", (0, s*.27, .85), (33.4, .06, .24)) for s in (-1, 1)]; a.finish()
    a = Kit("GarageSlatEnd"); a.r("Ink", (0, 0, .5), (34.2, .7, 1.0)); [a.r("Yellow", (-16.2 + k*2.7, s*.37, .5), (1.35, .05, .9)) for k in range(13) for s in (-1, 1)]; a.r("Rubber", (0, 0, .06), (34.2, .9, .16)); a.finish()
KINDS = ["Tree-Base", "Tree-Main", "Tree-CrownA", "Tree-CrownB", "Tree-CrownC", "Cherry-Base", "Cherry-Main", "Cherry-CrownA", "Cherry-CrownB", "Cherry-CrownC", "TrafficLight-Base", "TrafficLight-Main", "TrafficLight-HeadA", "TrafficLight-HeadB", "TrafficLight-Walk"]
HALL = ["GarageHall", "GarageSlat", "GarageSlatEnd"]
def build(): tree("Tree", ("Leafy", "LeafyL", "LeafyD"), False); tree("Cherry", ("Blossom", "BlossomL", "BlossomD"), True); signal(); hall(); door(); marker()
