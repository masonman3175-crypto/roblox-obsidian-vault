# Astra Answer - cars, lamps, blur, traffic

Pasted by Cade on 2026-12-23. Milestone 1 (paint and lamps) is the block at the bottom.

---

bro, i opened all nine pictures in **Astra Traffic**, read the prompt, inspected the actual car textures and went through Claude's traffic, camera and motion blur code.

this is the first version where i think certain screenshots could genuinely fool someone scrolling through a video. particularly **03 and 04**.

but there are still some pretty obvious giveaways.

i couldn't play the [Limitless trailer](https://www.youtube.com/watch?v=fjlrlKsKzKY), and there weren't any additional REFERENCE images in the folder. i'm using your earlier references, the nine new screenshots and real-world visual principles.

# 1. what still looks fake

ranked by how much each issue hurts realism.

| rank | problem | pictures | severity |
|---|---|---|---|
| 1 | taillights look like glowing red plastic blocks | 02, 06, 07 | extreme |
| 2 | black cars absorb almost all light | 02, 06 | extreme |
| 3 | cars lack believable reflections | 06–08 | very high |
| 4 | visible motion blur copies | 03, 05 | very high |
| 5 | cars appear slightly detached from the road | 06–08 | high |
| 6 | road surface looks dry despite the weather | 01–08 | high |
| 7 | extreme camera distortion | 05 | high |
| 8 | perfectly clean, identical-looking vehicles | 06–08 | medium |
| 9 | repeating vegetation and suspiciously uniform fog | 01–05 | medium |
| 10 | speedometer looks slightly like a UI element | 09 | low |

**my three biggest fixes would be car paint, vehicle lighting and motion blur.**

i wouldn't change your global lighting again yet. the environment looks substantially better than the previous version. the cars are now the weakest link.

---

# 2. the black cars

## i found out exactly why they're so dark

i measured pixels from the black and silver hatchbacks in 06 and 07. since they're the same model photographed from essentially the same angle, this is a particularly useful comparison.

| surface | black car RGB | silver car RGB |
|---|---|---|
| roof | 33, 36, 43 | 158, 164, 178 |
| upper door | 12, 13, 17 | 92, 98, 111 |
| lower door | 8, 9, 11 | 25, 27, 32 |
| rear hatch | 16, 13, 15 | 81, 82, 90 |
| side window | 33, 39, 53 | 32, 38, 51 |
| rear window | 93, 100, 115 | 93, 99, 115 |

the black car's doors are nearly completely black. its windows are considerably brighter than its paint.

but there's a second issue.

i opened `Traffic/exports/Suv.png`. **the original SUV texture itself is almost entirely black.**

Claude's texture preparation script identifies painted areas using color saturation. that works on colorful cars, but it misses a lot of the original black paint.

then the traffic script applies another dark tint over that already dark texture.

