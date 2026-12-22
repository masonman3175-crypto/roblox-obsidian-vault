# Small toy-shape kit for crates and icons. Front is -Y, up is Z, 1 unit = 1 stud.
import bpy, bmesh, math, os
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
HEX = dict(Blue="1E96FF", BlueDeep="1272D6", White="F6F7FC", Shade="D3D9EA", Ink="262B45", Glass="38456B", Tyre="34384F",
	Pink="FF4FA6", PinkDeep="E0348B", Sky="45D0FF", Yellow="FFCB2E", Gold="FFB81F", GoldDeep="F09A10", Grape="A765F0",
	Mint="35D69B", MintDeep="1FB37E", Steel="B9C2D6", SteelDeep="8E98B2", Cloud="FFFFFF", NeonPink="FF4FD8", NeonCyan="3FE6FF",
	Lilac="BE93FF", LilacDeep="9F6DEB", Red="FF4D5E", Green="4BE37A", Orange="FF8A2A", Wood="E8A45C", Off="59607F")

def lin(h):
	c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
	return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c] + [1]

def mat(name):
	m = bpy.data.materials.get(name)
	if m: return m
	m = bpy.data.materials.new(name)
	m.use_nodes = True
	b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
	b.inputs["Base Color"].default_value = lin(HEX[name])
	b.inputs["Roughness"].default_value = .45
	if name.startswith("Neon"):
		b.inputs["Emission Color"].default_value = lin(HEX[name]); b.inputs["Emission Strength"].default_value = .75
	return m

def clear():
	bpy.ops.wm.read_factory_settings(use_empty=True)

made = []
def done(o, color, group, bevel=0, seg=2):
	o.data.materials.clear(); o.data.materials.append(mat(color))
	if bevel:
		mod = o.modifiers.new("b", "BEVEL"); mod.width = bevel; mod.segments = seg; mod.limit_method = "ANGLE"; mod.angle_limit = math.radians(40)
	o["group"], o["color"] = group, color
	made.append(o)
	return o

def mesh(verts, faces, color, group, bevel=0, at=(0, 0, 0), rot=(0, 0, 0), seg=2):
	me = bpy.data.meshes.new("m"); me.from_pydata(verts, [], faces); me.update()
	o = bpy.data.objects.new("m", me); bpy.context.collection.objects.link(o)
	bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
	o.location, o.rotation_euler = at, [math.radians(r) for r in rot]
	return done(o, color, group, bevel, seg)

def box(size, at, color, group="Body", bevel=.12, rot=(0, 0, 0), top=(1, 1), seg=2):
	x, y, z = [s / 2 for s in size]; tx, ty = top
	v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x*tx, -y*ty, z), (x*tx, -y*ty, z), (x*tx, y*ty, z), (-x*tx, y*ty, z)]
	f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
	return mesh(v, f, color, group, bevel, at, rot, seg)

def cyl(r, h, at, color, group="Body", bevel=.08, rot=(0, 0, 0), n=24, r2=None):
	r2 = r if r2 is None else r2
	v, f = [], []
	for k, rr in ((-h / 2, r), (h / 2, r2)):
		v += [(rr * math.cos(i * 2 * math.pi / n), rr * math.sin(i * 2 * math.pi / n), k) for i in range(n)]
	f = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
	return mesh(v, f, color, group, bevel, at, rot)

def ball(r, at, color, group="Body", squash=(1, 1, 1)):
	bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=r, location=at)
	o = bpy.context.object; o.scale = squash
	return done(o, color, group)

def prism(points, depth, at, color, group="Body", bevel=.08, rot=(0, 0, 0)):
	"flat shape (x, z) pushed along y"
	n = len(points); v = [(x, -depth / 2, z) for x, z in points] + [(x, depth / 2, z) for x, z in points]
	f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
	return mesh(v, f, color, group, bevel, at, rot)

def tube(path, r, color, group="Body", n=10):
	cu = bpy.data.curves.new("c", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 3; cu.use_fill_caps = True
	s = cu.splines.new("POLY"); s.points.add(len(path) - 1)
	for p, q in zip(s.points, path): p.co = (*q, 1)
	o = bpy.data.objects.new("t", cu); bpy.context.collection.objects.link(o)
	bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True)
	bpy.ops.object.convert(target="MESH")
	return done(bpy.context.object, color, group)

