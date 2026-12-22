---
type: system
owner: shared
status: building
sources: []
updated: 2026-12-21
---

# Park It Anyway - City Look

The polish pass on everything around the lobby tower. Part of [[START HERE - Park It Anyway]].

![[City Kit/screenshots/room-avenue.jpg]]
![[City Kit/screenshots/room-plaza.jpg]]
![[City Kit/screenshots/room-night.jpg]]
![[City Kit/screenshots/room-overview.jpg]]

## The map
![[City Kit/screenshots/west-aerial.jpg]]
![[City Kit/screenshots/mall-hall.jpg]]
![[City Kit/screenshots/pier-wheel.jpg]]
![[City Kit/screenshots/car-park-roof.jpg]]
![[City Kit/screenshots/park-block.jpg]]
![[City Kit/screenshots/plaza-slalom.jpg]]

Four blocks, three avenues, three streets, then a boardwalk and the sea. +Z is south. Twice the size of version 89.

| Street | Where | Width |
| --- | --- | --- |
| Avenue A (garage side) | x 516 to 600 | 84 |
| Avenue B | x 190 to 266 | 76 |
| Avenue C | x -136 to -60 | 76 |
| North, middle, south streets | z 330-404, 583-657, 836-910 | 74 |
| Boardwalk | x -201 to -137 | 64 |

| Place | Where | Height |
| --- | --- | --- |
| Car park: open ground, one long ramp, one open roof | x 276-390, z 412-575 | 18 |
| Arcade roof, joined to the car park, own ramp down | x 390-476, z 459-575 | 21 |
| Drive-through under the arcade | z 512-542 | street |
| Market roof | x 274-332, z 650-829 | 18 |
| Drive-through mall, two 60 wide halls | x -40-170, z 420-567 | street |
| Park: bandstand, pond, picnic lawn | x -60-190, z 657-836 | street |

**Launch ramps** (yellow with pink arrows, never on a street): mall to park, park to market roof, car park to market roof, arcade to plaza, along the pier.

**Shops:** windows are shallow lit rooms with real goods, set by `kind` in `build/lite.py` (`shopfront`, `inside`). Signs are pictures from `sym`, not words. Use those for new shops.

## Where it is in Studio
| Where | What |
| --- | --- |
| `Workspace.City.Buildings` | New York style buildings on every side of the loop |
| `Workspace.City.Levels` | Decks, ramps and rooftops you can drive on, tagged `DriveSurface` |
| `Workspace.City.Rail` | Steel viaduct, riveted columns, tunnel portals |
| `Workspace.City.Skyline` | Far towers and rows. Looks only, nobody drives there. |
| `Workspace.City.Colliders` | Invisible boxes that stop the truck. `Big` also blocks the camera. |
| `Workspace.City.Streets` | Road, sidewalks, curbs, paint |
| `ServerStorage.CityKitLite` | Every low-triangle model, plus the `BuildCity` and `BuildProps` scripts |
| `ReplicatedStorage.Joyride.StreetTraffic` | The three traffic lanes and how cars brake |
| `Controllers.PedestrianController` | 37 walkers, drawn on each client only |
| `ApexTower.GarageHall` / `GarageDoor` | Garage inside, and the roller door slats |
| `Controllers.GarageDoorController` | Door movement, opens for any truck near it |
| `Controllers.DriveOutController` | The drive-out scene after GO DRIFT |
| `Controllers.AmbienceController` | Leaves, steam, sea glints, mall confetti, the big wheel, boats, night lamps, city sounds |
| `ReplicatedStorage.Joyride.SkyProfiles` | The day, sunset and night looks |
| `ReplicatedFirst.LobbyLoading` | Loading screen |

**Low triangles, one texture.** Each building is one mesh whose colours come from one shared swatch picture (`CityPalette.png`), plus one mesh for lit windows. Don't add bevels or small loose parts back. To change the layout, edit `BuildCity`, run it in Edit, then run `BuildProps`, which checks that nothing overlaps.

The models are built by the Blender scripts in `City Kit/source/build`. `CityKit.blend` is only on Cade's PC (not in git).

