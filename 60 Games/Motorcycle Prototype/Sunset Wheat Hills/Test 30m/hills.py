"""The hills for the 30 m test: the same as land.py makes, but flat until the modeled field ends (40 m from the asphalt).
Closer than that they lie half a meter lower, hidden under the field. 5 kinds instead of 3, and they differ more: a steep shoulder close by, an open valley, long ridges.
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
swap("hill(wx, wy, 330, 140, 13, 90, 130, 0) - 3.0 * np.exp(-((d - 120) / 60) ** 2)]", """hill(wx, wy, 330, 140, 17, 90, 130, 0) - 3.0 * np.exp(-((d - 120) / 60) ** 2),
                 lambda: hill(wx, wy, 128, 150, 17, 58, 74, .15) + hill(wx, wy, 335, 75, 21, 110, 62, -.1),
                 lambda: hill(wx, wy, 350, 135, 34, 85, 230, .08) - 4.5 * np.exp(-((d - 150) / 65) ** 2)]""")
swap("-330, 140, 9, 110, 130, 0)", "-330, 140, 16, 110, 120, 0)")
swap("hill(wx, wy, -300, 120, 15, 130, 110, -.2)]", """hill(wx, wy, -300, 120, 19, 130, 100, -.2),
                 lambda: hill(wx, wy, -135, 165, 11, 52, 66, .2) + hill(wx, wy, -345, 70, 24, 105, 66, 0),
                 lambda: hill(wx, wy, -265, 135, 27, 95, 84, .25) - 1.5 * np.exp(-((d - 120) / 50) ** 2)]""")
# The fields differ more from each other
swap("            col = col * speck[..., None]\n", "            col = col * speck[..., None]\n            col = col * np.clip(1.35 - .105 / np.maximum(col.mean(-1, keepdims=True), .01), .55, 1.4) * (1, .97, .93)\n")
s = s.replace("for kind in range(3):", "for kind in range(5):")
swap("((-40, 132), (-250, 70), (-330, 200), (-105, 35))", "((-40, 132), (-250, 70), (-330, 200), (-105, 35), (-75, 215), (-160, 120), (-62, 60))")
swap("((70, 190), (250, 60), (330, 200), (125, 90))", "((70, 190), (250, 60), (330, 200), (125, 90), (88, 40), (175, 225), (62, 120))")
a, b = s.index("# The plants right beside the road, one mesh"), s.index("bpy.ops.export_scene.gltf")
s = s[:a] + s[b:]
s = s.replace("land.glb", "hills.glb").replace("os.path.abspath(__file__)", "os.path.join(%r, 'land.py')" % HERE)
exec(compile(s, "land.py", "exec"))
