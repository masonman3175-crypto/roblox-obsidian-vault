# Street blocks (west side and the rows that close the streets) and the far skyline.
from base import *
SIDES = {"f": lambda w, d: (T(0, -d/2), w), "r": lambda w, d: (T(w/2, 0, 0, 90), d), "b": lambda w, d: (T(0, d/2, 0, 180), w), "l": lambda w, d: (T(-w/2, 0, 0, -90), d)}
def shopline(a, M, L, H, wall, trim, accs, rnd, names, entry=None, n=None):
    """Street level: lit shop windows with goods, doors, signs and awnings. Opaque glass, so it stays cheap."""
    n = n or max(2, round(L/14)); s = L/n; g = H - 4.6
    a.w(trim, 0, H - .3, L + .8, .9, 1.1, M); a.w(trim, 0, .45, L + .4, .9, .4, M)
    for i in range(n + 1): x = max(-L/2 + .8, min(L/2 - .8, -L/2 + i*s)); a.w(trim, x, H/2, 1.6, H, .8, M); a.w(wall, x, H/2 + .4, .9, H - 3, .2, M, .8); a.w(trim, x, .9, 2.1, 1.8, 1.2, M)
    for i in range(n):
        x = -L/2 + (i + .5)*s; i_w = s - 2.2; acc, hi = accs[i % len(accs)]; nm = names[i % len(names)] if names else None
        if entry is not None and i == entry[0]:                          # building lobby: glazed doors under a canopy
            a.w("CityGlow", x, g/2 + .5, i_w, g - .6, .06, M)
            for k in range(5): a.w(trim, x - i_w/2 + k*i_w/4, g/2 + .5, .34, g, .34, M)
            a.w(trim, x, 8, i_w, .4, .4, M); a.w("Slate", x, .25, i_w + 1, .5, 2.4, M)
            for q in (-.6, .6): a.w("Chrome", x + q, 4.4, .16, 2.4, .5, M)
            a.w(acc, x, g + .6, s - 1, 1.1, 6, M, .4); a.w(hi, x, g + .6, s - .6, .3, 6.3, M, .3); a.w("ShopLight", x, g + .02, s - 3, .1, 4.6, M, .8, "bt")
            for q in (-1, 1): a.tube("Iron", [M @ Vector((x + q*(s/2 - 1.6), -6, g + 1.1)), M @ Vector((x + q*(s/2 - 1.6), -.2, g + 4))], .1, 5); a.r("PlankD", (x + q*(i_w/2 + .2), -2.2, 1.1), (1.8, 1.8, 2), M); a.blob("Leafy", tuple(M @ Vector((x + q*(i_w/2 + .2), -2.2, 3.1))), 1.35, 1, .2, i)
            letters(a, M, x, g + 2.7, entry[1], 1.9, hi, None, .4, 1.2, s*1.15); continue
        a.w(acc, x, 1.1, i_w, 1.8, .35, M); a.w(hi, x, 1.1, i_w - 1.4, .9, .08, M, .35); a.w("ShopLight", x, g/2 + 1.4, i_w, g - 1.8, .05, M)
        kind = rnd.randrange(3); u = x - i_w/2
        for k in range(int(i_w/1.5)):                                   # window display silhouettes
            q = u + .8 + k*1.5
            if kind == 0:
                for r in range(3): a.w(rnd.choice(["Tomato", "Lemon", "Teal", "Veg", "Grape", "Orange"]), q, 2.7 + r*1.7, 1.0, rnd.uniform(.6, 1.15), .05, M, .05); a.w("PlankD", q, 2.06 + r*1.7, 1.5, .14, .08, M, .05)
            elif kind == 1: h = rnd.uniform(1.6, 4.4); a.w(rnd.choice(["Slate", "PlankD", "IndigoD", "TealD"]), q, 2 + h/2, 1.05, h, .05, M, .05)
            elif k % 2 == 0: a.w("PlankD", q, 3.3, 2.2, .2, .08, M, .05); a.w("PlankD", q, 2.6, .2, 1.4, .08, M, .05); a.w("Iron", q, g - 1.7, .14, 2.6, .05, M, .05); a.w("NeonGold", q, g - 3.1, .9, .6, .08, M, .05)
        for k in range(3): a.w(acc, u + (k + 1)*i_w/4, g/2 + 1.3, .22, g - 1.6, .3, M)
        a.w(acc, x, g - 1.6, i_w, .22, .28, M); dx = x + i_w*rnd.choice([-.3, .3]); a.w(acc, dx, 4.3, 3.8, 8.4, .5, M); a.w("PaneB", dx, 5, 2.7, 6, .06, M, .5); a.w("Chrome", dx + 1.1, 4, .16, 1.8, .3, M, .55); a.w("Slate", dx, .2, 4.4, .4, 1.6, M)
        a.w(acc, x, g + 1.9, i_w + .6, 2.9, .7, M); a.w(hi, x, g + 3.45, i_w + .9, .24, .95, M)
        if nm: letters(a, M, x, g + 1.9, nm, 2.0, hi, None, .3, .7, i_w*1.0)
        if rnd.random() < .75: awning(a, M, x, i_w, g + .4, 3.8, 1.8, acc, hi, 1.8, .9)
        elif rnd.random() < .8: [gooseneck(a, M, x + q*i_w*.3, g + 3.6) for q in (-1, 1)]
