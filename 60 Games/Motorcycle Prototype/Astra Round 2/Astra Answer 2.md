bro, **round 1 worked.** the difference in the taillights alone is huge. picture 03 is probably the most convincing screenshot you've shown me so far.

i opened all nine pictures, checked the updated traffic code, inspected the exported vehicle geometry and measured the duplicated edges in picture 02.

i still couldn't play the [Limitless trailer](https://www.youtube.com/watch?v=fjlrlKsKzKY), and there weren't separate reference pictures in the folder. i'm comparing against your previous references and real-world photographic behavior.

here's my honest assessment.

# 1. did round 1 work?

| feature | verdict | what i see |
|---|---|---|
| paint | **fixed** | 05–07 have much better separation between individual body panels. |
| black cars | **better, almost done** | 03 looks believable at riding distance. the SUV in 06 still loses some door detail. |
| taillights | **fixed** | 05 and 06 have actual internal structure, distinct red lenses and believable illumination. |
| headlights | **better but unfinished** | 07 and 08 still have small, perfectly white glowing circles. |
| chrome and trim | **fixed** | 07 and 08 have recognizable grilles, bumpers and reflective metal. |
| truck | **good foundation** | 09 looks substantially more convincing than 08. |
| road contact | **still wrong** | 05 and 06 look like vehicles hovering over the pavement. |

### black paint

your new measurements are close enough that i wouldn't change the global black tint again.

| surface | current RGB | revised target |
|---|---|---|
| roof | 70,76,89 | keep |
| upper door | 24,27,32 | 32,35,41 |
| lower door | 16,17,21 | keep |

lighten the painted upper-door areas approximately 25–30% in the underlying texture as an experiment. preserve the darkest panel gaps.

the car in 03 already looks much more natural than the original black hole from round 1.

### headlights

i'd make the illuminated centers around 15–20% smaller and introduce more visible reflector structure around them.

the red compact in the center of 07 is the worst offender. its headlights look like two white eyeballs.

otherwise, leave the lights alone until brake lights are implemented.

---

# 2. what gives it away now

ranked by visual impact during gameplay.

| rank | issue | pictures | impact |
|---|---|---|---|
| 1 | duplicated motion blur edges | 02 | extreme |
| 2 | vehicles floating above the road | 05, 06, 08, 09 | extreme |
| 3 | asphalt looks dry and lifeless | 01–05 | very high |
| 4 | windows have no apparent depth | 05–08 | high |
| 5 | traffic behaves too mechanically | based on code | high |
| 6 | repeating dark road patches | 01, 03, 09 | high |
| 7 | truck cab looks like a scale model | 08 | medium |
| 8 | wheels look unnaturally clean | 05–09 | medium |
| 9 | vegetation has similar silhouettes and heights | 01, 03, 04 | medium |
| 10 | perfectly clean vehicle paint | 05–07 | low |

**the next three visual fixes should be traffic blur, contact shadows and damp asphalt.**

i wouldn't touch the weather. i actually really like what the fog is doing now, particularly in 04.

# 3. motion blur — the biggest problem

## i measured the ghosting

in picture 02, the repeated upper edges of the trailer are approximately **8–10 pixels apart**.

that's enough distance for your eyes to distinguish several individual trucks.

the current math makes sense physically:

- motorcycle speed — 211 mph
- truck speed — 55 mph
- relative speed — 69.74 m/s
- simulated shutter — 1/60 second
- blur multiplier — 0.7
- resulting streak — 0.814 m

the problem is how that streak is being rendered.

Claude is representing continuous movement using five separate positions, including the original truck.

a camera collects light throughout the entire exposure. those five discrete positions leave enormous gaps.

## which solution should you use?

| method | visual quality | performance | verdict |
|---|---|---|---|
| more transparent copies | potentially better | expensive | skip |
| copies spaced by screen distance | good | inexpensive | **best immediate solution** |
| stretched picture of car side | excellent in specific angles | moderate | consider later |
| blur only moving details | very good | inexpensive with optimized meshes | best long-term addition |

