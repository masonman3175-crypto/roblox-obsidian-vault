# New York street architecture: real recessed openings, moulded cornices, carved surrounds, stoops and ironwork.
from base import *
PAL.update({k: (v, P, 0, 0) for k, v in {
    "Choc": "7E4F3A", "ChocD": "653D2D", "ChocL": "976349", "Umber": "9A5B42", "UmberD": "7D4733", "UmberL": "B37357", "Sand": "C79A6B", "SandD": "A87D52", "SandL": "DDB68A",
    "RedB": "A8442F", "RedBD": "883524", "RedBL": "C05A41", "Lime": "E9DCC0", "LimeD": "CDBD9C", "LimeL": "F6EDD9", "Rock": "8C6A55", "RockD": "6F5243", "RockL": "A88770",
    "Verd": "6FA892", "VerdD": "528873", "VerdL": "92C4AE", "SlateR": "5A6478", "SlateRD": "475064", "SlateRL": "717C91", "DoorG": "1F5A47", "DoorR": "A62B2B", "DoorB": "23456F", "DoorY": "E0A52E", "DoorK": "2A2A31", "DoorP": "5B3F74",
    "IronB": "20242C", "CastW": "EFE7D6", "CastWD": "CFC4AE", "CastB": "7FA3B5", "CastBD": "5E8397", "Ivy": "4C8A45", "IvyD": "356B36", "IvyL": "6FAE55", "Lace": "F7F0E2", "Velvet": "B8473F", "Drape": "D9A24A", "DrapeB": "6C8FB3", "Pump": "EE8A2A",
}.items()})
PAL.update({"StainR": ("E2574C", "Neon", .05, 0), "StainB": ("4FA3D9", "Neon", .05, 0), "StainG": ("6CC48A", "Neon", .05, 0), "StainY": ("FFCB57", "Neon", .05, 0), "Lantern": ("FFD890", "Neon", 0, 0)})
ALONG = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
def O(x, z, w, h, k="rect", **o): return dict(x=x, z=z, w=w, h=h, k=k, **o)
def arcpts(o, g=0, n=10):
    r = o["w"]/2; f = o.get("f", 1.0); zc = o["z"] + o["h"] - r*f; return [(o["x"] + (r + g)*math.cos(math.pi*i/n), zc + (r*f + g)*math.sin(math.pi*i/n)) for i in range(n + 1)]
def wall(a, col, M, x0, x1, z0, z1, ops, dep=1.0, rev=None):
    """Front wall with true holes: quads round the openings, reveals going in, arched heads filled."""
    X = sorted({x0, x1} | {q for o in ops for q in (o["x"] - o["w"]/2, o["x"] + o["w"]/2) if x0 < q < x1}); rev = rev or col
    for u, v in zip(X, X[1:]):
        c = (u + v)/2; cuts = sorted((o["z"], o["z"] + o["h"]) for o in ops if abs(o["x"] - c) < o["w"]/2); z = z0
        for s, t in cuts + [(z1, z1)]:
            if s > z + 1e-4: a.poly(col, [(u, 0, z), (v, 0, z), (v, 0, s), (u, 0, s)], M)
            z = max(z, t)
    for o in ops:
        l, r, b, t = o["x"] - o["w"]/2, o["x"] + o["w"]/2, o["z"], o["z"] + o["h"]; A = arcpts(o) if o["k"] == "arch" else [(r, t), (l, t)]; loop = [(l, b), (r, b)] + A
        for p, q in zip(loop, loop[1:] + loop[:1]): a.poly(rev, [(p[0], 0, p[1]), (p[0], dep, p[1]), (q[0], dep, q[1]), (q[0], 0, q[1])], M)
        if o["k"] == "arch":
            for p, q in zip(A, A[1:]): a.poly(col, [(p[0], 0, p[1]), (q[0], 0, q[1]), (q[0], 0, t), (p[0], 0, t)][::-1], M)
def sash(a, M, o, fr, rnd, dep=1.0, grid=(2, 1), lit=.3, dress=True):
    """Window joinery set back in the opening, with something different behind every pane."""
    x, z, w, h = o["x"], o["z"], o["w"], o["h"]; l, r, t = x - w/2, x + w/2, z + h; arch = o["k"] == "arch"; A = arcpts(o); y = dep - .02; c = pane(rnd, lit)
    outline = [(l, z), (r, z)] + (A if arch else [(r, t), (l, t)]); a.poly(c, [(p, y, q) for p, q in outline], M); top = t - (w/2*o.get("f", 1.0) if arch else 0)
    if dress:
        k = rnd.random(); yy = y - .05
        if k < .5:                                                      # drapes pulled back
            d = rnd.choice(["Lace", "Lace", "Velvet", "Drape", "DrapeB"])
            for s in (-1, 1): e = x + s*w/2; a.poly(d, [(q, yy, v) for q, v in ([(e, z), (e - s*w*.16, z), (e - s*w*.12, z + h*.32), (e - s*w*.34, top), (e, top)][::s])], M)
        elif k < .72: a.poly(rnd.choice(["Blind", "Lace"]), [(l, yy, top - h*rnd.uniform(.2, .55)), (r, yy, top - h*.4 if False else top - h*.35), (r, yy, top), (l, yy, top)], M) if False else a.r("Blind", (x, yy, top - h*.18), (w, .04, h*.36), M, "b")
        if rnd.random() < .3: q = x + rnd.uniform(-.25, .25)*w; a.r("Clay" if "Clay" in PAL else "Terracotta", (q, yy - .15, z + .45), (.6, .4, .6), M); a.blob(rnd.choice(["Ivy", "IvyL"]), tuple(M @ Vector((q, yy - .2, z + 1.15))), .5, 1, .2, rnd.randrange(9))
    f = .24; D = lambda cx, cz, sx, sz, d=.3, e=0: a.r(fr, (cx, y - .1 - d/2 - e, cz), (sx, d, sz), M, "b")
    for s in (-1, 1): D(x + s*(w/2 - f/2), (z + top)/2, f, top - z)
    D(x, z + f/2, w, f); mid = z + (top - z)*.5; D(x, mid, w, .28, .4)
    if arch:
        for p, q in zip(arcpts(o, -.02), arcpts(o, -.02)[1:]): 
            i = lambda v: (x + (v[0] - x)*(1 - .48/w), top + (v[1] - top)*(1 - .48/w)); P_, Q = i(p), i(q); a.poly(fr, [(p[0], y - .3, p[1]), (q[0], y - .3, q[1]), (Q[0], y - .3, Q[1]), (P_[0], y - .3, P_[1])][::-1], M)
        D(x, top, w, .24, .34); n = o.get("spokes", 3)
        for i in range(1, n + 1): q = math.pi*i/(n + 1); R = w/2*.92; L = R*.9; a.r(fr, (0, y - .24, L/2 + .1), (.12, .16, L), M @ T(x, 0, top, ry=90 - math.degrees(q)), "b")
    else: D(x, t - f/2, w, f)
    cu, cl = grid
    for k in range(1, cu): D(l + w*k/cu, (mid + top)/2, .13, top - mid, .2, .06)
    for k in range(1, cl): D(l + w*k/cl, (mid + z)/2, .13, mid - z, .2)
    if o.get("diamond"):
        for k in range(-1, 3):
            for s in (-1, 1): u = l + w*(k + .5)/2; pts = [(u, mid), (u + s*w*.5, top)]; pts = [(max(l, min(r, p)), q) for p, q in pts]; a.tube(fr, [M @ Vector((p, y - .22, q)) for p, q in pts], .055, 4)
def mould(a, col, M, x0, x1, z, prof, ret=True):
    """Running moulding: prof = [(out, up)] bottom to top; ends return to the wall."""
    n = len(prof)
    for (o0, u0), (o1, u1) in zip(prof, prof[1:]):
        e0, e1 = (o0, o1) if ret else (0, 0); a.poly(col, [(x0 - e0, -o0, z + u0), (x1 + e0, -o0, z + u0), (x1 + e1, -o1, z + u1), (x0 - e1, -o1, z + u1)], M)
        if ret: a.poly(col, [(x1 + e0, -o0, z + u0), (x1 + e0, 0, z + u0), (x1 + e1, 0, z + u1), (x1 + e1, -o1, z + u1)], M); a.poly(col, [(x0 - e0, 0, z + u0), (x0 - e0, -o0, z + u0), (x0 - e1, -o1, z + u1), (x0 - e1, 0, z + u1)], M)
    a.poly(col, [(x0, 0, z + prof[-1][1]), (x0 - (prof[-1][0] if ret else 0), -prof[-1][0], z + prof[-1][1]), (x1 + (prof[-1][0] if ret else 0), -prof[-1][0], z + prof[-1][1]), (x1, 0, z + prof[-1][1])], M); a.poly(col, [(x0, 0, z + prof[0][1]), (x1, 0, z + prof[0][1]), (x1 + (prof[0][0] if ret else 0), -prof[0][0], z + prof[0][1]), (x0 - (prof[0][0] if ret else 0), -prof[0][0], z + prof[0][1])], M)
