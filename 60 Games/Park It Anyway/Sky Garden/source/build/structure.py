from lib import *
# Terrace plan in lobby coordinates: deck top z=0, +Y = view. Rounded rectangle + round overlook.
W, D, RC = 116.0, 106.0, 42.0
OC, OR = 34.0, 30.0          # overlook centre y, radius
def rho(t):
    """Distance from the origin to the terrace edge along angle t."""
    dx, dy = math.cos(t), math.sin(t); ax, ay = abs(dx), abs(dy); hx, hy = W/2, D/2
    k = min(hx/ax if ax > 1e-9 else 1e9, hy/ay if ay > 1e-9 else 1e9); cx, cy = hx - RC, hy - RC
    if k*ax > cx and k*ay > cy:
        b = ax*cx + ay*cy; k = b + math.sqrt(max(0, b*b - cx*cx - cy*cy + RC*RC))
    disc = (dy*OC)**2 - OC*OC + OR*OR
    if disc > 0: k = max(k, dy*OC + math.sqrt(disc)) if dy > 0 else k
    return k
XJ = math.sqrt(OR**2 - (D/2 - OC)**2); TJ = math.atan2(D/2, XJ)     # where the overlook meets the front edge
def angles():
    out = [TJ + (math.pi - 2*TJ)*i/36 for i in range(37)]                       # overlook
    a, b = math.pi - TJ, 2*math.pi + TJ; m = 120
    return out + [a + (b - a)*i/m for i in range(1, m)]
TH = angles(); NO = 37
EDGE = [Vector((rho(t)*math.cos(t), rho(t)*math.sin(t), 0)) for t in TH]
def offset(path, d, closed):
    """Offset a CCW path; positive = outward."""
    n = len(path); out = []
    for i, p in enumerate(path):
        a = path[i-1] if (closed or i > 0) else p; b = path[(i+1) % n] if (closed or i < n-1) else p
        def nr(u, v): q = (v - u); return Vector((q.y, -q.x, 0)).normalized() if q.length > 1e-6 else None
        n1, n2 = nr(a, p), nr(p, b); n1 = n1 or n2; n2 = n2 or n1; m = (n1 + n2).normalized()
        out.append(p + m*d/max(.6, m.dot(n1)))
    return out
