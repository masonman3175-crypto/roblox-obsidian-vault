# blender -b --factory-startup -P preview.py -- <out folder> <views> [only,these,modules]
# views: any of 50 250 450 550 (rider), top, side, or all. Example: -- C:/tmp 50,top land,woods
import os, sys, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, kit

args = sys.argv[sys.argv.index("--") + 1:]
out, views = args[0], args[1].split(",")
modules = args[2].split(",") if len(args) > 2 else ["land", "structures", "woods"]
bpy.ops.wm.read_factory_settings(use_empty=True)
kit.sky()
for name in modules:
    if os.path.exists(os.path.join(kit.HERE, name + ".py")):
        importlib.import_module(name).build(kit.collection(name))
        print("BUILT", name)
bike = kit.bike()
for v in ["50", "250", "450", "550", "top", "side"] if views == ["all"] else views:
    if v == "top":
        kit.camera((-10, 180, 330), 0, 78, 60)
    elif v == "side":
        kit.camera((190, 60, 95), -38, 22, 55)
    else:
        kit.rider(float(v))
        bike.location = (1.875, float(v) - 0.03, 0)
    kit.render(os.path.join(out, f"view_{v}.png"))
    print("RENDERED", v)
total = sum(sum(len(p.vertices) - 2 for p in m.polygons) * m.users for m in bpy.data.meshes)
worst = max(bpy.data.meshes, key=lambda m: len(m.polygons), default=None)
print("TRIS drawn", total, "biggest mesh", worst and (worst.name, sum(len(p.vertices) - 2 for p in worst.polygons)), "objects", len(bpy.data.objects))
