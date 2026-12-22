# Dressing for the drivable levels: car park, arcade, market hall, the drive-through mall, and the park and pier pieces.
# Everything is written in map coordinates (Roblox x, z); each asset's own origin is ORIGIN[name].
# The driving surfaces and colliders are plain parts made by BuildCity.luau. Keep the numbers in step with it.
from lite import *
import lite
ORIGIN = {"CarPark": (333, 493), "Arcade": (433, 517), "Market": (303, 748), "Mall": (65, 493.5), "Wheel": (0, 0), "WheelStand": (0, 0), "Bandstand": (0, 0), "Boat": (0, 0)}
class Level(Lite):
    def __init__(self, n): super().__init__(n); self.ox, self.oz = ORIGIN[n]
    def b(self, col, x0, z0, x1, z1, y0, y1, skip=""): self.r(col, ((x0 + x1)/2 - self.ox, self.oz - (z0 + z1)/2, (y0 + y1)/2), (x1 - x0, z1 - z0, y1 - y0), None, skip)
    def paint(self, col, x0, z0, x1, z1, y): self.q(col, [(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)])
    def q(self, col, pts): self.poly(col, [(x - self.ox, self.oz - z, y) for x, y, z in pts])
    def face(self, x, z, side): return T(x - self.ox, self.oz - z, 0, {"S": 0, "E": 90, "N": 180, "W": -90}[side])
    def rail(self, x0, z0, x1, z1, y, h=4, cap="Gold", body="Cream"):
        self.b(body, x0, z0, x1, z1, y, y + h - .6, "d"); g = .2; self.b(cap, x0 - g, z0 - g, x1 + g, z1 + g, y + h - .6, y + h)
COLS = [(277.5, 413.5), (315, 413.5), (352.5, 413.5), (277.5, 573.5), (315, 573.5), (352.5, 573.5), (388.5, 573.5)]
def chevrons(a, x, w, za, ya, zb, yb, n, col="Haz", t=1.6, lift=.06):
    """Vs up a slope from (za, ya) to (zb, yb)."""
    f = lambda k: (za + (zb - za)*k, ya + (yb - ya)*k + lift); L = math.hypot(zb - za, yb - ya); s = 1 if zb < za else -1
    for i in range(n):
        k = (i + .3)/n; d, e = w*.42/L, t/L*1.5
        for m in (-1, 1):
            p = [(x, *f(k + d)[::-1]), (x, *f(k + d + e)[::-1]), (x + m*w*.42, *f(k + e)[::-1]), (x + m*w*.42, *f(k)[::-1])]; a.q(col, p[::(-1 if m*s > 0 else 1)])
