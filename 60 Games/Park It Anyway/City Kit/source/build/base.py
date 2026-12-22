# City kit base: fast box/quad builder on top of the Sky Garden mesh toolkit (lib.py).
# Assets face -Y (Roblox +Z), z=0 at the ground, origin at the middle of the footprint.
# One mesh object per colour, "<Asset>__<Colour>" (or "<Asset>-<n>__<Colour>" when split under Roblox's triangle limit).
import sys, os, math, random
SG = os.path.expanduser(r"~\oblah\60 Games\Park It Anyway\Sky Garden\source\build")
if SG not in sys.path: sys.path.insert(0, SG)
from lib import *
import lib
P = "SmoothPlastic"
PAL.update({k: (v, P, 0, 0) for k, v in {
    "BrickRed": "B4513C", "BrickRedD": "96402F", "BrickRedL": "C96A50", "BrickTan": "DDB47E", "BrickTanD": "C39A66", "BrickTanL": "EBC896",
    "BrickPlum": "8E4A4F", "BrickPlumD": "733B42", "BrickPlumL": "A65F62", "BrickClay": "C98A62", "BrickClayD": "AE724D", "BrickClayL": "DBA27A",
    "Stucco": "F0DFC0", "StuccoD": "D8C3A0", "Rose": "D98C7C", "RoseD": "BD7265", "RoseL": "E8A595", "Sage": "8FA98A", "SageD": "748D70", "SageL": "A8BFA0",
    "Trim": "F6EBD6", "TrimD": "D9C9AC", "Slate": "46566B", "SlateD": "334153", "Iron": "2A3442", "IronL": "44536A",
    "Tar": "5D6270", "TarL": "767C8C", "Conc": "C9CBD0", "ConcD": "A6A9B2", "ConcL": "E2E3E4", "Steel": "8FA0B4", "SteelD": "66778D",
    "Green": "1F6A50", "GreenD": "164C3B", "GreenL": "36906E", "Gold": "F0B23C", "Cherry": "C8393B", "CherryD": "9C2A30", "Cream": "FBEBCB",
    "Indigo": "35356A", "IndigoD": "25264E", "Peach": "FF8F5E", "Teal": "27909A", "TealD": "1B6E78", "Aqua": "9FE3DC", "Blush": "F4B6B0",
    "PaneA": "2E4766", "PaneB": "4F7396", "PaneC": "86ADC6", "Blind": "E6D8BC", "Curtain": "E9A79A", "ShopBack": "7A5240", "Tile": "EDE3D2", "TileD": "C9B99E",
    "Plank": "A9713F", "PlankD": "7E522D", "PlankL": "C98D55", "Veg": "5E9E45", "Tomato": "DB4232", "Orange": "F28A2B", "Lemon": "FFD43F", "Grape": "7A4A93", "Milk": "F3F6F7",
    "Copper": "C9743C", "Machine": "E9EEF0", "MachineD": "B7C2C8", "Leafy": "5A9A4C", "LeafyD": "3F7A40", "LeafyL": "86BE5E", "Blossom": "FFB6CF", "BlossomD": "EE86AE", "BlossomL": "FFD6E3", "Trunk": "7B5136", "TrunkD": "5E3C28",
    "TrainO": "F2702A", "TrainOD": "CC551B", "TrainC": "FFF1D8", "TrainS": "C7D2DA", "TrainSD": "93A2AE", "TrainK": "202C3D", "Rubber": "2A2A30", "Haz": "FFC62E",
    "Beam": "3F7F95", "BeamD": "2D6277", "BeamL": "62A3B5", "PierC": "D8D2C4", "PierD": "B5AD9C", "Rust": "9A6A4C", "Gravel": "8B8578",
    "GlassN": "2F5F86", "GlassM": "4A86AE", "GlassL": "86BBD3", "GlassT": "2E7F86", "GlassTM": "4FA7A6", "GlassTL": "8FD0C6", "GlassV": "554C86", "GlassVM": "7A70B0", "GlassVL": "A9A0D4", "GlassG": "9A6B3E", "GlassGM": "C08E55", "GlassGL": "E2BD84",
    "FarA": "C9A98C", "FarAD": "AE8E72", "FarB": "9CB4C8", "FarBD": "7F9AB2", "FarC": "D9C3A5", "FarCD": "BDA688", "FarD": "8A8FB5", "FarDD": "6F749B",
    "SigY": "F5B921", "SigK": "23262E", "Asphalt": "3C4151", "WallCream": "EBD9B8", "WallCreamD": "CDB48C", "ToolRed": "D5412F",
}.items()})
PAL.update({
    "CityGlow": ("FFD98C", "Neon", 0, 0), "ShopLight": ("FFE2AE", "Neon", 0, 0), "NeonPink": ("FF6FA8", "Neon", 0, 0), "NeonTeal": ("5FE9DC", "Neon", 0, 0), "NeonGold": ("FFC95A", "Neon", 0, 0),
    "Beacon": ("FF4F42", "Neon", 0, 0), "SigR": ("FF4B3E", "Neon", 0, 0), "SigA": ("7A5A1E", P, 0, 0), "SigG": ("1F5B45", P, 0, 0), "TrainLamp": ("FFF3D2", "Neon", 0, 0),
    "ShopGlass": ("CFEAF2", "Glass", .78, .04), "TrainGlass": ("8FC7DA", "Glass", .45, .06), "Chrome": ("D5DCE4", "Metal", 0, .18), "Marker": ("FF00FF", P, 0, 0),
})
OUT = []
F6 = {"f": (0, 1, 5, 4), "r": (1, 2, 6, 5), "b": (2, 3, 7, 6), "l": (3, 0, 4, 7), "d": (3, 2, 1, 0), "t": (4, 5, 6, 7)}
class Kit(Asset):
    """Asset plus a raw quad store: r() boxes cost 2 tris a side and can skip hidden sides."""
    def __init__(self, n):
        n = n.replace(".", "-"); super().__init__(n); self.raw = {}; OUT.append(n) if n not in OUT else None
    def poly(self, col, pts, M=None):
        assert col in PAL, col
        m = self.M @ M if M else self.M; V, F = self.raw.setdefault(col, ([], [])); i = len(V)
        V.extend(m @ Vector(p) for p in pts); F.append(tuple(range(i, i + len(pts))))
    def r(self, col, c, s, M=None, skip=""):
        x, y, z = c; a, b, h = s[0]/2, s[1]/2, s[2]/2; self.hexa(col, [(x-a, y-b, z-h), (x+a, y-b, z-h), (x+a, y+b, z-h), (x-a, y+b, z-h), (x-a, y-b, z+h), (x+a, y-b, z+h), (x+a, y+b, z+h), (x-a, y+b, z+h)], M, skip)
    def hexa(self, col, p, M=None, skip=""):
        assert col in PAL, col
        m = self.M @ M if M else self.M; V, F = self.raw.setdefault(col, ([], [])); i = len(V); V.extend(m @ Vector(q) for q in p)
        for k, f in F6.items():
            if k not in skip: F.append(tuple(i + j for j in f))
    def w(self, col, x, z, sx, sz, d, M, y=0.0, skip="b"):
        """Box stuck on a wall: outward is -Y, d deep, starting y out from the wall."""
        self.r(col, (x, -y - d/2, z), (sx, d, sz), M, skip)
    def finish(self, smooth=32, limit=16000):
        for col, (V, F) in self.raw.items():
            me = bpy.data.meshes.new("raw"); me.from_pydata(V, [], F)
            if col not in self.parts: self.parts[col] = bmesh.new()
            self.parts[col].from_mesh(me); bpy.data.meshes.remove(me)
        self.raw = {}; old = bpy.data.collections.get(self.name)
        if old:
            for o in list(old.objects): m = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
        col = old or bpy.data.collections.new(self.name); L = bpy.data.collections.get("Library") or bpy.data.collections.new("Library")
        if L.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(L)
        if col.name not in L.children: L.children.link(col)
        tot = 0; big = 0
        for c, bm in self.parts.items():
            bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); me = bpy.data.meshes.new("t"); bm.to_mesh(me); bm.free()
            fs = [tuple(p.vertices) for p in me.polygons]; vs = [v.co.copy() for v in me.vertices]; bpy.data.meshes.remove(me); parts = [[]]; n = 0
            fs.sort(key=lambda f: sum(vs[i].z for i in f)/len(f)) if sum(len(f) - 2 for f in fs) > limit else None
            for f in fs:
                if n > limit: parts.append([]); n = 0
                parts[-1].append(f); n += len(f) - 2
            for k, q in enumerate(parts):
                ids = {}; nv = []; nf = []
                for f in q:
                    t = []
                    for i in f:
                        if i not in ids: ids[i] = len(nv); nv.append(vs[i])
                        t.append(ids[i])
                    nf.append(t)
                nm = f"{self.name}__{c}" if len(parts) == 1 else f"{self.name}-{k+1}__{c}"; m = bpy.data.meshes.new(nm); m.from_pydata(nv, [], nf); m.validate(); m.update()
                m.shade_smooth(); m.set_sharp_from_angle(angle=math.radians(smooth)); m.materials.append(material(c)); o = bpy.data.objects.new(nm, m); assert "." not in o.name, o.name; col.objects.link(o)
                t = sum(len(f) - 2 for f in nf); tot += t; big = max(big, t)
        self.parts = {}; print(f"{self.name}: {tot} tris, {len(col.objects)} meshes, biggest {big}"); return col

