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
- `MotionBlur.luau` and `HighwayTest.luau` are copies of the modules in `ReplicatedStorage.Moto`.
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

## Bike and hand blur, second version (2026-12-23)
- `Moto.BikeSmear` replaces the old soft focus blur. Length: `Config.MotionBlur.Bike` (4 = four times a real camera), longest streak `BikeMost` (m). Key 5 turns it off.
- The dash stays sharp so you can read it. Nothing blurs when you're stopped.
- Cost: middle frame still 16.5 ms (60 fps), worst 1% went from about 18.6 to 23 ms. Fewer entries in `SPOTS` makes it cheaper.
