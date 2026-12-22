# The Apex tower under the Sky Garden: three stepped art-deco tiers, garage podium, leaderboard frame.
# Tier assets are 45 degree sectors (3 window bays + 1 buttress), placed 8x. Front faces -Y, z=0 at the tier foot.
from lib import *
from structure import ribbon, rect
XZ = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
TIERS = {"TowerLow": (56.0, 34.0, 44.0), "TowerMid": (53.0, 78.0, 54.0), "TowerTop": (50.0, 132.0, 63.2)}   # radius, foot Y, height

def fan(a, col, x, z, r0, r1, y0, y1, n, span=180, M=None, gap=.16, b=0, tips=None):
    """Radiating shell: n round-ended blades between r0 and r1."""
    step = span/n
    for i in range(n):
        c = 90 - span/2 + step*(i + .5); h = step/2*(1 - gap); R = tips[min(i, n-1-i)] if tips else r1
        w = R*math.radians(h)
        pts = [(x + r0*math.cos(math.radians(c-h)), z + r0*math.sin(math.radians(c-h)))]
        e = (x + (R-w)*math.cos(math.radians(c)), z + (R-w)*math.sin(math.radians(c)))
        pts += [(e[0] + w*math.cos(math.radians(c+q)), e[1] + w*math.sin(math.radians(c+q))) for q in ((-85, -45, 0, 45, 85) if b else (-80, 0, 80))]
        pts += [(x + r0*math.cos(math.radians(c+h)), z + r0*math.sin(math.radians(c+h)))]
        a.upright(col, pts, y0, y1, b, 1, M)

def sector(r0, r1, a0, a1, n):
    return arc(r1, a0 - 90, a1 - 90, n) + arc(r0, a1 - 90, a0 - 90, n)

def window(a, M, w, z0, z1, floor, rnd, lit=.6):
    """Tall bronze window strip: arched head, lit and dark panes, fan spandrels."""
    h = z1 - z0; hw = w/2
    A = lambda g, lo, hi: [(-hw-g, lo), (hw+g, lo), (hw+g, hi - hw)] + [((hw+g)*math.cos(math.pi*i/10), hi - hw + (hw+g)*math.sin(math.pi*i/10)) for i in range(1, 10)] + [(-hw-g, hi - hw)]
    a.upright("LimeShade", A(.75, z0 - .7, z1), -.35, .6, .08, 1, M); a.upright("BronzeDark", A(0, z0, z1), -.5, .5, .04, 1, M)
    fan(a, "Bronze", 0, z1 - hw + .1, .5, hw - .25, -.74, -.4, 7, 176, M); a.upright("WindowGlow", arc(hw*.92, 0, 180, 10, 0, z1 - hw + .1), -.58, -.4, 0, 1, M)
    a.box("Bronze", (0, -.62, z1 - hw - .1), (w, .4, .4), .04, 1, M)
    top = z1 - hw - .3; n = max(1, round((top - z0)/floor)); f = (top - z0)/n; pw = (w - .5)/3
    for k in range(n):
        b = z0 + k*f; sp = 1.7 if k else .4
        if k:
            a.box("Terracotta", (0, -.56, b + .85), (w - .3, .3, 1.3), .04, 1, M); fan(a, "Bronze", 0, b + .32, .18, 1.02, -.82, -.66, 5, 170, M, b=0)
            for s in (-1, 1): a.box("Bronze", (s*w*.33, -.74, b + .85), (.9, .16, .22), 0, 1, M); a.box("Bronze", (s*w*.33, -.74, b + 1.2), (.5, .16, .18), 0, 1, M)
        on = rnd.random() < lit
        for i in range(3): a.box("WindowGlow" if (on if rnd.random() < .85 else not on) else "WindowDark", ((i-1)*(pw + .08), -.5, b + (sp + f)/2), (pw, .2, f - sp - .15), 0, 1, M)
        a.box("Bronze", (0, -.64, b + sp + (f - sp)*.55), (w - .3, .16, .16), 0, 1, M)
        a.box("Bronze", (0, -.66, b + sp), (w, .3, .2), 0, 1, M)
    for x in (-(pw + .08)/2, (pw + .08)/2): a.box("Bronze", (x, -.66, (z0 + top)/2), (.2, .2, top - z0), 0, 1, M)

