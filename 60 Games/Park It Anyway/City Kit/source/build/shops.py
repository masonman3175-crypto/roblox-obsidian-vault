# The four corner shops opposite the garage: real shopfronts, stocked interiors, detailed apartments above.
from base import *
import nyc3
D, HG = 73.0, 16.0
def bay(a, M, x, s, acc, hi, door=False, rnd=None, tr="NeonGold", glow=True):
    """One shopfront bay. s wide, glass from 2 to 9.2, transom to 11.4."""
    i = s - .9
    a.w(hi, x, 9.35, i, .3, .5, M, -.3, ""); a.w(acc, x, 11.55, s, .5, .7, M, -.35, "")
    if not door:
        a.w(acc, x, 1.0, i, 2.0, .5, M, -.25, ""); a.w(hi, x, 1.05, i - 1.4, 1.1, .1, M, .25); a.w(acc, x, 1.05, i - 1.9, .7, .1, M, .32); a.w("Iron", x, .2, s, .4, .72, M, -.3, "")
        a.w(hi, x, 2.12, i, .26, .7, M, -.3, ""); a.r("ShopGlass", (x, 0, 5.75), (i, .1, 7.0), M); a.w(acc, x, 5.7, .2, 7.0, .3, M, -.15, "")
    else:
        a.r("Tile", (x, 1.1, .12), (i, 2.6, .16), M); 
        for k in range(4): a.r("Slate" if k % 2 else hi, (x - i/2 + (k + .5)*i/4, 0, .22), (i/4, 1.1, .06), M)
        for q in (-1, 1): a.r(acc, (x + q*(i/2 - .55), 2.3, 4.6), (1.1, .3, 9.2), M); a.r("ShopGlass", (x + q*(i/2 - .02), 1.15, 5.7), (.1, 2.2, 7), M); a.r(acc, (x + q*(i/2 - .02), 1.15, 1.1), (.24, 2.3, 2.2), M)
        w = i - 2.2; a.r("ShopGlass", (x, 2.3, 5), (w, .1, 8), M)
        for q in (-1, 1): a.r(acc, (x + q*(w/2 - .22), 2.2, 4.6), (.45, .35, 9), M)
        a.r(acc, (x, 2.2, .75), (w, .35, 1.3), M); a.r(acc, (x, 2.2, 8.9), (w, .35, .5), M); a.r("Chrome", (x + w/2 - .75, 1.9, 4.4), (.14, .2, 2.2), M); a.r("Iron", (x - .3, 2.05, 6.7), (2.5, .12, 1.1), M); a.text(tr, "OPEN", .8, .1, M @ T(x - .3, 1.95, 6.7))
    n = 3
    for k in range(n): u = x - i/2 + (k + .5)*i/n; a.r(hi if (k + (1 if door else 0)) % 2 else tr if glow else "PaneC", (u, .05, 10.4), (i/n - .16, .14, 1.7), M)
def pil(a, M, x, acc, hi, z=11.8):
    a.w(acc, x, z/2, .95, z, .95, M, -.45, ""); a.w(hi, x, .7, 1.25, 1.4, 1.2, M, -.5, ""); a.w(hi, x, z - .5, 1.25, .5, 1.2, M, -.5, ""); a.w(hi, x, 6, .4, 6.4, .1, M, .5)
def front(a, M, L, n, acc, hi, doors, aw, rnd, sign, face="Cream", glow="NeonGold", back=None, awn=True):
    s = L/n
    for i in range(n): bay(a, M, -L/2 + (i + .5)*s, s, acc, hi, i in doors, rnd, glow)
    for i in range(n + 1): pil(a, M, max(-L/2 + .5, min(L/2 - .5, -L/2 + i*s)), acc, hi)
    a.w(acc, 0, 13.8, L, 4.0, .9, M, -.4, ""); a.w(hi, 0, 15.95, L + .5, .4, 1.4, M, -.2, ""); a.w(acc, 0, 16.35, L + .9, .4, 1.8, M, -.2, ""); a.w(hi, 0, 11.95, L, .25, .7, M, 0)
    for x0, x1 in sign["frames"]:
        c, w = (x0 + x1)/2, x1 - x0
        for q in (-1, 1): a.w(hi, c, 13.85 + q*1.62, w, .16, .16, M, .5); a.w(hi, c + q*w/2, 13.85, .16, 3.4, .16, M, .5)
    for t, x, sz in sign["text"]: letters(a, M, x, 13.85, t, sz, face, back, .45, .5)
    if awn:
        for x0, x1 in aw["spans"]: awning(a, M, (x0 + x1)/2, x1 - x0, 11.9, 4.6, 2.3, *aw["cols"])
    for x in sign.get("lamps", ()): gooseneck(a, M, x, 16.7)
