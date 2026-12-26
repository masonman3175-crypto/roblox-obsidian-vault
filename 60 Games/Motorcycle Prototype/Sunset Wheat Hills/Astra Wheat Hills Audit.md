# Astra Wheat Hills Audit

Her review of version 123, pasted in by Cade on 2026-12-24. What was done with it: [[START HERE - Motorcycle Prototype]].

---

# Astra | Wheat Hills realism audit

Cade, I think **Wheat Hills has a bigger gap between what it could look like and what it currently looks like than anything else we've built in Cruise.**

The idea is excellent. There's something genuinely appealing about riding a black sport bike through enormous golden fields with the sun going down, traffic passing you, and nothing ahead for miles. It's immediately recognizable, it gives the game a completely different atmosphere from Outskirts, and it could make for some incredibly good-looking clips.

But the current version looks like a motorcycle game taking place inside a very orange computer-generated landscape.

There are some pretty serious problems here. A few are artistic decisions, several are technical problems with how the scene was built, and some are actual bugs.

The most frustrating part is that **we already had a considerably better-looking version of this environment in the Blender concept pictures.** Somewhere between those pictures and the actual game, we lost most of what made the scene convincing.

I went through all four screenshots, the original concept renders, the map-generation scripts, the exported grass geometry, the grass textures, the sky-generation code, and the current scripts in Roblox Studio.

I also measured the pixels in the screenshots and examined the actual dimensions of the exported grass meshes.

I changed nothing. This is a read-only art direction and technical review. I haven't ridden the map myself or watched it in motion, so I'll distinguish problems I can confirm from things that still need a playtest.

---

# 1. Everything wrong with it, ranked

These scores represent how severely each problem breaks the illusion of real helmet-camera footage.

| Rank | Problem | Severity | Where it's most obvious |
|---|---|---:|---|
| 1 | The wheat turns into a solid orange wall at speed | **10/10** | 03 |
| 2 | The grass floats, clips through the road and exposes its rectangular construction | **10/10** | 01, 02, 04 |
| 3 | The lighting has almost no convincing directional shadows | **10/10** | All four |
| 4 | The wheat is enormously too bright and uniformly illuminated | **9.5/10** | 02, 03, 04 |
| 5 | The clouds look like stylized 3D renders | **9.5/10** | All four |
| 6 | The landscape is almost completely empty | **9.5/10** | 02, 03, 04 |
| 7 | The wheat doesn't look like a real agricultural field | **9/10** | 02, 04 |
| 8 | The entire world has been pushed into the same orange and brown palette | **9/10** | All four |
| 9 | The roadside has no believable transition between asphalt and farmland | **9/10** | 01, 02, 04 |
| 10 | The hills are smooth, bare and visibly generated | **9/10** | 04 |
| 11 | The sky and landscape lack convincing atmospheric depth | **8.5/10** | 02, 03, 04 |
| 12 | The road looks like a perfectly manufactured flat surface | **8.5/10** | 02, 04 |
| 13 | The vehicles look disconnected from their surroundings | **8.5/10** | 02, 04 |
| 14 | The sun looks like a white ball surrounded by a filter | **8/10** | 03, 04 |
| 15 | The windscreen is still a giant translucent dome | **8/10** | 03 |
| 16 | The fence looks like a thin black line suspended in the grass | **8/10** | 02, 04 |
| 17 | The vegetation all grows and bends in the same direction | **8/10** | 01, 02, 04 |
| 18 | The traffic motion blur still produces duplicate silhouettes | **7.5/10** | 03 |
| 19 | The road markings are too clean and mechanically consistent | **7.5/10** | 02, 03, 04 |
| 20 | The motorcycle is too dark relative to its surroundings | **7/10** | 01, 02, 04 |
| 21 | The menu obscures the best part of the title composition | **7/10** | 01 |
| 22 | The title-screen sun flare is calculated using the wrong camera | **Confirmed bug** | 01 |
| 23 | The environment has almost no evidence of human activity outside traffic | **7/10** | All four |
| 24 | The road's perfectly straight, flat geometry exaggerates every other repetition | **7/10** | 03, 04 |

Some of these problems share the same underlying cause. We can fix quite a few of them together.

The first six are where I'd spend the majority of the next development pass.

---

# 2. The most important comparison

## What we were trying to build

![Original Wheat Hills riding concept](<3 Second look, riding.jpg>)

## What we actually built

![Current Wheat Hills at 106 mph](/var/folders/sq/5grlbyqs2358h1bk17hzm9k40000gn/T/codex-clipboard-1bafb8b9-38d6-4360-9a74-dfdecce30724.png)

Look at these two pictures for a minute.

They're remarkably similar in terms of the underlying composition. The motorcycle occupies roughly the same area. The sun is in approximately the same part of the sky. There's a dark road, golden grass on both sides, distant traffic and a hill on the right.

Yet they feel like completely different games.

The first one feels like somewhere you'd actually want to go riding.

The second feels like a demonstration of a scenery system.

Here's what disappeared between them.

| Feature | Original concept | Current game |
|---|---|---|
| Grass | Individual illuminated tips over deep shadows | Extremely bright yellow surface |
| Road | Rich golden reflection extending toward the rider | Mostly flat reddish-gray pavement |
| Hills | Distinct agricultural land with texture | Smooth brown mounds or fuzzy gold slopes |
| Sky | Irregular cloud formations at different distances | Separate rounded cloud formations |
| Trees | Important silhouettes that establish scale | Almost invisible |
| Sunlight | Travels across the entire environment | Concentrated around the sun and some shiny objects |
| Shadows | Define the shape of the environment | Largely absent |
| Near roadside | Dark, irregular and detailed | Perfectly linear with visible geometry boundaries |
| Distance | Multiple overlapping layers of land | One relatively flat horizon |
| Motion | Grass retains its identity through blur | Grass becomes a horizontal orange streak |

The original Blender picture has its own shortcomings. It's also a composed render with an in-game motorcycle image placed over it, so it isn't a perfect technical benchmark.

But artistically, it communicates the intended environment much better.

We need to recover that.

---

# 3. What I notice immediately in each screenshot

## Screenshot 01 | Title screen

![Wheat Hills title screen](/var/folders/sq/5grlbyqs2358h1bk17hzm9k40000gn/T/codex-clipboard-5a295027-6a62-446b-bfda-208009e52ad8.png)

My eyes go to the following things in order.

1. The huge, soft orange clouds.
2. The extremely bright wheat on the right.
3. The motorcycle's black silhouette.
4. The obvious brown triangular area underneath the wheat.
5. The rectangular chunks of wheat hanging over the road.
6. The menu covering the motorcycle.
7. The second little circular light behind the menu.

That brown area on the right is absolutely brutal.

You can see individual sections of the grass ending at different horizontal positions. There are places where the grass looks like somebody took a rectangular photograph of wheat and held it above the asphalt.

Which, technically, is extremely close to how the grass is being rendered.

Even somebody who knows nothing about game development will recognize something is wrong there.

The motorcycle itself looks pretty good from this angle. The rear tire, exhaust, silhouette and mechanical detail are considerably more convincing than the landscape behind it.

However, it appears to be standing upright entirely by itself. If there's a kickstand down, it isn't communicating clearly from this angle. A subtle parked lean and a visible support point would make the title shot feel more grounded.

The bright sky also makes the title lettering weak. More on that later.

**Current realism score: 4.5/10.**

The underlying composition has the potential to be one of the nicest pictures in the entire game.

---

## Screenshot 02 | Stopped with the truck approaching

![Wheat Hills stopped with truck](/var/folders/sq/5grlbyqs2358h1bk17hzm9k40000gn/T/codex-clipboard-f583b605-02d2-42a4-9f4f-b5d3a7654e62.png)

This is probably the best diagnostic picture of the environment.

There is no significant motorcycle motion blur hiding anything. We can judge the actual materials and geometry.

The first things I see are:

- The truck looks like a toy.
- The wheat looks like an enormous carpet of illuminated feathers.
- The entire hillside on the right looks like it has the same material from the road to the crest.
- The fence disappears into the grass, leaving a thin black horizontal line.
- The grass ends in triangular and rectangular shapes beside the asphalt.
- The road appears to be made from repeating horizontal sections.
- There is almost nothing establishing the actual scale of the landscape.
- The sky looks painted.
- The truck has no convincing long shadow, despite being directly in front of the sun.
- The motorcycle's instruments and hardware are surrounded by extremely dark areas.

The strongest part of this screenshot is still the cockpit.

The fork adjusters, ignition, controls, dashboard and red strap give you several recognizable objects with real-world dimensions.

Look beyond them, and it becomes much harder to tell whether the hill is 30 meters away, 300 meters away, or a miniature model behind the truck.

That's a scale problem.

**Current realism score: 4/10.**

---

## Screenshot 03 | Riding at 106 mph

This is the most important picture of the four because it's closest to what somebody scrolling through a gameplay clip would see.

It's also the picture with the most damaging problem.

The wheat on the right has turned into what looks like a yellow racetrack barrier.

There are perfectly parallel streaks running along its entire length. Above those streaks there's a fairly sharp boundary where the ordinary grass-covered hill suddenly starts again.

The fence posts remain visible.

The upper part of the field remains comparatively sharp.

