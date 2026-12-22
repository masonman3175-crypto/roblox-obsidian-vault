# Three soft toy clouds, exported on their own (one mesh each, about 50 studs long, origin at the centre).
import bpy, bmesh, math, random, os
from lib import ROOT, material, PAL
def build():
    PAL.setdefault("Cloud", ("FFF3EA", "SmoothPlastic", 0, 0)); out = []
    for k, (n, L, H) in enumerate(((7, 24, 9), (10, 34, 8), (5, 15, 10))):
        rnd = random.Random(40 + k); bm = bmesh.new()
        for i in range(n):
            t = (i/(n-1))*2 - 1; r = H*(1.05 - .55*abs(t)**1.5)*rnd.uniform(.8, 1.12)
            m = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r)
            for v in m["verts"]: v.co.x += t*L; v.co.y += rnd.uniform(-1, 1)*0 + (3.5 if i % 2 else -3)*(1 - abs(t)*.6); v.co.z = max(v.co.z*.82 + r*.35, -1.2 + .12*v.co.z)
        name = f"Cloud{'ABC'[k]}"; me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        old = bpy.data.objects.get(name)
        if old: bpy.data.objects.remove(old)
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o
        a = o.modifiers.new("r", "REMESH"); a.mode = "VOXEL"; a.voxel_size = 1.1
        b = o.modifiers.new("s", "SMOOTH"); b.factor = .6; b.iterations = 9
        c = o.modifiers.new("d", "DECIMATE"); c.ratio = .22
        me2 = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me2; me2.name = name
        me2.shade_smooth(); me2.materials.clear(); me2.materials.append(material("Cloud")); out.append((o, len(me2.polygons)))
    bpy.ops.object.select_all(action="DESELECT")
    for o, _ in out: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT, "exports", "Clouds.glb"), export_format="GLB", use_selection=True, export_apply=True, export_yup=True, export_cameras=False, export_lights=False, export_animations=False)
    info = [(o.name, n, tuple(round(v, 1) for v in o.dimensions)) for o, n in out]
    return info
def clear():
    for n in "ABC":
        o = bpy.data.objects.get("Cloud" + n)
        if o: bpy.data.objects.remove(o)
