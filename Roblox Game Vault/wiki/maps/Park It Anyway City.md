---
type: map
owner: shared
status: building
sources:
  - https://github.com/mrdoob/three.js/tree/r160
updated: 2026-12-21
---
# Park It Anyway City

The developer wants an explorable city with driftable blocks and flinging street furniture. This replaces [[Sundae Loop]] as the design direction for [[Park It Anyway Build Order]]. No central wordmark or ocean. [[Apex Tower]] is the first Studio block. The browser preview starts in the garage, available again with 6. It omits the original crowd props. The original GLB below predates this revision.

![[60 Games/Park It Anyway/City/Skyline.png]]

## Drive it locally

Open `60 Games/Park It Anyway/City/Drive City.html` directly in a recent desktop browser. The file bundles Three.js 0.160.1 with MIT notice, map and preview controls. Local test only. Uses original Joyride mesh and simplified arcade motion. No accounts, payments, audio, remote dependencies, live Roblox controller, networking, parking scores or saved progress. The cyan marks on the radar represent experimental gaps.

WASD or arrows drive, Shift drifts, Space pushes nearby objects, R resets. Select 1–5 to try the following routes.

1. Central Avenue. Hold W, edge toward the right curb and fire the spring beside the first cars. At the railway, choose either side street or carry speed toward the gold tower.
2. Market. Follow the diagonal toward the giant burger. Clip a parasol and weave back to the main road.
3. Garage. Drive straight onto the roof or turn alongside the ramp to approach the underpass.
4. Freight. Accelerate at the wedge behind the containers and clear the crates.
5. Slalom lot. Slide down the rows and try a second pass after the street props reset.

The original map has 16 blocks, 20 marked gaps and 578 movable objects. The revised browser preview has 535 movable objects. Flight and bounce are deliberately exaggerated. Props pass through scenery after launch and return after six seconds when clear. Vehicles and street objects use approximate collision volumes. Buildings and the distant skyline are scenic. Impact.png is staged artwork in the original geometry.

## Studio handoff

- City.blend contains editable environment chunks and linked prop meshes. City.glb excludes the staged Preview only collection. Verified 59 fixed nodes and 578 prop nodes, 322,591 triangles counting instances, largest individual mesh 8,328. Check vertex color preservation, scale, pivots and performance in an isolated trial before incorporating. Keep a copy of Claude's existing test area. Ask before any upload.
- placement.json uses Blender coordinates and studs for props [type,x,y,z,yaw radians], solids [centerX,centerY,width,depth,bottom,top] and slopes [x,y,length,width,sign,height]. Convert position to Roblox (x,z,-y). parkingRoblox is already converted and holds gap centers and four slots each. Do not spawn both placeholders and live sedans.
- Start with one downtown block. Use a continuous road collider and simple building proxies. Exclude decorative geometry from driving queries. Select nearest props for active breakaway queries. Use inexpensive local cosmetic trajectories for trim, leaves and paper. Restrict gameplay hazards to confirmed shared vehicles with a visible warning. Preserve the nearby driver's control. Never run hundreds of always-awake rigid bodies.
- Profile real phone, two-client, camera clearance, ramp sides, ground rays, reset and curb approaches before expanding. Recheck that driving past the curb without pressing spring never gives a better result than landing a clean park. No Roblox runtime behavior is proven by this preview.

## Rebuild

Run Blender 5.2 in background with build.py to regenerate geometry, previews, placement and scene.gz. Preserve the relative path to Project Joyride/Blender/truck_mesh.json. The generator overwrites outputs, so protect hand edits first. Run node bundle.cjs with an unpacked three@0.160.1 package directory to build the standalone HTML. After bundling, load the HTML with #test to run deterministic motion checks. A passing document title includes the prop and gap counts. Tested with headless Edge on desktop.
