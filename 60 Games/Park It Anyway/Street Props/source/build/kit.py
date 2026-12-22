# Street kit: new garage sign, breakable street props and parked cars. Uses the Sky Garden mesh toolkit (lib.py).
# Mesh names are "<Kind>-<Piece>__<Colour>". Pieces are what can break off. Every piece shares the kind's bottom-centre origin.
# Props face -Y (Roblox +Z). Cars are built nose +X, then turned so the nose is +Y (Roblox -Z).
from lib import *
import lib
PAL.update({
    "Orange": ("F0722A", "SmoothPlastic", 0, 0), "Cream": ("F6E9D2", "SmoothPlastic", 0, 0), "Paint": ("D9463E", "SmoothPlastic", 0, 0.08),
    "PaintTwo": ("F6E9D2", "SmoothPlastic", 0, 0.05), "Tint": ("2B3A52", "SmoothPlastic", 0.35, 0.12), "Seat": ("5A4A52", "SmoothPlastic", 0, 0),
    "Chrome": ("C6CAD2", "Metal", 0, 0.15), "Iron": ("2C3440", "SmoothPlastic", 0, 0), "Moss": ("2F6B57", "SmoothPlastic", 0, 0), "MossDark": ("22503F", "SmoothPlastic", 0, 0),
    "Post": ("2F5FA8", "SmoothPlastic", 0, 0), "PostDark": ("234A86", "SmoothPlastic", 0, 0), "Teal": ("2C9C98", "SmoothPlastic", 0, 0),
    "HydRed": ("D8412F", "SmoothPlastic", 0, 0), "Slat": ("C98745", "SmoothPlastic", 0, 0), "SlatDark": ("9C6430", "SmoothPlastic", 0, 0),
    "Apple": ("D93A34", "SmoothPlastic", 0, 0), "Card": ("C99A63", "SmoothPlastic", 0, 0), "Tape": ("E3C48F", "SmoothPlastic", 0, 0), "Clay": ("C46B45", "SmoothPlastic", 0, 0),
    "Marker": ("FF00FF", "SmoothPlastic", 0, 0),
})
OUT = []
def A(n):
    n = n.replace(".", "-"); a = Asset(n); OUT.append(n); return a

# ---------------------------------------------------------------- garage sign
def stroke(pts, w, mitre=True):
    """Constant-width ribbon outline of a polyline."""
    P = [Vector(p) for p in pts]; L, R = [], []
    for i, p in enumerate(P):
        a = (P[i] - P[i-1]).normalized() if i else (P[1] - P[0]).normalized()
        b = (P[i+1] - P[i]).normalized() if i < len(P) - 1 else a
        na, nb = Vector((-a.y, a.x)), Vector((-b.y, b.x)); n = (na + nb).normalized(); k = w/2/max(n.dot(na), .45)
        if i == 0: p = p - a*w*0
        L.append(p + n*k); R.append(p - n*k)
    return [tuple(q) for q in L] + [tuple(q) for q in reversed(R)]
def glyph(ch, h, w):
    """Deco letterforms as centre lines, origin at the middle of the cap height."""
    t, r = h/2, w/2
    if ch == "G": return [[(r*math.cos(math.radians(q)), (t - r)*(1 if q < 180 else -1) + r*math.sin(math.radians(q))) for q in list(range(35, 181, 18)) + list(range(180, 361, 18))] + [(r, 0), (r*.12, 0)]]
    if ch == "A": return [[(-r, -t)] + [(r*math.cos(math.radians(q)), t - r + r*math.sin(math.radians(q))) for q in range(180, -1, -18)] + [(r, -t)], [(-r, -t*.22), (r, -t*.22)]]
    if ch == "R": return [[(-r, -t), (-r, t), (r - t*.52, t)] + [(r - t*.52 + t*.52*math.cos(math.radians(q)), t*.48 + t*.52*math.sin(math.radians(q))) for q in range(72, -91, -18)] + [(-r, -t*.04)], [(r*.05, -t*.04), (r, -t)]]
    if ch == "E": return [[(r, t), (-r, t), (-r, -t), (r, -t)], [(-r, 0), (r*.72, 0)]]
    if ch == "P": return [[(-r, -t), (-r, t), (r - t*.56, t)] + [(r - t*.56 + t*.56*math.cos(math.radians(q)), t*.44 + t*.56*math.sin(math.radians(q))) for q in range(75, -91, -15)] + [(-r, -t*.12)]]
def letter(a, ch, x, z, h, w, sw, y, body="Brass", core="WarmLight", halo="WarmLight"):
    for pts in glyph(ch, h, w):
        S = lambda k: [(x + p, z + q) for p, q in stroke(pts, k)]
        if halo: a.upright(halo, S(sw + .34), y - .1, y, 0)
        a.upright(body, S(sw), y - .95, y - .28, .07)
        a.upright(core, S(sw*.3), y - 1.02, y - .9, 0)
