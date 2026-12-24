# Astra Answer - motion blur, light and lens (2026-12-23)

okay, now that i've seen all 11 images, i have a much better idea of what you're going for.

**the environment design is substantially better this time.** i wouldn't scrap it. screenshot 3, approaching the overpass with the blue sign and wind turbine, is especially convincing geographically.

but there's still a pretty significant difference between your renders and the references. and i think most of that difference comes from **how the world is being photographed**, followed by lighting, movement and environmental detail.

i also went through claude's new highway generation files, the actual motion blur code and current roblox rendering documentation.

# 1. the biggest remaining problems

| problem | severity | difficulty |
|---|---|---|
| missing convincing directional motion blur | 10/10 | hard |
| everything receives similar lighting | 9/10 | medium |
| camera looks digitally perfect | 8/10 | medium |
| road is still completely straight and level | 8/10 | hard |
| vegetation lacks natural density changes | 7/10 | medium |
| motorcycle lacks environmental reflections | 7/10 | medium |
| road surface is too visually uniform | 6/10 | medium |
| windscreen looks like tinted plastic geometry | 6/10 | medium |
| limited environmental storytelling | 5/10 | medium |
| individual model detail | 3/10 | easy |

these are my artistic ratings.

i'd stop increasing the polygon count for now. the new Blender scene already contains approximately **1.01 million triangles and 5,800 objects**, according to your project notes.

you have bigger problems to solve than geometry.

# 2. feedback on your six renders

## image 1 — wooded highway

this is a much more believable roadside than the previous attempt.

the retaining barrier, uneven banks and different vegetation on each side help considerably.

what still looks artificial:

- the trees on the left form a very consistent dark mass.
- the right embankment has scattered clumps of vegetation that look individually placed.
- the forest floor and upper parts of the trees have insufficient brightness separation.
- there's no variation in illumination across the road.
- the motorway continues perfectly straight into the horizon.

i'd introduce sections where the vegetation gets significantly closer to the road, followed by occasional clearings.

the density changes should happen in large groups.

## image 2 — open farmland

probably the most convincing background.

the wind turbines and electricity infrastructure give the environment scale. definitely keep those.

however:

- the fields look slightly lifeless.
- the distant land is excessively flat.
- the grass around the barrier lacks color variation.
- the road itself occupies an enormous amount of relatively featureless screen space.

add subtle agricultural rows, distant hedgerows, isolated farm buildings and changes in elevation.

nothing elaborate. even a few white industrial buildings 400 meters away would help.

## image 3 — approaching the bridge

**this is the strongest render.**

i'd use this as your primary testing location going forward because it contains nearby objects, medium-distance infrastructure and distant scenery simultaneously.

the biggest improvement would be giving the bridge more visual presence through lighting.

also, the sign feels slightly small and understated from this perspective. i'd test increasing its dimensions by approximately 15–20%, then compare.

## image 4 — underneath the bridge

this is where the lighting limitations become particularly obvious.

the underside of the bridge is dark, but the road leading underneath it doesn't experience enough of a visible lighting transition.

a real rider approaching an overpass would experience:

- the foreground progressively entering shadow.
- less environmental illumination on the motorcycle.
- a brighter opening visible beyond the bridge.
- a brief change in exposure.
- changing reflections across the windscreen and tank.

that's a major opportunity for realism.

## images 5 and 6 — overhead

the actual layout is dramatically better.

the woodland boundaries are irregular, the fields have different shapes, and there's finally a believable relationship between the road and surrounding landscape.

the main issue that remains is the field boundaries. some look like clean geometric polygons separated by perfectly uniform strips of ground.

add hedgerows, drainage channels, tractor paths and occasional irregular boundaries.

but honestly, don't spend much time polishing these aerial views. nobody's going to see them from the motorcycle.

# 3. what your references are doing differently

this is where i think we should change the artistic direction slightly.

## reference 7 — orange sunset highway

this is probably the most commercially appealing reference.

what makes it work:

- extremely bright sky.
- very dark motorcycle silhouette.
- warm highlights along metal edges.
- orange light reflected in the windscreen.
- distant vehicles separated by bright highlights.
- significant peripheral motion blur.
- strong color separation between the environment and cockpit.