def blade(a, M, x, z, txt, acc, hi, face, sz=1.3, w=3.4, h=7, neon=None):
    a.r("Iron", (x, -2.4, z + h/2 + .5), (.25, 4.9, .25), M); a.tube("Iron", [M @ Vector((x, 0, z + h/2 + 2)), M @ Vector((x, -4.2, z + h/2 + .5))], .08, 4)
    a.r(acc, (x, -2.7, z), (.7, w, h), M); a.r(hi, (x, -2.7, z), (.5, w + .4, h + .4), M)
    for s in (-1, 1): 
        a.text(face, txt, sz, .14, M @ T(x + s*.42, -2.7, z, rz=90*s), spacing=1.0)
        if neon:
            for q in (-1, 1): a.r(neon, (x + s*.4, -2.7 + q*(w/2 - .22), z), (.1, .13, h - .5), M); a.r(neon, (x + s*.4, -2.7, z + q*(h/2 - .22)), (.1, w - .5, .13), M)
def escape(a, M, x, floors, z0, fh, w=13):
    c = "Iron"
    for f in range(floors):
        z = z0 + f*fh
        for k in range(9): a.r(c, (x - w/2 + (k + .5)*w/9, -2.3, z), (.5, 4.4, .16), M)
        a.r(c, (x, -.2, z - .05), (w, .25, .3), M); a.r(c, (x, -4.5, z - .05), (w, .2, .3), M)
        for h in (1.6, 3.1): a.r(c, (x, -4.5, z + h), (w, .14, .16), M)
        for k in range(12): a.r(c, (x - w/2 + .1 + k*(w - .2)/11, -4.5, z + 1.55), (.11, .11, 3.1), M)
        for s in (-1, 1): a.r(c, (x + s*w/2, -2.3, z + 3.1), (.14, 4.4, .16), M); a.r(c, (x + s*w/2, -2.3, z + 1.6), (.14, 4.4, .12), M); a.tube(c, [M @ Vector((x + s*(w/2 - .4), 0, z - 2.6)), M @ Vector((x + s*(w/2 - .4), -4, z - .1))], .1, 4)
        if f < floors - 1:
            d = 1 if f % 2 else -1
            for y in (-1.5, -3.7): a.tube(c, [M @ Vector((x - d*3.6, y, z)), M @ Vector((x + d*3.6, y, z + fh))], .13, 4); a.tube(c, [M @ Vector((x - d*3.6, y, z + 2.6)), M @ Vector((x + d*3.6, y, z + fh + 2.6))], .07, 4)
            for k in range(1, 9): a.r(c, (x - d*3.6 + d*7.2*k/9, -2.6, z + fh*k/9), (.85, 2.2, .1), M)
    a.r(c, (x + 4, -3.6, z0 - 3.2), (.12, .12, 6), M); a.r(c, (x + 5.4, -3.6, z0 - 3.2), (.12, .12, 6), M)
    for k in range(6): a.r(c, (x + 4.7, -3.6, z0 - 5.8 + k), (1.4, .1, .1), M)
def upper(a, M, L, floors, wall, trim, frame, rnd, head, bays, fh=10, skipx=None, extra=.5, dens=9, cor=None, band=True):
    z1 = HG + floors*fh; bricks(a, M, -L/2, L/2, HG + 1, z1 - 1, [wall + "D", wall + "L"], rnd, int(L*floors*fh/dens/9)); s = L/bays
    for f in range(floors):
        for i in range(bays): 
            x = -L/2 + (i + .5)*s; window(a, M, x, HG + 2.3 + f*fh, min(4.6, s*.56), 5.6, trim, frame, rnd, head if f < floors - 1 or head == "arch" else "arch" if head == "key" else head, extra if not (skipx and abs(x - skipx) < 7) else 0)
        if band and f: a.w(trim, 0, HG + f*fh + .55, L, .34, .3, M)
    quoins(a, M, L, HG + .8, z1 - .3, trim); cornice(a, M, L, z1 - 1.2, trim, cor or frame, .95)
    a.tube("Iron", [M @ Vector((L/2 - 2.4, -.35, HG)), M @ Vector((L/2 - 2.4, -.35, z1 - 1))], .22, 6)
