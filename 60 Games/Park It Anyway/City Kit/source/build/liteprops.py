# Low-poly street props, cars, trees, people, plaza pieces, train line. Pieces: "<Kind>-<Piece>__Body".
import sys, os
SP = os.path.expanduser(r"~\oblah\60 Games\Park It Anyway\Street Props\source\build")
if SP not in sys.path: sys.path.insert(0, SP)
from lite import *
import lite, kit, street, rail
Z = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))        # outline (y, z) pushed along X
class L2(Lite): tint = ("Paint",)
def old_props():
    """The Street Props generators, run through the simplifier."""
    keep = kit.A; kit.A = lambda n: L2(n); kit.props(); kit.A = keep
def old_street():
    for m in (street,): k = m.Kit; m.Kit = Lite; m.signal(); m.hall(); m.door(); m.Kit = k
def tree(kind, c, l, d):
    a = Lite(kind + ".Base"); a.r("Soil", (0, 0, .12), (4.8, 4.8, .24), skip="d"); a.lathe("Trunk", [(1.0, .1), (.7, 1.4), (0, 1.5)], 7); a.finish(80)
    a = Lite(kind + ".Main"); a.tube("Trunk", [(0, 0, 1.2), (.1, 0, 5), (0, .1, 9)], [.68, .52, .4], 6); [a.tube("TrunkD", [(0, 0, 5.6 + k*.5), (x, y, 9.8)], [.34, .2], 4) for k, (x, y) in enumerate(((2.8, .6), (-2.6, 1), (.4, -2.7)))]
    a.blob(c, (0, 0, 12), 3.7, 1, .06, 1, (1, 1, .85)); a.finish(80)
    for n, bl in (("CrownA", ((3.3, .6, 10.8, 2.9, c), (2.3, -1.7, 12.9, 2.0, l))), ("CrownB", ((-3.2, .8, 10.6, 2.9, d), (-2.0, 1.8, 13.0, 2.1, c))), ("CrownC", ((.3, -3.0, 10.5, 2.6, d), (.3, .5, 14.4, 2.4, l)))):
        a = Lite(f"{kind}.{n}"); [a.blob(q, (x, y, z), r, 1, .06, i + 3, (1, 1, .85)) for i, (x, y, z, r, q) in enumerate(bl)]; a.finish(80)
def wheel(a, x, y, r, w):
    N = T(x, y, r, ry=90 if x > 0 else -90); a.lathe("Tyre", [(r, -w), (r, 0), (0, .02)], 10, N); a.lathe("Rim", [(r*.56, .0), (r*.56, .12), (0, .16)], 8, N)
