# blender --background --python tuneshop.py [-- Set ...]      The service floor inside the parking tower.
# Front (camera side) is -Y, the big window is +Y. 43 x 40 x 20 studs. Nothing outside the window is modelled: the game shows the real city.
# Every set is its own model with its own texture, plus a map of what shines: Floor Shell Walls Left Wheels Back Right Table
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paintkit import *
import paintkit
paintkit.MOTTLE, paintkit.SHADE, paintkit.REACH = .12, "2E3346", 2.2
paintkit.LOOK.update( # only for this room. Lime, Copper and Gold are the tower's own colours
	Lime=("lime", "E6D8BF", "D5BE9A"), LimeDeep=("lime", "D3B995", "B89D79"), Copper=("metal", "B96F42", "E9B27E"), Gold=("metal", "D0AC70", "FFEFCB"),
	Blue=("paint", "748793", "A3B1BA"), BlueDeep=("paint", "647783", "94A4AE"), Slab=("concrete", "AAA9A3", "8F9298"), Seam=("concrete", "7F8185", "6C6F76"),
	Graph=("paint", "4C555F", "7F8993"), Deck=("lime", "C6C4BC", "AEB0AE"), Steel=("metal", "A4AEB9", "EEF4FA"), Dark=("metal", "525C69", "9AA6B3"), Chrome=("metal", "C6CFD8", "FFFFFF"),
	Red=("paint", "A8746A", "D3AFA4"), RedDeep=("paint", "885C54", "BC958A"), Oak=("wood", "C39A66", "9A7247"), Rubber=("rubber", "30343D", "666D79"),
	Amber=("paint", "D99A3C", "FFDFA0"), Rag=("cloth", "C9D2D6", "8FA3B0"), Light=("glow", "FFF1D6", "FFFFFF"), Hose=("rubber", "B08A55", "DDBE90"))
paintkit.GLOSS.update(Red=(.38, .05), RedDeep=(.45, .05), Blue=(.5, 0), Deck=(.6, 0), Oak=(.6, 0), Gold=(.35, .6), Chrome=(.25, .7))
X, Y0, Y1, Z = 21.5, -27, 13, 20
A, SILL, SPRING, CROWN = 17, 1.6, 12.4, 16.8 # the opening: half width, sill, where the curve starts, top

def curve(off=0, n=40):
	"the opening's outline from right to left: straight sides, rounded corners, a shallow top"
	p = .62
	pts = [((A + off) * math.copysign(abs(math.cos(a)) ** p, math.cos(a)), SPRING + (CROWN + off - SPRING) * math.sin(a) ** p) for a in [math.pi * i / n for i in range(n + 1)]]
	return pts

def band(o0, o1, y0, y1, color, bevel=.05, foot=SILL):
	"a strip that follows the opening"
	a, b = curve(o0), curve(o1); a = [(a[0][0], foot)] + a + [(a[-1][0], foot)]; b = [(b[0][0], foot)] + b + [(b[-1][0], foot)]
	n = len(a); v = [(x, y, z) for y in (y0, y1) for l in (a, b) for x, z in l]; f = []
	for i in range(n - 1):
		f += [(i, i + 1, n + i + 1, n + i), (2 * n + i, 3 * n + i, 3 * n + i + 1, 2 * n + i + 1), (i, 2 * n + i, 2 * n + i + 1, i + 1), (n + i, n + i + 1, 3 * n + i + 1, 3 * n + i)]
	f += [(0, n, 3 * n, 2 * n), (n - 1, 3 * n - 1, 4 * n - 1, 2 * n - 1)]
	mesh(v, f, color, "Shell", bevel)

def fan(at, r, group, rot=(0, 0, 0)):
	"the sunburst from over the tower's windows"
	M = Matrix.Translation(at) @ __import__("mathutils").Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()
	def put(o): bpy.context.view_layer.update(); o.matrix_world = M @ o.matrix_world
	half = [(math.cos(math.pi * i / 16), math.sin(math.pi * i / 16)) for i in range(17)]
	put(prism([(x * r, z * r) for x, z in half], .16, (0, 0, 0), "LimeDeep", group, .03))
	for i in range(5): a = math.pi * (i + .5) / 5; put(prism([(.22 * r, -.045 * r), (.86 * r, -.15 * r), (.93 * r, 0), (.86 * r, .15 * r), (.22 * r, .045 * r)], .14, (0, -.12, 0), "Copper", group, .03, (0, -math.degrees(a), 0)))
	put(prism([(x * .2 * r, z * .2 * r) for x, z in half], .3, (0, -.1, 0), "Gold", group, .03))