CYMA = [(0, 0), (.25, 0), (.25, .3), (.4, .42), (.8, .62), (1.15, .95), (1.3, 1.3), (1.3, 1.6), (1.55, 1.6), (1.55, 1.95), (0, 2.1)]
SILL = [(0, 0), (.45, .08), (.62, .3), (.62, .55), (0, .68)]; BAND = [(0, 0), (.2, 0), (.34, .2), (.34, .5), (.2, .68), (0, .68)]; HOOD = [(0, 0), (.3, 0), (.36, .3), (.7, .55), (.95, .8), (.95, 1.05), (0, 1.3)]
def scale(p, k): return [(o*k, u*k) for o, u in p]
def scroll(a, col, M, x, z, h, d, w):
    """S-curved console, top at z."""
    pts = [(0, z - h), (-.1*d - .08, z - h), (-.34*d, z - h*.86), (-.4*d, z - h*.66), (-.36*d, z - h*.5), (-.52*d, z - h*.36), (-.86*d, z - h*.26), (-d, z - h*.12), (-d, z), (0, z)]
    a.prism(col, pts, x - w/2, x + w/2, .05, 1, M @ ALONG); a.lathe(col, [(h*.13, 0), (h*.13, w + .16), (0, w + .2)], 9, M @ T(x - w/2 - .08, -d*.82, z - h*.14, ry=90))
def rosette(a, col, M, x, y, z, r, n=8):
    for i in range(n): q = 2*math.pi*i/n; a.r(col, (0, -.12, r*.6), (r*.42, .16, r*.7), M @ T(x, y, z, ry=math.degrees(q)), "b")
    a.lathe(col, [(r*.3, 0), (r*.24, .24), (0, .32)], 9, M @ T(x, y, z, rx=90))
def swag(a, col, M, x0, x1, z, drop, y=.0, r=.17):
    pts = [(x0 + (x1 - x0)*t, -y - .18, z - drop*4*t*(1 - t)) for t in [i/8 for i in range(9)]]; a.tube(col, [M @ Vector(p) for p in pts], [r*(.7 + 1.1*4*t*(1 - t)) for t in [i/8 for i in range(9)]], 6)
    for x in (x0, x1): a.blob(col, tuple(M @ Vector((x, -y - .2, z))), r*1.7, 1, 0)
def iron(a, M, x0, x1, y, z, h=3.0, step=.55, spear=True, col="IronB"):
    n = max(2, round((x1 - x0)/step)); a.r(col, ((x0 + x1)/2, y, z + .35), (x1 - x0, .1, .12), M); a.r(col, ((x0 + x1)/2, y, z + h - .35), (x1 - x0, .14, .12), M)
    for i in range(n + 1):
        x = x0 + (x1 - x0)*i/n; big = i % 6 == 0; a.r(col, (x, y, z + h/2), (.2 if big else .09, .2 if big else .09, h), M)
        if spear: a.hexa(col, [(x - .13, y - .06, z + h), (x + .13, y - .06, z + h), (x + .13, y + .06, z + h), (x - .13, y + .06, z + h), (x - .01, y, z + h + .42), (x + .01, y, z + h + .42), (x + .01, y, z + h + .42), (x - .01, y, z + h + .42)], M, "dt")
        if big: a.lathe(col, [(.17, 0), (.24, .18), (.1, .4), (0, .5)], 7, M @ T(x, y, z + h))
def stoop(a, M, x, w, zt, run, col, cap, pots, rnd, curved=True, cans=True):
    """Straight flight up to the parlour door: moulded treads, cheek walls, ironwork, newels, a flower pot or two."""
    n = max(5, round(zt/.72)); t = run/n; r = zt/n
    for i in range(n): a.r(col, (x, -run + (i + .5)*t + .001*i, (i + 1)*r/2), (w, t, (i + 1)*r), M, "b"); a.r(cap, (x, -run + (i + .42)*t, (i + 1)*r + .06), (w + .02, t + .2, .16), M)
    a.r(col, (x, .6, zt/2), (w, 1.3, zt), M); a.r(cap, (x, .4, zt + .08), (w, 1.8, .16), M)
    for s in (-1, 1):
        q = x + s*(w/2 + .45); pts = [(-run - .5, 0), (0, 0), (0, zt + .9), (-.8, zt + .9), (-run + .2, 1.7), (-run - .5, 1.7)]; a.prism(col, pts, q - .45, q + .45, .06, 1, M @ ALONG)
        pts = [(-.8, zt + .9), (-.8, zt + 1.15), (-run + .1, 1.95), (-run - .6, 1.95), (-run - .6, 1.68), (-run + .2, 1.68)]; a.prism(cap, pts[::-1], q - .58, q + .58, .05, 1, M @ ALONG); a.r(cap, (q, -.4, zt + 1.02), (1.16, .9, .26), M)
        a.box(col, (q, -run - .4, 1.5), (1.5, 1.5, 3.0), .12, 1, M); a.box(cap, (q, -run - .4, 3.12), (1.9, 1.9, .34), .1, 1, M); 
        if curved: a.lathe(cap, [(.5, 3.3), (.62, 3.5), (.75, 3.95), (.62, 4.4), (.25, 4.6), (.16, 4.8), (0, 4.95)], 12, M @ T(q, -run - .4, 0))
        else: a.lathe("Terracotta", [(.45, 3.3), (.7, 4.2), (.8, 4.3), (0, 4.2)], 10, M @ T(q, -run - .4, 0)); [a.blob(rnd.choice(pots), tuple(M @ Vector((q + rnd.uniform(-.4, .4), -run - .4 + rnd.uniform(-.4, .4), 4.7 + rnd.uniform(0, .5)))), .42, 1, .2, k) for k in range(5)]
        for i in range(n): y = -run + (i + .5)*t; z = 1.95 + (zt - 1.05)*(i + .5)/n + .1; a.tube("IronB", [M @ Vector((q, y, z - .1)), M @ Vector((q, y, z + 2.2))], .06, 4); (i % 2 == 0) and a.tube("IronB", [M @ Vector((q, y + .3*math.cos(k), z + 1.1 + .34*math.sin(k))) for k in [j*math.pi/4 for j in range(8)]], .045, 4, closed=True)
        a.tube("IronB", [M @ Vector(p) for p in ((q, -run - .1, 4.0), (q, -run + .5, 4.35), (q, -.6, zt + 3.35), (q, .1, zt + 3.4))], .13, 6)
def areaway(a, M, x0, x1, dep, rnd, cap, plants=True):
    """Sunken front yard behind an iron fence: paving, bins, shrubs, basement window light."""
    a.r(cap, ((x0 + x1)/2, -dep, .25), (x1 - x0, .7, .5), M); iron(a, M, x0 + .2, x1 - .2, -dep, .5, 2.6); a.r("ConcD", ((x0 + x1)/2, -dep/2, .06), (x1 - x0, dep, .12), M); L = x1 - x0; k = 0; x = x0 + 1.4
    while x < x1 - 1:
        q = rnd.random()
        if q < .3: a.lathe("Steel", [(.72, .1), (.85, 2.2), (.95, 2.25), (.9, 2.4), (.3, 2.75), (0, 2.8)], 12, M @ T(x, -1.6, 0)); [a.lathe("SteelD", [(.84, z), (.84, z + .12)], 12, M @ T(x, -1.6, 0)) for z in (.7, 1.4)]
        elif plants: s = rnd.uniform(1.0, 1.5); a.box("Terracotta", (x, -1.8, .7), (1.9, 1.5, 1.2), .1, 1, M); [a.blob(rnd.choice(["Ivy", "IvyL", "IvyD"]), tuple(M @ Vector((x + u, -1.8 + v, 1.7 + g))), s*.62, 1, .22, k) for u, v, g in ((-.4, 0, 0), (.45, .1, .1), (0, -.1, .65))]; [a.blob(rnd.choice(["Blossom", "Lemon", "Tomato", "Lace"]), tuple(M @ Vector((x + rnd.uniform(-.8, .8), -2.4, 1.8 + rnd.uniform(-.2, .7)))), .2, 1, 0) for _ in range(4)]
        x += rnd.uniform(1.9, 2.8); k += 1
def door(a, M, o, col, tr, rnd, dep=1.6, double=True, stain=True, brass="Brass"):
    """Panelled doors under a transom, set deep in the opening."""
    x, z, w, h = o["x"], o["z"], o["w"], o["h"]; arch = o["k"] == "arch"; top = z + h - (w/2*o.get("f", 1.0) if arch else 1.9); y = dep - .05; dh = top - z
    a.r(col, (x, y, z + dh/2), (w, .3, dh), M, "b"); n = 2 if double else 1; lw = w/n
    for i in range(n):
        c = x + (i - (n - 1)/2)*lw; a.r(tr, (c, y - .2, z + dh*.68), (lw - .75, .1, dh*.42), M, "b"); a.r("Lantern", (c, y - .26, z + dh*.68), (lw - 1.05, .06, dh*.42 - .3), M, "b"); a.r(tr, (c, y - .3, z + dh*.68), (.1, .06, dh*.42), M, "b")
        for q, s in ((.31, .2), (.11, .13)): a.r(tr, (c, y - .2, z + dh*q), (lw - .75, .1, dh*s), M, "b"); a.r(col, (c, y - .27, z + dh*q), (lw - 1.05, .08, dh*s - .28), M, "b")
        a.lathe(brass, [(.1, 0), (.1, .16), (.17, .24), (.17, .36), (0, .42)], 9, M @ T(c + (lw/2 - .28)*(-1 if i == 1 else 1), y - .18, z + dh*.43, rx=90)); a.r(brass, (c, y - .18, z + .3), (lw - .4, .08, .5), M, "b")
    if double: a.r("IronB", (x, y - .18, z + dh/2), (.07, .06, dh), M, "b")
    a.r(tr, (x, y - .25, top), (w, .4, .3), M); G = ["StainR", "StainB", "StainG", "StainY"]
    if arch:
        A = arcpts(o, 0, 8); n = 8
        for i, (p, q) in enumerate(zip(A, A[1:])):
            for k0, k1, c in ((.0, .42, "Lantern"), (.42, .96, G[i % 4] if stain else "Lantern")): f = lambda v, k: (x + (v[0] - x)*k, y - .1, top + (v[1] - top)*k); a.poly(c, [f(p, k0), f(p, k1), f(q, k1), f(q, k0)][::-1] if k0 else [f(p, k1), f(q, k1), (x, y - .1, top)][::-1], M)
            a.tube("IronB", [M @ Vector((x, y - .16, top)), M @ Vector((p[0], y - .16, p[1]))], .06, 4)
        a.tube("IronB", [M @ Vector((x + (p[0] - x)*.42, y - .16, top + (p[1] - top)*.42)) for p in A], .06, 4)
    else:
        a.r("Lantern", (x, y, top + .9), (w, .1, 1.5), M, "b")
        for i in range(5): stain and a.r(G[i % 4], (x - w/2 + (i + .5)*w/5, y - .08, top + .9), (w/5 - .16, .06, 1.2), M, "b")
