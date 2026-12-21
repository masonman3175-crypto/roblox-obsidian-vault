---
type: map
owner: shared
status: building
sources: []
updated: 2026-12-21
---
# Apex Tower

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