your current renders are composed almost entirely of neighboring shades of gray.

the reference has a much larger range of brightness and color.

i would absolutely make a sunset preset for your current motorway.

## reference 8 — woodland road

this is the most important reference for motion blur.

look at how differently the image behaves at different depths.

- the nearby trees are almost unrecognizable.
- the road markings stretch outward.
- the distant road remains relatively readable.
- the cockpit remains comparatively defined.
- sunlight creates alternating patches of brightness across the road.

that last point is huge.

**moving through shadows creates an additional sensation of speed.**

your current overcast weather removes much of that effect because the entire motorway is illuminated relatively evenly.

## reference 9 — city at golden hour

this is probably my favorite direction for a second environment.

the composition works exceptionally well because there are multiple layers of infrastructure:

- a concrete median.
- another elevated highway.
- streetlights.
- distant office buildings.
- warm sunlight hitting the buildings.
- a comparatively dark road.
- subtle imperfections on the camera lens.

the environment doesn't need hundreds of unique skyscrapers. you could achieve a similar composition with a surprisingly small collection of modular buildings and interchanges.

## reference 10 — covered expressway

this is the one i'd prioritize after the existing highway.

it's particularly suitable for roblox because you have substantial control over what the player can see and how the scene is illuminated.

the red lighting in the reference is especially effective because it interacts with the motorcycle itself.

the gloves, tank, handlebars, windscreen and road all receive the same red illumination.

that's what makes the motorcycle feel physically present inside the world.

## reference 11 — blue hour highway

the strongest aspect is the contrast between:

- the bright twilight sky.
- almost completely black vegetation.
- cool blue asphalt.
- glowing red lights.
- heavily blurred vehicles.

this is a good example of how dramatically lighting can change the perceived quality of otherwise relatively simple scenery.

# 4. lighting — i'd build different times of day

i wouldn't commit the entire game to overcast weather.

i'd eventually have five distinct lighting profiles using the same underlying map.

| preset | atmosphere | visual signature |
|---|---|---|
| overcast | cold late autumn | muted colors, soft shadows, distant haze |
| golden hour | late afternoon | golden highlights, long shadows |
| sunset | dramatic evening | orange sky, dark foreground, warm reflections |
| blue hour | immediately after sunset | purple-blue sky, silhouetted surroundings |
| night | illuminated motorway | headlights, tunnel lights, signs and reflections |

you could make the same motorway feel like several different maps this way.

### what i would test in roblox

your existing lighting configuration already uses Realistic lighting, environmental reflections and a photographic sky.

that's a good starting point.

these would be my experimental presets, with the understanding that each needs a matching skybox and actual Studio testing.

| setting | overcast | golden hour | blue hour |
|---|---:|---:|---:|
| Brightness | 1.75 | 2.5 | 0.8 |
| ExposureCompensation | -0.2 | -0.3 | -0.15 |
| ShadowSoftness | 0.85 | 0.35 | 0.7 |
| EnvironmentDiffuseScale | 0.8 | 0.65 | 0.65 |
| EnvironmentSpecularScale | 1 | 1 | 1 |
| Atmosphere Density | 0.26 | 0.28 | 0.32 |
| Atmosphere Haze | 1.3 | 1.8 | 1.4 |
| Atmosphere Glare | 0 | 0.25 | 0 |
| Contrast | 0.06 | 0.09 | 0.07 |
| Saturation | -0.08 | 0.03 | -0.06 |

these are artistic starting values, not verified recipes.

one issue i found in your Blender setup is that it uses different lighting for the visible sky and the light illuminating the world. it also simulates atmospheric fading inside certain materials.

roblox won't automatically reproduce those Blender results when you import everything.

expect to rebuild the lighting balance inside Studio.

# 5. the lens effects you're talking about

yeah, i know exactly what you mean.

there are several different effects that people commonly group together as lens flare.

| effect | what it looks like | should we use it? |
|---|---|---|
| lens flare | colored optical reflections from bright light | yes |
| lens dirt | dust becoming visible when illuminated | absolutely |
| lens ghosts | translucent circles and polygons extending away from light sources | yes, sparingly |
| bokeh | soft circles from out-of-focus light sources | situationally |
| halation | soft light bleeding around bright highlights | yes |
| veiling glare | washed-out contrast near a bright light | yes |
| visor contamination | tiny bugs, dust and dried droplets | yes |
| chromatic aberration | colored fringes around edges | probably skip |
| film grain | subtle sensor noise | optional |