def lantern(a, M, x, z, y=0):
    a.tube("IronB", [M @ Vector(p) for p in ((x, -y, z + 1.2), (x, -y - .5, z + 1.55), (x, -y - 1.0, z + 1.3))], .07, 5); a.hexa("Lantern", [(x + s*.24, -y - 1 + t*.24, z) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(x + s*.38, -y - 1 + t*.38, z + .9) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))], M); a.lathe("IronB", [(.55, .9), (.3, 1.2), (.08, 1.45), (0, 1.5)], 4, M @ T(x, -y - 1, z, 45)); a.r("IronB", (x, -y - 1, z - .06), (.56, .56, .12), M)
    for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1)): a.tube("IronB", [M @ Vector((x + s*.25, -y - 1 + t*.25, z)), M @ Vector((x + s*.39, -y - 1 + t*.39, z + .9))], .035, 4)
def ivy(a, M, x, z0, z1, w, rnd, n=170):
    """Climbing ivy: stems plus overlapping leaf cards that thin out toward the top."""
    for k in range(4): q = x + (k - 1.5)*w*.18; pts = [(q + math.sin(i*1.1 + k)*w*.1, -.08, z0 + (z1 - z0)*i/7*(1 - .12*k)) for i in range(8)]; a.tube("TrunkD", [M @ Vector(p) for p in pts], .07, 4)
    for _ in range(n):
        t = rnd.random()**1.35; z = z0 + (z1 - z0)*t; u = x + rnd.gauss(0, 1)*w*.3*(1.15 - t); N = Vector((rnd.uniform(-.5, .5), -1, rnd.uniform(-.1, .6))); a.leaf(rnd.choice(["Ivy", "Ivy", "IvyD", "IvyL"]), M @ T(u, -.14 - rnd.uniform(0, .3), z) @ aim(N, rnd.uniform(0, 6.3)), rnd.uniform(.7, 1.15), rnd.uniform(.6, .9))
def blocks(a, M, cols, x0, x1, z0, z1, ops, rnd, ch=1.25, d=.22, bev=.07, bw=(2.2, 3.6)):
    """Dressed stone courses: separate bevelled blocks that stop at the openings."""
    n = max(1, round((z1 - z0)/ch)); ch = (z1 - z0)/n
    for j in range(n):
        z = z0 + (j + .5)*ch; x = x0; first = True
        while x < x1 - .05:
            L = rnd.uniform(*bw)*(.5 if first and j % 2 else 1); first = False; u, v = x, min(x1, x + L); v = x1 if x1 - v < .9 else v; x = v; segs = [(u, v)]
            for o in ops:
                if o["z"] - .1 < z + ch/2 and o["z"] + o["h"] + .1 > z - ch/2:
                    hw = o["w"]/2 + o.get("pad", .1); l, r = o["x"] - hw, o["x"] + hw; segs = [q for p in segs for q in ((p[0], min(p[1], l)), (max(p[0], r), p[1])) if q[1] - q[0] > .3]
            for p, q in segs: a.box(rnd.choices(cols, (5, 3, 2)[:len(cols)])[0], ((p + q)/2, -d/2, z), (q - p - .1, d, ch - .1), bev, 1, M)
def brickwork(a, M, cols, x0, x1, z0, z1, ops, rnd, dens=.5):
    """Raised running-bond patches between the openings."""
    for _ in range(int((x1 - x0)*(z1 - z0)*dens/9)):
        cx, cz = rnd.uniform(x0, x1), rnd.uniform(z0, z1); c = rnd.choice(cols)
        for r in range(rnd.randint(2, 4)):
            for k in range(rnd.randint(1, 4)):
                x = cx + k*.98 + (r % 2)*.49; z = cz + r*.44
                if x0 + .5 < x < x1 - .5 and z < z1 - .3 and not any(abs(x - o["x"]) < o["w"]/2 + .9 and o["z"] - .8 < z < o["z"] + o["h"] + 1.1 for o in ops): a.r(c, (x, -.04, z), (.9, .08, .36), M, "b")
def crown(a, M, x0, x1, z, col, dk, k=1.0, n=None, panels=True):
    """Pressed-metal cornice: frieze panels, scrolled brackets, dentils and a deep cyma."""
    L = x1 - x0; n = n or max(3, round(L/4.4)); mould(a, col, M, x0, x1, z, scale(BAND, .9)); a.r(dk, ((x0 + x1)/2, -.1, z + 1.8*k), (L, .3, 2.4*k), M, "b"); mould(a, col, M, x0, x1, z + 3.0*k, scale(CYMA, 1.15*k)); m = int(L/.62)
    for i in range(m): a.r(col, (x0 + (i + .5)*L/m, -.45*k, z + 2.75*k), (.34, .5*k, .36), M, "b")
    for i in range(n + 1):
        x = x0 + .5 + (L - 1)*i/n; scroll(a, col, M, x, z + 3.05*k, 2.6*k, 1.25*k, .62)
        if panels and i < n: c = x + (L - 1)/n/2; w = (L - 1)/n - 1.4; a.r(col, (c, -.3, z + 1.75*k), (w, .16, 1.4*k), M, "b"); a.r(dk, (c, -.4, z + 1.75*k), (w - .4, .06, 1.0*k), M, "b"); rosette(a, col, M, c, -.42, z + 1.75*k, .42*k, 6)
def surround(a, M, o, col, style, rnd):
    """Carved stone around an opening. Every style is a different piece of carving."""
    x, z, w, h = o["x"], o["z"], o["w"], o["h"]; t = z + h; mould(a, col, M, x - w/2 - .55, x + w/2 + .55, z - .68, SILL)
    for s in (-1, 1): a.box(col, (x + s*(w/2 + .55), -.22, z - 1.0), (.55, .44, .7), .08, 1, M)
    if o["k"] == "arch":
        I, E = arcpts(o, .05, 11), arcpts(o, .85, 11)
        for i, (p, q, r, s) in enumerate(zip(I, I[1:], E, E[1:])):
            d = .5 if i == 5 else .3; k = .5 if i == 5 else 0; r, s = [(x + (v[0] - x)*(1 + k*.12), v[1] + k) for v in (r, s)]; g = .04
            a.hexa(col, [(p[0], -d, p[1]), (q[0], -d, q[1]), (q[0], 0, q[1]), (p[0], 0, p[1]), (r[0] - g, -d, r[1]), (s[0] + g, -d, s[1]), (s[0], 0, s[1]), (r[0], 0, r[1])][::1], M, "") if False else (a.poly(col, [(p[0], -d, p[1]), (r[0], -d, r[1]), (s[0], -d, s[1]), (q[0], -d, q[1])][::-1][::-1], M), a.poly(col, [(r[0], -d, r[1]), (r[0], 0, r[1]), (s[0], 0, s[1]), (s[0], -d, s[1])], M), a.poly(col, [(p[0], 0, p[1]), (p[0], -d, p[1]), (q[0], -d, q[1]), (q[0], 0, q[1])], M))
        sp = t - w/2*o.get("f", 1.0)
        for s in (-1, 1): a.r(col, (x + s*(w/2 + .45), -.15, (z + sp)/2), (.8, .3, sp - z), M, "b"); a.box(col, (x + s*(w/2 + .45), -.28, sp - .1), (1.05, .56, .5), .1, 1, M)
        return
    for s in (-1, 1): a.r(col, (x + s*(w/2 + .32), -.16, z + h/2), (.64, .32, h), M, "b"); a.r(col, (x + s*(w/2 + .32), -.22, z + h*.5), (.26, .44, h*.8), M, "b")
    if style == "hood": a.r(col, (x, -.18, t + .5), (w + 1.5, .36, 1.0), M, "b"); mould(a, col, M, x - w/2 - .7, x + w/2 + .7, t + 1.0, HOOD); [scroll(a, col, M, x + s*(w/2 + .42), t + 1.05, 1.7, .72, .5) for s in (-1, 1)]; rosette(a, col, M, x, -.36, t + .5, .42, 6)
    elif style == "ped":
        a.r(col, (x, -.18, t + .35), (w + 1.5, .36, .7), M, "b"); mould(a, col, M, x - w/2 - .6, x + w/2 + .6, t + .7, scale(HOOD, .55)); b = t + 1.35; hw = w/2 + 1.1; pk = b + w*.36
        a.poly(col, [(x - hw, -.5, b), (x + hw, -.5, b), (x, -.5, pk)], M); [a.hexa(col, [(x + s*hw, -.95, b), (x + s*hw, 0, b), (x, 0, pk), (x, -.95, pk), (x + s*hw, -.95, b + .42), (x + s*hw, 0, b + .42), (x, 0, pk + .46), (x, -.95, pk + .46)][::1], M) for s in (-1, 1)]; a.lathe(col, [(.4, 0), (.4, .16), (.2, .3), (0, .34)], 10, M @ T(x, -.5, b + (pk - b)*.38, rx=90))
    elif style == "seg":
        n = 8; hw = w/2 + 1.0; b = t + .9; f = lambda i, g: (x + (hw + g)*math.cos(math.pi*i/n), b + (w*.32 + g)*math.sin(math.pi*i/n)); a.r(col, (x, -.18, t + .45), (w + 1.5, .36, .9), M, "b"); mould(a, col, M, x - w/2 - .6, x + w/2 + .6, t + .7, scale(HOOD, .4)); a.poly(col, [(p, -.45, q) for p, q in [f(i, 0) for i in range(n + 1)]], M)
        for i in range(n): p, q, r, s = f(i, 0), f(i + 1, 0), f(i, .42), f(i + 1, .42); a.poly(col, [(p[0], -.9, p[1]), (r[0], -.9, r[1]), (s[0], -.9, s[1]), (q[0], -.9, q[1])], M); a.poly(col, [(r[0], -.9, r[1]), (r[0], 0, r[1]), (s[0], 0, s[1]), (s[0], -.9, s[1])], M); a.poly(col, [(q[0], -.9, q[1]), (q[0], -.4, q[1]), (p[0], -.4, p[1]), (p[0], -.9, p[1])], M)
        [a.leaf(col, M @ T(x, -.5, b + .1) @ Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Rotation(math.radians(q), 4, 'Z'), w*.3, .5) for q in range(20, 161, 28)]
    elif style == "flat": 
        n = 7
        for i in range(n): u0, u1 = -w/2 - .3 + (w + .6)*i/n, -w/2 - .3 + (w + .6)*(i + 1)/n; k = 1.35; d = .55 if i == 3 else .32; e = .35 if i == 3 else 0; a.hexa(col, [(x + u0 + .04, -d, t), (x + u1 - .04, -d, t), (x + u1 - .04, 0, t), (x + u0 + .04, 0, t), (x + u0*k + .04, -d, t + 1.25 + e), (x + u1*k - .04, -d, t + 1.25 + e), (x + u1*k - .04, 0, t + 1.25 + e), (x + u0*k + .04, 0, t + 1.25 + e)], M, "b")