def ribbon(a, col, path, prof, closed=False):
    """Sweep a closed (outset, z) profile, listed CCW looking along the path, along a plan path."""
    rows = [offset(path, o, closed) for o, _ in prof]; bm = bmesh.new(); n = len(path); k = len(prof)
    V = [[bm.verts.new((rows[j][i].x, rows[j][i].y, prof[j][1])) for j in range(k)] for i in range(n)]
    for i in range(n if closed else n-1):
        p, q = V[i], V[(i+1) % n]
        for j in range(k): bm.faces.new((p[j], p[(j+1) % k], q[(j+1) % k], q[j]))
    if not closed: bm.faces.new(V[0]); bm.faces.new(V[-1][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); a._add(col, bm)
def rect(o0, o1, z0, z1, c=.08): return [(o0, z0), (o1, z0), (o1, z1 - c), (o1 - c, z1), (o0 + c, z1), (o0, z1 - c)]
def resample(path, step, closed=False):
    P = path + ([path[0]] if closed else []); L = [0]
    for u, v in zip(P, P[1:]): L.append(L[-1] + (v-u).length)
    n = max(1, round(L[-1]/step)); out = []; j = 0
    for i in range(n if closed else n+1):
        s = L[-1]*i/n
        while j < len(L)-2 and L[j+1] < s: j += 1
        f = (s - L[j])/max(1e-9, L[j+1]-L[j]); p = P[j].lerp(P[j+1], f); d = (P[j+1]-P[j]).normalized(); out.append((p, math.degrees(math.atan2(d.y, d.x))))
    return out
def clip(poly, conv):
    out = poly
    for i in range(len(conv)):
        (ax, ay), (bx, by) = conv[i], conv[(i+1) % len(conv)]; inp, out = out, []
        side = lambda p: (bx-ax)*(p[1]-ay) - (by-ay)*(p[0]-ax)
        for j, p in enumerate(inp):
            q = inp[j-1]; sp, sq = side(p), side(q)
            if (sp >= 0) != (sq >= 0): f = sq/(sq-sp); out.append((q[0]+(p[0]-q[0])*f, q[1]+(p[1]-q[1])*f))
            if sp >= 0: out.append(p)
        if not out: return []
    return out

def paving():
    a = Asset("Paving"); rnd = random.Random(12)
    ribbon_pts = [(p.x, p.y) for p in offset(EDGE, -.5, True)]
    a.prism("Grout", ribbon_pts, -1.0, -.07, 0)
    hull = rrect(W - 2.6, D - 2.6, RC - 1.3, 14)
    # rings radiate from the overlook: (inner, outer, colour, tile length); real joints, not painted lines
    rings = [(0, 5, "Terracotta", 0), (5, 6, "StoneA", 5), (6, 14, "StoneC", 6.5), (14, 22, "StoneC", 7), (22, 23.2, "Terracotta", 6), (23.2, 28.6, "StoneB", 7)]
    r = 28.6; band = {3: 1, 7: 1, 11: 1}
    k = 0
    while r < 92:
        k += 1; w = 1.5 if k in (1, 5, 9, 12) else 6.0
        rings.append((r, r+w, "Terracotta" if w < 2 else ("StoneA" if (k % 4) < 3 else "StoneB"), 9 if w < 2 else 7.4)); r += w
    g = .055
    for ri, ro, col, L in rings:
        if ri == 0: a.prism(col, circle(ro - g, 40, 0, OC), -.09, 0, 0); continue
        n = max(8, round(2*math.pi*(ri+ro)/2 / L)); rm = (ri+ro)/2
        for i in range(n):
            t0, t1 = 2*math.pi*i/n, 2*math.pi*(i+1)/n; gi, go = g/ri, g/ro; m = max(1, round((t1-t0)/.09))
            outer = [((ro-g)*math.cos(t0+go + (t1-t0-2*go)*q/m), OC + (ro-g)*math.sin(t0+go + (t1-t0-2*go)*q/m)) for q in range(m+1)]
            inner = [((ri+g)*math.cos(t1-gi - (t1-t0-2*gi)*q/m), OC + (ri+g)*math.sin(t1-gi - (t1-t0-2*gi)*q/m)) for q in range(m+1)]
            poly = outer + inner
            if ro > 28.7: poly = clip(poly, hull)
            if len(poly) < 3 or abs(area(poly)) < .25: continue
            c = col
            if col.startswith("Stone") and rnd.random() < .16: c = rnd.choice(("StoneA", "StoneB", "StoneC"))
            a.prism(c, poly, -.09, 0, 0)
    a.finish()
    # sweeping inlays: arrival medallion, one ribbon to GO DRIFT, one to CARS
    b = Asset("Inlays")
    # each ribbon: slim bronze heart with a tan stripe either side (never overlapping)
    for P in (((3.0, -23.2), (12, -17), (17, -17), (24.6, -9.2)), ((-3.0, -23.2), (-11, -15), (-10, -3), (-16.2, 7.4))):
        V0 = [Vector((*p, 0)) for p in P]; n = 40; ts = [i/n for i in range(n+1)]
        mid = [V0[0]*(1-t)**3 + V0[1]*3*t*(1-t)**2 + V0[2]*3*t*t*(1-t) + V0[3]*t**3 for t in ts]
        for off, w, col, z in ((0, .4, "Bronze", .07), (.95, 1.0, "Terracotta", .045), (-.95, 1.0, "Terracotta", .045)):
            ribbon(b, col, offset(mid, off, False), [(-w/2, -.05), (w/2, -.05), (w/2, z), (-w/2, z)])
    for ro, col, z0, z1 in ((4.2, "Terracotta", -.05, .045), (3.4, "Vanilla", -.05, .08), (.9, "Bronze", -.05, .11)): b.prism(col, circle(ro, 40, 0, -26), z0, z1, 0)
    for i in range(8): b.prism("Bronze", [(0.28, 1.25), (0, 3.1), (-.28, 1.25)], .0, .11, 0, 1, T(0, -26, 0, rz=i*45))
    b.finish()

def crown():
    a = Asset("Crown"); R0 = 52.0
    def sec(s, o): return [((R0 + (rho(t) - R0)*s + o)*math.cos(t), (R0 + (rho(t) - R0)*s + o)*math.sin(t)) for t in TH]
    # attic drum, then stepped corbels out to the terrace edge
    a.loft("Limestone", [(z, sec(s, o)) for z, s, o in ((-21, 0, .0), (-20.6, 0, .5), (-19.4, 0, .5), (-19.2, 0, 0), (-8.2, 0, 0), (-8.0, .12, .4), (-7.0, .12, .4), (-6.9, .36, .2), (-5.7, .4, .2), (-5.6, .66, 0), (-4.4, .7, 0))], cap=False)
    a.loft("LimeShade", [(z, sec(s, o)) for z, s, o in ((-4.4, .7, 0), (-4.35, .9, 0), (-3.7, .93, 0), (-3.65, 1, -.35), (-3.3, 1, -.05))], cap=False)
    path = EDGE
    ribbon(a, "Limestone", path, [(-1.2, -3.3), (0, -3.3), (0, -.5), (.45, -.3), (.55, .0), (.45, .28), (.1, .34), (-.6, .34), (-1.2, .1)], True)
    ribbon(a, "Bronze", path, rect(-.1, .16, -.95, -.72, .03), True); ribbon(a, "Bronze", path, rect(-.1, .16, -3.12, -2.9, .03), True)
    # parapet everywhere except the overlook
    par = EDGE[NO-1:] + [EDGE[0]]; ribbon(a, "Limestone", par, rect(-1.05, -.1, .3, 2.1, .05)); ribbon(a, "StoneA", par, rect(-1.4, .22, 2.1, 2.5, .12)); ribbon(a, "LimeShade", par, rect(-1.2, -1.0, 0.0, .5, .05))
    ov = EDGE[:NO]; ribbon(a, "StoneA", ov, rect(-1.0, .0, .3, .72, .1))
    a.finish()
    # railing: brass rail, slim posts, clear panels
    r = Asset("Railing"); mid = offset(EDGE, -.55, True)
    pts = [Vector((p.x, p.y, 4.15)) for p in mid]; r.tube("Brass", pts, .17, 8, closed=True, flat=.8)
    r.tube("Brass", [Vector((p.x, p.y, .92)) for p in offset(EDGE, -.55, True)[:NO]], .07, 6)
    for seg, z0 in ((ov, .7), (par, 2.45)):
        P = resample([Vector((p.x, p.y, 0)) for p in offset(seg, -.55, False)], 6.2)
        for p, ang in P: r.box("Bronze", (0, 0, (z0 + 4.1)/2), (.2, .3, 4.1 - z0), .04, 1, T(p.x, p.y, 0, rz=ang)); r.box("BronzeDark", (0, 0, z0 + .07), (.5, .55, .16), .04, 1, T(p.x, p.y, 0, rz=ang))
        ribbon(r, "Glass", offset(seg, -.55, False), [(-.05, z0 + .22), (.05, z0 + .22), (.05, 3.95), (-.05, 3.95)])
    r.finish()
    # one repeating attic bay (24x): pier, scallop, tall arched window. Front faces -Y, y=0 on the drum
    c = Asset("CrownBay")
    c.box("Limestone", (0, -.55, -14.4), (3.3, 1.5, 12.4), .08); c.box("Limestone", (0, -.95, -15.2), (2.3, 1.5, 10.8), .08); c.box("LimeShade", (0, -1.55, -15.6), (1.1, .5, 9.6), .06)
    c.box("Bronze", (0, -1.82, -15.4), (.34, .12, 8.4), .03); c.box("LimeShade", (0, -.8, -20.4), (3.9, 2.3, 1.3), .1)
    c.upright("BronzeDark", arc(1.75, 0, 180, 14, 0, -9.7), -1.95, -1.3, .06)
    for i in range(7):
        t = math.radians(12 + 26*i); c.tube("Bronze", [(0, -1.98, -9.62), (1.62*math.cos(t), -2.0, -9.68 + 1.62*math.sin(t))], [.07, .19], 6)
    c.upright("Bronze", arc(.42, 0, 180, 8, 0, -9.7), -2.15, -1.8, .05)
    X = 6.8                                                       # window centred between piers
    def win(w, z0, h): return [(X - w/2, z0), (X + w/2, z0), (X + w/2, z0 + h - w/2)] + [(X + w/2*math.cos(t), z0 + h - w/2 + w/2*math.sin(t)) for t in [math.pi*i/10 for i in range(1, 10)]] + [(X - w/2, z0 + h - w/2)]
    M = T(0, 52.0, 0) @ T(rz=0)
    def bend(col, pts, y0, y1, b): c.upright(col, pts, y0, y1, b, 1, T(0, 52, 0) @ T(rz=7.5) @ T(-X, -51.55, 0))
    bend("LimeShade", win(5.7, -19.0, 10.0), -.75, .4, .08); bend("BronzeDark", win(4.8, -18.6, 9.2), -.95, 0, .05); bend("WindowGlow", win(4.2, -18.3, 8.6), -1.03, -.6, .02)
    for x in (-1.05, 1.05, 0): c.box("Bronze", (x, -1.08, -14.6 if x else -14.2), (.16, .14, 7.4 if x else 8.2), .02, 1, T(0, 52, 0) @ T(rz=7.5) @ T(0, -51.55, 0))
    for z in (-16.4, -14.4, -12.4): c.box("Bronze", (0, -1.09, z), (4.2, .13, .16), .02, 1, T(0, 52, 0) @ T(rz=7.5) @ T(0, -51.55, 0))
    c.finish()
    # bronze fan for the terrace fascia (origin on the fascia face, z = deck top)
    f = Asset("FasciaFan"); f.upright("LimeShade", rrect(4.6, 1.75, .25, 3, 0, -1.92), -.14, .1, .05); f.upright("BronzeDark", arc(1.0, 0, 180, 12, 0, -2.55), -.24, -.1, .03)
    for i in range(5): t = math.radians(18 + 36*i); f.tube("Bronze", [(0, -.24, -2.5), (.92*math.cos(t), -.26, -2.52 + .92*math.sin(t))], [.05, .13], 6)
    for s in (-1, 1): f.box("Bronze", (s*1.62, -.2, -1.92), (.5, .14, 1.1), .04); f.box("Bronze", (s*1.2, -.2, -2.4), (.2, .14, .3), .03)
    f.finish()
    # console bracket under the projecting overlook (front -Y = outward)
    b = Asset("Bracket"); pr = [(0, -8.1), (-2.2, -8.1), (-2.9, -7.6), (-3.3, -6.9), (-5.0, -6.2), (-7.4, -5.6), (-8.8, -4.8), (-8.8, -4.2), (0, -4.2)]
    b.prism("Limestone", pr, -.75, .75, .12, 2, Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); b.prism("LimeShade", [(x*.78 - .25, z*.9 - .75) for x, z in pr], -.84, .84, .04, 1, Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
    b.finish()

def rear():
    a = Asset("RearScreen"); L = 46         # garden wall behind spawn, front -Y toward terrace once turned
    a.box("LimeShade", (0, 0, .45), (L + 1, 3.0, .9), .1, 2); a.box("Limestone", (0, .2, 4.1), (L, 1.7, 6.6), .1); a.box("StoneA", (0, .1, 7.6), (L + 1.2, 2.7, .5), .12, 2); a.box("LimeShade", (0, .1, 7.2), (L + .5, 2.2, .35), .06)
    for i in range(6):
        x = -L/2 + 1.4 + i*(L - 2.8)/5; a.box("Limestone", (x, -.55, 4.4), (2.6, 1.3, 7.6), .1); a.box("StoneA", (x, -.45, 8.35), (3.1, 2.4, .4), .1, 2); a.box("Bronze", (x, -1.24, 4.4), (.36, .12, 5.0), .03)
        a.upright("BronzeDark", arc(.95, 0, 180, 10, x, 7.1), -1.34, -1.1, .04)
        for k in range(5): t = math.radians(18 + 36*k); a.tube("Bronze", [(x, -1.36, 7.14), (x + .86*math.cos(t), -1.38, 7.14 + .86*math.sin(t))], [.04, .11], 5)
    for i in range(5):
        x = -L/2 + 1.4 + (i + .5)*(L - 2.8)/5; w, z0, h = 5.0, 1.5, 5.2
        A = lambda w, z0, h: [(x - w/2, z0), (x + w/2, z0)] + [(x + w/2*math.cos(t), z0 + h - w*.32 + w*.32*math.sin(t)) for t in [math.pi*q/12 for q in range(13)]]
        a.upright("LimeShade", A(5.6, 1.2, 5.75), -.82, -.4, .06); a.upright("BronzeDark", A(5.0, 1.45, 5.25), -.9, -.5, .04); a.upright("WindowGlow", A(4.5, 1.65, 4.85), -.95, -.8, .02)
        for dx in (-1.1, 0, 1.1): a.box("Bronze", (x + dx, -.98, 3.85 if dx else 4.05), (.14, .12, 4.4 if dx else 4.8), .02)
        for z in (2.9, 4.4): a.box("Bronze", (x, -.99, z), (4.5, .11, .14), .02)
    a.finish()
    # GO DRIFT landing: raised curb, planted cheeks, glass guard. Origin = arch origin, extends +Y
    g = Asset("DriftLanding")
    for s in (-1, 1):
        g.box("LimeShade", (s*8.1, 8.6, .35), (1.1, 11.8, .7), .08, 2); g.box("Glass", (s*8.1, 8.6, 2.35), (.1, 11.2, 3.0), 0); g.tube("Brass", [(s*8.1, 2.8, 4.1), (s*8.1, 14.4, 4.1)], .16, 8)
        for y in (2.9, 6.7, 10.5, 14.3): g.box("Bronze", (s*8.1, y, 2.35), (.3, .2, 3.4), .04)
    g.box("LimeShade", (0, 14.9, .35), (17.3, 1.1, .7), .08, 2); g.box("Glass", (0, 14.9, 2.35), (15.9, .1, 3.0), 0); g.tube("Brass", [(-8.1, 14.9, 4.1), (8.1, 14.9, 4.1)], .16, 8)
    for x in (-8.0, -4, 0, 4, 8.0): g.box("Bronze", (x, 14.9, 2.35), (.2, .3, 3.4), .04)
    g.prism("InkSoft", rrect(14.6, 11.2, .8, 4, 0, 8.4), .0, .05, 0)
    for k in range(3): z = 4.2 + k*3.0; g.prism("Yellow", [(-2.6, z), (0, z + 1.5), (2.6, z), (2.6, z + .8), (0, z + 2.3), (-2.6, z + .8)], .03, .085, 0)
    g.finish()
def build(): paving(); crown(); rear()
