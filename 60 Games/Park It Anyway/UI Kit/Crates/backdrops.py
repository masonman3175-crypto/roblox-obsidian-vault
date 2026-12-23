# blender -b --python backdrops.py -- Car ...     Painted stages behind the things in the shop and garage, 768 x 840, one per slot.
# The podium's top is at 62% of the height, so whatever stands in front of it has a floor.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paintkit import *
import paintkit; paintkit.MOTTLE = .35
L = paintkit.LOOK; g = "Body"
def look(wall, low, floor): paintkit.MOTTLE = .12; L.update(BWall=("paint", *wall), BLow=("paint", *low), BFloor=("paint", *floor))
def room():
	box((16, .5, 14), (0, 5, 6), "BWall", g, 0); box((16, 12, .5), (0, -1, -.25), "BFloor", g, 0)
	cyl(4.3, .7, (0, 0, .35), "BLow", g, .14, n=48); ring(4.05, .1, (0, 0, .72), "Magic", g, n=48); cyl(3.6, .3, (0, 0, .85), "BWall", g, .1, n=48)
def Car():
	look(("6FB4FF", "CFE6FF"), ("3F73D8", "9CC4FF"), ("8FA8E8", "D0DCFF")); room()
	for i in range(9): box((10, .3, 1.0), (0, 4.7, .9 + i * 1.06), "BWall", g, .16)
	for s in (-1, 1):
		box((1, .8, 10.6), (s * 5.4, 4.6, 5.3), "White", g, .16)
		for i in range(7): box((1.04, .84, .7), (s * 5.4, 4.58, .7 + i * 1.5), "Pink", g, .06, (0, 0, 0))
	box((12, 1, 1.2), (0, 4.5, 11), "Pink", g, .16); path([(-5, 3.9, 11), (5, 3.9, 11)], .16, "NeonCyan", g)
	for i in range(8):
		for k in range(4): box((1.6, 1.2, .06), (-5.6 + i * 1.6, -1 - k * 1.2 - 1.6, .02), "White" if (i + k) % 2 else "BLow", g, 0)
	tyre((-5.4, 2.4, .5), 1.2, .9, g); tyre((-5.3, 2.5, 1.45), 1.2, .9, g); tyre((-5.5, 2.4, 2.4), 1.2, .9, g); cyl(1, 2.6, (5.3, 2.4, 1.3), "Red", g, .1); cyl(1.08, .16, (5.3, 2.4, 1.7), "Red", g, .05)
def Paint():
	look(("FF9CCB", "FFE0F0"), ("D9508F", "FFB0D6"), ("F7B4D6", "FFE6F2")); room()
	for i in range(8): box((1.7, .3, 13), (-6.3 + i * 1.8, 4.75, 6.5), "BWall", g, .12)
	for x, w, c, d in ((-5, 2.6, "WetBlue", 4), (-1.6, 2.4, "WetYellow", 2.2), (1.8, 2.6, "WetPink", 3.4), (5.2, 2.6, "WetBlue", 2.6)):
		blob([(x + k * .7 - w / 2, 4.3, 11.6, .9) for k in range(int(w / .7) + 2)] + [(x + a, 4.25, 11.4 - j * .4, .42) for a, n in ((-.8, d), (.1, d * 1.7), (.9, d * .8)) for j in range(int(n / .4))] + [(x + a, 4.2, 11.4 - n, .58) for a, n in ((-.8, d), (.1, d * 1.7), (.9, d * .8))], c, g, .16, 2500)
	for x, y, c in ((-5.2, 2, "WetYellow"), (5.3, 2.2, "WetPink"), (4.2, 3.2, "WetBlue")): cyl(1, 2, (x, y, 1), "Chrome", g, .06, n=24); cyl(1.07, .16, (x, y, 2), "Steel", g, .04, n=24); cyl(.92, .1, (x, y, 2.04), c, g, 0, n=24); blob([(x + math.cos(a), y + math.sin(a), 1.95 - q * .25, .24) for a, n in ((-2, 4), (-1.3, 6), (-.6, 3)) for q in range(n)], c, g, .12)
	for x, y, c, r in ((-3.6, -3.4, "WetBlue", 1.0), (3.8, -3.0, "WetYellow", .9), (0, -4.6, "WetPink", .8)): cyl(r, .08, (x, y, .03), c, g, .03, n=20); cyl(r * .3, .08, (x + r * 1.3, y - .3, .03), c, g, .03); cyl(r * .2, .08, (x - r * 1.2, y + .5, .03), c, g, .03)
