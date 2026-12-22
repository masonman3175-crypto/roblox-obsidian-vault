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
def shopfront(a, M, L, h, frame, doorx, rnd, doorw=5, glow=True, blade=True):
    """Big calm panes between piers, bulkhead below, lit strip above."""
    a.w(frame, 0, h/2, L, h, .7, M); xs = [(-L/2 + 1.2, doorx - doorw/2 - .8), (doorx + doorw/2 + .8, L/2 - 1.2)]
    for x0, x1 in xs:
        if x1 - x0 < 3: continue
        n = max(1, round((x1 - x0)/11)); s = (x1 - x0)/n
        for i in range(n):
            x = x0 + (i + .5)*s; a.w2("PaneB", x, h*.52, s - 1, h*.68, M, .82); a.w2("CityGlow" if glow else "PaneC", x, h*.79, s - 1, h*.14, M, .92)
            a.poly("PaneC", [(x - s*.36, -.9, h*.34), (x - s*.05, -.9, h*.7), (x + s*.13, -.9, h*.7), (x - s*.36, -.9, h*.2)], M)
    a.w2("PaneA", doorx, h*.42, doorw, h*.84, M, .82); a.w2("PaneB", doorx, h*.48, doorw - 1.4, h*.62, M, .92); a.w2("Gold", doorx + doorw*.3, h*.4, .3, 1.6, M, 1.0)
    if blade: a.r(frame, (-L/2 + 2.4, -2.9, h + 5.4), (.7, 4.4, 5.4), M); [a.poly("CityGlow", [(-L/2 + 2.4 + q*.4, -2.9 - q*1.7, h + 3.4), (-L/2 + 2.4 + q*.4, -2.9 + q*1.7, h + 3.4), (-L/2 + 2.4 + q*.4, -2.9 + q*1.7, h + 7.4), (-L/2 + 2.4 + q*.4, -2.9 - q*1.7, h + 7.4)], M) for q in (-1, 1)]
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
def backs(a, w, z0, fl, fh, rnd, n=3, d=D):
    S = sides(w, d); flat(a, *S["b"], z0, fl, fh, n, 3.4, 5.6, rnd, .15)
    for s in "lr": flat(a, *S[s], z0, fl, fh, 3, 3.4, 5.6, rnd, .15)
def brownstone(n, wall, dark, trim, doorc, seed, bay=False, w=28, fl=3, top="flat"):
    r = random.Random(seed); a = Lite(n); fh = 13; g = 14; h = g + fl*fh; shell(a, wall, w, h); S = sides(w, D); M, L = S["f"]
    a.w(dark, 0, 2.6, w, 5.2, .5, M); door(a, M, -w*.27, 4.6, 9, doorc, trim, 5.2); stoop(a, M, -w*.27, dark)
    for x in (w*.08, w*.34): win(a, M, x, 6.4, 4.4, 6.6, trim, r, .35)
    a.w(trim, 0, g + .3, w + .6, 1.1, .8, M)
    if bay:
        x = w*.19; a.prism(wall, [(x - 7.5, -D/2), (x + 7.5, -D/2), (x + 4.6, -D/2 - 3.4), (x - 4.6, -D/2 - 3.4)], g + 1, h - 1.5, 0); a.prism(trim, [(x - 8.3, -D/2), (x + 8.3, -D/2), (x + 5.2, -D/2 - 4.2), (x - 5.2, -D/2 - 4.2)], h - 2.5, h - 1, 0)
        for f in range(fl): win(a, T(x, -D/2 - 3.4, 0), 0, g + f*fh + 2.6, 5.6, 7.6, trim, r, .3); win(a, M, -w*.32, g + f*fh + 2.6, 4.2, 7.6, trim, r, .2)
    else: grid(a, M, L, g, fl, fh, 3, 4.6, 7.6, trim, r, .22, None)
    backs(a, w, g, fl, fh, r)
    if top == "mansard":
        a.loft("Slate", [(h + 2.2, [(-w/2, -D/2), (w/2, -D/2), (w/2, D/2), (-w/2, D/2)]), (h + 11, [(-w/2 + 2.6, -D/2 + 4), (w/2 - 2.6, -D/2 + 4), (w/2 - 2.6, D/2 - 4), (-w/2 + 2.6, D/2 - 4)])]); a.r(trim, (0, 0, h + 1.1), (w + 2, D + 2, 2.2))
        for x in (-w*.24, w*.24): a.r(trim, (x, -D/2 + 2, h + 6), (6, 5, 7), skip="d"); a.w2("PaneB", x, h + 6, 3.8, 4.8, M, -.45 + .5 + .02)
    elif top == "step":
        cornice(a, w, D, h, trim, dark, .7); a.r(wall, (0, -D/2 + 1, h + 4), (w*.62, 2, 5)); a.r(trim, (0, -D/2 + 1, h + 6.9), (w*.68, 2.8, 1)); roof(a, w, D, h + 2, "box", r)
    else: cornice(a, w, D, h, trim, dark); roof(a, w, D, h + 2.8, {0: "hut", 1: "box", 2: "garden"}[seed % 3], r, wall)
    a.finish()