def f_brick(a, M, L, z0, z1, c, trim, frame, rnd, head="flat", fh=11, bw=10, lofty=False, street=True):
    n = max(2, round(L/bw)); s = L/n; F = max(1, int((z1 - z0 - 3)/fh)); fh = (z1 - z0 - 2.5)/F; bricks(a, M, -L/2, L/2, z0 + 1, z1 - 2, [c + "D", c + "L"], rnd, int(L*(z1 - z0)/95))
    for f in range(F):
        z = z0 + f*fh
        for i in range(n):
            x = -L/2 + (i + .5)*s
            if lofty:
                w, h = s*.74, fh*.7; zz = z + 1.6; a.w(trim, x, zz - .25, w + 1, .5, .8, M); a.w(trim, x, zz + h + .3, w + 1, .7, .5, M); a.poly(pane(rnd), [(x - w/2, -.1, zz), (x + w/2, -.1, zz), (x + w/2, -.1, zz + h), (x - w/2, -.1, zz + h)], M)
                for k in range(5): a.w(frame, x - w/2 + k*w/4, zz + h/2, .2, h, .2, M)
                for k in range(4): a.w(frame, x, zz + k*h/3, w, .2, .18, M)
                if rnd.random() < .3: k = rnd.randrange(4); a.w(rnd.choice(["PaneC", "CityGlow", "Blind"]), x - w/2 + (k + .5)*w/4, zz + h/2, w/4 - .2, h/3, .05, M, .1)
            else: window(a, M, x, z + 2, min(4.8, s*.55), fh*.55, trim, frame, rnd, head, .4 if street else .2)
        if f and f % 2 == 0: a.w(trim, 0, z + .4, L, .5, .35, M)
        if lofty:
            for i in range(n + 1): a.w(c + "L", max(-L/2 + .7, min(L/2 - .7, -L/2 + i*s)), z + fh/2, 1.4, fh, .5, M)
    quoins(a, M, L, z0, z1 - 1, trim); cornice(a, M, L, z1 - 2.2, trim, frame, 1.15, 2.6)
def f_deco(a, M, L, z0, z1, wall, trim, met, rnd, fh=10, bw=7, crown=True):
    n = max(3, round(L/bw)); s = L/n; F = max(1, round((z1 - z0 - 5)/fh)); fh = (z1 - z0 - 5)/F; w = s - 2.2
    for i in range(n):
        x = -L/2 + (i + .5)*s
        for f in range(F):
            z = z0 + f*fh; a.w(met, x, z + 1.3, w, 2.6, .12, M)
            for k in range(3): a.w(trim, x + (k - 1)*w*.3, z + 1.3, w*.14, 2.0 - abs(k - 1)*.7, .16, M, .12)
            for k in range(2): a.poly(pane(rnd, .3), [(x + p, -.06, q) for p, q in ((-w/2 + k*w/2 + .08, z + 2.6), (k*w/2 - .08, z + 2.6), (k*w/2 - .08, z + fh), (-w/2 + k*w/2 + .08, z + fh))], M)
            a.w("Iron", x, z + 2.6 + (fh - 2.6)*.6, w, .18, .14, M, .05)
        a.w("Iron", x, (z0 + z1 - 5)/2, .22, z1 - z0 - 5, .2, M)
    for i in range(n + 1):
        x = max(-L/2 + 1.1, min(L/2 - 1.1, -L/2 + i*s)); up = 2.4 if i % 2 == 0 else 0; a.w(wall, x, (z0 + z1 + up)/2, 2.2, z1 - z0 + up, .95, M); a.w(trim, x, (z0 + z1 + up)/2 - 1, 1.0, z1 - z0 - 3 + up, .4, M, .95)
        a.w(met, x, z1 - 3 + up, .9, 2.6, .2, M, 1.35); a.w(trim, x, z1 + up + .3, 2.9, .7, 1.9, M)
    a.w(trim, 0, z1 - 4.6, L + .3, .7, 1.2, M); a.w(met, 0, z1 - 2.5, L, 3, .3, M); a.w(trim, 0, z1 - .5, L + .6, 1, 1.4, M)
    if crown:
        for i in range(n):
            x = -L/2 + (i + .5)*s
            for k in range(3): a.w(trim, x, z1 - 3.6 + k*.75, w*(1 - k*.3), .42, .2, M, .3)
