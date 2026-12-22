# Low-triangle pass over the Sky Garden and tower assets. Same generators, same shapes, fewer bevels and segments.
# blender -b --factory-startup --python lobbylite.py -- <out folder>     (own process, never touches an open .blend)
import sys, os, math, importlib, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, bmesh
from mathutils import Vector, Matrix
import lib
FAR = {"TowerLow", "TowerMid", "TowerTop", "Podium", "PodiumSides", "Crown", "CrownBay", "FasciaFan"}

def thin(pts, tol, closed=False):
    """Indices to keep so the line stays within tol of the original."""
    P = [Vector(p) for p in pts]; n = len(P)
    if closed:
        h = n//2; return sorted({i % n for i in thin(P[:h + 1], tol) + [h + i for i in thin(P[h:] + [P[0]], tol)]})
    keep = {0, n - 1}; todo = [(0, n - 1)]
    while todo:
        a, b = todo.pop()
        if b - a < 2: continue
        ab = P[b] - P[a]; L = ab.length_squared or 1e-9
        d, i = max(((P[a] + ab*max(0, min(1, (P[i] - P[a]).dot(ab)/L)) - P[i]).length, i) for i in range(a + 1, b))
        if d > tol: keep.add(i); todo += [(a, i), (i, b)]
    return sorted(keep)

class Lite(lib.Asset):
    def cut(self, b, size):
        """Edge bevels only where you can stand next to them."""
        return 0 if self.name in FAR or b < .08 or size < .45 else b
    def box(self, col, c, s, b=.08, seg=1, M=None, taper=1):
        if self.name in FAR and M is not None and taper == 1:     # wall trim: the side against the wall is never seen
            x, y, z = (v/2 for v in s); bm = bmesh.new(); v = [bm.verts.new((c[0] + i*x, c[1] + j*y, c[2] + k*z)) for k in (-1, 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            sides = ((0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0))
            for f in sides[:1] if s[1] < .3 and (min(s[0], s[2]) < .3 or col.startswith('Window')) else sides:        # glass and its bars: only the front ever shows
                bm.faces.new([v[i] for i in f])
            return self._add(col, bm, M)
        super().box(col, c, s, self.cut(b, min(s)), 1, M, taper)
    def upright(self, col, pts, y0, y1, b=.08, seg=1, M=None, angle=30):
        self.open_back = self.name in FAR and y1 - y0 < 3; super().upright(col, pts, y0, y1, b, seg, M, angle); self.open_back = False
    open_back = False
    def prism(self, col, pts, z0, z1, b=.08, seg=1, M=None, angle=30):
        if len(pts) > 6: pts = [pts[i] for i in thin([(*p, 0) for p in pts], .012 if self.name not in FAR else .05, True)]
        if self.open_back:
            if lib.area(pts) < 0: pts = pts[::-1]
            bm = bmesh.new(); lo = [bm.verts.new((x, y, z0)) for x, y in pts]; hi = [bm.verts.new((x, y, z1)) for x, y in pts]; n = len(pts); bm.faces.new(hi)
            if z1 - z0 > .25:
                for i in range(n): bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
            return self._add(col, bm, M)
        super().prism(col, pts, z0, z1, self.cut(b, abs(z1 - z0)), min(seg, 2), M, 50)
        if self.name in ("Paving", "Inlays"):     # nobody sees the underside of a tile
            bm = self.parts[col]; bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -.9], context='FACES_ONLY')
    def lathe(self, col, prof, n=20, M=None):
        r = max(p[0] for p in prof); super().lathe(col, prof, min(n, 40 if r > 4 else 18 if r > 1 else 12 if r > .4 else 8), M)
    def tube(self, col, pts, radii, n=8, M=None, closed=False, flat=1.0):
        R = radii if hasattr(radii, "__len__") else [radii]*len(pts); big = max(R)
        k = thin(pts, max(.02, big*.12), closed) if len(pts) > 3 else range(len(pts))
        super().tube(col, [pts[i] for i in k], [R[i] for i in k], min(n, 3 if big < .1 else 5 if big < .3 else 6 if big < 1 else 9), M, closed, flat)
    def blob(self, col, c, r, sub=2, rough=.12, seed=0, sq=(1, 1, 1), M=None): super().blob(col, c, r, min(sub, 1), rough, seed, sq, M)
    def text(self, col, body, size, depth=.12, M=None, shear=0, spacing=1.0, bevel=.02):
        res = 3 if size > 1.5 else 2
        return textlite(self, col, body, size, depth, M, shear, spacing, res)
    def flower(self, col, M, r=.5, cup=.25, center="Stamen", petals=5):
        bm = bmesh.new(); c = bm.verts.new((0, 0, 0))
        for i in range(petals):
            a = 2*math.pi*i/petals; w = math.pi/petals*.96; P = lambda q, da, z: bm.verts.new((q*r*math.cos(a + da), q*r*math.sin(a + da), z*r))
            l, t, q = P(.74, -w, cup*.85), P(1, 0, cup), P(.74, w, cup*.85); bm.faces.new((c, l, t)); bm.faces.new((c, t, q))
        self._add(col, bm, M)
        if center:
            bm = bmesh.new(); t = bm.verts.new((0, 0, .26*r)); ring = [bm.verts.new((.24*r*math.cos(2.0944*i), .24*r*math.sin(2.0944*i), .06*r)) for i in range(3)]
            for i in range(3): bm.faces.new((ring[i], ring[(i + 1) % 3], t))
            self._add(center, bm, M)
    def leaf(self, col, M, l=.7, w=.32):
        bm = bmesh.new(); a, t, L, R = (bm.verts.new(p) for p in ((0, 0, 0), (l, 0, -.12*l), (l*.42, w/2, .12*l), (l*.42, -w/2, .12*l)))
        for f in ((a, t, L), (a, R, t), (a, L, t), (a, t, R)):
            try: bm.faces.new(f)
            except ValueError:                    # same triangle, other side: needs its own corners
                bm.faces.new([bm.verts.new(v.co) for v in f])
        self._add(col, bm, M)

