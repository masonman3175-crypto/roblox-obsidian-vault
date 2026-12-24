"""Everything man-made next to the 600 m highway. build(collection) is what preview.py calls.
Make the maps again:  blender -b --factory-startup -P structures.py   (needs the Poly Haven files in raw/, see structures.md)"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
import kit, layout as L

MAPS = os.path.join(kit.HERE, "maps")
PIECE = 20.0  # barrier and guardrail length
Y_PIECES = np.arange(L.Y0 + PIECE / 2, L.Y1 + PIECE / 2, PIECE)

# Bridge. The earth drops about 2 m in front of the abutment line, so the visible wall stands that far forward.
FRONT, COPING = 2.2, 0.45
SEAT = L.BRIDGE_CLEAR - 0.15  # top of the shelf the bearings sit on
HALF = L.BRIDGE_WIDTH / 2
CHEEK = HALF + 0.25  # where the wing walls start, just outside the deck edge
WING = HALF + 11.5  # where they end, almost at ground level
WALL_UV = (10.84, 7.6)  # meters covered by struct_wall
ROAD = L.BRIDGE_TOP + 0.02


def bank(d):
    """Height of the earth ramp's shoulder, d meters from the bridge middle line (same slope as layout.ground)."""
    return L.BRIDGE_TOP - max(d - HALF - 1.0, 0) / 1.7


# ---------- small mesh maker: hard edges, outward faces, UVs in meters ----------
def box_uv(p, n):
    k = max(range(3), key=lambda i: abs(n[i]))
    return [(q[1], q[2]) if k == 0 else (q[0], q[2]) if k == 1 else (q[0], q[1]) for q in p]


class Shape:
    def __init__(self, uv=box_uv, size=(1, 1)):
        self.v, self.f, self.t, self.uv, self.size = [], [], [], uv, size

    def face(self, pts):
        pts = [tuple(map(float, p)) for p in pts]
        n = np.zeros(3)
        for a, b in zip(pts, pts[1:] + pts[:1]):
            n += np.cross(a, b)
        n /= np.linalg.norm(n) or 1
        i = len(self.v)
        self.v += pts
        self.t += [(u / self.size[0], v / self.size[1]) for u, v in self.uv(pts, n)]
        self.f.append(range(i, i + len(pts)))

    def loft(self, a, b, caps=True):
        """Solid between two outlines with the same number of points."""
        a, b = [np.array(p, float) for p in a], [np.array(p, float) for p in b]
        n = sum((np.cross(p, q) for p, q in zip(a, a[1:] + a[:1])), np.zeros(3))
        if np.dot(n, np.mean(b, 0) - np.mean(a, 0)) < 0:
            a, b = a[::-1], b[::-1]
        for i in range(len(a)):
            j = (i + 1) % len(a)
            self.face((a[i], a[j], b[j], b[i]))
        if caps:
            self.face(a[::-1])
            self.face(b)

    def prism(self, outline, axis, lo, hi):
        """outline: points in the two other axes, in x, y, z order."""
        put = lambda w: [p[:axis] + (w,) + p[axis:] for p in map(tuple, outline)]
        self.loft(put(lo), put(hi))

    def box(self, lo, hi):
        self.prism([(lo[0], lo[1]), (hi[0], lo[1]), (hi[0], hi[1]), (lo[0], hi[1])], 2, lo[2], hi[2])

    def tube(self, p0, p1, r0, r1=None, sides=8, caps=True):
        """Round and smooth. UVs: around, along."""
        p0, p1, r1 = np.array(p0, float), np.array(p1, float), r0 if r1 is None else r1
        w = (p1 - p0) / np.linalg.norm(p1 - p0)
        u = np.cross(w, (1, 0, 0) if abs(w[0]) < 0.8 else (0, 1, 0))
        u /= np.linalg.norm(u)
        v, i, n = np.cross(w, u), len(self.v), sides + 1
        rings = [[p + r * (math.cos(t) * u + math.sin(t) * v) for t in np.linspace(0, 2 * math.pi, n)] for p, r in ((p0, r0), (p1, r1))]
        long = np.linalg.norm(p1 - p0)
        self.v += [tuple(q) for ring in rings for q in ring]
        self.t += [(k / sides * 2 * math.pi * r0 / self.size[0], h / self.size[1]) for h in (0, long) for k in range(n)]
        self.f += [(i + k, i + k + 1, i + n + k + 1, i + n + k) for k in range(sides)]
        if caps:
            self.face(rings[0][-2::-1])
            self.face(rings[1][:-1])

    def make(self, name, mat, col):
        return kit.mesh(name, self.v, self.f, mat, self.t, col, smooth=True)  # corners are split, so only tubes look round