def slabs(xs, ys, z, g):
	for i in range(len(xs) - 1):
		for j in range(len(ys) - 1): box((xs[i + 1] - xs[i] - .09, ys[j + 1] - ys[j] - .09, .5), ((xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2, z - .25), "Slab", g, .05)

def Floor():
	g = "Floor"
	box((X * 2, Y1 - Y0 + 2, .3), (0, (Y0 + Y1) / 2, -.32), "Seam", g, 0)
	slabs([-X, -10.7, 0, 10.7, X], [Y0, -14, -1, Y1], 0, g)
	# drain in front of the tools: a frame, bars, a dark channel under it
	x, y = 15.2, 5.6
	for s in (-1, 1): box((6.2, .16, .1), (x, y + s * .5, .02), "Steel", g, .03); box((.16, 1.16, .1), (x + s * 3.1, y, .02), "Steel", g, .03)
	box((6.1, .9, .06), (x, y, 0), "Graph", g, 0)
	for i in range(15): box((.16, .9, .07), (x - 2.8 + i * .4, y, .04), "Dark", g, .02)

def beam(size, at, g):
	"steel I beam along its long side"
	x, y, z = size; f = .22
	for s in (-1, 1): box((x, y, f), (at[0], at[1], at[2] + s * (z / 2 - f / 2)), "Graph", g, .05)
	box((x if x > y else x * .35, y if y > x else y * .35, z - f), at, "Graph", g, .02)

def Shell():
	g = "Shell"
	# window wall
	c = curve(.2); T = 2.6; y = Y1 + T / 2
	prism([(X + 1, 0), (X + 1, Z)] + [(-X - 1, Z), (-X - 1, 0), (-A - .2, 0), (-A - .2, SILL)] + c[::-1] + [(A + .2, SILL), (A + .2, 0)], T, (0, y, 0), "Lime", g, 0)
	box((A * 2 + .5, T, SILL - .5), (0, y, (SILL - .5) / 2), "Lime", g, .02)
	band(0, 1.15, Y1 - .55, Y1 + .1, "Lime", .1); band(1.12, 1.34, Y1 - .4, Y1 + .1, "Gold", .05); band(1.34, 1.75, Y1 - .25, Y1 + .1, "LimeDeep", .07)
	band(-.4, .25, Y1 + .9, Y1 + T, "LimeDeep", .08); band(-.12, .2, Y1 + .62, Y1 + .92, "Gold", .05)
	box((A * 2 + 3.4, T + 1.5, .42), (0, Y1 + T / 2 - .5, SILL - .2), "Lime", g, .13); box((A * 2 + 2.6, .5, .3), (0, Y1 - .2, SILL - .58), "LimeDeep", g, .08); box((A * 2 + 1.6, .16, .1), (0, Y1 - .98, SILL - .62), "Gold", g, .03)
	# guard at the drop: slim rail on few posts, the glass is added in Studio. Bars only near the ends
	gy = Y1 + 1.75
	path([(-A + .2, gy, 3.25), (A - .2, gy, 3.25)], .1, "Gold", g)
	for px in (-A + .5, -9.6, 9.6, A - .5): box((.16, .3, 1.7), (px, gy, SILL + .85), "Graph", g, .04); box((.5, .6, .12), (px, gy, SILL + .06), "Graph", g, .03)
	for s in (-1, 1):
		px = s * 13.4; top = max(z for x_, z in curve() if abs(abs(x_) - 13.4) < 1.2)
		box((.3, .5, top - SILL + .3), (px, Y1 + 1.4, (top + SILL) / 2), "Graph", g, .05); box((.1, .1, top - SILL), (px, Y1 + 1.12, (top + SILL) / 2), "Gold", g, .02)
		box((3.4, .4, .26), (s * 15.2, Y1 + 1.4, 9.8), "Graph", g, .05)
	# piers: plinth, ribbed shaft, stepped head with a sunburst
	for s in (-1, 1):
		px = s * 20.15
		box((2.8, .9, 1.7), (px, Y1 - .4, .85), "LimeDeep", g, .12); box((2.6, .75, .4), (px, Y1 - .35, 1.85), "Lime", g, .12)
		for i in (-1, 0, 1): cyl(.42, 13, (px + i * .84, Y1 - .12, 8.5), "Lime", g, .05, n=14)
		box((2.7, .8, .4), (px, Y1 - .35, 15.0), "LimeDeep", g, .1); box((2.6, .6, 2), (px, Y1 - .2, 16.2), "Lime", g, .1); fan((px, Y1 - .56, 15.5), 1.05, g); box((2.8, .95, .4), (px, Y1 - .42, 17.4), "Lime", g, .12)
	# cornice
	box((X * 2, .9, .55), (0, Y1 - .3, 18.55), "LimeDeep", g, .12); box((X * 2, 1.3, .55), (0, Y1 - .5, 19.05), "Lime", g, .14); box((X * 2, 1.36, .1), (0, Y1 - .5, 18.8), "Gold", g, .03); box((X * 2, 1.8, .75), (0, Y1 - .7, 19.6), "Lime", g, .16)

def Walls():
	g = "Walls"
	# steel panels below, limestone above
	L = Y1 - Y0; my = (Y0 + Y1) / 2
	for s in (-1, 1):
		box((1, L, Z), (s * (X + .5), my, Z / 2), "Lime", g, .02); box((.5, L, .7), (s * (X - .15), my, .35), "Graph", g, .08); box((.3, L, 4.9), (s * (X - .1), my, 2.9), "Blue", g, .02)
		box((.62, L, .3), (s * (X - .22), my, 5.45), "Lime", g, .1); box((.5, L, .1), (s * (X - .2), my, 5.24), "Gold", g, .03)
		ys = (-24, -14, -4, 6)
		for a in ys:
			box((.9, 1.7, Z), (s * (X - .3), a, Z / 2), "Lime", g, .16); box((1.15, 2, 1.1), (s * (X - .35), a, .55), "LimeDeep", g, .12); box((1.2, 2, .5), (s * (X - .4), a, 16.1), "LimeDeep", g, .1)
			prism([(0, 0), (2.7, 0), (2.7, -.35), (1.5, -.9), (.55, -2.2), (.35, -2.6), (0, -2.6)], .7, (s * (X - .7), a, 18.4), "Graph", g, .06, (0, 0, 180 if s > 0 else 0)) # bracket under the beam
		for a, b in zip(ys, ys[1:] + (Y1 + .6,)):
			w = b - a - 2.5; m = (a + b) / 2
			if w < 6: continue
			for k in (-1, 1): box((.14, w / 2 - .4, 3.5), (s * (X - .3), m + k * w / 4, 2.95), "BlueDeep", g, .09)
			hw = w / 2 - .7; arch = [(hw * math.cos(math.pi * i / 14), 9.6 + 3.4 * math.sin(math.pi * i / 14)) for i in range(15)]
			prism([(hw, 6.6)] + arch + [(-hw, 6.6)], .24, (s * (X - .02), m, 0), "LimeDeep", g, .05, (0, 0, 90)); fan((s * (X - .18), m, 9.75), min(hw, 3.4) * .84, g, (0, 0, -90 * s))
	box((X * 2, 1, Z), (0, Y0 - .5, Z / 2), "Lime", g, .02); box((X * 2, .3, 4.9), (0, Y0 + .1, 2.9), "Blue", g, .02)
	# ceiling and beams
	box((X * 2, L, .6), (0, my, Z + .3), "Lime", g, 0)
	for a in (-14, -4, 6): beam((X * 2 - .8, .95, 1.5), (0, a, 19.15), g)
	for s in (-1, 1): # two light bars in slim housings, hung from the beams
		px = s * 9.6; box((1.05, 14.4, .34), (px, 1, 16.75), "Graph", g, .08); box((1.25, 14.6, .12), (px, 1, 16.6), "Steel", g, .04); box((.6, 13.6, .1), (px, 1, 16.52), "Light", g, .03)
		for a in (-4, 6): cyl(.06, 1.7, (px, a, 17.6), "Steel", g, 0, n=8); box((.5, .5, .12), (px, a, 18.38), "Graph", g, .03)

def wheel(at, r, w, g, turn, lean, kind):
	"standing wheel, its face to the room: tyre with shoulder blocks and a groove, deep rim, spokes, hub, nuts"
	M = Matrix.Translation(at) @ __import__("mathutils").Euler([math.radians(a) for a in (90 + lean, 0, turn)]).to_matrix().to_4x4(); h = w / 2
	def put(o): bpy.context.view_layer.update(); o.matrix_world = M @ o.matrix_world
	def lathe(prof, color, n=36):
		k = len(prof); put(mesh([(p * math.cos(i * 2 * math.pi / n), p * math.sin(i * 2 * math.pi / n), z) for i in range(n) for p, z in prof], [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n) for j in range(k)], color, g))
	lathe([(r * .64, -h * .8), (r * .76, -h), (r * .9, -h * .94), (r * .96, -h * .7), (r * .96, -h * .12), (r * .92, -h * .08), (r * .92, h * .08), (r * .96, h * .12), (r * .96, h * .7), (r * .9, h * .94), (r * .76, h), (r * .64, h * .8)], "Rubber")
	for i in range(20):
		for s in (-1, 1): a = math.radians(i * 18 + (9 if s > 0 else 0)); put(box((r * .1, r * .2, h * .5), (r * .955 * math.cos(a), r * .955 * math.sin(a), s * h * .62), "Rubber", g, 0, (0, 0, math.degrees(a)), (1, .8)))
	face, dish, spokes, colour = dict(five=(.55, .1, 5, "Steel"), many=(.62, .3, 9, "Graph"))[kind]
	lathe([(r * .56, h * .2), (r * .60, h * .88), (r * .66, h * .92), (r * .68, h * .78), (r * .66, -h * .6), (r * .56, -h * .6)], "Steel" if kind == "five" else "Dark")
	put(cyl(r * .6, .1, (0, 0, -h * .1), "Dark", g, 0, n=28)); put(cyl(r * .4, .12, (0, 0, 0), "Steel", g, .02, n=24)) # back plate, brake disc
	for i in range(spokes):
		a = i * 360 / spokes + 18; p = math.radians(a); wide = r * (.23 if spokes == 5 else .1)
		put(box((r * .46, wide, h * .3), (r * .37 * math.cos(p), r * .37 * math.sin(p), h * .55), colour, g, .03, (0, 0, a), (1, .7)))
	put(cyl(r * .2, h * .5, (0, 0, h * .55), colour, g, .04, n=18)); put(cyl(r * .1, h * .2, (0, 0, h * .86), "Gold", g, .03, n=14))
	for i in range(5): p = math.radians(i * 72 + 54); put(cyl(r * .032, .08, (r * .15 * math.cos(p), r * .15 * math.sin(p), h * .82), "Chrome", g, 0, n=6))

