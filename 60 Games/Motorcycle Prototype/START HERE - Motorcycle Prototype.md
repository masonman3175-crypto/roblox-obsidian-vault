---
type: system
owner: shared
status: building
sources: [https://www.youtube.com/watch?v=fjlrlKsKzKY]
updated: 2026-12-23
---

# START HERE - Motorcycle Prototype

First-person realistic motorcycle on an empty test surface. The goal is ride feel only: no traffic, map, shop or menus until Cade says the ride is good. Related: [[START HERE - Park It Anyway]] (separate game, do not mix).

**Studio place:** was still an unsaved "Place1" on 2026-12-23. Add the placeId here once Cade saves it.

## Phases (stop for Cade's OK after each)
1. Rough bike, handling, camera. Done.
2. Tune handling and camera from feedback. **First pass 2026-12-23, waiting for Cade's ride.**
3. Detailed cockpit, gloves, arms (Blender).
4. Layered engine audio, asphalt, lighting.
5. Polish, edge-blur tests, performance.

## Code (in Studio)
| Where | What |
| --- | --- |
| `ReplicatedStorage.Moto.BikeConfig` | Every tuning number, with notes |
| `Moto.BikeSim` | Physics in meters. No Roblox physics used |
| `Moto.RiderCamera` | Head on springs, separate from the bike |
| `Moto.BikeModel` | Rough bike, arms, dash |
| `Moto.TestGround` | Endless ground: repeats every 560 m and moves the bike back one repeat |
| `Moto.SpeedBlur` | Fake motion blur: road smear, stretched posts, dark edges |
| `Moto.BikeAudio`, `Moto.Telemetry` | Placeholder sound, F3 numbers |
| `ReplicatedStorage.Inputs.RideContext` | Key and gamepad bindings |
| `StarterPlayerScripts.RideBike` | Runs it all each frame |
| `ServerStorage.OriginalTemplateParts` | The default baseplate, spawn and effects |

All of it runs on the player's computer. Multiplayer would need server checks.

## Placeholder sounds (replace in Phase 4)
| Use | Asset | Creator | License |
| --- | --- | --- | --- |
| Engine | 6667206753 "Engine Sound Loop 2" (a car) | Czlopek, credits Kristian Grundstrom | Free on Creator Store, origin not verified |
| Wind rush | 9120610020 "Water Wake Constant 1" | Pro Sound Effects | Free on Creator Store |
| Wind roar | 9118747824 "Rumble Constant Roar" | Pro Sound Effects | Free on Creator Store |

## What the Limitless video does (every frame measured)
- The bike jumps around on screen, typically 6 px and often 20 px on a 480 px tall picture. The horizon barely moves. So shake the head's position, not the view angle.
- Most of the shake is slow bounces, about 2 to 4 per second, with a smaller buzz on top.
- In a turn the bike tips under the rider, who ducks lower and closer to the dash.

## Riding help (not pure physics)
Let go of A/D and the rider steers the bike straight along the road again. Only within 28 degrees of the road, so U-turns are untouched. `Handling.Straighten = 0` turns it off.

## Tested 2026-12-23, Phase 2 (scripted, not by feel)
- 0-60 2.9 s, 0-100 5.1 s, 0-150 9.8 s, top 195 mph. Full throttle reaches 6th at 181 mph after 16.7 s.
- Full left to full right 0.62 s (was 1.1 s). U-turn at 15 mph: 3.2 s, 12.7 m wide.
- Hold A/D 0.2 s at 120 mph moves 0.35 m, 0.5 s moves 2.2 m. Same at 20 to 240 fps.
- Far left, full right, let go at the first lane marker: still coasts about 1.5 lanes further, but stays on the road.
- Stops from 100 mph in 84 m.
- Shake size is close to the video. 59 fps on Cade's PC, no console errors.
- Not tested: gamepad, phones, other PCs, how the sound actually sounds.