def mats():
    from land import look  # adds the shared distance haze, so all sessions' things fade alike

    def m_(name, color=None, normal=None, rough=None, **k):
        pic = lambda n: n and "struct_" + n
        return look("struct " + name, pic(color), pic(normal), pic(rough), folder=MAPS, **k)

    m = {n: m_(n, n, n + "_normal", n + "_rough") for n in ("barrier", "wall", "concrete")}
    m["steel"] = m_("steel", "steel", None, "steel_rough")
    kit.shader(m["steel"]).inputs["Metallic"].default_value = 0.35
    m["post"] = m_("post", "post", roughness=0.55)
    m["sign"] = m_("sign", "sign", roughness=0.45)
    m["fence"] = m_("fence", "fence", alpha=True, roughness=0.7)
    m["asphalt"] = m_("deck road", "concrete", "concrete_normal", tint=(0.28, 0.28, 0.29))
    m["paving"] = m_("paving", "concrete", "concrete_normal", tint=(0.6, 0.6, 0.55))
    m["wood"] = m_("wood", tint=(0.105, 0.09, 0.072))
    m["rubber"] = m_("rubber", tint=(0.02, 0.02, 0.02))
    m["white"] = m_("white", tint=(0.5, 0.5, 0.5), roughness=0.8)
    m["pylon"] = m_("pylon", tint=(0.16, 0.17, 0.18), roughness=0.8)
    return m


# ---------- median ----------
SIDE = [(0.30, -0.25), (0.30, 0.05), (0.285, 0.24), (0.225, 0.27), (0.115, 1.12), (0.09, 1.15)]  # step profile, right half


def barrier_uv(p, n):
    return [(q[1] / 10 + (0.37 if n[0] > 0 else 0) if abs(n[1]) < 0.9 else q[0] / 10, min(max(q[2] / 1.15, 0.005), 0.99)) for q in p]


def ring(y, extra=0.0):
    return [(x + extra, y, z) for x, z in SIDE] + [(-x - extra, y, z) for x, z in reversed(SIDE)]


def median(m, col):
    def piece(name, wide):
        s, ys = Shape(barrier_uv), np.linspace(-PIECE / 2 + 0.015, PIECE / 2 - 0.015, 9 if wide(0) != wide(1) else 2)
        for a, b in zip(ys, ys[1:]):
            s.loft(ring(a, wide(a)), ring(b, wide(b)), caps=False)
        for y, turn in ((ys[0], 1), (ys[-1], -1)):
            s.face(ring(y, wide(y))[::turn])
        return s.make(name, m["barrier"], col)

    widest = 0.72  # the barrier opens up around the bridge pier
    plain = piece("Barrier", lambda y: 0.0)
    mid = piece("BarrierPier", lambda y: widest)
    taper = piece("BarrierTaper", lambda y: widest * float(L.smooth(-9.985, 9.985, y)))
    special = {L.BRIDGE_Y - PIECE: (taper, 0), L.BRIDGE_Y: (mid, 0), L.BRIDGE_Y + PIECE: (taper, math.pi)}
    assert all(y in Y_PIECES for y in special), "bridge must sit in the middle of a barrier piece"
    used = set()
    for y in Y_PIECES:
        ob, turn = special.get(y, (plain, 0))
        put(ob, (L.BARRIER_X, y, 0), turn, col, used)
    s = Shape()
    s.box((-0.05, -0.02, 0), (0.05, 0.02, 0.13))
    tab, used = s.make("BarrierReflector", m["post"], col), set()
    for i, uv in enumerate(tab.data.uv_layers[0].data):
        uv.uv = (0.45 + 0.1 * (i % 2), 0.82)  # the reflector part of the post picture
    for y in np.arange(0, L.Y1, L.POST_EVERY):
        if abs(y - L.BRIDGE_Y) > PIECE * 1.5:
            put(tab, (L.BARRIER_X, y, 1.145), 0, col, used)


def put(ob, place, turn, col, used):
    """First use moves the original, every later one shares its mesh."""
    if ob.name in used:
        kit.copy(ob, place, turn, collection=col)
    else:
        used.add(ob.name)
        ob.location, ob.rotation_euler = place, (0, 0, turn)


