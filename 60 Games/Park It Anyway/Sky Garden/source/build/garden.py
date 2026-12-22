from lib import *
def blossoms(a, blobs, count, seed, rmin, rmax, avoid=None, up_bias=.15):
    rnd = random.Random(seed); tot = sum(b[1]**2 for b in blobs)
    for bi, (c, r, sq) in enumerate(blobs):
        n = round(count * r*r / tot)
        for i in range(n):
            # even spiral cover with jitter
            z = 1 - 2*(i + .5)/n; t = i*2.39996 + bi; k = math.sqrt(max(0, 1 - z*z))
            d = Vector((k*math.cos(t), k*math.sin(t), z)) + Vector([rnd.uniform(-.16, .16) for _ in range(3)]); d.normalize()
            p = Vector(c) + Vector((d.x*r*sq[0], d.y*r*sq[1], d.z*r*sq[2]))*rnd.uniform(.97, 1.1)
            if any((p - Vector(c2)).length < r2*.8 for j, (c2, r2, _) in enumerate(blobs) if j != bi): continue
            nn = Vector((d.x, d.y, d.z + up_bias)) + Vector([rnd.uniform(-.3, .3) for _ in range(3)])
            w = rnd.random() + (.25 if d.z > .2 else -.25)
            col = "PinkLight" if w > .72 else "Pink" if w > .12 else "PinkDeep"
            a.flower(col, aim(nn, rnd.uniform(0, 6.28), p), rnd.uniform(rmin, rmax), rnd.uniform(.2, .42))
