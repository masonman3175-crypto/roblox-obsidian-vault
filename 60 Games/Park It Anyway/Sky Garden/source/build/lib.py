# Sky Garden mesh toolkit. 1 Blender unit = 1 stud. X right, Y forward (Roblox -Z), Z up.
# Every asset is built around its own bottom-centre origin with its FRONT facing -Y.
# Geometry is separated by palette colour: one mesh object "<Asset>__<Colour>" per colour.
import bpy, bmesh, math, random, json, os
from mathutils import Vector, Matrix, noise

ROOT = r"C:\Users\cases\oblah\60 Games\Park It Anyway\Sky Garden"
FONT = open(r"C:\Users\cases\ParkItAnyway-Assets\_setup\font_path.txt").read().strip()

# name: (sRGB hex, Roblox material, transparency, reflectance)
PAL = {
    "StoneA": ("D3B995", "SmoothPlastic", 0, 0), "StoneB": ("C8AB86", "SmoothPlastic", 0, 0),
    "StoneC": ("D6AF96", "SmoothPlastic", 0, 0), "Grout": ("957A62", "SmoothPlastic", 0, 0),
    "Limestone": ("D5BE9A", "SmoothPlastic", 0, 0), "LimeShade": ("B89D79", "SmoothPlastic", 0, 0),
    "LimeDeep": ("AE9579", "SmoothPlastic", 0, 0), "Terracotta": ("B96F42", "SmoothPlastic", 0, 0),
    "Bronze": ("A8733A", "SmoothPlastic", 0, 0), "BronzeDark": ("5E4128", "SmoothPlastic", 0, 0),
    "Brass": ("D2A24A", "Metal", 0, 0.12), "WindowGlow": ("E08A32", "Neon", 0.1, 0),
    "Glass": ("CFE6EE", "Glass", 0.72, 0.02),
    "Wood": ("B97838", "SmoothPlastic", 0, 0), "WoodLight": ("CC8E50", "SmoothPlastic", 0, 0),
    "WoodDark": ("8E5930", "SmoothPlastic", 0, 0),
    "Bark": ("7A5038", "SmoothPlastic", 0, 0), "BarkDark": ("5C3A2A", "SmoothPlastic", 0, 0),
    "PinkLight": ("FFB3CE", "SmoothPlastic", 0, 0), "Pink": ("F985B0", "SmoothPlastic", 0, 0),
    "PinkDeep": ("E0608F", "SmoothPlastic", 0, 0), "PinkShade": ("C9527F", "SmoothPlastic", 0, 0),
    "White": ("F7E6D4", "SmoothPlastic", 0, 0), "Stamen": ("FFD35C", "SmoothPlastic", 0, 0),
    "Leaf": ("6FA656", "SmoothPlastic", 0, 0), "LeafDark": ("477E45", "SmoothPlastic", 0, 0),
    "LeafLight": ("97C56A", "SmoothPlastic", 0, 0), "Soil": ("5A3F30", "SmoothPlastic", 0, 0),
    "Mint": ("74C4A0", "SmoothPlastic", 0, 0), "MintDeep": ("4BA583", "SmoothPlastic", 0, 0),
    "GreenInset": ("1F4A3F", "SmoothPlastic", 0, 0), "Vanilla": ("F2DDB8", "SmoothPlastic", 0, 0),
    "Coral": ("EE7A6B", "SmoothPlastic", 0, 0), "CoralDeep": ("CC5850", "SmoothPlastic", 0, 0),
    "Plum": ("2B1B36", "SmoothPlastic", 0, 0), "PlumMid": ("4A3056", "SmoothPlastic", 0, 0),
    "Ink": ("23232B", "SmoothPlastic", 0, 0), "InkSoft": ("3A3A44", "SmoothPlastic", 0, 0),
    "Yellow": ("FFC10F", "SmoothPlastic", 0, 0), "YellowDeep": ("DB950A", "SmoothPlastic", 0, 0),
    "Amber": ("FFB347", "Neon", 0, 0), "WarmLight": ("FFDDA0", "Neon", 0, 0),
    "Navy": ("22416F", "SmoothPlastic", 0, 0), "ScreenLine": ("E9F6FF", "Neon", 0.05, 0),
    "ScreenBlue": ("3E7FD0", "SmoothPlastic", 0, 0),
    "Red": ("D9302C", "SmoothPlastic", 0, 0.06), "RedDeep": ("A81F22", "SmoothPlastic", 0, 0),
    "CarGlass": ("20283A", "SmoothPlastic", 0, 0.15), "Tyre": ("26262A", "SmoothPlastic", 0, 0),
    "Rim": ("C9CDD4", "Metal", 0, 0.05), "HeadLamp": ("FFF4D0", "Neon", 0, 0),
    "TailLamp": ("FF4A3A", "Neon", 0, 0),
    "Cyan": ("52D6FF", "Neon", 0, 0), "FxPink": ("FF86DC", "Neon", 0, 0), "FxAmber": ("FFC23D", "Neon", 0, 0),
    "ToyBlue": ("5B9BE6", "SmoothPlastic", 0, 0), "ToyYellow": ("FFD04A", "SmoothPlastic", 0, 0),
    "WindowDark": ("5B4A4E", "SmoothPlastic", 0, 0.12), "BoardInk": ("2E2530", "SmoothPlastic", 0, 0),
    "Marble": ("E8DAC6", "SmoothPlastic", 0, 0), "Rattan": ("9C6A42", "SmoothPlastic", 0, 0),
}

