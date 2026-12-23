# blender --background --python crates3.py -- car paint drift outline aura
# The five crates after Concepts/crates-v3-sheet.png: flat toy colours, no painted textures, a thick ink line round
# every piece (each piece carries its own inside-out ink shell, so the line survives the trip to Roblox).
# Front is -Y. Lid pieces turn round the back top edge (y 1.9, z 3).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paintkit import *
import paintkit, numpy as np

INK = "120A33"
COL = dict(Blue="5468F0", BlueDeep="3F4FD0", Cream="FFEBD0", Yellow="FFD52E", Gold="FFC21F", Tyre="2A2B6B", White="FFFFFF", Pink="FF2F9C", PinkDeep="E01C84",
	PaintBlue="3D7BFF", Lilac="A968FF", LilacDeep="8E4DEE", Navy="221B5C", NavyDeep="181347", TubePink="FF3DB0", TubeCyan="35E0FF", Purple="8B3DF5", PurpleDeep="7029D8", PurpleLight="C9A0FF", Ink=INK)
NAMES = list(COL); LINE = .06
kit.mat = lambda name: bpy.data.materials.get(name) or bpy.data.materials.new(name)

def rounded(w, h, r, n=5):
	pts = []
	for cx, cz, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
		pts += [(cx + r * math.cos(math.radians(a0 + 90 * i / n)), cz + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
	return pts
def noline(o): o["noline"] = 1; return o
def grow(pts, d):
	"the same flat shape, d bigger all round"
	n = len(pts); area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)); s = 1 if area > 0 else -1; out = []
	for i in range(n):
		a, b, c = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[(i + 1) % n]); e, f = (b - a).normalized(), (c - b).normalized()
		p, q = Vector((e.y, -e.x)) * s, Vector((f.y, -f.x)) * s; m = (p + q); m = m / max(m.length_squared / 2, .5); out.append(tuple(b + m * d))
	return out
def sticker(pts, at, color, depth=.16, group="Body", edge=.09, bevel=.05, rot=(0, 0, 0)):
	"a flat shape on the front with ink all round it"
	noline(prism(grow(pts, edge), depth * .7, at, "Ink", group, 0, rot)); return noline(prism(pts, depth, (at[0], at[1] - depth * .5, at[2]), color, group, bevel, rot))
def gloss(x, y, z, w=.9, h=.3, turn=-18, group="Lid", color="White"):
	noline(mesh([(px, py, 0) for px, py in rounded(w, h, h / 2.02)], [tuple(range(24))], color, group, 0, (x, y, z), (0, 0, turn)))
def star2(r, inner=.55, n=5, round_=.2):
	"a star with soft tips"
	p = [Vector(q) for q in kit.star(r, inner, n)]; out = []
	for i, b in enumerate(p):
		a, c = p[i - 1], p[(i + 1) % len(p)]; k = round_ if i % 2 == 0 else .12
		s, e = b.lerp(a, k), b.lerp(c, k)
		out += [tuple(s.lerp(b, t).lerp(b.lerp(e, t), t)) for t in (0, .33, .67, 1)]
	return out
def feet(color, group="Body", z=.52, h=.86):
	for s in (-1, 1):
		for t in (-1, 1): box((1.0, 1.0, h), (s * 1.52, t * 1.52, z), color, group, .16, seg=3)
def crate(color, deep, lid=True):
	box((3.7, 3.7, 2.75), (0, 0, 1.6), color, bevel=.1, seg=3); feet(deep)
	if lid: box((4.0, 4.0, .72), (0, 0, 3.32), color, "Lid", .14, seg=3); box((3.5, 3.5, .5), (0, 0, 3.82), color, "Lid", .14, top=(.88, .88), seg=3)

