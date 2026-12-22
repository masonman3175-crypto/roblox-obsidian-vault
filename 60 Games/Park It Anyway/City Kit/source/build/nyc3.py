# Four different buildings over the four corner shops. No two share a window, a wall system or a roofline.
from nyc import *
PAL.update({k: (v, P, 0, 0) for k, v in {"Glaze": "9FD3CB", "GlazeD": "5FA39C", "GlazeL": "C6E8E1", "Mill": "5A3A50", "MillD": "452B3E", "MillL": "7B536E", "Steelw": "2C3B4F"}.items()})
Z0, FH, DD = 16.4, 10.0, 73.0
def hipmansard(a, w, d, z, h, sb, side, tile, cap, rnd, front_d, side_d):
    """Slate mansard that wraps the street corner, with dormers on both faces."""
    hw, hd = w/2, d/2; s = side; xo, xi = s*hw, s*(hw - sb); a.poly(tile + "D", [(-s*hw, -hd, z), (xo, -hd, z), (xi, -hd + sb, z + h), (-s*hw, -hd + sb, z + h)][::s]); a.poly(tile + "D", [(xo, -hd, z), (xo, hd, z), (xi, hd, z + h), (xi, -hd + sb, z + h)][::s]); a.poly(tile + "D", [(-s*hw, -hd, z), (-s*hw, -hd + sb, z + h), (-s*hw, hd, z + h), (-s*hw, hd, z)][::s]); a.poly("Tar", [(-s*hw, -hd + sb, z + h), (xi, -hd + sb, z + h), (xi, hd, z + h), (-s*hw, hd, z + h)][::s]); a.poly(tile + "D", [(-hw, hd, z), (-hw if s > 0 else xi, hd, z + h), (xi if s > 0 else hw, hd, z + h), (hw, hd, z)])
    A = math.hypot(sb, h); ang = math.degrees(math.atan2(sb, h)); n = int(h/1.05)
    for M, L, c in ((T(0, -hd, z), w, s), (T(s*hw, 0, z, 90*s), d, -s)):
        R = M @ T(rx=-ang); m = int(L/1.3)
        for j in range(n):
            lim = L/2 - sb*(j + .6)/n
            for i in range(m):
                x = -L/2 + (i + .5 + (j % 2)*.5)*L/m
                if x*c < lim and abs(x) < L/2 - .3: v = j*A/n; a.poly(rnd.choice([tile, tile, tile + "L", tile + "D"]), [(x - .6, -.16, v + .5), (x - .4, -.2, v + .12), (x, -.22, v), (x + .4, -.2, v + .12), (x + .6, -.16, v + .5), (x + .6, -.03, v + A/n + .2), (x - .6, -.03, v + A/n + .2)], R)
        for x in (front_d if L == w else side_d):
            D_ = M @ T(x, .5, .6); o = O(0, .6, 3.0, 5.6, "arch"); wall(a, cap, D_, -2.3, 2.3, 0, 6.6, [o], .6); sash(a, D_, o, "Cherry", rnd, .6, (2, 1)); [a.r(cap, (q*2.15, 1.9, 3.2), (.3, 3.6, 6.4), D_) for q in (-1, 1)]; a.upright(tile, arc(2.7, 0, 180, 12, 0, 6.1), -.5, 4.2, 0, 1, D_); a.upright(cap, arc(2.75, 0, 180, 12, 0, 6.1) + arc(2.3, 180, 0, 12, 0, 6.1), -.7, .2, 0, 1, D_)
        T_ = M @ T(0, sb, h); mould(a, cap, T_, -L/2 + (sb if c < 0 else 0), L/2 - (sb if c > 0 else 0), -.1, BAND, False); iron(a, T_, -L/2 + (sb if c < 0 else 0), L/2 - (sb if c > 0 else 0), .2, .5, 1.6, .8)
