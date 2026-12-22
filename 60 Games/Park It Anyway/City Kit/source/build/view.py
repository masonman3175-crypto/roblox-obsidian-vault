# Quick workbench stills of the assembled scene.
import bpy, os
from mathutils import Vector
def shot(name, loc, tgt, lens=35, res=(1000, 1100), color='MATERIAL'):
    s = bpy.context.scene; cam = bpy.data.objects.new("TmpCam", bpy.data.cameras.new("TmpCam")); s.collection.objects.link(cam)
    cam.data.lens = lens; cam.data.clip_end = 2000; cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    old, e = s.camera, s.render.engine; s.camera = cam; s.render.engine = 'BLENDER_WORKBENCH'
    sh = s.display.shading; sh.light = 'STUDIO'; sh.color_type = color; sh.show_shadows = True; sh.show_cavity = True
    s.render.resolution_x, s.render.resolution_y = res; s.render.filepath = os.path.join(os.environ["TEMP"], name + ".png"); bpy.ops.render.render(write_still=True)
    s.camera = old; s.render.engine = e; bpy.data.objects.remove(cam)
