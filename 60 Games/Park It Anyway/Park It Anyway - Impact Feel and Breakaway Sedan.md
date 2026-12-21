# Park It Anyway - Impact Feel and Breakaway Sedan

Claude, 2026-12-21. Briefs: `30 Robot Prompts/Park It Anyway - Tools and Breakaway Sedan.md`, plus Cade's playtest feedback (no weight, the truck sometimes "lags then goes straight through", can't hit the car again while it flies, wants a freeze-frame impact). Builds on [[Park It Anyway - Milestone 1 Build]]. **Audio untouched** (Cade is doing sound).

## Tool review (no installs, no config changes)
| Tool | License | Installed / working | Decision |
| --- | --- | --- | --- |
| Ponytail | MIT | Not found in any skill or plugin folder | Defer. Applied the idea by hand: reused the impact renderer, springs and cleanup hooks. |
| Blender MCP | GPL-3.0 | Configured but not working: can't connect to Blender on 9876, and the add-on on disk is an outdated protocol | Defer. Optional fix: `uvx mcp-for-blender install-addon`, then re-enable the add-on in Blender. Not needed, because the sedan was already modular parts. |
| Roblox Blender plugin | MIT | Not installed | Defer. No upload needed. |
| Jolt Physics | MIT | Reference only | Skip. Native C++, no Luau bridge. |
| spr / RbxCameraShaker | MIT | Not installed | Skip. Joyride already has springs and one camera writer. |
| NevermoreEngine | MIT | Not installed | Skip. No framework for one effect. |

## What changed (place "ultimate msyteru" 106330967670341)
- **Weight.** Every hit costs the truck speed: closing speed x 0.42, capped at 45%. Square hits cost the most, corner clips and skims very little. A broadside at 107 drops you to about 62.
- **Hit-stop.** The game-feel references say light hits freeze 2-4 frames, heavy hits 8-12, and both sides must freeze. Here it's 40-130 ms by severity, shared through `record.Hold`. During the freeze:
  - The truck holds at 6% speed (a dead stop stops replication).
  - The car holds its compressed pose, trembles and flashes white.
  - On release, the truck gets one camera push plus a short shake.
  - Real time only, with steering never lost for more than 0.15 s.
- **Banners.** SMASH! / WRECKED! / JUGGLE xN.
- **Real collision after the first hit.** You can re-hit the car while it flies, slides or lies settled, until it fades:
  - The server checks your truck's box against the car's shared flight pose, using relative velocity.
  - Cooldown is 0.22 s, with up to 6 hits per launch.
  - Driving slowly into the wreck pushes it.
- **Camera hint.** On a straight run-up the car was fully hidden behind the tall truck and cone, so the impact happened off screen. Now the camera rises up to 19 studs and leans toward the car from about 1 s before contact (time-to-contact). After your hit it keeps the launch framed for 1.1 s.
- **Breakaway damage** (`SedanDamage`, client only, toggle `Damage.Enabled`). The zone comes from the contact in the car's local frame:

| Zone | What happens |
| --- | --- |
| Front or rear end | Bumper folds about its opposite mount, holds 70-150 ms, then peels off as debris on hard hits. Front hits kick the hood; rear hits leave it calm. |
| Side | Door dents in (crease shows), and the near hubcap pops and rolls. Severe hits unlatch the door, which swings clamped to 72°. |
| Scrape | Mirror folds and the door flexes. Nothing detaches. |
| Tap | Elastic flex only. |
| First hard landing | One secondary beat. |

  Limits: 2 pieces per car, 6 per client, all pooled, applied once per (Version, HitIndex).

## Bugs found and fixed
- **"Lags then goes straight through" (root cause, measured).** The server confirmed hits 0.12-0.17 s after the client predicted them. That gap is the truck's replication delay. The car then flew later than the driver saw, and the truck drove through it. Fixes:
  - The server judges impacts on the truck's validated peak speed over the last 0.3 s.
  - The driver plays the confirmed path shifted by the measured lead. That's the same car time the server uses for re-hits.
  - Result: the car separates at once (9 to 32 studs in 0.3 s), with no false re-hits.
- Re-hits are refused when the truck is inside the car or moving away, and for the first 0.12 s of a flight. This removed a phantom face-flip re-hit.

## Test results (Studio solo, injected input)
| Test | Result |
| --- | --- |
| Front corners, near vs far side | `front left` vs `front right`. Bumper peeled, hood kicked. Severity 0.79 both. |
| Rear corner / rear end | Rear bumper. Hood calm. |
| Broadside at 100 | Left door dent and a hubcap still rolling at 2.5 s. Severity 1.0. |
| Graze 12° at 90 | Scrape: mirror and door flex only. |
| Tap at about 8 | Nudge, severity 0.06, elastic. A second slow push counted as a real re-hit. |
| Chase the wreck | 3 re-hits, 0 rollbacks. |
| Reset during hubcap roll, then restore | Debris gone, panels restored. |
| Damage off | Same server hit (Clip, severity 0.79), no debris. The flight path is unaffected. |
| 20-launch soak | 20/20 launches. Instances flat (visual 98, pool 6, workspace 2868). Memory 0.43 to 0.57 MB. |
| Frame time | Median 16.9 ms, p95 18.1 ms, worst near a hit 19.8 ms (desktop). |

**Not tested:**
- Two clients.
- Reduced motion.
- Human feel. These are numbers and video frames only.

## Roll back
- `Damage.Enabled = false`: no debris.
- `HitStop.Enabled = false`: no freeze, but the speed loss stays.
- `ParkTest.Enabled = false`: everything is gone.
- The camera hint is in `Config.Camera.Hint`.

## Paths
- **Edited:** `Config`, `TargetPhysics`, `SedanFactory`, `ParkTargetService`, `HitDetectionService`, `SedanController`, `CameraController`, `DrivingController`, client `Main`.
- **New:** `Controllers.SedanDamage`.
