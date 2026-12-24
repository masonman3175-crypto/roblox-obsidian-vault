# astra — round 3 audit

i found the folder, read the prompt, opened **all nine screenshots**, and checked the saved traffic, roadside, motion blur and menu scripts.

there weren't any additional REFERENCE pictures in the folder. i can see the five reference shots you shared earlier, but i couldn't play the YouTube trailer directly. i also couldn't test the live Studio place, so anything involving movement, flickering or performance is based on the screenshots, your measurements and the saved code.

**my honest verdict is that lighting has stopped being your biggest problem.**

05 is getting surprisingly close to the look you're after. 07 immediately gives away that it's Roblox. The difference between those two pictures tells you exactly where to spend your time.

The three biggest improvements now would be:

1. Fixing the roadside vegetation and its motion blur.
2. Making traffic behave like actual drivers.
3. Getting rid of the gray windscreen bubble.

i would leave your current lighting alone.

---

# 1. did round 2 work?

| Change | Verdict | What I see |
|---|---|---|
| Traffic blur | Better, unfinished | 05 looks convincing from the seat. 08 exposes individual copies around the taillights, wheels and mirrors. |
| Contact shadows | Fixed | 09's silver van finally looks heavy. There's a convincing dark connection between the tires and asphalt. |
| Damp road | Better, unfinished | 04 and 09 have believable darker wheel tracks and subtle sheen. The road still looks slightly too uniform at speed. |

### traffic blur

i agree with your decision to bring the stronger blur back.

The old capped version sacrificed too much movement for cleaner frozen frames. At these speeds, that tradeoff probably isn't worth it.

08 looks rough when inspected closely, especially the three distinct red lamps on the left rear of the hatchback. But when you return to the actual riding position in 05, that problem becomes considerably less obvious.

**keep the length and six copies.**

i checked `Traffic.luau`. Your current transparency calculation gives the last copy considerably more opacity than the first. It attempts to compensate for overlapping transparent layers, but actual rendering order and exposed edges can produce uneven results.

I'd test symmetrical weighting instead.

| Position along streak | Transparency |
|---|---:|
| −0.500 | 0.91 |
| −0.333 | 0.85 |
| −0.167 | 0.76 |
| Original vehicle | 0 |
| +0.167 | 0.76 |
| +0.333 | 0.85 |
| +0.500 | 0.91 |

Keep the existing distance fade and takeover timing.

Exclude the small glowing lamp components from the copies on **all vehicles**. Keep the surrounding lamp housing in the blur. The bright duplicated dots attract far more attention than duplicated bodywork.

These are experimental values. I'd compare them against the current version during an actual close pass before committing.

### shadows

09 is good enough. Stop working on them.

The stronger shadows were the right decision. Even 08's hatchback looks substantially more grounded than the round 2 silver car.

### damp asphalt

04 has a much better surface than the previous round. The damp tracks extending toward the horizon help.

However, look closely at **08, immediately ahead of the silver hatchback**. There's a straight horizontal change in asphalt brightness across the road. I measured a drop from approximately 89 to 75 in grayscale brightness across that boundary.

That's worth investigating. It could be a texture boundary, the damp overlay, or another road rendering transition. I can't establish the exact cause from the picture.

Don't increase the entire road's shininess again.

Eventually, add faint red light reflections beneath braking vehicles.

---

# 2. what still gives it away?

Judging only the player's view in 04–07.

| Rank | Problem | Severity |
|---|---|---:|
| 1 | Grass and vegetation behaving inconsistently with speed | 9/10 |
| 2 | Windscreen looking like a transparent gray overlay | 8.5/10 |
| 3 | Empty highway and predictable traffic | 8/10 |
| 4 | Repeating tree shapes and roadside structure | 7.5/10 |
| 5 | Guardrail looking too clean and uniformly shaded | 7/10 |
| 6 | Visible motion blur copies during extreme lean | 6/10 |
| 7 | Asphalt uniformity | 5/10 |
| 8 | Overall lighting | 3/10 |