def marker(n="Origin.Mark"):
    a = Kit(n); a.r("Marker", (0, 0, 0), (1, 1, 1)); a.finish()
def export(path, names):
    lc = bpy.context.view_layer.layer_collection.children["Library"]; lc.exclude = False
    for ch in lc.children: ch.exclude = ch.name not in names
    bpy.context.view_layer.update(); bpy.ops.object.select_all(action='DESELECT'); t = 0
    for n in names:
        for o in bpy.data.collections[n].objects: o.location = (0, 0, 0); o.select_set(True); t += sum(len(p.vertices) - 2 for p in o.data.polygons)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_materials='EXPORT', export_cameras=False, export_lights=False, export_animations=False)
    return t, os.path.getsize(path)
def place(items):
    """Preview only: {name: (x, y)}; hides everything else."""
    lc = bpy.context.view_layer.layer_collection.children["Library"]; lc.exclude = False
    for ch in lc.children: ch.exclude = ch.name not in items
    for n, (x, y) in items.items():
        for o in bpy.data.collections[n].objects: o.location = (x, y, 0)

# ---------------------------------------------------------------- shared facade pieces
def pane(rnd, lit=.22):
    k = rnd.random(); return "CityGlow" if k < lit else ("PaneA" if k < lit + .4 else ("PaneB" if k < .9 else "PaneC"))