def tenement(n, wall, dark, trim, aw1, aw2, sign, seed, w=38, fl=5, rf="tank"):
    r = random.Random(seed); a = Lite(n); fh = 12; g = 14; h = g + fl*fh; shell(a, wall, w, h); S = sides(w, D); M, L = S["f"]
    shopfront(a, M, w, g - 1, dark, 0, r); canopy(a, M, w*.86, g - .4, 5.5, aw1, aw2); board(a, M, g + 1.6, w, 3.6, dark, trim, sign, 2.6); grid(a, M, L, g + 3, fl, fh - .5, 4, 4.4, 7, trim, r, .2); backs(a, w, g, fl, fh, r, 4)
    # fire escape: a deck per floor and one ladder zigzag
    for f in range(1, fl):
        z = g + 3 + f*(fh - .5) - .9; a.r("Iron", (0, -D/2 - 2.4, z), (w*.5, 4, .35)); a.r("Iron", (0, -D/2 - 4.3, z + 2.8), (w*.5, .25, .3)); [a.r("Iron", (q*w*.25, -D/2 - 4.3, z + 1.4), (.3, .3, 2.8), skip="td") for q in (-1, 0, 1)]
        if f < fl - 1: s = 1 if f % 2 else -1; z1 = z + fh - .5; a.hexa("Iron", [(-s*6 - .8, -D/2 - 3.2, z), (-s*6 + .8, -D/2 - 3.2, z), (-s*6 + .8, -D/2 - 1.6, z), (-s*6 - .8, -D/2 - 1.6, z), (s*4 - .8, -D/2 - 3.2, z1), (s*4 + .8, -D/2 - 3.2, z1), (s*4 + .8, -D/2 - 1.6, z1), (s*4 - .8, -D/2 - 1.6, z1)], None, "td")
    cornice(a, w, D, h, trim, dark, 1.2); roof(a, w, D, h + 3.4, rf, r, wall); a.finish()
def castiron(n, wall, trim, dark, sign, seed, w=60, fl=4):
    r = random.Random(seed); a = Lite(n); fh = 15; g = 17; h = g + fl*fh; shell(a, wall, w, h); S = sides(w, D); M, L = S["f"]; k = 5
    shopfront(a, M, w, g - 1, dark, -w*.2, r, 6); board(a, M, g + .8, w + .6, 3.8, dark, "Gold", sign, 2.8)
    for f in range(fl):
        z = g + 3 + f*(fh - .4)
        for i in range(k):
            x = -w/2 + (i + .5)*w/k; a.w2(glass(r, .25), x, z + 5.6, 8.4, 9, M, .16); a.w2("PaneC", x - 1.6, z + 6, 1.4, 7, M, .26); a.w2(trim, x, z + 5.4, .5, 9, M, .36)
        a.w(trim, 0, z + 11.9, w + 1, 1.7, 1.6, M)
    for i in range(k + 1): a.w(trim, -w/2 + .9 + i*(w - 1.8)/k, (g + h)/2 + 1, 2.0, h - g - 2, 1.1, M)
    backs(a, w, g, fl, fh, r, 5); cornice(a, w, D, h, trim, dark, 1.4); roof(a, w, D, h + 4, "hut", r, wall); a.finish()