def car(kind, L, W, H, belt, cab, hood, trunk_, roofc="Paint", extra=None, nose=.55):
    """Nose toward +Y. cab = (y front base, y front top, y rear top, y rear base)."""
    r = .98; g = .55; hl = L/2; hw = W/2 - .12
    a = L2(kind + ".Main"); a.r("Ink", (0, 0, .9), (W - .9, L - 1, .8))
    prof = [(-hl + .25, g + .1), (hl - .3, g + .1), (hl - .05, belt*.62), (hl - .5, hood), (cab[0], belt), (cab[3], belt), (-hl + .3, trunk_), (-hl + .05, belt*.62)]
    a.prism("Paint", prof, -hw, hw, 0, 1, Z)
    b, t = W/2 - .22, W/2 - .75; top = H - .28; P = lambda s, y, z, k: (s*(b + (t - b)*k), y, z)
    y0, y1, y2, y3 = cab; a.hexa(roofc, [(-b, y3, belt), (b, y3, belt), (b, y0, belt), (-b, y0, belt), (-t, y2, H), (t, y2, H), (t, y1, H), (-t, y1, H)], None, "d")
    q = lambda p0, p1, k: p0 + (p1 - p0)*k; k0, k1 = .1, .84; G = "Tint"
    for s in (-1, 1):
        mid = (y1 + y2)/2
        for u0, u1, v0, v1 in ((q(y3, y2, k0) + .35, mid - .18, q(y3, y2, k1) + .3, mid - .18), (mid + .18, q(y0, y1, k0) - .35, mid + .18, q(y0, y1, k1) - .3)):
            f = [(s*(q(b, t, k0) + .05), u0, q(belt, H, k0)), (s*(q(b, t, k0) + .05), u1, q(belt, H, k0)), (s*(q(b, t, k1) + .05), v1, q(belt, H, k1)), (s*(q(b, t, k1) + .05), v0, q(belt, H, k1))]; a.poly(G, f if s > 0 else f[::-1])
    for ya, yb, o in ((y0, y1, .06), (y3, y2, -.06)):
        f = [(-b + .45, q(ya, yb, k0) + o, q(belt, H, k0)), (b - .45, q(ya, yb, k0) + o, q(belt, H, k0)), (t - .2, q(ya, yb, k1) + o, q(belt, H, k1)), (-t + .2, q(ya, yb, k1) + o, q(belt, H, k1))]; a.poly(G, f[::-1] if o > 0 else f)
    for s in (-1, 1):
        for y in (hl*.6, -hl*.6): a.lathe("Ink", [(r + .2, 0), (r + .2, .03), (0, .03)], 10, T(s*hw, y, r, ry=90*s)); wheel(a, s*(W/2 - .02), y, r, .7)
        a.r("HeadLamp", (s*(W/2 - 1.05), hl - .12, belt*.66), (1.2, .34, .62)); a.r("TailLamp", (s*(W/2 - .95), -hl + .06, belt*.7), (1.2, .3, .6))
    a.r("Ink", (0, hl - .1, belt*.62), (W - 3.6, .3, .6))
    if extra: extra(a)
    a.finish(30)
    a = Lite(kind + ".FrontBumper"); a.r("Cream", (0, hl + .05, .95), (W - .1, .55, .7)); a.finish(); a = Lite(kind + ".RearBumper"); a.r("Cream", (0, -hl - .05, .95), (W - .1, .55, .7)); a.finish()
    a = Lite(kind + ".Hubcap"); a.lathe("Chrome", [(.6, .0), (.5, .14), (0, .2)], 8, T(W/2 + .16, hl*.6, r, ry=90)); a.finish()
def cars():
    def taxi(a): a.r("Cream", (0, -.6, 4.75), (2.6, 1.0, .7), skip="d"); [a.say("Ink", 0, 4.75, "TAXI", .62, T(0, -.6, 0, 0 if s < 0 else 180), .56) for s in (-1, 1)]; [a.r("Ink" if k % 2 else "Cream", (s*2.72, -3.3 + k*.72, 1.95), (.06, .72, .42)) for s in (-1, 1) for k in range(10)]
    def rack(a): [a.r("Iron", (s*1.7, -1, 5.62), (.2, 5, .2)) for s in (-1, 1)]; a.r("Slat", (0, -1, 5.75), (3.8, .4, .16))
    def van(a): [a.r("Cream", (s*2.95, -1.6, 3.4), (.08, 8.4, 1.5)) for s in (-1, 1)]; [a.say("CoralDeep", 0, 3.4, "BREAD", 1.3, T(s*2.99, -1.6, 0, 90*s), .06) for s in (-1, 1)]
    car("Sedan", 12, 5.5, 4.45, 2.75, (2.4, .9, -2.6, -4.0), 2.45, 2.55); car("Taxi", 12, 5.5, 4.45, 2.75, (2.4, .9, -2.6, -4.0), 2.45, 2.55, "Paint", taxi)
    car("Hatch", 9.9, 5.1, 4.65, 2.8, (2.5, 1.0, -3.2, -4.5), 2.4, 2.75); car("Suv", 12, 5.8, 5.5, 3.2, (2.7, 1.5, -4.4, -5.6), 2.95, 3.15, "Paint", rack); car("Van", 13.8, 5.9, 6.35, 3.3, (5.0, 3.4, -6.2, -6.7), 2.9, 3.25, "Paint", van)
