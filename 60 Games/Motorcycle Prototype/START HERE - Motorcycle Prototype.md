---
type: system
owner: shared
status: building
sources: [https://www.youtube.com/watch?v=fjlrlKsKzKY, https://theofficialfullthrottle.itch.io/full-throttle-early-access]
updated: 2026-12-24
---

# START HERE - Motorcycle Prototype

First-person realistic motorcycle on an empty test surface. The goal is ride feel only: no traffic, map, shop or menus until Cade says the ride is good. Related: [[START HERE - Park It Anyway]] (separate game, do not mix).

**Studio place:** jett, placeId `112201911174644`.

## Reference games
Links only. Don't put their pictures in this public repo.
- **Limitless (the main one, Cade: "mostly limitless is the better one"):** [video](https://www.youtube.com/watch?v=fjlrlKsKzKY), [channel](https://www.youtube.com/@limitlessgg), [Epic Games page](https://store.epicgames.com/p/limitless-d412bf) (name and style match, same makers as the video unverified).
- **Full Throttle (second):** [itch.io page with 8 screenshots](https://theofficialfullthrottle.itch.io/full-throttle-early-access). Unreal Engine, Windows, $15. Seen in its screenshots on 2026-12-24:
  - Gray highway from the seat: closest match to our scene. The whole picture is darker, flatter and blue-gray. Trees are one dark mass, not separate trees. Road, trees and cars all smear, and only the bike is sharp.
  - Under a bridge: the shade is dark but you still see the road and lane lines in it. The concrete walls have panels, seams and stains.
  - Overhead sign: light gray metal truss, sign panel almost as tall as the truss.

## Phases (stop for Cade's OK after each)
1. Rough bike, handling, camera. Done.
2. Tune handling and camera from feedback. Done, Cade likes the ride. Third pass (300 mph, faster shake, engine, line blur) waiting for his ride.
3. Detailed cockpit, gloves, arms (Blender). **Started 2026-12-23.** The superbike and arms are in the game, waiting for Cade's ride. See Bike model below.
4. Layered engine audio, asphalt, lighting.
5. Polish, edge-blur tests, performance.

## Code (in Studio)
| Where | What |
| --- | --- |
| `ReplicatedStorage.Moto.BikeConfig` | Every tuning number, with notes |
| `Moto.BikeSim` | Physics in meters. No Roblox physics used |
| `Moto.RiderCamera` | Head on springs, separate from the bike |
| `Moto.BikeModel` | Moves the bike, arms and wheels, live dash, key strap |
| `Moto.BikeMeshes` | The uploaded bike and arm pieces. Names are `<moving group>__<material>_<number>` |
| `Moto.TestGround` | Endless ground: repeats every 560 m and moves the bike back one repeat |
| `Moto.SpeedBlur` | Draws the lane dashes and posts so they can smear, see below |
| `Moto.LightLooks`, `Moto.ContactShadow` | Four light looks (L), soft dark patch under the bike (K) |
| `Moto.BikeAudio`, `Moto.Telemetry` | Placeholder sound, F3 numbers |
| `ReplicatedStorage.Inputs.RideContext` | Key and gamepad bindings |
| `StarterPlayerScripts.RideBike` | Runs it all each frame |
| `ServerStorage.OriginalTemplateParts` | The default baseplate, spawn and effects |

All of it runs on the player's computer. Multiplayer would need server checks.

## Placeholder sounds (replace in Phase 4)
| Use | Asset | Creator | License |
| --- | --- | --- | --- |
| Engine | 6667206753 "Engine Sound Loop 2" (a car) | Czlopek, credits Kristian Grundstrom | Free on Creator Store, origin not verified |
| Wind rush | 9120610020 "Water Wake Constant 1" | Pro Sound Effects | Free on Creator Store |
| Wind roar | 9118747824 "Rumble Constant Roar" | Pro Sound Effects | Free on Creator Store |

## What the Limitless video does (every frame measured)
- The bike jumps around on screen, typically 6 px and often 20 px on a 480 px tall picture. The horizon barely moves. So shake the head's position, not the view angle.
- Most of the shake is slow bounces, about 2 to 4 per second, with a smaller buzz on top.
- In a turn the bike tips under the rider, who ducks lower and closer to the dash.

## Riding help (not pure physics)
Let go of A/D and the rider steers the bike straight along the road again. Only within 28 degrees of the road, so U-turns are untouched. `Handling.Straighten = 0` turns it off.

## What Cade wants from the ride (2026-12-23)
- The bike should feel heavy: slow to tip over. "Lighter turning" means it turns more for the same lean, not that it flips faster. Small changes, not extremes.
- A tap of A/D gives a light lean, holding builds to a hard one.
- Shake must come from separate causes that come and go, not one dial.
- No streaks painted on the road.

## How the shake works now
Road height changes move the bike and the head follows. Wind gusts shove and tilt the head together. Short flutter bursts happen inside gusts. Engine buzz on top. Each has its own number in `Config.Effects`.

## Motion blur
Roblox has no directional motion blur, and full-screen Blur is just blur. So each moving thing gets stretched instead. Lane dashes and roadside posts are soft-ended Beams that get longer and fainter with speed. Around 130 mph the dashes become one white line. Works at every graphics level, B toggles it.
- The old DepthOfField and Glass trick is gone. It showed as a strange light on low graphics.
- A Beam's fade is only read at its segment points, so `Segments` must stay well above 1.
- EditableImage and EditableMesh are turned off for this experience, so nothing uses them.
- Same idea elsewhere: [NVIDIA stretches moving geometry](https://archive.docs.nvidia.com/gameworks/content/gameworkslibrary/graphicssamples/opengl_samples/motionblures2sample.htm), [Roblox bullet tracers](https://devforum.roblox.com/t/making-bullet-tracer-motion-blur-look-smooth/3632008).
- For Phase 4: [fade the fine road texture out as speed rises](https://shawnhargreaves.com/detail_blur/detail_blur.html), or it will flicker and seem to run backwards.
- Not tried: [ghosting the screen with CaptureService](https://devforum.roblox.com/t/how-would-i-create-a-blur-drag-effect-like-amnesia-tdd/4807845). It is only an idea in that thread, and it would smear the bike too.

## Bike model (Phase 3)
Cade does not like the bike Claude built in Blender (`Bike/build_bike.py`): not the vibe of the video. Do not upload it. Use a ready-made street superbike instead.

**The look he wants, from the video:** all black, big angular mirrors close to the rider, wide black top clamp with cutouts and a chrome center nut, small dash, low clip-on bars, camera low and close.

**Base model:** ["Sports Bike" by appsnation](https://sketchfab.com/3d-models/a80259b859c842d5824c25c61e0fc421), [CC Attribution](https://creativecommons.org/licenses/by/4.0/). Selling is allowed, but the game must credit appsnation. We changed it.

`Bike/remodel_bike.py` turns the download into our version: `blender -b -P remodel_bike.py -- <sports_bike.glb> <output folder>`. The download itself is not in this repo.
- Removed: mirrors, brake fluid cup (Cade calls it the bell), every logo decal, the stock gauge.
- Cade picked the first look over the shiny one: flat black, tall tinted windscreen with no line on top, only thin black strips up the lower sides. On 2026-12-23 he asked for a LITTLE more gloss, so it now has a soft shine. Keep it small, never a mirror.
- Added: small lit dash (he likes it), chrome bolts, forks and adjusters, red and white switches, key with a thick NOT REAL strap that sags and rests on the tank.
- Arms: ["Fps arms" by DJMaesen](https://sketchfab.com/3d-models/9452ce4cddde4110a4fd73e555a8e412), CC Attribution. Posed on the grips by `Bike/pose_arms.py`. Hand-built arms were rejected. Each arm is one mesh that bends on five bones (hand, wrist, forearm, elbow, upper). `MaxLag`, `LowestHead` and `LeanHeadRoom` in `BikeConfig.Camera` limit how far the head trails the bike.
- About 210,000 triangles in 57 pieces, each under Roblox's 20,000 limit.
- The tag should move like a heavy strap in the game, never like paper.
- Tag text is a placeholder. It becomes the game name later.

**Credit both authors, and the three car authors (see the cars section), on a screen players can see before this goes public.** Right now it is only an attribute on `BikeMeshes`.

`Bike/export_roblox.py` makes the upload files. The big GLBs stay on Cade's PC. `exports/layout.json` says where each piece goes.

| Uploaded 2026-12-23 | Asset |
| --- | --- |
| Superbike Body | 77258287145370 |
| Superbike Gas Cap Fix (replaces two body pieces) | 132005248897299 |
| Superbike Arms Straight (in use, 5 bones per arm) | 124779634150617 |
| Superbike Arms Bendable 2 (old, bent wrist, not used) | 103285354770184 |
| Superbike Arms (old, stiff pieces, not used) | 113780396467112 |
| Superbike Arms Color (lighter glove texture) | 131502547587098 |
| Superbike Tag (strap with 10 bones) | 79656763377830 |
| Lens Dirt (picture, made by `Lighting/lens_dirt.py`) | 105721581776055 |

Good to know:
- Most colors are the part's Color, not a texture, so they can be changed in Studio.
- Changing textures on many pieces at once hits a Roblox upload limit. Do it slowly, one piece every few seconds.
- SurfaceGui text stops growing at size 100, so the dash is drawn on a small canvas.

![[In Game Riding.jpg]]
![[In Game Leaning.jpg]]
![[In Game Tucked.jpg]]

Skipped: two Yamahas by dragos12_ (taken from Ride 4), bikes by VTX (no commercial use), Roblox store bikes (no source given).

![[Superbike Seat.png]]
![[Superbike Front.png]]
![[Superbike Key.png]]
![[Superbike Tucked.png]]

## Tested 2026-12-23, superbike in the game
- 60 fps (16.6 ms, worst 18.8) on Cade's PC with the full bike. 315 mph on the dash. No script errors.
- Camera moved closer to the bars and looks down more. In a hard lean the head stays more over the bike, so the bars stay in view.
- Not tested: gamepad, phones, other PCs, sound by ear.

## Tested 2026-12-23, third pass
- 311 mph in a live run while tucked. In simulation: 300 mph after 25 s tucked, 40 s on W alone. 0-60 in 2.7 s. Stopping from top speed takes about 630 m.
- Far past any stock road bike. On purpose, Cade asked for it.
- 60 fps (16.7 ms, worst 18.7). No console errors.
- Engine pulsing 6% at speed. The bare loop used before measured 23%. Not checked by ear.
- Shake is a bit bigger. Its speed was raised 35%, then put back the same day because Cade did not want it faster (`Effects.Quickness` = 1).
- Not tested: gamepad, phones, other PCs.

## Tested 2026-12-23, Phase 2 second pass (scripted, not by feel)
- Full left to full right: 1.0 to 1.3 s, like Phase 1. Turns 20% harder for the same lean (`TurnHelp`).
- 0.2 s tap at 120 mph moves 0.30 m. 0.5 s moves 1.4 m.
- Far left, full right, let go at the first marker: stays on the road, but coasts across more than two lanes.
- Stops from 100 mph in 81 m. 59 fps on Cade's PC, even at graphics 21. No console errors.
- Shake size is close to the video, up and down a bit less in the big hits.
- High graphics looks darker and hides the clouds. Fix in the lighting phase.
- Not tested: gamepad, phones, other PCs, how the sound actually sounds.

## Astra review (2026-12-23)

Photos: [[Astra Review Photos]]. Prompt: [[Astra Prompt]]. Answer: [[Astra Answer]].

### Rolling respawn, real shop, Astra round 3 (newest, waiting for Cade)
Place version 94. To undo: version 92. Photos: `Photos/Title screen/`.
- **Respawn** after a crash starts at 80 mph in third (`Config.Crash.RollMph`, `BikeSim.roll`), on the shoulder. R, Start over and the first ride still start from zero.
- **Snow** only falls in the background now. Cade didn't like it on the buttons, and the piles drew on top of the black fade. The menus now use Sibling ZIndex, so black covers everything.
- **Shop:** Name tags, Key tags, Bikes, VIP. Click one and its card pops up next to it. Key tag and bike are live 3D pictures (`Shop.picture`).
- **OG pass, 99 Robux (Cade's price):** made 2026-12-24, id 2132318045, on sale, in `Config.Shop.Og` (place version 95). Cade owns it as the maker, so the shop says "Yours" for Cade. The price and the click work. Not tested: Roblox's buy box and a real purchase, that needs a second account. The icon is still Roblox's default.
- **Title font:** Highway Gothic, the road sign letters. Only for the title.
- **Name:** turned down: Triple Digits, Night Pulls, Project 299, Full Tuck, Project Slab, Pinned. It must say what the game is, be simple, and fit an overcast day.
- **Astra round 3:** prompt and 9 pictures in `Astra Round 3/`.

### Night title screen, snow, tilted menus, OG tag (snow and shop changed, see above)
Place version 92. To undo: version 90. Photos: `Photos/Title screen/`.
- **Title screen:** Cade's own camera spot (10.5 0.5 2.3, look 0 15, zoom 70) and Paint layout: Ride, Shop / Settings, Controls / Credits. Night only here (`LightLooks.Title`), the ride is still the foggy day. `Speed/TitleScene.luau` has the lamp, tail light and camera. Black fade between them.
- **Snow** (`Speed/Snow.luau`): dots fall and pile up on the buttons, about a minute to fill.
- **Look:** 18 px code font, see-through black strip behind every row. All pages except the title are on a board tilted 24 degrees (`TILT` in `Speed/Menus.luau`). The board sits 0.6 studs from the camera, because AlwaysOnTop boards didn't show up in screenshots.
- **OG tag:** `Speed/Shop.luau` and `Speed/Passes.luau` (server). Pass not made yet: put its id in `Config.Shop.Og`. Until then the shop says "Soon". The server sets a player attribute "OG", name tags can use it once there is multiplayer.
- **Credits page** has every CC BY author we use. Add new ones to `CREDITS` in Menus.
- **Crash:** button is fully there 1.7 s after the crash.
- **Title name still open.** Lanesplit is a Steam game, Redlane and Cut Up are on Roblox.

### Free camera, own keys, quiet death
Place version 90. To undo: version 88. Photos: `Photos/Menus and free camera/`.
- **Free camera** (`Speed/FreeCam.luau`, Studio only): in a test press C. WASD fly, Q/E down/up, arrows or right mouse look, Shift faster, scroll zoom, H arms, C back. The bottom shows `spot x y z  look up/down left/right  zoom` (meters, degrees), so a screenshot is enough to rebuild the camera. x = across the road, -z = ahead of the start.
- **Next:** Cade picks the camera spot and sketches the real menu. The start screen now is a placeholder.
- **Title:** `Config.Title`, "NOT REAL" for now. Not decided.
- **Controls page:** click a row, press a key. If it's taken, the two swap (`Speed/Keys.luau`). Reset keys puts them back. Keyboard only.
- **Saving** (`Speed/SaveSettings.luau`, server): settings, keys, number of rides, saved when the player leaves. Tested only against a pretend store: Studio needs "Enable Studio Access to API Services" on, or it forgets everything after each test.
- **Crash:** instant black, no sound, 2 s, then the button fades in over 2.5 s (`Config.Crash.Black`, `FadeIn`).
- **Reminder:** "P to pause" at the bottom for 7 s on the first 3 rides (`Config.HintRides`). Follows the player's own key.
- Font everywhere: Inconsolata (Enum.Font.Code). Mouse is hidden while riding. Scratchy lens layer is gone, Cade hated it.

### Start screen, crashes, new lens (partly replaced by the section above)
Place version 88. To undo: version 85. Photos: `Photos/Start screen and crashes/`.
- **Menus** (`Speed/Menus.luau`, replaces PauseMenu): start screen (Ride, Settings, Controls), pause (P), and the black screen with "Respawn?" 1 s after a crash (click, R or Enter). Traffic keeps driving behind the start screen. The long line of keys at the top is gone, the Controls page has them. F3, F4, B, N, K still work.
- **Crashes** (`Speed/Crash.luau`, numbers in `Config.Crash`): side of a car ends it above 180 mph, the back of a car when you are 45 mph faster than it, walls at 35 mph sideways (7 when riding above 180). Anything softer bounces you off. Leaning into a wall stands the bike up, so it no longer goes through.
- You start on the right shoulder, not in a lane, so nobody hits you while you stand still.
- **Sounds** (`Config.Sounds`): Cade's own clicks from Park It Anyway (UI Kit/Sounds). Hits: Pro Sound Effects 9120387358 and 9116546326, free in the Creator Store.
- **Lens:** second layer `Lighting/Lens Wear.png` (98873934566960, made by `lens_wear.py`): glove wipes, hair scratches, dried specks, a little split color at the edge. `Config.Lens.WearStrength`. Also a wobble: the picture slants a little when the view shakes, like a real action cam (`Config.Lens.Wobble`). A true fisheye bend can't be done in Roblox.
- **Road:** damp layer 12% weaker (`DampRoad.Transparency`).
- Tested with a robot rider, 10 rides per speed: 30-70 mph never died, 80-105 died 2 times, 120-160 died 8, 230-270 died 10. Never stuck in a car. 17.5 ms a frame.
- Not there yet: cars don't move when you hit them, no crash animation, settings are forgotten when you leave. Gamepad menus not tried.

### Damp road (Cade: real enough, a tiny bit less)
Place version 85. To undo: version 83. Photos: `Astra Round 2/Step 3 Damp Road/`. Details: [[60 Games/Motorcycle Prototype/Road/README|Road]].
- One see-through picture over each side of the highway: damp parts are dark and smooth so they catch the sky, dry parts show the plain asphalt. Dark spots along the wheel tracks and shoulder are in it. No water.
- The old 252 dark Beams are gone, and so is the flat shine on the whole road (`Reflectance`). The asphalt itself is duller now.
- Same place at every motion blur level, because it lies on top of the asphalt pictures.
- Shinier than Astra's numbers (0.38), those hardly showed. Repeats every 108 m.
- Speed near 250 mph, picture on and off in turns, 400 frames each: on 18.5 to 18.8 ms, off 19.0 to 19.2 ms, so no measurable cost. Measured with the version just before the last bake, same size.
- Not built: car lights reflecting in the road (Astra calls it an experiment).
- Astra's three main fixes are done. Astra wants to review again before anything else.

### Strong traffic blur back, shadows under the cars (Cade: good)
Place version 83. To undo: version 81. Photos: `Astra Round 2/Step 2 Shadows and Strong Blur/`.
- **Traffic blur:** Cade liked the old strong one more than Astra's capped one. It's back at the full old length, now 6 faint copies instead of 4, so the edges blend. No pixel cap. **Don't cap it again.** Knobs: `Config.TrafficBlur` (Copies, Near), length: `Config.Traffic.Smear`.
- The van's, box truck's and 18-wheeler's heaviest parts and the 18-wheeler's small lights are not copied. The lights turned into rows of dots.
- **Shadows (Astra step 2):** one picture per vehicle, baked from our own models by `Traffic/shadows.js`, dark at every tire. Still one Beam per car. Sizes and picture ids: `SHADOWS` in `Traffic`.
- Darker than Astra asked (about .6 under the body and .9 under the tires, not .35 and .7). His numbers could barely be seen on our road.
- The van's model hung 8 cm above the road, now lowered (`HOVER`).
- Speed, 1200 frames near 290 mph, same traffic, measured with the first, lighter shadow pictures: blur off 17.9 and 18.3 ms average, on 18.5 and 18.8. p99 the same (35.4 to 35.8).
- 20 pictures uploaded, 10 in use. The lighter "Shadow <kind>" ones without a 2 are spare.

### Pause menu, loading, smaller tag, first new traffic blur (blur replaced, see above)
Place version 81. To undo all of it: version 77. Astra's answer: `Astra Round 2/Astra Answer 2.md`. Photos: `Astra Round 2/Step 1 Traffic Blur/`.
- **Pause menu:** P (gamepad: d-pad down). Resume, Restart, Settings. The ride freezes and goes quiet. Esc belongs to Roblox. Now part of `Speed/Menus.luau`. Old code: `Speed/PauseMenu.luau`, replaces the old Settings page. Its key is in `Inputs.MenuContext`, the riding keys (`RideContext`) are off while it's open.
- **Loading:** Roblox can't preload SurfaceAppearance or MaterialVariant pictures, they only load once on screen. So `RideBike` lines up all traffic meshes behind the loading screen and waits until picture memory stops changing, twice. Only tested on a PC that already had most files.
- **Tag:** 0.7 of the old size, swings more. Knobs at the top of `BikeModel`: `TAG_SIZE`, `SWING`, `SPRING`.
- **Traffic blur (Astra step 1):** 2 copies instead of 4, no wheels or lamps, for the semi only the trailer. The streak is capped at 4 pixels on the screen (3 for the semi). Knobs: `Config.TrafficBlur`.

| 25 s near 290 mph, same traffic, average of 3 | Old blur | Off | New blur |
|---|---|---|---|
| Average frame | 21.0 ms | 20.9 | 20.9 |
| Median | 19.1 | 19.2 | 19.2 |
| p95 | 34.8 | 35.0 | 34.6 |
| p99 | 49.6 | 47.0 | 47.3 |
| Copied triangles, average / most | 116,013 / 276,684 | 0 | 7,690 / 41,696 |

- The rounds differ far more (17 to 25 ms) than the versions do, so there is no proven speed gain. GPU 6 to 9 ms, our scripts 3 to 4 ms, Roblox's render work on the CPU 12 to 20 ms: that last one is the next bottleneck.
- The slow frames also come with traffic blur off, and in the worst ones neither our scripts, the GPU nor render CPU time explains the length. Cause unverified. The MicroProfiler library gave empty recordings.
- Not done: 60 fps video, a semi with zero copies side by side (blur off looks almost the same).

### Astra round 2 (answered, step 1 built, see above)
Prompt and 9 pictures: `Astra Round 2/`. Asks about the traffic blur copies, contact shadows, damp road, living traffic and frame time. Nothing on that list is built yet.

**Uploads:** on 2026-12-23 Cade gave a standing OK for reasonable uploads. Ask only when on the fence.

### American 18-wheeler (waiting for Cade's ride)
**Place version 77: real chrome and road dirt on the cab.** Model 100553818981207 (no scripts), cab paint 127782725624694, cab shine 88340087498457. To undo only this: version 76. Everything below is from version 76, the truck model id there is the old one.

Place version 76. Photos: `Photos/18-wheeler/`. Made by `Traffic/semi.py`, files: `Traffic/exports/Semi.glb` and `Trailer.png`.
- Long nose truck with a sleeper cab and a 53 foot trailer, 21.8 m long, 18 wheels, 16,818 triangles. Kind `Semi` in `Traffic.luau`.
- **Where:** slow lane, your side and the oncoming side. Cars now take turns by kind instead of random, so there is always at least one per side. Five went by in a 25 s ride near 300 mph, both sides together. For more or fewer: the `kinds` lists at the top of `Traffic.luau`.
- The trailer comes in the same 4 colors as the box truck (`BOXES`). The old box truck is still there.
- **Fixed too:** the 7 car pictures had lost their "do not tint" layer, so grilles, chrome and trim were plain black. Now they show. Files: `Traffic/exports/fixed/`.
- **Speed:** 25 s ride: average 22.9 ms, median 20.2, worst 1% 59. No errors. (Not the same traffic as the earlier 300 mph test, so don't compare exactly.)
- To undo: roll the place back to version 75.

Uploaded: truck model 81421171473267 (no scripts), trailer picture 135936211314252. **The truck must be credited in the game:** ["Semi Truck" by Burhan3D](https://sketchfab.com/3d-models/0b777f18e4e64173a4a8b69b65023581), CC Attribution. The trailer is our own.
Car paint in use now: Compact 87310061579127, Coupe 127910176741843, Hatchback 138916754323604, Minivan 80443729791936, Sedan 115161844447363, Suv 113282129413040, Wagon 128151536044382.

### Car paint and lamps, first pass (waiting for Cade's feedback)
Place version 75. Astra's "first traffic realism pass". Before and after photos (before is left): `Photos/Paint and Lamps/`. Full answer: `Astra Traffic/Astra Answer.md`.
- **Paint:** every car picture now has the same light gray under the tint, trim and chrome are not tinted (`TintMask`), and paint is smoother than plastic (one roughness picture per car).
- **Lamps:** real lens, reflector and housing with a small lit part, instead of a solid Neon block. One shared picture and one glow picture for all cars. A brake strip is in the picture but not used yet.
- **All numbers:** `BikeConfig.TrafficLook` (colors with their share, lamp glow, headlight colors). Lanes and speeds are still in `BikeConfig.Traffic`.
- **Black car on screen:** roof 70,76,89 (Astra wants 65,70,78). Upper door 24,27,32 (wants 38,42,48). Lower door 16,17,21 (wants 18,20,24). SUV doors 17,18,22, were 7,8,10 at the start.
- **Upper doors are still a bit dark.** A lighter tint makes the roof too light. What is left comes from the world's light, which this pass was not allowed to touch.
- **Softer shadows:** the car pictures have shadows painted in. `SHADING` in `Traffic/cars.py` lifts them. Uploaded files: `Traffic/exports/softer/`.
- The thin light line on the hatchback's back corner is the sky on a panel edge, not the picture.
- **Speed, same traffic, locked at 300 mph for 25 s:** old average 29.4 ms, worst 1% 116. New average 28.6 and 30.6, worst 1% 112 and 143 (two runs). GPU 10.4 both. So no real change.
- To undo: roll the place back to version 69 (70 to 73 are in-between saves, skip them), or 74 for only the darker doors.

Uploaded: lamps model 116923979006829, lamp picture 81041375272252, lamp glow 109395123885454. Same authors and credits as the traffic pack.

| Car | Paint (v75) | Darker paint (v74) | Shine |
|---|---|---|---|
| Compact | 122269907818691 | 103464389336531 | 117756191841279 |
| Coupe | 111857272815237 | 123937163076919 | 140074622670611 |
| Hatchback | 99766515593518 | 85817485204477 | 110536567842986 |
| Minivan | 135452971779535 | 111363626879383 | 84481316696668 |
| Sedan | 117735070432977 | 110786571261602 | 132384648473869 |
| Suv | 108008420014776 | 86898287295302 | 91038223751859 |
| Wagon | 113657862543788 | 77662205165267 | 126792514869346 |

### Easier dodging, normal view 96 (Cade: "the handling feels so good", don't touch it)
Place version 69 (68 is an in-between save, skip it).
- **The lean did not change.** Making the lean faster felt light and fake, and did not feel more responsive. Don't do that again.
- **The path did:** the turn now starts with your key instead of waiting for the heavy lean, and moves further. `MoveLead`, `MoveSpeed`, `MoveHelp` in `BikeConfig.Handling`, used in `BikeSim` `updateLean`.
- Simulated: first 30 cm at 280 mph after 0.40 s (was 0.87). One lane done in 1.2 s (was 2.8). At 100 mph 0.35 s (was 0.65).
- **Normal view is 96** (was 80), with the eyes moved forward to match.
- To undo: roll the place back to version 67.

### Settings page, lit speedometer, less bike blur
Place version 67. Photos and the Astra prompt: `Astra Traffic/`.
- **Settings page:** P opens it. Field of view 60 to 120 (120 is Roblox's limit), normal 96. You keep riding while it's open. Not remembered when you leave the game. Now part of the pause menu.
- **Wider = closer:** your eyes move forward 3.2 mm per degree, so the hands don't fill the view. `WideForward` in `BikeConfig.Camera`.
- **Speedometer:** smears a little when your head shakes (`DashMost` in `BikeConfig.MotionBlur`, 0.007 was unreadable). The light around it changes it, and the sky shows on its glass (`BikeConfig.Dash`).
- **Bike blur down:** `Bike` 4 (was 7), `BikeMost` 0.018 (was 0.032).
- **Black cars are way too black.** Cade said leave it for now, the Astra prompt asks for numbers.
- To undo: roll the place back to version 66.

### Cars, loading screen, come-and-go landmarks
Place version 66. Pictures: `Astra Review/World/Traffic at 302.jpg`, `Passing a Truck.jpg`.
- **Cars:** 9 kinds, 20 going your way and 14 oncoming. Slow lane on the right. They hold their lane and brake behind slower cars and behind you. They streak when you rush past. Code: `Traffic/Traffic.luau`, meshes: `Moto.TrafficMeshes`, numbers: `BikeConfig.Traffic`.
- **Not there yet:** no lane changes.
- **Windmills:** right side only, one at a time as you ride, about 30 to 40 s, then gone about 2 minutes. **Power line:** left side only, never crosses, 80 to 120 s, then gone 35 to 55 s. Both are `TIMES` in `Speed/Landmarks.luau`. They only change on new road ahead, so nothing pops while you stand still.
- **Bike blur:** stronger, 8 copies instead of 6 in `Speed/BikeSmear.luau`. `Bike` and `BikeMost` in `BikeConfig.MotionBlur`.
- **Loading screen:** `ReplicatedFirst.LoadingScreen`. Lane dashes light up, then it fades to a finished world. Gives up after 45 s so nobody gets stuck.
- **Speed:** cars cost about 1 ms per frame at 300 mph (usual frame 18 ms, 17 without cars; worst 1% 48 ms, 44 without). Slower than version 61 even without cars.
- To undo: roll the place back to version 61.

Uploaded: Highway Traffic Pack 95962720832200, made by `Traffic/cars.py`. Badges and plates removed. **All CC Attribution, must be credited in the game:**
- ["Generic passenger car pack" by comrade1280](https://sketchfab.com/3d-models/20f9af9b8a404d5cb022ac6fe87f21f5)
- ["Mercedes Benz Sprinter 2006" by Max-5532](https://sketchfab.com/3d-models/f69de1315bb049c8946d57f6006acd73)
- ["Truck" by roy.gearloft.in](https://sketchfab.com/3d-models/eda924f23ba04cd5b1e5160abf2320fa)

### Real trees, grass, turbines and power lines
Place version 61. Picture: `Astra Review/World/Real Trees and Turbines.jpg`.
- **Trees:** real 3D models from the Blender highway, standing still, about 2,900 pieces. Only close ones rushing past turn into a smeared picture (`NOTICED` in `MotionBlur`). `SmearTint` in `BikeConfig.MotionBlur` matches their color.
- **Sides:** 420 groups of 5 trees make deep woods on both sides (`WOODS` in `HighwayTest`), plus grass clumps and young trees.
- **Ground:** sharp grass, dead leaves and field pictures instead of the smeared brown one. Tints are in `BikeConfig.Ground`. Roblox's own 3D grass blades grow on it (Terrain GrassLength 0.35, was 0.7). Hills are smoother.
- **Turbines and power lines:** `Speed/Landmarks.luau`. Three turbines with turning blades, one line along the left, one crossing the road, per 540 m.
- **Camera:** `Eye` is 0, 1.22, -0.135 (was 0, 1.28, -0.10). **Lens dirt:** Strength 0.14 (was 0.28).
- **Speed:** on Cade's PC at about 290 mph the usual frame is 16 ms and the worst 1% is 33 to 36 ms (was 28 before this). Hiding every tree only changed it to 31, so most of the hitching is older.
- To undo: roll the place back to version 57.

| Upload | Id |
|---|---|
| Highway World Pack (made by `Highway/export_world.py`) | 75933313348151 |
| Land Green, normal | 121606217292660, 127413263134198 |
| Land Forest, normal | 105654214559054, 92087739623500 |
| Land Field, normal | 113862927957109, 125970224663541 |

### Closer camera
Cade wants it like Limitless: eyes closer to the windshield, no gas cap, hands only from about the wrist on. Place version 57. Picture: `Astra Review/Arms Fixed/Closer Camera.jpg`.

| `BikeConfig.Camera` | Old | Now |
|---|---|---|
| Eye | 0, 1.30, -0.03 | 0, 1.28, -0.10 |
| TuckEye | 0, 1.14, -0.10 | 0, 1.14, -0.18 |
| Fov | 82 | 80 |
| FovAtTopSpeed | 20 | 18 |
| BrakePush | 0.055 | 0.025 |

- The last number in `Eye` is the distance to the windshield. Lower = closer. Much closer and the hands leave the view.
- `BrakePush` went down because hard braking pushed the hands out of view.

### Clean sleeves, gloss and lens
Place version 55. Picture: `Astra Review/Arms Fixed/Clean Sleeves and Lens.jpg`.
- **Sleeves:** the old arm model was saved with its wrist folded 62 degrees, so every other pose left a stepped cuff with a spike. The new model is saved straight and is smoother (10,008 triangles per arm, was 2,338). The joint positions at the top of `BikeModel` belong to this model. `ElbowOut` went from 1.1 to 0.7.
- **Gloss:** only the roughness pictures changed. To undo: paint pieces and `body__satin_1` back to 86774905878527 (now 87166416885362), plastic pieces back to 121394529488003 (now 129848439302747).
- **Lens:** `BikeConfig.Lens.Strength` is 0.28, 0 turns it off. Mostly shows against the sky. No lens flare, there is no sun.
- **Reverse optics compensation:** Roblox cannot bend the picture. A wider view at speed stretches the edges a bit like it: `FovAtTopSpeed` is 20, was 13.
- Tested stopped, hard left and right, 292 mph, braking and a tight U-turn, no script errors. Worst 1% of frames was 27 ms with the lens and 28 ms without.

### Arms out (older)
Cade said the fixed arms looked like T-Rex arms. The elbows were folded to about 100 degrees and tucked in. Now the shoulders sit further back, the elbows open to 115 to 136 degrees and flare out about 6 cm more. Place version 53. Picture: `Astra Review/Arms Fixed/Arms Out.jpg`.

| `BikeConfig.Rider` | Old | Now |
|---|---|---|
| ShoulderHeight | 1.075 | 1.10 |
| ShoulderBack | 0.16 | 0.27 |
| ShoulderOut | 0.185 | 0.20 |
| HandTurn | 10 | 12 |
| ElbowOut | 0.18 | 1.1 |

- Put the old numbers back to undo it. `ElbowOut` is the flare.
- Trade: wrists bend 21 to 30 degrees when riding, before about 16. Slow turns with the bars turned far still bend the inner wrist a lot (51 degrees at 15 degrees of bar).
- The faint dome on the horizon in some pictures is the windscreen's top edge, not a hill.

### Arms fixed (older, numbers below are from before Arms out)
The old elbow was 43 cm out to the side, so the hand and forearm disagreed by about 62 degrees even when stopped. Now both shoulders hang from one chest that leans late and turns into the corner, the elbows hang down, and the hand sits 10 degrees turned in on the grip and rolls to follow the forearm. Numbers are in `BikeConfig.Rider`. Same uploaded arms, bike, camera and handling.

| Wrist bend, degrees | Before avg / worst | After avg / worst |
| --- | --- | --- |
| Stopped | 62 / 63 | 16 / 18 |
| Hard left | 63 / 77 | 15 / 19 |
| Side to side flick | 64 / 83 | 16 / 21 |
| Flick at 257 mph | 66 / 80 | 16 / 19 |
| Tucked turn | 73 / 84 | 17 / 20 |
| Hard braking | 64 / 77 | 16 / 19 |
| Slow tight turn | 64 / 75 | 15 / 27 |
| U-turn | 64 / 79 | 15 / 31 |

- Elbows went from up to 50 cm out to about 25 cm. Arm bones never stretch.
- Left over: U-turns briefly pass 25 degrees, a small gap by the thumb shows in a tuck or hard braking, and the sleeves end before the shoulder (only seen from outside).
- Head trail is still 24 in the config. 14 keeps both hands on screen in flicks, 10 feels glued on. Cade picks.
- Real key ride, PC quiet: median 16.7 ms, worst 18.7 ms, no errors. An earlier run hit 42 ms only while another chat was rendering in Blender.

![[Before and After 1.jpg]]
![[Before and After 2.jpg]]

### Other work from the review
Files only, nothing is in the game yet. Each folder has a README with install steps.

| Folder | What | Needs uploads |
| --- | --- | --- |
| `Speed/` | New blur: dashes stay separate, no crosses on posts. Camera numbers for less zoom | No |
| `Sky/` | Photo overcast sky and lighting numbers | 6 images |
| `Road/` | Real asphalt, worn lines, patches, seams | 7 images |
| `Materials/` | Set A: small roughness maps. Set B: new cockpit pieces with corner shadows (`CockpitAtlas.glb`, only on Cade's PC) | A: 4 images. B: 1 model, 7 images |

### Sky and road picks changed (Cade: the first ones look mid)
Measured from the Limitless video: sky is dark blue-gray, about RGB 97,110,135 up top to 130,138,153 low down, with a warm strip on the horizon. Road is pale neutral gray, about 85,88,91, smooth with long streaks. The first set was a white noon sky and a bleached dark asphalt, so do NOT upload `Sky/faces` or `Road/maps/asphalt_*`.
- New picks, both Poly Haven CC0: [Overcast Soil (Pure Sky)](https://polyhaven.com/a/overcast_soil_puresky) tinted blue, and [Clean Asphalt](https://polyhaven.com/a/clean_asphalt).
- Preview is a Blender render, not Roblox. Not baked for the game yet.
- The video also gets a lot from its roadside (trees, barriers, grass, cars) blurring past. Our test road is empty on purpose until Cade says otherwise.

![[Better match.png]]

### Sky and road INSTALLED (2026-12-23, place version 26, waiting for Cade's ride)
- Poly Haven sky, asphalt with color + normal + roughness maps, darker lighting. Ids, values and undo: `Sky/README.md`, `Road/README.md`.
- Dash screen light 0.8 to 0.12 and less blue. It was tinting the tank and glass.
- Ride to about 225 mph with turns: no console errors. Frames: median 16.6, p99 18.2, worst 21.2 ms.
- Next, each needs his OK: one short roadside stretch (guardrail, grass, trees), speed blur, material set.

![[In game 2.jpg]]

### Roadside try 1: rejected (2026-12-23), waiting for Astra
- Cade: not a real road. Three lanes, hay fields and one column of trees. Lighting still a little off too.
- Nothing uploaded or installed. The pieces are fine to reuse: `Roadside/maps` and its two build scripts. Trees: [Fir Tree 01](https://polyhaven.com/a/fir_tree_01), grass: [Withered Grass](https://polyhaven.com/a/withered_grass), both Poly Haven CC0. Bare trees, standing grass and guardrail made by the scripts.
- Prompt and pictures for Astra: `Astra Roadside/`. Design the place first (cross section, land, distance), then build.

![[2 roadside layout from above (Blender).png]]

### Highway design (2026-12-23, Blender only, waiting for Cade's OK)
- Astra's full answer: `Astra Roadside/Astra Answer.md`. We follow it: a made-up central European motorway, late autumn, 4 lanes each way.
- `Highway/layout.py` is the shared map (cross section, land height, woods, bridge). `land.py`, `structures.py` and `woods.py` each build one part, with notes in the matching .md. `preview.py` renders all of it.
- Measured in the rider views: road 80 to 86, 83 to 89, 86 to 92 (video 85, 88, 91). Sky top 102, 112, 134 (target 100, 112, 136). Low sky 137, 145, 157 (target 130, 138, 151).
- Blender scene: 1.01 million triangles, 5,800 objects. Too heavy to copy straight into Roblox, needs merging and trimming. Frame rate untested.
- For the game: outer lane becomes 3.75 m, dashes every 18 m (now 14), and 560 m does not divide by 18, so the ground repeat must change with it. Curves and hills in the road come later.

![[1 woods.png]]
![[4 at the bridge.png]]

### Motion blur test (2026-12-23, in the game, waiting for Cade's ride)
- Highway look approved as the direction by Astra. Blur comes first, then light, lens effects, sunset, tunnel.
- New modules `HighwayTest` and `MotionBlur`, 37 images and 2 models uploaded with Cade's OK. Place version 32. Details, keys and undo: [[60 Games/Motorcycle Prototype/Speed/README|Motion blur]].
- Old ground and blur come back with `Config.World.HighwayTest = false`.

### Look audit (2026-12-23, waiting for Astra's answer)
- After Cade's ride: aggressive blur is the default, 40% less shake going straight (`Effects.StraightShake`), bike and hands blur with head shake (key 5), trees and lines reach 900 m. Place version 34.
- Still open: lighting, arms hang straight down, trees in rows, highway and signs not in the game, puddles after rain.
- Pictures and prompt: `Astra Audit/`.

### Lighting and shadow (2026-12-23, waiting for Cade's OK)
- Milestone 1 from `Astra Audit/Astra Answer.md`. Horizon no longer goes dark, bike sits on the road. No uploads. Place version 38.
- Pictures, numbers and undo: [[60 Games/Motorcycle Prototype/Lighting/README|Lighting]].
- Next in Astra's order, only after Cade's OK: less blur on the bike and hands, then blur strengths per surface, then the Blender highway.

### Fog, bike blur, road edge (2026-12-23, waiting for Cade's ride)
- Cade picked after rain and asked for fog, real blur on the bike and a less perfect road edge. All in, no uploads. Place version 43.
- Next: ragged grass and gravel edge (needs an upload OK), then the Blender highway.

### Mist, land, puddles, wider view (2026-12-23, waiting for Cade's ride)
- From his feedback: sky visible again, uneven drifting mist, wider and slightly higher camera, clearer windshield, land that rises and drops, real puddles, ragged road edge. Place version 50.
- New modules `Mist`, `Land` and folder `Moto.Puddles`. Numbers and undo: [[60 Games/Motorcycle Prototype/Lighting/README|Lighting]].
- Known: more small frame hitches than before. Next: check speed with Valorant closed, then signs and a bridge from the Blender highway (needs an upload OK).

### No water, no map edge (2026-12-23, waiting for Cade's ride)
- Puddle water removed, dark spots kept. Ground and forest now run to the horizon, so you can't see where the map stops. Place version 52. Details: [[60 Games/Motorcycle Prototype/Lighting/README|Lighting]].
- Next: the hitches at high speed.

### Windscreen (2026-12-24, done, version 96)
- Astra round 3, step 1. Cade picked halfway between A and B. [[60 Games/Motorcycle Prototype/Windscreen Test/README|Windscreen test]].
- Next in Astra order: the roadside (done, below).

### Roadside (2026-12-24, version 98. Cade: the grass on the title screen was still flat, fixed below. )
- Astra round 3, step 2. Photo: `Photos/Roadside/Before and after, 213 mph.jpg`.
- **Giant sharp grass gone:** it was Roblox's own terrain grass, `Terrain.Decoration` is now off.
- **By the rail:** a 14 m wide dry strip that smears at speed (`RIGHT` in `HighwayTest`), with thin patchy grass 0.16 to 0.7 m tall (`BLADE_ROWS`). Loose dry clumps start 20 m out.
- **Trees:** blurred firs match the color of the real ones. Bushes mostly stand at the feet of tree groups, with clearings between.
- **Speed:** two 25 s runs at about 285 to 313 mph: average 18.4 and 18.8 ms, worst 1% 37 and 38 ms. Before: 19.0 to 19.9 and 37 to 39. So no slower.
- Uploaded: 4 grass strips, 2 blurred firs. Ids are in `MotionBlur`.
- Known: ground past the strip stays sharp at speed (terrain can't swap pictures). The standing grass is hard to see at speed. Not checked: hard lean next to the rail.
- To undo: version 96.
- Next in Astra order, needs Cade's OK: brake lights and uneven gaps.

### Cruise, fair traffic, brake lights (2026-12-24, version 100, waiting for Cade's ride)
- **Name:** Cade picked "Cruise". It is on the title screen (`Config.Title`). The key tag still says NOT REAL.
- **Hitbox:** leaning made the bike count as up to 0.7 m wider, and car mirrors counted too. At a 45 degree lean a sedan now hits at 1.23 m from its middle, was 1.80 m (exactly the middle of the gap between two cars). `Forgive`, `ForgiveLong`, `LeanReach` in `Config.Crash`.
- **Never 3 in a row:** a car waits behind when two other lanes are taken up ahead (`Row` in `Config.Traffic`). Simulated 6 minutes at 75 and 200 mph: cars in 3 lanes within 20 m went from 32 to 40% of the time to 0.
- **Uneven gaps:** relaxed, normal and impatient drivers (`Drivers`). **Brake lights:** on when a car really slows down (`BrakeGlow` in `Config.TrafficLook`).
- **Title grass:** 900 small 3D clumps where the bike is parked, `TitleScene`. The rest of the road still has the flat picture.
- Check: `Traffic/TrafficCheck.luau`, put it in ServerStorage and call it with the Moto folder, mph, seconds.
- Photos: `Photos/Title screen/Cruise, real grass.jpg`, `Photos/Traffic/Brake lights.jpg`. No script errors. Not run again: the frame time test.
- To undo: version 98.
- Next in Astra order, needs Cade's OK: blinkers, then lane changes.

### Blinkers and lane changes (2026-12-24, version 104, waiting for Cade's ride)
- Cars going your way pass slower ones and sometimes just move over. They blink 1.5 s first, take about 4 s (trucks 6), and trucks stay in the two slow lanes. The other side of the wall doesn't.
- **Fair to you** (`Traffic:clear`): a car only starts when you can't reach it before it's done, even if you speed up. If that changes while it blinks, it calls it off.
- A car that moves over counts as filling two lanes, so the "never 3 in a row" rule still holds.
- Old bug fixed: when the road loops, new cars were placed using out-of-date positions, which could put 3 side by side far ahead.
- Tested: 20 simulated rides, 67 minutes, 60 to 300 mph: 3 lanes blocked within 20 m 0%, cars through each other 0, moved into the rider 0. About 2 lane changes a minute start within 300 m ahead of you. Test: `Traffic/LaneCheck.luau` (put in ServerStorage, call with Moto folder, slowest mph, fastest mph, x, seconds, seed).
- Frame time at 283 to 307 mph: average 20.0 and 20.1 ms, worst 1% 40 and 42 (18.4 and 18.8, 37 and 38 for version 98). An earlier run was slower, but the bike lost speed in it. The lane change code itself costs about 0.05 ms.
- Uploaded: 1 picture, the glow, 78654479314482 (`Traffic/exports/blinker_glow.png`).
- Numbers: `Config.Traffic` (`LaneChanges`, `Blink`, `ChangeTime`, `Restless`: lower = busier), `BlinkColor` in `Config.TrafficLook`. Photos: `Photos/Traffic/`.
- To undo: version 100. For only the lane changes: `LaneChanges = false`.
- Next in Astra order, needs Cade's OK: windows, dirt and headlights on the cars.

### Overpass, signs, headlights, windows (2026-12-24, version 106, waiting for Cade's ride)
- **Why they were gone:** the overpass and sign were only ever made in Blender (`Highway/structures.py`), never put in the game. Nothing was deleted.
- Overpass, green sign over the lanes, and roadside signs (exits, rest area, speed limit). All names are made up. Code: `Moto.Roadside` (`Speed/Roadside.luau`), made from parts, nothing uploaded.
- **How often:** `Config.Roadside`, counted in repeats of the road (540 m). They appear about 1.2 km ahead, never close. A new ride gets other gaps and signs. Never a big sign and a bridge in the same repeat.
- **Headlights:** whiter, with a glow on oncoming cars you see through the fog. `Glare` and `GlareSize` in `Config.TrafficLook`. **Windows:** lighter and less mirror-like, `Glass` and `GlassShine`.
- **Dirt on the cars:** in the game since version 111, see below.
- Tested: 50 s ride, 5 things passed, no script errors. On Cade's laptop 16.7 ms average, worst 1% 17.5, the same with the new things hidden (it is capped at 60 fps, so small costs don't show).
- Photos: `Photos/Overpass and signs/`. To undo: version 104.
- **Next, Cade picks: new scenes.** Astra's plan with all numbers: [[Astra Answer 4]]. Order: Afterglow (sunset), Underpass (tunnel), Canopy (sunny forest), First Snow. Picked under the Ride button.

### Real hill, bridge, road paint (2026-12-24, version 111, waiting for Cade's ride)
Cade: the hill was "like a trapezoid". Astra round 5, both answers: [[Astra Answer 5]], [[Astra Answer 5b]] (the second has the 3 milestones we followed).
- **Hill:** uneven slope that melts into the land, with worn patches, bushes, weeds and a guardrail following the small road down. **Bridge:** stained concrete, girders, bearings, joints, real railing. Model 78037391635300, pieces in `Moto.BridgeMeshes`, code `Moto.Roadside` and `Moto.BridgeGrowth`. Made by `Highway/export_bridge.py`. The plants in `Speed/BridgeGrowth.luau` were thinned to 130 by hand, so don't overwrite that file.
- **Bridge shade:** the painted black shade is gone, you see the road under it.
- **Road:** American paint, yellow by the middle wall and white outside, worn lines, 3 m dashes every 12 m, pavement right up to the wall.
- **Wall and rail:** gray concrete with stains (was beige), zinc steel rail and sign frames (`MotoRail`). Made by `Speed/build_wall.py`.
- **Trees:** new firs, model 136918788608721. The old ones wait in `ServerStorage.OldFirs`, delete once Cade is happy.
- **Cars:** road dirt, dull tires (they had a white outline), fainter blur copies, smaller headlight glow (`Glare` 0.42, `GlareSize` 0.85).
- **Signs:** one arrow per lane, thicker zinc frame, better proportions.
- Pictures: wall 106626356384150, 87952837436926, 92619133898414, 76753452372959. Line 86959530248300. Rail 79090534840055.
- Textures: Poly Haven CC0, listed in `Highway/structures.md`. No Creator Store models. Tires use Roblox's Rubber only for how dull they are, the picture is ours.
- Tested: two rides past the bridge, no script errors or warnings, 16.7 ms average, worst 1% 17.5, same as before (capped at 60 fps). Laptop only, not a phone.
- Photos: `Photos/Bridge and road round 5/`. Before: `Astra Round 5/` 03, 08, 09, 11. **To undo: version 106.**
- **Open, from Astra:** softer contrast and lighter shadows (Cade picks from pictures), more tree shapes, road repairs, more mixed traffic speeds. New scenes on hold (Cade).

### Clean bridge, old road back, no lane changes (2026-12-24, saved right after version 111)
From Cade's ride on version 111. He likes the bridge, the trees and the signs.
- **Bridge:** clean concrete, a few dirt marks only by the middle joint. Shade (ambient occlusion) is baked into the corners of the model by `Highway/export_bridge.py`. Model 105890365507663. Pictures: `Highway/clean_maps.py`.
- **Careful:** Roblox ignores baked corner colors on a part with a SurfaceAppearance. So the wall, beams and edge use the plain `TextureID`, and the slope uses the material `MotoConcrete`.
- **Road:** the old one is back, all white lines and grass by the wall. Cade did not like yellow. The gray wall and zinc rail stayed.
- **Lane changes are off** (`LaneChanges = false`): he wants to swerve without cars moving over. If they ever come back, the blinkers are smaller, dimmer and only seen within 90 m.
- **Less often:** bridges and big signs every 8 to 12 repeats of the road (was 5 to 8), small signs every 4 to 5 (was 2 to 3).
- Tested: ride past the bridge, no errors or warnings, no blinkers, 16.7 ms, worst 1% 17.5. Photos 5 and 6 in `Photos/Bridge and road round 5/`. To undo: version 111. Old concrete: `ServerStorage.OldBridgeConcrete`.
- **Next, Cade picks a scene:** his ideas are a pitch black snowy night with headlights, or a sunset over hilly wheat farms. Astra's plan: [[Astra Answer 4]].

### Sunset Wheat Hills, the plan and pictures (Cade picked it 2026-12-24, built, see below)
Golden wheat farms, low sun, rolling hills beside the same flat road. Plan: [[Astra Wheat Hills Answer]]. The gray map stays as Outskirts.
- Order: 1. one picture from the seat in Blender, 2. a short rideable stretch, 3. speed and repeat test, then farms, dust and the combine.
- **First picture done (2026-12-24):** `Sunset Wheat Hills/1 First look.jpg`, waiting for Cade's opinion. It is a Blender render, not the game. The bike is a real in-game photo laid on top. Nothing in Studio changed.
- Made by `Sunset Wheat Hills/shot.py` (view), `fields.py` (hill shapes and painted fields, reusable for the game) and `add_bike.py`. Sun 19 degrees left of the road, 6 degrees up in the sky photo, light set at 9 degrees. Sky: Poly Haven Qwantani Sunset (Pure Sky), 8k, CC0, not in the repo.
- Learned: real wheat stalks only within about 20 m of the rail, further out they hide the harvest lines. Too much orange makes it look like a desert.
- **Second picture (2026-12-24), from Cade's references:** `3 Second look, riding.jpg` and `4 Second look, stopped.jpg`. Still Blender, nothing in Studio changed. Waiting for his OK to build.
- **What Cade wants:** tall gold grass that sticks up and blows in the wind, golden hour, some lens flare, big orange clouds, trees far off on the left. Two lanes with an empty paved shoulder to ride on, dark road, solid and dashed yellow in the middle, white edges, no walls. This replaces the 4 lane highway from the first picture for this scene only.
- **Numbers:** lanes 3.7 m, asphalt ends 6.3 m from the middle (2.6 m shoulder), grass about 1 to 1.6 m tall, sun 17 degrees left and 6.5 up.
- **Files:** `shot2.py` (scene), `make_sky.py` (repaints a real cloud photo to golden hour, can feed the game's sky), `add_bike2.py` (color, glow, flare, bike). Sky photo Poly Haven Citrus Orchard Road (Pure Sky), tree Poly Haven Jacaranda Tree, both CC0, not in the repo.
- **Open question:** yellow middle lines mean oncoming traffic in the US. One way would need a white dashed line.
- **Hard part in the game:** the grass. The picture uses far more blades than Roblox can draw at 60 fps, so it needs grass cards near the road and a painted field further out. Test that first.

### Sunset Wheat Hills in the game (2026-12-24, version 123, reworked in version 128, see below)
A second map. The **Map** button on the title screen switches between Outskirts and Wheat Hills. Saved, not published. To undo: version 113. Photos: `Photos/Sunset Wheat Hills in the game/`.
- **What's there:** two lane road with oncoming traffic, shoulder, tall grass that sways in gusts, a fence, hills, far trees (more on the left), sun glare, a new sky with thick orange and pink clouds. Going into the grass or an oncoming car is a crash.
- **Code:** `Moto.WheatHills` is the whole map (road, land, grass, blur, glare, title camera, traffic plan). `RideBike` has the MAPS list and `switch()`. Numbers are in `BikeConfig.Config.Wheat`, light in `LightLooks.Wheat`. Copies of the changed scripts are in `Sunset Wheat Hills/`, `Speed/`, `Traffic/` and `Lighting/`.
- **How it works:** land comes in 270 m pieces, 3 per side, in a shuffled order. Grass near you is 384 clumps that move. Above walking speed they fade into smeared pictures. The sun glare goes out when a car covers the sun.
- **Made by** (in `Sunset Wheat Hills/`): `clouds.py` and `sky_faces.py` (sky), `cards.py` (grass and tree pictures), `land.py` (hills, grass models), `smear.py` (blur pictures). What got uploaded is in `game/`.
- **Asset ids:** land model 74778658935451, grass 108170933225667, land pictures R0 94393921876117, R1 138813819256964, R2 77002348535418, L0 87888011105382, L1 134266197878961, L2 73763851305401, blur 136962846742868, 123867403925706, 116218548619070. Trees and sky ids are in the scripts.
- **Learned:** imported models arrive turned around (TURN in the code) and need RenderFidelity Precise. A Beam runs up its picture and puts the top at the bottom. Hills must stay 8 m away from the road or they cover the grass. A roughness map made the grass white.
- **Tested on Cade's laptop:** both maps, switching both ways, pause to title, oncoming crash, respawn, up to 207 mph. No script errors. 16.7 ms, worst 1% between 17.4 and 18.5. Not tested: phone, controller, a long ride.

### Wheat Hills after Astra's audit (2026-12-25, version 128, waiting for Cade's ride)
Her review: [[Astra Wheat Hills Audit]]. Her three jobs are done: roadside, wheat at speed, light. Saved, not published. To undo: version 123. Photos: `Photos/Wheat Hills after Astra's audit/`.
- **Roadside:** gravel and soil with real texture instead of a flat brown strip, 480 plants in 5 uneven rows with dark roots, nothing growing on the asphalt, crooked fence posts with wire.
- **Wheat at speed:** no more orange wall. 6 rows of blurred plants with ragged tops and soft feet. Each standing plant disappears at its own speed (about 13 to 40 mph), so there's no moment where everything switches.
- **Light:** darker grass near the ground, less pink shine on the land, sun shine on the road, long car shadows toward you, clouds with photo detail, a tree left of the road at the start, smaller sun dot that uses the final camera.
- **Learned:** Beams get hidden behind see-through grass pictures that stick out in front of them. So blur rows stay within 4.1 m of the road edge and get ZOffset 2. The long flat woods picture floats on a hill, so on high ground it's a single tree. EnvironmentSpecularScale made the grass milky pink, .35 is fine.
- **Old asset ids above are out of date.** The current ones are in `Moto.WheatHills` and `Moto.WheatMeshes`. Land model 130233332210090.
- **Tested on Cade's laptop:** 0 to 232 mph, crash, respawn, switching maps, a short Outskirts ride. No script errors. 16.7 ms, worst 1% 17.5 (measured just before the last small blur fix). Not tested: phone, controller, a long ride.
- **Left out of her list on purpose:** windscreen (Cade picked it), menu layout, road wear and paint aging, car glass, traffic blur, farms and combine.
- **Still weak:** the soil next to the road is dark and plain at high speed.
- **Cade's ride (2026-12-25):** he doesn't like the road textures, the wheat (flat pictures, he wants real wheat), the sky and clouds, the land, and how the road meets the land. Package for Astra: [[Astra Prompt Wheat 2]] in `Astra Wheat Round 2/`. Two answers: [[Astra Answer Wheat 2]] (saw his references, this one counts) and [[Astra Answer Wheat 2a]] (Cade's own run, without them). Cade said to follow them: first only a 30 m test stretch plus a new sky, then he looks. It is in the game as a third map, **Wheat Test**, only in Studio (version 133, saved, not published), waiting for his ride: [[Wheat Test 30m]]. Cade picked the fire sky and said build it (2026-12-26). **The game's new name is Full Velo** (was Cruise); not changed in the game yet, logos are coming.
- **Full Velo in the game, map page, Wheat Test second pass (2026-12-26, version 139, saved, not published; undo: 133):** logo on the loading and title screens. The Map button opens **Select a map** with a picture per map (`MAPS` in `RideBike`). One-way traffic on both wheat maps, varied wheat, better dirt blur, flares, soft sides, steadier sky: [[Wheat Test 30m]]. Ready for Astra: [[Astra Prompt Wheat 3]]. In Studio the map choice is not remembered, because Studio's API access is off. Waiting for Cade's ride and Astra's answer before the whole map changes.
- **Later:** farms, dust, a combine. The snowy night scene.
- **Outskirts on low graphics (2026-12-26, version 143, saved, not published; undo: 139):** when Roblox lowers the graphics (weak device, busy laptop), the ground turned into dark streaks with bright grass clumps on it. New ground pictures `MotoDry`, `MotoDry2`, `MotoDry3` with the dark blotches evened out (`Speed/build_low.py`), ground a bit lighter, clumps a bit darker. Almost the same on full. Checked at 0 mph and riding on lowest and highest, 60 fps, no errors. Wheat maps still use `MotoGrass`, not changed. Studio's level: Settings > Rendering > Quality Level.
- **Outskirts grass rebuilt (2026-12-26, version 147, saved, not published; undo: 143):** the flat rows of grass pictures are gone, and so are the 900 old clumps at the start (blue, flat bottoms). Now about 3,000 real clumps per 540 m, random and in groups, thick under the rail (`TURF` in `HighwayTest`), and straw, olive and dirt patches on the ground. The strip behind the rail is cut in 18 m pieces: close ones blur, far ones stay sharp. Colors and blur: `TurfTints`, `TurfSmear`, `PatchTint`, `GroundNear` in `BikeConfig`. Made by `Speed/build_turf.py` and `Speed/build_patches.py`. Scans: Poly Haven [Grass Medium 01](https://polyhaven.com/a/grass_medium_01) and [02](https://polyhaven.com/a/grass_medium_02), CC0. **Learned:** rows repeated every 12 m but moved in 4 m steps, so they slid; Roblox's DoubleSided lights the back of a card from below, so the model has its own back faces. Ridden to 217 mph: 60 fps, no script errors, lowest graphics fine. Not tested: phone. The far field is terrain and stays sharp at speed. Photo: `Photos/Outskirts grass before and after.jpg`.
