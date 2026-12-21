---
type: system
owner: flow
status: planned
sources:
  - https://create.roblox.com/docs/studio/testing-modes
  - https://create.roblox.com/docs/studio/network-simulator
  - https://create.roblox.com/docs/performance-optimization/microprofiler
  - https://create.roblox.com/docs/performance-optimization/improve
updated: 2026-12-20
---

# Park It Anyway Build Order

**First milestone: one satisfying hit. Second: one park that feels better than a hit. Third: a friend sees the launch, reads it and intentionally slips underneath or around it.** Each needs to work with the score counter hidden.

Decision record for [[Park It Anyway]]. Design and test plan only. New timings, caps, layouts and effort estimates are proposed (unverified). Nothing here authorizes a Studio edit. Use [[Park It Anyway Driving and Impact Feel]] for the local experience and [[Park It Anyway Flying Cars and Dodges]] for shared behavior.

## Scope and dependency order

Shared free drive is the main mode. Anyone can use an open bay. Drivers can see one another's launches. Keep the gold taxi volley from the earlier pitch as a later challenge. Only selected empty cars cross live traffic. Never take vehicle control away from another player to sell a crash.

| Order | Build this much | What must be true to continue |
| --- | --- | --- |
| 0 · Recover | Identify the saved driving place, current garage or police variant, owner, contract and rollback copy. Record a straight run, linked drifts, reset and one old dummy hit. | Same vehicle and course can repeat the baseline. No old place overwritten. If source is missing, recover driving first and stop assuming it exists. |
| 1 · One car | Place one empty compact in an open lot. Repeat head-on, side and rear-corner contacts. Add a solid thunk, short suspension dip, tumble, bounce, settle and safe reset. | A driver can intentionally change its flight by changing entry speed or angle. One contact produces one launch and leaves the driver steering. |
| 2 · Two views | Repeat with driver and observer. Confirm one shared launch ID, matching direction, ground impact and reset. No incoming penalties yet. | Two clients agree which car moved. Simultaneous impacts resolve once. Late join, driver reset and a departure cannot leave a ghost or duplicate. |
| 3 · One bay | Two cars per side, an empty center, speed and alignment checks, a single drift release, miss, graze, clean double, fast exit. Compare folding and plain release. | With points hidden, players pursue the gap on purpose. They know which end missed. Keep only the better control. |
| 4 · One crossing | Give one confirmed double a marked, predictable route across an open straight. First run as a harmless flyby. Then test scored near misses. | A second driver can predict where it crosses, dodge on purpose and keep their combo. Test again muted on a phone under simulated lag. |
| 5 · Free drive | Three bays on a loop, separate approaches and exits, rolling spawns, contention rules, variety in gap angles, one optional ramp. Test two, then four drivers. | No waiting for a round, blocked spawn, invisible hazard, forced collision or target that pops back under a car. One player still has a complete game. |
| 6 · Repeat play | Add clear park streaks, one personal best and a same-course friend challenge. Collect attempt and failure data. | People change strategy on their own next lap and can explain it. If players just smash, test open stunt driving before pushing parking harder. |
| 7 · Earn a garage | Add a short truck and a long bus, then a simple save, one mastery goal per chassis and a cosmetic preview. | Both are enjoyable stock. Rejoin and interrupted saves preserve legitimate progress. No purchase required for speed, launch reach or fair dodges. |

These are reviewable slices. Prove input, cleanup and frame cost in every slice. Resist adding a city or full garage between 1 and 4. Splitting the two-client check out early avoids rebuilding a one-player visual trick as a multiplayer system later.

## What we can actually carry forward

The October [[Project Joyride - Game Hub]] records client driving, separate visual springs, server hit sweeps and locally animated props. [[Joyride Test Results]] records solo tests, including 115 studs/s, 11 dummy hits in one pass and roughly 16.7 ms frames in one Studio scene. [[Joyride Known Issues]] says the source was in Studio, the original place was unsaved at that time and multiplayer was untested. The developer remembers a later garage and police build. Its location and contents are (unverified). The existence of the Blender files does not establish that the controller is recoverable.

- First compare that later version to the October notes. Record actual units, collision groups, camera update order, audio state, reset handling and any scripts that take over driving. Keep police, economy and map dependencies out of the test lot.
- Reuse the original controller and camera as a control condition if available. Change one subsystem per test. A parked car needs clearance, weight and recovery that a flying dummy never had.
- Before implementation, read the active place's README_CONTRACT through Studio MCP and agree the new ownership split. Historical Joyride module names are references only. Keep authored models separate from collision proxies and measured tests. No need for imported scripts or a finished bus mesh.

## Work split for two developers

