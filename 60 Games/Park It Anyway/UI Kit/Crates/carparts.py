# blender --background --python carparts.py
# The upgrade parts you see on the cars, in the same toy style as the crates (crates3.py). One file, two meshes a part:
# <Part>_base (own colours and ink) and <Part>_tint (white, the game colours it by upgrade level).
# Origin is where the part touches the car. Front is -Y, 1 unit is 1 stud, sizes are for a 7 stud wide car.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from crates3 import *
import crates3 as c3, kit
COL.update(Steel="B9C3E6", Iron="4A5280", Red="FF4A55"); NAMES[:] = list(COL); c3.LINE = .05
B, T = "base", "tint"

def Engine():
	box((1.9, 2.3, .5), (0, 0, .2), "Iron", B, .08); box((1.5, 2.0, .5), (0, 0, .62), "Steel", B, .08)
	for s in (-1, 1):
		box((.55, 2.0, .42), (s * .92, 0, .62), "White", T, .1, (0, s * 28, 0), seg=3)
		for i in range(3): cyl(.13, .5, (s * 1.22, -.65 + i * .65, .5), "Steel", B, .03, (0, 90 - s * 20, 0), 12)
	box((1.15, 1.7, .5), (0, .05, 1.08), "Iron", B, .06)
	for i in range(4): noline(box((1.25, .1, .4), (0, -.55 + i * .4, 1.08), "Steel", B, .02))
	box((1.5, 1.5, .62), (0, -.05, 1.62), "White", T, .14, top=(.88, .8), seg=3) # scoop
	noline(box((1.3, .08, .42), (0, -.79, 1.62), "Ink", B, 0))
	for x in (-.4, 0, .4): noline(cyl(.17, .08, (x, -.83, 1.62), "Red", B, .02, (90, 0, 0), 18))
	cyl(.42, .22, (0, -1.25, .55), "Steel", B, .04, (90, 0, 0), 22); cyl(.26, .22, (0, -1.25, 1.12), "Steel", B, .04, (90, 0, 0), 20)

def Stacks():
	for s in (-1, 1):
		x = s * 2.95
		cyl(.3, 3.6, (x, 0, 1.8), "Steel", B, .04, n=20); cyl(.42, 1.7, (x, 0, 1.9), "White", T, .08, n=22)
		for z in (1.45, 1.9, 2.35): noline(cyl(.44, .1, (x, 0, z), "Ink", B, 0, n=22))
		cyl(.3, .5, (x, .12, 3.75), "Steel", B, .04, (-24, 0, 0), 20, .42); noline(cyl(.33, .06, (x, .225, 3.985), "Ink", B, 0, (-24, 0, 0), 20))
		cyl(.44, .25, (x, 0, .1), "Iron", B, .05, n=20)

def Ram():
	for z, w in ((.55, 6.2), (-.25, 6.5)): cyl(.2, w, (0, -.35, z), "Steel", B, .06, (0, 90, 0), 16)
	for x in (-2.4, 2.4): box((.42, .55, 1.75), (x, -.3, .1), "Iron", B, .1, seg=3); box((.3, 1.0, .3), (x, .2, .1), "Iron", B, .05)
	for s in (-1, 1): noline(ball(.24, (s * 3.15, -.35, .55), "Steel", B)); noline(ball(.24, (s * 3.3, -.35, -.25), "Steel", B))
	v = [(-2.0, .85), (2.0, .85), (1.55, -.75), (-1.55, -.75)][::-1]
	prism(v, .4, (0, -.62, .1), "White", T, .1)
	noline(prism(grow(star2(.62), .08), .06, (0, -.84, .12), "Ink", B, 0)); noline(prism(star2(.55), .16, (0, -.88, .12), "Yellow", B, .04))
	for x in (-1.35, 1.35): noline(cyl(.13, .1, (x, -.86, .55), "Steel", B, .03, (90, 0, 0), 12))

def Rockets():
	for s in (-1, 1):
		x = s * 1.55
		cyl(.62, 1.9, (x, 0, 0), "White", T, .1, (90, 0, 0), 26); ball(.6, (x, -.95, 0), "Steel", B, (1, 1.15, 1))
		for y in (-.55, .55): noline(cyl(.65, .16, (x, y, 0), "Yellow", B, .03, (90, 0, 0), 26))
		cyl(.62, .6, (x, 1.2, 0), "Iron", B, .05, (90, 0, 0), 24, .4); noline(cyl(.5, .06, (x, 1.5, 0), "Yellow", B, 0, (90, 0, 0), 22)); noline(cyl(.32, .08, (x, 1.52, 0), "Cream", B, 0, (90, 0, 0), 18))
		for a in (90, 90 + s * -115): 
			d = Vector((math.cos(math.radians(a)), 0, math.sin(math.radians(a))))
			box((.62, .85, .13), Vector((x, .7, 0)) + d * .85, "Red", B, .04, (0, -a, 0), top=(1, 1))
	box((2.0, .9, .34), (0, 0, -.1), "Iron", B, .08)

