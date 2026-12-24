---
type: vfx
owner: shared
status: building
sources: ["Speed/Astra Motion Blur Answer.md", "https://shawnhargreaves.com/detail_blur/detail_blur.html"]
updated: 2026-12-23
---

# Motion blur

In the game as a test. Part of [[START HERE - Motorcycle Prototype]], answers [[Astra Motion Blur Answer]].

![[Blur off vs on, 200 mph.jpg]]
![[Four strengths, 200 mph.jpg]]
![[Blur by speed.jpg]]
![[Real ride, 252 mph.jpg]]

## How it works

Roblox has no motion blur, no custom shaders and no way to read the screen each frame. So each kind of thing is drawn the way a camera with an open shutter would see it.

| Thing | How | Studio |
| --- | --- | --- |
| Asphalt, grass, concrete wall, standing grass | Swaps to pictures of itself smeared 0.1, 0.35 or 1.2 m along the road | `MaterialService.MotoAsphalt1-3`, `MotoGrass2-3`, image ids in `MotionBlur` |
| Trees and bushes | Swaps to pictures smeared 0.4, 1.0 or 2.2 m, picked per plant by how fast it crosses the view | textured Beams that face the rider |
| Guardrail posts, reflectors | Beam as wide as the real smear, fainter by the same amount | `ROWS` in `MotionBlur` |
| Lane dashes | Longer, soft ends. Wider and fainter when changing lanes | Beams |
| Bike, hands, dash | Streak the way they really moved when your head shakes against them | `Moto.BikeSmear`: 6 see-through copies along the path |
| Sky, far trees | Never touched | |

- `build_maps.py` makes every smeared picture and `Barrier.glb` from our own maps. `Smear levels.png` shows them.
- `MotionBlur.luau`, `HighwayTest.luau` and `Land.luau` are copies of the modules in `ReplicatedStorage.Moto`.
- Screen speed uses the old and new camera, so turning, leaning and head movement count, at any frame rate.
- The stretch repeats every 540 m (18 m dashes and 20 m rails fit evenly). The jump back is not counted as motion.

## Keys

B blur on or off. N strength: subtle 1/240, natural 1/120, cinematic 1/80, aggressive 1/60 (start, Cade's pick). 1 road, 2 lines, 3 posts, 4 plants, 5 bike and hands.

## Go back

`BikeConfig` > `Config.World.HighwayTest = false` brings back the old ground and the old blur (`TestGround`, `SpeedBlur`, both untouched). Ridden on 2026-12-23, works, no errors.

## Measured (Studio, Cade's PC, 60 fps cap)

| | Script ms a frame | Frame, worst 1% |
| --- | --- | --- |
| Blur off, 200 mph | 0.38 | 18.8 |
| Blur on, 200 mph | 0.65 | 18.1 |
| Blur on, 315 mph | 0.73 | 18.7 |

- Smear matched real travel within 1 cm at 60, 134, 200, 268 and 315 mph.
- Two single slow frames (40 and 47 ms) in the whole test, probably a picture loading for the first time (unverified).

Later the same day everything was drawn out to about 900 m (trees used to start at 400 m in plain view) and the bike blur was added. Script time is now 0.8 to 1.0 ms a frame, worst 1% up to 2.1 ms, still 60 fps. That is about 0.6 ms more than with blur off.

## Not done or not checked

- At about 268 mph and 60 fps a rail post moves exactly one gap per frame. They are nearly smeared away there, but look for a frozen pattern.
- Trees smear sideways only, not up and down.
- Riding into the wall or rail just slides along it.
- Not checked: other PCs, phones, 30 or 120 fps, low graphics levels, flicker in motion by eye.
- The left rail's posts are not smeared, they are 32 m away behind the wall.
- Traffic: cars need the same treatment, see Astra's section on future lights.

## Ragged edge and land (2026-12-23, place version 50)
- Ragged road edge: flat pictures from `build_maps.py`, uploaded with Cade's OK. Sharp to most smeared: 125335729432545, 132795992724737, 122490481085129, 77111088799690. Place and width: `EDGE_ROWS` in `MotionBlur`.
- `Land.luau` builds the land from terrain on the player's computer in a few seconds, nothing is stored in the place. It repeats every 540 m. Keep it under about 1 km long: further than that Roblox simplifies terrain and it closed over the road as a hill.
- Terrain can't swap to smeared grass while riding, it flashes white. So it always uses the slightly smeared `MotoGrass2`.
- Every blur picture is kept loaded on tiny hidden blocks and Beams, so the wall and plants don't show blank the first time.

| Frame time, ms (Valorant open too) | Median | Worst 1% | Worst |
| --- | --- | --- | --- |
| Edge only, before the land | 16.6 | 21 to 25 | 23 to 55 |
| Everything, 6 runs | 16.6 to 17.6 | 23 to 56 | 28 to 75 |
| Same without land | 16.4 to 16.6 | 22 to 34 | 23 to 81 |

Version 52, terrain shortened from 864 to 702 m each way, no puddles, new ground and forest (Valorant open):

| Speed | Median | Worst 1% | Worst |
| --- | --- | --- | --- |
| Slow, 5 runs with and without the new edges | 16.5 | 22 to 26 | 25 to 29 |
| 278 to 300 mph, 4 runs | 16.9 to 17.6 | 33 to 41 | 47 to 76 |

So the new edges cost almost nothing at low speed. The hitches come with speed. Not found yet, not fixed.

Still 60 fps most of the time, but with more small hitches. The land seems to be the biggest part. The runs vary a lot, so measure again with Valorant closed.

## Bike and hand blur, second version (2026-12-23)
- `Moto.BikeSmear` replaces the old soft focus blur. Length: `Config.MotionBlur.Bike` (4 = four times a real camera), longest streak `BikeMost` (m). Key 5 turns it off.
- The dash stays sharp so you can read it. Nothing blurs when you're stopped.
- Cost: middle frame still 16.5 ms (60 fps), worst 1% went from about 18.6 to 23 ms. Fewer entries in `SPOTS` makes it cheaper.

## Roadside pass (2026-12-24, place version 98)
- `Terrain.Decoration` off. Mowed strip runs from x 10.5 to 25 m, terrain dives under it with a ragged edge (`Land.height`).
- New pictures: grass `BLADES` and the two most smeared firs. Tints: `TuftTint` in `BikeConfig.MotionBlur`, `Ground` in `BikeConfig` (that script is only in Studio).
- `NOTICED` is 0.02 (was 0.012), so far trees stay real longer.