def car():
	box((3.5, 3.6, 2.5), (0, 0, 1.75), "Blue", bevel=.08, seg=3); box((3.7, 3.8, .5), (0, 0, .62), "BlueDeep", bevel=.12, seg=3)
	# roll-up door
	noline(box((2.36, .12, 2.02), (0, -1.86, 1.72), "Ink", bevel=0))
	for i in range(4): noline(box((2.14, .16, .42), (0, -1.9, .98 + i * .485), "Cream", bevel=.05))
	for x in (-1.5, 1.5):
		ball(.42, (x, -2.02, 1.12), "Yellow", squash=(1, .75, 1)); noline(ball(.11, (x - .13, -2.34, 1.27), "White", squash=(1, .4, 1)))
		for y in (-1.15, 1.2):
			s = 1 if x > 0 else -1
			cyl(.7, .62, (s * 1.86, y, .62), "Tyre", bevel=.16, rot=(0, 90, 0), n=26); noline(cyl(.36, .66, (s * 1.88, y, .62), "Ink", bevel=0, rot=(0, 90, 0), n=22)); noline(cyl(.27, .7, (s * 1.89, y, .62), "Cream", bevel=.03, rot=(0, 90, 0), n=20))
	# the lid is the roof
	g = [(-1.78, 2.98), (1.78, 2.98), (0, 4.28)]; prism(g, 3.55, (0, 0, 0), "Blue", "Lid", .04)
	r = [(-2.25, 2.86), (-2.25, 3.26), (0, 4.86), (2.25, 3.26), (2.25, 2.86), (0, 4.38)]
	v = [(x, y, z) for y in (-2.05, 2.05) for x, z in r]; n = 6
	mesh(v, [(0, 1, 2, 5), (2, 3, 4, 5), (6, 11, 8, 7), (8, 11, 10, 9)] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], "Blue", "Lid", .09, seg=3)
	a = math.degrees(math.atan2(1.6, 2.25)); o = [(px, py) for px, py in rounded(.34, .95, .16)]
	for s in (1,): noline(mesh([(px, py, 0) for px, py in o], [tuple(range(24))], "White", "Lid", 0, (.95, -1.15, 4.205), (0, a, 0)))

def drips(xs, top, base, w):
	"a flat curtain with round drips: xs = (x, how low, half width)"
	pts = [(-w / 2, top), (-w / 2, base)]
	for x, low, r in xs:
		pts += [(x - r - .12, base), (x - r, base - .1)] + [(x + r * math.cos(math.radians(a)), low + r + r * math.sin(math.radians(a))) for a in range(180, 361, 30)] + [(x + r, base - .1), (x + r + .12, base)]
	return pts + [(w / 2, base), (w / 2, top)]
def paint():
	crate("Pink", "PinkDeep")
	for x0, w, c, front in ((-.72, 2.62, "Yellow", [(-.95, 2.95, .17), (-.25, 1.95, .24), (.72, 2.8, .19)]), (1.33, 1.5, "PaintBlue", [(-.4, 2.75, .16), (.2, 2.15, .22)])):
		box((w, 3.7, .26), (x0, 0, 4.13), c, "Lid", .1, seg=3)
		f = [(x, z) for x, z in drips(front, 4.2, 3.35, w)]; prism(f, .3, (x0, -2.02, 0), c, "Lid", .09)
		s = -1 if x0 < 0 else 1
		side = [(x, z) for x, z in drips([(-1.1, 2.7, .2), (-.1, 3.0, .17), (.95, 2.3, .22)], 4.2, 3.4, 3.7)]; prism(side, .3, (s * 2.02, 0, 0), c, "Lid", .09, (0, 0, 90))
	gloss(-1.05, -1.0, 4.275, .9, .3, 20); gloss(1.4, -1.1, 4.275, .5, .2, 20)
	# roller
	y = -1.9
	def arm(p, r, c, dy=0):
		q = [(x, y - .1 - dy, z) for x, z in p]; noline(path(q, r, c, "Body", n=12))
	k = [(.95, 1.98), (1.18, 1.98), (1.18, 1.5), (.35, 1.38), (.22, 1.08)]
	arm(k, .16, "Ink"); arm(k, .08, "Cream", .1)
	sticker(rounded(1.8, .62, .16), (0, y, 2.0), "Yellow", .3); noline(prism(rounded(.8, .12, .058), .06, (-.3, y - .32, 2.14), .0 or "White", "Body", 0))
	sticker(rounded(.4, .95, .17), (.1, y, .72), "PaintBlue", .26, rot=(0, 14, 0))

