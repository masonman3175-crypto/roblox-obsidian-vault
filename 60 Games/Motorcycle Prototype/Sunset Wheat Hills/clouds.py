"""Real 3D clouds. Step 1, makes the cloud shapes:   blender -b --factory-startup -P clouds.py -- shapes <folder>
Step 2, takes a picture of the whole sky:            blender -b --factory-startup -P clouds.py -- sky <folder> <out.exr> <width> <samples>
1 unit = 1 km. The rider looks along +Y, the sun is 17 degrees left and 6.5 up."""
import math, os, sys
import bpy, numpy as np

args = sys.argv[sys.argv.index("--") + 1:]
KINDS = 7
N = (320, 320, 192)


def ease(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def billow(p, cells, seed):
    """Round bumps, like cauliflower. 1 in the middle of a bump, 0 between them."""
    rng = np.random.default_rng(seed)
    pts = rng.random((cells, cells, cells, 3)).astype(np.float32)
    q = p * cells
    i = np.floor(q).astype(np.int32)
    f = (q - i).astype(np.float32)
    best = np.full(p.shape[:-1], 9, np.float32)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                n = (i + (a, b, c)) % cells
                d = pts[n[..., 0], n[..., 1], n[..., 2]] + np.array((a, b, c), np.float32) - f
                best = np.minimum(best, (d * d).sum(-1))
    return 1 - np.sqrt(best)


def shapes(folder):
    import openvdb
    from concurrent.futures import ThreadPoolExecutor
    g = np.stack(np.meshgrid(*[(np.arange(n) + .5) / N[0] for n in N], indexing="ij"), -1).astype(np.float32)
    saved = os.path.join(folder, "bumps.npy")  # slow, so only made once
    if not os.path.exists(saved):
      with ThreadPoolExecutor(6) as pool:
        warp = np.stack(list(pool.map(lambda i: billow(g, 4, 90 + i), range(3))), -1) - .5
        spec = [(.05, 6, 1), (.045, 13, 2), (.03, 28, 3), (.02, 57, 4)]
        np.save(saved, np.stack(list(pool.map(lambda a: billow(g + a[0] * warp, a[1], a[2]), spec))).astype(np.float16))
    n1, n2, n3, n4 = np.load(saved).astype(np.float32)
    n1, n2, n3, n4 = [(n - n.mean()) / n.std() for n in (n1, n2, n3, n4)]
    puff = .034 * n1 + .019 * n2 + .0105 * n3 + .0055 * n4  # how far each size of bump sticks out. 1 = the whole box
    wisp = .5 * n2 + .3 * n3 + .2 * n4

    def make(kind):
        rng = np.random.default_rng(40 + kind)
        flat = kind >= 5  # the last two are long and low
        inside = np.full(N, -9, np.float32)  # how deep inside the cloud
        towers = [(rng.uniform(.34, .66), rng.uniform(.38, .62), rng.uniform(.5, 1)) for _ in range(3)]
        for n in range(30 if flat else 36):
            t = towers[n % 3]
            up = (n // 3) / 11
            wide = (.17 if flat else .12) * (1 - .55 * up)
            x = np.clip(t[0] + rng.normal() * wide, .22, .78)
            y = np.clip(t[1] + rng.normal() * wide * (.5 if flat else 1), .22, .78)
            z = .07 + up * t[2] * (.09 if flat else .34)
            r = rng.uniform(.06, .125) * (1.15 - .5 * up)
            d = r - np.sqrt((g[..., 0] - x) ** 2 + (g[..., 1] - y) ** 2 + ((g[..., 2] - z) * (1.5 if flat else 1.05)) ** 2)
            inside = np.maximum(inside, d)
        roll = lambda a: np.roll(a, (kind * 47, kind * 83), (0, 1))
        high = np.clip(g[..., 2] / .28, 0, 1)
        shape = inside + roll(puff) * (.75 if flat else 1)
        dens = ease(shape / (.012 + .05 * (1 - high)))  # crisp on top, soft and torn lower down
        dens *= .25 + .75 * ease((shape - .006 * roll(wisp)) / .05)
        dens *= ease((g[..., 2] - .05 - .010 * roll(wisp)) / .035)  # flat bottom
        dens *= ease((.5 - np.maximum(abs(g[..., 0] - .5), abs(g[..., 1] - .5))) / .06)
        grid = openvdb.FloatGrid()
        grid.copyFromArray(dens.astype(np.float32), tolerance=.004)
        grid.name = "density"
        grid.transform = openvdb.createLinearTransform(voxelSize=1 / N[0])
        openvdb.write(os.path.join(folder, f"cloud{kind}.vdb"), grids=[grid])
        print("CLOUD", kind, round(float((dens > .1).mean()), 3), flush=True)
    with ThreadPoolExecutor(5) as pool:
        list(pool.map(make, range(KINDS)))


def sky(folder, out, width, samples):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = True
    c = sc.cycles
    c.device, c.samples, c.use_denoising = "GPU", int(samples), True
    c.volume_bounces, c.max_bounces = 10, 12
    c.use_adaptive_sampling = True
    c.sample_clamp_direct = c.sample_clamp_indirect = 4  # no white dots
    sc.render.film_transparent = True
    sc.render.resolution_x, sc.render.resolution_y = int(width), int(width) // 4
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    cam.rotation_euler = (math.pi / 2, 0, 0)
    cam.data.type = "PANO"
    cam.data.panorama_type = "EQUIRECTANGULAR"
    cam.data.latitude_min, cam.data.latitude_max = 0, math.pi / 2
    cam.data.clip_start, cam.data.clip_end = .01, 500
    sc.camera = cam

    world = bpy.data.worlds.new("w")
    sc.world = world
    world.use_nodes = True
    nt = world.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    geo, sep, ramp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(geo.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs[2], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], bg.inputs[0])
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0, (.50, .22, .22, 1)
    e[1].position, e[1].color = .7, (.17, .15, .33, 1)
    bg.inputs[1].default_value = .42

    def light(turn, up, color, power):  # turn: degrees to the right of straight ahead
        o = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
        sc.collection.objects.link(o)
        a, u = math.radians(turn), math.radians(up)
        import mathutils
        way = mathutils.Vector((math.sin(a) * math.cos(u), math.cos(a) * math.cos(u), math.sin(u)))
        o.rotation_euler = way.to_track_quat("Z", "Y").to_euler()
        o.data.color, o.data.energy, o.data.angle = color, power, math.radians(3)
    light(-17, 8, (1, .50, .15), 13)
    light(-118, 14, (1, .30, .33), 3.6)  # the pink on the sides facing you. Not real, but this is what makes them look round
    light(75, 20, (1, .40, .50), 1.0)

    mat = bpy.data.materials.new("cloud")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    vol, end = nt.nodes.new("ShaderNodeVolumePrincipled"), nt.nodes.new("ShaderNodeOutputMaterial")
    vol.inputs["Color"].default_value = (.985, .97, .965, 1)
    vol.inputs["Anisotropy"].default_value = .35
    nt.links.new(vol.outputs[0], end.inputs["Volume"])
    vols = []
    for k in range(KINDS):
        v = bpy.data.volumes.new(f"v{k}")
        v.filepath = os.path.join(folder, f"cloud{k}.vdb")
        m = mat.copy()
        v.materials.append(m)
        vols.append(v)

    def put(kind, turn, far, size, base, spin, thick=1):
        o = bpy.data.objects.new("c", vols[kind])
        sc.collection.objects.link(o)
        a = math.radians(turn)
        s = math.radians(spin)
        o.scale = (size, size, size * .95)
        # middle of the shape is at .5, .5
        mx, my = size * .5 * (math.cos(s) - math.sin(s)), size * .5 * (math.sin(s) + math.cos(s))
        o.location = (math.sin(a) * far - mx, math.cos(a) * far - my, base)
        o.rotation_euler = (0, 0, s)
    # { shape, degrees right of straight ahead, km away, km wide, height of the bottom }. Ahead first, by hand.
    HAND = [
        # big towers left and right of the sun
        (0, 30, 19, 14, 1.2, 20), (1, 58, 17, 13, 1.3, 200), (2, -52, 19, 14, 1.2, 75), (3, -80, 16, 12, 1.2, 310),
        # far and low, one behind the other
        (5, 6, 40, 20, 1.6, 5), (6, -38, 42, 18, 1.4, 170), (4, 14, 34, 11, 1.4, 120), (1, -33, 38, 11, 1.4, 30), (5, 42, 40, 22, 1.6, 40), (6, -66, 38, 20, 1.5, 60), (3, 72, 36, 16, 1.4, 90),
        # up high, broken up
        (1, -30, 19, 8, 8.2, 260), (3, 10, 17, 7.5, 8.8, 100), (6, -50, 14, 9, 7.6, 15), (4, 38, 15, 8, 8.4, 200), (0, -6, 15, 6, 10.4, 300), (2, 62, 13, 7, 7.4, 45), (0, -76, 14, 8, 8.2, 90), (5, 22, 13, 8, 10.6, 130), (3, -18, 24, 6, 9.0, 10),
        (0, 92, 17, 14, 1.2, 140), (2, -106, 17, 14, 1.2, 210),
    ]
    for a in HAND:
        put(*a)
    rng = np.random.default_rng(8)
    for n in range(26):  # the rest of the way around
        put(int(rng.integers(0, KINDS)), 105 + n * 5.8 + rng.uniform(-4, 4), rng.uniform(15, 34), rng.uniform(10, 16), rng.choice((1.3, 1.5, 1.4, 7.6)), rng.uniform(0, 360))
    dens = 26.0  # per km in the thickest part. Higher = harder edges
    for v in vols:
        m = v.materials[0]
        n = next(n for n in m.node_tree.nodes if n.type == "PRINCIPLED_VOLUME")
        n.inputs["Density"].default_value = dens
    sc.render.image_settings.file_format = "OPEN_EXR"
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.image_settings.color_depth = "16"
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)


if args[0] == "shapes":
    shapes(args[1])
else:
    sky(*args[1:])