# ---------- roadside steel ----------
def guardrail(m, col):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(kit.PROTO, "Roadside", "maps", "Guardrail.glb"))
    parts = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
    assert len(parts) == 2
    for o in parts:
        me = o.data
        me.transform(o.matrix_world)  # to z up, beam faces +x
        me.materials.clear()
        me.materials.append(m["steel"])
        layer = me.uv_layers.active or me.uv_layers.new()
        for f in me.polygons:
            pts = [tuple(me.vertices[me.loops[i].vertex_index].co) for i in f.loop_indices]
            for i, uv in zip(f.loop_indices, box_uv(pts, f.normal)):
                layer.data[i].uv = uv
        ends = []
        for s in (-1, 1):  # last piece slopes down into the ground
            e = me.copy()
            e.name = f"{me.name}End{'AB'[s > 0]}"
            for v in e.vertices:
                v.co.z -= 0.82 * float(L.smooth(-10, 10, s * v.co.y)) if len(e.vertices) > 100 else 0.82 * (s * v.co.y + 10) / 20
            ends.append(e)
        for x, turn in ((L.RAIL_L, 0.0), (L.RAIL_R, math.pi)):  # both faces look at the traffic
            for y in Y_PIECES:
                first, last = y == Y_PIECES[0], y == Y_PIECES[-1]
                low = -1 if first else 1
                data = ends[(low if turn == 0 else -low) > 0] if first or last else me
                c = bpy.data.objects.new(data.name, data)
                c.location, c.rotation_euler = (x, y, 0), (0, 0, turn)
                col.objects.link(c)
    for o in set(bpy.data.objects) - before:
        if col not in o.users_collection:
            bpy.data.objects.remove(o)


def reflector_posts(m, col):
    s = Shape(lambda p, n: [(0.5 + q[0] / 0.12 if n[1] < -0.5 else 0.02, q[2] / 1.08) for q in p])
    out = [(-0.06, -0.04), (0.06, -0.04), (0.035, 0.05), (-0.035, 0.05)]
    s.loft([(x, y, -0.35) for x, y in out], [(x, y, 1.05 - 0.4 * y) for x, y in out])
    ob, used = s.make("ReflectorPost", m["post"], col), set()
    for x, turn in ((L.PAVED_R + 0.95, 0), (L.PAVED_L - 0.95, math.pi)):
        for y in np.arange(L.Y0, L.Y1, L.POST_EVERY):
            put(ob, (x, y, float(L.ground(x, y))), turn, col, used)


FENCE = ((-150, 15), (-60, 17), (30, 14.2), (105, 18), (176, 14), (250, 17.5), (330, 15.5), (425, 19), (510, 16), (548, 16.5))


def fence_x(y):
    ys, ds = zip(*FENCE)
    return L.PAVED_R + sum(np.interp(y + k, ys, ds) for k in (-24, -12, 0, 12, 24)) / 5


def fence(m, col):
    rnd = np.random.default_rng(6)
    ys = np.arange(L.Y0, FENCE[-1][0], 4.0)
    pts = [(float(fence_x(y)), float(y), float(L.ground(fence_x(y), y))) for y in ys]
    post, brace = Shape(), Shape()
    post.tube((0, 0, -0.5), (0, 0, 2.0), 0.055, 0.048, 7)
    brace.tube((0, 0, 1.5), (0, 2.6, -0.1), 0.045, None, 6)
    post, brace, used = post.make("FencePost", m["wood"], col), brace.make("FenceBrace", m["wood"], col), set()
    for i, p in enumerate(pts):
        put(post, p, rnd.uniform(0, 6), col, used)
        # shortcut: posts lean a little, but the wire stays straight. Fine from the road, look again if anyone rides beside it.
        c = col.objects[-1] if i else post
        c.rotation_euler[0], c.rotation_euler[1] = rnd.normal(0, 0.018, 2)
        for side in (1, -1):
            if (i % 25 == 0 or i == len(pts) - 1) and 0 <= i + side < len(pts):
                put(brace, p, 0 if side > 0 else math.pi, col, used)
    for a in range(0, len(pts) - 1, 25):  # 100 m of wire per mesh
        run = pts[a:a + 26]
        v = [(x + 0.055, y, z + h) for x, y, z in run for h in (-0.04, 1.88)]
        t = [(k * 2.0, h) for k in range(len(run)) for h in (0, 1)]
        kit.mesh("FenceWire", v, [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(len(run) - 1)], m["fence"], t, col)