def firehouse():
    r = random.Random(3); a = Lite("Firehouse"); w = 36; h = 48; shell(a, "BrickRed", w, h); S = sides(w, D); M, L = S["f"]
    a.w("Trim", 0, 9, 24, 18, .8, M); a.w2("Cherry", 0, 8, 19, 16, M, .9); [a.w2("CherryD", 0, 3 + k*4, 19, .5, M, 1.0) for k in range(4)]; [a.w2("PaneB", x, 13, 4.4, 2.8, M, 1.0) for x in (-6, 0, 6)]
    board(a, M, 21, 30, 4.4, "Trim", "CherryD", "ENGINE 7", 3.2); grid(a, M, L, 25, 2, 11, 3, 5, 6.4, "Trim", r, .2); backs(a, w, 12, 3, 12, r)
    cornice(a, w, D, h, "Trim", "BrickRedD"); a.r("BrickRed", (0, -D/2 + 1.2, h + 6), (13, 2.4, 7)); a.r("Trim", (0, -D/2 + 1.2, h + 10), (15, 3.4, 1.2)); a.lathe("Gold", [(2.4, 0), (2.4, .5), (0, .5)], 12, M @ T(0, .1, h + 6, rx=90)); a.say("CherryD", 0, h + 6, "7", 3, M, .45)
    roof(a, w, D, h + 2.8, "box", r); a.finish()
def theatre():
    r = random.Random(8); a = Lite("Theatre"); w = 60; h = 54; shell(a, "Rose", w, h); S = sides(w, D); M, L = S["f"]
    shopfront(a, M, w, 13, "IndigoD", 0, r, 16); a.r("Cherry", (0, -D/2 - 6, 16.4), (46, 12, 5.4)); a.r("CityGlow", (0, -D/2 - 6, 13.55), (44, 11, .3), skip="t"); a.r("Gold", (0, -D/2 - 6, 19.4), (47, 13, .7))
    a.w2("Cream", 0, 16.4, 42, 4, M, 12.12); a.say("CherryD", 0, 16.4, "LATE SHOW TONIGHT", 3, M, 12.25, 40)
    a.r("Cherry", (0, -D/2 - 2.6, 43), (8.4, 4.4, 42)); a.r("Gold", (0, -D/2 - 2.6, 64.6), (10, 5.4, 1.2)); a.r("Gold", (0, -D/2 - 2.6, 21.8), (10, 5.4, 1.2))
    for i, c in enumerate("PALACE"): a.say("NeonGold", 0, 59.5 - i*6.6, c, 6.4, M, 4.9)
    for s in (-1, 1): [a.w("Trim", s*(12 + k*7), 36, 2.4, 28, 1, M) for k in range(3)]; [a.w2("PaneA", s*(15.5 + k*7), 36, 3.6, 24, M, .16) for k in range(2)]
    backs(a, w, 14, 3, 12, r, 4); cornice(a, w, D, h, "Trim", "RoseD", 1.4); roof(a, w, D, h + 4, "box", r); a.finish()
