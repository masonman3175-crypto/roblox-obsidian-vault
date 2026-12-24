"""Packs the plants, wind turbine and pylon for Roblox: World.glb plus world.json (where each mesh's middle sits, in meters).
Run from this folder: blender -b --factory-startup -P export_world.py -- <output folder>"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
import kit, structures, woods

OUT = os.path.abspath(sys.argv[-1])
os.makedirs(OUT, exist_ok=True)


def leaves(sheet):
    """The cutouts are stored dark. Roblox has no brightness setting for them, so it goes into the picture."""
    m = bpy.data.materials.get("game_" + sheet)
    if m:
        return m
    src = bpy.data.images.load(os.path.join(woods.MAPS, f"wood_{sheet}.png"))
    px = np.empty(len(src.pixels), np.float32)
    src.pixels.foreach_get(px)
    px = px.reshape(-1, 4)
    c = px[:, :3]
    c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4) * woods.BRIGHT[sheet]
    px[:, :3] = np.clip(np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055), 0, 1)
    img = bpy.data.images.new("Wood_" + sheet, *src.size, alpha=True)
    img.alpha_mode = "CHANNEL_PACKED"
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw, img.file_format = os.path.join(OUT, f"Wood_{sheet}.png"), "PNG"
    img.save()
    m = bpy.data.materials.new("game_" + sheet)
    m.use_nodes = True
    p, t = kit.shader(m), m.node_tree.nodes.new("ShaderNodeTexImage")
    t.image = img
    p.inputs["Roughness"].default_value = 1
    m.node_tree.links.new(t.outputs["Color"], p.inputs["Base Color"])
    m.node_tree.links.new(t.outputs["Alpha"], p.inputs["Alpha"])
    return m


bpy.ops.wm.read_factory_settings(use_empty=True)
woods.leaf_material = leaves
W, keep = woods, []
keep += [W.fir(k) for k in "abc"] + [W.bare(i) for i in range(3)] + [W.fir_young(i) for i in range(2)]
keep += [W.crossed("sapling", "bares", ["bare_young"], 3, 6, bands=3), W.crossed("beech", "bares", ["beech"], 4, 14)]
keep += [W.crossed("shrub_0", "bares", ["shrub_0"], 4, 24), W.crossed("shrub_1", "bares", ["shrub_1", "shrub_0"], 5, 32)]
keep += [W.crossed(f"bramble_{i}", "brush", [f"bramble_{i}", f"bramble_{1 - i}"], 4, 38) for i in range(2)]
keep += [W.patch("grass_a", ["tuft_0", "tuft_1"], 7, 3.4, 2.2, (0.6, 1.0)), W.patch("grass_b", ["tuft_1"], 5, 2.4, 1.8, (0.6, 1.1))]
keep += [W.patch("weeds_a", ["weeds_0", "weeds_1"], 4, 2.4, 1.6, (0.7, 1.1))]
keep += [W.cluster(i, "fir") for i in range(3)] + [W.cluster(i, "bare") for i in range(2)]

col, plain = kit.collection("structures"), bpy.data.materials.new("plain")
m = {"white": plain, "pylon": plain}
structures.turbine(m, col)
structures.pylons(m, col)
whole = next(o for o in col.objects if o.name.startswith("Turbine"))
v = np.array([p.co for p in whole.data.vertices])
faces = [list(p.vertices) for p in whole.data.polygons]
spins = [v[f][:, 1].max() <= -3.19 and v[f][:, 1].min() < -3.3 for f in faces]  # hub and blades, everything in front of the housing
v[:, 2] = np.maximum(v[:, 2], -6)
for name, want in (("TurbineTower", False), ("TurbineRotor", True)):
    keep.append(kit.mesh(name, v, [f for f, s in zip(faces, spins) if s == want], plain))
    keep[-1].data.validate()
    bpy.context.view_layer.objects.active = keep[-1]
pylon = next(o for o in col.objects if o.name.startswith("Pylon"))
keep.append(bpy.data.objects.new("Pylon", pylon.data))

for o in list(bpy.data.objects):
    if o not in keep:
        bpy.data.objects.remove(o)
info = {}
bpy.ops.object.select_all(action="DESELECT")
for o in keep:
    if not o.users_collection:
        bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler, o.scale = (0, 0, 0), (0, 0, 0), (1, 1, 1)
    o.name = o.name.split(".")[0]
    o.data.name = o.name
    p = np.empty(len(o.data.loops), int)
    o.data.loops.foreach_get("vertex_index", p)
    q = np.array([x.co for x in o.data.vertices])[np.unique(p)]
    lo, hi = q.min(0), q.max(0)
    mid, size = (lo + hi) / 2, hi - lo
    tris = sum(len(f.vertices) - 2 for f in o.data.polygons)
    assert 0 < tris < 20000
    info[o.name] = {"at": [round(float(x), 4) for x in (mid[0], mid[2], -mid[1])], "size": [round(float(x), 4) for x in (size[0], size[2], size[1])], "tris": tris}
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "World.glb"), use_selection=True, export_yup=True, export_animations=False)
json.dump(info, open(os.path.join(OUT, "world.json"), "w"), indent=1)
for k, i in info.items():
    print("PACK", k, i)
