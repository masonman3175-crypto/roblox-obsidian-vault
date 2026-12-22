---
type: system
owner: shared
status: building
sources: []
updated: 2026-12-21
---

# Park It Anyway - Interactive Street

The streets around the garage are smashable: 103 props, 13 of them parked cars. Part of [[START HERE - Park It Anyway]]. Crash syncing follows the same idea as [[Park It Anyway - Multiplayer Destruction]].

![[Street Props/screenshots/row-smash.jpg]]
![[Street Props/screenshots/parked-cars.jpg]]

> **Changed later on 2026-12-21 (wider map):** 110 props and 8 traffic cars, all low-triangle models. Lamps and traffic lights now snap at 20 studs/s, trees at 16, planters at 8, and cars move above 4.5. Every first hit scores: 25 light, 50 medium, 100 heavy, 200 cars, and chain hits count. Hit sounds are off. New kinds: fruit stall, box stack. Older numbers and tests below are from the small map.

## What each thing does
| Class | Props | Behaviour |
| --- | --- | --- |
| Light | cone, box, chair, trolley, crate, barrier | Flies easily, almost no speed lost. Crates burst into planks and apples. |
| Medium | table, can, bench, newspaper box, mailbox, meter, sign, bollard, hydrant | Tumbles and slides. Cans lose the lid, benches lose their legs, hydrants leave a water jet for 7 s. |
| Heavy | planter, street lamp | Lamps lean from 12 studs/s and snap from 42. Planters break loose from 11. |
| Tree and light | street tree, cherry tree, traffic light | Solid at a crawl. Snap at the base at speed, with leaves or sparks. |
| Vehicle | hatch, sedan, taxi, SUV, van | Same collision as the test sedan, using each car's own size and weight. Drops the struck bumper and hubcaps, lights flash. |

Bolted props and parked cars are solid when the truck is slow, so a gentle bump is just a bump.

## How it works
1. `HitDetectionService` already checks where each truck really is. It passes that path to `StreetPropService`.
2. The server works out the launch, who gets knocked over next, and where everything stops. That becomes one small record in the model's `Launch` attribute.
3. Every client plays the same path from that record. Server parts never move, and no Roblox physics is used for props.
4. The player who hit it sees it at once (predicted with the same maths), then eases onto the server's version.
5. After a timer the prop goes home, one at a time. Never within 24 studs of a truck or in its path, and it waits up to 14 s longer if a truck is facing it.

| Where in Studio | What |
| --- | --- |
| `ReplicatedStorage.Joyride.StreetConfig` | Every number: classes, kinds, budgets, restore timers, camera feel, sounds |
| `ReplicatedStorage.Joyride.StreetPhysics` | Launch maths and flight, shared by server and clients |
| `ServerScriptService.Joyride.Services.StreetPropService` | Hits, chain reactions, restoring |
| `Controllers.StreetPropController` / `StreetVFX` / `StreetAudio` | Drawing and prediction / effects / sound hooks |
| `Workspace.StreetProps` | The placed props. Templates are in `ServerStorage.StreetKit` |

**Small edits to old code:** `HitDetectionService` (the `OnSweep` hook), `TargetPhysics.Solve` (optional car size), both `Main` scripts, `LeaderboardService` (new board). Driving code and tuning are untouched.

## Limits
- 4 cars in the air at once. Later ones get shoved along the ground.
- One hit can knock over 3 more, two steps deep.
- 45 loose props, then the oldest go home early. 60 loose bits per client, 24 on touch devices.
- Shake, tiny freezes and speed loss share one budget, so a whole row never stacks up.

## Change things
- **Add a prop:** copy a model from `ServerStorage.StreetKit` into `Workspace.StreetProps`, tag it `StreetProp`, set `Kind`, a unique `PropId`, and `Home` (CFrame of its base).
- **Sounds:** edit ids in `StreetConfig.Audio.Sounds`. Empty lists (`Glass`, `Land`, `Alarm`) are hooks with no sound yet. `Audio.Enabled = false` mutes them all.
- **Debug:** `StreetConfig.Trace = true` prints how each predicted hit compared with the server (Studio only).
- **Later scoring:** `StreetPropService.Launched`, `Restored` and `PoseOf` are ready for near misses and dodges. Nothing uses them.
- **New walls:** a building needs a box in `Workspace.City.Colliders` (stops the truck) and one in `StreetConfig.Walls` (props bounce off it).

## Also in this pass
- **Garage sign:** APEX GARAGE is gone. A brass parking emblem sits over raised GARAGE lettering, backlit (`ApexTower.GarageSign`).
- **Leaderboard:** tinted glass, floating rows, player headshots, gold, silver and bronze. Title is just LEADERBOARD. It shows the best scores we already save. To show another stat, change `STAT` in `LeaderboardService`.

## Tested (2026-12-21)
| Test | Result |
| --- | --- |
| Slow bump | Pass at 7 studs/s into a sedan: truck stops, car stays. A true slow bump on small props was not measured. |
| High speed, several in a row | Pass. The truck left a full row at 112 studs/s. |
| Sideways drift | Pass through the cafe tables |
| Launch parked cars, chain hits | Pass |
| Restore | Pass. All parts back at their exact spots. With two trucks parked on the street, the closest restore was 25.8 studs away. |
| Garage | Pass, drives in clear |
| Two real clients | Pass. 293 parts compared after each round, no difference. In the air the two views differ for a moment (about 13 studs on average at full speed) because the hitter sees it first. |
| Test sedan lot | Pass, direct and clip hits |
| Frame rate | 60 fps while smashing, on the dev PC only |
| Console | No new errors. The EditableMesh message was there before. |

## Not verified
- Phones and low-end devices.
- A player joining in the middle of a crash.
- How it feels to a person. Tests used scripted driving.
- How the sounds actually sound. They load and play, but nobody has listened.

## Known gaps
- About 1 in 10 predicted hits is corrected by the server, mostly second touches on props already flying.

## Rollback
`ServerStorage.Backups["BeforeStreetProps_2026-12-21"]` has the old scripts, street furniture, sign and leaderboard. To switch only the smashing off, set `StreetConfig.Enabled = false`.

## Rooftop view
The skyline is built. See [[Park It Anyway - City Look]].

## Breakable buildings and chains (2026-12-22)
![[60 Games/Park It Anyway/UI Kit/Dusk/Screens/2026-12-22 Smash chain.jpg]]
- New kinds: **Kiosk** (12, bursts into walls, roof and sign, explodes), **Scaffold** (8, planks drop), **Tower** (7 water towers, topple), **Tank** (22 soda tanks, explode). Templates in `ServerStorage.StreetKit`, placed as PropId 601+. Garage court props are 701+.
- Explosions set off their neighbours. Big wall hits throw debris, but the big buildings themselves do not break.
- `SmashFeed` draws the stacking +50s, chain total, multiplier and time bar. Points live in `ScoreService` and `StreetConfig`.
- Placed by hand: running `BuildProps` again would lose them.