def person(n, skin, shirt, pants, hair, extra=None):
    a = Lite(f"{n}.Body"); a.r(shirt, (0, 0, 2.95), (1.7, .95, 1.75)); a.box(pants, (0, 0, 2.05), (1.5, .85, .4), 0); a.box(skin, (0, 0, 4.55), (1.25, 1.15, 1.25)); a.r(hair, (0, .1, 5.2), (1.4, 1.3, .5)); a.r(hair, (0, .56, 4.75), (1.36, .3, 1.1))
    [a.r("Ink", (s*.28, -.6, 4.62), (.17, .06, .28)) for s in (-1, 1)]
    for s in (-1, 1): a.r(shirt, (s*1.08, 0, 3.4), (.5, .6, .9)); a.r(skin, (s*1.08, -.08, 2.6), (.42, .5, .85))
    if extra: extra(a)
    a.finish()
    for q, s in (("LegL", -1), ("LegR", 1)): a = Lite(f"{n}.{q}"); a.r(pants, (s*.4, 0, 1.2), (.62, .7, 1.7)); a.r("Cream", (s*.4, -.12, .22), (.66, 1.0, .44)); a.finish()
def people():
    person("PedA", "BrickTanL", "Teal", "Navy", "PlankD", lambda a: a.r("Coral", (0, .75, 3.1), (1.3, .6, 1.4))); person("PedB", "Plank", "Lemon", "IndigoD", "Ink", lambda a: a.r("Cherry", (0, -.15, 5.4), (1.45, 1.9, .3)))
    person("PedC", "TrunkD", "Coral", "SlateD", "Ink", lambda a: (a.r("Plank", (1.12, -.1, 1.7), (.4, 1.3, 1.1)))); person("PedD", "BrickClayL", "Blossom", "Cream", "BrickRedD", lambda a: a.r("Cream", (-1.08, -.55, 2.6), (.4, .4, .6)))
    person("PedE", "BrickClay", "Indigo", "Stucco", "Conc", lambda a: a.r("ConcD", (0, .1, 5.55), (1.7, 1.7, .22)))
def plaza():
    a = Lite("Fountain"); a.lathe("ConcD", [(17, 0), (17, 2.2), (15.4, 2.2), (15.4, 1.2)], 18); a.lathe("Aqua", [(15.6, 1.5), (0, 1.5)], 18); a.lathe("Conc", [(4.4, 1), (3, 3), (2.2, 8), (7.4, 9.6), (7.4, 10.4), (0, 10.2)], 12); a.lathe("GlassL", [(6.8, 10.5), (0, 10.5)], 12); a.lathe("Conc", [(1.6, 10), (1.1, 14.4), (3.6, 15.4), (3.6, 16), (0, 16)], 10); a.lathe("Gold", [(.8, 16), (1.7, 18), (0, 21)], 8); a.finish()
    a = Lite("Kiosk"); a.r("GreenD", (0, 0, 4.2), (12, 8, 8.4), skip="d"); a.w2("PaneB", 0, 5.2, 9.6, 4, T(0, -4, 0), .12); a.w("Plank", 0, 3, 11, .5, 1.6, T(0, -4, 0)); a.w2("CityGlow", 0, 7, 9.6, .7, T(0, -4, 0), .2); board(a, T(0, -4, 0), 9.4, 12.6, 2.6, "Green", "Cream", "NEWS", 2, .8); a.r("Green", (0, 0, 9.4), (12.4, 8.4, 2.4)); a.loft("GreenD", [(10.6, rrect(14, 10, .1, 1)), (13.4, rrect(3, 2, .1, 1))]); a.finish()
    a = Lite("Stall.Main"); a.r("Plank", (0, .3, 1.9), (9, 4, 3.4), skip="d"); [a.r("PlankL", (0, -1.8, .8 + k*1.1), (9.3, .3, .7)) for k in range(3)]; [a.r("PlankD", (s*4.5, y, 4), (.4, .4, 8)) for s in (-1, 1) for y in (-2.2, 2.4)]; a.finish()
    a = Lite("Stall.Fruit"); [a.blob(c, (-3.3 + k*2.2, .2, 4.1), 1.15, 1, 0, k, (1, 1.2, .75)) for k, c in enumerate(("Tomato", "Lemon", "Leafy", "Orange"))]; a.finish(80)
    a = Lite("Stall.Canopy"); M = T(0, 2.8, 0); canopy(a, M, 10.6, 9.6, 6.4, "Cherry", "Cream", 7, 2); a.finish()
    a = Lite("Stack.Main"); a.r("Card", (-1.3, 0, 1.2), (2.4, 2.4, 2.4)); a.r("Tape", (-1.3, 0, 1.2), (.4, 2.46, 2.46)); a.r("Card", (1.3, .2, 1.2), (2.5, 2.3, 2.4)); a.r("Tape", (1.3, .2, 1.2), (.4, 2.36, 2.46)); a.finish()
    a = Lite("Stack.Top"); a.r("BrickTanL", (-.2, 0, 3.5), (2.6, 2.4, 2.2)); a.r("Tape", (-.2, 0, 3.5), (.4, 2.46, 2.26)); a.finish(); a = Lite("Stack.Cap"); a.r("Card", (.3, .1, 5.4), (1.9, 1.9, 1.6)); a.r("Coral", (.3, .1, 5.4), (.36, 1.96, 1.66)); a.finish()
