# Elevated line: train, track span, steel pier and the deco tunnel portal. X runs along the rails.
from base import *
ALONG = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))        # outline (y, z) pushed along X
def ext(a, col, pts, x0, x1, b=0): a.prism(col, pts, x0, x1, b, 1, ALONG)
def slab(hw, z0, z1): return [(-hw, z0), (hw, z0), (hw, z1), (-hw, z1)]
def roofline(k=0): return [(-6.1 + k, 11.6)] + [(6.1 - k) and ((6.1 - k)*math.cos(math.radians(q)), 11.9 + (2.0 - k*.4)*math.sin(math.radians(q))) for q in range(180, -1, -15)] + [(6.1 - k, 11.6)]
def bogie(a, x):
    for s in (-1, 1):
        a.box("TrainK", (x, s*4.1, 1.5), (9, .7, 1.1), .15); a.box("IronL", (x, s*4.5, 1.9), (3, .5, 1.5), .1)
        for q in (-3, 3): a.lathe("SteelD", [(1.35, 0), (1.35, .5), (1.05, .62), (.4, .62), (.4, .9), (0, .9)], 16, T(x + q, s*3.3, 1.36, rx=90 if s < 0 else -90)); a.box("Iron", (x + q, s*4.55, 1.4), (1.3, .6, 1.3), .15)
    a.box("Iron", (x, 0, 1.6), (2, 7.4, .8), .1)
def side_kit(a, rnd, x0, x1, doors):
    for s in (-1, 1):
        M = T(0, s*6.12, 0, 0 if s < 0 else 180); f = 1 if s < 0 else -1
        for k in range(5): a.w("TrainOD", 0 if x1 - x0 > 50 else f*(x0 + x1)/2, 2.9 + k*.62, x1 - x0 - .6, .2, .12, M)
        for d in doors:
            u = f*d; a.w("TrainK", u, 6.6, 6.2, 8.8, .1, M)
            for q in (-1, 1):
                a.w("TrainC", u + q*1.42, 6.6, 2.7, 8.3, .24, M); a.w("Rubber", u + q*1.42, 8.2, 1.9, 4.0, .06, M, .24); a.w("CityGlow", u + q*1.42, 8.2, 1.6, 3.7, .05, M, .28); a.w("TrainO", u + q*1.42, 4.4, 2.7, .5, .05, M, .24); a.w("Haz", u + q*.35, 6.0, .16, 1.6, .1, M, .24)
            a.w("TrainLamp", u, 11.25, 1.2, .3, .16, M); a.w("Steel", u, 2.2, 6.4, .3, .6, M)
        ds = sorted([x0 - 3.1] + list(doors) + [x1 + 3.1])
        for p, q in zip(ds, ds[1:]):
            u0, u1 = p + 3.9, q - 3.9; L = u1 - u0
            if L < 2.4: continue
            n = max(1, round(L/4.4)); w = L/n
            for i in range(n):
                c = f*(u0 + (i + .5)*w); a.upright("TrainS", rrect(w - .25, 4.0, .6, 3, c, 8.6), -.16, 0, .04, 1, M); a.upright("CityGlow", rrect(w - .8, 3.45, .4, 3, c, 8.6), -.2, -.1, 0, 1, M)
                if rnd.random() < .8: h = c + rnd.uniform(-.7, .7); a.upright(rnd.choice(["Slate", "IndigoD", "PlankD", "TealD"]), [(h - .8, 6.95), (h + .8, 6.95), (h + .7, 8.0), (h + .2, 8.15)] + [(h + .46*math.cos(math.radians(g)), 8.62 + .5*math.sin(math.radians(g))) for g in range(-60, 241, 30)] + [(h - .2, 8.15), (h - .7, 8.0)], -.24, -.18, 0, 1, M)
                a.w("TrainS", c, 9.5, w - .8, .14, .06, M, .2)
        a.text("TrainO", "LOCAL", 1.0, .06, M @ T(f*(x0 + 5 if x0 > -20 else x0 + 9), -.24, 6.25)) if False else None