def Left():
	g = "Left"; x0, x1, y = -21.0, -13.9, 11.0
	for x in (x0, x1): # end frames with angled feet
		box((.34, .34, 7.6), (x, y + .75, 3.85), "Blue", g, .06, (5, 0, 0)); box((.34, .34, 5.4), (x, y - .75, 2.7), "Blue", g, .06, (-14, 0, 0))
		box((.3, 2.9, .3), (x, y + .1, 3.75), "Blue", g, .05); box((.3, 3.0, .28), (x, y - .1, .55), "Blue", g, .05)
		for dy, a in ((-1.55, -18), (1.15, 12)): box((.8, .95, .14), (x, y + dy, .1), "Graph", g, .04); bolt((x + .22, y + dy, .17), "z", .08, "Steel", g)
	mid = (x0 + x1) / 2
	for z in (.95, 4.35): # two rails cradle the wheels, the thin one in front keeps them in
		for dy in (-.55, .6): path([(x0, y + dy, z), (x1, y + dy, z)], .16, "Steel", g)
		path([(x0, y - 1.0 + z * .06, z + .75), (x1, y - 1.0 + z * .06, z + .75)], .09, "Gold", g)
	path([(x0, y + 1.0, 7.5), (x1, y + 1.0, 7.5)], .12, "Blue", g)
	# the wheel that belongs in the empty place, on a floor jack
	jx, jy = -11.6, 9.2; a = 24
	M = Matrix.Translation((jx, jy, 0)) @ Matrix.Rotation(math.radians(a), 4, "Z"); n0 = len(kit.made)
	for s in (-1, 1):
		box((.16, 3.6, .5), (s * .62, .5, .42), "Red", g, .06, (4, 0, 0)); cyl(.3, .22, (s * .82, -1.1, .3), "Rubber", g, .05, (0, 90, 0), 16); cyl(.24, .2, (s * .82, 2.1, .24), "Rubber", g, .05, (0, 90, 0), 16)
	box((1.1, .9, .5), (0, 1.9, .55), "RedDeep", g, .1); cyl(.2, 1.7, (0, .6, .62), "Chrome", g, .04, (84, 0, 0), 12); box((.7, 1.6, .22), (0, -.5, .72), "Dark", g, .06, (10, 0, 0))
	cyl(.5, .2, (0, -1.05, .95), "Dark", g, .05, n=16)
	for s in (-1, 1): box((.34, .9, .2), (s * .55, -1.05, 1.08), "Dark", g, .05, (0, s * -28, 0))
	path([(0, 2.1, .8), (0, 3.0, 2.9), (0, 3.25, 3.5)], .09, "Steel", g); path([(0, 3.12, 3.2), (0, 3.36, 3.8)], .15, "Rubber", g); path([(-.4, 3.25, 3.5), (.4, 3.25, 3.5)], .07, "Steel", g)
	bpy.context.view_layer.update()
	for o in kit.made[n0:]: o.matrix_world = M @ o.matrix_world

