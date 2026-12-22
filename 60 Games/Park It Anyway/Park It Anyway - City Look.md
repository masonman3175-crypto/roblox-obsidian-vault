---
type: system
owner: shared
status: building
sources: []
updated: 2026-12-21
---

# Park It Anyway - City Look

The polish pass on everything around the lobby tower. Part of [[START HERE - Park It Anyway]].

![[City Kit/screenshots/ingame-brownstone-row.jpg]]
![[City Kit/screenshots/ingame-cafe-corner.jpg]]

## Where it is in Studio
| Where | What |
| --- | --- |
| `Workspace.City.Buildings` | 35 New York style buildings, 4 of them shops |
| `Workspace.City.Rail` | Steel viaduct, riveted columns, tunnel portals |
| `Workspace.City.Skyline` | Far towers and rows. Looks only, nobody drives there. |
| `Workspace.City.Colliders` | Invisible boxes that stop the truck. `Big` also blocks the camera. |
| `ApexTower.GarageHall` / `GarageDoor` | Garage inside, and the roller door slats |
| `Controllers.GarageDoorController` | Door movement, opens for any truck near it |
| `Controllers.DriveOutController` | The drive-out scene after GO DRIFT |
| `Controllers.AmbienceController` | Light shafts, leaves, steam, night street lamps, city sounds |
| `ReplicatedStorage.Joyride.SkyProfiles` | The day, sunset and night looks |
| `ReplicatedFirst.LobbyLoading` | Loading screen |

The models are built by the Blender scripts in `City Kit/source/build`. `CityKit.blend` is only on Cade's PC (not in git).

## How it behaves
- **Loading screen** stays until every mesh, picture and sound is in and streaming is quiet. About 13 s on the dev PC. A slow connection gets a "go in" button after 45 s, and it always ends by 90 s.
- **Day length:** 260 s day, 150 s sunset, 170 s night, with under 20 s between them. Change it in `Config.Sky.Day`.
- **Freeze the time** while testing: set the `HoldClock` attribute on Lighting (12 day, 17.5 sunset, 23 night).
- **Sounds:** ids are in `Config.Effects.Sounds`, `StreetConfig.Audio.Sounds` and the top of `AmbienceController`.

## Rollback
`ServerStorage.Backups["BeforePolish_2026-12-21"]` has the old buildings, train, garage and scripts.