def f_glass(a, M, L, z0, z1, g, fin, rnd, fh=11, bw=7, balc=False):
    n = max(3, round(L/bw)); s = L/n; F = max(1, round((z1 - z0)/fh)); fh = (z1 - z0)/F
    for f in range(F):
        z = z0 + f*fh; mech = f == F//2 and F > 9; a.w(fin, 0, z + .5, L + .5, 1.0, .5, M); a.w(fin, 0, z + 2.6, L, .22, .28, M)
        for i in range(n):
            x = -L/2 + (i + .5)*s; q = [(x - s/2, z + 1), (x + s/2, z + 1), (x + s/2, z + fh), (x - s/2, z + fh)]
            if mech: [a.w("SteelD", x, z + 1.6 + k*1.2, s - .4, .5, .4, M) for k in range(int(fh - 1.4))]; continue
            r = rnd.random(); a.poly("CityGlow" if r < .13 else g + ("N" if r < .5 else "M" if r < .85 else "L") if g != "GlassT" and g != "GlassV" and g != "GlassG" else ("CityGlow" if r < .13 else g + ("" if r < .5 else "M" if r < .85 else "L")), [(p, -.1, k) for p, k in q], M)
            if r > .9: a.w("Blind", x, z + fh - 2, s - .5, 3.6, .05, M, .1)
    for i in range(n + 1): x = max(-L/2 + .3, min(L/2 - .3, -L/2 + i*s)); a.w(fin, x, (z0 + z1)/2 + 1, .55 if i % 3 else 1.1, z1 - z0 + 2, 1.0 if i % 3 else 1.7, M)
def f_balcony(a, M, L, z0, z1, wall, trim, rnd, fh=10.5, bw=15, accent="Teal"):
    n = max(2, round(L/bw)); s = L/n; F = max(1, round((z1 - z0 - 1)/fh)); fh = (z1 - z0 - 1)/F
    for f in range(F):
        z = z0 + f*fh
        for i in range(n):
            x = -L/2 + (i + .5)*s
            if (i + f) % 2 == 0 or n < 3:
                w = s - 2; a.w(trim, x, z + .3, w + .6, .6, 4.6, M); a.w("PaneA", x, z + 4.5, w - 1.4, 7, .06, M); a.w("CityGlow" if rnd.random() < .3 else "PaneB", x - w*.2, z + 4.5, w*.32, 6.6, .05, M, .06)
                for k in range(4): a.w("Iron", x - (w - 1.4)/2 + k*(w - 1.4)/3, z + 4.5, .22, 7, .22, M)
                a.w(trim, x, z + 8.3, w - .8, .5, .5, M)
                if f % 3 == 1: a.w(accent, x, z + 1.9, w, 2.4, .18, M, 4.3, ""); 
                else: [a.w("IronL", x - w/2 + .15 + k*(w - .3)/10, z + 1.8, .12, 2.5, .12, M, 4.35, "") for k in range(11)]
                a.w("Iron", x, z + 3.2, w + .2, .2, .3, M, 4.25, "")
                for q in (-1, 1): a.r("Iron" if f % 3 != 1 else accent, (x + q*w/2, -2.2, z + 2.2), (.16, 4.3, .2) if f % 3 != 1 else (.18, 4.3, 2.4), M)
                r = rnd.random()
                if r < .4: planter_box(a, M @ T(0, -2.4, 0), x + rnd.uniform(-2, 2), z + .3, 3.4, rnd)
                elif r < .65: a.r(accent, (x + 2, -2.2, z + 1.5), (1.5, 1.5, .2), M); a.r(accent, (x + 2.7, -2.2, z + 2.3), (.2, 1.5, 1.5), M); a.r("Iron", (x + 2, -2.2, z + 1), (1.2, 1.2, .8), M)
                elif r < .8: a.r("PlankL", (x - 1.5, -4.0, z + 2.6), (2.4, .12, 1.8), M); a.r(rnd.choice(["Blush", "Aqua", "Lemon"]), (x + 1, -4.0, z + 2.5), (1.6, .12, 2), M)
            else:
                for q in (-1, 1): window(a, M, x + q*s*.24, z + 2, min(4.2, s*.32), fh*.52, trim, "Iron", rnd, "flat", .3)
        a.w(trim, 0, z + .15, L + .2, .35, .3, M)
    cornice(a, M, L, z1 - 2, trim, wall, .9, 4)
