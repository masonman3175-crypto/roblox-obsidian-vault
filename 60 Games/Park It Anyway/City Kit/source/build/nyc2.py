# Bigger New York pieces: flatiron, cast-iron loft, theatre, pre-war apartments, firehouse, tenement with a bodega.
from nyc import *
import nyc
PAL.update({k: (v, P, 0, 0) for k, v in {"Cotta": "E3CDA4", "CottaD": "C4A97C", "CottaL": "F1E1BF", "Buff": "C99B62", "BuffD": "A97F4C", "BuffL": "DDB47F", "Fire": "9E2F2A", "FireD": "7E2421", "FireL": "BC4A40", "Oxide": "7A3B34"}.items()})
def bulb_row(a, M, x0, x1, y, z, step=.8, col="NeonGold", r=.16):
    n = max(2, int((x1 - x0)/step)); [a.lathe(col, [(r, 0), (r, .1), (0, .2)], 6, M @ T(x0 + (i + .5)*(x1 - x0)/n, y, z, rx=90)) for i in range(n)]
def shopglass(a, M, o, fr, rnd, goods, dep=.9):
    """Shop window set in a true opening with a dressed display behind it."""
    x, z, w, h = o["x"], o["z"], o["w"], o["h"]; a.r("ShopLight", (x, dep + 1.4, z + h/2), (w, .1, h), M, "b"); a.r("PlankD", (x, dep + .5, z + .12), (w, 1.9, .24), M); [a.r("ShopBack", (x + s*w/2, dep + .5, z + h/2), (.1, 1.9, h), M) for s in (-1, 1)]; q = x - w/2 + .8
    while q < x + w/2 - .6:
        k = rnd.random(); c = rnd.choice(goods); g = rnd.uniform(.8, h*.45)
        if k < .4: a.lathe(c, [(.34, z + .24), (.46, z + .3 + g*.4), (.2, z + .3 + g*.8), (.28, z + .3 + g), (0, z + .3 + g)], 9, M @ T(q, dep + .5, 0))
        elif k < .75: a.box(c, (q, dep + .5, z + .24 + g/2), (.95, .8, g), .06, 1, M)
        else: a.r("PlankD", (q, dep + .5, z + 1), (.12, .12, 1.6), M); a.blob(c, tuple(M @ Vector((q, dep + .4, z + 2.1))), .5, 1, .1, 1)
        q += rnd.uniform(1.0, 1.7)
    a.r("ShopGlass", (x, dep*.6, z + h/2), (w, .06, h), M); n = max(1, round(w/3.6))
    for k in range(n + 1): a.r(fr, (x - w/2 + k*w/n, dep*.5, z + h/2), (.24, .4, h), M)
    a.r(fr, (x, dep*.5, z + h*.76), (w, .3, .24), M); [a.r(fr, (x, dep*.5, z + e), (w, .42, .3), M) for e in (.12, h - .12)]
