import bpy, json, os
from lib import ROOT, PAL
from mathutils import Vector
def export(layout, names=None):
    """One GLB per asset at its own origin, plus a manifest Studio uses to restore exact size, place and colour."""
    out = os.path.join(ROOT, "exports"); lc = bpy.context.view_layer.layer_collection.children["Library"]; lc.exclude = False
    for ch in lc.children: ch.exclude = False
    bpy.context.view_layer.update()
    man = {"palette": {k: {"hex": v[0], "material": v[1], "transparency": v[2], "reflectance": v[3]} for k, v in PAL.items()}, "assets": {}, "placements": layout.make()}
    for c in bpy.data.collections["Library"].children:
        parts = []
        bpy.ops.object.select_all(action='DESELECT')
        for o in c.objects:
            o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0); o.select_set(True); bb = [Vector(b) for b in o.bound_box]
            lo = Vector([min(b[i] for b in bb) for i in range(3)]); hi = Vector([max(b[i] for b in bb) for i in range(3)]); m = (lo+hi)/2; s = hi-lo
            # Blender (x, y, z) -> Roblox (x, z, -y)
            parts.append({"n": o.name, "c": o.name.split("__")[1], "p": [round(v, 5) for v in (m.x, m.z, -m.y)], "s": [round(v, 5) for v in (s.x, s.z, s.y)], "t": sum(len(p.vertices)-2 for p in o.data.polygons)})
        man["assets"][c.name] = parts
        if names is None or c.name in names:
            bpy.ops.export_scene.gltf(filepath=os.path.join(out, f"SG_{c.name}.glb"), export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_materials='EXPORT', export_cameras=False, export_lights=False, export_animations=False)
    bpy.ops.object.select_all(action="DESELECT")
    for c in bpy.data.collections["Library"].children:
        for o in c.objects: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, "SkyGarden_AllAssets.glb"), export_format="GLB", use_selection=True, export_apply=True, export_yup=True, export_materials="EXPORT", export_cameras=False, export_lights=False, export_animations=False)
    json.dump(man, open(os.path.join(out, "manifest.json"), "w"), separators=(",", ":")); lc.exclude = True
    pl = [p["asset"] for p in man["placements"]]
    return {"assets": len(man["assets"]), "placed_parts": sum(len(man["assets"][a]) for a in pl), "tris_placed": sum(p["t"] for a in pl for p in man["assets"][a])}
