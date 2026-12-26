# Wheat Test 30m

First build after [[Astra Answer Wheat 2]]. **Not in the game yet**, the game is still version 128. The pictures in `previews/` are Blender, not Roblox.

- **Road stripes:** most likely cause found, not yet checked in Studio. The old asphalt scan is tilted a little, so every 2 m repeat gives a dark band (calculated: 21% brightness swing under a low sun, now 5%). New scan: Poly Haven Asphalt 02, stones visible, cracks removed because they repeated. `road.py`
- **Blur:** the road got blurry from 7.5 mph. New steps for this map: 0, 0.035, 0.10, 0.25, 0.50 m. Planned: sharp up to 20 mph, then 50, 100, 170.
- **Edge:** crumbled asphalt, stones, dust, ditch, weeds, straw. `edge.py`, shapes in `common.py`
- **Wheat (second version, 2026-12-26):** Cade: first one was "one big block", went straight from dirt to wheat, roots too dark. The flat wall with the wheat picture is gone. Now every plant for the first 15 m is a model, loose plants first and then thicker, dirt goes on under them, roots lighter. The field surface only starts 3.7 m in, hidden between the plants. About 226,000 triangles for 30 m, both sides: fine for a test, too much for a whole map, so measure first and use simpler pieces far away. `stretch.py`, previews `look.py`
- **Sky:** real sunset photo, not recolored from a day photo. "fire" = Poly Haven The Sky Is On Fire. Second choice "heavy" = Kloppenheim 06 (Pure Sky). Astra wanted a Blender sky; the photo already has the right light and doesn't heat the laptop. `sky.py`
- All sources CC0.

**Cade's picks (2026-12-26):** fire sky. Keep "heavy" (rays through dark clouds) for a later map. Everything a tiny bit yellower (done in sky and sun). Glow on the road has to match the sky. Road a bit less clean (more dust, stains, cracks). Go ahead and build it, thing by thing.

Next: import `stretch.glb`, upload the pictures, build the 30 m around the start spot, ride it, measure, show Cade.
Watch out: the old land, soil strips and wheat pictures must be gone inside the test, or both show. Speed in Roblox is not measured yet.
