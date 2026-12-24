# Astra Answer - full look audit (2026-12-23)

Pasted by Cade. Answers [[Astra Prompt]].

bro, i found the missing pictures in your obsidian vault, including the actual **300 mph screenshot**. i also read Claude's motion blur code, lighting settings, sky generation code and highway plans.

you're definitely picking up on something real with the blur. i know exactly what Claude did now.

## the short answer

the three biggest things keeping this from looking photorealistic are:

1. **the lighting doesn't connect everything together.** the bike, road, trees and sky look like they were photographed separately.
2. **the motion blur behaves differently on different objects.** the trees streak, the asphalt loses texture, the white lines stay perfectly sharp, and the motorcycle goes out of focus.
3. **the environment still looks procedurally generated.** the repeating elevations and empty spaces between vegetation give it away immediately.

i'd fix the lighting first. however, the motion blur has the most potential to transform how the game feels while you're actually riding.

i reviewed all 21 numbered pictures. i couldn't play the [Limitless trailer](https://www.youtube.com/watch?v=fjlrlKsKzKY), and there's no new wet-road reference attached. i'm using your earlier five references, the recorded color measurements in your vault and real-world photography principles. anything about movement still needs video confirmation.

---

# 1. lighting

## why it looks fake

look at picture 1, then picture 16.

the Blender version feels like you're somewhere in the countryside on a miserable afternoon. the Roblox version feels like you're inside a blue-gray simulation.

there's a pretty significant difference despite them having similar colors.

| problem | pictures | what's happening | impact |
|---|---|---|---|
| missing contact shadows | 10, 12, 13 | the bike looks suspended above the asphalt. trees and barriers have almost no darkness underneath them. | extreme |
| dark horizon | 1–3, 9, 15 | the sky gets unnaturally dark where it meets the ground. | extreme |
| uniform illumination | 1, 2, 6, 7 | everything across hundreds of meters receives practically the same light. | extreme |
| excessive blue tint | 1–3, 11 | even the paint, chrome and asphalt have a blue cast. | high |
| flat black materials | 1–5, 12–14 | the tank has very little variation across its curved surface. | high |
| lifeless windscreen | 1–5 | looks like a transparent gray shape placed over the image. | high |
| perfect road paint | 10, 11 | completely uniform color, sharp edges and almost no surface variation. | medium |

### i actually measured some colors

these are approximate pixel samples from your screenshots.

| surface | current RGB |
|---|---|
| white road marking | 183, 197, 210 |
| asphalt | 78, 80, 84 |
| black glove | 37, 40, 45 |
| black tank | 22, 24, 29 |
| upper sky | 119, 129, 147 |
| lower sky | 107, 114, 126 |

the white marking has 27 more blue than red. that's pretty noticeable.

the gloves actually have decent detail. i disagree with Claude that they're completely crushed into black. the bigger problem is that the different black materials don't respond differently enough to light.

## the horizon is especially important

i found something in `Sky/README.md` that explains part of this.

Claude already measured the original trailer and made a replacement sky.

| | trailer measurement | existing game measurement |
|---|---|---|
| upper sky | 97, 110, 135 | 112, 124, 144 |
| lower sky | 130, 138, 153 | 114, 121, 132 |

**your sky gradient is going in the wrong direction.**

the reference gets brighter toward the horizon. yours gets darker.

the replacement sky in your vault is marked as made but **not uploaded**. i'd absolutely test that before spending another hour messing with atmosphere settings.

i also checked the sky generation script. it deliberately darkens the lower hemisphere to improve reflections. that could contribute to the band in pictures 9 and 15, alongside the empty distant terrain. the exact cause is unverified.

## two lighting presets to try

these are my proposed starting values, not guaranteed results. i verified the properties against Roblox's current lighting and atmospheric documentation. [Documentation - Roblox Creator Hub](https://create.roblox.com/docs/reference/engine/classes/Lighting?utm_source=chatgpt.com)

**preset A** is natural, cloudy daylight. **preset B** is a darker, more cinematic afternoon immediately after rain.