i'd combine screen-distance limits with selective blur.

### the biggest discovery

i inspected the actual `Semi.glb` file.

| truck component | triangles |
|---|---:|
| chrome and wheel hardware | 8,956 |
| dark parts, tires and underside | 4,464 |
| cab | 2,302 |
| headlights and front details | 734 |
| pale metal and framing | 276 |
| trailer | 56 |
| rear lights | 22 |
| **total** | **16,818** |

your current code duplicates almost the entire truck four times.

that means one currently blurred semi can represent approximately **81,066 triangles**, including the original and its four copies, excluding duplicated lamps.

more importantly, those copies are transparent and overlap considerably on screen.

Roblox explicitly warns that overlapping transparent geometry creates additional rendering work. [Documentation - Roblox Creator Hub](https://create.roblox.com/docs/performance-optimization/improve?utm_source=chatgpt.com)

this is one of the first things i'd investigate for performance.

## my proposed blur system

instead of allowing a fixed physical streak to become hundreds of pixels long when something gets close, measure the projected movement of the vehicle.

Roblox's `Camera:WorldToViewportPoint()` provides the screen-space coordinates needed for this. [Documentation - Roblox Creator Hub](https://create.roblox.com/docs/reference/engine/classes/Camera?utm_source=chatgpt.com)

test the following settings.

| setting | passenger cars | 18-wheeler |
|---|---:|---:|
| full vehicle copies | 2 | 0 |
| selected lightweight copies | — | 2 |
| copy locations | ±0.5 | ±0.5 |
| transparency per copy | 0.84 | 0.89 |
| maximum physical streak | 0.40 m | 0.25 m |
| maximum total projected streak at 1080p | 4 px | 3 px |
| activation distance | 35 m | 35 m from nearest end |
| minimum visible projected streak | 1 px | 1 px |

for the semi, initially duplicate only the lightweight `Trailer` and `Pale` meshes. keep the cab, chrome, glass, tires, lamps and underside solid.

that would reduce the additional semi geometry from about 64,248 triangles to just 664.

that's a **99% reduction in duplicated truck geometry**, although the actual frame-time savings require profiling.

### how to calculate it

1. calculate the existing relative-speed streak.
2. project representative corners of the vehicle onto the screen.
3. project them again at both ends of the proposed streak.
4. measure the largest screen displacement.
5. shorten the streak until it fits the pixel limit.
6. fade the effect smoothly near its activation threshold.

use points on the back, front and visible corners. the center of a 21.8 m truck is an especially poor representation of how quickly its rear door moves across the screen.

### but won't reducing the blur make it look slower?

possibly a little.

however, the strongest sensation of speed comes from nearby pavement, guardrails, passing objects and the difference in movement between your surroundings.

look at picture 04. the motorcycle already feels fast without a giant blurred object in front of it.

i'd rather retain a solid, recognizable truck than see four transparent trailers every time you pass one.

**the proposed system is still an approximation.** it cannot reproduce continuous directional motion blur perfectly.

also, leave your current bike blur alone for this test. i can see slight ghosting around the hardware in 04, but it's considerably less distracting than the truck.

---

# 4. making vehicles actually sit on the road

picture 05 is the best diagnostic image here.

the silver hatchback looks like it's floating several centimeters above the road.

i checked its exported wheel geometry.

the lowest tire points are approximately **0.38 cm above ground**. the sedan is approximately 0.27 cm above ground. the SUV is approximately 0.25 cm below it.

so the geometry is already extremely close.

the real giveaway is the absence of concentrated darkness underneath the tires.

## replace the smoke texture

Claude is currently using a generic smoke texture stretched beneath each car.

make a dedicated transparent contact-shadow image for each vehicle footprint instead. continue using one existing beam per vehicle.

Roblox supports stretching a texture along a beam, so this fits the existing implementation. [Documentation - Roblox Creator Hub](https://create.roblox.com/docs/reference/engine/classes/Beam?utm_source=chatgpt.com)

### exact shadow dimensions

| property | sedan | SUV | semi |
|---|---:|---:|---:|
| overall length | 4.90 m | 5.20 m | 22.60 m |
| overall width | 2.30 m | 2.50 m | 3.20 m |
| darkness underneath body | 35% | 38% | 32% |
| darkness underneath cab | — | — | 42% |
| darkness directly under tires | 70% | 75% | 78% |
| outer edge darkness | 0% | 0% | 0% |
| edge feather distance | 0.25 m | 0.30 m | 0.35 m |
| texture resolution | 256×512 | 256×512 | 256×1024 |

percentages represent the desired final peak opacity of the black texture.

### tire contact locations

i extracted these approximate locations directly from your exported vehicle geometry.

all measurements are relative to each vehicle's center.

| vehicle | front axle | rear axle | sideways wheel centers |
|---|---:|---:|---:|
| sedan | 1.31 m forward | 1.29 m behind | ±0.70 m |
| hatchback | 1.23 m forward | 1.17 m behind | approximately ±0.70 m |
| SUV | 1.45 m forward | 1.28 m behind | ±0.73 m |

the semi has five axle positions.

- 10.16 m forward
- 4.77 m forward
- 3.56 m forward
- 7.58 m behind
- 8.83 m behind

its front wheel centers are approximately ±0.98 m across the vehicle, and the rear dual-wheel groups are centered around ±0.91 m.

confirm the orientation after Roblox import.

for ordinary tires, use a small dark oval approximately 0.22 × 0.28 m with a soft 4–6 cm transition.

for the truck's dual wheels, use approximately 0.60 × 0.35 m patches on each side.

the shadow should be darkest directly beneath the tires, moderately dark beneath the body and smoothly disappear at the edges.

**bake everything into the same image.** there's no reason to create 18 additional shadow parts.

---

# 5. damp asphalt without puddles

i actually agree with removing the puddles given what you're going for now.

the road should look damp enough to catch light without looking slippery or flooded.

i found your current implementation in `HighwayTest.luau`.

the damp patches are dark-colored beams with a transparency of 0.25. they can darken the pavement, but they don't change its underlying roughness.

that's why they look like stains.

## proposed material treatment

| surface | roughness | color brightness relative to dry |
|---|---:|---:|
| mostly dry asphalt | 0.80 | 100% |
| average damp asphalt | 0.55 | 90% |
| darker damp sections | 0.38 | 82% |
| frequently travelled wheel paths | 0.48 | 87% |
| painted road markings | 0.45 | 95% |

metalness stays at zero.

use the existing scanned asphalt with a low-frequency wetness pattern baked into its color and roughness maps. Roblox supports both maps as part of its PBR material workflow. [Documentation - Roblox Creator Hub](https://create.roblox.com/docs/art/modeling/surface-appearance?utm_source=chatgpt.com)

### what i'd change visually

- reduce the strength of the existing dark patches by approximately 60%, then remove ones replaced by material variation.
- add irregular drying patterns extending 8–35 m along the road.
- introduce gentle brightness differences between lanes.
- reduce normal-map strength in wetter regions by approximately 25%.
- maintain the same wetness locations across all motion blur material variants.

the most important effect is a faint sheen when looking toward the brighter horizon.

you should still be able to see the asphalt grain.

### light reflections

for the nearest vehicles, experiment with one faint, road-aligned texture per illuminated side.

| light | reflection length | width | peak opacity |
|---|---:|---:|---:|
| running taillight | 0.6–1.1 m | 0.15–0.25 m | 3–5% |
| brake light | 1.2–2.0 m | 0.20–0.35 m | 7–11% |
| headlight | 1.5–3.0 m | 0.30–0.50 m | 5–9% |

break up the texture with asphalt grain. slowly fade it away as distance increases.

limit it to the nearest two vehicles initially.

skip spray for now. with your current weather, it would be easy to accidentally make it look like it's still raining.

---

# 6. glass and dirt

## windows

look at the side of the van in 06 and the hatchback in 05.

the windows look like dark solid panels.

the cheapest improvement is a texture that approximates the inside of the car.

| setting | proposed value |
|---|---|
| side glass base | RGB 29,34,41 |
| front windshield base | RGB 37,42,49 |
| rear windshield base | RGB 25,30,37 |
| side reflectance | 0.16 |
| front reflectance | 0.20 |
| rear reflectance | 0.19 |
| actual transparency | 0 |

include faint headrest silhouettes, darker pillars and a subtle brightness gradient.

avoid baking a recognizable cloud reflection into the window because it would turn with the vehicle.

## dirt

bake dirt into the existing color and roughness textures.

- lower 25 cm of doors — 5–9% visible grime
- behind wheel arches — 8–14%
- lower rear bumper — 6–10%
- rear hatch — faint vertical runoff
- tires — slightly brighter brown-gray lower sidewalls

vary the strength between vehicles.

this is inexpensive and would make 05 look considerably more convincing.

---

# 7. the American 18-wheeler

## does it look real?

**02:** the trailer is genuinely convincing until you notice the ghosting.

**08:** the cab looks like a detailed miniature truck.

**09:** the best truck picture. the proportions, reflective tape, rear hardware and dirt work together well.

the cab has a few specific issues in 08.

- enormous perfectly smooth bumper
- extremely dark windshield
- very evenly spaced grille slats
- identical bright headlight circles
- slightly excessive chrome brightness
- minimal visible variation across the white hood

i'd reduce the chrome reflectance from 0.35 to **0.24–0.28** as a test, then add subtle darkening around the hardware and lower bumper.

don't remodel it.

## does the American truck fit?

honestly, slightly weird.

the long-nose tractor, 53-foot trailer and red-and-white reflective tape are extremely recognizable North American design cues. the EU's standard articulated-vehicle length limit is generally 16.5 m, subject to exceptions. yours is 21.8 m. [eur-lex.europa.eu](https://eur-lex.europa.eu/legal-content/ENG/TXT/PDF/?uri=CELEX%3A01996L0053-20190814\&utm_source=chatgpt.com#page=15)

but there's an easy solution.

**make the highway feel like a fictional northern American interstate.**

your current forests, transmission towers, fog, concrete median and open land already work for that.

the smallest changes would be:

- yellow solid line along the median
- white double-sided lane markings elsewhere where appropriate
- green destination signs with fictional destinations
- occasional yellow diamond warning signs
- more SUVs and pickups when you eventually expand traffic

you could retain the current European-style cars.

alternatively, keep the European road and make the American semi a rare specialty vehicle.

the project notes say five semis passed during a 25-second high-speed test, counting both carriageways. that's frequent enough for their regional mismatch to become noticeable.

my preference is the fictional interstate. it also fits your earlier sunset-city and tunnel references.

---

# 8. making traffic feel alive

these are proposed gameplay rules for believable, predictable NPC behavior. they're deliberately designed around your game's extreme speeds.

## brake lights — implement first

use the car's actual longitudinal acceleration.

| condition | action |
|---|---|
| deceleration exceeds 0.8 m/s² for 0.12 seconds | brake lights on |
| deceleration drops below 0.35 m/s² for 0.25 seconds | brake lights off |
| stopped behind another car | brake lights remain on |
| minimum illumination duration | 0.35 seconds |
| brake-light brightness | approximately 2.5× running lights |

use the existing reserved brake-strip texture. preserve the running lights.

## uneven traffic gaps

the current evenly distributed traffic will become predictable over time.

assign each vehicle a persistent preferred following time.

| personality | frequency | preferred following time |
|---|---:|---:|
| relaxed | 25% | 2.0–2.8 s |
| normal | 55% | 1.4–2.0 s |
| impatient | 20% | 1.0–1.4 s |

calculate desired gap as:

```text
desired gap = 4 m + speed in m/s × following time
```

add occasional groups of 3–6 vehicles, followed by 100–250 m of relatively open highway.

## lane changes

only trigger an overtake when:

- a slower vehicle is ahead within 80 m
- the speed difference exceeds 3 m/s
- the vehicle has wanted to overtake for at least 1.5 seconds
- the target lane has adequate space

| rule | proposed value |
|---|---:|
| minimum gap ahead | greater of 25 m or 1.2 seconds at own speed |
| minimum gap behind | greater of 35 m or 1.5 seconds at following vehicle's speed |
| minimum rear closing time | 5 seconds |
| blinker before movement | 1.5 seconds |
| blinker cycle | 0.33 seconds on, 0.33 seconds off |
| car lane-change duration | 3.4–4.5 seconds |
| semi lane-change duration | 5–7 seconds |
| minimum time between lane changes | 12 seconds |
| gap after passing before returning right | 45 m |

use a smooth acceleration and deceleration curve for lateral movement.

### the most important rule for fairness

at 300 mph, you're covering roughly **134 meters every second**.

a car 100 m ahead can become an obstacle in about a second, depending on its speed.

before an NPC starts changing lanes, predict whether the motorcycle could intersect its movement.

- reserve the player's current lane and the lane boundary they're approaching.
- reject lane changes if the player would reach the vehicle's position within the signaling time, lane-change duration and a further 1.5 seconds.
- include both the source and destination lanes.
- recheck during the signaling period.
- if the player suddenly approaches after movement has started, preserve predictable motion and avoid abrupt reversals.

this means some lane-change decisions need to consider vehicles several hundred meters ahead.

run these decisions approximately 5–10 times per second. interpolate visual movement every frame.

---

# 9. performance — this needs attention now

your latest numbers are concerning.

| measurement | frame time | equivalent rate |
|---|---:|---:|
| 60 fps budget | 16.67 ms | 60 fps |
| average | 22.9 ms | 43.7 fps |
| median | 20.2 ms | 49.5 fps |
| worst 1% reported | 59 ms | 16.9 fps |

you need to recover approximately **6.23 ms per average frame**, or 27% of the current time.

at 300 mph, the motorcycle travels almost eight meters during a 59 ms frame.

that's going to affect the perception of speed and smoothness substantially.

## what i'd cut first

| optimization | expected savings | confidence |
|---|---|---|
| eliminate heavyweight truck copies | potentially substantial during passes | high on reduced geometry, unknown ms |
| restrict blur to the closest visible vehicles | moderate | medium |
| skip invisible traffic rendering work | moderate | medium |
| profile the eight bike copies | potentially substantial | medium |
| distance-based vehicle detail | moderate | medium |
| reduce unnecessary per-frame allocations | potentially improves frame spikes | medium |
| update distant NPC decisions less frequently | small | high |

i also noticed that the previous performance test in the vault recorded around **10.4 ms GPU time during a much slower overall frame**.

that's a reason to investigate CPU work, synchronization and frame spikes too. reducing polygon counts alone might not recover enough time.

use Roblox's MicroProfiler to identify where the frame is actually spending time. [Documentation - Roblox Creator Hub](https://create.roblox.com/docs/performance-optimization/microprofiler?utm_source=chatgpt.com)

### cost of the proposed visual changes

these are estimates, not benchmarks.

| change | estimated additional cost |
|---|---|
| optimized traffic blur | likely savings |
| replacement shadow textures | negligible |
| revised paint and dirt maps | negligible per-frame, additional texture memory |
| opaque window textures | negligible |
| damp roughness maps | low |
| brake lights | low |
| lane-change logic | low if staggered |
| dynamic light reflections | low–moderate |
| individual wheel rotation | moderate depending on mesh separation |
| tire spray | potentially expensive |

don't add anything major until Claude identifies the source of those 59 ms frames.

---

# 10. next three steps only

## step 1 — traffic motion blur and profiling

- eliminate full semi copies.
- use two lightweight truck copies.
- reduce passenger cars to two copies.
- implement projected pixel limits.
- benchmark identical runs.

**success:** picture 02 should show one solid trailer silhouette with slight directional softness. no countable edges. frame times should improve or remain within measurement noise.

## step 2 — vehicle contact shadows

- replace the smoke texture.
- bake concentrated darkness into the tire contact areas.
- retain one shadow per vehicle.
- use measured wheel positions.

**success:** picture 05 should look like the tires are carrying the weight of the vehicle. picture 06 should lose that hovering character.

## step 3 — damp asphalt

- vary roughness between 0.38 and 0.80.
- reduce the existing dark patches.
- preserve consistent wetness across the motion blur variants.
- no standing water.

**success:** pictures 01 and 03 should have a subtle silvery sheen extending into the distance, with darker textured pavement nearby.

after those three, i'd review again before touching anything else.

---

# prompt for Claude Code

```text
MOTORCYCLE PROTOTYPE — ROUND 2, STEP 1 ONLY
TRAFFIC MOTION BLUR AND PERFORMANCE

Read START HERE - Motorcycle Prototype.md, Astra Round 2/Astra Prompt 2.md, all nine screenshots, Traffic/Traffic.luau, Traffic/semi.py and the relevant active Studio modules before making changes.

The motorcycle currently feels good. Do not touch handling, steering, lean, camera motion, tuck, FOV, the default 96-degree view, speed-based FOV, bike model, bike blur, gloves, speedometer, lighting, fog, clouds, road, vehicle paint, lamps, contact shadows or traffic behavior.

This milestone is exclusively about traffic motion blur and measuring its performance.

PROBLEM

In Astra Round 2 picture 02, the rear and upper edges of the American semi trailer have several individually recognizable transparent outlines. The duplicated roof edges are approximately 8–10 pixels apart in the supplied screenshot.

The current implementation duplicates almost every traffic mesh four times at -0.5, -0.25, +0.25 and +0.5 of the streak.

At 211 mph past a 55 mph semi, the existing 1/60 shutter and 0.7 multiplier create approximately 0.814 m of total streak.

That physical distance creates excessive separation when projected close to the camera.

The latest performance test recorded average frame time 22.9 ms, median 20.2 ms and reported worst 1% 59 ms. Target 60 fps requires approximately 16.67 ms per frame.

Preserve an easily reversible baseline.

STEP A — MEASURE FIRST

Create a repeatable test using identical traffic placement, vehicle colors, positions, speeds, weather and camera movement.

Measure three configurations:

A. Existing traffic blur.
B. Traffic blur disabled, with all other effects unchanged.
C. Optimized traffic blur described below.

Use the same deterministic 25-second near-top-speed test for each configuration. Warm up assets first. Run each configuration three times if practical.

Include a repeatable 211 mph pass beside a 55 mph American semi.

Capture average, median, p95 and p99 frame time, CPU and GPU measurements where available, active traffic blur copies, total active duplicated vehicle geometry and relevant MicroProfiler observations.

Identify whether rendering, script work, synchronization, asset loading or another subsystem appears responsible for the largest spikes. Mark uncertain conclusions as unverified.

Do not change unrelated systems during profiling.

STEP B — REDUCE GEOMETRY COPIES

The American semi is 21.8 m long and has 16,818 triangles in the exported model.

Its individual mesh triangle counts are approximately:

Semi_Chrome 8956
Semi_Dark 4464
Semi_Cab 2302
Semi_Front 734
Semi_Pale 276
Semi_Trailer 56
Semi_Rear 22
Semi_Glass 8

Verify these against the active exported model.

For the American semi, eliminate full vehicle duplicates. Initially use only two transparent copies of Semi_Trailer and Semi_Pale. Never duplicate the chrome, cab, wheels, glass, dark underside, lamps or shadow.

For ordinary passenger cars, test two copies instead of four.

For vans and the existing box truck, inspect the mesh breakdown and exclude expensive components wherever practical. Preserve the original solid vehicle.

Use these initial tunable values:

PASSENGER CARS
Copies = 2
Normalized positions = -0.5 and +0.5
Transparency = 0.84 each
Maximum total physical streak = 0.40 m
Maximum total projected streak = 4 pixels at 1080p
Minimum projected streak to display = 1 pixel
Activation distance = 35 m from the nearest vehicle end

AMERICAN SEMI
Full vehicle copies = 0
Lightweight copies = 2
Normalized positions = -0.5 and +0.5
Transparency = 0.89 each
Maximum total physical streak = 0.25 m
Maximum total projected streak = 3 pixels at 1080p
Minimum projected streak to display = 1 pixel
Activation distance = 35 m from the nearest vehicle end

These are experimental visual targets. Make them easy to tune in one configuration section with plain-English comments.

STEP C — SCREEN-DISTANCE LIMITING

Retain the current relative-speed calculation, shutter profiles and traffic blur multiplier as the starting point.

Calculate the original requested streak, then apply the physical maximum and the projected pixel maximum.

Use current Roblox Camera projection APIs such as WorldToViewportPoint. Verify API behavior in current official documentation.

Project representative points on the vehicle at both ends of the proposed streak. Include front and rear corners and visible upper edges, especially the closest rear corners of the semi trailer.

Do not estimate motion using only the vehicle center. A 21.8 m truck can have dramatically different projected movement at its rear and front.

Calculate the largest relevant screen displacement and shorten the total streak until it fits the configured pixel maximum.

Scale pixel limits according to actual viewport height relative to 1080 pixels.

Handle near-plane crossings, points behind the camera, screen edges, road-loop resets, teleports and camera resets without extreme displacement or flashes.

Use the actual final camera projection and consistent meter-to-stud conversion. One stud is 0.28 m in this project.

Fade the effect smoothly at the activation distance and near the minimum pixel threshold. Avoid visible popping when a different vehicle takes over the reusable blur copies.

Preserve directional movement and the original solid silhouette.

If the lightweight semi copies still create recognizable double edges, compare an additional version with zero semi copies and report which looks better.

STEP D — PERFORMANCE REQUIREMENTS

Reuse existing pooled geometry and BulkMoveTo where appropriate.

Avoid creating and destroying Instances per frame.
Avoid unnecessary per-frame table allocations.
Avoid processing blur for invisible or distant vehicles.
Do not add more copies to solve ghosting.
Do not introduce global blur, depth-of-field blur, screen overlays, speed lines, ray tracing, custom shaders or unsupported APIs.
Do not change the actual traffic population or vehicle detail to manufacture a performance improvement.

Keep ordinary traffic rendering intact.

STEP E — SHOW ME THE RESULTS

Capture matching full-resolution screenshots and close crops for:

1. Passing the American semi at 211 mph, matching picture 02.
2. Passing the semi at 300 mph.
3. Following a black car at 296 mph, matching picture 03.
4. Passing an ordinary passenger car close to either side.
5. Passing a van and the original box truck.
6. Approaching oncoming traffic.
7. Hard left lean at 190 mph with traffic nearby.
8. Stationary traffic viewed close up, confirming no unwanted copies.

For relevant views, show the original, blur disabled and optimized versions at the same exact moment.

Make comparison sheets with enlarged crops of the trailer roof, rear door, vertical edges and wheels so individual copies are easy to judge.

If possible, capture short real-time 60 fps footage of the same truck pass for each configuration. If recording is unavailable, provide consecutive frame captures instead.

Acceptance criteria:

- One solid recognizable truck silhouette.
- No countable ghost outlines in normal riding views.
- No duplicate lights.
- No unwanted blur on stationary vehicles.
- No obvious transition pop.
- No changes to the motorcycle, environment or handling.
- No new console errors.
- Performance improves or remains within measurement noise.

Report the actual measurements, explain what changed and identify the next performance bottleneck without fixing unrelated systems.

STOP after traffic motion blur and profiling.

Do not proceed to contact shadows, damp asphalt, brake lights, lane changes, glass, dirt or any other milestone. Show me the comparisons and wait for my feedback.
```
