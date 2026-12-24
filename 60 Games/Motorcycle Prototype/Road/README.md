---
type: system
owner: shared
status: building
sources: [https://polyhaven.com/a/clean_asphalt]
updated: 2026-12-23
---

# Road texture (installed 2026-12-23)

For [[START HERE - Motorcycle Prototype]]. Source: [Clean Asphalt](https://polyhaven.com/a/clean_asphalt), Poly Haven, CC0. 2 x 2 m. Downloads are not kept in the repo; `build.py` says which it needs.

| Map | Image id | Where |
| --- | --- | --- |
| asphalt_color (AO baked in) | 106050443593830 | `MaterialService.MotoAsphalt` |
| asphalt_normal | 85408212252937 | same |
| dry_rough (asphalt_rough, but duller) | 71302753631643 | same. Before the damp road: asphalt_rough 99003651060446 |
| dry_blur_rough | 116139606581327 | `MotoAsphalt1` to `3`. Before: 114423706617827 |
| wet_color, wet_rough | 129036044412833, 72712641956962 | Texture `ReplicatedStorage.Moto.DampRoad`, copied onto each road part by `HighwayTest` |
| road_streaks | 130969521327811 | Texture on the ground, made in `TestGround.build` |

- Roblox materials take color, normal, roughness, metalness and emissive maps. There is no depth (displacement) or AO slot, so AO is multiplied into the color.
- The map is baked light. `asphalt` in `TestGround` (156, 149, 139) darkens and warms it to match the video.
- Changed from the scan: big blotches evened out and one white scratch toned down, both would repeat every 2 m.
- To undo: ground material back to Concrete, color 74, 76, 80, no `MaterialVariant`, no streaks.
- "Failed to upload TexturePack 429": wait a minute, then clear one map and set it again.

## Damp road (2026-12-23)
- `build_wet.py` makes it: 18.25 m wide (one side of the highway), 108 m long. Wetness, spots, shine and darkness are the numbers under "how wet".
- A running game may not set `RoughnessMapContent` (needs plugin rights), only clone a Texture that has it. That's why `DampRoad` is ready-made in Studio.
- To change it: run the script, upload both pictures, set both ids on `DampRoad`.
