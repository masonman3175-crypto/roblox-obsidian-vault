# On top of kit.py: every piece gets a painted look (grain, wear, bolts' grime, soft shade in the corners) that is
# baked into ONE texture per model, so it survives the trip to Roblox. Colours are names in LOOK.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit, random
from kit import *
import numpy as np

LOOK = dict( # kind, colour, second colour (what shows where the edge is worn, or the other end of a blend)
	Blue=("paint", "2F6FD0", "A9B4C4"), BlueDark=("paint", "234F9C", "8F9BB0"), Mint=("paint", "4CC79C", "D8E4DE"), MintDark=("paint", "2E9C78", "B8CCC4"),
	White=("paint", "F1EFE9", "B9B4AC"), Pink=("paint", "F2539F", "FFC1DD"), Navy=("paint", "272C52", "565D92"), Red=("paint", "E2475C", "FFB3A8"),
	Cream=("paint", "FBEBD3", "FFFFFF"), Yellow=("paint", "FFC23C", "FFF0B8"), Orange=("cloth", "FF8A2A", "C85A10"), Grey=("paint", "6F7392", "A9AECA"),
	Steel=("metal", "A9B0BF", "F2F6FF"), Dark=("metal", "4A4F66", "A8AFC8"), Gold=("metal", "E3A53A", "FFF0B0"), Chrome=("metal", "C9D3E4", "FFFFFF"),
	Wood=("wood", "B9763F", "7A4522"), WoodLight=("wood", "DDA468", "A96F3C"), WoodDark=("wood", "96592E", "5E331A"),
	Ink=("flat", "1C1D30", "3A3D5C"), Rubber=("rubber", "2C2E3E", "6A6E88"), Bristle=("wood", "E9C08A", "B07F48"),
	Cloud=("cloud", "FFFFFF", "C9C3F2"), Leaf=("paint", "58B647", "C5F08A"),
	WetPink=("wet", "FF3D9E", "FF9CD0"), WetBlue=("wet", "23A6F5", "9CE0FF"), WetYellow=("wet", "FFC21F", "FFF0A0"),
	Stone=("stone", "5B4A78", "8E79B4"), StoneDark=("stone", "42355C", "6F5C94"), Crystal=("crystal", "8E2BE8", "FFC2FA"), CrystalPink=("crystal", "E43BC8", "FFE0FA"),
	NeonPink=("glow", "FF4FC8", "FFD0F2"), NeonCyan=("glow", "38D8FF", "D6F8FF"), Lamp=("glow", "FFD24A", "FFFBE0"), Magic=("glow", "FF7BF0", "FFFFFF"),
	Wall=("paint", "8FD9BF", "C9F0E2"), WallLow=("paint", "5FB99C", "9ADCC6"), Trim=("paint", "FFEAD2", "FFFFFF"), Ceil=("paint", "5B5684", "8C86B8"), Tiles=("checker", "FFF3E4", "F59AC4"), Pad=("paint", "4D4F72", "8C90BA"), Peg=("paint", "F7D9AE", "FFF3DC"),
	Sky0=("lit", "7B5BE0", "9B6BF0"), Sky1=("lit", "B565E8", "D070E8"), Sky2=("lit", "F06CC0", "FF86C0"), Sky3=("lit", "FF9A8C", "FFB08A"), Sky4=("lit", "FFC873", "FFE09A"), City0=("lit", "A24CB0", "B55AB8"), City1=("lit", "6B3F9E", "7C4CB0"), Sun=("glow", "FFE27A", "FFFFFF"), Hazard=("paint", "FFC21F", "FFF0A0"),
	Heat=("heat", "8E93A6", "3E6BE0"))