# ------------------------------------------------------------------ train line, X along the rails, rail top z=36.6 in the portal/pier, z=0 in the train/span
def tcar(n, cab):
    a = Lite(n); x1 = 19 if cab else 26; L = x1 + 26; c = (x1 - 26)/2
    a.r("TrainK", (c, 0, 2), (L - 1, 9.6, 1.8)); a.r("TrainO", (c, 0, 4.4), (L, 12.2, 3.2)); a.r("TrainC", (c, 0, 6.3), (L, 12.4, .6)); a.r("TrainK", (c, 0, 8.7), (L, 12, 4.4), skip="td"); a.r("TrainO", (c, 0, 11.3), (L, 12.3, 1)); a.prism("TrainS", [(-6, 11.8), (6, 11.8), (4.4, 13.4), (-4.4, 13.4)], c - L/2 + .2, c + L/2 - .2, 0, 1, Z.copy())
    for s in (-1, 1):
        M = T(0, s*6, 0, 0 if s < 0 else 180); f = 1 if s < 0 else -1
        for k, x in enumerate((-20.5, -15.5, -9.5, -4.5, 4.5, 9.5, 15.5, 20.5)):
            if x < x1 - 2: a.w2("CityGlow", f*x, 8.7, 3.8, 3.2, M, .16)
        for x in (-12.5, 0, 12.5): a.w("TrainC", f*x, 6.7, 3.2, 8.2, .35, M); a.w2("CityGlow", f*x, 8.6, 2, 3.4, M, .5)
    [a.r("TrainK", (x, s*3.6, .95), (8, .9, 1.9)) for x in (-17, 14 if cab else 17) for s in (-1, 1)]; a.r("TrainSD", (-11, 0, 13.9), (9, 5, 1.2), skip="d"); a.r("TrainSD", (8, 0, 13.9), (9, 5, 1.2), skip="d"); a.r("Rubber", (-26.4, 0, 6.6), (1.2, 5.6, 8.4))
    if cab:
        o = lambda hw, l: [(18.9, -hw), (19 + l*.75, -hw*.86), (19 + l, -hw*.45), (19 + l, hw*.45), (19 + l*.75, hw*.86), (18.9, hw)]
        for col, z0, z1, hw, l0, l1 in (("TrainK", 1.2, 2.8, 5.6, 5.6, 6.2), ("TrainO", 2.8, 6.1, 6.1, 6.6, 6.2), ("TrainC", 6.0, 6.6, 6.2, 6.4, 6.2), ("TrainK", 6.6, 10.9, 6.0, 6.0, 4.2), ("TrainO", 10.8, 11.9, 6.14, 4.4, 3.6), ("TrainS", 11.8, 13.4, 5.6, 3.2, .8)): a.loft(col, [(z0, o(hw, l0)), (z1, o(hw, l1))])
        [a.lathe("TrainLamp", [(.7, 0), (.6, .3), (0, .35)], 8, T(25.3, s*3.4, 4.4, ry=90)) for s in (-1, 1)]; a.r("NeonGold", (23.3, 0, 11.35), (.5, 3.6, .7))
    else: a.r("Rubber", (26.4, 0, 6.6), (1.2, 5.6, 8.4))
    a.finish()