def flatiron():
    """Terracotta wedge with a rounded glass prow: rusticated base, rippling oriels, an arcade and a huge cornice."""
    a = Kit("NycFlatiron"); r = random.Random(41); c, D_, L_ = "Cotta", "CottaD", "CottaL"; H = 108; bx, by, py, R = 27.0, 23.0, -34.0, 4.6
    # tangent geometry: each long side leaves the round prow tangentially
    dx, dy = bx, by - py; LL = math.hypot(dx, dy); g = math.asin(R/LL); th = math.atan2(dy, dx) - g; ux, uy = math.cos(th), math.sin(th); P0 = (R*uy, py - R*ux); E = (bx, by); L = math.hypot(E[0] - P0[0], E[1] - P0[1]); ang = math.degrees(math.atan2(E[1] - P0[1], E[0] - P0[0]))
    core = [(-bx, by), ] + [(-P0[0], P0[1])] + [(R*math.sin(q), py - R*math.cos(q)) for q in [math.radians(t) for t in range(-60, 61, 20)]] + [(P0[0], P0[1]), (bx, by)]; inner = [(x*.93, (y - 4)*.93 + 4) for x, y in core]; a.prism(D_, inner, 0, H + .3, 0)
    MR = T((P0[0] + E[0])/2, (P0[1] + E[1])/2, 0, ang); ML = T(-(P0[0] + E[0])/2, (P0[1] + E[1])/2, 0, -ang); MB = T(0, by, 0, 180); fl = [30 + k*8.6 for k in range(7)]
    for M, LN, goods in ((MR, L, ("Cherry", "Teal", "Gold")), (ML, L, ("Grape", "Peach", "Mint")), (MB, 2*bx, None)):
        n = round(LN/6.2); s = LN/n; X = [-LN/2 + (i + .5)*s for i in range(n)]; nb = n//2; sb = LN/nb; XB = [-LN/2 + (i + .5)*sb for i in range(nb)]
        base = [O(x, 1.6, sb - 3.4, 11.0) for x in XB]; mez = [O(x, 18.4, sb - 4.6, 7.0, "arch", f=.45, spokes=5) for x in XB]; mid = [O(x, z, 3.2, 6.0) for z in fl for i, x in enumerate(X)]; top = [O(x, 92, 3.6, 8.6, "arch") for x in X]
        wall(a, L_, M, -LN/2, LN/2, 0, 27, base + mez, 1.3, D_); wall(a, c, M, -LN/2, LN/2, 27, H - 5, mid + top, 1.0, D_); blocks(a, M, [c, L_, D_], -LN/2, LN/2, 0, 15, [dict(o, pad=.5) for o in base], r, 1.7, .3, .1, (2.4, 3.4)); blocks(a, M, [c, L_], -LN/2, LN/2, 16.4, 26, [dict(o, pad=.9) for o in mez], r, 1.6, .22, .08, (2.4, 3.4))
        for i, o in enumerate(base):
            if goods and i != nb//2: shopglass(a, M, o, "DoorG", r, goods + ("Lace", "Plank")); awning(a, M, o["x"], o["w"] + .6, 12.9, 4.0, 1.8, "DoorG", "Lace", 1.2, .8)
            elif goods: door(a, M, dict(o, w=6.4), "DoorK", "Brass", r, 1.3); [a.r(L_, (o["x"] + q*(o["w"]/4 + 1.6), .7, 7), (o["w"]/2 - 3.2, 1.2, 11), M) for q in (-1, 1)]; lantern(a, M, o["x"] - 4.2, 8, .3); lantern(a, M, o["x"] + 4.2, 8, .3); a.box(L_, (o["x"], -1.2, 14), (10, 2.4, 1.2), .14, 1, M); [scroll(a, L_, M, o["x"] + q*4.4, 13.5, 3.2, 1.8, .8) for q in (-1, 1)]; a.text("Brass", "THE WEDGE", 1.5, .2, M @ T(o["x"], -2.5, 14.05))
            else: a.r("DoorK", (o["x"], .8, 7), (o["w"], .3, 11), M); [a.r("IronL", (o["x"], .6, 2 + k*.9), (o["w"], .1, .2), M) for k in range(12)]
        for o in mez: sash(a, M, o, "DoorG", r, 1.3, (4, 2)); surround(a, M, o, L_, "", r); a.r(L_, (o["x"], -.1, 17.6), (o["w"] + 1.4, .3, .7), M, "b")
        mould(a, L_, M, -LN/2, LN/2, 15.0, scale(CYMA, .75), False); mould(a, L_, M, -LN/2, LN/2, 26.6, scale(CYMA, 1.1), False)
        for i, o in enumerate(mid):
            j = i % n; f = i//n
            if goods and j % 3 == 1 and f < 6: continue                 # an oriel covers this one
            sash(a, M, o, "DoorG", r, 1.0, (2, 1)); a.r(L_, (o["x"], -.18, o["z"] - .25), (4.4, .5, .5), M, "b"); a.r(L_, (o["x"], -.14, o["z"] + 6.4), (4.0, .28, .8), M, "b"); a.box(L_, (o["x"], -.24, o["z"] + 6.5), (.7, .5, 1.1), .08, 1, M)
            if f % 2: a.r(D_, (o["x"], -.06, o["z"] - 1.3), (2.6, .12, 1.0), M, "b"); rosette(a, L_, M, o["x"], -.1, o["z"] - 1.3, .42, 6)
        if goods:
            for j in range(1, n, 3):                                   # shallow curved oriels run six floors
                x = X[j]; pts = [(-2.9, 0), (-2.0, -1.5), (0, -2.0), (2.0, -1.5), (2.9, 0)]
                for p, q in zip(pts, pts[1:]):
                    l = math.hypot(q[0] - p[0], q[1] - p[1]); N = M @ T(x + (p[0] + q[0])/2, (p[1] + q[1])/2, 0, math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))); w = l - .5; ops = [O(0, z, w, 6.2) for z in fl[:6]]; wall(a, L_, N, -l/2, l/2, 28.4, fl[5] + 8, ops, .4, D_); [sash(a, N, o, "DoorG", r, .4, (1, 1), .3, k % 2 == 0) for k, o in enumerate(ops)]; [a.r(D_, (0, -.05, z - 1.2), (w - .2, .1, .9), N, "b") for z in fl[:6]]; [mould(a, c, N, -l/2, l/2, z + 6.5, scale(BAND, .55), False) for z in fl[:6]]
                a.loft(L_, [(26.8, [(x + u*.2, v*.2) for u, v in pts]), (28.5, [(x + u*1.04, v*1.04) for u, v in pts])], M); a.loft("Verd", [(fl[5] + 8, [(x + u*1.12, v*1.2) for u, v in pts]), (fl[5] + 9.6, [(x + u*.3, v*.2) for u, v in pts])], M)
        for q in range(n + 1): x = max(-LN/2 + .6, min(LN/2 - .6, -LN/2 + q*s)); a.r(L_, (x, -.14, (28.6 + 90)/2), (.6, .28, 61), M, "b") if q % 3 == 0 else None
        mould(a, L_, M, -LN/2, LN/2, 89.4, scale(BAND, 1.8), False); [sash(a, M, o, "DoorG", r, 1.0, (2, 1)) or surround(a, M, o, L_, "", r) for o in top]
        for q in range(n + 1): x = max(-LN/2 + .5, min(LN/2 - .5, -LN/2 + q*s)); a.lathe(L_, [(.5, 91), (.4, 91.6), (.36, 97), (.6, 97.6), (.7, 98.4), (0, 98.4)], 9, M @ T(x, -.3, 0))
        crown(a, M, -LN/2, LN/2, H - 6, L_, D_, 1.9, round(LN/5)); m = round(LN/7)
        for q in range(m): x = -LN/2 + (q + .5)*LN/m; a.r(L_, (x, .2, H + 1.4), (LN/m - 1.6, .5, .4), M); [a.lathe(L_, [(.26, H - .8), (.15, H - .4), (.32, H + .2), (.16, H + .8), (.26, H + 1.3)], 7, M @ T(x + (k - 1.5)*(LN/m - 2)/4, .2, 0)) for k in range(4)]; a.box(L_, (x - LN/m/2, .2, H + .5), (1.4, .9, 2.8), .1, 1, M)
    # the prow
    C = T(0, py, 0); sp = 2*(90 - ang) if False else 180 - 2*(90 - ang) ; sp = 2*(90 - (90 - ang)) if False else 2*(180 - 90 - (90 - (90 - ang))) if False else 2*(90 - (ang - 0)) if False else 2*ang; sp = 2*ang; N_ = 6; st = sp/N_; Rf = R*math.cos(math.radians(st/2)); fw = 2*R*math.sin(math.radians(st/2))
    for i in range(N_):
        M = C @ T(rz=-ang + (i + .5)*st) @ T(0, -Rf, 0); ops = [O(0, 1.6, fw - .3, 11), O(0, 18.4, fw - .5, 6.6)] + [O(0, z, fw - .6, 6.0) for z in fl] + [O(0, 92, fw - .5, 8.6, "arch")]
        wall(a, L_, M, -fw/2, fw/2, 0, H - 5, ops, .6, D_); a.r("ShopLight", (0, 1.5, 7), (fw - .2, .1, 11), M, "b"); a.r("ShopGlass", (0, .3, 7), (fw - .3, .06, 11), M); a.r("DoorG", (0, .25, 9.6), (fw - .3, .3, .24), M); [sash(a, M, o, "DoorG", r, .6, (1, 1)) for o in ops[1:]]
        for z, k in ((15.0, .75), (26.6, 1.1)): mould(a, L_, M, -fw/2, fw/2, z, scale(CYMA, k), False)
        [mould(a, L_, M, -fw/2, fw/2, z - 1.6, scale(BAND, .8), False) for z in fl[1:]]; mould(a, L_, M, -fw/2, fw/2, 89.4, scale(BAND, 1.8), False); mould(a, L_, M, -fw/2, fw/2, H - .3, scale(CYMA, 2.18), False); mould(a, L_, M, -fw/2, fw/2, H - 6, scale(BAND, .9), False); a.r(D_, (0, -.1, H - 2.6), (fw, .3, 4), M, "b"); rosette(a, L_, M, 0, -.3, H - 2.7, .7, 8); scroll(a, L_, M, -fw/2, H - .2, 4.6, 2.2, .7)
    a.lathe("DoorG", [(R + .2, 12.9), (R + 3.4, 11.6), (R + 3.4, 10.9), (R + .1, 12.4)], 24, C); a.text("Brass", "CIGARS & NEWS", 1.0, .16, C @ T(0, -R - 3.5, 11.25)) if False else None
    a.tube("IronB", [(0, py + 3, H), (0, py + 3, H + 22)], [.3, .12], 7); a.lathe("Brass", [(0, 0), (.6, .5), (0, 1.0)], 10, T(0, py + 3, H + 22)); a.hexa("Cherry", [(.2, py + 2.9, H + 15), (8, py + 2.9, H + 14.4), (8, py + 3.1, H + 14.4), (.2, py + 3.1, H + 15), (.2, py + 2.9, H + 21), (8, py + 2.9, H + 20.4), (8, py + 3.1, H + 20.4), (.2, py + 3.1, H + 21)]); a.text("Lace", "W", 4, .5, T(4, py + 3, H + 17.7))
    a.M = T(0, 9, H - .2); z = 0; a.box("Buff", (0, 0, 4), (16, 12, 8), .1); [a.r("BuffD", (0, -6.05, 1 + k*1.1), (15.4, .1, .3)) for k in range(6)]; a.r("IronB", (0, -6.1, 3), (3, .2, 5.6)); a.box(L_, (0, 0, 8.2), (17, 13, .6), .1); a.M = T(0, 0, 0)
    a.M = T(12, 14, 0) if False else T(0, 0, 0); a.finish()
