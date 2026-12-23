"""Bends "Fps arms" by DJMaesen (Sketchfab, CC Attribution) around our grips and adds them to the bike.
Run after remodel_bike.py: blender -b Superbike.blend -P pose_arms.py -- <fps_arms.glb> <output folder>
Works on the rider's right arm (-X), the left one is its mirror. Model is in centimetres, front is -Y."""
import bpy, bmesh, sys, math, json
import numpy as np
from mathutils import Vector as V, Matrix, Quaternion

SRC, OUT = sys.argv[sys.argv.index("--") + 1:][:2]
CM = .01
# Joints of the open hand, read off the model: knuckle, two finger joints, tip
FINGERS = {
    "index": [(-17.4, -36.3, .5), (-15.9, -40.5, -.6), (-14.7, -42.4, -1.3), (-13.2, -43.9, -2.05)],
    "middle": [(-17.7, -36.5, -2.0), (-15.6, -40.5, -4.1), (-13.9, -42.0, -4.8), (-12.3, -43.3, -5.2)],
    "ring": [(-17.9, -35.1, -4.7), (-15.9, -38.2, -6.4), (-14.2, -39.7, -7.3), (-12.3, -40.9, -8.25)],
    "pinky": [(-18.2, -33.6, -6.8), (-16.2, -35.4, -8.3), (-14.4, -36.4, -9.0), (-13.2, -37.7, -9.5)],
    "thumb": [(-16.4, -28.8, 1.5), (-13.9, -30.8, 2.9), (-11.9, -32.8, 3.5), (-9.8, -34.6, 3.6)],
}
WRIST, ELBOW, END = V((-20.2, -25.2, -.6)), V((-21.3, 3.0, 6.0)), V((-19.5, 26.0, 14.5))

before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=SRC)
bpy.context.view_layer.update()
new = [o for o in bpy.data.objects if o not in before]
src = next(o for o in new if o.type == "MESH")
mat = src.data.materials[0]
bm = bmesh.new()
bm.from_mesh(src.data)
bm.transform(src.matrix_world)
for o in new:
    bpy.data.objects.remove(o)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x > 0], context="VERTS")
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)

# Bare skin at the wrist goes, the sleeve will cover the gap
tree = mat.node_tree
bsdf = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")


def source_image(socket):
    seen, todo = set(), [l.from_node for l in socket.links]
    while todo:
        n = todo.pop()
        if n.type == "TEX_IMAGE":
            return n.image
        if n not in seen:
            seen.add(n)
            todo += [l.from_node for i in n.inputs for l in i.links]


base = source_image(bsdf.inputs["Base Color"])
w, h = base.size
px = np.empty(w * h * 4, np.float32)
base.pixels.foreach_get(px)
px = px.reshape(h, w, 4)
uv = bm.loops.layers.uv.active


def tone(f):
    u, t = np.mean([l[uv].uv[:] for l in f.loops], axis=0)
    return px[int(t * h) % h, int(u * w) % w]


skin = [f for f in bm.faces if tone(f)[0] - tone(f)[2] > .10 and -26 < f.calc_center_median().y < -14]
print("SKIN faces removed", len(skin), "at y", sorted({round(f.calc_center_median().y) for f in skin}))
bmesh.ops.delete(bm, geom=skin, context="FACES")
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")

# ---------- which part is glove, which is sleeve ----------
bm.verts.index_update()
bm.verts.ensure_lookup_table()
part = [-1] * len(bm.verts)
count = 0
for v in bm.verts:
    if part[v.index] >= 0:
        continue
    todo = [v]
    part[v.index] = count
    while todo:
        for e in todo.pop().link_edges:
            for q in e.verts:
                if part[q.index] < 0:
                    part[q.index] = count
                    todo.append(q)
    count += 1
boxes = {k: [v.co.y for v in bm.verts if part[v.index] == k] for k in range(count)}
print("PIECES", {k: (len(b), round(min(b), 1), round(max(b), 1)) for k, b in boxes.items()})
glove = {k for k, b in boxes.items() if min(b) < -24.5 and max(b) < -10}

