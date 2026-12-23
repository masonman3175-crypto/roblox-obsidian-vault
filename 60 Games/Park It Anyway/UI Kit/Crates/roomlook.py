# blender -b --factory-startup --python roomlook.py -- out.png x y z  tx ty tz      the finished sets together, plain textures
import bpy, sys, os, math
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; c = [float(v) for v in a[1:]]; H = os.path.dirname(os.path.abspath(__file__))
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for n in ("Floor", "Shell", "Walls", "Left", "Wheels", "Back", "Right", "Table"): bpy.ops.import_scene.gltf(filepath=os.path.join(H, "exports", f"Tune_{n}.glb"))
for m in bpy.data.materials:
	if m.node_tree:
		t = m.node_tree; i = next((n for n in t.nodes if n.type == "TEX_IMAGE"), None); u = next((n for n in t.nodes if n.type == "OUTPUT_MATERIAL"), None)
		if i and u: e = t.nodes.new("ShaderNodeEmission"); t.links.new(i.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], u.inputs[0])
s = bpy.context.scene; k = bpy.data.objects.new("c", bpy.data.cameras.new("c")); s.collection.objects.link(k); s.camera = k; k.location = c[:3]; k.rotation_euler = (Vector(c[3:6]) - k.location).to_track_quat("-Z", "Y").to_euler(); k.data.lens = 22
s.render.engine = "CYCLES"; s.cycles.samples = 12; s.cycles.max_bounces = 0; s.view_settings.view_transform = "Standard"; s.render.resolution_x, s.render.resolution_y = 1280, 720; s.render.filepath = a[0]; bpy.ops.render.render(write_still=True)