def shell(a, w, floors, wall, side, fh=10):
    """Solid mass, hollow shop strip along the front (and round the corner)."""
    z1 = HG + floors*fh; s = side or 0; a.r(wall, (-s*.7, .7, (HG + z1)/2), (w - 1.4*abs(s), D - 1.4, z1 - HG)); x0, x1 = -w/2 + (10 if s < 0 else .6), w/2 - (10 if s > 0 else .6)
    a.r("ShopBack", ((x0 + x1)/2, 6, HG/2), (x1 - x0, D - 12, HG)); a.r(wall, (0, 36.1, HG/2), (w, .8, HG)); 
    for q in (-1, 1):
        if q != s: a.r(wall, (q*(w/2 - .3), 0, HG/2), (.6, D, HG))
    a.r("Tile", (0, 0, .1), (w - .6, D - .6, .12)); a.r("Cream", (0, 0, HG - 4.1), (w - .8, D - .8, .2)); return x0, x1, z1
def pend(a, x, y, z=11.8, drop=2.6, c="Iron"):
    a.r(c, (x, y, z - drop/2), (.08, .08, drop)); a.lathe(c, [(.95, 0), (.7, .45), (.18, .75), (.1, .9)], 10, T(x, y, z - drop - .7)); a.lathe("ShopLight", [(0, -.1), (.5, 0), (.6, .08)], 10, T(x, y, z - drop - .7))
def shelf(a, x, y, w, rnd, rz=0, h=7.6, rows=4, cols=("Tomato", "Lemon", "Teal", "Orange", "Milk", "Veg", "Grape", "Blush")):
    M = T(x, y, 0, rz); a.r("PlankD", (0, .55, h/2), (w, .15, h), M)
    for s in (-1, 1): a.r("PlankD", (s*w/2, 0, h/2), (.18, 1.2, h), M)
    for r in range(rows + 1):
        z = .5 + r*(h - .6)/rows; a.r("PlankL", (0, 0, z), (w, 1.2, .14), M)
        if r < rows:
            q = -w/2 + .3
            while q < w/2 - .5: s = rnd.uniform(.35, .62); t = rnd.uniform(.7, 1.25); a.r(rnd.choice(cols), (q + s/2, -.15, z + .07 + t/2), (s*.88, .6, t), M, "bd"); q += s
def crate(a, x, y, z, col, rnd, w=2.3, tilt=-18):
    M = T(x, y, z, 0, tilt); a.r("Plank", (0, 0, .3), (w, 1.7, .6), M)
    for i in range(4):
        for j in range(3): a.lathe(col, [(0, -.24), (.24, -.08), (.27, .06), (0, .28)], 6, M @ T(-w/2 + .35 + i*(w - .7)/3, -.55 + j*.55, .74 + rnd.uniform(0, .1)))