def Pipes():
	for s in (-1, 1):
		x = s * .28
		o = 3.45 * s
		cyl(.26, 3.9, (o + x, .1, 0), "Steel", B, .05, (90, 0, 0), 18); box((.34, 2.6, .5), (o + x + s * .14, -.1, .05), "White", T, .12, seg=3)
		for i in range(4): noline(box((.1, .34, .13), (o + x + s * .3, -1.0 + i * .6, .05), "Ink", B, 0))
		cyl(.3, .5, (o + x + s * .14, 2.15, 0), "Steel", B, .04, (90, 0, 180 + s * 25), 18, .42); noline(cyl(.3, .05, (o + x + s * .25, 2.385, 0), "Yellow", B, 0, (90, 0, 180 + s * 25), 18))
		for i in range(3): path([(o - s * .25, -1.5 + i * .5, .55), (o + x * .7, -1.45 + i * .5, .45), (o + x, -1.35 + i * .5, .05)], .13, "Steel", B, n=10)

def Wing():
	for x in (-1.7, 1.7): box((.22, .7, 1.4), (x, 0, .65), "Iron", B, .06, (-12, 0, 0))
	p = [(-.75, 0), (-.5, .16), (.1, .2), (.8, .42), (.85, .3), (.2, -.02), (-.5, -.12)]
	n = len(p); w = 3.1; v = [(-w, y, z) for y, z in p] + [(w, y, z) for y, z in p]
	mesh(v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], "White", T, .05, (0, .1, 1.38))
	for s in (-1, 1): box((.18, 1.9, 1.0), (s * 3.15, .12, 1.45), "Iron", B, .07, seg=3); noline(prism(star2(.3), .08, (s * 3.25, .12, 1.45), "Yellow", B, .02, (0, 0, 90)))
	for x in (-.8, 0, .8): noline(mesh([(px, py, 0) for px, py in rounded(.34, .9, .06)], [tuple(range(24))], "Ink", B, 0, (x, .12, 1.625), (8, 0, 0)))

def Fins():
	for s in (-1, 1):
		v = [(0, -1.3), (1.75, .35), (1.75, 1.05), (0, 1.1)]; n = 4
		q = [(s * x, y, -.13 + x * .22) for x, y in v] + [(s * x, y, .13 + x * .22) for x, y in v]
		mesh([(x + s * 3.3, y, z) for x, y, z in q], [(3, 2, 1, 0), (4, 5, 6, 7)] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], "White", T, .07, seg=3)
		box((.3, 1.3, .8), (s * 5.05, .72, .5), "Red", B, .1, seg=3); cyl(.34, 1.1, (s * 4.25, -.15, -.08), "Steel", B, .1, (90, 0, 0), 20); noline(cyl(.26, .06, (s * 4.25, -.71, -.08), "Ink", B, 0, (90, 0, 0), 18))
		box((.5, 2.2, .5), (s * 3.3, 0, 0), "Iron", B, .1)

def Clock():
	z = 1.35
	cyl(1.05, .75, (0, 0, z), "White", T, .14, (90, 0, 0), 32)
	for s in (-1, 1):
		noline(cyl(.85, .06, (0, s * .37, z), "Ink", B, 0, (90, 0, 0), 30)); noline(cyl(.78, .06, (0, s * .4, z), "Cream", B, 0, (90, 0, 0), 30))
		noline(box((.12, .06, .58), (0, s * .44, z + .22), "Ink", B, 0)); noline(box((.46, .06, .12), (s * -.18, s * .44, z), "Ink", B, 0)); noline(cyl(.12, .08, (0, s * .44, z), "Red", B, 0, (90, 0, 0), 14))
		for a in range(0, 360, 30): noline(box((.07, .04, .16 if a % 90 == 0 else .08), (.64 * math.sin(math.radians(a)), s * .435, z + .64 * math.cos(math.radians(a))), "Ink", B, 0, (0, a, 0)))
		ball(.45, (s * .72, 0, z + 1.12), "Yellow", B, (1, 1, .8)); cyl(.08, .4, (s * .55, 0, z + .95), "Iron", B, 0, (0, s * 35, 0), 10)
		box((.3, .4, .6), (s * .62, 0, .28), "Iron", B, .08, (0, s * -28, 0))
	box((.16, .2, .34), (0, 0, z + 1.2), "Iron", B, .04); box((.46, .24, .2), (0, 0, z + 1.42), "Red", B, .06)

