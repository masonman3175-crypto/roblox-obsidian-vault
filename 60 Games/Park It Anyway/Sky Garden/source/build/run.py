import importlib, bpy, math, sys
def mods():
    import lib, cars, effects, garden, structure, tower, layout
    for m in (lib, cars, effects, garden, structure, tower, layout): importlib.reload(m)
    return lib, cars, effects, garden, structure, layout
def assemble(layout):
    sc = bpy.context.scene
    lib = bpy.data.collections["Library"]
    for c in lib.children:
        for o in c.objects: o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0)
    a = bpy.data.collections.get("Lobby") or bpy.data.collections.new("Lobby")
    if a.name not in sc.collection.children: sc.collection.children.link(a)
    for o in list(a.objects): bpy.data.objects.remove(o)
    for i, p in enumerate(layout.make()):
        e = bpy.data.objects.new(f"{p['name']}_{i:03d}", None); e.instance_type = 'COLLECTION'; e.instance_collection = bpy.data.collections[p["asset"]]
        e.location = (p["x"], p["y"], p["z"]); e.rotation_euler = (0, 0, math.radians(p["rz"])); e.scale = (p["s"],)*3; e.empty_display_size = .1; a.objects.link(e)
    bpy.context.view_layer.layer_collection.children["Library"].exclude = True
    return len(layout.P)