def Wheels():
	for x, z, k in ((-19.25, .95, "five"), (-15.65, .95, "many"), (-19.25, 4.35, "many")): wheel((x, 11.05, z + 1.72), 1.66, 1.25, "Wheels", 0, -5, k)
	a = math.radians(24); wheel((-11.6 + 1.05 * math.sin(a), 9.2 - 1.05 * math.cos(a), 2.82), 1.66, 1.25, "Wheels", 24, 0, "five")

def spanner(L, w, g):
	"flat on the wall: open jaw up, ring down. Built at the origin in x/z, facing -y"
	r = w * 1.5; jaw = [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(125, 416, 20)]
	return [prism(jaw + [(r * .42, r * .15), (-r * .42, r * .15)], .16, (0, 0, L / 2), "Chrome", g, .03, (0, 14, 0)), box((w, .12, L), (0, 0, 0), "Chrome", g, .04), ring(w * .95, w * .42, (0, 0, -L / 2), "Chrome", g, (90, 0, 0), 16, 6)]

def Back():
	"the mechanic's bench, face on beside the window"
	g = "Back"; x0, x1, y, top = 15.35, 21.2, 10.9, 3.4; mid = (x0 + x1) / 2; w = x1 - x0
	box((w, 2.7, .42), (mid, y, top - .21), "Oak", g, .07); box((w + .06, .14, .3), (mid, y - 1.36, top - .24), "Steel", g, .03)
	for x in (x0 + .3, x1 - .3):
		for dy in (-1.05, 1.05): box((.34, .34, top - .4), (x, y + dy, (top - .4) / 2), "Blue", g, .05); box((.55, .55, .1), (x, y + dy, .06), "Graph", g, .03)
		box((.24, 2.1, .24), (x, y, .75), "Blue", g, .04)
	box((w - .5, .16, .55), (mid, y - 1.05, top - .72), "Blue", g, .05); box((w - .4, 2.2, .14), (mid, y, .92), "BlueDeep", g, .04)
	box((1.9, 1.5, .8), (mid + 1.2, y - .1, 1.42), "Graph", g, .08); box((2, 1.6, .14), (mid + 1.2, y - .1, 1.86), "Graph", g, .05); box((.6, .1, .12), (mid + 1.2, y - .92, 1.55), "Steel", g, .03)
	# tools on a small steel board above it
	py = Y1 - .72; box((3.3, .14, 3.7), (19.55, py, 6.6), "Blue", g, .06); box((3.5, .24, .16), (19.55, py, 8.5), "Steel", g, .04); box((3.5, .24, .16), (19.55, py, 4.75), "Steel", g, .04)
	for i, L in enumerate((2.5, 2.05, 1.65)):
		p = Vector((18.35 + i * .58, py - .2, 7.9 - L / 2)); parts = spanner(L, .2 - i * .025, g); bpy.context.view_layer.update()
		for o in parts: o.location = o.location + p
		cyl(.05, .3, (p.x, py - .15, 7.9 - .05), "Steel", g, 0, (90, 0, 0), 8)
	hx = 20.35; box((.2, .2, 2.1), (hx, py - .24, 6.4), "Oak", g, .07); box((1.15, .36, .42), (hx + .05, py - .26, 7.55), "Dark", g, .07); prism([(0, .2), (.55, .06), (.55, -.06), (0, -.2)], .3, (hx + .6, py - .26, 7.55), "Dark", g, .04) # hammer
	for s in (-1, 1): cyl(.05, .34, (hx + s * .2, py - .15, 7.25), "Steel", g, 0, (90, 0, 0), 8)
	cyl(.15, .85, (20.98, py - .24, 7.4), "Amber", g, .05, n=10); cyl(.055, 1.2, (20.98, py - .24, 6.4), "Chrome", g, 0, n=8) # screwdriver
	# the job: a coil spring round a damper with an eye at each end, lying in two blocks
	c = Vector((16.95, y - .35, top + .78)); tilt = math.radians(7); d = Vector((math.cos(tilt), -.12, math.sin(tilt))).normalized(); q = d.to_track_quat("Z", "Y"); rot = [math.degrees(a) for a in q.to_euler()]
	at = lambda t: tuple(c + d * t)
	cyl(.27, 1.5, at(-.55), "Graph", g, .05, rot, 16); cyl(.13, 1.7, at(.65), "Chrome", g, .02, rot, 12); cyl(.62, .14, at(-1.02), "Dark", g, .04, rot, 20); cyl(.62, .14, at(1.02), "Dark", g, .04, rot, 20); cyl(.36, .1, at(-1.13), "Gold", g, .03, rot, 18)
	turns = 5.5; n = 88; coil = []
	for i in range(n + 1): t = i / n; a = t * turns * 2 * math.pi; coil.append(tuple(c + d * (-.9 + 1.8 * t) + q @ Vector((.5 * math.cos(a), .5 * math.sin(a), 0))))
	path(coil, .115, "Amber", g, n=8)
	for t in (-1.55, 1.5):
		side = q @ Vector((0, 1, 0)); r_ = [math.degrees(a) for a in Vector((0, -1, .0)).to_track_quat("Z", "Y").to_euler()]
		ring(.27, .1, at(t), "Dark", g, r_, 18, 8); cyl(.17, .42, at(t), "Rubber", g, .04, r_, 14); cyl(.075, .46, at(t), "Chrome", g, 0, r_, 10)
	for t in (-1.25, 1.25): p = Vector(at(t)); h = p.z - top; box((.34, 1.1, h - .2), (p.x, p.y, top + (h - .2) / 2), "Oak", g, .05)
	# shallow tray with a few parts, folded rag
	tx, ty = 18.75, y - .55; box((1.35, 1.05, .08), (tx, ty, top + .05), "Steel", g, .02)
	for s in (-1, 1): box((1.4, .07, .24), (tx, ty + s * .52, top + .13), "Steel", g, .02); box((.07, 1.05, .24), (tx + s * .68, ty, top + .13), "Steel", g, .02)
	for x, dy, r in ((-.35, .15, .15), (.02, -.2, .13), (.3, .2, .16)): ring(r, .06, (tx + x, ty + dy, top + .15), "Gold", g, (0, 0, 0), 6, 5)
	cyl(.07, .55, (tx + .28, ty - .22, top + .16), "Chrome", g, .02, (90, 0, 60), 8); cyl(.14, .1, (tx + .05, ty - .33, top + .17), "Chrome", g, .02, (90, 0, 60), 6)
	for i in range(3): box((1.0 - i * .05, .72, .1), (18.7 + i * .02, y + .75, top + .06 + i * .1), "Rag", g, .045, (0, 0, 9 + i * 2), seg=3)
	# vise: base bolted through the top, fixed jaw, moving jaw on its screw, bar with two knobs
	vx, vy = 20.3, y - .65
	cyl(.62, .16, (vx, vy, top + .08), "Graph", g, .04, n=20)
	for a in range(45, 405, 90): bolt((vx + .47 * math.cos(math.radians(a)), vy + .47 * math.sin(math.radians(a)), top + .18), "z", .07, "Steel", g)
	for a in range(45, 405, 90): cyl(.05, .3, (vx + .47 * math.cos(math.radians(a)), vy + .47 * math.sin(math.radians(a)), top - .5), "Steel", g, 0, n=6)
	cyl(.42, .3, (vx, vy, top + .28), "Dark", g, .05, n=20); box((.72, 1.5, .5), (vx, vy, top + .62), "BlueDeep", g, .1); box((1.05, .42, .62), (vx, vy + .3, top + 1.05), "BlueDeep", g, .1); box((1.05, .4, .95), (vx, vy - .62, top + .9), "BlueDeep", g, .1)
	box((1.0, .1, .3), (vx, vy + .06, top + 1.22), "Steel", g, .02); box((1.0, .1, .3), (vx, vy - .4, top + 1.22), "Steel", g, .02)
	cyl(.12, .7, (vx, vy - 1.05, top + .72), "Chrome", g, .02, (90, 0, 0), 10); cyl(.05, 1.3, (vx + .12, vy - 1.3, top + .72), "Chrome", g, 0, (0, 72, 0), 8)
	for s in (-1, 1): ball(.1, (vx + .12 + s * .62, vy - 1.3, top + .72 + s * .2), "Chrome", g)