def f_grid(a, M, L, z0, z1, wall, trim, rnd, fh=11, bw=9, accent="Peach"):
    n = max(2, round(L/bw)); s = L/n; F = max(1, round((z1 - z0)/fh)); fh = (z1 - z0)/F
    for f in range(F):
        z = z0 + f*fh
        for i in range(n):
            x = -L/2 + (i + .5)*s; w, h = s - 2, fh - 2.2; c = z + fh/2 + .2; a.poly(pane(rnd, .24), [(p, -.1, q) for p, q in ((x - w/2, c - h/2), (x + w/2, c - h/2), (x + w/2, c + h/2), (x - w/2, c + h/2))], M)
            for q in (-1, 1): e = x + q*w/2; a.hexa(trim, [(e - .5*(q > 0) - (.5 if q > 0 else 0)*0, -.05, c - h/2), (e + .5*(q < 0), -.05, c - h/2), (e + .2, 0, c - h/2), (e - .2, 0, c - h/2), (e - .5*(q > 0), -.05, c + h/2), (e + .5*(q < 0), -.05, c + h/2), (e + .2, 0, c + h/2), (e - .2, 0, c + h/2)], M, "bdt")
            a.w("Iron", x, c, .24, h, .3, M); a.w("Iron", x, c + h*.2, w, .2, .3, M)
            if (i*7 + f*3) % 5 == 0: a.w(accent, x + w/4, c - h*.18, w/2 - .3, h*.62, .16, M, .05)
        a.w(wall, 0, z + .35, L + 2, 1.9, 2.0, M); a.w(trim, 0, z + 1.35, L + 2.1, .22, 2.15, M)
    for i in range(n + 1): a.w(wall, max(-L/2 + .5, min(L/2 - .5, -L/2 + i*s)), (z0 + z1)/2, 1.5, z1 - z0, 1.8, M)
    a.w(wall, 0, z1 + .4, L + 3, 2.4, 2.4, M); a.w(trim, 0, z1 + 1.8, L + 3.6, .5, 2.8, M)
def block(name, w, d, h, wall, face, ground, seed, roof={}, HG=15, tiers=None):
    """ground = {side: dict(names=, entry=, accs=)}; missing sides get a plain plinth."""
    a = Kit(name); rnd = random.Random(seed); tiers = tiers or [(w, d, h)]; z = HG; a.r(wall, (0, 0, HG/2), (w, d, HG), skip="d"); trim = ground.get("trim", "Trim")
    for k in "frbl":
        M, L = SIDES[k](w, d); g = ground.get(k)
        if g: shopline(a, M, L, HG, wall, trim, g.get("accs", ground["accs"]), rnd, g.get("names"), g.get("entry"), g.get("n"))
        else:
            a.w(trim, 0, HG - .3, L + .8, .9, 1.1, M); a.w(trim, 0, 1, L + .5, 2, .6, M); n = max(2, round(L/12))
            for i in range(n): x = -L/2 + (i + .5)*L/n; a.w("Iron" if i % 3 else "Slate", x, 5.6 if i % 3 else 5, 6, 6 if i % 3 else 8.4, .3, M); [a.w("IronL", x, 3.4 + j*.95, 5.4, .2, .12, M, .3) for j in range(5 if i % 3 else 7)]
    for i, (tw, td, tz) in enumerate(tiers):
        a.r(wall, (0, 0, (z + tz)/2), (tw, td, tz - z), skip="d")
        for k in "frbl": M, L = SIDES[k](tw, td); face(a, M, L, z, tz, rnd, i == len(tiers) - 1)
        if i < len(tiers) - 1:
            a.r("Tar", (0, 0, tz + .2), (tw - .6, td - .6, .3), skip="d")
            for q in range(6): x = rnd.uniform(-tw*.45, tw*.45); a.blob("Leafy", (x, -td/2 + 1.9, tz + 1.2), 1.3, 1, .2, q)
        z = tz
    tw, td, tz = tiers[-1]; rooftop(a, tw, td, tz, rnd, roof.get("tank", False), roof.get("stair", True), roof.get("wall", "TarL"), roof.get("units", 3), trim)
    if roof.get("extra"): roof["extra"](a, tz, tw, td)
    a.finish()
A1 = [("Teal", "Cream"), ("Cherry", "Cream"), ("Indigo", "Gold"), ("Green", "Cream")]; A2 = [("Indigo", "Aqua"), ("Peach", "Cream"), ("Slate", "Gold")]; A3 = [("Cherry", "Gold"), ("Green", "Cream"), ("Slate", "Peach")]
def roofsign(txt, col, frame="Iron", side=0, sz=6):
    def f(a, z, w, d):
        M = T(rz=side) @ T(0, -(d if side in (0, 180) else w)/2 + 3, z); a.text(col, txt, sz, .6, M @ T(0, 0, 4.4 + sz/2), spacing=1.1); L = len(txt)*sz*.76
        for i in range(6): x = -L/2 + i*L/5; a.r(frame, (x, .8, 3.8 + sz/2), (.3, .3, sz + 7), M); a.tube(frame, [M @ Vector((x, 5, 0)), M @ Vector((x, .8, 4 + sz))], .16, 4)
        for q in (4, 4 + sz): a.r(frame, (0, .8, q), (L, .24, .3), M)
    return f
