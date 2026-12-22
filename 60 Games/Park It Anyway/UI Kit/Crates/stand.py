# blender --background --python stand.py        The Tune Up stand on the roof. Front is -Y.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
clear(); G = "Stand"
box((12, 8, .4), (0, 0, .2), "White", G, .12); box((11, 7, .16), (0, 0, .46), "Sky", G, .05)
# back wall with pegboard
box((10.6, .5, 7.2), (0, 2.9, 4.0), "Blue", G, .14); box((9.4, .2, 4.0), (0, 2.6, 4.9), "White", G, .08)
for x in (-5.05, 5.05): box((.8, .8, 8.2), (x, 2.7, 4.5), "White", G, .14)
for x in (-5.05, 5.05): cyl(.3, 7.4, (x, -2.6, 4.1), "White", G, .05, n=14); cyl(.5, .4, (x, -2.6, .6), "Pink", G, .08, n=14)
# tool chest
box((5.4, 2.4, 3.0), (-1.9, .9, 2.0), "Pink", G, .16); box((5.7, 2.7, .35), (-1.9, .9, 3.6), "White", G, .1)
for i in range(3):
	box((4.8, .16, .74), (-1.9, -.36, 1.05 + i * .88), "PinkDeep", G, .06); box((2.2, .22, .2), (-1.9, -.5, 1.18 + i * .88), "White", G, .07)
# tyres
for i in range(3): cyl(1.25, .72, (3.2, .8, .95 + i * .74), "Tyre", G, .2, n=22); cyl(.68, .76, (3.2, .8, .95 + i * .74), "White", G, .04, n=16)
cyl(1.25, .72, (3.9, -1.0, 1.75), "Tyre", G, .2, (90, 0, 25), 22); cyl(.7, .8, (3.9, -1.0, 1.75), "Yellow", G, .05, (90, 0, 25), 16)
# on the chest: nitro and a little jack
cyl(.42, 1.3, (-3.6, .9, 4.42), "Sky", G, .2, n=16); cyl(.2, .4, (-3.6, .9, 5.2), "Ink", G, .04, n=10); cyl(.44, .3, (-3.6, .9, 4.4), "White", G, 0, n=16)
box((1.3, .9, .7), (-1.0, .9, 4.1), "Yellow", G, .12); tube([(-1.5, .9, 4.4), (-1.35, .9, 4.85), (-.65, .9, 4.85), (-.5, .9, 4.4)], .09, "Ink", G)
# tools on the wall
def wrench(cx, cz, s, y, color, turn, depth=.3):
	t = math.radians(turn); R = lambda p: ((p[0] * math.cos(t) - p[1] * math.sin(t)) * s + cx, (p[0] * math.sin(t) + p[1] * math.cos(t)) * s + cz)
	jaw = [(-.3, -2.2), (0, -2.4), (.3, -2.2), (.3, .9), (.85, 1.35), (.85, 2.1), (.4, 2.45), (.4, 1.75), (0, 1.5), (-.4, 1.75), (-.4, 2.45), (-.85, 2.1), (-.85, 1.35), (-.3, .9)]
	prism([R(p) for p in jaw], depth, (0, y, 0), color, G, .06)
wrench(3.0, 5.0, .62, 2.35, "Steel", 0); wrench(4.0, 5.0, .5, 2.35, "Steel", 0); wrench(2.0, 5.0, .5, 2.35, "Orange", 0)
# striped canopy
for i in range(8): 
	x = -4.72 + i * 1.35; c = "White" if i % 2 else "Pink"
	box((1.35, 6.6, .4), (x, -.2, 8.35), c, G, .05, (10, 0, 0)); cyl(.675, .4, (x, -3.42, 7.55), c, G, .04, (90, 0, 0), 18)
# sign: crossed wrench and screwdriver on a round board
cyl(1.95, .5, (0, -2.3, 9.7), "Sky", G, .14, (90, 0, 0), 30); cyl(1.62, .6, (0, -2.3, 9.7), "White", G, .06, (90, 0, 0), 30)
wrench(0, 9.65, .56, -2.68, "Yellow", -40, .35)
s = math.radians(-40)
P = lambda r: (r * math.sin(-s) * -1, 0, r * math.cos(s))
box((.5, .4, 1.25), (-P(.75)[0], -2.95, 9.7 - P(.75)[2]), "Pink", G, .1, (0, -40, 0))
box((.2, .26, 1.5), (P(.6)[0], -2.95, 9.7 + P(.6)[2]), "Steel", G, .05, (0, -40, 0))
objs = join("stand"); export(objs, os.path.join(HERE, "exports", "TuneStand.glb")); render(objs, os.path.join(HERE, "TuneStand.png"), 640, view=(.5, -1, .32), outline=.03)