## How it behaves
- **Loading screen** stays until every mesh, picture and sound is in. Roof and skyline load first. 4 to 5 s in two solo dev PC tests (it was about 20 s). After 35 s it offers a Continue button. If the last few downloads hang it goes in after 6 s, and it never lasts past 90 s.
- **Day length:** 260 s day, 150 s sunset, 170 s night, with under 20 s between them. Change it in `Config.Sky.Day`.
- **Freeze the time** while testing: set the `HoldClock` attribute on Lighting (12 day, 17.5 sunset, 23 night).
- **Traffic:** 8 cars. They stop for trucks, wrecks and each other, can be smashed, and come back later.
- **Pedestrians** jump out of the way and can't be hit.
- **Sounds:** only city, birds, night, train and garage door. Engine, tyre, wind and hit sounds are off on purpose (`Config.Effects.Sounds` is blank and `StreetConfig.Audio.Enabled` is false). Cade will handle them later.

## Tested (2026-12-21, version 79 map; newer numbers in [[Park It Anyway - Parking Loop]])
| Test | Before | After |
| --- | --- | --- |
| Load time, dev PC, solo | 19.8 s | 4.2 and 4.6 s |
| Triangles drawn | 121,000 | 43,000 on the avenue, 108,000 on the roof, 122,000 after a full lap |
| Rooftop and tower, total | 505,000 | 217,000 |
| 30 s lap | not measured | 60 fps, slowest frame 24 ms, camera never inside a building |

- Two real clients: same traffic positions (within 1 stud), same 4 wrecks in the same places, score only for the driver.
- Hitting a moving car from behind, head-on and from the side: all launch and score.

## Not verified
- Phones, low-end devices, and how long the first load takes on a normal connection.
- Now and then the server takes back a hit the client guessed, and the prop snaps back (2 of 6 in the two-client test at 14 fps, 1 of 8 solo).
- How turning and hitting feel to a person.
- The hung-download fix. The hang happened once and did not come back in later runs.

## Rollback
`BeforeParkingLoop_2026-12-21` has the version 79 map and its scripts.

`BeforeRoom_2026-12-21` has the small map and its scripts. `BeforeLobbyLite_2026-12-21` has the old lobby meshes.

`ServerStorage.Backups["BeforePolish_2026-12-21"]` has the old buildings, train, garage and scripts.

## Downtown pass (2026-12-22)
![[60 Games/Park It Anyway/UI Kit/Dusk/Screens/2026-12-22 Downtown from the roof.jpg]]
![[60 Games/Park It Anyway/UI Kit/Dusk/Screens/2026-12-22 Waterfront.jpg]]
- `City.Core`: seven towers in the middle (mall roof, arcade corner, two on the plaza with shopfronts) and a needle on a roundabout in the main crossing, between the traffic lanes. Also `Core.Court`, the garage court: murals, shop windows, string lights.
- `City.Skyline`: the striped boxes are gone. CityKit `Sky*` towers, turned and nudged off the grid.
- `City.Bay` and Terrain: bridge off the north street, beach, palms, lighthouse island, hills that close the bay. All decoration, trucks still stop at the sea wall.
- Haze is stronger in `SkyProfiles` so the edge of the map fades out.
- Solid walls for the towers: `City.Colliders.Big` parts named Tower, and the last lines of `StreetWalls`. **Added by hand: running `BuildCity` again would lose this whole pass.**
- Backup: `ServerStorage.Backups["BeforeMapPass_2026-12-22"]`, old skyline in `BeforeVibePass_2026-12-22`.

## Street plan 3 (2026-12-22, replaces the downtown pass above)
![[60 Games/Park It Anyway/City Kit/Street plan 3.png]]
![[60 Games/Park It Anyway/UI Kit/Dusk/Screens/2026-12-22 Plan 3 from the lobby.jpg]]
- Cade rejected the downtown pass: no skyscrapers in the middle, no needle, no water, no food stands or murals. All removed. He wants straight New York streets, chill brownstone blocks and alleys, skyscrapers only in the background.
- **Phase 1, roads: built.** City is x -713 to 933, z 27 to 1213. 36 blocks, 12 alleys, one diagonal avenue, a hill with the big wheel, a raised road at x -260, train line right across, houses at the edge (the fence is gone since the balance round).
- **Phase 2, next:** brownstones from `ServerStorage.CityKit` (Nyc* and Row* models, `NycFlatiron` for the pointy corners), apartments on the mall and the car park. Most blocks are empty until then.
- **Phase 3:** traffic, people, parking spaces and props on the new streets. Today they are only on the old ones.
- Build scripts in `ServerStorage.CityKitLite`: `Streets3` (ground and paint, also `Blocks()` and `InRoad()` for placing things) and `Levels3` (hill, raised road, rail, skyline). **Do not run the old `BuildCity` or `BuildProps`: they bring the old map back.**
- Streaming radius is 1500 and the skyline always loads, so the lobby sees the whole city. Not tested on a phone.
- Backups: `ServerStorage.Backups`, `BeforeRemap_2026-12-22` and `BeforePlan3_2026-12-22`.