def sign():
    a = A("Sign.Main"); y = -62.72
    # recessed channel: stepped bronze trays with a soft lit reveal top and bottom
    a.box("Bronze", (0, y - .16, 28.9), (36.4, .5, 4.5), .12); a.box("BronzeDark", (0, y - .44, 28.9), (35.5, .3, 3.75), .06)
    word, h, w, gap = "GARAGE", 2.5, 1.95, 1.35; x0 = -(len(word)*(w + gap) - gap)/2 + w/2
    for i, ch in enumerate(word): letter(a, ch, x0 + i*(w + gap), 28.9, h, w, .62, y - .62)
    for s in (-1, 1):                                              # speed lines running out to the pylons, each on two bolts
        for k, (z, l) in enumerate(((29.75, 6.2), (28.9, 5.2), (28.05, 4.2))):
            x = s*(10.9 + l/2); a.box("Brass", (x, y - 1.0, z), (l, .34, .34), .08); a.box("WarmLight", (x, y - 1.2, z), (l - .5, .1, .1), 0)
            for q in (-.35, .35): a.lathe("Bronze", [(.1, 0), (.1, .5)], 8, T(x + q*l, y - .5, z, rx=90))
        for z in (27.2, 30.6): a.lathe("Brass", [(.24, 0), (.24, .1), (.1, .2), (0, .2)], 10, T(s*17.3, y - .58, z, rx=90))
    # parking medallion set into the sunburst: dish, rim, studs, lit ring, dimensional P
    cz, F = 34.9, -63.3; D = lambda r, y0, y1, c, b=.06, n=40: a.upright(c, circle(r, n, 0, cz), y0, y1, b)
    D(4.5, F - .5, F + 1.2, "BronzeDark", .12); D(4.15, F - .72, F - .4, "WarmLight", 0)
    D(3.9, F - 1.0, F - .5, "Bronze", .1); D(3.35, F - 1.08, F - .9, "BronzeDark", 0)
    a.tube("Brass", [(4.32*math.cos(q*math.pi/24), F - .62, cz + 4.32*math.sin(q*math.pi/24)) for q in range(48)], .27, 8, closed=True)
    a.tube("Brass", [(3.42*math.cos(q*math.pi/24), F - 1.05, cz + 3.42*math.sin(q*math.pi/24)) for q in range(48)], .13, 6, closed=True)
    for q in range(16): a.lathe("Brass", [(.13, 0), (.13, .08), (.06, .16), (0, .16)], 8, T(3.66*math.cos(q*math.pi/8 + .2), F - .98, cz + 3.66*math.sin(q*math.pi/8 + .2), rx=90))
    letter(a, "P", .12, cz, 4.0, 2.35, .92, F - 1.1, "Vanilla", "WarmLight", "WarmLight")
    for s in (-1, 1): a.box("Bronze", (s*2.6, F + .3, 31.0), (.5, 1.4, 1.2), .1)          # brackets down to the channel
    a.finish()