def castiron():
    """SoHo cast-iron loft: painted columns and entablatures on every floor, loading dock, fire escape, painted wall sign."""
    a = Kit("NycCastIron"); r = random.Random(42); w, d, H = 54.0, 50.0, 74; c, D_ = "CastW", "CastWD"; F = T(0, -d/2); a.r("RedB", (0, 1, H/2), (w, d - 2, H), None, "f"); n = 7; s = w/n; X = [-w/2 + (i + .5)*s for i in range(n)]; fh = [0, 17, 32, 46, 59]
    for f in range(5):
        z = fh[f]; h = (fh + [71])[f + 1] - z; k = "arch" if f in (1, 3) else "rect"; ops = [O(x, z + (1.2 if f else .6), s - 2.0, h - (4.6 if f else 5.2), k, f=.6) for x in X]; wall(a, D_, F, -w/2, w/2, z, z + h, ops, 1.8, D_)
        for i, o in enumerate(ops):
            if f: sash(a, F, o, "CastBD", r, 1.8, (2, 2), .3, True); a.r(c, (o["x"], .1, z + 1.0), (o["w"] + .4, .7, .5), F)
            elif i == 3: door(a, F, o, "CastBD", "CastB", r, 1.8)
            elif i in (0, 6): a.r("CastBD", (o["x"], 1.6, o["z"] + o["h"]/2), (o["w"], .3, o["h"]), F); [a.r("CastB", (o["x"], 1.4, 1.2 + q*1.1), (o["w"], .16, .84), F) for q in range(10)]
            else: shopglass(a, F, o, "CastBD", r, ("Peach", "Teal", "Lace", "Gold", "Velvet"), 1.2)
        for i in range(n + 1):                                          # engaged columns with a capital each
            x = max(-w/2 + .8, min(w/2 - .8, -w/2 + i*s)); a.box(c, (x, -.5, z + .8), (1.9, 1.5, 1.6), .1, 1, F); t = z + h - 3.6; a.lathe(c, [(.78, z + 1.6), (.62, z + 2.2), (.6, z + 2.4), (.54, t - 1.6), (.7, t - 1.4), (.7, t - 1.2), (.56, t - 1.0), (.95, t - .1), (.95, t), (0, t)], 12, F @ T(x, -.55, 0)); [a.leaf(c, F @ T(x, -.55, t - 1.0) @ T(rz=q) @ Matrix.Rotation(math.radians(-62), 4, 'Y') @ T(.5, 0, 0), .95, .5) for q in range(200, 341, 35)]
        z1 = z + h; a.box(c, (0, -.5, z1 - 3.1), (w + .4, 1.4, 1.0), .08, 1, F); [a.r(D_, (x, -1.25, z1 - 3.1), (s - 2.6, .1, .5), F, "b") for x in X]; mould(a, c, F, -w/2, w/2, z1 - 2.6, scale(CYMA, .9)); m = int(w/.9); [a.r(c, (-w/2 + (q + .5)*w/m, -.75, z1 - 1.5), (.44, .6, .5), F, "b") for q in range(m)]
    crown(a, F, -w/2, w/2, 70, c, "CastBD", 1.7, 7); a.upright(c, [(-11, 76), (11, 76), (11, 78), (8.6, 79), (7.6, 82), (0, 85), (-7.6, 82), (-8.6, 79), (-11, 78)], -d/2 - 1.6, -d/2 + .4, .14); a.upright("CastBD", [(-7, 77.6), (7, 77.6), (6.2, 80.8), (0, 83.4), (-6.2, 80.8)], -d/2 - 1.8, -d/2 - 1.5, .05); a.text(c, "1872", 2.6, .3, T(0, -d/2 - 1.9, 79.8)); [a.lathe(c, [(.9, 76), (.9, 77), (.5, 77.4), (1.1, 78.6), (.6, 80), (.2, 81.4), (0, 81.8)], 12, F @ T(x, -1.2, 0)) for x in (-26, -14, 14, 26)]
    a.box("ConcD", (-w/2 + s/2, -2.4, 1.6), (s, 4.6, 3.2), .1, 1, F); a.r("Haz", (-w/2 + s/2, -4.72, 2.9), (s, .1, .5), F); [a.r("ConcD", (-w/2 + s + .8 + k*.9, -2.4, 1.3 - k*.45), (.9, 4, 2.6 - k*.9), F) for k in range(3)]; a.r("CastB", (-w/2 + s/2, -3, 13.4), (s + 1, 6, .4), F); [a.tube("IronB", [F @ Vector((x, -5.8, 13.5)), F @ Vector((x, -.6, 17))], .1, 5) for x in (-w/2 + .4, -w/2 + s - .4)]
    import shops; shops.escape(a, F, 15.4, 4, 19.4, 13.6, 14)
    for sd in (-1, 1):
        M = T(sd*w/2, 0, 0, 90*sd); brickwork(a, M, ["RedBD", "RedBL"], -d/2, d/2, 1, H - 2, [], r, .8); a.r("CastBD", (2, -.06, 48), (36, .1, 26), M, "b"); a.r("Lace", (2, -.12, 48), (34.6, .08, 24.6), M, "b"); a.r("CastBD", (2, -.16, 48), (34, .08, 24), M, "b"); a.text("Lace", "HALE & CO", 5.4, .12, M @ T(2, -.24, 52)); a.text("Peach", "FINE MOTORS", 3.8, .12, M @ T(2, -.24, 45)); a.text("Lace", "SINCE 1872", 2.2, .12, M @ T(2, -.24, 40))
    back(a, w, d, H, "RedB", D_, r); roof(a, w, d, H, "RedB", c, r, ("tank", "sky")); a.finish()
