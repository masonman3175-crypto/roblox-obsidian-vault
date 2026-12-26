# Astra Answer Wheat 2a

Pasted in by Cade on 2026-12-25. She wrote it before he added his references. The answer with the references is [[Astra Answer Wheat 2]]. Prompt: [[Astra Prompt Wheat 2]].

---

# Astra | Wheat Hills, Round 2
## Version 128 · Road, wheat, sky and landscape

Cade, I understand why you still don't like it.

Version 128 is a genuine improvement over version 123. The colors are more controlled, the vegetation has darker roots, the sun is smaller, the road catches some sunlight, and there is finally a recognizable landscape composition in front of the rider.

But I think we've reached the limit of what repeatedly adjusting the existing construction method is going to accomplish.

**The environment needs more physical depth.**

The wheat is a collection of flat pictures. The road is a perfectly flat rectangular surface. The roadside is a collection of long, perfectly straight strips. The farmland is a smooth mesh with a color picture stretched across it. The clouds have photographic shapes, but their lighting has been artificially reconstructed.

Each of those techniques can work individually. When practically everything in the environment relies on them simultaneously, the world starts looking like a collection of surfaces arranged around the motorcycle.

That's exactly what I see in these pictures.

And yes, I think we should build actual three-dimensional wheat.

I've worked through how much geometry that would require, how I'd distribute it, how I'd handle the wind and motion blur, and how I'd test it without rebuilding the entire map.

---

## What I inspected

I opened **all 16 pictures** in [Astra Wheat Round 2/Pictures](<Pictures>).

The References folder contains only a `.gitignore` file. There are no additional reference pictures in it, so pictures 15 and 16 are my visual targets.

I read all ten requested files, along with the asphalt and motion-blur texture generators, the current configuration, and the latest Wheat Hills project notes. I also inspected the actual material settings in Studio and measured the exported road textures and screenshots.

I haven't played this version or watched a recording of it. I haven't changed any game objects, scripts or files.

Throughout this answer:

- **Observed** means something I can see in the pictures.
- **Measured** means something calculated from the images, textures, geometry or code.
- **Proposed** means a value or construction method I want Claude to test.
- **Unverified** means something that requires an actual Studio experiment or recording.

---

# 1. The four problems, in order

| Priority | Problem | Severity | Main cause |
|---|---|---:|---|
| 1 | Wheat | **10/10** | Flat groups, insufficient physical depth, and a replacement system that destroys the plant's appearance at speed |
| 2 | Road and terrain connection | **9.5/10** | Long uniform strips, an exact asphalt boundary and a ditch that has virtually the same cross section everywhere |
| 3 | Road material | **9/10** | Excessive smoothing, repeating shading, premature blur and insufficient large-scale wear |
| 4 | Sky and clouds | **9/10** | Reconstructing sunset illumination from a daytime photograph, followed by excessive color processing |
| 5 | Hills and distant farmland | **8.5/10** | Weak terrain variation near the road, inadequate middle-distance detail and agricultural patterns that lose their meaning from the seat |

I'm separating the road connection and distant farmland because they need different solutions.

If we get the first three right, the lower two-thirds of the picture could improve dramatically.

If we get the sky and farmland right as well, I think we finally have a shot at making Wheat Hills look genuinely special.

---

# 2. Comparing the actual game with the target

## Stationary

| Version 128 · Picture 01 | Blender target · Picture 16 |
|---|---|
| ![Current stationary environment](<Pictures/01 standing still.jpg>) | ![Target stationary environment](<Pictures/16 target stopped.jpg>) |

The camera angles differ, but there's still a tremendous amount to learn from this comparison.

**Picture 16 tells us what the wheat should feel like.** Individual illuminated seed heads emerge from intertwined dark stalks. The plants overlap in depth. The field casts broken shadows across the road. The landscape continues behind the wheat through several distinct layers of hills.

**Picture 01 tells us where the current construction is visible.** The plants emerge in separate bunches from a flat brown surface, the bottom of the wheat follows a continuous dark line, and the entire field runs alongside a manufactured asphalt boundary.

## Riding

| Version 128 · Picture 05 | Blender target · Picture 15 |
|---|---|
| ![Current environment at 144 mph](<Pictures/05 144 mph.jpg>) | ![Target environment at 146 mph](<Pictures/15 target riding.jpg>) |

These are particularly useful because the displayed speeds are almost identical.

Both pictures also have the same basic environment composition.

Yet one looks like a warm afternoon ride through agricultural countryside, and the other looks like a motorcycle surrounded by layers of graphics.

## The five biggest differences

| Feature | Version 128 | Target |
|---|---|---|
| **Wheat structure** | Vegetation becomes an uninterrupted strip of color | Individual groups remain recognizable through directional blur |
| **Road illumination** | A relatively small pale reflection with dark surrounding asphalt | A broad, rich, golden reflection extending toward the rider |
| **Roadside connection** | A sharp boundary separates pavement, dirt and plants | Dirt, vegetation, shadow and pavement visually overlap |
| **Landscape continuity** | Smooth brown hill behind a separate layer of sharp wheat and another layer of blurred wheat | One continuous agricultural surface climbing the hillside |
| **Cloud illumination** | Pale interiors surrounded by unusually dark red edges | Irregular formations containing internal shadow, transmitted light and fine atmospheric detail |

### I measured the brightness distribution

I sampled corresponding screen regions in pictures 05 and 15.

These are approximate display brightness measurements on a 0–255 scale. The cameras are positioned differently within the road, so they're useful composition comparisons rather than controlled measurements of identical materials.

| Sample | Version 128 | Blender target |
|---|---:|---:|
| Upper portion of right wheat | 123 | 92 |
| Lower portion of right wheat | 24 | 41 |
| Sunlit pavement ahead | 155 | 231 |

The wheat in the game has an excessively bright upper portion and an excessively dark lower portion.

The road remains considerably dimmer than the target's sunlit area.

That's why the field looks like a bright stripe sitting on top of a black stripe, while the road looks comparatively lifeless.

The first review called for darker roots, and that was the right direction. We've now pushed the separation between the light and dark portions too far in some places.

I'd bring some scattered light back into the lower vegetation while making the upper surface considerably more irregular.

---

# 3. The wheat, for real

## Yes. Build actual wheat.

![Current wheat close-up](<Pictures/10 close wheat.jpg>)

This is the most important close-up in the package.

Look at the plants on the right.

You can follow several dozen stems visually toward the ground. Then suddenly they all converge into a dark, narrow, perfectly defined group.

There are gaps between the groups.

The groups have very similar angles.

Several of them have the same internal distribution of light.

You can tell that they're individual flat arrangements, especially near the roots.

Now look at the source artwork.

![Raw vegetation artwork](<Pictures/13 raw wheat pictures.jpg>)

The artwork itself is actually pretty good.

Some of the individual wheat plants on the right already contain recognizable stalks, seed heads and bristles.

Claude has built much of the underlying plant structure in Blender, rendered it from one direction, and then imported the resulting pictures into Roblox.

**We're throwing away exactly the part of the asset Cade wants to see.**

The Blender geometry exists during generation. We should make a simplified version of it that survives into the game.

---

## 3.1. Why the current wheat looks flat

I found six contributing problems in the current system.

### A. Each picture contains too many plants

The broad field pictures represent approximately 3.2 meters of vegetation.

When a single rectangle contains that many plants, all the stems occupy the same physical depth wherever that rectangle appears.

As you ride past, the nearer stalks never reveal the farther stalks contained in the image.

They move as one surface.

### B. The clumps have too much shared movement

The current wind system rotates whole MeshParts.

A clump may contain multiple smaller pictures, but those pictures all inherit the same overall movement.

The roots, leaves and seed heads follow the rotation of the same rigid object.

That makes the plants appear to lean like bundles.

### C. The plant artwork already contains its own lighting

The original plants are rendered with actual lights in Blender.

The game then lights the pictures again through the mesh's surface normals.

The result can look good from one direction and inconsistent from another.

### D. The wind direction is embedded into the pictures

Many of the plants already lean in a similar direction before the game applies any movement.

That makes it difficult to achieve a convincing mixture of upright, bending and partially flattened plants.

### E. The plants have insufficient detail at the point where they enter the ground

Picture 09 is the clearest evidence.

The bottom of several plants resembles a series of little dark rectangles or narrow sheets.

There are still places where I can mentally reconstruct the actual shape of the underlying geometry.

### F. The replacement system changes the appearance of the field

The close-range vegetation and the blurred rows represent different arrangements of plants.

Even though they're generated from related source artwork, they don't occupy the same exact locations or preserve the same groups.

The plant that you see when stationary isn't necessarily the plant that appears in the blurred representation when you accelerate.

That becomes extremely difficult to hide.

---

# 3.2. How much modeled wheat can we afford?

Claude's calculation is correct.

At 40 stalks per square meter across an area 5 meters deep, 90 meters long, on both sides of the road:

- 900 square meters of vegetation.
- 36,000 individual stalks.
- 12 triangles per stalk.
- **432,000 triangles.**

Would 432,000 additional triangles destroy performance?

I can't honestly tell you that from a capped 60 FPS measurement.

The laptop could have meaningful unused GPU capacity, or it could already be close to its limit.

Triangle count also doesn't tell the whole story. Thousands of overlapping transparent pictures can be expensive because the device repeatedly processes pixels that occupy the same area of the screen.

Opaque modeled plants may be competitive with a much smaller number of transparent triangles in particular views.

However, I wouldn't start by spending 432,000 triangles on vegetation that most of the time is hidden behind other vegetation.

I'd spend the geometry where the rider can actually see it.

## My proposed vegetation budget

Everything below uses a 90-meter-long active section, covering both sides of the road.

Distances are measured outward from the asphalt edge.

| Distance | Construction | Modeled density | Triangles per plant | Total triangles |
|---|---|---:|---:|---:|
| 0–0.6 m | Gravel, scattered debris and occasional weeds | Separate roadside budget | Variable | Separate |
| 0.6–1.5 m | Individual modeled roadside grasses | 12/m² | 6 | 11,664 |
| 1.5–2.5 m | Detailed modeled wheat | 32/m² | 16 average | 92,160 |
| 2.5–5 m | Simplified modeled wheat above a filled field surface | 5/m² | 8 | 18,000 |
| 5–15 m | Scattered modeled heads and stems emerging from the field | 1/m² | 6 | 10,800 |
| 15–40 m | Occasional silhouette-breaking plants | 0.04/m² | 4 | 720 |
| 1.85–40 m | Irregular continuous modeled crop surface | 18 crosswise intervals, 0.5 m longitudinal spacing | Variable | 12,960 |
| **Total** | | | | **146,304** |

That's approximately one-third of the original brute-force proposal.

It also gives the closest wheat substantially more geometry per stalk than the initial 12-triangle estimate.

This is a proposed active-window budget. The farther land still needs a cheaper continuation beyond those 90 meters.