def market():
    a = Kit("ShopMarket"); rnd = random.Random(11); w = 30; F = T(0, -D/2); acc, hi = "Green", "Gold"
    x0, x1, z1 = shell(a, w, 5, "RedB", 0); front(a, F, w, 3, acc, hi, (1,), {"spans": [(-14.6, 14.6)], "cols": ("Green", "Cream")}, rnd, {"frames": [(-13.6, 13.6)], "text": [("SUNNY MARKET", 1.0, 3.0)], "lamps": (-10, -3.4, 3.4, 10)}, "Cream", "NeonGold", "GreenD")
    a.lathe("Gold", [(1.0, 0), (1.0, .4), (0, .4)], 14, F @ T(-11.6, -.6, 13.85, rx=90))
    for i in range(10): q = 2*math.pi*i/10; a.r("Gold", (0, -.75, 1.42), (.2, .2, .5), F @ T(-11.6, 0, 13.85, ry=math.degrees(q)))
    nyc3.market(a, F, w, rnd)
    # inside: produce tables in the windows, shelves, fridge wall, till
    y = -D/2
    for i, (x, cs) in enumerate(((-9.9, ("Tomato", "Orange", "Veg")), (9.9, ("Lemon", "Veg", "Grape")))):
        a.r("Plank", (x, y + 2.2, 1.4), (8, 3.6, 1.6)); 
        for k, c in enumerate(cs): crate(a, x - 2.6 + k*2.6, y + 1.5, 2.3, c, rnd); crate(a, x - 2.6 + k*2.6, y + 3.1, 2.9, cs[(k + 1) % 3], rnd)
    for x in (-11, -5.2): shelf(a, x, y + 11.3, 5.2, rnd)
    for x in (4.8, 10.2):
        a.r("Machine", (x, y + 11.2, 4), (5, 1.2, 8)); a.r("ShopLight", (x, y + 10.55, 7.5), (4.4, .1, .5))
        for r in range(4):
            for k in range(8): a.r(rnd.choice(["Milk", "Orange", "Tomato", "Aqua", "Veg"]), (x - 1.9 + k*.54, y + 10.5, 1.3 + r*1.5), (.36, .3, .95))
            a.r("MachineD", (x, y + 10.4, .75 + r*1.5), (4.6, .5, .1))
        a.r("ShopGlass", (x, y + 10.1, 3.9), (4.7, .08, 6.6))
    a.r("PlankD", (0, y + 8.4, 1.7), (5.6, 2, 3.2)); a.r("Plank", (0, y + 8.4, 3.4), (6, 2.3, .24)); a.r("Iron", (1, y + 8.4, 4), (1.3, 1, 1)); a.r("NeonTeal", (1, y + 7.86, 4.15), (.8, .06, .4))
    for x in (-10, -3.5, 3.5, 10): pend(a, x, y + 6)
    a.w("Cream", 0, 5.4, 6, 1, .1, T(0, y + 11.9)); letters(a, T(0, y + 12), 0, 9.6, "FRESH DAILY", 1.3, "Gold", None, .2, 0)
    # north party wall and back: painted sign
    M = T(-w/2, 0, 0, -90); bricks(a, M, -34, 34, 2, z1 - 2, ["RedBD", "RedBL"], rnd, 90)
    a.w("GreenD", 6, 44, 34, 22, .12, M); a.w("Gold", 6, 44, 32.8, 20.8, .06, M, .1); a.w("Green", 6, 44, 32, 20, .06, M, .14); letters(a, M, 6, 49, "SUNNY", 7.4, "Cream", None, .16, .2); letters(a, M, 6, 40.5, "EST. DAILY", 3.6, "Gold", None, .16, .2)
    for z in (22, 32, 56): window(a, M, -26, z, 4, 5.4, "TrimD", "GreenD", rnd, "flat")
    N = T(w/2, 0, 0, 90); bricks(a, N, -34, 34, 48, z1 - 2, ["RedBD", "RedBL"], rnd, 40); B = T(0, D/2, 0, 180); bricks(a, B, -14, 14, 2, z1, ["RedBD", "RedBL"], rnd, 40)
    for f in range(5):
        for x in (-8, 8): window(a, B, x, 18 + f*10, 4, 5.4, "TrimD", "GreenD", rnd, "flat", .4)
    rooftop(a, w, D, z1, rnd, True, True, "RedB", 3, "Trim"); a.finish()