def crownfins(col, glow, h=16):
    def f(a, z, w, d):
        for k in "frbl":
            M, L = SIDES[k](w, d); n = max(6, round(L/4))
            for i in range(n + 1): x = -L/2 + i*L/n; q = h*(1 - .55*abs(x)/(L/2)); a.r(col, (x, .8, z + q/2), (.6, 1.4, q), M)
            a.w(glow, 0, z + 1.6, L - 2, .5, .3, M, -1.2, ""); a.r(col, (0, .8, z + h*.42), (L, .7, .6), M)
    return f
def spire(col, glow, h):
    def f(a, z, w, d):
        s = min(w, d)
        for k, (q, t) in enumerate(((.62, .22), (.44, .2), (.28, .18), (.14, .14))): 
            a.r(col, (0, 0, z + h*t/2), (s*q, s*q, h*t)); a.r(glow, (0, 0, z + h*t*.5), (s*q + .3, s*q*.4, h*t*.6)); a.r(glow, (0, 0, z + h*t*.5), (s*q*.4, s*q + .3, h*t*.6)); z += h*t
        a.tube("Steel", [(0, 0, z), (0, 0, z + h*.3)], [1.1, .2], 6); a.blob("Beacon", (0, 0, z + h*.3), .9, 1, 0)
    return f
def west():
    G = lambda g, fin, **k: (lambda a, M, L, z0, z1, r, top: f_glass(a, M, L, z0, z1, g, fin, r, **k))
    B = lambda c, t, f, **k: (lambda a, M, L, z0, z1, r, top: f_brick(a, M, L, z0, z1, c, t, f, r, **k))
    block("BlockMeridian", 64, 62, 112, "SlateD", G("Glass", "Steel"), {"trim": "ConcL", "accs": A1, "f": {"names": ["NOODLES", "BOOKS", "FLOWERS", "PIZZA"], "n": 4}, "l": {"names": ["BANK", "", "TEA", "GYM"], "entry": (1, "THE MERIDIAN"), "n": 4}, "r": {"names": ["OPTICS", "TAILOR", "TOYS"]}}, 1, {"extra": crownfins("Steel", "NeonTeal", 15)})
    block("BlockParkside", 64, 65, 77, "Stucco", lambda a, M, L, z0, z1, r, t: f_balcony(a, M, L, z0, z1, "StuccoD", "Trim", r), {"trim": "Trim", "accs": A2, "f": {"names": ["DINER", "ARCADE", "SHOES", "GELATO"], "n": 4}, "r": {"names": ["PARKING", "", "BIKES"], "entry": (1, "PARKSIDE"), "n": 3}, "l": {"names": ["LOCKSMITH", "HATS"]}}, 2, {"extra": roofsign("PARKSIDE", "NeonPink", side=0, sz=6)})
    block("BlockRowan", 48, 72, 58, "Rose", B("Rose", "Trim", "Slate", head="key"), {"trim": "Trim", "accs": A3, "f": {"names": ["BAKERY", "HARDWARE", "FRAMES"], "n": 3}, "r": {"names": ["GUITARS", "PETS"]}, "l": {"names": ["PHARMACY", "GIFTS"]}}, 3, {"tank": True, "wall": "Rose"})
    block("BlockForge", 54, 71, 59, "BrickClay", B("BrickClay", "Stucco", "Iron", lofty=True, bw=13, fh=14), {"trim": "Stucco", "accs": A3, "f": {"names": ["FORGE", "COFFEE", "TILES"], "n": 3, "entry": (1, "FORGE LOFTS")}, "r": {"names": ["PRINTS", "RUGS"]}, "l": {"names": ["DELI", "WINE", "ART"]}}, 4, {"tank": True, "wall": "BrickClay", "extra": roofsign("FORGE", "NeonGold", side=0, sz=6)})
    block("BlockRegent", 88, 64, 158, "WallCream", lambda a, M, L, z0, z1, r, t: f_deco(a, M, L, z0, z1, "WallCream", "Trim", "Copper", r), {"trim": "Trim", "accs": A1, "f": {"names": ["CINEMA", "", "JEWELS"], "entry": (2, "THE REGENT"), "n": 5}, "l": {"names": ["RADIO", "MAPS", "CAMERA"]}, "r": {"names": ["LAMPS", "GAMES"]}}, 5, {"extra": spire("WallCream", "CityGlow", 44)}, tiers=[(88, 64, 88), (72, 52, 128), (54, 42, 158)])
    block("BlockHalcyon", 36, 70, 97, "ConcL", lambda a, M, L, z0, z1, r, t: f_grid(a, M, L, z0, z1, "ConcL", "Conc", r, accent="Peach"), {"trim": "ConcL", "accs": A2, "f": {"names": ["TRAVEL", "SUSHI"], "n": 2}, "r": {"names": ["HALCYON", "", "CLINIC"], "entry": (1, "HALCYON")}, "l": {"names": ["STUDIO", "YOGA"]}}, 6)
    block("BlockSage", 39, 48, 72, "Sage", B("Sage", "Trim", "GreenD", head="arch"), {"trim": "Trim", "accs": A1, "f": {"names": ["VIDEO", "PLANTS"], "n": 2}, "l": {"names": ["SWEETS", "SAGE", "MUSIC"], "entry": (1, "SAGE COURT"), "n": 3}, "r": {"names": ["COMICS", "KEYS"]}}, 7, {"wall": "Sage", "tank": True})
    block("BlockLagoon", 93, 80, 182, "TealD", G("GlassT", "ConcL", bw=9, fh=12), {"trim": "ConcL", "accs": A2, "f": {"names": ["MARKET HALL", "", "BURGERS"], "entry": (2, "LAGOON ONE"), "n": 5}, "r": {"names": ["RAMEN", "CARDS", "SALON"]}, "l": {"names": ["TACOS", "SUITS"]}}, 8, {"extra": crownfins("ConcL", "NeonTeal", 20)}, tiers=[(93, 80, 122), (74, 64, 182)])