def tree():
    a = Asset("Tree"); V = Vector
    def limb(pts, r0, r1, n=10, col="Bark"):
        m = len(pts); # smooth with catmull-rom
        P = [V(p) for p in pts]; P = [P[0]*2 - P[1]] + P + [P[-1]*2 - P[-2]]; out = []; rad = []
        for i in range(1, len(P)-2):
            for k in range(5):
                t = k/5; p0, p1, p2, p3 = P[i-1:i+3]
                out.append(.5*((2*p1) + (p2-p0)*t + (2*p0-5*p1+4*p2-p3)*t*t + (3*p1-p0-3*p2+p3)*t**3)); rad.append(r0 + (r1-r0)*((i-1+t)/(m-1))**.8)
        out.append(P[-2]); rad.append(r1); a.tube(col, out, rad, n)
    # trunk leans toward the terrace (+X), then forks
    limb([(0, 0, -.6), (.1, 0, 1.2), (.75, .2, 4.2), (1.0, .1, 7.2), (2.6, .2, 10.2)], 1.75, 1.0, 14)
    for ang in range(0, 360, 51):  # root flare
        c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang)); limb([(c*.9, s*.9, 1.9), (c*1.7, s*1.7, .7), (c*3.0, s*3.0, -.35)], .55, .16, 7)
    for k in range(9):             # bark ridges
        t = k*.7; c, s = math.cos(t), math.sin(t)
        limb([(.1 + c*1.38, s*1.38, .8), (.7 + c*1.2, .2 + s*1.2, 4.0), (.98 + c*1.02, .1 + s*1.02, 7.0), (2.3 + c*.8, .2 + s*.8, 9.6)], .16, .08, 5, "BarkDark")
    forks = [
        ([(2.3, .2, 9.6), (5.4, -1.0, 12.8), (9.2, -2.6, 14.8), (12.6, -3.4, 15.6)], .85, .3),
        ([(1.2, .1, 7.6), (-1.8, .8, 11.2), (-5.6, 1.6, 14.0), (-9.4, 1.2, 15.4)], .8, .28),
        ([(2.4, .2, 10.0), (2.8, 2.6, 14.2), (2.2, 5.4, 17.2), (1.6, 8.4, 18.6)], .75, .26),
        ([(2.5, .2, 10.1), (2.6, -1.4, 14.6), (1.4, -4.4, 17.6), (-.6, -7.6, 18.2)], .7, .24),
        ([(2.4, .3, 10.4), (3.0, .8, 15.0), (3.4, .6, 19.5)], .62, .25),
        ([(6.6, -1.5, 13.6), (8.2, 1.4, 16.2), (9.6, 3.8, 17.6)], .4, .16), ([(-4.4, 1.4, 13.2), (-6.2, -1.8, 15.6), (-7.4, -4.4, 16.6)], .4, .16),
        ([(-3.2, 1.1, 12.3), (-4.4, 4.0, 15.4), (-5.2, 6.8, 16.8)], .4, .15), ([(4.4, -.6, 11.9), (6.2, -3.8, 13.6), (7.6, -6.6, 14.6)], .42, .16)]
    for p, r0, r1 in forks: limb(p, r0, r1, 9)
    blobs = [((12.2, -3.4, 16.6), 3.5, (1.15, 1, .78)), ((8.6, -2.6, 18.2), 3.9, (1.1, 1, .8)), ((9.6, 3.9, 18.8), 3.7, (1.05, 1.05, .8)), ((7.8, -7.2, 15.8), 3.2, (1.1, 1.1, .75)),
             ((3.4, .4, 21.6), 4.7, (1.15, 1.1, .8)), ((1.4, 8.4, 19.8), 3.9, (1.1, 1.05, .8)), ((-.6, -7.4, 19.4), 4.0, (1.1, 1.05, .8)), ((-3.6, .6, 19.4), 4.2, (1.1, 1.1, .8)),
             ((-9.2, 1.2, 16.8), 3.7, (1.1, 1.1, .8)), ((-7.4, -4.8, 17.4), 3.3, (1.1, 1.05, .8)), ((-5.4, 6.8, 18.0), 3.4, (1.05, 1.1, .8)), ((5.0, 4.8, 20.4), 3.5, (1.1, 1, .8)), ((4.2, -4.6, 20.0), 3.6, (1.1, 1, .8))]
    for i, (c, r, sq) in enumerate(blobs):
        a.blob("PinkShade" if i % 3 == 0 else "PinkDeep", c, r*.9, 2, .16, i+1, sq)
    blossoms(a, blobs, 980, 5, .78, 1.22)
    rnd = random.Random(9)   # sparse twigs with hanging clusters near the edges
    for (x, y, z) in ((14.8, -4.6, 14.4), (12.6, 1.2, 15.4), (10.2, -9.2, 14.0), (6.4, -9.4, 14.6), (-12.2, 2.6, 15.0), (-10.4, -6.4, 15.4), (-7.6, 9.4, 15.8), (2.2, 12.0, 17.2), (-1.4, -11.2, 16.8), (5.6, -2.2, 12.9), (12.6, 6.6, 16.6)):
        n = min(blobs, key=lambda b: (V(b[0]) - V((x, y, z))).length)[0]; e = V((x, y, z)); s = e.lerp(V(n), .45)
        a.tube("BarkDark", [s, e.lerp(s, .5) + V((0, 0, .25)), e], [.12, .09, .05], 5)
        for k in range(7):
            d = V((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(-.1, .8))).normalized(); a.flower(rnd.choice(("Pink", "PinkLight", "PinkDeep")), aim(d, k, e + d*.42), rnd.uniform(.62, .9), .35)
    a.finish(40)