def Right():
	"tool chest beside the bench, hose reel on the side wall"
	g = "Right"; x, y, w, d, z0, h = 13.75, 11.1, 2.75, 2.3, .62, 2.62
	f = y - d / 2
	box((w, d - .1, h), (x, y + .05, z0 + h / 2), "Red", g, .1); box((w + .12, d + .12, .16), (x, y, z0 + h + .06), "RedDeep", g, .05); box((w - .3, d - .3, .07), (x, y, z0 + h + .16), "Rubber", g, .02)
	z = z0 + .1
	for i, dz in enumerate((.78, .62, .46, .36, .3)):
		out = .85 if i == 3 else 0; yy = f - out; zz = z + dz / 2
		box((w - .22, .14, dz - .07), (x, yy, zz), "Red", g, .04); box((w - .75, .06, .13), (x, yy - .06, zz + dz * .2), "Graph", g, .02); box((w - .75, .12, .05), (x, yy - .1, zz + dz * .2 - .09), "Chrome", g, .02)
		if out:
			for s in (-1, 1): box((.07, out, dz - .14), (x + s * (w / 2 - .2), f - out / 2, zz - .02), "RedDeep", g, .01)
			box((w - .4, out, .05), (x, f - out / 2, z + .08), "Graph", g, 0)
			for k in range(4): cyl(.085, .5, (x - .8 + k * .5, f - .42, z + .19), "Chrome", g, .02, (90, 0, 0), 10)
		z += dz
	for sx in (-1, 1):
		for sy in (-1, 1): px, py = x + sx * (w / 2 - .35), y + sy * (d / 2 - .35); box((.34, .3, .24), (px, py, .53), "Steel", g, .04); cyl(.25, .2, (px, py - .06, .25), "Rubber", g, .05, (0, 90, 0), 14); cyl(.1, .24, (px, py - .06, .25), "Steel", g, .02, (0, 90, 0), 8)
	path([(x - w / 2 - .02, y - .75, 2.75), (x - w / 2 - .3, y - .75, 2.75), (x - w / 2 - .3, y + .75, 2.75), (x - w / 2 - .02, y + .75, 2.75)], .07, "Chrome", g)
	# hose reel: wall plate, arms, two flanges, the wound hose, a tail with its nozzle on a clip
	rx, ry, rz = X - 1.35, 9.6, 10.4
	box((.2, 1.5, 2.1), (X - .15, ry, rz), "Graph", g, .06)
	for s in (-1, 1): bolt((X - .28, ry + s * .5, rz + .8), "x", .08, "Steel", g); bolt((X - .28, ry + s * .5, rz - .8), "x", .08, "Steel", g)
	for s in (-1, 1):
		box((1.3, .14, .4), (X - .8, ry + s * .78, rz), "Graph", g, .05); cyl(1.42, .1, (rx, ry + s * .6, rz), "Blue", g, .04, (90, 0, 0), 28); cyl(.4, .16, (rx, ry + s * .68, rz), "Gold", g, .04, (90, 0, 0), 16)
	for r in (.75, .98, 1.18):
		for k in range(4): ring(r, .135, (rx, ry - .4 + k * .27, rz), "Hose", g, (90, 0, 0), 26, 7)
	path([(rx - 1.18, ry - .1, rz), (rx - 1.2, ry - .1, rz - 1.2), (rx - .7, ry - .2, rz - 2.6), (X - .45, ry - .3, rz - 3.5), (X - .4, ry - .3, rz - 4.2)], .135, "Hose", g, smooth=True)
	cyl(.17, .3, (X - .4, ry - .3, rz - 4.25), "Gold", g, .03, n=12); cyl(.12, .55, (X - .4, ry - .3, rz - 4.6), "Chrome", g, .03, n=10, r2=.17)

