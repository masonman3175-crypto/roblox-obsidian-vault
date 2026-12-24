# Road and land (`land.py`)

`build(collection)` makes the road, median, land, farm fields, the small road up to the bridge, and the far hills. Shape comes from `layout.ground`.

## How the ground looks are made

- **Separate tiling materials per region**, no baked color per piece: dry grass (base), leaf litter in the woods, gravel in the median, and fields of ploughed soil, winter wheat, stubble and short grass.
- They blend through **ragged see-through patches** (green, dry, soil, leaf litter) and a gravel strip over the asphalt edge. Patches are cut from the same triangles as the land, so they cannot sink in or float.
- **No vertex colors.** Several DevForum threads report Roblox ignoring them under PBR maps (not tested by us), so every shade is a material tint.
- Only the far land (past the detailed 840 m) uses one baked color map, `land_far`.
- Asphalt is `Road/maps` with the game's tint. Eight resurfaced pieces are the same map, a bit lighter or darker, with thin sealed joints. Tire wear and paint are thin strips on top.
- Distance haze inside the materials is **preview only**. It uses the color just above the horizon in `Sky/pano.png`. Roblox Atmosphere does this in the game.

## Numbers

- 517,598 triangles in 841 meshes over the full 1,550 m plus the far hills. Biggest mesh 6,680. That many meshes is a lot for Roblox, merge or stream them there.
- 100 m pieces, one mesh per side, material and piece. The builder stops if any mesh reaches 20,000 or if land comes up through the asphalt.
- Patches sit 1.6 to 11 cm above the land, wear and paint 0.3 to 1 cm above the road.
- The land runs to y = 1400, not 1000, so the road does not end in view. Past that it is hills.

## Textures

All from [Poly Haven](https://polyhaven.com), CC0. 1k jpg downloads go in `raw/land/` (not in the repo) as `<name>_diff.jpg`, `_nor.jpg` (the GL one) and `_rough.jpg`. Then run `land.py -- maps`.

| Map | Source |
| --- | --- |
| dry, stubble | our `Roadside/maps/grass_*` |
| green | [leafy_grass](https://polyhaven.com/a/leafy_grass) |
| soil, plough, wheat | [brown_mud_02](https://polyhaven.com/a/brown_mud_02), rows drawn by code |
| forest | [forest_leaves_03](https://polyhaven.com/a/forest_leaves_03) |
| gravel, edge | [gravel_stones](https://polyhaven.com/a/gravel_stones) |
| wear, paint, far | made by code |

Colors are evened out so the repeat does not show, then set to a chosen average.

## Lighting problem in the shared preview

The sky picture alone lights the road too dark and too blue. With the sky seen by the camera left alone, and the light it casts multiplied by (3.2, 2.8, 2.1), the road reads RGB 86, 89, 92 against the target 85, 88, 91. The land colors were judged in that light. This needs a change in `kit.sky()`, which is not ours to edit.

## Not verified

- Nothing was tried in Roblox: see-through patches, their flicker at a distance, draw count and 60 fps are all open.
- A recent DevForum report says soft see-through edges can show hard bands on solid parts. The fix given there is a tiny bit of part transparency.
- The far meshes are kilometers wide and will need splitting for Roblox size limits.
- The front of each bridge ramp is a steep earth face. The bridge walls must cover it.