def theatre():
    """Movie palace: bulb-lined marquee, tall vertical sign, ticket booth, poster cases, plaster proscenium front."""
    a = Kit("NycTheatre"); r = random.Random(43); w, d, H = 44.0, 64.0, 54; c, D_, L_ = "Oxide", "FireD", "Cotta"; F = T(0, -d/2); a.r(c, (0, 1, H/2), (w, d - 2, H), None, "f"); hall_ = O(0, 0, 30, 12.4); up = [O(0, 21, 14.6, 20, "arch", spokes=7)] + [O(x, 22, 4.4, 15, "arch") for x in (-15.6, 15.6)]
    wall(a, c, F, -w/2, w/2, 0, H, [hall_] + up, 1.6, L_); brickwork(a, F, ["FireD", "Fire"], -w/2, w/2, 17, H - 6, up, r, 1.0); a.r("DoorK", (0, 7, 6.2), (30, .3, 12.4), F); [a.r("Velvet", (s*14.9, 4, 6.2), (.3, 6, 12.4), F) for s in (-1, 1)]; a.r("ShopLight", (0, 4, 12.2), (28, 5.6, .16), F)
    for i in range(10): [a.r("Velvet" if (i + j) % 2 else "Lace", (-13.5 + i*3, .2 + j*1.5, .1), (3, 1.5, .12), F) for j in range(5)]
    for i in (-2, -1, 1, 2): o = O(i*5.4, .2, 4.4, 9.6); door(a, F @ T(0, 5.2, 0), o, "DoorR", "Brass", r, 1.6)
    a.lathe("DoorR", [(2.3, 0), (2.3, 3.6), (2.6, 3.7), (2.6, 4.1), (0, 4.1)], 12, F @ T(0, 1.4, 0)); a.lathe("Lantern", [(2.0, 4.1), (2.0, 7.4)], 12, F @ T(0, 1.4, 0)); [a.r("Brass", (0, -2.05, 5.7), (.2, .2, 3.4), F @ T(0, 1.4, 0, k*30)) for k in range(12)]; a.lathe("Brass", [(2.5, 7.4), (2.7, 8), (1.6, 9.4), (.3, 10.2), (0, 10.6)], 12, F @ T(0, 1.4, 0)); a.text("Lace", "TICKETS", .9, .1, F @ T(0, -1.3, 3.0))
    for s in (-1, 1):
        for k in range(2): x = s*(16.8 + k*0) ; 
        a.box("Brass", (s*18.4, -.2, 6.4), (5.2, .5, 8.2), .1, 1, F); a.r("Lantern", (s*18.4, -.5, 6.4), (4.4, .1, 7.4), F); a.r("Teal" if s < 0 else "Plum", (s*18.4, -.56, 7.2), (4.0, .06, 5.4), F); a.lathe("Peach" if s < 0 else "Gold", [(1.3, 0), (1.3, .05), (0, .06)], 18, F @ T(s*18.4, -.6, 8, rx=90)); a.text("Lace", "NIGHT\nDRIVE" if s < 0 else "LAST\nSPOT", .95, .06, F @ T(s*18.4, -.66, 5.4)); a.r("Cherry", (s*18.4, -.56, 3.6), (4.0, .06, 1.0), F); a.text("Lace", "TONIGHT", .6, .05, F @ T(s*18.4, -.62, 3.6))
    # marquee: wedge canopy with letter boards, chasing bulbs and a sunburst
    pts = [(-17, 0), (-12.6, -9.6), (12.6, -9.6), (17, 0)]; a.prism("DoorR", pts, 13, 18.2, 0, 1, F); a.prism("Brass", [(x*1.04, y*1.05) for x, y in pts], 18.2, 18.9, 0, 1, F); a.prism("Brass", [(x*1.04, y*1.05) for x, y in pts], 12.4, 13, 0, 1, F)
    for i in range(12):
        for j in range(4): x = -11.5 + i*2.1; a.lathe("NeonGold", [(0, -.22), (.2, -.1), (.2, 0)], 6, F @ T(x, -1.4 - j*2.2, 12.4))
    for (p, q), t in zip(zip(pts, pts[1:]), ("FRI SAT SUN", "NOW SHOWING", "DOORS AT 8")):
        L = math.hypot(q[0] - p[0], q[1] - p[1]); M = F @ T((p[0] + q[0])/2, (p[1] + q[1])/2, 0, math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))); a.r("Lantern", (0, -.08, 15.6), (L - 1.6, .12, 4), M, "b"); [a.r("DoorK", (0, -.16, z), (L - 1.6, .06, .1), M) for z in (14.3, 15.6, 16.9)]
        if L > 20: a.text("DoorK", "NOW SHOWING", 1.5, .1, M @ T(0, -.2, 16.6)); a.text("Cherry", "PARK IT ANYWAY", 1.9, .1, M @ T(0, -.2, 14.6))
        else: a.text("DoorK", t, 1.05, .1, M @ T(0, -.2, 16.4)); a.text("Cherry", "2 FOR 1", 1.2, .1, M @ T(0, -.2, 14.6))
        for z in (13.3, 17.9): bulb_row(a, M, -L/2 + .2, L/2 - .2, -.1, z)
    [a.r("Brass" if abs(q) % 24 else "NeonGold", (0, 0, 4.0 + (3 if abs(q) % 24 == 0 else 0)*.5), (.5, .3, 5 + (3 if abs(q) % 24 == 0 else 0)), F @ T(0, -9.2, 18.6, ry=q)) for q in range(-84, 85, 12)]; a.upright("DoorR", arc(3.4, 0, 180, 16, 0, 18.8), -9.8, -9.0, .08, 1, F); a.text("NeonGold", "R", 3.0, .2, F @ T(0, -9.95, 20.3))
    # vertical blade
    V = F @ T(15.4, 0, 0); a.box("DoorR", (0, -5.2, 41), (1.8, 5.6, 36), .2, 1, V); a.box("Brass", (0, -5.2, 41), (1.2, 6.6, 37), .15, 1, V); a.r("IronB", (0, -1.4, 27), (.5, 3, .5), V); a.r("IronB", (0, -1.4, 50), (.5, 3, .5), V)
    for s in (-1, 1):
        N = V @ T(s*.92, -5.2, 0, 90*s)
        for k, ch in enumerate("REGAL"): a.text("NeonGold", ch, 5.4, .24, N @ T(0, -.12, 54.6 - k*6.4))
        for q in (-2.5, 2.5): [a.lathe("NeonPink", [(.17, 0), (.17, .1), (0, .2)], 6, N @ T(q, 0, 24.4 + k*1.1, rx=90)) for k in range(31)]
    a.lathe("Brass", [(1.6, 59), (2.4, 60), (1.2, 62), (.4, 66), (0, 67)], 10, V @ T(0, -5.2, 0)); a.lathe("NeonGold", [(0, 66.4), (.7, 67.1), (0, 67.8)], 8, V @ T(0, -5.2, 0))
    sash(a, F, up[0], "Brass", r, 1.6, (5, 4), .9, False); [sash(a, F, o, "Brass", r, 1.6, (2, 2), .6) or surround(a, F, o, L_, "", r) for o in up[1:]]; surround(a, F, up[0], L_, "", r); G = ["StainR", "StainB", "StainG", "StainY"]; zc = 41 - 7.3; [a.poly(G[i % 4], [(7.0*k*math.cos(q), 1.4, zc + 7.0*k*math.sin(q)) for q, k in ((math.pi*i/10 + .02, .55), (math.pi*i/10 + .02, .95), (math.pi*(i + 1)/10 - .02, .95), (math.pi*(i + 1)/10 - .02, .55))][::-1], F) for i in range(10)]
    for x in (-20.6, -10.6, 10.6, 20.6): a.box(L_, (x, -.6, 20), (3.2, 1.8, 2), .12, 1, F); a.lathe(L_, [(1.25, 21), (1.05, 21.8), (.95, 38), (1.2, 38.6), (1.6, 40.6), (0, 40.6)], 14, F @ T(x, -.7, 0)); [a.leaf(L_, F @ T(x, -.7, 38.8) @ T(rz=q) @ Matrix.Rotation(math.radians(-66), 4, 'Y') @ T(1.0, 0, 0), 1.7, .8) for q in range(195, 346, 30)]
    crown(a, F, -w/2, w/2, 42, L_, "FireD", 1.5, 8); a.upright(L_, [(-22, 47), (22, 47), (22, 52), (17, 52.6), (15, 56), (9, 57.4), (7, 61), (0, 63), (-7, 61), (-9, 57.4), (-15, 56), (-17, 52.6), (-22, 52)], -d/2 - .6, -d/2 + 1.4, .16)
    [a.tube("Brass" if k == 1 else L_, [F @ Vector((R*math.cos(math.radians(q)), -.8, 49.4 + R*.82*math.sin(math.radians(q)))) for q in range(0, 181, 15)], .32, 6) for k, R in enumerate((12.5, 11.2, 9.9))]; [a.leaf(L_, F @ T(0, -.8, 50) @ Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Rotation(math.radians(q), 4, 'Z'), 8, 2.4) for q in range(12, 169, 13)]; [swag(a, L_, F, s*15.4 - 3, s*15.4 + 3, 52, 1.4, .6, .24) for s in (-1, 1)]
    [a.lathe(L_, [(1.0, 52), (1.0, 53), (.5, 53.6), (1.2, 55), (.5, 57), (0, 58.4)], 12, F @ T(x, .4, 0)) for x in (-20.6, 20.6)]; back(a, w, d, H, "Fire", "CottaD", r); roof(a, w, d, H - 4, "Fire", "CottaD", r, ()); a.finish()
