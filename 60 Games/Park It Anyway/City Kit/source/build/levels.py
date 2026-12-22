# Dressing for the drivable levels: car park, arcade, market hall and the street kickers.
# Everything is written in map coordinates (Roblox x, z); each asset's own origin is ORIGIN[name].
# The driving surfaces and colliders are plain parts made by BuildCity.luau. Keep the numbers in step with it.
from lite import *
import lite
ORIGIN = {"CarPark": (333, 493), "Arcade": (433, 517), "Market": (303, 748), "Kicker": (0, 0)}
class Level(Lite):
    def __init__(self, n): super().__init__(n); self.ox, self.oz = ORIGIN[n]
    def b(self, col, x0, z0, x1, z1, y0, y1, skip=""): self.r(col, ((x0 + x1)/2 - self.ox, self.oz - (z0 + z1)/2, (y0 + y1)/2), (x1 - x0, z1 - z0, y1 - y0), None, skip)
    def paint(self, col, x0, z0, x1, z1, y): self.q(col, [(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)])
    def q(self, col, pts): self.poly(col, [(x - self.ox, self.oz - z, y) for x, y, z in pts])
    def face(self, x, z, side): return T(x - self.ox, self.oz - z, 0, {"S": 0, "E": 90, "N": 180, "W": -90}[side])
    def rail(self, x0, z0, x1, z1, y, h=4, cap="Gold", body="Cream"):
        self.b(body, x0, z0, x1, z1, y, y + h - .6, "d"); g = .2; self.b(cap, x0 - g, z0 - g, x1 + g, z1 + g, y + h - .6, y + h)
COLS = [(277.5, 413.5), (305, 413.5), (333, 413.5), (361, 413.5), (388.5, 413.5), (277.5, 573.5), (305, 573.5), (333, 573.5), (361, 573.5), (388.5, 573.5), (277.5, 454), (277.5, 494), (277.5, 547), (388.5, 454), (388.5, 494), (388.5, 547)]
def chevrons(a, x, w, za, ya, zb, yb, n, col="Haz", t=1.6, lift=.06):
    """Vs up a slope from (za, ya) to (zb, yb)."""
    f = lambda k: (za + (zb - za)*k, ya + (yb - ya)*k + lift); L = math.hypot(zb - za, yb - ya); s = 1 if zb < za else -1
    for i in range(n):
        k = (i + .3)/n; d, e = w*.42/L, t/L*1.5
        for m in (-1, 1):
            p = [(x, *f(k + d)[::-1]), (x, *f(k + d + e)[::-1]), (x + m*w*.42, *f(k + e)[::-1]), (x + m*w*.42, *f(k)[::-1])]; a.q(col, p[::(-1 if m*s > 0 else 1)])
