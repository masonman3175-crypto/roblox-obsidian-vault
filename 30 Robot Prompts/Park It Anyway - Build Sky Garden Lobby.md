# Park It Anyway — Build the Sky Garden rooftop lobby

Claude, this is an implementation assignment. Build the approved rooftop in Blender, import and assemble it in Roblox Studio, then implement and playtest the actual arrival experience. I want to press Play, see a polished loading card during real loading, spawn as my own avatar, walk around the finished roof and sit under the cherry tree. Deliver the assets and working Studio changes. A design plan, render, camera trick or folder of exported models alone is incomplete.

## 1. Scope for this pass

You have my go-ahead to do the lobby work in this brief. Use Blender MCP for modeling and the Roblox Studio MCP for live game edits. Preserve other developers' work. Follow the project's actual permissions for asset imports and uploads. Do not publish the game, spend Robux, install unrelated tools or upload the reference art. If an import needs a creator action you cannot perform, finish all independent work, preserve the import-ready files and tell me the exact action still needed.

**Working now**

- A real rooftop, stable floor, perimeter protection, clear paths, usable seating, deliberate lighting and subtle environmental motion.
- Custom loading screen, physical on-foot spawn, normal third-person movement, camera and respawn. Stylized player identity and a clean handoff from loading to control.
- Two visually complete custom Blender stands, CARS and EFFECTS, imported and placed. Their display animations work without a shop system.
- One custom Blender GO DRIFT entrance on the roof, imported and placed, with a safe finished threshold. Its role today is visual.

**Deferred, including where older notes ask for more**

- No store screens, prompts, purchases, currency, inventory, unlocks, upgrades, product catalog, equip logic or saving. No new shop remotes.
- No vehicle picker, launch trigger, vehicle spawning from this lobby, animated garage door, street garage, departure cinematic, return flow or garage UI. Leave any existing street garage alone. The only entrance art needed is on the roof.
- No new streets, skyline district, backdrop buildings, baseplate fixes, transit, traffic, crowds, NPC AI or other map work. Do not touch impact physics or vehicle tuning. No daily rewards, challenges, leaderboard or party systems. No new global weather or day cycle.
- The finished outcome for this milestone is a walkable social lobby. The player can walk up to the displays and entrance and see them clearly. Standing there must never charge, teleport, seat, launch, open a fake menu or trap the player.

## 2. Inspect before editing

1. Sync the vault without overwriting local work. From its root, open both PNGs with your image viewer. Actually look at them. Use the first for composition and the second for the building silhouette. They are art direction, not measured blueprints.

   - `Roblox Game Vault/raw/2026-12-21-sky-garden-spawn.png`
   - `Roblox Game Vault/raw/2026-12-21-sky-garden-tower.png`

2. Read `Roblox Game Vault/wiki/maps/Rooftop Lobby Brief.md` and `Roblox Game Vault/wiki/maps/Apex Tower.md`. The old showroom screenshots are examples of the rejected build. Read `60 Games/Park It Anyway/Park It Anyway - Milestone 1 Build.md` for Joyride history and `60 Games/Park It Anyway/Park It Anyway - Tools Setup.md` for Blender context. This assignment supersedes the earlier vehicle-selection and garage milestones for now.
3. Verify the active Studio place. The last known target is **ultimate msyteru**, place ID **106330967670341**. Verify the ID before writing anything. Don't touch a different game. Check for a current ServerStorage.README_CONTRACT and coordinate with any active developer. Inspect only the relevant tower, spawn, camera and Joyride paths. Treat the live place as authoritative.
4. Check Blender MCP can read the active scene and return a viewport image. Preserve any unrelated open file. Use a dedicated scene or new project file. Check Studio MCP can read the correct place, edit and playtest. Identify a supported mesh import path before producing the entire kit. Test one measured, asymmetric object to verify units, facing, pivot, colors and asset ownership. Remove the calibration object from the deliverable.
5. Inspect Workspace.ApexTower and measure the real roof bounds, highest walking surface, tower center, facing, existing silhouette and what lies below. The old notes mix a roof elevation and a footprint estimate. Don't hardcode them. Determine the best actual view available on this tower. Don't build streets to improve the screenshot.
6. Read the live versions of SkyLobby, GarageService and DriveRequest dependencies. Historical sources are in `60 Games/Park It Anyway/Apex/`. Earlier SkyLobby was a Studio-only L/V/Enter camera preview. It left the player in a truck. Identify and prevent old inputs, overlays, camera writes and launch requests from competing with lobby mode.
7. Trace server and client Main, VehicleService, camera, HUD, input and character lifecycle. Search specifically for player join, character creation, auto-seat, reset, vehicle replacement, camera subject and render-step overrides. Check whether the character is hidden, collision-disabled, anchored, speed-limited or welded for driving. Check for a client waiting forever for a truck, chassis or vehicle remote. Record actual instance paths before changing them.
8. Back up only affected objects and scripts using the project's reversible workflow. Preserve a recoverable copy of any replaced roof geometry with pivots and properties. Keep backups inert and out of replicated play. Do not rely on tower.json to reconstruct the tower. Never wipe the tower root, the existing world or live developer drafts. Keep one clear rollback route.