def star(r, inner=.52, n=5):
	return [((r if i % 2 == 0 else r * inner) * math.sin(i * math.pi / n), (r if i % 2 == 0 else r * inner) * math.cos(i * math.pi / n)) for i in range(2 * n)]

def join(name):
	"one mesh per group and colour, smooth where it is round. Returns the objects."
	global made
	out = {}
	for o in made:
		out.setdefault((o["group"], o["color"]), []).append(o)
	res = []
	for (g, c), objs in out.items():
		bpy.ops.object.select_all(action="DESELECT")
		for o in objs: o.select_set(True)
		bpy.context.view_layer.objects.active = objs[0]
		bpy.ops.object.convert(target="MESH")
		if len(objs) > 1: bpy.ops.object.join()
		bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
		o = bpy.context.object; o.name = o.data.name = f"{g}_{c}"
		bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
		res.append(o)
	made = []
	return res

def export(objs, path):
	bpy.ops.object.select_all(action="DESELECT")
	for o in objs: o.select_set(True)
	bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True, export_yup=True)
	print("TRIS", os.path.basename(path), sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons))

def render(objs, path, size=512, view=(-.62, -1, .5), pad=1.12, outline=.075, black=False):
	sc = bpy.context.scene
	for o in [x for x in sc.objects if x.type != "MESH" or x.name.startswith("line")]: bpy.data.objects.remove(o)
	for o in sc.objects: o.hide_render = o not in objs
	line = bpy.data.materials.get("Line")
	if not line:
		line = bpy.data.materials.new("Line"); line.use_nodes = True; t = line.node_tree; t.nodes.clear()
		out, mix, geo = t.nodes.new("ShaderNodeOutputMaterial"), t.nodes.new("ShaderNodeMixShader"), t.nodes.new("ShaderNodeNewGeometry")
		em, tr = t.nodes.new("ShaderNodeEmission"), t.nodes.new("ShaderNodeBsdfTransparent")
		em.inputs[0].default_value = lin("1B1740")
		t.links.new(geo.outputs["Backfacing"], mix.inputs[0]); t.links.new(em.outputs[0], mix.inputs[1]); t.links.new(tr.outputs[0], mix.inputs[2]); t.links.new(mix.outputs[0], out.inputs[0])
	pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
	mid = (Vector(map(min, zip(*pts))) + Vector(map(max, zip(*pts)))) / 2
	span = max((p - mid).length for p in pts)
	if outline:
		for o in list(objs):
			d = o.copy(); d.data = o.data.copy(); d.name = "line_" + o.name; sc.collection.objects.link(d); d.hide_render = False
			bm = bmesh.new(); bm.from_mesh(d.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.002); bm.normal_update()
			for v in bm.verts: v.co += v.normal * outline * span / 3
			bmesh.ops.reverse_faces(bm, faces=bm.faces); bm.to_mesh(d.data); bm.free()
			d.data.materials.clear(); d.data.materials.append(line); d.visible_shadow = False
	cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
	cam.data.type = "ORTHO"
	way = Vector(view).normalized(); cam.location = mid + way * 30; cam.rotation_euler = (-way).to_track_quat("-Z", "Y").to_euler()
	right, up = cam.rotation_euler.to_matrix().col[0], cam.rotation_euler.to_matrix().col[1]
	xs, ys = [(p - mid).dot(right) for p in pts], [(p - mid).dot(up) for p in pts]
	cam.location += right * (max(xs) + min(xs)) / 2 + up * (max(ys) + min(ys)) / 2
	cam.data.ortho_scale = max(max(xs) - min(xs), max(ys) - min(ys)) * pad
	for d, e, c in (((-.5, -.6, 1), 4.3, "FFF9F0"), ((1, -.4, .25), 1.7, "BFD6FF"), ((-.2, 1, .4), 1.2, "FFB3DF")):
		L = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); L.data.energy = e; L.data.color = lin(c)[:3]; L.data.angle = .15
		L.rotation_euler = Vector(d).to_track_quat("Z", "Y").to_euler(); sc.collection.objects.link(L)
	w = bpy.data.worlds.get("W") or bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
	bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = lin("CFC8FF"); bg.inputs[1].default_value = 1.05
	sc.render.engine = "CYCLES"; sc.cycles.samples = 48; sc.cycles.use_denoising = True
	sc.render.film_transparent = True; sc.view_settings.view_transform = "Standard"
	sc.render.resolution_x = sc.render.resolution_y = size; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
	sc.render.filepath = path; bpy.ops.render.render(write_still=True)
