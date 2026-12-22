# In Blender: put this folder on sys.path, then `import main; main.rebuild()`. Regenerates every asset, export and SkyGarden.blend.
import bpy, os, importlib, io, contextlib, logging
def rebuild(save=True):
    import run, export
    importlib.reload(run); importlib.reload(export); lib, cars, effects, garden, structure, layout = run.mods()
    lib_c = bpy.data.collections.get("Library")
    if lib_c: bpy.context.view_layer.layer_collection.children["Library"].exclude = False
    cars.build(); effects.build(); effects.arch(); garden.build(); structure.build(); importlib.import_module("tower").build()
    logging.disable(logging.CRITICAL)
    with contextlib.redirect_stdout(io.StringIO()): res = export.export(layout)
    logging.disable(logging.NOTSET)
    n = run.assemble(layout)
    if save: bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(lib.ROOT, "source", "SkyGarden.blend"), compress=True)
    return res, n