# ---------------------------------------------------------------- props
def props():
    # traffic cone
    a = A("Cone.Main"); a.prism("Iron", rrect(1.9, 1.9, .3, 3), 0, .2, .05); a.lathe("Orange", [(.72, .2), (.68, .3), (.2, 2.5), (.12, 2.58)], 16)
    for z0, z1 in ((.95, 1.35), (1.7, 1.98)): r = lambda z: .7 - (z - .25)*.2133 + .02; a.lathe("Cream", [(r(z0), z0), (r(z1), z1)], 16)
    a.finish()
    # construction barrier + warning light
    a = A("Barrier.Main")
    for s in (-1, 1):
        for q in (-1, 1): a.box("Iron", (s*2.55, q*.55, 1.75), (.26, .2, 3.6), .04, 1, T(s*2.55, 0, 0) @ T(rx=-q*13) @ T(-s*2.55, -q*.55, 0))
        a.box("Iron", (s*2.55, 0, .75), (.2, 1.3, .16), .03)
    for z, h in ((2.75, .95), (1.45, .7)):
        a.box("Cream", (0, -.36, z), (6.2, .22, h), .06)
        for k in range(5):
            x = -2.5 + k*1.25; a.upright("Orange", [(x - .55, z - h/2 + .05), (x, z - h/2 + .05), (x + .5, z + h/2 - .05), (x - .05, z + h/2 - .05)], -.52, -.4, 0)
    a.finish(); a = A("Barrier.Light")
    a.box("Iron", (2.2, -.2, 3.42), (.5, .4, .4), .06); a.lathe("Amber", [(.3, 3.6), (.34, 3.8), (.26, 4.1), (0, 4.2)], 12, T(2.2, -.2, 0)); a.finish()
    # litter bin: ribbed drum + domed lid
    a = A("Can.Main"); a.lathe("Moss", [(1.0, .12), (1.12, .3), (1.2, 2.7), (1.2, 2.8), (1.02, 2.8), (.98, .5), (0, .5)], 20); a.lathe("MossDark", [(1.06, 0), (1.12, .16)], 20)
    for z in (.62, 1.6, 2.6): a.tube("MossDark", [((1.12 + (z - .3)*.034 + .03)*math.cos(q*math.pi/10), (1.12 + (z - .3)*.034 + .03)*math.sin(q*math.pi/10), z) for q in range(20)], .08, 5, closed=True)
    for q in range(10): a.box("MossDark", (0, -1.2, 1.6), (.14, .1, 2.0), .02, 1, T(rz=q*36 + 18))
    a.box("Cream", (0, -1.2, 1.72), (.85, .12, .85), .1); a.lathe("Cream", [(.92, .6), (1.0, 2.5), (.7, 2.72), (0, 2.75)], 12); a.finish()
    a = A("Can.Lid")
    a.lathe("MossDark", [(1.28, 2.78), (1.3, 2.95), (1.2, 3.02)], 20)
    for q in range(4): a.box("MossDark", (0, -1.02, 3.3), (.5, .16, .7), .04, 1, T(rz=q*90 + 45))
    a.lathe("Moss", [(1.24, 3.55), (1.28, 3.68), (1.0, 4.05), (.5, 4.28), (0, 4.34)], 20); a.lathe("MossDark", [(.16, 4.3), (.2, 4.45), (.1, 4.55), (0, 4.56)], 10); a.finish()
    # park bench: slatted seat and back, cast side frames
    a = A("Bench.Seat")
    for i in range(4): a.box("Slat", (0, -.85 + i*.52, 1.78), (7.4, .42, .2), .06)
    for i in range(3): a.box("Slat", (0, 1.02 + i*.12, 2.35 + i*.52), (7.4, .18, .42), .06, 1, T(0, 1.02 + i*.12, 2.35 + i*.52, rx=-13) @ T(0, -1.02 - i*.12, -2.35 - i*.52))
    a.finish(); a = A("Bench.Legs")
    for x in (-3.0, 3.0):
        a.tube("Iron", [(x, -1.05, .1), (x, -.95, .9), (x, -.9, 1.6)], [.17, .13, .13], 6); a.tube("Iron", [(x, 1.05, .1), (x, .85, .9), (x, .85, 1.6), (x, 1.3, 3.55)], [.17, .13, .13, .1], 6)
        a.box("Iron", (x, 0, 1.6), (.26, 2.1, .2), .04); a.tube("Iron", [(x, 1.0, 2.6), (x, 0, 2.72), (x, -.8, 2.6), (x, -1.0, 2.2), (x, -.88, 1.6)], .1, 6)
        a.tube("Iron", [(x, .85, .9), (x, 0, 1.3), (x, -.95, .9)], .08, 5)
        for y in (-1.05, 1.05): a.lathe("Iron", [(.3, 0), (.3, .08), (.16, .18)], 10, T(x, y, 0))
    a.finish()
    # street lamp: bolted base stays, pole and lantern break away
    a = A("Lamp.Base"); a.prism("Iron", circle(.85, 8, a0=.39), 0, .35, .08); a.lathe("Iron", [(.62, .35), (.5, .8), (.42, .95)], 12)
    for q in range(4): a.lathe("Chrome", [(.12, .35), (.12, .5), (0, .52)], 6, T(.62*math.cos(q*1.5708), .62*math.sin(q*1.5708), 0))
    a.finish(); a = A("Lamp.Main")
    a.lathe("Iron", [(.44, .8), (.46, 1.1), (.4, 2.4), (.5, 2.55), (.5, 2.75), (.32, 2.95), (.2, 12.6), (.3, 12.7), (.3, 12.95), (.16, 13.1), (.13, 14.2), (0, 14.4)], 12)
    for s in (-1, 1):
        a.tube("Iron", [(0, 0, 12.6), (s*.7, 0, 13.35), (s*1.7, 0, 13.55), (s*2.35, 0, 13.2), (s*2.4, 0, 12.75)], [.13, .12, .11, .1, .1], 6)
        M = T(s*2.4, 0, 0); a.lathe("Iron", [(.85, 12.15), (.8, 12.3), (.34, 12.7), (.12, 12.85)], 12, M); a.lathe("WarmLight", [(.3, 11.2), (.55, 11.35), (.66, 12.15)], 12, M); a.lathe("Iron", [(0, 11.0), (.16, 11.08), (.32, 11.22)], 10, M)
    a.finish()
    # fire hydrant
    a = A("Hydrant.Main"); a.lathe("HydRed", [(.86, .3), (.86, .5), (.62, .56), (.58, 1.95), (.78, 2.02), (.78, 2.2), (.64, 2.28), (.6, 2.55), (.36, 2.88), (.16, 2.95)], 16)
    a.lathe("Cream", [(.2, 2.93), (.2, 3.15), (.12, 3.2), (0, 3.2)], 5)
    for rz in (-90, 90): a.lathe("HydRed", [(.3, .5), (.3, .85)], 12, T(0, 0, 1.55, rz=rz, rx=90)); a.lathe("Cream", [(.38, .85), (.38, 1.02), (.14, 1.04), (.14, 1.16), (0, 1.16)], 8, T(0, 0, 1.55, rz=rz, rx=90))
    a.lathe("HydRed", [(.4, .5), (.4, .8)], 12, T(0, 0, 1.35, rx=90)); a.lathe("Cream", [(.5, .8), (.5, 1.0), (.18, 1.02), (.18, 1.16), (0, 1.16)], 8, T(0, 0, 1.35, rx=90))
    for q in range(6): a.lathe("Cream", [(.09, .5), (.09, .6), (0, .61)], 6, T(.74*math.cos(q*1.0472), .74*math.sin(q*1.0472), 0))
    a.finish(); a = A("Hydrant.Base"); a.lathe("Iron", [(.95, 0), (.95, .22), (.86, .3), (.4, .3), (.36, .12), (0, .12)], 16); a.finish()
    # mailbox
    a = A("Mailbox.Main"); prof = [(-1.05, .9), (1.05, .9)] + arc(1.05, 0, 180, 12, 0, 3.55); a.prism("Post", prof, -1.0, 1.0, .1, 1, Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
    for x in (-.78, .78):
        for y in (-.8, .8): a.box("PostDark", (x, y, .46), (.26, .26, .92), .04)
    a.box("PostDark", (0, 0, 1.02), (2.16, 2.26, .24), .06); a.box("PostDark", (0, -.86, 3.72), (1.6, .5, .62), .08, 1, T(0, -.86, 3.72, rx=-24) @ T(0, .86, -3.72)); a.box("Cream", (0, -1.12, 3.6), (1.2, .14, .12), .03)
    a.box("Cream", (0, -1.07, 2.35), (1.35, .1, .95), .06); a.upright("Post", [(-.5, 2.08), (.5, 2.08), (.5, 2.64), (-.5, 2.64)], -1.18, -1.05, 0); a.upright("Cream", stroke([(-.48, 2.62), (0, 2.28), (.48, 2.62)], .08), -1.22, -1.1, 0)
    a.finish()
    # newspaper box
    a = A("NewsBox.Main"); a.box("Paint", (0, .1, 2.35), (2.0, 1.6, 2.7), .14, 2); a.upright("Paint", [(-1, 3.6), (1, 3.6), (.8, 4.2), (-.8, 4.2)], -.3, .85, .08); a.box("Cream", (0, -.36, 3.9), (1.3, .1, .3), .03)
    for x in (-.7, .7): a.box("Iron", (x, .1, .5), (.22, 1.2, 1.0), .04)
    a.box("Iron", (0, .1, .1), (2.0, 1.7, .16), .04); a.box("Cream", (0, -.68, 2.6), (1.4, .1, 1.3), .02)
    for i in range(3): a.box("Iron", (0, -.74, 2.85 - i*.22), (1.1 - i*.2, .04, .07), 0)
    a.box("Chrome", (.72, -.74, 1.6), (.34, .16, .5), .04); a.finish()
    a = A("NewsBox.Door"); a.upright("Iron", [(-.9, 1.75), (.9, 1.75), (.9, 3.5), (-.9, 3.5)], -.86, -.76, .02); a.box("Tint", (0, -.88, 2.68), (1.4, .06, 1.2), 0); a.box("Chrome", (0, -.98, 1.92), (.8, .14, .12), .03); a.finish()
    # parking meter
    a = A("Meter.Main"); a.lathe("Iron", [(.42, 0), (.42, .1), (.2, .24), (.15, .4), (.14, 3.35), (.26, 3.42)], 10)
    a.upright("Chrome", [(-.42, 3.4), (.42, 3.4), (.56, 3.75), (.56, 4.4)] + arc(.56, 15, 165, 8, 0, 4.4) + [(-.56, 4.4), (-.56, 3.75)], -.34, .34, .08); a.upright("Tint", [(-.36, 4.3), (.36, 4.3)] + arc(.36, 15, 165, 6, 0, 4.42), -.4, -.3, 0)
    a.box("Orange", (0, -.37, 4.02), (.7, .06, .2), .01); a.box("Iron", (0, -.37, 3.68), (.4, .06, .1), .01); a.finish()
    # parking sign
    a = A("Sign.Post"); a.lathe("Iron", [(.4, 0), (.4, .1), (.13, .22), (.11, 7.6), (0, 7.65)], 8); a.upright("Cream", rrect(2.1, 2.7, .3, 4, 0, 6.4), -.26, -.12, .03); a.upright("Post", rrect(1.86, 2.46, .24, 4, 0, 6.4), -.32, -.22, 0)
    for p in glyph("P", 1.3, .8): a.upright("Cream", [(q[0], q[1] + 6.65) for q in stroke(p, .28)], -.4, -.28, 0)
    a.box("Cream", (0, -.34, 5.55), (1.1, .08, .16), 0); a.finish()
    # cafe table, umbrella, chair
    a = A("Table.Main"); a.lathe("Cream", [(1.75, 2.65), (1.82, 2.74), (1.75, 2.85)], 20); a.lathe("Iron", [(.95, 0), (.95, .1), (.3, .28), (.17, .45), (.17, 2.5), (.5, 2.66)], 12)
    a.lathe("Coral", [(.2, 2.85), (.16, 2.98), (.22, 3.2), (.14, 3.2)], 10, T(.8, -.6, 0)); a.lathe("Teal", [(.2, 2.85), (.16, 2.98), (.22, 3.2), (.14, 3.2)], 10, T(-.7, .5, 0)); a.finish()
    a = A("Table.Umbrella"); a.lathe("Slat", [(.1, 2.6), (.1, 8.2)], 8); R = 3.3; bm = bmesh.new()
    for col, od in (("Paint", 0), ("Cream", 1)):
        bm = bmesh.new()
        for i in range(8):
            if i % 2 != od: continue
            p = [math.pi/4*(i + k/2) for k in range(3)]; rows = [[(R*(1 if k != 1 else .965)*math.cos(q), R*(1 if k != 1 else .965)*math.sin(q), 6.35) for k, q in enumerate(p)], [(R*(1 if k != 1 else .965)*math.cos(q), R*(1 if k != 1 else .965)*math.sin(q), 6.75) for k, q in enumerate(p)], [(R*.55*math.cos(q), R*.55*math.sin(q), 7.75) for q in p]]
            V = [[bm.verts.new(v) for v in r] for r in rows]; top = bm.verts.new((0, 0, 8.25)); un = bm.verts.new((0, 0, 7.7))
            for k in range(2):
                bm.faces.new((V[0][k], V[0][k+1], V[1][k+1], V[1][k])); bm.faces.new((V[1][k], V[1][k+1], V[2][k+1], V[2][k])); bm.faces.new((V[2][k], V[2][k+1], top)); bm.faces.new((V[0][k+1], V[0][k], un))
        a._add(col, bm)
    a.blob("Slat", (0, 0, 8.35), .2, 1, 0); a.finish()
    a = A("Chair.Main"); a.lathe("Paint", [(.78, 1.75), (.84, 1.85), (.78, 1.95)], 14)
    for sx in (-1, 1):
        a.tube("Iron", [(sx*.55, -.55, 1.75), (sx*.75, -.75, 0)], .08, 5); a.tube("Iron", [(sx*.75, .8, 0), (sx*.62, .62, 1.8), (sx*.66, .82, 3.4), (sx*.4, .9, 3.75), (0, .92, 3.85)], .08, 5)
    a.box("Paint", (0, .86, 3.15), (1.2, .14, .5), .06); a.finish()
    # apple crate
    a = A("Crate.Main")
    for s in (-1, 1):
        for i in range(3): a.box("Slat", (0, s*.95, .4 + i*.52), (2.9, .16, .4), .04); a.box("Slat", (s*1.38, 0, .4 + i*.52), (.16, 1.8, .4), .04)
        for q in (-1, 1): a.box("SlatDark", (s*1.24, q*.8, .82), (.22, .22, 1.6), .03)
    a.box("SlatDark", (0, 0, .2), (2.7, 1.8, .16), .02); a.finish()
    a = A("Crate.Fruit"); rnd = random.Random(3)
    for i in range(4):
        for j in range(3): a.blob("Apple", (-1 + i*.66 + rnd.uniform(-.05, .05), -.6 + j*.6, 1.45 + rnd.uniform(-.06, .1)), .34, 1, 0)
    a.box("Apple", (0, 0, 1.2), (2.5, 1.7, .3), 0)
    for i in (0, 3, 5, 9): a.leaf("Leaf", T(-1 + (i % 4)*.66, -.6 + (i//4)*.6, 1.8, rz=i*70), .3, .18)
    a.finish(75)
    # planter + shrub
    a = A("Planter.Main"); a.loft("Clay", [(z, rrect(w, w*.72, .3, 4)) for z, w in ((0, 3.0), (.15, 3.15), (1.35, 3.6), (1.4, 3.85), (1.75, 3.9), (1.78, 3.5))]); a.box("Soil", (0, 0, 1.72), (3.2, 2.2, .2), .02)
    for x in (-1.1, 0, 1.1): a.box("SlatDark", (x, -1.2, .8), (.5, .16, .8), .04, 1, T(rx=0))
    a.finish(); a = A("Planter.Plant")
    for i, (x, y, z, r, c) in enumerate(((-.9, 0, 2.4, .85, "LeafDark"), (.9, .1, 2.35, .85, "LeafDark"), (0, .1, 2.75, 1.0, "Leaf"), (-.5, -.4, 2.5, .6, "Leaf"), (.6, -.45, 2.55, .6, "LeafLight"))): a.blob(c, (x, y, z), r, 2, .16, i)
    for i in range(9): q = i*2.4; a.blob("Pink", (1.25*math.cos(q), .8*math.sin(q) - .1, 2.6 + .5*math.sin(i*1.7)), .2, 1, 0)
    a.finish(75)
    # shopping trolley
    a = A("Trolley.Main"); q0 = lambda z, k: [(-.95*k, -1.5*k, z), (.95*k, -1.5*k, z), (.95*k, 1.3, z), (-.95*k, 1.3, z)]
    for z, k in ((1.5, .82), (2.05, .91), (2.7, 1.0)): a.tube("Chrome", q0(z, k), .06 if z < 2.6 else .09, 5, closed=True)
    for i in range(5):
        x = -.7 + i*.35; a.tube("Chrome", [(x*.9, -1.23, 1.5), (x*1.05, -1.5, 2.7)], .035, 4); a.tube("Chrome", [(x*.9, -1.23, 1.5), (x*.9, 1.3, 1.5)], .035, 4); a.tube("Chrome", [(x*.9, 1.3, 1.5), (x*1.05, 1.3, 2.7)], .035, 4)
        for s in (-1, 1): a.tube("Chrome", [(s*.78, -1.0 + i*.5, 1.5), (s*.95, -1.15 + i*.55, 2.7)], .035, 4)
    for s in (-1, 1):
        a.tube("Iron", [(s*.8, 1.3, 2.7), (s*.8, 1.75, 3.1), (s*.75, 1.3, 1.4), (s*.75, 1.2, .5), (s*.6, -1.3, .45)], .08, 5)
        for y in (-1.25, 1.2): a.lathe("Iron", [(.24, -.1), (.24, .1)], 10, T(s*.68, y, .24, ry=90))
    a.tube("Coral", [(-.85, 1.75, 3.1), (.85, 1.75, 3.1)], .13, 8); a.finish()
    # cardboard box
    a = A("Box.Main"); a.box("Card", (0, 0, .85), (2.1, 1.8, 1.7), .05); a.box("Tape", (0, 0, .87), (.34, 1.84, 1.74), .02); a.box("Tape", (.55, -.93, .5), (.55, .04, .4), 0); a.finish()
    # bollard
    a = A("Bollard.Main"); a.lathe("Iron", [(.62, 0), (.62, .15), (.46, .28), (.42, 2.6), (.5, 2.7), (.5, 2.95), (.36, 3.2), (0, 3.3)], 14); a.lathe("ToyYellow", [(.45, 1.95), (.45, 2.35)], 14); a.finish()

# ---------------------------------------------------------------- cars
TURN = T(rz=90)
def boolean(bm, cutters):
    me = bpy.data.meshes.new("b"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("b", me); sc = bpy.context.scene.collection; sc.objects.link(o); tmp = [o]
    for c in cutters:
        m2 = bpy.data.meshes.new("c"); c.to_mesh(m2); c.free(); o2 = bpy.data.objects.new("c", m2); sc.objects.link(o2); tmp.append(o2)
        md = o.modifiers.new("x", 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = o2; md.solver = 'EXACT'
    dg = bpy.context.evaluated_depsgraph_get(); r = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); out = bmesh.new(); out.from_mesh(r); bpy.data.meshes.remove(r)
    for t in tmp: m = t.data; bpy.data.objects.remove(t); bpy.data.meshes.remove(m)
    return out
def slab(prof, w, bevel, seg, L, taper, shoulder=None):
    """Side profile (x, z) extruded to width w, nose and tail pulled in, edges rounded."""
    bm = bmesh.new(); 
    if area(prof) < 0: prof = prof[::-1]
    f = [bm.verts.new((x, -w/2, z)) for x, z in prof]; b = [bm.verts.new((x, w/2, z)) for x, z in prof]; n = len(prof)
    bm.faces.new(f); bm.faces.new(b[::-1])
    for i in range(n): bm.faces.new((f[(i+1) % n], f[i], b[i], b[(i+1) % n]))
    for x in (L/2 - 2.6, L/2 - 1.5, L/2 - .7):
        for s in (-1, 1): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(s*x, 0, 0), plane_no=(1, 0, 0))
    if shoulder:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, shoulder[0]), plane_no=(0, 0, 1))
    for v in bm.verts:
        d = max(0, abs(v.co.x) - (L/2 - 2.6))/2.6; v.co.y *= 1 - taper*d*d
        if shoulder and v.co.z > shoulder[0] + .02: v.co.y *= 1 - shoulder[1]*min(1, (v.co.z - shoulder[0])/.9)
        if shoulder and v.co.z < shoulder[0] - .3: v.co.y *= .965
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    es = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .6]
    bmesh.ops.bevel(bm, geom=es, offset=bevel, segments=seg, profile=.5, affect='EDGES', clamp_overlap=True); return bm
def wheel(a, x, y, r, w):
    s = 1 if y > 0 else -1; M = T(x, y, r, rx=-90*s)
    a.lathe("Tyre", [(r*.7, -w/2), (r*.93, -w/2), (r, -w/2 + .12), (r, w/2 - .12), (r*.93, w/2), (r*.72, w/2), (r*.7, w/2 - .2)], 20, M)
    a.lathe("Chrome", [(r*.7, w/2 - .16), (r*.7, w/2 + .02), (r*.62, w/2 + .02), (r*.56, w/2 - .12), (r*.24, w/2 - .04), (r*.16, w/2 + .06), (0, w/2 + .06)], 16, M)
    for k in range(5): a.box("Tyre", (r*.4*math.cos(k*1.2566), r*.4*math.sin(k*1.2566), w/2 - .1), (r*.2, r*.17, .12), .02, 1, M)
def car(kind, L, W, prof, wheels, r, cabin, seams, handles, lamps, extra=None, taper=.1, sh=(2.2, .035), roofcol="Paint", bumper=(1.05, .7)):
    a = A(kind + ".Main"); a.M = TURN; bm = slab(prof, W, .2, 2, L, taper, sh); cut = []
    for x in wheels:
        for s in (-1, 1):
            c = bmesh.new(); bmesh.ops.create_cone(c, cap_ends=True, segments=24, radius1=r + .26, radius2=r + .26, depth=1.3); c.transform(T(x, s*(W/2 - .3), r + .04, rx=90)); cut.append(c)
    a._add("Paint", boolean(bm, cut))
    for x in wheels:
        for s in (-1, 1):
            wheel(a, x, s*(W/2 - .42), r, .78); a.lathe("Ink", [(r + .24, 0), (r + .24, .06), (0, .06)], 20, T(x, s*(W/2 - .92), r + .04, rx=90 if s < 0 else -90))
            R = r + .3; a.tube("Paint", [(x + R*math.cos(q), s*(W/2 + .0), r + .04 + R*math.sin(q)) for q in [math.pi*(.09 + .82*i/12) for i in range(13)]], .09, 5)
    # glasshouse: x of windscreen base, roof front, roof rear, rear base; half widths; heights
    if cabin:
        xf, rf, rr, xr, wb, wt, zb, zt, pil = cabin
        def frus(k, z0, z1): 
            u0 = (z0 - zb)/(zt - zb); u1 = (z1 - zb)/(zt - zb); q = lambda u: [(xr + (rr - xr)*u + k, -(wb + (wt - wb)*u) + k), (xf + (rf - xf)*u - k, -(wb + (wt - wb)*u) + k), (xf + (rf - xf)*u - k, (wb + (wt - wb)*u) - k), (xr + (rr - xr)*u + k, (wb + (wt - wb)*u) - k)]; return [(z0, q(u0)), (z1, q(u1))]
        a.loft("Tint", frus(.06, zb - .1, zt - .02))
        a.prism(roofcol, rrect(rf - rr + .5, 2*wt + .14, .4, 4, (rf + rr)/2, 0), zt - .06, zt + .2, .1, 2)
        for s in (-1, 1):
            for x0, x1, rad in [(xf, rf, .13), (xr, rr, .17)] + [(p, p, .11) for p in pil]: a.tube("Paint", [(x0, s*(wb - .02), zb - .1), (x1, s*(wt - .0), zt)], rad, 6)
            a.box("Paint", ((xf + xr)/2, s*wb, zb), (xf - xr, .16, .16), .04)
            a.box("Iron", ((rf + xf)/2 - .1, s*(wb + .1), zb + .34), (.2, .5, .12), .03); a.box("Paint", ((rf + xf)/2 - .1, s*(wb + .52), zb + .44), (.4, .5, .5), .1, 2)
        for s in (-1, 1): a.box("Seat", ((rf + rr)/2 + .5, s*wt*.5, zb + .35), (.45, 1.3, 1.5), .14, 1, T((rf + rr)/2 + .5, 0, zb, ry=-10) @ T(-(rf + rr)/2 - .5, 0, -zb))
        a.box("Seat", (rr + .15, 0, zb + .3), (.4, 2*wt*.8, 1.0), .14); a.box("Seat", (xf - .75, 0, zb + .1), (.8, 2*wt*.9, .4), .1); a.tube("Ink", [(xf - 1.35 + .1*math.cos(q), wt*.5 + .42*math.sin(q), zb + .42 + .4*math.cos(q)) for q in [i*math.pi/6 for i in range(12)]], .06, 5, closed=True)
    for s in (-1, 1):
        for x, z0, z1 in seams: a.box("Ink", (x, s*(W/2 - .02), (z0 + z1)/2), (.05, .09, z1 - z0), 0)
        for x, z in handles: a.box("Chrome", (x, s*(W/2 + .03), z), (.62, .16, .16), .05)
        a.box("Ink", (sum(wheels)/2, s*(W/2 - .06), .86), (abs(wheels[0] - wheels[1]) - 2*r - .5, .22, .3), .05)
        hx, hz, hw, hh, tx, tz, tw, th = lamps; fy = W/2*(1 - taper) - hw/2 - .28; ty = W/2*(1 - taper) - tw/2 - .24
        a.upright("Chrome", rrect(hw + .18, hh + .18, .2, 4, s*fy, hz), -.12, .08, .03, 1, T(hx, 0, 0, rz=90)); a.upright("HeadLamp", rrect(hw, hh, .16, 4, s*fy, hz), -.18, 0, .03, 1, T(hx, 0, 0, rz=90))
        a.upright("TailLamp", rrect(tw, th, .1, 3, s*ty, tz), -.14, .1, .03, 1, T(-tx, 0, 0, rz=-90)); a.box("HeadLamp", (hx - .02, s*(fy + hw*.1), hz - hh/2 - .24), (.16, hw*.7, .12), .02)
    if extra: extra(a)
    a.finish()
    for nm, x, s in (("FrontBumper", L/2, 1), ("RearBumper", -L/2, -1)):
        b = A(f"{kind}.{nm}"); b.M = TURN; w = W*(1 - taper) + .3; z, h = bumper
        pts = [(x - s*1.0, -W/2 + .02), (x - s*.35, -w/2 - .02), (x + s*.16, -w/2 + .4), (x + s*.24, 0), (x + s*.16, w/2 - .4), (x - s*.35, w/2 + .02), (x - s*1.0, W/2 - .02), (x - s*1.0, W/2 - .3), (x - s*.4, w/2 - .3), (x - s*.1, 0), (x - s*.4, -w/2 + .3), (x - s*1.0, -W/2 + .3)]
        b.prism("PaintTwo" if kind != "Van" else "Iron", pts, z - h/2, z + h/2, .1, 2); b.box("Cream", (x + s*.28, 0, z + .02), (.08, 1.3, .42), .02); b.finish()
    b = A(kind + ".Hubcap"); b.M = TURN; b.lathe("Chrome", [(r*.6, 0), (r*.6, .06), (r*.3, .14), (0, .16)], 14, T(wheels[0], -(W/2 - .42) - .39, r, rx=90)); b.finish()
def grille(x, w, z, h, n):
    def f(a):
        a.upright("Ink", rrect(w, h, .15, 3, 0, z), -.1, .1, .03, 1, T(x, 0, 0, rz=90))
        for i in range(n): a.box("Chrome", (x + .1, 0, z - h/2 + h*(i + .5)/n), (.08, w - .2, h/n*.34), .01)
    return f
def cars():
    car("Hatch", 10.0, 5.2, [(-4.6, .62), (4.6, .62), (5.0, 1.0), (5.0, 1.9), (4.75, 2.3), (2.6, 2.75), (-4.3, 2.85), (-4.9, 2.6), (-5.0, 1.9), (-5.0, 1.0)], (3.15, -3.15), 1.0,
        (2.75, 1.35, -3.3, -4.55, 2.32, 1.95, 2.72, 4.5, (-.75,)), ((1.75, .95, 2.65), (-.95, .95, 2.65)), ((-.45, 2.3),), (4.98, 1.75, .85, .85, 4.98, 2.1, .5, .95), grille(4.98, 1.7, 1.75, .42, 2), .13)
    def sed(a):
        grille(6.12, 2.3, 1.8, .62, 3)(a); a.box("Chrome", (-6.1, 0, 2.0), (.14, 1.6, .1), .02); a.box("Ink", (-4.3, 0, 2.7), (.05, 4.4, .06), 0); a.box("Ink", (3.0, 0, 2.66), (.05, 4.4, .06), 0)
    SP = [(-5.7, .62), (5.7, .62), (6.1, 1.0), (6.12, 1.95), (5.85, 2.3), (2.9, 2.65), (-3.6, 2.72), (-5.9, 2.6), (-6.1, 2.2), (-6.1, 1.0)]
    SC = (2.7, 1.2, -2.0, -3.7, 2.45, 2.05, 2.62, 4.35, (-.45,)); SS = ((1.75, .95, 2.55), (-.45, .95, 2.55), (-2.45, 1.9, 2.55)); SH = ((.05, 2.2), (-2.05, 2.2)); SL = (6.08, 1.85, 1.0, .62, 6.08, 2.0, 1.15, .45)
    car("Sedan", 12.2, 5.6, SP, (3.95, -3.75), 1.02, SC, SS, SH, SL, sed, .12)
    def taxi(a):
        sed(a); a.box("Ink", (-.4, 0, 4.62), (.9, 2.3, .16), .04); a.box("WarmLight", (-.4, 0, 4.92), (.62, 2.1, .5), .12, 2); a.box("Ink", (-.06, 0, 4.92), (.06, 1.2, .16), 0)
        for s in (-1, 1):
            for i in range(14):
                for k in range(2):
                    if (i + k) % 2 == 0: a.box("Ink", (-1.6 + i*.24, s*(2.8 - .0), 1.5 + k*.24), (.24, .08, .24), 0)
    car("Taxi", 12.2, 5.6, SP, (3.95, -3.75), 1.02, SC, SS, SH, SL, taxi, .12)
    def suv(a):
        grille(6.02, 2.4, 2.1, .8, 4)(a)
        for s in (-1, 1):
            a.tube("Iron", [(1.2, s*1.95, 5.5), (.9, s*1.95, 5.68), (-3.9, s*1.95, 5.68), (-4.2, s*1.95, 5.5)], .09, 6)
        a.lathe("Tyre", [(.95, 0), (.95, .55)], 18, T(-6.0, 0, 2.6, ry=-90)); a.lathe("PaintTwo", [(.72, .5), (.72, .62), (0, .66)], 16, T(-6.0, 0, 2.6, ry=-90)); a.box("Ink", (3.0, 0, 3.14), (.05, 4.4, .06), 0)
    car("Suv", 12.0, 5.9, [(-5.6, .95), (5.6, .95), (6.0, 1.3), (6.02, 2.45), (5.7, 2.85), (2.9, 3.15), (-5.6, 3.2), (-6.0, 2.9), (-6.0, 1.3)], (3.75, -3.75), 1.22,
        (2.75, 1.5, -4.9, -5.6, 2.62, 2.3, 3.12, 5.25, (-.35, -2.9)), ((1.85, 1.25, 3.05), (-.35, 1.25, 3.05), (-2.6, 2.3, 3.05)), ((.15, 2.65), (-2.1, 2.65)), (5.98, 2.2, .9, .8, 5.98, 2.35, .5, 1.0), suv, .09, (2.6, .03), "PaintTwo", (1.4, .75))
    def van(a):
        # windscreen, cab side glass, sliding door track, rear doors, side stripe
        a.upright("Tint", [(-2.45, 0), (2.45, 0), (2.25, 2.15), (-2.25, 2.15)], -.09, .12, .05, 1, T(5.5, 0, 3.32, rz=90) @ T(rx=-26.5)); a.box("Ink", (5.62, .7, 3.35), (.08, 1.7, .08), .02, 1, T(5.62, .7, 3.35, rx=9) @ T(-5.62, -.7, -3.35))
        for s in (-1, 1):
            q = [(4.95, 3.35), (4.05, 5.1), (2.6, 5.1), (2.6, 3.35)]; a.upright("Tint", [(x, z) for x, z in q], s*3.0 - (.1 if s < 0 else -.02), s*3.0 + (.02 if s < 0 else .1), .02) if False else a.prism("Tint", q, s*2.94 - .1, s*2.94 + .1, .02, 1, Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
            a.box("PaintTwo", (-2.2, s*3.02, 2.35), (8.4, .08, .5), .02); a.box("Ink", (-2.7, s*3.03, 3.4), (6.6, .1, .09), 0); a.box("Iron", (4.6, s*3.35, 3.5), (.25, .6, .14), .03); a.box("Iron", (4.65, s*3.72, 3.9), (.34, .4, 1.0), .1, 2)
            a.box("Tint", (-6.92, s*1.35, 4.5), (.12, 1.7, 1.3), .05); a.box("Chrome", (-6.96, s*.3, 2.9), (.12, .14, .7), .03)
        a.box("Ink", (-6.93, 0, 3.4), (.08, .07, 4.4), 0); a.box("PaintTwo", (-1.4, 0, 6.42), (3.4, 3.2, .22), .1); 
        for i in range(4): a.box("Iron", (-2.4 + i*.65, 0, 6.56), (.22, 2.6, .08), .02)
        grille(6.98, 2.6, 2.05, .55, 3)(a)
    car("Van", 14.0, 6.0, [(-6.6, .75), (6.6, .75), (7.0, 1.15), (7.0, 2.35), (6.6, 2.85), (5.55, 3.2), (4.45, 5.4), (3.9, 6.1), (-6.6, 6.35), (-6.95, 6.0), (-6.95, 1.15)], (4.55, -4.25), 1.12,
        None, ((5.0, 1.1, 3.1), (2.35, 1.1, 5.6), (-1.7, 1.1, 5.6)), ((2.85, 2.95), (1.9, 2.95)), (6.96, 2.1, .85, .8, 6.94, 2.5, .4, 1.5), van, .08, (3.0, .03), "Paint", (1.2, .8))
def marker():
    a = A("Origin.Mark"); a.box("Marker", (0, 0, 0), (1, 1, 1), 0); a.finish()
def build():
    OUT.clear(); sign(); props(); cars(); marker(); return list(OUT)
def export(path):
    lc = bpy.context.view_layer.layer_collection.children["Library"]; lc.exclude = False
    for ch in lc.children: ch.exclude = ch.name not in OUT
    bpy.context.view_layer.update(); bpy.ops.object.select_all(action='DESELECT'); rep = {}
    for n in OUT:
        for o in bpy.data.collections[n].objects: o.location = (0, 0, 0); o.select_set(True); rep[n] = rep.get(n, 0) + sum(len(p.vertices) - 2 for p in o.data.polygons)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_materials='EXPORT', export_cameras=False, export_lights=False, export_animations=False); return rep
def lay(rows, gapx=4):
    """Contact sheet: pieces of a kind overlap at one origin. rows = [[(kind, step)]]."""
    for r, (y, items) in enumerate(rows):
        x = 0
        for kind, w in items:
            x += w/2
            for n in OUT:
                if n.split("-")[0] == kind:
                    for o in bpy.data.collections[n].objects: o.location = (x, y, 0)
            x += w/2 + gapx
