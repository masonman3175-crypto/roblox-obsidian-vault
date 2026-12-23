# blender --background --python tuneshop.py [-- Set ...]      The tune shop room. Front (camera side) is -Y, 48 x 40 x 18 studs.
# Every set is its own model with its own 1024 texture: Floor Shell Left Back Right Table
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paintkit import *
import paintkit; paintkit.MOTTLE = .2
X, Y0, Y1, Z = 24, -22, 18, 18

def plant(x, y, z, s, g, pot="Trim"):
	cyl(.75 * s, 1.1 * s, (x, y, z + .55 * s), pot, g, .1, n=14)
	for i in range(9):
		a = i * 2.4; r = .5 + .5 * (i % 3) / 2; L = s * (1.5 + .5 * (i % 2))
		v = [(0, -.05, 0), (.34, .2, .45), (.42, .7, .7), (0, 1.35, .62), (-.42, .7, .7), (-.34, .2, .45), (0, .7, .52)]
		o = mesh([(p[0] * L * .7, p[1] * L * r, p[2] * L * (1.5 - r)) for p in v], [(0, 1, 6), (1, 2, 6), (2, 3, 6), (3, 4, 6), (4, 5, 6), (5, 0, 6), (0, 6, 1), (1, 6, 2), (2, 6, 3), (3, 6, 4), (4, 6, 5), (5, 6, 0)], "Leaf", g, 0, (x, y, z + 1.0 * s), (0, 0, math.degrees(a)))

def drum(x, y, c, g, z=0):
	cyl(1.35, 3.6, (x, y, z + 1.8), c, g, .1, n=22)
	for h in (.15, 1.25, 2.4, 3.5): cyl(1.46, .18, (x, y, z + h), c, g, .06, n=22)
	cyl(.22, .12, (x + .6, y, z + 3.66), "Steel", g, .03, n=10)

def spray(x, y, z, c, g): cyl(.24, .8, (x, y, z + .4), "Chrome", g, .05, n=12); cyl(.25, .34, (x, y, z + .3), c, g, .02, n=12); cyl(.17, .25, (x, y, z + .92), c, g, .05, n=10)
def bin_(x, y, z, c, g, w=1.9): box((w, 1.5, 1.0), (x, y, z + .5), c, g, .1, top=(1.1, 1.1)); box((w * 1.14, 1.75, .18), (x, y, z + 1.0), c, g, .06); box((w * .35, .1, .2), (x, y - .84, z + .6), "Trim", g, .03)

def Floor():
	box((X * 2, Y1 - Y0, .6), (0, (Y0 + Y1) / 2, -.3), "Tiles", "Floor", .02)