def body(a, w, d, h, col, base=0): a.r(col, (0, .5, (h + base)/2), (w, d - 1.0, h - base), None, "f")
def back(a, w, d, h, col, tr, rnd, z0=5, fh=11):
    M = T(0, d/2, 0, 180); ops = [O(x, z0 + f*fh, 3.4, 6) for f in range(int((h - z0 - 4)/fh)) for x in (-w*.27, w*.27)]
    for o in ops: window(a, M, o["x"], o["z"], 3.4, 6, tr, "IronB", rnd, "flat", .3)
    for s in (-1, 1):
        N = T(s*w/2, 0, 0, 90*s)
        for _ in range(int(h*d/70)):
            x, z = rnd.uniform(-d/2 + 2, d/2 - 4), rnd.uniform(1, h - 2)
            for j in range(3):
                for k in range(rnd.randint(1, 3)): a.r(tr if rnd.random() < .12 else col + ("D" if rnd.random() < .6 else "L"), (x + k*1.25 + (j % 2)*.6, -.05, z + j*.56), (1.15, .1, .46), N, "b")
def roof(a, w, d, h, col, cap, rnd, kit):
    """Low parapet, tar deck, and a different set of rooftop things for each house."""
    a.r("Tar", (0, 0, h + .1), (w - .8, d - .8, .2), None, "d")
    for s in (-1, 1): a.r(col, (s*(w/2 - .35), .3, h + .9), (.7, d - .6, 1.8), None, "d"); a.r(cap, (s*(w/2 - .35), .3, h + 1.9), (1.0, d - .4, .25))
    a.r(col, (0, d/2 - .35, h + .9), (w, .7, 1.8), None, "d"); a.r(cap, (0, d/2 - .35, h + 1.9), (w, 1.0, .25))
    if "chimney" in kit:
        for s, y in ((1, 4), (-1, 12)): x = s*(w/2 - 1.6); a.box(col, (x, y, h + 3.2), (2.6, 4.4, 6.4), .06); a.box(cap, (x, y, h + 6.5), (3.2, 5, .5), .1); [a.lathe("Terracotta", [(.42, 0), (.34, 1.3), (.46, 1.4), (.46, 1.6), (.3, 1.6)], 10, T(x, y - 1.4 + k*1.4, h + 6.7)) for k in range(3)]
    if "tank" in kit:
        y = d*.2; z0 = h + 5.5; [a.r("IronB", (sx*2.4, y + sy*2.4, h + 2.8), (.4, .4, 5.6)) for sx in (-1, 1) for sy in (-1, 1)]; [a.tube("IronB", [(sx*2.4, y - 2.4, h + .4), (sx*2.4, y + 2.4, h + 5)], .12, 4) for sx in (-1, 1)]; a.r("PlankD", (0, y, z0), (6.4, 6.4, .4)); n = 20
        for i in range(n): a.r(("Plank", "PlankL", "PlankD", "Plank")[i % 4], (0, -3.1, z0 + 3.7), (.98, .3, 7), T(0, y, 0, i*360/n), "b")
        a.lathe("PlankD", [(3.0, z0), (3.0, z0 + 7)], 20, T(0, y, 0)); [a.lathe("IronB", [(3.3, z0 + k), (3.3, z0 + k + .2)], 20, T(0, y, 0)) for k in (1, 3, 5, 6.6)]; a.lathe("SlateRD", [(3.9, z0 + 7.1), (3.9, z0 + 7.3), (.3, z0 + 9.8), (.3, z0 + 10.2), (0, z0 + 10.4)], 20, T(0, y, 0))
    if "garden" in kit:
        a.r("Plank", (0, -d*.12, h + .35), (w - 4, 12, .3)); [a.box("PlankD", (x, y, h + 1.2), (3.4, 1.6, 1.5), .08) or [a.blob(rnd.choice(["Ivy", "IvyL", "IvyD"]), (x + u, y, h + 2.5 + rnd.uniform(0, .6)), .9, 1, .2, k) for k, u in enumerate((-1, 0, 1))] for x, y in ((-w/2 + 4, -d*.12 - 5), (w/2 - 4, -d*.12 - 5), (-w/2 + 4, -d*.12 + 4))]
        a.lathe("Cherry", [(3.2, h + 6.6), (1.6, h + 7.5), (0, h + 7.9)], 12, T(3, -d*.12, 0)); a.tube("PlankL", [(3, -d*.12, h), (3, -d*.12, h + 7.6)], .12, 6); a.lathe("PlankL", [(1.4, h + 2.6), (1.4, h + 2.8), (0, h + 2.8)], 14, T(3, -d*.12, 0))
        for k in range(2): pts = [(-w/2 + 1 + (w - 2)*t, -d*.12 - 6 + k*11, h + 8 - 5*t*(1 - t)) for t in [i/12 for i in range(13)]]; a.tube("IronB", pts, .04, 4); [a.lathe("NeonGold", [(0, -.45), (.18, -.3), (.08, 0)], 6, T(*p)) for p in pts[1:-1]]; [a.r("IronB", (e[0], e[1], h + 4), (.18, .18, 8)) for e in (pts[0], pts[-1])]
    if "pigeon" in kit: x, y = -w*.2, d*.22; a.r("PlankL", (x, y, h + 3), (7, 5, 5.6)); a.hexa("DoorG", [(x - 4, y - 3, h + 5.8), (x + 4, y - 3, h + 5.8), (x + 4, y + 3, h + 5.8), (x - 4, y + 3, h + 5.8), (x - 4, y - .1, h + 8), (x + 4, y - .1, h + 8), (x + 4, y + .1, h + 8), (x - 4, y + .1, h + 8)]); [a.r("IronB", (x - 2.6 + k*.58, y - 2.6, h + 3.4), (.09, .09, 3)) for k in range(10)]
    if "sky" in kit: x, y = 2, d*.05; a.r("Conc", (x, y, h + .8), (6.4, 9, 1.4)); [a.hexa("PaneC" if s < 0 else "PaneB", [(x + s*3, y - 4.3, h + 1.5), (x + s*3, y + 4.3, h + 1.5), (x + s*2.9, y + 4.3, h + 1.5), (x + s*2.9, y - 4.3, h + 1.5), (x, y - 4.3, h + 3.6), (x, y + 4.3, h + 3.6), (x + .02, y + 4.3, h + 3.5), (x + .02, y - 4.3, h + 3.5)]) for s in (-1, 1)]; [a.tube("IronB", [(x - 3, y - 4.2 + k*1.4, h + 1.55), (x, y - 4.2 + k*1.4, h + 3.7), (x + 3, y - 4.2 + k*1.4, h + 1.55)], .09, 4) for k in range(7)]