def cloud(b, group): blob([(x, y, z, r, (1, .8, 1)) for x, y, z, r in b], "Cream", group, .1, 1500)
def drift():
	crate("Lilac", "LilacDeep")
	# swoosh
	def arc(r, w, c, d):
		p = [(math.cos(math.radians(a)), math.sin(math.radians(a))) for a in range(-100, 66, 11)]; m = len(p) - 1
		t = [w * (.35 + .65 * math.sin(math.pi * min(1, .25 + i / m * .75))) for i in range(m + 1)]
		o = [(x * (r + t[i]) * 1.15, z * (r + t[i]) * .8) for i, (x, z) in enumerate(p)]; q = [(x * (r - t[i]) * 1.15, z * (r - t[i]) * .8) for i, (x, z) in enumerate(p)]
		noline(prism(o + q[::-1], .12, (.28, -1.88 - d, 1.55), c, "Body", 0, (0, -18, 0)))
	arc(1.2, .36, "Ink", 0); arc(1.33, .13, "Pink", .06); arc(1.08, .13, "Yellow", .06)
	# tyre leaning on the front
	M = (78, 0, -10); at = (-.55, -2.2, 1.55)
	def disc(r, h, c, off, line=True, n=30, bev=.05):
		o = cyl(r, h, Vector(at) + Matrix.Rotation(math.radians(-10), 3, "Z") @ (Matrix.Rotation(math.radians(78), 3, "X") @ Vector((0, 0, off))), c, "Body", bev, M, n)
		return o if line else noline(o)
	disc(1.12, .62, "Tyre", 0, bev=.2); disc(.7, .06, "Ink", .31, False, bev=0); disc(.6, .08, "Cream", .33, False, bev=.02); disc(.46, .06, "Ink", .36, False, bev=0)
	R = Matrix.Rotation(math.radians(-10), 3, "Z") @ Matrix.Rotation(math.radians(78), 3, "X")
	for i in range(5):
		a = math.radians(90 + 72 * i); o = box((.5, .17, .07), (0, 0, 0), "Cream", "Body", .02); o.location = Vector(at) + R @ Vector((.27 * math.cos(a), .27 * math.sin(a), .4)); o.rotation_euler = (R @ Matrix.Rotation(a, 3, "Z")).to_euler(); noline(o)
	disc(.17, .1, "Cream", .42, False, 14, .02)
	noline(path([Vector(at) + R @ Vector((.93 * math.cos(math.radians(a)), .93 * math.sin(math.radians(a)), .315)) for a in range(105, 160, 9)], .05, "PurpleLight", "Body"))
	cloud([(-1.75, -2.2, .5, .52), (-1.15, -2.35, .72, .6), (-.5, -2.35, .45, .5), (.05, -2.3, .36, .36), (-1.9, -1.7, .4, .4)], "Body")
	cloud([(.35, -2.2, 2.45, .4), (.9, -2.3, 2.65, .55), (1.5, -2.2, 2.45, .42), (1.9, -1.9, 2.35, .34)], "Body")
	cloud([(-1.3, -1.0, 4.25, .5), (-.6, -.9, 4.5, .65), (.25, -.8, 4.75, .8), (1.05, -.8, 4.4, .6), (-.1, 0, 4.4, .6)], "Lid")
	gloss(-1.1, .9, 4.09, .8, .26)