def bricks(a, M, x0, x1, z0, z1, cols, rnd, n):
    """Loose clusters of proud bricks, so a wall reads as brick without a texture."""
    for _ in range(n):
        x, z = rnd.uniform(x0 + 1, x1 - 2.4), rnd.uniform(z0 + .6, z1 - 1.4); c = rnd.choice(cols)
        for k in range(rnd.randint(2, 4)): a.w(c, x + (k % 2)*.78 + (k//2)*.4 + .5, z + (k//2)*.5, .7, .36, .045, M)
def window(a, M, x, z, w, h, trim, frame, rnd, head="flat", extra=.0, lit=.22, cross=True, sill=True):
    """Framed sash: pane sits back inside a proud surround. z is the sill height."""
    c = z + h/2
    for s in (-1, 1): a.w(trim, x + s*(w/2 + .22), c, .44, h + .2, .34, M)
    a.poly(pane(rnd, lit), [(x - w/2, -.1, z), (x + w/2, -.1, z), (x + w/2, -.1, z + h), (x - w/2, -.1, z + h)], M)
    if rnd.random() < .3: q = rnd.uniform(.2, .55)*h; a.w(rnd.choice(["Blind", "Blind", "Curtain"]), x, z + h - q/2, w - .15, q, .05, M, .1, "bd")
    for s in (-1, 1): a.w(frame, x + s*(w/2 - .1), c, .2, h, .2, M, .05)
    a.w(frame, x, z + h*.52, w, .26, .24, M, .05); a.w(frame, x, z + h - .1, w, .2, .2, M, .05)
    if cross: a.w(frame, x, z + h*.76, .16, h*.48, .16, M, .05)
    if sill: a.w(trim, x, z - .2, w + 1.3, .42, .95, M); a.w(trim, x - w*.36, z - .62, .4, .45, .5, M); a.w(trim, x + w*.36, z - .62, .4, .45, .5, M)
    t = z + h
    if head == "flat": a.w(trim, x, t + .35, w + 1.2, .7, .5, M); a.w(trim, x, t + .8, w + 1.5, .22, .75, M)
    elif head == "key": a.w(trim, x, t + .4, w + 1.0, .8, .42, M); a.w(trim, x, t + .55, .8, 1.25, .72, M)
    elif head == "ped":
        a.w(trim, x, t + .3, w + 1.4, .5, .6, M); a.poly(trim, [(x - w/2 - .8, -.6, t + .55), (x + w/2 + .8, -.6, t + .55), (x, -.6, t + 1.75)], M)
        for s in (-1, 1): p = [(x + s*(w/2 + .8), -.6, t + .55), (x, -.6, t + 1.75), (x, 0, t + 1.75), (x + s*(w/2 + .8), 0, t + .55)]; a.poly(trim, p if s > 0 else p[::-1], M)
    elif head == "arch":
        n = 7; pts = [(x + (w/2)*math.cos(math.pi*i/n), t + (w*.36)*math.sin(math.pi*i/n)) for i in range(n + 1)]; a.poly("PaneB", [(p, -.1, q) for p, q in pts], M)
        for i in range(n):
            u, v = math.pi*i/n + .03, math.pi*(i + 1)/n - .03; R = lambda k, g: (x + (w/2 + g)*math.cos(k), t + (w*.36 + g)*math.sin(k)); g = .75 if i != n//2 else 1.15; d = .42 if i != n//2 else .7
            q = [R(u, .0), R(u, g), R(v, g), R(v, .0)]; a.poly(trim, [(p, -d, k) for p, k in q], M)
            for j in range(4): e, f = q[j], q[(j + 1) % 4]; a.poly(trim, [(e[0], 0, e[1]), (f[0], 0, f[1]), (f[0], -d, f[1]), (e[0], -d, e[1])][::-1], M)
    k = rnd.random()
    if k < extra*.4:
        a.w("Conc", x, z + .85, 2.7, 1.6, 1.7, M); 
        for i in range(4): a.w("ConcD", x, z + .4 + i*.32, 2.3, .13, .08, M, 1.7)
        a.w("Iron", x, z - .1, 2.2, .14, 1.5, M)
    elif k < extra: planter_box(a, M, x, z - .1, w + .3, rnd)
def planter_box(a, M, x, z, w, rnd):
    a.w("Plank", x, z + .45, w, .9, 1.1, M, .3); a.w("PlankD", x, z + .85, w + .16, .16, 1.24, M, .24)
    n = max(3, int(w/1.05))
    for i in range(n):
        q = x - w/2 + (i + .5)*w/n; h = rnd.uniform(.7, 1.25); a.hexa(rnd.choice(["Leafy", "LeafyD", "LeafyL"]), [(q + sx*.55*k, -.85 + sy*.5*k, zz) for zz, k in ((z + .8, .9), (z + .9 + h, .7)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], M, "d")
        if rnd.random() < .6: a.w(rnd.choice(["BlossomD", "Lemon", "Tomato", "Blossom"]), q + rnd.uniform(-.2, .2), z + .75 + h*.7, .34, .34, .3, M, 1.15, "")
def cornice(a, M, L, z, trim, dark, k=1.0, step=2.2, out=1):
    """Bracketed crown. out scales how far it hangs."""
    for h, t, d in ((0, .5, .7), (2.2, .45, 1.5), (2.65, .55, 2.1), (3.2, .35, 1.7)): a.w(trim if h < 3 else dark, 0, z + (h + t/2)*k, L + 2*d*k*out, t*k, d*k*out, M)
    a.w(dark, 0, z + 1.35*k, L + .3, 1.7*k, .22, M); n = max(2, int(L/step))
    for i in range(n + 1):
        x = -L/2 + .5 + (L - 1)*i/n; a.hexa(trim, [(x - .3, -.25*k, z + .55*k), (x + .3, -.25*k, z + .55*k), (x + .3, 0, z + .55*k), (x - .3, 0, z + .55*k), (x - .3, -1.35*k, z + 2.2*k), (x + .3, -1.35*k, z + 2.2*k), (x + .3, 0, z + 2.2*k), (x - .3, 0, z + 2.2*k)], M, "bt")
def quoins(a, M, L, z0, z1, trim):
    n = int((z1 - z0)/1.7)
    for i in range(n):
        for s in (-1, 1): q = 1.9 if i % 2 else 1.25; a.w(trim, s*(L/2 - q/2 + .12), z0 + (i + .5)*(z1 - z0)/n, q + .24, (z1 - z0)/n - .22, .26, M)
def awning(a, M, x, w, z, d, drop, c1, c2, stripe=1.9, tail=1.1):
    """Striped canvas with a scalloped edge."""
    n = max(3, round(w/stripe)); n += 1 - n % 2; s = w/n
    for i in range(n):
        u, v = x - w/2 + i*s, x - w/2 + (i + 1)*s; c = c1 if i % 2 == 0 else c2; zf = z - drop
        a.poly(c, [(u, -d, zf), (v, -d, zf), (v, 0, z), (u, 0, z)], M); a.poly(c, [(u, -.02, z - .14), (v, -.02, z - .14), (v, -d + .1, zf - .14), (u, -d + .1, zf - .14)], M)
        e = [(v, zf), (u, zf), (u, zf - tail*.55), (u + s*.18, zf - tail*.86), (u + s*.5, zf - tail), (u + s*.82, zf - tail*.86), (v, zf - tail*.55)]
        a.poly(c, [(p, -d, q) for p, q in e], M); a.poly(c, [(p, -d + .1, q) for p, q in e[::-1]], M)
    for s_ in (-1, 1):
        q = x + s_*w/2; t = [(q, 0, z), (q, -d, z - drop), (q, -d, z - drop - tail*.55), (q, 0, z - .5)]; a.poly(c1, t, M); a.poly(c1, t[::-1], M); a.tube("Iron", [M @ Vector((q - s_*.2, 0, z - drop - .9)), M @ Vector((q - s_*.2, -d + .2, z - drop - .1))], .08, 5)
def gooseneck(a, M, x, z, col="Iron"):
    a.tube(col, [M @ Vector(p) for p in ((x, 0, z), (x, -.8, z + .7), (x, -1.9, z + .75), (x, -2.4, z + .2))], .09, 5); a.lathe(col, [(.78, 0), (.62, .3), (.2, .62), (.12, .8)], 10, M @ T(x, -2.45, z - .55)); a.lathe("ShopLight", [(0, -.12), (.42, -.02), (.5, .06)], 10, M @ T(x, -2.45, z - .55))
def letters(a, M, x, z, txt, size, face, back=None, depth=.4, y=0, maxw=None):
    n = len(a.parts.get(face, bmesh.new()).verts) if False else 0; 
    if maxw: size = min(size, maxw/(max(len(l) for l in txt.split("\n"))*.66))
    a.text(face, txt, size, depth, M @ T(x, -y - depth/2, z), spacing=1.04)
    if back: a.text(back, txt, size, depth*.6, M @ T(x + .13, -y - .1, z - .13), spacing=1.04, bevel=.05)
def rooftop(a, w, d, z, rnd, tank=False, stair=True, wall="TarL", units=3, trimc="Conc", ph=2.2):
    """Tar roof inside a parapet, with the clutter real roofs carry."""
    a.r("Tar", (0, 0, z + .15), (w - 1, d - 1, .3), skip="d")
    for s in (-1, 1):
        a.r(wall, (0, s*(d/2 - .4), z + ph/2), (w, .8, ph), skip="d"); a.r(wall, (s*(w/2 - .4), 0, z + ph/2), (.8, d - 1.6, ph), skip="d"); a.r(trimc, (0, s*(d/2 - .4), z + ph + .2), (w + .5, 1.4, .4)); a.r(trimc, (s*(w/2 - .4), 0, z + ph + .2), (1.4, d - .8, .4))
    spots = [(i, j) for i in (-.28, .0, .28) for j in (-.3, .02, .32)]; rnd.shuffle(spots); g = lambda: (lambda p: (p[0]*(w - 8), p[1]*(d - 8)))(spots.pop()) if spots else (0, 0)
    if tank:
        x, y = g(); z0 = z + 5.4
        for sx in (-1, 1):
            for sy in (-1, 1): a.r("Iron", (x + sx*2.7, y + sy*2.7, z + 2.8), (.45, .45, 5.6)); 
            a.tube("Iron", [(x + sx*2.7, y - 2.7, z + .6), (x + sx*2.7, y + 2.7, z + 5)], .13, 4); a.tube("Iron", [(x - 2.7, y + sx*2.7, z + 5), (x + 2.7, y + sx*2.7, z + .6)], .13, 4)
        a.r("PlankD", (x, y, z0 + .2), (7.4, 7.4, .4)); n = 18
        for i in range(n):
            q = 2*math.pi*i/n; a.r("Plank" if i % 3 else "PlankL", (0, -3.55, z0 + 4.4), (1.2, .4, 8), T(x, y, 0, math.degrees(q)), "b")
        a.lathe("PlankD", [(3.5, z0 + .4), (3.5, z0 + 8.4)], 18, T(x, y, 0)); a.lathe("SlateD", [(4.3, z0 + 8.4), (4.3, z0 + 8.7), (.3, z0 + 11.4), (0, z0 + 11.9)], 18, T(x, y, 0))
        for k in (1.6, 4.2, 6.8): a.lathe("Iron", [(3.86, z0 + k), (3.86, z0 + k + .28)], 18, T(x, y, 0))
        a.tube("Iron", [(x + 3.9, y, z + .3), (x + 3.9, y, z0 + 8)], .12, 5)
    if stair:
        x, y = g(); a.r(wall, (x, y, z + 3.6), (9, 8, 7), skip="d"); a.r(trimc, (x, y, z + 7.3), (10, 9, .5)); a.r("Iron", (x, y - 4.05, z + 2.9), (3, .2, 5.4)); a.r("ShopLight", (x, y - 4.2, z + 6.1), (.9, .4, .4)); a.r("Chrome", (x + 1, y - 4.2, z + 2.7), (.16, .2, .5))
    for i in range(units):
        x, y = g(); a.r("Conc", (x, y, z + 1.9), (5, 4, 2.8), skip="d"); a.r("ConcD", (x, y, z + .4), (5.4, 4.4, .4)); a.lathe("Iron", [(1.45, z + 3.3), (1.45, z + 3.55), (.4, z + 3.55), (.4, z + 3.7), (0, z + 3.7)], 14, T(x, y, 0))
        for k in range(5): a.r("ConcD", (x, y - 2.05, z + 1 + k*.42), (4.2, .12, .16)); 
        if i == 0: a.tube("Steel", [(x + 2.5, y, z + 1.6), (x + 4.4, y, z + 1.6), (x + 4.4, y + 5, z + 1.6)], .5, 8)
    for i in range(4): x, y = rnd.uniform(-w*.42, w*.42), rnd.uniform(-d*.42, d*.42); a.lathe("Steel", [(.3, z), (.3, z + 1.6), (.62, z + 1.7), (.62, z + 2.1), (0, z + 2.5)], 8, T(x, y, 0))
    x, y = rnd.uniform(-w*.3, w*.3), rnd.uniform(-d*.3, d*.3); a.tube("Iron", [(x, y, z), (x, y, z + 9)], .1, 5)
    for k in range(4): a.r("Iron", (x, y, z + 6 + k*.8), (2.6 - k*.45, .09, .09))