def market(a, F, w, r):
    """Red brick warehouse front: three giant arches four floors tall, terracotta spandrels, a round-window attic."""
    c, L_ = "RedB", "Lime"; H = 66; X = (-9.6, 0, 9.6); big = [O(x, 18.2, 7.4, 35.4, "arch") for x in X]; att = [O(-13 + i*3.72, 57.0, 2.2, 3.6, "arch") for i in range(8)]; wall(a, c, F, -w/2, w/2, 15.8, H, big + att, 1.2, "RedBD"); brickwork(a, F, ["RedBD", "RedBL"], -w/2, w/2, 17, 62, big + att, r, 1.6)
    for o in big:
        x = o["x"]; M = F @ T(0, .75, 0); surround(a, F, o, L_, "", r)
        for q in (-1.25, 1.25): a.lathe(L_, [(.34, 18.2), (.26, 18.8), (.24, 49), (.4, 49.4), (0, 49.4)], 8, F @ T(x + q, .7, 0))
        for f in range(4):
            z = 18.4 + f*9.4
            for i in (-1, 0, 1):
                k = O(x + i*2.45, z, 2.0, 6.9 if f < 3 else (5.4 if i else 7.6), "arch" if f == 3 else "rect"); a.r(L_, (x + i*2.45, .8, z + 3.4), (.01, .01, .01), F); sash(a, F, k, "DoorG", r, 1.2, (1, 1))
            if f < 3: a.r("Terracotta", (x, .55, z + 8.2), (7.4, .5, 2.2), F); [rosette(a, L_, F, x + i*2.45, .3, z + 8.2, .72, 8) for i in (-1, 0, 1)]; a.r(L_, (x, .5, z + 9.3), (7.4, .8, .3), F); a.r(L_, (x, .5, z + 7.05), (7.4, .7, .24), F)
        q = O(x, 49.9, 7.4, 3.7, "arch"); a.poly("DoorG", [(x + 3.66*math.cos(math.pi*i/12), 1.16, 49.9 + 3.66*math.sin(math.pi*i/12)) for i in range(13)], F)
    for o in att: sash(a, F, o, "DoorG", r, 1.2, (1, 1)); 
    for i in range(9): x = -13 + (i - .5)*3.72; a.lathe(L_, [(.42, 56.8), (.3, 57.3), (.28, 60), (.46, 60.4), (0, 60.4)], 9, F @ T(max(-14.4, min(14.4, x)), -.2, 0))
    mould(a, L_, F, -w/2, w/2, 55.2, scale(CYMA, .7)); mould(a, L_, F, -w/2, w/2, 16.4, scale(BAND, 1.1)); crown(a, F, -w/2, w/2, 61.6, "Verd", "VerdD", 1.4, 6)
    a.upright(c, [(-8, 67), (8, 67), (8, 69.6), (5.2, 70.6), (3.6, 73), (-3.6, 73), (-5.2, 70.6), (-8, 69.6)], -DD/2 - .4, -DD/2 + 1, .1); a.text(L_, "1908", 2.2, .2, F @ T(0, -.5, 70)); a.tube(L_, [F @ Vector(p) for p in ((8, .2, 69.6), (5.2, .2, 70.6), (3.6, .2, 73), (-3.6, .2, 73), (-5.2, .2, 70.6), (-8, .2, 69.6))], .5, 6); ivy(a, F, 13.6, 17, 52, 2.4, r, 150)