def shell(a, x0, x1):
    ext(a, "TrainK", slab(5.5, 1.9, 2.6), x0 + .4, x1 - .4); ext(a, "TrainO", slab(6.1, 2.5, 6.05), x0, x1, .1); ext(a, "TrainC", slab(6.2, 6.0, 6.45), x0, x1, .04); ext(a, "TrainK", slab(6.02, 6.4, 10.8), x0, x1); ext(a, "TrainO", slab(6.14, 10.7, 11.75), x0, x1, .06)
    ext(a, "TrainS", roofline(), x0 + .2, x1 - .2); 
    for q in (-3.6, -1.8, 1.8, 3.6): ext(a, "TrainSD", [(q - .12, 12.8), (q + .12, 12.8), (q + .12, 13.75 - abs(q)*.17), (q - .12, 13.75 - abs(q)*.17)], x0 + 1, x1 - 1)
def topkit(a, xs):
    for x in xs:
        a.box("TrainSD", (x, 0, 14.0), (8, 5.4, 1.3), .25, 2); a.box("TrainS", (x, 0, 14.68), (7.4, 4.8, .16), .05)
        for q in (-1.9, 1.9): a.lathe("Iron", [(1.35, 0), (1.35, .14), (0, .14)], 16, T(x + q, 0, 14.72)); a.lathe("Steel", [(.4, .1), (.4, .26), (0, .26)], 10, T(x + q, 0, 14.72)); [a.r("Steel", (0, 0, .2), (2.6, .12, .08), T(x + q, 0, 14.72, k*45)) for k in range(4)]
        for s in (-1, 1): [a.r("Iron", (x - 3 + k*.75, s*2.72, 14.0), (.4, .08, .8)) for k in range(9)]
def gang(a, x, s):
    for k in range(3): a.box("Rubber" if k % 2 else "Iron", (x + s*(.2 + k*.32), 0, 6.8), (.34, 5.6 - (k % 2)*.4, 8.6 - (k % 2)*.4), .1)
    for y in (-4.6, 4.6): a.tube("SteelD", [(x, y, 5.6), (x + s*.9, y, 5.2)], .1, 5); a.lathe("Beacon", [(.32, 0), (.32, .12), (0, .16)], 10, T(x, y, 10.2, ry=90*s))
    a.box("Iron", (x + s*.8, 0, 2.2), (1.6, 1.1, .8), .15)
def car():
    a = Kit("TrainCar"); r = random.Random(3); shell(a, -26, 26); side_kit(a, r, -26, 26, (-15.5, 0, 15.5)); topkit(a, (-11, 11)); bogie(a, -17); bogie(a, 17); gang(a, -26, -1); gang(a, 26, 1)
    for x, w, c in ((-7, 5, "IronL"), (0, 6, "TrainK"), (7.5, 5, "IronL")): 
        a.box(c, (x, 0, 1.3), (w, 8, 1.7), .15); [a.r("Steel", (x, s*4.05, 1 + k*.4), (w - .8, .1, .14)) for s in (-1, 1) for k in range(3)]
    a.finish()