| setting | current | A — natural | B — cinematic |
|---|---:|---:|---:|
| LightingStyle | Realistic | Realistic | Realistic |
| GlobalShadows | true | true | true |
| Brightness | 1.75 | 1.65 | 1.40 |
| ClockTime | 13 | 13 | 15.5 |
| ExposureCompensation | -0.20 | -0.05 | -0.12 |
| Ambient | 25,27,31 | 42,43,46 | 34,35,39 |
| OutdoorAmbient | 65,69,76 | 78,79,81 | 70,71,74 |
| EnvironmentDiffuseScale | 0.8 | 0.9 | 0.85 |
| EnvironmentSpecularScale | 1 | 1 | 1 |
| ShadowSoftness | 0.85 | 1 | 1 |
| Atmosphere.Density | 0.30 | 0.26 | 0.30 |
| Atmosphere.Offset | 0 | 0 | 0 |
| Atmosphere.Haze | 1 | 1.4 | 1.8 |
| Atmosphere.Glare | 0 | 0 | 0 |
| Atmosphere.Color | 184,188,196 | 200,201,205 | 192,195,201 |
| Atmosphere.Decay | 140,145,154 | 154,157,163 | 145,149,157 |
| ColorCorrection.Brightness | 0 | 0 | 0 |
| Contrast | 0.04 | 0.01 | 0.07 |
| Saturation | -0.08 | -0.06 | -0.12 |
| TintColor | 234,245,255 | 255,255,255 | 252,252,255 |
| Bloom | off | off | off |
| SunRays | off | off | off |
| Roblox clouds | off | off | off |

keep the same sky while comparing these. then test the replacement sky separately.

the new sky was already compensated for your existing blue tint and exposure, so it might need rebalancing after these changes.

## fixing the floating motorcycle

picture 12 is absolutely brutal. the bike looks like someone pasted a motorcycle PNG onto the road.

first check native shadows. `CastShadow` controls whether something **casts** a shadow. turning it off on the road doesn't inherently prevent the road from receiving shadows. [Documentation - Roblox Creator Hub](https://create.roblox.com/docs/tutorials/curriculums/environmental-art/assemble-an-asset-library?utm_source=chatgpt.com)

have Claude test a normal opaque cube beside the bike on the same asphalt.

regardless, i'd try a cheap contact shadow underneath the motorcycle.

| component | proposed size | maximum opacity |
|---|---|---:|
| soft shadow underneath bike | 1.9 × 0.65 m | 14% |
| front tire contact | 0.20 × 0.09 m | 30% |
| rear tire contact | 0.25 × 0.13 m | 35% |

use feathered, transparent textures that follow the road surface underneath each wheel. keep them close to the ground and aligned with its slope.

this simulates the darker patch created when a motorcycle blocks light coming from the surrounding sky.

also add subtle baked darkness underneath guardrails, at tree roots and where concrete barriers meet asphalt. those will matter much more from first person.

## keeping the bike matte black

you can absolutely keep flat black. even matte black paint reflects a broad, faint shape of the sky.

these are proposed normalized roughness map values.

| material | roughness | metalness |
|---|---:|---:|
| matte tank | 0.70–0.80 | 0 |
| black plastic | 0.55–0.70 | 0 |
| glove leather | 0.45–0.65 | 0 |
| woven sleeves | 0.80–0.95 | 0 |
| rubber grips | 0.75–0.90 | 0 |
| exposed chrome | 0.12–0.25 | 1 |