def cafe():
    a = Kit("ShopCafe"); rnd = random.Random(5); w = 40; F = T(0, -D/2); S = T(w/2, 0, 0, 90); acc, hi = "Cherry", "Cream"
    x0, x1, z1 = shell(a, w, 2.4, "LimeL", 1); AW = ("Cherry", "Cream")
    front(a, F, w, 4, acc, hi, (3,), {"spans": [(-19.6, 9.6)], "cols": AW}, rnd, {"frames": [(-17, 7)], "text": [("JUNIPER", -5, 3.4), ("CAFE", 14.4, 2.4)], "lamps": (-15, -5, 5)}, "Cream", "NeonGold", "CherryD")
    front(a, S, D, 7, acc, hi, (3,), {"spans": [(-36, -5.8), (5.8, 36)], "cols": AW}, rnd, {"frames": [(-34, -7), (7, 34)], "text": [("COFFEE & BAKES", -20.5, 2.5), ("OPEN LATE", 20.5, 2.5), ("JUNIPER", 0, 2.2)], "lamps": (-30, -20.5, -11, 11, 20.5, 30)}, "Cream", "NeonGold", "CherryD")
    nyc3.cafe(a, F, S, w, rnd); blade(a, S, -34.6, 21.5, "C\nA\nF\nE", "Cherry", "Cream", "Cream", 1.5, 3.2, 8.4, "NeonPink")
    # big cup over the corner door
    C = T(w/2 + .2, -D/2 - .2, 0, 45); a.lathe("Cream", [(1.1, 0), (1.9, .5), (2.4, 2.4), (2.5, 3.4), (2.2, 3.4), (2.1, 2.9), (0, 2.8)], 20, C @ T(0, -2.6, 17.2)); a.lathe("PlankD", [(2.1, 3.0), (0, 3.02)], 20, C @ T(0, -2.6, 17.2)); a.lathe("Cherry", [(2.36, 1.2), (2.46, 1.9)], 20, C @ T(0, -2.6, 17.2)); a.lathe("Cherry", [(0, 0), (2.9, .1), (3.1, .4), (0, .3)], 20, C @ T(0, -2.6, 16.8))
    a.tube("Cream", [C @ Vector((2.3 + 1.1*math.sin(q), -2.6, 18.9 + .95*math.cos(q))) for q in [i*math.pi/7 for i in range(8)]], .24, 7)
    for k in range(3): a.tube("NeonGold", [C @ Vector((-1 + k + .35*math.sin(i*1.1 + k), -2.6, 21 + i*.45)) for i in range(7)], .1, 5)
    y = -D/2
    # counter run, espresso machine, pastry case, menu
    a.r("PlankD", (-6, y + 8.6, 1.8), (17, 2.2, 3.4)); a.r("Marble", (-6, y + 8.6, 3.62), (17.6, 2.7, .3))
    for k in range(8): a.r("Cherry", (-13.4 + k*2.1, y + 7.44, 1.8), (1.7, .1, 2.6))
    a.r("Machine", (-10.5, y + 8.7, 4.9), (3.6, 1.7, 2.1)); a.r("Copper", (-10.5, y + 8.7, 6.05), (3.8, 1.9, .3)); a.r("Iron", (-10.5, y + 7.75, 4.4), (3, .3, .3))
    for k in (-1, 0, 1): a.r("Chrome", (-10.5 + k, y + 7.6, 4.7), (.24, .6, .24)); a.lathe("Milk", [(.18, 0), (.26, .4)], 8, T(-10.5 + k, y + 8.4, 6.2))
    a.r("ShopGlass", (-2.6, y + 8.3, 5), (6, 2, 2.4)); a.r("Copper", (-2.6, y + 8.3, 6.25), (6.2, 2.1, .16))
    for r in range(2):
        a.r("Milk", (-2.6, y + 8.3, 3.95 + r*1.1), (5.7, 1.7, .08))
        for k in range(8): a.lathe(rnd.choice(["PlankL", "Blush", "Orange", "Plank", "Tomato"]), [(.28, 0), (.32, .2), (.12, .5), (0, .5)], 7, T(-5 + k*.7, y + 8.1 + (k % 2)*.4, 4 + r*1.1))
    a.r("Iron", (-6, y + 11.7, 8.6), (15, .2, 3.6)); 
    for k in range(3): 
        for j in range(4): a.r("Cream" if j else "Gold", (-11 + k*5, y + 11.55, 9.8 - j*.75), (3.6 - (j % 2)*.8, .08, .22))
    shelf(a, 6.5, y + 11.2, 6, rnd, 0, 8.6, 4, ("Copper", "Milk", "Cherry", "Leafy", "PlankD"))
    for x in (-16, -11, -6, -1, 4): 
        a.r("Copper", (x, y + 6.2, 2.7), (1.3, 1.3, .25)); a.r("Iron", (x, y + 6.2, 1.3), (.2, .2, 2.6)); a.lathe("Iron", [(.6, 0), (.6, .1), (0, .14)], 10, T(x, y + 6.2, .16))
    def table(x, q):
        a.lathe("Plank", [(1.35, 3), (1.35, 3.2), (0, 3.2)], 16, T(x, q, 0)); a.r("Iron", (x, q, 1.5), (.2, .2, 3)); a.lathe("Iron", [(.8, .16), (.8, .28), (0, .3)], 12, T(x, q, 0)); a.lathe("Milk", [(.2, 3.2), (.28, 3.6)], 8, T(x + .5, q, 0))
        for s in (-1, 1): a.r("Cherry", (x, q + s*2.1, 1.9), (1.4, 1.4, .24)); a.r("Cherry", (x, q + s*2.75, 3), (1.4, .16, 1.8)); [a.r("Iron", (x + u*.55, q + s*2.1 + v*.55, .95), (.12, .12, 1.8)) for u in (-1, 1) for v in (-1, 1)]
    for q in (-22, -13, 5, 14, 23, 31): table(w/2 - 4.6, q)
    for x in (-16, -8, 0, 8): pend(a, x, y + 5.5, c="Copper")
    for q in range(-26, 34, 9): pend(a, w/2 - 4.6, q, c="Copper")
    for q in range(-20, 34, 13): a.r("Leafy", (w/2 - 9.6, q, 7), (.5, 5, 4)); a.r("Plank", (w/2 - 9.7, q, 7), (.5, 5.6, 4.6)); a.r("Cream", (w/2 - 9.35, q, 7), (.1, 2.4, 2))
    M = T(-w/2, 0, 0, -90); B = T(0, D/2, 0, 180); bricks(a, B, -19, 19, 2, z1, ["LimeD", "Lime"], rnd, 50)
    for f in range(2):
        for x in (-12, 0, 12): window(a, B, x, 18.4 + f*10, 4, 5.4, "Trim", "Slate", rnd, "flat", .4)
    a.finish()