def cab():
    a = Kit("TrainCab"); r = random.Random(9); shell(a, -26, 20); side_kit(a, r, -26, 19, (-15.5, 0)); topkit(a, (-11, 7)); bogie(a, -17); bogie(a, 14); gang(a, -26, -1); a.box("TrainK", (0, 0, 1.3), (9, 8, 1.7), .15)
    # nose: body bands swept to a rounded, raked front
    def nose(col, z0, z1, hw, l0, l1, k=0): 
        o = lambda L: [(19.9, -hw)] + [(20 + L*math.sin(math.radians(q)), -hw*math.cos(math.radians(q))**.55) for q in range(15, 90, 15)] + [(20 + L, 0)] + [(20 + L*math.sin(math.radians(q)), hw*math.cos(math.radians(q))**.55) for q in range(75, 0, -15)] + [(19.9, hw)]
        a.loft(col, [(z0, o(l0)), (z1, o(l1))])
    nose("TrainK", 1.5, 2.6, 5.6, 5.0, 5.7); nose("TrainO", 2.6, 6.05, 6.1, 5.9, 5.6); nose("TrainC", 6.0, 6.45, 6.2, 5.75, 5.7); nose("TrainK", 6.45, 10.9, 6.02, 5.55, 3.8); nose("TrainO", 10.8, 11.8, 6.14, 4.1, 3.5); nose("TrainS", 11.7, 12.7, 5.7, 3.3, 1.6); nose("TrainS", 12.7, 13.6, 4.2, 1.6, .2)
    F = T(25.7, 0, 0, 90)
    a.box("NeonGold", (24.2, 0, 11.3), (.5, 4.4, .75), .06); a.text("Iron", "7  LOCAL", .62, .1, T(24.5, 0, 11.3, 90))
    for s in (-1, 1):
        a.lathe("Chrome", [(.85, 0), (.85, .3), (0, .3)], 16, T(24.7, s*3.5, 4.5, ry=90)); a.lathe("TrainLamp", [(.62, .3), (.5, .46), (0, .5)], 16, T(24.7, s*3.5, 4.5, ry=90)); a.lathe("Beacon", [(.36, 0), (.36, .3), (0, .34)], 12, T(24.9, s*2.2, 4.5, ry=90)); a.tube("Iron", [(25.9, s*.7, 6.9), (24.9, s*2.0, 9.6)], .07, 5)
        a.tube("Iron", [(20.6, s*6.2, 9.8), (21.6, s*7.0, 9.9)], .08, 5); a.box("Iron", (21.6, s*7.2, 9.3), (.3, .8, 1.3), .1)
    for k in range(6): a.box("Haz" if k % 2 else "Iron", (25.2 - abs(k - 2.5)**2*.05, -2.5 + k, 2.9), (.7, .98, .6), .04)
    a.box("IronL", (25.6, 0, 2.2), (1.8, 1.3, .9), .15); a.box("TrainC", (25.75, 0, 5.2), (.14, .5, 2.6), .04); a.finish()
def span():
    a = Kit("RailSpan"); L = 70.0
    for s in (-1, 1):
        a.r("Beam", (0, s*7.2, -3.4), (L, .5, 5.0), skip="lr"); a.r("BeamL", (0, s*7.2, -.8), (L, 1.7, .4), skip="lr"); a.r("BeamD", (0, s*7.2, -6.0), (L, 1.7, .4), skip="lr")
        for i in range(20): x = -L/2 + 1.75 + i*3.5; [a.r("BeamD", (x, s*7.2 + t*.5, -3.4), (.34, .55, 4.8), skip="bt" if t < 0 else "ft") for t in (-1, 1)]; [a.r("BeamL", (x + .9, s*7.75, z), (.24, .12, .24)) for z in (-5.2, -1.6)]
        # walkway and handrail
        a.r("SteelD", (0, s*8.7, -.45), (L, 2.3, .25), skip="lr"); [a.r("IronL", (-L/2 + (i + .5)*L/35, s*8.7, -.28), (.25, 2.2, .1)) for i in range(35)]
        for z in (1.2, 2.3, 3.3): a.r("BeamL" if z > 3 else "SteelD", (0, s*9.75, z), (L, .18, .2 if z < 3 else .3), skip="lr")
        for i in range(15): x = -L/2 + (i + .0)*5; a.r("BeamD", (x, s*9.75, 1.4), (.28, .28, 4)); a.tube("BeamD", [(x, s*7.5, -3.4), (x, s*9.6, -.6)], .16, 4)
        for i in range(3): x = -23.3 + i*23.3; a.r("Iron", (x, s*9.75, 5.4), (.2, .2, 4.4)); a.r("Iron", (x, s*9.0, 7.6), (.22, 1.8, .22)); a.lathe("Iron", [(.7, 0), (.2, .6), (0, .7)], 10, T(x, s*8.2, 6.9)); a.lathe("ShopLight", [(0, -.2), (.42, -.04), (.46, .04)], 10, T(x, s*8.2, 6.9))
        a.tube("Rubber", [(-L/2, s*7.75, -2.2), (L/2, s*7.75, -2.2)], .22, 6); a.tube("Copper", [(-L/2, s*7.75, -2.8), (L/2, s*7.75, -2.8)], .16, 6)
        a.r("SteelD", (0, s*2.6, -.32), (L, .7, .14), skip="lr"); a.r("Chrome", (0, s*2.6, -.02), (L, .3, .5), skip="lr")
    a.r("SlateD", (0, 0, -1.25), (L, 14, .3), skip="lr")
    for i in range(35): a.r("Plank" if i % 4 else "PlankD", (-L/2 + 1 + i*2, 0, -.7), (.95, 9.6, .62), skip="d")
    a.r("Haz", (0, 5.0, .25), (L, .4, .4), skip="lr"); a.r("Iron", (0, 5.0, -.1), (L, .6, .4), skip="lr")
    for i in range(10):
        x = -L/2 + 3.5 + i*7; a.r("BeamD", (x, 0, -3.0), (.8, 14, 2.6), skip="bf"); a.r("Beam", (x, 0, -4.4), (1.5, 14, .3))
        if i < 9: a.tube("BeamD", [(x, -6.8, -4.6), (x + 7, 6.8, -4.6)], .2, 4); a.tube("BeamD", [(x, 6.8, -4.6), (x + 7, -6.8, -4.6)], .2, 4)
    a.finish()
