# blender --background --python cars.py -- [Muscle Tuner Bus FireTruck HotDog Cart] [fast]
# The six crate cars, modelled from "Vehicle Profiles/Modeling Handoff.md" and its side views. Real shapes in flat
# colours, one mesh a colour, no textures: the game can repaint them. Front is -Y, up is Z, 1 unit is 1 stud, z 0 is
# the road. "Paint" and "Trim" are the two colours a paint job replaces. Wheels are built once, outside face to +X.
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "UI Kit", "Crates"))
import kit
from kit import *
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)) # kit has one too

LOOK = { # what Paint and Trim are from the factory
	"Muscle": ("FF7616", "272535"), "Tuner": ("1455E7", "C48A48"), "Bus": ("FFB617", "292438"),
	"FireTruck": ("D31C2A", "FFF1D9"), "HotDog": ("F8AD43", "CB3C22"), "Cart": ("009F9D", "202F55")}
HEX.clear(); HEX.update(Dark="24222F", Tyre="1E1D27", Glass="1B3A66", Shine="6FA8E6", Metal="B4BCCB", Steel="7D8598", Head="FFF3C4", Tail="FF2B36", Amber="FFA51F",
	Yellow="FFD21F", Seat="8C5038", White="F4F1EC", Red="E0242E", Green="9FCA32", GreenDeep="6E9A1E", Tan="C98F52", Bread="E9A552", Milk="BFE2F2", Black="100F16", Cream="F8ECD0", Paint="FFFFFF", Trim="FFFFFF")
B, W = "Body", "Wheel"
lerp = lambda a, b, t: a + (b - a) * t

def along(points, y):
	"height at y on a line of (y, value) points, softly rounded at the corners"
	def at(q):
		if q <= points[0][0]: return points[0][1]
		for (a, u), (b, v) in zip(points, points[1:]):
			if q <= b: return lerp(u, v, (q - a) / (b - a))
		return points[-1][1]
	return sum(at(y + d) for d in (-.24, -.12, 0, .12, .24)) / 5

def loft(rings, color, group=B):
	n = len(rings[0]); v = [p for r in rings for p in r]; f = []
	for k in range(len(rings) - 1):
		f += [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for i in range(n)]
	return mesh(v, f + [tuple(range(n)), tuple(range(len(v) - n, len(v)))], color, group)

def bake(o):
	dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me; return o

def cut(o, wheels, r, inner):
	"wheel wells, lined in the dark"
	for y, z in wheels:
		for s in (-1, 1):
			c = cyl(r, 4, (s * (inner + 2), y, z), "Dark", B, 0, (0, 90, 0), 40); made.remove(c)
			m = o.modifiers.new("w", "BOOLEAN"); m.object = c; m.operation = "DIFFERENCE"; m.solver = "EXACT"; bpy.context.view_layer.update(); bake(o); bpy.data.objects.remove(c)
	return o

def liner(wheels, r, inner, outer):
	for y, z in wheels:
		for s in (-1, 1):
			cyl(r + .03, .1, (s * inner, y, z), "Black", B, 0, (0, 90, 0), 32)
			sweep(y, z, s, [(inner, r - .02), (outer, r - .02), (outer, r + .03), (inner, r + .03)], "Black", -8, 188)

def sweep(y, z, s, section, color, a0=0, a1=180, n=22):
	"a (x, radius) shape turned round a wheel, from the front (0) over the top"
	rings = []
	for i in range(n + 1):
		a = math.radians(lerp(a0, a1, i / n)); rings.append([(s * x, y - math.cos(a) * r, z + math.sin(a) * r) for x, r in section])
	return loft(rings, color)

def flare(wheels, r, x0, x1, wide, color="Paint", a0=-14, a1=194):
	for y, z in wheels:
		for s in (-1, 1): sweep(y, z, s, [(x0 - .3, r), (x1 - .06, r), (x1, r + .07), (x1 - .02, r + wide * .5), (x1 - .16, r + wide * .82), (x0 - .02, r + wide), (x0 - .3, r + wide)], color, a0, a1)

def side(profile, width, color, bevel=.14, seg=3, group=B):
	"a (y, z) outline pushed out to both sides, width(z) = half width"
	n = len(profile); v = [(-width(z), y, z) for y, z in profile] + [(width(z), y, z) for y, z in profile]
	return mesh(v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], color, group, bevel, seg=seg)

def slabs(pts, normal, thick, color, bevel=.03):
	"a flat polygon in space given some thickness"
	nn = Vector(normal).normalized(); p = [Vector(q) for q in pts]; n = len(p)
	return mesh([tuple(q - nn * .05) for q in p] + [tuple(q + nn * thick) for q in p], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], color, B, bevel, seg=1)

def shrink(p, d):
	n = len(p); area = sum(p[i][0] * p[(i + 1) % n][1] - p[(i + 1) % n][0] * p[i][1] for i in range(n)); s = -1 if area > 0 else 1; out = []
	for i in range(n):
		a, b, c = Vector(p[i - 1]), Vector(p[i]), Vector(p[(i + 1) % n]); e, f = (b - a).normalized(), (c - b).normalized()
		u, w = Vector((e.y, -e.x)) * s, Vector((f.y, -f.x)) * s; m = u + w; m = m / max(m.length_squared / 2, .4); out.append(tuple(b + m * d))
	return out

def pane(poly, width, frame=.09, glint=True, glass="Glass"):
	"a side window: (y, z) corners on a wall whose half width at z is width(z)"
	z0, z1 = min(z for _, z in poly), max(z for _, z in poly); tilt = (width(z0) - width(z1)) / max(z1 - z0, .01)
	for s in (-1, 1):
		at = lambda q: [(s * width(z), y, z) for y, z in q]
		if frame: slabs(at(shrink(poly, -frame)), (s, 0, tilt), .03, "Dark")
		slabs(at(poly), (s, 0, tilt), .06, glass)
		if glint:
			y0, y1 = min(y for y, _ in poly), max(y for y, _ in poly); h = z1 - z0; m = y0 + (y1 - y0) * .42
			for d, w in ((0, .2), (.34, .08)):
				g = [(m + d, z0 + h * .2), (m + d + w, z0 + h * .2), (m + d + w + h * .5, z1 - h * .14), (m + d + h * .5, z1 - h * .14)]
				if max(q[0] for q in g) < y1 - .1: slabs(at(g), (s, 0, tilt), .08, "Shine", 0)

def screen(corners, normal, frame=.1, glint=.3):
	"front or rear glass: four corners, bottom left, bottom right, top right, top left"
	c = [Vector(p) for p in corners]; mid = sum(c, Vector()) / 4
	slabs([mid + (p - mid) * 1.0 + (p - mid).normalized() * frame for p in c], normal, .03, "Dark"); slabs(c, normal, .06, "Glass")
	P = lambda u, v: c[0].lerp(c[1], u).lerp(c[3].lerp(c[2], u), v)
	for u, w in ((glint, .09), (glint + .13, .035)): slabs([P(u, .12), P(u + w, .12), P(u + w + .16, .88), P(u + .16, .88)], normal, .08, "Shine", 0)