Roblox confirms that `SurfaceAppearance.Color` multiplies the underlying texture color. [Documentation - Roblox Creator Hub](https://create.roblox.com/docs/art/modeling/surface-appearance?utm_source=chatgpt.com)

that's why changing the global exposure would be the wrong fix.

## what a black car should look like

a black car under overcast skies should have a surprisingly bright roof and hood, darker doors, and a clearly defined lower body.

the clouds create a large, soft reflection across the curved panels.

these would be my approximate **final screenshot color targets** under your existing lighting.

| surface | target RGB |
|---|---|
| roof catching sky | 65, 70, 78 |
| hood catching sky | 70, 75, 83 |
| upper door | 38, 42, 48 |
| middle door | 26, 29, 34 |
| lower door | 18, 20, 24 |
| recessed panel gaps | 9, 10, 12 |
| rubber trim | 14, 15, 17 |

these are artistic calibration targets, not universal measurements of real automotive paint.

the way you preserve the black appearance is by keeping the deepest areas dark while letting the sky brighten the curved surfaces.

## exact paint settings i'd try

first normalize the painted areas of all vehicle textures to approximately the same light neutral base. preserve panel gaps, trim and existing baked shading.

then try these values.

| paint | RGB tint | roughness | metalness |
|---|---|---:|---:|
| black | 52, 55, 60 | 0.24 | 0 |
| charcoal | 76, 80, 86 | 0.27 | 0 |
| dark gray | 103, 108, 115 | 0.29 | 0 |
| silver | 172, 178, 185 | 0.26 | 0 |
| white | 218, 219, 217 | 0.30 | 0 |
| navy blue | 48, 65, 91 | 0.24 | 0 |
| dark red | 119, 38, 38 | 0.26 | 0 |
| beige | 144, 135, 119 | 0.31 | 0 |

these are proposed starting settings assuming normalized textures. test them before committing.

### why zero metalness?

the outer layer of automotive paint is generally a clear coating. metallic flakes underneath contribute to its appearance, but setting the entire vehicle to full metalness produces a different material response.

for a cheap single-layer Roblox approximation, i'd start with dielectric paint and controlled roughness.

Roblox supports roughness, normal and metalness maps through `SurfaceAppearance`. the normalized values above are texture authoring targets. [Documentation - Roblox Creator Hub](https://create.roblox.com/docs/art/modeling/surface-appearance?utm_source=chatgpt.com)

### texture budget

you don't need massive textures for these cars.

| map | resolution |
|---|---|
| existing body color | 1024 × 1024 |
| roughness | 512 × 512 |
| normal | 512 × 512 |
| wheels | 512 × 512 |
| lamp details | 256 × 256 |

reuse maps between paint colors. tinting already supports that efficiently.

i'd prioritize roughness maps over normal maps.

---

# 3. the taillights are killing the realism

honestly, this is the worst individual feature in the entire game right now.

look at 07.

the car itself has some decent geometry and shading, then there are two completely solid, intensely saturated red rectangles attached to it.

i measured the silver car's taillight at approximately **RGB 240, 8, 7** across most of its illuminated area.

there's almost no internal detail.

a real taillight has:

- a dark red surrounding housing
- internal reflectors
- brighter illuminated strips
- darker divisions between sections
- a clear outer cover
- different brightness levels for running and braking

## how i'd build it

keep the existing lamp shape. divide its appearance into three layers.

| component | proposed color | material |
|---|---|---|
| outer housing | 68, 10, 12 | SmoothPlastic |
| red lens | 125, 18, 20 | SmoothPlastic |
| running light strip | 145, 20, 14 | Neon |
| braking strip | 235, 35, 23 | Neon |
| reverse section | 150, 151, 145 | SmoothPlastic |
| active indicator | 245, 130, 18 | Neon |

only illuminate approximately **25–40% of the existing taillight area** during normal driving.

the surrounding housing should remain visible.

these are input values to test. bloom and exposure will affect the final result.

### headlights

picture 08 has a similar problem. four incredibly bright white circles surrounded by a completely dark front end.

| component | proposed setting |
|---|---|
| housing | RGB 50, 53, 58 |
| reflector | RGB 135, 139, 143 |
| daylight running light | RGB 185, 192, 200 |
| modern low beam | RGB 215, 225, 235 |
| older warm headlight | RGB 225, 208, 174 |

vary the color temperature between vehicles.

## how lights should look at different distances

| distance | taillights | headlights |
|---|---|---|
| 5 m | visible lens structure and individual strips | distinguishable housing, glare around brightest areas |
| 50 m | recognizable red shapes with slight glow | small bright clusters |
| 300 m | faint red points partly obscured by fog | muted white points, slightly softened |

don't add real dynamic lights to every vehicle.

for now, use the existing lamp geometry, selective Neon surfaces and inexpensive textures. later, consider actual headlight illumination only for the closest couple of vehicles if profiling allows it.

one more thing. on a wet road, even a subtle red reflection underneath braking cars would look incredible.

---

# 4. everything else about the cars

| component | current problem | fix | importance at 200 mph |
|---|---|---|---|
| glass | extremely dark, completely opaque | add subtle interior silhouettes and varied sky reflections | high |
| tires | very dark with little surface separation | slightly lift sidewall brightness | medium |
| wheels | stationary | spin or simulate rotational blur | medium |
| paint | missing varied roughness | add PBR roughness maps | extreme |
| dirt | every vehicle looks freshly washed | subtle road grime behind wheels and along lower doors | medium |
| truck | large featureless white box | panel seams, dirt gradient, rear-door hardware shading | high |
| panel gaps | occasionally too heavy | soften existing baked black outlines | low |
| interiors | absent | simple dark seats and dashboard silhouettes | medium |
| brake detail | absent | add only if visible through rims | negligible |

## windows

the rear windows in 06 and 07 are actually starting to look pretty convincing because they reflect the sky.

the side windows are considerably worse. they look like pieces of blue-black plastic.

i'd test:

- glass base RGB **30, 36, 44**
- front windshield reflectance **0.18**
- side glass reflectance **0.14**
- rear glass reflectance **0.20**
- subtle baked silhouettes of headrests and seats
- slightly brighter front windows than rear windows

keep them opaque for now. real transparent windows with detailed interiors would add rendering cost and complicate the motion blur copies.

## dirt

especially because you're going for that after-rain appearance, the cars should have some grime.

add it to the existing texture maps.

- lower 20–30 cm of doors
- behind wheel arches
- bottom of rear bumper
- light vertical streaks down truck doors
- faint dirt accumulating around hatch seams

aim for around 5–12% visible color variation.

don't make everything look like it's been off-roading.

---

# 5. do the cars float?

slightly, yeah.

particularly in 06 and 07.

i checked the exported geometry, though, and the hatchback wheels are only approximately **0.38 cm above ground level** in the source measurements.

so the problem is primarily visual.

i found that Claude creates a smoke-textured beam underneath each vehicle that's 3.6 m wide.

the hatchback itself is only 1.74 m wide.

that means its shadow is more than twice the width of its body before accounting for the texture's transparent edges.

the result is a broad patch underneath the vehicle with insufficient darkness exactly where the tires meet the road.

## proposed shadow setup

| element | width | length | peak opacity |
|---|---:|---:|---:|
| main hatchback shadow | 2.0 m | 4.3 m | 26% |
| concentrated underside | 1.55 m | 3.3 m | 38% |
| tire contact | 0.22 m | 0.32 m | 55% |

ideally bake all of this into **one transparent shadow texture per vehicle footprint**, including the four tire contact areas.

that way you can reuse the existing shadow implementation without multiplying the number of parts.

scale it appropriately for the sedan, SUV, van and truck.

## the wet road

this is another area where the current screenshots fall short.

i can see dark damp patches in pictures 01, 02 and 04. they look more like dark stains than water.

wet asphalt needs to catch the brighter sky.

i'd keep the following roughness targets:

- drying asphalt — 0.75
- damp asphalt — 0.48
- saturated asphalt — 0.28
- shallow puddles — 0.10

add occasional broken reflections from the vehicles' lights using a faint, stretched, road-aligned texture beneath the nearest illuminated vehicles.

avoid full mirror reflections.

a tiny amount of tire spray would help enormously once the wet surface looks right. limit it to the nearest few cars, with very low opacity, and only where the road is actually wet.

---

# 6. motion blur

this has improved significantly since the last version.

Claude has replaced that depth-of-field workaround with actual overlapping geometry along the movement direction.

i checked the new code.

- traffic uses four transparent copies.
- the motorcycle uses eight transparent copies.
- the speedometer has its own separate blur.
- close trees transition from 3D geometry to smeared images.

this is a clever workaround, but you can see its limitations now.

| picture | assessment |
|---|---|
| 02 | pretty convincing. motorcycle blur might be slightly excessive around the controls. |
| 03 | the truck has very obvious duplicated vertical edges and rear doors. |
| 04 | best overall motion blur of the set. the trees and road communicate speed well. |
| 05 | too much. individual copies are visible around the ignition, switches and fork caps. |

## the main problem with the truck

in 03, look at the upper-right corner of the trailer.

you can literally count multiple edges.

that's the problem with using transparent copies. when the distance between them gets too large, the illusion falls apart.

### proposed adjustments

| setting | current | test |
|---|---:|---:|
| bike blur strength | 4 | 2.5 |
| maximum bike smear | 0.018 m | 0.011 m |
| bike copies | 8 | test 6 alongside 8 |
| traffic copies | 4 | keep 4 initially |
| traffic blur activation | 45 m | 35 m |
| simulated shutter | 1/60 if still active | 1/80 |

i'd additionally cap vehicle smear based on how far the copies separate **on the screen**.

at 1080p, try keeping adjacent copied edges within approximately 3–5 pixels for recognizable vehicle silhouettes. fade their opacity when that becomes impossible.

also, the transparent copies are currently relatively opaque. the inner two traffic copies each use 38% opacity, and the outer two use 22%.

i'd try:

- inner copies — 22% opacity
- outer copies — 10% opacity

that should retain some directional streaking while reducing the obvious ghost vehicles.

### one important performance issue

transparent overlapping geometry is particularly expensive because Roblox repeatedly renders overlapping pixels. Roblox specifically identifies this as a performance concern. [Documentation - Roblox Creator Hub](https://create.roblox.com/docs/performance-optimization/improve?utm_source=chatgpt.com)

eight copies of detailed gloves and cockpit parts covering half the screen could be costing you considerably more than you'd expect.

i would profile that before adding any new effects.

stills can't establish whether the blur is flickering, whether the wheels look frozen during overtakes, or whether the camera shake is convincing. those need video.

---

# 7. traffic behavior

the mix of vehicles is believable enough for now. i wouldn't spend time sourcing new cars.

the behavior is where i'd invest next.

i checked `Traffic.luau`. currently, the cars are allocated evenly across four lanes, with each lane having a very specific speed range.

| lane | current speed |
|---|---:|
| rightmost | 52–58 mph |
| middle right | 64–72 mph |
| middle left | 74–82 mph |
| leftmost | 86–96 mph |

this gives the road a very organized appearance. eventually it'll feel predictable.

real central European motorway traffic generally favors keeping right and moving left to overtake, with exceptions for denser traffic. [Einzelnorm](https://www.gesetze-im-internet.de/stvo_2013/__2.html?utm_source=chatgpt.com)

### proposed traffic distribution

these are game design values.

| lane | share of traffic | desired speeds |
|---|---:|---:|
| rightmost | 35% | 50–68 mph |
| middle right | 30% | 58–80 mph |
| middle left | 23% | 68–94 mph |
| leftmost | 12% | 78–110 mph |

overlapping speeds are important. they give cars reasons to overtake one another.

### proposed color distribution

European automotive color reports support a predominantly neutral palette, with gray, black and white particularly prominent. [basf.com](https://www.basf.com/global/en/media/news-releases/2026/01/p-26-Coat01?utm_source=chatgpt.com)

i'd use:

| color | frequency |
|---|---:|
| gray and charcoal | 28% |
| black | 20% |
| white | 20% |
| silver | 15% |
| blue | 9% |
| red | 4% |
| beige, green and other muted colors | 4% |

### what makes traffic feel alive

ranked in order:

1. **actual brake lights.** cars already slow down. connect that to their lights.
2. **unequal gaps.** create groups of several vehicles followed by stretches of open road.
3. **lane changes.** vehicles should overtake slower traffic and eventually return right.
4. **blinkers.** activate before lane changes.
5. **slight variation within lanes.** very slow shifts of 5–15 cm.
6. **occasional reactions to approaching vehicles.** keep these subtle and infrequent.

don't make every car magically clear the way for the motorcycle. that would feel scripted immediately.

---

# 8. the wide view

picture 05 is where it starts looking like a game again.

the hands are stretched, the cockpit has become tiny, the sky dominates the image and the road looks absurdly long.

i found the setting in your project notes. the current slider allows **60–120° vertical FOV**, with a default of 80°.

120° vertical is ridiculous for the photographic look you're targeting.

Roblox supports that value, but on a 16:9 screen, 120° vertical corresponds to approximately 144° horizontal with standard perspective projection. [Documentation - Roblox Creator Hub](https://create.roblox.com/docs/workspace/camera?utm_source=chatgpt.com)

a GoPro can capture an extremely wide scene using different lens projections. Roblox's normal perspective camera stretches the edges differently.

### my recommendation

| setting | proposed value |
|---|---:|
| minimum vertical FOV | 65° |
| default | 78° |
| recommended wide | 86° |
| maximum final vertical FOV | 96° |
| additional speed widening | 4–6° |
| forward compensation | 1.5 mm per additional degree |

clamp the **final** FOV after adding the speed effect.

currently the forward compensation is 3.2 mm per degree. going from 80° to 120° therefore moves the camera forward by 12.8 cm.

that's a substantial change to the rider's physical position just for adjusting their field of view.

i'd tone that down considerably.

---

# 9. the speedometer

picture 09 is actually good.

i wouldn't redesign it.

the curved tachometer, gear indicator, temperature, clock and riding mode all make sense visually.

the main weakness is that the rectangular display appears slightly pasted onto the physical housing.

i measured the display in picture 09.

- upper background — RGB 29, 33, 43
- lower background — RGB 0, 1, 4
- white speed digit — approximately RGB 215, 218, 225

the existing brightness of the white text is pretty reasonable.

### what i'd improve

- inset the screen physically by approximately 2–3 mm.
- give the visible display corners a subtle radius that matches its housing.
- reduce the size of the gear indicator box by approximately 8%.
- enlarge the speed numerals by approximately 10%.
- slightly brighten the inactive RPM bars.
- lift the darkest display background toward RGB 7, 9, 13.
- retain the soft reflection across the upper glass.
- let the reflection change with the motorcycle's angle.
- make sure the clock and temperatures actually update eventually.

the dash in 02–04 reads convincingly from the rider's position.

don't make it brighter just because the close-up looks dark.

---

# 10. performance and build order

i found something concerning in the project notes.

the last recorded traffic performance test says:

| measurement | result |
|---|---:|
| usual frame without traffic | 17 ms |
| usual frame with traffic | 18 ms |
| worst 1% without traffic | 44 ms |
| worst 1% with traffic | 48 ms |
| 60 fps budget | 16.67 ms |

18 ms corresponds to roughly 56 fps. the worst frames are substantially slower.

**you're already over budget.**

these are the project's previous measurements. i haven't independently benchmarked the current Studio version.

i'd approach improvements in this order.

| order | change | visual improvement | expected performance cost |
|---:|---|---|---|
| 1 | fix black paint and SUV texture | extreme | negligible |
| 2 | redesign taillight surfaces | extreme | negligible–low |
| 3 | reduce obvious motion blur copies | very high | potential savings |
| 4 | improve contact shadows with one shared texture | high | negligible |
| 5 | add vehicle roughness maps | very high | low, additional texture memory |
| 6 | correct the widest FOV | high | negligible |
| 7 | connect brake lights to deceleration | high | negligible |
| 8 | improve wet asphalt | very high | low–medium |
| 9 | improve traffic behavior | high | low CPU cost if implemented efficiently |
| 10 | add wheel rotation | medium | low–medium |
| 11 | add localized spray and light reflections | high | medium |
| 12 | polish speedometer | low | negligible |

the performance costs are estimates. Claude should use the Roblox MicroProfiler to measure actual CPU and rendering costs separately. [Documentation - Roblox Creator Hub](https://create.roblox.com/docs/performance-optimization/microprofiler?utm_source=chatgpt.com)

## what i'd absolutely keep

- the weather and cloud colors
- the new atmospheric depth
- the grassy roadside
- the transmission towers
- the matte black tank
- the glove textures
- the red strap
- the small dashboard
- the camera lean in 04

the difference between this and the original empty baseplate is massive. i would resist the temptation to keep rebuilding everything when a few specific issues are responsible for most of the remaining artificial appearance.

# paste this into Claude Code

```text
MOTORCYCLE PROTOTYPE — FIRST TRAFFIC REALISM PASS. Read the current START HERE note, Astra Traffic prompt and all nine screenshots, Traffic/Traffic.luau, Traffic/cars.py and the actual exported vehicle textures. Work only on vehicle paint and lamp appearance for this milestone. Preserve an exact reversible baseline. Do not change global lighting, weather, motorcycle, handling, camera, FOV, traffic behavior, road, motion blur or speedometer. The black hatchback in 06 has measured upper-door RGB 12,13,17 and lower-door RGB 8,9,11, making it almost a silhouette. The SUV texture itself is nearly black before tinting because the repaint function identifies paint by saturation and misses originally black paint. Fix that at the source by identifying the actual painted UV regions and normalizing them to the same light neutral base as the other cars while preserving panel shading, gaps, trim and chrome. Inspect every vehicle texture for similar problems. SurfaceAppearance.Color multiplies the existing color map, so account for this. Test these initial RGB paint tints on normalized textures: black 52,55,60, charcoal 76,80,86, gray 103,108,115, silver 172,178,185, white 218,219,217, navy 48,65,91, dark red 119,38,38 and beige 144,135,119. Keep vehicle colors and existing traffic distribution independently configurable. Aim for the black car's final rendered roof around RGB 65,70,78, upper doors around 38,42,48 and lower doors around 18,20,24 under the existing overcast lighting. Treat these as visual targets and tune by comparing actual screenshots. Test a shared 512x512 roughness map for the existing car body materials, starting around 0.24 for black paint, 0.27 for gray, 0.26 for silver, 0.30 for white and 0.55–0.75 for plastic trim, with painted surface metalness 0. Use existing UVs and inexpensive shared textures wherever possible. Verify current Roblox material support and do not assume a numeric roughness property exists. For taillights, replace the fully glowing red blocks with dark red housings RGB 68,10,12, red lenses RGB 125,18,20 and narrower illuminated running strips starting at Neon RGB 145,20,14 covering approximately 25–40% of the existing lamp area. Prepare brighter brake-light sections RGB 235,35,23 for future behavior without implementing new traffic AI yet. Headlights should have visible dark housings and silver reflectors with smaller illuminated areas, using RGB 215,225,235 for modern lights and 225,208,174 for older warm lights. Reduce excessive red and white glow through local lamp changes only. Do not add dynamic lights, global post-processing, vehicle interiors or extra transparent layers. Preserve the 20,000 triangle per-mesh ceiling and existing asset attribution requirements. Ask before any new asset uploads. Compare the original and improved black, silver, white, blue and red vehicles from identical camera positions, including the SUV, rear and front close-ups equivalent to 06–08, following a black vehicle at 229 mph equivalent to 02, and passing a truck equivalent to 03. Show matching side-by-side screenshots at approximately 5 m, 50 m and 300 m. Profile a repeatable 300 mph run with identical traffic before and after, report average and worst 1% frame times and any rendering cost increase. The previous baseline was already approximately 18 ms per frame, so prioritize cheap improvements and reusable textures. Keep all tuning values together with plain-English comments. Stop after vehicle paint and lamps, show me the comparison images and measurements, and wait for my feedback before working on motion blur, shadows, wet roads or anything else.
```