def carpark():
    """One open roof and one long ramp up from the north street. No columns up there, nothing to thread."""
    a = Level("CarPark"); y = 18
    for k, (x, z) in enumerate(COLS): a.b("Conc", x - 1.1, z - 1.1, x + 1.1, z + 1.1, 4, 16.5, "td"); a.b("Coral" if k % 2 else "Teal", x - 1.4, z - 1.4, x + 1.4, z + 1.4, 0, 4, "d")
    for x0, z0, x1, z1 in ((276, 411.6, 354, 412), (276, 575, 390, 575.4), (275.6, 411.6, 276, 575.4), (390, 502, 390.4, 575.4)): a.b("Trim", x0, z0, x1, z1, y - 2.2, y + .2)
    a.rail(276, 412, 354, 413.5, y); a.rail(276, 413.5, 277.5, 575, y); a.rail(352.5, 413.5, 354, 502, y, 4, "Haz"); a.rail(277.5, 573.5, 282, 575, y); a.rail(324, 573.5, 390, 575, y); a.rail(388.5, 502, 390, 507, y); a.rail(388.5, 543, 390, 573.5, y)
    for x in (292, 330):
        for z in (430, 470, 510, 550): a.b("CityGlow", x - 6, z - .5, x + 6, z + .5, y - 1.75, y - 1.5, "t")
    for x in range(286, 353, 11): a.paint("Trim", x - .3, 414, x + .3, 428, y + .06)
    # big flowing arrow round the roof: up, across, back, off the edge
    chevrons(a, 372, 24, 416, .9, 498, 17.2, 5, "Trim")
    for q in range(4): z = 440 + q*24; chevrons(a, 303, 20, z, y, z + 10, y, 1, "Haz", 2.2)
    # parapet lamps
    for x, z in ((277, 412.8), (353, 412.8), (277, 574), (389, 574)): a.b("Iron", x - .3, z - .3, x + .3, z + .3, y + 4, y + 13, "td"); a.b("CityGlow", x - 1.2, z - 1.2, x + 1.2, z + 1.2, y + 13, y + 14.6)
    # picture signs: a big P over each way in, an up arrow over the ramp
    for x, z, f in ((315, 411.6, "N"), (303, 575.4, "S"), (275.6, 493, "W")): F = a.face(x, z, f); a.w("Indigo", 0, 24, 11, 11, 1.2, F); a.w2("Cream", 0, 24, 9.6, 9.6, F, 1.24); sym(a, F, 0, 24, "P", 4.4, 1.3)
    for x in (353.2, 390.8): a.b("Haz", x - .8, 411, x + .8, 412.6, 0, 26)
    a.b("Haz", 352.4, 411, 391.6, 412.6, 26, 29); F = a.face(372, 411, "N"); a.w("Indigo", 0, 27.5, 10, 10, .8, F); sym(a, F, 0, 27.6, "up", 3.8, .9)
    for x0, x1 in ((352.5, 354), (390, 391)): a.hexa("Trim", [(x - a.ox, a.oz - z, h) for x, z, h in ((x0, 502, 0), (x1, 502, 0), (x1, 412, 0), (x0, 412, 0), (x0, 502, 21), (x1, 502, 21), (x1, 412, 3), (x0, 412, 3))], None, "d")
    a.finish()
def arcade():
    a = Level("Arcade"); r = random.Random(4)
    wall, dark, trim = "RoseL", "IndigoD", "Cream"
    a.b(wall, 390, 480, 476, 512, 0, 19.5, "td"); a.b(wall, 390, 542, 476, 575, 0, 19.5, "td"); a.b(wall, 424, 459, 476, 480, 0, 19.5, "tdf")
    for x0, z0, x1, z1 in ((390, 575, 476.6, 575.6), (476, 459, 476.6, 575), (424, 458.4, 476.6, 459)): a.b(trim, x0, z0, x1, z1, 19, 21.2)
    a.rail(390, 573.5, 396, 575, 21); a.rail(424, 573.5, 476, 575, 21); a.rail(474.5, 459, 476, 573.5, 21); a.rail(390, 480, 391.5, 497, 21); a.rail(390, 543, 391.5, 573.5, 21); a.rail(390, 480, 396, 481.5, 21); a.rail(424, 459, 425.5, 481.5, 21); a.rail(425.5, 459, 474.5, 460.5, 21)
    S = a.face(433, 575, "S"); shopfront(a, S, 84, 13, dark, -12, r, 8, blade=False, kind=("game", "game", "record"), pw=13); canopy(a, S, 80, 14.4, 6, "Coral", "Cream", 9); isign(a, S, 17, 60, 4, dark, "Gold", "game", 4)
    E = a.face(476, 558.5, "E"); shopfront(a, E, 32, 13, dark, 0, r, blade=False, kind="noodle"); canopy(a, E, 28, 14.4, 5, "Coral", "Cream", 5); E = a.face(476, 485.5, "E"); shopfront(a, E, 52, 13, dark, 10, r, blade=False, kind=("skate", "book")); canopy(a, E, 48, 14.4, 5, "Teal", "Cream", 7)
    # tunnel: lit ribs, tiled walls, a framed mouth at each end
    for i in range(7):
        x = 396 + i*12.4; a.b("Gold" if i % 2 else "Coral", x - .8, 512, x + .8, 512.5, 0, 19.4, "fd"); a.b("Gold" if i % 2 else "Coral", x - .8, 541.5, x + .8, 542, 0, 19.4, "bd"); a.b("CityGlow", x - .6, 513, x + .6, 541, 19.25, 19.45, "t")
    for z, s in ((512.05, 1), (541.95, -1)): p = [(390.2, 2.6, z), (475.8, 2.6, z), (475.8, 6.6, z), (390.2, 6.6, z)]; a.q("Teal", p if s > 0 else p[::-1])
    # the drive-through: game cabinets, posters and hanging stars instead of bare tile
    for k, x in enumerate(range(402, 474, 12)):
        for z, f in ((512, "S"), (542, "N")):
            F = a.face(x, z, f); c = ("NeonPink", "NeonTeal", "NeonGold")[(k + (f == "N")) % 3]; a.w("Indigo", 0, 11.6, 7.4, 7.4, .5, F); a.w2(c, 0, 11.6, 6.8, 6.8, F, .55); a.w2("IndigoD", 0, 11.6, 6, 6, F, .6); sym(a, F, 0, 11.6, ("game", "star", "cone", "record", "donut", "noodle")[(k*2 + (f == "N")) % 6], 2.3, .65)
    F = a.face(476.6, 527, "E"); [a.w2("CityGlow", x, 20.2, 1, 1, F, .1) for x in range(-13, 14, 3)]
    for z in (511, 543): a.b("Haz", 476, z - 1, 477, z + 1, 0, 19.5)
    # ramp cheeks follow the slope
    for x0, x1 in ((391, 396), (424, 428)):
        z1 = 480 if x0 < 400 else 459; y1 = 3 + 21*(z1 - 410)/70; o = lambda x, z, y: (x - a.ox, a.oz - z, y)
        a.hexa(trim, [o(x0, z1, 0), o(x1, z1, 0), o(x1, 410, 0), o(x0, 410, 0), o(x0, z1, y1), o(x1, z1, y1), o(x1, 410, 3), o(x0, 410, 3)], None, "d")
    chevrons(a, 410, 20, 414, 1.2, 476, 19.8, 4, "Trim")
    for q in range(2): chevrons(a, 410, 20, 510 + q*18, 21, 520 + q*18, 21, 1, "Haz", 2.2)
    a.finish()