| Responsibility to assign | Deliverable | Interface to freeze together |
| --- | --- | --- |
| Vehicle and presentation | Preserve steering, input, suspension, camera, car folding, audio and flying body artwork | One representation of vehicle axes, wheelbase, compressed size, front and rear markers, release input and local preview |
| World and rules | Bay geometry, eligibility, launch paths, crossing scheduler, reset safety, results and debug counters | One authoritative result per release, one path per shared car, one clock and one version per parked slot |

Agree on a saved test layout, units, target ID, reset version and timestamps before either side builds effects. One editor in Studio at a time under the current vault rules. Commit drafts before comparing clients. Keep changes reversible behind independent switches for spring, camera effects, secondary launches and crossings.

## The first lot

Draw the collision layout before dressing it. Use an open oval with the bays on the outside and a straight sightline across the middle. Place the first bay one easy turn from the start. Put the second at an angle and the third beside a ramp. Put a marked crossing on the long side, away from all turn-ins, spawn, boost exits and gear menus. A small lot may only support slow traffic past the crossing. Measure before scaling.

| Place | Function | What to avoid |
| --- | --- | --- |
| Spawn or reset | Face the flow on a clear run-up. Wait for the car, camera and controls to be ready. Ghost through drivers. | Spawning into a flight, forcing acceleration before touch controls work, using reset to preserve an attempted score |
| Bay | Show the full gap, two bumper targets and a forward exit. Make approach cues visible above the car roof. | Blind corners, stopping to line up indefinitely, solid props blocking a valid slide |
| Crossing | One visible route and a clear alternative lane or brake zone. Offer an outside bypass. | Incoming from behind a wall, marking an unavoidable boost path, warning the entire server |
| Recovery | Recycle empty props outside active play. Leave a clear route back to another attempt. | Reload screens, a vehicle pile blocking the next lap, rebuilding a row in a driver's face |

## Performance and playtest checklist

Use [Studio testing modes](https://create.roblox.com/docs/studio/testing-modes), [Network Simulator](https://create.roblox.com/docs/studio/network-simulator) and the [MicroProfiler](https://create.roblox.com/docs/performance-optimization/microprofiler). Run start_stop_play and inspect get_console_output when Studio work begins. Observe actual two-client play. Repeat a published private test on a modest phone before drawing conclusions from Studio. See [[Measured mobile performance budget]].

1. **Same course every time.** Capture baseline, single hit, full double, then two simultaneous doubles and incoming traffic. Include a five-minute loop and repeated resets. Log device, graphics level, peak visible cars, frame time median / 95th percentile / worst burst, server step cost, memory after warmup, network traffic and pooled instance counts.
2. **Initial budgets.** Target a steady 60 FPS on the desktop reference and 30 on the baseline phone. Flag sustained frames above 16.7 or 33.3 ms respectively, plus any large hitch at impact. Compare repeated runs against baseline. A frame stall looks like hit stop but also loses steering. No growth in live objects or listeners after repeated cycles.
3. **Degrade in order.** Remove loose trim, reduce smoke, simplify distant shells, shorten tire trails, limit simultaneous nonessential sound, then reduce decorative cars. Never drop the landing marker, the shared vehicle, input processing or the two alignment cues. Profile again after each change. [Roblox optimization guide](https://create.roblox.com/docs/performance-optimization/improve).
4. **Network matrix.** Test clean LAN, Wired Broadband and a mobile network preset. Separately introduce one-way delay, jitter and loss. Record effective round trip and each client's warning lead time. Re-run after switching drivers. See [[Two-client and bad-network scenarios]].
5. **Blind drive.** Five fresh drivers including three on phones. Alternate the order of spring and plain drift on identical geometry and matching base acceleration. Give each version a minute, then ask which they want again. Record voluntary retries, whether they aim for doubles after seeing both outcomes, and what they think launched the cars. A provisional minimum is three of five deliberately trying another double. That justifies a next test, not a launch.
6. **Dodge test.** Walk through a marked crossing once, then mix live and harmless passes. Ask drivers to point to where a car will land, then clear the lane deliberately. Log late warnings, lane chosen, remaining clearance and whether it felt avoidable. A single reproducible unavoidable route blocks that route from scoring. No hit penalties during tuning.

## What to measure before adding content

One attempt starts on entering a ready approach and ends on release, leaving, timeout or reset. Log the first outcome per attempt. Separate normal traffic hits from parking. Track time to control, first intentional hit, first clean park, second attempt after a miss, attempts per available bay, lost races for occupied bays, warning lead, suppressed hazards, near misses and quits after a collision. Track first-session behavior separately from returns. Record device and build without personal data. A higher collision count can mean a frustrating lot.

If aiming is fun and returns are weak, test a rotating set of three skill challenges and a saved best route before building districts. If friend play works, try the relay next. If phones struggle in the crossing, remove shared threats first and leave shared spectacle enabled. See [[Measure the aftermath of failure]] and [[First Playtest Protocol]].

**Stop after the next failed assumption.** A beautiful bus cannot rescue mushy steering. An upgrade tree cannot fix an impact nobody wants to repeat.
