# Wheat Test 30m

First build after [[Astra Answer Wheat 2]]. **Not in the game yet**, the game is still version 128. The pictures in `previews/` are Blender, not Roblox.

- **Road stripes:** most likely cause found, not yet checked in Studio. The old asphalt scan is tilted a little, so every 2 m repeat gives a dark band (calculated: 21% brightness swing under a low sun, now 5%). New scan: Poly Haven Asphalt 02, stones visible, cracks removed because they repeated. `road.py`
- **Blur:** the road got blurry from 7.5 mph. New steps for this map: 0, 0.035, 0.10, 0.25, 0.50 m. Planned: sharp up to 20 mph, then 50, 100, 170.
- **Edge:** crumbled asphalt, stones, dust, ditch, weeds, straw. `edge.py`, shapes in `common.py`
- **Wheat:** real models. 76 plants per m² beside the road, 19 triangles each, in pieces of 2.5 x 1 m that can sway. Simpler plants behind, then tops sticking out of a solid field. `stretch.py`, previews `look.py`
- **Sky:** real sunset photo, not recolored from a day photo. "fire" = Poly Haven The Sky Is On Fire. Second choice "heavy" = Kloppenheim 06 (Pure Sky). Astra wanted a Blender sky; the photo already has the right light and doesn't heat the laptop. `sky.py`
- All sources CC0.

Next: import `stretch.glb`, upload the pictures, build the 30 m around the start spot, ride it, measure, show Cade.
Watch out: the old land, soil strips and wheat pictures must be gone inside the test, or both show. Speed in Roblox is not measured yet.