def Smoke():
	look(("8FE3E8", "E6FFFF"), ("3FA9B8", "A8EEF2"), ("6F7BB0", "A8B4E0")); room()
	for i in range(12): a0, a1 = [math.radians(i * 30 + d) for d in (0, 15)]; prism([(0, 0), (14 * math.cos(a0), 14 * math.sin(a0)), (14 * math.cos(a1), 14 * math.sin(a1))], .1, (0, 4.72, 4.2), "White", g, 0)
	for x, z, r in ((-5.6, 1.4, 1.7), (-4, 1.0, 1.4), (-6.3, 3.2, 1.3), (5.6, 1.4, 1.8), (4.1, .9, 1.3), (6.4, 3.4, 1.4), (-5.4, 9.6, 1.1), (-4.3, 9.4, .8), (-6.4, 9.3, .8), (5, 10.6, 1.0), (6, 10.3, .8), (4.1, 10.3, .7)): ball(r, (x, 3.4, z), "Cloud", g); ball(r * .6, (x + r * .8, 3.0, z + r * .3), "Cloud", g)
	for k in range(4): box((.4, 1.3, .06), (0, -6 + k * 2, .02), "Yellow", g, 0)
def Outline():
	look(("3B3F86", "7C82D8"), ("262A5E", "6A70C0"), ("33377A", "6A70C0")); room()
	for i, c in enumerate(("NeonPink", "NeonCyan", "NeonPink")):
		w, h, r = 5.6 - i * 1.0, 10.6 - i * 1.1, 1.8 - i * .3; pts = []
		for cx, cz, a0 in ((w - r, h - r, 0), (-w + r, h - r, 90)): pts += [(cx + r * math.cos(math.radians(a0 + k * 15)), 4.5 - i * .05, cz + r * math.sin(math.radians(a0 + k * 15))) for k in range(7)]
		path([(w, 4.5, .2)] + pts + [(-w, 4.5, .2)], .15, c, g)
	for i in range(-4, 5): path([(i * .9, 4.4, .03), (i * 2.2, -7, .03)], .05, "NeonPink", g, n=4)
	for y in (3.6, 2.2, .4, -1.8, -4.4): path([(-8, y, .03), (8, y, .03)], .05, "NeonCyan", g, n=4)
	for s in (-1, 1): prism([(-.5, -.9), (.1, -.9), (.7, 0), (.1, .9), (-.5, .9), (.1, 0)], .2, (s * 7, 4.4, 4), "NeonCyan", g, .04, (0, 0, 0)); prism([(-.5, -.9), (.1, -.9), (.7, 0), (.1, .9), (-.5, .9), (.1, 0)], .2, (s * 7, 4.4, 7), "NeonPink", g, .04)
def Aura():
	look(("7A5AD0", "C9B4FF"), ("4B3596", "9C84E0"), ("5C46A8", "A590E8")); room()
	for i in range(5):
		for k in range(7): rockat = (-6.4 + k * 2.2 + (i % 2) * 1.1, 4.7, 1 + i * 2.4); box((2.1, .5, 2.3), rockat, "BWall", g, .2)
	for x, z, r in ((-4.6, 8.8, 1.0), (4.8, 9.6, .8), (0, 10.8, .7), (-2.6, 6.8, .4), (3, 7.2, .5)): prism([(r * (1 if k % 2 == 0 else .3) * math.sin(k * math.pi / 4), r * (1 if k % 2 == 0 else .3) * math.cos(k * math.pi / 4)) for k in range(8)], .2, (x, 4.3, z), "Magic", g, .03)
	for s in (-1, 1):
		for i in range(6): crystal((s * (4.3 + .5 * i), 2.2 + (i % 2) * .8, 0), (s * .12 * (i - 1.5), -.1, 1), (4.6, 2.6, 3.8, 1.8, 3, 2)[i], (.8, .5, .7, .4, .6, .45)[i], ("Crystal", "CrystalPink")[i % 2], g)
if __name__ == "__main__":
	for name in sys.argv[sys.argv.index("--") + 1:]:
		clear(); kit.made.clear(); rng.seed(3); globals()[name](); objs = finish("Back_" + name, 2048, samples=5)
		for m in bpy.data.materials:
			if m.name.startswith("T_"): t = m.node_tree; i = next(n for n in t.nodes if n.type == "TEX_IMAGE"); u = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL"); e = t.nodes.new("ShaderNodeEmission"); t.links.new(i.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], u.inputs[0])
		s = bpy.context.scene; c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); s.collection.objects.link(c); s.camera = c; c.location = (0, -21, 6.6); c.rotation_euler = (Vector((0, 0, 3.6)) - c.location).to_track_quat("-Z", "Y").to_euler(); c.data.lens = 58
		s.cycles.samples = 24; s.cycles.max_bounces = 0; s.render.film_transparent = False; s.render.resolution_x, s.render.resolution_y = 768, 840; s.render.filepath = os.path.join(HERE, f"Back_{name}.png"); bpy.ops.render.render(write_still=True)
