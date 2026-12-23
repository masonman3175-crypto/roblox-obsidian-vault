---
type: vfx
owner: shared
status: building
sources: []
updated: 2026-12-23
---

# Cockpit Materials

New textures for the cockpit, windscreen and dash glass of [[START HERE - Motorcycle Prototype]]. **Files only. Nothing is uploaded or in the game.** Based on [[Astra Answer]].

## What to expect
- Clearest change: windscreen sides darker than the middle, a soft reflection on the dash, darker corners around bolts and clamps, less gray gas cap.
- The tank looks almost the same as before in these renders. Its roughness was already in Astra's range. The curve mostly comes from a sky that is brighter overhead, so the lighting work matters more than these maps.

## Two sets
| | A: no mesh upload | B: cockpit atlas |
| --- | --- | --- |
| Uploads | 3 small maps + dash glass | `CockpitAtlas.glb` (13 pieces) + 6 maps + dash glass |
| Shadows in corners | No | Yes |
| Roughness changes across a whole part | No, repeats every 3 to 5 cm | Yes |
| Windscreen denser at the sides | No | Yes |
| New SurfaceAppearance sets | 3 to 5 | 2 (one shared by 12 pieces, one for the glass) |

Start with the part colors, set A and the dash glass. Then B if the difference is worth the upload.

## Which meshes have usable UVs
- **All bike pieces** have UVs, but they repeat every 3 cm (paint, plastic, rubber, satin, alloy, gunmetal) or 5 cm (chrome, steel, gold, windscreen) and overlap. Fine for repeating maps. **Not usable** for corner shadows or anything placed on one spot.
- **None** of the pieces in `Bike/exports/SuperbikeBody.glb` have tangents (0 of 50 meshes). Roblox's docs say normal maps need them, so the normal maps already in the game may be doing little or nothing. `CockpitAtlas.glb` has them.

## Set B, per MeshPart
Every "Cockpit" row uses the same four files: ColorMap `Cockpit_Shadow`, RoughnessMap `Cockpit_Roughness`, MetalnessMap `Cockpit_Metalness`, NormalMap `Cockpit_Normal`. AlphaMode Overlay, so the part color still works. SurfaceAppearance color white.

| MeshPart | Maps | Part color (RGB) | Roughness | Metal |
| --- | --- | --- | --- | --- |
| `body__paint_1` (tank), `body__paint_2` | Cockpit | 30, 30, 32 (same) | .51 to .65 | 0 |
| `body__satin_1` (gas cap) | Cockpit | **42, 42, 45** (was 54, 54, 58) | .53 to .67 | 0 |
| `body__plastic_1`, `body__plastic_2` (nose, dash housing) | Cockpit | 47, 47, 50 (same) | .67 to .81 | 0 |
| `bars__plastic_1` (switch housings) | Cockpit | 47, 47, 50 (same) | .67 to .81 | 0 |
| `bars__rubber_1` (grips) | Cockpit | 38, 38, 40 (same) | .76 to .88 | 0 |
| `bars__satin_1` (top clamp) | Cockpit | **42, 42, 45** (was 54, 54, 58) | .53 to .67 | 0 |
| `bars__alloy_1` (bar clamps) | Cockpit | 98, 99, 104 (same) | .34 to .46 | 1 |
| `bars__chrome_1` (fork tubes, bolts) | Cockpit | **148, 150, 156** (was 176, 178, 184) | .13 to .21 | 1 |
| `bars__steel_1` | Cockpit | 132, 133, 138 (same) | .28 to .42 | 1 |
| `bars__gold_1` | Cockpit | 176, 128, 54 (same) | .26 to .38 | 1 |
| `body__screen_1` | ColorMap `Windscreen_Color`, RoughnessMap `Windscreen_Roughness`. AlphaMode **Transparency**, part Transparency **0.02** (was 0.70) | In the texture | .10 clear, more on scratches | 0 |

Keep `DoubleSided` on and `CastShadow` off for the windscreen, as now. Shapes, sizes and positions match `layout.json` exactly, so each piece can replace the old one of the same name.

## Set A, per MeshPart
Swap only the maps named here. Leave the others.

| MeshPart | RoughnessMap | Other changes |
| --- | --- | --- |
| `body__paint_1`, `_2`, `_3`, `frontFork__paint_1`, `body__satin_1`, `bars__satin_1` | `A_Paint_Roughness` | Satin pieces: color 42, 42, 45. `bars__satin_1`: MetalnessMap 126538404704088 (black) |
| `bars__alloy_1`, `bars__steel_1`, `bars__gold_1` | `A_Metal_Roughness` | `bars__alloy_1`: MetalnessMap 127459833468010 (white) |
| `bars__chrome_1`, `body__chrome_1` | `A_Chrome_Roughness` | Color 148, 150, 156 |

Plastic, rubber, buttons and levers stay as they are.

## Dash glass (both sets)
`Dash_Glass.png` goes over the live dash as one picture. Size and layout don't change. In `BikeModel:buildDash`, after the labels (they use ZIndex 3):

```lua
local glass = Instance.new("ImageLabel")
glass.BackgroundTransparency = 1
glass.Size = UDim2.fromScale(1, 1)
glass.Image = "rbxassetid://<uploaded Dash_Glass>"
glass.ZIndex = 4
glass.Parent = gui
```

It is a painted reflection, so it does not move with the view. If it is too strong, raise `ImageTransparency`.

## Renders
In `Renders/`: `1 before`, `2 no mesh upload`, `3 cockpit atlas`, for each view.
- `eye`: the rider's eye, 1.27 m up, 0.03 m forward, 19 degrees down, 72 degree view. `close`: same spot, zoomed in. `lean`: head off to the left.
- "Before" uses the part colors read from Studio, with the original Blender maps.
- A few hairline scratches moved in the final windscreen maps after these renders. Everything else is identical.
- No arms, because they are being changed right now.

![[eye 1 before.jpg]]
![[eye 3 cockpit atlas.jpg]]
![[close 1 before.jpg]]
![[close 3 cockpit atlas.jpg]]

## Not verified
- Nothing has been seen in Roblox. Blender lights and tone are different, and Blender lets parts reflect each other. Roblox metal mostly reflects the sky.
- How Roblox shows the windscreen: how strong the sky reflection is on see-through glass, and whether 0.02 matches today's darkness. If it is too dark, raise part Transparency.
- That the importer keeps the tangents and the normal map looks right.
- The two reused metalness IDs are black and white by how the game uses them. The images were not opened.
- Corner shadows are fixed in the texture. Bars and body were done apart, so turning the bars does not drag body shadows around.
- Faces the rider never sees got one plain value each. Up close from outside, those spots have no detail.
- The atlas has no fine plastic grain, because 1024 is too small for it over 12 pieces.
- Load time, memory and frame rate.

## Remake
`blender -b <copy of Superbike.blend> -P make_materials.py -- <this folder>` (about 3 minutes, overwrites the files here). It reads `Bike/export_roblox.py` and `Bike/Dash Screen.png`.