def carpark():
    a = Level("CarPark")
    for y, c in ((0, "Coral"), (18, "Teal")):
        for x, z in COLS: a.b("Conc", x - 1.1, z - 1.1, x + 1.1, z + 1.1, y + 4, y + 16.5, "td"); a.b(c, x - 1.4, z - 1.4, x + 1.4, z + 1.4, y, y + 4, "d")
    for y in (18, 36):
        for x0, z0, x1, z1 in ((276, 411.6, 390, 412), (276, 575, 390, 575.4), (275.6, 411.6, 276, 575.4), (390, 411.6, 390.4, 575.4)): a.b("Trim", x0, z0, x1, z1, y - 2.2, y + .2)
        a.rail(276, 412, 390, 413.5, y); a.rail(276, 413.5, 277.5, 575, y); a.rail(304.5 if y == 36 else 277.5, 573.5, 390, 575, y)
        for x in (300, 319, 347, 375):
            for z in (424, 440, 520 if x < 360 else 556, 564): 
                if not (y == 36 and x == 300 and z == 440): a.b("CityGlow", x - 5, z - .5, x + 5, z + .5, y - 1.75, y - 1.5, "t")
    a.rail(388.5, 413.5, 390, 573.5, 18); a.rail(388.5, 413.5, 390, 498, 36); a.rail(388.5, 542, 390, 573.5, 36)
    a.rail(360.5, 448, 362, 503.5, 18, 3.5, "Haz"); a.rail(362, 502, 388.5, 503.5, 18, 3.5, "Haz"); a.rail(304, 449, 305.5, 504, 36, 3.5, "Haz"); a.rail(277.5, 448.5, 304, 450, 36, 3.5, "Haz")
    # stall lines
    for y, z0, z1, xs in ((18, 414, 428, range(312, 361, 11)), (18, 560, 573, range(312, 361, 11)), (36, 414, 428, range(314, 384, 11)), (36, 560, 573, range(318, 384, 11))):
        for x in xs: a.paint("Trim", x - .3, z0, x + .3, z1, y + .06)
    for z in range(440, 500, 11): a.paint("Trim", 374, z - .3, 388, z + .3, 36.06)
    # ramps: stripes up the lanes, landing mark by the drop, the big launch deck
    chevrons(a, 375, 20, 508, 1.13, 452, 16.9, 4, "Trim"); chevrons(a, 291, 20, 444, 19.1, 500, 34.9, 4, "Trim"); chevrons(a, 291, 22, 573, 37.1, 603, 46.3, 3, "CherryD")
    for k in range(4): a.paint("Haz", 378 + k*2.6, 503, 379.2 + k*2.6, 537, 36.06)
    for x in (277.4, 304.6):   # launch deck cheeks and braces
        p = [(x, 36, 565), (x, 36, 577), (x, 44.9, 602.6), (x, 46.3, 603), (x, 37.1, 573)]; a.q("Orange", p); a.q("Orange", p[::-1])
        a.tube("Iron", [(x - a.ox, a.oz - 575, 20), (x - a.ox, a.oz - 599, 43.4)], .5, 4); a.tube("Iron", [(x - a.ox, a.oz - 575, 34), (x - a.ox, a.oz - 588, 40)], .4, 4)
    a.b("Haz", 277.6, 602.6, 304.4, 603.3, 44.6, 46.2)
    S = a.face(347, 575.4, "S"); a.w("Indigo", 0, 27, 40, 9, 1.2, S); a.say("NeonGold", 0, 27, "PARK UP", 7, S, 1.4)
    E = a.face(390.4, 454, "E"); a.w("Indigo", 0, 27, 34, 9, 1.2, E); a.say("NeonGold", 0, 27, "PARK UP", 6, E, 1.4)
    N = a.face(333, 411.6, "N"); a.w("Indigo", 0, 27, 40, 9, 1.2, N); a.say("NeonGold", 0, 27, "PARK UP", 7, N, 1.4)
    W = a.face(275.6, 527, "W"); a.w("Haz", 0, 14.6, 28, 3, .8, W); a.say("Ink", 0, 14.6, "DRIVE THROUGH", 2.4, W, 1.0, 26); W = a.face(375, 575.4, "S"); a.w("Haz", 0, 14.6, 25, 3, .8, W); a.say("Ink", 0, 14.6, "ROOF THIS WAY", 2.2, W, 1.0, 23)
    a.finish()
