# Astra Answer 5

Answer to [[Astra Prompt 5]], 2026-12-24. Start page: [[START HERE - Motorcycle Prototype]].

---

# Astra Round 5 | Cruise realism audit

**The game looks like a very good motorcycle model riding through a computer-generated environment.** The motorcycle convinces me considerably more than the world around it. Look at 03. The clouds have thousands of subtle variations, the motorcycle has individual mechanical components, and between them sits an almost perfectly manufactured landscape. The painted lines are immaculate, the guardrail has no history, the trees share a silhouette, the asphalt loses its character at speed, and the highway disappears into the same central point forever. Everything is approximately the correct color and size. Almost nothing looks like it has spent fifteen years outdoors. That is why Cade can see that something is wrong without being able to name it.

I opened **all 20 pictures**, including the ones that failed to attach because of commas in their filenames. I read the start page, Round 3, all four requested code copies, the current Studio configuration in read-only mode, and several of the asset-generation scripts.

I also measured the original screenshots and inspected the exported vehicle textures and meshes.

I changed nothing. I didn't play the game or watch the reference video.

Throughout this review:

- **Measured** means I examined the actual pixels, exported geometry or code.
- **Observed** means my visual judgment of the screenshots.
- **Proposed** means a value I would test. Performance estimates are predictions until measured in Studio.

The reference-video RGB numbers come from your previous measurements in the start page. They are not independent measurements of real helmet-camera footage.

---

# 1. Why it still looks like a game

My ranking considers the seven riding pictures only. The scores represent how badly each problem breaks the illusion.

| Rank | Problem | Where to look | Severity | What real footage would show |
|---|---|---|---:|---|
| 1 | Perfect road markings and road edges | 01, 02, 03, 05, 06, 07. The solid white stripe stretching toward the camera. | **9.5/10** | Narrower, slightly weathered paint, yellow beside the median, shoulder texture and rumble strips. |
| 2 | The median looks like a beige ribbon | 06 and 07, entire left foreground. | **9/10** | Uneven concrete panels, dirt concentrated near the bottom, broad discoloration and occasional impacts. |
| 3 | Repeated tree silhouettes | 02 and 07, both sides of the skyline. Particularly the tall trees on the left. | **8.5/10** | Irregular overlapping crowns, different ages, broken branches and masses of vegetation. |
| 4 | The asphalt becomes too smooth | 01, 03, 05 and 07, lower road surface. | **8.5/10** | Broad changes in aggregate, tire wear, resurfacing boundaries, shoulder wear and repaired cracks that survive motion blur. |
| 5 | Everything beside the road runs in perfectly parallel strips | 01, 02 and 03, right side of the picture. | **8/10** | Soil, gravel, vegetation and drainage areas interrupting one another, with irregular transitions. |
| 6 | The windscreen reads as a gray dome | 03, 05 and 07, across the middle of the sky. | **8/10** | A much less uniform optical effect, with the center relatively clear and the edges more noticeable. |
| 7 | Traffic and bike blur break into individual images | 04, truck bumper and door bars. 06 and 07, controls and fingers. | **7.5/10** | Continuous streaks with a recognizable solid object underneath. |
| 8 | The landscape never changes direction | 01, 02, 05 and 07, central vanishing point. | **7.5/10** | Changes in grade, distant crests, changing sight distances and occasional gentle bends. |
| 9 | Cars lose their material separation | 01, 03 and 06, dark vehicles. 02, rear of the van. | **7/10** | Brighter upper surfaces, recognizable glass, a lighter rear detail, varied reflections and tire contact. |
| 10 | The image has a narrow range of interesting surface brightness | 01, 03 and 07, especially the road, vegetation and cockpit hardware. | **6.5/10** | More variation within individual surfaces, with occasional bright reflections and stronger differences between materials. |

The bridge's black shadow would score **10/10 during the actual crossing**. It ranks lower across the entire ride because the bridge appears relatively infrequently, and the riding screenshots don't capture the crossing itself.

The missing bolts underneath it barely matter.

## Claude's nine observations

| Observation | My verdict |
|---|---|
| Black bridge shadow | Absolutely correct. Fix it. |
| Tiling on the banks | Correct. The geometry of the banks bothers me even more. |
| Clean bridge concrete | Correct, medium priority. |
| Misplaced headlight glow | Correct. I found the likely cause in the code. |
| Stacked traffic blur | Correct. Particularly bad in 04. |
| Smooth median | One of the biggest problems in the game. |
| Flat trees | Correct, especially the repeated high crowns. |
| Brown-green land | Partly correct. The lack of variation matters more than the choice of brown. |
| Straight, flat road | Correct. A significant long-term problem. |

**The biggest thing missing from Claude's list is the road paint.** The second is the relationship between the shoulder, pavement and roadside drainage.

---

# 2. The one-second test

Imagine these pictures filling a phone screen while someone scrolls through short videos.

## 01 | 199 mph

In order:

1. The enormous perfectly white stripe.
2. The gray windscreen bubble.
3. The perfectly smooth silver guardrail and brown strip beside it.
4. The similarly shaped trees.
5. The black car with almost no readable material detail.

The sky and motorcycle would initially help fool me.

## 03 | 209 mph

1. The clean road stripe and extremely smooth asphalt.
2. The geometric brown embankment on either side of the bridge.
3. The windscreen outline.
4. The black wagon.
5. The unusually regular trees and power lines.

This is probably your **best overall picture to use as a benchmark**. It contains almost every important part of the game.

## 07 | 162 mph

1. The beige wall.
2. The white line beside that wall.
3. The tree shapes.
4. The duplicate edges around the handlebars.
5. The little black car ahead.

This is your weakest ordinary riding picture.

If you can make 07 look convincing, a considerable part of the game will improve with it.

One other thing. A visible pause hint instantly gives away a game in a clip. Keep it for new players, but use a clean riding frame for promotional captures.

---

# 3. Lighting and color

## What I measured

All seven riding pictures are 1456 × 1080.

I decoded the original JPEGs and measured brightness using weighted RGB luma, on a scale from 0 to 255. I used the first percentile for black level and the 99.9th percentile for the bright end so that individual compression artifacts and tiny illuminated pixels don't determine the result.

Sky and road values are medians from selected patches away from the motorcycle, traffic and paint.

| Picture | Black level | Overall median | Bright end | Upper sky | Asphalt |
|---|---:|---:|---:|---:|---:|
| 01 | 7 | 73 | 213 | 176 | 76 |
| 02 | 7 | 63 | 210 | 177 | 73 |
| 03 | 7 | 66 | 203 | 175 | 67 |
| 04 | 8 | 66 | 227 | 183 | 66 |
| 05 | 8 | 64 | 184 | 166 | 67 |
| 06 | 11 | 85 | 192 | 174 | 66 |
| 07 | 8 | 79 | 201 | 173 | 67 |

04 uses an unobstructed patch to the right of the truck. Road samples differ slightly in viewing distance and dampness.

### Actual RGB measurements

| Surface | Picture | Measured RGB |
|---|---|---|
| Upper central sky | 01 | 168, 176, 194 |
| Upper central sky | 03 | 167, 175, 193 |
| Low sky through windscreen | 03 | 132, 136, 147 |
| Asphalt | 03 | 66, 67, 71 |
| Solid white line | 03 | 166, 174, 187 |
| Near median | 07 | 130, 125, 118 |
| Dry bank | 03 | 68, 64, 48 |
| Black wagon upper door | 13 | 22, 24, 30 |
| Black wagon lower door | 13 | 17, 18, 22 |
| Black wagon roof | 13 | 71, 78, 90 |
| Black wagon side glass | 13 | 29, 34, 46 |
| Box truck rear door | 15 | 107, 113, 125 |

## Is the sky too dark?

**No. If anything, the upper sky is quite bright relative to the road.**

Your previous reference measurements were approximately:

| Area | Previous reference | Current 03 |
|---|---|---|
| Upper sky | 97, 110, 135 | 167, 175, 193 |
| Low sky | 130, 138, 153 | 132, 136, 147 through glass |
| Road | 85, 88, 91 | 66, 67, 71 |

These aren't matched camera angles or identical sampling regions, so treat them as directional comparisons.

The upper sky in 03 is about **2.6 times the encoded brightness of the road**. Your previous reference samples were about 1.25 times.

That is a meaningful difference.

However, an actual overcast action-camera recording can absolutely have a bright gray sky and dark pavement. Exposure mode, camera processing, weather and road dampness all affect it.

I wouldn't try to force the game to match the old reference numbers exactly.

The clouds look good. Leave them alone.

## Is the sky too detailed?

No. The sky is one of your strongest assets.

The problem is that it contains more convincing natural variation than the ground underneath it.

The difference makes the ground look synthetic.

## Black levels and highlights

Your blacks are already deep enough.

At the other end, only approximately **0.19% of 03 reaches a brightness of 200 or higher**. In 07 it's approximately 0.12%.

There is essentially no widespread highlight clipping.

That gives the image a slightly restrained, rendered appearance. Real action-camera footage often has a few very bright reflections from metal, glazing, painted markings and headlights, even on cloudy days.

I would introduce those through individual materials.

Raising the entire exposure would brighten an already bright sky.

## Saturation

Measured median HSV saturation:

| Sample | Saturation |
|---|---:|
| Whole picture 01 | 14.5% |
| Whole picture 03 | 14.7% |
| Whole picture 07 | 14.5% |
| Upper sky 03 | 13.4% |
| Asphalt 03 | 7.2% |
| Dry bank 03 | 33.8% |
| Median 07 | 9.8% |

There isn't a major global saturation problem.

The approximately 34% saturation of the dry bank surprised me. It is considerably more colorful than it feels because nearly the entire bank uses the same hue.

Give the land more variation before increasing global saturation.

## Distance fade

The fog is doing an important job correctly.

In 07, selected tree and skyline patches moving toward the vanishing point measured approximately:

| Region | Brightness | Saturation |
|---|---:|---:|
| Near trees | 61 | 14% |
| Middle trees | 67 | 14% |
| More distant trees | 89 | 12% |
| Distant mixed tree and haze region | 123 | 8% |

These are different objects at different apparent distances. They don't establish a precise atmospheric extinction curve.

They do show the expected reduction in contrast and color with distance.

**Keep the fog exactly as it is.**

## Is everything too evenly lit?

Locally, yes.

Globally, no.

The motorcycle already reaches very dark values. The sky is relatively bright. You have plenty of separation between those two.

