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
![[City Kit/screenshots/levels-roof-jump.jpg]]

## How it plays
1. Three spaces glow at a time: blue (street), yellow (car park), pink (rooftops). At least one is always blue. HUD arrows point to them.
2. Hold Space to drift near one. The truck gets pulled in and a see-through truck shows where you will land.
3. Let go, or brake to a stop. The truck snaps in and both neighbour cars launch. Hit the gas for a boost out.
4. PERFECT, CLEAN or SLOPPY. Clean parks build a streak that multiplies points. SLOPPY resets it.
5. The first park starts a 45 s clock. Each park adds time, a bit less every time, up to 60 s left. Jumps and smashes add points.
6. At zero you get a results card and keep driving. The next park starts a new run. Driving into the garage ends the run and takes you to the lobby.

You are not meant to thread the gap by hand. The pull does the last bit.

## Where it is
| Where | What |
| --- | --- |
| `Config.Parking` | Every number: pull strength, forgiveness, points, time |
| `Config.Air` | Gravity and steering in the air |
| `Services.ParkingService` | Opens spaces, judges parks, runs the clock. The client only sends a space ID. |
| `Joyride.ParkJudge` | Grade maths, with `SelfTest` |
| `Controllers.ParkingController` | Glow, ghost truck, pull, snap |
| `Controllers.RunHud` | Score, clock, streak, badge, arrows, results. Art: `UI Kit/` |
| `Workspace.ParkingBays` | 20 spaces. Bay n has neighbour cars 2n-1 and 2n. |
| `VehicleService.Landed` | Fires after a jump: airtime, distance, height |

Anything the truck can drive on above the street needs the `DriveSurface` tag.

## Tested (2026-12-21)
- A scripted driver on the finished map: 5 parks, x4 streak, time ran out, results card, 5,585 points. Three of those spaces took one try, the others took two or three.
- Garage return in the middle of a run: lobby after 2.5 s, run ended.
- Roof jump at 93 speed: landed on the market roof.
- Two real clients: both saw the same jump and wrecks, score only for the driver. Two trucks racing for one space: only one counted, 3 of 3.
- 108 s of driving: 60 fps, slowest frame 54 ms, load 5.1 s.

## Not verified
- How it feels to a person, phones, gamepad, low-end devices.
- The client moves its own truck, so a cheater could fake air time. Points for it are capped.
- A car thrown upward under a car park deck can pass through the deck.
- The server still sometimes takes back a guessed hit (1 of 7).
- Bay 21 was removed. Walls on three sides, so it could not be reached.

## Rollback
`ServerStorage.Backups["BeforeParkingLoop_2026-12-21"]`. The scripts inside are switched off, so turn them back on after restoring.