def rows():
    B = lambda c, t, f, **k: (lambda a, M, L, z0, z1, r, top: f_brick(a, M, L, z0, z1, c, t, f, r, bw=11, **k))
    block("RowBrick", 54, 54, 70, "BrickRed", B("BrickRed", "Trim", "Slate", head="key"), {"trim": "Trim", "accs": A3, "f": {"names": ["GROCER", "BARBER", "CLOCKS"]}}, 21, {"tank": True, "wall": "BrickRed"})
    block("RowDeco", 54, 54, 122, "WallCream", lambda a, M, L, z0, z1, r, t: f_deco(a, M, L, z0, z1, "WallCream", "Trim", "BrickClay", r, bw=9), {"trim": "Trim", "accs": A1, "f": {"names": ["LOUNGE", "", "FABRIC"], "entry": (1, "PALOMA"), "n": 3}}, 22, {"extra": spire("WallCream", "CityGlow", 26)}, tiers=[(54, 54, 84), (42, 42, 122)])
    block("RowLoft", 54, 54, 60, "BrickClay", B("BrickClay", "Stucco", "Iron", lofty=True, fh=14), {"trim": "Stucco", "accs": A2, "f": {"names": ["MOTORS", "SURF", "NOODLES"]}}, 23, {"tank": True, "wall": "BrickClay"})
    block("RowGrid", 54, 54, 98, "ConcL", lambda a, M, L, z0, z1, r, t: f_grid(a, M, L, z0, z1, "ConcL", "Conc", r, accent="Teal", bw=10), {"trim": "ConcL", "accs": A2, "f": {"names": ["OFFICE", "", "CAFE"], "entry": (1, "CIVIC"), "n": 3}}, 24)
    block("RowGlass", 54, 54, 138, "IndigoD", lambda a, M, L, z0, z1, r, t: f_glass(a, M, L, z0, z1, "GlassV", "Steel", r, bw=9, fh=12), {"trim": "ConcL", "accs": A1, "f": {"names": ["BANK", "", "PHONES"], "entry": (1, "VIOLET"), "n": 3}}, 25, {"extra": crownfins("Steel", "NeonPink", 14)})
    block("RowStucco", 54, 54, 84, "RoseL", lambda a, M, L, z0, z1, r, t: f_balcony(a, M, L, z0, z1, "Rose", "Trim", r, accent="Cherry"), {"trim": "Trim", "accs": A3, "f": {"names": ["PASTA", "RECORDS", "SODA"]}}, 26, {"wall": "RoseL"})