def tier(name, seed, floor, top):
    r, _, H = TIERS[name]; a = Asset(name); rnd = random.Random(seed); P = lambda deg, out=0: T(rz=deg) @ T(0, -r - out, 0)
    half = r*math.tan(math.radians(7.5))
    a.prism("Limestone", sector(r - 3, r, -7.5, 37.5, 6), 0, H - 1, 0)
    # plinth, waist and cornice rings
    for col, z0, z1, o in (("StoneA", 0, 1.5, 1.1), ("LimeShade", 1.5, 2.1, .7), ("LimeShade", H - 4.3, H - 3.9, .55), ("Terracotta", H - 3.9, H - 2.2, .3), ("LimeShade", H - 2.2, H - 1.7, .8), ("StoneA", H - 1.7, H - .55, 1.5), ("LimeShade", H - .55, H, 1.0)):
        a.prism(col, sector(r - 6, r + o, -7.5, 37.5, 6), z0, z1, 0)
    for i in range(18):                                                     # frieze blocks
        d = -7.5 + 45*(i + .5)/18; a.box("Bronze", (0, -.42, H - 3.05), (.9, .3, 1.0), .03, 1, P(d))
    for k in range(3):
        window(a, P(7.5 + 15*k, -.25), 5.0 if k != 1 else 5.6, 3.4, H - 6.0, floor, rnd)
        for s in (-1, 1): a.box("Limestone", (s*4.0, -.3, (H - 3)/2), (.8, .9, H - 7), .06, 1, P(7.5 + 15*k))
    for k in (1, 2):                                                        # slim piers with stepped shoulders
        M = P(15*k); zt = H - 5.2
        a.box("Limestone", (0, -.5, zt/2 + .5), (3.9, 1.6, zt + 1), .1, 1, M); a.box("StoneA", (0, -1.0, zt/2), (2.7, 1.5, zt - 1.2), .1, 1, M); a.box("LimeShade", (0, -1.6, zt/2 - 1), (1.5, .7, zt - 5), .08, 1, M)
        a.box("Bronze", (0, -1.98, zt/2 - 1), (.36, .14, zt - 9), .03, 1, M); a.box("StoneA", (0, -.7, 1.4), (4.9, 2.9, 2.8), .12, 1, M)
        a.upright("StoneA", [(-1.9, zt - 4), (1.9, zt - 4), (1.9, zt - 1.4), (1.1, zt - .4), (0, zt + .9), (-1.1, zt - .4), (-1.9, zt - 1.4)], -2.15, -.6, .1, 1, M)
    # the buttress: three stepped layers, lit slot, chevron head rising past the cornice
    M = P(0); up = 0 if top else 7.0; D = 4.0
    lay = [("Limestone", 8.6, D*.45, H + up*.35), ("StoneA", 6.4, D*.78, H + up*.7), ("Limestone", 4.4, D, H + up)]
    if top: lay = [("Limestone", 8.4, D*.45, H - 4.6), ("StoneA", 6.4, D*.7, H - 14), ("Limestone", 4.4, D*.88, H - 20)]
    for i, (col, w, d, z) in enumerate(lay):
        c = w*.28; a.upright(col, [(-w/2, 0), (w/2, 0), (w/2, z - c), (w/2 - c*.7, z - c*.55), (w/2 - c*.7, z - c*.1), (0, z + c*.7), (-w/2 + c*.7, z - c*.1), (-w/2 + c*.7, z - c*.55), (-w/2, z - c)], -d, 1.5, .14, 1, M)
    zt = lay[2][3]; d = lay[2][2]
    a.box("StoneA", (0, -d*.5, 1.6), (9.8, d + 1.6, 3.2), .15, 1, M); a.box("LimeShade", (0, -d*.5, 3.6), (9.2, d + .9, .8), .1, 1, M)
    a.box("BronzeDark", (0, -d, zt/2), (1.8, .3, zt - 12), .05, 1, M); n = max(2, round((zt - 14)/4.2)); f = (zt - 13)/n
    for i in range(n): a.box("WindowGlow" if rnd.random() < .7 else "WindowDark", (0, -d - .14, 6.5 + f*(i + .5)), (1.1, .12, f - .7), 0, 1, M)
    for s in (-1, 1): a.box("LimeShade", (s*1.6, -d - .12, zt/2), (.36, .5, zt - 10), .05, 1, M); a.box("Bronze", (s*2.75, -lay[1][2] - .1, zt*.5), (.24, .2, zt*.7), .02, 1, M)
    a.box("StoneA", (0, -d - .3, zt - 4.4), (4.0, 1.0, .9), .1, 1, M); fan(a, "Bronze", 0, zt - 3.7, .3, 1.75, -d - .32, -d + .1, 5, 172, M)
    if top:                                                                 # big limestone shell under the terrace
        z = H - 19.5; a.box("StoneA", (0, -D*.8, z), (7.6, 2.6, 1.5), .16, 1, M); a.box("LimeShade", (0, -D*.8, z - 1.1), (6.4, 2.2, .8), .12, 1, M)
        fan(a, "LimeShade", 0, z + .7, .8, 13.6, -D*.62, .5, 9, 104, M, .02, .1, [9.2, 10.8, 12.2, 13.4, 14.2]); fan(a, "StoneA", 0, z + .7, .8, 12, -D*.86, 0, 7, 78, M, .1, .16, [7.4, 9.2, 10.8, 12.0])
        fan(a, "Limestone", 0, z + .7, .6, 6, -D*1.05, 0, 5, 64, M, .12, .14, [4.6, 5.8, 6.8]); a.upright("Bronze", arc(1.2, 0, 180, 10, 0, z + .7), -D*1.14, -1, .06, 1, M)
    a.finish()