def pier():
    """Ground is z=0; carries the span whose rail top is at z=36.6."""
    a = Kit("RailPier"); top = 30.4
    a.box("PierD", (0, 0, .5), (6.4, 9.6, 1.0), .15); a.box("PierC", (0, 0, 2.7), (5.4, 8.6, 3.6), .35, 2); a.box("PierD", (0, 0, 4.75), (5.9, 9.0, .6), .15)
    for f, (w, y) in enumerate(((5.4, 4.32), (8.6, 2.72))):
        for s in (-1, 1):
            M = T(rz=(0 if s < 0 else 180) + (0 if f == 0 else 90)); a.w("Iron", 0, 2.6, w - 1.2, 1.5, .1, M, y); n = 6 if f == 0 else 10
            for i in range(n): x = -w/2 + .7 + (i + .5)*(w - 1.4)/n; q = (w - 1.4)/n; a.poly("Haz", [(x - q*.5, -y - .13, 1.9), (x, -y - .13, 1.9), (x + q*.5, -y - .13, 3.3), (x, -y - .13, 3.3)], M)
    for s in (-1, 1):
        y = s*2.5
        for t in (-1, 1): a.box("Beam", (t*1.5, y, (5 + top)/2), (.4, 1.9, top - 5), .05)
        a.box("BeamD", (0, y, (5 + top)/2), (2.8, .5, top - 5), .04)
        for t in (-1, 1):
            for k in range(12): a.lathe("BeamL", [(.16, 0), (.13, .1), (0, .14)], 6, T(t*1.7, y + (.6 if k % 2 else -.6), 6 + k*2, ry=90*t))
        a.box("BeamD", (0, y, 5.6), (4.2, 2.9, 1.2), .15); a.lathe("Chrome", [(.2, 0), (.2, .3), (0, .36)], 6, T(1.75, y - 1.1, 6.2)); a.lathe("Chrome", [(.2, 0), (.2, .3), (0, .36)], 6, T(-1.75, y + 1.1, 6.2))
    for k in range(6):                                                  # lacing between the legs
        z0 = 7 + k*3.4; z1 = z0 + 3.4
        for t in (-1, 1): a.tube("BeamL", [(t*1.5, -1.7, z0), (t*1.5, 1.7, z1)], .17, 4); a.tube("BeamL", [(t*1.5, 1.7, z0), (t*1.5, -1.7, z1)], .17, 4)
        a.box("Beam", (0, 0, z0), (3.2, 3.6, .3), .03)
    a.box("Beam", (0, 0, top - 1.0), (3.4, 19.6, 2.0), .1); a.box("BeamL", (0, 0, top + .06), (4.6, 20.2, .34), .05); a.box("BeamD", (0, 0, top - 2.1), (4.4, 19.8, .3), .05)
    for i in range(9): [a.r("BeamD", (t*1.85, -8.8 + i*2.2, top - 1), (.4, .3, 1.7)) for t in (-1, 1)]
    for s in (-1, 1):                                                   # curved haunches across, and knees along the track
        pts = [(s*3.3, top - 11)] + [(s*(3.3 + 6.2*(1 - math.cos(math.radians(q)))), top - 11 + 8.8*math.sin(math.radians(q))) for q in range(15, 91, 15)] + [(s*9.5, top - 1.5), (s*3.3, top - 1.5)]
        pts = pts if area(pts) > 0 else pts[::-1]; [a.prism("Beam", pts, t*1.3 - .2, t*1.3 + .2, 0, 1, ALONG) for t in (-1, 1)]
        arc_ = [(0, s*(3.4 + 6.2*(1 - math.cos(math.radians(q)))), top - 11.1 + 8.8*math.sin(math.radians(q))) for q in range(0, 91, 15)]
        for p, q in zip(arc_, arc_[1:]): a.hexa("BeamL", [(-1.7, p[1], p[2] - .15), (1.7, p[1], p[2] - .15), (1.7, q[1], q[2] - .15), (-1.7, q[1], q[2] - .15), (-1.7, p[1], p[2] + .2), (1.7, p[1], p[2] + .2), (1.7, q[1], q[2] + .2), (-1.7, q[1], q[2] + .2)])
        for y in (-7.2, 7.2): a.tube("Beam", [(s*1.6, y, top - 6), (s*8.5, y, top + .4)], .42, 6) if False else None
        a.box("Green", (0, s*4.0, 17), (2.4, .3, 3.0), .08) if False else a.lathe("Cherry", [(1.5, 0), (1.5, .2), (0, .2)], 24, T(0, s*3.55, 17.5, rx=90 if s < 0 else -90)); a.lathe("Cream", [(1.7, 0), (1.7, .12), (0, .12)], 24, T(0, s*3.55, 17.5, rx=90 if s < 0 else -90)); a.text("Cream", "7", 1.9, .12, T(0, s*3.8, 17.5, 0 if s < 0 else 180))
        a.r("Iron", (0, s*3.7, 13.2), (.3, .5, 1.6)); a.lathe("ShopLight", [(.45, 0), (.5, .7), (0, .8)], 10, T(0, s*4.3, 12.9)); a.lathe("Iron", [(.62, -.2), (.62, .05), (0, .05)], 10, T(0, s*4.3, 12.9)); a.lathe("Iron", [(.6, .7), (.2, 1.1), (0, 1.1)], 10, T(0, s*4.3, 12.9))
    a.tube("SteelD", [(1.9, 3.7, .9), (1.9, 3.7, 28.6)], .24, 6); a.box("IronL", (2.3, 1.2, 8), (.8, 1.8, 2.6), .1); a.box("Haz", (2.74, 1.2, 8.5), (.06, .8, .8), 0); a.finish()