# ---------------------------------------------------------------- far skyline: big silhouettes, light geometry
def strips(a, M, L, z0, z1, g, rib, rnd, fh=15, bw=9, vert=True, lit=.2):
    F = max(1, round((z1 - z0)/fh)); fh = (z1 - z0)/F; n = max(2, round(L/bw)); s = L/n; G = [g, g + "M", g + "L"] if g != "Glass" else ["GlassN", "GlassM", "GlassL"]
    for f in range(F):
        z = z0 + f*fh; i = 0
        while i < n:                                                    # merge neighbours so big walls stay light
            k = min(n - i, rnd.randint(1, 3)); c = "CityGlow" if rnd.random() < lit else rnd.choices(G, (5, 3, 1))[0]; u, v = -L/2 + i*s, -L/2 + (i + k)*s; a.poly(c, [(u + .4, -.9, z + 2.6), (v - .4, -.9, z + 2.6), (v - .4, -.9, z + fh - .6), (u + .4, -.9, z + fh - .6)], M); i += k
        if not vert: a.w(rib, 0, z + .9, L + 3, 2.4, 2.2, M, 0, "b")
    if vert:
        for i in range(n + 1): a.w(rib, max(-L/2 + .7, min(L/2 - .7, -L/2 + i*s)), (z0 + z1)/2, 1.6, z1 - z0, 2.6, M, 0, "bd")
def stack(a, tiers, g, wall, rib, rnd, **k):
    z = -40
    for w, d, h in tiers:
        a.r(wall, (0, 0, (z + h)/2), (w, d, h - z), skip="d"); a.r(rib, (0, 0, h + .8), (w + 2.5, d + 2.5, 2.2))
        for q in "frbl": M, L = SIDES[q](w, d); strips(a, M, L, max(z, 0), h, g, rib, rnd, **k)
        z = h