def outline():
	box((3.5, 3.5, 2.8), (0, 0, 1.6), "Navy", bevel=.06)
	def rails(z, group):
		for s in (-1, 1):
			for o in (cyl(.23, 3.2, (0, s * 1.75, z), "TubePink", group, .05, (0, 90, 0), 18), cyl(.23, 3.2, (s * 1.75, 0, z), "TubePink", group, .05, (90, 0, 0), 18)): pass
			for t in (-1, 1): box((.72, .72, .66), (s * 1.75, t * 1.75, z), "TubePink", group, .2, seg=4)
	rails(.36, "Body"); rails(3.24, "Lid")
	for s in (-1, 1):
		for t in (-1, 1): cyl(.17, 2.3, (s * 1.75, t * 1.75, 1.8), "TubeCyan", "Body", .04, n=16)
	box((3.4, 3.4, .8), (0, 0, 3.4), "Navy", "Lid", .08); box((3.1, 3.1, .5), (0, 0, 3.8), "NavyDeep", "Lid", .1, top=(.94, .94))
	q = 1.5
	for a, b, c in (((-q, -q), (q, -q), "TubePink"), ((-q, q), (q, q), "TubeCyan"), ((q, -q), (q, q), "TubeCyan"), ((-q, -q), (-q, q), "TubePink")):
		path([(a[0] * .93, a[1] * .93, 4.06), (b[0] * .93, b[1] * .93, 4.06)], .13, c, "Lid", n=14)
	for s in (-1, 1):
		for t in (-1, 1): noline(ball(.19, (s * q * .93, t * q * .93, 4.06), "TubePink", "Lid"))
	gloss(-.5, -.6, 4.06, .8, .24, 20, color="LilacDeep")
	# the sign, front and both sides
	for turn in (0, 90, -90):
		R = Matrix.Rotation(math.radians(turn), 3, "Z")
		def t(p, r, c, d, closed=False): noline(path([R @ Vector((x, -1.82 - d, z)) for x, z in p], r, c, "Body", closed, 12))
		shell = [(-1.12, .98), (-1.18, 1.5), (-1.0, 1.72), (-.78, 1.78), (-.62, 2.2), (-.45, 2.32), (.45, 2.32), (.62, 2.2), (.78, 1.78), (1.0, 1.72), (1.18, 1.5), (1.12, .98)]
		t(shell, .075, "TubeCyan", .06, True); t([(-.78, 1.78), (.78, 1.78)], .06, "TubeCyan", .06)
		for x in (-.85, .85): t([(x - .17, .95), (x - .15, .76), (x + .15, .76), (x + .17, .95)], .065, "TubeCyan", .06); o = noline(ball(.17, R @ Vector((x * .8, -1.86, 1.38)), "Cream"))

def aura():
	crate("Purple", "PurpleDeep")
	big = star2(1.34); c = (0, -1.84, 1.6)
	noline(prism(grow(big, .12), .14, c, "PurpleLight", "Body", .03)); noline(prism(big, .16, (c[0], c[1] - .02, c[2]), "Ink", "Body", 0))
	s = star2(.98, .58); o = prism(s, .5, (0, -2.06, 1.58), "Yellow", "Body", .13)
	noline(ball(.13, (-.3, -2.3, 1.98), "White", squash=(1.6, .35, .8)))
	def orbit(r, tilt, lean, col):
		Q = Matrix.Rotation(math.radians(lean), 3, "Y")
		# a wide hoop: its low half passes in front of the star, its high half behind it
		path([Vector((0, -2.24 + .3 * math.sin(a * math.pi / 24), 1.55)) + Q @ Vector((r * math.cos(a * math.pi / 24), 0, tilt * math.sin(a * math.pi / 24))) for a in range(48)], .08, col, "Body", True, 10)
	orbit(1.95, .5, -13, "TubeCyan"); orbit(1.72, .42, 9, "TubePink")
	for s_ in (-1, 1): # the same star, small, on the sides
		noline(prism(star2(1.0), .1, (s_ * 1.86, 0, 1.75), "Ink", "Body", 0, (0, 0, 90))); noline(prism(star2(.8), .18, (s_ * 1.88, 0, 1.75), "Yellow", "Body", .04, (0, 0, 90)))
	gloss(-1.05, -.95, 4.085, .85, .28, 20); gloss(-.4, -1.18, 4.085, .22, .2, 20)