def mansard(a, w, d, z, h, tile, cap, rnd, dormers, setb=3.4):
    """Slate mansard with fish-scale courses, iron cresting and dormers of a given shape."""
    y0 = -d/2; hw = w/2; a.hexa(tile + "D", [(-hw, y0, z), (hw, y0, z), (hw, d/2, z), (-hw, d/2, z), (-hw, y0 + setb, z + h), (hw, y0 + setb, z + h), (hw, d/2, z + h), (-hw, d/2, z + h)], None, "d"); n = int(h/1.05); ang = math.degrees(math.atan2(setb, h)); L = math.hypot(setb, h)
    M = T(0, y0, z, 0, -ang)
    for j in range(n):
        zz = j*L/n; m = int(w/1.25)
        for i in range(m): x = -hw + (i + .5 + (j % 2)*.5)*w/m; x < hw - .3 and a.poly(rnd.choice([tile, tile, tile + "L", tile + "D"]), [(x - .58, -.16, zz + .5), (x - .4, -.2, zz + .12), (x, -.22, zz), (x + .4, -.2, zz + .12), (x + .58, -.16, zz + .5), (x + .58, -.03, zz + L/n + .2), (x - .58, -.03, zz + L/n + .2)], M)
    top = T(0, y0 + setb, z + h); mould(a, cap, top, -hw, hw, -.1, scale(BAND, 1.0)); iron(a, top, -hw + .3, hw - .3, .2, .5, 1.6, .7)
    for x, kind in dormers:
        D = T(x, y0 + .5, z + .7); b = 5.0
        if kind == "bull": a.upright(cap, circle(2.0, 20, 0, 3.0), -.2, 3.2, .1, 1, D); a.upright("IronB", circle(1.45, 20, 0, 3.0), -.32, 0, 0, 1, D); a.upright("Lantern", circle(1.3, 20, 0, 3.0), -.4, 0, 0, 1, D); [a.r(cap, (0, -.44, 0), (2.7, .1, .14), D @ T(0, 0, 3, ry=q)) for q in (0, 90)]; [scroll(a, cap, D @ T(s*2.0, 0, 0), 0, 2.2, 2.0, .7, .5) for s in (-1, 1)]; a.upright(cap, arc(2.5, 20, 160, 10, 0, 3.0) + arc(2.0, 160, 20, 10, 0, 3.0), -.6, 1.0, 0, 1, D)
        else:
            o = O(0, .6, 2.6, 5.2 if kind == "arch" else 4.4, "arch" if kind == "arch" else "rect"); wall(a, cap, D, -2.0, 2.0, 0, 6.0 if kind == "arch" else 5.4, [o], .6); sash(a, D, o, "IronB", rnd, .6, (2, 1)); [a.r(cap, (s*1.9, 1.7, 2.8), (.3, 3.4, 5.6), D) for s in (-1, 1)]; q = 5.4
            if kind == "gable": a.poly(cap, [(-2.4, -.1, q), (2.4, -.1, q), (0, -.1, q + 2.2)], D); [a.hexa(tile, [(s*2.7, -.5, q - .1), (s*2.7, 4, q - .1), (0, 4, q + 2.3), (0, -.5, q + 2.3), (s*2.7, -.5, q + .25), (s*2.7, 4, q + .25), (0, 4, q + 2.7), (0, -.5, q + 2.7)], D) for s in (-1, 1)]; a.lathe(cap, [(.2, 0), (.3, .3), (.1, .8), (0, 1.2)], 8, D @ T(0, -.2, q + 2.5))
            else: a.upright(tile, arc(2.4, 0, 180, 12, 0, 5.4), -.4, 3.6, 0, 1, D); a.upright(cap, arc(2.45, 0, 180, 12, 0, 5.4) + arc(2.05, 180, 0, 12, 0, 5.4), -.6, .2, 0, 1, D)

# ================================================================ the houses. Each is its own design, 24 wide, 46 deep.
W, DP = 24.0, 46.0; F = T(0, -DP/2)
def h_bay():
    """Chocolate brownstone: three-storey angled bay, high stoop, slate mansard with bullseye dormers."""
    a = Kit("NycBay"); r = random.Random(1); c = "Choc"; H = 43; a.r(c, (0, .5, H/2), (W, DP - 1, H), None, "f"); body = O(-6.6, 6.2, 5.0, 10.6, "arch"); ups = [O(-6.6, 20.4, 3.8, 7.6), O(-6.6, 32.2, 3.8, 6.8)]; bs = O(-6.6, .6, 4.4, 4.0)
    wall(a, c, F, -12, 12, 0, H, [body, bs] + ups, 1.5); blocks(a, F, ["ChocD", c, "ChocL"], -12, 12, 0, 5.2, [bs, O(-6.6, 0, 9, 6)], r); mould(a, "ChocL", F, -12, 12, 5.2, BAND)
    door(a, F, body, "DoorG", "DoorG", r, 1.5); surround(a, F, body, "ChocL", "hood", r)
    for s in (-1, 1): x = -6.6 + s*4.0; a.lathe("ChocL", [(.75, 6.2), (.75, 6.9), (.52, 7.2), (.46, 14.6), (.7, 14.9), (.8, 15.6), (0, 15.6)], 12, F @ T(x, -1.5, 0)); 
    mould(a, "ChocL", F @ T(0, -.0, 0), -11.6, -1.6, 15.7, [(0, 0), (2.2, 0), (2.2, .7), (2.6, .9), (3.0, 1.4), (3.0, 1.8), (0, 2.1)]); rosette(a, "ChocL", F, -6.6, -2.2, 16.6, .5)
    iron(a, F, -11.2, -2.0, -2.8, 17.9, 2.0, .6, False)
    for o in ups: sash(a, F, o, "DoorK", r, 1.5, (2, 1)); surround(a, F, o, "ChocL", "hood" if o["z"] < 25 else "ped", r)
    # the bay: 3 faces, 11 wide, 3.6 deep
    pts = [(-1.0, 0), (1.6, -3.6), (8.4, -3.6), (11.0, 0)]; faces = [(pts[0], pts[1], 1), (pts[1], pts[2], 2), (pts[2], pts[3], 1)]
    for p, q, n in faces:
        L = math.hypot(q[0] - p[0], q[1] - p[1]); M = F @ T((p[0] + q[0])/2, (p[1] + q[1])/2, 0, math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))); ops = []
        for z, h in ((1.2, 3.4), (8.0, 8.6), (20.4, 7.6), (32.2, 6.8)):
            for k in range(n): ops.append(O((k - (n - 1)/2)*3.3, z, 2.6, h))
        wall(a, c, M, -L/2, L/2, 0, 41, ops, .8); [sash(a, M, o, "DoorK", r, .8, (1, 1) if o["z"] > 5 else (2, 2)) for o in ops]; blocks(a, M, ["ChocD", c, "ChocL"], -L/2, L/2, 0, 5.2, ops, r, bw=(1.6, 2.6))
        for z in (5.2, 18.0, 30.0): mould(a, "ChocL", M, -L/2, L/2, z, BAND, False)
        for z in (6.5, 19.2, 31.2): [a.r("ChocL", (o["x"], -.1, z), (2.2, .2, .8), M, "b") for o in ops if 7 < o["z"] < 9]
        for o in ops: o["z"] > 5 and (a.r("ChocL", (o["x"], -.16, o["z"] + o["h"] + .4), (3.0, .32, .8), M, "b"), a.r("ChocL", (o["x"], -.24, o["z"] - .2), (3.0, .48, .4), M, "b"))
        for z in (17, 29.2): n == 2 and swag(a, "ChocL", M, -2.6, 2.6, z + .6, .8, .1)
        mould(a, "ChocL", M, -L/2, L/2, 39.6, scale(CYMA, .8), False)
    a.prism("ChocD", [(p[0], p[1] - (.0 if i in (0, 3) else 1.0)) for i, p in enumerate(pts)], 41.2, 41.5, 0, 1, F); iron(a, F, 1.4, 8.6, -3.6, 41.4, 1.8, .6, False)
    crown(a, F, -12, 12, 39.5, "ChocL", "ChocD", .85, 5); mansard(a, W, DP, H, 11, "SlateR", "ChocL", r, ((-6.4, "bull"), (5.6, "arch"))); stoop(a, F, -6.6, 6.4, 6.2, 9.0, "Choc", "ChocL", ("Blossom", "Lemon"), r); areaway(a, F, -1.9, 12, 6.6, r, "ChocL"); lantern(a, F, -10.6, 11.4); lantern(a, F, -2.4, 11.4)
    back(a, W, DP, H, c, "ChocL", r); a.r("Tar", (0, 2, 54.1), (W - 1, DP - 6, .3)); a.finish()
def h_ital():
    """Umber Italianate: tall hooded windows, heavy bracketed cornice, arched door under a carved canopy, wisteria."""
    a = Kit("NycItalianate"); r = random.Random(2); c = "Umber"; H = 46; a.r(c, (0, .5, H/2), (W, DP - 1, H), None, "f"); dr = O(7.0, 6.0, 5.2, 11, "arch"); X = (-7.4, -.4, 7.0)
    P1 = [O(-7.4, 6.8, 3.9, 9.6), O(-.4, 6.8, 3.9, 9.6)]; P2 = [O(x, 21.2, 3.7, 8.2) for x in X]; P3 = [O(x, 33.4, 3.5, 6.6, "arch", f=.55) for x in X]; bs = [O(-7.4, 1.0, 3.8, 3.4), O(-.4, 1.0, 3.8, 3.4)]
    wall(a, c, F, -12, 12, 0, H, [dr] + P1 + P2 + P3 + bs, 1.4); blocks(a, F, ["UmberD", c, "UmberL"], -12, 12, 0, 5, bs + [O(7, 0, 9, 6)], r); mould(a, "UmberL", F, -12, 12, 5.0, BAND)
    for z in (19.0, 31.4): mould(a, "UmberL", F, -12, 12, z, scale(BAND, 1.2))
    for x in (-11.6, 11.6): [a.box("UmberL", (x, -.15, 6 + k*1.9), (.9 + (k % 2)*.5, .3, 1.7), .07, 1, F) for k in range(17)]
    door(a, F, dr, "DoorR", "DoorR", r, 1.4); surround(a, F, dr, "UmberL", "", r); [scroll(a, "UmberL", F, 7 + s*3.7, 18.0, 4.4, 2.0, .9) for s in (-1, 1)]; mould(a, "UmberL", F, 2.7, 11.3, 18.0, [(0, 0), (2.2, 0), (2.4, .4), (2.9, .8), (2.9, 1.2), (0, 1.8)])
    for o in P1: sash(a, F, o, "DoorK", r, 1.4, (2, 2)); surround(a, F, o, "UmberL", "seg", r); iron(a, F, o["x"] - 2.6, o["x"] + 2.6, -1.3, 6.2, 1.8, .5, False); a.r("UmberL", (o["x"], -.7, 6.0), (5.6, 1.5, .3), F); [scroll(a, "UmberL", F, o["x"] + s*2.2, 5.9, 1.0, 1.1, .4) for s in (-1, 1)]
    for o in P2: sash(a, F, o, "DoorK", r, 1.4, (2, 1)); surround(a, F, o, "UmberL", "hood", r)
    for o in P3: sash(a, F, o, "DoorK", r, 1.4, (1, 1)); surround(a, F, o, "UmberL", "", r)
    for o in bs: sash(a, F, o, "DoorK", r, 1.4, (3, 3)); [a.tube("IronB", [F @ Vector((o["x"] - 1.6 + k*.64, -.1, .9)), F @ Vector((o["x"] - 1.6 + k*.64, -.5, 2.6)), F @ Vector((o["x"] - 1.6 + k*.64, -.1, 4.5))], .06, 4) for k in range(6)]
    crown(a, F, -12, 12, 42.4, "UmberL", "UmberD", 1.25, 6); stoop(a, F, 7.0, 6.2, 6.0, 8.6, c, "UmberL", ("Blossom", "BlossomD", "IvyL"), r, False); areaway(a, F, -12, 2.4, 6.4, r, "UmberL"); lantern(a, F, 2.6, 11); lantern(a, F, 11.2, 11); ivy(a, F, -10.6, 4, 40, 3.4, r, 260)
    back(a, W, DP, H, c, "UmberL", r); roof(a, W, DP, H, c, "UmberL", r, ("tank", "chimney")); a.finish()