Give me a quick summary of what you found and what you will touch. Then proceed within the agreed scope. If a dependency is blocked, name it and keep working on everything else you can verify.

## 3. Art direction and the first five seconds

The feeling is a quiet garden above a chaotic arcade driving city. At spawn I should notice a flowering tree on the left, an open view straight ahead, two colorful little stands, then a bold yellow arch to the right. I should know where I will eventually go to drive without reading a tutorial. Give me space to stop and look down.

Use stylized, approachable Roblox proportions. Broad shapes should read on a small phone. Put detail where the avatar can walk up to it. Use warm cream stone, honey wood, restrained bronze trim, soft green foliage, pink blossom clusters and functional accents of mint, coral and taxi yellow. Let warm side light and cool shadows carry the depth. Keep blacks soft except on the checkers and deliberate outlines. No noisy downloaded wall photos, excessive bloom, mirror floors or nightclub glow.

The references disagree on the viewpoint. Build **one** main curved overlook between the stands, straight ahead from spawn as in the spawn image. Borrow the projecting balcony, stepped stonework, brass details and tall window recesses from the exterior reference. Don't duplicate a second balcony to reconcile the camera angles. Use existing city views as they are. If the current surroundings are sparse, report it and show honest screenshots.

Keep almost everything outside. No pool, penthouse, extra floors above the deck, showroom, full-size display truck, central trophy, stage, giant ground title, tuning terminal, fake street storefronts, shop row, filler signs, 01 SERVICE or 02 TYRES. Sky Garden is a working name. Do not put it on the building.

## 4. Block out at avatar scale first

Use a local coordinate system relative to the tower. Face forward toward the best overlook. These are starting dimensions in studs. Adapt to the measured shell, default camera and actual avatars.

~~~text
                    OPEN VIEW / DROP TO CITY
                   glass bow + brass viewer
      CARS           clear standing space        EFFECTS
     mint kiosk                                    coral kiosk
  blossom + bench        open walking fan                 GO DRIFT
    cafe table                                     safe landing
          low planting      spawn group       small seat nook
                         rear access edge
~~~

- Test a roughly 95–125 stud wide by 75–100 stud deep usable terrace if the existing roof supports it. Keep the main destinations together even if the shell is larger. Use planted margins for spare space. Do not enlarge the tower by default.
- Mock up a 5–6 stud avatar, standing and seated. Test the camera with a tall accessory and a short avatar. Leave about 12–16 studs clear through the center, 7–10 around the main seating and multiple routes past other players. No narrow maze between pots.
- Start with the spawn group 25–35 studs' walking distance from the arch. Stagger the front-facing counters in a shallow arc within sight of spawn. Rotate them slightly inward. Move the umbrella out of the CARS sightline. Keep the arch fully in frame at normal FOV if possible. Give the rear camera real clearance behind the spawn.
- Reserve the center for movement and the view. Add sweeping stone inlays, offset planter edges, changes of paving and small seating pockets around the edges. Avoid a huge blank square or a bunch of props evenly spaced in a circle.
- Keep the overlook at deck height with a generous standing area. Give the entrance a shallow raised landing only if there is a smooth accessible route. Use a concealed smooth collision ramp for decorative steps. The walking surface must be continuous even while decorative meshes stream.
- Check the blockout in Studio Play from the real third-person spawn, phone landscape and a normal walk to the edge. Correct the stage geometry before polishing assets. If a screenshot only works with a freecam or a dramatic wide lens, fix the layout.