Within the surfaces themselves, there is too little variation.

For example, an unobstructed patch of the median in 07 has a 10th-to-90th percentile brightness range of approximately **123 to 129**. A six-point spread across a huge foreground surface.

That is a material problem.

## Lighting tests I would actually run

Cade chooses from matched screenshots. Change one property, capture all three benchmark views, and restore the baseline before testing the next property.

These are experiments, in priority order.

| Test | Property | Current | Try |
|---|---|---:|---:|
| A | `Lighting.Overcast.Contrast` | 0.07 | **0.035** |
| B | `Lighting.OutdoorAmbient` | 88, 89, 92 | **98, 99, 102** |
| C | `Lighting.Ambient` | 46, 47, 50 | **57, 59, 63** |
| D | `Lighting.EnvironmentDiffuseScale` | 0.90 | **1.00** |
| E | `Lighting.Overcast.Saturation` | −0.12 | **−0.075** |
| F | `Lighting.ExposureCompensation` | 0.10 | **0.17** |
| G | `Lighting.Overcast.TintColor` | 252, 252, 255 | **255, 254, 253** |

My first bet is A. My second is B.

My least favorite is F because the sky may become too bright.

If A and B both improve individual pictures, try them together afterward.

### My proposed acceptance targets

| Surface | Screen RGB or brightness target |
|---|---|
| Ordinary asphalt | Brightness 74–85 |
| Darkest damp asphalt | 48–62 |
| Bright pavement variation | 86–100 |
| Upper sky | Keep close to current |
| Low sky | Brightness 132–155 |
| Black car upper door | 32–45 |
| Black car lower door | 17–25 |
| Black motorcycle | Preserve the current black character |
| Small chrome reflections | Occasional brightness 200–235 |
| Whole-frame first percentile | Approximately 7–13 |

These are artistic targets, not universal camera specifications.

Do not compensate for the bridge shadow with global lighting changes.

Do not change the clouds, atmosphere, fog, clock time, shadow softness, specular scale or lighting style.

