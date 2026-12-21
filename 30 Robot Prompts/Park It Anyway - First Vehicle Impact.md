# Park It Anyway — Build the first vehicle impact

Claude, take this from inspection through a working, tested Roblox Studio prototype. This is a new game called **Park It Anyway**. Start with the existing Project Joyride driving mechanics. The assignment is one bounded feature, the first collision between the player's existing drift truck and one empty parked sedan.

**The test I care about:** I should want to spend fifteen minutes driving into the same car from different angles, with no points, upgrades or rewards. I should be able to call my shot. A front corner clip should spin it, a fast broadside should send it rolling through the air and a gentle nudge should barely disturb it. I should still be steering my truck as the wreck lands.

## 1. Find the real driving build before changing anything

- Work from the combined Obsidian vault root. Follow CLAUDE.md, the session reading list, Git rules, active Studio contract and ownership boundaries. Use Roblox_Studio MCP for game inspection, edits and testing. The vault contains reference material. Pushing it does not back up Studio scripts.
- Read these files relative to the vault root. If the same-day session log has changed, use the latest version.
  - `Roblox Game Vault/wiki/systems/Park It Anyway.md`
  - `Roblox Game Vault/wiki/systems/Park It Anyway Build Order.md` — steps 0 and 1 only
  - `Roblox Game Vault/wiki/systems/Park It Anyway Driving and Impact Feel.md`
  - `Roblox Game Vault/wiki/systems/Park It Anyway Flying Cars and Dodges.md` — use the single-body guidance now, save crossings for later
  - Under `60 Games/Project Joyride/`, read `Project Joyride - Game Hub.md`, `Joyride Tuning Log.md`, `Joyride Test Results.md` and `Joyride Known Issues.md`.
- Confirm which Studio instance is active and identify its place name and ID if available. The October prototype was recorded as an unsaved local Place2. There may be a later driving version with police and a garage. Neither the old name nor a place ID in another game's notes proves this is the target. Do not modify Hood Warfare, Ultimate Frisbee or an unrelated active place.
- Read `ServerStorage.README_CONTRACT` in the intended place. Scope all searches to confirmed driving folders. Historical starting points are `ReplicatedStorage.Joyride`, `ServerScriptService.Joyride` and `StarterPlayer.StarterPlayerScripts.Joyride`. Verify what actually exists. Look for Config, VehicleMath, ModelFactory, VehicleService, HitDetectionService, Driving, VehicleAnimation, Camera, Effects, ImpactDirector, Audio, the current collision groups and reset path. Names may have changed. Do not run a whole-game tree dump or script grep.
- If the target or editing scope is genuinely ambiguous, report what you found and ask the one question needed to resolve it. If only Blender assets or old notes exist, tell me which saved driving place or source is needed. Do not silently rebuild handling or create a new game in a random place. If a confirmed private prototype lacks a contract, report that and establish the authorized scope before editing. Do not change the contract yourself.
- Inspect first. List the exact objects you propose to add or touch, how to disable the experiment and where the backup lives. Proceed with this small reversible slice within the permitted scope. Wait for my OK on any big change such as replacing the controller, migrating a place, overwriting other work or restructuring shared systems. Do not publish, spend Robux or upload new assets.

## 2. Establish a control run

Preserve the driving feel that already works. Before touching the controller, run the existing truck. Record seat and controls, acceleration, steady speed, a left-right linked drift, lift-off recovery, camera behavior, skid marks, reset and one existing dummy hit if available. Note pre-existing console errors separately. Capture enough measurements to repeat the same run after your change. Keep the original build recoverable.

Older V2 notes mention 115 studs/s top speed, 16° drift roll target, 17–37 studs camera pullback, FOV 67–95, speed lines above 55 studs/s, pooled skid marks and predicted dummy hits. These are comparison points. Keep any later tuning that is already there. The developer remembers a satisfying pause before group impacts. Check what the current system actually does before adding another layer. Custom audio was off in the recorded version. Respect the current mix and settings.

Create an isolated, removable test setup inside the approved driving project. Reuse clear pavement with a straight run-up and room to circle back. Add one stationary, unoccupied, readable sedan, oriented so its side is easy to hit first. Leave enough space to approach the corners and drive through at full speed. Keep existing gameplay, police, garage, dummy systems and scoring intact. Use a local test switch or separate test area so normal play is unaffected when disabled. Reuse a suitable owned car or approved asset. If importing is necessary, inspect in isolation, delete all embedded scripts before use and report them. Avoid heavy detailed models or a dependency on a new asset upload.

## 3. Build the smallest reliable collision system