def skyline():
    R = random.Random
    a = Kit("SkyEmpire"); r = R(1); stack(a, [(104, 96, 170), (84, 78, 280), (62, 58, 372), (40, 38, 420)], "GlassG", "FarA", "FarC", r); spire("FarC", "CityGlow", 110)(a, 420, 38, 38); a.finish()
    a = Kit("SkyWedge"); r = R(2); stack(a, [(86, 78, 330)], "Glass", "FarBD", "FarB", r, vert=False)
    a.hexa("FarB", [(-43, -39, 332), (43, -39, 332), (43, 39, 332), (-43, 39, 332), (-43, 30, 408), (43, 30, 408), (43, 39, 414), (-43, 39, 414)], None, "d"); a.poly("GlassM", [(-39, -37.4, 337), (39, -37.4, 337), (39, 27.4, 403), (-39, 27.4, 403)], T(0, -.9, .4))
    for i in range(6): t = i/5; a.r("FarC", (0, -37 + 65*t, 337 + 66*t), (80, 1.4, 1.8)); 
    a.finish()
    a = Kit("SkyRound"); r = R(3); H = 390; n = 24; a.lathe("FarBD", [(40, -40), (40, H)], n, None)
    for f in range(26):
        z = f*15; a.lathe("FarC", [(42.4, z), (42.4, z + 2.2)], n, None)
        for i in range(n):
            q = 360*(i + .5)/n; h = 40*math.cos(math.pi/n) + 1.0; w = 40*math.tan(math.pi/n) - .4; a.poly("CityGlow" if r.random() < .17 else r.choice(["GlassT", "GlassT", "GlassTM", "GlassTL"]), [(-w, -h, z + 2.6), (w, -h, z + 2.6), (w, -h, z + 14.4), (-w, -h, z + 14.4)], T(rz=q))
    for i in range(12): a.r("FarC", (0, -42, H/2 + 12), (1.6, 3, H + 26), T(rz=i*30))
    for k, (q, z) in enumerate(((34, 12), (27, 24), (19, 35), (10, 45))): a.lathe("FarB" if k % 2 else "FarC", [(q, H + z - 13), (q, H + z)], n, None); a.lathe("CityGlow", [(q + .4, H + z - 3), (q + .4, H + z - 1.6)], n, None)
    a.finish()
    a = Kit("SkyTwist"); r = R(4); H = 440; F = 40; s = 37
    a.r("FarD", (0, 0, -20), (76, 76, 40))
    for f in range(F):
        z = f*11; k = 1 - .28*(f/F); M = T(rz=f*2.6, z=z); q = s*k; a.r("FarC", (0, 0, 1), (2*q + 3, 2*q + 3, 1.8), M); a.r("FarDD", (0, 0, 6), (2*q - 1, 2*q - 1, 9), M, "td")
        for side in range(4):
            N = M @ T(rz=90*side)
            for i in range(4): a.poly("CityGlow" if r.random() < .16 else r.choice(["GlassV", "GlassV", "GlassVM", "GlassVL"]), [((-1 + i*.5)*q + .6, -q - .7, 2), ((-.5 + i*.5)*q - .6, -q - .7, 2), ((-.5 + i*.5)*q - .6, -q - .7, 10.6), ((-1 + i*.5)*q + .6, -q - .7, 10.6)], N)
    a.r("FarC", (0, 0, 4), (44, 44, 8), T(rz=F*2.6, z=H)); a.finish()
    a = Kit("SkyTwin"); r = R(5)
    for x, h in ((-40, 350), (40, 312)):
        a.M = T(x, 0, 0); stack(a, [(52, 60, h - 40), (42, 48, h)], "Glass", "FarD", "FarC", r); a.r("FarC", (0, 0, h + 6), (26, 30, 12)); a.r("NeonTeal", (0, -30.8, h*.5), (1.4, .8, h*.86)); a.r("NeonTeal", (0, 30.8, h*.5), (1.4, .8, h*.86))
    a.M = T(); a.r("FarC", (0, 0, 214), (32, 34, 26)); [a.r("CityGlow", (0, 0, z), (31.6, 34.6, 5)) for z in (208, 219)]; a.finish()
    a = Kit("SkyCrown"); r = R(6); stack(a, [(88, 88, 200), (68, 68, 330)], "GlassG", "FarC", "FarA", r); z = 330
    for k in range(5):                                                  # stacked sunburst arches
        q = 33 - k*6; t = 26 - k*2
        for side in range(4):
            M = T(rz=90*side); a.upright("FarB" if k % 2 == 0 else "Steel", [(-q, z)] + [(q*math.cos(math.radians(g_)), z + 6 + t*math.sin(math.radians(g_))) for g_ in range(180, -1, -20)] + [(q, z)], -q - .6, q*.2, 0, 1, M)
            for g_ in range(30, 151, 24): c, s_ = math.cos(math.radians(g_)), math.sin(math.radians(g_)); a.poly("CityGlow", [(q*.55*c - 1.4*s_, -q - 1.7, z + 6 + t*.55*s_ + 1.4*c), (q*.55*c + 1.4*s_, -q - 1.7, z + 6 + t*.55*s_ - 1.4*c), (q*.86*c, -q - 1.7, z + 6 + t*.86*s_)][::-1], M)
        z += 17
    a.tube("Steel", [(0, 0, z), (0, 0, z + 100)], [4, .4], 8); a.blob("Beacon", (0, 0, z + 100), 1.8, 1, 0); a.finish()
    a = Kit("SkyNeedle"); a.lathe("FarC", [(20, -40), (15, 40), (9, 190), (8, 330), (14, 344)], 16, None)
    for i in range(3): a.tube("FarB", [(30*math.cos(i*2.094), 30*math.sin(i*2.094), -40), (15*math.cos(i*2.094), 15*math.sin(i*2.094), 130), (9*math.cos(i*2.094), 9*math.sin(i*2.094), 330)], [5, 3.4, 2.4], 8)
    a.lathe("FarB", [(14, 344), (34, 356), (36, 362), (36, 374), (24, 384), (12, 392), (7, 396), (7, 412), (0, 416)], 28, None); a.lathe("CityGlow", [(35.2, 361.5), (36.7, 363), (36.7, 371), (35.4, 372.5)], 28, None); a.lathe("Cherry", [(30, 351), (35, 356.5), (35, 358.5)], 28, None); a.tube("Steel", [(0, 0, 412), (0, 0, 500)], [2.4, .4], 6); a.blob("Beacon", (0, 0, 500), 2, 1, 0); a.finish()
    for n, w, d, h, g, wall, rib, v, sd in (("SkyFillA", 78, 70, 196, "Glass", "FarBD", "FarB", False, 11), ("SkyFillB", 66, 66, 238, "GlassG", "FarAD", "FarA", True, 12), ("SkyFillC", 90, 62, 152, "GlassT", "FarCD", "FarC", False, 13), ("SkyFillD", 62, 74, 268, "GlassV", "FarDD", "FarD", True, 14)):
        a = Kit(n); r = R(sd); stack(a, [(w, d, h*.8), (w*.74, d*.74, h)], g, wall, rib, r, vert=v, lit=.18); a.r(wall, (0, 0, h + 6), (w*.4, d*.4, 10)); a.r("Tar", (0, 0, h + 11.4), (w*.42, d*.42, 1)); a.finish()
WEST = ["BlockMeridian", "BlockParkside", "BlockRowan", "BlockForge", "BlockRegent", "BlockHalcyon", "BlockSage", "BlockLagoon"]
ROWS = ["RowBrick", "RowDeco", "RowLoft", "RowGrid", "RowGlass", "RowStucco"]
SKY = ["SkyEmpire", "SkyWedge", "SkyRound", "SkyTwist", "SkyTwin", "SkyCrown", "SkyNeedle", "SkyFillA", "SkyFillB", "SkyFillC", "SkyFillD"]
def build(): west(); rows(); skyline()