## 5. Blender production

Create a dedicated editable Blender project with named collections for the deck trim, Cars, Effects, GoDrift, tree, bench, cafe set, overlook and small props. Save the source and individually exportable assets under `60 Games/Park It Anyway/Sky Garden/` or the project's established equivalent. Keep large binaries in the approved asset storage if the repo uses one. Supply paths. Avoid committing autosaves, .blend1 files or temporary test exports.

Load the two reference images locally as reference empties if useful. Keep them out of exports. Work in real scale using the calibration import. Use clean origins at the bottom center or a documented mounting point. Apply transforms, check outward normals, use intentional bevels and smooth only edges that should look smooth. Maintain readable silhouettes. Reuse material palettes. Avoid intricate geometry that disappears from a player's camera. Verify materials in Studio, since Blender shader nodes may not transfer. Prefer color-separated mesh sections or a small original atlas. Keep moving parts separate from static geometry.

Model **each** stand individually in Blender. Use a different profile and merchandise arrangement for each. A recolored clone, free Toolbox kiosk, stack of primitive blocks or flat screenshot on a wall is insufficient. Inspect front, side, back and three-quarter Blender views. Import the models and walk around them in Studio. Keep the editable sources.

### A. CARS

- Left stand, starting width 13–16, depth 7–9, counter height about 3 and total canopy height about 10–12. Check visibility for shorter avatars.
- Build an inviting mint-and-vanilla retro counter. Rounded plinth, gently bulging counter face, narrow cream trim, overhanging wood or cream counter lip, recessed interior, two tapered supports, deep green rear inset, rounded canopy and a raised pill-shaped sign. Finish the back, sides and base.
- Use chunky cream lettering reading exactly **CARS** on a dark inset. Make lettering legible in normal Play. Use mesh lettering or a clean fitted SurfaceGui for static signage. Keep its face separate from the backing to prevent shimmer.
- Add a little vehicle silhouette display, two angled terminal housings and a small merchandise shelf with toy vehicle shapes. No fake price tags, buttons or buy labels. Make it clear this sells the goofy driving game's vehicles too.
- Model a small original red sports car in Blender. Give it a recognizable silhouette, dark windshield, wheel arches, visible tires, little lights and subtle dark trim. No brand logos. Keep it about a third to half the width of the canopy. It should look like a fully colored collectible floating above the roof, not a transparent blue projection or a full-size car.
- Export it separately. Set an intentional pivot and mount point. In Studio use a quiet client-side rotation, roughly one turn every 14–20 seconds, with an optional tiny bob. Keep it clear of the sign throughout rotation. No collision, touch triggers, gameplay physics or per-frame server replication. Use a subtle supporting ring only if the car needs separation.

### B. EFFECTS

- Right of the overlook with a gap before GO DRIFT. Similar human scale, different shape. Try a coral layered canopy with stepped rounded ends, warm cream base, slightly flared supports, curved end shelves and a wide dark plum display recess.
- Model the counter, sign housing, inner frame, lighting recesses, side panels and sample mounts in Blender. Fit **EFFECTS** in readable cream letters. Check spelling and clipping at an angle.
- Show three distinct miniature samples in the recess, such as a cyan swoosh, pink sparkle ribbon and amber checker trail. Use purpose-made curved meshes or low-cost local effects. The shapes should read even if animation is off. Let one highlight travel gently along a curve. Stagger samples to avoid synchronized flashing.
- Keep light, particles and trails contained to the display. No smoke over the path, giant floating icons or bright spill across the skyline. No interaction logic. Give the stand a finished back and a tidy counter with just a few props.

### C. GO DRIFT

- Model a freestanding, thick, rounded yellow arch in Blender with a recessed inner lip, dark base shoes, fitted black checks on the lower uprights, and bold dark italic **GO DRIFT** lettering. A gentle lean or taper can suggest movement. No race-track grandstand or street-level construction.
- Try an opening 12–15 studs wide and 11–14 high. Test at normal player scale. Make it the clearest destination without blocking the central view. Fit two inset amber chevrons or a checkered sill at the threshold. No giant hovering arrow.
- Provide real walkable floor behind the opening, a small finished landing with a visible glass guard at the outside edge and space to turn around. The entrance cannot lead off the skyscraper. Don't model the implied road shown through the AI mockup. Keep a named future alignment attachment for a later handoff. No active trigger, menu, portal, proximity prompt or garage connection.