def lin(h):
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i+2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*out, 1)

def material(name):
    m = bpy.data.materials.get("SG_" + name)
    if m: return m
    hx, mat, tr, refl = PAL[name]
    m = bpy.data.materials.new("SG_" + name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs["Base Color"].default_value = lin(hx)
    b.inputs["Roughness"].default_value = 0.35 if mat == "Metal" else 0.75
    b.inputs["Metallic"].default_value = 0.6 if mat == "Metal" else 0
    if mat == "Neon":
        b.inputs["Emission Color"].default_value = lin(hx); b.inputs["Emission Strength"].default_value = 1.2
    if tr > 0.3:
        b.inputs["Alpha"].default_value = 1 - tr
    m.diffuse_color = lin(hx)
    return m

def T(x=0, y=0, z=0, rz=0, rx=0, ry=0, s=1):
    return (Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, 'Z')
            @ Matrix.Rotation(math.radians(ry), 4, 'Y') @ Matrix.Rotation(math.radians(rx), 4, 'X')
            @ Matrix.Scale(s, 4))

# ---------- 2D outlines (CCW) ----------
def rrect(w, d, r, n=6, cx=0, cy=0):
    r = min(r, w/2 - 1e-3, d/2 - 1e-3); pts = []
    for (sx, sy, a0) in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + sx * (w/2 - r) + r * math.cos(a), cy + sy * (d/2 - r) + r * math.sin(a)))
    return pts
def circle(r, n=24, cx=0, cy=0, a0=0):
    return [(cx + r * math.cos(a0 + 2*math.pi*i/n), cy + r * math.sin(a0 + 2*math.pi*i/n)) for i in range(n)]
def arc(r, a, b, n, cx=0, cy=0):
    return [(cx + r * math.cos(math.radians(a + (b-a)*i/n)), cy + r * math.sin(math.radians(a + (b-a)*i/n))) for i in range(n + 1)]
def scale2(pts, sx, sy=None):
    sy = sx if sy is None else sy
    return [(x*sx, y*sy) for x, y in pts]
def area(p):
    return sum(p[i][0]*p[(i+1) % len(p)][1] - p[(i+1) % len(p)][0]*p[i][1] for i in range(len(p))) / 2