# ---------- overpass ----------
def bridge(m, col):
    y0, cut = L.BRIDGE_Y, 0.65
    fascia = lambda p, n: [(q[0] / 10, (q[2] - 5.98) / 0.70 * 0.97 + 0.01) for q in p]
    wall, paving, small = Shape(size=WALL_UV), Shape(size=(2.5, 2.5)), Shape(size=(2.5, 2.5))
    rubber, pipe = Shape(), Shape()
    wall.uv = lambda p, n: [(u, v + 0.8) for u, v in box_uv(p, n)] if abs(n[2]) < 0.7 else [(q[1], q[0] + 5) for q in p]  # tops use a clean part
    # One abutment, made around its face line. +x = into the earth. The other side is the same mesh turned around.
    wall.box((-FRONT, -CHEEK, -1.2), (-cut, CHEEK, SEAT))
    wall.box((-cut, -CHEEK, 3.0), (0.6, CHEEK, ROAD))
    for s in (-1, 1):
        def outline(up, end=WING):
            return [(s * CHEEK, -1.2), (s * end, -1.2), (s * end, bank(end) + up), (s * (HALF + 1), bank(0) + up), (s * CHEEK, bank(0) + up)]
        wall.prism(outline(0.24), 0, -FRONT, -FRONT + COPING)
        paving.prism(outline(0.07, WING + 1), 0, -FRONT + COPING, 0.7)
    for y in (-4, -2, 0, 2, 4):
        rubber.box((-FRONT + 0.35, y - 0.22, SEAT), (-FRONT + 0.75, y + 0.22, L.BRIDGE_CLEAR))
    pipe.tube((-FRONT - 0.09, 5.1, -0.6), (-FRONT - 0.09, 5.1, SEAT - 0.35), 0.07, None, 10)
    pipe.tube((-FRONT - 0.09, 5.1, SEAT - 0.35), (-FRONT + 0.2, 5.1, SEAT - 0.1), 0.07, None, 10)
    used = set()
    for ob in (wall.make("BridgeAbutment", m["wall"], col), paving.make("BridgeWingFill", m["paving"], col),
               rubber.make("BridgeBearings", m["rubber"], col), pipe.make("BridgePipe", m["steel"], col)):
        put(ob, (L.BRIDGE_X[1], y0, 0), 0, col, used)
        put(ob, (L.BRIDGE_X[0], y0, 0), math.pi, col, used)

    mid, ends = L.BARRIER_X, (L.BRIDGE_X[0] + cut + 0.04, L.BRIDGE_X[1] - cut - 0.04)
    assert abs(sum(L.BRIDGE_X) / 2 - mid) < 0.01, "pier is not in the middle, the two spans need their own beams"
    # I-beam, shared by all ten
    s, long, h = Shape(size=(2.5, 2.5)), ends[1] - mid - 0.03, L.BRIDGE_DEPTH - 0.25
    half = [(0.29, 0), (0.29, 0.2), (0.12, 0.36), (0.12, h - 0.2), (0.27, h - 0.08), (0.27, h)]
    s.prism(half + [(-a, b) for a, b in reversed(half)], 0, -long / 2, long / 2)
    beam = s.make("BridgeBeam", m["concrete"], col)
    for side in (-1, 1):
        for y in (-4, -2, 0, 2, 4):
            put(beam, (mid + side * (0.03 + long / 2), y0 + y, L.BRIDGE_CLEAR), 0, col, used)
    # slab, cross walls between the beams, pier
    top = L.BRIDGE_TOP
    small.box((ends[0], -HALF + 0.3, top - 0.25), (ends[1], HALF - 0.3, top))
    for x in (ends[0] + 0.02, mid - 0.35, ends[1] - 0.72):
        small.box((x, -4, L.BRIDGE_CLEAR + 0.12), (x + 0.7, 4, top - 0.2))
    small.prism([(-4.95, SEAT), (-4.95, 4.62), (-4.1, 4.2), (4.1, 4.2), (4.95, 4.62), (4.95, SEAT)], 0, mid - 0.62, mid + 0.62)
    for y in (-3.3, 0, 3.3):
        small.tube((mid, y, 0.9), (mid, y, 4.25), 0.42, None, 24, caps=False)
    small.make("BridgeDeck", m["concrete"], col).location.y = y0
    pads = Shape()
    for side in (-0.35, 0.35):
        for y in (-4, -2, 0, 2, 4):
            pads.box((mid + side - 0.18, y - 0.22, SEAT), (mid + side + 0.18, y + 0.22, L.BRIDGE_CLEAR))
    pads.make("BridgePierBearings", m["rubber"], col).location.y = y0
    road = Shape(size=(2.5, 2.5))
    road.box((L.BRIDGE_X[0] - 0.3, -4.1, top - 0.02), (L.BRIDGE_X[1] + 0.3, 4.1, ROAD))
    road.make("BridgeRoad", m["asphalt"], col).location.y = y0
    # edge beam in 13 m pieces and the railing in 4 m pieces
    edge = Shape(fascia)
    edge.prism([(-HALF + 0.25, 5.98), (-HALF - 0.1, 5.98), (-HALF - 0.1, 6.68), (-4.1, 6.62), (-4.1, 6.35), (-HALF + 0.25, 6.35)], 0, -6.575, 6.575)
    edge = edge.make("BridgeEdge", m["barrier"], col)
    rail = Shape()
    def upright(s, x):
        s.box((x - 0.03, -0.035, -0.02), (x + 0.03, 0.035, 1.02))
        s.box((x - 0.09, -0.08, -0.02), (x + 0.09, 0.08, 0.015))

    upright(rail, -1)
    upright(rail, 1)
    last = Shape()
    upright(last, 0)
    last = last.make("BridgeRailingEnd", m["steel"], col)
    for z, w in ((0.13, 0.02), (1.02, 0.035)):
        rail.box((-2, -w, z - 0.02), (2, w, z + 0.03))
    for x in np.arange(-2 + 0.0625, 2, 0.125):
        rail.tube((x, 0, 0.13), (x, 0, 1.02), 0.009, None, 4, caps=False)
    rail = rail.make("BridgeRailing", m["steel"], col)
    middle = sum(L.BRIDGE_X) / 2
    for turn, s in ((0, -1), (math.pi, 1)):
        for i in range(4):
            put(edge, (middle + (i - 1.5) * 13.16, y0, 0), turn, col, used)
        for i in range(13):
            put(rail, (middle + (i - 6) * 4, y0 + s * (HALF - 0.2), 6.66), turn, col, used)
        for end in (-26, 26):
            put(last, (middle + end, y0 + s * (HALF - 0.2), 6.66), 0, col, used)