The lower part becomes an orange wall.

The road and the vehicle ahead remain relatively clear.

All of these different things appear to be experiencing different kinds of motion.

I can also see the outline of the windscreen extremely clearly against the sky. There's a large transparent arch directly in front of the rider that looks almost like another distant hill.

The truck disappearing off the left side of the picture has multiple partially transparent edges, which is the same traffic-blur issue we identified in the last round.

The van ahead is also getting lost in the orange glow. Its silhouette survives, but the rear of the vehicle has very little readable information.

**Current realism score: 3/10.**

This should be the main benchmark image for the next pass.

If screenshot 03 starts looking convincing, the game will make a substantial jump forward.

---

## Screenshot 04 | Riding slowly along the left shoulder

![Wheat Hills left shoulder](/var/folders/sq/5grlbyqs2358h1bk17hzm9k40000gn/T/codex-clipboard-e0bc2bd1-5c36-419c-82cb-3beb5e124e28.png)

This screenshot exposes a completely different set of problems.

Look at the lower-left corner.

There's a long, smooth orange-brown strip between the wheat and the asphalt. Above it, you can see dark gravel-like sections, sharp diagonal cuts and the ends of the grass pictures.

The grass appears to be standing on top of a perfectly manufactured platform.

Then look at the hill on the right.

The lower section is covered in bright wheat. The upper section suddenly turns into smooth brown land with several dark ribbons painted across it.

There's even a little dark slash sticking above the crest that I would investigate. It could be a distant tree picture being viewed from a difficult angle. I can't confirm that from this screenshot alone.

The SUV is also revealing. Its windows look like solid dark-purple material, its body is very smooth, and its relationship to the light is weak.

**Current realism score: 3.5/10.**

This is the picture I'd use to approve the roadside geometry and distant field materials.

---

# 4. The wheat at speed is completely broken

This is the first thing I investigated in the code.

I wanted to understand why the wheat in screenshot 03 looks so radically different from the other three pictures.

The answer is in [WheatHills.luau](<WheatHills.luau>).

The map uses 384 individual moving grass clumps at low speeds. As you accelerate, it introduces a set of long textured strips alongside the road.

The current transition is calculated with this:

```lua
local streak = math.clamp((smear - 0.12) / 0.3, 0, 1)
```

The default motion-blur profile uses a simulated shutter duration of 1/60 second.

That gives us the following behavior when riding straight.

| Speed | Simulated movement during shutter | Strength of replacement strips |
|---:|---:|---:|
| 0 mph | 0 m | 0% |
| 10 mph | 0.075 m | 0% |
| 20 mph | 0.149 m | 10% |
| 30 mph | 0.224 m | 35% |
| 40 mph | 0.298 m | 59% |
| 50 mph | 0.373 m | 84% |
| 56.4 mph | 0.420 m | 100% |
| 106 mph | 0.790 m | 100% |
| 150 mph | 1.118 m | 100% |
| 200 mph | 1.490 m | 100% |
| 270 mph | 2.012 m | 100% |

**At approximately 56 mph, every single one of the 384 moving grass clumps is hidden.**

That's important because most of the actual gameplay happens substantially above that speed.

The wheat we spent all that time making move in the wind is invisible during the majority of a fast ride.

The replacement consists of five strips on each side.

- One sloping surface beside the pavement.
- Two surfaces over the top of the wheat.
- Two additional layers of wisps.

The strips use procedurally generated horizontal streak textures.

I inspected the actual generator in [smear.py](<smear.py>).

Those textures have no underlying individual wheat stalks or actual wheat heads. Their appearance comes from generated directional patterns.

That's why screenshot 03 looks like somebody stretched an orange image horizontally across the entire side of the road.

### There are five separate problems with this system

#### A. The replacement material doesn't preserve the original plant

A blurred photograph of wheat still contains large groups of dark stalks, bright heads, gaps between groups, changes in height and irregular shadows.

The current replacement loses most of those features.

#### B. The same texture represents almost every meaningful riding speed

At 60 mph, 106 mph, 200 mph and 270 mph, the replacement uses the same completed texture.

The apparent motion of the surface changes as the player moves faster, but the texture's baked blur length has already reached its maximum.

#### C. The replacement has a different lighting model

The replacement Beams have `LightInfluence` set to zero.

The nearby standing grass uses lit meshes with SurfaceAppearances.

Consequently, the two representations have different relationships with the surrounding light.

That helps explain the very obvious transition between the orange streaks and the field behind them.

#### D. The standing grass disappears all at once

The strips gradually appear, but the actual clumps remain visible until the replacement reaches full strength.

Then all 384 moving clumps are hidden together.

I'd specifically test accelerating and decelerating around 50–60 mph. There's a potential visual pop there.

#### E. The geometry has a perfectly manufactured cross section

The replacement begins 6.55 m from the center of the road and rises toward a series of fixed heights.

Every section of the roadside has the same shape.

Real grass would have taller groups, collapsed patches, dips, bare areas and isolated stalks sticking above the rest.

### What I would build instead

Keep the performance optimization. Replacing hundreds of moving meshes with a much smaller representation at speed is a sensible idea.

Change what that representation contains.

There is already a useful starting point inside [cards.py](<cards.py>). It contains an alternate generation path that renders a long arrangement of actual wheat and creates blurred versions from that image.

I'd develop that approach.

Render a broad, layered section of the actual grass in Blender with:

- Dark stalks and roots.
- Bright individual wheat heads.
- Groups of flattened plants.
- Occasional taller weeds.
- Irregular gaps.
- Small patches with different colors.
- An uneven upper silhouette.
- Shadow information underneath the plants.

Generate several versions with progressively longer horizontal motion blur.

| Representation | Starting blur distance |
|---|---:|
| Slow | 0.15–0.25 m |
| Moderate | 0.35–0.55 m |
| Fast | 0.7–0.95 m |
| Very fast | 1.2–1.5 m |
| Maximum | 1.8–2.0 m |

These are proposed art-test values based on the existing shutter system.

I'd keep a small number of irregular silhouettes visible above the blurred field, particularly slightly farther from the rider.

The player needs to recognize that they're passing vegetation even when going extremely fast.

I'd also introduce some hysteresis around the transitions so a bike hovering around one speed doesn't make the environment repeatedly change appearance.

**The goal is that the player can recognize the exact same field at 0 mph, 100 mph and 250 mph.**

Right now it looks like the game changes the entire roadside material when you accelerate.

---

# 5. The floating grass is a real geometry problem

This one goes deeper than the visual appearance of the texture.

I opened the exported [land.glb](<game/land.glb>) and measured the vertices of the three moving grass models.

The asphalt ends 6.3 meters from the road center.

The first row of grass is centered at 7.75 meters, with some random variation.

That leaves a nominal gap of 1.45 meters between the center of the grass clump and the edge of the pavement.

Here are the actual horizontal extents of the exported clumps.

| Model | Leftmost vertex | Rightmost vertex | Total width |
|---|---:|---:|---:|
| Clump 0 | -2.06 m | +2.17 m | 4.23 m |
| Clump 1 | -1.96 m | +2.38 m | 4.34 m |
| Clump 2 | -2.08 m | +1.51 m | 3.59 m |

Some of that width is transparent, so I also checked the alpha channel of the actual grass texture against the geometry.

Even accounting for that transparency, the visible lower portions of these plants can extend approximately 1.76–1.99 meters toward the pavement in their unrotated, normal-size configuration.

That means some visible grass can reach **roughly 31–54 centimeters inside the asphalt boundary** before accounting for random scale, rotation, position or wind.

And then the code adds:

- Up to 35 cm of horizontal position variation.
- Up to 15% additional size.
- Approximately 20 degrees of random rotation in either direction.
- Additional rotation from wind.

This explains a considerable amount of what we're seeing in screenshots 01 and 04.

### There's a second problem underneath the grass

The terrain generator creates a shallow ditch beside the road.

However, the moving grass is positioned at a constant vertical height.

I checked the generated terrain cross section against the grass placement.

| Grass row distance from road center | Approximate terrain height | Nominal grass mesh root height |
|---:|---:|---:|
| 7.75 m | -0.113 m | -0.040 m |
| 9.40 m | -0.190 m | -0.040 m |
| 11.10 m | -0.061 m | -0.040 m |
| 12.80 m | -0.043 m | -0.040 m |

That puts the nominal roots of some central clumps around **15 centimeters above the ground**.

The transparent fade at the bottom of the grass artwork can make the visible separation even larger.

Wind rotation can further expose the bottom edges.

This is a confirmed mismatch between the generated terrain and the grass placement. The precise amount visible on each individual clump depends on its transform and texture.

### How to fix it

I would make a separate set of grass clumps specifically for the roadside boundary.

The existing wide clumps can stay farther into the field.

The first row should use much narrower groups, individually positioned so the bottom of the plant is guaranteed to intersect the ground.

I'd also calculate the actual height of the terrain beneath each moving clump when creating it.

The ditch cross section is already known, so this can be calculated once per relevant placement. We don't need hundreds of raycasts every frame.

The grass should be anchored into the terrain, with the upper portion responding to wind.

The current system rotates the entire clump, which can make the roots move around as well.

### My proposed roadside cross section

All distances below start at the edge of the asphalt.

