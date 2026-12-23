# blender -b --python sheet.py -- out.png a.png b.png ...   pictures side by side on light grey
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; tiles = []
for p in a[1:]:
	i = bpy.data.images.load(p); w, h = i.size; x = np.array(i.pixels[:]).reshape(h, w, 4); al = x[..., 3:]; x[..., :3] = x[..., :3] * al + .82 * (1 - al); x[..., 3] = 1; tiles.append(x)
h = min(t.shape[0] for t in tiles); s = np.concatenate([t[:h] for t in tiles], 1); o = bpy.data.images.new("o", s.shape[1], s.shape[0]); o.pixels = s.ravel(); o.filepath_raw = a[0]; o.file_format = "PNG"; o.save()