def podium():
    a = Asset("Podium"); X, F, B = 63.0, 60.0, 58.0; rnd = random.Random(4); O, HO = 22.4, 24.8      # half opening, opening height
    base = [(-X, B), (-X, -F), (-O, -F), (-O, -40), (O, -40), (O, -F), (X, -F), (X, B)]
    # walls as slabs so the garage stays hollow
    for s in (-1, 1):
        a.box("Limestone", (s*(X + O)/2, -F + 1.5, 15.5), (X - O, 3, 31), 0); a.box("Limestone", (s*(X - 1.5), (B - F)/2, 15.5), (3, F + B, 31), 0)
        a.box("LimeShade", (s*(O + .6), -F + 8, HO/2), (1.2, 16, HO), 0)
    a.box("Limestone", (0, B - 1.5, 15.5), (2*X, 3, 31), 0); a.box("Limestone", (0, -F + 1.5, HO + 3.1), (2*O + 1, 3, 6.2), 0); a.box("LimeShade", (0, -F + 8, HO + .4), (2*O + 2, 16, .8), 0)
    path = [Vector((x, y, 0)) for x, y in ((-X + 3, -F), (X - 3, -F), (X, -F + 3), (X, B - 3), (X - 3, B), (-X + 3, B), (-X, B - 3), (-X, -F + 3))]
    a.prism("StoneB", [(p.x*.985, p.y*.985) for p in path], 30.6, 34.0, 0)
    for col, z0, z1, o in (("LimeShade", 26.4, 26.9, .5), ("Terracotta", 26.9, 29.0, .22), ("LimeShade", 29.0, 29.6, .8), ("StoneA", 29.6, 31.0, 1.7), ("LimeShade", 31.0, 31.6, 1.1)): ribbon(a, col, path, rect(-1, o, z0, z1, .1), True)
    ribbon(a, "Limestone", path, rect(-1.6, .1, 31.4, 35.0, .1), True); ribbon(a, "StoneA", path, rect(-1.9, .45, 35.0, 35.7, .14), True)
    def side(M, L, bays, skip=None, door=None):
        """A run of facade: M puts local -Y outward, x along the wall, centred."""
        p = L/bays
        for i in range(bays + 1):
            x = -L/2 + i*p
            if skip and abs(x) < skip: continue
            a.box("Limestone", (x, -.4, 13.2), (4.0, 1.8, 26.4), .12, 1, M @ T()); a.box("StoneA", (x, -.95, 13.0), (2.6, 1.7, 24.4), .12, 1, M); a.box("Bronze", (x, -1.84, 13.5), (.4, .14, 16), .03, 1, M)
            a.box("StoneA", (x, -.7, 1.5), (5.0, 3.0, 3.0), .14, 1, M); fan(a, "Bronze", x, 23.0, .3, 1.5, -2.0, -1.6, 5, 172, M)
            a.upright("StoneA", [(x - 2.2, 31), (x + 2.2, 31), (x + 2.2, 35.8), (x + 1.2, 36.8), (x, 38.2), (x - 1.2, 36.8), (x - 2.2, 35.8)], -1.5, 1.2, .14, 1, M)
        for i in range(bays):
            x = -L/2 + (i + .5)*p
            if skip and abs(x) < skip: continue
            a.box("LimeShade", (x, -.2, .9), (p - 3, 1.4, 1.8), .1, 1, M)
            window(a, M @ T(x, 0, 0), min(p - 6.2, 9.0), 2.6, 25.2, 10.5, rnd, .8)
            n = 5
            for k in range(n): a.box("Bronze", (x + (k - 2)*1.7, -.3, 27.95), (.9, .3, 1.2), .03, 1, M)
    wing = X - O - 5.6
    for s in (-1, 1): side(T(s*(O + 5.6 + wing/2), -F, 0), wing - 4.2, 2)
    # portal: stepped reveals with corbelled corners, then a sunburst crest
    def frame(w, h, k, w2, h2): return [(-w2, 0), (-w, 0), (-w, h - k), (-w + k*.45, h - k*.4), (-w + k, h), (w - k, h), (w - k*.45, h - k*.4), (w, h - k), (w, 0), (w2, 0), (w2, h2), (-w2, h2)]
    def portal(col, w, h, w2, h2, y, b=.12):
        for s in (-1, 1): a.box(col, (s*(w + w2)/2, y/2 - F, h2/2), (w2 - w, abs(y), h2), b, 1)
        a.box(col, (0, y/2 - F, (h + h2)/2), (2*w, abs(y), h2 - h), b, 1)
        for s in (-1, 1):
            pts = [(s*w, h), (s*(w - 3.4), h), (s*(w - 3.4), h - .9), (s*(w - 1.7), h - 1.5), (s*(w - 1.7), h - 2.6), (s*w, h - 3.6)]
            if area(pts) < 0: pts = pts[::-1]
            a.upright(col, pts, -F + y, -F, .05)
    portal("StoneA", O, HO, O + 5.8, 31.4, -1.6); portal("Limestone", O + .9, HO + .5, O + 4.6, 32.4, -2.4); portal("Bronze", O + .05, HO + .05, O + .75, HO + .75, -2.0, .05)
    for s in (-1, 1):
        a.box("LimeShade", (s*(O + 2.75), -F - 2.5, 13), (1.7, .5, 20), .06); a.box("WindowGlow", (s*(O + 2.75), -F - 2.76, 13.5), (.55, .2, 15), 0); a.box("StoneA", (s*(O + 2.8), -F - 1.4, 1.6), (6.8, 3.4, 3.2), .16)
        a.upright("StoneA", [(s*(O + 2.8) + q[0], q[1]) for q in ((-3.2, 31), (3.2, 31), (3.2, 37), (1.8, 38.6), (1.2, 40.2), (0, 41.6), (-1.2, 40.2), (-1.8, 38.6), (-3.2, 37))], -F - 2.6, -F + 2, .16); fan(a, "Bronze", s*(O + 2.8), 33.4, .4, 2.4, -F - 2.9, -F - 2.4, 5, 172)
    a.upright("Limestone", [(-O - .5, 31), (O + .5, 31), (O + .5, 35.6), (15, 35.6), (15, 38.4), (9.5, 38.4), (9.5, 40.6), (-9.5, 40.6), (-9.5, 38.4), (-15, 38.4), (-15, 35.6), (-O - .5, 35.6)], -F - 1.4, -F + 2, .16)
    fan(a, "LimeShade", 0, 32.6, 1.5, 16, -F - 1.8, -F + 1, 11, 168, None, .03, .1, [13.5, 12.5, 12.0, 12.4, 13.4, 14.4]); fan(a, "StoneA", 0, 32.6, 1.5, 10, -F - 2.4, -F, 9, 168, None, .1, .14, [9.8, 9.4, 9.8, 10.6, 11.4]); fan(a, "Terracotta", 0, 32.6, 1, 6, -F - 2.8, -F, 7, 168, None, .14, .1); a.upright("Bronze", arc(2.4, 0, 180, 14, 0, 32.6), -F - 3.2, -F, .1)
    a.box("BronzeDark", (0, -F - 2.45, 28.9), (37, .5, 4.6), .1); a.box("Bronze", (0, -F - 2.6, 31.35), (38, .6, .4), .06); a.box("Bronze", (0, -F - 2.6, 26.45), (38, .6, .4), .06)
    a.text("Vanilla", "APEX GARAGE", 4.0, .4, T(0, -F - 2.85, 28.9), spacing=1.12)
    a.finish(); a = Asset("PodiumSides")
    side(T(X, (B - F)/2, 0, rz=90), F + B - 8, 7); side(T(-X, (B - F)/2, 0, rz=-90), F + B - 8, 7); side(T(0, B, 0, rz=180), 2*X - 8, 7)
    a.finish(); a = Asset("GarageInside")
    # inside the garage: panelled walls, coffers, bronze shutter
    for s in (-1, 1):
        for y in range(5): a.box("Limestone", (s*22.35, -40 + y*11, 12), (.7, 2.2, 24), .08); a.box("WindowGlow", (s*21.96, -40 + y*11, 15), (.12, .5, 6), 0)
        for y in range(4): a.box("StoneB", (s*22.5, -34.5 + y*11, 10), (.4, 7.4, 15), .1)
        a.box("BronzeDark", (s*22.2, -18, 1.0), (.7, 54, 2.0), .06)
    for y in range(5): a.box("LimeShade", (0, -40 + y*11, 24.2), (44.6, 1.6, 1.1), .08); a.box("WindowGlow", (0, -34.5 + y*11, 24.62), (14, .7, .16), 0)
    a.box("BronzeDark", (0, 10.6, 12), (45, .8, 24), 0)
    for i in range(11): a.box("Bronze", (0, 10.1, 1.4 + i*1.9), (30, .4, 1.6), .05)
    fan(a, "Bronze", 0, 21.6, .4, 2.6, 9.6, 10.4, 7, 172)
    for s in (-1, 1): a.box("Limestone", (s*18.5, 9.8, 12), (6, 1.2, 24), .1)
    a.finish()