### 04 — 119 mph

The atmosphere is working. The cockpit looks considerably more believable than your original version.

The problem is that you're supposedly weaving through traffic, yet almost the entire visible highway is empty. It feels like a graphics demonstration.

The white lane markings are also extremely clean compared with the asphalt.

### 05 — 193 mph

**Best gameplay picture of the nine.**

The scale of the vehicles, mist, highway width and cockpit work together.

The windscreen is the first thing I'd remove from the equation temporarily to see how much more convincing the picture becomes.

### 06 — 136 mph

Look above the right guardrail.

There's a dark green tree blurred into a smear, directly beside considerably sharper gray trees. Meanwhile, the grass immediately next to the motorcycle is individually distinguishable.

The image gives conflicting information about speed and distance.

### 07 — 151 mph

This is your most useful diagnostic picture.

The ground is streaking past, the motorcycle is vibrating and the guardrail posts are disappearing into motion blur.

Then you have hundreds of perfectly distinguishable triangular grass blades.

That completely breaks the illusion.

The repeated outlines around the left handlebar are also visible here, although I'd leave the bike alone until the roadside is fixed.

---

# 3. the roadside

i looked through `MotionBlur.luau`, `HighwayTest.luau` and `Land.luau`. There are two separate problems.

## A. the dark green smudges

Your saved implementation replaces nearby 3D trees with pre-blurred pictures when their apparent movement passes a threshold.

The pictures and the real trees have separate tint controls.

The 3D plants also receive randomized darkening, while the blurred pictures use a shared tint and a fixed transparency of approximately 0.20.

That's a strong explanation for what happens in 06, 07 and 09.

### first test

| Parameter | Current saved value | Test |
|---|---:|---:|
| `NOTICED` | 0.012 | 0.020 |
| `SMEARED` | 3 | 3 |
| Blurred picture transparency | 0.20 | 0.32 |
| Random brightness variation | Up to 30% | 15% |
| Blur picture saturation | Current | Reduce 25% in source texture |

Keep the existing motion calculation.

Match each blurred plant's brightness and color to its own 3D counterpart. Reuse the same deterministic variation for both versions.

The important thing is that a tree shouldn't suddenly become darker, greener or more saturated when it starts moving across your view.

For rebuilding the blurred textures, blur the RGB with premultiplied alpha, then convert back for export. This helps avoid dark fringes around transparent vegetation.

### transition distances

These are suggested starting targets at approximately 150 mph, with apparent screen movement retaining priority.

| Distance from rider | Appearance |
|---|---|
| 0–12 m | Strong directional smear, reduced contrast |
| 12–25 m | Moderate smear |
| 25–45 m | Light smear when visibly moving sideways |
| 45–80 m | Mostly original geometry |
| Beyond 80 m | Original geometry or distant forest representation |