def records():
    a = Kit("ShopRecords"); rnd = random.Random(23); w = 38; F = T(0, -D/2); S = T(-w/2, 0, 0, -90); acc, hi = "Indigo", "Peach"
    x0, x1, z1 = shell(a, w, 4, "Mill", -1); AW = ("Indigo", "Peach")
    front(a, F, w, 4, acc, hi, (0,), {"spans": [(-9.3, 18.6)], "cols": AW}, rnd, {"frames": [(-7.6, 17.6)], "text": [("SIDE B", 2, 3.5), ("VINYL", -14.2, 2.0)], "lamps": (-4, 5, 14)}, "Peach", "NeonPink", "IndigoD")
    front(a, S, D, 7, acc, hi, (3,), {"spans": [(-36, -5.8), (5.8, 36)], "cols": AW}, rnd, {"frames": [(-34, -7), (7, 34)], "text": [("RECORDS", -20.5, 3), ("TAPES", 20.5, 3), ("SIDE B", 0, 2.3)], "lamps": (-30, -20.5, -11, 11, 20.5, 30)}, "Peach", "NeonTeal", "IndigoD")
    nyc3.records(a, F, S, w, rnd)
    # giant record on the corner
    C = T(-w/2 - .2, -D/2 - .2, 0, -45); R = lambda c, r, d, z=23: a.lathe(c, [(r, 0), (r, d), (0, d)], 32, C @ T(0, -2.2, z, rx=90))
    R("Rubber", 4.6, .5); R("Iron", 4.0, .54); R("Rubber", 3.6, .58); R("Iron", 2.9, .62); R("Rubber", 2.5, .66); R("Peach", 1.7, .74); R("NeonPink", 1.2, .78); R("Iron", .3, .86)
    for q in range(0, 360, 20): a.r("NeonTeal", (0, 0, 4.85), (1.3, .3, .2), C @ T(0, -2.45, 23, ry=q))
    a.r("Iron", (0, -1.1, 23), (1, 2.2, 1), C); y = -D/2
    def bins(x, q, rz=0, n=3):
        M = T(x, q, 0, rz)
        for k in range(n):
            u = (k - (n - 1)/2)*2.6; a.r("PlankD", (u, 0, 1.9), (2.4, 2.4, 1.5), M); a.r("Iron", (u, 0, .6), (.2, .2, 1.2), M)
            for j in range(9): a.r(rnd.choice(["Peach", "Teal", "Lemon", "Cherry", "Milk", "Grape", "Aqua", "Blush", "Iron"]), (u, -.95 + j*.24, 3.0), (2.0, .1, 1.7), M @ T(0, 0, 0))
    for x in (-6, 4, 13): bins(x, y + 4)
    for q in (-20, -10, 6, 16, 27): bins(-w/2 + 4.4, q, 90)
    for i in range(9): x = -8 + i*2.9; [a.r(rnd.choice(["Peach", "Teal", "Lemon", "Cherry", "Milk", "Grape", "Aqua"]), (x, y + 11.8, 5.4 + r*2.5), (2.1, .16, 2.1)) or a.r(rnd.choice(["Iron", "Cream", "Indigo"]), (x + .2, y + 11.68, 5.4 + r*2.5), (1.0, .08, 1.0)) for r in range(3)]
    for q in range(-24, 34, 5):
        for r in (5.4, 8.2): a.r(rnd.choice(["Peach", "Teal", "Lemon", "Cherry", "Milk", "Grape", "Aqua"]), (-w/2 + 9.8, q, r), (.16, 2.2, 2.2)); a.lathe("Iron", [(.8, 0), (.8, .1), (0, .1)], 14, T(-w/2 + 9.7, q, r, ry=-90))
    a.r("PlankD", (12, y + 8.6, 1.8), (9, 2, 3.4)); a.r("Peach", (12, y + 8.6, 3.6), (9.4, 2.4, .25)); a.r("Iron", (10, y + 8.6, 4), (2.4, 2, .5)); a.lathe("Rubber", [(.9, 0), (.9, .08), (0, .08)], 16, T(10, y + 8.6, 4.26)); a.r("Machine", (14, y + 8.6, 4.3), (1.4, 1, 1.1))
    for s in (-1, 1): a.r("Iron", (12 + s*5.6, y + 10.4, 3.4), (2, 1.8, 6.4)); [a.lathe("IronL", [(.75, 0), (.75, .16), (.2, .1), (0, .2)], 14, T(12 + s*5.6, y + 9.46, z, rx=90)) for z in (2.2, 4.4)]
    a.tube("NeonPink", [(x*.9 + 2, y + 11.5, 10.6 + math.sin(x*1.4)*.5) for x in range(-9, 10)], .1, 5)
    for x in (-9, 0, 9, 16): pend(a, x, y + 6)
    for q in range(-24, 34, 9): pend(a, -w/2 + 4.4, q)
    B = T(0, D/2, 0, 180); bricks(a, B, -18, 18, 2, z1, ["MillD", "MillL"], rnd, 50)
    for f in range(4):
        for x in (-11, 0, 11): window(a, B, x, 18.4 + f*10, 4, 5.4, "Lime", "IndigoD", rnd, "flat", .4)
    rooftop(a, w, D, z1, rnd, False, True, "Mill", 4, "Lime")
    # billboard on the roof, facing the crossing
    M = T(-4, -24, z1, -45)
    for x in (-8, 0, 8): a.r("Iron", (x, 0, 4.5), (.5, .5, 9), M); a.tube("Iron", [M @ Vector((x, 5, 0)), M @ Vector((x, 0, 9))], .2, 4)
    a.r("Iron", (0, -.4, 9.5), (24, .6, 11), M); a.r("Peach", (0, -.75, 9.5), (23, .2, 10), M); a.r("Indigo", (0, -.9, 5.6), (23, .1, 2.2), M); a.text("Cream", "TURN IT UP", 3.6, .3, M @ T(0, -1.0, 10.6)); a.text("NeonPink", "SIDE B RECORDS", 1.5, .2, M @ T(0, -1.0, 5.6))
    for x in (-8, 0, 8): gooseneck(a, M @ T(0, -.9, 0), x, 15.2)
    a.finish()
