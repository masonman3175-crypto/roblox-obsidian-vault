# Woods

All plants for the 600 m highway preview. `woods.build(collection)` places them in about 1 to 2 s with a fixed seed. Local Blender only, nothing uploaded.

## Pictures (1k or smaller, made by `build_plants.py`)

| File | What is on it |
|---|---|
| `maps/wood_firs.png` 1024x1024 | three real firs (18.8, 13.9, 14.4 m) from two sides, two crowns from above, two young firs (the top 5.6 m of a fir), bark |
| `maps/wood_bares.png` 1024x1024 | three leafless trees (17.5, 16, 18 m), one sapling 7 m, three limbs 4.6 m, a crown from above, two shrubs 2.5 m, one young beech with dead leaves 3.9 m, bark |
| `maps/wood_brush.png` 1024x512 | two brambles 1.2 m, two grass tufts 0.7 to 0.8 m, two tall weeds 1.5 m |
| `maps/wood_far.png` 1024x1024 | four far wood groups, 96 x 24 m, with thin low ends |

Positions on the sheets are in `woods.CELLS`. Rebuild from this folder, one sheet at a time (1 to 3 min each, `far` 15 s and always last, it is pasted from the others):
`blender -b raw/fir_tree_01/fir_tree_01.blend -P build_plants.py -- firs` (then `bares`, `brush`, `far`)

## Sources

- Firs and bark: Poly Haven `fir_tree_01`, CC0. Light: Poly Haven `overcast_soil_puresky`, CC0.
- Everything else is grown by our own script. `tree_small_02` is not used, it has summer leaves.

## How it is built

- Near leafless trees: real 3D trunk and limbs, twig cards along every limb. Near firs: 3D trunk, crossed cards, drooping whorls.
- From 34 m inside the wood edge: pieces of 5 trees. Far away: single strips, each with its own distance, direction and height.
- Every card is cut tight around its plant to save see-through area.
- One mesh uses one picture, so each fits one Roblox MeshPart.

## Count (Y -150 to 1650)

4,233 objects, 28 meshes, 196,312 triangles, 45,594 cards. Biggest mesh 306 triangles.
Grass, weeds and brambles are 2,230 of the objects. Cut those first if the game is slow.

## Needs

`land.py` (haze and far hill height) and `structures.py` (fence line, woody plants stay 1 m off it).

## Not verified

- Frame rate in Roblox. The see-through cards are the risk, not the triangles. Stream or recycle sections, no shadows on grass.
- Lighting on the back of cards. The Blender material corrects it, Roblox may light it differently.
- Per-plant brightness is the Blender object color. In Roblox use a few fixed tints.
- Brightness (`woods.BRIGHT`) was set under the sky of 2026-12-23. Check again after the regrade.