def cafe(a, F, S, w, r):
    """Cream French corner: tall balcony doors, striped shutters, slate mansard and a round copper-domed turret on the corner."""
    c, L_, G = "LimeL", "LaceW", "Cherry"; PAL.setdefault("LaceW", ("FFFFFF", P, 0, 0)); H = 40
    for M, L, n, skip in ((F, w, 4, 3), (S, DD, 7, 0)):
        s = L/n; X = [-L/2 + (i + .5)*s for i in range(n)]; ops = [O(x, z, 4.0, h, k, f=.5) for i, x in enumerate(X) if i != skip for z, h, k in ((17.6, 8.8, "arch"), (29.4, 7.6, "rect"))]; wall(a, c, M, -L/2, L/2, 15.8, H, ops, 1.2, "LimeD"); blocks(a, M, [c, "Lime"], -L/2, L/2, 17.0, 27.6, [dict(o, w=8.6) for o in ops], r, 1.75, .16, .06, (2.6, 4.2))
        for o in ops:
            x, z = o["x"], o["z"]; sash(a, M, o, "Cherry", r, 1.2, (2, 2)); low = z < 20
            for q in (-1, 1):                                          # louvred shutters
                u = x + q*3.1; h = o["h"] - (1.2 if low else 0); a.r(G, (u, -.2, z + h/2), (1.9, .3, h), M, "b"); [a.r("CherryD", (u, -.38, z + .6 + k*.62), (1.5, .12, .4), M, "b") for k in range(int((h - .8)/.62))]
            if low: a.box("Lime", (x, -1.1, z - .3), (6.6, 2.4, .5), .1, 1, M); [scroll(a, "Lime", M, x + q*2.2, z - .5, 1.3, 1.7, .5) for q in (-1, 1)]; iron(a, M, x - 3.2, x + 3.2, -2.1, z - .1, 2.6, .42, False); [a.tube("IronB", [M @ Vector((x + q*3.2, -2.1, z + 2.2)), M @ Vector((x + q*3.2, 0, z + 2.2))], .07, 4) for q in (-1, 1)]; a.box("Lime", (x, -.3, z + o["h"] + .8), (1.0, .8, 1.5), .12, 1, M); swag(a, "Lime", M, x - 2, x + 2, z + o["h"] + 1.1, .7, .1)
            else: planter_box(a, M @ T(0, -.5, 0), x, z - .1, 4.6, r); mould(a, "Lime", M, x - 2.6, x + 2.6, z + 7.8, scale(HOOD, .8))
        mould(a, "Lime", M, -L/2, L/2, 28, scale(BAND, 1.1)); mould(a, "Lime", M, -L/2, L/2, H - 1.2, scale(CYMA, 1.1)); m = int(L/.95); [a.r("Lime", (-L/2 + (i + .5)*L/m, -.6, H - 1.6), (.5, .8, .6), M, "b") for i in range(m)]
    hipmansard(a, w, DD, H + .6, 10.6, 3.6, 1, "SlateR", "LimeL", r, (-14.4, -4.8, 4.6), (-20, -10, 0, 10, 20, 30))
    C = T(w/2 - 2.0, -DD/2 + 2.0, 0); R = 6.2; n = 16; a.lathe("Lime", [(0, 22.4), (1.0, 22.8), (3.4, 24.2), (5.6, 26.4), (R + .5, 27.6), (R + .5, 28.4), (R, 28.8)], 32, C); a.lathe(c, [(R - .35, 28), (R - .35, 51)], 32, C)
    for i in range(n):
        q = 360*(i + .5)/n + 45; d = ((q - 45 + 180) % 360) - 180
        if abs(d) > 125 : continue
        N = C @ T(rz=q) @ T(0, -R*math.cos(math.pi/n), 0); fw = 2*R*math.tan(math.pi/n); ops = [O(0, z, 1.6, h, "arch") for z, h in ((30.4, 7.0), (42.0, 6.6))]; wall(a, c, N, -fw/2, fw/2, 28.6, 51, ops, .5, "LimeD"); [sash(a, N, o, "Cherry", r, .5, (1, 1), .5, False) for o in ops]; a.r("Lime", (-fw/2, -.1, 34), (.4, .5, 9.4), N, "b"); a.r("Lime", (-fw/2, -.1, 45.6), (.4, .5, 8.4), N, "b"); rosette(a, "Lime", N, 0, 0, 50, .5, 6)
    for z, k in ((39.4, 1.0), (51, 1.35)): a.lathe("Lime", [(R, z), (R + .5*k, z + .2), (R + .6*k, z + .8*k), (R + 1.2*k, z + 1.3*k), (R + 1.2*k, z + 1.8*k), (0, z + 1.9*k)], 32, C)
    a.lathe("Verd", [(R + .5, 53.4), (R + .3, 55), (R - .3, 57.4), (R - 1.6, 60), (R - 3.4, 62.2), (1.4, 63.6), (1.2, 64.4)], 32, C); [a.tube("VerdL", [C @ Vector((math.cos(q)*p, math.sin(q)*p, z)) for p, z in ((R + .6, 53.4), (R + .4, 55), (R - .2, 57.4), (R - 1.5, 60), (R - 3.3, 62.3), (1.4, 63.8))], .18, 5) for q in [i*math.pi/8 for i in range(16)]]
    for i in range(6): a.lathe("LimeL", [(.22, 64.4), (.16, 64.7), (.16, 67.2), (.26, 67.5)], 7, C @ T(1.1*math.cos(i*1.047), 1.1*math.sin(i*1.047), 0))
    a.lathe("Lantern", [(.6, 64.4), (.6, 67.4)], 10, C); a.lathe("Verd", [(1.7, 67.4), (1.7, 67.8), (1.0, 69), (.25, 70.2), (.2, 72.6), (.5, 73.2), (.12, 74), (0, 76)], 14, C)