| Distance | What belongs there |
|---|---|
| 0–0.25 m | Broken asphalt edge, dust, gravel and exposed dirt |
| 0.25–0.60 m | Sparse dry weeds, small stones and short grass |
| 0.60–1.30 m | Irregular taller grass with visible soil between groups |
| 1.30–3.00 m | Dense waist-high and chest-high vegetation |
| 3–8 m | Full wheat, shallow drainage and occasional fence posts |
| Beyond 8 m | Larger field patterns and agricultural land |

These boundaries should vary along the road.

Some stretches should have wheat growing very close to the shoulder. Others should expose considerably more dirt.

Keep the existing rideable shoulder width and collision behavior while testing the visual transition.

**I want to be able to stop the bike, look directly down the edge of the road, and have absolutely no idea where one grass mesh ends and the next begins.**

---

# 6. The grass is much, much too bright

This might be the biggest artistic mistake in the scene.

Look at this original stopped concept.

![Original stopped wheat concept](<4 Second look, stopped.jpg>)

Now compare that to screenshot 04.

The grass in the original concept contains a tremendous amount of darkness.

You see individual illuminated seed heads and stalks because they're surrounded by darker plants behind them.

The grass in the actual game is bright from practically its roots to its highest point.

Every plant appears to be receiving nearly the same amount of light.

The result resembles a glowing carpet.

### I measured the difference

I sampled corresponding areas in the current 106 mph screenshot and the original riding concept.

These are display-image brightness values on a 0–255 scale, calculated from the RGB channels. They are useful for comparing the compositions, although they aren't physical light measurements. The different camera positions also mean they aren't a controlled material comparison.

| Area | Current game | Blender concept |
|---|---:|---:|
| Right foreground wheat | **141** | **57** |
| Darker section of asphalt | 51 | 79 |
| Sunlit road area | 131 | 180 |
| Overall median image brightness | 83 | 81 |

That last row is extremely interesting.

The overall brightness of these two pictures is almost identical.

Yet the actual game has a foreground field that is more than twice as bright in the sampled area, while the road is substantially darker.

The relationship between the field and the road has effectively been reversed.

In the current game, that section of wheat is approximately **2.8 times as bright as the darker asphalt sample**.

In the concept, it is approximately **0.72 times as bright**.

That is a massive difference in where your eye goes.

It also means globally reducing the exposure is unlikely to solve the problem. It would make an already dark motorcycle and road even darker.

### Why it's happening

Several things are working together.

- The baked grass pictures already contain strong golden lighting.
- The grass receives additional lighting in Roblox.
- The grass uses a white tint as its starting point.
- The generated grass cards share the same surface-normal direction.
- The field contains very little effective self-shadowing.
- The surrounding ambient light is strongly warm.
- The replacement motion-blur material has its own bright orange appearance.

In [land.py](<land.py>), the standing grass cards are deliberately given a common surface-normal direction.

I understand why. It prevents every individual rectangular card from having a visibly different lighting response.

Unfortunately, it also contributes to the appearance of an enormous uniformly illuminated surface.

### What I would change

I'd start by making three test versions of the grass tint.

| Test | Proposed `GrassTint` |
|---|---|
| A | `Color3.new(0.82, 0.78, 0.72)` |
| B | `Color3.new(0.68, 0.63, 0.56)` |
| C | `Color3.new(0.55, 0.51, 0.46)` |

Those are diagnostic tests. I would expect the final result to require work inside the texture itself.

The more important change is to introduce a stronger vertical distribution of brightness.

| Part of plant | Proposed relative brightness |
|---|---:|
| Roots | 15–25% |
| Lower stalks | 25–45% |
| Middle stalks | 45–65% |
| Upper stalks | 65–85% |
| Sunlit seed heads | 85–100% |
| Occasional bright highlights | Above surrounding vegetation |

I also want variation across the field.

Some sections should be dark ochre. Some should be pale straw. Some should have a little dusty olive mixed through them. Some should be flattened enough to expose darker soil.

A golden wheat field contains a surprising amount of brown, gray, muted green and shadow.

At the moment we're using almost exclusively the prettiest yellow part of the plant.

---

# 7. The grass doesn't quite look like wheat

Even when stationary, there's something strange about the vegetation.

It looks like golden ornamental grass.

Or the soft decorative grass you might find beside a landscaped building.

The feathers are long, soft and similarly angled. They repeat so densely that the individual plants become difficult to distinguish.

The current generator does contain different kinds of stalks, colors and plume arrangements. You can see that effort in the source artwork.

But in the final game, those differences get overwhelmed by the density, illumination and shared direction.

### What real farmland needs visually

I'd build four vegetation families.

**Standing crop**

- Mostly upright stems.
- Distinct individual seed heads.
- Some slight bending toward the top.
- Areas of differing maturity.
- Occasional larger clusters leaning together.

**Roadside weeds**

- Taller, more irregular shapes.
- Thin seed stems.
- Dry branching plants.
- Occasional muted green leaves.
- Small isolated groups.

**Dry grass**

- Shorter blades.
- Much more irregular directions.
- Brown lower layers.
- Patches of exposed ground.
- Less pronounced seed heads.

**Flattened crop**

- Bent groups lying over other plants.
- Darker and lighter areas reflecting at different angles.
- Patches where wind or farm activity has changed the surface.

I would also increase the number of visibly different grass pictures.

The current main grass texture contains two primary rows of vegetation artwork. Multiple geometry arrangements help disguise that, but the same underlying visual language is everywhere.

I'd test an atlas containing six to eight genuinely different arrangements.

The objective is for the field to have several levels of variation.

- Individual stalks over centimeters.
- Clumps over meters.
- Patches over tens of meters.
- Farm fields over hundreds of meters.

Right now the individual clumps are trying to do almost all of that work.

---

# 8. The lighting doesn't behave like a sunset

This is probably the issue that makes the entire environment feel the least believable, even when somebody can't identify exactly what's wrong.

Look at the sun in screenshot 04.

It's very low in the sky.

At that angle, practically everything with height should be casting a long shadow.

Now look at:

- The truck.
- The SUV.
- The fence posts.
- The standing wheat.
- The little trees in the distance.
- The edge of the motorcycle.

Where are their shadows going?

There are some contact shadows and general dark areas, but very little visible evidence of the entire scene being illuminated from one specific direction.

### The angle makes this particularly noticeable

The sky was created with the sun approximately 6.5 degrees above the horizon.

Using that angle, an unobstructed object's projected shadow on level ground would be roughly 8.8 times its height.

| Object | Approximate height | Geometric shadow length |
|---|---:|---:|
| Short grass | 0.4 m | 3.5 m |
| Wheat | 1.3 m | 11.4 m |
| Fence post | 1.4 m | 12.3 m |
| Sedan | 1.5 m | 13.2 m |
| SUV | 1.8 m | 15.8 m |
| Box truck | 3.4 m | 29.8 m |
| Semi | 4.1 m | 36.0 m |
| Tree | 13 m | 114 m |

Those are geometric lengths before accounting for terrain, intervening objects, scattering and the finite size of the light source.

We don't need to visibly render all of those shadows at full length and darkness.

But we absolutely need some evidence of them.

The current environment has a low sunset sky paired with lighting that often feels like it's coming from everywhere.

### The traffic has a particularly important limitation

I checked [Traffic.luau](<../Traffic/Traffic.luau>).

The vehicle parts have shadow casting disabled. Each vehicle uses a baked shadow picture underneath it.

That contact shadow is useful for grounding the wheels on the road.

At golden hour, it leaves out a huge amount of directional information.

That's one reason the truck in screenshot 02 looks pasted into the scene.

### The most valuable new effect would be directional shadows across the road

Imagine riding along the shoulder and seeing:

- Thin diagonal shadows from the wheat.
- A fence post's shadow occasionally extending across your path.
- A truck's shadow stretching back toward you before the truck passes.
- The shadow of a nearby tree briefly crossing the road.
- Darker patches where the landscape rises between you and the sun.

That would contribute enormously to both realism and the sensation of speed.

### How I'd implement it within the existing performance budget

I would test three approaches, starting with the cheapest.

**Roadside vegetation**

Bake an irregular, partially transparent shadow texture from the actual grass geometry in Blender, projected at approximately the intended sunset angle.

Place it over the appropriate shoulder and fade it toward the road.

Start with approximately 12–25% visible darkening, with some individual stronger streaks.

Keep it broken and irregular.

**Traffic**

Retain the existing contact shadow and add a second elongated, directionally projected shadow for nearby vehicles.

Start with a softer 10–20% darkening for the long portion, increasing toward the vehicle.

The shadow should point away from the actual sun direction.

Use a distance limit and fade it out smoothly for distant vehicles.

**Trees**

Bake directional shadows into nearby land textures where their positions are fixed, or use a small number of projected shadow cards for individually placed trees.

Test actual dynamic shadows selectively before enabling them on large numbers of objects.

The first thing I would want to see is screenshot 02 with a genuine directional truck shadow crossing the road.

I think that single change would make the truck considerably more convincing.

---

# 9. Everything is orange

There is a distinction between an image illuminated by golden sunlight and an image where nearly every material has been colored orange.

The current scene leans too heavily toward the latter.

The sky is peach.

The clouds are pink and orange.