def prewar():
    """Pre-war apartment house: limestone base with a doorman canopy, patterned brick, stone balconies, terracotta loggia, twin water towers."""
    a = Kit("NycPrewar"); r = random.Random(44); w, d, H = 60.0, 58.0, 118; c, D_, L_ = "Buff", "BuffD", "Lime"; a.r(c, (0, 0, H/2), (w - 2.9, d - 2.9, H)); fl = [28 + k*10 for k in range(7)]
    for k, (M, LN) in {q: SIDES_(w, d)[q] for q in "frl"}.items():
        n = 8 if k == "f" else 7; s = LN/n; X = [-LN/2 + (i + .5)*s for i in range(n)]; mid_ = (n - 1)/2; ent = k == "f"
        base = [O(x, 3.0, 4.2, 8.6, "arch") for i, x in enumerate(X) if not (ent and i in (3, 4))] + ([O(0, .6, 9.4, 13.4, "arch", f=.8)] if ent else []); mez = [O(x, 17.6, 3.6, 6.4) for x in X]; mid = [O(x, z, 3.9, 6.6) for z in fl for x in X]; top = [O(x, 99.6, 4.4, 9.4, "arch") for x in X]
        wall(a, L_, M, -LN/2, LN/2, 0, 25.6, base + mez, 1.3); wall(a, c, M, -LN/2, LN/2, 25.6, H, mid + top, 1.2); blocks(a, M, ["LimeD", L_, "LimeL"], -LN/2, LN/2, 0, 15, [dict(o, pad=.7) for o in base], r, 1.7, .3, .12, (2.6, 4.2)); brickwork(a, M, [D_, "BuffL"], -LN/2, LN/2, 27, 96, mid, r, .7)
        for o in base: (door(a, M, o, "DoorK", "Brass", r, 1.3), surround(a, M, o, "LimeL", "", r)) if o["w"] > 9 else (sash(a, M, o, "DoorK", r, 1.3, (2, 2)), surround(a, M, o, "LimeL", "", r), iron(a, M, o["x"] - 1.9, o["x"] + 1.9, .3, 3.1, 2.6, .5, False))
        for o in mez: sash(a, M, o, "DoorK", r, 1.3, (2, 2)); surround(a, M, o, "LimeL", "flat", r)
        for i, o in enumerate(mid):
            j, f = i % n, i//n; sash(a, M, o, "DoorK", r, 1.2, (3, 1)); a.r(L_, (o["x"], -.2, o["z"] - .25), (5.0, .5, .5), M, "b")
            if f in (0, 6): surround(a, M, o, L_, "ped" if f == 0 and j % 2 else "hood", r)
            else: [a.r(D_ if q % 2 else "BuffL", (o["x"] - 2 + q*.67, -.08, o["z"] + 7.3), (.56, .16, 1.2), M, "b") for q in range(7)]
            if f in (2, 4) and j in (1, n - 2): a.box(L_, (o["x"], -1.6, o["z"] - .4), (6.6, 3.2, .6), .1, 1, M); [scroll(a, L_, M, o["x"] + q*2.4, o["z"] - .7, 2.0, 2.4, .6) for q in (-1, 1)]; a.r(L_, (o["x"], -3.0, o["z"] + 2.3), (6.6, .5, .36), M); [a.lathe(L_, [(.2, 0), (.13, .4), (.28, .9), (.13, 1.7), (.2, 2.2)], 7, M @ T(o["x"] - 2.9 + q*.83, -3.0, o["z"] - .1)) for q in range(8)]; [a.r(L_, (o["x"] + q*3.1, -1.6, o["z"] + 1.1), (.4, 2.8, 2.6), M) for q in (-1, 1)]
        for q in range(n - 1):                                          # diaper brickwork between the windows
            x = -LN/2 + (q + 1)*s
            for z in fl[1:6]: [a.r("BuffL" if e else D_, (x + u, -.09, z + 3.4 + v), (.62, .18, .62), M @ T(0, 0, 0), "b") for u, v, e in ((0, 0, 1), (.7, .7, 0), (-.7, .7, 0), (.7, -.7, 0), (-.7, -.7, 0), (0, 1.4, 0), (0, -1.4, 0), (1.4, 0, 0), (-1.4, 0, 0))] if q % 2 == 0 else None
        mould(a, "LimeL", M, -LN/2, LN/2, 15, scale(CYMA, .8), False); mould(a, "LimeL", M, -LN/2, LN/2, 25.4, scale(CYMA, 1.0), False); mould(a, L_, M, -LN/2, LN/2, 97, scale(CYMA, 1.0), False)
        for o in top: sash(a, M, o, "DoorK", r, 1.2, (2, 1)); surround(a, M, o, "Cotta", "", r); a.r("Terracotta", (o["x"], -.1, 98.95 + .1), (3.6, .2, .4), M, "b")
        for q in range(n + 1): x = max(-LN/2 + .7, min(LN/2 - .7, -LN/2 + q*s)); a.lathe("CottaL", [(.65, 99.2), (.5, 100), (.44, 106), (.7, 106.6), (.85, 107.8), (0, 107.8)], 10, M @ T(x, -.5, 0)); rosette(a, "Terracotta", M, x, -.1, 110.4, .9, 8)
        crown(a, M, -LN/2, LN/2, H - 5, "Cotta", "Terracotta", 2.0, round(LN/6)); [a.box(L_ if q % 2 else "LimeD", (u*(LN/2 - .7), -.2, 27 + q*2.05), (2.2 - (q % 2)*.6, .5, 1.9), .1, 1, M) for u in (-1, 1) for q in range(34)]
        if ent:                                                         # canopy to the kerb
            a.upright("DoorG", arc(4.4, 0, 180, 12, 0, 9.6), -13, -.4, 0, 1, M); a.upright("Lace", arc(4.5, 0, 180, 12, 0, 9.6), -13.3, -13.0, 0, 1, M); a.upright("DoorG", arc(4.2, 0, 180, 12, 0, 9.6), -13.5, -13.3, 0, 1, M); a.text("Lace", "1010", 2.0, .14, M @ T(0, -13.6, 11.2)); [a.tube("Brass", [M @ Vector((q*4.2, y, 0)), M @ Vector((q*4.2, y, 9.8))], .16, 7) for q in (-1, 1) for y in (-12.6, -6.6)]; a.r("Velvet", (0, -7.4, .1), (5, 14, .14), M); [lantern(a, M, q*6.2, 8, .3) for q in (-1, 1)]
            for q in (-1, 1): a.lathe("Terracotta", [(.9, .1), (1.3, 2.0), (1.45, 2.1), (0, 2.0)], 12, M @ T(q*6.6, -1.8, 0)); a.blob("IvyD", tuple(M @ Vector((q*6.6, -1.8, 3.4))), 1.4, 2, .08, 1); a.blob("Ivy", tuple(M @ Vector((q*6.6, -1.8, 5.2))), 1.0, 2, .08, 2)
    M = T(0, d/2, 0, 180); wall(a, c, M, -w/2, w/2, 0, H, [], 1); [window(a, M, x, z, 4, 6.4, L_, "IronB", r, "flat", .2) for z in fl for x in (-22, -11, 0, 11, 22)]; roof(a, w - 1, d - 1, H, c, L_, r, ("tank", "garden"))
    P_ = T(-14, 12, H); a.box(c, (0, 0, 7), (20, 18, 14), .1, 1, P_); [mould(a, L_, P_ @ T(*q), -L/2, L/2, 13.4, scale(CYMA, 1.0)) for q, L in (((0, -9, 0, 0), 20), ((10, 0, 0, 90), 18), ((0, 9, 0, 180), 20), ((-10, 0, 0, -90), 18))]
    for q, L in (((0, -9, 0, 0), 20), ((10, 0, 0, 90), 18)):
        for x in (-5.4, 0, 5.4): o = O(x, 3, 3.2, 8, "arch"); N = P_ @ T(*q); a.r("DoorK", (x, -.05, 6.4), (3.2, .1, 6.6), N); sash(a, N, o, "Verd", r, -.1, (2, 2), .6, False); surround(a, N, o, L_, "", r)
    a.loft("Verd", [(15.4, rrect(21, 19, .2, 1)), (24, rrect(9, 7, .2, 1)), (25, rrect(9.6, 7.6, .2, 1)), (25.6, rrect(1, 1, .2, 1))], P_); a.lathe("Brass", [(.4, 25.4), (.2, 27), (.5, 27.8), (.1, 28.8), (.08, 32), (0, 32.4)], 9, P_); a.finish()