### D. Tree, seating and cafe

- Make the flowering tree the main organic silhouette. One gently leaning, branching trunk, visible forks, a spreading asymmetrical crown, layered masses of pink with a few deeper shadow tones, and sparse blossom clusters toward the edges. Use intentional leaf clusters instead of thousands of individual transparent petals or a stack of low-poly spheres. Keep branches high enough to walk under. Check camera collision from the bench.
- Build a raised circular or horseshoe cream planter with a fitted honey-wood slatted bench around it. Follow the curve with accurately spaced boards, a supporting lip and believable feet. No board poking through the stone or sharing a coplanar top. Align a few discreet Roblox Seat instances to the cushions or boards. Test sitting, standing, jumping out and walking past without accidental capture.
- Put one small pink-and-cream striped parasol, round table, two chairs and a couple of cups nearby. Keep it out of the spawn path. Model fabric panels, a slender pole and a weighted base. Don't cover any sign. Add one small paired seat on the other side if the roof feels unbalanced.
- Use varied planter heights, some trailing leaves, low flowers and occasional lanterns at corners. Cluster props around uses. Leave areas of quiet paving between them. Vary rotations and grouping to avoid stamping the same planter every few studs.

### E. Building crown and overlook

- Adapt only the existing roof and its immediate supporting crown. Add a projecting curved overlook, stepped limestone fascia, shallow geometric bronze reliefs and vertical recesses at the upper edge where needed. Match the existing tower without rebuilding every floor. Use the exterior image as the guide for massing. Keep the silhouette below the player's skyline.
- Use thin bronze posts with inset clear panels and a slim handrail. Fit a continuous, simple invisible guard collider behind the visible railing, including curved joins, steps, seating edges and the arch. Test jump attempts from furniture. No reachable gap. Avoid stacked transparent surfaces, black flashing strips or a guard that catches the camera in normal use.
- Model one little brass binocular viewer offset from the center sightline. Give it a stable pedestal and two readable lenses. Decorative only. No spectator controller. Leave enough room for a few players at the rail.
- Use intentional seams and thickness. Never overlay the old platform with a new floor at the same elevation. Inspect from close range, far away and while moving. Remove or quarantine superseded rooftop visuals in the backed-up scope. No hidden duplicate tower or second active floor.

## 6. Assemble in Studio

Use a clear model hierarchy that works with the existing project. Example only, adapt names to actual ownership.

~~~text
Workspace
  ApexTower
    SkyGarden
      Structure / WalkSurface / Safety
      Arrival / SpawnPoints
      Overlook / Garden / Seating
      Cars / MiniMount / DisplayCar
      Effects / SampleMounts
      GoDrift / FutureHandoff
      Ambience
ReplicatedFirst
  LobbyLoading (LocalScript and lightweight GUI)
ServerScriptService
  [existing game namespace] / LobbySpawnService
StarterPlayerScripts
  [existing game namespace] / LobbyController
~~~

Use the real project conventions. Keep static parts anchored. Use simple authored colliders for floors, rails, posts and furniture. Decorative trim and animated samples should not block movement or query rays unnecessarily. Keep meaningful collisions on solid objects. Use real Seats only where intended. Inspect imported assets for stray scripts, lights, cameras and unwanted collision. Report anything removed. Don't change unrelated collision groups globally.

Reuse repeated meshes and avoid a separate instance for every petal, screw or window highlight. Don't make every tower descendant persistent to solve loading. If streaming is enabled, keep a small reliable arrival core containing floor, guards and spawn anchors and test that it is available before reveal. Scope any persistence changes to new lobby content. Verify exported models render in a fresh session with the correct creator permissions.

## 7. Loading card — implement fully now

