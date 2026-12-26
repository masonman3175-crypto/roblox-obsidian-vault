"""The hills for the 30 m test: the same as land.py makes, but flat until the modeled field ends (40 m from the asphalt).
Closer than that they lie half a meter lower, hidden under the field. Same pictures as before, so only the shapes are new.
blender -b --factory-startup -P hills.py -- <out folder>"""
import os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
s = open(os.path.join(HERE, "land.py")).read()


def swap(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a)
    s = s.replace(a, b)


swap("* smooth(18, 120, d)\n", "* smooth(40, 140, d)\n")
swap("away = smooth(8, 48, d)", "away = smooth(38, 95, d)")
swap("return -.04 + ditch +", "return -.04 + ditch - .5 + 1.2 * smooth(33, 40, d) +")
swap('        grass(f"near_{n}", kind, side)\n', "")
a, b = s.index("        px = 1024"), s.index("# How high the ground is")
s = s[:a] + "\n" + s[b:]
a, b = s.index("# The plants right beside the road, one mesh"), s.index("bpy.ops.export_scene.gltf")
s = s[:a] + s[b:]
s = s.replace("land.glb", "hills.glb").replace("os.path.abspath(__file__)", "os.path.join(%r, 'land.py')" % HERE)
exec(compile(s, "land.py", "exec"))