the dark dots near the top of reference 9 look especially similar to **out-of-focus lens or visor contamination**.

that's what i'd ask claude to research visually.

## how to make it in roblox

roblox provides native bloom and sun-ray effects. it also supports projecting world positions onto the screen, raycasting for visibility and displaying transparent image assets. developers have already built custom lens-flare systems using roblox's available capabilities. [Documentation - Roblox Creator Hub](https://create.roblox.com/docs/reference/engine/classes/SunRaysEffect)

i'd build a small custom optical effects system.

### layer 1 — lens dirt

create a high-resolution transparent texture containing:

- a handful of extremely soft dark spots.
- tiny dust particles.
- faint circular imperfections.
- one or two subtle dried droplet marks.
- irregular transparent smudges.

keep it fixed relative to the screen.

initial opacity targets:

- ordinary riding — 1–3%.
- facing bright sunlight — 5–9%.
- passing underneath a bridge — almost invisible.

don't have random dirt constantly spawning or moving around the screen.

### layer 2 — dynamic lens flare

calculate where the sun appears on screen.

when it's visible:

- add a soft warm glow around it.
- position a few subtle optical ghosts along the line between the sun and screen center.
- increase the visibility of lens dirt near the light.
- fade the effect when looking away.
- reduce it immediately when an obstacle blocks the sun.

a photographic skybox requires special attention here. the position of the sun in the sky image needs to agree with the actual simulated sunlight direction.

otherwise the flare will appear in the wrong place.

### layer 3 — windscreen imperfections

these should be attached to the windscreen itself.

- a couple of extremely fine scratches.
- very faint cleaning marks.
- subtle edge reflections.
- dust near the lower mounting areas.

when the motorcycle leans, these imperfections move with the motorcycle. the helmet-camera dirt remains stationary relative to the screen.

that distinction will help sell the illusion of two separate physical surfaces.

### layer 4 — exposure adaptation

i'd simulate a restrained camera exposure response when entering tunnels and passing underneath bridges.

test:

- entering darkness — 0.25–0.5 seconds to brighten.
- leaving darkness — 0.15–0.35 seconds to settle.
- maximum adjustment — roughly 0.3–0.7 exposure stops initially.

use designated lighting regions or known environmental conditions to drive this.

i haven't verified a supported runtime API for reading the actual rendered image's average luminance continuously, so don't depend on one.

# 6. motion blur — the actual research

this is the part i spent the most time investigating.

unfortunately, roblox still doesn't document a native directional motion blur effect comparable to Unreal's.

