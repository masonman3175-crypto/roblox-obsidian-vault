---
type: system
owner: shared
status: building
sources: []
updated: 2026-12-21
---

# Park It Anyway - Parking Loop

The main game. Part of [[START HERE - Park It Anyway]]. Map: [[Park It Anyway - City Look]]. Wrecks: [[Park It Anyway - Interactive Street]].

![[City Kit/screenshots/loop-clean-park.jpg]]
![[City Kit/screenshots/run-results.jpg]]
![[City Kit/screenshots/night-drift.jpg]]

## How it plays
1. Three spaces glow at a time: blue (street), yellow (mall, car park, park, pier), pink (rooftops). At least one is always blue. HUD pins point to them. If one is up on a level, the pin says "Ramp" and points at the foot of the ramp.
2. Hold Space to drift. Sparks go blue, orange, pink the longer you slide. Let go away from a space and the charge becomes a speed boost.
3. Drift near a glowing space and the truck is pulled in. A see-through truck shows where you will land.
4. Let go, or brake to a stop. The truck keeps its speed and slides home in about half a second. No snap.
5. Then the blast: a hop, a ring and everything nearby flies. A charged drift makes the ring up to three times wider.
6. PERFECT, CLEAN or SLOPPY. The pink ticket is your points multiplier, x2 to x5. SLOPPY resets it.
7. The first park starts a 32 s clock. Each park adds 11, 8 or 5 s (more for yellow and pink), a bit less every time, up to 45 s left.
8. At zero you get a results card and keep driving. Driving into the garage ends the run.

**Coins:** 25, 15 or 8 a park, more for yellow, pink and charged parks, plus a bit for the run score. They buy three smoke flavours: Mint 300, Sherbet 900, Grape 2,500. Coins are never sold for Robux. Smashing things now gives few points and no coins.

## Where it is
| Where | What |
| --- | --- |
| `Config.Parking` | Every number: pull strength, forgiveness, points, time |
| `Config.Air` | Gravity and steering in the air |
| `Services.ParkingService` | Opens spaces, judges parks, runs the clock. The client only sends a space ID. |
| `Joyride.ParkJudge` | Grade maths, with `SelfTest` |
| `Controllers.ParkingController` | Glow, ghost truck, drift charge, pull, slide home, blast |
| `Config.DriftCharge`, `Config.Launch` | Spark levels and boost, launch ramp pull |
| `Services.WalletService` | Coins. Player attribute `Coins`, saved on live servers only |
| `Controllers.RunHud` | Score, clock, streak, badge, arrows, results. Art: `UI Kit/` |
| `Workspace.ParkingBays` | 30 spaces. Bay n has neighbour cars 2n-1 and 2n. `Via` is the foot of the ramp for raised ones. |
| `VehicleService.Landed` | Fires after a jump: airtime, distance, height |

Anything the truck can drive on above the street needs the `DriveSurface` tag.

Launch ramps are drive surfaces with `BoostTop` (speed) and `BoostKick` (upward throw at the lip).

## Tested (2026-12-21, scripted driver)
- All five launch ramps from a normal run-up: mall to park, park to market roof to plaza, car park to market roof, arcade to plaza, pier.
- Parks: the truck eased from 9 studs out to dead centre in about 0.5 s with no jump in position.
- 18 parked cars rammed at 14, 45 and 95 speed: none driven through. Deepest overlap was 5 studs for a moment at 95.
- Coins: too poor, junk request, buy and double buy all behave.
- Two real clients agreed on cars, jumps, the park and the coins.
- Garage return still takes 2 s. New map: 60 fps, 1% of frames slower than 18.8 ms, slowest 45 ms, load 4.7 s.

## Not verified
- How it feels to a person, phones, gamepad, low-end devices. The map draws about three times as many triangles as before.
- Coin saving on a live server. Studio never touches the real store.
- The client moves its own truck, so a cheater could fake air time. Points for it are capped.
- The server still sometimes takes back a guessed hit.

## Rollback
This pass: `ServerStorage.Backups["BeforeFeelPass_2026-12-21"]`. Before the parking game: `ServerStorage.Backups["BeforeParkingLoop_2026-12-21"]`. The scripts inside are switched off, so turn them back on after restoring.

## Role change (2026-12-22)
Cade is cooling on parking as the main gimmick. Smashing now starts the run and earns most of the score. Parking stays as the way to get more time and coins. Run is 26 s (was 32), most it can hold is 32 s.