def records(a, F, S, w, r):
    """Plum brick loft: full-width steel factory sash between brick piers, coloured panes, corbelled brick battlements."""
    c, L_ = "Mill", "Peach"; H = 57
    for M, L, n in ((F, w, 3), (S, DD, 6)):
        s = L/n; X = [-L/2 + (i + .5)*s for i in range(n)]; ops = [O(x, 18.2 + f*9.7, s - 3.2, 7.0) for f in range(4) for x in X]; wall(a, c, M, -L/2, L/2, 15.8, H, ops, 1.2, "MillD"); brickwork(a, M, ["MillD", "MillL"], -L/2, L/2, 17, H - 3, ops, r, 1.5)
        for o in ops:
            x, z, ww, h = o["x"], o["z"], o["w"], o["h"]; nx = max(4, round(ww/1.35)); nz = 5; pw = ww/nx; ph = h/nz; lit = r.random() < .4; tilt = r.randrange(nx - 2)
            for i in range(nx):
                for j in range(nz):
                    k = r.random(); col = r.choice(["StainR", "StainB", "StainY", "NeonPink"]) if k < .05 else "CityGlow" if lit and k < .85 else pane(r, .1); u = x - ww/2 + (i + .5)*pw; v = z + (j + .5)*ph; t = 1 if (tilt <= i <= tilt + 1 and j in (2, 3)) else 0; a.poly(col, [(u - pw/2 + .07, 1.0 - (.55*t if j == 2 else 0), v - ph/2 + .07), (u + pw/2 - .07, 1.0 - (.55*t if j == 2 else 0), v - ph/2 + .07), (u + pw/2 - .07, 1.0, v + ph/2 - .07), (u - pw/2 + .07, 1.0, v + ph/2 - .07)], M)
            for i in range(nx + 1): a.r("Steelw", (x - ww/2 + i*pw, .92, z + h/2), (.14 if i % 3 else .3, .2, h), M, "b")
            for j in range(nz + 1): a.r("Steelw", (x, .92, z + j*ph), (ww, .2, .14 if 0 < j < nz else .3), M, "b")
            a.box("LimeD", (x, -.2, z - .3), (ww + .8, .9, .5), .08, 1, M); a.r("Steelw", (x, -.06, z + h + .45), (ww + 1.4, .3, .9), M, "b"); [a.lathe(L_, [(.2, 0), (.12, .14), (0, .16)], 6, M @ T(x + u, -.2, z + h + .45, rx=90)) for u in [(-.5 + q/6)*(ww + .6) for q in range(7)]]
        for i in range(n + 1):
            x = max(-L/2 + .95, min(L/2 - .95, -L/2 + i*s)); a.r(c, (x, -.35, (16 + H)/2), (1.9, .7, H - 16), M, "b"); a.r("MillL", (x, -.75, (18 + H)/2), (.9, .16, H - 22), M, "b"); a.box("LimeD", (x, -.45, 17), (2.4, 1.2, 1.2), .1, 1, M); a.r("Steelw", (x, -.8, 40), (.9, .2, .9), M @ T(0, 0, 0)); a.prism("Steelw", circle(.62, 4, 0, 0, math.pi/4), 0, .16, 0, 1, M @ T(x, -.74, 30.4, rx=90, ry=45))
        for j, (z, d) in enumerate(((H - 2.6, .3), (H - 1.9, .6), (H - 1.2, .9))): m = int(L/1.1); [a.r("MillL" if j % 2 else c, (-L/2 + (i + .5)*L/m, -d/2, z), (.6, d, .7), M, "b") for i in range(m)]
        a.r(c, (0, -.4, H + .4), (L + .4, 1.4, 2.0), M); a.r(L_, (0, -1.14, H + .4), (L + .4, .12, .5), M); m = round(L/5.2)
        for i in range(m): x = -L/2 + (i + .5)*L/m; a.r(c, (x, -.4, H + 2.4), (L/m*.56, 1.3, 2.2), M); a.box("LimeD", (x, -.4, H + 3.65), (L/m*.56 + .5, 1.8, .4), .1, 1, M)
