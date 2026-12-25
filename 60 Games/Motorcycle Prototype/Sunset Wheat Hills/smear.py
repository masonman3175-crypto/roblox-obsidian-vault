"""Grass rushing past, smeared along the road. For the game, painted with numbers only (takes a second).
blender -b --factory-startup -P smear.py -- <out folder>
smear_edge.png: the side of the grass next to the road, dark at the bottom. smear_top.png: looking over the tops.
smear_wisp.png: plumes sticking out. All turned a quarter, because a Beam runs up along its picture."""
import os, sys
import bpy, numpy as np

OUT = sys.argv[-1]
W, H = 1024, 256
rng = np.random.default_rng(8)


def lines(fine, along):
    """Streaks: fine across, very long along the road. Tiles sideways."""
    f = np.fft.rfft2(rng.normal(size=(H, W)))
    ky, kx = np.fft.fftfreq(H)[:, None] * H, np.fft.rfftfreq(W)[None] * W
    f *= np.exp(-(ky / fine) ** 2) * np.exp(-(kx / along) ** 2)
    n = np.fft.irfft2(f, s=(H, W))
    return n / n.std()


up = (np.arange(H)[:, None] + .5) / H
dark, mid, gold, pale = (np.array(c, np.float32) for c in ((.045, .018, .005), (.27, .125, .028), (.62, .36, .10), (.95, .68, .30)))
for name in ("edge", "top", "wisp"):
    n = .55 * lines(46, 3) + .35 * lines(14, 2) + .3 * lines(90, 7)
    if name == "edge":
        k = np.clip(up * 1.25 - .12 + .13 * n, 0, 1)
        c = np.where(k[..., None] < .5, dark + (mid - dark) * (k * 2)[..., None], mid + (gold - mid) * (k * 2 - 1)[..., None])
        solid = np.clip((up - .03 - .05 * (1 + lines(60, 5))) * 14, 0, 1)
    else:
        k = np.clip(.5 + .27 * n, 0, 1)
        c = np.where(k[..., None] < .5, mid * 1.15 + (gold - mid * 1.15) * (k * 2)[..., None], gold + (pale - gold) * (k * 2 - 1)[..., None])
        solid = np.ones_like(k) if name == "top" else np.clip((1 - up) * 1.5 + .28 * lines(40, 4) - .35, 0, 1) * np.clip(up * 6, 0, 1) * .8
    a = np.ones((H, W, 4), np.float32)
    a[..., :3], a[..., 3] = np.clip(c, 0, 1) ** (1 / 2.2), solid
    a = np.ascontiguousarray(np.rot90(a))
    im = bpy.data.images.new(name, H, W, alpha=True)
    im.alpha_mode = "STRAIGHT"
    im.pixels.foreach_set(a.ravel())
    im.filepath_raw, im.file_format = os.path.join(OUT, f"smear_{name}.png"), "PNG"
    im.save()