Roblox supports the proposed controls through its existing [global lighting properties](https://create.roblox.com/docs/environment/lighting) and [color correction effects](https://create.roblox.com/docs/environment/post-processing-effects).

---

# 4. What a helmet camera does differently

There are two separate challenges here. The camera's movement and the way the camera records the world.

Your movement system already has a lot of the right ingredients.

## The camera height

I checked the current configuration.

- Normal eye height is 1.22 m.
- Tucked eye height is 1.14 m.
- Automatic tuck reaches 45%.
- The normal field of view is 96°, with up to 18° added at speed.

At 209 mph, the configured field-of-view formula produces approximately 106.5° vertically, before any player override.

The cockpit placement is believable for a low-mounted camera on a rider leaning over a sport motorcycle.

**Keep the height, position, lean and field of view.**

## Exposure

A real action camera can adjust exposure as the amount of visible sky changes. Some cameras also perform substantial local tone mapping and highlight recovery.

An action camera's shutter, exposure compensation and sharpening are configurable, so there isn't a single correct camera appearance. [GoPro camera manual, Protune](https://gopro.com/content/dam/help/hero9-black/manuals/HERO9Black_UM_ENG_REVA.pdf#page=71).

For Cruise, I would keep exposure steady on open road.

For an extended dark scene, a scripted exposure transition is practical because you know where the tunnel begins and ends.

I wouldn't add random exposure fluctuations to ordinary riding.

## Sharpening, noise and compression

| Camera characteristic | Would it help? | Roblox approach |
|---|---|---|
| Mild optical sharpening | Somewhat | Improve the original material textures and normal maps. |
| Fine sensor noise | Very little in daylight | Skip it. |
| Video compression | No | Let recording and online video compression happen naturally. |
| Softness near the lens edges | Slightly | No supported general-purpose image-processing solution I would recommend under your limits. |
| Chromatic aberration | Very little | Skip it. |
| Rolling shutter | Slightly | You already approximate it. Keep it subtle. |
| Exposure adaptation | Yes, in longer dark areas | Script the existing exposure property against known scene boundaries. |
| Vibration | Yes | Your existing independent movement sources are a good approach. |

Roblox's documented post-processing effects don't provide arbitrary image-space sharpening, optical distortion or directional motion blur. I wouldn't build cheap-looking imitations.

## The movement

The camera code has separate responses to bumps, engine vibration, gusts and flutter. That is good.

The issue I can see in the stills is that the amount of blur applied to the bike sometimes exceeds what the surrounding camera image suggests.

In 07, the horizon looks relatively settled, yet the handlebar controls have multiple distinct edges.

The current configuration uses:

- Bike movement multiplier of 4.
- Maximum bike streak of 0.018 m.
- Dash maximum streak of 0.0035 m.

Eventually I'd compare the existing bike blur against a multiplier of **3.2** with a maximum of **0.014 m**.

Keep the eight samples and current dash setting for that comparison.

This is a lower-priority experiment. I can't establish the movement quality from frozen frames.

## The windscreen

I measured the brightness immediately across its upper edge.

| Picture | Outside | Inside | Approximate drop |
|---|---:|---:|---:|
| 01 | 146 | 128 | 12.3% |
| 02 | 167 | 144 | 13.8% |
| 03 | 141 | 123 | 12.8% |
| 05 | 154 | 138 | 10.4% |
| 06 | 155 | 134 | 13.5% |
| 07 | 153 | 137 | 10.5% |

Some natural cloud variation is included. These are adjacent-pixel comparisons.

I read the windscreen test results. Cade deliberately selected the halfway version because the clearer versions felt invisible.

I understand that preference.

The remaining problem is the **uniformity** of the tint across the dome.

For a later material pass, I'd retain the currently approved appearance around the lower sides and develop a single windscreen texture with the following apparent opacity:

- Upper central area approximately 4–6%.
- Middle area approximately 7–9%.
- Outer sides approximately 10–13%.
- Lower corners approximately 13–16%.

Keep the current silhouette and black lower strips. This may require correcting the mesh UVs first.

I wouldn't spend another day cycling through single transparency values.

---

# 5. The overpass

## The black shadow is genuinely broken

This was the most extreme measurement in the entire review.

In 08 I sampled a narrow strip of pavement between x811 and x903, moving down the image through the bridge shadow.

| Image row | Median brightness |
|---:|---:|
| 674 | 75 |
| 680 | 39 |
| 686 | 3 |
| 692 | **0** |
| 698 | 8 |
| 707 | 31 |
| 716 | 61 |
| 728 | 85 |

Around 95% of the sampled pixels at rows 692–694 were pure black.

In 09, another sample beneath the bridge was entirely RGB 0, 0, 0.

The transition actually has a gradient. The center becomes so dark that the gradient reads as a black band.

Your code applies real bridge shadows and an additional black Beam with 45% opacity. The combined result is excessive.

### First experiment

In `Speed/Roadside.luau`, disable the two artificial shade Beams.

Keep every physical bridge component and its cast-shadow setting unchanged.

Measure the result before deciding how much additional shade is required.

If some artificial shade is still helpful, test:

| Position along Beam | Transparency |
|---:|---:|
| 0.00 | 1.00 |
| 0.20 | 0.975 |
| 0.40 | 0.94 |
| 0.60 | 0.94 |
| 0.80 | 0.975 |
| 1.00 | 1.00 |

That is a maximum additional opacity of 6%.

Use 24 segments and a total shaded length of 21 m.

If the road remains excessively dark with those Beams disabled, isolate the deck and girder shadows separately. Test whether the five shadow-casting girders are producing unnecessary additional darkening under the already shadow-casting deck.

### Target brightness

These are proposed final screenshot values under the existing cloudy conditions.

| Surface | Measured example | Desired appearance |
|---|---:|---:|
| Open asphalt | 75–88 | Preserve |
| Asphalt under bridge | 0–13 | **42–58** |
| White paint under bridge | Almost disappears | 95–135 |
| Exposed end wall | 97 | 90–115 |
| Shaded end wall | 11 | 42–65 |
| Girder faces | 28–37 | 30–50 |
| Deep gaps between girders | Very dark | 15–27 |
| Rubber bearings | Unclear | 14–25 |

Aim for the road beneath the bridge to retain approximately **55–70% of the nearby open-road encoded brightness**.

It must remain possible to see the pavement texture and painted lines.

At 209 mph, crossing an 11 m wide bridge takes approximately **0.118 seconds**.

At 60 fps, that's seven frames.

Keep exposure essentially unchanged during that crossing. The natural shadow should move over the motorcycle and pavement. A noticeable exposure pump would feel artificial.

## Proportions

The basic bridge dimensions are reasonable.

| Component | Current | Recommendation |
|---|---:|---|
| Overall length | 52 m | Keep |
| Road width above | 11 m structure | Keep |
| Vertical clearance | 5.4 m | Keep |
| Deck and girder depth | 1.3 m | Keep |
| Deck slab | 0.25 m | Keep |
| Girder width | 0.55 m | Keep approximately 0.45–0.60 m |
| Girder spacing | 2 m | Keep |
| Center pillars | 0.58 m diameter | Visually thin. Improve the support arrangement before making them wider. |

The 5.4 m clearance is believable for this road class. FHWA's [bridge superstructure reference manual](https://www.fhwa.dot.gov/bridge/pubs/nhi15047.pdf#page=37) discusses freeway clearances around 4.88 m with additional resurfacing allowance.

The main structural weakness is the relationship between the deck, the center supports and the ground.

## What I'd change

### A. Replace the thin railing

08 looks like a pedestrian bridge from an older driving game.

For a fictional road carrying vehicles over a major highway, I'd use a solid concrete parapet.

Proposed dimensions:

- Height above the upper roadway **1.07 m**.
- Bottom thickness 0.43 m.
- Top thickness 0.25 m.
- Sloped traffic-facing lower section 0.32 m high.
- Outside lip 0.05 m.
- Main concrete RGB **145, 143, 137**.
- Darker underside RGB **100, 99, 95**.

A 1.07 m parapet has real-world precedent. [FHWA bridge railing examples](https://highways.dot.gov/media/24736#page=14).

This is an artistic construction recommendation for the game.

A single extruded mesh per side would give you the correct profile and eliminate dozens of individual thin railing Parts.

### B. Make the bridge sit on something

At present the long beams appear to merge directly into the concrete supports.

Add:

| Detail | Size | Color RGB |
|---|---|---|
| End bearing shelf | 0.65 m deep, 0.30 m tall | 120, 118, 113 |
| Rubber bearing pads | 0.45 × 0.40 × 0.12 m | 39, 41, 42 |
| Bearing steel plates | 0.50 × 0.45 × 0.025 m | 88, 89, 87 |
| Girder end darkening | Last 0.40 m | 12% darker |
| Center cap | Approximately 1.4 m wide, 0.95 m deep | 126, 124, 119 |

Your earlier Blender `Highway/structures.py` already contains bearing and drainage geometry. Reuse those ideas.

Don't let any larger pier or cap intrude into the rideable lane or existing wall collision boundary.

There is another detail worth checking. The numeric loop used to distribute the center pillars uses fractional stepping from −3.9 to 3.9. I can see three distinct pillars in 08. Use explicit positions if four are intended.

### C. Weather the concrete

The current Roblox Concrete material gives it a fine surface, but very little sense of age.

| Detail | Proposed size and frequency | Treatment |
|---|---|---|
| Formwork divisions | 2.4 × 1.2 m | 3–5% brightness variation |
| Construction joints | Every 4–6 m, 0.012–0.022 m wide | RGB 83, 82, 78 |
| Water streaks | 0.06–0.35 m wide, 0.5–2.2 m long | RGB 91, 89, 81 at 10–23% blend |
| Large runoff stain | One or two per visible face | 0.8–1.8 m wide |
| Lower dirt band | Bottom 0.35–0.70 m | 15–25% darker |
| Form tie holes | 0.025–0.035 m diameter | Baked into the texture |
| Efflorescence | Small irregular pale patches | RGB 172, 170, 160 at 8% blend |
| Concrete roughness | 0.72–0.88 | Vary across the surface |

Concentrate staining beneath joints and drainage outlets.

Perfectly random dirt is also artificial. Real dirt has a reason to be where it is.

### D. Drainage

Put one drainpipe near each outer end wall.

- Diameter 0.14 m.
- Offset 0.12 m from the wall.
- Two small brackets approximately 2 m apart.
- RGB 103, 105, 103.
- Rust or mineral staining beneath its exit, approximately 0.6 × 1.2 m.

### E. Fix the end walls and banks

This matters much more from the seat than the bearing pads.

In 14 and 16 the earth forms an extremely regular wedge with a perfectly straight upper edge. The dark exposed strip beside the concrete makes it look like a model sitting on a separate stand.

The current earth builder uses a central block and two WedgeParts, all receiving the same grass material.

Replace the visible embankment faces with an irregular, reusable low-poly mesh.

- Nominal slope approximately 1 vertical to 2.3–3 horizontal.
- Vary the bottom boundary by ±1.2 m.
- Vary the crest by ±0.18 m outside the upper road.
- Extend the terrain into the concrete by approximately 0.15 m to hide gaps.
- Round the transition into the natural ground over 3–6 m.
- Add three or four patches of exposed soil per bank.
- Place 4–8 small bush clumps near the toes and ends.

Use a 2048 × 1024 color texture covering approximately 30 × 15 m, with broad weathering variation and a smaller repeating grass detail.

The existing clear-out in `Roadside.near` also removes plants across a large area around the potential bridge. That helps explain why the bridge approaches look so empty.

### What should be geometry?

**Geometry:** parapet, girders, cap, supports, end walls, wing walls, bearing pads, drainpipes and uneven bank silhouette.

**Textures:** joints, panel divisions, runoff, holes, small brackets, rust, exposed aggregate and soil variation.

The bridge doesn't need thousands of Parts.

---

# 6. The signs

The signs are much better than I expected.

The green, white borders and placement immediately communicate an American highway.

The biggest problems are the arrows, proportions of the small exit plaques, and the fact that the road promises exits that never exist.

I compared these against the [FHWA freeway signing guidance and size tables](https://mutcd.fhwa.dot.gov/pdfs/11th_Editionr1/Chapter2er1.pdf#page=13).

## What I measured

In 11:

- Left panel width approximately 210 pixels.
- Left panel height approximately 111 pixels.
- Principal capital letter height approximately 17 pixels.
- Down-arrow width approximately 12 pixels.

The panel is 5.6 × 3 m in your code.

That gives an apparent capital height of approximately **0.46 m** and an arrow width of approximately **0.32 m**.

The principal lettering is already reasonably sized.

The arrows are much too small.

In 12, the main capital measures approximately 23 pixels on a panel roughly 120 pixels tall. That works out to approximately 0.48 m.

## Recommended sign design

| Element | Current | Proposed |
|---|---:|---:|
| Overhead panel | 5.6 × 3 m | 5.6 × 2.6 m for short names |
| Roadside exit sign | 4.6 × 2.5 m | 4.6 × 2.2 m, expand for long names |
| Main overhead capital height | Approximately 0.46 m | 0.41–0.51 m |
| Lowercase letter height | Varies | 0.305–0.38 m |
| Distance numeral | Font dependent | 0.38 m |
| Distance wording | Font dependent | 0.254–0.305 m |
| Border width | Approximately 0.046 m | 0.051 m |
| Corner radius | Approximately 0.185 m | 0.28–0.305 m |
| Exit plaque | 1.7 × 0.55 m | **2.90 × 0.76 m** for one or two digits |
| Exit plaque word height | Small | 0.254 m |
| Exit plaque numeral height | Small | 0.381 m |
| Down-arrow width | Approximately 0.32 m | **0.82–0.92 m** |

The real design process sizes the lettering first and the panel around it. Use your SurfaceGui's measured rendered letter bounds, because font size doesn't equal visible capital height.

The official two-digit exit plaque is approximately 2.90 × 0.76 m. See [FHWA Table 2E-1](https://mutcd.fhwa.dot.gov/pdfs/11th_Editionr1/Chapter2er1.pdf#page=8).

### Spacing

- Upper margin approximately 0.40–0.45 m.
- Lower margin approximately 0.35–0.45 m.
- Horizontal margin at least 0.41 m.
- Gap between the destination and secondary copy approximately 0.27–0.34 m.
- Border inset approximately 0.07 m.

These follow the general proportions in [FHWA guide sign spacing and border guidance](https://mutcd.fhwa.dot.gov/pdfs/11th_Edition/Chapter2e.pdf#page=15).

## Stop using the text character for the arrow

`Roadside.luau` uses a Unicode arrow and spaces to position it.

That is immediately apparent in 11.

Draw one reusable white downward lane-assignment arrow, with:

- Head width 0.86 m.
- Overall height approximately 0.62 m.
- Shaft width 0.16 m.
- Broad angled shoulders.
- Flat, solid fill.

Use the official arrow proportions as the reference. FHWA recommends a down-arrow head approximately twice the height of the principal capitals. [Guide sign arrow guidance](https://mutcd.fhwa.dot.gov/pdfs/11th_Edition/mutcd11thedition.pdf#page=255).

Place the arrows at explicit world-space lane centers.

Your four lane centers are approximately:

- −5.25 m.
- −1.75 m.
- 1.875 m.
- 5.625 m.

In 11 the two arrows are too close together relative to the lanes they should identify.

There is also a fundamental signing problem. Two arrows indicate the left portion and one indicates the exit, leaving another lane unexplained.

If all four lanes continue indefinitely, remove the lane-specific arrows and EXIT ONLY message until there is a credible reason for them.

## Color and material

The current green of 0, 84, 58 produces approximately RGB 33, 65, 57 in 11 and 8, 46, 32 in 12.

The atmospheric difference is convincing.

I'd try:

| Material | RGB |
|---|---|
| Guide sign green | 0, 91, 65 |
| Lettering | 232, 234, 230 |
| Yellow exit panel | 239, 185, 36 |
| Black lettering | 23, 24, 23 |
| Back of panel | 132, 136, 137 |
| Galvanized supports | 119, 124, 126 |
| Mounting hardware | 83, 88, 91 |

Keep the face matte, with roughness around 0.45–0.55 and metalness 0.

Reflective sign sheeting returns headlight illumination toward its source. Ordinary metalness and mirror reflectance won't reproduce that behavior.

During cloudy daylight, use slightly brighter lettering and subtle variation in the sheeting. Don't make the entire sign glow.

A later night scene could use a controlled increase in sign-face brightness based on distance and angle.

## Height and positioning

Your overhead panels currently extend down to **6.25 m** above the road. That is good.

The normal US minimum overhead clearance is approximately 5.18 m, and freeway guide signs beside the roadway generally have a minimum mounting height of approximately 2.13 m. [FHWA mounting requirements](https://mutcd.fhwa.dot.gov/pdfs/11th_Edition/Chapter2A.pdf#page=21).

| Component | Current assessment |
|---|---|
| Overhead panels | Good. Keep 6.0–6.25 m clearance. |
| Roadside exit sign | Raise bottom from 2.10 to 2.20 m. |
| Main roadside sign lateral clearance | Approximately 2 m from the pavement edge. Good. |
| Right gantry support | Approximately 2 m clear. Good. |
| Speed-limit sign | Move its center from x12.7 to x13.25 m for more shoulder clearance. |
| Gantry left support | Visually needs a properly integrated mounting base at the median. |

The speed-limit sign is currently 1.5 × 1.9 m. A conventional freeway R2-1 size is approximately **1.22 × 1.52 m**. [FHWA regulatory sign sizes](https://mutcd.fhwa.dot.gov/pdfs/11th_Editionr1/Chapter2br1.pdf#page=4).

## Structural details

11's truss looks slightly like black scaffolding.

I would add:

- Main support tubes approximately 0.25–0.32 m across.
- Diagonal braces 0.08–0.10 m.
- Two horizontal aluminum channels behind each sign, approximately 0.10 m deep.
- Rear mounting rails at 0.75–1.1 m intervals.
- Narrow edge thickness around 0.04–0.06 m.
- Concrete footing approximately 0.8 × 0.8 m where visible.
- A catwalk approximately 0.65 m wide behind selected larger assemblies.
- On selected gantries, two small lighting housings per panel on 0.75 m arms.

No actual dynamic lights are needed during daytime.

Also check the left tower's bracing in `gantry()`. Its base uprights use a narrower Z spacing, while the diagonal bars retain the full width. That can create visibly disconnected members.

## Sign continuity

This matters more than bolts.

The sign list currently changes from one fictional destination or exit number to another without coordinating the full journey.

A sign promising an exit in one mile should lead to another sign relating to the same exit approximately 800 m later, followed by an appropriate junction.

Until you build exits, favor:

- Through destinations.
- Distance signs.
- Route information.
- Speed limits.
- Mile markers.
- Occasional driver information.

The rest-area sign should use a blue background. [FHWA service signing guidance](https://mutcd.fhwa.dot.gov/pdfs/11th_Edition/mutcd11thedition.pdf#page=524).

## Other roadside features

Proposed artistic distribution for Cruise:

| Asset | Frequency |
|---|---|
| Mile markers | Every 1,609 m |
| Optional intermediate distance markers | Every 805 m |
| White right-side reflectors | Every 75–110 m |
| Yellow median reflectors | Every 75–110 m, staggered |
| Raised pavement markers, if used | Every 24–36 m |
| Speed-limit signs | Approximately every 3,000–6,000 m |
| Large directional signs | Current 2,700–4,320 m frequency is reasonable |
| Overpasses | Current 2,700–4,320 m frequency is reasonable |
| Maintenance access or fenced opening | Every 1,500–3,500 m |
| Camera or traffic-monitoring pole | Occasionally, approximately every 5,000–12,000 m |
| Lighting poles | Around selected interchange areas, approximately 40–55 m apart |
| Chevron boards | None on perfectly straight highway |
| Reinforced guardrail transitions | At bridge approaches where appropriate |

The current 36 m reflector spacing feels busy and European. FHWA's mainline tangent delineator guidance is approximately 61–162 m. [FHWA Chapter 3G](https://mutcd.fhwa.dot.gov/pdfs/11th_Edition/part3.pdf#page=82).

---

# 7. The cars

## Picture 13 | Black wagon

The shape is good enough.

The stance is believable.

The shadow works.

The upper glass has a convincing patch of reflected sky, but most of the remaining vehicle collapses into a nearly black silhouette.

I measured:

- Roof brightness 77.
- Upper door brightness 24.
- Lower door brightness 18.
- Rear bumper brightness 11.
- Side glass brightness 34.

The weak point is the transition between the roof, shoulder and upper door.

A real black car under an enormous overcast sky has a recognizable band of soft reflected landscape and bright sky along its upper surfaces.

It doesn't need to become glossy black plastic.

## Picture 14 | Oncoming wagon

The front is the least convincing part of this car.

The issues:

1. Misaligned headlight glow.
2. Bright round headlights sitting in otherwise dark housings.
3. A completely blank windshield.
4. Flat gray glazing.
5. Wheels with extremely even shading.
6. A grille with very little surrounding material variation.

## Picture 15 | Box truck

The silhouette is strong. I would keep it.

The rear box is too clean and evenly shaded.

The central rear-door sample has a brightness range of roughly 112–114. The side panel has roughly 101–106.

That looks like a newly constructed white box.

Give it:

- A darker lower 0.35 m.
- Gray-brown dirt behind the wheel assembly.
- Slightly different left and right door brightness.
- Weathering around the hinges.
- A thin reflective strip approximately 0.05 m high.
- Two small upper marker lamps.
- A slightly patchy roof-edge stain.

Keep the existing tire shadow.

## What actually matters at 15–60 m?

At 209 mph, a 1.85 m wide car near the center of your current view projects to approximately:

| Distance | Approximate width |
|---:|---:|
| 15 m | 50 px |
| 30 m | 25 px |
| 60 m | 12 px |
| 200 m | 4 px |
| 400 m | 2 px |
| 800 m | 1 px |

These are geometric projections using the current vertical field-of-view formula.

At 60 m, nobody can read panel gaps or count wheel spokes.

They can see:

- A bright roof.
- A darker body.
- A window band.
- Two recognizable lamps.
- A grounded shadow.
- The correct silhouette.

Prioritize those six things.

## Paint

Your existing car-generation script uses approximately 0.26 roughness for all seven passenger cars.

Give them modest material variation.

These are proposed starting colors for representative examples. Continue randomizing the colors within the whole fleet so a particular model isn't always the same color.

| Vehicle | Example paint RGB | Clean roughness | Lower dirty roughness |
|---|---|---:|---:|
| Compact | 155, 160, 164 | 0.32 | 0.45 |
| Coupe | 51, 66, 87 | 0.21 | 0.32 |
| Hatchback | 204, 206, 202 | 0.29 | 0.41 |
| Sedan | 73, 78, 85 | 0.24 | 0.36 |
| Wagon | 65, 69, 76 | 0.28 | 0.40 |
| SUV | 91, 94, 95 | 0.27 | 0.41 |
| Minivan | 164, 164, 156 | 0.33 | 0.46 |
| Van | 209, 209, 202 | 0.38 | 0.53 |
| Box truck cab | 111, 117, 124 | 0.35 | 0.49 |
| Box body | 190, 192, 189 | 0.55 | 0.68 |
| Semi cab | 110, 49, 43 | 0.28 | 0.43 |
| Trailer | 182, 184, 180 | 0.48 | 0.62 |

Paint metalness should generally remain 0 for your simplified clear-coated paint approximation. Give exposed metal its own treatment.

Suggested fleet colors:

- 25% white.
- 20% gray.
- 17% black.
- 14% silver.
- 10% dark blue.
- 6% muted red.
- 5% beige.
- 3% dark green.

No real branding or registered license plates.

A blank recessed plate area with a slightly lighter, dirty rectangular surface approximately 0.30 × 0.15 m would help the rear silhouette. Leave it free of registration numbers and real jurisdiction artwork.

## Windows

Keep the windows opaque.

Current color 34, 39, 47 and reflectance 0.12 are a reasonable base.

Give the glazing a vertically graded texture.

| Area | RGB |
|---|---|
| Upper windshield | 66, 74, 85 |
| Lower windshield | 29, 34, 40 |
| Upper side glass | 46, 53, 63 |
| Lower side glass | 22, 26, 31 |
| Rear glass | 31, 36, 43 |
| Seals | 12, 14, 16 |

Bake two or three extremely soft interior headrest shapes into selected windows.

A car with readable interior darkness feels occupied. A completely uniform dark pane feels painted.

No modeled passenger interiors are necessary.

## Wheels

- Tire rubber RGB 27, 28, 29.
- Tire sidewall roughness 0.78.
- Tire shoulder roughness 0.64.
- Average wheel alloy roughness 0.34.
- Exposed wheel metalness 0.7–0.9.
- Slightly darker inner wheel cavity.

I would use baked rotationally softened spokes while vehicles are moving.

The existing traffic system moves the complete wheel meshes with the vehicle. It doesn't establish individual wheel rotation in the supplied script.

At highway speeds a subtle rotational averaging of the spoke pattern would be more useful than adding real spinning high-detail wheels to every car.

## The headlight error

I measured the visible right-hand lamp in 14 around x597, y586. Its larger glow is concentrated around y608.

That is approximately **22 pixels below the bright source**.

I found the probable cause.

`Traffic.glare()` uses the bounding box of the entire front light assembly to estimate the light position.

The bounding box includes unlit pieces.

I sampled the actual bright portions of `Lamps_glow.png` against the UVs and geometry in the exported vehicle meshes.

These are approximate source-derived lamp centers, converted to the game's convention of forward being negative Z. X is the magnitude from the center, averaged between sides.

| Vehicle | X | Height Y | Z |
|---|---:|---:|---:|
| Compact | ±0.455 | 0.615 | −1.432 |
| Coupe | ±0.413 | 0.609 | −1.909 |
| Hatchback | ±0.479 | 0.704 | −1.797 |
| Minivan | ±0.648 | 0.629 | −2.114 |
| Sedan | ±0.473 | 0.642 | −1.999 |
| SUV | ±0.637 | 0.739 | −2.136 |
| Wagon | ±0.475 | 0.644 | −2.061 |
| Van | ±0.728 | 1.033 | −2.570 |
| Truck | ±0.785 | 0.792 | −6.881 |
| Semi | ±0.890 | 1.192 | −10.841 |

Verify the imported orientation and each side individually in Studio. The van's existing 0.083 m lowering also needs to apply to its lamp anchors.

For the wagon, the bounding-box method produces a height of roughly 0.557 m. The measured bright material is around 0.644 m.

That difference is **0.087 m**.

The semi's bounding-box estimate is even further away from the measured illuminated region.

Use explicit anchors derived from the illuminated geometry. Avoid the additional camera-relative offset when aligning them. Roblox supports positioning a [BillboardGui on an Attachment](https://create.roblox.com/docs/reference/engine/classes/BillboardGui).

### Lamp settings to try

| Property | Current | Proposed |
|---|---:|---:|
| `HeadGlow` | 3 | 3.0 |
| `TailGlow` | 3 | 2.3 |
| `BrakeGlow` | 9 | 7.5 |
| `Glare` | 0.75 | **0.38** |
| `GlareSize` | 1.4 m | **0.85 m** |
| Minimum glow image size | 5 px | 3 px |
| Modern white | 241, 242, 235 | 238, 242, 246 |
| Older white | 225, 208, 174 | 235, 224, 200 |
| Blinker | 255, 148, 30 | Keep |

Try the alignment fix before changing brightness.

The current glow is large enough to look like a fog lamp floating in front of the bumper.

## Picture 20 | The new dirt

**Visually, I like the overall direction.** The lower doors of the red SUV have just enough variation. The silver wagon is more subtle.

I would keep approximately 80–90% of the visible strength on the SUV.

I'd try:

- `LOW = 0.20`.
- `WHEEL = 0.42`.
- Dirt RGB 83, 78, 69.
- Maximum amount 0.58.
- Increase dirty-area roughness by 0.10–0.14.

However, **do not upload the current dirt textures yet.**

I found two actual problems.

### Problem A. The paint mask is being destroyed

Your corrected car textures have an alpha mask that prevents the body tint from coloring the grille, chrome and trim.

`Traffic/dirt.py` reads from `exports/softer`, then replaces the complete alpha channel with `1 - amount`.

I checked every exported PNG.

| Vehicle | Fully protected pixels in `fixed` | Fully protected pixels in `dirty` |
|---|---:|---:|
| Compact | 203,233 | 0 |
| Coupe | 268,391 | 0 |
| Hatchback | 294,389 | 0 |
| Minivan | 206,762 | 0 |
| Sedan | 456,834 | 0 |
| SUV | 262,832 | 0 |
| Wagon | 454,288 | 0 |

That would risk bringing back the black trim and grille problem previously fixed in version 77.

It also loses RGB information. In the wagon texture, I counted 47,732 formerly protected pixels with meaningful color that are effectively black in the dirty export.

The correct bake should:

1. Start with the fixed textures.
2. Preserve their RGB even where the alpha channel is zero.
3. Retain the original paint mask.
4. Apply the dirt to color independently.
5. Calculate `newMask = originalMask × (1 - dirtAmount)`.
6. Verify that every originally protected pixel remains protected.

Use straight or channel-packed RGBA throughout the bake, with no accidental destruction of RGB under zero alpha.

Roblox's [TintMask documentation](https://create.roblox.com/docs/art/modeling/surface-appearance) confirms that fully transparent mask areas receive no SurfaceAppearance color tint.

### Problem B. The dirt spray points the wrong way

I checked the actual position data inside `Traffic.glb`.

For the wagon, the front lamps occupy positive Z from approximately 1.814 to 2.112 m. The rear lamps occupy negative Z from −2.069 to −1.849 m.

The other passenger cars follow the same orientation.

The dirt generator assumes the raw GLB mesh faces negative Z.

Its current calculation is:

`back = spot[..., 2] - z - radius`

For that exported geometry, the distance behind the wheel should be:

`back = z - spot[..., 2] - radius`

This is separate from the coordinate convention used when driving the cars in Roblox.

Correct both problems before judging the final dirt from the seat.

---

# 8. Traffic

## The existing behavior is substantially better

Round 3's major traffic recommendations have made it into the game.

You now have:

- Multiple following personalities.
- Actual brake lights.
- Blinkers.
- Gradual lane changes.
- Protection against three lanes being occupied side by side.
- A rider-aware check before moving over.

Keep all of that.

The reported lane-change tests are especially encouraging.

## Is there enough traffic?

Your current configuration contains:

- 20 same-direction vehicles.
- 14 oncoming vehicles.
- 950 m ahead.
- 180 m behind.
- Some additional recycling distance.

That corresponds roughly to 15–18 same-direction vehicles per kilometer of highway and 11–13 oncoming, depending on actual placement and recycling.

That is believable for lightly traveled freeway conditions.

I wouldn't add more complete vehicles yet.

## The speeds feel too neatly sorted

The current lane speeds are:

| Lane, right to left | Current mph | Proposed mph |
|---|---:|---:|
| Right | 52–58 | **54–67** |
| Second | 64–72 | **61–74** |
| Third | 74–82 | **65–80** |
| Left | 86–96 | **71–86** |

The present ranges barely overlap.

That creates four separate conveyor belts.

The US National Traffic Speeds Survey measured an overall average free-flow freeway speed of 70.4 mph in its 2015 survey. Conditions vary substantially by road and region. [NHTSA National Traffic Speeds Survey III](https://rosap.ntl.bts.gov/view/dot/35961).

For Cruise, occasionally allow a faster vehicle to travel in the second or third lane. Occasionally put a slower passenger vehicle in the left lane so other drivers have a reason to change lanes.

I would reserve 87–94 mph for approximately 3–5% of passenger cars.

## Vehicle mix

You currently assign vehicles cyclically by lane. That guarantees variety inside the simulation, but also creates recognizable repetition.

The oncoming slow lane is particularly truck-heavy because all of its choices are commercial vehicles.

I'd target this fictional interstate mix:

| Type | Share |
|---|---:|
| SUV and crossover | 25% |
| Sedan | 21% |
| Hatchback and compact | 13% |
| Wagon | 6% |
| Minivan | 7% |
| Coupe | 5% |
| Cargo van | 8% |
| Box truck | 5% |
| Semi | 10% |

This is an artistic compromise. Actual vehicle-distance data shows that commercial traffic can account for a much larger share of rural interstate travel. [FHWA highway statistics](https://www.fhwa.dot.gov/policyinformation/statistics/2023/pdf/vm1.pdf#page=1).

Eventually, an unbranded pickup would improve the American setting more than a fourth sedan variation.

## What real drivers do that you would notice

At 150–250 mph, tiny steering corrections in a distant car barely register.

These things do register:

- A slow group behind a truck.
- A quicker sedan entering the passing lane.
- Brake lights appearing progressively through a group.
- A large empty stretch after a cluster.
- A vehicle returning to the right after overtaking.
- A truck briefly appearing beside another truck.

Your `Traffic:change()` currently includes a fairly frequent random desire to move over.

I'd try:

- `Restless = { 12, 32 }` seconds.
- Require a speed disadvantage of 2.5 m/s before deciding to overtake.
- Maintain the 1.5 s indicator warning.
- Maintain the current 3.4–4.5 s passenger-car movement.
- Maintain the 1.5× truck duration.
- Return slower vehicles toward the right after 5–12 s of clear space.
- Keep the current following personalities.

Add a very small persistent lane-position wander only if the current traffic still looks robotic in motion.

Maximum lateral variation:

- Cars ±0.08 m.
- Trucks ±0.04 m.
- Slow variation over 5–10 seconds.
- Disable during lane changes.

I'd reuse the existing car-position calculation. No new physics.

## Traffic ahead

The following is my proposed visual distribution at ordinary high-speed cruising.

| Distance | Expected same-direction appearance |
|---|---|
| 0–60 m | Usually 0–2 vehicles, occasionally a close pass |
| 60–200 m | 2–4 recognizable vehicles |
| 200–400 m | 2–5 small silhouettes |
| 400–800 m | 4–7 tiny, increasingly hazy silhouettes |
| Beyond 800 m | Faint indications of vehicles or lights |

Allow substantial deviation. Some stretches should be empty.

Create groups of 3–5 vehicles over 100–190 m, separated by occasional 120–250 m openings.

At 200 mph against 70 mph traffic, a 200 m opening takes approximately 3.44 seconds to close.

That is enough breathing room.

## Fairness

Keep the existing protection distances, the `Row = 30` rule and both-lane reservation during changes.

Do not reduce the protection distance to manufacture excitement.

For a rider traveling 250 mph against a 70 mph vehicle, the closing speed is approximately 80.5 m/s. A four-second lane change can consume hundreds of meters of available space.

The current acceleration allowance is valuable.

Run the existing `LaneCheck` and `TrafficCheck` tests after any traffic changes. Require zero new three-lane blockages, overlapping vehicles and lane changes into the rider.

---

# 9. Traffic blur up close

**Keep the length. Keep six samples. Change what each sample contains.**

I traced the problem in both 04 and 13.

## Why the blocks appear

At maximum visibility, the six current copies have approximately these transparency values:

| Copy position | Current transparency |
|---:|---:|
| −0.500 | 0.857 |
| +0.500 | 0.833 |
| −0.333 | 0.800 |
| +0.333 | 0.750 |
| −0.167 | 0.667 |
| +0.167 | 0.500 |

This compensation assumes a particular overlap relationship.

At an exposed edge, individual layers become visible. Reflective tape, door bars, wheel spokes and lamps are especially unforgiving.

At 264 mph, passing a semi traveling approximately 55 mph, your current shutter and multiplier produce a streak around **1.09 m long**.

The spacing between neighboring samples is approximately 0.18 m.

The lower reflective strip in your semi model is only 0.08 m tall.

That helps explain the large, separated bumper copies in 04.

## First test. Remove fine detail from copies

For ordinary passenger cars, copy:

- Body.
- Glass.

Exclude:

- Wheels.
- Front lamps.
- Rear lamps.
- Chrome.
- Blinkers.
- Glare.
- Any separate fine trim pieces.

Keep the real car intact.

For the van and box truck, start with Paint, Box and Glass where those groups exist. Omit detailed undercarriage groups from the copies.

## The semi needs its own blur model

I inspected `Traffic/semi.py`.

The reflective tape is part of `Semi_Trailer` itself. The door bars and hinges are in `Semi_Pale`.

Simply skipping the small lamps cannot fix all the blocks.

Create an extremely simple **blur-only version** of the trailer.

- Width 2.60 m.
- Length 16.15 m.
- Height 2.90 m.
- Bottom 1.20 m above the road.
- Top 4.10 m.
- Center height 2.65 m.
- Center longitudinal offset approximately 2.805 m, verified against the imported model before use.
- Follow the actual trailer color.
- Use a plain or very lightly shaded surface.
- No reflective tape.
- No hinges.
- No door bars.
- No bumper.
- No undercarriage.
- No lamps.

This can be one simple Part per copy, replacing the current detailed trailer copies.

The solid original retains all of its real details.

I would keep a simple cab silhouette and glass if they remain helpful.

A blurred photograph of the truck's rear is my second choice. It will be harder to view convincingly from different angles.

## Symmetrical copy weights

Test these transparencies at full strength.

| Position | Body | Glass | Simplified trailer |
|---|---:|---:|---:|
| ±0.500 | 0.91 | 0.96 | 0.94 |
| ±0.333 | 0.85 | 0.92 | 0.89 |
| ±0.167 | 0.76 | 0.87 | 0.82 |
| Original | 0 | Existing | 0 |

Apply the existing distance and takeover fade to opacity.

Keep:

- `Copies = 6`.
- `Smear = 0.7`.
- `Near = 45`.
- `Fade = 10`.
- `TAKEOVER = 0.15`.
- Current shutter and sample positions.

The geometric length remains identical. The solidity of the individual copies changes, so compare the perceived strength during a real pass.

If it feels too weak, increase each body pair's opacity by 0.03.

## Expected performance

The wagon wheel group alone is approximately 2,368 triangles according to the exported metadata.

Removing six wheel copies saves approximately **14,208 submitted triangles per active wagon blur set**.

The simplified trailer and removal of small transparent objects should also reduce overlapping transparent pixels. Roblox specifically identifies [transparency overdraw as a rendering cost](https://create.roblox.com/docs/performance-optimization/improve).

This is one of the few improvements that could realistically make the game faster while improving the image.

---

# 10. Road, wall, rail and land

This is where I would spend the most effort.

## A. The lane markings

I found the exact reason the white shoulder stripe looks oversized.

`HighwayTest.luau` creates the solid markings as **0.30 m wide SmoothPlastic Parts**.

The dashed markings are 0.15 m wide.

In 01, at row 650, the shoulder stripe is approximately 50 pixels wide.

In 03, at row 615, it is approximately 42 pixels wide.

In 06, at row 611, it is approximately 49 pixels wide.

The solid line dominates the composition.

For a conventional American freeway appearance, normal markings are roughly 0.10–0.15 m wide. Conventional broken markings use approximately 3.05 m painted and 9.14 m unpainted. Left edges on divided highways use yellow. [FHWA pavement marking dimensions](https://mutcd.fhwa.dot.gov/pdfs/11th_Edition/mutcd11thedition.pdf#page=578) and [edge-line colors](https://mutcd.fhwa.dot.gov/pdfs/11th_Edition/mutcd11theditionhl.pdf#page=602).

### The immediate change

| Property | Current | Proposed |
|---|---:|---:|
| White right edge width | 0.30 m | **0.15 m** |
| Yellow left edge width | White, 0.30 m | **0.15 m** |
| White source RGB | 196, 198, 200 | **181, 182, 178** |
| Yellow source RGB | None | **220, 175, 58** |
| Dash width | 0.15 m | Keep |
| Dash painted length | 6 m | **3 m** |
| Dash repeat | 18 m | **12 m** |

A 12 m repeat fits exactly 45 times into your 540 m loop.

The current road layout means:

| X position | Color |
|---:|---|
| −27 | White |
| −12.5 | Yellow |
| −7 | Yellow |
| 7.5 | White |

Keep their existing positions.

The new dash frequency would increase the number of current individual dash Beams by 50%. Budget for that explicitly.

For the initial one-day pass, retain the existing dash repeat and change the painted portion to 4.5 m if the 12 m version has a measurable performance cost. This preserves the approximately one-to-three painted-to-unpainted ratio.

### Weather the paint

After the dimensions are fixed:

- Vary brightness by 4–9%.
- Reduce approximately 3–6% of coverage through irregular chips.
- Break the edge by 0.003–0.012 m.
- Add occasional 0.15–0.65 m worn sections.
- Make paint slightly more worn where vehicle tires cross it.

One reusable texture covering 24 or 36 m is enough.

Don't add separate physical chips.

## B. Shoulder and rumble strips

The shoulder is currently missing one of the most recognizable close-range American freeway details.

Add a shallow-looking milled rumble strip beside the white line.

Proposed dimensions:

- Begin 0.18–0.25 m outside the painted edge.
- Width across the shoulder 0.35–0.40 m.
- Individual cut length along the road 0.15–0.18 m.
- Repeat every 0.30 m.
- Apparent depth approximately 0.012 m.
- Dark portion approximately 12–17% below neighboring asphalt brightness.
- Leading lip approximately 5–9% brighter.

These are close to conventional milled rumble-strip proportions. [FHWA design examples](https://highways.dot.gov/safety/rwd/keep-vehicles-road/rumble-strips/design-construction).

Use a baked normal and color pattern.

At speed, transition toward a soft, slightly darker line. The individual cuts should disappear.

The present 108 m damp overlay has only about 9.5 pixels per meter longitudinally. That isn't enough resolution for clean rumble strips. Put them in a separate short repeating strip or dedicated shoulder material.

No individual Parts. No handling changes.

## C. Asphalt

Your underlying asphalt is already decent.

Keep the dampness. Keep the wheel tracks. Keep the photographic source.

The missing feature is **larger-scale pavement history**.

Right now, the 2 m asphalt tile gets blurred up to 1.2 m along the roadway. Your chosen aggressive shutter reaches that last texture level across most of the riding screenshots.

Very little small-scale surface character can survive that.

Add features large enough to survive blur.

| Feature | Size | Frequency | Appearance |
|---|---|---|---|
| Longitudinal paving seam | 0.025–0.07 m | Near selected lane boundaries | 10–18% darker |
| Repaired crack | 0.025–0.09 m wide, 2–12 m long | 3–7 per 100 m | Irregular black-gray |
| Resurfaced rectangle | 0.8–2.8 m wide, 2–9 m long | Every 120–300 m | 6–14% different brightness |
| Shoulder-to-lane boundary | Continuous but irregular | Along shoulder | 5–10% darker |
| Broad pavement color change | 25–90 m long | Several per repeat | ±4–7% |
| Tire wear | 0.35–0.55 m wide | Existing tracks | Keep |
| Occasional full-width repair | 1–3 m long | Every 300–700 m | Subtle edge and fresh asphalt |

Use dry roughness around 0.76–0.84, intermediate damp roughness around 0.38–0.52, and retain the existing strongest wet areas unless Cade sees excessive shine.

The damp-road generator already handles these categories well.

I would test the asphalt base tint from **142, 136, 128 to 153, 147, 139**, as a material comparison after the marking changes.

Use the current road and damp materials. No new standing water.

## D. The median wall

I opened both `Speed/maps/barrier0.png` and `barrier3.png`.

The original texture already contains runoff, dirt and joints.

The strongest blurred picture loses most of the distinctive small-scale marks. The current wall is also brightened with `Color3.new(1.5, 1.42, 1.28)`, which contributes to the warm beige appearance.

### First fix

Change the existing Decal multiplier to:

**`Color3.new(1.36, 1.34, 1.30)`**

Then alternate subtle brightness differences between existing 20 m wall pieces.

Use a deterministic pattern of multipliers:

`1.00, 0.96, 1.03, 0.98, 1.02, 0.95, 1.01, 0.99, 1.00`

There are 27 wall pieces in one loop, so the pattern fits three times.

No new geometry or per-frame work is needed.

### Rebuild the wall pictures

The wall needs longer features.

| Detail | Size | Treatment |
|---|---|---|
| Concrete panel joints | Every 5 m | Keep the existing fine joint |
| Stain surrounding joints | 0.20–0.50 m wide | 10–20% darker |
| Broad darker sections | 1.5–4 m wide | 6–12% darker |
| Dirty foot | Bottom 0.22–0.32 m | 22–35% darker |
| Rain runoff | 0.10–0.30 m wide | 12–22% darker |
| Horizontal tire rub | 0.08–0.16 m high, 1–6 m long | Occasional dark gray |
| Small damaged patch | 0.12–0.45 m | One every 40–100 m |
| Upper lip | Top 0.045 m | 6–10% brighter |

Bake two or three variations into a 20 m or 60 m source pattern.

The current source texture represents 10 m while the barrier mesh is 20 m long. Check how the Decal projects across the real mesh before assuming the intended physical texture scale is preserved.

Bake the same blur lengths you use now.

The player should still see a broad stain at 200 mph without seeing sharp individual concrete pores.

## E. Guardrail

The shape is recognizable, but its finish is extremely smooth.

In 01 and 03 it looks like one continuous, clean silver extrusion.

Keep the existing rail geometry and add:

- Base RGB 119, 123, 126.
- Roughness 0.46–0.57.
- Metalness approximately 0.70 for exposed galvanized material.
- Lower face 15–20% darker.
- Upper-facing ridge 6–10% brighter.
- Overlapping panel joint every approximately 3.8–4 m.
- Small weathering around bolt groups.
- Occasional dull replacement panel approximately every 60–150 m.

Your 2 m post spacing is fine visually.

Use baked joint and bolt details.

The rail needs to retain its continuous highlight at speed, with slight long-scale changes in brightness.

## F. The grass and verge

Round 3's giant grass problem is fixed.

Please don't put that grass back.

The new problem can be seen clearly in 16. There are multiple straight bands of standing grass running parallel to the road.

I checked `BLADE_ROWS`. All the rows occupy fixed X positions, use the same family of pictures and share the same basic color treatment.

I'd keep the same total number of rows.

Adjust them to create different vegetation zones:

| Distance behind rail | Treatment |
|---|---|
| 0–0.5 m | Gravel and bare brown soil |
| 0.5–2 m | Worn dry grass, 0.06–0.16 m |
| 2–5 m | Sparse grasses, 0.15–0.32 m |
| 5–10 m | Mixed taller grass, 0.25–0.55 m |
| Beyond 10 m | Bushes, small trees and irregular terrain |

Vary each strip's alpha coverage. Let some stretches disappear entirely for 2–6 m.

Offset the texture phase differently per row and produce different bare-area patterns.

The gravel and grass transition should wander sideways approximately 0.15–0.40 m.

## G. The fields

The current ground generator already contains several materials and hills. Good.

From the rider view they collapse into similar brown masses.

Use four visible color families as approximate final screenshot targets:

| Ground category | RGB |
|---|---|
| Dry verge | 82, 73, 51 |
| Dormant field | 88, 82, 61 |
| Cooler surviving grass | 59, 70, 51 |
| Damp soil and drainage | 48, 43, 37 |
| Woodland floor | 46, 48, 40 |

The important change is the scale of the patches.

Create areas measuring 15–55 m across with soft boundaries, and larger fields measuring 60–150 m.

Include a shallow drainage ditch on selected stretches.

- Approximately 1.2–2.5 m wide.
- Approximately 0.3–0.6 m deep.
- Begins about 2–5 m behind the rail.
- Darker soil and slightly greener vegetation at the bottom.

One drainage ditch would do more for the landscape than several hundred additional random bushes.

---

# 11. Trees

The current trees look like repeated feather dusters in the worst angles.

Look at the tallest trees on the right in 16.

They have:

- A tall exposed trunk.
- A dark, narrow central crown.
- Horizontal shelves of branches.
- A very similar rounded top.
- Large gaps underneath.

In 07 the repetition is stronger because multiple examples appear against the same bright background.

## The code explains some of it

Your current fir selection is effectively:

`fir_a, fir_b, fir_c, fir_a`

So half of the fir selections use the same mesh.

The three fir meshes ultimately share the same smeared fir-image family.

You also have several deep-woods cluster meshes, with one of them repeated in the selection list.

Random rotation and size help, but they cannot change a recognizable silhouette enough.

## What I would build

For the closest visible forest:

| Tree category | Different silhouettes | Height |
|---|---:|---:|
| Broad uneven conifer | 3 | 12–19 m |
| Narrow conifer | 2 | 16–24 m |
| Damaged or sparse conifer | 2 | 9–18 m |
| Bare deciduous | 3 | 8–17 m |
| Young or partially grown tree | 3 | 3–9 m |
| Large background deciduous mass | 2 | 12–22 m |

That gives around 15 meaningful silhouettes.

You could achieve most of the benefit with **eight genuinely different mature tree shapes**, several of which can be produced from the existing CC0 geometry by removing branches, changing crown proportions or bending individual sections.

## Cheap first pass

- Remove the duplicate `fir_a` weighting.
- Alter trunk heights independently from crown heights.
- Give some crowns a 0.75–1.25 horizontal scale.
- Introduce a small 0–5° lean on selected trees.
- Reduce the number of narrow tall firs by 30%.
- Replace those with existing broader and bare shapes.
- Arrange groups with overlapping crowns.
- Place the darkest trees behind lighter foreground shrubs.

Keep the current total tree count.

### Color families

Use approximately these rendered colors for nearby vegetation:

- Deep conifer 35, 45, 40.
- Cool conifer 43, 53, 52.
- Faded conifer 58, 64, 52.
- Bare tree 52, 49, 45.

Retain the current distance haze.

### Far forest

Your existing `HighwayTest` already has distant forest cards.

I'd improve those pictures instead of adding another distant forest system.

Use three alternating treeline panoramas with unequal tree heights, differently shaped gaps and occasional isolated crowns.

The far line should sometimes disappear behind a middle-distance group.

Spend geometry where the moving silhouette matters. A painted forest several hundred meters away is entirely appropriate.

---

# 12. Would curves or hills do more than everything above?

**Eventually, yes.**

A gentle crest that hides part of the traffic and reveals the next section of highway would make Cruise feel considerably more like a real journey.

I would still fix the major foreground problems first.

A curved road with the existing beige wall, immaculate paint and repeated trees will continue to look synthetic.

## The cheapest useful experiment

Start with a very shallow vertical grade.

A real change in road elevation creates:

- Different horizon positions.
- Traffic disappearing behind a crest.
- A changing sky-to-road ratio.
- More interesting bridge approaches.
- Different distances at which headlights become visible.

You can preserve the 540 m repeating coordinate system with a periodic height function.

For a prototype:

`height(s) = 1.8 × sin(2πs / 540)`

This gives:

- Approximately 3.6 m total elevation difference.
- Maximum grade approximately 2.1%.
- Matching height and slope at both ends of the loop.

Use a render-only road-coordinate transformation. Keep the riding simulation's underlying longitudinal and lateral coordinates unchanged.

A longer-term version could use a 1,620 m visual cycle with sections selected from the absolute lap number, while preserving the existing 540 m positional wrap.

## The significant complication

Everything attached to the road must agree.

- Asphalt.
- Lane markings.
- Shoulder.
- Median.
- Guardrail.
- Posts.
- Traffic.
- Vehicle shadows.
- Motorcycle and camera.
- Bridge supports.
- Signs.
- Terrain edges.

Your current highway consists of long, flat 540 m Parts. A procedural elevation function alone cannot bend them.

The vehicle and motorcycle frames need to follow the road tangent. The existing traffic-blur offsets also need to follow the road direction.

The cheapest credible real implementation would prebuild or generate fixed road meshes, with geometry samples approximately every 10–20 m, and use the same analytic height and tangent for traffic and the rider.

Do not reposition thousands of trees every frame.

## Before building that

Try irregular terrain and tree placement that interrupts the apparent sightline.

A woodland mass, embankment or bridge can conceal the otherwise obvious flat horizon without introducing any gameplay risk.

## Horizontal curves

These are considerably harder.

A gentle curve with a radius of 2,500 m produces a sideways displacement of roughly 18 m over 300 m of travel.

That affects lane alignment, distant traffic, the edge of the map, blur direction and the player's relationship to the horizon.

I would do vertical grades first.

Do not simulate a curve by merely rotating the camera.

And remember that a 540 m feature repeats about every six seconds at 200 mph. A distinctive repeated hill will become obvious quickly.

---

# 13. The bike and hands

The motorcycle is one of the strongest assets in the game.

The matte black works. The red strap works. The gloves work. The current overall position works.

I would keep all four.

## What still looks like a model

### The metallic controls

In 05 the silver center nut, fork caps and gold adjusters look like clean miniature components.

The edges of the silver hardware don't have enough material variation.

Try:

| Component | Roughness | Metalness |
|---|---:|---:|
| Matte painted tank | Keep approved finish | Keep |
| Upper clamp | 0.38–0.46 | 0.65–0.85 |
| Brushed silver hardware | 0.27–0.34 | 0.9 |
| Gold anodized adjusters | 0.27–0.36 | 0.8 |
| Black plastic switch housings | 0.43–0.56 | 0 |
| Rubber grips | 0.68–0.83 | 0 |

Bake small contact shadows into the existing textures around the bolt recesses, clamp joints and switch housings.

Reduce the brightness inside recesses by 12–22%.

Keep the gold restrained.

### The two black spikes

The narrow black supports on either side of the dashboard are extremely obvious in 01, 02 and 03.

They read like floating needles because they terminate against the road without a substantial neighboring silhouette.

Inspect what those pieces represent and whether their ends are visible from the rider's intended position.

If they are lower windscreen supports, give the base slightly more visual connection to the surrounding plastic.

Don't add a black outline around the windscreen.

### The hands

05 is the best hand picture.

The gloves have believable proportions and the earlier wrist problem is substantially improved.

The main remaining issue is that the fingers and switchgear can merge into one dark shape. In 06 and 07 this gets exaggerated by the repeated blur samples.

I wouldn't remodel or recolor the gloves.

First improve the surrounding control materials and evaluate the bike blur separately.

### Picture 17

The external motorcycle looks good.

The connection to the road through the tires and the shadow is convincing. The exposed metal near the rear wheel is a little bright and clean.

The floating arms are obviously incomplete from outside, but the player never sees them during normal riding. Your title scene already hides them.

Leave that alone.

### Dashboard

Keep it.

The gauge has the right physical location, scale and color hierarchy.

A readable digital display inside an actual modeled motorcycle is considerably more convincing than a large artificial speed overlay.

---

# 14. Title screen and pause menu

## Picture 18 | Title

The composition is good. The layout should stay.

The things that make it look cheap:

1. The right guardrail is an enormous white wedge.
2. The parked motorcycle loses much of its upper shape against the background.
3. The snow particles look like white circles stamped onto the image.
4. The button labels are faint.
5. The grass has a repeated cutout appearance near the lower-right corner.
6. The bright lens circles in the sky are unusually noticeable.

I'd change:

- Button label RGB from 180, 183, 187 to 216, 220, 224.
- Button text from 18 to 20 px.
- Keep the title at 58 px.
- Keep the current panel transparency and hover behavior.
- Give the guardrail the weathered metal treatment described earlier.
- Vary snowflake opacity substantially.
- Reduce the number of equally bright circular flakes by approximately 40%.
- Reduce the strongest visible lens circles on the title screen by approximately 35%.
- Break the repeated grass texture pattern using the existing clumps.

No layout changes and no additional lighting system.

## Picture 19 | Pause

This is fairly good.

The main problem is the low contrast of the heading over the pale wall. The rows also feel slightly cramped.

I'd try:

- Keep the 24° tilt.
- Keep the current left alignment.
- Row height 38 px instead of 32.
- Gap 5 px instead of 4.
- Text size 20 px.
- Normal text RGB 216, 220, 224.
- Heading 32 px with a subtle dark text stroke or shadow.
- Resume in a brighter white.

The frozen gameplay behind it works.

No menu redesign is necessary.

---

# 15. What is already good?

Protect these things.

| Element | Why it works |
|---|---|
| Overcast sky | Convincing large-scale photographic detail. |
| Fog | Creates depth and naturally conceals the world boundaries. |
| Low patches of mist | Give the landscape an identifiable weather condition. |
| Matte black motorcycle | Believable shape and strong foreground composition. |
| Red strap | Adds color and a visually recognizable moving element. |
| Gloves and arms | Much better anatomy than the earlier versions. |
| Dashboard | Properly integrated into the motorcycle. |
| Power lines | Excellent scale and distance cues. |
| Four-lane highway | Feels large enough for the intended speed. |
| Damp asphalt concept | Adds character without needing standing water. |
| Traffic shadows | Give the vehicles weight. |
| Van and truck silhouettes | Recognizable at useful riding distances. |
| Traffic behavior | The current fairness work is valuable. |
| Strong traffic-blur length | Provides your chosen sense of speed. |
| Bridge and gantry frequency | Infrequent enough to remain landmarks. |
| The title and pause layouts | A coherent identity worth keeping. |

The original issue of giant, individually visible roadside grass blades at 200 mph is substantially resolved.

The motorcycle doesn't need another complete rebuild.

The world needs more believable material variation.

---

# 16. The next eight steps

This order is based on visual improvement relative to implementation effort.

The speed figures below are estimated changes in frame time. Negative values would be savings. I have not profiled these proposed versions.

| Order | Change | Difficulty | Estimated frame cost | Screenshot acceptance test |
|---|---|---|---:|---|
| **1** | Correct road markings. 0.15 m edges, yellow median, weathered white, shorter dashes. | Small | 0 to +0.15 ms | 01 loses the huge white ribbon. 07 immediately reads as an American freeway. |
| **2** | Fix median and rail materials. Cooler multiplier, broad stains, irregular panel colors, weathered steel. | Small–medium | Approximately 0 ms with replacement maps | 07's wall has visible large-scale variation. 03's rail has depth and different panel tones. |
| **3** | Simplify traffic blur. Remove copied wheels and lamps, use a plain semi silhouette and symmetrical weights. | Small–medium | −0.1 to −0.6 ms | The wagon in 01 and 03 has one recognizable body and lamps. Confirm 04's bumper blocks separately. |
| 4 | Remove the black bridge band, improve the parapet and close the visible bank seams. | Small–medium | −0.1 to +0.1 ms | 03's bridge looks planted. An additional crossing screenshot retains asphalt and stripe detail. |
| 5 | Add larger-scale asphalt variation, shoulder wear and milled rumble-strip textures. | Medium | 0 to +0.15 ms | 01 and 03 retain an identifiable pavement surface at 200 mph. |
| 6 | Redistribute existing trees, replace repeated silhouettes, break up the verge and embankments. | Medium–big | −0.1 to +0.25 ms | 07's skyline no longer has a row of nearly identical crowns. 03's right bank loses its geometric appearance. |
| 7 | Fix car tint masks, dirt direction, window gradients and headlight anchors. Refine driver speed overlap and sign continuity afterward. | Medium | −0.05 to +0.15 ms | 03's black wagon retains recognizable material separation. Test oncoming glare separately in the 14 angle. |
| 8 | Run the isolated lighting comparisons, then choose the final grade with Cade. | Small | Approximately 0 ms | 01, 03 and 07 gain readable road and vehicle detail without losing the established weather. |

The sign proportions and hardware can be completed alongside the corresponding bridge and roadside asset work after the first three milestones.

The extended windscreen texture and road grades come afterward.

## If I had only one day

I would do **steps 1, 2 and 3**.

Those directly address the most frequent foreground problems and have a realistic chance of collectively improving performance.

I would also keep the current dirt files out of Studio until their two export problems are corrected.

## Performance requirements

Your current high-speed PC result of approximately 20 ms per frame is already about 3.3 ms over the 60 fps budget.

The Mac's 60 fps cap conceals smaller rendering costs.

Every milestone should therefore use:

- The same road and traffic seed.
- The same graphics quality.
- The same camera and input path.
- Three 25-second runs near 290 mph.
- Average, median, p95 and p99 frame times.
- A separate close-pass test.
- A bridge crossing.
- A loop-boundary test.

Reject a change that introduces a repeatable slowdown. Measure differences across multiple runs before drawing conclusions.

### Avoid these costs

- More complete traffic vehicles.
- Additional layers of transparent vegetation.
- Numerous individual road-detail Parts.
- Dynamic lights on every vehicle.
- Larger collections of decorative bolts and hardware.
- Constant rebuilding of the environment.
- Per-frame modification of every distant tree.

## When should sunset and tunnel happen?

**After the foreground realism pass.**

I would finish at least the first six steps before developing the next scene.

Sunset can conceal problems with dramatic lighting. A tunnel will expose the weaknesses of your wall materials, traffic reflections, exposure transitions and lighting even more severely.

Finish one convincing ordinary cloudy highway first.

Then build Afterglow.

Then Underpass.

The other environments will benefit from the same improved vehicles, pavement, barriers and rendering systems.

---

# 17. For Cade

The bike already looks convincing.  
The world still looks freshly built.  
The road paint is too perfect and too wide.  
The concrete looks like a smooth beige ribbon.  
The trees repeat the same shape everywhere.  
The cars break into copies when you get close.  
We fix what rushes past your eyes first.  
Keep the clouds, fog and ride exactly how you like them.

---

# Hand this to Claude

```text
CRUISE | ASTRA ROUND 5 | FIRST THREE MILESTONES ONLY

Read START HERE - Motorcycle Prototype.md and Astra's Round 5 review.

Work on the existing jett motorcycle place through the Roblox Studio MCP.
Inspect the current modules and configuration first. The saved Luau files are
references. Verify the actual Studio values before changing anything.

The goal is convincing helmet-camera footage with no measurable slowdown.

Work one milestone at a time. Preserve a reversible baseline and capture
matching before and after pictures. Get Cade's visual choice before retaining
a change he dislikes.

Use meters throughout. One stud equals 0.28 m.

MILESTONE 1 | ROAD MARKINGS

Inspect Moto.HighwayTest and Moto.MotionBlur.

The current solid edge stripes are 0.30 m wide. They dominate the riding view.

Change all four solid edge stripes to 0.15 m wide.

Use these existing X positions and source colors.

x -27.0   White RGB 181,182,178
x -12.5   Yellow RGB 220,175,58
x -7.0    Yellow RGB 220,175,58
x  7.5    White RGB 181,182,178

Keep the existing stripe height, road dimensions and collision boundaries.

Keep lane dashes 0.15 m wide.

Test painted length 3.0 m, repeat 12.0 m, gap 9.0 m.
540 m divides exactly into 45 repeats.

Use RGB 181,182,178 for the white dash source.
Keep the current motion calculation, shutter and distance fade behavior.

The existing 792 m dash coverage would increase from 264 to 396 Beams.
Test 24 segments per dash instead of 40, retaining the existing soft ends.
This produces 9,504 total dash segments versus the existing 10,560.
Check the low-speed appearance as well as high speed.

If the increase in Beam and Attachment count causes a repeatable slowdown,
use the existing 18 m repeat with 4.5 m painted and 13.5 m unpainted for
this milestone.

No new physical paint chips, road geometry or lighting changes.

Capture matching rider views based on Round 5 pictures 01, 03 and 07.
The solid stripe should occupy approximately half its previous screen width.
The median side should immediately read as yellow.

Confirm that no painted line flashes or changes position at the 540 m wrap.

MILESTONE 2 | MEDIAN WALL AND GUARDRAIL

Inspect HighwayTest, MotionBlur, Speed/build_maps.py and the existing
barrier source pictures.

Start with the median Decal multiplier.

Current = Color3.new(1.5, 1.42, 1.28)
Test = Color3.new(1.36, 1.34, 1.30)

Independently vary the brightness of existing 20 m barrier pieces using
this deterministic nine-piece pattern.

1.00, 0.96, 1.03, 0.98, 1.02, 0.95, 1.01, 0.99, 1.00

Apply the multiplier at construction time.
The pattern repeats three times per 540 m.
Keep corresponding pieces identical across the positional wrap.

The actual concrete source is already detailed, but the 1.2 m blurred
version loses the small details.

Rebuild replacement barrier pictures from our existing approved source,
preserving the current four smear levels.

0 m
0.10 m
0.35 m
1.20 m

Verify actual Decal projection and the physical texture scale on the 20 m
mesh before baking the new source.

Include the following broad features that remain visible after smearing.

Panel joints every 5 m.
Joint width 0.012 to 0.022 m.
Dirty areas around joints 0.20 to 0.50 m wide and 10 to 20 percent darker.
Broad discoloration 1.5 to 4 m wide and 6 to 12 percent darker.
Dirty bottom band 0.22 to 0.32 m high and 22 to 35 percent darker.
Water runoff 0.10 to 0.30 m wide and 12 to 22 percent darker.
Occasional horizontal tire rub 0.08 to 0.16 m high and 1 to 6 m long.
Upper lip 0.045 m high and 6 to 10 percent brighter.

Use replacement textures and existing geometry.
Preserve the current texture warm-up system.
Do not add transparent geometry on top of the wall.

For the guardrail, keep the existing profile and post spacing.

Base RGB 119,123,126.
Baked roughness approximately 0.50.
Metalness approximately 0.70 for the exposed galvanized finish.
Lower face 15 to 20 percent darker.
Upper ridge 6 to 10 percent brighter.
Subtle panel joints every 3.8 to 4 m.
Occasional replacement-panel color variation.

Use the existing geometry and appropriate preconfigured material maps.
No individual bolt Parts.
If new texture uploads are required, follow the existing asset permission
workflow. Do not substitute unverified asset IDs.

Capture 01, 03, 06 and 07 before and after.

The wall in 07 should have broad recognizable changes in tone at speed,
with no sharp concrete pores, obvious seams or repeating dark stripes.
The guardrail in 03 should look like weathered metal.

MILESTONE 3 | TRAFFIC BLUR WITH THE SAME LENGTH

Inspect Moto.Traffic, BikeConfig.Traffic and BikeConfig.TrafficBlur.

KEEP THESE VALUES.

Traffic.Smear = 0.7
TrafficBlur.Copies = 6
TrafficBlur.Near = 45
TrafficBlur.Fade = 10
TAKEOVER = 0.15

Keep all current shutter values.
Keep spot(i) and the existing six sample positions.
Keep the relative-speed calculation.
Keep current distance fading, pooling and BulkMoveTo behavior.
Do not introduce a pixel limit or shorten the streak.

Change what the copied layers contain.

Passenger cars should initially copy Body and Glass only.

Exclude Wheels, Front, Rear, Chrome, Glare, Blinkers and fine trim
from the copied layers.

Keep every original solid vehicle component intact.

For vans and box trucks copy the available broad Paint, Box and Glass
groups. Exclude small lamp, wheel, trim and undercarriage details.

The semi requires special treatment.

The existing Semi_Trailer mesh contains reflective tape.
Semi_Pale contains door bars and hinges.
Skipping only the lamps cannot remove the stacked bumper blocks.

Replace the copied trailer with a plain blur-only box silhouette.

Width 2.60 m
Length 16.15 m
Height 2.90 m
Bottom 1.20 m
Top 4.10 m
Center Y 2.65 m
Approximate center Z 2.805 m

Verify the actual imported offset before positioning the replacement.
Match the current trailer paint color.
No reflective tape, hinges, door bars, bumper, wheels or lamps on copies.
One simple Part per copied trailer is sufficient.
Keep the real trailer and all its details untouched.

Exclude Semi_Pale and Semi_Dark from the copies.
Keep the simple cab silhouette and glass if helpful.

Use these symmetrical full-strength transparency values.

Position         Body       Glass      Trailer
+/-0.500         0.91       0.96       0.94
+/-0.333         0.85       0.92       0.89
+/-0.167         0.76       0.87       0.82

Original vehicles retain their existing appearance.

For fading use:

Transparency = 1 - shown * (1 - fullStrengthTransparency)

Check both the initial clone transparency and the later update code.
The current update loop overwrites the initialization values.

If the visual impression becomes too weak, test adding 0.03 opacity
to each body pair while preserving every sample position.

Capture the same close semi approach as 04.
Capture the black wagon pass as 13.
Capture ordinary rider views as 01 and 03.

The bumper and hinges must stop appearing as stacked copies.
The wheels must stop producing repeated silver rings.
The real lights must remain visible.
The apparent movement should remain strong.

PERFORMANCE AND VERIFICATION AFTER EACH MILESTONE

Capture a baseline first.

Run three matching 25-second high-speed tests near 290 mph.
Use the same road, traffic seed, graphics quality and rider path.
Include a close pass, a hard lean and a road-wrap crossing.

Report average, median, p95 and p99 frame times.
Report copied triangle counts where available.
Check console output for errors.
Reject any repeatable slowdown or new hitch.
The capped Mac alone cannot prove that the cost stayed constant.

DO NOT TOUCH

Handling.
Lean.
Camera position or field of view.
Speed-dependent field of view.
Head shake.
Bike blur.
Matte black motorcycle.
Gloves or arms.
Red strap.
Dashboard.
Windscreen.
Clouds.
Fog.
Lighting and color correction.
Current damp-road strength.
Traffic behavior or vehicle count.
Traffic blur length.
Crash handling or black crash screen.
Menus or title screen.

Do not install the current dirty car textures during these milestones.
Astra found a broken tint mask and reversed wheel-spray direction.
Those require a separate pass later.

No full-screen blur.
No speed lines.
No lens scratches.
No puddles.
No new scenes.
No unlicensed assets.

Stop after these three milestones and show Cade the controlled comparisons,
performance results, remaining issues and your recommendation.
```