# ---------- weights: each point follows the nearest bones ----------
bones = [("fore", ELBOW, WRIST, None), ("hand", WRIST, (V(FINGERS["middle"][0]) + V(FINGERS["ring"][0])) / 2, "fore")]
for name, j in FINGERS.items():
    j = [V(p) for p in j]
    for i in range(3):
        bones.append((name + str(i), j[i], j[i + 1], "hand" if i == 0 else name + str(i - 1)))
index = {b[0]: i for i, b in enumerate(bones)}
P = np.array([v.co[:] for v in bm.verts])


def seg_dist(p, a, b):
    a, b = np.array(a), np.array(b)
    t = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
    return np.linalg.norm(p - a - t[:, None] * (b - a), axis=1), t


W = np.zeros((len(P), len(bones)))
names = list(FINGERS)
D = {n: np.min([seg_dist(P, bones[index[n + str(i)]][1], bones[index[n + str(i)]][2])[0] for i in range(3)], axis=0) for n in names}
owner = np.array(names)[np.argmin([D[n] for n in names], axis=0)]


def ease(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


for n in names:
    j = [np.array(p) for p in FINGERS[n]]
    mine = owner == n
    # how far each point is past each joint, along the bend
    past = []
    for i in range(3):
        d1 = j[i + 1] - j[i]
        d1 = d1 / np.linalg.norm(d1)
        d0 = j[i] - (np.array(WRIST) if i == 0 else j[i - 1])
        d0 = d0 / np.linalg.norm(d0)
        axis = (d0 + d1) / np.linalg.norm(d0 + d1)
        soft = (1.5 if n != "thumb" else 2.0) if i == 0 else .75
        past.append(ease(((P - j[i]) @ axis + soft) / (2 * soft)))
    a, b, c = past
    b, c = b * a, c * b * a
    W[mine, index["hand"]] = (1 - a)[mine]
    W[mine, index[n + "0"]] = (a - b)[mine]
    W[mine, index[n + "1"]] = (b - c)[mine]
    W[mine, index[n + "2"]] = c[mine]
near = [[e.other_vert(v).index for e in v.link_edges] for v in bm.verts]
palm = np.array([p[1] > -38 for p in P])
for _ in range(3):  # soften the webbing between fingers
    W2 = np.array([W[i] * .5 + W[n].mean(0) * .5 if n else W[i] for i, n in enumerate(near)])
    W = np.where((palm & (owner != "thumb"))[:, None], W2, W * .7 + W2 * .3)

# ---------- the pose ----------
out = V((-.0655, .0295, -.013)).normalized()  # along the right grip, away from the middle
grip = V((-.284, -.3605, .9505)) - out * .004
fwd = (V((0, -1, 0)) - out * V((0, -1, 0)).dot(out)).normalized()
down = out.cross(fwd)
if down.z > 0:
    down = -down
tilt = math.radians(14)
F = (fwd * math.cos(tilt) - down * math.sin(tilt)).normalized()  # wrist to knuckles
PALM = (fwd * math.sin(tilt) + down * math.cos(tilt)).normalized()  # back of hand to grip


def basis(across, along):
    x = across.normalized()
    y = (along - x * along.dot(x)).normalized()
    return Matrix((x, y, x.cross(y))).transposed()


knuckles = [V(FINGERS[n][0]) for n in ("index", "middle", "ring", "pinky")]
middle = sum(knuckles, V()) / 4
R_hand = basis(out, F) @ basis(knuckles[3] - knuckles[0], middle - WRIST).transposed()
assert (R_hand @ V((1, 0, 0))).dot(PALM) > 0, "palm faces away from the grip"
RADIUS, FINGER = .0165, .0085
knuckle_at = grip - PALM * (RADIUS + .0150) + F * .014
hand = lambda p: knuckle_at + R_hand @ ((V(p) - middle) * CM)
move = {"hand": (R_hand, hand(WRIST))}


def swing(a, b):
    return a.normalized().rotation_difference(b.normalized()).to_matrix()


def around(p, length, reach):
    """Next joint: 'length' away from p, 'reach' away from the grip centre, further round the front."""
    q = p - grip
    k = q.dot(out)
    x, y = q.dot(F), q.dot(-PALM)
    d = max(math.hypot(x, y), 1e-6)
    reach = min(max(reach, abs(d - length) + 1e-4), d + length - 1e-4)
    a = (reach ** 2 - length ** 2 + d ** 2) / (2 * d)
    s = math.sqrt(max(reach ** 2 - a * a, 0))
    # turning from the top towards the front, then under
    return grip + out * k + F * ((x * a + y * s) / d) - PALM * ((y * a - x * s) / d)


for n, joints in FINGERS.items():
    rest = [V(p) for p in joints]
    at, R = hand(rest[0]), R_hand
    slack = {"index": .0025, "middle": 0, "ring": 0, "pinky": .001, "thumb": 0}[n]
    for i in range(3):
        d = (rest[i + 1] - rest[i]) * CM
        if n == "thumb":  # the thumb goes behind and under, towards the index finger
            inner = (hand(knuckles[0]) - grip).dot(out)
            goal = [grip + out * (inner + .002) - F * .031 - PALM * .010, grip + out * (inner - .003) - F * .024 + PALM * .019,
                    grip + out * (inner - .002) + F * .004 + PALM * .030][i]
            to = at + (goal - at).normalized() * d.length
        else:
            to = around(at, d.length, RADIUS + FINGER + slack + (.0045, .001, -.001)[i])
        R = swing(R @ d, to - at) @ R
        move[n + str(i)] = (R, at.copy())
        at = to

wrist = hand(WRIST)
EYE = V((0, -.05, 1.27))
shoulder = EYE + V((-.185, .13, -.23))
FORE, UPPER = (ELBOW - WRIST).length * CM, .31
reach = shoulder - wrist
dist = min(reach.length, (FORE + UPPER) * .985)
along, hint = reach.normalized(), V((-1, .1, -.55))
part_way = (FORE ** 2 - UPPER ** 2 + dist ** 2) / (2 * dist)
elbow = wrist + along * part_way + (hint - along * hint.dot(along)).normalized() * math.sqrt(max(FORE ** 2 - part_way ** 2, 0))
up_dir = (shoulder - elbow).normalized()
# roll the sleeve so its bend matches the arm's bend
rest_f, rest_u = (ELBOW - WRIST).normalized(), (END - ELBOW).normalized()
to_f = (elbow - wrist).normalized()
R_fore = basis(to_f, up_dir) @ basis(rest_f, rest_u).transposed()
R_upper = swing(R_fore @ rest_u, up_dir) @ R_fore
move["fore"] = (R_fore, elbow)
pivot = {"hand": WRIST, "fore": ELBOW, **{n + str(i): V(FINGERS[n][i]) for n in names for i in range(3)}}


def blend(points, weights, table):
    """Dual quaternion skinning: joints bend without going flat."""
    real, dual = np.zeros((len(points), 4)), np.zeros((len(points), 4))
    first = None
    for i, (R, at, rest) in enumerate(table):
        q = R.to_quaternion()
        t = at - R @ (V(rest) * CM)
        d = Quaternion((0, *t)) @ q
        q, d = np.array(q[:]), np.array(d[:]) * .5
        first = q if first is None else first
        if q @ first < 0:
            q, d = -q, -d
        real += weights[:, i:i + 1] * q
        dual += weights[:, i:i + 1] * d
    size = np.linalg.norm(real, axis=1, keepdims=True)
    real, dual = real / size, dual / size
    res = []
    for p, r, d in zip(points, real, dual):
        r, d = Quaternion(r), Quaternion(d)
        t = (d @ r.conjugated()) * 2
        res.append(r @ (V(p) * CM) + V(t[1:]))
    return res


is_glove = np.array([part[i] in glove for i in range(len(P))]) if glove else P[:, 1] < -22.3
hand_names = [b[0] for b in bones[1:]]
new_hand = blend(P, W[:, 1:] / np.maximum(W[:, 1:].sum(1, keepdims=True), 1e-9), [(*move[n], pivot[n]) for n in hand_names])
# The sleeve is slid over the glove's cuff while the arm is still straight, then bends with wrist and elbow
Q = P.copy()
near_hand = ease((-P[:, 1] - 2) / 14)
rim = P[~is_glove & (P[:, 1] < -18)]
middle_x, middle_z = (rim[:, 0].min() + rim[:, 0].max()) / 2, (rim[:, 2].min() + rim[:, 2].max()) / 2
wider = 1 + .24 * ease((-P[:, 1] - 11) / 5)
Q[:, 0] = middle_x + (P[:, 0] - middle_x) * wider
Q[:, 2] = middle_z + (P[:, 2] - middle_z) * wider
Q[:, 1] -= 3.4 * near_hand
elbow_w, wrist_w = ease((Q[:, 1] - (ELBOW.y - 7)) / 14), ease((-Q[:, 1] - 13) / 12)
new_arm = blend(Q, np.stack((1 - elbow_w - wrist_w, elbow_w, wrist_w), 1), [(R_fore, elbow, ELBOW), (R_upper, elbow, ELBOW), (R_hand, wrist, WRIST)])
for i in range(len(P)):
    bm.verts[i].co = new_hand[i] if is_glove[i] else new_arm[i]


# Bones for the game. Wrist and Elbow turn half as much as the joint bends, so the sleeve curves instead of folding.
hinge = lambda w: (np.clip(1 - 2 * w, 0, 1), 1 - np.abs(2 * w - 1), np.clip(2 * w - 1, 0, 1))
f0, half_w, hand_w = hinge(np.where(is_glove, 1, wrist_w))
f1, half_e, up_w = hinge(np.where(is_glove, 0, elbow_w))
SKIN = {"Hand": hand_w, "Wrist": half_w, "Fore": np.clip(f0 + f1 - 1, 0, 1), "Elbow": half_e, "Upper": up_w}

for m in (bpy.data.materials.get("arms"),):
    if m:
        bpy.data.materials.remove(m)
mat.name = "arms"
# black gloves, black sleeves
g = px[..., :3].mean(-1, keepdims=True)
img = bpy.data.images.new("arms_color", w, h)
img.pixels.foreach_set(np.dstack((np.clip((g * .85 + px[..., :3] * .15) * .62, 0, 1), np.ones((h, w)))).astype(np.float32).ravel())
img.scale(1024, 1024)
img.pack()
node = next(n for n in tree.nodes if n.type == "TEX_IMAGE" and n.image == base)
node.image = img
# worn matte leather, not wet
orm = source_image(bsdf.inputs["Roughness"])
q = np.empty(orm.size[0] * orm.size[1] * 4, np.float32)
orm.pixels.foreach_get(q)
q = q.reshape(-1, 4)
print("ROUGH before", q[:, 1].mean().round(3), "metal", q[:, 2].mean().round(3))
q[:, 1], q[:, 2] = np.clip(.42 + .55 * q[:, 1], 0, 1), 0
orm.pixels.foreach_set(q.ravel())
orm.update()
orm.scale(1024, 1024)
orm.pack()
for side in "RL":
    d = bpy.data.meshes.new("arm" + side)
    bm.to_mesh(d)
    if side == "L":
        d.transform(Matrix.Scale(-1, 4, (1, 0, 0)))
        d.flip_normals()
    d.materials.clear()
    d.materials.append(mat)
    d.polygons.foreach_set("use_smooth", [True] * len(d.polygons))
    o = bpy.data.objects.new(f"arm{side}__arms_1", d)
    bpy.context.scene.collection.objects.link(o)
    for name, w in SKIN.items():
        g = o.vertex_groups.new(name=name)
        for i, x in enumerate(w):
            if x > .001:
                g.add([i], float(x), "REPLACE")
game = lambda p: [-p.x, p.z, p.y]
json.dump({"wrist": game(wrist), "elbow": game(elbow), "shoulder": game(shoulder), "grip": game(grip), "out": game(out), "fore": FORE, "upper": UPPER}, open(OUT + "/arms.json", "w"))
print("ARM wrist", wrist, "elbow", elbow, "shoulder gap", round((shoulder - elbow).length, 3), "BASE", base.name, "tone", px[..., :3].mean((0, 1)))
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT + "/Rider.blend")
