---
type: map
owner: shared
status: building
sources: []
updated: 2026-12-21
---
# Apex Tower

See [[Rooftop Lobby Brief]] for the developer's questionnaire answers and proposed replacement layout. The build below is historical.

> **Rebuilt 2026-12-21.** The tower now matches the Sky Garden roof: cream stepped shaft, bronze trim, arched windows, garage podium. GO DRIFT on the roof puts you in your truck in the garage. See [[Park It Anyway - Sky Garden Lobby]]. Everything below is history.

![[60 Games/Park It Anyway/Sky Garden/screenshots/play-tower-night.jpg]]

## Developer review · 2026-12-21

**Lobby only. The current design was rejected.** The request was to start with the skyscraper. The surrounding street build went beyond that scope. Gather the developer's answers about the lobby and agree on a layout before the next Studio pass. Preserve existing work until a change is requested.

### Lobby requirements and rejected details

- Players need a way to physically reach and use the space. The L camera preview leaves the avatar in the truck. Decide where players spawn, how they enter and return, and how they get into a car.
- Reconsider the whole rooftop layout. The ice cream truck display, monument-like structure on top and tuning kiosk have no clear reason to be there. Do not carry them into the next design by default. The developer also disliked the bench and overall presentation.
- Check the dark railing trim and bench for intersecting or flickering surfaces. Inspect at avatar height, at a distance and while moving. Reject visible clipping, flicker and seats that cannot be used.
- Ask about architecture, mood, focal point, what players do together, how upgrades work and how driving starts. A lobby needs to work without developer hotkeys. Existing screenshots below document the rejected version.

### Deferred defects and city feedback

- The road appears to sink into the baseplate. Skid marks, road and baseplate visually compete at nearly the same height. Inspect actual elevations before diagnosing. Use one consistent driving surface and test decals, skid trails and intersection seams in motion.
- Three buildings repeat the same stripe treatment. Vary silhouettes, facade depth and window patterns. Show furnished interiors behind selected windows or use convincing shallow sets to avoid empty boxes.
- The tram should run continuously during normal play so the city feels occupied. Trees can stay stylized but need more natural silhouettes, branching and variation.
- The 01 SERVICE and 02 TYRES labels suggest destinations that do not exist. Drop them unless there is a real, clearly identified player activity.
- Keep these as later observations. No street, transit, storefront or landscape work is currently requested.

First Studio block for [[Park It Anyway City]]. In ultimate msyteru (106330967670341), Workspace.ApexTower at (720,0,620). This is an isolated block on the original baseplate. The other Blender districts are separate. The current direction is tighter streets, distinct buildings, no giant ground lettering. Revisit the separate parking structure and market before using either. Leave crowd gameplay out of the city for now.

![[60 Games/Park It Anyway/Apex/TowerWide.png]]

## Try it

In Studio Play, stop the truck, press L to preview the showroom. V toggles the overlook. Enter or Drive moves the real truck to the garage facing the lights. W drives out. Back or L cancels before launch. Existing spawn remains the default to preserve Claude's testing. The lobby is a camera preview. No shopping, character movement on the roof or upgrade purchases. Access is Studio only. No changes to vehicle tuning.

![[60 Games/Park It Anyway/Apex/Lobby.png]]
![[60 Games/Park It Anyway/Apex/Street.png]]

## Scope and checks

- 216-stud roof deck, curved tower, illuminated display, lounge, trophy and tuning counter. Studio generated two procedural assets. Both were frozen to anchored geometry. No generated helper scripts remain. Display vehicle comes from Joyride ModelFactory. All tower components are under one root with two new scripts and a request remote.
- GarageService checks Studio, no arguments, cooldown, seat, speed and exit occupancy before using VehicleService.Teleport with a fixed destination. SkyLobby temporarily takes over the camera. Server keeps the actual driver in their truck until launch.
- Solo Studio test passed opening the showroom, selecting city and truck views, Enter, driver handoff and forward movement. No tower console errors observed. Test the shared exit with two clients, touch access and device performance before enabling by default. The model is persistent with 1,675 parts. Split street scenery from the persistent lobby before scaling to more blocks.
- Git copies under 60 Games/Park It Anyway/Apex include script sources, Studio screenshots and a partial transform and appearance snapshot. tower.json is preview data. It cannot reconstruct CSG geometry or all Studio properties. Preserve the Studio place and drafts separately. To disable the prototype, move the tower into ServerStorage in Edit mode and start a fresh test.
- Browser approximation uses the old city with the new tower and a different controller. It omits CSG details and most street changes. Keep the actual Studio scripts authoritative.