# ---------- sign ----------
def sign(m, col):
    x, y, w, h, z = 15.0, 470.0, 3.2, 2.1, 2.0
    r, seg = 0.14, np.linspace(0, math.pi / 2, 5)
    corners = [(cx * (w / 2 - r) + r * math.cos(t + a), cz * (h / 2 - r) + r * math.sin(t + a))
               for cx, cz, a in ((1, 1, 0), (-1, 1, math.pi / 2), (-1, -1, math.pi), (1, -1, 1.5 * math.pi)) for t in seg]
    mid = z + h / 2
    front = Shape(lambda p, n: [(q[0] / w + 0.5, (q[2] - mid) / h + 0.5) for q in p])
    front.face([(a, -0.02, mid + b) for a, b in corners][::1])
    back = Shape()
    back.prism([(a, mid + b) for a, b in corners], 1, -0.018, 0.015)
    for s in (-0.95, 0.95):
        back.tube((s, 0.09, float(L.ground(x + s, y)) - 0.6), (s, 0.09, z + h - 0.1), 0.045, None, 10)
    for k in (0.35, h - 0.35):
        back.box((-w / 2 + 0.1, 0.012, z + k - 0.03), (w / 2 - 0.1, 0.06, z + k + 0.03))
    for ob in (front.make("SignFace", m["sign"], col), back.make("SignBack", m["steel"], col)):
        ob.location, ob.rotation_euler[2] = (x, y, 0), 0.05


# ---------- far away ----------
def turbine(m, col):
    s = Shape()
    s.tube((0, 0, -25), (0, 0, 0), 2.2, 2.2, 20, caps=False)
    s.tube((0, 0, 0), (0, 0, 98.5), 2.2, 1.35, 20)
    sec = lambda y, w, a, b: [(-w, y, a), (w, y, a), (w, y, b), (-w, y, b)]
    s.loft(sec(-3.2, 1.7, 98.4, 101.6), sec(5.5, 1.9, 98.2, 102.0))
    s.loft(sec(5.5, 1.9, 98.2, 102.0), sec(8.5, 1.2, 99.0, 101.6))
    s.tube((0, -5.6, 100), (0, -3.2, 100), 1.0, 1.7, 14)
    for k in range(3):
        t = math.radians(17 + 120 * k)
        out, across = np.array((math.sin(t), 0, math.cos(t))), np.array((math.cos(t), 0, -math.sin(t)))
        rings = []
        for d, lead, trail, thick, twist in ((1.0, 0.9, 0.9, 0.9, 0), (4, 0.95, 1.1, 0.8, 0.2), (11, 0.9, 3.0, 0.45, 0.25), (30, 0.6, 1.7, 0.22, 0.1), (48, 0.4, 0.8, 0.1, 0.03), (55, 0.1, 0.15, 0.04, 0)):
            c = np.array((0, -4.4, 100)) + out * d
            chord = across * math.cos(twist) + np.array((0, 1, 0)) * math.sin(twist)
            flat = np.cross(out, chord)
            rings.append([c + chord * lead, c + flat * thick, c - chord * trail, c - flat * thick])
        for i, (a, b) in enumerate(zip(rings, rings[1:])):
            s.loft(a, b, caps=False)
        s.face(rings[-1])
    a = s.make("Turbine", m["white"], col)
    a.location, a.rotation_euler[2] = (375, 850, float(L.ground(375, 850))), -0.3
    kit.copy(a, (640, 1420, 0), -0.2, 0.9, col)


PYLONS = ((445, 440), (330, 640), (215, 840), (95, 1050), (-75, 1310))
ARMS = ((27.0, 6.5), (33.5, 8.5), (40.0, 5.5))