def Shell():
	g = "Shell"
	def wall(size, at): box(size, at, "Wall", g, .05)
	wall((1, Y1 - Y0, Z), (-X - .5, (Y0 + Y1) / 2, Z / 2)); wall((1, Y1 - Y0, Z), (X + .5, (Y0 + Y1) / 2, Z / 2))
	# back wall round an arched window
	W, B, S = 9.2, 4.6, 9.0 # half width, sill, where the arch starts
	wall((X - W, 1, Z), (-(X + W) / 2, Y1 + .5, Z / 2)); wall((X - W, 1, Z), ((X + W) / 2, Y1 + .5, Z / 2)); wall((W * 2, 1, B), (0, Y1 + .5, B / 2))
	arch = [(W * math.cos(math.radians(a)), S + 5.4 * math.sin(math.radians(a))) for a in range(0, 181, 12)]
	prism([(W, Z)] + arch + [(-W, Z)], 1, (0, Y1 + .5, 0), "Wall", g, .02)
	path([(-W, Y1 - .1, B)] + [(-x, Y1 - .1, z) for x, z in arch] + [(W, Y1 - .1, B)], .5, "Trim", g, n=8); box((W * 2 + 2.4, 1.6, .6), (0, Y1 - .4, B), "Trim", g, .14)
	for x in (-6, -3, 0, 3, 6): h = S + 5.4 * math.sqrt(1 - (x / W) ** 2); box((.26, .26, h - B), (x, Y1 + .3, (h + B) / 2), "Pad", g, .05)
	for z in (7.6, 10.6): w = W * math.sqrt(max(1 - max(z - S, 0) ** 2 / 29, .1)); box((w * 2, .26, .26), (0, Y1 + .3, z), "Pad", g, .05)
	# sunset city outside
	for i, c in enumerate(("Sky4", "Sky3", "Sky3", "Sky2", "Sky2", "Sky1", "Sky1", "Sky0", "Sky0")): box((26, .2, 1.4), (0, Y1 + 5, 3.9 + i * 1.4), c, g, 0)
	cyl(2.1, .2, (1.5, Y1 + 4.7, 7.0), "Sun", g, 0, (90, 0, 0), 28)
	for x, z, w in ((-4, 11.6, 3), (3.4, 12.6, 2.4), (6.6, 10.2, 2.6), (-7, 9.6, 2)): box((w, .1, .3), (x, Y1 + 4.6, z), "Sky4", g, .1); box((w * .6, .1, .3), (x + .3, Y1 + 4.6, z + .25), "Sky4", g, .1)
	for i in range(12): h = 2.4 + rng.uniform(0, 3.4); box((1.9, .3, h), (-11 + i * 2, Y1 + 4.2, 3.4 + h / 2), "City0", g, 0)
	for i in range(9):
		h = 1.6 + rng.uniform(0, 3); x = -10.4 + i * 2.6; box((2.1, .3, h), (x, Y1 + 3.6, 3.4 + h / 2), "City1", g, 0)
		for k in range(4): box((.26, .1, .32), (x - .5 + (k % 2) * 1, Y1 + 3.4, 5.2 + (k // 2) * .8), "Lamp", g, 0)
	# front wall with a roller door
	wall((X * 2, 1, Z), (0, Y0 - .5, Z / 2))
	for i in range(11): box((20, .5, 1.12), (0, Y0 + .1, .6 + i * 1.2), "Trim", g, .12)
	for x in (-10.6, 10.6): box((1.2, 1, 13.6), (x, Y0 + .2, 6.8), "Pink", g, .15)
	box((22.4, 1.2, 1.3), (0, Y0 + .3, 13.9), "Pink", g, .15)
	# lower panels, rails and pillars
	for s in (-1, 1):
		box((.3, Y1 - Y0, 4.4), (s * (X - .1), (Y0 + Y1) / 2, 2.2), "WallLow", g, .05); box((.6, Y1 - Y0, .5), (s * (X - .2), (Y0 + Y1) / 2, 4.5), "Trim", g, .12); box((.7, Y1 - Y0, .8), (s * (X - .2), (Y0 + Y1) / 2, .4), "Trim", g, .12); box((.8, Y1 - Y0, .8), (s * (X - .3), (Y0 + Y1) / 2, 13.2), "Trim", g, .14)
		for y in (-20.5, -8, 5, 17): box((1.2, 1.6, Z), (s * (X - .4), y, Z / 2), "Trim", g, .2); prism([(0, 0), (3.6, 0), (2.2, -.7), (1.0, -1.9), (.3, -3.6), (0, -3.6)], 1.2, (s * (X - .9), y, 16.6), "Trim", g, .12, (0, 0, 180 if s > 0 else 0))
		box(((X - W) - .6, .3, 4.4), (s * (X + W) / 2, Y1 - .1, 2.2), "WallLow", g, .05); box((X - W - .8, .6, .5), (s * (X + W + .4) / 2, Y1 - .2, 4.5), "Trim", g, .12)
	# ceiling: beams with neon under them
	box((X * 2, Y1 - Y0, .6), (0, (Y0 + Y1) / 2, Z + .3), "Ceil", g, .02)
	for y in (-20.5, -8, 5, 16.6): box((X * 2, 1.3, 1.3), (0, y, 17.3), "Trim", g, .16)
	for x in (-13, 13): box((1.6, Y1 - Y0, 1.1), (x, (Y0 + Y1) / 2, 17.0), "Trim", g, .16); box((.5, Y1 - Y0 - 2, .3), (x, (Y0 + Y1) / 2, 16.4), "NeonPink", g, .1)
	for y in (-8, 5): box((24, .45, .3), (0, y, 16.55), "NeonPink", g, .1)
	for x, y in ((0, -1.5), (-8.5, 8), (8.5, 8)): # lamps
		cyl(.12, 3.4, (x, y, 16), "Dark", g, 0, n=8); n = 24; prof = [(.35, 14.6), (.6, 14.3), (1.3, 13.9), (1.75, 13.2), (1.8, 12.9), (1.6, 12.95), (1.1, 13.6)]; k = len(prof)
		mesh([(x + r * math.cos(i * 2 * math.pi / n), y + r * math.sin(i * 2 * math.pi / n), z) for i in range(n) for r, z in prof], [(i * k + j, i * k + j + 1, ((i + 1) % n) * k + j + 1, ((i + 1) % n) * k + j) for i in range(n) for j in range(k - 1)], "MintDark", g); cyl(1.45, .16, (x, y, 13.06), "Lamp", g, .04, n=20)
	for x in (-12.4, 12.4): ball(.55, (x, Y1 - .5, 9.4), "Lamp", g, (.8, .6, 1.2)); ring(.75, .12, (x, Y1 - .35, 9.4), "Pad", g, (90, 0, 0), 18, 6)

def Left():
	g = "Left"; x = -20.6
	for y in (-4.4, 8.4): # tyre rack
		for dx in (-1.9, 1.9): box((.5, .5, 12), (x + dx, y, 6), "Pad", g, .06)
	for z in (.9, 4.6, 8.3): 
		for dx in (-1.7, 1.7): box((.35, 13, .5), (x + dx, 2, z), "Hazard", g, .06)
		for i in range(4): tyre((x, -2.3 + i * 2.9, z + 1.75), 1.6, 1.5, g, (90, 0, 0), 12, 5, ("Chrome", "Gold", "Chrome")[i % 3], far=True)
	bin_(x, -2.6, 12, "Pink", g, 2.4); bin_(x, .6, 12, "Pad", g, 2.4); plant(x, 5.4, 11.8, 1.3, g)
	drum(-21, -8.2, "Red", g); drum(-18.6, -10.4, "Trim", g); drum(-21.3, -12, "Mint", g); drum(-21, -8.4, "Pink", g, 3.7)
	plant(-20.6, -17.6, 0, 2.4, g)

def Back():
	g = "Back"
	box((15, 2.6, .4), (0, 15.6, 3.7), "WoodLight", g, .08); box((14.4, 2.2, .3), (0, 15.6, 1.0), "WoodLight", g, .06)
	for x in (-7.1, -2.4, 2.4, 7.1): box((.4, 2.2, 3.6), (x, 15.6, 1.8), "Wood", g, .06)
	for i, c in enumerate(("Pink", "Mint", "Yellow", "Blue", "Red")): spray(-4.6 + i * .75, 15.3, 3.9, c, g); spray(-6 + i * .7, 15.2, 1.15, ("Blue", "Pink", "Mint", "Red", "Yellow")[i], g)
	for x, c in ((0, "Pad"), (4.9, "Pink"), (-.0, "Pad")): bin_(x, 15.3, 1.15, c, g, 2.6)
	bin_(3.2, 15.4, 3.9, "Mint", g, 2); plant(-7.4, 15.4, 3.9, 1.1, g); plant(6.7, 15.4, 3.9, 1.1, g)
	# engine hoist
	for dy in (-1.5, 1.5): box((6.2, .5, .5), (-13.4, 12 + dy, .75), "Red", g, .08, (0, 0, dy * 3)); cyl(.4, .4, (-10.4, 12 + dy * 1.15, .4), "Ink", g, .08, (90, 0, 0), 14)
	box((.7, 3.8, .6), (-16.2, 12, .75), "Red", g, .08); box((.75, .75, 9), (-16, 12, 5), "Red", g, .1); box((8, .65, .7), (-12.9, 12, 9.8), "Red", g, .1, (0, -9, 0)); cyl(.26, 5.0, (-14.6, 12, 7.4), "Chrome", g, .04, (0, 28, 0), 12); cyl(.4, 2.6, (-15.1, 12, 6.4), "Ink", g, .06, (0, 28, 0), 12)
	for i in range(6): ring(.24, .08, (-9.6, 12, 9.9 - i * .36), "Steel", g, (90, 0, 0 if i % 2 else 90), 10, 6)
	e = (-9.6, 12, 6.2) # the engine: block, heads, pipes, belt
	box((2.8, 2.2, 1.9), e, "Dark", g, .16); box((1.4, 1.5, .5), (e[0], e[1], e[2] + 1.5), "Chrome", g, .1); cyl(.7, .5, (e[0], e[1], e[2] + 1.9), "Red", g, .1, n=18)
	for s in (-1, 1):
		box((2.7, .85, .95), (e[0], e[1] + s * .95, e[2] + 1.0), "Red", g, .14, (s * -32, 0, 0))
		for i in range(4): px = e[0] - 1.0 + i * .67; path([(px, e[1] + s * 1.0, e[2] + .55), (px, e[1] + s * 1.75, e[2] + .4), (px + .15, e[1] + s * 1.75, e[2] - .4), (px + .4, e[1] + s * 1.4, e[2] - .8)], .2, "Chrome", g, n=8, smooth=True); box((.3, .3, .2), (px, e[1] + s * .95, e[2] + 1.6), "Ink", g, .04)
	for y, z, r in ((0, -.4, .62), (-.55, .6, .4), (.6, .5, .34)): cyl(r, .35, (e[0] + 1.6, e[1] + y, e[2] + z), "Steel", g, .08, (0, 90, 0), 18)
	# tool chest
	for w, z, h, n in ((5.4, 4.2, 6.6, 7), (5.0, 8.6, 1.9, 2)):
		box((w, 3, h), (12.6, 15.2, z), "Red", g, .16)
		for i in range(n): dz = h / n; zz = z - h / 2 + (i + .5) * dz; box((w - .5, .16, dz - .14), (12.6, 13.66, zz), "Red", g, .05); box((w - 1.3, .2, .16), (12.6, 13.52, zz + dz * .22), "Chrome", g, .05)
	for dx in (-2, 2): cyl(.45, .4, (12.6 + dx, 14.2, .5), "Ink", g, .08, (0, 90, 0), 14)
	plant(11.6, 15.2, 9.6, 1, g); bin_(13.8, 15.2, 9.6, "Pad", g, 1.6)
	# hose reel
	ring(1.3, .34, (19.2, 17.0, 9.6), "Hazard", g, (90, 0, 0), 24, 8); ring(1.3, .3, (19.2, 16.5, 9.6), "Hazard", g, (90, 0, 0), 24, 8); cyl(.7, 1.5, (19.2, 16.8, 9.6), "Pad", g, .1, (90, 0, 0), 16); path([(20.5, 16.7, 9.4), (20.6, 16.6, 7), (20.4, 16.5, 5.6), (19.8, 16.4, 5.4)], .2, "Hazard", g, smooth=True)

def Right():
	g = "Right"; x = 21.4
	box((4.2, 19, .5), (x - .2, -2, 4.0), "WoodLight", g, .1); box((3.6, 18, .3), (x, -2, 1.1), "Pad", g, .06)
	for y in (-11, -5, 1, 7): box((3.4, .6, 3.8), (x, y, 1.9), "Mint", g, .1)
	for i, (y, c) in enumerate(((-9.4, "Pink"), (-6.7, "Pad"), (-3.3, "Mint"), (-.6, "Pad"), (2.8, "Pink"), (5.4, "Yellow"))): box((2, 1.9, 1.3), (x - .6, y, 1.95), c, g, .1, top=(1.08, 1.08)); box((2.3, 2.2, .2), (x - .6, y, 2.65), c, g, .06)
	# pegboard and tools
	box((.3, 15, 6.2), (23.6, -2.5, 8.2), "Peg", g, .1)
	for i in range(19):
		for k in range(8): cyl(.07, .05, (23.43, -9.4 + i * .78, 5.7 + k * .72), "WoodDark", g, 0, (0, 90, 0), 6)
	for i in range(6): L = 2.4 - i * .22; y = -8.8 + i * .85; box((.16, .28, L), (23.3, y, 9.8 - L / 2), "Chrome", g, .05); ring(.26, .11, (23.3, y, 9.8 - L), "Chrome", g, (0, 90, 0), 12, 6); box((.2, .56, .4), (23.3, y, 9.9), "Chrome", g, .1)
	for i, c in enumerate(("Pink", "Red", "Mint", "Yellow", "Blue")): y = -3.2 + i * .7; cyl(.19, .9, (23.2, y, 9.5), c, g, .06, n=10); cyl(.07, 1.1, (23.2, y, 8.5), "Steel", g, 0, n=8)
	box((.4, .35, 2.6), (23.2, 1.2, 8.6), "Wood", g, .08); box((.7, 1.6, .75), (23.1, 1.2, 10.1), "Dark", g, .14)
	for s in (-1, 1): box((.2, .24, 1.3), (23.2, 2.9 + s * .22, 8.4), "Red", g, .07, (s * 9, 0, 0)); box((.2, .3, .7), (23.2, 2.9 - s * .08, 9.5), "Steel", g, .06, (s * 12, 0, 0))
	# shelf with nitro
	box((2.6, 15.6, .4), (22.6, -2.5, 12.2), "WoodLight", g, .08)
	for i in range(4): y = -8.6 + i * 1.5; cyl(.62, 2.2, (22.6, y, 13.6), "Blue", g, .28, n=18); cyl(.63, .4, (22.6, y, 13.4), "White", g, .02, n=18); cyl(.2, .5, (22.6, y, 15), "Gold", g, .05, n=10); cyl(.36, .16, (22.6, y, 15.3), "Red", g, .04, n=12)
	for i, c in enumerate(("Pink", "Mint", "Yellow", "Red")): spray(22.5, -2.4 + i * .8, 12.4, c, g)
	bin_(22.6, 2.6, 12.4, "Pad", g, 1.7)
	# on the bench: vise, oil, a wheel being worked on
	box((1.6, 1.5, .5), (20.6, -10, 4.5), "Red", g, .1); box((1.1, 1.3, 1.1), (20.6, -10, 5.2), "Red", g, .14); box((.5, 1.7, .8), (19.5, -10, 5.5), "Red", g, .1); box((.5, 1.7, .8), (18.9, -10, 5.5), "Red", g, .1); cyl(.16, 2.2, (18.6, -10, 5.1), "Chrome", g, .03, (0, 90, 0), 10); cyl(.1, 1.7, (17.7, -10, 5.1), "Chrome", g, .03, n=8)
	tyre((21, -5.4, 4.9), 1.7, 1.2, g, tread=14)
	for i, c in enumerate(("Yellow", "Ink", "Trim", "Pink")): box((.8, .55, 1.3), (21.6, -2 + i * .95, 4.9), c, g, .12); cyl(.16, .3, (21.6, -2 + i * .95, 5.7), "Red", g, .04, n=8)
	box((2, 3, .24), (21, 4, 4.4), "Red", g, .06); box((1.7, 2.6, .8), (21, 4, 4.9), "Red", g, .1); box((.2, 1.4, .16), (21, 4, 5.6), "Chrome", g, .05)
	plant(20.6, 11.4, 0, 2.2, g); plant(20.4, -17.6, 0, 2.4, g)

def Table():
	g = "Table"; n = 48
	def disc(prof, c): k = len(prof); mesh([(r * math.cos(i * 2 * math.pi / n), r * math.sin(i * 2 * math.pi / n), z) for i in range(n) for r, z in prof], [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + j + 1, i * k + j + 1) for i in range(n) for j in range(k - 1)], c, g)
	disc([(12.2, 0), (12.2, .35), (11.5, .95), (10.9, 1.0)], "Pad"); disc([(10.9, .98), (10.85, 1.1), (10.45, 1.1), (10.4, .98)], "NeonPink"); disc([(10.4, 1.0), (.01, 1.0)], "Pad")
	for i in range(12):
		a = i * 30; r = math.radians(a)
		box((.12, 5.9, .06), (7.2 * math.sin(r), 7.2 * math.cos(r), 1.0), "Ink", g, 0, (0, 0, -a)); bolt((11.2 * math.sin(r + .26), 11.2 * math.cos(r + .26), 1.0), "z", .14, "Steel", g)
	ring(4.2, .09, (0, 0, 1.0), "Ink", g, n=40, m=6)
	for q in range(4):
		for k in range(4): a = 45 + q * 90 - 9 + k * 6; r = math.radians(a); o = box((.62, 1.0, .08), (11.86 * math.sin(r), 11.86 * math.cos(r), .69), "Hazard" if k % 2 == 0 else "Ink", g, .01, (0, 0, -a)); o.rotation_euler = (math.radians(-40), 0, math.radians(-a))

SETS = dict(Floor=Floor, Shell=Shell, Left=Left, Back=Back, Right=Right, Table=Table)
if __name__ == "__main__":
	args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else list(SETS); shot = "shot" in args; want = [a for a in args if a in SETS] or list(SETS)
	clear(); kit.made.clear(); rng.seed(5); made = {}
	for name, f in SETS.items(): f(); made[name] = list(kit.made); kit.made.clear()
	for name in want:
		kit.made.extend(made[name]); o = finish("Tune_" + name, 1024, samples=5); print("PART", name, len(o[0].data.polygons), sum(len(p.vertices) - 2 for p in o[0].data.polygons), [round(v, 1) for v in o[0].dimensions])
		export(o, os.path.join(HERE, "exports", f"Tune_{name}.glb"))