def bench():
    a = Asset("TreeBench"); seg = 72
    a.lathe("Limestone", [(8.0, 0), (8.0, .25), (7.72, .4), (7.6, 2.3), (7.6, 2.34)], seg)
    a.lathe("LimeShade", [(8.06, .5), (7.86, .62)], seg)
    ring = lambda ri, ro: None
    def annulus(col, ri, ro, z0, z1, n=seg, a0=0, a1=360):
        full = a1 - a0 >= 360; m = n
        for i in range(m):
            pass
        bm = bmesh.new(); rows = []
        for i in range(n + (0 if full else 1)):
            t = math.radians(a0 + (a1-a0)*i/n); c, s = math.cos(t), math.sin(t)
            rows.append([bm.verts.new((r*c, r*s, z)) for r, z in ((ri, z0), (ro, z0), (ro, z1 - .08), (ro - .08, z1), (ri + .08, z1), (ri, z1 - .08))])
        k = len(rows)
        for i in range(k if full else k-1):
            p, q = rows[i], rows[(i+1) % k]
            for j in range(6): bm.faces.new((p[j], q[j], q[(j+1) % 6], p[(j+1) % 6]))
        if not full: bm.faces.new(rows[0]); bm.faces.new(rows[-1][::-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); a._add(col, bm)
    annulus("LimeShade", 6.7, 8.15, 2.34, 2.72)                      # planter coping
    a.lathe("Soil", [(6.75, 2.42), (4.0, 2.62), (0, 2.82)], 32)
    # horseshoe bench: open on the wall side (away from the terrace)
    A0, A1 = -150, 150; annulus("BronzeDark", 8.3, 8.6, 1.28, 1.5, 60, A0, A1); annulus("BronzeDark", 10.3, 10.6, 1.28, 1.5, 60, A0, A1)
    n = 96
    for i in range(n):                                              # individually spaced boards
        t = A0 + (A1 - A0)*(i + .5)/n; g = math.radians((A1 - A0)/n)
        w0, w1 = 8.2*g - .07, 10.85*g - .07
        a.prism(("Wood", "WoodLight", "Wood", "WoodDark" if i % 9 == 4 else "WoodLight")[i % 4], [(8.2, -w0/2), (10.85, -w1/2), (10.85, w1/2), (8.2, w0/2)], 1.5, 1.72, .035, 1, T(rz=t))
    annulus("WoodDark", 10.62, 10.86, 1.12, 1.46, 60, A0 + .5, A1 - .5)   # apron lip
    for i in range(11):
        t = A0 + 6 + (A1 - A0 - 12)*i/10; M = T(rz=t)
        a.box("BronzeDark", (9.45, 0, 1.22), (2.3, .22, .16), .03, 1, M); a.box("BronzeDark", (10.15, 0, .62), (.24, .24, 1.2), .04, 1, M); a.box("BronzeDark", (10.15, 0, .05), (.55, .5, .1), .03, 1, M)
    # planting at the tree's feet
    rnd = random.Random(3)
    for k in range(26):
        t = rnd.uniform(0, 6.28); r = rnd.uniform(4.0, 6.2); leafy(a, r*math.cos(t), r*math.sin(t), 2.55, rnd, .95, flowers=2)
    a.finish()

def leafy(a, x, y, z, rnd, k=1, flowers=2, palette=("Pink", "PinkLight", "White"), droop=0):
    n = 9
    for i in range(n):
        t = i*2.39996 + rnd.uniform(-.3, .3); pitch = rnd.uniform(-70, -18) + droop
        a.leaf(rnd.choice(("Leaf", "LeafDark", "Leaf", "LeafLight")), T(x + rnd.uniform(-.15, .15), y + rnd.uniform(-.15, .15), z, rz=math.degrees(t)) @ T(ry=pitch), rnd.uniform(.85, 1.35)*k, rnd.uniform(.42, .62)*k)
    for i in range(flowers):
        t = rnd.uniform(0, 6.28); rr = rnd.uniform(.1, .7)*k; d = Vector((math.cos(t)*.7, math.sin(t)*.7, 1)); h = z + rnd.uniform(.7, 1.15)*k
        a.flower(rnd.choice(palette), aim(d, t, (x + rr*math.cos(t), y + rr*math.sin(t), h)), rnd.uniform(.42, .62)*k, .3)

def planters():
    for name, seed, pal in (("FlowersPink", 1, ("Pink", "PinkLight", "PinkDeep", "Pink", "White")), ("FlowersWhite", 2, ("White", "White", "PinkLight", "Stamen", "White"))):
        a = Asset(name); rnd = random.Random(seed)         # bed module 4.0 x 2.0, origin at soil height
        a.blob("LeafDark", (0, 0, .05), 1.0, 2, .2, seed, (1.9, .92, .55))
        for i in range(15):
            leafy(a, (i % 5 - 2)*.82 + rnd.uniform(-.2, .2), (i//5 - 1)*.62 + rnd.uniform(-.12, .12), .3, rnd, .82, 2, pal)
        a.finish()
    a = Asset("Trailing"); rnd = random.Random(8)          # hangs down the FRONT (-Y) face from z=0
    for s in range(7):
        x = -1.5 + s*.5 + rnd.uniform(-.12, .12); L = rnd.uniform(1.5, 3.6); y0 = -.15; pts = []
        for k in range(8):
            f = k/7; pts.append((x + .16*math.sin(k*1.3 + s), y0 - .28*math.sin(min(1, f*3)*1.57) - .05*math.sin(k*2 + s), .22*(1 - f*4) if f < .25 else -(f - .25)/.75*L))
        a.tube("LeafDark", pts, .045, 4)
        for k in range(1, 8):
            for sd in (-1, 1):
                p = pts[k]; a.leaf(rnd.choice(("Leaf", "LeafDark", "LeafLight")), T(*p, rz=-90 + sd*rnd.uniform(35, 75)) @ T(ry=rnd.uniform(18, 60)), rnd.uniform(.4, .62), rnd.uniform(.26, .36))
        if s % 2 == 0: a.flower("PinkLight", aim((0, -1, .3), s, (pts[4][0], pts[4][1] - .14, pts[4][2])), .3, .3)
    a.finish()
    # stone planter boxes: long, short and a corner pier for a lantern
    for name, w, d, h in (("PlanterLong", 9.0, 3.2, 2.3), ("PlanterShort", 5.0, 3.2, 2.9)):
        a = Asset(name)
        a.box("LimeShade", (0, 0, .2), (w + .3, d + .3, .4), .08, 2); a.box("Limestone", (0, 0, h/2 + .1), (w, d, h - .4), .06)
        for y in (-1, 1): 
            for i in range(round(w/2.2)):
                x = -w/2 + w*(i + .5)/round(w/2.2); a.upright("LimeShade", rrect(w/round(w/2.2) - .45, h - 1.25, .14, 2, x, h/2 + .08), y*(d/2 + .02) - .09, y*(d/2 + .02) + .09, .03)
        t = .42
        for y in (-1, 1): a.box("StoneA", (0, y*(d/2 - t/2 + .1), h - .02), (w + .36, t + .2, .34), .08, 2)
        for x in (-1, 1): a.box("StoneA", (x*(w/2 - t/2 + .1), 0, h - .021), (t + .2, d - .3, .33), .06, 1)
        a.box("Soil", (0, 0, h - .3), (w - .6, d - .6, .2), .02); a.finish()
    a = Asset("Pier")
    a.box("LimeShade", (0, 0, .25), (3.1, 3.1, .5), .1, 2); a.box("Limestone", (0, 0, 1.95), (2.6, 2.6, 3.1), .1, 2)
    for r in range(4): a.upright("LimeShade", rrect(1.6, 2.1, .2, 3, 0, 1.95), -1.42, -1.28, .04, 1, T(rz=90*r))
    a.box("LimeShade", (0, 0, 3.55), (2.9, 2.9, .22), .06); a.box("StoneA", (0, 0, 3.82), (3.25, 3.25, .34), .1, 2); a.finish()
    a = Asset("Lantern")                                    # 2.6 high
    a.box("BronzeDark", (0, 0, .09), (1.15, 1.15, .18), .05, 2); a.box("BronzeDark", (0, 0, .24), (.9, .9, .14), .04)
    a.box("WarmLight", (0, 0, .92), (.62, .62, 1.05), .08, 1, taper=1.08)
    for sx in (-1, 1):
        for sy in (-1, 1): a.tube("Bronze", [(sx*.36, sy*.36, .28), (sx*.42, sy*.42, 1.55)], .055, 5)
    for r in range(4): a.box("Bronze", (0, -.42, .95), (.78, .05, .06), .01, 1, T(rz=90*r)); a.box("Bronze", (0, -.41, .95), (.05, .05, 1.2), .01, 1, T(rz=90*r))
    a.loft("BronzeDark", [(z, rrect(w, w, .1, 2)) for z, w in ((1.52, 1.18), (1.62, 1.2), (1.86, .72), (2.06, .44), (2.16, .34))])
    a.lathe("Bronze", [(.1, 2.14), (.17, 2.24), (.1, 2.34)], 10); a.tube("Bronze", [(.2*math.cos(t), 0, 2.48 + .2*math.sin(t)) for t in [2*math.pi*i/14 for i in range(14)]], .04, 5, closed=True)
    a.finish()
    a = Asset("PalmPot"); rnd = random.Random(4)
    a.lathe("White", [(.75, 0), (.9, .12), (1.08, 1.5), (1.15, 1.95), (1.22, 2.0), (1.22, 2.2), (1.0, 2.2), (.98, 2.02), (0, 2.02)], 24); a.lathe("Soil", [(.98, 2.03), (0, 2.1)], 16)
    for i in range(16):
        t = i*137.5; lean = 12 + (i/16)*52; L = 3.5 - i*.07; w = .72
        bm = bmesh.new(); rows = []
        for k in range(6):
            f = k/5; ang = math.radians(lean*(.35 + .9*f)); x = L*f*math.sin(ang); z = L*f*math.cos(ang)*.98; ww = w*math.sin(math.pi*(.12 + .88*f)**.8)*.5 + .015
            rows.append([bm.verts.new((x, -ww, z + .1*ww)), bm.verts.new((x + .03, 0, z - .06)), bm.verts.new((x, ww, z + .1*ww)), bm.verts.new((x - .05, 0, z + .0))])
        for p, q in zip(rows, rows[1:]):
            for j in range(4): bm.faces.new((p[j], p[(j+1) % 4], q[(j+1) % 4], q[j]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); a._add(("Leaf", "LeafDark", "LeafLight")[i % 3], bm, T(0, 0, 2.0, rz=t))
    a.finish()

def cafe():
    a = Asset("CafeSet")
    # parasol: 12 gores with real thickness, scalloped valance; origin at table centre
    N = 12; R = 4.7
    for i in range(N):
        a0, a1 = 2*math.pi*i/N, 2*math.pi*(i+1)/N; col = "Pink" if i % 2 == 0 else "White"; bm = bmesh.new()
        prof = [(.12, 9.55), (1.4, 9.2), (2.9, 8.55), (R, 7.55)]
        def pt(r, z, t, sag=0): return bm.verts.new((r*math.cos(t), r*math.sin(t), z - sag))
        K = 4; g = []
        for off in (0, -.09):
            g.append([[pt(r*(1 - .035*math.sin(math.pi*k/K)*(j/3)), z + off, a0 + (a1-a0)*k/K, .12*math.sin(math.pi*k/K)*(j/3)) for k in range(K+1)] for j, (r, z) in enumerate(prof)])
        for s, G in enumerate(g):
            for j in range(3):
                for k in range(K):
                    f = (G[j][k], G[j+1][k], G[j+1][k+1], G[j][k+1]); bm.faces.new(f if s == 0 else f[::-1])
        lo = []
        for s in (0, 1):   # valance scallop
            row = [pt((R - .02 - .07*s)*(1 - .035*math.sin(math.pi*k/K)), 7.55 - .45 - .28*math.sin(math.pi*k/K), a0 + (a1-a0)*k/K, 0) for k in range(K+1)]; lo.append(row)
        for k in range(K):
            bm.faces.new((g[0][3][k], lo[0][k], lo[0][k+1], g[0][3][k+1])); bm.faces.new((g[1][3][k], g[1][3][k+1], lo[1][k+1], lo[1][k])); bm.faces.new((lo[0][k], lo[1][k], lo[1][k+1], lo[0][k+1]))
        a._add(col, bm)
        a.tube("Brass", [(.15, 0, 9.36), (1.4, 0, 9.0), (2.9, 0, 8.36), (R - .15, 0, 7.4)], .035, 4, T(rz=360*i/N))
    a.lathe("Brass", [(.14, 9.5), (.2, 9.62), (.1, 9.75), (.17, 9.9), (0, 10.08)], 10)
    a.tube("WoodLight", [(0, 0, .3), (0, 0, 9.5)], .11, 10); a.lathe("BronzeDark", [(1.35, 0), (1.35, .14), (1.1, .26), (.35, .34), (.2, .7), (0, .7)], 24)
    a.lathe("Marble", [(1.9, 2.72), (1.98, 2.8), (1.98, 2.9), (1.92, 2.96), (0, 2.96)], 32); a.lathe("Brass", [(1.93, 2.62), (1.93, 2.73)], 32)
    a.lathe("BronzeDark", [(.32, .6), (.17, 1.0), (.17, 2.2), (.5, 2.64), (0, 2.64)], 14)
    # cups, vase
    for x, y in ((-.95, -.35), (.9, .45)):
        a.lathe("White", [(.42, 0), (.44, .05), (.2, .06)], 16, T(x, y, 2.96)); a.lathe("White", [(.17, .06), (.24, .2), (.25, .44), (.21, .44), (.2, .36), (0, .36)], 14, T(x, y, 2.96)); a.lathe("BronzeDark", [(.2, .37), (0, .375)], 10, T(x, y, 2.96))
        a.tube("White", [(x + .24, y, 3.3), (x + .4, y, 3.26), (x + .38, y, 3.12), (x + .23, y, 3.1)], .035, 5)
    a.lathe("Mint", [(.14, 0), (.24, .14), (.2, .36), (.12, .5), (.15, .56), (0, .5)], 12, T(.1, -.75, 2.96))
    rnd = random.Random(2)
    for k in range(6): t = k*1.05; a.flower(rnd.choice(("Pink", "PinkLight", "PinkDeep")), aim((math.cos(t)*.8, math.sin(t)*.8, 1), t, (.1 + .22*math.cos(t), -.75 + .22*math.sin(t), 3.85 + .1*(k % 2))), .26, .3)
    for k in range(5): a.tube("Leaf", [(.1, -.75, 3.4), (.1 + .2*math.cos(k*1.05), -.75 + .2*math.sin(k*1.05), 3.84)], .02, 4)
    # rattan chairs
    for ang in (200, 20):
        M = T(rz=ang) @ T(3.05, 0, 0, rz=-90)          # chair front (-Y local) faces the table... rotated below
        M = T(rz=ang) @ T(3.1, 0, 0, rz=-90)
        a.prism("WoodLight", rrect(1.95, 1.85, .7, 6), 1.62, 1.8, .06, 1, M); a.tube("Rattan", [(x, y, 1.66) for x, y in rrect(2.05, 1.95, .75, 5)], .09, 6, M, closed=True)
        a.prism("White", rrect(1.65, 1.55, .6, 6), 1.8, 1.98, .08, 2, M)
        for sx in (-1, 1):
            a.tube("Rattan", [(sx*.72, -.7, 1.62), (sx*.86, -.86, 0)], .08, 6, M); a.tube("Rattan", [(sx*.72, .7, 1.62), (sx*.88, .95, 0)], .08, 6, M); a.tube("Rattan", [(sx*.79, -.78, .7), (sx*.8, .82, .7)], .05, 5, M)
        back = [(1.02*math.cos(t), .15 + .95*math.sin(t)*(1 if math.sin(t) > 0 else 0), 1.75 + 1.9*(math.sin(t) if math.sin(t) > 0 else 0)**.6) for t in [math.pi*i/14 for i in range(15)]]
        back = [(1.02, -.55, 1.7), (1.05, -.5, 2.45), (1.03, 0, 2.62), (.95, .55, 2.95), (.7, .92, 3.6), (.3, 1.08, 3.92), (-.3, 1.08, 3.92), (-.7, .92, 3.6), (-.95, .55, 2.95), (-1.03, 0, 2.62), (-1.05, -.5, 2.45), (-1.02, -.55, 1.7)]
        a.tube("Rattan", back, .1, 7, M)
        for x in (-.6, -.3, 0, .3, .6): a.tube("Rattan", [(x*.95, .82, 1.75), (x, .98, 2.8), (x*.95, 1.06 - abs(x)*.12, 3.86 - abs(x)*.45)], .045, 4, M)
        for z in (2.3, 2.85): a.tube("Rattan", [(-.92, .55, z), (-.5, .92, z), (0, 1.0, z), (.5, .92, z), (.92, .55, z)], .045, 4, M)
    a.finish(38)
    # brass viewer: pedestal, yoke, twin barrels; front (eyepieces) at -Y
    v = Asset("Viewer")
    v.lathe("Brass", [(.95, 0), (.95, .16), (.8, .26), (.72, .5), (.42, .7), (.34, 1.0), (.3, 2.6), (.4, 2.72), (.4, 2.86), (.26, 2.95), (.26, 3.3)], 24); v.lathe("BronzeDark", [(1.05, -.02), (1.05, .06)], 24)
    v.box("BronzeDark", (0, -.34, 1.85), (.42, .12, .8), .04, 2); v.box("Brass", (0, -.42, 1.95), (.26, .05, .3), .02)
    v.tube("Brass", [(-.98, 0, 4.0), (-.9, 0, 3.5), (0, 0, 3.24), (.9, 0, 3.5), (.98, 0, 4.0)], .11, 8)
    B = T(0, 0, 4.05, rx=6)
    for s in (-1, 1):
        q = B @ T(s*.44, 0, 0, rx=-90)
        v.lathe("Brass", [(.3, -.95), (.34, -.9), (.34, -.62), (.4, -.5), (.44, .1), (.5, .75), (.54, .95), (.54, 1.08), (.46, 1.08), (.44, 1.0), (0, 1.0)], 20, q)
        v.lathe("CarGlass", [(.43, 1.01), (0, 1.09)], 18, q); v.lathe("Ink", [(.0, -1.12), (.24, -1.1), (.3, -.94), (.3, -.9)], 16, q); v.lathe("ScreenBlue", [(0, -1.15), (.15, -1.13), (.15, -1.1)], 12, q)
        v.lathe("BronzeDark", [(.455, .0), (.455, .1)], 20, q); v.lathe("Brass", [(.17, -.1), (.17, .1), (0, .12)], 12, T(s*1.0, 0, 4.0, ry=s*90))
    v.box("Brass", (0, .1, 4.05), (.5, 1.0, .5), .12, 2, None); v.finish()

def nook():
    a = Asset("GardenBench")      # paired seat for the quiet side, front -Y, 6.4 wide
    for i in range(5): a.box(("Wood", "WoodLight")[i % 2], (0, -.98 + i*.46, 1.68), (6.4, .4, .2), .05, 1)
    for i in range(4): a.box(("WoodLight", "Wood")[i % 2], (0, 1.12 + i*.09, 2.35 + i*.46), (6.4, .18, .4), .05, 1, T(rx=0))
    for s in (-1, 1):
        x = s*2.75
        a.tube("BronzeDark", [(x, -1.05, 1.55), (x, 1.0, 1.55)], .1, 6); a.tube("BronzeDark", [(x, -.95, 0), (x, -.9, 1.5)], .1, 6); a.tube("BronzeDark", [(x, 1.35, 0), (x, 1.05, 1.5), (x, 1.3, 2.7), (x, 1.52, 3.95)], .1, 6)
        a.tube("BronzeDark", [(x, -.95, 1.5), (x, -1.0, 2.5), (x, -.7, 2.72), (x, 1.2, 2.72)], .09, 6); a.box("WoodDark", (x, .1, 2.82), (.34, 1.9, .12), .04)
        for y in (-.95, 1.35): a.box("BronzeDark", (x, y, .05), (.45, .5, .1), .03)
    a.finish()
def build():
    tree(); bench(); planters(); cafe(); nook()
