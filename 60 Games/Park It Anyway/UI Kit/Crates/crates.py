# blender --background --python crates.py        Five crates: GLB with Body_ and Lid_ parts, and a picture each.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit

def wheel(x, y, z, r, w, group="Body"):
	s = 1 if x > 0 else -1
	cyl(r, w, (x, y, z), "Tyre", group, .12, (0, 90, 0))
	cyl(r * .58, w + .08, (x, y, z), "White", group, .05, (0, 90, 0), 16)
	cyl(r * .2, w + .2, (x, y, z), "Steel", group, .04, (0, 90, 0), 10)

def car():
	box((4, 3.8, 2.7), (0, 0, 1.45), "Blue", bevel=.14)
	for x in (-1.75, 1.75):
		for y in (-1.65, 1.65): box((.85, .85, .7), (x, y, .4), "BlueDeep", bevel=.12)
	for i in range(5): box((2.5, .3, .43), (0, -1.86, .45 + i * .46), "White" if i % 2 else "Shade", bevel=.07)
	for side in (-1, 1):
		for c in range(8):
			for r in range(2): box((.06, .46, .3), (side * 2.02, -1.61 + c * .46, 2.2 + r * .3), "White" if (c + r) % 2 else "Ink", bevel=0)
	for x in (-1.64, 1.64):
		for c in range(2):
			for r in range(2): box((.36, .06, .3), (x - .18 + c * .36, -1.92, 2.2 + r * .3), "White" if (c + r) % 2 else "Ink", bevel=0)
	wheel(2.15, .35, 1.15, 1.02, .7); wheel(-2.15, .35, 1.15, 1.02, .7)
	box((4.5, 4.3, .75), (0, 0, 3.2), "Blue", "Lid", .16)
	box((3.9, 3.6, 1.35), (0, .1, 4.2), "Blue", "Lid", .16, top=(.72, .72))
	box((3.0, .1, .82), (0, -1.55, 4.15), "Glass", "Lid", .04, rot=(-20.5, 0, 0), top=(.85, 1))
	box((3.0, .1, .82), (0, 1.75, 4.15), "Glass", "Lid", .04, rot=(20.5, 0, 0), top=(.85, 1))
	for s in (-1, 1): box((.1, 2.5, .8), (s * 1.75, .1, 4.15), "Glass", "Lid", .04, rot=(0, s * -21.5, 0), top=(1, .85))
	for x in (-.38, .38): box((.42, 2.62, .08), (x, .1, 4.88), "White", "Lid", .03)

def paint():
	cyl(2.0, 3.7, (0, 0, 1.95), "Pink", bevel=.12, n=36, r2=2.1)
	cyl(2.2, .6, (0, 0, .4), "PinkDeep", bevel=.14, n=36)
	cyl(2.25, .5, (0, 0, 3.5), "PinkDeep", bevel=.12, n=36)
	def drip(a0, a1, color, low, high=3.72):
		n, r0 = 16, 2.13
		pts = []
		for i in range(n + 1):
			t = i / n; a = math.radians(a0 + (a1 - a0) * t - 90)
			edge = max(0, min(1, (.27 - abs(t - .5)) / .09)); edge = edge * edge * (3 - 2 * edge)
			z = high - .75 - low * edge
			pts.append((a, z))
		v, f = [], []
		for a, z in pts:
			for r in (r0 - .1, r0 + .2):
				v += [(r * math.cos(a), r * math.sin(a), high), (r * math.cos(a), r * math.sin(a), z)]
		for i in range(n):
			b, c = i * 4, i * 4 + 4
			f += [(b + 2, b + 3, c + 3, c + 2), (b, c, c + 1, b + 1), (b, b + 2, c + 2, c), (b + 1, c + 1, c + 3, b + 3)]
		e = n * 4; f += [(0, 1, 3, 2), (e, e + 2, e + 3, e + 1)]
		mesh(v, f, color, "Body", .09)
	drip(-62, -20, "Sky", 1.0); drip(-24, 26, "Yellow", 1.55); drip(22, 64, "Grape", .85); drip(110, 160, "Sky", 1.1); drip(170, 220, "Yellow", .7); drip(230, 275, "Grape", 1.2)
	tube([(2.32 * math.cos(math.radians(a)), -.35 - 2.1 * math.sin(math.radians(180 - a)) , 2.45 - 1.55 * math.sin(math.radians(a))) for a in range(0, 181, 9)], .14, "White")
	for s in (-1, 1): cyl(.36, .4, (s * 2.25, -.3, 2.5), "Steel", bevel=.08, rot=(0, 90, 0), n=16)
	cyl(2.32, .55, (0, 0, 4.0), "Pink", "Lid", .14, n=36)
	cyl(1.85, .16, (0, 0, 4.3), "PinkDeep", "Lid", .06, n=36)

