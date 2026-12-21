---
type: system
owner: combat
status: building
sources:
  - "[[Park It Anyway - Rehit Damage Regression]]"
  - "[[Park It Anyway Flying Cars and Dodges]]"
updated: 2026-12-21
---

# Park It Anyway - Multiplayer Destruction (VFX + two-client sync)

Claude, 2026-12-21. Brief: Cade's 5-phase prompt (fix the re-hit bug, install tools, add VFX, multiplayer destruction, handoff). Follows [[Park It Anyway - Impact Feel and Breakaway Sedan]]. Place "ultimate msyteru" (`106330967670341`). It is **not saved or published**: save it in Studio.

Covers [[Park It Anyway Build Order]] step 2 ("Two views"). Parking, progression, economy, monetization and the map have **not been started**.

## 1. Re-hit damage regression (Codex note), fixed
- A predicted hit now only shows **reversible** flex (`SedanDamage.Preview`). Lasting damage (dents, detaching parts, hubcaps) is applied only from a server record (`commitDamage`).
- Landing beats fire only on confirmed flights.
- The fast confirm path requires the same `ByUserId`. After a swap it resyncs the landing events.
- Verified:
  - Live rig with re-hits denied on the server (a Studio-only `TestDenyRehits` attribute): the prediction rolls back and damage stays exactly as the first hit left it.
  - Codex's scenario on the real module (front hit, a wrong left prediction, then a confirmed right hit twice): left side untouched, right side dented, 2 hits counted.

## 2. VFX added (client only, sound untouched)
New module `StarterPlayerScripts.Joyride.Controllers.SedanVFX`, pooled emitters on invisible anchored parts (no collide, no query, no touch). Everything scales with severity^1.6, so a tap gives about 3 sparks.

| Effect | When |
| --- | --- |
| Directional sparks | Every hit, sprayed along the push direction |
| Paint chips (car color) + grey trim bits | Severity >= `ChipsFrom` |
| Ground dust ring | Severity >= `DustFrom` (not on nudges) |
| Subtle shockwave ring | Severity >= `RingFrom`, skipped with reduced motion |
| Landing dust | Landing speed >= `LandDustFrom` |
| Underbody sparks | Wreck sliding on the ground faster than `SlideFrom` |
| Short speed streaks (2 trails) | Airborne and faster than `StreakFrom` |

Measured: worst frame 20 ms at a full broadside.

## 3. How multiplayer sync works
- **The server decides every hit.** It writes one compact JSON record to the target's `Launch` attribute, with the version, hit number, author, start time, pose, velocity and spin.
  - Late joiners need a short history of earlier hits (`hist`), so they can rebuild the damage. The record carries it.
- **Every client runs the same deterministic flight** (`TargetPhysics`, fixed 1/120 s step) from that record on the shared server clock. No parts are replicated per frame.
- **The striker predicts** its own hit right away, then confirms when the record arrives. A wrong guess rolls back smoothly, and only reversible flex was shown.
- **Observers** draw slightly ahead of server time (`myLead`, about 0.12 s, smoothed). Their own re-hit guesses then line up with what the server sees.
- **Debris, VFX, hit-stop and camera shake are local.** Only the striker gets hit-stop and shake.
  - Debris never collides or blocks queries.
  - The flying car never touches players: no damage, ragdolls or penalties.

### Bug found and fixed during the two-client test
- **Bug:** the flight cache was keyed by version and event only, and a prediction shares both with the confirming record. So the re-hit author kept its *predicted* flight, and the wreck rested about 60 studs from everyone else.
- **Fix:** the key now also includes seed, start time and author.
- **Debris seed:** the debris random seed was too large, so Roblox clamped it to 0 and every piece tumbled the same way. It is now kept small.

## 4. Two-client test results
Real Studio "Server & Clients" with 2 players. Every run after the fix used **0.1 s replication lag**. Measured from snapshots both clients took at the same server times.

| # | Test | Result |
| --- | --- | --- |
| 1 | Straight-on broadside | Pass. Same rest, damage and landing. Mid-flight gap 4-16 studs, from the observer lead. 0 jumps. |
| 2 | Corner | Pass. Same rest (49.5, -207.8), both reset together. |
| 3 | Drift | Partial. The bot's drift registered mostly as a straight Heavy hit, so a true sideways drift hit wasn't tested. |
| 4 | Simultaneous (two drivers) | Pass after the cache fix. The server accepted one hit; the other became a confirmed re-hit. No double launch. |
| 5 | Repeated airborne hits | Pass. Player2 chased and landed hits 2-6. Both rested within 0.4 studs. When both predicted the same hit, the server chose one and the other client was corrected. |
| 6 | Repeated sliding hits | Pass, in the same chase run: hits 4-6 landed on the sliding wreck. |
| 7 | Join mid-flight | Pass (simulated, see below). Rebuilt at 0.7 s and got the same rest and damage. |
| 8 | Striker disconnects mid-flight | Pass. The observer's flight finished on the exact server rest pose with 0 jumps, and the server reset normally. |
| 9 | Reset during collision | Pass. Both clients went straight to a clean parked car: hits 0, debris 0. |
| 10 | Latency and corrections | Pass at 0.1 s. Not tested at higher lag or with packet loss. |
| 11 | Repeated destroy and respawn | Pass. About 15 cycles in one session with no leaks or errors. The run-1 rest drift from earlier did not come back. |
| 12 | Multiple vehicles | **Not done.** `SedanController` handles one target. Multiple cars need a refactor first. |

- **Join mid-flight:** Studio can't add a third player mid-session. Instead, a Studio-only diagnostic (`ParkTestRejoin` player attribute) tears down that client's sedan and rebuilds it through the join path.
- **Consoles:** no errors.
  - Server: one `Sit : param is not a Humanoid` warning when Player1 was kicked. It comes from the truck seat on leave and is harmless.
  - EditableMesh warning: it is blocked by a security setting, which is Cade's call.

## 5. How Cade can test
1. Studio > Test tab > set the clients dropdown to **2 Players**, mode **Server & Clients**, then Start.
2. In each player window: drive into the sedan. **F7** cycles the 7 test approaches and **F6** resets the car.
3. Hit the car with Player1, then chase and re-hit it with Player2. Both windows should show the same flight and the same dents.
4. Optional: Studio settings > Network > Incoming Replication Lag = 0.1, to add lag. Set it back to 0 after.

## 6. Tuning values (all in `ReplicatedStorage.Joyride.Config`)
- `ParkTest.VFX`: spark counts, chip/dust/ring thresholds, slide sparks, streaks.
- `ParkTest.Damage`, `ParkTest.HitStop`, `ParkTest.Impact` (re-hit cooldown, max hits per launch), `Camera.Hint`.
- Observer lead: `myLead` in `SedanController` (default 0.12 s).

## 7. Rollback
- Turn off pieces: `ParkTest.VFX.Enabled`, `Damage.Enabled`, `HitStop.Enabled`, or `ParkTest.Enabled`, all in Config.
- Full copy from before Park It Anyway: `ServerStorage.Backups.RushHour_Before_ParkItAnyway_2026-12-20`.
- Studio-only hooks (`TestDenyRehits`, `ParkTestRejoin`, debug keys) are inactive outside Studio.

## Known problems
- Observers draw the car about 0.12 s ahead of server time on purpose. That's why mid-flight snapshots differ by a few studs while the rest pose matches.
- A true drift hit and higher lag still need a human test. So does feel on a phone.
- Single target only (test 12).
