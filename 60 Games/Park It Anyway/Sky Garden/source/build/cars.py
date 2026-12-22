from lib import *
def build():
    a = Asset("Cars")
    # --- plinth + bulging counter
    a.prism("LimeShade", rrect(15.2, 8.2, 3.2, 8), 0, .35, .1, 2)
    a.prism("MintDeep", rrect(14.6, 7.6, 3.0, 8), .35, .8, .06)
    base = rrect(14.3, 7.3, 2.9, 8)
    prof = [(.8, .955), (1.05, .985), (1.4, 1.005), (1.8, 1.012), (2.2, 1.0), (2.55, .975), (2.8, .955)]
    a.loft("Mint", [(z, scale2(base, k)) for z, k in prof])
    for z, k in ((1.0, 1.0), (2.45, 1.0)):       # narrow cream trims hugging the bulge
        a.prism("Vanilla", scale2(base, k + .008), z, z + .14, .04)
    # fluted cream panels on the front face
    for i in range(7):
        x = -3.9 + i*1.3
        a.box("Vanilla", (x, -3.69, 1.78), (.5, .12, 1.0), .05, 2)
    a.prism("WoodLight", rrect(15.4, 8.4, 3.3, 8), 2.8, 3.02, .06)
    a.prism("Vanilla", rrect(15.9, 8.9, 3.5, 8), 3.02, 3.3, .1, 2)
    # --- cabinet (recessed) + side wings
    a.prism("Mint", rrect(13.4, 3.4, 1.1, 6, 0, 1.75), 3.3, 8.7, .05)
    a.prism("Vanilla", rrect(10.6, .3, .1, 2, 0, -.02), 3.3, 8.5, .05)             # cream back wall
    a.upright("MintDeep", rrect(7.6, 4.3, .7, 5, 0, 5.95), -.42, -.1, .1, 2)         # frame
    a.upright("GreenInset", rrect(6.8, 3.5, .45, 5, 0, 5.95), -.5, -.36, .05)
    a.upright("Navy", rrect(6.1, 2.85, .3, 4, 0, 5.95), -.62, -.46, .03)
    # vehicle silhouette on the display (raised line art)
    body = [(-2.0, 5.35), (2.05, 5.35), (2.1, 5.75), (1.75, 6.0), (1.05, 6.1), (.55, 6.68), (-.75, 6.7), (-1.25, 6.12), (-1.95, 5.98), (-2.1, 5.7)]
    a.upright("ScreenLine", body, -.74, -.55, .03)
    for p in ([(.42, 6.55), (.82, 6.12), (.0, 6.12), (.0, 6.55)], [(-.68, 6.57), (-.14, 6.57), (-.14, 6.12), (-1.0, 6.12)]):
        a.upright("Navy", p, -.84, -.7, .01)
    for x in (-1.2, 1.2):
        a.upright("Navy", circle(.46, 16, x, 5.35), -.84, -.7, .01); a.upright("ScreenLine", circle(.32, 16, x, 5.35), -.94, -.8, .01)
    # tapered front supports, flowing into canopy
    for s in (-1, 1):
        a.loft("Mint", [(z, [(px + s*(6.35 - off), py - 2.2 + off*.5) for px, py in rrect(w, d, .45, 5)]) for z, w, d, off in
               ((3.3, 1.5, 2.6, 0), (4.2, 1.2, 2.1, .05), (6.0, 1.05, 1.8, .05), (7.6, 1.3, 2.3, 0), (8.7, 1.9, 3.2, -.1))])
        a.loft("Vanilla", [(z, [(s*6.3 + u, -2.175 - d/2 + v) for u, v in ((-.17, -.11), (.17, -.11), (.17, .3), (-.17, .3))]) for z, d in ((4.15, 2.12), (4.2, 2.1), (6.0, 1.8), (6.9, 2.05), (6.95, 2.06))])
    # --- toy shelf on the left inside, sample shelf right
    for s in (-1, 1):
        a.box("WoodLight", (s*4.72, -.55, 4.55), (1.5, 1.0, .14), .04)
        a.box("WoodLight", (s*4.72, -.55, 6.15), (1.5, 1.0, .14), .04)
    def toy(col, x, y, z, k, kind, rz):
        M = T(x, y, z, rz=rz, s=k)
        if kind == "van":
            a.box(col, (0, 0, .62), (1.9, .95, .8), .14, 2, M); a.box("CarGlass", (.77, 0, .82), (.5, 1.07, .3), .04, 1, M); a.box("Vanilla", (0, 0, .5), (2.0, 1.03, .12), .02, 1, M)
        elif kind == "bus":
            a.box(col, (0, 0, .7), (2.5, .9, 1.0), .12, 2, M); a.box("CarGlass", (0, 0, .92), (2.2, 1.02, .32), .03, 1, M); a.box("Ink", (0, 0, .5), (2.58, .98, .07), .02, 1, M)
        else:
            a.box(col, (0, 0, .42), (1.9, .92, .4), .14, 2, M); a.box("CarGlass", (-.1, 0, .75), (1.0, .78, .36), .12, 2, M); a.box(col, (-.1, 0, .92), (.8, .7, .06), .02, 1, M)
        for sx in (-.6, .6):
            for sy in (-.47, .47): a.lathe("Tyre", [(.24, -.08), (.24, .08)], 10, M @ T(sx*(1.25 if kind == "bus" else 1), sy, .24, rx=90))
    toy("Red", -4.72, -.6, 4.62, .62, "car", -18); toy("ToyYellow", -4.72, -.6, 6.22, .5, "bus", 8)
    toy("ToyBlue", 4.72, -.6, 4.62, .6, "van", 16); toy("Vanilla", 4.72, -.6, 6.22, .6, "car", -12)
    toy("ToyYellow", -1.0, -2.55, 3.3, .72, "van", 20); toy("Coral", 1.3, -2.6, 3.3, .66, "car", -14)
    # angled terminals on the counter
    for s in (-1, 1):
        M = T(s*3.75, -2.7, 3.3, rz=-s*14)
        a.prism("Ink", rrect(1.0, .8, .2, 4), 0, .12, .03, 1, M)
        a.box("InkSoft", (0, .05, .42), (.26, .3, .6), .06, 1, M)
        S = M @ T(0, -.08, .82, rx=-28)
        a.box("Ink", (0, 0, 0), (1.55, .18, 1.0), .07, 2, S); a.box("ScreenBlue", (0, -.13, 0), (1.32, .1, .78), .015, 1, S)
        a.box("ScreenLine", (-.2, -.21, .16), (.7, .1, .1), .005, 1, S); a.box("ScreenLine", (-.33, -.21, -.08), (.44, .1, .1), .005, 1, S)
    # --- canopy, two rounded tiers
    can = rrect(17.0, 10.2, 4.2, 9, 0, -.25)
    a.loft("Mint", [(z, [(x*k, y*k) for x, y in can]) for z, k in ((8.7, .86), (8.85, .93), (9.05, .955), (9.2, .955))])
    a.loft("Vanilla", [(z, [(x*k, y*k) for x, y in can]) for z, k in ((9.2, .975), (9.27, .995), (9.75, .998), (9.86, .98))])
    a.loft("Mint", [(z, [(x*k, y*k) for x, y in can]) for z, k in ((9.86, .945), (10.25, .93), (10.42, .905), (10.5, .87))])
    a.prism("MintDeep", rrect(9.4, 5.4, 2.6, 8, 0, .6), 10.5, 10.75, .1, 2)          # raised car stage
    a.prism("Vanilla", rrect(8.4, 4.6, 2.2, 8, 0, .6), 10.75, 10.88, .05)
    for x in (-3.6, 0, 3.6):                                                      # lit lozenges under the lip
        a.prism("Vanilla", rrect(2.3, .8, .4, 5, x, -3.1), 8.58, 8.76, .04); a.prism("WarmLight", rrect(1.9, .46, .23, 5, x, -3.1), 8.5, 8.6, .03)
    # --- pill sign
    a.upright("Mint", rrect(8.6, 2.9, 1.42, 9, 0, 10.55), -6.1, -4.6, .22, 3)
    a.upright("Vanilla", rrect(7.9, 2.24, 1.1, 9, 0, 10.55), -6.2, -6.0, .06)
    a.upright("GreenInset", rrect(7.5, 1.86, .92, 9, 0, 10.55), -6.32, -6.12, .04)
    a.text("Vanilla", "CARS", 2.12, .2, T(0, -6.42, 10.55), spacing=1.06, bevel=.03)
    for s in (-1, 1): a.box("MintDeep", (s*2.4, -4.4, 9.9), (.9, 1.2, .9), .15, 2)
    # --- finished back + sides
    a.upright("Vanilla", rrect(4.2, 4.7, .5, 5, -2.6, 5.75), 3.4, 3.62, .06); a.upright("MintDeep", rrect(3.7, 4.2, .35, 5, -2.6, 5.75), 3.5, 3.74, .05)
    a.lathe("Brass", [(.13, 0), (.16, .1), (.1, .2), (0, .22)], 10, T(-1.15, 3.72, 5.6, rx=-90))
    a.upright("GreenInset", rrect(3.9, 2.0, .3, 4, 2.9, 6.7), 3.4, 3.6, .04)
    for i in range(5): a.box("Vanilla", (2.9, 3.64, 5.98 + i*.36), (3.5, .16, .15), .04)
    a.upright("Vanilla", rrect(3.9, .5, .2, 4, 2.9, 4.6), 3.4, 3.62, .05)
    a.finish()

    # ------------- display car (pivot at its visual centre, nose toward +X) -------------
    c = Asset("DisplayCar")
    L, W = 6.0, 2.7
    # body: stations along X, each a rounded cross-section
    def sec(x, w, zb, zt, r=.28, tuck=.86):
        n = []; hw = w/2
        n += [(x, -hw*tuck, zb), (x, hw*tuck, zb), (x, hw, zb + .22), (x, hw*1.02, (zb+zt)/2 + .02), (x, hw*.97, zt - .2), (x, hw*.82, zt - .03), (x, hw*.4, zt + .03), (x, 0, zt + .045), (x, -hw*.4, zt + .03), (x, -hw*.82, zt - .03), (x, -hw*.97, zt - .2), (x, -hw*1.02, (zb+zt)/2 + .02), (x, -hw, zb + .22)]
        return n
    st = [(-3.0, 1.95, .52, 1.12), (-2.9, 2.35, .42, 1.3), (-2.45, 2.62, .36, 1.42), (-1.9, 2.7, .34, 1.4), (-1.2, 2.6, .32, 1.3), (-.4, 2.5, .32, 1.2), (.5, 2.52, .32, 1.16), (1.2, 2.62, .32, 1.16), (1.9, 2.68, .32, 1.1), (2.45, 2.5, .34, .96), (2.85, 2.1, .38, .8), (3.02, 1.6, .44, .68)]
    def skin(col, secs):
        bm = bmesh.new(); R = [[bm.verts.new(p) for p in s] for s in secs]; n = len(R[0])
        for p, q in zip(R, R[1:]):
            for i in range(n): bm.faces.new((p[i], p[(i+1) % n], q[(i+1) % n], q[i]))
        bm.faces.new(R[0][::-1]); bm.faces.new(R[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); c._add(col, bm)
    skin("Red", [sec(*s) for s in st])
    def cab(x, w, z0, z1, wt):
        return [(x, -w/2, z0), (x, w/2, z0), (x, w/2*.985, z0 + (z1-z0)*.35), (x, wt/2, z1 - .06), (x, wt/2*.7, z1), (x, -wt/2*.7, z1), (x, -wt/2, z1 - .06), (x, -w/2*.985, z0 + (z1-z0)*.35)]
    skin("CarGlass", [cab(-2.15, 1.7, 1.2, 1.36, 1.5), cab(-1.55, 2.1, 1.15, 1.72, 1.55), cab(-.9, 2.2, 1.1, 1.98, 1.6), (cab(-.2, 2.2, 1.05, 2.03, 1.6)), cab(.35, 2.18, 1.05, 1.9, 1.56), cab(.95, 2.1, 1.05, 1.5, 1.6), cab(1.45, 1.9, 1.02, 1.16, 1.6)])
    skin("Red", [cab(-1.45, 1.6, 1.7, 1.84, 1.42), cab(-.9, 1.66, 1.86, 2.09, 1.45), cab(-.2, 1.66, 1.9, 2.15, 1.45), cab(.32, 1.6, 1.8, 2.02, 1.4)])
    for s in (-1, 1):
        c.box("Red", (-.62, s*1.0, 1.55), (.14, .1, .85), .03, 1, T(ry=0)); 
        c.tube("Red", [(1.38, s*.86, 1.17), (.9, s*.9, 1.52), (.3, s*.82, 1.93)], .055, 6); c.tube("Red", [(-2.1, s*.8, 1.38), (-1.5, s*.86, 1.76), (-.9, s*.8, 1.99)], .06, 6)
        c.box("Red", (.95, s*1.42, 1.3), (.34, .26, .2), .06, 2); c.box("Ink", (0, s*1.26, .36), (2.4, .2, .2), .04)
        c.box("InkSoft", (-1.35, s*1.33, .98), (.62, .12, .22), .02); c.box("RedDeep", (-.1, s*1.3, .8), (1.5, .1, .05), .005)
        c.box("HeadLamp", (2.52, s*.86, .92), (.42, .46, .1), .04, 2, T(ry=0)); c.box("TailLamp", (-3.03, s*.72, 1.05), (.14, .62, .16), .04, 2)
        c.tube("Rim", [(-3.0, s*.42, .5), (-3.12, s*.42, .5)], .1, 10)
        for x in (-1.85, 1.75):
            c.lathe("Tyre", [(.46, -.2), (.56, -.15), (.56, .15), (.46, .2)], 18, T(x, s*1.25, .56, rx=90))
            c.lathe("Rim", [(.0, .0), (.36, .0), (.4, .05), (.33, .07), (.1, .03), (0, .05)], 14, T(x, s*1.45, .56, rx=90 if s < 0 else -90))
            for k in range(5): c.box("InkSoft", (.21*math.cos(k*1.2566), .21*math.sin(k*1.2566), .055), (.1, .1, .03), .01, 1, T(x, s*1.47, .56, rx=90 if s < 0 else -90))
            # wheel arch lip
            c.tube("RedDeep", [(x + .66*math.cos(t), s*1.37, .56 + .66*math.sin(t)) for t in [math.pi*i/10 for i in range(11)]], .05, 6)
    c.box("Ink", (3.0, 0, .56), (.16, 1.2, .16), .04); c.box("Ink", (-3.02, 0, .56), (.16, 1.6, .2), .04)
    c.box("Ink", (-2.9, 0, 1.62), (.42, 2.3, .07), .03); [c.box("Ink", (-2.8, s*.7, 1.5), (.18, .08, .26), .02) for s in (-1, 1)]
    for col, bm in c.parts.items(): bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, -1.1))
    c.finish()
    r = Asset("DisplayRing")
    r.tube("Cyan", [(3.55*math.cos(2*math.pi*i/40), 3.55*math.sin(2*math.pi*i/40), 0) for i in range(40)], .07, 6, closed=True)
    r.finish()