The grass is yellow-orange.

The dirt is orange-brown.

The road is reddish-brown.

The shadows are reddish-brown.

The white truck is pink.

The motorcycle's silver components are copper.

The glass is purple-brown.

There is almost nowhere for your eye to find a neutral or cool color.

That makes the image feel processed.

### I checked the current lighting values

The Wheat Hills lighting preset includes:

| Setting | Current value |
|---|---|
| Brightness | 3.2 |
| Exposure compensation | 0 |
| Ambient | 74, 56, 52 |
| Outdoor ambient | 150, 112, 100 |
| Environment diffuse scale | 0.6 |
| Environment specular scale | 0.8 |
| Atmosphere color | 255, 196, 140 |
| Atmosphere decay | 255, 150, 90 |
| Color correction saturation | +0.06 |
| Color correction contrast | +0.06 |
| Color correction tint | 255, 246, 236 |

Nearly every stage is reinforcing the same warm palette.

The sky artwork itself is already heavily colored.

The materials are warm.

The environmental lighting is warm.

The atmosphere is warm.

Then the color correction introduces another layer of warmth.

### My first lighting experiment

I'd create a second Wheat Hills lighting preset for comparison with these proposed starting values.

| Setting | Current | First experiment |
|---|---:|---:|
| Brightness | 3.2 | 2.8 |
| Exposure | 0 | 0 |
| Ambient | 74, 56, 52 | 56, 59, 70 |
| Outdoor ambient | 150, 112, 100 | 120, 116, 124 |
| Environment diffuse | 0.6 | 0.55 |
| Environment specular | 0.8 | 0.9 |
| Color correction saturation | +0.06 | -0.04 |
| Color correction contrast | +0.06 | +0.03 |
| Color correction tint | 255, 246, 236 | 255, 253, 250 |
| Atmosphere color | 255, 196, 140 | 238, 207, 180 |
| Atmosphere decay | 255, 150, 90 | 203, 158, 135 |

These are proposed starting points for an A/B comparison. They will need to be judged in Studio with the revised materials.

I'd keep the sunlight golden.

I want the shadows to contain some cool blue-gray and muted violet.

I want a white truck to have a warm illuminated edge, a fairly neutral front surface and cooler shaded areas.

I want the motorcycle to look black.

I want silver metal to look silver until it catches sunlight.

I want a golden field that contains enough dark and cool variation for the yellow highlights to feel special.

One important finding from the measurements is that the original concept actually has a higher overall median HSV saturation than the current riding screenshot.

That tells me a global desaturation filter alone would be the wrong solution.

**We need a better distribution of colors and brightness throughout the image.**

---

# 10. The clouds look extremely artificial

I'm going to be particularly blunt about the sky.

I think the current clouds look like they belong in a stylized animated movie.

They are beautiful in their own way. They have pleasing colors, soft shapes and dramatic highlights.

For the helmet-camera realism we're chasing, they're one of the largest giveaways in the entire game.

### What's wrong with them?

**Every cloud is individually interesting.**

Look at the upper half of screenshot 02.

There's a large cloud on the left. A separate puff near the middle. Another small formation above it. A dramatic formation on the right. Another formation extending off the side.

They all feel individually arranged.

The sky resembles a collection of decorative objects placed around the sun.

**The clouds are too rounded.**

There are numerous large, soft, cauliflower-like forms with smooth warm shading.

We need more:

- Torn edges.
- Thin wisps.
- Small detached fragments.
- Flattened cloud bases.
- Translucent sections.
- Areas where one formation disappears behind another.
- Distant fragments approaching the horizon.

**The clouds have exaggerated color separation.**

The illuminated portions are creamy yellow. The shaded portions become strongly pink and red.

The transition is frequently too clean.

A more restrained mixture of peach, dusty mauve, warm gray and pale yellow would look considerably more photographic.

**The sky lacks enough different levels of detail.**

The clouds occupy a large amount of the image, but their internal structure is very soft.

The sky also has large areas of almost uniform peach-colored emptiness between them.

**The distribution feels symmetrical.**

There are interesting clouds surrounding both sides of the composition, leaving a convenient area around the central sun.

The original riding concept has a much more convincing imbalance between the two sides.

### Why the sky looks this way

The new sky uses custom Blender clouds generated in [clouds.py](<clouds.py>) and processed through [sky_faces.py](<sky_faces.py>).

The cloud-generation and color-processing pipeline deliberately increases the pink tones and deepens the shaded sections.

The final sky is baked into six 1024-pixel skybox faces.

Increasing resolution might recover some detail, but the underlying cloud shapes and distribution are the more important problems.

### What I would do

I know you specifically want big orange clouds.

Keep them.

I'd change their composition considerably.

My ideal sky for Wheat Hills would contain:

- One enormous, irregular bank of orange and mauve cloud occupying much of the upper-right sky.
- A thinner, broken formation high on the left.
- Small distant cloud layers close to the horizon.
- A few fine, almost horizontal streaks.
- A patch of dusty blue-gray or muted lavender higher overhead.
- A large, bright, almost colorless area around the sun.
- More irregular openings between the formations.

I'd make two sky alternatives and compare them in exactly the same riding screenshot.

**Version A** would return to a photographic cloud source and preserve its natural cloud structure while repainting the light and color.

**Version B** would keep the custom Blender clouds, join more of them into larger formations, reduce the exaggerated pink shadow color and introduce substantially more fine structure.

My money would be on Version A for realism.

A photographic sky is one of the biggest opportunities we have to introduce an enormous amount of real-world complexity without increasing the runtime geometry count.

---

# 11. The sun and lens flare

The sun is a little too perfect.

In screenshot 03, it looks like a bright white circular object sitting on top of a peach gradient.

I measured the bright central area.

The current riding screenshot has a roughly 22-pixel-wide near-white core. The original riding concept has a bright core around 11 pixels wide.

Camera framing plays a role, but the current sun is visibly larger and softer.

The source sky also generates the sun using an inner bright region and a surrounding angular fade.

On top of that, the game adds:

- A large orange screen-space glow.
- A smaller warm glow.
- A concentrated bright center.
- Five additional flare spots.
- Bloom.

That's a lot of separate effects contributing to one light source.

The problem is that most of the visual impact stays in the sky and on the screen.

The surrounding landscape doesn't receive an equally strong response.

### I would try this

- Reduce the apparent white sun core by approximately 35–45%.
- Keep a much broader, softer atmospheric glow.
- Reduce the visibility of the individual circular flare ghosts.
- Introduce stronger grazing reflections on the road.
- Increase the separation between sunlit and shadowed vegetation.
- Let the sun briefly disappear behind appropriately positioned trees and vehicles.

I would keep some lens flare. It suits this map.

The most convincing lens flare will occur when it feels like the camera is struggling to photograph an extremely bright physical world.

### There's also a confirmed title-screen bug

Look at screenshot 01.

The main visible sun is around pixel position **694, 305**.

There's another pale circular feature around **781, 492**, partially obscured by the menu.

I checked the live `RideBike`, `TitleScene` and `WheatHills` scripts.

The order of operations is currently approximately this:

```lua
ride(dt)
    aim(dt)
    blur:update(...)
        self:glare(dt)

scene:aim()
```

The glare gets projected into screen coordinates using the motorcycle's riding camera.

After that, the game changes the camera to the external title-screen position.

The actual sky is then viewed from the title camera, while the glare is still positioned using the previous camera.

The difference is consistent with the two positions visible in the screenshot.

**This needs to be fixed.**

Run the glare projection after the final camera has been chosen for that frame.

The same principle should apply when pausing or using a free camera.

There is another limitation in the glare occlusion code. It checks nearby vehicles using simplified bounding boxes. It doesn't currently account for the full environment, including trees and land.

That will become more obvious once we add larger silhouettes near the sun.

---

# 12. The hills are one of the biggest disappointments

The map is called Wheat Hills.

The hills should be one of the most memorable things about it.

Right now they look like gently inflated brown surfaces surrounding a field of grass.

There are a few agricultural markings, particularly on the right hill in screenshot 04, but they don't carry enough visual detail to make the landscape convincing.

### The biggest problem is the transition from grass to farmland

I investigated how far the standing grass actually extends.

The terrain-generation script creates:

| Layer | Distance outward from pavement |
|---|---:|
| Moving grass clumps | Approximately 1.5–6.5 m |
| Near standing grass | 6.6–34 m |
| Middle-distance standing grass | 32–105 m |
| Main painted farmland transition | Approximately 105–165 m, with variation |

That means the game is covering the first hundred meters of land in standing grass geometry before the actual agricultural field material becomes dominant.

This is extremely relevant.

The earlier concept work had already identified that too much standing vegetation hides the harvest patterns.

We've effectively recreated that problem on a much larger scale.

The result can be seen in both directions.

In screenshot 02, the right hill is covered in the same bright fuzzy material.

In screenshot 04, the field becomes a comparatively bare brown surface once you can see beyond that material.

There's too little visual continuity between the two.

### What I would change

I'd test a considerably shorter range for dense standing grass.