def market():
    a = Level("Market"); r = random.Random(9); wall, dark, trim = "Stucco", "GreenD", "Cream"
    a.b(wall, 274, 668, 332, 762, 0, 16.5, "td"); a.b(wall, 306, 762, 332, 829, 0, 16.5, "tdb")
    for x0, z0, x1, z1 in ((273.4, 649.4, 332.6, 650), (332, 650, 332.6, 829.6), (273.4, 650, 274, 762), (306, 829, 332, 829.6)): a.b(trim, x0, z0, x1, z1, 16, 18.2)
    a.b("ConcD", 274, 650, 332, 668, 16, 16.45, "t"); [a.hexa("Iron", [(x - a.ox + u, a.oz - z, y) for x, z, y, u in ((q, 668, 8, -.6), (q, 668, 8, .6), (q, 667, 8, .6), (q, 667, 8, -.6), (q, 652, 16, -.6), (q, 652, 16, .6), (q, 650.6, 16, .6), (q, 650.6, 16, -.6))]) for q in (276, 303, 330)]
    a.rail(274, 650, 275.5, 696, 18, 4, "Green"); a.rail(274, 744, 275.5, 762, 18, 4, "Green"); a.rail(330.5, 650, 332, 690, 18, 4, "Green"); a.rail(330.5, 756, 332, 829, 18, 4, "Green"); a.rail(306, 827.5, 330.5, 829, 18, 4, "Green"); a.rail(306, 763, 307.5, 827.5, 18, 2.6, "Haz")
    N = a.face(290, 668, "N"); shopfront(a, N, 32, 12, dark, 0, r, 7, blade=False, kind="apple"); canopy(a, N, 30, 13.4, 5, "Green", "Cream", 5); N = a.face(303, 668, "N"); isign(a, N, 15.6, 50, 3.4, dark, "Gold", "apple", 3.2)
    E = a.face(332, 748, "E"); shopfront(a, E, 158, 12, dark, 12, r, 9, blade=False, kind=("flower", "deli", "apple", "apple", "cup", "donut"), pw=13); canopy(a, E, 150, 13.4, 6, "Green", "Cream", 17); [isign(a, E @ T(u, 0, 0), 15.8, 44, 3.4, dark, "Gold", k, 3.4) for u, k in ((-54, "flower"), (0, "apple"), (54, "donut"))]
    W = a.face(274, 715, "W"); shopfront(a, W, 92, 12, dark, -10, r, 8, blade=False, kind=("apple", "deli", "flower"), pw=13); canopy(a, W, 88, 13.4, 5, "Green", "Cream", 11)
    S = a.face(319, 829, "S"); shopfront(a, S, 25, 12, dark, 0, r, 6, blade=False, kind="donut"); canopy(a, S, 22, 13.4, 4, "Green", "Cream", 3)
    o = lambda x, z, y: (x - a.ox, a.oz - z, y); a.hexa(trim, [o(274, 829, 0), o(276, 829, 0), o(276, 762, 0), o(274, 762, 0), o(274, 829, 3), o(276, 829, 3), o(276, 762, 21.4), o(274, 762, 21.4)], None, "d")
    chevrons(a, 291, 22, 825, 1.1, 766, 16.9, 4, "Haz")
    # landing target on the roof
    for k, (h, c) in enumerate(((11, "Cherry"), (8, "Trim"), (5, "Cherry"), (2, "Trim"))): a.lathe(c, [(h, 0), (0, .02)], 18, T(297 - a.ox, a.oz - 688, 18.05 + k*.05))
    a.finish()
