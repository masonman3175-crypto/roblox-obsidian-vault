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
1. Rough bike, handling, camera. **Built 2026-12-23, waiting for Cade's ride.**
2. Tune handling and camera from feedback.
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
| `Moto.BikeAudio`, `Moto.Telemetry` | Placeholder sound, F3 numbers |
| `ReplicatedStorage.Inputs.RideContext` | Key and gamepad bindings |
| `StarterPlayerScripts.RideBike` | Runs it all each frame |
| `ServerStorage.OriginalTemplateParts` | The default baseplate, spawn and effects |

All of it runs on the player's computer. Multiplayer would need server checks.

## Placeholder sounds (replace in Phase 4)
| Use | Asset | Creator | License |
| --- | --- | --- | --- |
| Engine | 6667206753 "Engine Sound Loop 2" (a car) | Czlopek, credits Kristian Grundstrom | Free on Creator Store, origin not verified |
| Wind | 88113568272089 "Wind Rush Loop" | f1rstn1ghtkn1ght | Free on Creator Store, origin not verified |

## Tested 2026-12-23 (scripted, not by feel)
- 0-60 in 2.8 s, 0-100 in 4.8 s, top speed 190 mph tucked. Same at 20 to 240 fps.
- 100 mph full left to full right: 1.1 s.
- Ran at 60 fps on Cade's PC, no console errors.
- Not tested: gamepad, phones, other PCs, how the sound actually sounds.