def pylons(m, col):
    s = Shape()
    wide = lambda z: np.interp(z, (0, 25, 44), (3.0, 1.0, 0.55))
    levels, corner = (0, 6.5, 12.5, 18, 22.5, 27, 30.2, 33.5, 36.7, 40, 44), ((1, 1), (-1, 1), (-1, -1), (1, -1))
    bar = lambda a, b, r: s.tube(a, b, r, None, 4, caps=False)
    at = lambda k, z: (corner[k % 4][0] * wide(z), corner[k % 4][1] * wide(z), z)
    for k in range(4):
        s.tube((*np.array(corner[k]) * 3.3, -3), at(k, 0), 0.2, None, 4)
        for a, b in zip(levels, levels[1:]):
            bar(at(k, a), at(k, b), 0.14)
            bar(at(k, a), at(k + 1, b), 0.07)
            bar(at(k + 1, a), at(k, b), 0.07)
    for z, reach in ARMS:
        for side in (-1, 1):
            tip = (side * reach, 0, z)
            for y in (-1, 1):
                bar((side * wide(z), y * wide(z), z), tip, 0.09)
                bar((side * wide(z + 2.2), y * wide(z + 2.2), z + 2.2), tip, 0.08)
            s.tube(tip, (tip[0], 0, z - 2.0), 0.09, None, 5)
    ob, used, places = s.make("Pylon", m["pylon"], col), set(), []
    way = np.array(PYLONS[-1], float) - PYLONS[0]
    turn = math.atan2(way[1], way[0]) - math.pi / 2
    right = np.array((math.cos(turn), math.sin(turn), 0))
    for x, y in PYLONS:
        g = float(L.ground(np.clip(x, L.X0, L.X1), min(y, L.Y1)))
        places.append(np.array((x, y, g)))
        put(ob, (x, y, g), turn, col, used)
    for a, b in zip(places, places[1:]):
        wires = Shape()
        for off, z in [(side * reach, z - 2.0) for z, reach in ARMS for side in (-1, 1)] + [(0, 44)]:
            p = [a + (b - a) * t + right * off + np.array((0, 0, z - 4 * 7 * t * (1 - t))) for t in np.linspace(0, 1, 13)]
            for q, r in zip(p, p[1:]):
                wires.tube(q, r, 0.035, None, 3, caps=False)
        wires.make("PowerLines", m["pylon"], col)


def build(collection):
    m = mats()
    for part in (median, guardrail, reflector_posts, fence, bridge, sign, turbine, pylons):
        part(m, collection)
    check(collection)


def check(col):
    """The walls hide the earth step, and no mesh is too big for Roblox."""
    for face, out in ((L.BRIDGE_X[1], 1), (L.BRIDGE_X[0], -1)):
        for d in np.arange(-WING, WING, 0.5):
            y = L.BRIDGE_Y + d
            assert -1.2 < L.ground(face - out * FRONT, y) < 0.1, "earth comes through the front of the bridge wall"
            behind = L.ground(face + out * np.linspace(-FRONT + COPING, 0, 12), y).max()
            assert behind <= bank(abs(d)) + 0.07 or abs(d) > WING - 1.5, ("earth above the wing wall", y, behind)
    for me in {o.data for o in col.objects}:
        n = sum(len(p.vertices) - 2 for p in me.polygons)
        assert n < 20000, (me.name, n)