def h_roman():
    """Romanesque: rough rock-face base, huge round entry arch, corner turret with a cone roof, stepped gable, stained glass."""
    a = Kit("NycRomanesque"); r = random.Random(3); c = "Rock"; H = 42; R3 = ["RockD", c, "RockL"]; a.r(c, (0, .5, H/2), (W, DP - 1, H), None, "f"); dr = O(5.6, 4.4, 7.6, 11.4, "arch"); tw = [O(5.6, 20.4, 7.0, 8.0, "arch", f=.5)]; up = [O(3.6, 32.6, 2.8, 6.4, "arch"), O(7.6, 32.6, 2.8, 6.4, "arch")]
    wall(a, c, F, -12, 12, 0, H, [dr] + tw + up, 2.6, "RockD"); [o.update(pad=1.3) for o in [dr] + tw + up]; dr["h"] += .8; blocks(a, F, R3, -3, 12, 0, 18.4, [dr], r, 1.6, .42, .16, (2.0, 3.8)); dr["h"] -= .8
    blocks(a, F, R3, -3, 12, 19.6, 31, tw, r, 1.5, .26, .09); blocks(a, F, R3, -3, 12, 32, 41.6, up, r, 1.4, .2, .07); door(a, F, dr, "DoorK", "Copper", r, 2.6)
    n = 13                                                              # big voussoirs
    for i in range(n):
        q0, q1 = math.pi*i/n + .015, math.pi*(i + 1)/n - .015; zc = dr["z"] + dr["h"] - 3.8; f = lambda q, R: (5.6 + R*math.cos(q), zc + R*math.sin(q)); p = [f(q0, 3.85), f(q0, 5.7 + .3*(i % 2)), f(q1, 5.7 + .3*(i % 2)), f(q1, 3.85)]; d = .8; k = R3[i % 3]; a.poly(k, [(u, -d, v) for u, v in p], F); [a.poly(k, [(p[j][0], 0, p[j][1]), (p[(j + 1) % 4][0], 0, p[(j + 1) % 4][1]), (p[(j + 1) % 4][0], -d, p[(j + 1) % 4][1]), (p[j][0], -d, p[j][1])][::-1], F) for j in range(4)]
    for s in (-1, 1):
        for k in (0, 1): a.lathe("RockL", [(.55, 4.4), (.55, 5), (.36, 5.2), (.36, 10.6), (.62, 11), (.7, 11.9), (0, 11.9)], 10, F @ T(5.6 + s*(3.3 + k*.0), .5 + k*1.3, 0))
    for z in (18.4, 31.0): mould(a, "RockL", F, -3, 12, z, scale(BAND, 1.6))
    sash(a, F, tw[0], "DoorK", r, 1.6, (4, 2)); [sash(a, F, o, "DoorK", r, 1.4, (1, 1)) for o in up]; [a.lathe("RockL", [(.42, 32.4), (.3, 33), (.3, 36.4), (.5, 37), (0, 37)], 10, F @ T(x, -.2, 0)) for x in (2.0, 5.6, 9.2)]
    G = ["StainR", "StainB", "StainG", "StainY"]; zc = 28.4 - 1.75; [a.poly(G[i % 4], [(5.6 + 3.3*k*math.cos(q), 1.3, zc + 1.6*k*math.sin(q)) for q, k in ((math.pi*i/8 + .04, .3), (math.pi*i/8 + .04, .92), (math.pi*(i + 1)/8 - .04, .92), (math.pi*(i + 1)/8 - .04, .3))][::-1], F) for i in range(8)]
    # stepped gable
    z = H
    for k, (w, h) in enumerate(((15, 3.2), (11, 3.2), (7, 3.2), (3.4, 2.6))): a.box(c, (4.5, .6, z + h/2), (w, 1.6, h), .06, 1, F); a.box("RockL", (4.5, .6, z + h + .2), (w + .7, 2.2, .45), .1, 1, F); z += h
    a.upright("RockL", circle(1.7, 20, 4.5, H + 4.6), -.4, 0, .1, 1, F); [a.poly(G[i % 4], [(4.5 + 1.35*k*math.cos(q), -.44, H + 4.6 + 1.35*k*math.sin(q)) for q, k in ((math.pi*i/4 + .05, .1), (math.pi*i/4 + .05, 1), (math.pi*(i + 1)/4 - .05, 1), (math.pi*(i + 1)/4 - .05, .1))][::-1], F) for i in range(8)]
    a.lathe("RockL", [(.5, 0), (.3, .3), (.55, .9), (.3, 1.5), (0, 1.8)], 10, F @ T(4.5, .6, z + .4))
    # turret on the left corner
    C = F @ T(-7.4, .6, 0); R = 5.0; n = 14; a.lathe(c, [(R + .5, 0), (R + .5, 4), (R, 4.4), (R, 47)], n, C)
    for j in range(int(47/1.6)):
        z = .8 + j*1.6
        for i in range(n):
            q = 360*(i + (.5 if j % 2 else 0))/n; hw = (R + (.5 if z < 4 else 0))*math.tan(math.pi/n)
            if 90 < (q % 360) < 200: continue
            ww = any(b < z < t for b, t in ((7, 16), (20, 28.6), (32, 39))) and (q % 360 < 60 or q % 360 > 300); 
            if ww: continue
            a.box(r.choices(R3, (5, 3, 2))[0], (0, -(R + (.5 if z < 4 else 0))*math.cos(math.pi/n) + (.05 if j % 2 == 0 else -.12), z), (2*hw - .1, .5, 1.5), .1, 1, C @ T(rz=q))
    for z, h in ((7.6, 7.6), (20.6, 7.2), (32.6, 5.6)):
        for q in (-51.4, -25.7, 0, 25.7, 51.4):
            M = C @ T(rz=q) @ T(0, -R*math.cos(math.pi/n) - .12, 0); o = O(0, z, 1.7, h, "arch"); a.r("DoorK", (0, .1, z + h/2), (2.3, .2, h + .4), M); sash(a, M, o, "RockL", r, .02, (1, 1), .4, False)
        a.lathe("RockL", [(R + .2, z - .9), (R + .6, z - .7), (R + .6, z - .3), (R + .1, z - .1)], n*2, C); a.lathe("RockL", [(R + .1, z + h + .4), (R + .5, z + h + .7), (R + .5, z + h + 1.1), (R, z + h + 1.3)], n*2, C)
    a.lathe("RockL", [(R, 42.6), (R + .5, 43), (R + .6, 44), (R + 1.4, 45.2), (R + 1.4, 46), (0, 46)], n*2, C); [a.r("RockL", (0, -R - .5, 44.2), (.5, .8, 1.3), C @ T(rz=i*18)) for i in range(20)]; N = 10
    for j in range(N):
        z0, z1 = 46 + j*1.7, 46 + (j + 1)*1.7; f = lambda z: 6.3*(1 - (z - 46)/17.4)**.92 + .1; m = max(6, int(26*(1 - j/N*.75)))
        for i in range(m): q = 360*(i + (j % 2)*.5)/m; hw = f(z0)*math.tan(math.pi/m); a.poly(r.choice(["SlateR", "SlateRL", "SlateRD", "SlateR"]), [(-hw, -f(z0) - .15, z0 - .12), (hw, -f(z0) - .15, z0 - .12), (hw*f(z1)/f(z0), -f(z1), z1 + .1), (-hw*f(z1)/f(z0), -f(z1), z1 + .1)], C @ T(rz=q))
    a.lathe("SlateRD", [(5.9, 46), (.1, 63)], 18, C); a.lathe("Copper", [(.5, 62.4), (.3, 63), (.6, 63.8), (.2, 64.6), (.1, 67), (0, 67.4)], 10, C); a.r("Copper", (.9, 0, 66), (1.8, .1, .9), C)
    stoop(a, F, 5.6, 7.4, 4.4, 6.6, c, "RockL", ("Tomato", "Lemon"), r); areaway(a, F, -12, 1.0, 7.4, r, "RockL"); lantern(a, F, -.4, 9.4); lantern(a, F, 11.4, 9.4); ivy(a, C @ T(0, -R - .3, 0), -2.2, 0, 26, 4.0, r, 200); back(a, W, DP, H, c, "RockL", r); roof(a, W, DP, H, c, "RockL", r, ("chimney", "pigeon")); a.finish()
