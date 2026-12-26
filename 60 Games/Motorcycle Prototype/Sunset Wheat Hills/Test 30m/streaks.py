# Run by stretch.py ("streaks"). The wheat from the side, 10 x 1.6 m: maps/wall.png for far away, and maps/streak1-3.png,
# the same smeared .35, 1 and 2.4 m along the road, for speed. Made of the real models, so the colors fit.
top = open(os.path.join(HERE, "look.py")).read()
exec(top[:top.index("# ---- the field from above")])
for o in bpy.data.objects:
    o.hide_render = True
for i in range(-1, 5):
    for k, back_ in ((0, 0), (3, 1.1)):  # two rows, so it's as dense as the field
        c = bpy.data.objects.new("f", bpy.data.objects[f"front_{(i % 4 + k) % 6}"].data)
        c.location = (back_, 1.25 + 2.5 * i, 0)
        sc.collection.objects.link(c)
cam.hide_render = sun.hide_render = False
back.inputs[0].default_value, back.inputs[1].default_value = (1, .95, .88, 1), .9
sun.data.energy, sun.data.color, sun.rotation_euler = 1.6, (1, .93, .82), (math.radians(50), 0, math.radians(-70))
cam.data.type, cam.data.ortho_scale, cam.location, cam.rotation_euler = "ORTHO", 10, (-6, 5, .6), (math.pi / 2, 0, -math.pi / 2)
sc.render.resolution_x, sc.render.resolution_y, sc.cycles.samples, sc.render.film_transparent = 1600, 256, 14, True
sc.render.image_settings.color_mode = "RGBA"
p = os.path.join(OUT, "side_raw.png")
sc.render.filepath = p
bpy.ops.render.render(write_still=True)
im = bpy.data.images.load(p)
im.alpha_mode = "STRAIGHT"
a = np.empty(im.size[0] * im.size[1] * 4, np.float32)
im.pixels.foreach_get(a)
a = a.reshape(256, 1600, 4)  # row 0 = the bottom
print("SIDE average", (a[..., :3][a[..., 3] > .5].mean(0) * 255).round())
rgb, al = lin(a[..., :3]) * a[..., 3:], a[..., 3:]


def keep(name, c, al, wide):
    xs = ((np.arange(wide) + .5) / wide * 1600).astype(int)
    b = np.ones((256, wide, 4), np.float32)
    b[..., :3], b[..., 3] = np.clip(srgb(np.clip(c, 0, 1)), 0, 1)[:, xs], np.clip(al, 0, 1)[:, xs, 0]
    if name != "wall":  # turned, because a Beam runs along the picture's height
        b = np.ascontiguousarray(np.rot90(b))
    o = bpy.data.images.new(name, b.shape[1], b.shape[0], alpha=True)
    o.alpha_mode = "STRAIGHT"
    o.pixels.foreach_set(b.ravel())
    o.filepath_raw, o.file_format = os.path.join(MAPS, name + ".png"), "PNG"
    o.save()


shade = np.array((.10, .068, .030)) * np.linspace(.35, 1.2, 256)[:, None, None]  # between the stems you see more stems, darker
keep("wall", rgb + shade * (1 - al), np.ones_like(al), 1024)
f = np.abs(np.fft.fftfreq(1600, 10 / 1600))[None, :, None]
for i, d in enumerate((.35, 1.0, 2.4), 1):
    k = np.sinc(f * d) * np.exp(-(f * d * .25) ** 2 * 6)
    s_ = lambda q: np.fft.ifft(np.fft.fft(q, axis=1) * k, axis=1).real
    A = np.clip(s_(al), 0, 1)
    # Single heads and stems leave thin lines, longer ones the faster you go. Toward the ground it melts away, so there is no edge.
    q = np.random.default_rng(i).standard_normal((256, 1600))
    fz, fy = np.fft.fftfreq(256, 1.6 / 256)[:, None], np.fft.fftfreq(1600, 10 / 1600)[None]
    q = np.fft.ifft2(np.fft.fft2(q) * np.exp(-((fz * .012) ** 2 + (fy * d) ** 2) * 6)).real
    q = (q / q.std())[..., None]
    z = ((np.arange(256) + .5) / 256 * 1.6 - .2)[:, None, None]
    foot = np.clip((z - .08) / .75, 0, 1) ** 1.3
    keep(f"streak{i}", s_(rgb) / np.maximum(A, .02) * np.clip(1 + .20 * q, .5, 1.6), A * foot * np.clip(.82 + .20 * q, .2, 1), 1024 if i == 1 else 512)