# ---------- the picture maps, only when this file is run by itself ----------
def make_maps():
    os.makedirs(MAPS, exist_ok=True)
    rng = np.random.default_rng(11)

    def load(name, n):
        img = bpy.data.images.load(os.path.join(kit.RAW, name + "_2k.jpg"))
        img.colorspace_settings.name = "Non-Color"
        a = np.empty(2048 * 2048 * 4, np.float32)
        img.pixels.foreach_get(a)
        k = 2048 // n
        return a.reshape(n, k, n, k, 4)[..., :3].mean((1, 3))

    def save(name, a):
        h, w = a.shape[:2]
        if a.ndim == 2:
            a = np.repeat(a[..., None], 3, 2)
        if a.shape[2] == 3:
            a = np.dstack([a, np.ones((h, w))])
        o = bpy.data.images.new(name, w, h, alpha=True)
        o.alpha_mode = "CHANNEL_PACKED"
        o.pixels.foreach_set(np.clip(a, 0, 1).astype(np.float32).ravel())
        o.filepath_raw, o.file_format = os.path.join(MAPS, f"struct_{name}.png"), "PNG"
        o.save()

    def noise(h, w, up, along):  # feature size in pixels, seamless
        fy, fx = np.fft.fftfreq(h)[:, None], np.fft.fftfreq(w)[None, :]
        n = np.fft.ifft2(np.fft.fft2(rng.standard_normal((h, w))) * np.exp(-((fx * along) ** 2 + (fy * up) ** 2) * 4)).real
        return (n - n.mean()) / n.std()

    def tiles(src, h, w, high, wide, size, start=0.0):
        """src picture (size meters square) laid over a high x wide meter map. Row 0 is the bottom."""
        n = len(src)
        r = ((start + (np.arange(h) + 0.5) / h * high) / size * n).astype(int) % n
        c = ((np.arange(w) + 0.5) / w * wide / size * n).astype(int) % n
        return src[r][:, c]

    up = lambda t: 1 / (1 + np.exp(-t))
    gray = lambda a, tint: (a.mean(2) / a.mean())[..., None] * np.array(tint)

    # Barrier: 10 m long, 1.15 m high
    H, W = 256, 1024
    src = {k: load("concrete_floor_02_" + k, 512) for k in ("diff", "nor_gl", "rough")}
    z = ((np.arange(H) + 0.5) / H)[:, None]
    lay = lambda k: tiles(src[k], H, W, 1.15, 10, 2.5)
    c = gray(lay("diff"), (0.63, 0.62, 0.595))
    c = c.mean((0, 1)) + (c - c.mean((0, 1))) * 0.4
    c *= (1 + 0.05 * noise(H, W, 300, 260))[..., None]
    runs = up(3 * noise(H, W, 700, 9) - 3.2) * up((z - 0.62 + 0.28 * noise(1, W, 1, 40)) * 9)  # dark rain runs from the top
    c *= 1 - 0.30 * runs[..., None]
    foot = np.exp(-z / 0.11) * (0.8 + 0.2 * noise(H, W, 30, 60)) + 0.35 * np.exp(-z / 0.3)
    c = c * (1 - 0.55 * np.clip(foot, 0, 1))[..., None] + 0.05 * np.clip(foot, 0, 1)[..., None] * np.array((1.0, 0.9, 0.7))
    x = np.arange(W) / W * 10
    joint = np.exp(-((((x + 1.0) % 5) - 2.5) / 0.012) ** 2)[None, :]
    c *= 1 - 0.6 * joint[..., None] - 0.10 * np.exp(-np.abs((((x + 1.0) % 5) - 2.5) / 0.12))[None, :, None]
    c *= 1 + 0.10 * up((z - 0.96) * 80)[..., None]
    save("barrier", c)
    save("barrier_normal", lay("nor_gl"))
    save("barrier_rough", np.clip(0.80 + 0.12 * (lay("rough").mean(2) - 0.5) - 0.12 * runs, 0.6, 1))

    # Plain weathered concrete, 2.5 m
    c = gray(load("concrete_floor_02_diff", 1024), (0.60, 0.59, 0.565))
    save("concrete", c.mean((0, 1)) + (c - c.mean((0, 1))) * 0.45)
    save("concrete_normal", load("concrete_floor_02_nor_gl", 1024))
    save("concrete_rough", np.clip(0.82 + 0.15 * (load("concrete_floor_02_rough", 1024).mean(2) - 0.5), 0.6, 1))

    # Bridge wall: cast panels, 10.84 m wide, from 0.8 m below the road up to 6.8 m
    H = W = 1024
    src = {k: load("concrete_wall_008_" + k, 1024) for k in ("diff", "nor_gl", "rough")}
    z = ((np.arange(H) + 0.5) / H * WALL_UV[1] - 0.8)[:, None]
    lay = lambda k: tiles(src[k], H, W, WALL_UV[1], WALL_UV[0], 2.71, 0.45)
    a = lay("diff")
    c = 0.65 * gray(a, (0.61, 0.60, 0.575)) + 0.35 * a / a.mean() * 0.60
    c *= (1 + 0.07 * noise(H, W, 260, 200) + 0.03 * noise(H, W, 40, 60))[..., None]
    c *= 1 - 0.13 * up(2 * noise(H, W, 500, 30) - 2.2)[..., None]  # faint runs everywhere
    under = up((SEAT - z) * 25)
    long = 1.3 + 0.9 * noise(1, W, 1, 24)
    drip = under * np.exp(-np.clip(SEAT - z, 0, 9) / np.clip(long, 0.15, 5)) * up(2.5 * noise(H, W, 1500, 16) - 0.9)
    c *= 1 - 0.36 * drip[..., None]
    foot = np.clip(np.exp(-np.clip(z + 0.3, 0, 9) / 0.55) * (0.85 + 0.25 * noise(H, W, 40, 60)), 0, 1)
    c = c * (1 - 0.6 * foot[..., None]) + 0.07 * foot[..., None] * np.array((0.85, 1.0, 0.65))
    save("wall", c)
    save("wall_normal", lay("nor_gl"))
    save("wall_rough", np.clip(0.84 + 0.15 * (lay("rough").mean(2) - 0.5) - 0.15 * drip, 0.55, 1))

    # Dull galvanized steel, 1 m
    n = 512
    s = 0.03 * noise(n, n, 9, 9) + 0.025 * noise(n, n, 60, 60) + 0.03 * noise(n, n, 200, 10)
    save("steel", (0.56 * (1 + s))[..., None] * np.array((0.985, 1.0, 1.015)))
    save("steel_rough", 0.56 + 1.2 * s)

    # Reflector post: white, slanted black band, one reflector
    h, w = 256, 64
    v, u = np.mgrid[0:h, 0:w]
    v, u = (v + 0.5) / h, (u + 0.5) / w
    white = np.array((0.80, 0.80, 0.77)) * (1 - 0.35 * np.exp(-np.clip(v - 0.02, 0, 1) / 0.12))[..., None] * (1 + 0.03 * noise(h, w, 60, 8))[..., None]
    band = np.abs(v - 0.80 - 0.05 * (u - 0.5)) < 0.115
    lamp = (np.abs(v - 0.80) < 0.075) & (np.abs(u - 0.5) < 0.22)
    white[band], white[lamp] = (0.07, 0.07, 0.075), (0.78, 0.80, 0.82)
    save("post", white)

    # Knotted wildlife fence, 2 m wide, 1.92 m high, tighter at the bottom
    n = 1024
    a = np.zeros((n, n))
    for k in range(13):
        x = int((k + 0.5) / 13 * n)
        a[:, x:x + 2] = 1
    y, step = 0.02, 0.05
    while y < 0.99:
        a[int(y * n):int(y * n) + 2] = 1
        for k in range(13):
            x = int((k + 0.5) / 13 * n)
            a[int(y * n) - 2:int(y * n) + 4, x - 2:x + 4] = 1  # knots
        y, step = y + step, min(step * 1.09, 0.105)
    a[-4:] = 1
    save("fence", np.dstack([np.full((n, n), g) for g in (0.40, 0.41, 0.42)] + [a]))
    sign_map()