def Table():
	"nearly flush: graphite rim, a shadow gap, a steel edge, one broad light deck"
	g = "Table"; n = 72
	def disc(prof, c): k = len(prof); mesh([(r * math.cos(i * 2 * math.pi / n), r * math.sin(i * 2 * math.pi / n), z) for i in range(n) for r, z in prof], [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + j + 1, i * k + j + 1) for i in range(n) for j in range(k - 1)], c, g)
	disc([(11.5, 0), (11.44, .2), (11.25, .3), (10.72, .32), (10.66, .16)], "Graph"); disc([(10.7, .14), (10.5, .14)], "Rubber")
	disc([(10.54, .14), (10.5, .32), (10.42, .35), (10.12, .35)], "Steel"); disc([(10.12, .35), (6.6, .35)], "Deck"); disc([(6.6, .35), (6.57, .325), (6.51, .325), (6.48, .35)], "LimeDeep"); disc([(6.48, .35), (.4, .35), (.01, .35)], "Deck")
	for s in (-1, 1): box((.24, 1.1, .03), (0, s * 9.25, .355), "Amber", g, 0)
	for i in range(8): a = math.radians(22.5 + i * 45); bolt((11.0 * math.sin(a), 11.0 * math.cos(a), .3), "z", .09, "Steel", g)

SETS = dict(Floor=Floor, Shell=Shell, Walls=Walls, Left=Left, Wheels=Wheels, Back=Back, Right=Right, Table=Table)
if __name__ == "__main__":
	args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else list(SETS); want = [a for a in args if a in SETS] or list(SETS)
	clear(); kit.made.clear(); rng.seed(5); made = {}
	for name, f in SETS.items(): f(); made[name] = list(kit.made); kit.made.clear()
	for name in want:
		kit.made.extend(made[name]); o = finish("Tune_" + name, 2048 if name in ("Shell", "Walls") else 1024, samples=8, pbr=True); print("PART", name, sum(len(p.vertices) - 2 for p in o[0].data.polygons), [round(v, 1) for v in o[0].dimensions], [round(v, 2) for v in o[0].bound_box[0]], [round(v, 2) for v in o[0].bound_box[6]])
		export(o, os.path.join(HERE, "exports", f"Tune_{name}.glb"))