Prefer extending the current server sweep and local impact rendering where the interfaces fit. Keep the sedan separate from dummy scoring. Use current Luau, focused ModuleScripts, thin startup scripts, existing lifecycle hooks and the contract's naming rules. Keep tunable values in one place. Avoid aligned equals signs, trailing whitespace and legacy wait functions.

- Use a simple parked proxy for queries and a separate visual body. Avoid a solid duplicate that snags the truck or physically launches it a second time. Keep the driving chassis, contact spheres, suspension and traction model unchanged. Decorative pieces must not block the player, camera or future hit tests.
- The server owns the target's availability, accepted hit, direction, severity and reset. Validate the current driver, seat, vehicle generation, plausible recent movement and elapsed time. Ignore discontinuities from reset, teleport or respawn. Never accept a client-supplied hit, impulse, target state or reward. If a new remote is actually needed, validate and rate-limit every field and reuse existing registration patterns.
- Track previous and current vehicle poses. Handle already-overlapping starts and fast passes. A single Blockcast can miss an initial overlap. Account for sideways sweep and the rotating front and rear corners in a drift. Reuse the existing query filters if valid. Check CanQuery and collision-group visibility explicitly. Prove the query finds the sedan and ignores its debris.
- On contact use the relative closing speed into the struck surface, glancing speed along it and offset from the car's center. A fast skim should scrape rather than always produce a full launch. A hit near the end should turn the car in the correct direction. Opposite corners should produce opposite yaw under mirrored approaches. Separate a genuine impact from resting contact or moving away.
- Give each target a stable identity, a reset generation and an accepted hit ID. Claim the parked state once before dispatching. Deduplicate repeated samples, delayed messages and prediction confirmations. No outcome should require per-frame remote updates.
- Keep the structure ready for a second viewer. A compact confirmed launch record should describe target/version, event ID, start time, initial pose, motion and spin, and any deterministic visual variation. Reuse the project's representation if it already covers this. Use a shared server-time reference for playback. A late confirmation should seek or blend to the right phase without replaying the hit. Allow immediate reversible local contact feedback. The server decides the real launch. Do not expand into full multiplayer traffic or a new networking framework.

## 4. Make the sedan feel heavy, loose and fun

Treat “vehicle ragdoll” as the effect we want on screen. Start with one central body and controlled articulation. We want a strong relationship between the angle of the impact and the resulting flight. Avoid dozens of independently networked parts, arbitrary random explosions and the same canned spin on every hit.

| Test | Expected response |
| --- | --- |
| Nudge at walking speed | Rock on the suspension, short tire squeak, settle. No giant launch. |
| Shallow sideswipe | Scrape along the paint, a few sparks and a skid parallel to the road. |
| Front or rear corner clip | The struck end snaps away, the opposite end lags, pronounced yaw and a short tumble. |
| Fast broadside through center | Suspension loads, far wheels lift, body slides outward, rolls and bounces. Little unexplained yaw. |
| High-speed drifting sweep | Use real lateral closing speed. Exaggerate the outward arc and rotation enough to read from the chase camera. Keep the truck moving. |

Build one satisfying body response before damage art. Derive a bounded launch vector and spin from the hit. Use either the existing controlled motion approach or a deterministic arc with a ground-aware landing. Cap airtime, rotation and range. Account for the moving camera so the driver sees the consequence without needing to stop. Keep the car above the road through rotation. Let one corner contact first, give it one smaller rebound, a quick scrape and a final suspension wobble. Avoid clipping through scenery or spinning forever.

Once the motion reads, add one or two lightweight secondary details, for example a loose hood on a limited pivot and a hubcap that pops free on the first landing. A dented bumper variant is optional if the asset supports it. Reuse effects and clean them up. Skip expensive fracture simulation, procedural mesh cutting and permanent wrecks. No occupants or injury effects.

## 5. Choreograph impact without interrupting steering

Use one effects director. Keep camera and input on real time. These are starting experiments, not locked timings.

