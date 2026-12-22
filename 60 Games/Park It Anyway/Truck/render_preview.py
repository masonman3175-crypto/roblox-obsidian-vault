# Renders preview PNGs of joyride_truck.blend with Workbench (material colors, cavity outline).
#   blender -b joyride_truck.blend --python render_preview.py -- <out_dir>
import bpy, math, os, sys
from mathutils import Vector

OUT = sys.argv[sys.argv.index("--") + 1]
scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
shading = scene.display.shading
shading.light = "STUDIO"
shading.color_type = "MATERIAL"
shading.show_cavity = True
shading.show_object_outline = True
scene.render.resolution_x, scene.render.resolution_y = 960, 720
scene.view_settings.view_transform = 'Standard'
scene.view_settings.exposure = 0.75
shading.background_type = 'WORLD'
if not scene.world:
    scene.world = bpy.data.worlds.new('PreviewWorld')
scene.world.color = (.18,.29,.4)
for mat in bpy.data.materials:
    mat.diffuse_color = tuple(c**2.2 for c in mat.diffuse_color[:3]) + (1,)

wheel = bpy.data.objects["Wheel"]
for name, loc, rotz in (("WFL", (-3.25, -4.0, 1.5), math.pi), ("WRL", (-3.25, 4.0, 1.5), math.pi), ("WRR", (3.25, 4.0, 1.5), 0)):
    w = wheel.copy()
    w.name = name
    w.location = loc
    w.rotation_euler = (0, 0, rotz)
    scene.collection.objects.link(w)

cam_data = bpy.data.cameras.new("Cam")
cam_data.lens = 44
cam = bpy.data.objects.new("Cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
target = Vector((0, 0, 4.6))
for i, pos in enumerate(((-19, -19, 10), (15, 21, 10), (-23, 1, 5), (0,23,8), (-14,10,7))):
    if i == 4:
        target=Vector((-2,2,4.6))
        cam_data.lens=46
    cam.location = pos
    cam.rotation_euler = (target - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, f"preview_{i + 1}.png")
    bpy.ops.render.render(write_still=True)
print("RENDERED")
