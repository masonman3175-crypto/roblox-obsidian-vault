# Park It Anyway • Tune Up with a city view

Hey Claude, I can see where you're going with the Tune Up garage. Keep the idea of putting my actual vehicle on a rotating platform in a working shop. I'm changing the art direction now. Please finish this pass in Blender and Roblox Studio, including the view through the window, then show me the result with my ice cream truck and the actual upgrade UI open.

## The picture I want when I hit Tune Up

Imagine the parking tower has a service floor a few stories above the street. My truck is turned slightly toward me, with enough room to see its serving side, wheels and roof cone. Sunlight falls across the concrete behind it. Through one broad opening I can look down an avenue between brick buildings, see little yellow taxis moving below and a taller blue glass tower in the distance. Off to one side a mechanic has a spring assembly apart on a bench. Even if you hid all the UI, I'd recognize the building I just drove into.

Keep the shapes slightly exaggerated, with clean edges, soft bevels, bold silhouettes and the same level of detail as the tower exterior. The humor comes from seeing a ridiculous ice cream truck getting serious garage treatment. This room also has to work for a dark muscle car or a school bus.

## Why I'm changing direction

The mint walls, candy checkerboard, pink ceiling strips, hot pink platform, green pendant lights, red cabinets and purple sunset all draw my eye at once. They make the whole room look ice cream themed before the truck is even in it. The flat light makes metal, plastic and concrete look alike. The orderly rows of identical bottles, bins and potted plants feel staged. That thick grid across the little arch and the miniature sunset right behind it make the outside feel like a poster.

Retire the old Tune shop concept as the visual target. Before editing, open these actual screenshots under `60 Games/Park It Anyway/UI Kit/Dusk/Screens/` and inspect the current tower and Tune Up camera in Studio.

- `2026-12-22 Garage court.jpg` for the warm ivory stone, shaped columns, gold trim and round parking emblem. This is the main architectural reference.
- `2026-12-22 Chaos avenue.jpg` for the cool pavement, brick, windows, traffic, haze and scale.
- `2026-12-22 Buildings from the lobby.jpg` for the relationship between the near rooftops and the distant towers. Keep the sightline below the cloud layer.

Take a baseline screenshot with the truck and UI in place. Use the current play camera and open menu to judge every change. Save a recoverable copy of the current room first.

## 1. Get the view and framing right before detailing anything

Inspect how `SkyGarden.Tune`, `UpgradeScreen` and the shared `RideStage` currently draw the scene. Preserve the working interaction and vehicle preview. Check the latest files first as this work is in progress.

In `60 Games/Park It Anyway/UI Kit/Crates/tuneshop.py`, the shell is 48 studs wide and the rear opening is only 18.4. The sunset is built from colored strips, a sun and rows of little buildings behind the arch. Remove that scenery from the Tune shell. Make the opening approximately 34–38 studs wide with a low 1.5–2 stud sill and a generous 13–15 stud clear height. Adjust against the actual camera. Carry the tower's curved corners into a shallow arch with a recessed cream surround, two substantial side piers and a thin champagne-metal reveal. Keep the center clear. Put any necessary vertical framing toward the outer edges. Move the bottle bench out of the view. Keep a believable glass guard or low edge at the drop.

Scout a few positions on the existing tower facing a busy avenue. Pick the lowest one that gives depth, a look down onto traffic and taller buildings above the truck. A nearby cornice or water tower at one edge, the moving street in the middle distance and a hazy skyline beyond will sell the height. Keep bright signs, poles and the horizon clear of the cone. Use the existing city time and light. Check that the moving view holds up with the menu open.

If the stage uses a ViewportFrame, cutting a hole in the mesh alone won't guarantee the right view. Verify what renders behind it. Prefer a Tune-only client presentation at the real tower with a saved and restored camera and a local, noncolliding preview vehicle. A transparent preview over an aligned world camera is also fine if the layers, shadows and perspective match. Keep the player and their actual vehicle where they are. Do not cut into the public tower or move the street entrance. Test streaming from the actual lobby. If a real view is impractical, tell me what's blocking it and use a lightweight slice of actual city assets at several depths with limited traffic motion. Identify that fallback clearly. Avoid cloning the whole map, a flat skyline card or a permanently painted sun.