| Distance from pavement | Proposed treatment |
|---|---|
| 0–8 m | Detailed roadside vegetation |
| 8–18 m | Dense standing crop with varied silhouettes |
| 18–35 m | Thinning crop geometry with visible painted ground |
| 35–60 m | Occasional standing patches and field boundaries |
| 60–250 m | Primarily textured agricultural land |
| 250–900 m | Larger field patterns, tree groups and atmospheric depth |

This could also free up a significant amount of geometry.

The current generation settings create 6,200 near grass rectangles and 4,600 middle-distance grass rectangles per side per active land piece.

With the current active layout, that's approximately **172,800 triangles of standing grass geometry**, before accounting for the separate moving clumps and any rendering culling.

Some of that budget could produce much more valuable scenery elsewhere.

I'd put that saved detail into the first fifteen meters, silhouette variation, scattered trees and small agricultural landmarks.

### The hills themselves also need more structure

I want to see:

- Two or three distinct overlapping ridges.
- A broad shoulder on one hill where the terrain levels off.
- A shallow depression between fields.
- A narrow darker strip where water would collect.
- An occasional steeper slope.
- A distant ridge that looks cooler and less saturated.
- Fields visibly wrapping around the land.

At present, many of the slopes have a visually similar smoothness.

The hill in screenshot 04 is especially revealing because the silhouette is almost a simple arc.

---

# 13. The landscape needs to look farmed

This is a huge missing ingredient.

If I removed the title and showed somebody screenshots 02 and 04, I'm not confident they'd immediately say they were looking at farmland.

They might say a desert covered in grass.

Or a prairie.

Or a golden field.

There's very little evidence that somebody owns this land, plants crops, maintains fences, drives machinery through it or harvests it.

That's what would distinguish Wheat Hills from a generic grassy landscape.

### The fields need different agricultural states

I'd establish four main field materials.

| Field type | Appearance |
|---|---|
| Standing wheat | Rich honey gold, darker underlying stalks, wave-like variation |
| Recently harvested | Pale beige stubble, exposed soil and strong harvesting patterns |
| Dry cultivated soil | Muted brown with visible parallel furrows |
| Less mature crop | Dusty yellow-green, darker and more subdued |

They should occupy large irregular sections of the landscape.

A player should sometimes ride alongside a field of standing wheat while the next hill contains a recently harvested field.

Then a strip of darker soil.

Then another large field of standing crop.

That alone would introduce enormous visual variety without requiring buildings everywhere.

### The tractor tracks need to feel embedded in the terrain

The dark curved markings in screenshot 04 are a good beginning.

However, they're much too smooth and isolated.

I'd test:

- Paired tire tracks approximately 1.6–2.2 m apart.
- Each track around 0.25–0.45 m wide.
- Larger harvesting bands around 6–12 m wide.
- Different directions for neighboring fields.
- Curved turns at field boundaries.
- Slightly overlapping harvesting passes.
- Darker headlands where equipment turns around.

These are artistic scale targets for the procedural generator.

The patterns should wrap naturally around the hills and change with the field boundaries.

I'd also introduce larger areas of color variation that are visible from several hundred meters away.

Farmland is one of those environments where very large, subtle patterns can contribute more to realism than thousands of tiny objects.

---

# 14. Where are the trees?

This was a really important part of the original concept.

Look again at the left side of the Blender riding picture.

There's a distinctive tree against the light.

Behind it, there's a distant irregular line of other trees.

That one tree does an enormous amount of work.

It tells you:

- How large the landscape is.
- How far the horizon is.
- Where the sun is.
- How bright the sun is.
- How far the motorcycle is traveling.
- That there is a real environment outside the road.

In the current screenshots, I can barely identify any trees.

There are a few distant shapes, but they don't establish the environment.

### The current placement explains why

The map has a small set of predefined tree positions.

The closer left-side tree has a 40% chance of appearing on a 270-meter piece of land.

The corresponding right-side tree has a 20% chance.

That works out to a long-run average of roughly one closer left-side tree every 675 meters and one closer right-side tree every 1,350 meters.

There are additional distant groups.

The problem is that those more distant groups can become almost completely absorbed by the hills and atmosphere.

The opening composition is also at the mercy of the placement system.

### I would deliberately compose the beginning of the ride

Every time somebody loads Wheat Hills, I'd guarantee that the first view contains:

- One significant tree around 100–160 m ahead on the left.
- Approximately 30–46 m to the left of the road center.
- Around 10–14 m tall.
- A group of shorter trees considerably farther behind it.
- A distinctive hill rising on the right.
- An open view toward the sun and the distant road.

This doesn't mean every kilometer needs exactly that arrangement.

The opening view deserves intentional composition because it's the scene everybody sees first.

After that, introduce controlled variation.

### Proposed tree population

| Type | Suggested frequency |
|---|---|
| Individual recognizable tree | Every 250–600 m |
| Small group of 2–5 trees | Every 500–1,200 m |
| Long distant agricultural windbreak | Every 800–2,000 m |
| Trees around a farm | Associated with the farm |
| Occasional completely open stretch | 400–900 m |

Use several genuinely different tree silhouettes.

At least five individual variations and three or four distinct group silhouettes would be a good start.

I'd keep the environment very open.

The point is to introduce occasional dark shapes against the enormous amount of warm, bright land.

We shouldn't accidentally recreate the forest from Outskirts.

---

# 15. The roadside fence is making the scene look cheaper

I understand why the fence is there.

It establishes scale, adds recognizable objects and provides a sense of speed.

Unfortunately, in screenshots 02 and 04, it mostly appears as a perfectly straight black line going through the grass.

The posts are almost invisible.

The wire is unusually prominent.

Then, in screenshot 03, the posts become much more visible because the ordinary grass disappears.

That produces another inconsistency between the stationary and moving versions of the environment.

### Current construction

The fence uses:

- Posts spaced every 6 meters.
- Wire at approximately 0.72 and 1.12 meters.
- A fixed distance of 10.2 meters from the road center.
- Wire thickness of about 1.8 centimeters.

The wire runs for 540 meters in a fixed position.

I'd also specifically check the wire during the 540-meter world repositioning. Its geometry is organized differently from some of the recycled roadside components, so there's a risk of visible endings or discontinuities around the wrap.

That's a playtest item.

### What I'd do instead

- Reduce the visual thickness and contrast of the wire.
- Allow stretches where the wire almost completely disappears into the wheat.
- Make the posts slightly taller relative to the nearby vegetation.
- Expose patches of darker ground around the base of selected posts.
- Vary the post height by approximately 5–12 cm.
- Introduce small variations in lean.
- Vary the spacing occasionally.
- Add occasional reinforced corner posts.
- Include a few farm access gates.
- Remove the fence entirely along some stretches.

I'd also vary the fence's distance from the pavement.

Some sections could run 4–6 m beyond the shoulder. Others could sit 10–20 m into the field.

Right now practically every element beside the rider forms a perfectly parallel line.

The field edge.

The fence.

The wire.

The pavement.

The centerline.

The streak texture.

There's an enormous amount of mathematical regularity in a scene that's supposed to feel organic.

---

# 16. The asphalt looks surprisingly bad in this lighting

The asphalt was already a concern on Outskirts.

Wheat Hills exposes the problem even more clearly.

There are no barriers, large roadside structures or extensive tree shadows to interrupt the road surface.

You can see a huge uninterrupted area of it.

In screenshot 04, it looks like a very clean, flat reddish-brown sheet.

In screenshot 02, there are broad repeating bands across the shoulder.

In screenshot 03, the central road has some reflected sunlight, but the reflection is weak compared with the amount of brightness in the surrounding field.

### The road needs several scales of surface information

**Very small detail**

- Aggregate.
- Tiny stones.
- Small pits.
- Fine surface grain.

**Medium detail**

- Worn tire paths.
- Slightly different roughness down the center of each lane.
- Discoloration.
- Small repaired cracks.
- Gravel accumulated near the edge.

**Large detail**

- Sections of differently aged asphalt.
- Subtle resurfacing boundaries.
- Darker repaired areas.
- Changes in reflectivity.
- Uneven roadside wear.

The smallest details will largely disappear when riding quickly.

The medium and large details are what keep the surface believable at speed.

### I would test a more neutral road color

The current Wheat Hills road color is:

```lua
Color3.fromRGB(112, 106, 104)
```

I'd test a few more neutral base colors after reducing the warm ambient lighting.

```lua
Color3.fromRGB(100, 101, 104)
Color3.fromRGB(93, 95, 98)
Color3.fromRGB(105, 105, 106)
```

I wouldn't commit to a final value until the lighting and grass brightness have been corrected.

The desired result is dry, dark charcoal asphalt with a soft warm reflection where it catches the sun.

### The reflection is important

Look at the original concept again.

There's a long, warm area of sunlight on the road leading toward the horizon.

It gives the image a direction.

The actual game has a little of that, but it's substantially weaker and less colorful.

I'd test a localized adjustment to the Wheat Hills asphalt roughness and normal response.

Proposed initial roughness ranges for material experiments:

| Surface | Proposed roughness |
|---|---:|
| Main dry asphalt | 0.68–0.83 |
| Worn wheel paths | 0.55–0.70 |
| Rough shoulder | 0.78–0.92 |
| Repaired patches | 0.50–0.72 |
| Painted lines | 0.48–0.65 |

These are proposed texture authoring values, contingent on how the current material pipeline responds in Studio.