# mall: four shop blocks round a cross of two 60 wide halls. Truck drives straight through both, or up the ramp and out over the park
MALL = {"NW": (-40, 420, 35, 466), "NE": (95, 420, 170, 466), "SW": (-40, 526, 35, 567), "SE": (95, 526, 170, 567)}
SHOPS = {"NW": (("record", "game"), ("cup",), ("cup", "record"), ("shirt",)), "NE": (("shirt", "flower"), ("donut",), ("shirt", "book"), ("noodle",)), "SW": (("skate", "shirt"), ("noodle",), ("noodle", "skate"), ("game",)), "SE": (("book", "donut"), ("flower",), ("donut", "cone"), ("deli",))}
def mall():
    a = Level("Mall"); r = random.Random(21); H = 34; wall, dark, trim = "Cream", "TealD", "Coral"
    for k, (x0, z0, x1, z1) in MALL.items():
        a.b(wall, x0, z0, x1, z1, 0, H, "td"); a.b("TarL", x0, z0, x1, z1, H - .2, H, "d"); n, w = k[0] == "N", k[1] == "W"; cx, cz = (x0 + x1)/2, (z0 + z1)/2; L, D = x1 - x0, z1 - z0; own = SHOPS[k]
        hall, side, out, end = a.face(cx, z1 if n else z0, "S" if n else "N"), a.face(x1 if w else x0, cz, "E" if w else "W"), a.face(cx, z0 if n else z1, "N" if n else "S"), a.face(x0 if w else x1, cz, "W" if w else "E")
        shopfront(a, hall, L, 13, dark, 0, r, 6, blade=False, kind=own[0], pw=15); shopfront(a, side, D, 13, "Indigo", 0, r, 6, blade=False, kind=own[1], pw=14); shopfront(a, out, L, 13, dark, L*.2, r, 6, blade=False, kind=own[2], pw=18); shopfront(a, end, D, 13, "Indigo", 0, r, 6, blade=False, kind=own[3], pw=16)
        for F, l, kinds in ((hall, L, own[0]), (side, D, own[1]), (out, L, own[2]), (end, D, own[3])):
            m = len(kinds)
            for i, q in enumerate(kinds): isign(a, F @ T(-l/2 + (i + .5)*l/m, 0, 0), 15.6, l/m - 1, 4, trim if i % 2 == 0 else "Teal", "Cream", q, 3.6)
            c = int(l/11)
            for i in range(c): x = -l/2 + (i + .5)*l/c; a.w(wall, x, 26, 6.6, 9.4, .5, F); a.w2(glass(r, .4), x, 26, 5.4, 8.2, F, .55)
        for F, l in ((hall, L), (side, D)): a.w("Gold", 0, 20.6, l, .5, 2.6, F); a.w("PlankL", 0, 19.4, l, .8, 2.4, F)   # gallery ledge
    # roof: arches with long lamps, open sky between, flags across the middle
    def beam(x0, z0, x1, z1): a.b("Teal", x0, z0, x1, z1, H - 2.4, H); 
    for x in list(range(-36, 36, 18)) + list(range(100, 172, 18)): beam(x - .9, 466, x + .9, 526); a.b("CityGlow", x - .5, 476, x + .5, 516, H - 2.9, H - 2.5, "t")
    for z in (424, 442, 458, 540, 556): beam(35, z - .9, 95, z + .9); a.b("CityGlow", 45, z - .5, 85, z + .5, H - 2.9, H - 2.5, "t")
    for x0, z0, x1, z1 in ((33, 464, 97, 467), (33, 525, 97, 528), (34, 464, 37, 528), (93, 464, 96, 528)): beam(x0, z0, x1, z1)
    o = lambda x, z, y: (x - a.ox, a.oz - z, y)
    for x0, z0, x1, z1 in ((36, 467, 94, 525), (94, 467, 36, 525)):
        for i in range(12): u, v = (i + .15)/12, (i + .85)/12; f = lambda t: (x0 + (x1 - x0)*t, z0 + (z1 - z0)*t, 31 - 14*t*(1 - t)); p, q = f(u), f(v); m = f((u + v)/2); c = ("Coral", "Lemon", "Teal", "Milk")[i % 4]; a.poly(c, [o(*p), o(*q), o(m[0], m[1], m[2] - 3)]); a.poly(c, [o(*q), o(*p), o(m[0], m[1], m[2] - 3)])
    # gates: a picture over every way in
    for (x, z, f), k, l in (((65, 420, "N"), "bag", 60), ((65, 567, "S"), "cone", 60), ((-40, 496, "W"), "cone", 60), ((170, 496, "E"), "bag", 60)):
        F = a.face(x, z, f); a.w("Indigo", 0, H + 1.5, l + 6, 6, 1.6, F, -.8, ""); a.w("Cream", 0, H + 5, l + 8, 1, 2.2, F, -1.1, ""); N = F @ T(0, -.8, H + 6, rx=90); a.lathe("Cream", [(8.4, 0), (8.4, 1), (0, 1)], 20, N); disc(a, "Teal" if k == "bag" else "Coral", F, 0, H + 6, 7.4, 1.9, 20); sym(a, F, 0, H + 5.6, k, 4.6, 1.95)
        for s in (-1, 1): [a.w2("CityGlow", s*(12 + q*4), H + 1.5, 1.3, 1.3, F, .86) for q in range(5)]; a.w("Coral", s*(l/2 - .6), H/2 - .7, 1.6, H - 1.4, 1.2, F)
    a.finish()
