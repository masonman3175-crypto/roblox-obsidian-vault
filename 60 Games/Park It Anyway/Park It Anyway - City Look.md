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
A figure eight. +Z is south.

| Street | Where | Width |
| --- | --- | --- |
| Avenue A (garage side) | x 500 to 600 | 100 |
| Avenue B | x 190 to 280 | 90 |
| North, middle, south streets | z 330-415, 575-665, 825-910 | 85 to 90 |
| Plaza | x 281-499, z 666-824 | open, for drifting |

## Where it is in Studio
| Where | What |
| --- | --- |
| `Workspace.City.Buildings` | New York style buildings on every side of the loop |
| `Workspace.City.Rail` | Steel viaduct, riveted columns, tunnel portals |
| `Workspace.City.Skyline` | Far towers and rows. Looks only, nobody drives there. |
| `Workspace.City.Colliders` | Invisible boxes that stop the truck. `Big` also blocks the camera. |
| `Workspace.City.Streets` | Road, sidewalks, curbs, paint |
| `ServerStorage.CityKitLite` | Every low-triangle model, plus the `BuildCity` and `BuildProps` scripts |
| `ReplicatedStorage.Joyride.StreetTraffic` | The two traffic lanes and how cars brake |
| `Controllers.PedestrianController` | 22 walkers, drawn on each client only |
| `ApexTower.GarageHall` / `GarageDoor` | Garage inside, and the roller door slats |
| `Controllers.GarageDoorController` | Door movement, opens for any truck near it |
| `Controllers.DriveOutController` | The drive-out scene after GO DRIFT |
| `Controllers.AmbienceController` | Light shafts, leaves, steam, night street lamps, city sounds |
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

## Tested (2026-12-21, wider map)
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
`BeforeRoom_2026-12-21` has the small map and its scripts. `BeforeLobbyLite_2026-12-21` has the old lobby meshes.

`ServerStorage.Backups["BeforePolish_2026-12-21"]` has the old buildings, train, garage and scripts.