For comparison, the current system already supplies approximately 120,000 triangles of static wheat cards across its active terrain pieces, plus around 7,500 triangles in the moving clumps.

The proposed system redistributes a comparable order of geometry toward the area where the player can actually appreciate it.

It will have a different rendering cost, which needs to be profiled.

### Why this should look denser with fewer stalks

Imagine looking into a wheat field from the side.

You see the first arrangement of stalks clearly.

Between those stalks, you see another arrangement.

Behind those, the individual plants gradually become a continuous dark and golden surface.

Most of the remaining plants contribute color and collective shape. You rarely see their individual roots.

We can exploit that.

Build a dense, physically modeled exterior, a much sparser interior, and an irregular opaque crop surface filling the remaining volume.

The important part is making sure the filled surface starts sufficiently far behind the detailed plants that you can't identify its front edge.

---

# 3.3. What one wheat stalk should look like

I checked a botanical description of bread wheat to keep the proportions grounded. It supports plants reaching around 1.5 meters, narrow leaves and considerably different head and bristle structures from ornamental grass. [Royal Botanic Gardens wheat description](https://vicflora.rbg.vic.gov.au/flora/taxon/3ac0e795-4de7-4aaf-82bd-bcd2c5ebf301)

For Cruise, I'd exaggerate certain thin components slightly so they survive the resolution of the riding camera.

These are proposed game-model dimensions.

| Component | Dimensions |
|---|---|
| Main plant height | 0.88–1.18 m |
| Taller plants | 1.20–1.38 m |
| Shorter, damaged plants | 0.55–0.85 m |
| Stem diameter near base | 0.004–0.007 m |
| Stem diameter near head | 0.003–0.005 m |
| Head length | 0.085–0.14 m |
| Head width, including visible grain | 0.018–0.030 m |
| Bristle length | 0.035–0.090 m |
| Leaf length | 0.14–0.32 m |
| Leaf width | 0.007–0.016 m |
| Typical stem lean | 3–12° |
| Wind-affected stem lean | 12–25° |
| Head droop relative to upper stem | 8–30° |
| Occasional mature head droop | 30–45° |

The most recognizable feature should be the head.

A lot of the current vegetation looks like long glowing feathers. Wheat has a relatively compact, heavier seed-bearing section at the end of a narrow stalk.

I want to see that difference immediately when we're stopped beside it.

### Proposed geometry for a detailed stalk

| Component | Triangles |
|---|---:|
| Narrow triangular stem | 6 |
| Tapered, faceted grain head | 6 |
| One tapered leaf | 2 |
| Two bristle silhouette triangles | 2 |
| **Total** | **16** |

Vary the budget between individual plants.

Some plants can use 12 triangles. A smaller number of particularly visible ones can use 20–24.

The 16-triangle figure is an average.

For the more detailed plants, I'd allow an additional bend in the upper stem, one swept leaf and a slightly irregular seed-head silhouette.

I'd bake grain separation and subtle surface relief into a small material atlas instead of modeling every individual grain.

### Proposed color palette

These are starting colors for the plant artwork before final lighting and grading.

| Plant region | Example RGB |
|---|---|
| Dark stalk base | 70, 48, 29 |
| Dry lower leaves | 112, 77, 37 |
| Middle stalk | 156, 115, 55 |
| Upper stalk | 191, 148, 78 |
| Ordinary grain head | 209, 164, 88 |
| Pale grain head | 222, 186, 114 |
| Dark ripe head | 177, 125, 58 |
| Occasional muted olive | 130, 120, 67 |

The lighting should create the strongest highlights.

I'd avoid painting pure yellow or white directly onto large areas of the plants.

I'd also distribute color in patches. A group of fifty nearby plants could share a slightly darker maturity level, while the next group has paler heads.

That will look much more natural than randomizing every individual stalk independently.

---

# 3.4. The crop surface underneath the modeled wheat

This is the most important part of the proposed optimization.

A perfectly flat golden plane underneath scattered stalks would create another obvious artificial surface.

Instead, make the top of the field itself a low-poly mesh.

It should resemble the collective upper surface of thousands of wheat heads.

### Proposed shape

- Begins approximately 1.85 meters beyond the asphalt.
- Starts low enough to be concealed behind the dense modeled wheat.
- Gradually rises toward the normal crop height.
- Uneven top height of approximately 0.70–1.05 meters above the terrain.
- Small height variation of 0.04–0.12 meters.
- Larger dips of 0.15–0.30 meters.
- Broad flattened patches approximately 3–12 meters across.
- Occasional narrow depressions corresponding to tractor tracks.

The surface should follow the agricultural boundaries and stop where a field becomes harvested stubble.

Use a color texture generated from actual wheat viewed from slightly above, with a corresponding normal and roughness map.

Make several broad overlapping areas of wheat lean in different directions in the coverage texture.

Then place actual modeled heads above it.

The result should have a continuous underlying mass with thousands of individual silhouettes appearing and disappearing as you ride past.

### Why this matters from the seat

When you're sitting roughly 1.2 meters above the road and the field is almost the same height, you're looking across the top of the vegetation at a very shallow angle.

The silhouette and upper surface become incredibly important.

The actual bottoms of the plants matter primarily within the first few meters.

Spend the geometry accordingly.

---

# 3.5. Where pictures can remain

I understand Cade's objection to groups of PNGs.

For the immediate roadside, I'd remove the large wheat cutouts completely in the new test.

The player should be able to stop, look sideways and see actual individual plants occupying different positions.

However, pictures can still serve useful purposes farther away.

| Distance | What I would permit |
|---|---|
| 0–5 m | Modeled vegetation and ordinary material textures |
| 5–15 m | Modeled crop surface, simplified individual stems and heads |
| 15–40 m | Crop surface, occasional silhouette meshes, baked plant detail |
| Beyond 40 m | Painted agricultural material with normal and roughness variation |
| Distant silhouettes | Small, carefully placed cutouts when their flatness cannot be resolved |

The distinction is whether the player can identify the picture as an object.

A texture describing the surface of a field is useful.

A rectangular image containing an entire group of plants, visibly rotating in front of the player, is exactly what we need to eliminate.

---

# 3.6. How to make real wheat move

We absolutely should avoid individual Parts for every stalk.

Build the vegetation in grouped meshes.

I'd begin with sections approximately 5 meters long along the road.

A detailed 5 × 1 meter section at 32 stalks per square meter and 16 triangles per stalk contains:

- 160 wheat plants.
- 2,560 triangles.

That's comfortably under the project's 20,000-triangle mesh limit.

We have room to combine several vegetation zones in a single asset if desired.

## My preferred wind system

Use a small skinned mesh with a few bones per section.

Roblox supports imported skinned meshes whose vertices are influenced by bones, allowing part of a mesh to bend while other regions remain effectively stationary. [Roblox rigging and skinning documentation](https://create.roblox.com/docs/art/modeling/rigging)

For each 5-meter section, I'd test:

- One stationary root.
- Three bending controls distributed along its length.
- A second set of upper-tip controls only if the first experiment needs them.

The vertex weights should vary with plant height.

| Plant height | Proposed wind influence |
|---|---:|
| Bottom 10% | 0% |
| At 25% | 5% |
| At 50% | 20% |
| At 75% | 55% |
| At the head | 100% |

Different stalks should receive slightly different blends of the neighboring bones.

That allows the plants to bend together in broad gusts while retaining some individual variation.

### Wind behavior

- Ordinary head movement of 0.03–0.08 m.
- Stronger gust movement of 0.10–0.18 m.
- Broad gusts extending across 6–18 m.
- Gust travel around 2–5 m/s.
- Small independent variations in the plant shapes baked into the mesh.
- Reduced animation frequency for farther vegetation.
- Disable or greatly simplify wind updates in sections undergoing heavy speed blur.

These values are starting points for the artistic test.

I'd measure the cost of skinning before applying this system across the entire map.

If skinning proves too expensive, the fallback would be small groups of rigid meshes pivoting around buried root points with additional variation in their pre-modeled plant shapes.

Even that could outperform the current visual result simply because each group would contain actual dimensional stalks.

---

# 3.7. The current motion blur still has a serious problem

![Current wheat and terrain at speed](<Pictures/12 close hill and map.jpg>)

Claude improved the old motion-blur textures.

They are much better than the original bright horizontal streaks.

The remaining problem is the entire field still appears to become a different object.

You can see three almost perfectly separated layers in this picture.

1. A dark, blurred lower strip.
2. A smooth gold band.
3. A sharper arrangement of wheat growing in front of the hill.

Then a fourth layer of bare brown hill begins.

There is very little visual connection between those layers.

### I checked the new transition

The current code in [WheatHills.luau](<../Sunset Wheat Hills/WheatHills.luau>) calculates:

```lua
local streak = math.clamp((smear - 0.1) / 0.2, 0, 1)
```

The blurred pictures then reach full opacity when `streak` reaches 0.625.

Individual moving clumps disappear when `streak` reaches their randomly assigned threshold between 0.45 and 1.

At the default 1/60-second shutter, riding straight:

| Speed | Blur row strength | Expected moving clumps hidden |
|---:|---:|---:|
| 9 mph | 0% | 0% |
| 15 mph | 9% | 0% |
| 20 mph | 39% | 0% |
| 25 mph | 69% | 0% |
| 30 mph | 99% | 31% |
| 35 mph | 100% | 64% |
| 39 mph | 100% | 91% |
| 40.3 mph | 100% | 100% |
| 69 mph | 100% | 100% |
| 144 mph | 100% | 100% |
| 232 mph | 100% | 100% |

Those percentages are calculated from the code's distribution, assuming the default shutter and a straight heading.

**Picture 03 at 39 mph is already almost entirely using replacement vegetation.**

The prompt describes it as halfway through the blur transition. The actual implementation is much farther along.

That explains why we lose so much vegetation structure so early.

I also measured the horizontal variation in a selected portion of the right field.

Mean neighboring-pixel brightness variation drops from approximately 7.85 in picture 02 to 0.43 in picture 03.

The camera composition changes slightly between the pictures, but that's still an enormous loss of texture.

---

# 3.8. What motion blur should actually look like

I haven't been supplied with new real riding footage, so these are camera-projection calculations and visual expectations. They aren't measurements from a real motorcycle video.

The current motion-blur model assumes a shutter duration of 1/60 second.

| Speed | Distance traveled during shutter |
|---:|---:|
| 40 mph | 0.298 m |
| 70 mph | 0.522 m |
| 140 mph | 1.043 m |
| 230 mph | 1.714 m |

That is only half the calculation.

What matters visually is how far an object moves **across the image**.

A plant directly beside the rider can streak enormously.

A plant farther ahead, even at the same distance from the road, can remain comparatively sharp.

Using an illustrative 1080-pixel-high camera with a 96° vertical field of view and a plant 4 meters horizontally away from the eye:

| Speed | Plant 6 m ahead | Plant 20 m ahead | Plant 60 m ahead |
|---:|---:|---:|---:|
| 40 mph | 16 px | 1.4 px | 0.2 px |
| 70 mph | 28 px | 2.5 px | 0.3 px |
| 140 mph | 57 px | 5.1 px | 0.6 px |
| 230 mph | 95 px | 8.3 px | 0.9 px |

These are simplified horizontal-motion estimates with a fixed FOV, straight movement and a level projection. The actual camera widens with speed, and head movement will alter the result.

But the principle is extremely important.

**The plant directly beside the rider and the plant sixty meters ahead should never receive the same visual treatment.**

### What I'd expect to see

**At 40 mph**

The closest stems should soften. Individual seed heads should remain recognizable slightly farther ahead. The field should still have a clearly irregular silhouette.

**At 70 mph**

The lower peripheral vegetation should form short streaks, while groups of heads and gaps remain visible. There should still be a recognizable crop surface leading toward the horizon.

**At 140 mph**

Individual plants close to the rider can disappear into directional blur. Large patches of wheat, changes in color, flattened groups and the upper silhouette should survive.

**At 230 mph**

The nearest fraction of the field can become significantly blurred. The terrain shape and larger crop variations should still move through the frame. The distant grass should retain detail.

Real footage also varies enormously with exposure time. A short automatic shutter on a bright afternoon can retain much more detail than the game's aggressive 1/60-second profile.

## My recommendation for the new system

Keep the modeled crop surface visible at every speed.

Keep modeled stalks in areas where their projected movement is small.

Replace or simplify only the plants producing substantial screen-space streaking.

I'd divide the near vegetation into those 5-meter-long mesh sections and estimate projected movement for each section.

| Predicted motion across the image | Proposed treatment |
|---|---|
| Below 2 px | Full modeled detail |
| 2–6 px | Slightly simplified modeled detail |
| 6–15 px | Reduced stalk population with a softened crop material |
| 15–35 px | Simplified dimensional silhouette with baked local blur |
| Above 35 px | Heavily softened crop surface, sparse surviving silhouettes |

For the first test, we don't need to build every transition.

Start with real modeled stalks and a continuous crop surface. Then test removing some high-frequency stalk detail in the nearest, fastest-moving sections.

Compare that against the current six blurred rows.

**I would retire the current six full-length upright blurred rows if the new system performs adequately.**

If a blurred overlay is still needed, it should be a short local layer associated with an individual section, derived from that exact section's vegetation.

---

# 3.9. Wheat beside the road or behind the fence?

I'd use both wild grass and wheat.

The actual plant distribution should communicate how the land is being used.

My preferred arrangement:

| Distance from asphalt | Vegetation |
|---|---|
| 0–0.25 m | Dust, small stones and scattered dry straw |
| 0.25–0.60 m | Bare dirt, occasional short weeds |
| 0.60–1.50 m | Dry roadside grass and irregular weeds |
| 1.50–2.50 m | Taller plants and the first dense crop edge on unfenced stretches |
| 2.50–5.00 m | Full wheat or a grassy drainage area |
| Beyond the fence | Organized agricultural crop |

Where a substantial fence is present, I'd usually have the cultivated wheat begin behind it.

There should also be unfenced stretches where the crop comes considerably closer to the road.

This variation matters because a field planted right up to the pavement for several uninterrupted kilometers looks artificially arranged.

Keep the current rideable shoulder and crash boundary intact during the experiment.

---

# 4. The road

## The dark bands are real, and I think I found the cause

![Close-up of the road](<Pictures/08 close road surface.jpg>)

This is one of those problems that becomes impossible to unsee once you notice it.

There are broad, evenly organized bands traveling across the entire road.

You can see them across both the main lane and shoulder.

They resemble individual sections of flooring.

I measured the original pictures, avoiding the enlarged crop.

### Picture 01

The strongest repeated horizontal brightness changes occur around these image rows:

```text
531, 479, 453, 437, 427, 419, 413
```

### Picture 02

The equivalent changes occur around:

```text
517, 463, 436, 420, 409, 401, 395
```

The spacing follows the perspective projection of a repeating ground feature extremely closely.

The fitted spacing is consistent with a roughly **2-meter material repeat** at the intended camera height and field of view.

I then checked the actual Studio materials.

| Material | Measured tile size | Pattern |
|---|---:|---|
| MotoAsphalt | 2.00 m | Regular |
| MotoAsphalt1 | 2.00 m | Regular |
| MotoAsphalt2 | 2.00 m | Regular |
| MotoAsphalt3 | 2.00 m | Regular |

The road geometry itself is 540 meters long.

The wear overlay repeats every 108 meters.

Neither is my primary suspect for a two-meter artifact.

### Then I inspected the normal map

The unblurred asphalt normal map has a systematic change in the average green-channel value from one end of the tile to the other.

A similar change survives into the first blurred normal map.

The average difference is small, but it is organized across the entire width of the image.

Under a low grazing sun, that can produce a visible lighting discontinuity every time the texture repeats.

The roughness map also contains a smaller directional variation across the tile.

**My leading diagnosis is a repeating low-frequency normal-map bias, possibly reinforced by roughness variation.**

I haven't proven that in Studio yet.

### The one-step test

Create a temporary Wheat Hills-only copy of the current asphalt material and replace its normal map with a perfectly flat tangent-space normal.

```text
RGB 128, 128, 255
```

Leave the color, roughness, lighting, wear overlay, camera and sun unchanged.

Take picture 01 again.

If the repeating bands disappear, we've found the main source.

If they remain, repeat the isolation with constant roughness, followed by the color texture.

Do this before spending time painting road damage.

### The actual fix if the normal map is responsible

In the road texture generator:

1. Decode the normal map into signed XYZ values.
2. Calculate the broad, slowly changing directional bias across the image.
3. Remove that low-frequency bias from the tangent-plane components while preserving the small aggregate detail.
4. Make the correction wrap seamlessly across the texture boundary.
5. Renormalize the resulting vectors.
6. Regenerate every blurred normal-map version from the corrected original.

The goal is to remove the broad slope encoded into the scan while preserving the individual stones.

---

# 4.1. Why the asphalt already looks smooth at 9 mph

I found another significant issue.

The road motion-blur system uses four levels:

```lua
local ALONG = { 0, 0.1, 0.35, 1.2 }
```

The selection function in [MotionBlur.luau](<../Speed/MotionBlur.luau>) includes hysteresis to prevent rapid switching.

At the default shutter, the approximate acceleration thresholds are:

| Speed | Selected road material |
|---:|---|
| 0–7.5 mph | Sharp asphalt |
| 7.5–28 mph | Asphalt blurred over 0.10 m |
| 28–97 mph | Asphalt blurred over 0.35 m |
| Above 97 mph | Asphalt blurred over 1.20 m |

That means picture 02, at 9 mph, should already be using the first blurred asphalt material under the default settings.

I measured the actual texture files.

| Texture | Color variation, standard deviation | Normal green-channel variation |
|---|---:|---:|
| Sharp asphalt | 13.8 | 6.29 |
| First blurred version | 2.91 | 1.01 |
| Second blurred version | 1.67 | 0.84 |
| Third blurred version | 1.02 | 0.50 |

The first blurred version has already lost approximately 79% of the original green-channel color variation and 84% of the original normal green-channel variation.

These are measurements of the source image data. They aren't direct measurements of final rendered contrast.

Nevertheless, they explain why the surface loses so much character so early.

### The first experiment I'd run

Keep the existing sharp asphalt visible through approximately 15 mph.

Then test additional, less aggressive intermediate versions.

| Approximate speed range | Proposed road texture blur |
|---|---:|
| 0–15 mph | 0 m |
| 15–35 mph | 0.035 m |
| 35–75 mph | 0.12 m |
| 75–140 mph | 0.35 m |
| 140–210 mph | 0.70 m |
| Above 210 mph | 1.20 m |

This is an artistic adjustment to the road's baked blur representation.

Keep the current traffic blur length and overall riding camera behavior unchanged.

I'd retain some fine surface-normal variation in every version, even when the color texture is heavily smeared.

Otherwise, the road loses almost all its material response at precisely the speeds where the player spends the most time.

---

# 4.2. What the road should actually look like

From approximately 1.2 meters above the surface, a rural two-lane road should contain several different scales of information.

These are my proposed art-direction values for a reasonably maintained, older farm road.

| Detail | Size | Visual strength | Frequency |
|---|---|---|---|
| Fine aggregate | 0.002–0.012 m | Subtle color and normal variation | Continuous |
| Larger exposed aggregate | 0.012–0.025 m | Occasional brighter stones | Scattered |
| Fine cracks | 0.002–0.012 m wide | 10–25% darker | Irregular groups |
| Sealed cracks | 0.02–0.065 m wide | 20–40% darker, slightly shinier | Every 25–80 m in worn sections |
| Wheel paths | 0.35–0.65 m wide | 4–10% color variation, smoother surface | Continuous but interrupted |
| Small repairs | 0.2–0.9 m | 8–20% tonal difference | Every 60–180 m |
| Large patches | 1–4 m | Distinct age and roughness | Every 200–600 m |
| Resurfacing boundary | 5–25 m transition area | Broad material change | Every 400–1,500 m |
| Edge damage | 0.03–0.18 m | Broken aggregate and exposed dirt | Frequent irregular groups |
| Dust | 0.15–0.8 m inward | Warm, muted lightening | Variable |
| Oil and dark stains | 0.08–0.7 m | 8–20% darker | Rare, clustered near stopping areas |

I would avoid covering the road in random decorative cracks.

A convincing road has a history.

The shoulder has aged differently from the lane.

The wheel paths are smoother because vehicles repeatedly travel over them.

An old repair follows a particular crack.

A resurfaced section has a different aggregate, color and response to the sun.

The damage should look like it happened for a reason.

---

# 4.3. Which road texture should we use?

I checked the actual Poly Haven asset pages.

### Option A — Clean Asphalt

[Clean Asphalt, Poly Haven](https://polyhaven.com/a/clean_asphalt)

This is the existing scan.

I wouldn't discard it immediately. It contains usable fine aggregate and the original normal map contains considerably more detail than the blurred versions.

The current processing deliberately removes large blotches and reduces prominent scratches to hide the short repeat.

That is understandable, but the result needs a second layer of surface history.

### Option B — Asphalt 02

[Asphalt 02, Poly Haven](https://polyhaven.com/a/asphalt_02)

This is the alternative I'd test first.

I verified that the asset exists, is CC0, covers a 3-meter-wide scanned area and provides color, OpenGL normals, roughness and other maps. It has coarser, more weathered surface characteristics.

I'd use it as the candidate for the main travel surface.

I'd remove unusually recognizable cracks or marks from the repeating material and reuse those marks as individually placed wear details.

I verified the asset listings, although I haven't rendered the raw full-resolution scans in this particular game environment.

### My preferred road material construction

Use several separate scales.

| Layer | Proposed resolution | Physical coverage | Purpose |
|---|---|---|---|
| Aggregate material | 2048² test, compare against 1024² | 3 × 3 m | Stones, fine normal detail and surface roughness |
| Medium surface variation | 2048² | Approximately 12.6 × 24–36 m | Wheel wear, shoulder differences, subtle unevenness |
| Large road variation | 1024 × 4096 or several smaller sections | Approximately 12.6 × 108 m | Broad age, dirt and resurfacing variation |
| Local details | 256–1024 px atlas regions | 0.2–5 m | Repairs, cracks, stains and broken edges |
| Unique placement data | 540 m seed or longer arrangement | Entire road section | Positioning the local variations |

A 540-meter-long painted picture sounds attractive until you calculate its resolution.

Even at 4096 pixels along the road, each pixel represents approximately **0.132 meters**.

That's enough for large patches and subtle color changes.

It's nowhere near sufficient for stones, narrow cracks or realistic road paint.

I'd use the 540-meter scale for placement and broad variation. The finer material should repeat independently underneath it.

Also, the existing code already has a 108-meter wear overlay. Its generator creates subtle directional noise. It doesn't deliberately place wheel wear underneath the actual vehicle paths.

That overlay is worth replacing with something road-specific.

---

# 4.4. The road needs to respond to the sun

The target image has a distinctive golden sheen across the pavement.

The current road has a much smaller, paler reflection.

The current configuration uses an artificial glow Beam with a six-meter width, 32-meter length and a center placed 17 meters toward the sun from the camera.

That helps the composition, but the glow has no knowledge of which sections of asphalt are smooth, worn, dusty or repaired.

The road remains visually uniform underneath it.

### I checked the roughness maps

The sharp dry roughness image has an average value of approximately 204.5 out of 255.

That's around 0.80.

The blurred roughness map has the same average, with substantially less variation.

The result is a very consistently rough surface.

### My proposed roughness distribution

| Road region | Roughness |
|---|---:|
| Ordinary dry travel surface | 0.63–0.76 |
| Worn wheel paths | 0.47–0.60 |
| Dry shoulder | 0.76–0.89 |
| Recently repaired asphalt | 0.56–0.72 |
| Tar-sealed cracks | 0.30–0.48 |
| Worn paint | 0.48–0.66 |
| Dusty edge | 0.82–0.94 |

Keep metalness at zero.

Roblox's PBR material system supports separate roughness and normal maps, which are the appropriate controls for this kind of localized material response. [Roblox PBR textures](https://create.roblox.com/docs/art/modeling/surface-appearance)

### Can we throw away the fake road glow?

Possibly.

I'd like to.

But I wouldn't promise that roughness alone can recreate the Blender target's reflection. The result depends on Roblox's lighting response, the environment, the sun direction and the active graphics settings.

The current environment specular scale is 0.35 because higher values made the vegetation look milky pink.

That creates a conflict between the vegetation and the road.

Once we have opaque modeled vegetation with a more controlled material, we may have more room to experiment.

I'd take three otherwise identical screenshots:

- New roughness map with the artificial sheen disabled.
- New roughness map with the sheen at 8%.
- New roughness map with the existing sheen at 20%.

My preference is the first version if it produces a convincing reflection.

The second is an acceptable compromise if the engine needs a little help.

I'd avoid increasing global specular intensity until we know what it does to the rest of Wheat Hills.

---

# 4.5. The road markings

The current road markings are 0.13 meters wide.

That's a reasonable starting width.

The problem is that they are almost completely uniform.

The solid lines have a physical thickness of 0.01 meters and sit approximately 0.008 meters above the road at their upper surface. The dashed marking is a Beam with a different rendering response.

The combination produces a very clean geometric appearance.

### Proposed treatment

| Detail | Proposed value |
|---|---|
| Main line width | 0.115–0.135 m |
| Small edge variation | 0.003–0.010 m |
| Visible paint height | Approximately 0.001–0.003 m where practical |
| White paint base | RGB 196, 193, 181 |
| Yellow paint base | RGB 209, 151, 46 |
| Ordinary paint loss | 3–8% of coverage |
| More worn stretches | 10–20% of coverage |
| Small missing paint chips | 0.005–0.04 m |
| Occasional edge loss | 0.05–0.30 m long |

I'd create one shared paint texture family for the dashed and solid lines so they respond consistently to the sunset.

Keep the current dashed-line timing and spacing for the first test.

For raised reflectors, I'd try a small group on selected centerline sections, spaced approximately 12–24 meters apart, with a physical footprint around 0.09–0.11 meters.

They should be occasional tiny highlights at shallow angles.

No continuous row of glowing road lights.

---

# 5. Where the road meets the terrain

![Current road edge](<Pictures/09 close road edge.jpg>)

This is the second-most-important close-up in the package.

The good news is that the giant exposed brown wedge from version 123 has been largely addressed.

The bad news is that the new roadside resembles a long strip of brown landscaping mulch.

The asphalt ends in a perfectly straight line.

The ground starts immediately beside it.

Then the vegetation emerges in little groups.

Everything is running exactly parallel to the road.

There is no physical evidence that the asphalt was laid, compacted, worn down, damaged, repaired or gradually invaded by the surrounding landscape.

---

## 5.1. I found a specific reason the soil becomes so dark at speed

The current soil system uses progressively darker colors as it moves outward into the vegetation.

At higher road blur levels, it also applies this adjustment:

```lua
soil.smeared = soil.sharp:Lerp(
    Color3.fromRGB(48, 46, 46),
    0.45
)
```

The nearest soil starts at RGB 126, 110, 97.

At higher speed, the adjusted color becomes approximately:

```text
91, 81, 74
```

The darker soil underneath the vegetation goes from 70, 56, 44 to approximately:

```text
60, 52, 45
```

That darkening is in addition to the actual material texture, shading and overlapping blur pictures.

I checked the Studio materials as well. `MotoGrass2` and `MotoGrass3` have no normal map assigned.

The blurred ground therefore loses surface structure at approximately the same time the color is deliberately darkened.

The first of these darker soil levels activates around 28 mph with the default shutter when accelerating straight.

That's a much more specific explanation for the nearly black band than simply blaming the sunset.

### First fix

Remove the automatic 45% interpolation toward dark gray in an isolated Wheat Hills test.

Compare the average displayed brightness of the soil at 0, 39, 69 and 144 mph.

The blurred material should preserve approximately the same broad color and brightness as the original ground.

Motion blur should redistribute the appearance of the ground.

It shouldn't make the whole roadside become a different material.

---

# 5.2. Build three actual road cross sections

I'd stop treating the roadside as six permanent strips.

Make the road edge and adjacent land part of one coordinated terrain-generation system.

Below are the three profiles I'd use initially.

Distances are measured from the road center. Heights are in centimeters relative to the current road surface, as requested.

The playable asphalt remains flat through 6.30 meters to protect the existing riding behavior.

## Version A — Road level with the field

```text
Road center          White line      Asphalt edge       Wheat
     │                    │                │               │
     ──────────────────────────────────────┐
                                           ╲___       _____╱
                                               ╲_____╱
                                                 Ditch
```

| Distance from center | Height | Surface |
|---:|---:|---|
| 0.00 m | 0 cm | Center marking |
| 1.85 m | 0 cm | Lane |
| 3.70 m | 0 cm | White line |
| 5.50 m | 0 cm | Paved shoulder |
| 6.15 m | 0 cm | Aged pavement |
| 6.30 m | 0 cm | Broken asphalt edge |
| 6.40 m | -3 cm | Loose aggregate |
| 6.70 m | -6 cm | Gravel and dust |
| 7.20 m | -12 cm | Short weeds |
| 8.10 m | -24 cm | Drainage slope |
| 9.00 m | -32 cm | Ditch bottom |
| 10.00 m | -20 cm | Taller dry grass |
| 11.50 m | -5 cm | Field boundary |
| 13.00 m | +3 cm | Cultivated wheat |
| 15.00 m | +8 cm | Field |

This is the ordinary open-road profile.

I'd use it for roughly half of the early landscape.

---

## Version B — Road on a low embankment

```text
Road center                          Asphalt edge
     │                                     │
     ──────────────────────────────────────┐
                                           ╲
                                            ╲
                                             ╲____
                                                  ╲___________
                                                       Field
```

| Distance from center | Height | Surface |
|---:|---:|---|
| 0.00–6.30 m | 0 cm | Existing asphalt |
| 6.40 m | -4 cm | Broken shoulder edge |
| 6.70 m | -9 cm | Gravel |
| 7.20 m | -22 cm | Dry grass |
| 8.10 m | -52 cm | Embankment |
| 9.00 m | -85 cm | Embankment |
| 10.00 m | -115 cm | Lower bank |
| 11.50 m | -145 cm | Drainage area |
| 13.00 m | -137 cm | Lower field |
| 15.00 m | -128 cm | Wheat field |

This is particularly important because it will allow the rider to see across the tops of the crops.

Suddenly the field boundaries, harvest lines and distant landscape become much more visible.

The road can remain completely level while the world appears to open up around it.

I'd introduce occasional stretches where the field is 1–2 meters below the road.

That would substantially change the perceived scale of the environment.

---

## Version C — Road cut into a hill

```text
                                                Wheat field
                                                  ___________
                                               __╱
                                             _╱
                                           _╱
     ─────────────────────────────────────┐  ╱
                                          ╲_╱
                                         Drainage
```

| Distance from center | Height | Surface |
|---:|---:|---|
| 0.00–6.30 m | 0 cm | Existing asphalt |
| 6.40 m | -3 cm | Broken asphalt |
| 6.70 m | -7 cm | Gravel |
| 7.20 m | -18 cm | Drainage slope |
| 8.10 m | -27 cm | Ditch bottom |
| 9.00 m | +4 cm | Beginning of bank |
| 10.00 m | +48 cm | Soil and weeds |
| 11.50 m | +106 cm | Bank |
| 13.00 m | +157 cm | Grass-covered rise |
| 15.00 m | +215 cm | Wheat field above road |

This would completely transform the right side of some riding pictures.

Imagine having tall golden wheat rising above the rider on the right while the field drops away on the left.

That would create a sense of traveling through a real landscape without changing the motorcycle's elevation.

### How the profiles should transition

Use smooth interpolation over approximately 60–150 meters.

For example:

| Distance along road | Left side | Right side |
|---|---|---|
| 0–120 m | Level | Level |
| 120–220 m | Descending toward low field | Rising into cutting |
| 220–390 m | Low embankment | Hill cutting |
| 390–520 m | Opening into valley | Returning toward level |
| 520–700 m | Level | Low embankment |

Avoid giving both sides identical transitions simultaneously.

For the permanent system, the profile selection should come from continuous road-distance data or matching boundary conditions between land pieces.

A section ending on an embankment must connect to another section beginning with the same height and slope.

The current `land.py` approach forces every piece toward a common cross section near its ends. That makes assembly convenient, but also forces the landscape toward a recognizable repeating structure.

I'd eventually support multiple compatible end profiles.

---

# 5.3. How to physically build the broken asphalt edge

Use both modeled geometry and textured detail.

### Layer A — Actual edge geometry

Create a narrow strip extending from approximately 6.10 to 6.85 meters from the road center.

Its inner portion should match the asphalt material.

Then define an irregular visible asphalt boundary near the nominal 6.30-meter edge.

Proposed variation:

- Ordinary horizontal irregularity of 0.015–0.06 m.
- Occasionally missing sections of 0.08–0.15 m.
- Small vertical changes of 0.01–0.035 m.
- Larger isolated chips dropping around 0.04–0.07 m.
- Geometry samples approximately every 0.15–0.30 m along the road.

The visual edge must be integrated with the underlying road top. Simply putting an irregular strip beside the existing full-width rectangular road will leave the original straight boundary visible through the missing sections.

I'd retain the existing invisible driving surface and replace the visible outer part of the road with the authored edge mesh in the test.

### Layer B — Material transition

Bake an irregular transition between asphalt, gravel and soil.

The transition should include:

- Individual dark asphalt fragments.
- Small stones.
- Brown dust extending onto the pavement.
- Occasional exposed pale compacted gravel.
- Discoloration around damaged sections.
- Tiny vegetation intrusions.

### Layer C — Selected modeled debris

Use actual geometry only for objects large enough to change the silhouette.

| Object | Proposed size |
|---|---:|
| Fine gravel in texture | 0.003–0.012 m |
| Visible loose stones | 0.015–0.045 m |
| Larger occasional fragments | 0.05–0.10 m |
| Crumbled asphalt pieces | 0.03–0.15 m |
| Dry straw | 0.08–0.35 m |
| Small weeds | 0.08–0.40 m |

I'd use approximately 5–15 visible modeled stones per meter of edge in gravel-heavy sections, with much sparser areas elsewhere.

Add the occasional small grouping of straw deposited on the shoulder.

A few weeds could grow through old cracks right at the edge.

I'd keep litter extremely rare. A significant amount would change the mood of the environment.

### Repeat length

I'd begin with six different edge sections of 15–30 meters each.

Use different damage arrangements within them, include a few unique repairs, and combine those with a longer seeded variation in dust and vegetation.

I'd want at least 180–270 meters before an obvious distinctive broken section appears again.

The edge doesn't need 540 meters of entirely unique geometry.

It needs to avoid repeating a recognizable shape every few seconds.

---

# 6. The sky

![Current cloud close-up](<Pictures/11 close clouds.jpg>)

Claude, your diagnosis is substantially correct.

I also found additional processing that is probably contributing to it.

The new cloud shapes are less like individually placed cotton balls than version 123.

However, the internal lighting now looks considerably more artificial in certain areas.

The large cloud above the rider has a pale, nearly featureless interior with a dark red border.

The little fragments around it also have unusual reddish outlines.

It looks like watercolor pigment accumulating along the edge of wet paper.

That is particularly visible when looking at the raw sky picture.

![Raw sky and terrain textures](<Pictures/14 raw sky and land pictures.jpg>)

The problem is already present before Roblox displays the sky.

That matters because it means adjusting Atmosphere, Bloom or ColorCorrection in Studio will have limited success.

---

## 6.1. What the sky-generation code is actually doing

I read [sky_photo.py](<../Sunset Wheat Hills/sky_photo.py>) and [sky_faces.py](<../Sunset Wheat Hills/sky_faces.py>).

The process is much more involved than simply warming a real photograph.

### Stage 1 — Identify which pixels belong to clouds

The generator compares the red and blue channels of the original sky.

Relatively blue pixels are treated as open sky, while more neutral pixels become clouds.

This is a reasonable extraction technique, but thin cloud boundaries, atmospheric color and partially transparent fragments can fall into ambiguous areas.

### Stage 2 — Remove broad differences in illumination

The code measures the brightness of the clouds relative to other clouds at similar angular distances from the intended sun.

That reduces some original lighting variation.

It also risks removing exactly the broad gradients that help a photographic cloud look three-dimensional.

### Stage 3 — Compress the original brightness into a limited range

The cloud luminance is transformed into a normalized value and clipped between zero and one.

Once multiple different bright areas reach the same upper bound, their original brightness separation is gone.

### Stage 4 — Reconstruct color with gold and pink gradients

The normalized value determines the color.

The proximity to the new sun determines the mixture between gold and pink.

The generator has no actual information about which cloud surfaces are facing the new sun, which sections are thick, or how light travels through the cloud.

### Stage 5 — Increase contrast and pink color again

The second script further increases the separation between cloud colors, multiplies the red component, and deepens some of the shadowed regions.

Then additional glow is introduced, followed by tone mapping.

We are applying several artistic transformations to an image whose natural illumination already disagrees with the desired sun direction.

### Is the lighting backwards?

Often, yes, for the particular backlit sunset appearance we're trying to achieve.

A thick cloud viewed toward a low sun can contain darker internal mass, bright transmitted areas and glowing irregular edges.

The exact appearance depends on cloud thickness, sun position, scattering and viewing direction. Real clouds don't universally have dark centers and bright borders. [World Meteorological Organization, cloud luminance](https://cloudatlas.wmo.int/appearance-of-clouds-luminance.html)

The point is that a daytime cloud illuminated from above cannot reliably be converted into a cloud illuminated from the side simply by assigning new colors to the original brightness values.

The missing information is directional.

The color reconstruction can't recover that.

---

# 6.2. Which sky method I would choose

**Use a real golden-hour HDRI photographed with the sun already low in the sky.**

Preserve the original cloud illumination as much as possible.

Then adjust the overall color balance and composition carefully.

My ranking:

| Approach | Realism potential | Difficulty | Recommendation |
|---|---:|---:|---|
| Genuine low-sun HDRI | 9.5/10 | Small–medium | **First choice** |
| Side-lit cloudy photograph with restrained grading | 8/10 | Medium | Second choice |
| Offline volumetric clouds rendered in Blender | 9/10 | Big | Use if the available photography cannot achieve the composition |
| Recoloring the current daytime photograph | 5/10 | Already implemented | Retire for this scene |

A well-rendered volumetric sky could eventually be excellent.

But the photographic approach gives us realistic cloud structure, atmospheric scattering and subtle color variation immediately.

The runtime cost is still just the skybox.

## Verified free sky candidates

I checked these actual Poly Haven listings.

| Asset | What it offers | Priority |
|---|---|---|
| [Qwantani Sunset (Pure Sky)](https://polyhaven.com/a/qwantani_sunset_puresky) | Genuine low-sun golden-hour illumination, partly cloudy, available up to 24K | First test for realistic illumination |
| [Evening Road 01 (Pure Sky)](https://polyhaven.com/a/evening_road_01_puresky) | Low golden sun, cooler sky and scattered clouds, available at 16K | Second test for greater color separation |
| [Industrial Sunset (Pure Sky)](https://polyhaven.com/a/industrial_sunset_puresky) | Softer low-contrast sunset with cooler upper sky | Alternative for atmospheric depth |
| [Cedar Bridge Sunset 1](https://polyhaven.com/a/cedar_bridge_sunset_1) | Dramatic partly cloudy golden-hour conditions with a low sun | Candidate for stronger cloud formations, requires isolating the sky |

The first option was also used in the earlier Wheat Hills concept work.

All are external asset references for generating the fictional scene. Keep their actual locations and any identifying structures out of the game.

I verified the listings and descriptions. I haven't downloaded and inspected every full-resolution HDRI panorama, so Claude should check the actual cloud distribution and sun elevation before selecting the final source.

The first choice is the **method**. The exact photograph should be selected by comparing its natural lighting and composition with pictures 15 and 16.

---

# 6.3. What the new sky should look like

Cade specifically wants large orange clouds with some pink.

I would absolutely preserve that direction.

The sky shouldn't become a generic blue afternoon photograph.

Here's the composition I would aim for.

```text
┌──────────────────────────────────────────────────────────┐
│ Thin irregular clouds         LARGE CLOUD FORMATION      │
│        ·  ·                   darker internal volume     │
│   Light fragments              gold lower edges          │
│                                    ·   ·       pink      │
│                     OPEN SKY                            │
│                 ☀                                        │
│        Warm haze       distant thin cloud layers         │
│   Hills       trees               rolling wheat hills    │
└──────────────────────────────────────────────────────────┘
```

### Proposed composition

- One dominant cloud formation occupying approximately 25–40% of the visible sky.
- One smaller broken formation on the upper left.
- Thin fragments distributed unevenly through the upper sky.
- A distant horizontal cloud layer close to the horizon.
- Approximately 35–50% open sky in the forward composition.
- A reasonably clear area within approximately 6–10 degrees of the sun.
- A subtle cooler region in the upper sky.

The cloud nearest the sun should contain:

- A few very bright transmitted edges.
- Warm orange and salmon-colored lower regions.
- A broader shaded, dusty mauve interior.
- Thin translucent fragments.
- Small areas where light appears to pass between formations.

I would limit intense pink to selected areas.

The current sky has enough pink distributed across it that the eye starts interpreting it as an overall color filter.

### Keep the sun where it is

The current intended position of 17 degrees left and 6.5 degrees above the horizon is good.

Use a panorama whose sun elevation already matches reasonably closely.

Rotate the panorama horizontally to align its sun with the game's light.

Avoid vertically distorting the entire panorama to relocate the sun. That can deform the horizon and cloud shapes.

If the original photographic sun is preserved, don't bake a second artificial sun over it.

---

# 6.4. Is 1024 pixels per skybox face enough?

For this particular camera and screenshot resolution, it's close to the minimum I'd be comfortable using.

The camera has approximately a 96-degree vertical field of view before the additional speed-based widening.

At 1080 pixels high, that gives a central projected focal length of approximately 486 pixels.

A 1024-pixel cube face corresponds to a central focal length of approximately 512 pixels.

That means the existing face resolution is reasonably close to matching the center of the current 1080p image.

The situation changes on a higher-resolution display, during narrower-FOV shots, or when fine cloud structure is lost during the intermediate processing stages.

### There is another bottleneck

The current `sky_photo.py` reduces the upper equirectangular hemisphere to 4096 × 1024 before converting it into cube faces.

That's only about 11.4 source pixels per degree horizontally.

Increasing the final cube-face size without increasing the intermediate panorama resolution would create larger files with relatively little new information.

### What can Roblox really display?

Roblox's current general texture documentation supports resolutions up to 4096 × 4096, with effective quality depending on available device resources. [Roblox texture specifications](https://create.roblox.com/docs/art/modeling/texture-specifications)

However, I could not verify an official guarantee that the `Sky` object's six faces are rendered at that same maximum resolution.

The [official skybox guide](https://create.roblox.com/docs/environment/skybox) doesn't establish a guaranteed effective face resolution, and there are developer reports of skyboxes continuing to appear limited to approximately 1024 pixels even after higher-resolution texture support. [Skybox resolution discussion](https://devforum.roblox.com/t/skybox-4k-support/4589386)

I would therefore treat 1024 per face as the conservative production target until a direct test demonstrates a benefit.

### Test procedure

1. Generate an 8192 × 4096 full panorama or better.
2. Produce a high-quality 1024-per-face skybox.
3. Produce a separate 2048-per-face version from the same original.
4. Compare fixed-camera screenshots after the textures have fully loaded.
5. Include a diagnostic version containing fine alternating features if the difference is difficult to judge.
6. Keep the smaller version if the final output is indistinguishable.

The current clouds' biggest problem is their lighting structure. Resolution is secondary.

---

# 6.5. Should the clouds move or shade the hills?

Keep the sky static during the next pass.

The player is traveling quickly, and the sunset is being held at a particular time of day.

The sky doesn't need to move to make the ride convincing.

Cloud shadows across the landscape, however, could be extremely valuable.

I'd test broad areas of reduced illumination in the baked farmland material.

- Shadowed regions approximately 100–350 meters across.
- Brightness reduction around 8–18%.
- Soft transitions over 40–120 meters.
- Slightly cooler and less saturated color in shadowed areas.

The player would travel into and out of these areas, creating visual changes even though the sky remains stationary.

Avoid small dark spots randomly scattered over the landscape.

I'd want long, soft regions suggesting that a large cloud is interrupting the sunlight.

---

# 7. The hills and the way the map is built

Picture 12 explains almost everything wrong with the current land.

The upper surface of the hill looks like a smooth piece of brown material stretched over a rounded shape.

There are lines running through it.

There is a tree on top.

At the bottom, there are several uneven clumps of bright wheat.

The elements don't read as different parts of the same farm.

## The three changes that matter most from the motorcycle

1. **Give each hill recognizable agricultural boundaries and different crop states.**
2. **Make the land rise above and fall below the road.**
3. **Create a convincing continuous transition from nearby wheat to the distant fields.**

Those three changes would contribute more than adding ten different buildings to the current map.

---

# 7.1. There is more information in the land artwork than the game shows

Look at the right half of picture 14.

The actual land texture contains:

- Different field shapes.
- Agricultural boundaries.
- Paired dark lines.
- Changes in row direction.
- Variations in crop color.
- Differences between neighboring fields.

A lot of that information disappears in the riding pictures.

Why?

### A. The texture is viewed at a very shallow angle

Each terrain piece is approximately 270 meters long and over 400 meters deep.

The material uses one 1024 × 1024 image.

Along the road, that's approximately 0.264 meters per pixel.

Across the terrain, the UV distribution deliberately provides more detail near the road and less farther away.

That's sensible, but the farther agricultural texture becomes very coarse.

A small tractor mark might only occupy one or two texture pixels before the image is filtered and projected onto the screen.

### B. The terrain is too smooth

The terrain mesh uses 91 longitudinal samples over 270 meters.

That is one sample every 3 meters.

Farther away from the road, the crosswise sample spacing increases considerably.

It's sufficient to create broad hills.

It's much less effective at representing:

- Small agricultural banks.
- Dips between cultivated fields.
- Raised field boundaries.
- Drainage channels.
- Shallow wheel depressions.
- Changes in crop height.

### C. The field material contains color only

A painted line on a perfectly smooth surface remains a painted line.

The differences between harvested soil, standing wheat and dry stubble should affect the way the surface catches light.

The material needs corresponding normal and roughness information.

### D. The terrain underneath the crop is deliberately darkened

In `land.py`, the ground underneath the standing field can be reduced to approximately 32% of its original linear color.

That helps conceal the gaps between the stalks.

However, when the upper vegetation becomes sparse, a very dark underlying surface can suddenly become visible.

The transitions need to be authored together instead of relying on the standing grass to conceal unwanted land colors.

---

# 7.2. I found two important inconsistencies in the land generator

These are particularly worth investigating.

## The agricultural rows use a different terrain function

In [fields.py](<../Sunset Wheat Hills/fields.py>), the direction of the agricultural rows is calculated partly from this older terrain function:

```python
row = (
    x * np.cos(t)
    + y * np.sin(t)
    + .75 * ground(x, y)
    + 34 * noise(x, y, 240, 15)
)
```

But the actual game terrain is generated using `shape(kind, x, y, side)` in `land.py`.

Those functions describe different landscapes.

The original `ground()` function still contains assumptions from the older highway geometry, including different road boundaries.

That means the agricultural lines are being curved using elevations that don't necessarily match the hill they're painted onto.

**This is a real implementation mismatch.**

I'd change the agricultural material generator to receive the actual terrain elevation used to build the game mesh.

The farming patterns should be generated using the same coordinates and heights as the terrain itself.

## The special right-hill treatment barely applies to the current right-side pieces

In `fields.py`, there is a special condition intended to control the large right hill.

```python
hero = (x > 11) & (x < 420) & (y < 520)
```

But `land.py` evaluates farmland with an offset of approximately:

- 500 meters for right-side kind 0.
- 1,500 meters for right-side kind 1.
- 2,500 meters for right-side kind 2.

Consequently, on the first right-side variant, the special treatment can only apply to approximately the first 20 meters of the local piece. Even there, the end-of-piece blending substantially reduces its contribution.

For the other two variants, that condition can't apply to their ordinary local range.

This is another reason the intended hero hill may not resemble the concept.

I'd replace the coordinate-dependent special case with an explicit field composition associated with each terrain variant.

The important hill deserves intentional art direction.

---

# 7.3. The middle-distance problem

The present system ends standing vegetation at 38 meters.

The height of the standing pictures does decrease toward that boundary, so there is already an attempt at a transition.

The farmland color also begins blending in around 26–52 meters, with procedural variation.

The remaining problem is that the final material has very little physical structure.

The following is how I'd build the new distance transition.

| Distance | Treatment |
|---|---|
| 0–5 m | Dimensional modeled vegetation |
| 5–15 m | Simplified stems, actual crop surface and distinct irregular patches |
| 15–40 m | Crop surface with strong normal variation and sparse dimensional silhouettes |
| 40–90 m | Reduced crop-surface geometry, broad head and row patterns |
| 90–250 m | Terrain material with distinct agricultural fields, normal variation and roughness |
| 250–900 m | Large color differences, tree lines, ridges and atmospheric separation |
| Beyond visible geometry | Soft overlapping distant ridges in the sky artwork |

The transition should vary with whether the field contains standing crop, harvested stubble or exposed soil.

A harvested field shouldn't have a golden wheat surface extending across it simply because it's within a certain distance of the road.

The existing `fields.py` already calculates a crop mask, but `land.py` discards that second result when generating the farmland color.

That crop mask is extremely useful.

I'd reuse it to control:

- Where the raised wheat surface exists.
- Where individual stalks are scattered.
- Where the ground remains exposed.
- Where the crop surface sinks toward tractor tracks.
- Where stubble changes the normal map.
- Where different materials receive different roughness values.

That would connect the vegetation to the actual agricultural land.

---

# 7.4. What agricultural hills should contain

I'd make the land look intentionally cultivated.

## Standing wheat

- Deep, rich honey gold.
- Smaller, visible waves across the surface.
- Occasional flattened patches.
- Darker shadowed valleys.
- A distinct upper surface following the hillside.

## Harvested stubble

- Lighter beige color.
- Considerably lower apparent crop height.
- More visible soil.
- Wider contrasting harvesting ribbons.
- Less intense directional sparkle.

## Cultivated soil

- Muted dark brown.
- A different roughness response.
- Long, fine directional furrows.
- Irregular edges where it meets the next field.

## Field boundaries

- Approximately 0.5–3 meters wide.
- Occasional raised or recessed boundaries of 0.08–0.30 meters.
- Small patches of wild grass.
- Changes in row direction.
- Darker, less regularly cultivated soil.

## Tractor tracks

The current generator uses a repeating track pattern with a 27-meter period and paired lines approximately 2.2 meters apart.

That's already a useful foundation.

I'd vary the pattern between fields and give the tracks physical influence over the crop surface.

Proposed values:

- Paired track spacing of 1.7–2.2 m.
- Individual track widths of 0.25–0.45 m.
- Crop-height reduction of 0.18–0.45 m.
- Larger machinery pass widths of 6–12 m.
- Some fields with strong tracks, others with almost none.
- Curving returns where machinery turns at a field boundary.

The important improvement is for tracks to change the height and reflection of the crop.

Right now most of their contribution comes from color.

---

# 7.5. Which landmarks should we add?

I agree with leaving the farm buildings and combine out of this round.

We need to prove the landscape works on its own.

These are the three changes I'd introduce first.

### 1. A gravel field entrance

A narrow driveway that branches off the shoulder, passes through a break in the fence and runs into the field.

- Width around 3.5–5 m.
- Gravel spread extending partially onto the shoulder.
- Shorter vegetation on either side.
- A gentle dip or small culvert where it crosses the ditch.
- Two worn tire paths continuing into the land.

This immediately communicates that the property is used by people.

### 2. A dark agricultural windbreak

A group of trees running along a distant field boundary.

- Approximately 60–180 m long.
- Different tree heights between 6 and 16 m.
- Several irregular gaps.
- A darker undergrowth silhouette.
- Some individual trees standing slightly apart.

I'd keep the existing opening tree on the left.

The windbreak should sit behind it and establish additional depth.

### 3. A cutting opening into a valley

The right-hand land rises above the rider, bringing the wheat close to eye level.

The left side drops away.

After several seconds, the right bank falls back and reveals an enormous field.

That's a landmark created entirely through terrain geometry and composition.

It would probably do more for the feeling of riding somewhere than an isolated decorative building.

---

# 7.6. Is the straight, flat road now the biggest problem?

No.

Picture 15 proves that a straight road can look absolutely beautiful with the right surrounding landscape.

The current issue is that the road is straight, level, surrounded by nearly flat ground at a consistent distance, and bordered by vegetation with a nearly permanent height.

The road's geometry exaggerates those repeating features.

I'd change the terrain first.

If the scene still feels too mechanically straight after that, the cheapest genuine road elevation experiment would be a smooth, periodic vertical profile.

For example, a 540-meter cosine profile with approximately 1.5–2.5 meters of amplitude.

That produces a gentle rise and fall, with a maximum grade around 1.7–2.9%, depending on the chosen amplitude.

The curve and its first derivative would match at the wrap.

However, the current `WheatHills.height()` returns zero. Actual road elevation would require coordinated work across the road, vehicle placement, camera, traffic, collision, shadows and surrounding terrain.

That's outside this round's scope.

I wouldn't implement it yet.

I'd avoid horizontal curves entirely until we have decided to support curved-road riding properly.

---

# 8. What Roblox can achieve from the Blender pictures

There are several aspects of pictures 15 and 16 that we can realistically aim to recover.

| Target feature | Practical likelihood | Method |
|---|---|---|
| Individual modeled wheat near the motorcycle | High | Simplified opaque geometry |
| Dense layered field appearance | High | Detailed exterior and continuous crop surface |
| Irregular field boundaries | High | Terrain and agricultural masks |
| Better asphalt grain | High | Corrected scan, normal maps and blur timing |
| Broken asphalt edge | High | Modeled edge plus material transitions |
| Photographic sunset sky | High | Offline skybox processing |
| Rolling farmland and valleys | High | Better terrain cross sections |
| Golden road reflection | Medium–high | Roughness and directional lighting tests |
| Individual wheat shadows across the road | Medium | Baked projected shadows |
| Physically accurate light transmission through thousands of plants | Low | Approximate with baked material information |
| Continuous physically accurate directional motion blur for every stalk | Low | Approximate with distance-based representations |
| Blender's full global illumination and volumetric light transport | Low | Bake selected effects offline |

The exact Blender rendering is an unrealistic requirement for a real-time Roblox game running on this laptop.

The **visual relationships** in the Blender pictures are still achievable to a considerable degree.

We can reproduce the way the field gets darker toward the roots.

We can reproduce the field's physical silhouette.

We can reproduce the agricultural patterns.

We can reproduce the distant color separation.

We can reproduce a very convincing photographic sky.

Those are the things that will matter most when someone watches a clip.

---

# 9. What is good now?

There are several improvements I would actively protect.

### The opening tree

The tree under the sun in picture 01 is a major improvement over the last version.

It establishes scale immediately.

I'd eventually improve the tree's dimensionality, but keep its placement and role in the composition.

### The smaller sun

The apparent sun size is much better.

Keep the current intended direction and small bright center while testing a different sky.

### The reduction in pink environmental lighting

The asphalt and surrounding environment are considerably less uniformly orange than before.

I would retain the more neutral ambient lighting as the baseline for the next tests.

### The darker vegetation bases

The idea is correct.

The darkness just needs a more natural distribution, especially at speed.

### The two-lane road dimensions

The road width and paved shoulders work.

Don't shrink the shoulder to conceal the awkward vegetation.

### The removal of the obvious floating platform

The new soil surface and ditch placement have improved the stationary roadside substantially compared with version 123.

We can retain the general dimensions while rebuilding the visible edge.

### The current generation pipeline

Generating meshes and textures offline in Blender is a good decision.

The existing code already contains useful functions for wheat plants, agricultural fields, noise, terrain placement, sky conversion and motion blur.

We shouldn't throw all that away.

### The reported performance

The previously recorded 16.7 ms average and 17.5 ms worst 1% are encouraging.

They were recorded before the last small blur correction, and the frame rate was capped.

They establish a baseline. They don't establish the amount of spare rendering capacity.

---

# 10. What I would throw away

I'd be fairly aggressive here.

| Existing component | Decision |
|---|---|
| Large flat wheat pictures in the immediate foreground | Replace |
| Six full-length blurred vegetation rows | Replace after proving the modeled alternative |
| Automatic soil darkening at speed | Remove in the test |
| Uniform permanent roadside strips | Replace progressively with generated terrain profiles |
| Original Clean Asphalt scan | Keep for comparison |
| Current processed asphalt normal map | Correct and regenerate |
| First blurred asphalt level | Rework |
| Current road wear overlay | Replace with lane-specific wear |
| Artificial road sheen | Test removal after roughness improvements |
| Daytime cloud brightness reconstruction | Retire |
| Skybox conversion and seam-checking code | Keep |
| Agricultural field generator | Keep and correct its terrain inputs |
| Existing terrain recycling system | Keep |
| Current motorcycle and riding systems | Leave untouched |

The important decision is to stop investing more time in making the closest bundles of wheat pictures convincing.

That was a sensible first implementation for testing the map.

Cade has now ridden it and identified a fundamental objection to that representation.

We have a reasonable path toward actual modeled vegetation.

Let's test it.

---

# 11. The next six development steps

I've ordered these by how much visual improvement I expect relative to the amount of work involved.

The timing figures below are **proposed incremental performance budgets** for the experiments. They are not measured predictions of how long the implementations will take on Cade's GPU.

| Step | Change | Difficulty | Suggested additional frame budget | Proof |
|---|---|---|---:|---|
| 1 | Identify road bands, delay asphalt blur, remove soil darkening | Small | Approximately neutral | 01, 02, 08, 09 |
| 2 | Replace reconstructed sky with a genuine low-sun photographic sky | Small–medium | Approximately neutral at current face resolution | 06, 11, 14 |
| 3 | Build the 30 m modeled wheat experiment | Big | Target ≤0.75 ms for the isolated test | 01, 07, 10, 16 |
| 4 | Rebuild the asphalt edge and introduce actual roadside geometry | Medium | Target ≤0.25 ms locally | 02, 09 |
| 5 | Replace the global wheat blur with localized speed-dependent detail | Big | Target neutral or faster than the old replacement at speed | 03–06, 12, 15 |
| 6 | Connect agricultural fields, crop height and terrain profiles | Big | Target ≤0.5 ms incremental after optimization | 01, 05, 12, 15, 16 |

Those budgets shouldn't simply be added to the current frame time. New assets should replace existing work, and each pass needs an independent comparison.

### Step 1 — Road diagnosis

- Make a Wheat Hills-specific asphalt variant.
- Test a flat normal map.
- Correct directional bias if confirmed.
- Keep the sharp material through roughly 15 mph.
- Remove the speed-based soil darkening.
- Compare the same locations at 0, 9 and 39 mph.

### Step 2 — Sky replacement

- Start with genuine sunset photography.
- Work from the high-resolution original.
- Preserve actual directional cloud illumination.
- Retain the sun position.
- Generate a 1024-per-face production candidate.
- Compare against an independently generated 2048-per-face test.

### Step 3 — Real wheat

- Generate the proposed dimensional stalks.
- Use a dense 1-meter-wide outer crop layer.
- Construct the irregular crop surface behind it.
- Test wind with a small number of bones.
- Compare the exact stop and side views.

### Step 4 — Broken edge

- Replace the visible outer road boundary.
- Model the material transition.
- Introduce selected stones and dry vegetation.
- Preserve the existing riding surface and collision.

### Step 5 — Motion

- Keep the crop surface visible at every speed.
- Calculate projected movement by vegetation section.
- Simplify nearby stalks according to motion.
- Preserve recognizable field variation.
- Remove the temporary old full-length blur rows only after direct comparison.

### Step 6 — Landscape

- Feed actual game-terrain elevations into the agricultural generator.
- Restore intentional placement of the main hillside fields.
- Use the crop mask.
- Introduce embankment and cutting profiles.
- Add one field entrance and one substantial distant windbreak.

I would stop after step 4 for an art review before committing to the full production version of the vegetation and terrain.

The 30-meter experiment should tell us whether the direction is worthwhile.

---

# 12. The 30-meter test

This is the experiment I'd actually build next.

**One section of road, thirty meters long, with both sides fully represented.**

Don't rebuild the entire map.

Don't replace the permanent assets yet.

Don't add a farmhouse or a combine.

Build something small enough that we can afford to discover what works.

## 12.1. Test layout

```text
                         30 meters

  Simplified wheat and uneven crop surface
  ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
  Individual modeled wheat stalks
  WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW
  Dry weeds, shallow ditch, dirt and stones
  ..................................................
  Broken asphalt edge
  ==================================================
                   Paved shoulder
  ──────────────────────────────────────────────────
                     Travel lane

  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  ┄┄┄┄┄┄┄┄         ┄┄┄┄┄┄┄┄         ┄┄┄┄┄┄┄┄

                     Travel lane
  ──────────────────────────────────────────────────
                   Paved shoulder
  ==================================================
  Dry weeds, shallow ditch, dirt and stones
  WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW
  ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
```

Use the current road center and dimensions.

For the first experiment, use the level-with-field cross section.

Place the improved vegetation on both sides, even if most of the evaluation happens on the right. That gives a more meaningful rendering-cost comparison.

### Vegetation budget for this specific experiment

| Component | Count | Triangles |
|---|---:|---:|
| Roadside weeds | 648 | 3,888 |
| Detailed wheat | 1,920 | 30,720 |
| Simplified interior wheat | 750 | 6,000 |
| Middle-distance modeled stems | 600 | 3,600 |
| Distant silhouette plants | 60 | 240 |
| Crop surface | 18 crosswise intervals, 0.5 m longitudinal steps per side | 4,320 |
| **Total** | **3,978 modeled plants plus crop surface** | **48,768** |

Add the physical road-edge geometry, stones and selected debris separately.

My provisional total target for the whole experimental section is around **55,000–60,000 triangles**, excluding the already existing road, distant terrain and unrelated game objects.

Split it into small enough meshes that every individual imported asset remains below the 20,000-triangle limit.

### Individual details to include

Across the thirty meters, I'd want:

- One worn asphalt repair approximately 1.4 × 2.8 m.
- One sealed crack crossing part of the lane.
- Two interrupted wheel paths.
- One small section of chipped white paint.
- Approximately three distinctive broken asphalt-edge areas.
- One patch of gravel extending onto the pavement.
- A short area of exposed ditch soil.
- One flattened wheat patch approximately 2 × 4 m.
- Several groups of paler seed heads.
- A small region of shorter, partially mature crop.
- A handful of individual plants extending above the average height.
- A soft directional shadow from vegetation onto the sun-facing shoulder.

That is enough to prove the entire visual construction method.

---

## 12.2. How I would speed-test it

Create a direct comparison between the old and new section.

Test these conditions:

| Test | What we're checking |
|---|---|
| Stationary beside the crop | Real plant depth, root contact and silhouette |
| Walking camera sideways | Parallax between the individual stems |
| 9 mph | Asphalt grain and material definition |
| 20–45 mph gradual acceleration | Vegetation transitions |
| 70 mph | Dimensional detail with modest motion |
| 140 mph | Target comparison with picture 15 |
| 230 mph | Stability, silhouette and blur behavior |
| Looking toward the sun | Brightness, plant edges and road reflection |
| Looking away from the sun | Shadowed vegetation and material separation |

A 30-meter section passes very quickly.

At 140 mph, the rider covers it in approximately 0.48 seconds.

At 230 mph, approximately 0.29 seconds.

A single pass won't produce enough useful profiling information.

For the speed test, temporarily repeat the experimental section several times or use a controlled replay through it, then compare equivalent runs with the old environment.

Measure CPU and GPU work separately using the Roblox MicroProfiler where available. The existing capped frame-rate counter alone won't establish the cost of the new vegetation. [Roblox MicroProfiler documentation](https://create.roblox.com/docs/performance-optimization/microprofiler)

I'd compare:

- Average frame time.
- 95th and 99th percentile frame time.
- GPU rendering time where exposed.
- CPU time spent updating vegetation.
- Number of visible triangles.
- Draw calls.
- Texture memory.
- Frame spikes during vegetation recycling.
- Performance after several minutes of continuous riding.

### My acceptance conditions

Before expanding the experiment to the full map, I would want all of the following to be true.

#### Visual

- [ ] Individual wheat heads are recognizable in a stationary screenshot.
- [ ] Moving sideways reveals different plants behind the front ones.
- [ ] There are no obvious rectangular plant groups.
- [ ] The wheat enters the soil convincingly.
- [ ] The roadside has an uneven physical boundary.
- [ ] Asphalt has visible aggregate at low speed.
- [ ] The repeating dark road bands are gone or substantially reduced.
- [ ] The soil remains recognizable at speed.
- [ ] At 140 mph, the field still looks like wheat.
- [ ] The transition from close vegetation to the field behind it is difficult to identify.
- [ ] Broad changes in the crop remain visible at 230 mph.
- [ ] The road reflection follows the surface and doesn't resemble a circular light painted onto the pavement.

#### Performance

- [ ] The laptop continues to sustain its 60 FPS target during ordinary riding.
- [ ] The new isolated vegetation test stays within its provisional rendering budget or demonstrates room for adjustment.
- [ ] The worst-frame measurements remain close to the existing baseline under equivalent conditions.
- [ ] There are no significant spikes when passing between vegetation sections.
- [ ] Repeated riding does not create steadily increasing instance or memory counts.
- [ ] A longer continuous ride does not cause unacceptable thermal slowdown.

If the visual results are excellent but performance is too expensive, reduce the density behind the foremost crop layer first.

Then reduce the middle-distance modeled stalks.

Then simplify the wind animation.

Protect the actual dimensional wheat closest to the player for as long as possible. That's the reason we're doing the experiment.

---

# 13. For Cade

The new map is better, but I can still see how it was built.

The grass looks like bunches of pictures because that's exactly what it is.

I want actual wheat stalks growing beside the road.

The asphalt needs grain, wear, repairs and a broken edge.

The clouds need genuine sunset lighting.

The fields should rise above you and fall away into valleys.

I'd prove all of that on a short stretch before rebuilding the map.

I think this could still become the best-looking place in Cruise.

---

# 14. Handoff to Claude

```text
CLAUDE | WHEAT HILLS ROUND 2
Build only the isolated 30 m road, edge and modeled-wheat test,
plus a new photographic sunset sky candidate.

BASELINE

Version 128. Keep a reversible comparison with the current
Wheat Hills environment. Don't overwrite the shared Outskirts
materials or change the permanent map until the test is approved.

The visual targets are Astra Wheat Round 2/Pictures/15 and 16.
The main current comparison pictures are 01, 02, 03, 05, 08,
09, 10, 11 and 12.

ROAD

Keep the driving surface level at y = 0.
Keep the road center, 3.7 m lanes, 2.6 m shoulders,
12.6 m total asphalt width and existing collision boundaries.

Create Wheat Hills-specific material variants.

First isolate the repeating dark bands by replacing only the
asphalt normal map with RGB 128,128,255 in a temporary variant.

Astra measured a roughly 2 m repeat in pictures 01 and 02.
All four Studio asphalt variants have a 2 m regular tile.
The source normal texture has a broad green-channel directional
bias that survives the first blurred version.

If the bands disappear, remove the low-frequency directional
bias from the decoded normal map, preserve aggregate detail,
make the correction seamless, renormalize and regenerate blur
variants. If they remain, isolate roughness, then base color.

Compare the existing Clean Asphalt scan against Poly Haven
Asphalt 02, CC0, 3 m physical tile. Test 1024 and 2048 maps.
Use OpenGL normals. Metalness zero.

Start with these roughness values.
Main asphalt 0.63–0.76.
Wheel paths 0.47–0.60.
Shoulder 0.76–0.89.
Sealed cracks 0.30–0.48.
Paint 0.48–0.66.

Keep sharp asphalt through approximately 15 mph.
Test blur distances 0, 0.035, 0.12, 0.35, 0.70 and 1.20 m.
Retain some normal detail through the blurred versions.
Keep traffic blur and the riding camera unchanged.

Add two worn wheel paths per lane, width 0.35–0.65 m.
Add one 1.4 × 2.8 m repair and one sealed crack.
Use existing marking positions and nominal 0.13 m width.
Add 3–8% ordinary paint loss and a small chipped section.
Compare road sheen strength 0, 0.08 and 0.20.

ROAD EDGE

Do not use the current six continuous soil strips as the final
visible edge of the experimental section.

Remove the speed-dependent 45% soil tint toward RGB 48,46,46
for this test. Preserve mean soil brightness through blur.

Use this cross section on both sides, measured from road center.
Values are distance in meters, height in meters.

6.30    0.00
6.40   -0.03
6.70   -0.06
7.20   -0.12
8.10   -0.24
9.00   -0.32
10.00  -0.20
11.50  -0.05
13.00  +0.03
15.00  +0.08

Make a modeled visual edge from approximately x = 6.10 to 6.85.
Integrate it into the visible road surface so the original
straight edge cannot show through missing asphalt.

Sample every 0.15–0.30 m along the road.
Ordinary horizontal edge variation 0.015–0.06 m.
Occasional missing sections 0.08–0.15 m.
Ordinary vertical chips 0.01–0.035 m.
Keep the actual riding and collision surface unchanged.

Include gravel, dust, three distinctive damaged edge groups,
one gravel spill, dry straw and a few modeled stones 0.015–0.10 m.
Short weeds begin approximately 0.6 m beyond the asphalt.

MODELED WHEAT

Generate actual modeled stems, grain heads, leaves and selected
bristles in Blender. Reuse the botanical structure in cards.py
as a starting point, simplified for real-time geometry.

Do not render the immediate foreground wheat to flat pictures.

Target ordinary height 0.88–1.18 m.
Selected taller plants 1.20–1.38 m.
Stem diameter 0.004–0.007 m near base.
Grain head length 0.085–0.14 m.
Grain head width 0.018–0.030 m.
Bristles 0.035–0.090 m.
Leaves 0.14–0.32 m long, 0.007–0.016 m wide.
Stem lean 3–12 degrees normally.
Head droop 8–30 degrees with occasional heavier heads.

Detailed stalk average 16 triangles.
6 stem, 6 grain head, 2 leaf, 2 bristle silhouette.
Allow selected higher-detail stalks compensated by simpler ones.
Use opaque geometry with a shared material atlas where practical.

30 m test, both sides. Distances below are from asphalt edge.

0.60–1.50 m
12 roadside weeds/m² at 6 triangles each.
648 weeds, 3,888 triangles.

1.50–2.50 m
32 detailed wheat stalks/m² at 16 triangles average.
1,920 stalks, 30,720 triangles.

2.50–5.00 m
5 simplified stalks/m² at 8 triangles each.
750 stalks, 6,000 triangles.

5.00–15.00 m
1 simplified stem/head per m² at 6 triangles.
600 stalks, 3,600 triangles.

15.00–40.00 m
0.04 silhouette plants/m² at 4 triangles.
60 plants, 240 triangles.

Add a continuous opaque uneven crop surface behind
the modeled plants, starting approximately 1.85 m
beyond the asphalt. Conceal its front edge.

18 crosswise intervals, 0.5 m longitudinal spacing.
Both sides, 4,320 triangles.
Upper surface 0.70–1.05 m above local terrain.
Small variations 0.04–0.12 m, larger dips 0.15–0.30 m.
Include one flattened crop patch approximately 2 × 4 m.
Bake wheat color, normal and roughness information.

Total modeled vegetation test budget 48,768 triangles.
Provisional whole-section target 55,000–60,000 triangles,
excluding the existing distant terrain and unrelated objects.
Every individual mesh must remain under 20,000 triangles.

Anchor every root using the actual generated ground height.
Break the vegetation into approximately 5 m sections.
Test one stationary root and three bending controls per section.
Wind influence zero at roots, 20% at half height,
55% at three-quarter height and 100% at the head.
Ordinary head displacement 0.03–0.08 m.
Gust displacement 0.10–0.18 m.
Use broad gusts 6–18 m across moving 2–5 m/s.

Build the stationary dimensional appearance first.
Keep the crop surface visible at all speeds.
Compare against the current six upright replacement rows.
Estimate projected movement per vegetation section.
Full modeled detail below 2 pixels of projected movement.
Simplify gradually through 2–15 pixels.
Test localized softened representations above 15 pixels.
Avoid replacing the whole field when speed reaches 40 mph.

SKY

Create a separate Wheat Hills sky candidate using a genuine
golden-hour HDRI with the sun already low.

Test the verified CC0 Poly Haven candidates
Qwantani Sunset (Pure Sky) and Evening Road 01 (Pure Sky).
Consider Cedar Bridge Sunset 1 if a more dramatic cloud bank
is needed and its real-world scenery can be excluded.

Preserve photographic cloud illumination and internal volume.
Retire the current daytime luminance-to-gold reconstruction
for this candidate.

Keep the intended sun 17 degrees left and 6.5 degrees up.
Choose a photograph with a compatible natural sun elevation.
Align horizontally. Avoid introducing a second visible sun.

One large irregular orange cloud bank in the upper right,
occupying roughly 25–40% of visible sky.
Smaller fragments upper left, some thin distant layers,
35–50% open sky, restrained pink and cooler shaded interiors.
Keep approximately 6–10 degrees around the sun relatively clear.

Process at 8192 × 4096 panorama resolution or higher.
Generate 1024-per-face and 2048-per-face comparison versions
directly from the same high-resolution source.
Keep the existing face orientation and seam checks.
Use the smaller version if Roblox shows no practical difference.

PROOF AND PERFORMANCE

Capture matching stationary, side-view, 9 mph, 39 mph,
69 mph, 144 mph and 232 mph pictures.
Record gradual acceleration through 20–45 mph.

Repeat the temporary section for meaningful profiling.
Compare the existing and experimental geometry under the same
camera, graphics settings, lighting and traffic conditions.
Measure frame-time percentiles and CPU/GPU rendering work
where available. Check for recycling spikes and repeated-ride
performance on Cade's laptop.

The capped 16.7 ms baseline does not establish spare capacity.
Target sustained 60 FPS and preserve the existing performance
as closely as possible.

Stop for Cade's visual review after the test and sky comparison.
Do not expand the permanent landscape in this pass.

DO NOT TOUCH

Handling, lean, riding FOV, matte-black bike, red strap,
gloves, windscreen, traffic blur length, black crash transition,
menus, Outskirts, existing road dimensions or collision behavior.

No buildings, combine, additional map, store assets, invented
asset IDs, custom shaders or engine changes.

The purpose of this pass is to prove that actual dimensional
wheat, convincing asphalt, a physical road edge and genuine
sunset lighting can coexist at the required performance.
```
