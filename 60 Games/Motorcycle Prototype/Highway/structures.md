# structures.py notes

`build(collection)` makes everything man-made beside the 600 m highway. All positions come from `layout.py`. Blender and local files only, nothing is in Roblox.

| piece | size | how many | triangles each |
|---|---|---|---|
| Barrier (step profile) | 19.97 m long, 1.15 tall, 0.60 base | 55 | 44 |
| Barrier around the bridge pier | same height, opens to 2.04 m wide, y 550 to 610 | 3 (2 meshes) | 44 / 212 |
| Guardrail beam + posts (reused `Roadside/maps/Guardrail.glb`) | 20 m, 0.75 tall, beam faces the traffic | 58 per side | 60 + 600 |
| Guardrail end | same piece, sloping down into the ground | 1 at each end, y -150 and 1010 | 60 + 600 |
| Reflector posts | 1.05 m, black band | every 50 m, both outer sides | 12 |
| Small reflectors on the barrier | 0.13 m | every 50 m, not at the bridge | 12 |
| Fence | 4 m post spacing, wire 1.88 tall, 14 to 19 m outside the asphalt, ends y 546 | 175 posts, 7 wire strips | 24 / 50 |
| Overpass | 52 m between abutment lines, 5.2 clear, 1.3 deep, 11 wide | 1 | about 10,000 in total, railing is most of it |
| Sign | 3.2 x 2.1 m at (15, 470), "Zentrum / Industrie 1200 m" | 1 | 190 |
| Wind turbines | 100 m hub, 55 m blades at (375, 850), and 90% size at (640, 1420) | 2 | 318 |
| Pylons + wires | 44 m, five in a line crossing the road at about y 1200 | 5 | 1,296 + 504 per span |

Total 104,374 triangles, 622 objects, 39 meshes. Biggest mesh 1,296. `build` stops with an error if a mesh passes 20,000 or if earth shows through the bridge walls.

## Good to know

- The visible abutment wall stands 2.2 m in front of `BRIDGE_X`, because `ground()` drops over the last 2 m before that line. Real opening between walls is 47.6 m.
- Deck road surface is at z 6.52, so the small road on the ramps should meet 6.5 at x -35.75 and 16.25. Drivable width between the edge beams is 8.2 m.
- Materials come from `land.look`, so everything fades with the same preview haze as the land. `land.py` must be there. Roblox Atmosphere replaces that haze.
- No drains or cabinets: skipped, not worth it from the rider's view.

## Textures (`maps/struct_*.png`, 1k or smaller)

- Barrier and plain concrete: Poly Haven `concrete_floor_02`, CC0. Bridge walls: Poly Haven `concrete_wall_008`, CC0. Stains, dirt and joints added by `make_maps()`.
- Steel, reflector post, fence wire and sign: made by script. Sign words are generic, no real place.
- To remake: put `<asset>_diff_2k.jpg`, `_nor_gl_2k.jpg`, `_rough_2k.jpg` for both assets in `raw/` (from `https://api.polyhaven.com/files/<asset>`), then `blender -b --factory-startup -P structures.py`.

## Not verified

- Barrier stains repeat every 10 m. Seen from the bike it is mild, one or two more barrier pictures would fix it.
- Nothing tested in Roblox: import, frame rate, or how the thin fence wire, railing bars and power lines flicker at speed.
- Road curves and hills are not handled, everything assumes the straight flat road.
- Fence posts may touch bushes from `woods.py` near y 30 and y 520.