def sign_map():
    """Invented sign: two generic words, two arrows, a distance. Drawn flat and photographed."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc, col = bpy.context.scene, bpy.context.scene.collection

    def paint(name, rgb):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        p = kit.shader(m)
        p.inputs["Base Color"].default_value = (0, 0, 0, 1)
        p.inputs["Specular IOR Level"].default_value = 0
        p.inputs["Emission Color"].default_value, p.inputs["Emission Strength"].default_value = (*rgb, 1), 1
        return m

    white, blue = paint("white", (0.62, 0.64, 0.64)), paint("blue", (0.012, 0.055, 0.20))
    flat = lambda pts, mat, z: kit.mesh("p", [(x, y, z) for x, y in pts], [range(len(pts))], mat)
    w, h = 3.2, 2.1
    rect = lambda x, y: [(-x, -y), (x, -y), (x, y), (-x, y)]
    flat(rect(w / 2, h / 2), blue, 0)
    flat(rect(w / 2 - 0.05, h / 2 - 0.05), white, 0.01)
    flat(rect(w / 2 - 0.085, h / 2 - 0.085), blue, 0.02)

    def text(words, x, y, size):
        t = bpy.data.curves.new("t", "FONT")
        t.body, t.size = words, size
        t.materials.append(white)
        o = bpy.data.objects.new("t", t)
        o.location = (x, y, 0.04)
        col.objects.link(o)

    def arrow(x, y, turn):
        shape = [(-0.045, -0.24), (0.045, -0.24), (0.045, 0.06), (0.17, -0.06), (0.17, 0.06), (0, 0.24), (-0.17, 0.06), (-0.17, -0.06), (-0.045, 0.06)]
        a, b = math.cos(turn), math.sin(turn)
        flat([(x + p * a - q * b, y + p * b + q * a) for p, q in shape], white, 0.04)

    arrow(-1.22, 0.62, 0)
    text("Zentrum", -0.82, 0.48, 0.44)
    flat([(-1.45, 0.24), (1.45, 0.24), (1.45, 0.265), (-1.45, 0.265)], white, 0.03)
    arrow(-1.22, -0.12, -math.pi / 4)
    text("Industrie", -0.82, -0.26, 0.44)
    text("1200 m", -0.82, -0.82, 0.36)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    cam.data.type, cam.data.ortho_scale, cam.location = "ORTHO", w, (0, 0, 2)
    col.objects.link(cam)
    sc.camera = cam
    kit.render(os.path.join(MAPS, "struct_sign.png"), 1024, 672, 8)


if __name__ == "__main__":
    make_maps()