class Asset:
    def __init__(self, name):
        self.name, self.parts, self.M = name, {}, Matrix.Identity(4)
    def at(self, *a, **k):
        self.M = T(*a, **k); return self
    def _add(self, col, bm, M=None):
        assert col in PAL, col
        bm.transform(self.M @ (M or Matrix.Identity(4)))
        me = bpy.data.meshes.new("tmp"); bm.to_mesh(me); bm.free()
        if col not in self.parts: self.parts[col] = bmesh.new()
        self.parts[col].from_mesh(me); bpy.data.meshes.remove(me)
    @staticmethod
    def _bevel(bm, off, seg, angle=30):
        if off <= 0: return
        es = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(angle)]
        if es: bmesh.ops.bevel(bm, geom=es, offset=off, segments=seg, profile=0.5, affect='EDGES', clamp_overlap=True)
    def box(self, col, c, s, b=0.08, seg=1, M=None, taper=1):
        bm = bmesh.new(); r = bmesh.ops.create_cube(bm, size=1)
        for v in r['verts']:
            k = taper if v.co.z > 0 else 1
            v.co = Vector((v.co.x*s[0]*k, v.co.y*s[1]*k, v.co.z*s[2]))
        self._bevel(bm, min(b, min(s)*0.45), seg)
        self._add(col, bm, (M or Matrix.Identity(4)) @ Matrix.Translation(c))
    def prism(self, col, pts, z0, z1, b=0.08, seg=1, M=None, angle=30):
        if area(pts) < 0: pts = pts[::-1]
        bm = bmesh.new()
        lo = [bm.verts.new((x, y, z0)) for x, y in pts]; hi = [bm.verts.new((x, y, z1)) for x, y in pts]
        n = len(pts); bm.faces.new(lo[::-1]); bm.faces.new(hi)
        for i in range(n): bm.faces.new((lo[i], lo[(i+1) % n], hi[(i+1) % n], hi[i]))
        self._bevel(bm, b, seg, angle); self._add(col, bm, M)
    def upright(self, col, pts, y0, y1, b=0.08, seg=1, M=None, angle=30):
        """Outline in XZ, extruded along Y from y0 (front) to y1."""
        R = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
        self.prism(col, pts, -y1, -y0, b, seg, (M or Matrix.Identity(4)) @ R, angle)
    def loft(self, col, secs, M=None, cap=True):
        """secs = [(z, pts)], same point count, CCW."""
        bm = bmesh.new(); rows = [[bm.verts.new((x, y, z)) for x, y in p] for z, p in secs]; n = len(rows[0])
        for a, b in zip(rows, rows[1:]):
            for i in range(n): bm.faces.new((a[i], a[(i+1) % n], b[(i+1) % n], b[i]))
        if cap: bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])
        self._add(col, bm, M)
    def lathe(self, col, prof, n=20, M=None):
        """prof = [(r, z)] bottom to top; closes on the axis when r == 0."""
        bm = bmesh.new(); rows = []
        for r, z in prof:
            rows.append([bm.verts.new((0, 0, z))] if r <= 1e-5 else [bm.verts.new((r*math.cos(2*math.pi*i/n), r*math.sin(2*math.pi*i/n), z)) for i in range(n)])
        for a, b in zip(rows, rows[1:]):
            for i in range(n):
                j = (i+1) % n
                if len(a) == 1 and len(b) == 1: continue
                if len(a) == 1: bm.faces.new((a[0], b[j], b[i]))
                elif len(b) == 1: bm.faces.new((a[i], a[j], b[0]))
                else: bm.faces.new((a[i], a[j], b[j], b[i]))
        if len(rows[0]) > 1: bm.faces.new(rows[0][::-1])
        if len(rows[-1]) > 1: bm.faces.new(rows[-1])
        self._add(col, bm, M)
    def tube(self, col, pts, radii, n=8, M=None, closed=False, flat=1.0):
        pts = [Vector(p) for p in pts]
        if not hasattr(radii, "__len__"): radii = [radii]*len(pts)
        bm = bmesh.new(); rows = []; up = Vector((0, 0, 1)); side = None; L = len(pts)
        for i, p in enumerate(pts):
            if closed: t = pts[(i+1) % L] - pts[i-1]
            else: t = pts[min(i+1, L-1)] - pts[max(i-1, 0)]
            t.normalize()
            if side is None:
                side = t.cross(up)
                if side.length < 0.1: side = t.cross(Vector((0, 1, 0)))
            side = (side - t*side.dot(t)).normalized(); nrm = side.cross(t).normalized()
            rows.append([bm.verts.new(p + side*radii[i]*math.cos(2*math.pi*k/n) + nrm*radii[i]*flat*math.sin(2*math.pi*k/n)) for k in range(n)])
        pairs = list(zip(rows, rows[1:])) + ([(rows[-1], rows[0])] if closed else [])
        for a, b in pairs:
            for k in range(n): bm.faces.new((a[k], a[(k+1) % n], b[(k+1) % n], b[k]))
        if not closed: bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        self._add(col, bm, M)
    def blob(self, col, c, r, sub=2, rough=0.12, seed=0, sq=(1, 1, 1), M=None):
        bm = bmesh.new(); res = bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
        for v in bm.verts:
            k = 1 + rough * noise.noise(v.co*1.9 + Vector((seed*7.3, seed*3.1, seed))) * 2
            v.co = Vector((v.co.x*r*k*sq[0] + c[0], v.co.y*r*k*sq[1] + c[1], v.co.z*r*k*sq[2] + c[2]))
        self._add(col, bm, M)
    def text(self, col, body, size, depth=0.12, M=None, shear=0, spacing=1.0, bevel=0.02):
        cu = bpy.data.curves.new("txt", 'FONT'); cu.body = body
        cu.font = bpy.data.fonts.load(FONT, check_existing=True)
        cu.size = size; cu.extrude = depth/2; cu.bevel_depth = bevel; cu.bevel_resolution = 0
        cu.align_x, cu.align_y = 'CENTER', 'CENTER'; cu.shear = shear; cu.space_character = spacing; cu.resolution_u = 4
        o = bpy.data.objects.new("txt", cu); bpy.context.scene.collection.objects.link(o)
        dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
        xs = [v.co.x for v in bm.verts]; ys = [v.co.y for v in bm.verts]
        bmesh.ops.translate(bm, verts=bm.verts, vec=(-(min(xs)+max(xs))/2, -(min(ys)+max(ys))/2, 0))
        bpy.data.objects.remove(o); bpy.data.curves.remove(cu); bpy.data.meshes.remove(me)
        self._add(col, bm, (M or Matrix.Identity(4)) @ Matrix.Rotation(math.pi/2, 4, 'X'))
        return max(xs) - min(xs)
    # ---------- plants ----------
    def flower(self, col, M, r=0.5, cup=0.25, center="Stamen", petals=5):
        bm = bmesh.new(); c = bm.verts.new((0, 0, 0))
        for i in range(petals):
            a = 2*math.pi*i/petals; w = math.pi/petals*0.98
            def P(rr, da, z): return bm.verts.new((rr*r*math.cos(a+da), rr*r*math.sin(a+da), z*r))
            l, tl, nt, tr, rr_ = P(.62, -w, cup*.75), P(.97, -w*.62, cup), P(.86, 0, cup*.72), P(.97, w*.62, cup), P(.62, w, cup*.75)
            for tri in ((c, l, tl), (c, tl, nt), (c, nt, tr), (c, tr, rr_)): bm.faces.new(tri)
        self._add(col, bm, M)
        if center:
            bm = bmesh.new(); t = bm.verts.new((0, 0, .26*r)); ring = [bm.verts.new((.2*r*math.cos(2*math.pi*i/5), .2*r*math.sin(2*math.pi*i/5), .08*r)) for i in range(5)]
            for i in range(5): bm.faces.new((ring[i], ring[(i+1) % 5], t))
            self._add(center, bm, M)
    def leaf(self, col, M, l=0.7, w=0.32):
        """Solid folded leaf (visible from both sides), growing along +X, top +Z."""
        bm = bmesh.new()
        a, tip = bm.verts.new((0, 0, 0)), bm.verts.new((l, 0, -.12*l))
        m, L, R, u = bm.verts.new((l*.45, 0, .03*l)), bm.verts.new((l*.42, w/2, .14*l)), bm.verts.new((l*.42, -w/2, .14*l)), bm.verts.new((l*.45, 0, -.05*l))
        for f in ((a, m, L), (L, m, tip), (a, R, m), (m, R, tip), (a, L, u), (L, tip, u), (a, u, R), (u, tip, R)): bm.faces.new(f)
        self._add(col, bm, M)
    # ---------- output ----------
    def finish(self, smooth=32):
        old = bpy.data.collections.get(self.name)
        if old:
            for o in list(old.objects):
                m = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
        col = old or bpy.data.collections.new(self.name)
        lib = bpy.data.collections.get("Library") or bpy.data.collections.new("Library")
        if lib.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(lib)
        if col.name not in lib.children: lib.children.link(col)
        info = []
        for c, bm in self.parts.items():
            bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
            groups = [list(bm.faces)]
            tris = sum(len(f.verts) - 2 for f in bm.faces)
            chunks = max(1, math.ceil(tris / 17000))
            me = bpy.data.meshes.new(f"{self.name}__{c}"); bm.to_mesh(me); bm.free()
            assert chunks == 1, f"{self.name} {c} has {tris} tris, split it"
            me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(smooth)); me.materials.clear(); me.materials.append(material(c))
            o = bpy.data.objects.new(f"{self.name}__{c}", me); assert "." not in o.name, o.name; col.objects.link(o); info.append((c, tris))
        self.parts = {}
        print(self.name, sum(t for _, t in info), len(info))
        return col

def aim(n, spin=0, origin=(0, 0, 0)):
    """Matrix placing local +Z along n at origin."""
    n = Vector(n).normalized(); q = n.to_track_quat('Z', 'Y')
    return Matrix.Translation(origin) @ q.to_matrix().to_4x4() @ Matrix.Rotation(spin, 4, 'Z')

def show(names, spacing=None):
    pass
