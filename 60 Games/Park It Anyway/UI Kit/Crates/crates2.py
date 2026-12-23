# blender --background --python crates2.py -- car paint drift outline aura
# The five crates, front is -Y. Lid_ parts turn round the back top edge (y 1.9, z 3).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paintkit import *
import paintkit

def rounded(w, h, r, n=5):
	pts = []
	for cx, cz, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
		pts += [(cx + r * math.cos(math.radians(a0 + 90 * i / n)), cz + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
	return pts

def car():
	box((3.6, 3.6, 2.7), (0, 0, 1.6), "BlueDark", bevel=.05)
	for s in (-1, 1):
		for i in range(5): box((.58, .2, 2.0), (-1.32 + i * .66, s * 1.84, 1.62), "Blue", bevel=.07); box((.2, .58, 2.0), (s * 1.84, -1.32 + i * .66, 1.62), "Blue", bevel=.07)
		for z in (.42, 2.78): box((3.9, .34, .42), (0, s * 1.86, z), "Blue", bevel=.08); box((.34, 3.9, .42), (s * 1.86, 0, z), "Blue", bevel=.08)
		for t in (-1, 1): corner(s * 1.95, t * 1.95, .52, .95, "Steel", "Body"); box((.5, .5, 1.7), (s * 1.86, t * 1.86, 1.75), "Dark", bevel=.08)
		for i in range(3): # race flag stripes on the sides
			for k in range(2): prism([(-.17, -.34), (.17, -.34), (.27, .34), (-.07, .34)], .06, (s * 1.96, -.62 + i * .5 + k * .1, 1.35 + k * .7), "White", bevel=.01, rot=(0, 0, 90))
	# the face: headlights, grille, bumper
	for x in (-1.05, 1.05):
		cyl(.62, .42, (x, -2.0, 1.98), "Steel", bevel=.1, rot=(90, 0, 0), n=26); cyl(.46, .1, (x, -2.22, 1.98), "Dark", bevel=.02, rot=(90, 0, 0), n=26)
		ball(.44, (x, -2.18, 1.98), "Lamp", squash=(1, .42, 1)); ring(.5, .06, (x, -2.24, 1.98), "Chrome", "Body", (90, 0, 0), 26)
		for a in range(6): bolt((x + .55 * math.cos(math.radians(a * 60 + 30)), -2.2, 1.98 + .55 * math.sin(math.radians(a * 60 + 30))), "y", .045)
	prism(rounded(2.5, .95, .26), .3, (0, -2.02, .98), "Chrome", bevel=.06); prism(rounded(2.2, .68, .17), .1, (0, -2.16, .98), "Ink", bevel=.01)
	for i in range(4): box((2.12, .16, .085), (0, -2.2, .74 + i * .16), "Chrome", bevel=.03)
	box((2.5, .3, .34), (0, -2.06, .3), "Steel", bevel=.08)
	for x in (-.6, .6): box((.5, .1, .1), (x, -2.2, .3), "Ink", bevel=.03)
	# lid
	box((3.9, 3.9, .6), (0, 0, 3.32), "BlueDark", "Lid", .06)
	for s in (-1, 1):
		box((4.02, .5, .74), (0, s * 1.8, 3.36), "Blue", "Lid", .1); box((.5, 4.02, .74), (s * 1.8, 0, 3.36), "Blue", "Lid", .1)
		for t in (-1, 1): corner(s * 1.98, t * 1.98, 3.36, .92, "Steel", "Lid", .95); bolt((s * 1.62, t * 1.62, 3.83), "z", .13, "Steel", "Lid")
	for i in range(3): box((2.9, .5, .1), (0, -.95 + i * .95, 3.65), "Blue", "Lid", .04)
	tyre((0, .05, 4.16), 1.5, .95, "Lid"); cyl(.3, .3, (0, .05, 4.5), "Chrome", "Lid", .06)
	for x in (-.68, .68): # ratchet straps
		y = [(-1.92, 3.62), (-1.72, 3.78), (-1.52, 4.02), (-1.36, 4.62), (-1.2, 4.74), (1.3, 4.74), (1.46, 4.62), (1.62, 4.02), (1.8, 3.78), (1.94, 3.62)]
		for (y0, z0), (y1, z1) in zip(y, y[1:]):
			L = math.hypot(y1 - y0, z1 - z0); box((.36, L + .05, .07), (x, (y0 + y1) / 2, (z0 + z1) / 2), "Orange", "Lid", .015, (math.degrees(math.atan2(z1 - z0, y1 - y0)), 0, 0), seg=1)
		box((.56, .62, .16), (x, -1.44, 4.32), "Gold", "Lid", .05, (75, 0, 0)); box((.4, .2, .3), (x, -1.58, 4.4), "Gold", "Lid", .05, (75, 0, 0)); cyl(.08, .66, (x, -1.52, 4.12), "Steel", "Lid", .02, (0, 90, 0), 10)
		ring(.2, .05, (x, -2.06, 3.5), "Steel", "Lid", (70, 0, 0), 16, 6)

def splat(at, face, color, s, group="Body"):
	k = 26; pts = []
	for i in range(k):
		r = s * (rng.uniform(.75, 1.05) if i % 3 else rng.uniform(1.15, 1.75)); a = 2 * math.pi * i / k; pts.append((r * math.cos(a) * .62, r * math.sin(a) * .62))
	rot = (0, 0, 90) if face == "x" else (0, 0, 0)
	prism(pts, .07, at, color, group, .02, rot)
	for _ in range(5):
		a = rng.uniform(0, 6.3); d = s * rng.uniform(1.0, 1.7); q = Vector(at) + (Vector((0, math.cos(a) * d, math.sin(a) * d)) if face == "x" else Vector((math.cos(a) * d, 0, math.sin(a) * d)))
		cyl(s * rng.uniform(.08, .2), .07, q, color, group, .015, (0, 90, 0) if face == "x" else (90, 0, 0), 10)

def paint():
	box((3.4, 3.4, 2.7), (0, 0, 1.6), "Ink", bevel=0)
	for i in range(4): # planks, never quite straight
		z = .62 + i * .68
		for s in (-1, 1):
			c = ("Wood", "WoodLight", "Wood", "WoodDark")[(i + (s > 0)) % 4]
			box((3.3, .24, .62), (rng.uniform(-.03, .03), s * 1.78, z), c, bevel=.05, rot=(0, rng.uniform(-.7, .7), 0)); box((.24, 3.3, .62), (s * 1.78, 0, z), ("WoodLight", "Wood")[i % 2], bevel=.05, rot=(rng.uniform(-.7, .7), 0, 0))
			for x in (-1.25, 1.25): cyl(.06, .06, (x, s * 1.92, z + .1), "Dark", bevel=.015, rot=(90, 0, 0), n=8); cyl(.06, .06, (s * 1.92, x, z + .1), "Dark", bevel=.015, rot=(0, 90, 0), n=8)
	for s in (-1, 1):
		for z in (.3, 2.84): box((3.9, .3, .34), (0, s * 1.86, z), "WoodDark", bevel=.07); box((.3, 3.9, .34), (s * 1.86, 0, z), "WoodDark", bevel=.07)
		for t in (-1, 1):
			box((.52, .52, 2.8), (s * 1.8, t * 1.8, 1.6), "Wood", bevel=.07); corner(s * 1.95, t * 1.95, .5, .9, "Pink", "Body")
			box((.7, .7, .5), (s * 1.75, t * 1.75, 2.72), "Pink", bevel=.08)
	splat((-1.0, -1.94, .95), "y", "WetPink", .42); splat((.72, -1.94, 1.35), "y", "WetYellow", .4); splat((.95, -1.94, .72), "y", "WetYellow", .24); splat((-.1, -1.94, .8), "y", "WetBlue", .2)
	splat((1.94, .6, 1.5), "x", "WetBlue", .36); splat((1.94, -.7, 2.1), "x", "WetPink", .34); splat((-1.94, .1, 1.4), "x", "WetYellow", .42); splat((-1.94, -.8, 2.0), "x", "WetBlue", .28)
	box((3.8, 3.8, .3), (0, 0, 3.18), "Ink", "Lid", 0)
	for i in range(5): box((3.95, .74, .34), (0, -1.56 + i * .78, 3.42), ("Wood", "WoodLight", "WoodDark")[i % 3], "Lid", .06, (rng.uniform(-.5, .5), 0, rng.uniform(-.4, .4)))
	for s in (-1, 1):
		box((3.95, .24, .56), (0, s * 1.92, 3.26), "WoodLight", "Lid", .07); box((.24, 3.95, .56), (s * 1.92, 0, 3.26), "Wood", "Lid", .07)
		for t in (-1, 1): corner(s * 1.98, t * 1.98, 3.34, .82, "Pink", "Lid", .92)
	# three puddles that run together over the front edge
	def pour(color, x, w, drips, back):
		b = [(x + dx * w, y, 3.62, .5, (1.0, .8, .17)) for dx in (-.35, .35) for y in (-1.5, -1.0, back)] + [(x + dx * w, -1.98, 3.5, .36, (1, .55, .55)) for dx in (-.5, 0, .5)]
		b += [(x + dx * w, -2.08, 3.3, .32, (1.1, .4, .8)) for dx in (-.5, 0, .5)]
		for dx, low, r in drips:
			k = max(3, int((3.25 - low) / .16))
			b += [(x + dx, -2.1, 3.25 - (3.25 - low) * i / k, r * (1 - .25 * i / k), (1, .62, 1)) for i in range(k)] + [(x + dx, -2.12, low, r * 1.25, (1, .75, 1.15))]
		blob(b, color, "Lid", .1, 1100)
	pour("WetPink", -1.1, .85, [(-.32, 1.75, .17), (.25, 2.35, .14), (.02, 2.7, .12)], -.6); pour("WetBlue", .05, .7, [(-.1, 1.95, .17), (.26, 2.5, .12)], -.7); pour("WetYellow", 1.12, .7, [(-.12, 2.15, .16), (.22, 2.6, .12)], -.5)
	def tin(x, y, r, h, color, tilt=0):
		z = 3.6 + h / 2
		cyl(r, h, (x, y, z), "Chrome", "Lid", .03, n=24)
		for k in (0, .5, 1): cyl(r * 1.06, .09, (x, y, 3.64 + (h - .08) * k), "Steel", "Lid", .025, n=24)
		cyl(r * .93, .06, (x, y, 3.6 + h + .02), color, "Lid", 0, n=24)
		blob([(x + r * math.cos(a) * .98, y + r * math.sin(a) * .98, 3.58 + h - d * j / 4, .13) for a, d in ((-2.0, .55), (-1.5, .8), (-1.0, .4), (-.3, .5), (3.4, .45)) for j in range(5)] + [(x + r * math.cos(k * .35), y + r * math.sin(k * .35), 3.6 + h, .12) for k in range(18)], color, "Lid", .09, 520)
		path([(x + r * 1.04 * math.cos(math.radians(a)), y - .1 - .35 * math.sin(math.radians(a)), 3.6 + h - .15 - .5 * math.sin(math.radians(a))) for a in range(0, 181, 18)], .035, "Steel", "Lid")
	tin(-.72, .3, .6, 1.05, "WetPink"); tin(.3, 1.05, .6, 1.35, "WetBlue"); tin(1.2, .45, .52, .9, "WetYellow")
	# brush resting on the edge
	R = (8, 0, 28)
	def at(u): a = math.radians(28); return (.35 + u * math.cos(a), -.95 + u * math.sin(a), 3.86)
	box((.62, .52, .2), at(-.72), "Bristle", "Lid", .06, R); box((.42, .56, .24), at(-1.05), "WetPink", "Lid", .1, R); box((.4, .56, .24), at(-.28), "Chrome", "Lid", .04, R); box((.95, .24, .17), at(.36), "WoodLight", "Lid", .07, R); cyl(.19, .17, at(.92), "WoodLight", "Lid", .05, R, 14)

def drift():
	box((3.7, 3.7, 2.6), (0, 0, 1.55), "Mint", bevel=.12)
	for s in (-1, 1):
		box((3.0, .16, 1.9), (0, s * 1.88, 1.6), "Mint", bevel=.07); box((.16, 3.0, 1.9), (s * 1.88, 0, 1.6), "Mint", bevel=.07)
		for z in (.36, 2.72): box((3.95, .3, .32), (0, s * 1.84, z), "MintDark", bevel=.07); box((.3, 3.95, .32), (s * 1.84, 0, z), "MintDark", bevel=.07)
		for t in (-1, 1): corner(s * 1.95, t * 1.95, .6, 1.05, "White", "Body", .95); box((.46, .46, 1.3), (s * 1.86, t * 1.86, 1.85), "White", bevel=.08)
	for x in (.72, 1.12): prism([(-.42, -.92), (-.16, -.92), (.42, .92), (.16, .92)], .06, (x, -1.98, 1.6), "White", bevel=.01)
	def vent(x, z, w, h, n):
		prism(rounded(w, h, .1, 3), .1, (x, -1.97, z), "Ink", bevel=.01); prism(rounded(w + .2, h + .2, .16, 3), .08, (x, -1.95, z), "MintDark", bevel=.02)
		for i in range(n): box((w - .1, .16, h / n * .5), (x, -2.04, z - h / 2 + (i + .5) * h / n), "Mint", bevel=.03, rot=(28, 0, 0))
	vent(-.62, 1.98, 1.75, .8, 4)
	# twin exhaust
	box((1.8, .22, .95), (-.35, -2.0, .85), "Dark", bevel=.1)
	for x in (-1.08, .38):
		for z in (.52, 1.18): bolt((x, -2.13, z), "y", .06)
	for x in (-.78, .1):
		n, prof = 26, [(.36, -1.95), (.36, -2.75), (.43, -2.82), (.43, -2.92), (.31, -2.92), (.3, -2.0)]
		v = [(x + r * math.cos(i * 2 * math.pi / n), y, .86 + r * math.sin(i * 2 * math.pi / n)) for i in range(n) for r, y in prof]; k = len(prof)
		mesh(v, [(i * k + j, i * k + j + 1, ((i + 1) % n) * k + j + 1, ((i + 1) % n) * k + j) for i in range(n) for j in range(k - 1)], "Heat", "Body"); cyl(.31, .05, (x, -2.35, .86), "Ink", bevel=0, rot=(90, 0, 0), n=20)
	# turbo on the right side
	for i in range(3): box((.14, .8, .11), (2.0, -1.0, 1.1 + i * .3), "Ink", bevel=.03)
	c = Vector((2.18, .35, 1.6)); turns = [(c + Vector((.02, (.42 + .18 * i / 16) * math.cos(-i * .36), (.42 + .18 * i / 16) * math.sin(-i * .36)))) for i in range(18)]
	for r_, t_, x_ in ((.55, .3, 0), (.62, .24, .02)): ring(r_, t_, c + Vector((x_, 0, 0)), "Steel", "Body", (0, 90, 0), 28, 12)
	path([c + Vector((0, -.5, .3)), c + Vector((0, -.5, 1.0))], .27, "Steel", "Body", n=12); cyl(.36, .16, c + Vector((0, -.5, 1.02)), "Chrome", bevel=.04, n=18); ring(.8, .05, c + Vector((.12, 0, 0)), "Red", "Body", (0, 90, 0), 28, 6)
	cyl(.42, .5, c + Vector((.16, 0, 0)), "Chrome", bevel=.06, rot=(0, 90, 0), n=22); cyl(.33, .52, c + Vector((.17, 0, 0)), "Ink", bevel=0, rot=(0, 90, 0), n=20)
	for i in range(8): box((.06, .3, .09), c + Vector((.42, .17 * math.cos(i * math.pi / 4), .17 * math.sin(i * math.pi / 4))), "Chrome", bevel=.01, rot=(i * 45, 25, 0), seg=1)
	ball(.11, c + Vector((.44, 0, 0)), "Chrome")
	path([(2.0, 1.55, 2.4), (2.25, 1.2, 2.55), (2.3, .7, 2.5), (2.2, .4, 2.3)], .13, "Red", "Body", smooth=True); path([(2.0, 1.6, .8), (2.3, 1.2, .7), (2.3, .7, .85), (2.2, .5, 1.1)], .11, "Dark", "Body", smooth=True)
	for i in range(4): box((.16, 2.4, .13), (-1.99, 0, 1.1 + i * .33), "Ink", bevel=.04)
	# lid
	box((3.95, 3.95, .55), (0, 0, 3.42), "Mint", "Lid", .13); box((3.85, 3.85, .62), (0, 0, 3.95), "Mint", "Lid", .14, top=(.8, .8))
	for s in (-1, 1):
		for t in (-1, 1): corner(s * 1.98, t * 1.98, 3.45, .78, "White", "Lid", 1.0); bolt((s * 1.28, t * 1.28, 4.3), "z", .12, "Steel", "Lid")
	for x in (-.68, .68): # hood scoops
		box((1.05, 2.1, .34), (x, .1, 4.36), "MintDark", "Lid", .1, top=(.8, .86)); box((.95, 1.95, .3), (x, .12, 4.5), "Mint", "Lid", .1, top=(.78, .8))
		for i in range(4): box((.66, .22, .1), (x, -.5 + i * .4, 4.64), "Ink", "Lid", .03, (12, 0, 0))
	for x in (.95, 1.4): prism([(-.3, -.3), (-.05, -.3), (.2, .3), (-.05, .3)], .06, (x - .2, -2.0, 3.42), "White", "Lid", .01)
	puffs = []
	for s, lo, hi in (("f", -1.7, -.2), ("r", -1.5, 1.7), ("l", -1.6, 1.2), ("f", .9, 1.8)):
		a = lo
		while a < hi:
			r = rng.uniform(.24, .44); out = rng.uniform(1.95, 2.12); z = 3.02 + rng.uniform(-.08, .2)
			puffs.append((a, -out, z, r) if s == "f" else (out if s == "r" else -out, a, z, r)); a += r * .85
	for x, y, z, r in puffs:
		ball(r, (x, y, z), "Cloud", "Lid"); a = rng.uniform(0, 6.3); ball(r * .62, (x + .3 * math.cos(a) * r, y + .3 * math.sin(a) * r, z + r * .62), "Cloud", "Lid")

def neon_rect(x0, x1, y0, y1, z, r, group, tube_r=.13):
	"half pink, half cyan"
	c = [(x0 + r, y0), (x1 - r, y0)] + [(x1 - r + r * math.sin(a), y0 + r - r * math.cos(a)) for a in (.5, 1.05)] + [(x1, y0 + r), (x1, y1 - r)] + [(x1 - r + r * math.cos(a), y1 - r + r * math.sin(a)) for a in (.5, 1.05)] + [(x1 - r, y1)]
	d = [(-x + x0 + x1, -y + y0 + y1) for x, y in c]
	path([(x, y, z) for x, y in c], tube_r, "NeonCyan", group, n=12); path([(x, y, z) for x, y in d], tube_r, "NeonPink", group, n=12)

def outline():
	box((3.75, 3.75, 2.7), (0, 0, 1.6), "Navy", bevel=.05)
	def rail(z, g):
		for s in (-1, 1):
			for o, c in ((.0, "Dark"), (.09, "Steel")):
				box((3.7, .2 + o, .3 - o * 1.8), (0, s * 1.88, z), c, g, .04); box((.2 + o, 3.7, .3 - o * 1.8), (s * 1.88, 0, z), c, g, .04)
	rail(.3, "Body"); rail(2.8, "Body"); rail(3.2, "Lid"); rail(3.78, "Lid")
	for s in (-1, 1):
		for t in (-1, 1):
			box((.36, .36, 2.4), (s * 1.84, t * 1.84, 1.55), "Dark", bevel=.06); corner(s * 1.93, t * 1.93, .42, .72, "Steel", "Body", .82); corner(s * 1.93, t * 1.93, 3.55, .85, "Steel", "Lid", .82)
			for z in (1.1, 1.6, 2.1): cyl(.05, .05, (s * 1.7, t * 2.03, z), "Chrome", bevel=.015, rot=(90, 0, 0), n=8)
	# butterfly latches
	for x in (-1.0, 1.0):
		box((.72, .12, .62), (x, -2.02, 2.68), "Steel", bevel=.05); box((.72, .12, .36), (x, -2.02, 3.28), "Steel", "Lid", .05); box((.46, .16, .5), (x, -2.1, 2.74), "Chrome", bevel=.06); cyl(.17, .2, (x, -2.14, 2.74), "Dark", bevel=.03, rot=(90, 0, 0), n=14); box((.44, .08, .1), (x, -2.24, 2.74), "Chrome", bevel=.03, rot=(0, 35, 0))
		for dx in (-.27, .27): bolt((x + dx, -2.09, 2.48), "y", .05)
	# the sign: a little coupe in neon
	P = [(-1.42, .78), (-1.4, 1.12), (-.95, 1.24), (-.5, 1.62), (.35, 1.64), (.85, 1.28), (1.25, 1.25), (1.42, 1.5), (1.5, 1.5), (1.4, .8), (1.17, .76)]
	path([(x, -2.03, z) for x, z in P], .065, "NeonPink", "Body", n=8); path([(.45, -2.03, .74), (-.45, -2.03, .74)], .065, "NeonPink", "Body", n=8); path([(-1.42, -2.03, .78), (-1.2, -2.03, .76)], .065, "NeonPink", "Body", n=8)
	path([(-.62, -2.03, 1.28), (-.36, -2.03, 1.5), (.28, -2.03, 1.5), (.58, -2.03, 1.28), (-.62, -2.03, 1.28)], .05, "NeonPink", "Body", n=8)
	for x in (-.82, .8): ring(.29, .065, (x, -2.03, .8), "NeonCyan", "Body", (90, 0, 0), 22); ring(.12, .04, (x, -2.03, .8), "NeonCyan", "Body", (90, 0, 0), 14)
	for x, z in ((-1.4, 1.0), (.0, 1.64), (1.44, 1.35)): box((.14, .2, .2), (x, -1.99, z), "Ink", bevel=.03)
	# tubes round the sides
	for s in (-1, 1):
		path([(s * 2.05, -1.55, 1.05), (s * 2.05, 1.5, 2.2)], .13, "NeonPink", "Body", n=12); path([(s * 2.05, -1.55, .72), (s * 2.05, 1.5, 1.45)], .13, "NeonCyan", "Body", n=12)
		for y, z in ((-1.2, 1.18), (1.15, 2.07), (-1.2, .8), (1.15, 1.37)): box((.3, .22, .42), (s * 2.02, y, z), "Ink", bevel=.05)
	box((3.75, 3.75, .8), (0, 0, 3.5), "Navy", "Lid", .05); neon_rect(-1.45, 1.45, -1.45, 1.45, 4.08, .35, "Lid", .15)
	for x, y in ((-1.45, -.7), (-1.45, .8), (1.45, -.8), (1.45, .7), (-.7, -1.45), (.8, -1.45), (.6, 1.45), (-.8, 1.45)):
		box((.42 if abs(y) < 1 else .24, .24 if abs(y) < 1 else .42, .42), (x, y, 4.06), "Ink", "Lid", .08)
	box((2.2, 2.2, .1), (0, 0, 3.94), "Navy", "Lid", .04); cyl(.07, 1.3, (0, 0, 4.22), "Steel", "Lid", .03, (0, 90, 0), 10)
	for x in (-.65, .65): box((.16, .22, .34), (x, 0, 4.1), "Dark", "Lid", .05)

def rock(size, at, color, group, j=.1):
	x, y, z = [s / 2 for s in size]; f = lambda a: a * (1 + rng.uniform(-j, j) * .5)
	v = [(f(sx * x), f(sy * y), f(sz * z)) for sz in (-1, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
	return mesh(v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], color, group, .13, at, seg=2)

def aura():
	box((3.5, 3.5, 2.5), (0, 0, 1.55), "CrystalPink", bevel=0) # light shows between the blocks
	for f in range(4): # stone blocks on each side
		a = f * 90; R = Matrix.Rotation(math.radians(a), 3, "Z")
		for i, (x, z, w, h) in enumerate(((-1.12, .72, 1.35, .98), (.62, .62, 1.95, .8), (-1.3, 1.85, 1.0, 1.1), (0, 1.72, 1.45, 1.24), (1.3, 1.62, 1.0, 1.05), (-.75, 2.68, 1.75, .5), (1.0, 2.52, 1.55, .72))):
			o = rock((w - .05, .42, h - .05), (0, 0, 0), ("Stone", "StoneDark")[(i + f) % 2], "Body", .09); o.location = R @ Vector((x, -1.76, z)); o.rotation_euler = (0, 0, math.radians(a))
		def on(shape_at, y=-2.02): return R @ Vector((shape_at[0], y, shape_at[1]))
		o = prism([(r * math.sin(k * math.pi / 4), r * math.cos(k * math.pi / 4)) for k, r in enumerate((.82, .15, .56, .15) * 2)], .14, on((0, 1.68)), "Magic", bevel=.02, rot=(0, 0, a))
		for q in range(4):
			b = 18 + q * 90; path([on((.98 * math.sin(math.radians(b + 9 * k)), 1.68 + .98 * math.cos(math.radians(b + 9 * k)))) for k in range(7)], .07, "Gold", "Body")
	for s in (-1, 1):
		for t in (-1, 1): corner(s * 1.95, t * 1.95, .5, .95, "Gold", "Body", .95, bolts="Gold"); box((.66, .66, .62), (s * 1.8, t * 1.8, 2.62), "Gold", bevel=.12)
	for at, way, L, r in (((1.2, -1.8, .5), (.25, -.8, .9), 1.15, .28), ((.78, -1.85, .35), (-.2, -.9, .6), .7, .19), ((1.65, -1.75, .5), (.6, -.7, .8), .75, .2), ((-1.35, -1.85, .75), (-.35, -.8, .8), .85, .21), ((-1.0, -1.85, .5), (.1, -.9, .5), .55, .15), ((1.9, .9, .6), (.9, .2, .9), 1.0, .26), ((1.9, .5, .45), (.9, -.3, .6), .65, .18), ((1.9, 1.3, .9), (.8, .6, .7), .6, .17), ((-1.9, .6, .7), (-.9, .2, .9), .95, .25), ((-1.9, .2, .5), (-.9, -.4, .6), .6, .17)):
		crystal(at, way, L, r, "Crystal", "Body")
	box((3.6, 3.6, .5), (0, 0, 3.3), "CrystalPink", "Lid", 0)
	for i in range(3):
		for k in range(3):
			if i == 1 and k == 1: continue
			rock((1.3, 1.3, .85 + rng.uniform(-.1, .15)), (-1.3 + i * 1.3, -1.3 + k * 1.3, 3.46), ("Stone", "StoneDark")[(i + k) % 2], "Lid", .1)
	for s in (-1, 1):
		for t in (-1, 1):
			corner(s * 1.98, t * 1.98, 3.42, .9, "Gold", "Lid", .9, bolts="Gold")
			c = Vector((s * 1.45, t * 1.45, 3.8)); d = Vector((s, t, 0)).normalized() # claws
			path([c + d * .25 - Vector((0, 0, .25)), c + d * .52 + Vector((0, 0, .3)), c + d * .42 + Vector((0, 0, .85)), c - d * .25 + Vector((0, 0, 1.18)), c - d * .85 + Vector((0, 0, 1.0))], .33, "Gold", "Lid", n=12, radii=[1.15, 1, .75, .42, .06], smooth=True)
			ring(.4, .09, c + d * .28 + Vector((0, 0, -.02)), "Gold", "Lid", (0, 0, 0), 16, 6)
	crystal((0, 0, 3.4), (.08, -.05, 1), 3.1, .62, "Crystal")
	for i in range(7): a = i * 2 * math.pi / 7 + .3; L = (1.9, 1.35, 1.65)[i % 3]; crystal((.5 * math.cos(a), .5 * math.sin(a), 3.5), (.55 * math.cos(a), .55 * math.sin(a), 1), L, .3 if L > 1.5 else .24, ("CrystalPink", "Crystal")[i % 2])
	for i in range(8): a = i * 2 * math.pi / 8; crystal((.85 * math.cos(a), .85 * math.sin(a), 3.6), (1.1 * math.cos(a), 1.1 * math.sin(a), 1), .8, .17, ("Crystal", "CrystalPink")[i % 2])

if __name__ == "__main__":
	want = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["car", "paint", "drift", "outline", "aura"]
	for name in want:
		clear(); kit.made.clear(); rng.seed(11); globals()[name](); objs = finish("Crate2_" + name)
		for o in objs: o.name = o.data.name = o.name + "_" + name
		export(objs, os.path.join(HERE, "exports", f"Crate2_{name}.glb"))
		for o in objs: print("PART", o.name, len(o.data.polygons), [round(v, 2) for v in o.dimensions])
		render(objs, os.path.join(HERE, f"Crate2_{name}.png"), 640, view=(.62, -1, .5), outline=.022)