def h_queen():
    """Red brick Queen Anne: verdigris copper oriel, curly Dutch gable, limestone stripes, diamond-pane sashes."""
    a = Kit("NycQueenAnne"); r = random.Random(4); c = "RedB"; H = 42; L_ = "Lime"; a.r(c, (0, .5, H/2), (W, DP - 1, H), None, "f"); dr = O(-7.0, 5.0, 4.8, 9.8); lo = [O(3.6, 6.4, 9.0, 8.6, "arch", f=.45, spokes=5)]; up = [O(-7.0, 20.0, 3.6, 7.6, diamond=1), O(-7.0, 32.0, 3.6, 6.6, diamond=1)]; bs = [O(1.4, 1.0, 3.2, 3.2), O(6.4, 1.0, 3.2, 3.2)]; ops = [dr] + lo + up + bs
    wall(a, c, F, -12, 12, 0, H, ops, 1.4); brickwork(a, F, ["RedBD", "RedBL"], -12, 12, 5, H - 1, ops, r, 1.3); blocks(a, F, ["LimeD", L_, "LimeL"], -12, 12, 0, 4.6, bs + [O(-7, 0, 8, 6)], r); mould(a, L_, F, -12, 12, 4.6, BAND)
    for z in (8.0, 11.0, 14.0): [a.r(L_, ((u + v)/2, -.07, z), (v - u, .14, .7), F, "b") for u, v in ((-12, -10.2), (-3.8, -1.6), (8.9, 12))]
    for z in (17.8, 30.0): mould(a, L_, F, -12, 12, z, scale(BAND, 1.1))
    door(a, F, dr, "DoorB", "DoorB", r, 1.4); surround(a, F, dr, L_, "ped", r); surround(a, F, lo[0], L_, "", r); sash(a, F, lo[0], "LimeL", r, 1.4, (4, 1)); [sash(a, F, o, "LimeL", r, 1.4) or surround(a, F, o, L_, "flat", r) for o in up]; [sash(a, F, o, "LimeL", r, 1.4, (3, 3)) for o in bs]
    # copper oriel: five-sided, two storeys, on a swept bracket
    V = "Verd"; pts = [(-1.6, 0), (.2, -3.2), (7.0, -3.2), (8.8, 0)]; cx = 3.6
    for p, q, n in ((pts[0], pts[1], 1), (pts[1], pts[2], 3), (pts[2], pts[3], 1)):
        L = math.hypot(q[0] - p[0], q[1] - p[1]); M = F @ T((p[0] + q[0])/2, (p[1] + q[1])/2, 0, math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))); ow = min(2.4, L/n - .55); ops = [O((k - (n - 1)/2)*L/n, z, ow, h, diamond=1) for z, h in ((21.4, 6.2), (32.0, 6.0)) for k in range(n)]; wall(a, V, M, -L/2, L/2, 19, 40.4, ops, .5, "VerdD"); [sash(a, M, o, "VerdL", r, .5, (1, 1)) for o in ops]
        for z in (19.0, 28.8, 30.4): mould(a, "VerdL", M, -L/2, L/2, z, BAND, False)
        for k in range(n): x = (k - (n - 1)/2)*L/n; a.r("VerdL", (x, -.1, 20.3), (ow, .2, .9), M, "b"); a.r("VerdD", (x, -.16, 20.3), (ow - .5, .14, .5), M, "b"); a.r("VerdL", (x, -.1, 30), (ow, .2, .9), M, "b"); rosette(a, "VerdL", M, x, -.1, 39.2, .4, 6)
        mould(a, "VerdL", M, -L/2, L/2, 40.2, scale(CYMA, .7), False)
    a.loft("VerdD", [(16.4, [(cx + (x - cx)*.12, y*.1) for x, y in pts]), (17.2, [(cx + (x - cx)*.4, y*.42) for x, y in pts]), (18.1, [(cx + (x - cx)*.76, y*.78) for x, y in pts]), (19.1, [(x, y) for x, y in pts])], F); a.lathe("VerdL", [(0, 15.2), (.4, 15.6), (.3, 16.2), (.6, 16.6)], 10, F @ T(cx, -.3, 0))
    a.loft("VerdD", [(41.5, [(cx + (x - cx)*1.14, y*1.3) for x, y in pts]), (43.0, [(cx + (x - cx)*.95, y*1.0) for x, y in pts]), (45.4, [(cx + (x - cx)*.45, y*.4) for x, y in pts]), (47.4, [(cx + (x - cx)*.1, y*.1) for x, y in pts])], F)
    # Dutch gable: curled silhouette with stone coping
    side = [(12, 0), (12, 3.0), (11, 3.6), (9.6, 4.2), (8.6, 5.6), (8.4, 7.4), (6.6, 7.6), (6.2, 9.4), (5.0, 11.0), (3.4, 12.2), (3.2, 13.4)]; g = side + [(1.6 + 1.6*math.cos(math.radians(q)), 0) for q in []] + [(3.2*math.cos(math.radians(q)), 13.4 + 2.2*math.sin(math.radians(q))) for q in (30, 60, 90, 120, 150)] + [(-x, z) for x, z in reversed(side)]; Z = H
    a.upright(c, [(x, Z + z) for x, z in g], .0, 1.6, 0, 1, F); cop = g; [a.tube(L_, [F @ Vector((p[0], .7, Z + p[1])), F @ Vector((q[0], .7, Z + q[1]))], .52, 6) for p, q in zip(cop, cop[1:])]; [a.lathe(L_, [(.7, 0), (.7, .4), (.35, .7), (.75, 1.5), (.35, 2.2), (0, 2.4)], 10, F @ T(x, .7, Z + z)) for x, z in ((-11.6, 3.2), (11.6, 3.2), (0, 15.6))]
    o = O(-4.4, Z + 1.6, 3.4, 6.2, "arch"); a.r("DoorK", (-4.4, -.02, Z + 4.4), (3.4, .1, 5.2), F); sash(a, F, o, "LimeL", r, .0, (2, 1), .9, False); surround(a, F, o, L_, "", r); rosette(a, L_, F, 0, -.1, Z + 11, 1.2, 10); [a.r(L_, (0, -.06, Z + z), (w, .12, .5), F, "b") for z, w in ((2.0, 4.6), (8.2, 12))]; a.text(L_, "1889", 1.3, .16, F @ T(0, -.1, Z + 9.4))
    stoop(a, F, -7.0, 5.6, 5.0, 7.4, "LimeD", L_, ("Tomato", "Blossom", "IvyL"), r, False); areaway(a, F, -2.8, 12, 6.6, r, L_); lantern(a, F, -11.0, 10); lantern(a, F, -3.0, 10); planter_box(a, F @ T(0, -.6, 0), 3.6, 5.2, 9.6, r); back(a, W, DP, H, c, L_, r); roof(a, W, DP, H, c, L_, r, ("chimney", "garden")); a.finish()