MOTTLE = 1 # how blotchy the paint is; big clean rooms turn it down
SHADE, REACH = "2A1C50", 1.1 # colour of the soft shade in corners, and how far it reaches
def _mat(name):
	m = bpy.data.materials.get("P_" + name)
	if m: return m
	kind, c1, c2 = LOOK[name]
	m = bpy.data.materials.new("P_" + name); m.use_nodes = True; t = m.node_tree; t.nodes.clear()
	N, link = t.nodes.new, t.links.new
	def val(op, a, b=None, clamp=False):
		n = N("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
		for i, x in enumerate((a, b)):
			if x is None: continue
			if isinstance(x, (int, float)): n.inputs[i].default_value = x
			else: link(x, n.inputs[i])
		return n.outputs[0]
	def mix(f, a, b, how="MIX"):
		n = N("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = how; n.clamp_result = False
		for i, x in ((0, f), (6, a), (7, b)):
			if isinstance(x, (int, float)): n.inputs[i].default_value = x
			elif isinstance(x, str): n.inputs[i].default_value = lin(x)
			else: link(x, n.inputs[i])
		return n.outputs[2]
	def ramp(f, lo, hi):
		n = N("ShaderNodeMapRange"); n.inputs[1].default_value = lo; n.inputs[2].default_value = hi; n.interpolation_type = "SMOOTHSTEP"; link(f, n.inputs[0]); return n.outputs[0]
	def attr(a, out=2):
		n = N("ShaderNodeAttribute"); n.attribute_name = a; return n.outputs[out]
	def noise(scale, stretch=(1, 1, 1), detail=4, rough=.55):
		mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = stretch; link(attr("loc", 1), mp.inputs[0])
		n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = rough; link(mp.outputs[0], n.inputs[0]); return n.outputs[0]
	geo = N("ShaderNodeNewGeometry")
	bev = N("ShaderNodeBevel"); bev.samples = 8; bev.inputs[0].default_value = .07
	dot = N("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"; link(bev.outputs[0], dot.inputs[0]); link(geo.outputs["Normal"], dot.inputs[1])
	edge = ramp(val("SUBTRACT", 1, dot.outputs["Value"]), .015, .16)
	ao = N("ShaderNodeAmbientOcclusion"); ao.samples = 16; ao.inputs["Distance"].default_value = REACH
	shade = ramp(ao.outputs["AO"], .15, .95)
	sep = N("ShaderNodeSeparateXYZ"); link(geo.outputs["Normal"], sep.inputs[0]); up = sep.outputs[2]
	rnd, grad = attr("rnd"), attr("grad")
	def shine(x, y, z, power): # a painted highlight, the same from everywhere
		d = N("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; link(geo.outputs["Normal"], d.inputs[0]); d.inputs[1].default_value = Vector((x, y, z)).normalized()
		return val("POWER", val("MAXIMUM", d.outputs["Value"], 0), power)
	dark, base = .42, c1
	col = None
	if kind == "paint":
		col = mix(ramp(noise(1.1), .35, .7), mix(.10 * MOTTLE, c1, "000000"), mix(.12 * MOTTLE, c1, "FFFFFF"))
		col = mix(val("MULTIPLY", ramp(noise(9, (.25, 3, 3), 2), .66, .72), .22 * MOTTLE), col, c2) # scratches
		worn = val("MULTIPLY", edge, ramp(noise(3.2, detail=6), .42, .56))
		col = mix(val("MULTIPLY", edge, .28), col, mix(.45, c1, "FFFFFF")); col = mix(val("MULTIPLY", worn, .8), col, c2)
	elif kind == "metal":
		col = mix(ramp(noise(5, (.12, 4, 4), 3), .3, .7), mix(.22, c1, "20243C"), mix(.12, c1, "FFFFFF"))
		col = mix(val("MULTIPLY", shine(-.4, -.7, .75, 5), .55), col, c2); col = mix(val("MULTIPLY", edge, .75), col, c2)
		col = mix(val("MULTIPLY", ramp(noise(2.2, detail=6), .55, .75), .25), col, mix(.5, c1, "2A2036"))
	elif kind == "wood":
		grain = noise(3.4, (.22, 2.6, 2.6), 5, .6); rings = val("FRACT", val("MULTIPLY", noise(1.1, (.16, 1.3, 1.3), 2), 7))
		col = mix(ramp(grain, .32, .68), c2, c1); col = mix(val("MULTIPLY", ramp(rings, .78, .98), .5), col, c2)
		h = N("ShaderNodeHueSaturation"); link(val("ADD", .82, val("MULTIPLY", rnd, .36)), h.inputs["Value"]); link(col, h.inputs["Color"]); col = h.outputs[0]
		col = mix(val("MULTIPLY", edge, .6), col, mix(.5, c1, "FFE9C8"))
	elif kind == "stone":
		col = mix(ramp(noise(1.5, detail=6, rough=.65), .3, .7), mix(.35, c1, "191430"), c2)
		v = N("ShaderNodeTexVoronoi"); v.feature = "DISTANCE_TO_EDGE"; v.inputs["Scale"].default_value = 1.15; link(attr("loc", 1), v.inputs[0])
		col = mix(val("MULTIPLY", val("SUBTRACT", 1, ramp(v.outputs[0], .0, .05)), .6), col, "221A3A"); col = mix(val("MULTIPLY", edge, .7), col, mix(.35, c2, "FFFFFF"))
	elif kind == "concrete": # poured slabs; a faint sweep of tyre marks from the front to the turntable
		px = N("ShaderNodeSeparateXYZ"); link(geo.outputs["Position"], px.inputs[0])
		col = mix(ramp(noise(.45, detail=5), .3, .7), mix(.07, c1, "2B3550"), mix(.10, c1, "FFFFFF")); col = mix(val("MULTIPLY", rnd, .10), col, c2)
		side = val("ABSOLUTE", val("SUBTRACT", val("ABSOLUTE", val("ADD", px.outputs[0], val("MULTIPLY", val("SINE", val("MULTIPLY", px.outputs[1], .16)), 1.1))), 3.1))
		sweep = val("MULTIPLY", val("SUBTRACT", 1, ramp(side, .35, .75)), ramp(noise(1.6, (.3, 1, 1), 3), .25, .7)); sweep = val("MULTIPLY", sweep, val("SUBTRACT", 1, ramp(px.outputs[1], -11, -8)))
		col = mix(val("MULTIPLY", sweep, .26), col, "3A3F4C"); col = mix(val("MULTIPLY", edge, .35), col, "FFFFFF")
	elif kind == "lime": # smooth cut stone
		col = mix(ramp(noise(.8, detail=5), .3, .7), mix(.10, c1, c2), mix(.10, c1, "FFFFFF")); col = mix(val("MULTIPLY", edge, .4), col, "FFF8EA")
	elif kind == "crystal":
		face = val("FRACT", val("ADD", val("MULTIPLY", N("ShaderNodeNewGeometry").outputs["Normal"], 1), 0)) if False else None
		s2 = N("ShaderNodeSeparateXYZ"); link(geo.outputs["Normal"], s2.inputs[0])
		facet = val("FRACT", val("ADD", val("MULTIPLY", s2.outputs[0], 2.3), val("MULTIPLY", s2.outputs[1], 3.7)))
		col = mix(ramp(grad, .02, .95), c1, mix(.35, c1, c2)); col = mix(val("MULTIPLY", facet, .45), col, c2); col = mix(val("MULTIPLY", edge, .85), col, "FFFFFF"); dark = .8
	elif kind == "glow":
		col = mix(val("MULTIPLY", ramp(shine(-.2, -.7, .7, 2), .2, 1), .9), c1, c2); dark = .95
	elif kind == "wet":
		col = mix(ramp(grad, 0, 1), mix(.12, c1, "5A1060"), c1); col = mix(val("MULTIPLY", shine(-.2, -.5, .85, 3), .35), col, c2); col = mix(ramp(shine(-.45, -.75, .55, 26), .35, .75), col, "FFFFFF"); dark = .6
	elif kind == "rubber":
		col = mix(ramp(noise(4), .35, .7), c1, mix(.12 * MOTTLE, c1, "FFFFFF")); col = mix(val("MULTIPLY", edge, .55), col, c2)
	elif kind == "cloth":
		w = N("ShaderNodeTexWave"); w.inputs["Scale"].default_value = 7; link(attr("loc", 1), w.inputs[0])
		col = mix(val("MULTIPLY", w.outputs[1], .35), c1, c2); col = mix(val("MULTIPLY", edge, .4), col, "FFD9A8")
	elif kind == "cloud":
		col = mix(ramp(up, -.8, .5), c2, c1); dark = .75
	elif kind == "lit":
		col = mix(ramp(grad, 0, 1), c1, c2); dark = .97
	elif kind == "checker":
		ck = N("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = 1; mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / 3, 1 / 3, 0); mp.inputs["Location"].default_value = (0, 0, .5); link(geo.outputs["Position"], mp.inputs[0]); link(mp.outputs[0], ck.inputs[0])
		col = mix(ck.outputs[1], c1, c2); col = mix(val("MULTIPLY", ramp(noise(.35), .4, .7), .16), col, "FFFFFF")
		br = N("ShaderNodeTexBrick"); br.offset = 0; br.inputs["Scale"].default_value = 1; br.inputs["Brick Width"].default_value = 3; br.inputs["Row Height"].default_value = 3; br.inputs["Mortar Size"].default_value = .05; link(geo.outputs["Position"], br.inputs[0]); col = mix(val("MULTIPLY", br.outputs[1], .5), col, "B05C92"); ao.inputs["Distance"].default_value = 3
	elif kind == "heat":
		col = mix(ramp(grad, .0, .3), "2F62E8", "A04CE0"); col = mix(ramp(grad, .28, .55), col, "F0A040"); col = mix(ramp(grad, .5, .8), col, c1); col = mix(val("MULTIPLY", shine(-.4, -.4, .8, 6), .7), col, "FFFFFF")
	else:
		col = mix(val("MULTIPLY", edge, .5), c1, c2)
	if kind not in ("glow",):
		col = mix(1, col, mix(shade, mix(dark, SHADE, "FFFFFF"), "FFFFFF"), "MULTIPLY") # soft violet shade where pieces meet
		col = mix(val("MULTIPLY", ramp(up, .3, 1), .10), col, "FFFFFF")
	em, out = N("ShaderNodeEmission"), N("ShaderNodeOutputMaterial"); link(col, em.inputs[0]); link(em.outputs[0], out.inputs[0])
	return m
kit.mat = _mat
GLOSS = dict(paint=(.55, 0), metal=(.4, .6), wood=(.7, 0), rubber=(.92, 0), concrete=(.78, 0), lime=(.85, 0), cloth=(.95, 0), glow=(1, 0)) # roughness, metalness

rng = random.Random(7)
def bolt(at, axis, r=.13, color="Steel", group="Body"):
	"axis: x, -x, y, -y, z"
	rot = dict(x=(0, 90, 0), y=(90, 0, 0), z=(0, 0, 0))[axis[-1]]
	cyl(r * 1.45, .07, at, "Dark" if color == "Steel" else color, group, .02, rot, 14); cyl(r, .2, at, color, group, .04, rot, 6)

def corner(x, y, z, sz, color, group, w=.85, t=.14, bolts="Steel"):
	"armour cap round one corner of a 4 stud crate, with a bolt on both faces"
	sx, sy = (1 if x > 0 else -1), (1 if y > 0 else -1)
	box((w, w, sz), (x - sx * (w / 2 - t), y - sy * (w / 2 - t), z), color, group, .13, seg=3)
	bolt((x + sx * (t + .0), y - sy * .28, z), "x", .12, bolts, group); bolt((x - sx * .28, y + sy * (t + .0), z), "y", .12, bolts, group)

def path(pts, r, color, group, closed=False, n=8, radii=None, smooth=False):
	cu = bpy.data.curves.new("c", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = max(1, n // 4); cu.use_fill_caps = True; cu.resolution_u = 5
	s = cu.splines.new("NURBS" if smooth else "POLY"); s.points.add(len(pts) - 1)
	if smooth: s.use_endpoint_u = not closed; s.order_u = 3
	for i, (p, q) in enumerate(zip(s.points, pts)): p.co = (*q, 1); p.radius = radii[i] if radii else 1
	s.use_cyclic_u = closed
	o = bpy.data.objects.new("t", cu); bpy.context.collection.objects.link(o)
	bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.ops.object.convert(target="MESH")
	return done(bpy.context.object, color, group)

def ring(r, tube_r, at, color, group, rot=(0, 0, 0), n=28, m=8):
	bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=tube_r, major_segments=n, minor_segments=m, location=at, rotation=[math.radians(a) for a in rot])
	return done(bpy.context.object, color, group)

def blob(balls, color, group, res=.13, faces=1400):
	"soft shape poured from balls: (x, y, z, r) or (x, y, z, r, (sx, sy, sz))"
	mb = bpy.data.metaballs.new("mb"); mb.resolution = res; mb.threshold = .35
	for b in balls:
		e = mb.elements.new(type="ELLIPSOID" if len(b) > 4 else "BALL"); e.co = b[:3]; e.radius = b[3] * 1.45
		if len(b) > 4: e.size_x, e.size_y, e.size_z = b[4]
	o = bpy.data.objects.new("mb%d" % len(bpy.data.objects), mb); bpy.context.collection.objects.link(o)
	bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.ops.object.convert(target="MESH")
	o = bpy.context.object
	if len(o.data.polygons) > faces:
		d = o.modifiers.new("d", "DECIMATE"); d.ratio = faces / len(o.data.polygons)
	for x in [x for x in bpy.data.objects if x.type == "META"]: bpy.data.objects.remove(x)
	return done(o, color, group)

def crystal(at, way, length, r, color="Crystal", group="Lid", n=6):
	v, f = [], []
	for z, rr in ((0, r * .72), (length * .62, r)): v += [(rr * math.cos(i * 2 * math.pi / n), rr * math.sin(i * 2 * math.pi / n), z) for i in range(n)]
	v.append((r * .12, 0, length))
	f = [tuple(range(n - 1, -1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n) for i in range(n)]
	e = Vector(way).to_track_quat("Z", "Y").to_euler()
	return mesh(v, f, color, group, .03, at, [math.degrees(a) for a in e], 1)

def tyre(at, r, w, group, rot=(0, 0, 0), tread=22, spokes=5, rim="Chrome", far=False):
	"lying flat: the axle is z"
	M = Matrix.Translation(at) @ Matrix([[1, 0, 0], [0, 1, 0], [0, 0, 1]]).to_4x4()
	from mathutils import Euler
	M = Matrix.Translation(at) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()
	def lathe(prof, color, n=20 if far else 30):
		k = len(prof); v = [(p * math.cos(i * 2 * math.pi / n), p * math.sin(i * 2 * math.pi / n), z) for i in range(n) for p, z in prof]
		f = [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n) for j in range(k)]
		o = mesh(v, f, color, group); o.matrix_world = M; return o
	h = w / 2
	lathe([(r * .60, -h * .8), (r * .72, -h), (r * .9, -h * .92), (r * .97, -h * .6), (r * .97, h * .6), (r * .9, h * .92), (r * .72, h), (r * .60, h * .8)], "Rubber")
	lathe([(r * .54, -h * .7), (r * .63, -h * .78), (r * .63, h * .78), (r * .54, h * .7)], rim)
	def put(o): o.matrix_world = M @ o.matrix_world; return o
	for i in range(tread):
		a = i * 360 / tread
		for s in (-1, 1):
			p = math.radians(a + (0 if s > 0 else 180 / tread))
			put(box((r * .09, r * .17, w * .40), (r * .97 * math.cos(p), r * .97 * math.sin(p), s * w * .23), "Rubber", group, 0 if far else .02, (0, 0, math.degrees(p)), seg=1))
	put(cyl(r * .57, w * .3, (0, 0, 0), "Dark", group, 0, n=20))
	for i in range(spokes):
		p = math.radians(i * 360 / spokes + 18)
		for s in (1,) if far else (-1, 1): put(box((r * .52, r * .13, w * .14), (r * .3 * math.cos(p), r * .3 * math.sin(p), s * w * .27), rim, group, 0 if far else .03, (0, 0, math.degrees(p)), top=(1, .7)))
	for s in (-1, 1): put(cyl(r * .13, w * .16, (0, 0, s * w * .32), rim, group, .03, n=12))

def finish(name, size=1024, groups=None, samples=6, pbr=False):
	"join per group, one shared layout, bake. Returns the objects, each with one textured material."
	objs = []
	by = {}
	for o in kit.made: by.setdefault(o["group"], []).append(o)
	kit.made.clear()
	lights = [] # glowing pieces, so they can light up what is next to them
	for o in [o for l in by.values() for o in l]:
		n_ = o.data.materials[0].name[2:] if o.data.materials else ""
		if n_ in ("NeonPink", "NeonCyan", "Magic", "Lamp") or n_.startswith("Crystal") and n_ + o["group"] and max(o.dimensions) < 3.3:
			bpy.context.view_layer.update(); vs = [o.matrix_world @ v.co for v in o.data.vertices]; c_ = np.array(lin(dict(NeonPink="FF2FB8", NeonCyan="18C8FF", Magic="FF5BE8", Lamp="FFC040").get(n_, "C03BFF"))[:3])
			for q in vs[::max(1, len(vs) // 24)]: lights.append((*q, *c_, .5 if n_ == "Lamp" else .75 if n_.startswith("Crystal") else 1))
	for g, list_ in by.items():
		dg = bpy.context.evaluated_depsgraph_get(); tris = [sum(len(p.vertices) - 2 for p in o.evaluated_get(dg).data.polygons) for o in list_]; over = sum(tris) - 18500 # Roblox takes 20k a mesh
		big = sum(t for t in tris if t > 250)
		for o, t in zip(list_, tris):
			if over > 0 and t > 250: o.modifiers.new("less", "DECIMATE").ratio = 1 - over / big
		for o in list_:
			bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
			if o.data.users > 1: o.data = o.data.copy()
			bpy.ops.object.convert(target="MESH")
			me = o.data; n = len(me.vertices); co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3) * np.array(o.scale)
			lo, hi = co.min(0), co.max(0); ax = np.argsort(-(hi - lo)); r = rng.random()
			loc = co[:, ax] + np.array([rng.uniform(0, 40) for _ in range(3)])
			a = me.attributes.new("loc", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", loc.astype("f").ravel())
			a = me.attributes.new("rnd", "FLOAT", "POINT"); a.data.foreach_set("value", np.full(n, r, "f"))
			g01 = (co[:, ax[0]] - lo[ax[0]]) / max(hi[ax[0]] - lo[ax[0]], 1e-5)
			a = me.attributes.new("grad", "FLOAT", "POINT"); a.data.foreach_set("value", g01.astype("f"))
			while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
		bpy.ops.object.select_all(action="DESELECT")
		for o in list_: o.select_set(True)
		bpy.context.view_layer.objects.active = list_[0]; bpy.ops.object.join(); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
		o = bpy.context.object; o.name = o.data.name = g; bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38))
		for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
		o.data.uv_layers.new(name="UVMap"); objs.append(o)
	bpy.ops.object.select_all(action="DESELECT")
	for o in objs: o.select_set(True)
	bpy.context.view_layer.objects.active = objs[0]
	bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
	bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.0015, area_weight=0, correct_aspect=True, scale_to_bounds=False)
	bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, margin=.002)
	bpy.ops.object.mode_set(mode="OBJECT")
	img = bpy.data.images.new(name, size, size); sc = bpy.context.scene
	sc.render.engine = "CYCLES"; sc.cycles.samples = samples; sc.view_settings.view_transform = "Standard"; sc.render.bake.margin = 6; sc.render.bake.use_clear = True
	try:
		p = bpy.context.preferences.addons["cycles"].preferences
		for kind in ("OPTIX", "CUDA", "HIP", "ONEAPI"):
			try: p.compute_device_type = kind; p.get_devices()
			except Exception: continue
			if any(d.type == kind for d in p.devices):
				for d in p.devices: d.use = d.type == kind
				sc.cycles.device = "GPU"; break
	except Exception as e: print("cpu", e)
	for o in objs:
		for s in o.material_slots:
			t = s.material.node_tree; n = t.nodes.get("Bake") or t.nodes.new("ShaderNodeTexImage"); n.name = "Bake"; n.image = img; t.nodes.active = n
	bpy.ops.object.bake(type="EMIT")
	px = np.array(img.pixels[:], "f").reshape(-1, 4)
	if lights: # second bake: where in space each pixel is, then add the glow
		pos = bpy.data.images.new("pos", size, size, float_buffer=True); pos.colorspace_settings.name = "Non-Color"
		pm = bpy.data.materials.new("pos"); pm.use_nodes = True; t = pm.node_tree; t.nodes.clear(); a, e, u, i_ = t.nodes.new("ShaderNodeNewGeometry"), t.nodes.new("ShaderNodeEmission"), t.nodes.new("ShaderNodeOutputMaterial"), t.nodes.new("ShaderNodeTexImage")
		t.links.new(a.outputs["Position"], e.inputs[0]); t.links.new(e.outputs[0], u.inputs[0]); i_.image = pos; t.nodes.active = i_
		keep = [[s.material for s in o.material_slots] for o in objs]
		for o in objs:
			for s in o.material_slots: s.material = pm
		sc.cycles.samples = 1; bpy.ops.object.bake(type="EMIT")
		P = np.array(pos.pixels[:], "f").reshape(-1, 4)[:, :3]; L = np.array(lights, "f"); add = np.zeros((len(P), 3), "f")
		for i in range(0, len(P), 40000):
			d2 = ((P[i:i + 40000, None, :] - L[None, :, :3]) ** 2).sum(-1); w = np.exp(-d2 / .16) * L[None, :, 6]
			k = w.argmax(1); add[i:i + 40000] = L[k, 3:6] * w[np.arange(len(k)), k][:, None]
		px[:, :3] = 1 - (1 - np.clip(px[:, :3], 0, 1)) * (1 - .62 * add)
	if pbr: # second picture: how shiny (green) and how metallic (blue) each spot is
		gloss = bpy.data.images.new(name + "_mr", size // 2, size // 2); gloss.colorspace_settings.name = "Non-Color"; keep = [[s_.material for s_ in o.material_slots] for o in objs]; seen = {}
		for o in objs:
			for s_ in o.material_slots:
				k = s_.material.name
				if k not in seen:
					m = seen[k] = bpy.data.materials.new("mr"); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e, u, i_ = t.nodes.new("ShaderNodeEmission"), t.nodes.new("ShaderNodeOutputMaterial"), t.nodes.new("ShaderNodeTexImage")
					e.inputs[0].default_value = (1, *GLOSS.get(k[2:], GLOSS.get(LOOK[k[2:]][0], (.7, 0))), 1); t.links.new(e.outputs[0], u.inputs[0]); i_.image = gloss; t.nodes.active = i_
				s_.material = seen[k]
		sc.cycles.samples = 1; bpy.ops.object.bake(type="EMIT"); gloss.filepath_raw = os.path.join(HERE, "exports", name + "_mr.png"); gloss.file_format = "PNG"; gloss.save()
	g_ = px[:, :3].mean(1, keepdims=True); px[:, :3] = np.clip(g_ + (px[:, :3] - g_) * 1.18, 0, 1); img.pixels = px.ravel()
	path_ = os.path.join(HERE, "exports", name + ".png"); img.filepath_raw = path_; img.file_format = "PNG"; img.save()
	m = bpy.data.materials.new("T_" + name); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = .6
	n = m.node_tree.nodes.new("ShaderNodeTexImage"); n.image = img; m.node_tree.links.new(n.outputs[0], b.inputs["Base Color"])
	if pbr:
		n = m.node_tree.nodes.new("ShaderNodeTexImage"); n.image = gloss; q = m.node_tree.nodes.new("ShaderNodeSeparateColor"); m.node_tree.links.new(n.outputs[0], q.inputs[0]); m.node_tree.links.new(q.outputs[1], b.inputs["Roughness"]); m.node_tree.links.new(q.outputs[2], b.inputs["Metallic"])
	for o in objs:
		o.data.materials.clear(); o.data.materials.append(m)
		for p in o.data.polygons: p.material_index = 0
		for a in ("loc", "rnd", "grad"): o.data.attributes.remove(o.data.attributes[a])
	return objs