def track():
    a = Lite("RailSpan"); L = 50
    for s in (-1, 1): a.r("Beam", (0, s*7.2, -3.4), (L, .8, 5), skip="lr"); a.r("BeamL", (0, s*7.2, -.8), (L, 2, .5), skip="lr"); a.r("BeamD", (0, s*7.2, -6), (L, 2, .5), skip="lr"); [a.r("BeamD", (-22.5 + k*5, s*7.7, -3.4), (.5, .5, 4.8), skip="tdb" if s > 0 else "tdb") for k in range(10)]; a.r("SteelD", (0, s*9, -.6), (L, 2.4, .3), skip="lr"); a.r("BeamL", (0, s*10, 2.6), (L, .3, .4), skip="lr"); [a.r("BeamD", (-22.5 + k*9, s*10, 1), (.35, .35, 3.4), skip="td") for k in range(6)]; a.r("Chrome", (0, s*2.6, -.2), (L, .4, .6), skip="lrd")
    a.r("SlateD", (0, 0, -1.3), (L, 14, .5), skip="lr"); [a.r("Plank", (-L/2 + 2.5 + k*5, 0, -.75), (1.8, 9.4, .6), skip="d") for k in range(10)]; a.finish()
    a = Lite("RailPier"); a.r("PierC", (0, 0, 2.2), (6, 6.4, 4.4), skip="d"); a.r("PierD", (0, 0, 4.7), (6.6, 7, .7)); [a.r("Haz", (0, 0, 1.5), (6.1, 6.5, 1.2), skip="td")]; a.r("Beam", (0, 0, 16.6), (3.2, 3.6, 24), skip="td"); a.r("BeamD", (0, 0, 16.6), (4.2, 1.2, 24), skip="td"); a.r("Beam", (0, 0, 28.8), (4, 17.6, 2.6)); [a.hexa("Beam", [(-1.2, 0, 19), (1.2, 0, 19), (1.2, 0, 21.4), (-1.2, 0, 21.4), (-1.2, s*7.6, 27.4), (1.2, s*7.6, 27.4), (1.2, s*5.4, 27.6), (-1.2, s*5.4, 27.6)]) for s in (-1, 1)]; a.lathe("Cherry", [(1.9, -2.1), (1.9, 2.1)], 12, T(0, 0, 14, rx=90)); [a.say("Cream", 0, 14, "7", 2.4, T(0, 0, 0, 0 if s < 0 else 180), 2.25) for s in (-1, 1)]; a.finish()