Roblox supports these distinctions through PBR texture maps. [Documentation - Roblox Creator Hub](https://create.roblox.com/docs/art/modeling/surface-appearance?utm_source=chatgpt.com)

the most important thing is getting a soft gradient across the tank, slightly brighter knuckles, dark glove seams and small highlights on hardware.

keep the existing bike model.

---

# 2. motion blur — i found the problem

i opened `Speed/MotionBlur.luau`.

you were basically right about what Claude did.

```lua
local near = Instance.new("DepthOfFieldEffect")
near.Name = "BikeBlur"
near.FarIntensity, near.NearIntensity = 0, 0
near.FocusDistance, near.InFocusRadius = 30, 10
```

it measures how much the camera moves relative to an imaginary point near the handlebars. then it increases the near depth-of-field blur.

**it's simulating a camera losing focus.**

that's why picture 3 looks weird.

### what i see in picture 3

- the dashboard numbers become fuzzy in every direction.
- the key strap loses its lettering.
- the metal bolts develop soft circular edges.
- both gloves lose their leather detail.
- the windscreen outline remains relatively defined.
- the white road markings are still incredibly sharp.

a real camera experiencing vertical vibration would create short vertical streaks. horizontal movement would create horizontal streaks.

your effect just makes everything fuzzy.

technically, Roblox documents `BlurEffect` as Gaussian blur. Claude is using `DepthOfFieldEffect`, which produces distance-based softness. the exact filtering algorithm for that effect is unverified. Roblox's documented post-processing effects still don't provide native directional motion blur or a general motion-vector shader interface. [Documentation - Roblox Creator Hub](https://create.roblox.com/docs/environment/post-processing-effects?utm_source=chatgpt.com)

## how much should the motorcycle blur?

here's the important distinction.

imagine you're holding a camera inside a car going 150 mph. your steering wheel can still be perfectly sharp because it's moving with the camera.

the motorcycle should blur when your head moves **relative to the motorcycle**.

at your simulated 1/60 shutter:

| speed | distance the world travels during exposure | suggested cockpit smear at 1080p, steady riding |
|---|---:|---:|
| 0 mph | 0 m | 0–0.5 pixels |
| 100 mph | 0.75 m | 0–1 pixels |
| 200 mph | 1.49 m | 0–2 pixels |
| 300 mph | 2.24 m | 0–3 pixels |
| sudden bump | varies | briefly 3–6 pixels |

these pixel ranges are visual targets for your game. actual blur depends on camera movement during exposure.

the hands can blur more than the dash during movement because they're closer to the camera and farther from its center. during steady riding, they can all remain sharp.

## what i'd change

### first, try this yourself immediately

**press 5 while riding.**

according to your project's README, that toggles the bike and hand blur independently.

then press **N** to compare the existing shutter presets.

- 1/240 — subtle
- 1/120 — natural
- 1/80 — cinematic
- 1/60 — aggressive, currently selected

i would try **1/80 with bike blur disabled** first.

i suspect that will look considerably better than picture 3.

### then improve the existing system

i'd have Claude measure three actual points using `Camera:WorldToViewportPoint()`.

- center of the dashboard
- left glove
- right glove

compare their screen positions against the previous frame after the final camera shake and rider pose have been applied.

```text
estimated smear in pixels =
screen displacement × shutter duration / frame duration
```

Roblox provides the necessary screen projection API. [Documentation - Roblox Creator Hub](https://create.roblox.com/docs/reference/engine/classes/Camera?utm_source=chatgpt.com)

this gives you a much better estimate of what the camera sees.

the current code samples one imaginary point and uses its movement for the entire motorcycle. it also discards the depth component of that movement.

if Claude keeps the depth-of-field workaround, i'd test these limits.

| estimated motion | NearIntensity |
|---|---:|
| under 1 pixel | 0 |
| 2 pixels | 0.015 |
| 4 pixels | 0.035 |
| 6+ pixels | 0.06 maximum |

these are experimental values. Roblox doesn't expose a reliable conversion between that property and pixels of blur.

if the effect still looks like focus pumping, remove it entirely and slightly damp the highest-frequency head vibration.

### the other motion blur problem Claude missed

i found this in the road blur code.

```lua
local ALONG = { 0, 0.1, 0.35, 1.2 }
```

the road, grass and concrete barrier all share those same four blur levels.

at 134 mph with a 1/60 shutter, the world moves roughly one meter during each exposure. at 300 mph, it's 2.24 meters.

**both speeds select the same maximum road texture blur.**

this explains why pictures 2 and 3 have such similar-looking asphalt.

also compare the concrete barrier in pictures 1 and 2. almost all its stains and joints disappear immediately.

i'd separate the road, wall and grass settings.

| surface | proposed simulated smear levels in meters |
|---|---|
| asphalt | 0, 0.12, 0.30, 0.60, 1.0, 1.5, 2.2 |
| grass | 0, 0.20, 0.50, 1.0, 1.6, 2.2 |
| concrete | 0, 0.15, 0.35, 0.70, 1.2 |
| trees | keep current screen-motion system, improve direction later |

preserve large-scale stains, joints and tire wear across every blur level. only smear fine surface detail aggressively.

for the solid edge lines, slight edge wear and surface variation will help. a perfectly straight continuous line naturally stays relatively sharp when travelling parallel to it. it should smear much more when you're leaning, turning or crossing it.

## my motion realism ranking

| problem | priority |
|---|---|
| cockpit going out of focus | 1 |
| road texture blur reaching maximum too early | 2 |
| inconsistent blur between objects | 3 |
| excessive speed-based FOV change | 4 |
| camera shake | needs video |
| camera height | relatively low |
| lens distortion | low |

i'd also experiment with reducing the FOV increase from **15° to 4°**.

going from 72° to 87° vertical FOV makes objects at the same distance appear roughly 23% smaller on screen. that's a pretty dramatic artificial zoom for a helmet camera.

keep the physical tuck. that's a much better way of changing the composition.

---

# 3. why the hands look straight down

picture 14 explains a lot.

your forearms run almost perfectly parallel to the sides of the fuel tank. the elbows are tucked extremely close to the motorcycle.

in pictures 1 and 2, that makes the gloves look like two vertical pillars emerging from underneath the screen.

picture 3 is actually better in terms of arm direction, although there's a small gap around the thumbs.

pictures 4 and 5 are also considerably better than the original broken-wrist version. **don't undo that fix.**

i checked your exported arm measurements.

- upper arm length — 31 cm
- forearm length — 29 cm
- grip spacing — approximately 56 cm
- shoulder spacing — approximately 37 cm

the current upright shoulder position works out to approximately 52 cm behind the grip, 12 cm above and 9.5 cm inward.

that's a reasonable starting point.

### the pose i'd try

these are proposed animation targets calculated around your existing arm lengths. they're not universal human measurements.

all distances are relative to the corresponding grip.

| joint | normal riding | tucked |
|---|---|---|
| shoulder behind grip | 52 cm | 48 cm |
| shoulder above grip | 12 cm | 8 cm |
| shoulder inward | 9–10 cm | 9–10 cm |
| elbow behind grip | 35 cm | 32 cm |
| elbow below grip | 8–10 cm | 14–16 cm |
| elbow outward from grip | 4–6 cm | 2–4 cm |
| elbow direction setting | 0.30–0.35 | 0.22–0.28 |

the shoulders should move forward and down with the chest during a tuck. the elbows should fold naturally as the rider lowers themselves.

use these as targets for the existing IK system. preserve bone lengths and allow the solver to adjust them.

i'd keep wrist bend around 10–18° during normal riding and aim to stay under 25° during aggressive transitions. these are rig targets.

**what you should actually see:** more sleeve coming diagonally from the bottom corners, a subtle outward curve into the gloves, and less symmetry when leaning.

don't artificially flare the elbows like a motocross rider. that's how you'll bring back the original broken-arm problem.

---

# 4. the map

## put the Blender highway in the game

100%.

stop putting serious art time into the repeating test road.

pictures 16–19 are already significantly better than pictures 1–11.

the biggest improvements are the asymmetric banks, the bridge, the variation between wooded and open land, and the recognizable landmarks.

the current test map has served its purpose.

also, one correction. your prompt says three lanes each way, but the saved road layout and motion blur code define three dashed dividers per carriageway, meaning **four lanes each way**. keep that consistent when importing.

## why the trees still look like rows

picture 8 is interesting because Claude actually did group some trees.

the problem is the huge empty space between those groups and the background forest.

you've effectively got:

- a bare grass slope
- occasional isolated trees
- a large empty field
- a flat forest background

real woodland edges overlap and blend into one another.

### how i'd build the forest

distances measured outward from the paved shoulder. these are artistic layout targets.

| distance | vegetation |
|---|---|
| 0–2 m | trimmed grass, gravel, drainage and occasional weeds |
| 2–6 m | uneven grass, patches of exposed soil, small bushes |
| 5–12 m | brambles and shrubs 0.4–1.8 m tall |
| 8–20 m | saplings and young trees 2–7 m tall |
| 12–35 m | mature trees 10–24 m tall |
| 25–65 m | dense overlapping forest and darker understory |
| 50–120 m | several irregular distant treeline sections |
| 150–800 m | rolling terrain and distant woodland silhouettes |

within the wooded areas:

- group mature trees in clusters of 5–18.
- vary their spacing between roughly 2.5 and 7 m.
- leave occasional 10–35 m clearings.
- let the entire forest boundary wander inward and outward by 8–25 m.
- cover some of the lower trunks with vegetation.
- darken the ground underneath dense groups.
- vary the crest height of the banks by approximately 0.5–2 m.

use actual low-poly tree geometry for the closest prominent trees, crossed cards for intermediate trees and existing flat treelines farther away.

## what still looks fake in Blender

| picture | remaining problem |
|---|---|
| 16 | the left forest edge is still somewhat uniform, and the right side has trees sitting along the crest |
| 17 | the open field has very little foreground detail or agricultural structure |
| 18 | the sign and turbine are good landmarks, but the surrounding land feels unusually flat |
| 19 | the overpass needs a stronger transition into shade underneath it |
| 20 | fields have consistently wide, clean borders that look drawn |
| 21 | the road is perfectly straight and level across the entire landscape |

the bridge in 19 is especially important because it gives you an opportunity to make the lighting change naturally as you ride.

## the 600 m layout i'd use

| distance | left | right |
|---|---|---|
| 0–100 m | dense, dark woodland | steep grassy bank, scattered shrubs |
| 100–200 m | woodland gradually opens | shallow ditch, fence and young trees |
| 200–300 m | uneven tree groups | open farmland, turbine visible |
| 300–400 m | scattered woods behind a lower bank | drainage channel, distant power lines |
| 400–500 m | rising land toward bridge | existing blue sign at 470 m, fence, shrubs |
| 500–600 m | bridge abutment and dense woods beyond | rising bank, bridge around 580 m, concrete retaining wall |

keep reflector posts approximately every 50 m on the approved highway.

don't add streetlights everywhere. save them for interchanges, tunnels and urban sections later.

one thing to fix on the sign in 18 is the 1,200 m exit countdown. eventually that needs to lead to an actual exit.

### you're going to need more than 600 m eventually

at 300 mph, you cover 600 m in **4.47 seconds**.

even a beautiful map will look ridiculous if the exact same bridge keeps passing every four seconds.

build the 600 m stretch as reusable sections. keep landmark placement independent from repeating pavement, barriers and vegetation. preserve the 18 m lane-marking cycle across section boundaries.

for now, port the stretch in pieces and measure performance. respect the 20,000-triangle limit per mesh and avoid importing thousands of individual grass objects.

---

# 5. puddles and wet asphalt

honestly, this might be the biggest aesthetic upgrade after lighting.

the overcast sky gives you a perfect excuse to have reflective patches on an otherwise dark road.

## how much water?

i'd aim for a highway approximately 10–20 minutes after rain has stopped, as an artistic direction.

| surface condition | suggested coverage |
|---|---:|
| damp asphalt | 70% |
| partially drying asphalt | 28% |
| visible standing water | 2% |

most of that standing water should be concentrated toward the shoulder.

highways are designed to drain water through their cross slope. rutting, uneven surfaces, low points and drainage problems can leave water behind. [highways.fhwa.dot.gov](https://highways.fhwa.dot.gov/sites/fhwa.dot.gov/files/2022-06/fhwasa09024.pdf?utm_source=chatgpt.com#page=7)

| location | suggested puddle size | frequency |
|---|---|---|
| shoulder edge | 0.3–1.2 m wide, 2–8 m long | every 25–80 m in damp sections |
| wheel-track depressions | 0.15–0.45 m wide, 1–5 m long | occasional clusters |
| repaired asphalt | 0.3–1 m across | irregular |
| concrete barrier base | 0.15–0.5 m wide | intermittent strips |
| larger low spot | 1–2 m wide, 3–10 m long | once every few hundred meters |

don't scatter identical circular puddles randomly across lanes.

## how to make them in Roblox

the important part is the **roughness map**.

| material | roughness | metalness |
|---|---:|---:|
| dry asphalt | 0.85–0.95 | 0 |
| damp asphalt | 0.45–0.65 | 0 |
| saturated asphalt | 0.25–0.40 | 0 |
| shallow standing water | 0.05–0.15 | 0 |

create a seamless wetness mask that controls:

- darker asphalt color
- reduced surface roughness
- reduced normal-map strength underneath standing water
- irregular transitions between wet and drying pavement

use the same wetness mask across the different motion-blur texture versions so puddles stay in their physical locations.

### can Roblox actually reflect the surroundings?

partially.

Roblox supports environment-based reflections, and it has implemented dynamic environment maps for indoor reflections. you shouldn't count on accurate, real-time mirror reflections of every nearby tree, vehicle or bridge on outdoor asphalt. [Roblox](https://devforum.roblox.com/t/indoor-dynamic-environment-maps-beta/1115802?utm_source=chatgpt.com)

for this particular game, sky reflections alone can do a lot of the work.

at the rider's low viewing angle, a smooth wet patch catching the bright horizon should be extremely effective.

under bridges, deliberately darken the wet-road material variation so you're not reflecting a bright open sky underneath a concrete roof.

### how puddles should look at different speeds

| speed | appearance |
|---|---|
| stopped | visible irregular borders, fine asphalt grain underneath, broken sky reflections |
| 100 mph | brief silver-gray highlights, stretched along the direction of travel |
| 300 mph | quick elongated flashes near the sides, smoother distant reflections, almost no visible tiny surface detail |

never turn the whole highway into a mirror.

## other wet-weather effects

| effect | worth doing? |
|---|---|
| darker patches of asphalt | absolutely |
| reflective puddles | absolutely |
| slightly wet metal guardrails | yes |
| subtle drying wheel tracks | yes |
| darker concrete near the ground | yes |
| a few leftover windscreen droplets | yes, later |
| tire spray behind your own motorcycle | low priority in first person |
| spray from other vehicles | huge improvement when traffic comes |
| individual rain particles after rainfall | skip |
| simulated water physics | skip |

---

# 6. the lens and camera effects you're talking about

those little dots you mentioned earlier are probably **lens dirt, defocused water droplets, or lens ghosts**.

they could work really well in this game.

i'd eventually build a small lens-effects system with different presets for different weather.

| effect | overcast | sunset | tunnel |
|---|---|---|---|
| lens dirt | extremely subtle | visible around sunlight | visible around lights |
| soft bloom | minimal | moderate | stronger |
| lens flare | off | directional | occasional |
| water droplets | a few | optional | leftover droplets |
| vignette | subtle | subtle | moderate |
| grain | very subtle | very subtle | slightly stronger |

for your current overcast scene, try 3–7 irregular, softly defocused droplets at roughly 3–8% opacity near the outer areas of the screen.

avoid making them look like a permanent dirty-camera filter.

also distinguish between droplets on the helmet camera and droplets on the motorcycle windscreen. the former stay attached to the screen. the latter move with the motorcycle.

your sunset freeway and tunnel references would both make excellent future environments. i'd save those until this overcast highway establishes the visual baseline.

---

# 7. what i'd fix in order

| order | change | realism gained | effort |
|---:|---|---|---|
| 1 | lighting, horizon and contact shadows | very high | low |
| 2 | remove excessive cockpit defocus | very high | low |
| 3 | separate motion blur strengths by surface | very high | medium |
| 4 | import the approved highway | very high | high |
| 5 | introduce damp asphalt and puddles | very high | medium |
| 6 | improve forest edges and ground variation | high | medium |
| 7 | adjust arm posture | high | low |
| 8 | reduce speed-based FOV widening | medium | low |
| 9 | improve windscreen reflections | medium | medium |
| 10 | lens dirt, droplets and camera imperfections | medium | low |

**what i'd leave alone:** the motorcycle model, dashboard design, chrome hardware, red switches, key strap, basic camera lean behavior and asphalt scan.

you've already got good assets. most of the remaining problems come from how they're rendered together.

for the next audit, a 15-second, 1080p, 60 fps recording with the bike blur toggled halfway through would be more useful than another 20 screenshots. especially for judging vibration, texture swapping, flicker and the sense of speed.

---

# prompt for Claude Code

i'd start with lighting only so we can isolate what actually improves the image.

```text
MOTORCYCLE PROTOTYPE — MILESTONE 1: LIGHTING AND CONTACT SHADOWS

Read this entire prompt before making changes.

We are developing a photorealistic first-person motorcycle game in Roblox. The visual target is convincing helmet-camera footage of a rider travelling down an overcast European-style highway. The game should eventually support different lighting conditions, including sunset and tunnels.

Our current priority is making the existing overcast scene look physically believable while retaining 60 fps.

Read the Motorcycle Prototype START HERE note, Astra Audit images A through I, Sky/README.md, Sky/Lighting.luau, Sky/build_sky.py and the relevant current Studio scripts before changing anything.

Work only on the motorcycle prototype.

Do not change the handling, camera movement, FOV, motion blur, arm poses, motorcycle geometry, highway geometry or road materials during this milestone.

Do not import the Blender highway yet.
Do not implement puddles or additional lens effects yet.
Do not add traffic, menus or gameplay features.

THE PROBLEMS

1. The existing scene has a noticeable blue cast, including white road paint and chrome.
2. The horizon becomes too dark and creates a flat blue-gray band.
3. The motorcycle appears to float above the asphalt.
4. The bike and gloves lack enough separation between their dark surfaces.
5. Lighting is too uniform, with weak contact darkness underneath objects.

The motorcycle must remain matte black. Preserve the tinted windscreen, small illuminated dashboard, chrome pieces, red NOT REAL strap, black gloves and black sleeves.

STEP 1 — PRESERVE THE CURRENT VERSION

Read and record the actual active Studio lighting values and all active post-processing effects.

Check for scripts that overwrite lighting during play.

Create an easily reversible baseline and two independently selectable experimental lighting presets. Keep the editable values together in a clearly explained config.

Use current Roblox documentation. Verify API availability and permissions before using properties. Do not invent features.

STEP 2 — LIGHTING PRESETS

Test these exact proposed starting settings.

PRESET A — NATURAL OVERCAST

Lighting:
LightingStyle = Realistic
GlobalShadows = true
Brightness = 1.65
ClockTime = 13
ExposureCompensation = -0.05
Ambient = RGB(42,43,46)
OutdoorAmbient = RGB(78,79,81)
EnvironmentDiffuseScale = 0.9
EnvironmentSpecularScale = 1
ShadowSoftness = 1

Atmosphere:
Density = 0.26
Offset = 0
Haze = 1.4
Glare = 0
Color = RGB(200,201,205)
Decay = RGB(154,157,163)

ColorCorrectionEffect:
Brightness = 0
Contrast = 0.01
Saturation = -0.06
TintColor = RGB(255,255,255)

PRESET B — CINEMATIC AFTER RAIN

Lighting:
LightingStyle = Realistic
GlobalShadows = true
Brightness = 1.40
ClockTime = 15.5
ExposureCompensation = -0.12
Ambient = RGB(34,35,39)
OutdoorAmbient = RGB(70,71,74)
EnvironmentDiffuseScale = 0.85
EnvironmentSpecularScale = 1
ShadowSoftness = 1

Atmosphere:
Density = 0.30
Offset = 0
Haze = 1.8
Glare = 0
Color = RGB(192,195,201)
Decay = RGB(145,149,157)

ColorCorrectionEffect:
Brightness = 0
Contrast = 0.07
Saturation = -0.12
TintColor = RGB(252,252,255)

For both presets keep Bloom, SunRays and procedural clouds disabled. Keep celestial bodies hidden.

Use the existing installed sky first. Do not stack duplicate post-processing effects.

These settings are experimental. Preserve an exact copy of each before making any additional adjustments.

STEP 3 — INVESTIGATE THE HORIZON

The existing Sky/README.md records these approximate reference measurements:

Upper sky RGB(97,110,135)
Lower sky RGB(130,138,153)
Road RGB(85,88,91)

The current sky appears darker toward the horizon, which is opposite the intended brightness gradient.

Investigate the individual contributions of:

- Installed skybox images
- The dark lower hemisphere generated by build_sky.py
- Atmosphere settings
- Color correction
- Missing distant terrain
- Visible map boundaries

Temporarily isolate these during diagnostic captures, then restore them.

There is already a replacement sky in the project marked as made but not uploaded. Inspect its actual images and generation code. Determine whether it corrects the horizon and whether it was compensated for the previous blue tint and exposure.

If an uploaded version already exists, compare it separately under identical lighting conditions. If an upload is necessary, prepare the required files and explain what needs approval before uploading.

Do not use excessive fog to conceal the problem.

The intended result is a brighter, softly blended distant horizon with darker clouds above, while nearby trees and asphalt remain defined.

STEP 4 — INVESTIGATE THE MISSING BIKE SHADOW

Inspect the actual motorcycle parts, mesh transparency, CastShadow properties, lighting quality, GlobalShadows and the road surface construction.

Place a temporary opaque test cube next to the bike on the same road and compare its shadow. Remove it after testing.

Remember that CastShadow controls shadow casting. A road with CastShadow disabled may still receive shadows.

Determine why the bike has no convincing contact darkness in Astra Audit pictures 12 and 13.

If native shadows do not provide convincing overcast contact shading, implement a lightweight client-side contact shadow using feathered transparent shadow textures or an equivalent supported method.

Proposed starting dimensions:

Main bike shadow:
1.90 m long
0.65 m wide
14 percent maximum opacity
Very soft feathered edges

Front tire contact:
0.20 m long
0.09 m wide
30 percent maximum opacity

Rear tire contact:
0.25 m long
0.13 m wide
35 percent maximum opacity

1 stud = 0.28 m.

Anchor the contact regions to the actual wheel contact positions. Keep them on the ground when leaning.

The current HighwayTest road parts have CanQuery disabled and HighwayTest.height() currently returns zero. Account for this when choosing how to determine road height. Do not blindly raycast against non-queryable surfaces.

Avoid z-fighting, visible rectangular outlines, flicker, duplicated native shadows and floating shadow geometry. Fade the contact effect when a wheel leaves the ground.

Use an original or properly licensed free texture. Ask before any required asset upload.

Make the contact shadow independently toggleable for comparison.

STEP 5 — VALIDATION

Capture matching screenshots at the same resolution and camera transforms for:

1. Existing baseline
2. Preset A
3. Preset B

For each version capture:

- Stationary first-person rider view
- First person at 134 mph
- First person tucked at 300 mph
- Hard left turn at 100 mph
- External side view of the bike
- Close-up of the glove, tank and chrome
- Road-level view facing the horizon
- Elevated view showing the distant horizon

Use deterministic positions and matching animation states so the only visual differences come from lighting and contact shadows.

Keep the current motion blur configuration identical across comparisons. Additional diagnostic captures with blur disabled are fine if clearly labeled.

Make side-by-side comparison sheets.

Check that:

- White road markings appear reasonably neutral.
- Black gloves retain visible stitching and volume.
- Matte black paint stays matte.
- Chrome retains small bright highlights.
- The sky gets lighter toward the distant horizon.
- The bike feels grounded on the asphalt.
- No artificial sunbeams or decorative lens flares appear.
- Road markings and dashboard remain readable.
- The lighting remains consistent between repeated captures.

Playtest and measure actual frame times, including worst 1 percent frame times. Compare with the original. The target is 60 fps, approximately 16.67 ms per frame, on the current PC.

Report any unresolved limitations, console errors and unverified behavior.

STOP HERE.

Show me the comparison images, explain which lighting preset you recommend and provide a short explanation of what caused the horizon and shadow issues.

Do not proceed to motion blur, highway importing, arm changes, puddles, material redesign or additional effects until I review the results.
```