def board():
    a = Asset("Leaderboard")      # sits in front of the middle three windows of the garden wall
    a.box("LimeShade", (0, .1, .6), (28.6, 2.4, 1.2), .1, 2); a.box("Limestone", (0, 0, 5.6), (27.4, 1.6, 9.4), .12); a.box("StoneA", (0, -.1, 10.5), (28.6, 2.2, .6), .12, 2)
    a.box("BronzeDark", (0, -.7, 5.7), (24.2, .5, 8.4), .08); a.box("BoardInk", (0, -.86, 5.7), (23.4, .3, 7.7), .02)
    for s in (-1, 1):
        a.box("StoneA", (s*13.3, -.3, 5.7), (2.0, 2.2, 10), .12); a.box("Bronze", (s*13.3, -1.42, 5.4), (.36, .12, 7.4), .03); fan(a, "Bronze", s*13.3, 9.0, .15, .85, -1.55, -1.35, 5, 172)
        a.box("Bronze", (s*11.85, -.95, 5.7), (.24, .3, 8.2), .03)
    for z in (1.7, 9.7): a.box("Bronze", (0, -.95, z), (24, .3, .24), .03)
    a.upright("Limestone", [(-8, 10.7), (8, 10.7), (8, 11.6), (5, 11.6), (5, 12.7), (-5, 12.7), (-5, 11.6), (-8, 11.6)], -.8, .8, .1)
    fan(a, "StoneA", 0, 10.8, .8, 4.4, -1.1, .4, 9, 172, None, .1, .1, [3.6, 3.4, 3.6, 4.0, 4.4]); fan(a, "Bronze", 0, 10.8, .4, 2.4, -1.4, 0, 7, 172); a.upright("WindowGlow", arc(.75, 0, 180, 10, 0, 10.8), -1.55, -1, .05)
    a.finish()

def build():
    tier("TowerLow", 3, 11.5, False); tier("TowerMid", 8, 10.5, False); tier("TowerTop", 21, 10.5, True); podium(); board()
NAMES = ["TowerLow", "TowerMid", "TowerTop", "Podium", "PodiumSides", "GarageInside", "Leaderboard"]
