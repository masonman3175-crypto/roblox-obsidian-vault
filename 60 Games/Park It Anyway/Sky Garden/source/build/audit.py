# Finds layers that will flicker: visible, same-facing, near-parallel surfaces of the assembled lobby closer than MIN studs.
import bpy, math, collections
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
def world_parts(layout, only=None):
    out = []
    for i, p in enumerate(layout.make()):
        if only and p["asset"] not in only: continue
        M = Matrix.Translation((p["x"], p["y"], p["z"])) @ Matrix.Rotation(math.radians(p["rz"]), 4, 'Z') @ Matrix.Scale(p["s"], 4)
        for o in bpy.data.collections[p["asset"]].objects: out.append((f"{p['asset']}#{i}", o.name, o.data, M))
    return out
def samples(vs):
    c = sum(vs, Vector())/len(vs); yield c
    for v in vs: yield c.lerp(v, .8)
DIRS = [Vector((x, y, z)).normalized() for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0)]
def seen(T, p, n):
    """Can anything outside look at this point?"""
    return any(T.ray_cast(p, d, 6)[0] is None for d in DIRS + [n] if d.dot(n) > .25)
def audit(layout, MIN=.075, only=None, skip=("Tree__Pink", "Tree__Stamen", "Flowers", "Trailing", "__Leaf", "PalmPot")):
    V, F, own, parts = [], [], [], world_parts(layout, only)
    for k, (inst, name, me, M) in enumerate(parts):
        if any(s in name for s in skip): continue
        b = len(V); V += [M @ v.co for v in me.vertices]
        for f in me.polygons: F.append([b + i for i in f.vertices]); own.append(k)
    T = BVHTree.FromPolygons(V, F); bad = collections.defaultdict(lambda: [0, 9, None, 0.0])
    N = [((V[f[1]]-V[f[0]]).cross(V[f[2]]-V[f[0]])) for f in F]; 
    for fi, f in enumerate(F):
        vs = [V[i] for i in f]; n = Vector()
        for i in range(1, len(vs)-1): n += (vs[i]-vs[0]).cross(vs[i+1]-vs[0])
        A = n.length/2
        if A < .012: continue
        n.normalize()
        for s in samples(vs):
            o = s - n*.0005; d = MIN
            for (hit, hn, hi, dist) in T.find_nearest_range(s, MIN):
                if hi == fi or own[hi] == own[fi] and dist < 1e-4 or hn.dot(n) < .985: continue
                rel = (hit - s); g = rel.dot(n)
                if (rel - n*g).length > .01 or g < -.0005: continue         # hit must lie straight in front
                a, b = parts[own[fi]], parts[own[hi]]
                if a[1].split('__')[1] == b[1].split('__')[1]: continue               # same colour cannot flicker visibly
                if not seen(T, s + n*(g + .004), n): continue
                if own[hi] == own[fi] and g < .0006: continue
                key = (a[1], b[1], a[0].split("#")[0] == b[0].split("#")[0] and a[0] == b[0]); r = bad[key]; r[0] += 1; r[3] += A/(len(vs)+1)
                if g < r[1]: r[1] = g; r[2] = tuple(round(x, 1) for x in s)
    rows = sorted(((k, v) for k, v in bad.items()), key=lambda t: -t[1][3])
    return rows
def report(layout, **k):
    rows = audit(layout, **k); print(len(rows), "pairs")
    for (a, b, same), (n, g, at, ar) in rows: print(f"{a} < {b}{'' if same else ' [other]'} n{n} gap{g:.3f} area{ar:.2f} at{at}")

def footprint(layout):
    """Overlapping ground objects (separating-axis test on their plan boxes)."""
    S = dict(layout.HALF, Cars=(8.5, 5.2), Effects=(7.9, 5.0), CafeSet=(4.2, 2.0), GardenBench=(3.3, 1.6), Viewer=(1.1, 1.1), RearScreen=(23.7, 1.5), GoDrift=(9.4, 2.7), TreeBench=(10.9, 10.9)); B = []
    for i, p in enumerate(layout.make()):
        if p["asset"] in S:
            w, d = S[p["asset"]]; w *= p["s"]; d *= p["s"]; c, s = math.cos(math.radians(p["rz"])), math.sin(math.radians(p["rz"]))
            B.append((p["asset"], round(p["x"], 1), round(p["y"], 1), [(p["x"] + a*w*c - b*d*s, p["y"] + a*w*s + b*d*c) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], ((c, s), (-s, c))))
    for i, a in enumerate(B):
        for b in B[i+1:]:
            pen = 9
            for ax in a[4] + b[4]:
                pa = [q[0]*ax[0] + q[1]*ax[1] for q in a[3]]; pb = [q[0]*ax[0] + q[1]*ax[1] for q in b[3]]; pen = min(pen, min(max(pa), max(pb)) - max(min(pa), min(pb)))
            if pen > 0: print("OVERLAP", a[:3], b[:3], round(pen, 2))