class Skin:
	"puts lines and handles exactly on a curved body"
	def __init__(s, o): me = o.data; s.t = BVHTree.FromPolygons([o.matrix_world @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
	def x(s, y, z, way):
		h = s.t.ray_cast(Vector((way * 9, y, z)), Vector((-way, 0, 0)))[0]; return h.x if h else None
	def top(s, x, y): h = s.t.ray_cast(Vector((x, y, 9)), Vector((0, 0, -1)))[0]; return h.z if h else None
	def seam(s, pts, r=.022, color="Dark"):
		for w in (-1, 1):
			p = []
			for (a, b), (c, d) in zip(pts, pts[1:]):
				k = max(2, int(math.hypot(c - a, d - b) / .3))
				p += [(lerp(a, c, i / k), lerp(b, d, i / k)) for i in range(k)]
			p.append(pts[-1]); q = [(s.x(y, z, w), y, z) for y, z in p]; q = [u for u in q if u[0] is not None]
			if len(q) > 1: tube(q, r, color, B, 4)
	def lines(s, pts, r=.022, color="Dark"):
		for w in (-1, 1):
			p = []
			for (a, b), (c, d) in zip(pts, pts[1:]):
				k = max(2, int(math.hypot(c - a, d - b) / .3)); p += [(lerp(a, c, i / k), lerp(b, d, i / k)) for i in range(k)]
			p.append(pts[-1]); tube([(w * x, y, s.top(w * x, y)) for x, y in p], r, color, B, 4)

def rounded(w, h, r, n=5):
	pts = []
	for cx, cz, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
		pts += [(cx + r * math.cos(math.radians(a0 + 90 * i / n)), cz + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
	return pts
def plate(w, h, r, at, color, depth=.12, bevel=.03, rot=(0, 0, 0), group=B): return prism(rounded(w, h, r), depth, at, color, group, bevel, rot)
def hoop(w, h, r, at, tubr, color):
	p = [(at[0] + x, at[1], at[2] + z) for x, z in rounded(w, h, r)]; return tube(p + p[:2], tubr, color, B, 6)
def lamp(r, at, color, rim="Dark", deep=.14, face=-1):
	cyl(r + .1, deep, at, rim, B, .03, (90, 0, 0), 26); cyl(r, deep, (at[0], at[1] + face * .07, at[2]), color, B, .04, (90, 0, 0), 24)

def tyre(r, w, rim): # a tyre with a real hole for the rim
	s = [(-w / 2 + .1, rim), (-w / 2, rim + .1), (-w / 2, r - .14), (-w / 2 + .14, r), (w / 2 - .14, r), (w / 2, r - .14), (w / 2, rim + .1), (w / 2 - .1, rim)]
	n = 36; rings = [[(x, math.cos(i * math.tau / n) * q, math.sin(i * math.tau / n) * q) for x, q in s] for i in range(n)]; m = len(s)
	mesh([p for g in rings for p in g], [(k * m + i, k * m + (i + 1) % m, ((k + 1) % n) * m + (i + 1) % m, ((k + 1) % n) * m + i) for k in range(n) for i in range(m)], "Tyre", W)
def wcyl(r, h, x, color, bevel=.03, n=28, r2=None): return cyl(r, h, (x, 0, 0), color, W, bevel, (0, 90, 0), n, r2)
def spokes(count, r0, r1, wide, x, color, split=0, taper=.7, deep=.16):
	for i in range(count):
		a = i * 360 / count
		for d in ((-split, split) if split else (0,)):
			o = box((deep, wide, r1 - r0), (0, 0, 0), color, W, .03, top=(1, taper)); t = math.radians(a + d); m = (r0 + r1) / 2
			o.location = (x, -math.sin(t) * m, math.cos(t) * m); o.rotation_euler = (t, 0, 0)

def coupe(P, belt, w, nose, tail, low, crease=1.95, plan=((-7, .9), (-6.3, .97), (-5, 1), (5, 1), (6.4, .97), (7, .92))):
	"the lower body: one smooth skin along the car"
	rings = []; n = int((tail - nose) / .28)
	for i in range(n + 1):
		y = lerp(nose, tail, i / n); t = along(belt, y); k = w * along(plan, y)
		h = [(.9 * k, low), (k - .05, low + .16), (k, crease), (k * .972, t - .5), (k * .945, t - .24), (k * .89, t - .07), (k * .8, t), (k * .42, t + .05), (0, t + .06)]
		rings.append([(x, y, z) for x, z in h] + [(-x, y, z) for x, z in h[-2::-1]])
	return loft(rings, P)

def Muscle():
	wh = [(-4.25, 1.4), (4.5, 1.4)]; r = 1.56
	belt = [(-6.75, 2.95), (-5.8, 3.12), (-2.4, 3.38), (1.9, 3.36), (3.0, 3.68), (5.2, 3.74), (6.7, 3.5)]
	o = cut(bake(coupe("Paint", belt, 3.2, -6.72, 6.75, .75)), wh, r, 1.9); sk = Skin(o); liner(wh, r, 1.9, 3.1)
	flare(wh[:1], r, 3.12, 3.6, .4); flare(wh[1:], r, 3.12, 3.62, .52)
	# cabin
	cab = [(-2.5, 3.2), (-.62, 4.62), (.5, 4.8), (1.9, 4.8), (3.0, 4.62), (4.75, 3.62), (4.75, 3.2)]; wd = lambda z: lerp(2.86, 2.12, (z - 3.2) / 1.6)
	side(cab, wd, "Paint", .16)
	screen([(-2.3, -2.12, 3.52), (2.3, -2.12, 3.52), (1.86, -.8, 4.5), (-1.86, -.8, 4.5)], (0, -1.42, 1.88)); screen([(2.2, 4.52, 3.78), (-2.2, 4.52, 3.78), (-1.86, 3.2, 4.52), (1.86, 3.2, 4.52)], (0, 1, 1.75))
	pane([(-1.72, 3.52), (1.66, 3.52), (1.42, 4.52), (-.42, 4.52)], wd); pane([(1.86, 3.52), (2.85, 3.7), (3.1, 3.86), (2.52, 4.44), (1.64, 4.52)], wd, glint=False)
	# hood, black with two scoops
	for q in ([(-2.55, -6.45), (2.55, -6.45), (2.62, -2.55), (-2.62, -2.55)],):
		m, k = 14, 9; v = []; f = []
		for j in range(m + 1):
			y = lerp(-6.4, -2.35, j / m); hw = lerp(2.62, 2.5, abs(j / m - .5) * 2)
			for i in range(k + 1): x = lerp(-hw, hw, i / k); v.append((x, y, sk.top(x, y) + .035))
		f = [(j * (k + 1) + i, j * (k + 1) + i + 1, (j + 1) * (k + 1) + i + 1, (j + 1) * (k + 1) + i) for j in range(m) for i in range(k)]; mesh(v, f, "Trim", B)
	for s in (-1, 1):
		box((1.5, 2.3, .42), (s * 1.12, -4.05, 3.42), "Trim", B, .12, (3.5, 0, 0), (.86, .74), 3); plate(1.16, .24, .1, (s * 1.12, -5.1, 3.4), "Black", .1, .02, (-16, 0, 0)); hoop(1.2, .28, .12, (s * 1.12, -5.13, 3.4), .035, "Steel")
	box((.9, 3.4, .1), (0, -4.3, 3.36), "Trim", B, .05, (4.5, 0, 0))
	# face
	plate(5.7, .98, .22, (0, -6.72, 2.42), "Black", .3, .05); box((5.9, .5, .32), (0, -6.62, 3.02), "Paint", B, .12, seg=3)
	for i in range(4): box((3.0, .06, .05), (0, -6.9, 2.1 + i * .2), "Dark", B, 0)
	for i in range(7): box((.05, .06, .8), (-1.35 + i * .45, -6.9, 2.4), "Dark", B, 0)
	for x in (1.72, 2.42):
		for s in (-1, 1): cyl(.34, .12, (s * x, -6.92, 2.42), "Dark", B, .03, (90, 0, 0), 26); cyl(.31, .12, (s * x, -6.95, 2.42), "Head", B, .02, (90, 0, 0), 26); cyl(.2, .14, (s * x, -6.97, 2.42), "Black", B, .02, (90, 0, 0), 22)
	box((6.3, .7, 1.1), (0, -6.62, 1.32), "Paint", B, .16, top=(.985, .96), seg=3); plate(3.5, .62, .16, (0, -6.95, 1.18), "Black", .1, .02)
	for i in range(3): box((3.3, .06, .05), (0, -7.0, 1.0 + i * .18), "Dark", B, 0)
	for s in (-1, 1): plate(.8, .6, .14, (s * 2.45, -6.95, 1.2), "Black", .1, .02)
	mesh([(-3.4, -5.9, .42), (3.4, -5.9, .42), (3.35, -7.1, .42), (-3.35, -7.1, .42), (-3.3, -5.9, .68), (3.3, -5.9, .68), (3.2, -6.95, .62), (-3.2, -6.95, .62)], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], "Dark", B, .06)
	for s in (-1, 1):
		box((.5, 5.5, .5), (s * 3.12, .1, .7), "Dark", B, .1); box((.08, .6, .4), (s * 1.9, -6.85, .8), "Dark", B, .02)
		box((.75, .5, .42), (s * 3.02, -1.75, 3.72), "Paint", B, .14, top=(.9, .8), seg=3); box((.5, .12, .12), (s * 2.75, -1.6, 3.5), "Dark", B, .02); box((.6, .06, .3), (s * 3.02, -1.5, 3.72), "Glass", B, .02)
		x = sk.x(1.35, 2.95, s); box((.12, .62, .15), (x, 1.35, 2.95), "Paint", B, .05)
	# tail
	plate(6.0, 1.0, .2, (0, 6.76, 2.72), "Black", .2, .04)
	for s in (-1, 1): hoop(2.3, .46, .2, (s * 1.72, 6.9, 2.74), .085, "Tail"); box((1.7, .08, .07), (s * 1.72, 6.88, 2.74), "Tail", B, 0)
	box((5.9, .85, .16), (0, 6.5, 3.72), "Trim", B, .06, (-10, 0, 0), (.99, .8)); box((5.9, .25, .34), (0, 6.85, 3.82), "Trim", B, .06, (-14, 0, 0))
	box((6.3, .7, 1.15), (0, 6.6, 1.62), "Paint", B, .16, top=(.985, .96), seg=3); box((6.1, .7, .62), (0, 6.65, .86), "Dark", B, .1, seg=2); plate(1.7, .72, .08, (0, 6.98, 1.62), "Black", .1, .02)
	for s in (-1, 1): plate(1.15, .5, .12, (s * 2.35, 6.98, .92), "Metal", .3, .05); plate(.86, .26, .07, (s * 2.35, 7.13, .92), "Black", .06, 0)
	for x in (-1.1, 0, 1.1): box((.09, .5, .42), (x, 6.95, .78), "Dark", B, .02)
	sk.seam([(-2.0, 3.25), (-2.02, 1.1), (1.55, 1.1), (1.82, 2.2), (1.72, 3.2)])
	for y, z in wh:
		for s in (-1, 1): box((.3, .42, .95), (s * 2.55, y + .62, z + .1), "Red", B, .08)
	# wheel
	tyre(1.4, 1.3, 1.02); wcyl(1.04, .14, .28, "Dark", 0); wcyl(1.05, .9, -.05, "Dark", 0); wcyl(.8, .1, .36, "Steel", 0); spokes(5, .1, 1.02, .24, .52, "Trim", 9, .8); wcyl(.24, .2, .56, "Trim"); hw = [(.6, 1.03), (.68, 1.03), (.68, .93), (.6, .93)]
	ring(1.06, .92, .62, "Trim")
	return wh, 3.0

def ring(r0, r1, x, color, h=.12, group=W):
	n = 36; v = []; f = []
	for i in range(n):
		a = i * math.tau / n; c, s = math.cos(a), math.sin(a); v += [(x - h, c * r0, s * r0), (x, c * r0, s * r0), (x, c * r1, s * r1), (x - h, c * r1, s * r1)]
	for i in range(n): j = (i + 1) % n; f += [(i * 4 + k, i * 4 + (k + 1) % 4, j * 4 + (k + 1) % 4, j * 4 + k) for k in range(4)]
	return mesh(v, f, color, group)

def Tuner():
	wh = [(-3.85, 1.27), (4.05, 1.27)]; r = 1.44
	belt = [(-6.4, 2.55), (-5.9, 2.72), (-4.2, 2.95), (-2, 3.12), (3.4, 3.16), (4.6, 3.32), (6.4, 3.2)]
	o = cut(bake(coupe("Paint", belt, 3.1, -6.4, 6.45, .72, 1.75, ((-7, .93), (-6.2, .97), (-5, 1), (5, 1), (6.4, .98)))), wh, r, 1.85); sk = Skin(o); liner(wh, r, 1.85, 3.0)
	flare(wh[:1], r, 3.03, 3.28, .24); flare(wh[1:], r, 3.03, 3.3, .34)
	cab = [(-2.15, 3.0), (-.42, 4.42), (.1, 4.56), (2.5, 4.56), (2.95, 4.44), (4.5, 3.2), (4.5, 3.0)]; wd = lambda z: lerp(2.78, 2.12, (z - 3) / 1.56)
	side(cab, wd, "Paint", .13)
	screen([(-2.28, -1.78, 3.32), (2.28, -1.78, 3.32), (1.88, -.56, 4.32), (-1.88, -.56, 4.32)], (0, -1.42, 1.73)); screen([(2.2, 4.2, 3.46), (-2.2, 4.2, 3.46), (-1.88, 3.08, 4.34), (1.88, 3.08, 4.34)], (0, 1.24, 1.55))
	pane([(-1.42, 3.3), (1.95, 3.3), (1.78, 4.3), (-.22, 4.3)], wd); pane([(2.2, 3.3), (3.42, 3.3), (2.42, 4.26), (2.03, 4.3)], wd, glint=False)
	# hood
	sk.lines([(1.55, -6.0), (1.75, -4), (2.1, -2.2)], .03); z = sk.top(0, -4.2); box((2.1, 1.15, .13), (0, -4.2, z + .03), "Dark", B, .05, (4, 0, 0), (.9, .8))
	for i in range(3): box((1.7, .12, .08), (0, -4.5 + i * .3, z + .08 + i * .02), "Black", B, 0, (4, 0, 0))
	# face
	for s in (-1, 1):
		plate(1.55, .56, .12, (s * 2.05, -6.42, 2.28), "Dark", .3, .05); plate(1.4, .42, .08, (s * 2.05, -6.55, 2.28), "Steel", .1, .02)
		for x in (1.72, 2.36): cyl(.18, .12, (s * x, -6.6, 2.28), "Head", B, .03, (90, 0, 0), 20)
	plate(2.4, .42, .08, (0, -6.42, 2.28), "Black", .16, .02); box((6.15, .5, .26), (0, -6.35, 2.62), "Paint", B, .1, seg=3)
	box((6.2, .75, 1.32), (0, -6.38, 1.32), "Paint", B, .15, top=(.98, .94), seg=3); plate(2.6, .95, .1, (0, -6.74, 1.22), "Black", .12, .02); plate(2.35, .72, .06, (0, -6.8, 1.2), "Metal", .1, .02)
	for i in range(5): box((2.3, .05, .035), (0, -6.87, .95 + i * .125), "Steel", B, 0)
	for s in (-1, 1): plate(.95, .55, .1, (s * 2.2, -6.75, 1.05), "Black", .1, .02); plate(.42, .22, .05, (s * 2.35, -6.77, 1.7), "Head", .08, .02)
	box((6.3, .95, .2), (0, -6.4, .52), "Dark", B, .06, top=(.98, .9))
	for s in (-1, 1):
		box((.4, 4.9, .34), (s * 3.02, .1, .72), "Paint", B, .1); box((.42, 5.0, .14), (s * 3.06, .1, .5), "Dark", B, .04)
		box((.62, .44, .42), (s * 3.0, -1.35, 3.5), "White", B, .1, seg=3); box((.5, .1, .1), (s * 2.7, -1.25, 3.3), "Dark", B, .02); box((.5, .05, .3), (s * 3.0, -1.12, 3.5), "Glass", B, .02)
		x = sk.x(1.35, 2.72, s); box((.12, .55, .16), (x, 1.35, 2.72), "Paint", B, .05)
	# wing on two posts
	for s in (-1, 1): side_post = box((.2, .75, .95), (s * 1.95, 5.65, 3.6), "Paint", B, .06, (-14, 0, 0), (1, .7)); box((.2, 1.35, .72), (s * 3.0, 5.95, 4.16), "Paint", B, .08, (4, 0, 0), (1, .92))
	box((5.9, 1.0, .17), (0, 5.95, 4.14), "Paint", B, .07, (4, 0, 0))
	# tail
	for s in (-1, 1):
		for x in (1.5, 2.45): cyl(.46, .12, (s * x, 6.46, 2.72), "Dark", B, .02, (90, 0, 0), 28); ring_y(.4, .2, (s * x, 6.55, 2.72), "Tail"); cyl(.13, .1, (s * x, 6.53, 2.72), "Tail", B, 0, (90, 0, 0), 16)
	box((6.25, .75, 1.35), (0, 6.35, 1.52), "Paint", B, .15, top=(.98, .94), seg=3); plate(1.5, .7, .07, (0, 6.76, 1.72), "Black", .08, .02); box((4.4, .6, .4), (.6, 6.5, .72), "Dark", B, .06)
	for x in (-.7, .2, 1.1, 2.0): box((.08, .45, .36), (x, 6.72, .62), "Dark", B, .02)
	cyl(.4, 1.1, (-2.15, 6.5, .78), "Metal", B, .05, (90, 0, 0), 26); cyl(.42, .16, (-2.15, 7.0, .78), "Shine", B, .03, (90, 0, 0), 26); cyl(.31, .05, (-2.15, 7.09, .78), "Black", B, 0, (90, 0, 0), 22)
	sk.seam([(-1.85, 3.05), (-1.9, 1.05), (1.9, 1.05), (2.12, 1.6), (2.12, 3.05)]); sk.seam([(4.9, 2.15), (5.6, 2.15), (5.6, 2.75), (4.9, 2.75), (4.9, 2.15)])
	for y, z in wh:
		for s in (-1, 1): box((.3, .4, .85), (s * 2.45, y - .5, z + .05), "Yellow", B, .08)
	tyre(1.27, 1.15, .95); wcyl(.97, .8, -.05, "Dark", 0); wcyl(.7, .1, .32, "Steel", 0); spokes(6, .1, .95, .27, .46, "Trim", 0, .75); wcyl(.26, .2, .5, "Trim"); wcyl(.12, .1, .6, "Metal"); ring(.98, .85, .56, "Trim")
	return wh, 2.85

def ring_y(r0, r1, at, color, h=.08):
	o = ring(r0, r1, 0, color, h, B); o.location = at; o.rotation_euler = (0, 0, math.radians(90)); return o

def Bus():
	wh = [(-4.75, 1.35), (3.85, 1.35)]; r = 1.55
	W0 = 3.3; wd = lambda z: W0
	o = side([(-3.6, .95), (-3.6, 7.1), (6.9, 7.1), (6.9, .95)], wd, "Paint", .14); cut(bake(o), wh, r, 2.0)
	rings = [] # roof
	for y, k in ((-3.95, .8), (-3.8, .94), (-3.5, 1), (6.75, 1), (7.02, .94), (7.12, .8)):
		rings.append([(x * k * W0, y, 7.0 + h * k) for x, h in ((1.02, 0), (1.02, .22), (.96, .55), (.8, .84), (.5, 1.03), (0, 1.12), (-.5, 1.03), (-.8, .84), (-.96, .55), (-1.02, .22), (-1.02, 0))])
	loft(rings, "Paint")
	for y in (-2.2, 0, 2.2, 4.4, 6.2): loft([[(x * W0 * 1.012, y + d, 7.0 + h * 1.035) for x, h in ((1.02, 0), (1.02, .22), (.96, .55), (.8, .84), (.5, 1.03), (0, 1.12), (-.5, 1.03), (-.8, .84), (-.96, .55), (-1.02, .22), (-1.02, 0))] for d in (-.09, .09)], "Paint")
	box((6.95, 11, .14), (0, 1.55, 7.02), "Paint", B, .05)
	# hood and fenders
	h = side([(-7.0, 1.2), (-7.0, 3.35), (-6.5, 3.72), (-3.5, 4.35), (-3.5, 1.2)], lambda z: lerp(2.25, 1.85, max(0, z - 2.6) / 1.75) if z > 2.6 else 2.25, "Paint", .24, 4); f2 = box((6.3, 3.1, 1.9), (0, -4.95, 2.1), "Paint", B, .3, top=(.94, .9), seg=4)
	cut(bake(f2), wh[:1], r, 2.0); cut(bake(h), wh[:1], r, 2.0); liner(wh, r, 2.0, 3.15); flare(wh, r, 3.2, 3.52, .4)
	plate(2.9, 1.72, .16, (0, -7.02, 2.42), "Metal", .2, .06); plate(2.5, 1.36, .08, (0, -7.1, 2.42), "Black", .1, .02)
	for i in range(7): box((.18, .1, 1.3), (-1.05 + i * .35, -7.17, 2.42), "Steel", B, .03)
	for s in (-1, 1): lamp(.46, (s * 2.2, -6.62, 2.35), "Head", "Dark", .5); box((.1, .5, .22), (s * 3.02, -6.0, 2.55), "Amber", B, .04)
	box((6.7, .8, .95), (0, -7.05, 1.0), "Dark", B, .16, seg=3)
	for s in (-1, 1): box((.75, .3, .7), (s * 1.7, -7.45, 1.0), "Dark", B, .1); tube([(s * 2.5, -6.0, 2.9), (s * 2.75, -6.1, 3.6)], .07, "Dark"); box((.62, .3, .7), (s * 2.8, -6.12, 3.95), "Dark", B, .12, seg=3)
	# glass
	for s in (-1, 1): plate(2.95, 1.9, .16, (s * 1.55, -3.66, 5.6), "Dark", .12, .03); plate(2.72, 1.68, .1, (s * 1.55, -3.72, 5.6), "Glass", .1, .02); slabs([(s * 1.55 - .7, -3.78, 4.95), (s * 1.55 - .35, -3.78, 4.95), (s * 1.55 + .75, -3.78, 6.3), (s * 1.55 + .4, -3.78, 6.3)], (0, -1, 0), .02, "Shine", 0); tube([(s * .3 + s * .9, -3.82, 4.7), (s * .4, -3.84, 5.15)], .05, "Dark")
	pane([(-3.05, 4.72), (-1.75, 4.72), (-1.75, 6.5), (-2.85, 6.5)], wd)
	for i in range(4): y = -1.35 + i * 2.06; pane([(y, 4.72), (y + 1.75, 4.72), (y + 1.75, 6.5), (y, 6.5)], wd); [slabs([(s * 3.31, y + .4, 4.74), (s * 3.31, y + 1.55, 4.74), (s * 3.31, y + 1.55, 5.32), (s * 3.31, y + .5, 5.32)], (s, 0, 0), .07, "Seat", .02) for s in (-1, 1)]
	# folding door on the right
	box((.1, 1.45, 4.6), (3.33, -2.45, 4.15), "Dark", B, .03)
	for y in (-2.8, -2.1): box((.1, .62, 4.4), (3.38, y, 4.15), "Paint", B, .04); box((.08, .4, 3.7), (3.43, y, 4.3), "Glass", B, .03)
	for z, y0 in ((4.05, -1.5), (3.0, -1.5)):
		for s in (-1, 1): box((.14, 8.25 if z > 3.5 else 3.7, .3), (s * 3.36, 2.65 if z > 3.5 else .35, z), "Trim", B, .06)
	for s in (-1, 1): box((.14, 1.25, .3), (s * 3.36, 6.15, 3.0), "Trim", B, .06); tube([(s * 3.1, -3.7, 6.6), (s * 3.75, -4.1, 6.6), (s * 3.75, -4.1, 6.2)], .07, "Dark"); tube([(s * 3.1, -3.7, 4.5), (s * 3.75, -4.1, 4.5), (s * 3.75, -4.1, 5)], .07, "Dark"); box((.62, .34, 1.35), (s * 3.75, -4.1, 5.55), "Dark", B, .13, seg=3)
	# stop sign, left
	box((.14, .5, .5), (-3.42, -1.55, 4.05), "Dark", B, .04)
	oc = lambda q: [(math.cos(math.radians(22.5 + 45 * i)) * q, math.sin(math.radians(22.5 + 45 * i)) * q) for i in range(8)]
	prism(oc(.78), .1, (-3.52, -.75, 4.05), "White", B, .02, (0, 0, 90)); prism(oc(.64), .16, (-3.53, -.75, 4.05), "Red", B, .02, (0, 0, 90))
	# round lamps over both ends
	for face, y in ((-1, -3.86), (1, 7.0)):
		plate(2.3, .72, .2, (0, y, 7.42), "Paint", .3, .05)
		for s in (-1, 1): plate(1.7, .78, .24, (s * 2.05, y + face * .02, 7.38), "Dark", .3, .06); [cyl(.27, .16, (s * x, y + face * .2, 7.38), c, B, .06, (90, 0, 0), 20) for x, c in ((2.4, "Tail"), (1.7, "Amber"))]
	# back
	plate(3.1, 4.9, .14, (0, 6.92, 4.35), "Dark", .08, 0); plate(2.98, 4.78, .1, (0, 6.95, 4.35), "Paint", .12, .03); plate(2.15, 2.15, .16, (0, 7.02, 5.4), "Dark", .08, .02); plate(1.92, 1.92, .1, (0, 7.05, 5.4), "Glass", .1, .02); box((.24, .16, .7), (-1.05, 7.08, 3.7), "Dark", B, .06)
	slabs([(-.55, 7.11, 4.7), (-.2, 7.11, 4.7), (.6, 7.11, 6.1), (.25, 7.11, 6.1)], (0, 1, 0), .02, "Shine", 0)
	for s in (-1, 1): [lamp(.38, (s * 2.3, 6.96, z), "Tail", "Dark", .16, 1) for z in (4.15, 3.1)]
	box((6.8, .75, .9), (0, 7.05, 1.05), "Dark", B, .16, seg=3)
	for s in (-1, 1): box((.75, .3, .65), (s * 1.5, 7.42, 1.05), "Dark", B, .1); box((.3, 5.4, .3), (s * 3.15, -.4, .92), "Dark", B, .06)
	tyre(1.35, 1.25, .84); wcyl(.86, .9, -.02, "Paint", .04); ring(.86, .62, .55, "Paint", .16); wcyl(.6, .1, .46, "Paint", .02); wcyl(.3, .3, .6, "Metal", .1, 22)
	for i in range(8): a = i * math.tau / 8; cyl(.075, .06, (.53, math.cos(a) * .48, math.sin(a) * .48), "Dark", W, 0, (0, 90, 0), 10)
	return wh, 2.85

def FireTruck():
	wh = [(-3.85, 1.42), (4.15, 1.42)]; r = 1.62; W0 = 3.3
	cabw = lambda z: lerp(3.3, 3.12, max(0, z - 4) / 2.5) if z > 4 else 3.3
	c = side([(-6.6, 1.0), (-6.6, 3.9), (-6.0, 6.45), (-1.35, 6.45), (-1.35, 1.0)], cabw, "Paint", .2, 4); cut(bake(c), wh[:1], r, 1.95)
	b = side([(-1.4, 1.0), (-1.4, 5.95), (6.9, 5.95), (6.9, 1.0)], lambda z: W0, "Paint", .1); cut(bake(b), wh[1:], r, 1.95); liner(wh, r, 1.95, 3.15)
	# cream cap on the cab: a second skin over the top half
	side([(-6.38, 4.85), (-6.06, 6.52), (-1.3, 6.52), (-1.3, 4.05), (-6.5, 4.05), (-6.62, 4.2)][::-1], lambda z: cabw(z) + .035, "Trim", .2, 4)
	screen_y = lambda z: lerp(-6.6, -6.04, (z - 3.9) / 2.55) - .02
	for s in (-1, 1): screen([(s * 1.5 - 1.35, screen_y(4.4), 4.4), (s * 1.5 + 1.35, screen_y(4.4), 4.4), (s * 1.5 + 1.3, screen_y(6.1), 6.1), (s * 1.5 - 1.3, screen_y(6.1), 6.1)], (0, -1, .22), .08, .2); tube([(s * 1.9, screen_y(4.35) - .1, 4.35), (s * .7, screen_y(5) - .1, 5.0)], .05, "Dark")
	k = lambda z: cabw(z) + .04
	pane([(-5.65, 4.4), (-3.75, 4.4), (-3.75, 6.0), (-5.4, 6.0)], k, .07); pane([(-3.25, 4.6), (-1.85, 4.6), (-1.85, 6.0), (-3.25, 6.0)], k, .07)
	for s in (-1, 1): box((.08, 5.1, .62), (s * 3.31, -3.95, 3.05), "Trim", B, .02); box((.1, .6, .16), (s * 3.36, -3.9, 3.75), "Dark", B, .04); box((.08, 5.0, .62), (s * 3.31, 4.3, 3.05), "Trim", B, .02)
	flare(wh, r, 3.24, 3.52, .36)
	sk = [(-3.5, 6.3), (-3.5, 3.4)]
	for s in (-1, 1): tube([(s * 3.36, y, z) for y, z in sk], .025, "Dark", B, 4); tube([(s * 3.36, -5.7, 6.2), (s * 3.36, -5.75, 3.2)], .025, "Dark", B, 4)
	# face
	plate(3.0, 1.95, .16, (0, -6.64, 2.75), "Metal", .22, .06); plate(2.6, 1.6, .08, (0, -6.74, 2.75), "Black", .1, .02)
	for i in range(5): box((2.55, .12, .15), (0, -6.8, 2.13 + i * .31), "Metal", B, .04)
	for s in (-1, 1):
		for z in (3.3, 2.35): plate(.95, .82, .14, (s * 2.4, -6.66, z), "Tan", .2, .05); plate(.72, .6, .1, (s * 2.4, -6.76, z), "Head", .12, .05)
	box((6.9, .85, 1.0), (0, -6.95, 1.05), "Metal", B, .14, seg=3)
	for s in (-1, 1): plate(1.0, .4, .06, (s * 2.4, -7.36, 1.08), "Steel", .08, .02); box((.4, .25, .7), (s * 1.0, -7.4, 1.05), "Metal", B, .08); tube([(s * 3.1, -6.1, 6.0), (s * 3.8, -6.3, 6.05), (s * 3.8, -6.3, 5.6)], .08, "Metal"); tube([(s * 3.2, -6.1, 3.85), (s * 3.8, -6.3, 3.85), (s * 3.8, -6.3, 4.4)], .08, "Metal"); box((.62, .4, 1.4), (s * 3.8, -6.3, 5.0), "Metal", B, .16, seg=3)
	# pump panel and shutters
	for s in (-1, 1):
		box((.12, 2.05, 2.5), (s * 3.33, .25, 3.65), "Dark", B, .05); box((.1, 2.3, .14), (s * 3.36, .25, 4.95), "Steel", B, .03)
		for i in range(3): y = -.4 + i * .65; cyl(.29, .1, (s * 3.42, y, 4.45), "Metal", B, .02, (0, 90, 0), 20); cyl(.23, .1, (s * 3.46, y, 4.45), "White", B, 0, (0, 90, 0), 18); box((.04, .05, .2), (s * 3.52, y, 4.5), "Red", B, 0, (30, 0, 0))
		for y in (-.2, .7): cyl(.27, .3, (s * 3.48, y, 3.2), "Amber", B, .05, (0, 90, 0), 18); cyl(.15, .06, (s * 3.64, y, 3.2), "Black", B, 0, (0, 90, 0), 14); box((.16, .6, .14), (s * 3.48, y, 3.66), "Amber", B, .04); box((.14, .12, .3), (s * 3.45, y, 3.5), "Amber", B, .02)
		box((.14, 3.8, 2.25), (s * 3.32, 4.45, 4.55), "Metal", B, .06); box((.12, 3.5, 1.95), (s * 3.37, 4.45, 4.55), "Steel", B, 0)
		for i in range(7): box((.12, 3.46, .24), (s * 3.4, 4.45, 3.72 + i * .278), "Metal", B, .05)
		for y in (3.2, 5.7): box((.1, .5, .12), (s * 3.48, y, 3.62), "Dark", B, .03)
	box((6.75, 8.3, .16), (0, 2.75, 5.98), "Trim", B, .05); box((6.3, 7.9, .14), (0, 2.75, 6.03), "Steel", B, 0)
	# beacons
	for s in (-1, 1): cyl(.52, .16, (s * 2.0, -5.0, 6.6), "Metal", B, .04, n=24); cyl(.42, .62, (s * 2.0, -5.0, 6.95), "Tail", B, .16, n=24, r2=.34)
	# ladder on its turntable
	cyl(1.35, .28, (0, 4.6, 6.2), "Paint", B, .08, n=36); cyl(1.1, .3, (0, 4.6, 6.42), "Paint", B, .08, n=36)
	for s in (-1, 1): prism([(-.85, 0), (.75, 0), (.42, 1.15), (.1, 1.35), (-.3, 1.2)], .26, (s * 1.02, 4.7, 6.5), "Paint", B, .06, (0, 0, 90)); cyl(.24, .2, (s * 1.2, 4.85, 7.4), "Metal", B, .05, (0, 90, 0), 18)
	for s in (-1, 1):
		for z in (7.05, 7.78): box((.2, 12.9, .17), (s * .78, -.55, z), "Metal", B, .05)
		z0, z1, n = 7.1, 7.72, 18
		for i in range(n): y = -6.75 + i * .69; a, c_ = (z0, z1) if i % 2 == 0 else (z1, z0); tube([(s * .78, y, a), (s * .78, y + .69, c_)], .055, "Metal", B, 5)
		for y in (-6.95, 5.85): box((.22, .22, .9), (s * .78, y, 7.41), "Metal", B, .06)
	for i in range(13): cyl(.07, 1.5, (0, -6.6 + i * 1.0, 7.1), "Metal", B, 0, (0, 90, 0), 8)
	box((2.0, .5, .75), (0, -1.0, 6.5), "Steel", B, .08, top=(.85, .6))
	# back: hose reel between the lamps
	plate(3.9, 3.0, .2, (0, 6.92, 4.35), "Metal", .16, .05); plate(3.35, 2.5, .12, (0, 6.98, 4.35), "Black", .1, .02)
	for i in range(6): torus = cyl(1.02 - .0 * i, .36, (-.95 + i * .38, 6.75, 4.35), "Red", B, .15, (0, 90, 0), 26)
	for x in (-1.25, 1.3): cyl(1.12, .12, (x, 6.7, 4.35), "Metal", B, .03, (0, 90, 0), 28)
	cyl(.16, .7, (.75, 7.85, 3.75), "Amber", B, .04, (50, 0, 20), 16, .22); cyl(.24, .22, (.83, 8.05, 3.55), "Amber", B, .03, (50, 0, 20), 16)
	for s in (-1, 1):
		for z, col in ((5.3, "Amber"), (4.15, "Tail")): plate(.95, .95, .16, (s * 2.6, 6.95, z), "Dark", .12, .03); plate(.76, .76, .12, (s * 2.6, 7.03, z), col, .12, .05)
	box((6.5, .1, 1.0), (0, 6.95, 2.3), "Red", B, .02)
	for i in range(3):
		for s in (-1, 1): x = s * (.12 + i * 1.1); a = [(x, 2.72 - .0), (x + s * .5, 2.72), (x + s * 1.0, 1.84), (x + s * .5, 1.84)]; a = [(max(-3.2, min(3.2, p)), q) for p, q in a]; slabs([(p, 7.0, q) for p, q in a], (0, 1, 0), .04, "Yellow", 0)
	box((6.8, .6, .7), (0, 7.0, 1.2), "Dark", B, .1)
	for s in (-1, 1): box((1.35, .85, .95), (s * 2.75, 7.0, 1.3), "Metal", B, .14, seg=3); box((.3, 4.7, .35), (s * 3.15, .15, 1.0), "Dark", B, .05)
	tyre(1.42, 1.3, .86); wcyl(.88, .9, 0, "Metal", .04); ring(.88, .66, .58, "Metal", .16); wcyl(.64, .1, .48, "Steel", .02); wcyl(.32, .3, .6, "Paint", .1, 22)
	for i in range(8): a = i * math.tau / 8; cyl(.07, .1, (.55, math.cos(a) * .5, math.sin(a) * .5), "Metal", W, 0, (0, 90, 0), 8)
	return wh, 2.85

def blobs(st, color, n=22, p=2.0, group=B):
	"round body: stations (y, x, z, half width, half height)"
	rings = []
	for y, x, z, a, b in st:
		g = []
		for i in range(n): t = i * math.tau / n; c, s = math.cos(t), math.sin(t); g.append((x + a * math.copysign(abs(c) ** (2 / p), c), y, z + b * math.copysign(abs(s) ** (2 / p), s)))
		rings.append(g)
	return loft(rings, color, group)

def HotDog():
	wh = [(-4.2, 1.35), (4.05, 1.35)]; r = 1.56
	# red tub underneath
	t = box((5.7, 12.4, .9), (0, 0, .95), "Trim", B, .3, top=(1.0, 1.0), seg=3); cut(bake(t), wh, r, 1.7)
	# two bun halves
	for s in (-1, 1):
		st = []; n = 46
		for i in range(n + 1):
			u = i / n; y = -6.45 + 12.75 * u; e = min(1, (1 - abs(2 * u - 1) ** 7) ** .5 + .02)
			top = along([(-6.45, 2.9), (-4.9, 3.42), (-3.2, 3.55), (0, 3.2), (2.4, 3.38), (4.4, 3.62), (6.3, 3.1)], y); lo = 1.0; m = (top + lo) / 2
			st.append((y, s * 1.95, m, 1.42 * e, (top - lo) / 2 * e))
		o = blobs(st, "Paint", 26, 2.6); o = cut(bake(o), wh, r, 1.7)
	liner(wh, r, 1.7, 2.7)
	# sausage
	st = []; n = 40
	for i in range(n + 1):
		u = i / n; y = -6.95 + 13.95 * u; d = min(u, 1 - u) * 13.95; e = math.sqrt(max(0, 1 - max(0, 1 - d / 1.5) ** 2)); R = 1.5 * max(e, .03)
		st.append((y, 0, 3.02 + .35 * (abs(2 * u - 1) ** 2.2) + (.2 * u), R, R))
	sau = blobs(st, "Trim", 28); bpy.context.view_layer.update(); sk = Skin(sau)
	for y, f in ((-6.95, -1), (7.0, 1)):
		for i in range(6): a = i * math.tau / 6 + .3; tube([(math.cos(a) * q, y - f * h + f * .02, (3.37 if f < 0 else 3.57) + math.sin(a) * q) for q, h in ((.12, .015), (.4, .055), (.65, .16))], .025, "Red", B, 4)
	# mustard in two runs
	def run(y0, y1, waves, amp):
		m = 60; p = []
		for i in range(m + 1): u = i / m; y = lerp(y0, y1, u); x = amp * math.sin(u * waves * math.tau); p.append((x, y, sk.top(x, y) + .1))
		tube(p, .2, "Yellow", B, 10); [ball(.2, q, "Yellow") for q in (p[0], p[-1])]
	run(-6.3, -3.75, .9, .75); run(.75, 6.55, 2.6, .8)
	# canopy
	o = ball(1, (0, -1.55, 4.15), "Glass", B, (1.32, 1.95, 1.18)); m = 40; tube([(1.36 * math.cos(i * math.tau / m), -1.55 + 2.02 * math.sin(i * math.tau / m), 4.2) for i in range(m + 2)], .11, "Metal")
	for a0, w_ in ((.5, .1), (.78, .045)): tube([(-1.36 * math.cos(q) * math.cos(a0) , -1.55 - 1.98 * math.sin(a0) * math.cos(q) , 4.15 + 1.21 * math.sin(q)) for q in [.35 + k * .12 for k in range(7)]], w_, "Shine", B, 6)
	# pickle wing
	for s in (-1, 1): tube([(s * .85, 5.0, 4.6), (s * .95, 5.35, 5.62)], .1, "Metal"); cyl(.24, .14, (s * .85, 4.98, 4.62), "Metal", B, .04, n=16)
	pk = [(1.75 * math.cos(a) * (1 + .03 * math.sin(5 * a)), .72 * math.sin(a)) for a in [i * math.tau / 32 for i in range(32)]]
	def pick(k, z0, z1, c): v = [(x * k, 5.4 + y * k, z + .12 * (x / 1.75) ** 2) for z in (z0, z1) for x, y in pk]; mesh(v, [tuple(range(31, -1, -1)), tuple(range(32, 64))] + [(i, (i + 1) % 32, 32 + (i + 1) % 32, 32 + i) for i in range(32)], c, B, .07)
	pick(1, 5.62, 5.95, "GreenDeep"); pick(.92, 5.8, 6.0, "Green")
	for x in (-.95, 0, .95): ball(.2, (x, 5.35, 6.03), "Yellow", B, (1.4, .8, .25))
	# chrome
	for f, y in ((-1, -6.75), (1, 6.75)):
		tube([(x, y - f * .35 * (abs(x) / 3.0) ** 2.5, 1.45) for x in [-3.0 + i * .3 for i in range(21)]], .28, "Metal", B, 14); [ball(.28, (s * 3.0, y - f * .35, 1.45), "Metal") for s in (-1, 1)]
		for s in (-1, 1): box((.42, .5, 1.05), (s * 1.35, y + f * .2, 1.5), "Metal", B, .2, seg=4)
	for s in (-1, 1): cyl(.6, .35, (s * 2.25, -6.0, 2.55), "Metal", B, .08, (78, 0, s * 12), 28); ball(.47, (s * 2.3, -6.18, 2.56), "Head", B, (1, .5, 1)); cyl(.46, .35, (s * 2.3, 6.05, 2.65), "Metal", B, .08, (-78, 0, s * 12), 26); ball(.36, (s * 2.34, 6.22, 2.66), "Tail", B, (1, .6, 1)); cyl(.21, 1.0, (s * .32, 6.7, .82), "Metal", B, .04, (90, 0, 0), 18); cyl(.14, .04, (s * .32, 7.21, .82), "Black", B, 0, (90, 0, 0), 14)
	tyre(1.35, 1.1, .74); ring(1.18, .74, .57, "White", .1); wcyl(.76, .8, -.03, "Trim", .04); ring(.74, .52, .52, "Trim", .14); ball(.3, (.45, 0, 0), "Metal", W, (.7, 1, 1)); wcyl(.4, .12, .42, "Red", .03)
	return wh, 2.72

def Cart():
	K = 1.17; wh = [(-3.95, 1.0), (3.75, 1.0)]
	# basket: corners at the bottom and top
	lo, hi = 2.35, 4.75; bot = (2.25, -4.15, 3.55); top = (2.95, -5.35, 4.65)
	def at(u, v, face): # u along, v up
		wb, a, b = bot; wt, c, d = top; w = lerp(wb, wt, v); y0, y1 = lerp(a, c, v), lerp(b, d, v); z = lerp(lo, hi, v)
		return {"L": (-w, lerp(y0, y1, u), z), "R": (w, lerp(y0, y1, u), z), "F": (lerp(-w, w, u), y0, z), "B": (lerp(-w, w, u), y1, z)}[face]
	for f, n in (("L", 12), ("R", 12), ("F", 7), ("B", 7)):
		for i in range(1, n): tube([at(i / n, 0, f), at(i / n, 1, f)], .06, "Metal", B, 5)
		for v in (.33, .66): tube([at(0, v, f), at(1, v, f)], .06, "Metal", B, 5)
		tube([at(0, 0, f), at(1, 0, f)], .13, "Metal", B, 8)
	for u, f in ((0, "L"), (1, "L"), (0, "R"), (1, "R")): tube([at(u, 0, f), at(u, 1, f)], .12, "Metal", B, 8); ball(.14, at(u, 0, f), "Metal")
	c = [at(0, 1, "L"), at(1, 1, "L"), at(1, 1, "R"), at(0, 1, "R")]; p = []
	for i in range(4):
		a, b, d = Vector(c[i - 1]), Vector(c[i]), Vector(c[(i + 1) % 4]); s0, s1 = b + (a - b).normalized() * .55, b + (d - b).normalized() * .55
		p += [tuple(s0.lerp(b, t).lerp(b.lerp(s1, t), t)) for t in (0, .25, .5, .75, 1)]
	tube(p + p[:2], .25, "Paint", B, 12)
	for i in range(9): y = lerp(bot[1], bot[2], (i + .5) / 9); tube([(-2.25, y, lo), (2.25, y, lo)], .06, "Steel", B, 5)
	box((4.4, 7.6, .1), (0, -.3, lo - .04), "Steel", B, 0)
	# chassis rails and casters
	for s in (-1, 1): tube([(s * 2.0, -4.0, 2.05), (s * 2.0, -3.1, 1.75), (s * 2.0, 2.9, 1.75), (s * 2.0, 3.8, 2.05)], .16, "Metal", B, 10)
	for y in (-2.6, 2.4): tube([(-2.0, y, 1.75), (2.0, y, 1.75)], .14, "Metal", B, 8)
	for y, z in wh:
		for s in (-1, 1): cyl(.24, .5, (s * 2.45, y, 2.25), "Metal", B, .04, n=16); box((1.15, .8, .16), (s * 2.45, y, 2.08), "Metal", B, .05); [box((.12, .62, 1.15), (s * 2.45 + d, y, 1.52), "Metal", B, .05, (180, 0, 0), (1, 1.4)) for d in (-.52, .52)]; cyl(.14, 1.25, (s * 2.45, y, 1.0), "Metal", B, .03, (0, 90, 0), 12)
	# push handle
	for s in (-1, 1): tube([(s * 2.75, 4.5, 4.7), (s * 2.75, 5.9, 7.0)], .17, "Metal", B, 10)
	tube([(-2.75, 5.8, 6.85), (-2.75, 6.05, 7.2), (-2.4, 6.15, 7.35), (2.4, 6.15, 7.35), (2.75, 6.05, 7.2), (2.75, 5.8, 6.85)], .3, "Paint", B, 14); [ball(.3, (s * 2.75, 5.8, 6.85), "Paint") for s in (-1, 1)]
	# racing seat, wheel
	box((2.1, 2.2, .6), (0, -.3, 2.8), "Trim", B, .2, (6, 0, 0), seg=4); [box((.42, 2.1, .75), (s * 1.02, -.3, 3.05), "Trim", B, .18, (6, 0, 0), seg=3) for s in (-1, 1)]
	box((2.1, .6, 2.6), (0, 1.05, 4.2), "Trim", B, .24, (-10, 0, 0), (.86, .8), 4); [box((.4, .85, 1.7), (s * .98, .72, 3.9), "Trim", B, .18, (-10, 0, 0), (.9, .7), 3) for s in (-1, 1)]; box((1.35, .5, .9), (0, 1.38, 5.75), "Trim", B, .22, (-10, 0, 0), (.85, .85), 4)
	for s in (-1, 1): box((.32, .1, .16), (s * .28, 1.14, 5.62), "Black", B, .04, (-10, 0, 0))
	tube([(0, -3.6, 2.4), (0, -2.35, 4.55)], .13, "Dark"); R = Matrix.Rotation(math.radians(-32), 3, "X"); m = 28; hub = Vector((0, -2.3, 4.65))
	tube([hub + R @ Vector((.85 * math.cos(i * math.tau / m), .85 * math.sin(i * math.tau / m), 0)) for i in range(m + 2)], .14, "Dark", B, 10); [tube([hub, hub + R @ Vector((.8 * math.cos(a), .8 * math.sin(a), 0))], .1, "Dark") for a in (.3, 2.84, 4.71)]; ball(.24, hub, "Dark")
	# groceries behind the seat
	b = box((2.1, 1.5, 2.5), (.35, 3.15, 3.65), "Tan", B, .05, top=(1.06, 1.06)); tz = 4.9
	for i in range(7): prism([(-.15, 0), (.15, 0), (0, .2)], .06, (-.65 + i * .33, 2.38, tz - .03), "Tan", B, 0); prism([(-.15, 0), (.15, 0), (0, .2)], .06, (-.65 + i * .33, 3.93, tz - .03), "Tan", B, 0)
	for x, y, a, q in ((.75, 3.4, 12, 1.0), (1.15, 3.1, 20, .8)):
		o = ball(1, (x, y, 5.6 * 1.0), "Bread", B, (.3, .3, q)); o.rotation_euler = (0, math.radians(a), 0)
		for k in (-.35, 0, .35): d = Vector((math.sin(math.radians(a)), 0, math.cos(math.radians(a)))) * k; tube([(x + d.x - .14, y - .26, 5.6 + d.z), (x + d.x + .14, y - .26, 5.7 + d.z)], .035, "Cream", B, 4)
	box((.6, .6, .8), (-.2, 3.35, 5.2), "White", B, .04); box((.6, .6, .3), (-.2, 3.35, 5.74), "Milk", B, .03, top=(1, .15)); box((.6, .06, .2), (-.2, 3.35, 5.94), "White", B, .02)
	for k in (-1, 0, 1): tube([(-.3 + 1.0 * t, 2.62 + k * .16, 5.12 - .32 * math.sin(t * math.pi) + k * .05) for t in [i / 8 for i in range(9)]], .13, "Yellow", B, 8)
	# lamps and engine
	for s in (-1, 1): cyl(.52, .34, (s * 1.75, -5.05, 3.6), "Metal", B, .08, (90, 0, 0), 28); cyl(.42, .16, (s * 1.75, -5.25, 3.6), "Head", B, .05, (90, 0, 0), 26); cyl(.4, .22, (s * 2.3, 4.6, 4.0), "Dark", B, .05, (90, 0, 0), 24); ball(.34, (s * 2.3, 4.72, 4.0), "Tail", B, (1, .6, 1))
	box((2.8, 1.5, .16), (0, 4.75, 1.95), "Steel", B, .05); box((1.6, 1.35, 1.3), (-.1, 4.85, 2.7), "Red", B, .14, seg=3); box((1.0, .9, .42), (-.1, 4.8, 3.5), "Dark", B, .1); cyl(.48, .16, (-.1, 5.55, 2.75), "Dark", B, .04, (90, 0, 0), 26); cyl(.16, .1, (-.1, 5.66, 2.75), "Red", B, .02, (90, 0, 0), 14)
	for i in range(8): a = i * math.tau / 8; box((.05, .06, .26), (-.1 + math.sin(a) * .32, 5.65, 2.75 + math.cos(a) * .32), "Steel", B, 0, (0, math.degrees(a), 0))
	for z in (2.45, 3.0): cyl(.17, 1.7, (1.35, 5.0, z), "Metal", B, .03, (0, 90, 0), 16); cyl(.12, .04, (2.21, 5.0, z), "Black", B, 0, (0, 90, 0), 14)
	tyre(1.0, .72, .52); wcyl(.54, .6, 0, "Red", .04); ring(.54, .4, .36, "Red", .1); wcyl(.18, .3, .3, "Metal", .04, 16)
	return wh, 2.45

CARS = dict(Muscle=Muscle, Tuner=Tuner, Bus=Bus, FireTruck=FireTruck, HotDog=HotDog, Cart=Cart)
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
fast = "fast" in args; names = [a for a in args if a in CARS] or list(CARS)

def paper(name, color):
	m = bpy.data.materials.new(name); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = lin(color); b.inputs["Roughness"].default_value = .32 if name in ("Glass", "Paint") else .5
	if name in ("Head", "Tail"): b.inputs["Emission Color"].default_value = lin(color); b.inputs["Emission Strength"].default_value = .8
	return m

if __name__ == "__main__":
	import json; spec = {}
	for name in names:
		clear(); kit.made.clear(); [bpy.data.materials.remove(m) for m in list(bpy.data.materials)]
		HEX["Paint"], HEX["Trim"] = LOOK[name]; kit.mat = lambda c: bpy.data.materials.get(c) or paper(c, HEX[c])
		wh, x = CARS[name](); objs = join(name); spec[name] = dict(wheels=wh, x=x)
		for o in objs: o.name = o.data.name = f"{name}__{o.name.replace('_', '__')}"
		if name in ("Bus", "Tuner", "FireTruck", "Cart"): # drawn with the driver's side on +X, which is the right side in the game
			for o in objs:
				if "__Body__" in o.name: o.data.transform(Matrix.Diagonal((-1, 1, 1, 1))); o.data.flip_normals()
		body = [o for o in objs if "__Body__" in o.name]; wheel = [o for o in objs if "__Wheel__" in o.name]
		print("CAR", name, "tris", sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons), "parts", len(body), len(wheel), "biggest", max(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs))
		pts = [v.co for o in body for v in o.data.vertices]; print("  size", [round(max(p[i] for p in pts) - min(p[i] for p in pts), 2) for i in range(3)], "y", round(min(p.y for p in pts), 2), round(max(p.y for p in pts), 2))
		marks = []
		for n, q in (("Origin", (0, 0, 0)), ("Front", (0, -4, 0))): o = box((.1, .1, .1), q, "Dark", n, 0); o.name = o.data.name = f"{name}__{n}__Dark"; marks.append(o)
		kit.made.clear(); bpy.context.view_layer.update(); export(objs + marks, os.path.join(HERE, "exports", f"{name}.glb"))
		for o in marks: bpy.data.objects.remove(o)
		show = list(body)
		for y, z in wh:
			for s in (-1, 1):
				for o in wheel: d = o.copy(); bpy.context.collection.objects.link(d); d.location = (s * x, y, z); d.rotation_euler = (0, 0, 0 if s > 0 else math.pi); show.append(d)
		bpy.context.view_layer.update()
		for i, view in enumerate(((-.8, -1, .42), (.8, 1, .42), (-1, 0, .02))): render(show, os.path.join(HERE, "exports", f"_{name}_{i}.png"), 420 if fast else 640, view, 1.06, 0)
		ims = [bpy.data.images.load(os.path.join(HERE, "exports", f"_{name}_{i}.png")) for i in range(3)]
		import numpy as np
		a = np.hstack([np.array(im.pixels[:]).reshape(im.size[1], im.size[0], 4) for im in ims]); al = a[..., 3:]; a[..., :3] = a[..., :3] * al + (1 - al) * .93; a[..., 3] = 1
		out = bpy.data.images.new("sheet", a.shape[1], a.shape[0], alpha=False); out.pixels = a.astype("f").ravel(); out.filepath_raw = os.path.join(HERE, f"{name}.png"); out.file_format = "PNG"; out.save()
		for i in range(3): os.remove(os.path.join(HERE, "exports", f"_{name}_{i}.png"))
	json.dump(spec, open(os.path.join(HERE, "exports", "spec_" + "_".join(names) + ".json"), "w"))