def SIDES_(w, d): return {"f": (T(0, -d/2), w), "r": (T(w/2, 0, 0, 90), d), "l": (T(-w/2, 0, 0, -90), d)}
def firehouse():
    """Firehouse: red arched engine door, brass bell, hose tower with a clock, checkered brick."""
    a = Kit("NycFirehouse"); r = random.Random(45); w, d, H = 26.0, 50.0, 40; c, L_ = "Fire", "LimeL"; F = T(0, -d/2); a.r(c, (0, .8, H/2), (w, d - 1.6, H), None, "f"); g = O(2.4, 0, 13, 15.4, "arch", f=.5, pad=1); s_ = O(-8.8, .5, 4.0, 9.6, "arch"); up = [O(x, 21.2, 3.0, 7.6, "arch") for x in (-1.6, 2.4, 6.4)] + [O(-8.8, 21.2, 3.2, 7.6, "arch")]; ops = [g, s_] + up
    wall(a, c, F, -13, 13, 0, H, ops, 1.4); brickwork(a, F, ["FireD", "FireL"], -13, 13, 3, 38, [dict(o, w=o["w"] + 1.6) for o in ops], r, 1.3); blocks(a, F, ["Lime", L_], -13, 13, 0, 3, [dict(o, pad=.8) for o in ops], r, 1.5, .3); z = 0; a.r("DoorR", (2.4, 1.2, 7.7), (13, .3, 15.4), F)
    for i in range(4):
        x = 2.4 + (i - 1.5)*3.25; a.r("FireL", (x, .95, 3), (2.7, .14, 4.6), F, "b"); a.r("DoorR", (x, .85, 3), (2.0, .1, 3.8), F, "b"); a.r("Lantern", (x, .92, 8.8), (2.5, .12, 5.4), F, "b"); [a.r("DoorR", (x, .84, 6.2 + k*1.75), (2.6, .12, .2), F) for k in range(4)]; a.r("DoorR", (x, .84, 8.8), (.18, .12, 5.4), F)
    a.r("Brass", (2.4, .8, 5.5), (12.6, .16, .4), F); a.text("Brass", "7", 3.4, .3, F @ T(2.4, .6, 13)); surround(a, F, dict(g, x=2.4), L_, "", r); door(a, F, s_, "DoorR", "DoorR", r, 1.4, False); surround(a, F, s_, L_, "", r); [sash(a, F, o, "LimeL", r, 1.4) or surround(a, F, o, L_, "", r) for o in up]; mould(a, L_, F, -13, 13, 17.0, scale(BAND, 1.3)); a.r("DoorR", (2.4, -.1, 19.0), (15, .3, 1.9), F); a.text("Brass", "ENGINE CO. 7", 1.5, .2, F @ T(2.4, -.3, 19.0)); [lantern(a, F, x, 9, .1) for x in (-5.4, 10.4)]; a.lathe("DoorR", [(0, 0), (.9, .4), (1.1, 1.0), (.8, 1.7), (0, 2.0)], 12, F @ T(-12, -1.6, 9)) if False else None
    crown(a, F, -13, 13, 34.6, L_, "FireD", 1.1, 6); a.lathe("Brass", [(1.3, 0), (1.15, .3), (.8, 1.1), (.5, 1.7), (0, 1.9)], 14, F @ T(2.4, -2.0, 30.6)); a.r("IronB", (2.4, -1.0, 32.8), (.3, 2.4, .3), F)
    [a.r("Lace" if (i + j) % 2 else "DoorK", (-12.4 + i*.8, -.1, 32.2 + j*.8), (.8, .2, .8), F, "b") for i in range(32) for j in range(2)]
    Tw = T(-8.2, -d/2 + 5, 0); a.r(c, (0, 0, 50), (9.6, 9.6, 26), Tw)
    for q in range(4):
        M = Tw @ T(rz=90*q) @ T(0, -4.8, 0); brickwork(a, M, ["FireD", "FireL"], -4.8, 4.8, 41, 62, [], r, 1.2); [a.box(L_, (s*4.5, -.1, 42 + k*1.7), (1.3 - (k % 2)*.4, .4, 1.5), .08, 1, M) for s in (-1, 1) for k in range(12)]; a.lathe(L_, [(2.6, 0), (2.6, .3), (2.2, .4)], 24, M @ T(0, 0, 56, rx=90)); a.lathe("Lantern", [(2.2, .4), (0, .46)], 24, M @ T(0, 0, 56, rx=90)); [a.r("DoorK", (0, -.5, 1.7), (.18, .06, .5), M @ T(0, 0, 56, ry=k*30)) for k in range(12)]; a.r("DoorK", (0, -.54, .6), (.24, .06, 1.3), M @ T(0, 0, 56, ry=60)); a.r("DoorK", (0, -.54, .8), (.18, .06, 1.8), M @ T(0, 0, 56, ry=-30))
        o = O(0, 45, 3.0, 6.4, "arch"); a.r("DoorK", (0, -.04, 47.6), (3, .1, 5.2), M); [a.r("FireL", (0, -.12, 45.4 + k*.62), (2.9, .16, .2), M) for k in range(8)]; surround(a, M, o, L_, "", r); mould(a, L_, M, -4.8, 4.8, 61.6, scale(CYMA, .9))
    a.loft("SlateR", [(63.4, rrect(12.4, 12.4, .1, 1)), (72, rrect(.4, .4, .05, 1))], Tw); a.lathe("Brass", [(.5, 71.4), (.2, 72.6), (.5, 73.4), (.1, 74.4), (.08, 78), (0, 78.4)], 9, Tw); back(a, w, d, H, c, L_, r); roof(a, w, d, H, c, L_, r, ("sky",)); a.finish()