This is the one full-screen UI in scope. Build a lightweight custom join card in ReplicatedFirst using a LocalScript and ScreenGui. Check [Roblox custom loading screens](https://create.roblox.com/docs/players/loading-screens) and [ContentProvider](https://create.roblox.com/docs/reference/engine/classes/ContentProvider) when implementing.

**Visual**

- A warm apricot-to-dusty-lavender sky, simple layered skyline silhouettes near the bottom, a tiny mint van or checkered accent and a compact, bold, slightly forward-leaning **PARK IT ANYWAY** wordmark. Let the title feel like part of this playful arcade game. Use high contrast and a restrained outline. A small **Getting the rooftop ready…** status is enough.
- Build a fallback that draws immediately with native GUI elements and text. If an approved local game graphic is available, it can enhance the card after it loads. Avoid relying on a remote image to cover a blank screen. Never present the concept art as actual gameplay. No generic dashboard, tips carousel, monetization, loud intro, fake percentage or forced Play click.
- Use a tiny, calm looping motion such as a van rolling along a short line. Scale properly on phones, tablets and desktop. Cover the viewport while keeping key text inside safe areas. Use a short fade into the actual playable camera. Test text wrapping and spacing on narrow screens.

**Lifecycle and failure handling**

1. Mount the lightweight replacement in the local PlayerGui before removing the default loading screen. Keep it through initial character creation and avoid a second copy on respawn. Ensure the existing loading or HUD scripts aren't also drawing on top.
2. Start server spawn and essential loading in parallel. Render the fallback immediately. Do not wait for a vehicle or optional shop mesh. Avoid race conditions by checking current state before subscribing and rechecking after subscriptions. Cover clients that connect after the server already placed their avatar.
3. Use real readiness signals. Check initial game load, current live character, Humanoid and root, authoritative lobby placement for this character, nearby replicated walkable floor and a working local camera subject. Make sure no driving input lock remains. The server must not wait for this GUI to disappear before positioning the character.
4. If preloading is useful, do it asynchronously with a small explicit list of essential assets. No full Workspace sweep, fake progress bar or dependency on every texture, cosmetic, sound or distant building. Don't use a changing request queue as a percentage.
5. Reveal immediately once safe. Aim for roughly a quarter-second fade. No fabricated 15–20 second minimum or cinematic delay. If joining is fast, let it be fast. Never hide an actual playable lobby to make a metric look better.
6. Give every required wait a timeout and recovery branch. If an optional asset fails, continue. If the character or floor is missing, show a simple honest recovery state after a reasonable wait, try safe re-placement through server-owned logic, and provide a bounded retry for persistent failure. Prevent an infinite spinner, unsafe drop, retry storm or permanently locked controls. Log the missing dependency clearly in Studio.
7. Cancel old callbacks if the character resets during loading. Disconnect listeners, stop looping tweens and remove the card after success. Don't replay the full join card every time a player resets. A brief cover for a genuine re-placement gap is fine.

## 8. Physical spawn, input and camera

- Implement an explicit server-owned lobby-start setting in the existing bootstrap. Make the new on-foot flow the default for this Studio handoff. Preserve the previous driving test behind one documented server/Studio configuration switch. The two flows must be mutually exclusive per player. No user-accessible bypass remote. Don't break another developer's ability to test the sedan.
- Prevent auto-creating and seating a truck in lobby mode at the source. Check both initial join and delayed respawn/reset hooks. Do not spawn a truck underneath the tower and hide it. Avoid disabling an entire shared service if only one entry point needs gating. Confirm vehicle-dependent controllers can remain idle without nil errors, polling loops or waiting forever.
- Prefer the existing character loader with a real lobby SpawnLocation or equivalent authoritative routing set before initial spawn. Keep standard Roblox appearance, clothing, proportions and animations. Use the server to place the current character upright, with feet safely on the floor, away from edges. If custom placement is necessary, use measured rig clearance, preserve accessories and clear leftover velocities. No long anchoring or lingering seated state.
- Use several safe spawn offsets so simultaneous joins don't stack. Face all of them toward the central view with the arch on the right. Handle already-present players and characters. Ensure repeated CharacterAdded events don't duplicate attachments, GUIs or connections. Handle reset, death and unexpected falls back to the lobby. Restrict fall recovery to lobby players and the roof's actual bounds. Never teleport someone driving below back to the roof.
- Use normal third-person camera control with the local Humanoid as subject. Match starting yaw to the view once the subject is available. Let the player rotate immediately. Don't fight Roblox camera scripts every frame. Restore regular walking, jumping, zoom, touch controls and gamepad movement. Suppress vehicle gauges, scoring overlays, drift buttons, ignition sounds, chase FOV, hit shake and the old preview UI while on foot.
- Test L, V and Enter in lobby mode. None should resurrect the old showcase or activate the street garage. Do not disable unrelated chat, menu or accessibility controls. Leave the original driving experience intact in the fallback mode.

## 9. Avatar polish and ambience

- Add a subtle dark contour using Highlight with mostly transparent fill and an occluded outline. Make it work on other players without showing through walls. Give players a compact BillboardGui nameplate with their display name, restrained stroke and a small accent. Avoid double default names, giant labels over the skyline and clipped long names. Limit distance. Keep the local player's own tag out of the center of the camera.
- Add a very restrained default movement accent such as a few short-lived petals or a faint little foot trail while moving. No dense aura covering outfits. Keep effects local and clean them up on death. No inventory or equip system in this pass.
- Add sparse blossom petals near the tree, tiny variations in the warm lanterns, restrained warm kiosk lighting and the two ambient display loops. Keep particles out of the main camera path and reduce distant work. Avoid high-frequency flashing. Don't force global post-processing on the driving game.
- If suitable already-approved audio exists, add low-volume rooftop breeze, occasional birds near the tree and distant city sound below. Use spatial falloff where appropriate. No unlicensed music, unverified IDs or unrelated sound downloads. If unavailable, leave named sound attachment points and report the missing audio. Silence is preferable to broken assets.
- Keep the existing world lighting intact. Preview golden hour temporarily if useful and restore shared settings afterwards. Check midday and night readability. Don't bake a dramatic filter into every player's camera.

## 10. Verify the actual experience

Run real Play sessions through Studio MCP. Stop Play before making persistent edits. Review console output, fix new errors and repeat. Do not declare success from Edit mode, a Blender render or a hardcoded camera.

| Test | Pass condition |
| --- | --- |
| Fresh join | Custom card, no baseplate or truck flash, own avatar on solid roof, normal input immediately after fade. |
| Fast join | No artificial hold, double reveal, repeated intro or camera snap back to a chassis. |
| Late or missing cosmetic | Card exits when safe. Missing optional display or audio cannot block spawn. |
| Reset during loading and after walking | Correct current character, no stale callback, no extra nameplate or truck, no stuck controls. |
| Two clients if available | Independent load timing and spawn positions, both avatars visible, no shared camera state, seating works, one reset leaves the other alone. |
| Walk the perimeter | No snagging, flickering seams, holes, climbable escape via furniture or camera stuck behind glass. Test the arch landing. |
| Inspect both stands | Readable signs, detailed backs, car clears canopy throughout rotation, samples stay in frame, nothing opens or charges. |
| Phone and desktop | Card fits, thumbstick and jump work, spawn view legible, camera can rotate next to tree and counters. Check gamepad if available. |
| Driving fallback | Switch back temporarily, confirm original truck, camera and controls still work. Restore lobby default for handoff. |
| Performance | Check client frame time, instance/mesh counts and visible particle load where tools allow. Watch for growing connection counts over multiple resets. Report actual measurements and test device limits. |

Capture the real loading card, normal spawn view, phone view, each kiosk close up, seated tree view, overlook looking down, view back toward spawn and exterior crown. Use an isolated Studio-only preview of the same loading UI for evidence if it disappears too quickly. Never lengthen production loading to capture a screenshot. Mark any preview shot clearly. Include one Blender view of each authored stand. Compare the spawn frame against the approved image and do a correction pass. Prioritize composition, scale, legibility and stable contact between objects.

## 11. Handoff

Leave Studio stopped in Edit mode with the new lobby default ready for Play. Give me a short report with the following.

1. What I should see and how to test it with normal Play.
2. Screenshots of the actual build, paths to editable Blender files and exports, and the Studio paths of the imported models and changed scripts.
3. The exact config switch for the original vehicle test, where the backup lives and how to restore it.
4. Tests actually run, console errors resolved, known issues, anything unverified and any exact remaining manual import, asset permission, draft or save step.
5. Confirm that shops and the GO DRIFT entrance are visual only, no garage workflow was added, no rest-of-city work was done and nothing was published.

Don't stop after the blockout or ask me to choose another style. The approved references are enough to execute this pass. Make it feel good from the camera a player actually uses.
