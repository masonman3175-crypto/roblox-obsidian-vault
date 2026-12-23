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
| asphalt_rough | 99003651060446 | same |
| road_streaks | 130969521327811 | Texture on the ground, made in `TestGround.build` |

- Roblox materials take color, normal, roughness, metalness and emissive maps. There is no depth (displacement) or AO slot, so AO is multiplied into the color.
- The map is baked light. `asphalt` in `TestGround` (156, 149, 139) darkens and warms it to match the video.
- Changed from the scan: big blotches evened out and one white scratch toned down, both would repeat every 2 m.
- To undo: ground material back to Concrete, color 74, 76, 80, no `MaterialVariant`, no streaks.
- "Failed to upload TexturePack 429": wait a minute, then clear one map and set it again.