the standard BlurEffect applies a Gaussian blur across the rendered world. DepthOfFieldEffect blurs according to focus distance. neither produces the directional movement visible in your references. developers were still requesting native motion blur in 2026. [Documentation - Roblox Creator Hub](https://create.roblox.com/docs/reference/engine/classes/BlurEffect)

but i think there's a considerably better solution available for your particular game than the usual roblox blur scripts.

## first, what claude already did

i read your actual `SpeedBlur.luau`.

it's already doing something fairly intelligent.

it:

- calculates how far the motorcycle travels during a simulated shutter exposure.
- stretches lane markings with beams.
- reduces their opacity as they stretch.
- calculates how quickly roadside posts move across the player's view.
- stretches those posts accordingly.

the fundamental idea is sound.

**the problem is that it only handles a tiny percentage of the environment.**

the trees, guardrails, asphalt, grass, median, bridge and signs are still being rendered as crisp individual objects.

in your reference footage, practically everything near the road participates in the motion blur.

that's the missing piece.

## the methods i investigated

| technique | realism potential | performance | verdict |
|---|---|---|---|
| native BlurEffect | low | inexpensive | reject |
| native depth of field | low for speed | moderate | reject for this purpose |
| camera velocity blur scripts | low | inexpensive | reject |
| transparent copies of previous frames | potentially medium | uncertain and potentially expensive | experimental only |
| duplicating moving objects | medium | expensive | selective use |
| stretching geometry | high for simple objects | good when controlled | use |
| directionally pre-blurred textures | high for roadside surfaces | good when optimized | use |
| velocity-based object replacement | high for vegetation | promising | prototype |
| custom full-screen velocity shader | excellent | unavailable through documented standard APIs | unavailable |
| combined object and texture approach | highest practical potential | requires profiling | recommended |

traditional high-quality postprocessing motion blur uses information about pixel movement, scene depth and previous camera transforms. roblox doesn't expose an equivalent general-purpose rendering pipeline to ordinary Luau developers in the documentation i found. [NVIDIA Developer](https://developer.nvidia.com/gpugems/gpugems3/part-iv-image-effects/chapter-27-motion-blur-post-processing-effect)

## what i think you should actually build

### A. directional asphalt blur

this is a legitimate rendering technique used for fast-moving road detail. i found a technical article by graphics programmer Shawn Hargreaves describing the exact problem of road textures appearing noisy or moving backward at high speeds. [shawnhargreaves.com](https://shawnhargreaves.com/detail_blur/detail_blur.html)

take your existing asphalt scan.

generate multiple versions of its fine surface detail offline:

| version | simulated exposure travel |
|---|---:|
| sharp | 0 m |
| very light | 0.1 m |
| light | 0.25 m |
| medium | 0.5 m |
| strong | 1 m |
| extreme | 2 m |

these textures should be blurred specifically along the road's direction, with seamless wrapping.

preserve:

- large patches.
- broad color variations.
- longitudinal tire wear.
- major pavement repairs.

blur the high-frequency detail:

- individual stones.
- asphalt grain.
- tiny pits.
- fine surface imperfections.

also reduce the strength of fine normal-map detail as speed increases. otherwise the surface can still sparkle despite the color map being blurred.

use preconfigured material variants and test transitions between them. avoid changing large texture properties every frame.

### B. guardrail blur

this is one of the most important effects.

your existing guardrail has support posts every 2 meters.

at 60 fps:

| speed | movement per frame |
|---|---:|
| 60 mph | 0.45 m |
| 134 mph | 1.00 m |
| 200 mph | 1.49 m |
| 268 mph | 2.00 m |
| 315 mph | 2.35 m |

at approximately 268 mph, you move one entire guardrail-post interval every frame.

this can produce temporal aliasing, where the repeating posts appear frozen or move backward.

my solution:

- keep the continuous metal rail as real geometry.
- keep individual supports visible when moving slowly.
- create a second representation of the supports using a directionally blurred texture on a thin strip behind the rail.
- transition toward that representation when the posts are moving rapidly across the player's view.
- preserve the original brightness and approximate coverage of the posts.

this is particularly well suited to your game because guardrails occupy a predictable position relative to the road.

### C. vegetation blur

this is where i think you can get closest to reference 8.

you already have tree and bush texture atlases.

generate directionally blurred versions of the nearest vegetation assets.

for each nearby group, estimate its movement across the screen.

use that to select between:

- sharp vegetation.
- lightly blurred vegetation.
- strongly blurred vegetation.

the important part is calculating how fast that specific object moves through the player's view.

**don't use motorcycle speed alone.**

a tree directly ahead, a tree 15 m to the side and a tree 500 m away should have completely different apparent motion.

for camera-facing cards, the blur should also roughly align with the projected movement direction. a horizontal-only blur will become incorrect near the upper corners and during aggressive lean.

for close bushes and grass, test stretching the card geometry slightly along the direction of travel while using the blurred texture.

keep distant forest silhouettes sharp.

### D. improve the existing beam system

roblox beams already support attachment positioning, texture mapping, width and transparency sequences. [Documentation - Roblox Creator Hub](https://create.roblox.com/docs/effects/beams)

extend claude's current method to:

- small roadside reflectors.
- median reflectors.
- fence posts.
- narrow vertical structures.
- illuminated tunnel fixtures.
- future vehicle headlights and taillights.

don't attempt to reproduce an entire tree or building through beams. use beams for narrow features where the approximation is convincing.

### E. calculate actual screen movement

this is the biggest mathematical improvement i'd make to claude's system.

track an object's projected position using the previous and current camera transforms.

then calculate:

\[
\text{blur length in pixels}
=
\frac{\text{screen displacement}}{\Delta t}
\times \text{exposure time}
\]

this accounts for:

- forward movement.
- leaning.
- looking sideways.
- camera rotation.
- differences in object distance.
- changes in frame rate.

for approximately 60 fps, i'd test these shutter profiles:

| mode | exposure time |
|---|---:|
| off | 0 |
| subtle | 1/240 s |
| natural | 1/120 s |
| cinematic | 1/80 s |
| aggressive | 1/60 s |

at 200 mph, cinematic mode represents roughly 1.12 m of travel during the exposure.

use the projected motion to decide how much each supported object should blur. this calculation alone doesn't grant access to individual screen pixels, so each object type still needs its own rendering solution.

## what about capturing the screen every frame?

i investigated that too.

roblox has CaptureService, and it also has Studio-specific screenshot capabilities. the latter require plugin permissions and aren't available in published experiences. the documented runtime capture APIs aren't a general-purpose, low-latency framebuffer processing system. [Documentation - Roblox Creator Hub](https://create.roblox.com/docs/reference/engine/classes/CaptureService)

i wouldn't build the game around that idea.

even if you got a previous-frame overlay working, you'd probably introduce ghosting across the motorcycle, hands and dashboard, along with uncertain performance.

# 7. the maps i'd eventually make

i'd keep them within the same fictional region so they feel connected.

| map | atmosphere | main visual attraction |
|---|---|---|
| **outskirts** | cold overcast | current motorway, forests and turbines |
| **afterglow** | orange sunset | long shadows, warm reflections and farmland |
| **interchange** | golden hour | elevated city highways and office buildings |
| **underpass** | night | illuminated concrete tunnels and red light spill |
| **blue hour** | twilight | dark forests, distant silhouettes and glowing traffic |
| **canopy** | bright afternoon | dense woodland, alternating sunlight and shadows |

my personal favorite would be a connected route where you start outside the city at sunset, approach increasingly dense infrastructure, pass through a long covered expressway and emerge into a city at blue hour.

that would give a single ride a sense of progression.

but i'd build the current environment properly first.

# 8. how realistic is this actually achievable in roblox?

| feature | feasibility |
|---|---|
| current highway composition | high |
| current terrain and vegetation appearance | high with optimization |
| photographic skies | high |
| sunset lighting | high |
| tunnel lighting | high |
| lens dirt and optical ghosts | high |
| convincing cockpit illumination | high |
| directionally blurred road markings | high |
| blurred vegetation and guardrails | medium, needs testing |
| physically accurate full-scene motion blur | low with current documented APIs |
| exact Unreal-level lighting | unrealistic |
| convincing compressed first-person gameplay clips | achievable target |

the biggest performance concern is actually the vegetation.

i found **45,594 vegetation cards** in the new Blender project notes. roblox specifically warns about excessive transparency overdraw, where overlapping transparent surfaces force the same pixels to be rendered repeatedly. [Documentation - Roblox Creator Hub](https://create.roblox.com/docs/performance-optimization/improve)

that's where i'd expect the first serious optimization problems.

# 9. what i'd have claude do next

in this order:

1. keep the approved highway design.
2. create a small performance-friendly Studio test stretch.
3. develop the new motion blur system.
4. improve the existing overcast lighting.
5. implement camera and lens effects.
6. test sunset on the exact same motorway.
7. build a short experimental tunnel.

don't have it build six different maps immediately.

# 10. prompt for claude code

```text
# Motorcycle Prototype — Environmental Realism and Motion Blur R&D

Read the current Motorcycle Prototype START HERE note, Highway folder documentation and the following existing files before editing anything:

- Highway/layout.py
- Highway/kit.py
- Highway/preview.py
- Highway/land.py
- Highway/woods.py
- Highway/structures.py
- Speed/SpeedBlur.luau
- Speed/README.md
- Sky/Lighting.luau
- Road/README.md

Inspect the current live motorcycle implementation in Roblox Studio.

The new 600 m Blender highway design is approved as the visual direction. Do not scrap it or replace the environment concept.

Our next priority is making the experience look like actual high-speed action-camera footage.

## Reference images

I am providing six Blender renders and five visual references.

The references demonstrate:

- A warm orange sunset motorway.
- A bright woodland road with strong directional peripheral motion blur.
- An urban elevated motorway at golden hour with subtle lens contamination.
- A dark covered expressway with red environmental illumination.
- A twilight motorway with dark vegetation and strong movement streaking.

Inspect every image directly.

Use their photographic qualities and visual principles as inspiration for our original game.

The current project remains our fictional central European motorway.

Do not change the motorcycle, rider, handling, controls or approved visual identity during this task.

## Main finding

The existing environment is sufficiently detailed to proceed.

The largest remaining problems are:

1. Insufficient directional motion blur outside lane markings and reflector posts.
2. Uniform environmental lighting.
3. Lack of physical camera characteristics.
4. Lack of changing illumination on the cockpit.
5. Repetitive roadside details and temporal aliasing at speed.

Investigate these problems systematically.

## Phase 1 — Research and technical feasibility

Do this first.

Research current official Roblox documentation and relevant Roblox developer discussions concerning:

- Directional motion blur.
- Geometry-based motion blur.
- Texture-based motion blur.
- Temporal aliasing.
- Beam-based stretching.
- Camera projection and screen-space velocity.
- MaterialVariant switching.
- Transparent vegetation rendering.
- Lens flare and lens dirt.
- Dynamic environmental lighting.
- Runtime rendering and performance limitations.

Read this technical reference:

https://shawnhargreaves.com/detail_blur/detail_blur.html

Also review:

https://developer.nvidia.com/gpugems/gpugems3/part-iv-image-effects/chapter-27-motion-blur-post-processing-effect

The rendering APIs in these articles may not exist in Roblox. Extract the transferable principles.

Do not invent custom shader access, framebuffer access, motion-vector buffers or unsupported Roblox features.

Identify which methods are possible in a published Roblox experience, which require experimentation and which are impossible with currently documented APIs.

Do not install third-party scripts.

## Phase 2 — Build a controlled motion blur test

Use a small section of the approved road environment.

Include:

- Existing asphalt.
- Lane markings.
- Median barrier.
- Existing steel guardrail.
- Guardrail support posts.
- Reflectors.
- Grass.
- Several bushes.
- Several nearby trees.
- Distant treeline.

Keep the current motorcycle and dashboard visible.

Do not import the entire million-triangle Blender environment.

The full Blender scene contains approximately 5,800 objects and 45,594 vegetation cards. It requires substantial optimization before production use.

Reuse approved assets and request permission before new Roblox uploads.

## Phase 3 — Unified motion blur system

Preserve and improve the existing SpeedBlur implementation.

Create a common exposure and visual-motion model that different environment components can use.

For a representative world point, calculate its projected screen position using the current and previous camera poses.

Screen velocity = projected displacement divided by delta time.

Target blur length = screen velocity multiplied by simulated shutter exposure.

Handle:

- Forward movement.
- Turning.
- Leaning.
- Head movement.
- Camera rotation.
- Different viewing angles.
- Variable frame rates.
- Changing FOV.
- Objects approaching or leaving the screen.
- Origin resets.

Never treat a world-origin reset as physical movement.

Use representative sample points for groups of objects. Avoid projecting thousands of individual plants every frame.

Provide configurable shutter profiles:

Off: 0
Subtle: 1/240 second
Natural: 1/120 second
Cinematic: 1/80 second
Aggressive: 1/60 second

Do not confuse simulated shutter exposure with the actual frame interval.

Use the results to drive supported rendering approximations.

### 3A. Asphalt detail blur

Generate offline, seamless, directionally blurred versions of the existing road's fine surface detail.

Test equivalent travel distances of:

0 m
0.1 m
0.25 m
0.5 m
1 m
2 m

Preserve major asphalt repairs, broad wear patterns and large color variations.

Reduce fine normal-map variation consistently with the blurred color detail.

Investigate efficient switching between preconfigured material variants or independently controlled detail layers.

Avoid runtime image processing, visible texture popping and excessive memory use.

Use only the minimum number of texture variants needed after testing.

### 3B. Lane markings

Retain the existing geometry-based exposure method.

Update the road specification to match the approved highway design:

- Lane dividers at -3.5, 0 and 3.75 m.
- Dash length 6 m.
- Gap 12 m.
- Dash width 0.15 m.
- Edge line width 0.30 m.

Preserve existing worn paint where practical.

The old 560 m reset is not divisible by the new 18 m marking interval.

Maintain continuous distance and marking phase independently from local position resets.

Avoid artificial permanent white lines.

Improve diagonal movement behavior during lane changes.

### 3C. Guardrail supports

The existing guardrail has support posts every 2 meters.

At approximately 268 mph and 60 fps, the motorcycle moves one post spacing per frame, which creates a risk of temporal aliasing and apparent stationary or backward-moving posts.

Keep the continuous steel rail in 3D.

Investigate a second representation for support posts using a directionally blurred repeating strip or controlled stretched geometry.

Transition based on apparent screen motion.

Preserve brightness and coverage.

Avoid hard swaps, double images and expensive transparent stacking.

### 3D. Vegetation

Create experimental directionally blurred versions of selected existing nearby vegetation atlas assets.

Test three levels:

- Sharp.
- Moderate smear.
- Strong smear.

Select the representation according to actual projected motion, not speed alone.

Near vegetation moving rapidly across the view should blur substantially.

Distant vegetation should preserve its silhouette.

Test slight geometry stretching combined with texture blur.

Account for the direction of screen movement where practical.

Avoid giving every tree an identical horizontal blur.

Optimize transitions and texture reuse.

Do not generate unique textures for every plant.

### 3E. Small environmental objects

Extend the existing beam-based approximation where suitable:

- Reflectors.
- Narrow fence posts.
- Median reflectors.
- Small bright roadside features.
- Future tunnel fixtures.

Keep this compatible with future vehicle lights.

Do not build traffic during this task.

## Phase 4 — Testing and acceptance

Provide comparisons with the blur disabled and with each exposure profile.

Test at:

- 0 mph.
- 60 mph.
- 134 mph.
- 200 mph.
- 268 mph.
- 315 mph.

Test both straight movement and steering transitions.

Test at multiple frame rates where possible.

Look specifically for:

- Guardrail posts appearing stationary.
- Repeating textures appearing to move backward.
- Flickering vegetation.
- Overly transparent markings.
- Incorrect horizontal blur.
- Abrupt texture transitions.
- Ghosting.
- Frame-time spikes.
- Incorrect behavior during origin resets.

The desired result is a sharp readable forward road, comparatively sharp cockpit and convincing motion in nearby scenery.

Do not use global Gaussian blur as a replacement.

Do not add anime speed lines.

Do not use prerecorded gameplay overlays.

Do not pretend an untested technique is functional.

Profile the baseline and each additional effect using Roblox performance tools.

Target a stable 60 fps. Aim for less than 1.5 ms of additional combined frame cost from motion effects on our current PC, subject to profiling.

Include independent toggles for asphalt blur, markings, roadside structures and vegetation so we can identify expensive or visually unsuccessful effects.

## Later phases — document but do not implement yet

After I approve motion blur, we will work on:

1. Improved overcast lighting.
2. Golden-hour and sunset lighting profiles.
3. Blue-hour lighting.
4. Dynamic camera exposure under bridges.
5. Lens dirt, subtle visor imperfections and lens ghosts.
6. Source-dependent flare with occlusion.
7. Environmental illumination on the motorcycle.
8. A short experimental covered expressway or tunnel.

For future optical effects, remember:

- Lens dirt stays attached to the camera.
- Windscreen contamination stays attached to the motorcycle.
- Flare should react to visible bright light sources.
- A photographic sky must agree with the simulated sun position.
- Avoid constant visible lens effects.
- Avoid excessive bloom and color grading.

## Working instructions

Start by reporting the research findings and proposing the smallest practical motion blur experiment.

Explain the alternatives in plain English.

Then implement the authorized controlled test using the available assets and tools.

Ask before uploading new assets or making major changes to the current game.

Keep the existing implementation available for direct comparison and rollback.

Stop after the motion blur prototype and show me the visual and performance comparisons.

Do not build additional maps until I approve the results.
```

**my biggest recommendation is to make motion blur its own development milestone.** right now, adding more environment detail risks making the game look even more artificial at high speeds because you'll have thousands of additional sharp objects flying past the camera.

solve that first. then i think the sunset and tunnel environments could look genuinely impressive.