def wash(a, F, w, r):
    """Aqua terracotta Art Deco: piers that shoot past the roof, zigzag spandrels, corner fins and a stepped sunburst crown."""
    c, D_, L_ = "Glaze", "GlazeD", "GlazeL"; H = 76; n = 5; s = 4.9; X = [(i - 2)*s for i in range(n)]; ops = [O(x, 17.8 + f*9.6, 3.0, 6.4) for f in range(6) for x in X] + [O(q*14.0, 17.8 + f*9.6, 1.5, 6.4) for f in range(6) for q in (-1, 1)]; wall(a, c, F, -w/2, w/2, 15.8, H, ops, 1.0, D_)
    for o in ops:
        x, z, ww = o["x"], o["z"], o["w"]; sash(a, F, o, "DoorK", r, 1.0, (3, 3) if ww > 2 else (1, 2)); a.r(D_, (x, .1, z + 8.0), (ww, .3, 2.9), F, "b")
        if ww > 2:
            for j in range(3): pts = [(x - 1.4 + i*.7, z + 7.1 + j*.75 + (.55 if i % 2 else 0)) for i in range(5)]; [a.poly("Brass" if j == 1 else L_, [(p[0], -.1, p[1]), (q[0], -.1, q[1]), (q[0], -.1, q[1] + .36), (p[0], -.1, p[1] + .36)], F) for p, q in zip(pts, pts[1:])]
        else: a.r("Brass", (x, -.1, z + 8), (.9, .1, 2.0), F, "b")
    for i in range(n + 1):
        x = (i - 2.5)*s; k = 1 - abs(i - 2.5)/3.2; t = H + 2 + k*13; a.r(c, (x, -.45, (16.4 + t)/2), (1.5, .9, t - 16.4), F); a.r(L_, (x, -1.0, (18 + t)/2), (.7, .3, t - 18), F); a.hexa("Brass", [(x - .55, -1.2, t), (x + .55, -1.2, t), (x + .55, .1, t), (x - .55, .1, t), (x - .06, -.6, t + 2.6), (x + .06, -.6, t + 2.6), (x + .06, -.5, t + 2.6), (x - .06, -.5, t + 2.6)], F); a.box(L_, (x, -.6, 17.2), (2.1, 1.6, 1.8), .14, 1, F)
    for i in range(n): x = X[i]; k = 1 - abs(i - 2)/3.2; t = H + k*9; a.r(c, (x, .5, (H - 2 + t)/2), (s - 1.4, 1.4, t - H + 2), F); [a.r("Brass" if q == 0 else D_, (x + q*.8, -.25, (H - 1 + t)/2), (.3, .2, t - H - .4), F, "b") for q in (-1, 0, 1)]; a.box(L_, (x, .5, t + .2), (s - 1.2, 1.8, .5), .1, 1, F)
    for q in (-1, 1):
        for j, (x, t) in enumerate(((15.2, H - 2), (12.75, H + 1.6))): a.r(L_ if j == 0 else c, (q*x, -.3 - j*.1, (16.4 + t)/2), (1.0, .8, t - 16.4), F); a.lathe("Brass", [(.4, t), (.4, t + .3), (.1, t + 1.4), (0, t + 1.5)], 8, F @ T(q*x, -.3, 0))
    for k in range(9): q = -80 + k*20; a.r("Brass" if k % 2 == 0 else L_, (0, -1.55, 5.0), (.7, .3, 5.6 if k % 2 == 0 else 4.4), F @ T(0, 0, H - 4.4, ry=q), "b")
    a.upright("Teal", arc(2.6, 0, 180, 14, 0, H - 4.4), -1.9, -1.2, .1, 1, F); a.r("Brass", (0, -1.6, H - 4.7), (12.4, .8, .6), F)
    mould(a, L_, F, -w/2, w/2, 15.9, [(0, 0), (.5, .1), (.5, .5), (.9, .6), (.9, 1.1), (0, 1.3)])