def pier():
    # wheel faces -Y and turns about Y; the game spins it
    a = Lite("Wheel"); R = 40; n = 12; ring = lambda r, y: [(r*math.cos(k*2*math.pi/24), y, r*math.sin(k*2*math.pi/24)) for k in range(24)]
    for y in (-2.4, 2.4): a.tube("Cream", ring(R, y), .7, 4, closed=True); a.tube("Coral", ring(R*.62, y), .45, 4, closed=True)
    for k in range(n):
        M = T(0, 0, 0) @ Matrix.Rotation(k*2*math.pi/n, 4, 'Y'); [a.r("Cream" if k % 2 else "Coral", (R/2, y, 0), (R, .5, .6), M, "lr") for y in (-2.4, 2.4)]; a.r("Iron", (R, 0, 0), (.6, 5, .6), M)
        t = k*2*math.pi/n; x, z = R*math.cos(t), R*math.sin(t); c = ("Tomato", "Lemon", "Teal", "Blossom", "LeafyL", "Grape")[k % 6]; a.lathe(c, [(0, -2.6), (2.7, -2.6), (3.1, 0)], 8, T(x, 0, z)); a.lathe(c, [(3.1, 0), (2.7, 2.4), (0, 3.4)], 8, T(x, 0, z)); a.lathe("Cream", [(3.25, -.5), (3.25, .5)], 8, T(x, 0, z))
        for y in (-2.8, ): a.w2("CityGlow", (R - 4)*math.cos(t + .26), (R - 4)*math.sin(t + .26), 1.4, 1.4, T(0, 0, 0), 2.9); a.w2("CityGlow", (R - 14)*math.cos(t), (R - 14)*math.sin(t), 1.4, 1.4, T(0, 0, 0), 2.9)
    a.lathe("Gold", [(0, -4), (3.4, -4), (3.4, 4), (0, 4)], 12, T(0, 0, 0, rx=90)); sym(a, T(0, 0, 0), 0, 0, "star", 2.4, 4.1); a.finish()
    a = Lite("WheelStand")
    for y in (-6, 6):
        for s in (-1, 1): a.tube("TealD", [(s*17, y*1.5, 0), (0, y, 47)], 1.3, 6)
        a.r("TealD", (0, y*1.25, 20), (18, 1, 1.4))
    a.r("PlankD", (0, 0, .8), (42, 24, 1.6), skip="d"); a.r("Coral", (0, 0, 2), (30, 14, 1), skip="d"); a.lathe("Iron", [(0, -8), (1.2, -8), (1.2, 8), (0, 8)], 8, T(0, 0, 47, rx=90)); a.finish()
    a = Lite("Bandstand"); R = 11
    a.lathe("Trim", [(R + 2, 0), (R + 2, 1.2), (0, 1.2)], 12); a.lathe("PlankL", [(R + .6, 1.2), (R + .6, 2.2), (0, 2.2)], 12)
    for k in range(8): t = (k + .5)*math.pi/4; x, y = R*math.cos(t), R*math.sin(t); a.r("Cream", (x, y, 8), (.9, .9, 12), skip="td"); a.r("CityGlow", (x*.93, y*.93, 13), (1, 1, 1.2))
    a.lathe("Coral", [(R + 2.4, 14), (R + 2.4, 15), (4, 21)], 8, T(0, 0, 0, 22.5)); a.lathe("Cream", [(4.4, 21), (3.4, 23.4), (0, 25)], 8, T(0, 0, 0, 22.5)); a.lathe("Gold", [(0, 24.6), (1.1, 26), (0, 27.4)], 8); a.r("Indigo", (0, 1, 4.2), (6, 2.4, 4)); a.w("Milk", 0, 4.6, 5.4, .8, .8, T(0, 0, 0), .2); person(a, T(0, 0, 0), 4.4, 2.2, "Teal", 1); a.finish()
    a = Lite("Boat"); a.loft("Milk", [(0, [(-9, 0), (0, -2.6), (8, -2), (8, 2), (0, 2.6)]), (3, [(-12, 0), (0, -3.8), (9.4, -3), (9.4, 3), (0, 3.8)])]); a.loft("Coral", [(3, [(-12, 0), (0, -3.8), (9.4, -3), (9.4, 3), (0, 3.8)]), (3.8, [(-12.4, 0), (0, -4), (9.6, -3.2), (9.6, 3.2), (0, 4)])]); a.r("Plank", (0, 0, 14), (.5, .5, 21), skip="d")
    for p, c in (([(.6, 0, 6), (8.6, 0, 6), (.6, 0, 23)], "Cream"), ([(-.6, 0, 7), (-.6, 0, 21), (-9, 0, 5.6)], "Lemon")): a.poly(c, p); a.poly(c, p[::-1])
    a.finish()
def levels(): carpark(); arcade(); market(); mall(); pier()
HOUSE = ["Brown", "RedBay", "Lime", "TealHouse", "Blush", "Ochre", "TenRed", "TenTan", "TenPlum", "CastCream", "CastSage", "Firehouse", "Theatre", "ShopCafe", "ShopRecords", "ShopMarket", "ShopWash", "ShopDonut", "PrewarTan", "PrewarRed", "Flatiron", "ModernTeal", "ModernBlue"]
def export_levels(folder):
    """Second pass over the kit: richer houses plus the level dressing, in one file."""
    import base; lite.houses(); levels(); names = HOUSE + list(ORIGIN); return base.export(os.path.join(folder, "CityMore.glb"), names + ["Origin-Mark"])