Avoid turning the road into a wet mirror.

We want a soft grazing sheen that becomes brighter toward the sun.

### The repeating horizontal bands

I would investigate these in a controlled test.

The road is applying its wear texture at a 108-meter tile scale, and it switches between different asphalt material variants depending on the simulated blur.

Temporarily inspect each of the following independently:

1. The base asphalt material.
2. The road-wear overlay.
3. The normal map.
4. The different blur variants.
5. The surface under directional lighting alone.

The visible bands could come from the texture artwork, its mapping or the material processing. The screenshots alone don't establish which one is responsible.

I would want that solved before adding another layer of road detail.

---

# 17. The road markings need to age

We're still using perfectly clean road markings.

The white shoulder lines are almost ruler-straight, with very even brightness and extremely consistent edges.

The yellow center markings are also nearly flawless.

The dimensions are reasonable enough for the visual goal.

The material is the issue.

The continuous lines are constructed from regular Parts, while the dashed line is part of the motion-blur system.

That means their appearance and response to lighting can diverge.

You can see a brightness difference between the two yellow markings in several pictures.

### What I'd add

- Small chips along the edges.
- Occasional areas where the paint has been worn thin.
- Dark speckles revealing the asphalt underneath.
- Slightly inconsistent line width.
- Older, more faded sections.
- A little accumulated dirt along the shoulder marking.
- Subtle reflective variation under the sun.
- Rare repaired sections where paint has been reapplied.

I'd keep the white line around its current nominal 13 cm width.

The texture could visually vary its edge by a few millimeters to around a centimeter without affecting the actual road dimensions.

The yellow marking should retain its recognizable color while feeling embedded into the road.

One thing I'd avoid is covering the road in random damage.

This can still be a well-maintained rural highway.

Well-maintained roads have texture, history and wear.

---

# 18. The vehicles look like toys under this lighting

## The truck in screenshot 02

The truck is probably the clearest example.

Its basic silhouette is recognizable. The dimensions and general shape do enough work for the intended gameplay.

Its materials are letting it down badly.

### The windshield is nearly black

I sampled the main dark windshield area and got approximately:

```text
RGB 18, 9, 15
```

That's incredibly dark relative to the bright sky surrounding it.

The windshield appears to be a solid black-purple object attached to the front of the truck.

I'd expect broad variation across that glass.

- Some reflected sky toward the upper section.
- A dark interior behind it.
- A subtle change in reflection across the curved corners.
- A little dashboard information.
- Variations between the windshield and side windows.

We can fake much of that in the glass texture.

### The white paint is pink

The truck looks like it has been dipped into the overall sunset filter.

I want some pink and gold in its reflections, but I'd like the white paint to retain a stronger neutral identity.

The roof and upper corners should respond differently from the shaded front panels.

### The wheels aren't grounding the truck

There is a shadow underneath it.

However, the overall lighting and lack of directional shadow make it appear to float slightly.

The lower bumper also appears visually detached from the pavement because the underside becomes very dark very suddenly.

Some combination of stronger tire contact, visible undercarriage separation and a long directional shadow should help.

### The headlights look like bright slashes

The two white areas in the lower bumper are recognizable as lights.

They don't have enough visible internal structure.

I would give the lamps a slightly darker housing, a smaller concentrated bright source and a broader subtle reflected area.

The current bright shapes are almost the entire visual representation of the headlight.

### The trailer side is extremely empty

Large white truck trailers provide a perfect surface for revealing artificial materials.

I'd add:

- Vertical seams.
- Subtle panel variation.
- A different lower rail material.
- Dirt concentrated near the underside.
- Slight streaking down the body.
- Small amber side markers.
- Reflective tape.
- Darker mechanical areas around the wheels.

Keep it unbranded.

The size of the truck already makes it a significant visual object. It doesn't need colorful logos or excessive decoration.

## The SUV in screenshot 04

The SUV suffers from similar problems.

Its dark glass captures almost no environmental detail. Its paint is very uniform, and the body loses visual complexity outside the major panel shapes.

The side of the vehicle should reflect some combination of sky, golden vegetation and dark road.

Even a simple baked reflection gradient would improve the separation between its materials.

I would keep the existing vehicle models for now and finish the environment lighting first.

Otherwise, we'll end up correcting vehicle materials to compensate for an environment we're about to change anyway.

---

# 19. Traffic blur and traffic behavior

The left side of screenshot 03 still shows duplicated translucent outlines around the passing truck.

This is the same issue we identified during Round 5.

The new environment makes it more obvious because the orange sky provides a bright, relatively clean background behind the truck's dark edges.

I would preserve the existing length of the traffic blur, as previously requested.

The improvement should come from how the blur is represented.

- Reduce the amount of individually duplicated fine geometry.
- Retain one clearly defined main vehicle.
- Concentrate the softer blur representation around the outer silhouette.
- Use simpler blurred surfaces for large trailer sides.
- Reduce individually duplicated high-contrast details around the wheels, bumper and panels.

### There's also quite a bit of traffic for this environment

The Wheat Hills configuration currently specifies:

- Eight vehicles traveling your direction.
- Ten oncoming vehicles.
- Speeds between 52 and 62 mph.
- Ten possible vehicle types.

That creates a very different driving situation from Outskirts.

At 106 mph, an oncoming vehicle is approaching you at approximately 158–168 mph relative speed.

At 200 mph, that becomes approximately 252–262 mph.

Traffic clarity is extremely important on this map.

I would specifically test whether the current glare causes approaching vehicles to disappear into the sunset when viewed on a phone.

I would also look for recognizable repetition in the vehicle ordering between the two directions.

The code uses the same available vehicle kinds for each direction, and the spawning system deserves a longer ride test to establish how frequently patterns become obvious.

Artistically, I'd like occasional stretches where there's very little traffic.

A lonely highway at sunset benefits from some silence in the composition.

Then a truck appears over the distant road, passes you, and the world opens up again.

That rhythm would give the map a stronger sense of place.

---

# 20. The windscreen is still a problem

We've talked about this before.

Screenshot 03 makes it extremely obvious again.

There's a giant translucent dome centered in the sky directly above the dashboard.

You can see its upper curved edge and the change in brightness through it.

The curved boundary is particularly easy to recognize because the sky behind it has such a smooth color gradient.

I know this is supposed to represent the motorcycle's actual windscreen.

The problem is that its optical effect is much more uniform than the surrounding environment.

I'd want:

- A clearer central viewing area.
- A more noticeable physical edge near the bottom and sides.
- Very subtle reflections that change with the sun.
- A small amount of distortion near the edges.
- Occasional narrow warm highlights.
- Less overall darkening across the main area of the view.

I would test reducing the current center darkening by roughly 50–70% while preserving some of the physical rim.

I'd also compare the same screenshot with the windscreen temporarily hidden.

If the whole landscape immediately looks more convincing, that's a strong indication that the current optical treatment is interfering too much.

I wouldn't change the camera position or field of view to solve this.

---

# 21. The motorcycle itself

The motorcycle is carrying this game visually.

Look at how much more believable the fork hardware, ignition, control switches and gloves are compared with the land around them.

I wouldn't rebuild those.

There are some lighting-related issues worth addressing.

### The black materials lose detail

The gloves and some of the fairing areas become almost completely black.

The outside edges of the hands merge into the cockpit in places.

The seams, individual fingers and differences between leather, plastic and rubber should remain faintly visible.

### The tank highlight is occasionally too dominant

In screenshot 03, the bright white highlight on the tank is one of the strongest reflections in the frame.

The road is facing the sunset, the field is illuminated and several vehicles are passing through the scene, yet the motorcycle's tank receives a particularly conspicuous white highlight.

The tank should retain the soft shine you wanted.

I'd first improve the road and environmental reflections around it. Then decide whether the tank needs adjustment.

### The components share too much warmth

The metallic parts, fork adjusters and center hardware pick up a lot of orange.

The hardware would benefit from a little cooler light in the shaded portions.

The existing red strap is actually useful here because it's one of the few recognizable colors that breaks up the palette.

I'd leave the bike geometry, hand positions, controls, strap behavior, riding camera and handling alone during this map pass.

The environment has considerably larger problems.

---

# 22. The landscape has no real sense of distance

Look directly toward the horizon in screenshot 03.

There's a road.

A handful of vehicles.

A few dark shapes.

Some low land on either side.

And then a relatively uniform orange haze.

There isn't enough information showing us the difference between a field 100 meters away, a farm 500 meters away and a hill several kilometers away.

The current sky generator actually creates multiple distant ridges.

The technical foundation exists.

The issue is that those ridges become very similar in color and visibility by the time everything is composited.

### I'd divide the landscape into five visible depth layers

| Layer | Distance | Visual treatment |
|---|---|---|
| Foreground | 0–15 m | Strong contrast, individual plants, dark roots, detailed ground |
| Near field | 15–70 m | Distinct wheat groups, field boundaries and fence posts |
| Middle distance | 70–250 m | Harvest ribbons, recognizable trees and occasional farm structures |
| Far distance | 250–900 m | Softer farmland, dusty tree lines and overlapping ridges |
| Background | Beyond playable scenery | Muted mauve and peach silhouettes with limited contrast |

Each layer should contain fewer details and generally softer contrast than the one in front of it.

