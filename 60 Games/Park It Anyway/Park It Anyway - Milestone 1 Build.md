# Park It Anyway - Milestone 1 Build (one sedan)

Claude, 2026-12-20. Brief: `30 Robot Prompts/Park It Anyway - First Vehicle Impact.md`. Plan: [[Park It Anyway Build Order]] step 0 and 1, [[Park It Anyway Driving and Impact Feel]], [[Park It Anyway Flying Cars and Dodges]].

## Place
- Studio place **"ultimate msyteru"**, placeId `106330967670341`. This was Mason's "Soft Serve: Rush Hour" (Joyride V2 plus garage, upgrades, cops and timed shifts).
- **No `ServerStorage.README_CONTRACT`** in this place. Scope came from Cade's go-ahead.
- **Backup:** `ServerStorage.Backups.RushHour_Before_ParkItAnyway_2026-12-20` holds the full copy of all three Joyride folders, with a README explaining how to restore.
- **Not saved and not published.** Save or commit drafts in Studio.

## What changed
**Removed** at Cade's request (still in the backup): `MapService` (the city), `ShiftService`, `PursuitService` (cops), `ProfileService` (DataStore coins and upgrades), `AcceptanceTests`, `RunRules`, `MapLayout`, `RunController`, `MinimapController`. Config lost its Run, Heat, Pursuit, Jingle, Upgrades, Map and Save sections, and the remotes `RunEnded`, `RunEvent`, `RequestRetry`, `BuyUpgrade` and `UseJingle` are gone.

**Rewired to work without his loop:**
- VehicleService: reset is upright in place, with a hook that keeps resets off the sedan's spot. The spawn moved to z=40, facing the sedan.
- DummyService: back to clusters on the open baseplate, with exclusion zones. The jingle lure is gone.
- ScoreService: plain Joyride dummy scoring.
- HUDController: back to the Joyride V2 HUD, plus a Park It line in the F3 debug overlay.
- Client and server `Main` scripts.

**Added:**
- `ReplicatedStorage.Joyride.TargetPhysics`: impact solve, plus a deterministic flight with a fixed 1/120 s step and 12 ground contacts (8 body corners and 4 tyres). The server and every client run the same flight from one record.
- `ReplicatedStorage.Joyride.SedanFactory`: the cosmetic sedan. The hood has a hinge, each wheel has a suspension motor, and the front-left hubcap can pop off.
- `ServerScriptService.Joyride.Services.ParkTargetService`: the server authority. Target states run Ready, Claimed, Flying, Settling, WaitingClear, then back to Ready.
- `HitDetectionService`: the existing swept box also queries the sedan's proxy. It now samples by rotation too, so swinging drift corners count.
- `StarterPlayerScripts.Joyride.Controllers.SedanController`: client effects director. Handles prediction, playback, compression hold, sparks, dust, hood, wheels, hubcap, fade and drop-in.
- `CameraController.Impulse`: one damped push that moves the eye and the look-at point together, so there's no roll and no FOV kick.
- Config: a new `Config.ParkTest` section. Remote: `ParkTestDebug`, which only works in Studio and is rate-limited.

**Asset scripts removed:** none. No assets were imported; the sedan is built from parts in code.

## How it works
- **Server proxy:** the only server object is an invisible query box. CanCollide is off and it's in collision group `TargetProxy`, which only the `HitQuery` group can see. That means no snag and no second physical launch.
- **One hit, once:** on overlap, the server checks the target is Ready, the driver is seated, the vehicle generation matches (ResetCount) and the movement was plausible. It then claims the target and writes one JSON launch record to the `Launch` attribute. Late joiners read the same attribute, with nothing replicated per frame.
- **The solve:** it picks the struck face, splits the truck's speed into closing and glancing parts, and applies one impulse at the contact point. A low point makes the far wheels lift, an off-center point makes it yaw, and mirrored corners give mirrored spin.
- **Tuned for the chase camera:**
  - Square hits deflect up to 22° out of the truck's line.
  - Corner clips get a sideways swat, so the spinning car never sweeps back through the truck.
  - Lift only starts above 25 studs/s closing, so nudges stay on the ground.