def Lights():
	box((4.6, .95, .3), (0, 0, .15), "Iron", B, .08)
	for s in (-1, 1):
		box((1.65, .8, .72), (s * 1.35, 0, .62), "White", T, .2, top=(.86, .8), seg=4); noline(ball(.24, (s * 1.35, 0, .6), "Cream", B))
	box((.8, .72, .55), (0, 0, .52), "Cream", B, .14, seg=3)
	for s in (-1, 1): noline(cyl(.14, .1, (s * .18, -.38, .5), "Red", B, .02, (90, 0, 0), 14))

def Coin():
	z = 1.35
	cyl(1.12, .42, (0, 0, z), "White", T, .1, (90, 0, 0), 36); noline(cyl(.9, .5, (0, 0, z), "Ink", B, 0, (90, 0, 0), 34)); noline(cyl(.84, .56, (0, 0, z), "Yellow", B, .06, (90, 0, 0), 34))
	for s in (-1, 1): noline(prism(star2(.56), .1, (0, s * .3, z - .03), "White" if s > 9 else "Gold", B, .03)); noline(prism(star2(.42), .1, (0, s * .33, z - .03), "White", B, .03))
	box((1.3, .7, .34), (0, 0, .1), "Iron", B, .08); box((.4, .3, .4), (0, 0, .3), "Iron", B, .04)

PARTS = [Engine, Stacks, Ram, Rockets, Pipes, Wing, Fins, Clock, Lights, Coin]
clear(); kit.made.clear(); mat = paper()
img = next(n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE").image; img.filepath_raw = os.path.join(HERE, "exports", "Parts_palette.png"); img.save()
ink = bpy.data.materials.new("InkShell"); ink.use_nodes = True; t = ink.node_tree; t.nodes.clear()
o_, mix, geo, em, tr = [t.nodes.new(k) for k in ("ShaderNodeOutputMaterial", "ShaderNodeMixShader", "ShaderNodeNewGeometry", "ShaderNodeEmission", "ShaderNodeBsdfTransparent")]
em.inputs[0].default_value = lin(INK); t.links.new(geo.outputs["Backfacing"], mix.inputs[0]); t.links.new(em.outputs[0], mix.inputs[1]); t.links.new(tr.outputs[0], mix.inputs[2]); t.links.new(mix.outputs[0], o_.inputs[0])
pink = mat.copy(); nt = pink.node_tree; bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); im = next(n for n in nt.nodes if n.type == "TEX_IMAGE"); mu = nt.nodes.new("ShaderNodeMix"); mu.data_type = "RGBA"; mu.blend_type = "MULTIPLY"; mu.inputs[0].default_value = 1; mu.inputs[7].default_value = lin("FF6BC0"); nt.links.new(im.outputs[0], mu.inputs[6]); nt.links.new(mu.outputs[2], bs.inputs["Base Color"])
final = []
for fn in PARTS:
	fn(); out = finish3(mat); name = fn.__name__
	for (g, is_ink), o in out.items():
		if is_ink: o.visible_shadow = False; o.data.materials[0] = ink
		elif g == T: o.data.materials[0] = pink
	render(list(out.values()), os.path.join(HERE, f"Part_{name}.png"), 400, view=(.62, -1, .5), outline=0)
	join_ = [o for k, o in out.items() if k != (T, False)]
	for o in out.values(): o.data.materials[0] = mat
	bpy.ops.object.select_all(action="DESELECT")
	for o in join_: o.select_set(True)
	bpy.context.view_layer.objects.active = join_[0]; bpy.ops.object.join(); join_[0].name = join_[0].data.name = name + "_base"; tint = out[(T, False)]; tint.name = tint.data.name = name + "_tint"; final += [join_[0], tint]
	for o in final[-2:]: print("PART", o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), [round(v, 2) for v in o.dimensions])
for o in final: o.hide_render = False
export(final, os.path.join(HERE, "exports", "CarParts.glb"))
