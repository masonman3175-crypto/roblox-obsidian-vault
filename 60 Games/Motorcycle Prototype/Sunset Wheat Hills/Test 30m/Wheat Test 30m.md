# Wheat Test 30m

First build after [[Astra Answer Wheat 2]]. **In the game since version 133 (2026-12-26), saved, not published.** To ride it: press Play in Studio, Map, pick **Wheat Test**, Ride. It only shows up in Studio. The real Wheat Hills is unchanged. To undo: version 128. Game photos: `Photos/Wheat Test in the game/`. The pictures in `previews/` are Blender.

- **Road stripes:** most likely cause found, not yet checked in Studio. The old asphalt scan is tilted a little, so every 2 m repeat gives a dark band (calculated: 21% brightness swing under a low sun, now 5%). New scan: Poly Haven Asphalt 02, stones visible, cracks removed because they repeated. `road.py`
- **Blur:** the road got blurry from 7.5 mph. New steps for this map: 0, 0.035, 0.10, 0.25, 0.50 m. Planned: sharp up to 20 mph, then 50, 100, 170.
- **Edge:** crumbled asphalt, stones, dust, ditch, weeds, straw. `edge.py`, shapes in `common.py`
- **Wheat (second version, 2026-12-26):** Cade: first one was "one big block", went straight from dirt to wheat, roots too dark. The flat wall with the wheat picture is gone. Now every plant for the first 15 m is a model, loose plants first and then thicker, dirt goes on under them, roots lighter. The field surface only starts 3.7 m in, hidden between the plants. About 226,000 triangles for 30 m, both sides: fine for a test, too much for a whole map, so measure first and use simpler pieces far away. `stretch.py`, previews `look.py`
- **Sky:** real sunset photo, not recolored from a day photo. "fire" = Poly Haven The Sky Is On Fire. Second choice "heavy" = Kloppenheim 06 (Pure Sky). Astra wanted a Blender sky; the photo already has the right light and doesn't heat the laptop. `sky.py`
- All sources CC0.

**Cade's picks (2026-12-26):** fire sky. Keep "heavy" (rays through dark clouds) for a later map. Everything a tiny bit yellower (done in sky and sun). Glow on the road has to match the sky. Road a bit less clean (more dust, stains, cracks). Go ahead and build it, thing by thing.

## In Roblox (2026-12-26)
- **Code:** `Moto.WheatTest` (copy: `WheatTest.luau`), meshes in `Moto.StretchMeshes`, light in `LightLooks.WheatTest`, road in MaterialService `WheatRoad0` to `WheatRoad4`. All asset ids are in those. Models: stretch 105092081766403, hills 136535425336066.
- **Near and far:** 90 m with every plant, then 270 m of simple wheat (about 11 times fewer triangles).
- **At speed:** the ground beside the road swaps to a smeared picture, streaks of the same wheat slide over the plants. The plants stay visible. `streaks.py`
- **Learned:** a Beam runs along the picture's height, so streak pictures have to be turned 90 degrees. Roblox shrinks pictures over 1024, so the edge is 4 pieces of 7.5 m. Photo skies need `StarCount = 0`.
- **Measured on Cade's M5 MacBook Air, in Studio:** 60 fps standing and at 107 and 172 mph (middle 16.7 ms, worst 19.1 ms, graphics chip 11 to 15 ms). Not tested on a phone or a weak PC.
- **Triangles:** about 1.9 million while riding, and 1.1 million of those are the bike's own speed blur (`BikeSmear`), which every map has. Worth slimming down before phones.
- Still the old hills, trees and traffic. The 30 m repeat.

Next: Cade rides it. Only after his OK the whole map changes.

## Second pass after Cade's ride (2026-12-26, version 139, saved, not published)
To undo: version 133. Photos: `Photos/Wheat Test second pass/`. Astra package: [[Astra Prompt Wheat 3]].
- **Traffic:** both lanes go the same way, on both wheat maps. 13 cars (`Config.Wheat.Cars`).
- **Dirt:** three layers (sharp, a bit smeared, very smeared) that fade into each other. All pictures load up front, or the dirt flashes white the first time.
- **Wheat:** 13 colors in patches, different heights, leans, heads, snapped stalks. Every piece is shuffled and tinted (`Patchy`, `Uneven`). A little darker at the ground.
- **Land:** 5 kinds instead of 3, more trees. Road duller, with polished spots.
- **Fence:** posts turn into dark streaks (`PostLeast`). Ones right beside you thin out, or they look like a dark slab.
- **Flares:** `flares.py`. Rays, streak, ring, ghosts.
- **Sides:** hitting the fence only slows you (`Crash.SoftSlow`, `Crash.SoftDrag`). Cars still kill. Outskirts unchanged.
- **Camera:** shake turns the view only 30% (`Effects.ShakeTurn`), on every map, so the sky is steadier.
- **Measured:** 60 fps up to 183 mph on Cade's laptop (middle 16.7 ms, worst 1% 17.6), before the last fence fix. No script errors. Not tested on a phone or weak PC.
- **Models:** stretch 123916016976720, hills 114907892002842.
