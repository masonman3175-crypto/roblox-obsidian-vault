"""Shared helpers for the highway preview: ground materials, meshes, sky, rider camera, render settings."""
import math, os, sys
import bpy, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PROTO = os.path.dirname(HERE)
RAW = os.path.join(HERE, "raw")  # big Poly Haven downloads and the bike, only on Cade's PC
sys.path.insert(0, HERE)


def shader(mat):
    return next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def material(name, color=None, normal=None, rough=None, tint=(1, 1, 1), alpha=False, roughness=0.9):
    """color/normal/rough are image paths. UVs decide the tiling. alpha uses the color image's alpha (cutouts)."""
    old = bpy.data.materials.get(name)
    if old:
        return old
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l, p = m.node_tree.nodes, m.node_tree.links, shader(m)
    p.inputs["Roughness"].default_value = roughness
    p.inputs["Specular IOR Level"].default_value = 0.25

    def image(path, data):
        t = n.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(path, check_existing=True)
        if data:
            t.image.colorspace_settings.name = "Non-Color"
        return t

    if color:
        t = image(color, False)
        v = n.new("ShaderNodeVectorMath")
        v.operation = "MULTIPLY"
        v.inputs[1].default_value = tint
        l.new(t.outputs["Color"], v.inputs[0])
        l.new(v.outputs[0], p.inputs["Base Color"])
        if alpha:
            l.new(t.outputs["Alpha"], p.inputs["Alpha"])
    else:
        p.inputs["Base Color"].default_value = (*tint, 1)
    if normal:
        nm = n.new("ShaderNodeNormalMap")
        l.new(image(normal, True).outputs["Color"], nm.inputs["Color"])
        l.new(nm.outputs["Normal"], p.inputs["Normal"])
    if rough:
        l.new(image(rough, True).outputs["Color"], p.inputs["Roughness"])
    return m


def mesh(name, verts, faces, mat, uvs=None, collection=None, smooth=False):
    """uvs: one (u, v) per vertex. Returns the new object."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in verts], [], [tuple(map(int, f)) for f in faces])
    if uvs is not None:
        layer = me.uv_layers.new()
        index = np.empty(len(me.loops), int)
        me.loops.foreach_get("vertex_index", index)
        layer.data.foreach_set("uv", np.asarray(uvs, np.float32)[index].ravel())
    me.materials.append(mat)
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    ob = bpy.data.objects.new(name, me)
    (collection or bpy.context.scene.collection).objects.link(ob)
    return ob


def copy(ob, location, turn=0.0, scale=1.0, collection=None):
    """Another one of the same mesh (shared data, like instancing in Roblox)."""
    c = bpy.data.objects.new(ob.name, ob.data)
    c.location, c.rotation_euler, c.scale = location, (0, 0, turn), (scale,) * 3 if np.isscalar(scale) else scale
    (collection or bpy.context.scene.collection).objects.link(c)
    return c


def collection(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


def sky():
    """Sky/pano.png is the graded sky the game faces are cut from. Falls back to the raw HDR colored the old way."""
    w = bpy.data.worlds.new("sky")
    bpy.context.scene.world, w.use_nodes = w, True
    n, l = w.node_tree.nodes, w.node_tree.links
    bg = next(x for x in n if x.type == "BACKGROUND")
    pano = os.path.join(PROTO, "Sky", "pano.png")
    coord, turn, env = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping"), n.new("ShaderNodeTexEnvironment")
    graded = os.path.exists(pano)
    env.image = bpy.data.images.load(pano if graded else os.path.join(RAW, "overcast_soil_puresky_2k.hdr"))
    u = 0.5 if graded else 0.36  # the part of the picture that sits straight ahead (+y)
    turn.inputs["Rotation"].default_value[2] = -(u - 0.25) * 2 * math.pi
    l.new(coord.outputs["Generated"], turn.inputs[0])
    l.new(turn.outputs[0], env.inputs[0])
    out = env.outputs[0]
    if not graded:
        v = n.new("ShaderNodeVectorMath")
        v.operation = "MULTIPLY"
        v.inputs[1].default_value = (0.258, 0.3, 0.384)
        l.new(out, v.inputs[0])
        out = v.outputs[0]
    l.new(out, bg.inputs[0])
    # The picture has no real sky brightness in it, so the light it casts is raised until the road matches the video.
    cast, mix, path = n.new("ShaderNodeBackground"), n.new("ShaderNodeMixShader"), n.new("ShaderNodeLightPath")
    v = n.new("ShaderNodeVectorMath")
    v.operation = "MULTIPLY"
    v.inputs[1].default_value = (3.2, 2.8, 2.1)
    l.new(out, v.inputs[0])
    l.new(v.outputs[0], cast.inputs[0])
    l.new(path.outputs["Is Camera Ray"], mix.inputs[0])
    l.new(cast.outputs[0], mix.inputs[1])
    l.new(bg.outputs[0], mix.inputs[2])
    l.new(mix.outputs[0], next(x for x in n if x.type == "OUTPUT_WORLD").inputs[0])


def bike():
    """The real bike, standing under the rider camera. Returns a holder to move along the road. No arms in this file."""
    before = set(bpy.data.objects)
    with bpy.data.libraries.load(os.path.join(RAW, "Superbike.blend")) as (src, dst):
        dst.objects = src.objects
    holder = bpy.data.objects.new("Bike", None)
    bpy.context.scene.collection.objects.link(holder)
    for o in set(bpy.data.objects) - before - {holder}:
        if o.type in ("LIGHT", "CAMERA") or (o.type == "MESH" and max(o.dimensions) > 4):
            bpy.data.objects.remove(o)
            continue
        bpy.context.scene.collection.objects.link(o)
        if not o.parent:
            o.parent = holder
    holder.rotation_euler[2] = math.pi  # the file faces -y
    return holder


def camera(place, turn=0.0, down=19.0, fov=72.0):
    """Default numbers are the game's rider camera (BikeConfig.Camera, sitting up). fov is up-down degrees."""
    cam = bpy.data.objects.get("Rider") or bpy.data.objects.new("Rider", bpy.data.cameras.new("Rider"))
    if not cam.users_collection:
        bpy.context.scene.collection.objects.link(cam)
    cam.data.sensor_fit, cam.data.angle = "VERTICAL", math.radians(fov)
    cam.data.clip_start, cam.data.clip_end = 0.02, 6000
    cam.location, cam.rotation_euler = place, (math.radians(90 - down), 0, math.radians(-turn))
    bpy.context.scene.camera = cam
    return cam


def rider(y, x=1.875):
    return camera((x, y, 1.27))


def render(path, width=1280, height=720, samples=32):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.transparent_max_bounces = samples, True, 32
    pr = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "HIP"):
        try:
            pr.compute_device_type = kind
            pr.get_devices()
        except TypeError:
            continue
        if any(d.type == kind for d in pr.devices):
            for d in pr.devices:
                d.use = d.type == kind
            sc.cycles.device = "GPU"
            break
    sc.view_settings.view_transform, sc.view_settings.look = "Standard", "None"
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = width, height, 100
    sc.render.image_settings.file_format, sc.render.filepath = "PNG", path
    bpy.ops.render.render(write_still=True)