def arcade():
    a = Level("Arcade"); r = random.Random(4)
    wall, dark, trim = "RoseL", "IndigoD", "Cream"
    a.b(wall, 390, 480, 476, 512, 0, 19.5, "td"); a.b(wall, 390, 542, 476, 575, 0, 19.5, "td"); a.b(wall, 424, 459, 476, 480, 0, 19.5, "tdf")
    for x0, z0, x1, z1 in ((390, 575, 476.6, 575.6), (476, 459, 476.6, 575), (424, 458.4, 476.6, 459)): a.b(trim, x0, z0, x1, z1, 19, 21.2)
    a.rail(390, 573.5, 476, 575, 21); a.rail(474.5, 459, 476, 573.5, 21); a.rail(390, 480, 391.5, 497, 21); a.rail(390, 543, 391.5, 573.5, 21); a.rail(390, 480, 396, 481.5, 21); a.rail(424, 459, 425.5, 481.5, 21); a.rail(425.5, 459, 474.5, 460.5, 21)
    S = a.face(433, 575, "S"); shopfront(a, S, 84, 13, dark, -12, r, 8, blade=False); canopy(a, S, 80, 14.4, 6, "Coral", "Cream", 9); board(a, S, 17, 50, 4, dark, "NeonGold", "MIDNIGHT ARCADE", 3.4)
    E = a.face(476, 558.5, "E"); shopfront(a, E, 32, 13, dark, 0, r, blade=False); canopy(a, E, 28, 14.4, 5, "Coral", "Cream", 5); E = a.face(476, 485.5, "E"); shopfront(a, E, 52, 13, dark, 10, r, blade=False); canopy(a, E, 48, 14.4, 5, "Teal", "Cream", 7)
    # tunnel: lit ribs, tiled walls, a framed mouth at each end
    for i in range(7):
        x = 396 + i*12.4; a.b("Gold" if i % 2 else "Coral", x - .8, 512, x + .8, 512.5, 0, 19.4, "fd"); a.b("Gold" if i % 2 else "Coral", x - .8, 541.5, x + .8, 542, 0, 19.4, "bd"); a.b("CityGlow", x - .6, 513, x + .6, 541, 19.25, 19.45, "t")
    for z, s in ((512.05, 1), (541.95, -1)): p = [(390.2, 2.6, z), (475.8, 2.6, z), (475.8, 6.6, z), (390.2, 6.6, z)]; a.q("Teal", p if s > 0 else p[::-1])
    E = a.face(476.6, 527, "E"); a.w("Indigo", 0, 22.6, 36, 6, 1.2, E); a.say("NeonGold", 0, 22.6, "CUT THROUGH", 4.4, E, 1.4, 34)
    for z in (511, 543): a.b("Haz", 476, z - 1, 477, z + 1, 0, 19.5)
    # ramp cheeks follow the slope
    for x0, x1 in ((391, 396), (424, 428)):
        z1 = 480 if x0 < 400 else 459; y1 = 3 + 21*(z1 - 410)/70; o = lambda x, z, y: (x - a.ox, a.oz - z, y)
        a.hexa(trim, [o(x0, z1, 0), o(x1, z1, 0), o(x1, 410, 0), o(x0, 410, 0), o(x0, z1, y1), o(x1, z1, y1), o(x1, 410, 3), o(x0, 410, 3)], None, "d")
    chevrons(a, 410, 20, 414, 1.2, 476, 19.8, 4, "Trim")
    for k in range(5): a.paint("Haz", 396 + k*2.6, 504, 397.2 + k*2.6, 536, 21.06)
    a.finish()