def wash():
    a = Kit("ShopWash"); rnd = random.Random(31); w = 32; F = T(0, -D/2); acc, hi = "Teal", "Aqua"
    x0, x1, z1 = shell(a, w, 6, "Glaze", 0); front(a, F, w, 3, acc, hi, (1,), {"spans": [(-15.6, 15.6)], "cols": ("Teal", "Cream")}, rnd, {"frames": [(-14.6, 14.6)], "text": [("WASH CLUB", 0, 3.4)], "lamps": (-10.5, -3.5, 3.5, 10.5)}, "Cream", "NeonTeal", "TealD")
    nyc3.wash(a, F, w, rnd); blade(a, F, 14.6, 22.5, "24\nHR", "Teal", "Aqua", "Cream", 1.7, 3.6, 5.4, "NeonTeal"); y = -D/2
    def washer(x, q, z, c="Machine"):
        a.r(c, (x, q, z + 1.9), (3.1, 2.4, 3.7)); a.r("Teal", (x, q - 1.22, z + 3.35), (2.9, .08, .6)); 
        for k in range(3): a.r("Lemon" if k == 0 else "Milk", (x - .9 + k*.45, q - 1.3, z + 3.35), (.24, .1, .24))
        R = T(x, q - 1.2, z + 1.65, rx=90); a.lathe("Chrome", [(1.2, 0), (1.2, .22), (.95, .26), (.95, .1), (0, .06)], 18, R); a.lathe("PaneA", [(.94, .12), (.5, .26), (0, .32)], 16, R)
        for k in range(4): a.blob(rnd.choice(["Blush", "Aqua", "Lemon", "Cherry"]), (x + rnd.uniform(-.4, .4), q - 1.36, z + 1.35 + rnd.uniform(-.2, .3)), .3, 1, .2, k)
    for i in range(8): x = -12.6 + i*3.6; washer(x, y + 10.6, .16); washer(x, y + 10.6, 4.1)
    for x in (-9, 9): 
        a.r("Teal", (x, y + 4.6, 2), (7, 1.6, .3)); a.r("Teal", (x, y + 5.3, 3), (7, .2, 1.6)); [a.r("Iron", (x + s*3, y + 4.6, 1), (.3, 1.4, 1.9)) for s in (-1, 1)]
        a.r("Aqua", (x*1.05, y + 1.9, 3), (6, 2, .24)); [a.r("Iron", (x*1.05 + s*2.6, y + 1.9, 1.5), (.24, 1.6, 2.9)) for s in (-1, 1)]; [a.r(rnd.choice(["Blush", "Aqua", "Milk", "Lemon", "Teal"]), (x*1.05 - 1.8 + k*1.2, y + 1.9, 3.3 + j*.25), (1.0, 1.3, .2)) for k in range(4) for j in range(rnd.randint(1, 4))]
    a.r("Lemon", (0, y + 8.5, 3.4), (3.4, 2, 6.6)); a.r("PaneA", (-.3, y + 7.45, 4), (2.2, .1, 4)); [a.r(rnd.choice(["Tomato", "Aqua", "Orange", "Milk"]), (-1.1 + k*.5, y + 7.4, 2.6 + r), (.34, .1, .6)) for k in range(4) for r in range(4)]
    letters(a, T(0, y + 11.9), 0, 9.9, "SPIN & CHILL", 1.5, "NeonTeal", None, .16, 0)
    for x in (-11, -4, 4, 11): a.r("Machine", (x, y + 6, 11.7), (1.4, 8, .24)); a.r("ShopLight", (x, y + 6, 11.55), (1.0, 7.4, .1))
    M = T(w/2, 0, 0, 90); bricks(a, M, -34, 34, 2, z1 - 2, ["GlazeD", "GlazeL"], rnd, 90); a.w("Teal", -4, 50, 30, 30, .12, M); a.w("Aqua", -4, 50, 28.6, 28.6, .06, M, .1)
    for k, (x, z, r) in enumerate(((-11, 46, 4.6), (-3, 55, 6), (6, 47, 5), (-3, 43, 2.6), (6, 58, 2.6))): a.lathe("Cream", [(r, 0), (r, .1), (0, .1)], 28, M @ T(x, -.16, z, rx=90)); a.lathe("Teal", [(r*.9, .1), (r*.9, .16), (0, .16)], 28, M @ T(x, -.16, z, rx=90)); a.lathe("Cream", [(r*.18, .16), (r*.18, .22), (0, .22)], 14, M @ T(x - r*.4, -.16, z + r*.4, rx=90))
    for z in (22, 32, 58, 68): window(a, M, 24, z, 4, 5.4, "Stucco", "TealD", rnd, "flat")
    N = T(-w/2, 0, 0, -90); bricks(a, N, -34, 34, 58, z1 - 2, ["GlazeD", "GlazeL"], rnd, 40); B = T(0, D/2, 0, 180); bricks(a, B, -14, 14, 2, z1, ["GlazeD", "GlazeL"], rnd, 40)
    for f in range(6):
        for x in (-8, 8): window(a, B, x, 18 + f*10, 4, 5.4, "Stucco", "TealD", rnd, "flat", .4)
    rooftop(a, w, D, z1, rnd, True, True, "Glaze", 3, "Stucco"); a.finish()
NAMES = ["ShopMarket", "ShopCafe", "ShopRecords", "ShopWash"]
def build(): market(); cafe(); records(); wash()