def shop(n, wall, dark, trim, aw1, aw2, sign, seed, topper, w=44, fl=2, h0=15):
    r = random.Random(seed); a = Lite(n); fh = 12; h = h0 + 4 + fl*fh; shell(a, wall, w, h); S = sides(w, D); M, L = S["f"]
    shopfront(a, M, w, h0 - 1, dark, w*.24, r); canopy(a, M, w*.94, h0 + .3, 7, aw1, aw2, 7, 3); board(a, M, h0 + 2.6, w + .6, 5, dark, trim, sign, 4.2)
    grid(a, M, L, h0 + 5, fl, fh - .4, 4, 5, 6.8, trim, r, .25); backs(a, w, h0, fl, fh, r, 4); cornice(a, w, D, h, trim, dark, .9); z = h + 2.5; roof(a, w, D, z, "hut", r, wall); y = -D/2 + 7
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
    shopfront(a, M, w*.98, 15, dark, 0, r, 8); canopy(a, M, 16, 17, 9, dark, dark, 1, 1.4); a.r(trim, (0, 0, g + .6), (w + 2, D + 2, 1.4)); n1 = int((h1 - g)/13)
    Q = sides(w - 1, D - 1); grid(a, *Q["f"], g + 2, n1, 12.6, 5, 5, 7.6, trim, r, .2); [flat(a, *Q[s], g + 2, n1, 12.6, 3 if s != "b" else 5, 4.6, 7.4, r, .2) for s in "lrb"]
    a.r(trim, (0, 0, h1 + .7), (w + 1.6, D + 1.6, 1.8)); w2, d2 = w*.68, D*.7; a.r(wall, (0, 2, h1 + h2/2), (w2, d2, h2), skip="d"); a.r(trim, (0, 2, h1 + h2 + .7), (w2 + 2, d2 + 2, 1.6)); Q = {k: (T(0, 2, 0) @ v[0], v[1]) for k, v in sides(w2, d2).items()}
    for s in "flrb": flat(a, *Q[s], h1 + 2, int(h2/12), 12, 3, 4.6, 7.4, r, .3)
    w3, d3 = w*.34, D*.4; a.r(wall, (0, 2, h1 + h2 + h3/2), (w3, d3, h3), skip="d"); a.r(trim, (0, 2, h1 + h2 + h3 + .6), (w3 + 2, d3 + 2, 1.6)); a.loft("Copper" if seed % 2 else "Green", [(h1 + h2 + h3 + 1.4, [(-w3/2, 2 - d3/2), (w3/2, 2 - d3/2), (w3/2, 2 + d3/2), (-w3/2, 2 + d3/2)]), (h1 + h2 + h3 + 13, [(-1.5, .5), (1.5, .5), (1.5, 3.5), (-1.5, 3.5)])]); a.finish()
def flatiron():
    """Wedge: nose toward -Y, 58 deep, tail 54 wide."""
    r = random.Random(5); a = Lite("Flatiron"); H = 118; g = 18; P = [(-3.6, -30), (3.6, -30), (27, 28), (-27, 28)]; big = lambda k: [(x*(1 + k/30), y*(1 + k/30)) for x, y in P]
    a.prism("Trim", P, 0, g, 0); a.prism("BrickTan", big(-.8), g, H, 0); a.prism("Trim", big(1.2), g, g + 2, 0); a.prism("Trim", big(1.0), H - 26, H - 24.4, 0); a.prism("TrimD", big(1), H, H + 1.8, 0); a.prism("Trim", big(3), H + 1.8, H + 4, 0)
    ang = math.degrees(math.atan2(23.4, 58)); L = math.hypot(23.4, 58)
    for s in (-1, 1):
        M = T(s*15.3, -1, 0, s*(90 - ang)); N = T(s*14.9, -1, 0, s*(90 - ang)); shopfront(a, M, L - 2, 14, "GreenD", s*8, r, 5); grid(a, N, L - 3, g + 2, 6, 12.2, 5, 5.4, 7.6, "Trim", r, .22); grid(a, N, L - 3, H - 24, 1, 21, 5, 5.4, 13, "Trim", r, .3)
    B = T(0, 27.3, 0, 180); flat(a, B, 48, g + 2, 7, 13, 5, 4.6, 7.4, r); N = T(0, -29.2, 0); [win(a, N, 0, g + 5 + f*12.2, 3.6, 7.4, "Trim", r, .2) for f in range(6)]; a.finish()