def tenement():
    """Five-storey tenement over a bodega: fire escape, laundry lines, painted cornice with a rising sun."""
    a = Kit("NycTenement"); r = random.Random(46); w, d, H = 30.0, 48.0, 66; c, L_ = "RedBL" if False else "BrickClay", "Lime"; F = T(0, -d/2); a.r(c, (0, .8, H/2), (w, d - 1.6, H), None, "f"); X = (-11, -3.8, 3.8, 11); sh = [O(-7.4, 2.4, 11.4, 8.2), O(8.6, 2.4, 9.0, 8.2)]; dr = O(1.2, .4, 4.0, 10.2); ups = [O(x, z, 3.6, 6.8, "arch" if f in (0, 4) else "rect", f=.5) for f, z in enumerate((17.6, 27.4, 37.2, 47.0, 56.2)[:5]) for x in X]; [o.update(h=5.6) for o in ups if o["z"] > 55]
    wall(a, c, F, -15, 15, 0, H, sh + [dr] + ups, 1.3); brickwork(a, F, [c + "D", c + "L"], -15, 15, 16, H - 4, ups, r, 1.4); [shopglass(a, F, o, "DoorY", r, ("Tomato", "Lemon", "Veg", "Orange", "Milk"), .9) for o in sh]; door(a, F, dr, "DoorB", "DoorB", r, 1.3, False); a.r("DoorY", (0, -.2, 1.2), (30, .5, 2.3), F, "b"); a.r("DoorR", (0, -.4, 13.2), (30, .9, 3.6), F); a.r("DoorY", (0, -.5, 15.2), (30.6, 1.3, .4), F); a.text("DoorY", "DELI  GROCERY", 2.1, .3, F @ T(0, -1.0, 13.3)); awning(a, F, -7.4, 12.4, 11.4, 4.4, 2.0, "DoorY", "DoorR", 1.4); awning(a, F, 8.6, 10, 11.4, 4.4, 2.0, "DoorY", "DoorR", 1.4)
    for k, (x, cs) in enumerate(((-11.6, ("Orange", "Tomato")), (-7.6, ("Veg", "Lemon")), (-3.6, ("Grape", "Tomato")), (8.8, ("Lemon", "Orange")))):
        import shops; a.r("Plank", (x, -2.0, 1), (3.4, 2.6, 1.8), F); [shops.crate(a, x, -d/2 - 2.6 + j*1.5, 1.9 + j*.6, cs[j], r, 3.2) for j in range(2)]
    for i, o in enumerate(ups): sash(a, F, o, "LimeL" if False else "DoorK", r, 1.3, (2, 1)); surround(a, F, o, L_, ("", "flat", "seg", "hood", "")[i//4], r)
    shops.escape(a, F, 0, 5, 19.2, 9.8, 13); [mould(a, L_, F, -15, 15, z, scale(BAND, .8)) for z in (16.0, 54.6)]; crown(a, F, -15, 15, 61.6, "Verd", "VerdD", 1.4, 6); a.upright("Verd", [(-6, 67), (6, 67), (6, 68.4), (4.4, 69), (3, 71.6), (0, 72.8), (-3, 71.6), (-4.4, 69), (-6, 68.4)], -d/2 - 1.4, -d/2 - .4, .1); [a.r("VerdL", (0, 0, 2.2), (.4, .2, 2.4), F @ T(0, -1.5, 67.6, ry=q)) for q in range(-75, 76, 25)]
    M = T(0, d/2, 0, 180); 
    for z in (30, 40, 50):                                              # laundry out the side
        N = T(-w/2, 0, 0, -90); a.tube("Lace", [N @ Vector((-14, -.4, z)), N @ Vector((14, -.4, z - .6))], .05, 4); [a.r(r.choice(["Lace", "Blush", "DrapeB", "Drape", "Velvet", "Aqua"]), (-12 + k*2.3, -.45, z - 1.5), (1.7, .08, r.uniform(1.6, 2.8)), N) for k in range(11)]
    [window(a, T(s*w/2, 0, 0, 90*s), y, z, 3.2, 6, L_, "IronB", r, "flat", .5) for s in (-1, 1) for z in (18, 28, 38, 48) for y in (-12, 4, 16)]; back(a, w, d, H, c, L_, r); roof(a, w, d, H, c, L_, r, ("tank", "pigeon", "chimney")); a.finish()
BIG = ["NycFlatiron", "NycCastIron", "NycTheatre", "NycPrewar", "NycFirehouse", "NycTenement"]
def build(): flatiron(); castiron(); theatre(); prewar(); firehouse(); tenement()
