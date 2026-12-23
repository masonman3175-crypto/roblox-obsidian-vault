---
type: system
owner: shared
status: building
sources: [https://www.youtube.com/watch?v=fjlrlKsKzKY]
updated: 2026-12-23
---

# START HERE - Motorcycle Prototype

First-person realistic motorcycle on an empty test surface. The goal is ride feel only: no traffic, map, shop or menus until Cade says the ride is good. Related: [[START HERE - Park It Anyway]] (separate game, do not mix).

**Studio place:** jett, placeId `112201911174644`.

## Phases (stop for Cade's OK after each)
1. Rough bike, handling, camera. Done.
2. Tune handling and camera from feedback. **Second pass 2026-12-23, waiting for Cade's ride.**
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
| `Moto.SpeedBlur` | Speed blur, see below |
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

## What Cade wants from the ride (2026-12-23)
- The bike should feel heavy: slow to tip over. "Lighter turning" means it turns more for the same lean, not that it flips faster. Small changes, not extremes.
- A tap of A/D gives a light lean, holding builds to a hard one.
- Shake must come from separate causes that come and go, not one dial.
- No streaks painted on the road.

## How the shake works now
Road height changes move the bike and the head follows. Wind gusts shove and tilt the head together. Short flutter bursts happen inside gusts. Engine buzz on top. Each has its own number in `Config.Effects`.

## Speed blur
Roblox has no directional motion blur. This blurs everything past the bike with DepthOfField, and flat clear Glass sheets in the middle of the view keep the road ahead sharp.
- Seen working at Studio quality 17, 19 and 21. Not at 14 or lower, where the glass shows as faint rings. 15 and 16 not tried.
- Only Glass works. Neon, SmoothPlastic and ForceField did not.
- Scripts can't read the real level on Automatic graphics, so there it starts off and B turns it on.
- EditableImage and EditableMesh are turned off for this experience, so nothing uses them.

## Tested 2026-12-23, Phase 2 second pass (scripted, not by feel)
- Full left to full right: 1.0 to 1.3 s, like Phase 1. Turns 20% harder for the same lean (`TurnHelp`).
- 0.2 s tap at 120 mph moves 0.30 m. 0.5 s moves 1.4 m.
- Far left, full right, let go at the first marker: stays on the road, but coasts across more than two lanes.
- Stops from 100 mph in 81 m. 59 fps on Cade's PC, even at graphics 21. No console errors.
- Shake size is close to the video, up and down a bit less in the big hits.
- High graphics looks darker and hides the clouds. Fix in the lighting phase.
- Not tested: gamepad, phones, other PCs, how the sound actually sounds.