def market():
    a = Level("Market"); r = random.Random(9); wall, dark, trim = "Stucco", "GreenD", "Cream"
    a.b(wall, 274, 668, 332, 762, 0, 16.5, "td"); a.b(wall, 306, 762, 332, 829, 0, 16.5, "tdb")
    for x0, z0, x1, z1 in ((273.4, 649.4, 332.6, 650), (332, 650, 332.6, 829.6), (273.4, 650, 274, 762), (306, 829, 332, 829.6)): a.b(trim, x0, z0, x1, z1, 16, 18.2)
    a.b("ConcD", 274, 650, 332, 668, 16, 16.45, "t"); [a.hexa("Iron", [(x - a.ox + u, a.oz - z, y) for x, z, y, u in ((q, 668, 8, -.6), (q, 668, 8, .6), (q, 667, 8, .6), (q, 667, 8, -.6), (q, 652, 16, -.6), (q, 652, 16, .6), (q, 650.6, 16, .6), (q, 650.6, 16, -.6))]) for q in (276, 303, 330)]
    a.rail(312, 650, 330.5, 651.5, 18, 4, "Green"); a.rail(274, 650, 275.5, 762, 18, 4, "Green"); a.rail(330.5, 650, 332, 829, 18, 4, "Green"); a.rail(306, 827.5, 330.5, 829, 18, 4, "Green"); a.rail(306, 763, 307.5, 827.5, 18, 2.6, "Haz")
    N = a.face(290, 668, "N"); shopfront(a, N, 32, 12, dark, 0, r, 7, blade=False); canopy(a, N, 30, 13.4, 5, "Green", "Cream", 5); N = a.face(303, 668, "N"); board(a, N, 15.2, 44, 3.4, dark, "NeonGold", "NIGHT MARKET", 3)
    E = a.face(332, 748, "E"); shopfront(a, E, 158, 12, dark, 12, r, 9, blade=False); canopy(a, E, 150, 13.4, 6, "Green", "Cream", 17); board(a, E, 15.4, 60, 3.6, dark, "NeonGold", "NIGHT MARKET", 3)
    W = a.face(274, 715, "W"); shopfront(a, W, 92, 12, dark, -10, r, 8, blade=False); canopy(a, W, 88, 13.4, 5, "Green", "Cream", 11)
    S = a.face(319, 829, "S"); shopfront(a, S, 25, 12, dark, 0, r, 6, blade=False); canopy(a, S, 22, 13.4, 4, "Green", "Cream", 3)
    o = lambda x, z, y: (x - a.ox, a.oz - z, y); a.hexa(trim, [o(274, 829, 0), o(276, 829, 0), o(276, 762, 0), o(274, 762, 0), o(274, 829, 3), o(276, 829, 3), o(276, 762, 21.4), o(274, 762, 21.4)], None, "d")
    chevrons(a, 291, 22, 825, 1.1, 766, 16.9, 4, "Haz")
    # landing target on the roof
    for k, (h, c) in enumerate(((11, "Cherry"), (8, "Trim"), (5, "Cherry"), (2, "Trim"))): a.lathe(c, [(h, 0), (0, .02)], 18, T(297 - a.ox, a.oz - 688, 18.05 + k*.05))
    a.finish()
def kicker():
    """Runs along z, 26 up and 26 down, 7 high, 14 wide."""
    a = Level("Kicker")
    for s in (-1, 1):
        chevrons(a, 0, 12, s*24, .54, s*2, 6.46, 2, "CherryD", 1.4)
        for x in (-7.02, 7.02): p = [(x, .1, s*26), (x, .1, 0), (x, 7, 0)]; a.q("PlankD", p); a.q("PlankD", p[::-1])
        for q in (.34, .66): x = s*7.1; a.b("Haz", min(x, x + s*.15), -26*q - .8, max(x, x + s*.15), -26*q + .8, .1, 7*(1 - q)); a.b("Haz", min(x, x + s*.15), 26*q - .8, max(x, x + s*.15), 26*q + .8, .1, 7*(1 - q))
    a.finish()
def levels(): carpark(); arcade(); market(); kicker()
HOUSE = ["Brown", "RedBay", "Lime", "TealHouse", "Blush", "Ochre", "TenRed", "TenTan", "TenPlum", "CastCream", "CastSage", "Firehouse", "Theatre", "ShopCafe", "ShopRecords", "ShopMarket", "ShopWash", "ShopDonut", "PrewarTan", "PrewarRed", "Flatiron", "ModernTeal", "ModernBlue"]
def export_levels(folder):
    """Second pass over the kit: richer houses plus the level dressing, in one file."""
    import base; lite.houses(); levels(); names = HOUSE + list(ORIGIN); return base.export(os.path.join(folder, "CityMore.glb"), names + ["Origin-Mark"])