def portal():
    """Front face y=0, 34 deep. Opening 21 wide, 28.4 to 54. The sign sits on its own board, clear of every band."""
    a = Lite("RailPortal"); W, H, Q = 44, 80, 34; ow, z0, z1 = 21.5, 28.4, 55; M = T()
    [a.r("WallCream", (s*(W + ow)/4, Q/2, H/2), ((W - ow)/2, Q, H), skip="d") for s in (-1, 1)]; a.r("WallCreamD", (0, Q/2, z0/2), (ow, Q, z0), skip="dlr"); a.r("WallCream", (0, Q/2, (z1 + H)/2), (ow, Q, H - z1), skip="lr"); a.r("SigK", (0, Q - .4, (z0 + z1)/2), (ow, .6, z1 - z0))
    for s in (-1, 1): a.w("Trim", s*(ow/2 + 1.1), (z0 + z1)/2 + .5, 2.2, z1 - z0 + 1, 1.6, M); a.w("Trim", s*19.6, H/2 + 2, 4.4, H + 4, 1.4, M); a.w2("CityGlow", s*19.6, 44, 1, 40, M, 1.55)
    a.w("Trim", 0, z1 + 1.1, ow + 4.4, 2.2, 1.6, M); a.w("Copper", 0, 25, W - 9, 2.4, 1.2, M); a.w("SlateD", 0, 66.4, 31, 8, 1.8, M); a.w("Gold", 0, 70.9, 32, 1, 2.2, M); a.w("Gold", 0, 61.9, 32, 1, 2.2, M); a.say("NeonGold", 0, 66.4, "SOUTH LINE", 4, M, 2.0, 27)
    a.r("Trim", (0, Q/2, H + .8), (W + 2.5, Q + 2.5, 1.8)); [(a.w("Trim", x, 10, 8, 17, .8, M), a.w2("PaneA", x, 10, 6.2, 15, M, .95)) for x in (-9.5, 0, 9.5)]; a.finish()
def sign():
    """Same glowing garage sign, no change needed."""
PROPS = []
def build():
    s0 = set(lite.STATS); old_props(); old_street(); tree("Tree", "Leafy", "LeafyL", "LeafyD"); tree("Cherry", "Blossom", "BlossomL", "BlossomD"); cars(); people(); plaza(); tcar("TrainCar", False); tcar("TrainCab", True); track(); portal()
    return [k for k in lite.STATS if k not in s0]
def preview():
    import base; from view import shot; it = {}
    def row(kinds, y, gap):
        for i, k in enumerate(kinds): it.update({n: (i*gap, y) for n in lite.STATS if n == k or n.startswith(k + "-")})
    row(["Sedan", "Taxi", "Hatch", "Suv", "Van", "PedA", "PedB", "PedC", "PedD", "PedE", "Stack", "Stall"], 0, 10); row(["Tree", "Cherry", "Lamp", "TrafficLight", "Hydrant", "Can", "NewsBox", "Mailbox", "Bench", "Planter", "Crate", "Barrier", "Cone"], 20, 10)
    base.place(it); shot("propA", (50, -60, 34), (56, 10, 3), 28, (1700, 900), 'TEXTURE')
    base.place({"RailPortal": (0, 60), "RailPier": (0, 30), "TrainCab": (60, 30), "TrainCar": (114, 30), "RailSpan": (70, -20), "Fountain": (150, -20), "Kiosk": (120, -20), "GarageHall": (-70, 60)}); shot("propB", (40, -130, 60), (50, 20, 28), 28, (1700, 1000), 'TEXTURE')
def everything():
    lite.KEYS = []; lite.palette_png(os.path.join(os.environ["TEMP"], "citypal.png")); lite.houses(); lite.towers(); build(); return lite.STATS
def export_all(folder):
    S = everything(); a = Kit("Origin-Mark"); a.r("Marker", (0, 0, 0), (1, 1, 1)); a.finish()
    big = [n for n in S if n.split("-")[0] in ("RailSpan", "RailPier", "RailPortal", "TrainCar", "TrainCab", "Fountain", "Kiosk", "GarageHall", "GarageSlat", "GarageSlatEnd") or "-" not in n]; small = [n for n in S if n not in big]
    import base; out = []
    for f, names in (("CityLite", big), ("StreetLite", small)): out.append((f, len(names), base.export(os.path.join(folder, f + ".glb"), names + ["Origin-Mark"])))
    return out