The foreground needs substantially more darkness so the atmospheric depth has something to work against.

I'd also introduce at least one landscape opening where the rider can see a much larger valley beyond the immediate hills.

That would make the continuously straight road feel like it passes through a much larger world.

---

# 23. The world will probably become repetitive very quickly

I haven't ridden it long enough to confirm how noticeable the repetition is in practice.

But the generation structure gives us some useful predictions.

The game repositions the motorcycle every 540 meters.

Individual land pieces are 270 meters long.

There are three authored land variants per side, arranged in a shuffled sequence.

The pieces also transition toward shared cross sections near their ends so they fit together.

Here is how quickly the player travels through that environment.

| Speed | One 270 m land section | One 540 m motorcycle wrap |
|---:|---:|---:|
| 60 mph | 10.1 seconds | 20.1 seconds |
| 106 mph | 5.7 seconds | 11.4 seconds |
| 150 mph | 4.0 seconds | 8.1 seconds |
| 200 mph | 3.0 seconds | 6.0 seconds |
| 270 mph | 2.2 seconds | 4.5 seconds |

At 270 mph, you're moving through a new piece of authored terrain approximately every two seconds.

The land sequence is shuffled, which is a good start.

But each piece spends up to 45 meters at each end transitioning toward a shared form.

That means a substantial portion of each piece is constrained by the same underlying structure.

The blurred wheat texture also repeats every 27 meters.

At 106 mph, the bike covers that distance in around 0.57 seconds.

At 270 mph, it's approximately 0.22 seconds.

### What I'd do to disguise the repetition

Start creating larger landscape arrangements that persist across several terrain pieces.

For example:

**Stretch 1 — Open farmland**

Approximately 800–1,400 meters.

Tall standing crop, low hills, scattered trees and an uninterrupted view toward the sun.

**Stretch 2 — Harvested fields**

Approximately 600–1,100 meters.

Lower wheat, visible stubble, agricultural tracks, a distant stationary combine and more exposed soil.

**Stretch 3 — Hillside**

Approximately 700–1,500 meters.

A large hill rises along the right side, the left side opens into a valley, and shadows become more pronounced.

**Stretch 4 — Farm crossing**

Approximately 400–800 meters.

A small group of trees, farm access road, gate, distant silos and occasional utility infrastructure.

**Stretch 5 — Open sunset**

Approximately 900–1,800 meters.

The land drops away, the sun becomes more exposed, and there's a longer uninterrupted view across the fields.

These are visual arrangements. The existing straight road and motorcycle repositioning system can remain.

The objective is for the player to remember passing different environments within Wheat Hills.

Right now I suspect most of a long ride would be remembered as one continuous orange field.

---

# 24. The scene needs signs of life

I'm deliberately putting this relatively far down the list.

The answer to every environment problem can't be adding more objects.

However, once the foundational lighting, grass, atmosphere and land are fixed, this map absolutely needs some evidence of human activity.

### What I'd add first

| Object | Suggested frequency | Typical placement |
|---|---|---|
| Gravel farm entrance | 500–1,200 m | Branching away from the shoulder |
| Fence gate | 500–1,500 m | Associated with a farm entrance |
| Small roadside marker | 150–350 m in selected stretches | Beside the pavement |
| Isolated mature tree | 250–600 m | Outside the immediate rideable area |
| Small equipment shed | 1–3 km | 80–250 m from road |
| Farmhouse and outbuilding group | 2–5 km | 150–500 m from road |
| Grain silos | 3–7 km | Visible across an open field |
| Parked agricultural machinery | 2–5 km | Beside a field or farm access track |
| Hay or straw bales | Selected harvested fields | Irregular groups |
| Utility poles | Occasional sustained stretches | Set well back from the road |

These are proposed game-design frequencies, subject to how much variety is visible during an actual high-speed ride.

### A combine could become the signature object of this map

Imagine coming around a low stretch of land and seeing a large combine working across a field on the right.

It's illuminated from behind.

There's a soft golden cloud of agricultural dust coming from it.

The rows behind it are noticeably shorter than the standing field ahead.

A tractor or trailer is sitting farther down the field.

You see it for a few seconds before it disappears behind you.

That would do more for the identity of the map than placing dozens of random decorative barns.

But the wheat needs to be convincing first.

A highly detailed combine driving through a glowing orange wall would make the existing problems even more obvious.

### Environmental motion

After the static landscape is working, I'd introduce:

- Broad wind gusts traveling through sections of the field.
- Occasional airborne particles catching sunlight.
- A distant dust plume from moving machinery.
- Very occasional birds far above the field.
- Slightly different movement between tall weeds and standing wheat.

Keep these effects restrained.

The most important movement should come from the player passing through a believable environment.

---

# 25. The title screen needs its own composition pass

Screenshot 01 has the potential to be gorgeous.

I genuinely like the rear three-quarter motorcycle angle.

I like the low camera.

I like the sun behind the bike.

I like the idea of seeing traffic passing while the player is deciding whether to ride.

The current menu is covering the most interesting mechanical area of the motorcycle.

The `Shop` and `Controls` buttons overlap the rear section and upper body.

The title is positioned on a bright part of the sky, making the white lettering relatively weak.

I measured the title region. The surrounding sky commonly sits around 190–197 on the display brightness scale, while much of the visible lettering reaches approximately 228–229.

That is a fairly small separation for the main identity of the game.

### My preferred composition

I'd keep the motorcycle in the lower-left portion of the screen.

Move the main menu farther into the upper-right or center-right area, leaving the motorcycle silhouette unobstructed.

Something like:

```text
┌──────────────────────────────────────────────────────────┐
│                                                          │
│             ☀                           CRUISE           │
│                                                          │
│                                  ┌───────────────────┐   │
│                                  │       RIDE        │   │
│                                  ├───────────────────┤   │
│                                  │   WHEAT HILLS     │   │
│         MOTORCYCLE               ├───────────────────┤   │
│                                  │ SHOP     SETTINGS │   │
│                                  │ CONTROLS  CREDITS │   │
│                                                          │
│    Player name                                           │
└──────────────────────────────────────────────────────────┘
```

That's a rough placement idea, not a proposed final graphic design.

I'd also:

- Give Ride a stronger visual hierarchy.
- Make the map selection clearly distinguishable from the other buttons.
- Increase text contrast.
- Reduce the amount of transparent black covering the environment.
- Add a subtle dark gradient behind the menu where needed.
- Make sure the sun flare uses the actual title camera.
- Give the motorcycle a convincing parked stance.
- Remove every visible floating grass edge before taking another title screenshot.

I would test the composition in a narrow phone crop as well.

The title screen is the one place where we have complete control over what the player sees.

There should be zero visible compromises in that particular composition.

---

# 26. What I would absolutely keep

Despite the length of this criticism, I would keep a surprising amount of the existing work.

### The two-lane road

It creates an entirely different experience from Outskirts.

Oncoming vehicles feel much more immediate. The open road gives the rider more freedom and makes the landscape more important.

### The wide, empty paved shoulders

The 2.6-meter shoulder is a good gameplay feature.

It gives you somewhere to ride alongside traffic and makes the vegetation feel close at speed.

Keep it usable.

### The low sunset

It's the right time of day for this environment.

The lighting response throughout the world needs work. The overall time-of-day concept is strong.

### The direction of the sun

Slightly left of the road is a good composition.

It gives the horizon visual interest while leaving the center of the road relatively readable.

### The idea of tall vegetation moving in the wind

Absolutely keep this.

I'd make the roots more convincing, improve the variety, and make the wind read in larger groups.

### The underlying land-generation system

The fact that the land is generated offline, imported as reusable meshes and arranged around the rider is a good foundation.

We can make substantial artistic improvements without rewriting the entire world system.

### The separate map system

Keeping Wheat Hills as its own environment allows us to make strong visual decisions without compromising Outskirts.

### The performance target

The existing project notes report approximately 16.7 ms average frame time on your laptop, with the worst 1% between approximately 17.4 and 18.5 ms during the earlier tests.

That's a worthwhile baseline to protect.

I haven't independently reproduced those measurements.

I'd try to recover performance from the excessive middle-distance grass geometry before spending it on more detailed nearby vegetation and shadows.

---

# 27. What I would leave alone for now

There are several things I wouldn't spend development time changing during this pass.

- Motorcycle handling.
- Lean behavior.
- Current riding field of view.
- Handlebar position.
- Glove geometry.
- The key strap.
- The motorcycle's main materials.
- Traffic blur duration.
- Road width.
- Shoulder width.
- Current collision behavior.
- The black crash transition.
- The geometry of Outskirts.
- The 540-meter motorcycle repositioning system.

I also wouldn't introduce actual road bends or elevation changes yet.

Yes, the perfectly straight and level road contributes to the artificial appearance.

But the landscape surrounding the road is capable of doing substantially more work before we need that change.

Changing the road would affect the motorcycle simulation, traffic placement, camera, road rendering and collision system.

We have plenty of significant improvements available without taking that on.

---

# 28. How good could Wheat Hills actually look?

These are my subjective scores against the goal of convincing helmet-camera footage.

