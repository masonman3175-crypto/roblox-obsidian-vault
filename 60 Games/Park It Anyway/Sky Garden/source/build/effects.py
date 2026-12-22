from lib import *
def ribbon(a, col, pts, w0, w1, y, th=.12):
    """Tapered comma-shaped swoosh in the XZ plane."""
    n = len(pts); L, R = [], []
    for i, (x, z) in enumerate(pts):
        p, q = pts[max(0, i-1)], pts[min(n-1, i+1)]; dx, dz = q[0]-p[0], q[1]-p[1]; l = math.hypot(dx, dz)
        w = (w0 + (w1-w0)*i/(n-1)) * math.sin(math.pi*min(1, .12 + .88*i/(n-1)))**.6 / 2
        L.append((x - dz/l*w, z + dx/l*w)); R.append((x + dz/l*w, z - dx/l*w))
    return L + R[::-1], L, R
def star(r, k=.38, n=4, cx=0, cz=0, rot=0):
    return [(cx + (r if i % 2 == 0 else r*k)*math.sin(rot + math.pi*i/n), cz + (r if i % 2 == 0 else r*k)*math.cos(rot + math.pi*i/n)) for i in range(2*n)][::-1]
def curve(cx, cz, r, a, b, n, sx=1, sz=1, grow=0):
    return [(cx + sx*(r + grow*i/n)*math.cos(math.radians(a + (b-a)*i/n)), cz + sz*(r + grow*i/n)*math.sin(math.radians(a + (b-a)*i/n))) for i in range(n+1)]
