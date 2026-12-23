# Low-poly city kit: every asset is ONE palette-textured mesh plus at most a few neon meshes.
# Colour comes from UVs that all sit on the middle of a palette swatch, so no bleeding and no extra parts.
# Same axes as base.py: faces -Y (Roblox +Z), z=0 ground, origin at the footprint middle.
from base import *
GRID = 16; CELL = 32
NEON = {"ShopLight": "CityGlow", "WarmLight": "CityGlow", "WindowGlow": "CityGlow", "TrainLamp": "TrainLamp"}
KEYS = [k for k, v in PAL.items() if v[1] != "Neon"][:0]
def keys():
    global KEYS
    if not KEYS: KEYS = sorted(k for k, v in PAL.items() if v[1] != "Neon"); assert len(KEYS) <= GRID*GRID, len(KEYS)
    return KEYS
def uv(col): i = keys().index(col); return ((i % GRID + .5)/GRID, 1 - (i//GRID + .5)/GRID)
def palette_png(path):
    n = GRID*CELL; im = bpy.data.images.get("CityPalette") or bpy.data.images.new("CityPalette", n, n); px = [1.0]*(n*n*4)
    for i, k in enumerate(keys()):
        r, g, b = (int(PAL[k][0][j:j+2], 16)/255 for j in (0, 2, 4)); cx, cy = i % GRID, GRID - 1 - i//GRID
        for y in range(cy*CELL, cy*CELL + CELL):
            for x in range(cx*CELL, cx*CELL + CELL): q = (y*n + x)*4; px[q:q+3] = (r, g, b)
    im.pixels = px; im.filepath_raw = path; im.file_format = 'PNG'; im.save(); return im
def pal_mat():
    m = bpy.data.materials.get("CityPalette")
    if m: return m
    m = bpy.data.materials.new("CityPalette"); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images["CityPalette"]; m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"]); m.node_tree.nodes.active = t; return m
STATS = {}
class Lite(Kit):
    tint = ()                       # colours that stay their own part so the game can recolour them
    def w2(self, col, x, z, sx, sz, M, y): self.poly(col, [(x - sx/2, -y, z - sz/2), (x + sx/2, -y, z - sz/2), (x + sx/2, -y, z + sz/2), (x - sx/2, -y, z + sz/2)], M)
    def say(self, col, x, z, txt, size, M, y, maxw=None):
        if maxw: size = min(size, maxw/(max(len(l) for l in txt.split("\n"))*.62))
        c = bpy.data.curves.new("t", 'FONT'); c.body = txt; c.size = size; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.resolution_u = 1; c.fill_mode = 'FRONT'
        try: c.font = bpy.data.fonts.load(FONT, check_existing=True)
        except Exception: pass
        o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        m = M @ T(x, -y, z, 0, 90)
        for p in me.polygons: self.poly(col, [m @ me.vertices[i].co for i in p.vertices])
        bpy.data.objects.remove(o); bpy.data.curves.remove(c); bpy.data.meshes.remove(me)
    # code written for the detailed Kit comes out simple here: no bevels, few sides, flat text
    def box(self, col, c, s, b=0, seg=1, M=None, taper=1): super().box(col, c, s, 0, 1, M, taper)
    def prism(self, col, pts, z0, z1, b=0, seg=1, M=None, angle=30): super().prism(col, pts, z0, z1, 0, 1, M, angle)
    def lathe(self, col, prof, n=8, M=None):
        big = max(p[0] for p in prof); super().lathe(col, prof, min(n, 6 if big < .5 else 8 if big < 1.6 else 12 if big < 6 else 18), M)
    def tube(self, col, pts, radii, n=6, M=None, closed=False, flat=1.0): super().tube(col, pts, radii, min(n, 4 if (max(radii) if hasattr(radii, "__len__") else radii) < .3 else 6 if self.name != "ShopDonut" else 7), M, closed, flat)
    def blob(self, col, c, r, sub=1, rough=.1, seed=0, sq=(1, 1, 1), M=None): super().blob(col, c, r, 2 if r > 1.7 else 1, rough, seed, sq, M)
    def text(self, col, body, size, depth=.12, M=None, shear=0, spacing=1.0, bevel=0): self.say(col, 0, 0, body, size, (M or Matrix.Identity(4)), depth/2 + .08)
    def flower(self, *a, **k): pass
    def leaf(self, *a, **k): pass
    def finish(self, smooth=35):
        for col, (V, F) in self.raw.items():
            me = bpy.data.meshes.new("raw"); me.from_pydata(V, [], F); self.parts.setdefault(col, bmesh.new()).from_mesh(me); bpy.data.meshes.remove(me)
        self.raw = {}; old = bpy.data.collections.get(self.name)
        if old:
            for o in list(old.objects): m = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
        colc = old or bpy.data.collections.new(self.name); L = bpy.data.collections.get("Library") or bpy.data.collections.new("Library")
        if L.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(L)
        if colc.name not in L.children: L.children.link(colc)
        groups = {}
        for c, bm in self.parts.items():
            g = NEON.get(c, c) if PAL[c][1] == "Neon" else (c if c in self.tint else "Body"); groups.setdefault(g, []).append((c, bm))
        tot = 0
        for g, items in groups.items():
            V, F, C = [], [], []
            for c, bm in items:
                bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.verts.index_update(); i0 = len(V)
                V += [v.co.copy() for v in bm.verts]; F += [[i0 + v.index for v in f.verts] for f in bm.faces]; C += [c]*len(bm.faces); bm.free()
            nm = f"{self.name}__{g}"; m = bpy.data.meshes.new(nm); m.from_pydata(V, [], F); u = m.uv_layers.new(name="UV")
            if g == "Body":
                for p in m.polygons:
                    q = uv(C[p.index])
                    for l in p.loop_indices: u.data[l].uv = q
            m.update(); m.shade_smooth(); m.set_sharp_from_angle(angle=math.radians(smooth)); m.materials.append(pal_mat() if g == "Body" else material(items[0][0]))
            o = bpy.data.objects.new(nm, m); colc.objects.link(o); tot += sum(len(p.vertices) - 2 for p in m.polygons)
        self.parts = {}; STATS[self.name] = (tot, len(groups)); return colc

# ------------------------------------------------------------------ facade parts
def sides(w, d): return {"f": (T(0, -d/2, 0), w), "b": (T(0, d/2, 0, 180), w), "r": (T(w/2, 0, 0, 90), d), "l": (T(-w/2, 0, 0, -90), d)}
def glass(rnd, lit): return "CityGlow" if rnd.random() < lit else rnd.choice(("PaneA", "PaneA", "PaneB"))
def win(a, M, x, z, w, h, trim, rnd, lit=.2, sill=True, head=None):
    """z = bottom. Proud frame, flat pane, one bar."""
    a.w(trim, x, z + h/2, w + 1.1, h + 1.0, .4, M); g = glass(rnd, lit); a.w2(g, x, z + h/2, w, h, M, .5)
    if g != "CityGlow": a.poly("PaneC", [(x - w*.42, -.58, z + h*.55), (x - w*.1, -.58, z + h*.94), (x + w*.12, -.58, z + h*.94), (x - w*.42, -.58, z + h*.32)], M)
    a.w2(trim, x, z + h*.5, w, .32, M, .64)
    if sill: a.w(trim, x, z - .7, w + 1.9, .6, 1.0, M)
    if head: a.w(head, x, z + h + .9, w + 1.7, 1.0, .8, M)
def grid(a, S, L, z0, fl, fh, n, ww, wh, trim, rnd, lit=.2, head=None, skip=()):
    own = random.Random(f"{a.name}{z0}")   # own dice, so the panes keep the pattern they had
    for f in range(fl):
        for i in range(n):
            if (i, f) in skip: continue
            x, z = -L/2 + (i + .5)*L/n, z0 + f*fh + (fh - wh)*.42; win(a, S, x, z, ww, wh, trim, rnd, lit, True, head); k = own.random()
            if k < .13: a.w("Machine", x, z + 1.1, 3, 2, 1.7, S); a.w2("MachineD", x, z + 1.1, 2.3, 1.2, S, 1.74)
            elif k < .3: a.w("PlankD", x, z - .1, ww + .6, 1, 1.5, S); a.w(own.choice(("Leafy", "LeafyL", "BlossomD")), x, z + .75, ww, .9, 1.2, S, .15)
    for s in (-1, 1): a.w(trim, s*(L/2 - .75), z0 + fl*fh/2, 1.5, fl*fh, .35, S, 0, "btd")
def flat(a, S, L, z0, fl, fh, n, ww, wh, rnd, lit=.2):
    for f in range(fl):
        for i in range(n): a.w2(glass(rnd, lit), -L/2 + (i + .5)*L/n, z0 + (f + .5)*fh, ww, wh, S, .16)
def cornice(a, w, d, z, trim, dark, k=1.0, back=False):
    a.r(dark, (0, -.3*k, z + .7*k), (w + 1.0*k, d + 1.0*k, 1.4*k), skip="t"); a.r(trim, (0, -.8*k, z + 2.1*k), (w + 2.8*k, d + 2.8*k, 1.4*k)); n = max(4, round(w/5))
    for i in range(n + 1): a.r(trim, (-w/2 + .8 + i*(w - 1.6)/n, -d/2 - 1.35*k, z + .6*k), (1.1*k, 1.3*k, 1.6*k), skip="bt")
def roof(a, w, d, z, kind, rnd, wall="Conc", full=True):
    own = random.Random(f"{a.name}{z}")
    if full:
        for s in (-1, 1): a.r(wall, (0, s*(d/2 - .6), z + 1.1), (w, 1.2, 2.2), skip="d"); a.r(wall, (s*(w/2 - .6), 0, z + 1.1), (1.2, d - 2.4, 2.2), skip="dfb")
        for k in range(2): x, y = own.uniform(-.34, .34)*w, -d*(.1 + .18*k); a.r("MachineD", (x, y, z + 1.5), (5, 4, 3), skip="d"); a.w2("Iron", x, z + 1.6, 3.8, 1.8, T(0, 0, 0), -y + 2.05)
        x = own.choice((-1, 1))*w*.36; a.r("BrickRedD", (x, d*.3, z + 3.4), (3.4, 3.4, 6.8), skip="d"); [a.lathe("BrickClay", [(.6, z + 6.8), (.6, z + 8.2), (0, z + 8.2)], 6, T(x + q, d*.3, 0)) for q in (-.8, .8)]
        x = -x*.8; a.r("Iron", (x, -d*.36, z + 4), (.3, .3, 8), skip="td"); [a.r("Iron", (x, -d*.36, z + 5.4 + q), (3.4 - q*.5, .25, .25)) for q in (0, 1.2, 2.4)]
    a.r("Tar", (0, 0, z + .1), (w - 2, d - 2, .3), skip="d")
    if kind == "tank":
        x, y = w*.16, d*.1; [a.r("Iron", (x + s*2.6, y + t*2.6, z + 2.5), (.7, .7, 5), skip="td") for s in (-1, 1) for t in (-1, 1)]
        a.lathe("Plank", [(4.2, z + 5), (4.2, z + 13)], 10, T(x, y, 0)); a.lathe("SlateD", [(4.9, z + 13), (0, z + 16.5)], 10, T(x, y, 0)); a.lathe("PlankD", [(4.35, z + 8.4), (4.35, z + 9.2)], 10, T(x, y, 0))
    elif kind == "hut": a.r(wall, (-w*.2, d*.12, z + 3.8), (9, 9, 7.6), skip="d"); a.r("Iron", (-w*.2, d*.12 - 4.55, z + 3), (3.4, .1, 6), skip="d")
    elif kind == "box": a.r("Machine", (w*.18, d*.14, z + 2.2), (8, 6, 4), skip="d"); a.lathe("Iron", [(2, z + 4.2), (2, z + 4.6), (0, z + 4.6)], 8, T(w*.18, d*.14, 0))
    elif kind == "garden":
        a.r("Leaf", (0, d*.1, z + .6), (w - 6, d*.5, .8), skip="d"); [a.lathe(c, [(0, z + 1), (2.6, z + 2.6), (2.4, z + 4.6), (0, z + 6.2)], 7, T(x*w, d*y, 0)) for x, y, c in ((-.28, .2, "Leafy"), (.05, .05, "LeafyL"), (.3, .22, "Leafy"))]
def door(a, M, x, w, h, col, trim, z=0): a.w(trim, x, z + h/2 + .4, w + 1.8, h + .8, .7, M); a.w2(col, x, z + h/2, w, h, M, .82); a.w2("PaneB", x, z + h*.68, w*.6, h*.36, M, .92)
# ------------------------------------------------------------------ icon signs and shop windows
def disc(a, col, M, x, z, r, y, n=12): a.poly(col, [(x + r*math.cos(k*2*math.pi/n), -y, z + r*math.sin(k*2*math.pi/n)) for k in range(n)], M)
def sym(a, M, x, z, kind, s, y, gap=.04):
    """Flat picture about 2s across, y out from the wall. Pictures instead of words."""
    o = [y]
    def up(): o[0] += gap
    def d(c, u, v, r, n=12): up(); disc(a, c, M, x + u*s, z + v*s, r*s, o[0], n)
    def b(c, u, v, w, h): up(); a.w2(c, x + u*s, z + v*s, w*s, h*s, M, o[0])
    def p(c, *q): up(); a.poly(c, [(x + u*s, -o[0], z + v*s) for u, v in q], M)
    if kind == "cup": b("Cream", .75, .02, .5, .5); b("Green", .75, .02, .24, .26); p("Cream", (-.5, -.75), (.5, -.75), (.65, .4), (-.65, .4)); p("PlankD", (-.6, .22), (.6, .22), (.65, .4), (-.65, .4)); [b("Cream", u, .74, .13, .42) for u in (-.3, 0, .3)]
    elif kind == "record": d("Ink", 0, 0, .95, 16); d("SlateD", 0, 0, .7, 16); d("Ink", 0, 0, .62, 16); d("Coral", 0, 0, .36); d("Cream", 0, 0, .1, 6)
    elif kind == "apple": d("Tomato", -.26, -.12, .6); d("Tomato", .26, -.12, .6); b("PlankD", 0, .6, .13, .42); p("LeafyL", (.06, .52), (.6, .55), (.62, .9), (.25, .85)); d("Cream", -.45, .1, .12, 6)
    elif kind == "wash": b("Milk", 0, 0, 1.5, 1.8); b("Teal", 0, .7, 1.5, .4); d("Steel", 0, -.18, .58); d("Aqua", 0, -.18, .44); d("Milk", -.12, -.02, .13, 6); d("Milk", .16, -.28, .09, 6)
    elif kind == "donut": d("PlankL", 0, -.06, .95, 14); d("Blossom", 0, .02, .84, 14); d("PlankL", 0, 0, .36); d("IndigoD", 0, 0, .28); [b(c, .58*math.cos(t), .58*math.sin(t), .2, .09) for t, c in ((.4, "Lemon"), (1.5, "Aqua"), (2.6, "Lemon"), (3.8, "Cherry"), (5.2, "Milk"))]
    elif kind == "noodle": b("Plank", .42, .5, .1, 1.1); b("Plank", .62, .5, .1, 1.1); d("Lemon", -.1, 0, .55); p("Cherry", (-.95, .05), (-.5, -.75), (.5, -.75), (.95, .05)); b("Cream", 0, -.14, 1.6, .14)
    elif kind == "skate": b("Coral", 0, .1, 1.5, .24); p("Coral", (-1, .42), (-.95, .22), (-.7, -.02), (-.68, .22)); p("Coral", (.7, -.02), (.95, .22), (1, .42), (.68, .22)); [d("Cream", u, -.2, .2, 8) for u in (-.5, .5)]
    elif kind == "deli": p("PlankL", (-.9, .1), (.9, .1), (.7, .62), (-.7, .62)); b("LeafyL", 0, .02, 1.9, .16); b("Tomato", 0, -.13, 1.7, .16); b("Lemon", 0, -.28, 1.8, .14); p("PlankL", (-.8, -.68), (.8, -.68), (.9, -.36), (-.9, -.36))
    elif kind == "book": p("Milk", (-.95, -.6), (0, -.75), (0, .55), (-.95, .7)); p("Milk", (0, -.75), (.95, -.6), (.95, .7), (0, .55)); [b("StuccoD", u, v, .56, .08) for u in (-.48, .48) for v in (.36, .1, -.16)]; b("Cherry", 0, -.1, .1, 1.3)
    elif kind == "shirt": p("Teal", (-.55, -.8), (.55, -.8), (.55, .7), (-.55, .7)); p("Teal", (-1, .2), (-.7, 0), (-.45, .3), (-.5, .7)); p("Teal", (.7, 0), (1, .2), (.5, .7), (.45, .3)); d("Cream", 0, .72, .22, 8); b("Lemon", 0, .05, 1.1, .22)
    elif kind == "game": b("NeonPink", 0, 0, 1.6, .8); d("NeonPink", -.72, -.1, .5); d("NeonPink", .72, -.1, .5); b("IndigoD", -.62, 0, .5, .16); b("IndigoD", -.62, 0, .16, .5); d("Lemon", .5, -.12, .15, 8); d("Aqua", .82, .12, .15, 8)
    elif kind == "flower": [d("Blossom", .52*math.cos(t*1.257 + .3), .52*math.sin(t*1.257 + .3), .4, 8) for t in range(5)]; d("Lemon", 0, 0, .32, 8)
    elif kind == "cone": p("PlankL", (0, -1), (.5, .08), (-.5, .08)); d("Blossom", -.26, .3, .4); d("Milk", .26, .3, .4); d("Aqua", 0, .66, .4); d("Cherry", 0, 1.06, .15, 8)
    elif kind == "star": p("Lemon", *[((.95 if k % 2 == 0 else .42)*math.cos(math.pi/2 + k*math.pi/5), (.95 if k % 2 == 0 else .42)*math.sin(math.pi/2 + k*math.pi/5)) for k in range(10)])
    elif kind == "flame": p("Orange", (-.6, -.5), (-.2, -.9), (.2, -.9), (.6, -.5), (.62, .1), (.2, .9), (0, .3), (-.3, .45)); p("Lemon", (-.3, -.5), (0, -.8), (.3, -.5), (.1, .15))
    elif kind == "bag": p("Coral", (-.75, -.9), (.75, -.9), (.62, .4), (-.62, .4)); b("Cream", -.28, .6, .12, .6); b("Cream", .28, .6, .12, .6); b("Cream", 0, .88, .68, .12); d("Cream", 0, -.3, .28)
    elif kind == "P": b("GlassL", 0, 0, 1.9, 1.9); d("Milk", .1, .22, .5); d("GlassL", .1, .22, .22, 8); b("Milk", -.36, -.05, .3, 1.3)
    elif kind == "up": p("Lemon", (-.8, 0), (.8, 0), (0, .9)); b("Lemon", 0, -.4, .6, .85)
    else: raise KeyError(kind)
SHOPBACK = {"cup": "BrickTan", "record": "Indigo", "apple": "Sage", "wash": "Aqua", "donut": "Blush", "noodle": "CherryD", "skate": "SlateD", "deli": "Stucco", "book": "GreenD", "shirt": "RoseL", "game": "IndigoD", "flower": "SageL", "cone": "Blush", "star": "Indigo"}
GOODS = ("Tomato", "Lemon", "Orange", "Teal", "Grape", "LeafyL", "Coral", "Milk")
def person(a, M, x, z, col, y=.7, skin="BrickClayL"): a.w(col, x, z + 1.7, 1.9, 3.4, .8, M, y); a.w(skin, x, z + 4.2, 1.2, 1.3, .8, M, y); a.w("Trunk", x, z + 4.95, 1.4, .5, .95, M, y)
def inside(a, M, x, w, z0, z1, kind, rnd):
    """What stands in one shop window: back .2, room up to 2.2. About 60-120 triangles."""
    H = z1 - z0; pick = lambda: rnd.choice(GOODS)
    def shelf(k, col="PlankL"): z = z0 + H*k; a.w(col, x, z, w - .4, .3, 1.3, M, .2); return z + .15
    if rnd.random() < .5 and w > 6: person(a, M, x + w*.3, z0, pick(), 1.1, rnd.choice(("BrickClayL", "PlankD", "BrickTanL"))); w -= 3; x -= 1.5
    n = max(2, int(w/2.1))
    at = lambda i, m=None: x - w/2 + (i + .5)*w/(m or n)
    if kind == "apple":
        for r, k in enumerate((.02, .3, .58)): z = shelf(k, "PlankD"); c = pick(); [a.w(c if (i//2 + r) % 2 else pick(), at(i), z + .65, w/n - .3, 1.3, 1.0, M, .4) for i in range(n)]
    elif kind == "cup":
        a.w("PlankD", x, z0 + 1.5, w - .4, 3, 1.5, M, .3); a.w("Cream", x, z0 + 3.1, w, .3, 1.8, M, .2)
        for k in (.55, .72): z = shelf(k); [a.w("Cream" if (i + int(k*10)) % 2 else "Coral", at(i), z + .5, .8, 1, .7, M, .4) for i in range(n)]
        a.w2("CityGlow", x, z1 - .8, 1.4, .7, M, 1.6)
    elif kind == "record":
        m = max(2, int(w/2.6))
        for k in (.1, .4, .7): [(a.w(pick(), at(i, m), z0 + H*k + 1, 1.9, 1.9, .3, M, .3), disc(a, "Ink", M, at(i, m), z0 + H*k + 1, .55, .65, 6)) for i in range(m)]
    elif kind == "wash":
        m = max(1, int(w/3.6))
        for i in range(m):
            for k in (0, .48): a.w("Milk", at(i, m), z0 + H*k + 1.9, 3.1, 3.6, 1.2, M, .3); disc(a, "Steel", M, at(i, m), z0 + H*k + 1.7, 1.15, 1.55, 8); disc(a, "Teal" if (i + (k > 0)) % 2 else "Aqua", M, at(i, m), z0 + H*k + 1.7, .8, 1.6, 8)
    elif kind == "donut":
        for r, k in enumerate((.06, .34, .62)):
            z = shelf(k, "Cream")
            for i in range(n): c = rnd.choice(("Blossom", "PlankD", "Lemon", "Aqua")); disc(a, "PlankL", M, at(i), z + .85, .85, 1.2, 8); disc(a, c, M, at(i), z + .9, .68, 1.25, 8); disc(a, "BrickTanD", M, at(i), z + .87, .24, 1.3, 6)
    elif kind == "noodle":
        a.w("PlankD", x, z0 + 1.6, w - .4, 3.2, 1.5, M, .3); [a.w("Milk", at(i), z0 + 3.6, 1.2, .8, 1, M, .5) for i in range(n)]
        for i in range(max(2, n//2)): u = at(i, max(2, n//2)); a.w("Orange", u, z1 - 1.7, 1.6, 2, 1.2, M, .6); a.w2("CityGlow", u, z1 - 1.7, 1.1, .9, M, 1.85)
    elif kind == "skate":
        for i in range(n): c = pick(); a.w(c, at(i), z0 + H*.46, 1.1, H*.72, .35, M, .3); a.w("Ink", at(i), z0 + H*.22, 1.5, .4, .5, M, .6); a.w("Ink", at(i), z0 + H*.7, 1.5, .4, .5, M, .6)
    elif kind in ("deli", "book"):
        thin = .8 if kind == "book" else 1.1
        for k in (.04, .28, .52, .76): z = shelf(k, "PlankD"); m = int(w/1.6); [a.w(pick(), at(i, m), z + .65 + (.18 if i % 3 else 0), thin, 1.3 + (.36 if i % 3 else 0), .8, M, .4) for i in range(m)]
    elif kind == "shirt":
        m = max(1, int(w/3.4)); a.w("Gold", x, z1 - 1, w - .6, .2, .3, M, .9)
        for i in range(m): u = at(i, m); a.w(pick(), u, z0 + 4.6, 2.2, 2.6, .9, M, .5); a.w(pick(), u, z0 + 2.2, 1.6, 2.4, .7, M, .6); a.w("Cream", u, z0 + 6.6, 1, 1.1, .7, M, .6); a.w("Trim", u, z0 + .4, 2.6, .8, 1.4, M, .3)
    elif kind == "game":
        m = max(1, int(w/3))
        for i in range(m): u = at(i, m); a.w(rnd.choice(("Indigo", "Grape", "Teal")), u, z0 + 3.2, 2.4, 6.4, 1.2, M, .3); a.w2(("NeonPink", "NeonTeal", "NeonGold")[i % 3], u, z0 + 4.4, 1.7, 1.7, M, 1.6); a.w("Coral", u, z0 + 2.7, 2.1, .4, .6, M, 1.4)
    elif kind in ("flower", "cone", "star"):
        for k in (.04, .42): z = shelf(k); [(a.w("BrickClay", at(i), z + .5, 1.1, 1, .9, M, .4), a.w("Leafy", at(i), z + 1.4, .9, 1, .6, M, .5), disc(a, rnd.choice(("Blossom", "Lemon", "Coral", "Milk")), M, at(i), z + 2.2, .75, 1.2, 6)) for i in range(n)]
def shopfront(a, M, L, h, frame, doorx, rnd, doorw=5, glow=True, blade=True, kind=None, pw=11):
    """Display windows 2.4 deep between piers, stocked by kind, lit from the top. A list of kinds splits the front into several shops."""
    kinds = kind if isinstance(kind, (list, tuple)) else [kind or rnd.choice(("book", "shirt", "flower", "cup", "deli"))]; dice = random.Random(f"{a.name}{L}{doorx}{kinds}")
    D0 = 2.4; z0, z1 = h*.17, h*.86; e = -L/2
    a.w(frame, 0, h*.93, L, h*.14, D0, M)
    for x0, x1 in ((-L/2 + 1, doorx - doorw/2 - .8), (doorx + doorw/2 + .8, L/2 - 1)):
        if x1 - x0 < 3: a.w(frame, (x0 + x1)/2, h*.43, max(.2, x1 - x0), h*.86, D0, M); continue
        n = max(1, round((x1 - x0)/pw)); s = (x1 - x0)/n; a.w(frame, (x0 + x1)/2, z0/2, x1 - x0, z0, D0, M)
        for i in range(n):
            x = x0 + (i + .5)*s; k = kinds[min(len(kinds) - 1, int((x + L/2)/L*len(kinds)))]
            a.w2(SHOPBACK[k], x, (z0 + z1)/2, s, z1 - z0, M, .15); inside(a, M, x, s - 1.4, z0, z1, k, dice)
            if glow: a.r("CityGlow", (x, -1.2, z1 - .12), (s - 1.6, 1.4, .2), M, "tlrb")
            a.poly("PaneC", [(x - s*.4, -2.32, z0 + .2), (x - s*.34, -2.32, z0 + .2), (x - s*.12, -2.32, z1 - .3), (x - s*.18, -2.32, z1 - .3)], M)
        for i in range(n + 1): a.w(frame, x0 + i*s, h*.43, 1, h*.86, D0, M)
    for s in (-1, 1): a.w(frame, s*(L/2 - .5), h*.43, 1, h*.86, D0, M); a.w(frame, doorx + s*(doorw/2 + .5), h*.43, 1, h*.86, D0, M)
    a.w2("PaneA", doorx, h*.43, doorw, h*.86, M, .5); a.w2("PaneB", doorx, h*.48, doorw - 1.4, h*.62, M, .6); a.w2("Gold", doorx + doorw*.3, h*.4, .3, 1.6, M, .7)
    if blade:
        c = (-L/2 + 2.4, -4.3); a.r(frame, (c[0], c[1], h + 5.4), (.7, 5.4, 5.8), M)
        for q in (-90, 90): N = M @ T(c[0], c[1], 0, q); a.w2("Cream", 0, h + 5.4, 4.8, 5.2, N, .4); sym(a, N, 0, h + 5.4, kinds[0], 1.9, .45)
def isign(a, M, z, L, h, back, face, kind, r=3.6, out=.9):
    """Shop sign: a plain band with lamps and one big round picture."""
    a.w(back, 0, z, L, h, out, M); n = max(2, int(L/2/4.5))
    for s in (-1, 1): [a.w2("CityGlow", s*(r + 2.6 + i*(L/2 - r - 4)/n), z, 1.0, 1.0, M, out + .05) for i in range(n)]
    N = M @ T(0, -out, z, rx=90); a.lathe(face, [(r, 0), (r, .8), (0, .8)], 16, N); disc(a, back, M, 0, z, r - .5, out + .9, 16); sym(a, M, 0, z, kind, r*.62, out + .95)
def canopy(a, M, L, z, out, c1, c2, n=5, drop=2.6):
    s = L/n
    for i in range(n):
        c = c1 if i % 2 == 0 else c2; u, v = -L/2 + i*s, -L/2 + (i + 1)*s
        a.poly(c, [(u, -out, z - drop), (v, -out, z - drop), (v, -.6, z), (u, -.6, z)], M); a.poly(c, [(u, -out, z - drop - 1.3), (v, -out, z - drop - 1.3), (v, -out, z - drop), (u, -out, z - drop)], M)
        a.poly(c, [(u, -.6, z - .1), (v, -.6, z - .1), (v, -out, z - drop - 1.3), (u, -out, z - drop - 1.3)], M)
    for s_ in (-1, 1): p = [(s_*L/2, -.6, z), (s_*L/2, -out, z - drop), (s_*L/2, -out, z - drop - 1.3)]; a.poly(c1, p if s_ < 0 else p[::-1], M)
def board(a, M, z, L, h, back, face, txt, size=4, out=.9): a.w(back, 0, z, L, h, out, M); a.say(face, 0, z, txt, size, M, out + .12, L - 2)
def stoop(a, M, x, trim, n=4, w=7, h=5.2):
    for i in range(n): a.r(trim, (x, -(i + .5)*1.7 - .2, h*(n - i)/n/2), (w, 1.7, h*(n - i)/n), M, "db")
    for s in (-1, 1): a.hexa(trim, [(x + s*(w/2 + .5) - .5, -n*1.7 - .4, 0), (x + s*(w/2 + .5) + .5, -n*1.7 - .4, 0), (x + s*(w/2 + .5) + .5, 0, 0), (x + s*(w/2 + .5) - .5, 0, 0), (x + s*(w/2 + .5) - .5, -n*1.7 - .4, 2.6), (x + s*(w/2 + .5) + .5, -n*1.7 - .4, 2.6), (x + s*(w/2 + .5) + .5, 0, h + 2.4), (x + s*(w/2 + .5) - .5, 0, h + 2.4)], M, "db")

# ------------------------------------------------------------------ houses (depth 50)
D = 50
def shell(a, wall, w, h, d=D): a.r(wall, (0, 0, h/2), (w, d, h), skip="d")
# One painted picture per kind of house, on one side only: (picture, wall colour, stripe). The others get ivy.
MURAL = {"Brown": ("cone", "Aqua", "Milk"), "TealHouse": ("donut", "Blush", "Cream"), "Ochre": ("record", "Teal", "Lemon"), "TenRed": ("cup", "Blush", "Coral"), "TenPlum": ("skate", "Lemon", "Aqua"), "CastCream": ("star", "Indigo", "Coral"), "CastSage": ("flower", "Teal", "Cream"), "ShopCafe": ("cup", "RoseL", "Cream"), "ShopRecords": ("record", "Lemon", "Coral"), "ShopMarket": ("apple", "Aqua", "Milk"), "ShopWash": ("wash", "Blush", "Lemon"), "ShopDonut": ("donut", "Teal", "Lemon"), "Firehouse": ("flame", "Indigo", "Cream"), "PrewarRed": ("cone", "Teal", "Lemon"), "PrewarTan": ("star", "Coral", "Cream")}
def foot(a, S, L, trim, dark, own, high=0):
    """Street level of a side wall: plinth, back door, two posters. high: a tall stone base also gets a row of barred windows."""
    a.w(dark, 0, 1.8, L, 3.6, .4, S); u = L*own.choice((-.3, .3)); a.w2(trim, u, 5, 6, 10, S, .5); a.w2("Iron", u, 4.7, 4.6, 9, S, .64); a.w2("PaneB", u, 7.4, 3, 2.4, S, .78)
    for q in (-.16, .19) if u > 0 else (.16, -.19):
        c = own.choice(("Coral", "Lemon", "Aqua", "Blossom")); a.w2("Cream", L*q, 7.6, 4, 5.4, S, .22); a.w2(c, L*q, 7.6, 3.4, 4.8, S, .36); disc(a, "Milk", S, L*q, 8, 1.1, .5, 8)
    if high:
        a.w(trim, 0, 11.6, L, .8, .5, S)
        for i in range(4): x = -L/2 + (i + .5)*L/4; a.w2(dark, x, high - 4.2, 7, 4.4, S, .22); a.w2("PaneB", x, high - 4.2, 5.8, 3.2, S, .36); [a.w2("Iron", x + k*1.5, high - 4.2, .3, 3.2, S, .5) for k in (-1, 0, 1)]
def side(a, S, L, z0, fl, fh, n, ww, wh, trim, dark, rnd, lit=.15, key="b", top=None, base=True):
    """A side or back wall: framed windows with sills, corner stones, a belt per few floors and one thing to look at. Cheap: about 20 triangles a window."""
    own = random.Random(f"{a.name}{key}{z0}"); top = top or z0 + fl*fh; name = a.name.replace("Flat", ""); m = MURAL.get(name) if key == "l" and fl > 1 else None; hide = set()
    if m:   # painted wall: covers the first columns, from the second floor up
        cols = 2 if n < 5 else 3; W = cols*L/n - 2.4; H = min(W*1.25, (fl - 1)*fh - 1.6, 34); x, z = -L/2 + cols*L/n/2, z0 + fl*fh - .8 - H/2; q = min(W, H)
        hide = {(i, f) for i in range(cols) for f in range(fl) if z0 + (f + 1)*fh > z - H/2 + .6}
        a.w2(trim, x, z, W + 1.4, H + 1.4, S, .25); a.w2(m[1], x, z, W, H, S, .42); disc(a, m[2], S, x, z, q*.42, .6, 18); [a.w2(m[2], x, z + s*(H/2 - 1.1), W, 1.1, S, .6) for s in (-1, 1)]; sym(a, S, x, z, m[0], q*.31, .75, .1)
    for f in range(fl):
        for i in range(n):
            g = glass(rnd, lit); x, z = -L/2 + (i + .5)*L/n, z0 + (f + .5)*fh
            if (i, f) in hide: continue
            a.w2(trim, x, z, ww + 1.3, wh + 1.2, S, .22); a.w2(g, x, z, ww, wh, S, .36); a.w2(trim, x, z, ww, .32, S, .6); a.w(trim, x, z - wh/2 - .8, ww + 2, .6, .9, S, 0, "bt"); a.w2(dark, x, z + wh/2 + 1.0, ww + 2, .8, S, .34)
            if g != "CityGlow": a.poly("PaneC", [(x - ww*.42, -.48, z + wh*.05), (x - ww*.1, -.48, z + wh*.44), (x + ww*.12, -.48, z + wh*.44), (x - ww*.42, -.48, z - wh*.18)], S)
            k = own.random()
            if k < .16: a.w("Machine", x, z - wh/2 + 1.1, 2.8, 2, 1.6, S); a.w2("MachineD", x, z - wh/2 + 1.1, 2.1, 1.2, S, 1.64)
            elif k < .32: a.w("PlankD", x, z - wh/2 - .3, ww + .6, 1, 1.3, S); a.w(own.choice(("Leafy", "LeafyL", "BlossomD")), x, z - wh/2 + .5, ww, .8, 1.1, S, .1)
    k, z = 0, z0 + .8
    while z < top - 2.4:   # corner stones, long and short in turn
        wide = 2.6 if k % 2 == 0 else 1.7; [a.w2(trim, s*(L/2 - wide/2), z + 1, wide, 1.9, S, .26) for s in (-1, 1)]; z += 2.9; k += 1
    a.w(trim, 0, z0 - .3, L, 1, .5, S)
    if fl > 3 and not m: a.w(trim, 0, z0 + (fl - 1)*fh - .1, L, .7, .4, S)
    if base: foot(a, S, L, trim, dark, own)
    if key == "r": a.w("Iron", L/2 - 3.4, top/2, .5, top, .6, S, 0, "bt")
    if not m and key != "b":   # ivy up one corner
        x0 = L/2 - 5 if key == "l" else -L/2 + 5; high = min(top*.62, 40); c = int(high/1.5)
        for k in range(c): t = k/c; disc(a, own.choice(("Leafy", "LeafyL", "Leaf")), S, x0 + own.uniform(-3.4, 3.4)*(1 - t*.75), 1.2 + k*1.5, own.uniform(1.3, 2.7)*(1 - t*.5), .7 + (k % 4)*.09, 6)
def backs(a, w, z0, fl, fh, rnd, n=3, d=D, trim="Trim", dark="ConcD"):
    S = sides(w, d)
    for s in "blr": side(a, *S[s], z0, fl, fh, n if s == "b" else 3, 3.8, 6, trim, dark, rnd, .15, s)
def brownstone(n, wall, dark, trim, doorc, seed, bay=False, w=28, fl=3, top="flat"):
    r = random.Random(seed); a = Lite(n); fh = 13; g = 14; h = g + fl*fh; shell(a, wall, w, h); S = sides(w, D); M, L = S["f"]
    a.w(dark, 0, 2.6, w, 5.2, .5, M); door(a, M, -w*.27, 4.6, 9, doorc, trim, 5.2); stoop(a, M, -w*.27, dark)
    for x in (w*.08, w*.34): win(a, M, x, 6.4, 4.4, 6.6, trim, r, .35)
    a.w(trim, 0, g + .3, w + .6, 1.1, .8, M)
    if bay:
        x = w*.19; a.prism(wall, [(x - 7.5, -D/2), (x + 7.5, -D/2), (x + 4.6, -D/2 - 3.4), (x - 4.6, -D/2 - 3.4)], g + 1, h - 1.5, 0); a.prism(trim, [(x - 8.3, -D/2), (x + 8.3, -D/2), (x + 5.2, -D/2 - 4.2), (x - 5.2, -D/2 - 4.2)], h - 2.5, h - 1, 0)
        for f in range(fl): win(a, T(x, -D/2 - 3.4, 0), 0, g + f*fh + 2.6, 5.6, 7.6, trim, r, .3); win(a, M, -w*.32, g + f*fh + 2.6, 4.2, 7.6, trim, r, .2)
    else: grid(a, M, L, g, fl, fh, 3, 4.6, 7.6, trim, r, .22, None)
    backs(a, w, g, fl, fh, r, 3, D, trim, dark)
    if top == "mansard":
        a.loft("Slate", [(h + 2.2, [(-w/2, -D/2), (w/2, -D/2), (w/2, D/2), (-w/2, D/2)]), (h + 11, [(-w/2 + 2.6, -D/2 + 4), (w/2 - 2.6, -D/2 + 4), (w/2 - 2.6, D/2 - 4), (-w/2 + 2.6, D/2 - 4)])]); a.r(trim, (0, 0, h + 1.1), (w + 2, D + 2, 2.2))
        for x in (-w*.24, w*.24): a.r(trim, (x, -D/2 + 2, h + 6), (6, 5, 7), skip="d"); a.w2("PaneB", x, h + 6, 3.8, 4.8, M, -.45 + .5 + .02)
    elif top == "step":
        cornice(a, w, D, h, trim, dark, .7); a.r(wall, (0, -D/2 + 1, h + 4), (w*.62, 2, 5)); a.r(trim, (0, -D/2 + 1, h + 6.9), (w*.68, 2.8, 1)); roof(a, w, D, h + 2, "box", r)
    else: cornice(a, w, D, h, trim, dark); roof(a, w, D, h + 2.8, {0: "hut", 1: "box", 2: "garden"}[seed % 3], r, wall)
    a.finish()
def tenement(n, wall, dark, trim, aw1, aw2, sign, seed, w=38, fl=5, rf="tank", shop=True):
    r = random.Random(seed); a = Lite(n); fh = 12; g = 14; h = g + fl*fh; shell(a, wall, w, h); S = sides(w, D); M, L = S["f"]
    if shop: shopfront(a, M, w, g - 1, dark, 0, r, kind=sign); canopy(a, M, w*.86, g - .4, 6.5, aw1, aw2); isign(a, M, g + 1.6, w, 3.6, dark, trim, sign, 2.9)
    grid(a, M, L, g + 3, fl, fh - .5, 4, 4.4, 7, trim, r, .2); backs(a, w, g, fl, fh, r, 4, D, trim, dark)
    # fire escape: a deck per floor and one ladder zigzag
    for f in range(1, fl):
        z = g + 3 + f*(fh - .5) - .9; a.r("Iron", (0, -D/2 - 2.4, z), (w*.5, 4, .35)); a.r("Iron", (0, -D/2 - 4.3, z + 2.8), (w*.5, .25, .3)); [a.r("Iron", (q*w*.25, -D/2 - 4.3, z + 1.4), (.3, .3, 2.8), skip="td") for q in (-1, 0, 1)]
        if f < fl - 1: s = 1 if f % 2 else -1; z1 = z + fh - .5; a.hexa("Iron", [(-s*6 - .8, -D/2 - 3.2, z), (-s*6 + .8, -D/2 - 3.2, z), (-s*6 + .8, -D/2 - 1.6, z), (-s*6 - .8, -D/2 - 1.6, z), (s*4 - .8, -D/2 - 3.2, z1), (s*4 + .8, -D/2 - 3.2, z1), (s*4 + .8, -D/2 - 1.6, z1), (s*4 - .8, -D/2 - 1.6, z1)], None, "td")
    cornice(a, w, D, h, trim, dark, 1.2); roof(a, w, D, h + 3.4, rf, r, wall); a.finish()
def castiron(n, wall, trim, dark, sign, seed, w=60, fl=4, shop=True):  # shop=False: stands on a roof deck, so no shop, no sign
    r = random.Random(seed); a = Lite(n); fh = 15; g = 17; h = g + fl*fh; shell(a, wall, w, h); S = sides(w, D); M, L = S["f"]; k = 5
    if shop: shopfront(a, M, w, g - 1, dark, -w*.2, r, 6, kind=sign); isign(a, M, g + .8, w + .6, 3.8, dark, "Gold", sign[0], 3, 2.5)
    for f in range(fl):
        z = g + 3 + f*(fh - .4)
        for i in range(k):
            x = -w/2 + (i + .5)*w/k; a.w2(glass(r, .25), x, z + 5.6, 8.4, 9, M, .16); a.w2("PaneC", x - 1.6, z + 6, 1.4, 7, M, .26); a.w2(trim, x, z + 5.4, .5, 9, M, .36)
        a.w(trim, 0, z + 11.9, w + 1, 1.7, 1.6, M)
    for i in range(k + 1): a.w(trim, -w/2 + .9 + i*(w - 1.8)/k, (g + h)/2 + 1, 2.0, h - g - 2, 1.1, M)
    backs(a, w, g, fl, fh, r, 5, D, trim, dark); cornice(a, w, D, h, trim, dark, 1.4); roof(a, w, D, h + 4, "hut", r, wall); a.finish()
def firehouse():
    r = random.Random(3); a = Lite("Firehouse"); w = 36; h = 48; shell(a, "BrickRed", w, h); S = sides(w, D); M, L = S["f"]
    a.w("Trim", 0, 9, 24, 18, .8, M); a.w2("Cherry", 0, 8, 19, 16, M, .9); [a.w2("CherryD", 0, 3 + k*4, 19, .5, M, 1.0) for k in range(4)]; [a.w2("PaneB", x, 13, 4.4, 2.8, M, 1.0) for x in (-6, 0, 6)]
    isign(a, M, 21, 30, 4.4, "CherryD", "Trim", "flame", 3); grid(a, M, L, 25, 2, 11, 3, 5, 6.4, "Trim", r, .2); backs(a, w, 12, 3, 12, r, 3, D, "Trim", "BrickRedD")
    cornice(a, w, D, h, "Trim", "BrickRedD"); a.r("BrickRed", (0, -D/2 + 1.2, h + 6), (13, 2.4, 7)); a.r("Trim", (0, -D/2 + 1.2, h + 10), (15, 3.4, 1.2)); a.lathe("Gold", [(2.4, 0), (2.4, .5), (0, .5)], 12, M @ T(0, .1, h + 6, rx=90)); a.say("CherryD", 0, h + 6, "7", 3, M, .45)
    roof(a, w, D, h + 2.8, "box", r); a.finish()
def theatre():
    r = random.Random(8); a = Lite("Theatre"); w = 60; h = 54; shell(a, "Rose", w, h); S = sides(w, D); M, L = S["f"]
    shopfront(a, M, w, 13, "IndigoD", 0, r, 16, blade=False, kind="star"); a.r("Cherry", (0, -D/2 - 6, 16.4), (46, 12, 5.4)); a.r("CityGlow", (0, -D/2 - 6, 13.55), (44, 11, .3), skip="t"); a.r("Gold", (0, -D/2 - 6, 19.4), (47, 13, .7))
    a.w2("Cream", 0, 16.4, 42, 4, M, 12.12); [sym(a, M, u*10, 16.4, "star" if u % 2 == 0 else "cone", 1.7, 12.2) for u in range(-2, 3)]
    a.r("Cherry", (0, -D/2 - 2.6, 43), (8.4, 4.4, 42)); a.r("Gold", (0, -D/2 - 2.6, 64.6), (10, 5.4, 1.2)); a.r("Gold", (0, -D/2 - 2.6, 21.8), (10, 5.4, 1.2))
    [sym(a, M, 0, 58 - i*7.5, "star", 2.6, 4.9) for i in range(5)]
    for s in (-1, 1): [a.w("Trim", s*(12 + k*7), 36, 2.4, 28, 1, M) for k in range(3)]; [a.w2("PaneA", s*(15.5 + k*7), 36, 3.6, 24, M, .16) for k in range(2)]
    backs(a, w, 14, 3, 12, r, 4, D, "Trim", "RoseD"); cornice(a, w, D, h, "Trim", "RoseD", 1.4); roof(a, w, D, h + 4, "box", r); a.finish()
def shop(n, wall, dark, trim, aw1, aw2, sign, seed, topper, w=44, fl=2, h0=15):
    r = random.Random(seed); a = Lite(n); fh = 12; h = h0 + 4 + fl*fh; shell(a, wall, w, h); S = sides(w, D); M, L = S["f"]
    shopfront(a, M, w, h0 - 1, dark, w*.24, r, kind=sign); canopy(a, M, w*.94, h0 + .3, 8, aw1, aw2, 7, 3); isign(a, M, h0 + 3, w + .6, 4.4, dark, trim, sign)
    grid(a, M, L, h0 + 5, fl, fh - .4, 4, 5, 6.8, trim, r, .25); backs(a, w, h0, fl, fh, r, 4, D, trim, dark); cornice(a, w, D, h, trim, dark, .9); z = h + 2.5; roof(a, w, D, z, "hut", r, wall); y = -D/2 + 7
    if topper == "cup":
        a.lathe("Cream", [(3.4, z), (4.8, z + 9), (4.4, z + 9)], 12, T(0, y, 0)); a.lathe("PlankD", [(4.5, z + 8.4), (0, z + 8.5)], 12, T(0, y, 0)); a.lathe("Cream", [(7, z), (7.4, z + .8), (0, z + .8)], 12, T(0, y, 0)); a.tube("Cream", [(4.6, y, z + 7.4), (7.4, y, z + 6.6), (7.2, y, z + 3.4), (4, y, z + 2.6)], .75, 5); a.lathe("Coral", [(4.45, z + 4.6), (4.72, z + 6.6)], 12, T(0, y, 0))
    elif topper == "record":
        N = T(0, y, z + 9.4, rx=90); a.lathe("Ink", [(9, -.5), (9, .5), (3.4, .7), (0, .7)], 20, N); a.lathe("Coral", [(3.6, .72), (3.6, .8), (0, .8)], 14, N); a.lathe("Cream", [(.7, .85), (0, .9)], 8, N); a.r("Iron", (0, y + .8, z + 2), (12, 1, 4), skip="d")
    elif topper == "crate":
        a.r("Plank", (0, y, z + 2.4), (17, 7, 4.8), skip="d"); [a.r("PlankL", (0, y - 3.6, z + 1 + k*1.7), (17.4, .3, 1.1)) for k in range(3)]; [a.blob(c, (x, y, z + 5.6), 2.5, 1, 0, 1) for x, c in ((-5.6, "Tomato"), (-1.8, "Lemon"), (2, "Leafy"), (5.8, "Orange"))]
    elif topper == "washer":
        a.box("Machine", (0, y, z + 6), (11, 8, 12), .8); a.lathe("Steel", [(3.9, 0), (3.9, .6), (3, .6)], 14, T(0, y - 4, z + 5.4, rx=90)); a.lathe("Aqua", [(3, .5), (0, .7)], 14, T(0, y - 4, z + 5.4, rx=90)); a.r("Teal", (0, y - 4.05, z + 10.6), (9.6, .2, 1.6))
    elif topper == "donut":
        pts = [(6*math.cos(k*math.pi/7), y, z + 8.5 + 6*math.sin(k*math.pi/7)) for k in range(14)]; a.tube("PlankL", pts, 2.6, 7, closed=True); a.tube("Blossom", [(p[0], p[1] - .7, p[2]) for p in pts], 2.35, 7, closed=True)
    a.finish()
def prewar(n, wall, trim, dark, seed, w=66, h1=84, h2=36, h3=20):
    r = random.Random(seed); a = Lite(n); g = 20; S = sides(w, D); M, L = S["f"]; shell(a, trim, w, g); a.r(wall, (0, 0, (g + h1)/2), (w - 1, D - 1, h1 - g), skip="d")
    shopfront(a, M, w*.98, 15, dark, 0, r, 8); canopy(a, M, 16, 17, 9, dark, dark, 1, 1.4); a.r(trim, (0, 0, g + .6), (w + 2, D + 2, 1.4)); n1 = int((h1 - g)/13); [foot(a, *S[s], trim, dark, random.Random(n + s), 20) for s in "lrb"]
    Q = sides(w - 1, D - 1); grid(a, *Q["f"], g + 2, n1, 12.6, 5, 5, 7.6, trim, r, .2); [side(a, *Q[s], g + 2, n1, 12.6, 3 if s != "b" else 5, 4.6, 7.4, trim, dark, r, .2, s, h1, False) for s in "lrb"]
    a.r(trim, (0, 0, h1 + .7), (w + 1.6, D + 1.6, 1.8)); w2, d2 = w*.68, D*.7; a.r(wall, (0, 2, h1 + h2/2), (w2, d2, h2), skip="d"); a.r(trim, (0, 2, h1 + h2 + .7), (w2 + 2, d2 + 2, 1.6)); Q = {k: (T(0, 2, 0) @ v[0], v[1]) for k, v in sides(w2, d2).items()}
    for s in "flrb": side(a, *Q[s], h1 + 2, int(h2/12), 12, 3, 4.6, 7.4, trim, dark, r, .3, "b", h1 + h2, False)
    w3, d3 = w*.34, D*.4; a.r(wall, (0, 2, h1 + h2 + h3/2), (w3, d3, h3), skip="d"); a.r(trim, (0, 2, h1 + h2 + h3 + .6), (w3 + 2, d3 + 2, 1.6)); a.loft("Copper" if seed % 2 else "Green", [(h1 + h2 + h3 + 1.4, [(-w3/2, 2 - d3/2), (w3/2, 2 - d3/2), (w3/2, 2 + d3/2), (-w3/2, 2 + d3/2)]), (h1 + h2 + h3 + 13, [(-1.5, .5), (1.5, .5), (1.5, 3.5), (-1.5, 3.5)])]); a.finish()
def flatiron():
    """Wedge: nose toward -Y, 58 deep, tail 54 wide."""
    r = random.Random(5); a = Lite("Flatiron"); H = 118; g = 18; P = [(-3.6, -30), (3.6, -30), (27, 28), (-27, 28)]; big = lambda k: [(x*(1 + k/30), y*(1 + k/30)) for x, y in P]
    a.prism("Trim", P, 0, g, 0); a.prism("BrickTan", big(-.8), g, H, 0); a.prism("Trim", big(1.2), g, g + 2, 0); a.prism("Trim", big(1.0), H - 26, H - 24.4, 0); a.prism("TrimD", big(1), H, H + 1.8, 0); a.prism("Trim", big(3), H + 1.8, H + 4, 0)
    ang = math.degrees(math.atan2(23.4, 58)); L = math.hypot(23.4, 58)
    for s in (-1, 1):
        M = T(s*15.3, -1, 0, s*(90 - ang)); N = T(s*14.9, -1, 0, s*(90 - ang)); shopfront(a, M, L - 2, 14, "GreenD", s*8, r, 5); grid(a, N, L - 3, g + 2, 6, 12.2, 5, 5.4, 7.6, "Trim", r, .22); grid(a, N, L - 3, H - 24, 1, 21, 5, 5.4, 13, "Trim", r, .3)
    B = T(0, 27.3, 0, 180); side(a, B, 48, g + 2, 7, 13, 5, 4.6, 7.4, "Trim", "TrimD", r, .2, "b", H, False); N = T(0, -29.2, 0); [win(a, N, 0, g + 5 + f*12.2, 3.6, 7.4, "Trim", r, .2) for f in range(6)]; a.finish()
def modern(n, wall, glass1, glass2, trim, seed, w=52, fl=6):
    """Calm glass block with planted terraces."""
    r = random.Random(seed); a = Lite(n); fh = 13; g = 16; S = sides(w, D); M, L = S["f"]; shell(a, trim, w, g); shopfront(a, M, w, 14, "Ink", -w*.2, r, 7); z = g; [foot(a, *S[s], trim, "Slate", random.Random(n + s), 16.5) for s in "lrb"]
    for f in range(fl):
        q = 6 if f >= fl - 2 else 0; y = q/2; a.r(glass1 if f % 2 else glass2, (0, y, z + fh/2), (w - 2 - q, D - 2 - q, fh), skip="td"); a.r(wall, (0, y if f != fl - 2 else 0, z + .5), (w + (0 if f <= fl - 2 else -q), D + (0 if f <= fl - 2 else -q), 1.6))
        for i in range(5): a.w2("CityGlow" if r.random() < .3 else "PaneC", -w/2 + q/2 + (i + .5)*(w - q)/5, z + fh/2 + .6, (w - q)/5 - 2.4, fh - 4, T(0, y - (D - 2 - q)/2, 0), .18)
        own = random.Random(f"{n}{f}")
        for N, L2, k in ((T((w - 2 - q)/2, y, 0, 90), D - 2 - q, 4), (T(-(w - 2 - q)/2, y, 0, -90), D - 2 - q, 4), (T(0, y + (D - 2 - q)/2, 0, 180), w - 2 - q, 5)):
            for i in range(k): x = -L2/2 + (i + .5)*L2/k; a.w2("CityGlow" if own.random() < .22 else "PaneC", x, z + fh/2 + .6, L2/k - 2.4, fh - 4, N, .18); a.w(trim, x + L2/k/2 - (.4 if i == k - 1 else 0), z + fh/2, .8, fh, .5, N, 0, "bt")
            if f in (1, fl - 2): a.w("PlankD", 0, z + 1.9, L2*.6, 1, 1.6, N); a.w("LeafyL", 0, z + 2.9, L2*.58, 1.3, 1.4, N, .1)
        if f in (2, fl - 2): a.r("Leafy", (0, -D/2 + 1.4, z + 2.2), (w - 6, 2, 2.2), skip="d")
        z += fh
    a.r(wall, (0, 3, z + .7), (w - 5, D - 5, 1.8)); roof(a, w - 8, D - 8, z + 1.7, "garden", r); a.finish()
# ------------------------------------------------------------------ far towers: one box stack, window stripes
def tower(n, wall, trim, pane_, w, d, tiers, seed, crown="flat"):
    r = random.Random(seed); a = Lite(n); z = 0
    for k, (s, h) in enumerate(tiers):
        W, Q = w*s, d*s; a.r(wall, (0, 0, z + h/2), (W, Q, h), skip="d"); a.r(trim, (0, 0, z + h), (W + 3, Q + 3, 2.4))
        for M, L in sides(W, Q).values():
            c = max(3, int(L/12)); 
            for i in range(c):
                x = -L/2 + (i + .5)*L/c; a.w2(pane_, x, z + h/2 + .5, L/c*.52, h - 7, M, .4)
                if r.random() < .55: a.w2("CityGlow", x, z + h*r.uniform(.2, .8), L/c*.52, 7, M, .9)
        z += h
    W, Q = w*tiers[-1][0], d*tiers[-1][0]
    if crown == "spire": a.loft(trim, [(z + 1, [(-W*.34, -Q*.34), (W*.34, -Q*.34), (W*.34, Q*.34), (-W*.34, Q*.34)]), (z + 34, [(-1.5, -1.5), (1.5, -1.5), (1.5, 1.5), (-1.5, 1.5)])]); a.r(trim, (0, 0, z + 44), (1.4, 1.4, 22), skip="d")
    elif crown == "slope": a.hexa(pane_, [(-W/2, -Q/2, z), (W/2, -Q/2, z), (W/2, Q/2, z), (-W/2, Q/2, z), (-W/2, -Q/2, z + 4), (W/2, -Q/2, z + 4), (W/2, Q/2, z + 34), (-W/2, Q/2, z + 34)], None, "d")
    elif crown == "tank": roof(a, W, Q, z + 1.2, "tank", r, "Conc", False)
    else: a.r(trim, (0, 0, z + 5), (W*.5, Q*.5, 9), skip="d")
    a.finish()
HOUSES = []
def houses():
    brownstone("Brown", "Rust", "BrickPlumD", "TrimD", "Cherry", 3, True); brownstone("RedBay", "BrickRed", "BrickRedD", "Trim", "Green", 4, True, 30, 3, "step"); brownstone("Lime", "Stucco", "StuccoD", "Trim", "Slate", 5, False, 32, 3, "mansard")
    brownstone("TealHouse", "TealD", "SlateD", "Cream", "Gold", 6, False, 28, 3); brownstone("Blush", "Blush", "RoseD", "Cream", "Teal", 8, True, 28, 3); brownstone("Ochre", "BrickTan", "BrickTanD", "Cream", "Indigo", 7, False, 30, 4, "step")
    tenement("TenRed", "BrickRed", "GreenD", "Cream", "Green", "Cream", "deli", 1); tenement("TenTan", "BrickTan", "Slate", "Cream", "Cherry", "Cream", "noodle", 2, 40, 4, "garden"); tenement("TenPlum", "BrickPlum", "IndigoD", "Cream", "Peach", "Cream", "skate", 6, 36, 5, "tank")
    castiron("CastCream", "Stucco", "Cream", "IndigoD", ("shirt", "flower"), 1); castiron("CastSage", "SageL", "Cream", "GreenD", ("book", "shirt"), 2, 56, 3)
    firehouse(); theatre()
    shop("ShopCafe", "BrickTanL", "GreenD", "Cream", "Green", "Cream", "cup", 1, "cup"); shop("ShopRecords", "BrickPlumL", "IndigoD", "Cream", "Coral", "Cream", "record", 2, "record"); shop("ShopMarket", "Stucco", "Cherry", "Cream", "Cherry", "Cream", "apple", 3, "crate", 46); shop("ShopWash", "Aqua", "TealD", "Cream", "Teal", "Cream", "wash", 4, "washer", 40); shop("ShopDonut", "Cream", "RoseD", "Cream", "Rose", "Cream", "donut", 5, "donut", 40)
    prewar("PrewarTan", "BrickTan", "Trim", "GreenD", 5); prewar("PrewarRed", "BrickClay", "Trim", "IndigoD", 6, 60, 71, 24, 14); flatiron(); modern("ModernTeal", "ConcL", "GlassT", "GlassTM", "Conc", 3); modern("ModernBlue", "Cream", "GlassN", "GlassM", "TrimD", 4, 48, 5)
def towers():
    tower("SkyDeco", "FarC", "Trim", "GlassGM", 70, 70, [(1, 150), (.76, 90), (.52, 60)], 1, "spire"); tower("SkyBlue", "GlassM", "ConcL", "GlassL", 64, 64, [(1, 300)], 2, "slope"); tower("SkyBrick", "BrickClayL", "Trim", "GlassN", 74, 60, [(1, 170), (.7, 60)], 3, "tank")
    tower("SkyTeal", "GlassT", "ConcL", "GlassTL", 58, 70, [(1, 220), (.8, 60)], 4); tower("SkyRose", "Rose", "Cream", "GlassV", 66, 66, [(1, 120), (.8, 80), (.6, 50)], 5, "spire"); tower("SkyViolet", "GlassV", "ConcL", "GlassVL", 60, 60, [(1, 250), (.7, 40)], 6)
    tower("MidTan", "BrickTan", "Trim", "GlassN", 64, 56, [(1, 96), (.7, 26)], 7, "tank"); tower("MidRed", "BrickRedL", "Trim", "GlassN", 58, 56, [(1, 84)], 8, "tank"); tower("MidGlass", "GlassM", "ConcL", "GlassL", 66, 56, [(1, 116)], 9); tower("MidCream", "Stucco", "Cream", "GlassGM", 60, 56, [(1, 78), (.72, 36)], 10)