def portal():
    """Deco tunnel mouth, front face at y=0, 34 deep. Rail top at z=36.6."""
    a = Kit("RailPortal"); W, H, D_ = 44, 78, 34; ow, z0, z1 = 21.5, 28.4, 56
    for s in (-1, 1): a.r("WallCreamD", (s*(W/2 + ow/2)/2, D_/2, H/2), ((W - ow)/2, D_, H))
    a.r("WallCreamD", (0, D_/2, z0/2), (ow, D_, z0)); a.r("WallCreamD", (0, D_/2, (z1 + H)/2), (ow, D_, H - z1)); a.r("SigK", (0, D_ - .4, (z0 + z1)/2), (ow, .6, z1 - z0)); [a.r("SlateD", (s*(ow/2 - .1), D_/2, (z0 + z1)/2), (.3, D_ - .5, z1 - z0)) for s in (-1, 1)]
    M = T(); G = lambda k: [(-ow/2 - k, z0)] + [((ow/2 + k)*math.cos(math.radians(q)), z1 - 8 + (8 + k)*math.sin(math.radians(q))) for q in range(180, -1, -15)] + [(ow/2 + k, z0)]
    for k, c, d in ((3.4, "Trim", .9), (2.2, "Copper", 1.4), (1.2, "Trim", 2.0)):                 # nested arch rings
        o, i = G(k), G(max(0, k - 1.1))
        for (p, q), (r, t) in zip(zip(o, o[1:]), zip(i, i[1:])): a.hexa(c, [(p[0], -d, p[1]), (q[0], -d, q[1]), (q[0], 0, q[1]), (p[0], 0, p[1]), (r[0], -d, r[1]), (t[0], -d, t[1]), (t[0], 0, t[1]), (r[0], 0, r[1])]) if False else (a.poly(c, [(r[0], -d, r[1]), (t[0], -d, t[1]), (q[0], -d, q[1]), (p[0], -d, p[1])][::-1]), a.poly(c, [(p[0], -d, p[1]), (q[0], -d, q[1]), (q[0], 0, q[1]), (p[0], 0, p[1])][::-1]), a.poly(c, [(r[0], 0, r[1]), (t[0], 0, t[1]), (t[0], -d, t[1]), (r[0], -d, r[1])][::-1]))
    # fill between the arch and the square hole
    A_ = G(0)
    for p, q in zip(A_[1:], A_[2:-1]): a.poly("WallCreamD", [(p[0], -.05, p[1]), (q[0], -.05, q[1]), (q[0], -.05, z1 + .1), (p[0], -.05, z1 + .1)])
    for s in (-1, 1):
        for x, w, d, h in ((19.4, 5, 2.4, H + 5), (19.4, 3, 3.2, H + 9), (14.9, 2.2, 1.6, H + 2)): a.w("WallCream" if w > 4 else "Trim", s*x, h/2, w, h, d, M)
        a.w("CityGlow", s*19.4, 48, .8, 44, .2, M, 3.2); a.w("Trim", s*19.4, 2.4, 6.4, 4.8, 3.8, M); a.w("Copper", s*19.4, H + 6, 1.6, 5, .3, M, 3.2)
    a.w("Trim", 0, 26.6, W, 1.6, 2.6, M); a.w("Copper", 0, 24.4, W - 1, 2.4, .8, M); a.w("Trim", 0, 22.6, W, .9, 1.6, M); a.w("Trim", 0, H + .6, W + 1, 1.4, 2.4, M); a.w("Copper", 0, H - 2, W - 9, 3, .8, M); a.w("SlateD", 0, 66.6, 27, 6.6, .8, M); letters(a, M, 0, 66.6, "SOUTH LINE", 4.2, "NeonGold", None, .5, .8)
    for q in (-1, 1): a.w("Copper", 0, 66.6 + q*3.4, 28, .4, 1.2, M)
    for i in range(3):                                                  # street level: arched, barred bays
        x = -9.5 + i*9.5; a.w("Trim", x, 9.5, 7.6, 17, .6, M); a.w("CityGlow" if i == 1 else "PaneA", x, 9.5, 6, 15.4, .08, M, .6); [a.w("Iron", x - 2.4 + k*1.6, 9.5, .26, 15.4, .3, M, .6) for k in range(4)]; [a.w("Iron", x, z, 6, .24, .3, M, .6) for z in (5, 9, 13)]
    for k in range(5): a.upright("Trim" if k % 2 == 0 else "Copper", arc(9 - k*1.7, 0, 180, 14, 0, H + 1), -1 - k*.5, 1.5, 0); 
    a.lathe("Cream", [(3.4, 0), (3.4, .3), (0, .3)], 28, T(0, -3.2, H + 5, rx=90)); [a.r("Iron", (0, -3.55, 2.7), (.3, .1, .7), T(0, 0, H + 5, ry=k*30)) for k in range(12)]; a.r("Iron", (0, -3.6, .9), (.34, .1, 1.9), T(0, 0, H + 5, ry=-50)); a.r("Iron", (0, -3.6, 1.2), (.26, .1, 2.5), T(0, 0, H + 5, ry=60))
    a.finish()
NAMES = ["TrainCar", "TrainCab", "RailSpan", "RailPier", "RailPortal"]
def build(): car(); cab(); span(); pier(); portal()