def modern(n, wall, glass1, glass2, trim, seed, w=52, fl=6):
    """Calm glass block with planted terraces."""
    r = random.Random(seed); a = Lite(n); fh = 13; g = 16; S = sides(w, D); M, L = S["f"]; shell(a, trim, w, g); shopfront(a, M, w, 14, "Ink", -w*.2, r, 7); z = g
    for f in range(fl):
        q = 6 if f >= fl - 2 else 0; y = q/2; a.r(glass1 if f % 2 else glass2, (0, y, z + fh/2), (w - 2 - q, D - 2 - q, fh), skip="td"); a.r(wall, (0, y if f != fl - 2 else 0, z + .5), (w + (0 if f <= fl - 2 else -q), D + (0 if f <= fl - 2 else -q), 1.6))
        for i in range(5): a.w2("CityGlow" if r.random() < .3 else "PaneC", -w/2 + q/2 + (i + .5)*(w - q)/5, z + fh/2 + .6, (w - q)/5 - 2.4, fh - 4, T(0, y - (D - 2 - q)/2, 0), .18)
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
    tenement("TenRed", "BrickRed", "GreenD", "Cream", "Green", "Cream", "CORNER DELI", 1); tenement("TenTan", "BrickTan", "Slate", "Cream", "Cherry", "Cream", "NOODLE BAR", 2, 40, 4, "garden"); tenement("TenPlum", "BrickPlum", "IndigoD", "Cream", "Peach", "Cream", "SKATE SHOP", 6, 36, 5, "tank")
    castiron("CastCream", "Stucco", "Cream", "IndigoD", "GRAND STORES", 1); castiron("CastSage", "SageL", "Cream", "GreenD", "PRINT WORKS", 2, 56, 3)
    firehouse(); theatre()
    shop("ShopCafe", "BrickTanL", "GreenD", "Cream", "Green", "Cream", "COFFEE", 1, "cup"); shop("ShopRecords", "BrickPlumL", "IndigoD", "Cream", "Coral", "Cream", "RECORDS", 2, "record"); shop("ShopMarket", "Stucco", "Cherry", "Cream", "Cherry", "Cream", "MARKET", 3, "crate", 46); shop("ShopWash", "Aqua", "TealD", "Cream", "Teal", "Cream", "LAUNDRY", 4, "washer", 40); shop("ShopDonut", "Cream", "RoseD", "Cream", "Rose", "Cream", "DONUTS", 5, "donut", 40)
    prewar("PrewarTan", "BrickTan", "Trim", "GreenD", 5); prewar("PrewarRed", "BrickClay", "Trim", "IndigoD", 6, 60, 71, 24, 14); flatiron(); modern("ModernTeal", "ConcL", "GlassT", "GlassTM", "Conc", 3); modern("ModernBlue", "Cream", "GlassN", "GlassM", "TrimD", 4, 48, 5)
def towers():
    tower("SkyDeco", "FarC", "Trim", "GlassGM", 70, 70, [(1, 150), (.76, 90), (.52, 60)], 1, "spire"); tower("SkyBlue", "GlassM", "ConcL", "GlassL", 64, 64, [(1, 300)], 2, "slope"); tower("SkyBrick", "BrickClayL", "Trim", "GlassN", 74, 60, [(1, 170), (.7, 60)], 3, "tank")
    tower("SkyTeal", "GlassT", "ConcL", "GlassTL", 58, 70, [(1, 220), (.8, 60)], 4); tower("SkyRose", "Rose", "Cream", "GlassV", 66, 66, [(1, 120), (.8, 80), (.6, 50)], 5, "spire"); tower("SkyViolet", "GlassV", "ConcL", "GlassVL", 60, 60, [(1, 250), (.7, 40)], 6)
    tower("MidTan", "BrickTan", "Trim", "GlassN", 64, 56, [(1, 96), (.7, 26)], 7, "tank"); tower("MidRed", "BrickRedL", "Trim", "GlassN", 58, 56, [(1, 84)], 8, "tank"); tower("MidGlass", "GlassM", "ConcL", "GlassL", 66, 56, [(1, 116)], 9); tower("MidCream", "Stucco", "Cream", "GlassGM", 60, 56, [(1, 78), (.72, 36)], 10)