def build():
    a = Asset("Effects")
    # stepped, squared-off base: a different profile from CARS
    a.prism("LimeShade", rrect(14.2, 8.0, 1.6, 6), 0, .3, .08, 2)
    a.prism("Vanilla", rrect(13.7, 7.5, 1.5, 6), .3, .95, .08, 2)
    a.prism("CoralDeep", rrect(13.2, 7.0, 1.35, 6), .95, 1.12, .03)
    a.prism("Vanilla", rrect(13.4, 7.2, 1.4, 6), 1.12, 2.75, .1, 2)
    for z in (1.42, 1.86, 2.3): a.prism("Coral", rrect(13.56, 7.36, 1.45, 6), z, z + .22, .05)   # speed bands
    a.upright("CoralDeep", rrect(5.6, 1.35, .5, 5, 0, 1.94), -3.86, -3.6, .08, 2)              # centre badge
    a.upright("Vanilla", rrect(5.1, .95, .36, 5, 0, 1.94), -3.93, -3.84, .03)
    for i, c in enumerate(("Coral", "PinkDeep", "Yellow")): a.upright(c, star(.36, .42, 4, -1.4 + 1.4*i, 1.94, i*.2), -4.0, -3.91, .02)
    a.prism("Coral", rrect(14.4, 8.2, 1.75, 7), 2.75, 2.98, .06); a.prism("Marble", rrect(14.7, 8.5, 1.85, 7), 2.98, 3.24, .09, 2)
    # cabinet block with one wide plum recess
    a.prism("Coral", rrect(12.6, 3.8, .7, 5, 0, 1.6), 3.24, 8.3, .06)
    a.upright("CoralDeep", rrect(11.4, 4.45, .55, 5, 0, 5.75), -.62, -.2, .12, 2)
    a.upright("Vanilla", rrect(10.9, 3.98, .42, 5, 0, 5.75), -.72, -.55, .05)
    a.upright("Plum", rrect(10.4, 3.5, .3, 4, 0, 5.75), -.78, -.65, .03)
    for x in (-3.45, 0, 3.45):   # three sample niches: plate + brass mount
        a.upright("PlumMid", rrect(3.1, 2.9, .4, 5, x, 5.8), -.83, -.76, .02)
        a.lathe("Brass", [(.42, 0), (.42, .08), (.18, .14), (.12, .3), (0, .32)], 12, T(x, -1.05, 4.0))
    a.box("PlumMid", (0, -1.05, 3.95), (10.2, .9, .12), .04)
    # flared supports (leaning blades) + curved end shelves
    for s in (-1, 1):
        a.upright("Coral", [(s*5.5, 3.24), (s*6.75, 3.24), (s*6.5, 5.4), (s*6.55, 7.0), (s*7.1, 8.3), (s*5.2, 8.3), (s*5.65, 7.0), (s*5.7, 5.4)], -2.9, -1.9, .16, 2)
        a.upright("Vanilla", [(s*5.95, 3.7), (s*6.3, 3.7), (s*6.18, 5.4), (s*6.2, 7.0), (s*6.35, 7.7), (s*5.95, 7.7), (s*6.0, 7.0), (s*6.0, 5.4)], -3.0, -2.86, .03)
        for z in (1.35, 4.6):    # quarter-round end shelves
            a.prism("Marble", [(s*6.2, -1.2)] + [(s*(6.2 + 1.55*math.sin(t)), -1.2 + 3.2*(1 - math.cos(t))/1.0*.5) for t in [math.pi*i/10 for i in range(1, 10)]] + [(s*6.2, 2.0)], z, z + .16, .04)
        a.lathe("Vanilla", [(.24, 0), (.36, .1), (.42, .5), (.34, .55), (.3, .45)], 12, T(s*6.95, .4, 4.76))
        for k in range(9):
            an = k*2.4; a.leaf("Leaf" if k % 2 else "LeafLight", T(s*6.95, .4, 5.2, rz=math.degrees(an)) @ T(ry=-55 + (k % 3)*16), .72, .3)
    # angled terminals
    for s in (-1, 1):
        M = T(s*3.4, -2.75, 3.24, rz=-s*10)
        a.prism("Ink", rrect(1.0, .7, .15, 3), 0, .1, .03, 1, M); S = M @ T(0, .05, .55, rx=-35)
        a.box("InkSoft", (0, .22, .3), (.5, .22, .5), .05, 1, M)
        a.box("Ink", (0, 0, 0), (1.35, .18, 1.05), .07, 2, S); a.box("PlumMid", (0, -.1, 0), (1.14, .04, .84), .015, 1, S)
        a.upright("FxPink" if s < 0 else "FxAmber", star(.26, .4), -.15, -.1, .005, 1, S)
    # jar of sparkle sticks and a small tray on the counter
    a.lathe("Glass", [(.3, 0), (.36, .08), (.36, .6), (.28, .7), (0, .7)], 14, T(-.7, -2.7, 3.24))
    for i, c in enumerate(("Coral", "Yellow", "PinkDeep", "Mint")): a.tube(c, [(-.7 + .1*math.cos(i*1.57), -2.7 + .1*math.sin(i*1.57), 3.3), (-.7 + .3*math.cos(i*1.57), -2.7 + .3*math.sin(i*1.57), 4.35)], .05, 5)
    a.prism("CoralDeep", rrect(1.7, .85, .2, 4, .85, -2.75), 3.24, 3.34, .03)
    for i, c in enumerate(("Yellow", "White", "PinkDeep")): a.lathe(c, [(.17, 0), (.2, .06), (.17, .14), (0, .16)], 12, T(.4 + .45*i, -2.75, 3.34))
    # canopy: three stepped layers with rounded ends
    a.prism("CoralDeep", rrect(14.4, 8.6, 2.0, 8, 0, -.2), 8.3, 8.55, .1, 2)
    a.prism("Coral", rrect(15.6, 9.6, 2.5, 8, 0, -.3), 8.55, 9.5, .22, 3)
    a.prism("Vanilla", rrect(15.75, 9.75, 2.55, 8, 0, -.3), 8.92, 9.12, .05)
    a.prism("Coral", rrect(13.6, 7.8, 2.2, 8, 0, .1), 9.5, 10.35, .24, 3)
    a.prism("CoralDeep", rrect(13.7, 7.9, 2.22, 8, 0, .1), 9.55, 9.72, .04)
    a.prism("Coral", rrect(10.8, 5.6, 1.9, 8, 0, .5), 10.35, 11.05, .24, 3)
    for x in (-3.9, 0, 3.9):
        a.prism("Vanilla", rrect(1.9, .74, .2, 4, x, -2.9), 8.18, 8.36, .03); a.prism("WarmLight", rrect(1.5, .42, .12, 4, x, -2.9), 8.1, 8.2, .02)
    # sign: squarer capsule, tucked between steps
    a.upright("Coral", rrect(9.9, 2.5, .95, 7, 0, 10.35), -5.75, -3.4, .2, 3)
    a.upright("Vanilla", rrect(9.3, 1.98, .72, 7, 0, 10.35), -5.84, -5.66, .05); a.upright("Plum", rrect(8.95, 1.66, .58, 7, 0, 10.35), -5.92, -5.78, .04)
    a.text("Vanilla", "EFFECTS", 1.62, .2, T(0, -5.99, 10.35), spacing=1.05, bevel=.025)
    # finished back: roll shutter + vent + kick rail
    a.upright("Vanilla", rrect(7.4, 3.5, .35, 4, -1.4, 5.7), 3.45, 3.62, .06)
    for i in range(8): a.box("CoralDeep", (-1.4, 3.66, 4.28 + i*.4), (6.8, .14, .34), .06, 2)
    a.lathe("Brass", [(.3, -.05), (.3, .05)], 12, T(-1.4, 3.8, 4.25, rx=90))
    a.upright("CoralDeep", rrect(1.9, 3.5, .3, 4, 4.45, 5.7), 3.46, 3.58, .05)
    for i in range(6): a.box("Vanilla", (4.45, 3.62, 4.6 + i*.42), (1.45, .12, .16), .04)
    a.finish()

    # --- samples (origin at niche centre, thin solids; still legible with animation off)
    s1 = Asset("SampleSwoosh")
    p, L, R = ribbon(s1, "Cyan", curve(.1, -.1, 1.05, 205, 20, 18, 1.1, .85), .95, .1, 0); s1.upright("Cyan", p, -.09, .09, .04)
    p, _, _ = ribbon(s1, "ScreenLine", curve(.2, -.45, 1.0, 190, 45, 14, 1.0, .75), .3, .05, 0); s1.upright("ScreenLine", p, -.15, -.02, .02)
    s1.finish()
    s2 = Asset("SampleSparkle")
    p, _, _ = ribbon(s2, "FxPink", curve(0, 0, .95, 230, -60, 22, 1.05, .9, -.25), .42, .12, 0); s2.upright("FxPink", p, -.08, .08, .03)
    for r, x, z, t in ((.42, .1, .12, .1), (.24, -.95, .75, .4), (.2, 1.05, .72, 0), (.17, .75, -.85, .3)): s2.upright("White", star(r, .32, 4, x, z, t), -.12, .1, .02)
    s2.finish()
    s3 = Asset("SampleChecker")
    c = curve(0, -.25, 1.0, 215, 15, 16, 1.2, .95); _, L, R = ribbon(s3, "FxAmber", c, .85, .85, 0)
    n = len(c); w = .8; pts = []
    for i in range(n-1):
        for j in range(2):
            def q(i, f):
                a0, b0 = c[max(0, i-1)], c[min(n-1, i+1)]; dx, dz = b0[0]-a0[0], b0[1]-a0[1]; l = math.hypot(dx, dz); ww = w*(.45 + .55*i/(n-1))
                return (c[i][0] - dz/l*ww*f, c[i][1] + dx/l*ww*f)
            quad = [q(i, -.5 + .5*j), q(i+1, -.5 + .5*j), q(i+1, .5*j), q(i, .5*j)]
            s3.upright("FxAmber" if (i//2 + j) % 2 == 0 else "Ink", quad, -.09, .09, 0)
    s3.finish()

def arch():
    a = Asset("GoDrift"); W, H, D = 17.4, 15.6, 4.4; ow, oh = 12.2, 12.2
    def U(w, h, r, w2, h2, r2, z0=0, taper=0, n=10):
        out = [(w/2 + taper, z0), (w/2, h - r)] + [(w/2 - r + r*math.cos(t), h - r + r*math.sin(t)) for t in [math.pi/2*i/n for i in range(1, n+1)]]
        out += [(-x, z) for x, z in out[::-1]]
        inn = [(w2/2, z0), (w2/2, h2 - r2)] + [(w2/2 - r2 + r2*math.cos(t), h2 - r2 + r2*math.sin(t)) for t in [math.pi/2*i/n for i in range(1, n+1)]]
        inn += [(-x, z) for x, z in inn[::-1]]
        return out + inn[::-1]
    a.upright("Yellow", U(W, H, 5.2, ow + .5, oh + .25, 3.6, .9, .35), -D/2, D/2, .34, 3)
    a.upright("YellowDeep", U(W + .24, H + .12, 5.3, W - 1.0, H - .5, 4.9, .9, .35), -.55, .55, .12, 2)          # raised spine
    a.upright("Ink", U(ow + .7, oh + .35, 3.7, ow - .1, oh - .05, 3.45, .9), -D/2 + .75, D/2 - .75, .06)       # recessed inner liner
    for y in (-D/2 + .52, D/2 - .52): a.upright("Amber", U(ow + .52, oh + .26, 3.62, ow + .16, oh + .08, 3.53, 1.0), y - .13, y + .13, .03)  # inset LED line
    for s in (-1, 1):  # base shoes
        x = s*(W/2 + ow/2)/2 + s*.2
        a.prism("Ink", rrect(3.7, D + .9, .7, 5, x, 0), 0, .55, .12, 2); a.prism("InkSoft", rrect(3.35, D + .5, .6, 5, x, 0), .55, .98, .1, 2)
    for face in (-1, 1):
        M = T(rz=0 if face < 0 else 180)
        for s in (-1, 1):   # fitted checks on both uprights
            for i in range(3):
                for j in range(4):
                    cw = .74; x0 = 6.42; z = 3.0 + j*cw
                    x = s*(x0 + cw/2 + i*cw)
                    a.box("Ink" if (i + j) % 2 == 0 else "White", (x + s*.0, -D/2 - .02, z), (cw, .12, cw), .02, 1, M)
        for s in (-1, 1):   # small flags beside the wordmark
            for i in range(4):
                for j in range(3):
                    if (i + j) % 2 == 0: a.box("Ink", (s*5.9 + (i - 1.5)*.4, -D/2 - .02, 13.2 + (j - 1)*.4 - .5*s*(i-1.5)*.4), (.4, .1, .4), .01, 1, M)
        wd = a.text("Ink", "GO DRIFT", 2.25, .22, M @ T(0, -D/2 - .03, 13.95), shear=.24, spacing=1.0, bevel=.02)
    # outer side checks wrap
    for s in (-1, 1):
        for i in range(5):
            for j in range(5): a.box("Ink" if (i + j) % 2 == 0 else "White", (s*(W/2 + .24 - (3.0 + j*.68)*.034), -1.36 + i*.68, 3.0 + j*.68), (.12, .68, .68), .02)
    # threshold: checkered sill + two chevrons set into it
    a.prism("Ink", rrect(11.0, 5.0, .3, 3), 0, .06, .02)
    for i in range(16):
        for j in range(2):
            if (i + j) % 2 == 0:
                for y in (-2.05, 2.05): a.box("White", (-5.1 + i*.68, y + (j - .5)*.36 * 1, .065), (.68, .36, .05), .005)
    for k in (-.95, .35): a.prism("Amber", [(-2.2, k), (0, k + 1.0), (2.2, k), (2.2, k + .55), (0, k + 1.55), (-2.2, k + .55)], .05, .09, .01)
    a.finish(); print("wordmark width", wd)