### Phase 2, buildings: built (2026-12-22)
![[60 Games/Park It Anyway/UI Kit/Dusk/Screens/2026-12-22 Buildings brownstone row.jpg]]
![[60 Games/Park It Anyway/UI Kit/Dusk/Screens/2026-12-22 Buildings car park.jpg]]
![[60 Games/Park It Anyway/UI Kit/Dusk/Screens/2026-12-22 Buildings mall.jpg]]
![[60 Games/Park It Anyway/UI Kit/Dusk/Screens/2026-12-22 Buildings from the lobby.jpg]]
- 165 new houses along every street, alley and the diagonal, 3 pointed corner buildings, gardens inside the big blocks. The older houses stayed.
- **Six paint jobs:** all light kit buildings share one colour sheet, so `City Kit/source/palettes.js` makes five more sheets and a building changes colour by swapping its `TextureID`. No new meshes.
- **Corners:** houses at street corners repeat their front on the side street, so no blank walls there. Some older corner houses still have plain sides.
- **On top:** flats on the four mall roofs. The car park and the arcade got a closed upper parking floor on legs with flats on it, and both roofs below stay drivable. The shop floor of those models is sunk out of sight.
- **Detailed brownstones:** five `Nyc*` houses right outside the garage. They are 18,000 to 30,000 triangles each against about 1,000 for the light ones, so keep them few.
- Removed: the old boardwalk jump at x -149, it pointed at houses.
- Script: `ServerStorage.CityKitLite.Buildings3` (source in `City Kit/source/luau`). It replaces its own output and updates `StreetWalls`. Backup: `BeforeBuildings3_2026-12-22`.
- Speed on this PC: 60 fps everywhere driven. Heaviest view is down the diagonal, about 612,000 triangles. Not tested on a phone.

### Phase 3, traffic and chaos: built (2026-12-22)
![[60 Games/Park It Anyway/UI Kit/Dusk/Screens/2026-12-22 Chaos pile up.jpg]]
![[60 Games/Park It Anyway/UI Kit/Dusk/Screens/2026-12-22 Chaos boxes.jpg]]
![[60 Games/Park It Anyway/UI Kit/Dusk/Screens/2026-12-22 Chaos avenue.jpg]]
![[60 Games/Park It Anyway/UI Kit/Dusk/Screens/2026-12-22 Chaos alley.jpg]]
- **235 moving cars** (546 cars before the balance round, too full to drift), about 2,900 street things in all, 118 classic Roblox characters on the sidewalks (they step aside and are never hit).
- **Lanes:** two round every block with the block on the driver's right, plus two round the edge of the map. Lanes of different blocks never cross, so cars need no traffic lights and never overlap. Any corner angle works now, and lanes follow the hill.
- **Things to smash:** trees, lamps and junk along the curbs, rubbish in the alleys, and rows down the middle of the wide streets (road works, movers' boxes, market stalls). 8 more parking spots.
- **Pile ups:** hit cars knock on up to 4 others, 3 deep. Up to 110 wrecks lie around before old ones go home.
- Script: `ServerStorage.CityKitLite.Chaos3` (source in `City Kit/source/luau`). It replaces its own output, writes `ReplicatedStorage.Joyride.StreetLanes` and checks that no lane touches a prop, wall or other lane. How full the roads are: `Every` at the top, studs per car.
- `BuildProps` is out of date for the new map, do not run it. Backup: `BeforeChaos_2026-12-22`.
- Speed on this PC: 58 to 60 fps driving. Not tested on a phone.