def h_beaux():
    """Limestone Beaux-Arts townhouse: bowed front, balustrades, garlands, carved shell over the door, copper mansard."""
    a = Kit("NycBeauxArts"); r = random.Random(5); c = "Lime"; H = 44; D_ = "LimeD"; L_ = "LimeL"; a.r(c, (0, .5, H/2), (W, DP - 1, H), None, "f"); [wall(a, c, F, u, v, 0, H, [], 1.4) for u, v in ((-12, -9.4), (9.4, 12))]; N = 7; R = 14.0; hw = 9.6; A0 = math.degrees(math.asin(hw/R)); cy = math.sqrt(R*R - hw*hw); st = 2*A0/N; fw = 2*R*math.sin(math.radians(st/2)); bow = [(R*math.sin(math.radians(-A0 + i*st)), cy - R*math.cos(math.radians(-A0 + i*st))) for i in range(N + 1)]
    for i in range(N):
        q = -A0 + (i + .5)*st; M = F @ T(0, cy, 0, q) @ T(0, -R*math.cos(math.radians(st/2)), 0); win = i in (1, 3, 5); ops = []
        if i == 3: ops.append(O(0, 2.6, fw - .1, 11.2, "arch"))
        elif win: ops.append(O(0, 5.0, fw - .5, 7.6, "arch"))
        if win: ops += [O(0, 18.6, fw - .4, 10.2, "arch"), O(0, 33.0, fw - .5, 6.4)]
        wall(a, c, M, -fw/2, fw/2, 0, H - 2, ops, 1.0, D_)
        for o in ops: door(a, M, o, "DoorK", "Brass", r, 1.0, True, False) if o["z"] < 3 else sash(a, M, o, "LimeL" if False else "DoorB", r, 1.0, (2, 2) if o["h"] < 9 else (2, 2))
        for j in range(9): z = .9 + j*1.6; (not ops or not any(o["z"] < z < o["z"] + o["h"] + .4 for o in ops)) and a.box(c if j % 2 else L_, (0, -.16, z), (fw - .02, .34, 1.42), .08, 1, M)
        if not win: 
            for z0, z1 in ((17.6, 31.0),): a.r(L_, (0, -.24, (z0 + z1)/2), (1.5, .5, z1 - z0), M, "b"); a.box(L_, (0, -.36, z0 + .5), (2.0, .8, 1.0), .1, 1, M); a.box(L_, (0, -.42, z1 - .6), (2.1, .9, 1.3), .12, 1, M); [a.r(D_, (u, -.52, (z0 + z1)/2), (.16, .1, z1 - z0 - 4), M, "b") for u in (-.4, 0, .4)]
            swag(a, L_, M, -.9, .9, 38.6, .9, .1); rosette(a, L_, M, 0, -.1, 36, .7, 8)
        else:
            surround(a, M, ops[-1], L_, "flat", r); o = ops[-2]; k = o["z"] + o["h"]; a.box(L_, (0, -.5, k + .5), (.9, 1.0, 1.7), .14, 1, M); [a.leaf(L_, M @ T(0, -.55, k + .3) @ Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Rotation(math.radians(g), 4, 'Z'), 1.7, .7) for g in (8, 40, 140, 172)]
        mould(a, L_, M, -fw/2, fw/2, 15.0, scale(CYMA, .9), False); mould(a, L_, M, -fw/2, fw/2, 31.2, scale(BAND, 1.3), False); mould(a, L_, M, -fw/2, fw/2, 40.2, scale(CYMA, 1.1), False); [a.r(L_, (-fw/2 + (k + .5)*fw/4, -.5, 39.9), (.42, .8, .55), M, "b") for k in range(4)]
        # balustrade along the first-floor balcony and the roof
        for z, y in ((16.9, -1.5), (42.6, -1.3)):
            f2 = fw*(R + 1.3)/R; a.r(L_, (0, y + .5, z + .1), (f2, 1.6, .3), M); a.r(L_, (0, y, z + 2.2), (f2, .8, .32), M); [a.lathe(L_, [(.2, .25), (.12, .5), (.27, 1.0), (.12, 1.6), (.2, 2.05)], 7, M @ T(-f2/2 + (k + .5)*f2/5, y, z)) for k in range(5)]; a.box(L_, (-f2/2, y, z + 1.2), (.7, .9, 2.4), .08, 1, M)
    for z0, z1, k in ((0, 44, 0),): [a.box(L_ if j % 2 else c, (s*11, -.2, .9 + j*1.75), (2.0 - (j % 2)*.35, .5, 1.6), .1, 1, F) for s in (-1, 1) for j in range(24)]
    # shell hood and steps at the door
    M = F @ T(0, cy - R, 0); [a.leaf(L_, M @ T(0, -.9, 14.0) @ Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Rotation(math.radians(g), 4, 'Z'), 2.6, 1.0) for g in range(10, 171, 20)]; [a.r(c if k % 2 else L_, (0, -1.0 - (2 - k)*1.0, .43*(k + 1)), (8.4 + (2 - k)*2, 2 + 0*k, .86*(k + 1)*1), M) for k in range(3)]; [a.box(L_, (s*4.4, -2.6, 1.6), (1.6, 1.6, 3.2), .12, 1, M) or a.lathe("Verd", [(.5, 3.2), (.9, 3.9), (1.1, 4.6), (1.2, 4.7), (0, 4.6)], 12, M @ T(s*4.4, -2.6, 0)) or a.blob("Ivy", tuple(M @ Vector((s*4.4, -2.6, 5.9))), 1.4, 2, .1, 3) for s in (-1, 1)]; lantern(a, M, -3.0, 9, .2); lantern(a, M, 3.0, 9, .2)
    a.prism(D_, bow, 41.9, 42.4, 0, 1, F); mansard(a, W, DP, H, 11.5, "Verd", L_, r, ((-7.4, "arch"), (0, "bull"), (7.4, "arch")), 4.0); a.r("Tar", (0, 2, 55.6), (W - 1, DP - 8, .3)); areaway(a, F, -12, -6.4, 5.4, r, L_); areaway(a, F, 6.4, 12, 5.4, r, L_); back(a, W, DP, H, c, L_, r); a.finish()
def h_row():
    """Sandstone Neo-Grec with a painted wooden porch hood, flat incised trim, window boxes, a flag and a full-height fire escape free front."""
    a = Kit("NycSandstone"); r = random.Random(6); c = "Sand"; L_ = "SandL"; H = 40; a.r(c, (0, .5, H/2), (W, DP - 1, H), None, "f"); dr = O(-7.2, 5.6, 4.8, 10); par = [O(3.4, 6.4, 3.4, 8.8), O(-.6, 6.4, 2.2, 8.8), O(7.4, 6.4, 2.2, 8.8)]; up = [O(x, z, 3.6, h) for z, h in ((20.0, 7.2), (30.6, 5.8)) for x in (-7.2, .6, 8.0)]; bs = [O(3.4, 1, 6.6, 3.2)]; ops = [dr] + par + up + bs
    wall(a, c, F, -12, 12, 0, H, ops, 1.4); blocks(a, F, ["SandD", c, L_], -12, 12, 0, 5, bs + [O(-7.2, 0, 8, 6)], r); blocks(a, F, [c, L_, c], -12, 12, 5.8, 17.6, [dict(o, pad=.7) for o in [dr] + par], r, 1.95, .14, .05, (3, 5)); mould(a, L_, F, -12, 12, 5, BAND); mould(a, L_, F, -12, 12, 17.7, scale(BAND, 1.4)); mould(a, "SandD", F, -12, 12, 28.9, BAND)
    door(a, F, dr, "DoorY", "DoorY", r, 1.4); [sash(a, F, o, "DoorG", r, 1.4, (2, 1) if o["w"] > 3 else (1, 1)) for o in par + up]; sash(a, F, bs[0], "DoorG", r, 1.4, (5, 5)); [surround(a, F, o, L_, "flat" if o["z"] < 25 else "ped", r) for o in up]
    a.r(L_, (3.4, -.2, 15.8), (11.6, .5, 1.1), F, "b"); mould(a, L_, F, -2.6, 9.4, 16.2, HOOD); [a.lathe(L_, [(.5, 6.4), (.36, 6.8), (.32, 14), (.5, 14.4), (.55, 15.2), (0, 15.2)], 10, F @ T(x, -.35, 0)) for x in (-2.1, 1.1, 5.7, 8.9)]
    for o in up[:3]: [a.r(L_, (o["x"] + u, -.4, o["z"] - 1.9), (.16, .1, 1.0), F, "b") for u in (-.8, 0, .8)]
    for o, k in zip(up, (1, 0, 1, 0, 1, 0)): k and planter_box(a, F @ T(0, -.55, 0), o["x"], o["z"] - .1, 4.4, r)
    # porch hood in painted timber
    M = F @ T(-7.2, 0, 0); [a.tube("DoorG", [M @ Vector(p) for p in ((s*3.2, -.2, 12.6), (s*3.2, -1.6, 13.4), (s*3.2, -3.4, 15.9))], .22, 6) or a.r("DoorG", (s*3.2, -1.8, 16), (.4, 3.8, .4), M) or a.r("DoorG", (s*3.2, -.2, 14.4), (.4, .4, 3.6), M) for s in (-1, 1)]; [a.hexa("SlateR", [(s*4.1, -4.4, 16.1), (s*4.1, 0, 16.1), (0, 0, 19), (0, -4.4, 19), (s*4.1, -4.4, 16.5), (s*4.1, 0, 16.5), (0, 0, 19.45), (0, -4.4, 19.45)], M) for s in (-1, 1)]; a.poly("DoorG", [(-3.6, -4.0, 16.3), (3.6, -4.0, 16.3), (0, -4.0, 18.9)], M); rosette(a, "DoorY", M, 0, -4.1, 17.2, .7, 8); a.lathe("DoorG", [(0, 15.2), (.16, 15.6), (.16, 19.6), (0, 20.2)], 8, M @ T(0, -4.2, 0))
    crown(a, F, -12, 12, 36.4, "DoorG", "DoorG", 1.0, 5); [a.lathe("DoorG", [(.6, 0), (.6, .3), (.3, .5), (.7, 1.2), (.3, 1.9), (0, 2.2)], 10, F @ T(x, -.6, 41.7)) for x in (-11.4, 11.4)]; a.upright("DoorG", [(-4, 41.6), (4, 41.6), (4, 42.4), (2.6, 42.8), (2, 44.2), (0, 45), (-2, 44.2), (-2.6, 42.8), (-4, 42.4)], -1.2, -.6, .08, 1, F); a.text("DoorY", "1874", 1.2, .16, F @ T(0, -1.3, 43.0))
    a.tube("PlankL", [F @ Vector((8, -.4, 18.8)), F @ Vector((8, -5.6, 23.4))], .1, 5); a.lathe("Brass", [(0, 0), (.2, .2), (0, .4)], 8, F @ T(8, -5.7, 23.3)); G = F @ T(8, -5.0, 0); [a.poly("Cherry" if k % 2 else "Lace", [(0, 0 + j*.0, 22.6 - k*.55), (0, 3.6, 19.6 - k*.55 + 0), (0, 3.6, 19.05 - k*.55), (0, 0, 22.05 - k*.55)][::j], G) for k in range(6) for j in (1, -1)]
    stoop(a, F, -7.2, 5.8, 5.6, 8.2, c, L_, ("Lemon", "BlossomD"), r); areaway(a, F, -2.8, 12, 6.4, r, L_); lantern(a, F, -11.2, 10.4); lantern(a, F, -3.2, 10.4); back(a, W, DP, H, c, L_, r); roof(a, W, DP, H, c, L_, r, ("sky", "chimney")); a.finish()
HOUSES = ["NycBay", "NycItalianate", "NycRomanesque", "NycQueenAnne", "NycBeauxArts", "NycSandstone"]
def houses(): h_bay(); h_ital(); h_roman(); h_queen(); h_beaux(); h_row()