def textlite(self, col, body, size, depth, M, shear, spacing, res):
    cu = bpy.data.curves.new("txt", 'FONT'); cu.body = body; cu.font = bpy.data.fonts.load(lib.FONT, check_existing=True)
    cu.size = size; cu.extrude = depth/2; cu.align_x = cu.align_y = 'CENTER'; cu.shear = shear; cu.space_character = spacing; cu.resolution_u = res
    o = bpy.data.objects.new("txt", cu); bpy.context.scene.collection.objects.link(o)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0005); xs = [v.co.x for v in bm.verts]; ys = [v.co.y for v in bm.verts]
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -.9], context='FACES_ONLY')      # back of the letters sits on a board
    bmesh.ops.translate(bm, verts=bm.verts, vec=(-(min(xs) + max(xs))/2, -(min(ys) + max(ys))/2, 0))
    bpy.data.objects.remove(o); bpy.data.curves.remove(cu); bpy.data.meshes.remove(me)
    self._add(col, bm, (M or Matrix.Identity(4)) @ Matrix.Rotation(math.pi/2, 4, 'X')); return max(xs) - min(xs)

SWAP = {
    "tower": (("if b else (-80, 0, 80))]", "if b else (-55, 55) if R < 3 else (-80, 0, 80))]"), ("for i in range(1, 10)] + [(-hw-g", "for i in range(2, 10, 2)] + [(-hw-g"),),   # a few counts live inside the generators themselves
    "structure": (("i/36 for i in range(37)", "i/18 for i in range(19)"), ("m = 120", "m = 64"), ("NO = 37", "NO = 19"), ("round((t1-t0)/.09)", "round((t1-t0)/.17)"), ("n = 40; ts", "n = 16; ts")),
    "garden": (("seg = 72", "seg = 40"), ("1.5, 60, A0", "1.5, 32, A0"), ("1.46, 60, A0", "1.46, 32, A0"), ("blossoms(a, blobs, 980, 5, .78, 1.22)", "blossoms(a, blobs, 900, 5, .84, 1.3)")),
}
def run(out):
    lib.Asset = Lite; mods = {}
    for n in ("structure", "garden", "tower", "cars", "effects"):
        src = open(os.path.join(HERE, n + ".py"), encoding="utf8").read()
        for a, b in SWAP.get(n, ()): assert a in src, (n, a); src = src.replace(a, b)
        m = type(sys)(n); m.__file__ = n; sys.modules[n] = m; exec(compile(src, n + ".py", "exec"), m.__dict__); mods[n] = m
    S = mods["structure"]; old = S.ribbon
    def ribbon(a, col, path, prof, closed=False):
        path = [path[i] for i in thin(path, .03, closed)]
        if a.name in FAR and len(prof) == 6: q = [p[0] for p in prof]; z = [p[1] for p in prof]; prof = [(min(q), min(z)), (max(q), min(z)), (max(q), max(z)), (min(q), max(z))]
        old(a, col, path, prof, closed)
    S.ribbon = ribbon; mods["tower"].ribbon = ribbon
    mods["cars"].build(); mods["effects"].build(); mods["effects"].arch(); mods["garden"].build(); S.build(); mods["tower"].build()
    src = open(os.path.join(HERE, "clouds.py"), encoding="utf8").read().replace("c.ratio = .22", "c.ratio = .09").replace('os.path.join(ROOT, "exports", "Clouds.glb")', repr(os.path.join(out, "Clouds.glb")))
    ns = {}; exec(src, ns); print(ns["build"]())
    bpy.ops.object.select_all(action='DESELECT')
    for c in bpy.data.collections["Library"].children:
        for o in c.objects: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, "LobbyLite.glb"), export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_materials='EXPORT', export_animations=False)
if __name__ == "__main__":
    out = sys.argv[sys.argv.index("--") + 1]; bpy.ops.wm.read_factory_settings(use_empty=True); run(out)