- **Client side:** the client predicts on the overlap frame, then blends onto the server path when it's confirmed, and never replays a hit. If there's no confirmation within 0.6s, it eases back to parked.

## Drive it
- Hit Play. You spawn facing the red sedan about 210 studs ahead, side-on.
- **F7** cycles through 6 test approaches: broadside, left corner, right corner, nose-on, 12° graze, near-miss lane. **F6** resets the sedan if the spot is clear. **R** resets the truck. **F3** shows debug, including the last hit's class, closing and glancing speeds, and severity.
- The sedan comes back by itself about 1.6s after it settles, once nobody is on or heading at its spot.
- **Turn it off:** set `Config.ParkTest.Enabled = false`. All tuning lives in `Config.ParkTest` (Impact, Flight, Feel, Reset).

## Test results (Studio solo, injected input)
| Test | Result |
| --- | --- |
| Baseline before vs after | Accel from standstill 0-30/60/90 = 0.35/0.78/1.48 s, identical before and after. Drift slip 48°, roll -17° to +19°, cam 17 to 37, FOV 67 to 95, skids, reset and dummy hits all match. |
| Feature disabled | No target, folder or visual, and no errors. The truck drives through the spot. |
| Severity ladder (square broadside) | 9 studs/s gives Nudge (sev 0.07, slides 14 studs/s). 25 gives sev 0.24. 56 gives Broadside sev 0.57. 108 gives Heavy sev 1.0, rolls with about a 7.6-stud apex. |
| Mirrored corners at 70 | Clip, spin +8.7 / -8.7 rad/s. Swatted 28 studs out of the lane to opposite sides. |
| Graze 12° at 90 | Scrape: closing 19, glancing 88, small shove. |
| Nose-on ram at 80 | Ram: pitches end over end. |
| Near-miss lane | No hit. |
| Drift into it at 75 | One launch. The truck keeps 67. |
| Resting contact | Creeping in under 4 studs/s, sitting overlapped and backing out gave 68 rejections and 0 launches. Driving back in gave exactly 1. |
| Reset on approach, in flight, on the spot | No extra launch. Sitting on the spot held the target in WaitingClear for 8+ s. R on the spot moved the truck out to 24 studs. It restored once the spot was clear. |
| Repeat cycles | 30 cycles. 29 had exactly one launch and zero pose drift. One anomaly (a missed launch and a mid-animation pose read) in the first cycle of the first soak. Not reproduced in 10 more clean cycles. |
| Leaks | Visual 75, fx 257, skid pool 120, workspace 2845 instances, flat over 20 cycles. Lua memory flat at about 0.6 MB. |
| Performance (Studio desktop, not phone) | Baseline median 17.0 ms, p95 18.0 ms. After the change, median 16.9 ms, p95 18.2 ms, worst within 0.5 s of contact 20.3 ms. The flight sim costs under 1 ms per hit. |

## Not tested or open
- Two clients. Not available through the MCP.
- Reduced motion. The code path exists, but the setting can't be toggled from a script.
- **Hit hold at 0 vs 33 vs 50 ms.** Implemented (`Feel.HitHold`, default 0.033) and recorded on video at 0, but at 8 fps sampling the difference can't be judged. Cade needs to compare by feel.
- **Audio.** Custom audio was already off. The impact layers aren't wired to sounds, and no IDs were added.
- On a dead-straight run-up the sedan hides behind the truck.
- At walking speed after the first hit, the truck can drive through the sliding wreck, since it's visual only.
- EditableMesh is off in this place's Security settings, so the Blender truck falls back to the parts truck. That predates this change.

## Biggest concern for milestone 2 (two viewers)
The launch record's `StartTime` and the attribute timing. A remote viewer starts the flight on their own clock offset, and the attacker's predicted flight is blended onto the confirmed one. Two clients need to be checked for whether the sedan lands in the same place, and whether a late confirmation causes a visible snap.