def palette():
	"one column per colour, dark at the bottom to light at the top"
	img = bpy.data.images.get("CratePalette") or bpy.data.images.new("CratePalette", 256, 64); n = len(NAMES); px = np.ones((64, 256, 4), "f")
	rgb = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
	for i, k in enumerate(NAMES):
		c = rgb(COL[k]); d, l = c * .72 + rgb("1B0F66") * .26, c * .74 + .26
		if k in ("Cream", "White"): d = c * .7 + rgb("9C84E8") * .3
		if k in ("Ink", "White") or k.startswith("Tube"): d, l = (c, c) if not k.startswith("Tube") else (c * .85, c * .6 + .4)
		for y in range(64):
			t = y / 63; px[y, i * 256 // n:(i + 1) * 256 // n, :3] = d + (c - d) * t * 2 if t < .5 else c + (l - c) * (t - .5) * 2
	img.pixels = px.ravel(); img.filepath_raw = os.path.join(HERE, "exports", "Crate3_palette.png"); img.file_format = "PNG"; img.save(); return img
def paper():
	m = bpy.data.materials.new("Palette"); m.use_nodes = True; m.use_backface_culling = True; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = .9
	t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = palette(); m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"]); return m
LIGHT = Vector((-.15, -.55, .8)).normalized()
def finish3(mat):
	groups = {}
	for o in list(kit.made):
		bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
		bpy.ops.object.convert(target="MESH"); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
		bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
		w = o.modifiers.new("flat", "WEIGHTED_NORMAL"); w.keep_sharp = True; w.weight = 90
		for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
		me = o.data; line = None
		if not o.get("noline"):
			line = o.copy(); line.data = me.copy(); bpy.context.collection.objects.link(line)
			bm = bmesh.new(); bm.from_mesh(line.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.004); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update()
			for v in bm.verts:
				k = 1 / max(sum(max(v.normal.dot(f.normal), .4) for f in v.link_faces) / max(len(v.link_faces), 1), .5); v.co += v.normal * LINE * k
			bmesh.ops.reverse_faces(bm, faces=bm.faces); bm.to_mesh(line.data); bm.free()
		for x, name in ((o, o["color"]), (line, "Ink")):
			if not x: continue
			me = x.data
			while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
			uv = me.uv_layers.new(name="UVMap"); u = (NAMES.index(name) + .5) / len(NAMES); nor = me.corner_normals
			for i in range(len(me.loops)): uv.data[i].uv = (u, .06 + .88 * max(0, min(1, .5 + .5 * nor[i].vector.dot(LIGHT))) ** 1.15)
			me.materials.clear(); me.materials.append(mat)
			for p in me.polygons: p.material_index = 0
			groups.setdefault((o["group"], x is line), []).append(x)
	kit.made.clear(); out = {}
	for key, l in groups.items():
		bpy.ops.object.select_all(action="DESELECT")
		for o in l: o.select_set(True)
		bpy.context.view_layer.objects.active = l[0]
		if len(l) > 1: bpy.ops.object.join()
		o = bpy.context.object; o.name = o.data.name = key[0] + ("_ink" if key[1] else ""); out[key] = o
	return out

if __name__ == "__main__":
	want = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["car", "paint", "drift", "outline", "aura"]
	for name in want:
		clear(); kit.made.clear(); globals()[name](); out = finish3(paper()); objs = list(out.values())
		# picture first (Cycles needs a see-through back for the ink)
		ink = bpy.data.materials.new("InkShell"); ink.use_nodes = True; t = ink.node_tree; t.nodes.clear()
		o_, mix, geo, em, tr = [t.nodes.new(k) for k in ("ShaderNodeOutputMaterial", "ShaderNodeMixShader", "ShaderNodeNewGeometry", "ShaderNodeEmission", "ShaderNodeBsdfTransparent")]
		em.inputs[0].default_value = lin(INK); t.links.new(geo.outputs["Backfacing"], mix.inputs[0]); t.links.new(em.outputs[0], mix.inputs[1]); t.links.new(tr.outputs[0], mix.inputs[2]); t.links.new(mix.outputs[0], o_.inputs[0])
		for (g, is_ink), o in out.items():
			if is_ink: o.visible_shadow = False; o.data.materials[0] = ink
		render(objs, os.path.join(HERE, f"Crate3_{name}.png"), 512, view=(.62, -1, .5), outline=0)
		pal = bpy.data.materials["Palette"]; final = []
		for g in ("Body", "Lid"):
			a, b = out[(g, False)], out[(g, True)]; b.data.materials[0] = pal; bpy.ops.object.select_all(action="DESELECT"); b.select_set(True); a.select_set(True); bpy.context.view_layer.objects.active = a; bpy.ops.object.join(); a.name = a.data.name = g + "_" + name; final.append(a)
		export(final, os.path.join(HERE, "exports", f"Crate3_{name}.glb"))
		for o in final: print("PART", o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), [round(v, 2) for v in o.dimensions])