- **Approach.** Use the existing engine, drift sound and tire trails. If a strong hit is imminent, try a short mix dip or suspension preload. Cancel it cleanly on a near miss. No phantom crash sound or forced stutter before an uncertain hit.
- **Contact.** An immediate low thump and short metallic crack, a visible compression at the contact point and a brief spark burst. Bias light hits toward scrape and tire noise. Use approved existing sounds only. If an ID is unavailable, leave the sound optional, verify silent play and report the missing layer.
- **First 0–50 ms.** Compare no pause with approximately 33 ms and 50 ms of local visual compression on a heavy hit. Implement this as an animation phase, never a frame stall, wait, global time change or loss of input. If the presentation starts late, skip elapsed beats. No second kick when the server confirms.
- **Next 50–220 ms.** One short damped camera impulse for the attacking driver, tire kick and visible release. Preserve the horizon. The camera should continue looking where the truck is going. Avoid stacking shake, roll and FOV kicks. Never shake a bystander's camera.
- **Flight and landing.** Let the tumbling silhouette carry the moment. If trying slow motion, confine it to local cosmetic details and compare it against the normal-speed version. The actual shared path, route, input and reset times stay consistent. Follow the large landing thud with a much smaller second clunk. Avoid an alarm loop that masks driving audio.
- **Accessibility.** Respect reduced-motion and audio settings. Keep essential contact and directional cues visible with shake, streaks, slow effects and sound disabled. Do not reset a player's camera or audio preferences after testing.

Keep a small set of independently switchable tuning parameters for minimum impact, force scale and cap, corner spin, gravity or arc duration, rebound, drag, hit hold, camera strength and reset delay. Use the existing debug display if available. Show only the data needed to explain a bad hit. Keep instrumentation out of normal gameplay.

## 6. Make repeat attempts painless

Use the equivalent of ready → claimed → flying → settling → waiting for clearance → ready. Make the sedan reusable without restarting Play. Shorten the downtime enough that it is ready when I circle back. Restore it only when both the spot and the approaching truck's path are clear. Never spawn it under the truck. Restore the exact parked transform, all body panels, wheels, trails, constraints, visibility and query state. Clear the previous generation's timers and listeners. A player resetting mid-flight must not create a second car or hit. Keep the existing truck reset control.

Provide a Studio-only way to quickly reset the target safely and repeat a known approach. Reuse the project's test facilities if they exist. Keep a manual drive mode that requires no test input injector. Remove temporary scripts, remote hooks and debug clutter after testing.

## 7. Playtest, fix, repeat

Use start_stop_play and get_console_output via Studio MCP. Fix errors introduced by this change and rerun the failing case. Preserve evidence of baseline versus final. Separate visual observations, actual measurements and cases you couldn't run.

| Test | Acceptance |
| --- | --- |
| Baseline and feature disabled | Original acceleration, drift transitions, camera, dummy hits, garage behavior if present and reset still work. Disabling the experiment removes its effects. |
| Slow, medium and fast approaches | Increasing severity is obvious and capped. A fast glancing pass behaves differently from a square hit. |
| Mirrored corners at similar speeds | Opposite yaw. I can intentionally reproduce either direction. |
| Center broadside, full-speed pass and rotating drift | No tunneling, no solid invisible snag, one accepted hit and one visible launch. |
| Near miss, resting overlap, movement away | No invented major hit, repeated audio or scoring. |
| Reset on approach, in flight and over target | No teleport sweep, double launch, ghost car or reappearance beneath a driver. |
| Twenty repeated launch and reset cycles | Still one ready sedan, no buildup in effect instances or event handlers, no accumulating drift in the parked pose. |
| Camera and feedback comparison | Compare heavy contact with and without visual hold. Check sound-off and reduced-motion modes. Confirm the truck responds throughout. |
| Performance | Compare the same solo course before and after. Report observed frame time or profiling evidence if available, especially at first contact and landing. Do not call Studio desktop results phone performance. |

If two-client testing is conveniently available, observe a single hit from both drivers and check for duplicates. If unavailable, explicitly mark it untested. The proper shared-viewer test is the next milestone. Don't claim human steering feel from injected input or screenshots alone.

## 8. Stop at one car and hand it back

No parking scoring, spring bus, second target, domino chain, dodge lane, currency, shop, skill tree, police changes, city build, save system or full multiplayer mode in this pass. The first step succeeds when one repeatable impact is worth doing again.

When finished, report:

1. Actual place and existing driving version used, exact Explorer paths added or modified, and any asset scripts removed.
2. How I can drive it right now, where the target is, how to reset it and three specific approaches I should try.
3. What you reused, what you changed, why you selected the final settings and where to tune them.
4. Test results with counts, useful measurements, console errors, fixes and untested items. Include a short clip or screenshots if the tools support them.
5. How to disable or roll back the slice without losing prior work, whether the place is saved, and what remains in drafts. Do not publish.
6. The single highest-priority concern to address during the next two-viewer milestone.

Update the vault session log and record the test results in the appropriate project notes. Follow the vault's Git sync rules, keep commits scoped to your changes and remind me to commit Studio drafts before Team Test. Do not move to the next milestone without feedback.