## 2. Make it belong to the parking tower

Use these as starting swatches, then match the actual tower under in-game light.

- Warm limestone `#E6D8BF` on upper walls, piers and window trim. Give the opening real depth with a visible inner return and a shadow under the lintel.
- Dusty steel blue `#536C80` on lower wall panels, the workbench and a few cabinet faces. Give the panels a slim top cap.
- Warm gray `#AAA9A3` on a few large, satin concrete floor slabs. A recessed drain by the tools and a faint tire sweep are enough surface detail.
- Blue graphite `#394553` on the turntable rim, rubber strips and steel supports. Put a lighter neutral deck under the tires so black wheels stay visible.
- Champagne gold `#D4A458` for a thin trim line, small alignment marks and one piece of hardware that connects visually to the exterior garage. Sample the actual gold if available.

Save bright pink and blue for the vehicle and existing interface. Use one faded red toolbox if the room needs warmth. Remove the continuous neon ring, checker tiles, pink ceiling rails and rainbow shelf arrangement. Keep surfaces clean and stylized. Avoid gritty photo textures, all-black luxury showroom finishes and extra words or invented shop logos.

## 3. Make each side feel used

Left side — keep one short wheel rack. Give it angled metal feet, a retaining rail, believable tire tread, a couple of distinct rim faces and one empty slot. Put the matching loose wheel on a low jack next to it. Keep the jack handle outside the vehicle silhouette. Remove the hoist if it crowds the view. If it stays, give the load a visible chain and hook.

Right side — build one good mechanic's bench with a thick worktop, a vise bolted through it, a shallow parts tray and a compact rolling tool chest with inset pulls, casters and one drawer cracked open. Put a chunky coil spring around a damper with two mounting eyes on the bench. That's the one custom detail I'd spend time on for this game. A hose on a real reel, a few tools on hooks and a folded shop rag are enough. Cut repeated filler. Keep the window ledge clear.

Center — keep the turntable low and almost flush with the floor. Replace the twelve dark pizza slices with a broad clean disk, subtle perimeter seam, inset steel edge and two small amber alignment ticks. Ground each tire with a contact shadow. Check tire height after changing the platform. Preserve the pivot and full rotation clearance, especially for long vehicles.

Ceiling — keep a few purposeful beams. Give them a short bracket where they meet the piers. Replace the hanging green lamps with two warm-white workshop light bars in slim metal housings flanking the car. Keep clear space above tall roof props.

## 4. Light and test the actual shot

Make the window the strongest directional light. Use a soft neutral fill on the camera side so the truck's white panels keep detail and the wheels hold their shape. Let the corners be slightly cooler and darker. Add believable contact shade beneath the bench, tires, cabinet and slab edges. Bake static shading where helpful. Keep highlights subtle on enamel and metal, diffuse on concrete and rubber. Keep the skyline a little softer in contrast than the vehicle. Avoid global lighting changes or a full-screen color filter.

Start with a front three-quarter view exposing the serving hatch, just high enough to see the tires meet the deck. Fit the car within the area left by the real UI. Leave breathing room above the cone and below the tires. Keep the center of the window clear enough to see the street on at least one side of the truck. Test on desktop and a narrow phone layout. Adjust the camera before shrinking the car. Preserve any existing rotate or drag controls.

Keep the changes scoped to Tune Up. Work through the editable Blender source and regenerate the affected Floor, Shell, Left, Back, Right and Table sets. Keep any new material overrides local to this room so shared paintkit assets and crates stay intact. Reuse the existing import path and asset permissions. Keep Your Ride, the lobby, driving garage, prices, upgrades, saves, other menus and shared UI theme intact. Check that the old scene is gone, with no duplicate layers or flickering faces.

Playtest opening Tune Up from the stand, rotating the truck, switching to a dark vehicle if available, closing, reopening and going back to Your Ride. Check the camera, input, UI, performance and console after closing. Clean up any temporary clones, connections and camera changes. Save the work and show me a before/after from the same angle, a normal desktop shot with UI, a phone shot with UI and one unobstructed look at the window and tools. Say which view method you used and what you actually tested. No publishing this pass.