def drift():
	box((3.7, 3.7, .8), (0, 0, 1.05), "MintDeep", bevel=.12)
	box((4.1, 4.1, 1.75), (0, 0, 2.15), "White", bevel=.14)
	for x in (-1.1, -.2, .7): prism([(-.55, -.7), (-.1, -.7), (.55, .7), (.1, .7)], .08, (x + .2, -2.07, 2.15), "Mint", bevel=.02)
	for s in (-1, 1):
		for y in (-.9, .3): prism([(-.55, -.7), (-.1, -.7), (.55, .7), (.1, .7)], .08, (s * 2.07, y + .3, 2.15), "Mint", bevel=.02, rot=(0, 0, 90))
	for x in (-1.95, 1.95):
		for y in (-1.25, 1.35): wheel(x, y, .85, .85, .7)
	for x in (-.5, .5):
		cyl(.44, .9, (x, -2.05, .95), "Steel", bevel=.07, rot=(90, 0, 0), n=20); cyl(.29, .1, (x, -2.5, .95), "Ink", bevel=0, rot=(90, 0, 0), n=20)
	box((4.5, 4.5, .85), (0, 0, 3.4), "Mint", "Lid", .15)
	box((4.4, 4.4, .55), (0, 0, 4.05), "Mint", "Lid", .15, top=(.78, .78))
	box((1.2, 4.62, .9), (0, 0, 3.4), "White", "Lid", .1); box((1.2, 4.42, .58), (0, 0, 4.06), "White", "Lid", .1, top=(1, .79))
	for x, y, z, r in ((1.3, .6, 4.5, .95), (.3, 1.2, 4.5, .8), (-.7, 1.4, 4.4, .7), (2.0, -.3, 4.0, .75), (2.3, -1.0, 3.4, .5), (1.9, 1.3, 4.1, .8), (-1.5, 1.6, 4.1, .55), (2.35, -1.45, 2.95, .3)):
		ball(r, (x, y, z), "Cloud", "Lid")

def outline():
	box((3.7, 3.7, 3.0), (0, 0, 1.75), "Ink", bevel=.08)
	def frame(z0, z1, group, posts):
		for z in (z0, z1):
			for s in (-1, 1):
				box((3.3, .5, .5), (0, s * 1.85, z), "NeonCyan", group, .12); box((.5, 3.3, .5), (s * 1.85, 0, z), "NeonCyan", group, .12)
				for t in (-1, 1): box((.72, .72, .72), (s * 1.85, t * 1.85, z), "NeonPink", group, .18)
		if posts:
			for s in (-1, 1):
				for t in (-1, 1): box((.5, .5, z1 - z0), (s * 1.85, t * 1.85, (z0 + z1) / 2), "NeonPink", group, .12)
	frame(.36, .36, "Body", False)
	for s in (-1, 1):
		for t in (-1, 1): box((.5, .5, 2.9), (s * 1.85, t * 1.85, 1.75), "NeonPink", "Body", .12)
	box((3.75, 3.75, .75), (0, 0, 3.8), "Ink", "Lid", .08)
	frame(3.55, 4.15, "Lid", False)

def aura():
	box((4.1, 3.3, 2.5), (0, 0, 1.4), "Lilac", bevel=.1)
	box((3.6, 3.42, .4), (0, 0, .35), "LilacDeep", bevel=.06)
	for x in (-1.85, 1.85):
		for y in (-1.45, 1.45):
			box((.62, .62, 2.4), (x, y, 1.4), "Gold", bevel=.1); box((.85, .85, .8), (x, y, .45), "GoldDeep", bevel=.13)
	box((4.4, 3.6, .42), (0, 0, 2.55), "Gold", bevel=.1)
	def arch(r, w, x, color, g="Lid"):
		n = 14; pts = [(r * math.cos(math.pi * i / n), .82 * r * math.sin(math.pi * i / n)) for i in range(n + 1)]
		prism(pts, w, (x, 0, 2.98), color, g, .1, (0, 0, 90))
	arch(1.68, 3.9, 0, "Lilac")
	for x in (-1.85, 1.85): arch(1.88, .55, x, "Gold")
	box((4.4, 3.65, .45), (0, 0, 2.98), "Gold", "Lid", .1)
	for x in (-1.85, 1.85):
		for y in (-1.45, 1.45): box((.85, .85, .8), (x, y, 2.95), "GoldDeep", "Lid", .13)
	prism(star(1.12), .4, (0, -1.98, 2.55), "Yellow", "Lid", .1)
	cyl(.24, .1, (0, -2.2, 2.66), "Ink", "Lid", 0, (90, 0, 0), 14); prism([(-.12, 0), (.12, 0), (.2, -.48), (-.2, -.48)], .1, (0, -2.2, 2.6), "Ink", "Lid", 0)

if __name__ == "__main__":
	want = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["car", "paint", "drift", "outline", "aura"]
	for name in want:
		clear(); globals()[name](); objs = join(name)
		export(objs, os.path.join(HERE, "exports", f"Crate_{name}.glb"))
		render(objs, os.path.join(HERE, f"Crate_{name}.png"), 512, view=(.62 if name != "drift" else .6, -1, .52))