| Category | Current game | Original concept | Achievable next target |
|---|---:|---:|---:|
| Composition | 6/10 | 8.5/10 | 9/10 |
| Sky | 4/10 | 8/10 | 9/10 |
| Sun and glare | 5/10 | 8/10 | 8.5/10 |
| Lighting | 3.5/10 | 8/10 | 8/10 |
| Stationary grass | 3.5/10 | 8.5/10 | 8/10 |
| Moving grass | 1.5/10 | 7.5/10 | 7.5/10 |
| Hills | 3.5/10 | 7.5/10 | 8.5/10 |
| Agricultural detail | 2/10 | 5/10 | 8/10 |
| Road surface | 4.5/10 | 7/10 | 8/10 |
| Traffic integration | 4/10 | 6/10 | 8/10 |
| Motorcycle | 8/10 | 8/10 | 9/10 |
| Atmospheric depth | 3.5/10 | 8/10 | 8.5/10 |
| Overall realism | **3.5–4/10** | **7.5–8/10** | **8–8.5/10** |

The achievable target is my artistic judgment, not a measured performance guarantee.

I think Wheat Hills could eventually surpass Outskirts visually.

The environment has more opportunities for dramatic lighting, strong silhouettes, recognizable motion and interesting landscape compositions.

It could also become the map that people associate with Cruise when they see a clip online.

But there's a substantial amount of work between the current version and that point.

---

# 29. The development order I'd recommend

I would divide the work into separate passes and get pictures after each one.

| Pass | Work | Expected visual impact |
|---|---|---|
| 1 | Fix floating grass, exposed geometry and roadside transitions | Enormous |
| 2 | Rebuild the high-speed wheat representation | Enormous |
| 3 | Darken and diversify the vegetation | Enormous |
| 4 | Correct the lighting balance and introduce directional shadows | Enormous |
| 5 | Replace or substantially rework the sky | Very high |
| 6 | Improve hills, field boundaries and harvest patterns | Very high |
| 7 | Establish tree silhouettes and atmospheric depth | Very high |
| 8 | Improve asphalt, reflected sunlight and road markings | High |
| 9 | Improve traffic shadows, glass and material response | High |
| 10 | Fix the windscreen and title-screen glare | High |
| 11 | Add agricultural landmarks and environmental life | Medium to high |
| 12 | Refine the menu composition | Medium |
| 13 | Long-ride repetition and performance testing | Essential for release |

Some of these can be developed together, particularly the lighting and vegetation work.

I would avoid trying to rebuild every part of the scenery in a single pass.

We need to know which corrections are actually improving the pictures.

---

# 30. The screenshots I'd require for the next review

We need consistent comparison pictures.

Every time a major part of the environment changes, capture the following.

| Picture | Setup | What it tests |
|---|---|---|
| 01 | Title screen | Composition, grass edges, motorcycle stance, glare |
| 02 | Stationary in the right lane | Overall lighting and composition |
| 03 | Stationary on the right shoulder | Grass roots and terrain contact |
| 04 | Stationary on the left shoulder | Opposite roadside and distant hill |
| 05 | Looking sideways at the grass | Individual cards and ground transitions |
| 06 | 30 mph | Early blur transition |
| 07 | 55 mph | Current grass replacement threshold |
| 08 | 60 mph | Replacement transition continuity |
| 09 | 106 mph | Direct comparison with the current screenshot |
| 10 | 150 mph | Typical fast riding |
| 11 | 220 mph | High-speed vegetation and road clarity |
| 12 | Maximum sustainable test speed | Upper-limit motion and performance |
| 13 | Oncoming truck covering the sun | Glare occlusion and directional shadows |
| 14 | Following a dark vehicle | Rear visibility and contrast |
| 15 | Free camera looking across the fields | Terrain boundaries and agricultural texture |
| 16 | Vertical phone crop | Social media composition and readability |

I'd particularly like a short recording of the bike gradually accelerating from zero through 70 mph.

There are potential transition problems around that range that still pictures cannot fully establish.

I'd also want a sustained ride over several kilometers, with frame timing recorded, to evaluate repetition, world repositioning, asset loading and texture changes.

The old performance figures are encouraging, but a long ride and phone test remain unverified.

---

# 31. Where Claude should start

Claude, I've gone through the actual map-generation files and checked the live Studio scripts.

I would begin with these three assignments.

## Assignment 1 | Fix the physical roadside

Relevant files:

- [WheatHills.luau](<WheatHills.luau>)
- [land.py](<land.py>)
- [cards.py](<cards.py>)
- [Exported land model](<game/land.glb>)

The first moving grass row has insufficient clearance for its actual geometry. The clump placement also ignores the ditch height.

1. Temporarily isolate the terrain, shoulder filler, moving clumps, standing grass and replacement strips to identify precisely which surfaces create the exposed brown and reflective wedges.
2. Make dedicated narrow roadside clumps.
3. Place their roots using the actual generated terrain height.
4. Keep the roots embedded in the ground during wind movement.
5. Create a variable gravel and short-vegetation transition.
6. Preserve the full rideable asphalt width.
7. Verify both sides of the road from the title camera and rider camera.

**Acceptance condition:** no exposed rectangular grass edges, no visible floating roots, no featureless brown platform, no vegetation visibly growing out of the usable pavement.

## Assignment 2 | Rebuild the high-speed wheat

Relevant files:

- [WheatHills.luau](<WheatHills.luau>)
- [smear.py](<smear.py>)
- [cards.py](<cards.py>)
- [MotionBlur.luau](<../Speed/MotionBlur.luau>)

At the default shutter, all 384 moving grass clumps are hidden around 56.4 mph. Five strips per side take over.

1. Use the actual rendered wheat-row approach already present in `cards.py`.
2. Generate multiple blur levels from real plant artwork.
3. Retain the dark lower portion and irregular upper silhouette.
4. Give the replacement surfaces a lighting response that matches the surrounding field.
5. Transition between representations progressively.
6. Avoid hiding every moving clump simultaneously.
7. Check the top boundary against the distant grass.
8. Ensure the opacity implementation reaches its exact intended endpoints even when updates are skipped because the change is small.
9. Compare identical camera positions at 0, 30, 55, 60, 106, 150 and 220 mph.

**Acceptance condition:** at 106 mph the player still recognizes an actual wheat field, with individual broad patches of vegetation and shadows passing through the frame. There should be no orange barrier, no perfectly horizontal boundary and no obvious change of material while accelerating.

## Assignment 3 | Recover the original lighting and depth

Relevant files:

- [BikeConfig.luau](<../Speed/BikeConfig.luau>)
- [LightLooks.luau](<../Lighting/LightLooks.luau>)
- [sky_faces.py](<sky_faces.py>)
- [land.py](<land.py>)
- [Traffic.luau](<../Traffic/Traffic.luau>)
- [Original riding concept](<3 Second look, riding.jpg>)
- [Original stationary concept](<4 Second look, stopped.jpg>)

1. Darken the vegetation independently of the entire image.
2. Reintroduce dark roots and strong variation within the crop.
3. Reduce the accumulated orange tint in ambient light and color correction.
4. Preserve the golden sunlight.
5. Introduce directional shadows from grass and nearby traffic.
6. Recover the golden grazing reflection on the asphalt.
7. Reduce standing grass density beyond approximately 20–35 meters and bring the agricultural field texture closer.
8. Guarantee a recognizable tree silhouette left of the opening road.
9. Test a more photographic cloud arrangement while retaining the large orange sunset clouds Cade requested.
10. Correct the glare calculation so it uses the final camera.

**Acceptance condition:** the field should be darker at its base than the sunlit road, the hills should read as agricultural land, the vehicles should visibly belong to the lighting, and the image should contain a recognizable foreground, middle distance and background.

Keep these experiments isolated to Wheat Hills wherever possible. Preserve the current Outskirts appearance and existing riding behavior.

---

# My final opinion

Cade, I think the biggest mistake would be looking at these pictures and deciding that we need more buildings, more trees, more particles and a better sky, then immediately starting to add all of those things.

We do eventually need those things.

But the underlying relationship between the land, vegetation, lighting and road is currently broken.

You could put the most beautiful farmhouse ever made in Roblox on that hill, and screenshot 03 would still look like a motorcycle driving alongside an orange conveyor belt.

The original concept proved something important.

We can have an incredibly simple scene containing a motorcycle, a road, a couple of trees, some hills, a field and a sunset, and it can already look beautiful.

The concept didn't need a town. It didn't need hundreds of props. It didn't need dramatic architecture.

What made it beautiful was the way the light traveled through the environment.

The wheat was dark underneath and bright at the tips. The road caught the sun. The distant tree gave the landscape scale. The hills faded into one another. The sky had irregularity. The motorcycle looked like it was traveling through the same physical world as everything around it.

That's what we've lost in the current implementation.

**My biggest recommendation is to spend the next pass making one ordinary stretch of Wheat Hills absolutely convincing, from a complete stop through 200 mph.**

No farms yet. No combine yet. No new map yet.

Get the grass planted in the ground. Get the grass looking like grass at speed. Get the shadows traveling across the road. Get the sunset reflected in the environment. Get that one beautiful tree silhouetted against the horizon.

Once that works, the rest of the map will have something genuinely strong to build on.

**Wheat Hills has the potential to be the best-looking map in Cruise. Right now, it's also the map where the rendering shortcuts are the easiest to see.**