Don't run separate permanent transparent layers for every tree. Roblox warns that overlapping transparency increases rendering work. You're already over budget. [Documentation - Roblox Creator Hub](https://create.roblox.com/docs/performance-optimization/improve?utm_source=chatgpt.com)

## B. the grass

This is the bigger problem.

Your saved scripts already have motion-blurred grass strips, approximately 0.55 m and 0.70 m tall, alongside actual Roblox terrain vegetation.

I suspect the large sharp vegetation visible in 07 is predominantly the terrain grass behind those strips. Confirm by disabling each system independently for a screenshot.

Roadside grass should have a maintained, uneven edge.

| Distance behind guardrail | Height | Appearance |
|---|---:|---|
| 0–0.35 m | 0.02–0.06 m | Gravel, dirt, sparse weeds |
| 0.35–1.5 m | 0.06–0.14 m | Short grass |
| 1.5–3.5 m | 0.12–0.24 m | Broken patches of longer grass |
| 3.5–8 m | 0.20–0.45 m | Unmaintained vegetation |
| Beyond 8 m | Variable | Bushes and woodland |

### what i'd actually build

- Reduce the first two existing grass picture heights from **0.55 and 0.70 m to 0.16 and 0.24 m**.
- Keep terrain's tall grass away from the first 3.5 m behind the rail by changing the terrain material distribution there.
- Use the existing blurred ground texture for most of that area.
- Break up the grass strip with irregular bare patches 0.6–2.5 m long.
- Leave approximately 30% of the immediate verge relatively bare.
- Fade the upper 25% of each grass texture through its alpha channel.

At 150 mph and a 1/60 shutter, the bike travels **1.12 m during one exposure**. There should be very little readable blade detail next to the rider.

## C. the empty edges

Your trees are improving, but you still have a lot of narrow, similarly shaped trees with empty space underneath.

The reference images have more irregular masses of vegetation.

Per 100 m of highway, redistribute the existing foliage toward something like this.

| Element | Amount | Placement |
|---|---:|---|
| Low shrub clusters | 3–5 | 3–9 m behind rail |
| Medium bushes | 6–12 | 5–15 m behind rail |
| Young trees | 3–7 | 8–20 m behind rail |
| Mature tree groups | 2–3 | 12–40 m behind rail |
| Open clearing | 1 | 15–35 m long |
| Exposed earth patches | 3–6 | Around slope changes |

Don't distribute those evenly. Put seven bushes together in one area, then leave the next 20 m mostly empty.

Use existing assets and redistribute the current count before adding geometry.

### guardrail

In 07 the guardrail looks almost like a continuous strip of gray plastic.

Give the existing material:

- Base color RGB **119, 123, 126**
- Roughness **0.48**
- Metalness **0.75**
- Bottom 20% approximately 15% darker
- Subtle vertical weathering around posts
- Slightly brighter upper-facing surfaces

Bake small bolts and panel joints into textures where possible.

---

# 4. the windscreen

bro, this is probably the easiest immediate improvement left.

The windscreen has a perfectly readable outline across every single riding picture.

I sampled the sky pixels immediately across the top edge.

| Picture | Brightness outside | Brightness inside | Approximate drop |
|---|---:|---:|---:|
| 04 | 154 | 135 | 12% |
| 05 | 150 | 134 | 11% |
| 06 | 148 | 132 | 11% |
| 07 | 148 | 130 | 12% |

These are approximate screenshot measurements, with some natural cloud variation included.

That consistent brightness step explains the bubble.

A clear motorcycle windscreen viewed from behind should mostly disappear against the environment. You notice it through the lower edges, occasional reflections and faint imperfections.

### settings i'd try

Your last documented windscreen settings are in `Lighting/README.md`. Verify the live values first.

| Property | Last documented | Recommended |
|---|---:|---:|
| Material | Verify | SmoothPlastic |
| Transparency | 0.85 | **0.945** |
| Reflectance | 0.10 | **0.02** |
| Color | 20, 24, 28 | **65, 72, 76** |
| CastShadow | Verify | False |

Keep the existing curved mesh and black lower side strips.

**Target a 3–5% brightness difference across the upper edge.**

Do not add a black outline across the top.

Later, if the existing UVs support it, create a subtle transparency variation in one texture.

- Central 70% almost completely clear.
- Outer sides approximately 8–12% opacity.
- Lower corners approximately 12–16% opacity.
- A few faint dried water marks between 0.003 and 0.012 m across.
- Maximum dirt coverage of 1–2%.

No scratches. No constant fake reflection of the handlebars. No second sheet of transparent geometry.

The older materials documentation says your existing windscreen UVs repeat and overlap, so a custom edge gradient may require new UVs. Save that for later.

---

# 5. living traffic

This is where the game starts feeling like something you actually want to keep riding through.

Your existing `Traffic.luau` still calculates approximately the same following distance for every driver.

```lua
local room = 6 + car.speed * 1.1
```

That's a big part of why traffic will eventually organize itself into predictable groups.

Build these systems in this order.

## A. brake lights

Use the actual change in vehicle speed.

| Condition | Behavior |
|---|---|
| Deceleration exceeds 0.8 m/s² for 0.12 s | Turn on |
| Deceleration falls below 0.35 m/s² for 0.25 s | Turn off |
| Minimum time illuminated | 0.35 s |
| Stopped behind another vehicle | Stay on |
| Brightness | Approximately 2.5× running lamps |
| Center brake strip | Activate simultaneously |

Use the existing lamp pictures and small glowing components.

Avoid individual real lights illuminating the environment.

**Before moving on:** slow a group of five cars down. The brake lights should activate progressively through the group, with no rapid flashing.

## B. uneven gaps

Give every driver a persistent personality when spawned.

| Driver | Share | Following time |
|---|---:|---:|
| Relaxed | 25% | 2.0–2.8 s |
| Normal | 55% | 1.4–2.0 s |
| Impatient | 20% | 1.0–1.4 s |

Desired bumper-to-bumper gap:

```lua
local room = 4 + car.speed * car.headway
```

Keep the existing 20 and 14 vehicle counts initially.

When recycling cars ahead, consider the distribution across **all four lanes**, alongside each lane's individual safety requirements.

- Groups of 3–6 cars.
- Approximately 100–250 m of relatively open space between larger groups.
- Prefer placing a car in an otherwise empty longitudinal stretch.
- Avoid four vehicles lining up side by side.
- Never visibly spawn a car close to the rider.

At 200 mph approaching traffic traveling 70 mph, a 200 m gap takes about 3.4 seconds to close.

**Before moving on:** record a 60-second ride and check whether highway sections like 04 last too long. Aim for fewer than four consecutive seconds of completely empty forward traffic at 200 mph in a typical run.

## C. blinkers

Implement these before allowing lateral movement.

- Amber RGB **255, 148, 30**
- 0.33 seconds on.
- 0.33 seconds off.
- Start 1.5 seconds before movement.
- Continue through the maneuver.
- Stop 0.3 seconds after settling into the lane.

A driver can cancel an intended maneuver when the gap closes.

**Before moving on:** test intended lane changes with the actual lateral movement disabled. You should be able to tell which direction a vehicle plans to move from 80–120 m behind it.

## D. lane changes

Only begin considering an overtake when:

- A slower vehicle is within 80 m.
- The desired speed difference exceeds 3 m/s.
- The driver has wanted to overtake for at least 1.5 seconds.

| Rule | Value |
|---|---:|
| Minimum forward gap | Greater of 25 m or 1.2 s at own speed |
| Minimum rear gap | Greater of 35 m or 1.5 s at follower speed |
| Rear closing time | At least 5 s |
| Car maneuver duration | 3.4–4.5 s |
| Truck maneuver duration | 5–7 s |
| Cooldown | 12 s |
| Maximum lanes per maneuver | 1 |

Use a smooth lateral interpolation with gradual acceleration and deceleration.

### the most important fairness rule

At 250 mph approaching a car doing 70 mph, you're closing approximately **80 m every second**.

A seemingly reasonable 100 m safety check gives you only 1.24 seconds before reaching the car.

That's an unfair death waiting to happen.

Calculate:

```lua
local closingSpeed = math.max(0, riderSpeed - carSpeed)
local protectedTime = 1.5 + changeDuration + 1.5
local protectedDistance = closingSpeed * protectedTime + 15
```

For a four-second lane change in that example, that's approximately **578 m**.

Apply this check when the predicted rider path intersects the vehicle's intended movement. Include the lane divider the rider is splitting.

Check again while signaling. Cancel before movement if unsafe. Once a maneuver has started, avoid abrupt reversals.

Reserve space in both lanes during the maneuver.

I'd initially keep trucks in their existing lanes until the car logic is proven.

---

# 6. windows, dirt and headlights

09 makes these problems particularly easy to see.

The silver van's headlights look like white LEDs embedded inside gray boxes. The windows look painted over.

These are texture-level changes.

## windows

Keep them opaque for now.

| Area | RGB |
|---|---|
| Upper windshield | 58, 65, 76 |
| Lower windshield | 27, 32, 39 |
| Upper side window | 43, 49, 57 |
| Lower side window | 18, 22, 27 |
| Rear glass | 24, 29, 36 |
| Window seals | 10, 11, 13 |

- Reflectance starting value **0.12** for existing SmoothPlastic glass.
- Bake extremely subtle seat headrest silhouettes behind the glass.
- Add faint variations suggesting the reflected sky.
- Make the upper window brighter than the bottom.

Don't model complete interiors yet.

## dirt

Your cars are too clean for the road conditions.

Bake into the existing vehicle textures:

- Dirty lower door band approximately 0.18–0.28 m tall.
- Desaturated gray-brown RGB **83, 78, 69**.
- Blend strength 6–12%.
- Behind wheels, increase to 15%.
- Add irregular spray patterns extending 0.35–0.60 m backward.
- Increase roughness in dirty areas by approximately 0.08.

Keep painted surfaces recognizable.

## headlights

i'd actually push back slightly on making them smaller.

The issue is the perfectly circular white source surrounded by a dark, largely inactive housing. Shrinking it further could make that worse.

| Component | Suggested appearance |
|---|---|
| Bright projector center | 0.035–0.050 m diameter |
| Illuminated reflector area | 0.10–0.16 m wide |
| Light color | RGB 241, 242, 235 |
| Reflector | RGB 145, 150, 154 |
| Dark internal housing | RGB 34, 36, 39 |

Give the surrounding reflector a soft baked brightness gradient. Keep the actual glowing center small.

---

# 7. menus

## 01 — title screen

**Current rating: 7/10.**

The composition works. I like the cold blue evening, the low camera, rear wheel, warm light on the asphalt and the guardrail leading into the distance.

Keep that direction.

What looks unfinished:

- The buttons are too faint.
- Ride competes directly with the black motorcycle underneath it.
- The guardrail posts on the right look like floating strips of white material.
- The motorcycle's upper body disappears into the background.
- The username in the bottom left feels disconnected.
- The title feels like temporary text, which makes sense given that it is.

### changes

| Element | Current | Suggested |
|---|---:|---:|
| Button text | 18 px | 20 px |
| Normal text | 180, 183, 187 | 220, 223, 226 |
| Selected text | — | 255, 255, 255 |
| Normal strip transparency | 0.45 | Keep |
| Hover transparency | — | 0.28 |
| Hover transition | — | 0.12 s |
| Title size | 58 px | 56–60 px |

Keep Highway Gothic. It fits.

Give Ride a slightly brighter default label than the other buttons.

Increase the warm bike lamp's brightness by 15% as a test. Look for a little more shape along the tank and tail.

The red taillight could also illuminate a small patch of ground behind the rear wheel.

**Keep the snow entirely behind the interface.**

## 02 — shop

**Current rating: 5/10.**

This is the weakest menu.

The tiny motorcycle preview looks like somebody dragged a separate rectangular window over the menu.

You already have a beautifully positioned full-sized motorcycle in the background, then you put another smaller, differently lit motorcycle directly over it.

I'd keep the layout and improve the relationship between the selection and its preview.

- Align the preview's top with the selected section.
- Leave 16–24 px between the list and preview.
- Increase preview width to approximately 340 px at this screenshot resolution.
- Give the preview a consistent dark background.
- Increase item name to 18 px.
- Increase ownership text to 16 px.
- Replace "Yours" with "Equipped" or "Owned".
- Move the current little white selection marker closer to the selected label.

The preview lighting should resemble the title lighting.

Keep the 24° tilt.

## 03 — pause menu

**Current rating: 8/10.**

The tilt works. The menu feels connected to the riding view, and the hierarchy is immediately understandable.

My only real complaints are readability and spacing.

- Increase labels to 20 px.
- Keep the heading at 32 px.
- Increase row height to 44 px.
- Use 5–6 px gaps.
- Make Resume slightly brighter.
- Give Start over a confirmation if accidentally resetting a meaningful run would be frustrating.

Don't redesign this page. It's already close.

---

# 8. what should actually be in the shop?

Think about what the player sees for 99% of their time playing.

Their hands, handlebars, dashboard and key tag.

That's where your cosmetics have value.

| Cosmetic | Priority | Why |
|---|---|---|
| Key tags | Extremely high | Constantly visible and recognizable |
| Glove designs | Extremely high | Large part of the player's view |
| Dashboard themes | High | Visible throughout every ride |
| Cockpit details | High | Personalizes the bike |
| Bike paint and liveries | Medium | More useful in previews and multiplayer |
| Different bike models | Medium | Expensive to produce properly |
| Name tags | Low currently | Almost no value without other players |
| VIP | Low currently | Needs a genuinely useful cosmetic offering |

### what i'd launch with

- 10–15 key tags.
- 5–8 optional glove designs.
- 3 dashboard color themes.
- A few subtle tank and trim finishes.
- Original default bike, gloves and red strap available permanently.

Keep the default cockpit exactly as it currently looks.

Let players preview cosmetics from the actual riding perspective before buying.

I'd hold off on VIP and the paid OG name tag until multiplayer gives them a reason to exist. A 99 Robux title nobody else can see is a weak purchase.

---

# 9. the name

## my pick is **Through Traffic**

It describes the main gameplay mechanic immediately, works at any time of day, looks good in uppercase road-sign lettering and doesn't sound overly dramatic.

| Name | Rating | Existing games |
|---|---:|---|
| **Through Traffic** | 9/10 | Couldn't verify an exact standalone Roblox match. Similar titles exist. |
| Between Lanes | 8.5/10 | An existing motorcycle racing game already uses this exact name. [ItchTracker](https://itchtracker.pexy.io/game/1327159?utm_source=chatgpt.com) |
| Highway Riders | 7.5/10 | Multiple existing games use it, including an Android motorcycle game. [aidanspencer.itch.io](https://aidanspencer.itch.io/highway-riders?utm_source=chatgpt.com) |
| Rush Hour Riders | 6/10 | Couldn't verify an exact match. Sounds more arcade-oriented. |

I couldn't establish exclusive availability for any of these.

For Roblox discovery I'd use **Through Traffic [Motorcycles]** as the experience listing and simply **THROUGH TRAFFIC** on the title screen.

Keep NOT REAL on the key tag. It works there regardless of the game's name.

---

# 10. what to build next

First, the performance situation.

| Measurement | Round 2 | Round 3 |
|---|---:|---:|
| Average frame time | 22.9 ms | 18.5 ms |
| Approximate FPS from average frame time | 44 | 54 |
| Slowest 1% frame time | 59 ms | 35 ms |

You've improved considerably, but you're still **1.83 ms over the 60 fps budget** on average.

The following costs are estimates. I haven't profiled the current build.

| Step | Change | Estimated frame cost | Success test |
|---|---|---|---|
| 1 | Windscreen transparency and shading | Essentially neutral | 05's sky continues naturally through the windscreen. Upper edge causes only a 3–5% brightness change. |
| 2 | Roadside grass and vegetation blur | Potential saving of 0.2–1.0 ms if geometry and transparency decrease | 07 no longer has giant sharp grass blades. Trees in 06 retain their original brightness when blurred. |
| 3 | Brake lights and uneven traffic gaps | Approximately 0.05–0.30 ms additional script time | Cars brake progressively and the forward view regularly contains believable traffic at different distances. |

Profile each stage using the same 25-second high-speed route, graphics settings and traffic seed.

For the moment, skip:

- New global lighting presets.
- Additional traffic blur copies.
- More vehicles.
- Full vehicle interiors.
- Additional bike models.
- More complicated lens effects.
- A complete menu redesign.
- Moving traffic between lanes before signaling is reliable.

**The roadside is the biggest visual improvement available. The windscreen is the easiest one. That's why I'd start there.**

---

# paste this into claude

```text
Milestone 1 — fix the motorcycle windscreen only.

Read START HERE - Motorcycle Prototype.md and inspect the current Studio setup before making changes.

Our target is the appearance of a clear, lightly tinted motorcycle windscreen viewed through a real helmet camera.

The current windscreen creates a clearly visible gray bubble across the sky in Astra Round 3 screenshots 04, 05, 06 and 07. The measured brightness difference immediately across the upper edge is approximately 11–12%. Reduce that difference to approximately 3–5%.

Preserve the current mesh, size, curvature, position, silhouette and existing black strips along its lower sides. Keep the tall windscreen with no black line across the top.

1. Inspect the current windscreen.

Find BikeMeshes.body__screen_1 and all code responsible for applying or overriding its appearance when the bike is spawned.

Check its actual Material, Transparency, Reflectance, Color, CastShadow, LocalTransparencyModifier, SurfaceAppearance and whether multiple overlapping transparent surfaces contribute to the tint.

Check that the windscreen is excluded from BikeSmear copies.

Record the existing values before changing anything.

The older lighting documentation lists Transparency 0.85, Reflectance 0.10 and RGB 20,24,28. Verify these against live Studio values.

2. Test the following appearance on the existing windscreen.

Material = Enum.Material.SmoothPlastic
Transparency = 0.945
Reflectance = 0.02
Color = Color3.fromRGB(65, 72, 76)
CastShadow = false

If an existing SurfaceAppearance changes how these properties behave, inspect it and use the simplest reversible equivalent. Do not delete existing assets.

Do not add extra transparent geometry, lights, reflections, global post-processing or screen overlays.

Do not add dirt or water marks in this milestone.

3. Create controlled comparisons.

Capture the exact same frozen rider view with each of these versions.

A. Current original windscreen.
B. Transparency 0.925.
C. Transparency 0.945.
D. Transparency 0.965.
E. Completely invisible windscreen as a diagnostic comparison only.

Use RGB 65,72,76 and Reflectance 0.02 for B, C and D.

Capture comparisons at the following positions.

- Stopped in the center of the highway.
- Riding straight at approximately 119 mph, matching Astra Round 3 picture 04.
- Approaching traffic at approximately 193 mph, matching picture 05.
- Hard right lean close to the guardrail at approximately 151 mph, matching picture 07.

Keep the camera, sky, fog, traffic positions, time and lighting identical between versions of each comparison.

Measure the brightness difference through the upper central windscreen using the invisible version as the baseline, sampling identical sky pixels. Target 3–5% darkening. Check that road markings and vehicles also remain clear through the screen.

Choose the version closest to that target while retaining a faint visible tint.

4. Performance test.

Run the existing 25-second high-speed benchmark near 290 mph. Report average frame time, slowest 1% frame time, any rendering issues and console errors.

The change should add no new per-frame script work or geometry.

5. Do not touch anything else.

Keep the handling, lean, camera, 96-degree vertical FOV, speed-based FOV, head shake, lens movement, matte black bike, chrome, dashboard, red NOT REAL strap, gloves, arms, traffic blur length and copies, bike blur, road, grass, trees, traffic behavior, crash screen, title screen, shop, menus, clouds, fog and all global lighting unchanged.

Do not proceed to roadside improvements, brake lights, traffic gaps, menu changes or other milestones.

Stop after the windscreen comparisons. Show me the original, the three candidates, the invisible diagnostic, the measured brightness differences and the performance results. Tell me which one you recommend and wait for me to choose.
```
