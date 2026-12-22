# Park It Anyway - Sky Garden Lobby

Claude, 2026-12-21. Brief: [[Park It Anyway - Build Sky Garden Lobby]]. Place "ultimate msyteru" (`106330967670341`). **Not published. Save it in Studio.**

![[60 Games/Park It Anyway/Sky Garden/screenshots/play-spawn.jpg]]

> **Newer:** the loading screen, day lengths, GO DRIFT scene and garage changed after this note. See [[Park It Anyway - City Look]].

## Update: matching tower, working GO DRIFT, day cycle (same day, later)
![[60 Games/Park It Anyway/Sky Garden/screenshots/play-tower-night.jpg]]

| Asked for | Now |
| --- | --- |
| Tower matches the lobby | Cream and bronze stepped tower with arched windows and a garage podium. The old dark neon shaft is gone. |
| Better loading screen | A real screenshot of the roof. The bar counts lobby meshes that have downloaded. No forced wait. |
| Leaderboard | Glass board, top 8 best scores with headshots. Live servers save all time scores. Studio never saves. Redesign notes: [[Park It Anyway - Interactive Street]]. |
| More ambience | Drifting clouds, mist at the roof edge, dust by day, fireflies at night, more petals, a small flock of birds. |
| GO DRIFT works | Walk through the arch and you are in your truck in the garage. H goes back to the roof, T goes to the sedan test lot. |
| Sunset and night | Tuned looks for day, sunset, dusk and night, on a 15 minute day shared by everyone. Windows light up at sunset. |

![[60 Games/Park It Anyway/Sky Garden/screenshots/play-night.jpg]]

**Where:** `ApexTower.Tower`, `Services.DriftGateService`, `Services.LeaderboardService`, `Controllers.TravelController`, `Controllers.SkyController`, `Joyride.SkyProfiles` (colours), `Config.Sky` (day length, amounts), `Config.Lobby.Drive`.
**Freeze the time while building:** number attribute `HoldClock` on Lighting. **Hold the loading screen:** attribute `HoldLoading` on Workspace. Remove both after.
**Rollback:** `ServerStorage.Backups["ApexTower_Before_Matching_2026-12-21"]`, see its README.

**Tested:** solo loop (arch, drive out at 112 studs/s, test lot, 1500 points on the board, back to the roof), two real clients (own trucks, one driving or leaving does not move the other, same time of day), driving-only mode, 60 fps solo with 197 draw calls and 190k triangles on Cade's PC. Loading took 1.5 to 2.1 s solo, about 4 s with two clients.
**Not verified:** saving scores on a live server, phone or gamepad (driving is keyboard only), low-end devices. The two-client run showed about 15 fps per window with both clients and the server on one PC.

The sections below describe the first build. Where they disagree, this update wins.

## What you should see
Press Play. The loading card shows for about 1.5 to 3 seconds, then you are standing on the roof as your own avatar. CARS is on the left, the overlook is ahead, EFFECTS and GO DRIFT are on the right. Turn left for the cherry tree and cafe. Walk to the rail, sit on any bench.

The shops and GO DRIFT are **visual only**. No UI, purchases, prompts, triggers, garage workflow or city work was added.

## Where things are
| What | Where |
| --- | --- |
| Roof | `Workspace.ApexTower.SkyGarden` (Structure, Safety, Arrival, Overlook, Garden, Seating, Cars, Effects, GoDrift, Ambience, Crown) |
| Loading card | `ReplicatedFirst.LobbyLoading` |
| Spawn, resets, fall rescue | `ServerScriptService.Joyride.Services.LobbySpawnService` |
| Spinning car, samples, petals, lanterns, outlines, name tags | `StarterPlayerScripts.Joyride.Controllers.LobbyController` |
| Changed for lobby mode | `Joyride.Config` (Lobby section), server and client `Main`, `VehicleService.spawnVehicle`, `ApexTower.SkyLobby`, `ApexTower.GarageService` |
| Blender file | `Sky Garden/source/SkyGarden.blend`, build scripts in `source/build/` |
| Exports | `Sky Garden/exports/` (30 GLBs, one combined, `manifest.json`) |
| Screenshots | `Sky Garden/screenshots/` (`play-` is real Play, `edit-` is the Edit camera, `preview-` is a temporary copy of the loading card) |

The meshes are asset `98444682976860` ("Sky Garden Kit") on Cade's account.

## Switch back to the driving test
In `ReplicatedStorage.Joyride.Config`, in the `Config.Lobby` table (not the comment above it): `StartMode = "DrivingTest"`. Set it back to `"Lobby"` for the roof.

## Rollback
`ServerStorage.Backups["ApexRoof_Before_SkyGarden_2026-12-21"]` holds the old scripts, a copy of the old SkyDeck, and `Removed_Originals` (the actual old roof parts, positions untouched). Read `README` and `README_RESTORE` in there.

## Tests
| Test | Result |
| --- | --- |
| Fresh and fast join | Pass. 1.4 to 1.75 s solo, 3.1 to 3.2 s with two clients. No forced wait. |
| Reset right after spawn, then 4 more | Pass. Always back on the roof, one outline, no extra card, no truck. |
| Two real clients | Pass. Separate spawns, own cameras, each sees the other's body, outline and tag, both can sit, one reset leaves the other seated. |
| Escape over the edge | Pass. 36 directions, jumping at speed, none got out. |
| Walking routes | Pass, including through the arch both ways and behind the tree. |
| All 10 seats | Pass, sit and stand up. |
| L, V, Enter in the lobby | Nothing happens, as wanted. |
| Midday, golden hour, night | Readable. The clock is back at 14.5. |
| Driving fallback | Pass. Truck, chase camera, HUD and sedan work, about 100 mph. Lobby default restored. |
| Performance (Cade's PC, 1 player) | 60 fps, worst frame 18 ms, 168 draw calls, 168k triangles. 1,062 parts from 177 unique meshes, 17 lights without shadows. |

## Fixed while testing
- Every mesh came in turned 180 degrees. Corrected.
- The loading card's sky gradient tinted the title pink. It now sits on its own layer.
- The camera went inside the arch and kiosks. Those meshes are now solid, so the camera pulls in.
- Three brackets under the overlook were half buried. Removed.
- Added a planter and lantern before EFFECTS, fallen petals and light on the arch to match the reference.

## Not verified
- Real phone, touch controls and gamepad. Only the card's layout was checked at phone sizes.
- The slow-connection message (12 s) and the GO IN ANYWAY button (35 s) were not triggered.
- Low-end device performance.

## Known issues
- The city around the tower is sparse and the ground is still a baseplate. Out of scope for this pass.
- The dark tower shaft below the cream crown does not match it. Only the crown was in scope.
- No sound is connected. `SkyGarden.Ambience` has named attachment points, and candidate sounds are in `Sky Garden Audio/`.
- Driving mode logs the EditableMesh warning and uses the parts truck. That is Cade's security setting, not the lobby.
