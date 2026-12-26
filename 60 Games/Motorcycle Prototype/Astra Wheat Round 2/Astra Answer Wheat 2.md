# Astra Answer Wheat 2

Written on 2026-12-25, with all 16 pictures and Cade's nine references. Prompt: [[Astra Prompt Wheat 2]]. The answer Cade got himself, without the references: [[Astra Answer Wheat 2a]].

Cade said to follow the advice. Where the two answers differ, this one counts, because it saw the references.

---

**Cruise | Sunset Wheat Hills | Version 128**

Cade, I think we should change how we're building this map.

The biggest visual problem is that the environment has been built in separate layers. The road is a box. The dirt is another surface. The wheat stands in rows of pictures. The hill begins behind those pictures. The clouds are painted into the sky.

In a real landscape, all those things affect each other. Dirt gets onto the road. The road cuts through the hill. Wheat grows around the fence. Shadows travel across the shoulder. The same sunlight that catches the wheat heads catches the little stones in the asphalt.

**We need to build those relationships into the scenery.**

And yes, I agree with Cade about the wheat. I would replace the roadside pictures with actual modeled plants. I think we can afford considerably more geometry there if we spend it carefully.

I also found a likely explanation for the repeating dark stripes on the road, a problem with when the asphalt blur starts, and a mismatch between the shape of the hills and the painted fields.

## What I checked

- Opened all 16 pictures and all nine of Cade's references successfully.
- Read all ten requested files in full, the project notes, and the previous audit.
- Also inspected the asphalt generation scripts, blur generation scripts, camera settings, original Blender cloud generator and relevant materials in Studio.
- Measured pixels in the supplied screenshots and the original road texture files.
- Checked current Roblox documentation and available free texture sources.

I changed nothing in Studio or the vault. I haven't ridden this version or profiled the proposed replacements. The performance budgets below are targets for testing.

Throughout this review, **measured** means something I extracted from the files, pictures or code. **Proposed** means a starting specification I want Claude to build and evaluate.

---

# The direction

## Last light over the wheat fields

**A dark country road between tall golden wheat, underneath heavy purple-gray clouds with burning orange edges and a low sun breaking through.**

That's the line I'd give Cade to approve.

I'd take the lighting and cloud shapes from R1, R6 and R9, the wheat from R2, R4 and R9, the road surface from R3 and R5, and the landscape from R3 and R8.

I would go darker and more dramatic than our Blender targets. Keep their warmth, the sunlit wheat and that beautiful reflection down the road.

The dark road against the bright sky also suits the motorcycle. The black cockpit belongs in that picture.

### What I trust in Cade's references

| Reference | What to take | What I wouldn't copy literally |
|---|---|---|
| R1 | Long cloud banks, dark interiors, hot undersides | The extreme orange saturation and blown-out sun |
| R2 | Dense overlapping wheat, dark stems, uneven heads | The perfectly divided horizon and extraordinary pink sky |
| R3 | Road geometry, dirty edges, overlapping fields | Fine asphalt detail, which the image doesn't resolve particularly well |
| R4 | Wheat silhouette, coarse asphalt, cool distant hills | The unusually perfect framing and narrow road |
| R5 | Directional reflection and surface relief | The strength of the reflection on every dry country road |
| R6 | Dark foreground, strong sky, readable shapes at speed | Exact exposure and blur from a compressed social-media clip |
| R7 | How much scenery can fall into shadow while remaining readable | The nearly black lower half as a permanent exposure target |
| R8 | Rolling land, winding route, tree groups, field patterns | The almost painted uniformity and symmetrical tire tracks |
| R9 | Wheat anatomy, beards, dry leaves, heavy clouds | The apparent size of the foreground heads, which are extremely close to the lens |

R2 and R8 look particularly processed or composed. I can't establish whether either was AI-generated from the supplied pictures.

Also, a small correction to Claude's summary. The references don't all share the same three features. R4 has relatively light clouds, R6 has a fairly straight road, and R9 has no road at all. What they consistently share is **strong separation between things close to the camera, the middle distance and the horizon.**

That's what 128 struggles with.

---

# 1. Real wheat

## Yes. Model it.

The roadside should become one of the best-looking parts of this entire game.

At the starting position the rider is only 1.3 m from the asphalt edge. That's close enough to see individual plants, gaps between stems, dry leaves and the direction of their shadows.

This is exactly where large cutout pictures are most vulnerable.

### What is wrong with the current wheat

In 07 and 10 I can see groups of stems with practically identical lean, nearly identical brightness and a shared bottom edge. There are large dark holes between groups.

Picture 13 explains why.

The individual plant renders actually contain quite nice detail. But when Claude combines them into a dense picture, most of that detail becomes baked into one continuous mass. Turn that picture partly sideways, duplicate it and put several more behind it, and the wheat heads disappear into the texture.

There's another problem in the generator.

`cards.py` deliberately mixes crops with wild grass, dry grass and fluffy seed heads. `land.py` uses several of those combinations throughout the field.

We have built a convincing mixture of roadside grasses. Cade wants a cultivated wheat field.

I would separate the two much more aggressively.

## What a plant should look like

Use R9 to model the head. Use R2 and R4 to decide how hundreds of plants look together.

These are proposed game dimensions. Some widths are deliberately exaggerated so they survive at riding resolution.

| Part | Proposed dimensions |
|---|---|
| Overall height | 1.05–1.38 m |
| Occasional tall plants | 1.48 m |
| Stem width | 0.005–0.008 m |
| Visible grain head | 0.085–0.125 m long |
| Head width | 0.016–0.024 m |
| Beards above the grain | 0.045–0.09 m |
| Long lower leaves | 0.18–0.34 m |
| Leaf width | 0.008–0.018 m |
| Normal stem lean | 3–12° |
| Additional bend at the head | 8–22° |
| Occasional heavy drooping head | 30–45° |

The stem should stay fairly upright for its lower half. Most of the bend should happen higher up.

The current wheat has too much of its apparent movement baked into the entire plant.

I'd distribute the shapes approximately like this.

- 65% fairly upright.
- 22% gently bowed.
- 10% visibly heavy heads.
- 3% broken, bent or unusually short.

Give neighboring plants tendencies in common, with individual variation inside those groups.

### Color

These are starting albedo colors before scene lighting.

| Height | Color | RGB |
|---|---|---|
| Root | Dark dry brown | 69, 49, 31 |
| Lower stem | Earthy straw | 124, 91, 49 |
| Upper stem | Muted gold | 178, 137, 72 |
| Grain head | Pale ripe wheat | 204, 165, 97 |
| Beard | Light straw | 221, 188, 125 |
| Occasional dying leaf | Dusty olive | 112, 103, 57 |

Introduce about 12% variation between plants and broader changes across patches 4–12 m wide.

Keep the heads relatively pale. The sun supplies the orange.

The current image already has a great deal of orange coming from the environment. Painting every plant orange as well is how we end up back at the original orange wall.

## How many triangles?

Claude's calculation is correct.

40 stalks/m² × 5 m × 90 m × 2 sides × 12 triangles = **432,000 triangles**.

I wouldn't start there.

Most stems more than a short distance inside a dense field are hidden behind other stems. Looking down a road, the rider mostly sees the outer surface and the tops.

Spend the geometry accordingly.

### My proposed wheat budget

Distances below begin at the asphalt edge. The totals cover a 90 m active stretch on both sides.

| Distance | Construction | Density per m² | Triangles each | Total triangles |
|---|---|---:|---:|---:|
| 0–1.5 m | Dirt, weeds, wild grass | Separate budget | | |
| 1.5–2.5 m | Detailed modeled wheat | 40 | 20 | 144,000 |
| 2.5–5 m | Simplified modeled wheat | 8 | 8 | 28,800 |
| 5–15 m | Individual modeled stems and heads above the crop surface | 2 | 4 | 14,400 |
| 15–40 m | Scattered modeled tips breaking the surface | 0.2 | 2 | 1,800 |
| 2.1–40 m | Continuous shaped crop surface underneath | | | 2,880 |
| Beyond 40 m | Shaped farmland with baked crop detail | No individual stalks | | Existing land budget |
| **Total** | | | | **191,880** |

Add approximately 12,000–20,000 triangles for the nearby wild grass, stones and loose foliage.

That's approximately half Claude's example, with more convincing individual plants where they matter.

For comparison, the existing eight standing field meshes account for 120,000 triangles before the moving clumps, and those existing triangles can involve considerable transparent overdraw.

Opaque modeled plants might perform surprisingly well. They might also cost more because of their tiny projected triangles and skinning. We need the test.

### Building the 20-triangle plant

I would try this topology first.

| Component | Triangles |
|---|---:|
| Uncapped triangular stem | 6 |
| Two tapered leaves | 4 |
| Faceted elongated grain head | 8 |
| Two tapered beard shapes | 2 |
| **Total** | **20** |

Make the grain head an irregular elongated diamond with volume from every side.

Put the fine overlapping grain pattern into a small shared texture atlas. Use modeled outer edges and tips to give the head its shape.

Do not build individual grains on every plant.

The 8-triangle version gets two crossing tapered stem surfaces and a simpler four-triangle head. The distant versions keep only the parts visible above the mass of the field.

### The surface underneath is critical

Forty stems per square meter is sparse compared with the visual density of R2. If we simply scatter them over brown dirt, Cade will see through the field.

Build a continuous opaque surface underneath the wheat.

Cross section, looking along the road:

```text
                     individual grain heads
                  /|  /| |/  || /| |/ | /
                 / | | |/ | / |/ |/ | |/
                /  |/| |  |/    ~~~~~~~~~~~ crop surface
               | / | | /   ~~~~~          ~~~~~
               |/  | |/ ~~~
 weeds       / |   |/~~
   \|/    __/______|________________________ land
______\__/
 road   ditch    wheat
```

The crop surface should:

- Begin about 2.1 m from the asphalt, tucked inside the first modeled plants.
- Rise from ground level to approximately 0.85–1.05 m above the field.
- Have irregular vertical changes of 0.05–0.16 m.
- Carry a baked texture of real modeled wheat tops, including shadow.
- Follow the land and the tractor tracks.
- Drop down wherever the field is harvested.

That surface is what prevents holes. The modeled stalks provide parallax and silhouette.

I would eliminate the large upright field PNGs completely from the experimental stretch.

## How to group it

Build 5 m sections.

One side of each section contains:

| Component | Triangles |
|---|---:|
| Detailed wheat | 4,000 |
| Simplified wheat | 800 |
| Middle-distance tips | 400 |
| Far tips | 50 |
| Crop surface | 80 |
| **Total** | **5,330** |

These are comfortably below the project's 20,000-triangle mesh limit.

Separate the animated foreground mesh from the static field surface and distant tips. Combine adjacent static sections where useful.

Build six variations initially. Scatter using deterministic seeds so a plant doesn't change when the rider comes back to it.

Keep the root positions consistent across all levels of detail.

## How to make it move

Use the same general technology already used for the rider's arms and key strap.

**Skinned meshes with a small number of bones.**

Roblox supports importing skinned meshes and applying bone transforms. [Rigging and skinning documentation](https://create.roblox.com/docs/art/modeling/rigging) and [Bone.Transform](https://create.roblox.com/docs/reference/engine/classes/Bone).

For each 5 m foreground section:

- One fixed root.
- Four flexible wind groups distributed along the section.
- Root vertices weighted to remain planted.
- Middle stems partially influenced.
- Grain heads almost fully influenced.
- Neighboring plants receive slightly different weights.

Start with 144 animated wind groups across both sides of the 90 m window.

Proposed motion:

| Setting | Starting value |
|---|---:|
| Constant bend | 4° |
| Idle movement | ±1.5° |
| Gust movement | Additional 3–7° |
| Strong occasional movement | Additional 10° |
| Gust wavelength | 7–16 m |
| Gust travel | 2.5–4 m/s |
| Update frequency near rider | 30 Hz |
| Update frequency farther away | 15 Hz |

Use world position and time to calculate the wind. Adjacent sections must sample the same wind at their shared boundary.

The current `Blur:wind` already understands continuous travel through the 540 m wrap. Keep that idea.

If skinning is expensive, compare it with rotating small rigid groups around pivots at their roots. I would try skinning first.

## What happens at speed?

This is where I would change my recommendation from the last audit.

I previously wanted rendered wheat rows to replace the smooth orange wall. Claude implemented that idea. The new rows helped, but 05 and 06 prove that the replacement still reads as a separate object.

**Keep the modeled wheat visible at speed.**

Remove detail progressively from it if necessary. Preserve its silhouette, density changes and ground contact.

### A measurement from the pictures

I measured horizontal brightness differences in comparable strips of the right-hand wheat, well away from the enlarged crops.

Average difference between neighboring pixels, on a 0–255 scale:

| Picture | Difference |
|---|---:|
| 01, stopped | 8.23 |
| 02, 9 mph | 9.14 |
| 03, 39 mph | 0.45 |
| 04, 69 mph | 0.36 |
| 05, 144 mph | 0.34 |
| 06, 232 mph | 0.29 |

These are different stretches of field, so this isn't a controlled motion experiment. But the collapse is enormous.

By 39 mph nearly all the fine sideways detail has disappeared.

The code explains it.

`Config.MotionBlur.Start = 4`, which means a simulated exposure of 1/60 s.

At 39 mph:

```text
Forward travel during exposure = 0.291 m
Wheat replacement progress     = 95.3%
Expected clumps already hidden = 91.4%
Blurred row opacity multiplier = 100%
```

So 03 is much further into the replacement than Claude thought, assuming the default blur profile.

The first clumps actually begin disappearing around 25.5 mph. The blurred rows start appearing around 13.4 mph and reach full opacity around 30.2 mph.

There's another important difference. The blurred Beams have `LightInfluence = 0`. The standing wheat responds to the scene lighting. The replacement wheat does not.

And the replacement rows are different plants generated separately in `cards.py`.

We are changing geometry, color response, plant distribution and sharpness simultaneously.

### What a real camera would see

I can't measure actual helmet footage at these four speeds from the supplied stills. We can calculate a plausible exposure model.

At 60 fps, use 1/120 s as the first comparison exposure for the scenery. Real action cameras can use considerably shorter or longer exposures depending on available light and settings.

| Speed | Travel in 1/120 s | Travel in current 1/60 s | Expected appearance |
|---|---:|---:|---|
| 40 mph | 0.15 m | 0.30 m | Individual heads ahead, short streaks close beside you |
| 70 mph | 0.26 m | 0.52 m | Nearby stalks merge, groups and gaps remain |
| 140 mph | 0.52 m | 1.04 m | Strong peripheral streaks, uneven field top |
| 230 mph | 0.86 m | 1.71 m | Very soft nearest stems, recognizable field structure ahead |

A real camera doesn't blur everything beside the road equally.

At 140 mph and a 1/120 s shutter, something projecting 400 pixels away from the vanishing point would travel approximately:

- 42 pixels at 5 m forward depth.
- 10 pixels at 20 m.
- 3 pixels at 80 m.

That's why the current sharp field behind a silky gold band looks strange.

We need a progression.

### My preferred Roblox approximation

1. Keep the modeled foreground at all speeds for the first test.
2. Change the plant blur calculation locally within Wheat Hills to use half the current default exposure.
3. Render the actual modeled crop surface and foreground into matching softened textures.
4. Use those textures on the underlying crop surface.
5. If thin geometry flickers, replace subsets of the finest stems with simpler, slightly wider modeled forms.
6. Only if necessary, add one low-opacity blurred layer through the inside of the wheat.

That optional layer should begin at 0% at 40 mph and reach around 25% at 140 mph, with an initial maximum of 35%.

It should be hidden behind some of the modeled plants, and it must follow the height and color variations of the field.

No six full-opacity rows.

No changes to traffic or motorcycle blur.

## Where wheat starts

I'd put wild grass in the ditch and wheat behind the fence.

A typical level section would have:

- Asphalt ending at 6.3 m from the road center.
- Gravel and dirt immediately afterward.
- Low grasses at 6.65–7.45 m.
- Fence at about 7.55 m.
- Cultivated wheat beginning around 7.8 m.

Some portions should have no fence.

Occasionally bring the wheat closer where the ditch is shallow. At a deep cut, let the exposed bank push it farther away.

Keep the existing crash boundary. Put enough visible weeds and grass around 6.9 m that the rider understands where the usable roadside ends.

---

# 2. The road

## The asphalt probably isn't the main problem

I found something important here.

The existing road scan has considerably more detail than the game is showing.

I measured the actual texture files generated by `Road/build.py` and `Speed/build_maps.py`.

### Measured texture contrast

Standard deviation of the color map's red channel, on a 0–255 scale:

| Texture | Variation |
|---|---:|
| Original asphalt | 14.00 |
| First blur level | 2.94 |
| Second blur level | 1.69 |
| Third blur level | 1.03 |

The green channel of the normal map drops from 6.29 to 1.01 at the first blur level.

**That first change removes approximately 79% of the color variation and 84% of the normal variation.**

And the current road enters its first blur level at approximately **7.5 mph** when accelerating on the default profile.

At 9 mph, picture 08 is already showing substantially softened asphalt.

The third level starts around 97 mph on that profile.

This explains a lot of the plastic appearance.

Even the stopped road needs work, but I would test the sharp material at 9 and 20 mph before replacing it.

## The dark bands

I think I've found the leading suspect.

In picture 02 the dark transitions cross the road around image rows 402, 410, 421, 437, 464 and 518.

I fitted their spacing to the perspective of a level road using the approximate camera height and field of view.

The resulting repeat interval is approximately **2.02 m**.

I checked the actual `MotoAsphalt` materials in Studio. They use regular tiling at 2 m.

The normal map also has a systematic variation in its green channel from one side of the tile to the other. Large groups of pixel rows average around 126 near one end and 129 near the other.

That looks small numerically. Under a sun only 6.5° above the horizon, a repeating change in surface direction can become very visible.

My leading diagnosis is a repeating low-frequency slope in the asphalt normal map, possibly combined with residual differences in the color or roughness maps.

The 108 m overlay is a much weaker suspect.

### One-step test

Make a temporary Wheat Hills copy of the sharp road material. Replace only its normal map with a uniform tangent-space normal of RGB **128,128,255**.

Take picture 01 again from exactly the same position.

If the bands disappear, we have isolated the normal map.

If they remain, repeat using a constant roughness map, then hide the streak overlay.

I would fix the normal generator by removing broad directional bias from both horizontal normal components with a wrapping low-pass filter, then reconstructing and normalizing the vectors.

Preserve the small stones.

Do this before spending hours finding another road material.

## What the finished road should contain

R3 and R4 are the best surface references. R5 is the best reference for what the sunlight should do to it.

The road should look maintained, old enough to show wear, mostly dry and still pleasant to ride on.

Here is my proposed material specification.

| Layer | Dimensions and frequency | Appearance | Roughness |
|---|---|---|---:|
| Aggregate | 0.004–0.018 m stones | Cool gray, irregular light and dark grains | 0.64–0.84 |
| Larger exposed stones | 0.018–0.03 m, occasional | Slightly brighter, especially near the edge | 0.54–0.72 |
| Fine surface variation | 0.08–0.35 m patches | ±4% brightness | ±0.04 |
| Tire wear | Two paths per lane, 0.25–0.45 m wide | 4–9% darker, slightly smoother | 0.48–0.62 |
| Hairline cracks | 0.003–0.012 m, groups every 12–35 m | Dark gray | 0.8–0.95 |
| Sealed cracks | 0.018–0.045 m, every 25–70 m | Irregular dark tar | 0.35–0.55 |
| Repairs | 0.4–2 m wide, 1–6 m long, every 60–150 m | 8–18% darker or lighter | 0.55–0.8 |
| Edge wear | Outer 0.15–0.5 m | Paler, dusty, broken stones | 0.8–0.92 |
| Dust | Uneven 0.05–0.35 m intrusion | Muted warm gray | 0.86–0.96 |
| Stains | 0.08–0.4 m, sparse groups | 5–15% darker | 0.45–0.75 |

All are starting art values, with metalness at zero.

Don't distribute damage evenly. Leave long clean stretches between recognizable repairs.

The visual hierarchy should be aggregate first, broad lane wear second, then occasional evidence of repair.

### Tire positions

The lane centers are at ±1.85 m.

Put tire paths approximately 0.78 m either side of each lane center.

That gives four paths centered around:

```text
-2.63 m    -1.07 m    +1.07 m    +2.63 m
```

Allow their centers to wander about 0.06–0.12 m gently over distance.

A hard straight pair of dark stripes will look artificial. The paths should often be easier to see in the reflected sunlight than in the road color.

## Which scan?

I checked these actual Poly Haven listings.

| Scan | Use |
|---|---|
| [Clean Asphalt](https://polyhaven.com/a/clean_asphalt) | Keep as the control. We already own a useful processed version. |
| [Asphalt 02](https://polyhaven.com/a/asphalt_02) | My first replacement candidate. Weathered gray aggregate, subtle cracking, 3 m source tile. |
| [Worn Asphalt](https://polyhaven.com/a/worn_asphalt) | Useful for edge wear, cracks and coarse material. Remove recognizable repeating debris. |

All three exist. These are free CC0 sources. I checked their listings, although I haven't imported and compared their full-resolution maps under this game's lighting.

### How I would assemble it

**Layer A. Small detail**

A seamless 2–3 m PBR material.

- 1024² initially.
- Color, OpenGL tangent-space normal, roughness.
- Test 2048² against 1024² from the actual seat.
- Remove distinctive repeating cracks and stains.
- Keep local aggregate contrast.

A 1024² texture across 2 m gives roughly 0.002 m per pixel. That is already enough source detail for most of the stones.

**Layer B. Lane wear and large variation**

Make a dedicated Wheat Hills overlay covering the actual 12.6 m width of the road.

Start with a 1024 × 2048 image spanning 12.6 × 30 m for the test.

For production, use several longer sections of varied wear, organized around the repeat length. Bake color and roughness variation together where supported by the selected material setup.

The existing highway damp-road technique is relevant here. Its roughness variation is already proven useful in this project.

**Layer C. Repairs and cracks**

Use separate mapped strips or small decals from an atlas. Position the recognizable features individually.

Use geometry only where the actual silhouette or profile changes.

A single 4096-pixel image covering 540 m would give 0.132 m per pixel along the road. That's useful for broad discoloration and completely inadequate for stones, paint chips or normal detail.

## At speed

For the road alone, I would test these new blur levels.

| Speed | Surface treatment |
|---|---|
| 0–20 mph | Full sharp material |
| 20–50 mph | 0.035 m directional average |
| 50–100 mph | 0.10 m |
| 100–170 mph | 0.25 m |
| Above 170 mph | 0.5 m |

Use hysteresis like the existing `pick` function.

These are artistic approximations intended to retain structure. Compare them against flicker in video.

Keep broad roughness changes and the macro wear visible at every speed.

Above 100 mph I still expect to see:

- The darker wheel paths.
- Broad patches of newer asphalt.
- Uneven reflection from the sun.
- A dirty shoulder.
- The distinction between paint and asphalt.
- Large sealed cracks passing quickly underneath.

Tiny individual stones can disappear.

## Sunlight on the asphalt

Picture 15 gets this much closer than 01.

We want a concentrated strip of light that breaks up across thousands of little surface imperfections, with much darker asphalt beside it.

The current sharp dry roughness map averages **0.802**. The blurred roughness map also averages 0.802 and contains very little variation.

That's a very dull surface.

I would test:

- General asphalt roughness around 0.70.
- Wheel paths around 0.54–0.60.
- Occasional exposed aggregate around 0.48.
- Dusty edges around 0.88.
- Roughness variation of approximately ±0.07 within the material.

Keep the current global lighting initially.

Roblox's [PBR surface maps](https://create.roblox.com/docs/art/modeling/surface-appearance) support the relevant normal and roughness controls. The resulting reflection still depends on the renderer, lighting and quality level.

A roughness picture cannot guarantee the exact Blender reflection.

### The existing fake glow

I would try to remove it.

At an eye height of 1.2 m and sun elevation of 6.5°, the ideal reflection point on a perfectly flat mirror is roughly:

```text
1.2 / tan(6.5°) = 10.5 m
```

With the current sun direction, that's approximately 10.1 m forward and 3.1 m left of the rider.

The current Beam is centered 17 m toward the sun, is 32 m long, 6 m wide, and moves with the camera.

That produces an attractive glow, but it cannot respond to individual stones or patches.

Test the new material with `SheenOn = 0`.

If Roblox cannot produce sufficient reflection, restore a much subtler supplement around 0.05–0.10 and place it closer to the calculated reflection point.

Keep the actual surface doing most of the work.

## Road markings

The existing width is good.

There is a correction to Claude's observation here. The solid lines are already boxes 0.01 m thick, with their tops 0.008 m above the asphalt. The dashed center line is a Beam.

What they're missing visually is irregularity and material response.

| Property | Proposed value |
|---|---|
| Width | Keep 0.13 m |
| Apparent paint thickness | 0.002–0.004 m |
| White | RGB 195, 192, 180 |
| Yellow | RGB 211, 155, 44 |
| Paint roughness | 0.48–0.66 |
| Small edge chips | 0.002–0.015 m |
| Missing paint | 3–8% |
| Occasional worn section | 0.3–1.5 m long |
| Major wear | More frequent along the outside white line |

Keep the solid and dashed center arrangement, including the existing 3 m dash every 12 m.

We already have worn line artwork from the highway work. Inspect and adapt that approach before making new artwork.

For optional reflectors, try small muted amber inserts roughly 0.10 × 0.075 m, excellent only when they briefly catch light. Start with one every 24 m on selected stretches. No glowing runway.

---

# 3. Where the road meets the land

Picture 09 is probably the most useful close-up in this entire package.

The problem isn't simply a missing gravel texture.

The geometry currently describes a perfect vertical asphalt boundary beside continuous smooth ground. That boundary remains readable even when almost everything else is blurred.

The six soil strips also share exactly the same cross section for the entire length of the road.

And there's a reason the high-speed dirt gets so dark.

When the road material reaches blur level three, `WheatHills.luau` blends each soil color 45% toward RGB 48,46,46 while changing to a smeared grass-ground material.

I would remove that extra darkening in the experiment and evaluate the new ground material first.

## Three cross sections

Distances are measured from the center of the road. Heights are relative to the road center, in **centimeters**, as requested.

For the first experiment, the drivable pavement remains flat. I've put optional crown heights in parentheses for a later visual mesh.

| Distance (m) | Surface | Level field (cm) | Low bank (cm) | Hill cut (cm) |
|---:|---|---:|---:|---:|
| 0.00 | Center | 0 | 0 | 0 |
| 1.85 | Lane center | 0 (−3) | 0 (−3) | 0 (−3) |
| 3.70 | White line | 0 (−6) | 0 (−6) | 0 (−6) |
| 5.80 | Outer shoulder | 0 (−10) | 0 (−10) | 0 (−10) |
| 6.30 | Paved edge | 0 (−12) | 0 (−12) | 0 (−12) |
| 6.45 | Broken gravel lip | −4 | −5 | −4 |
| 6.80 | Gravel and weeds | −10 | −16 | −13 |
| 7.15 | Shallow drainage | −18 | −30 | −25 |
| 7.55 | Fence or ditch | −14 | −45 | −32 |
| 7.80 | Field transition | −9 | −54 | −24 |
| 8.50 | Field or bank | −3 | −72 | +8 |
| 9.50 | Field | +2 | −90 | +58 |
| 11.00 | Field | +8 | −105 | +116 |
| 13.00 | Field | +15 | −110 | +168 |
| 15.00 | Field | +22 | −105 | +205 |

These are visual proposals, not road engineering specifications.

### A. Level field

```text
road                 gravel  ditch    wheat
______________________
                      \      /~~~~~~~~~~~~~~~~
                       \____/
```

Use this for the opening shot. It gives us the closest match to the wheat walls in R4.

### B. Road on a low bank

```text
road                 gravel
______________________
                      \
                       \        wheat
                        \____________________
```

Now the rider can look across the wheat tops and into the open farmland beyond.

This is important. It gives the landscape breathing room between enclosed stretches.

### C. Road cut into a hill

```text
                                     wheat
                                  /~~~~~~~~~
                               __/
                            __/
road                    ___/
______________________  /
                      \/
```

The ditch remains below the road, then the bank rises immediately.

Expose some dirt, broken stones, roots and dry grass on the steepest sections. Let cultivated wheat start above the bank.

This is the configuration that would most improve the right side of picture 12.

## Building the broken edge

**Use both a modeled strip and a texture.**

The mesh handles shape, height and shadow. The texture handles thousands of small stones, powdery dirt and fine damage.

### Mesh

Build a dedicated roadside mesh from about 5.95 m to 8.5 m from the road center.

- Cross section with 8–12 vertices.
- Longitudinal spacing of 0.25 m near eroded asphalt.
- Relax to 0.5–1.0 m in smoother sections.
- Asphalt boundary variation of ±0.02–0.06 m.
- Occasional 0.10–0.16 m chunks missing outside the usable shoulder.
- Exposed lip height of 0.015–0.055 m.
- A few deeper breaks around repairs.

Trim or cover the original perfectly straight visible boundary in that region. Adding irregular geometry beside a still-visible straight edge won't solve it.

Keep the current collision calculations and usable shoulder width.

### Texture

Give the strip a purpose-built mapped texture.

Across its width, transition through:

```text
clean asphalt
worn asphalt
stone-rich broken asphalt
loose gray gravel
dust and small stones
weeds and exposed soil
dry grass
cultivated wheat
```

The strip should have real variation along the road.

Use roughly 15–30 m per unique texture section, with at least four arrangements for production. Change the placement of major erosion and gravel deposits independently of the texture repeat.

I'd aim for recognizable edge features at least 120 m apart.

### What belongs on it

| Detail | Proposed distribution |
|---|---|
| Small gravel | 0.003–0.016 m, baked into texture |
| Loose stones | 0.02–0.055 m, scattered modeled groups |
| Larger stones | 0.06–0.10 m, occasional, outside pavement |
| Dust | Normally extends 0.04–0.20 m onto pavement |
| Gravel spills | 0.3–1.4 m long, occasional |
| Broken straw | 0.08–0.35 m, groups at grass edge |
| Low grass | 0.08–0.30 m |
| Taller roadside weeds | 0.35–0.70 m |
| Grass through cracks | Sparse, concentrated in damaged places |
| Trash | None in the first test |

The biggest mistake would be covering the entire shoulder with random detail.

A few carefully located areas of damage, with clean asphalt between them, will look more believable.

## How the sections transition

Use a shared longitudinal profile for everything.

A possible 540 m sequence:

| Position | Landscape |
|---|---|
| 0–75 m | Nearly level wheat |
| 75–115 m | Gradually rise onto bank |
| 115–195 m | Open field below road |
| 195–245 m | Return to level |
| 245–305 m | Shallow ditch and field entrance |
| 305–355 m | Ground rises on the right |
| 355–440 m | Road cut |
| 440–500 m | Bank falls away |
| 500–540 m | Return to opening profile |

Use smooth interpolation over 30–60 m. Don't change both sides simultaneously.

A right-hand cut with a left-hand valley is far more interesting than matching banks on both sides.

Make land, dirt, wheat roots, fence posts and wires sample the same profile.

---

# 4. The sky

## Claude's diagnosis is substantially right

Look at the main cloud in picture 11.

Its interior is a pale cream-orange shape. A red-purple fringe runs around its bottom. Behind that is another fairly pale area of sky.

In R1 and R9 the large dark masses supply most of the shape. The orange light catches particular edges, thinner sections and openings.

The difference is about how light passes through and around the clouds.

### Measured sky contrast

I sampled sky-only upper portions of 11, R1 and R9 using weighted RGB brightness. These are displayed image values rather than physical light measurements.

| Picture | Dark end, 5th percentile | Median | Bright end, 95th percentile |
|---|---:|---:|---:|
| 11 | 131 | 158 | 182 |
| R1 | 41 | 136 | 197 |
| R9 | 39 | 80 | 181 |

The bright clouds in 11 reach approximately the same displayed brightness as R9.

The dark cloud bodies are missing.

We don't need to make every orange highlight brighter. We need substantial dark shapes around the highlights.

### What `sky_photo.py` does

I followed the conversion.

1. It extracts the upper half of the daytime photograph.
2. It estimates cloud coverage using the red-to-blue ratio.
3. It calculates brightness relative to other clouds at a similar angular distance from the proposed sunset.
4. It maps the result through gold and pink color ramps.
5. `sky_faces.py` adds a second high-cloud image, a painted sky, atmospheric glow, sun and additional color processing.

This preserves a considerable amount of the original photograph's brightness structure.

It can't calculate which parts of a thick cloud would be illuminated by a sun newly positioned beside or behind that cloud.

The mask and color remapping can also accentuate a colored fringe around the silhouette.

That is my likely explanation for the stain-like cloud. I haven't isolated each processing stage in a fresh render.

The flaw is already visible in the raw image in 14. Roblox bloom and atmosphere aren't its original cause.

## Which approach I'd choose

**Render the sunset clouds offline in Blender with the actual sun direction. Export a static skybox.**

We already have most of the required infrastructure.

I read `clouds.py` as well. The earlier generator creates actual volumetric clouds and renders them using Cycles.

I would rebuild its cloud distribution and lighting.

The old generator has three artificial directional lights, including two relatively strong pink lights. Its principal sun is at 8° elevation, while the final scene uses 6.5°. It also spends a lot of its volume design on separate cauliflower-like formations.

We want lower, longer, more connected formations with deeper internal shadow.

### Why I prefer Blender here

- We can put the light exactly where the game expects it.
- We can shape the sky specifically around the existing rider view.
- The clouds can receive genuine directional lighting and self-shadowing.
- We can evaluate the result before uploading anything.
- In the game it's still six static images.

A real sunset panorama would be my second choice. I verified that [Industrial Sunset 02 (Pure Sky)](https://polyhaven.com/a/industrial_sunset_02_puresky) and [Industrial Sunset (Pure Sky)](https://polyhaven.com/a/industrial_sunset_puresky) are available from Poly Haven under CC0. Their listings describe softer sunset conditions. I haven't verified that the full panoramas have the exact cloud arrangement or sun elevation we want.

I would use them as lighting references or fallback skies.

I would retire the daytime-photo recoloring approach.

## Exact proposed cloud composition

Keep the sun 17° left and 6.5° above the horizon.

Use the actual camera framing. `sky_faces.py` previews a 13° downward pitch, while the configured untucked rider starts around 19° downward with a 96° vertical FOV.

That means the upper edge of the centered stopped view is only about 29° above the horizon. Very high clouds won't contribute much to the main stopped picture.

This matters considerably.

| Layer | Position above horizon | Appearance |
|---|---:|---|
| Distant fractured clouds | 2–7° | Thin dark horizontal fragments with light underneath |
| Main cloud banks | 9–22° | Large connected gray-purple bodies and orange-lit lower edges |
| Higher broken clouds | 20–36° | Soft mauve and warm gray, occasional pink |
| Fine wisps | 18–45° | Sparse connecting detail |

For the forward view:

- One substantial bank extending from approximately 5° right to 55° right.
- Another broken bank from approximately 65° left to 27° left.
- A thinner distant formation between 5° and 12° elevation.
- A clear opening around the sun with an angular radius of about 7°.
- Approximately 45–55% cloud coverage in the portion of the sky visible from the seat.
- Leave some genuine cool blue-gray sky between the clouds.

Make the main banks roughly three to six times wider than they are tall.

Start with one warm directional sun at the real angle, a cooler world fill, and no additional pink directional lights.

Some starting offline lighting values for the existing Cycles setup:

- Sun elevation 6.5°.
- Sun direction −17°.
- Sun color in linear RGB around `(1.0, 0.48, 0.18)`.
- Sun strength around 8, then bracket at 5 and 12.
- Sun angular diameter around 0.6°.
- Volume anisotropy 0.35–0.55.
- Cooler environment fill, approximately half the previous artificial fill strength.
- Render a low-sample preview before committing to the final volume bake.

Those are proposed Blender settings, not guaranteed physical exposure values.

### Target displayed colors

Use these as visual checks in the final screenshot.

| Region | Approximate RGB target |
|---|---|
| Thick cloud interior | 65, 58, 79 |
| Lighter gray side | 112, 96, 111 |
| Pink transition | 184, 110, 118 |
| Orange underside | 240, 137, 69 |
| Brightest thin edges | 255, 195, 115 |
| Open upper sky | 109, 128, 155 |
| Warm horizon opening | 247, 181, 106 |

I would allow two or three pink passages. Keep most of the picture away from pink.

The brightest edges should be on the appropriate sun-facing sides of the formations. Don't outline the entire cloud with orange.

## Skybox resolution

At 96° vertical FOV and a 1080-pixel-tall screenshot, a 1024² cube face is close to one texture sample per screen pixel around the center of the face.

A more precise comparison:

- Camera focal length at this FOV is approximately 486 pixels.
- A 1024-pixel cube face has an effective central focal length of 512 pixels.

So **1024 per face is adequate for this initial picture**, assuming the full-resolution image is actually displayed.

There is still room for improved filtering, smaller details and higher-resolution displays.

Roblox's [4K texture rendering announcement](https://devforum.roblox.com/t/4k-texture-rendering/4316229) confirms support for up to 4096² on supported streamed texture types. It lists MeshParts, SurfaceAppearance, Texture, Decal and MaterialVariant.

Sky isn't included in that list. The [Skybox documentation](https://create.roblox.com/docs/environment/skybox) doesn't specify a higher guaranteed face resolution.

I could not verify an official current maximum above 1024² specifically for Sky. Don't assume that uploading a 4096² skybox means the player receives a 4096² face.

My recommendation:

- Render an 8192-pixel-wide upper hemisphere master.
- Export six carefully filtered 1024² faces.
- Keep the master.
- Later compare 1024 and 2048 in Studio using a small resolution test pattern before committing to larger uploads.

Keep the seam check already in `sky_faces.py`.

## Should clouds move?

No, for this pass.

At motorcycle speeds, the motion of the nearby environment will dominate the shot. A stationary distant sky is convincing.

Rotating a skybox with a baked sun would also break the alignment with the light and existing glare.

### Cloud shadows on the hills

Yes, but start with baked, broad changes in sunlight across the landscape.

Use irregular areas perhaps 70–180 m across, reducing direct-looking brightness by roughly 15–30%.

Let a dark region occupy part of the right hill while a bright strip catches the field below.

This would make the sunlight feel selective and give the hills volume without adding runtime clouds.

---

# 5. The land

## What I found in the generators

There is a deeper issue here than the land texture resolution.

`land.py` creates the final ground geometry using `shape()`.

`fields.py` calculates the direction and curvature of its tractor tracks using `ground()`.

Those functions describe **different landscapes**.

`fields.py` still contains the older road offsets and a much larger hill design from the earlier concepts. Its field rows are responding to that older terrain.

Then `land.py` uses the resulting colors on the new terrain.

That means the painted rows can suggest a hill shape that doesn't exist in the actual mesh.

Additionally:

- The first 8 m beyond the asphalt are prevented from participating in the main hill formations.
- The terrain blends toward a shared cross section within 45 m of each end of every 270 m piece.
- Agricultural texture detail also blends away near those ends.
- The standing crop becomes substantially shorter between 24 and 38 m.
- The generated farmland crop mask is discarded when `land.py` calls `farmland()`.

This helps explain why 12 looks like vegetation in front of a painted brown slope.

The fields and vegetation are not being generated as one agricultural landscape.

## The three things that matter most

### 1. Land crossing the height of the road

Sometimes the wheat should be below your shoulders.

Sometimes the ground should rise beside your head.

Sometimes you should see an entire valley open on one side.

That variation is worth more than doubling the terrain texture resolution.

### 2. Fields with recognizable boundaries

In R3 and R8, one field ends and another begins.

There are patches of standing crop, shorter harvested land and boundaries that follow the slope.

Build:

- Standing golden wheat.
- Short pale stubble.
- A recently cut field.
- An occasional dark exposed strip.
- Field tracks separating them.

Keep these large. A field is often tens or hundreds of meters wide.

### 3. Overlapping silhouettes

The current distant hills tend to merge into one smooth shape.

We need a closer hill, a valley behind it and a more distant ridge.

Use clear differences in contrast and temperature.

- Near field, warm and textured.
- Middle hill, slightly cooler and less contrasty.
- Far ridge, muted blue-purple through sunset haze.

Keep the high right hill and open left side. That asymmetry is already helping.

## Filling the 38 m gap

I would extend the field visually all the way to the horizon using a shared crop-height model.

| Distance | Representation |
|---|---|
| 0–5 m | Actual modeled roadside growth |
| 5–15 m | Modeled tops and shaped crop surface |
| 15–40 m | Sparse tips, textured upper surface |
| 40–100 m | Shaped standing crop with baked directional texture |
| 100–250 m | Terrain with crop-height differences and broad harvesting patterns |
| 250 m onward | Larger field shapes, shaded slopes, woods and haze |

Generate the land, crop height and field painting using one function or one shared set of sampled data.

For each location we should know:

```text
Ground height
Ground normal
Field type
Crop height
Tractor-track mask
Sunlight variation
```

Everything else consumes that information.

### Tractor tracks

Start with:

- Paired tracks 0.3–0.5 m wide.
- Separation of about 1.8–2.2 m.
- Pairs repeated approximately every 24–30 m.
- Crop height reduced by 0.15–0.35 m in the tracks.
- Broader harvesting bands approximately 8–15 m wide.

The existing `fields.py` already has useful track and harvesting logic. Feed it the actual land height.

Give its crop mask to the vegetation generator.

Don't put standing wheat over a harvested texture.

## Three landmarks I'd add

No farm buildings or combine yet. The landscape needs to work without them.

### A. A field entrance

One interrupted fence and a gravel entrance about 5 m wide.

Two pale wheel tracks curve away through the field. A darker culvert opening sits down in the ditch.

A tree stands slightly farther back.

### B. A sheltered cut

The right side rises approximately 2–3 m above the road over a stretch of 70–120 m.

Exposed soil at the bottom. Wheat along the top. A small group of trees catches the sunset at its highest point.

The left remains open.

### C. A valley opening

The road runs along a low bank. Nearby wheat drops beneath the rider's eye level.

Reveal a harvested field with diagonal tracks, a dark group of trees and two distant ridges.

These three changes would give the player recognizable places to ride through.

They also provide a better foundation for eventual farms or a combine.

## Is the straight road now the main problem?

**It's the biggest remaining problem with the overall composition.**

It isn't the first thing I would rebuild.

A curved version of today's plastic asphalt, flat wheat wall and pale sky would still look artificial.

But once those improve, a perfectly straight, perfectly level road will become the dominant limitation. The vanishing point never moves, the horizon never opens up, and the rider never discovers what is beyond a crest.

### The options

| Approach | Difficulty | Risk | Recommendation |
|---|---|---|---|
| Keep road straight, change banks and field height | Medium | Low | Do first |
| Bend only the distant scenery relative to the rider | Medium | High visually | Avoid as a permanent solution |
| Give the road a real vertical profile | Big | Moderate | First road-shape experiment |
| Map the existing straight simulation onto a curved rendered route | Big | High | Best long-term approach to explore |
| Rewrite the simulation around a new road system | Very big | Very high | Unnecessary for this round |

### Why moving the far road sideways is dangerous

At 230 mph you're traveling approximately 103 m/s.

A fake curve beginning 150 m ahead becomes an obvious contradiction almost immediately unless every other object follows it continuously.

Things that can give it away:

- Traffic sliding sideways.
- Lane markings changing shape.
- Shadows pointing somewhere different from the road.
- The road continually straightening as you approach.
- A visible seam between nearby and distant sections.
- Wrong placement during a turn or when looking backward.

I wouldn't invest heavily in this trick.

### My preferred future solution

Keep the simulation's familiar coordinates.

- Distance along the route.
- Distance across the road.
- Rider height and heading relative to the route.

Create a shared route function that returns a position, forward direction, right direction and up direction at a given distance.

Generate the rendered road and surrounding land from that function.

Use the same mapping for traffic, markings, shadow locations, visual bike placement and camera placement.

A simplified description:

```text
world position =
    road center at distance
    + lateral offset × road right
    + height × road up
```

For the initial visual experiment:

- Gentle elevation amplitude of 2–4 m.
- Wavelengths of 540–1,080 m.
- Horizontal curve radii of roughly 1,200–2,500 m.
- Road mesh sampling every 3–6 m.
- Continuous position, direction and slope across the wrap.

Start with a vertical rise and fall, as that can be evaluated without introducing automatic sideways travel.

Real horizontal curvature has consequences for steering, speed perception and what the rider expects the lean to do. A purely visual curve can make the motorcycle appear to turn without rider input. That requires Cade's evaluation before any production implementation.

I would leave all of this outside the current test. No handling changes.

---

# 6. Direct comparisons

## 01 beside R4

| 01, Cruise | R4, reference |
|---|---|
| Smooth, dark road with repeating transverse bands | Visible irregular aggregate across the foreground |
| Wide, perfectly straight asphalt edge | Narrow, dirty transition into grass |
| Groups of plants leaning together | Distinct stems and recognizable pointed grain heads |
| Similar brown tones across the field and hills | Golden foreground against cool distant ridges |
| Constant road width leading to one fixed point | A bend exposing another part of the landscape |

The motorcycle and camera aren't the problem in this comparison.

The environment would need to look convincing even if the motorcycle were hidden.

## 05 beside R6

| 05, Cruise | R6, reference |
|---|---|
| Smooth yellow strip with a dark uniform bottom | Irregular silhouettes and broken roadside detail |
| Soft, pale, relatively even sky | Strong orange-lit cloud masses with gray shading |
| Far slope is isolated from the near field | Foreground and distance share the same lighting |
| Movement is concentrated into distinct replacement layers | Changes in sharpness feel distributed through depth |

R6 also benefits from a dark treeline. We can get a related contrast using shadowed hills and occasional woods while keeping this map open.

## 11 beside R1 and R9

| 11, Cruise | R1 and R9 |
|---|---|
| Cream-colored cloud center | Substantial dark interior |
| Colored contour around the cloud | Light concentrated on thinner sunward edges |
| One dominant rounded shape | Overlapping banks and openings |
| Similar brightness throughout | Deep shade beside luminous orange and gold |
| Weak directional structure | Cloud formations lead attention toward the light |

### The five biggest differences overall

1. **The real references have dark and bright masses.** Our sky lacks the dark half.
2. **Individual wheat heads survive against the background.** Our wheat quickly becomes a textured surface.
3. **The road has visible material variation at several scales.** Ours loses most fine variation almost immediately.
4. **The roadside is irregular in three dimensions.** Ours is a collection of parallel boundaries.
5. **The landscape changes along the route.** Our hills change, but the road's relationship to them stays largely constant.

### What Roblox will struggle to reproduce

Under the existing performance and rendering constraints:

- True exposure-based, per-pixel directional motion blur.
- Accurate light transmission through thousands of individual translucent leaves.
- The full self-shadowing and multiple scattering of a real wheat field.
- Live volumetric clouds with detailed changing light transport.
- Blender-quality microgeometry and grazing reflections across the entire road.

We can approximate those effects very effectively in a fixed sunset environment.

Realistic road geometry, convincing modeled wheat, believable field boundaries and a beautiful static sky are all achievable goals for this project.

---

# 7. What is good now?

There are several things I would protect.

- **The placement of the sun.** Low and slightly left is a good composition.
- **The opening tree.** Picture 01 is immediately better because it gives us something at a recognizable scale.
- **The dark base of the wheat.** It needs more variation, but the general direction is right.
- **The wider paved shoulder.** Cade wanted a place to stop and ride outside traffic. Preserve it.
- **The solid and dashed yellow center marking.** It establishes the two-way country road.
- **The contrast between left and right terrain.** Keep the dominant right hill and open left horizon.
- **The longer vehicle shadows.** These help establish the direction of light.
- **The warm light catching the motorcycle.** Don't increase global brightness to make the environment easier to see.
- **The moving clumps being staggered during replacement.** The particular replacement needs changing, but the idea of avoiding one obvious switch is sound.
- **The performance-conscious asset pipeline.** The current generators give us a strong base to develop from.

The entire motorcycle presentation and the other map stay exactly as Cade requested.

---

# 8. The next six steps

In order of visual improvement relative to work.

The frame-time figures are **experimental cost ceilings**, not measured predictions. The current capped result provides no proof of spare GPU capacity.

| Order | Work | Difficulty | Cost to target | Proof |
|---|---|---|---|---|
| 1 | Fix asphalt banding and early blur. Test flat normals, retain sharp surface through 20 mph, compare 0.70 roughness | Small | Within 0.2 ms of baseline | 01, 02, 08 |
| 2 | Render a new static sky with dark cloud banks, correct sun direction and 45–55% visible coverage | Medium | No additional recurring geometry, same face resolution | 01, 06, 11 |
| 3 | Build the 30 m road-edge and modeled wheat experiment | Big | Allow up to 0.8 ms additional GPU work for the first 30 m comparison | 02, 07, 09, 10 |
| 4 | Replace the wheat blur system and test a 90 m active window, approximately 192,000 wheat triangles | Medium–big | Full replacement within approximately 1.5 ms of baseline GPU work, subject to headroom | 03–06 |
| 5 | Connect crop height, field painting, banks and cuts to the same terrain generator. Add the three landmarks | Big | Initially target under 0.7 ms additional work | 01, 05, 12, 16 |
| 6 | Prototype a genuinely rolling road, starting with a 2–4 m elevation change over 540 m | Big | Initially target under 0.5 ms additional work | A continuous ride compared with R3 and R8 |

These ceilings aren't additive permission to spend several milliseconds. We must measure the available frame time after each completed replacement.

### What I would throw away

Once the replacement passes:

- The six-layer upright wheat blur system.
- The large standing wheat cutouts nearest the rider.
- The daytime photograph-to-sunset cloud conversion.
- The perfectly continuous soil strip construction.
- The additional high-speed darkening of the dirt.
- The old terrain-height calculation inside the field painting.
- The 20% artificial road glow if the new asphalt makes it unnecessary.

Keep the source files and version 128 available for rollback.

Don't delete the existing working assets before the replacements pass.

---

# 9. The 30 m experiment

This is the most important part of my answer.

**Don't rebuild the entire map yet.**

Build one ordinary stretch of countryside that would convince Cade while stopped, riding slowly and passing at speed.

## Layout

30 m long, both sides of the road.

```text
                  LEFT FIELD
   modeled wheat and textured crop surface
================================================
      weeds   fence   ditch   broken gravel
------------------------------------------------
               paved shoulder
---------------- white line --------------------
                 oncoming lane

========== solid yellow ========================
  - - - - dashed yellow - - - - - - - - - - -

                   rider lane
---------------- white line --------------------
               paved shoulder
------------------------------------------------
      broken gravel   ditch   fence   weeds
================================================
                  RIGHT FIELD
```

Keep the road straight and level.

Use the level-field cross section, with a little local variation in the ditch.

### Give it three moments

**First 10 m**

A mostly clean section of asphalt. Moderate gravel. Tall upright wheat. Slightly uneven fence.

**Middle 10 m**

One worn asphalt repair roughly 1.1 × 2.8 m. A sealed crack. More gravel in one area. A small group of wheat heads bowed over.

**Final 10 m**

The ditch becomes approximately 0.08 m deeper. Sparse olive weeds. A few dry stems at the edge. The crop height rises gently.

Every section should blend into the next.

## Geometry budget

| Component | Both sides, 30 m |
|---|---:|
| Detailed wheat | 48,000 |
| Simplified wheat | 9,600 |
| Middle tips | 4,800 |
| Far tips | 600 |
| Crop surface | 960 |
| **Wheat subtotal** | **63,960** |
| Modeled edge | Approximately 4,000–6,000 |
| Wild grass and weeds | Approximately 4,000–7,000 |
| Loose stones and debris | Approximately 1,500–3,000 |
| **Experimental total** | **Approximately 74,000–80,000** |

Exclude the unchanged bike, traffic and surrounding map from that subtotal.

## How to test performance properly

At 230 mph the rider passes 30 m in about 0.29 seconds.

That is less than 18 frames at 60 fps. You cannot establish reliable performance by riding through it once.

I want three separate tests.

### Test A. Image quality

Stop inside the fully built section.

Use the existing starting shoulder position at x = 5 m.

Capture:

- Existing rider view.
- Road surface close-up.
- Road edge close-up.
- Side view of wheat.
- A view down the field edge from approximately 1.2 m above the road.

### Test B. Geometry cost

Load one copy, then three copies end to end for the full 90 m active window.

Temporarily hold the camera where it sees the largest amount of modeled wheat.

Compare:

1. Current version 128.
2. New wheat without animation.
3. New wheat with animation.
4. New wheat with the candidate blur treatment.

Use the same bike, traffic density, graphics quality, camera and lighting.

Make sure the old wheat meshes and Beams are actually excluded from the new test region. Don't accidentally benchmark both systems drawing over each other.

### Test C. Continuous riding

Repeat the experimental sections through the active window and exercise the wrap.

Test at 9, 40, 70, 140 and 230 mph.

Warm the assets first. Test for at least 60 seconds per configuration. Then run a longer 10-minute thermal test on Cade's laptop.

Use the [Roblox MicroProfiler](https://create.roblox.com/docs/performance-optimization/microprofiler) to inspect CPU work, render work and GPU timing where available.

A 60 fps cap can hide the difference between a scene with substantial headroom and one already close to its limit.

Record frame-time percentiles, triangle and draw-call counts, texture memory, and frame spikes when sections are recycled.

## Acceptance criteria

I would continue only when these are true.

### Visual

- At 9 mph I can see individual stones in the foreground asphalt.
- The repeating two-meter bands have disappeared.
- The road edge breaks irregularly into gravel.
- Wheat looks planted in the soil.
- I can identify individual modeled grain heads.
- A sideways camera movement reveals different stems behind the first ones.
- The field looks dense without visible sheets or rows of rectangular bases.
- At 40 mph, the field is still recognizably wheat.
- At 140 mph, the field top remains uneven.
- At 230 mph, the nearest vegetation can blur heavily without becoming a separate solid barrier.
- The sunset clouds contain both dark bodies and illuminated edges.

### Performance

- Sustained 60 fps at the same quality and resolution as 128.
- Comparable capped average frame time.
- Target p99 frame time at or below 18.5 ms.
- No repeated 33 ms frame spikes during recycling.
- Ideally at least 2 ms of actual CPU and GPU headroom independently, where measurable.
- No progressive performance decline during the thermal test.
- No new console errors.
- No visible changes when crossing the 540 m wrap.

If the new wheat is too expensive, reduce the animated distance first, then simplify the interior wheat, then shorten the detailed window.

Protect the first row of modeled grain heads for as long as possible.

That's what Cade asked to see.

---

# 10. For Cade

I want the wheat beside you to be real plants.  
You'll see individual stems and heads moving in the wind.  
The road will have stones, worn paint and old repairs.  
Gravel and weeds will break up the edge.  
The sky will have heavy dark clouds lit orange underneath.  
Sometimes you'll ride above the fields and sometimes between them.  
The bike and the way it rides stay exactly the same.  
We'll prove it on a short stretch before rebuilding the map.

---

# Build brief for Claude

```text
CRUISE / SUNSET WHEAT HILLS
ASTRA ROUND 2 / FIRST BUILD ONLY

Baseline is version 128. Preserve it for rollback.

Build only the experimental 30 m road, road edge, wheat and
replacement static sky. Do not rebuild the entire map.

Keep all changes isolated to Wheat Hills. Make the experiment
reversible. Do not overwrite shared Outskirts materials.

ROAD

Keep road straight and flat.
Road width 12.6 m.
Lane centers x = ±1.85 m.
White lines x = ±3.70 m.
Asphalt edges x = ±6.30 m.
Starting position x = 5 m.
Existing crash boundaries x = ±6.90 m stay unchanged.

First isolate the repeating asphalt bands.

Clone the sharp MotoAsphalt material for Wheat Hills.
Replace only its normal with a flat RGB 128,128,255 normal.
Capture the stopped rider view.

The observed repeat is approximately 2 m.
The existing asphalt normal has repeating directional bias.

If this removes the bands, correct the original normal by
removing low-frequency directional bias using wrapping filters.
Reconstruct and normalize the remaining normal vectors.

Keep Clean Asphalt as control.
Compare Poly Haven Asphalt 02 if needed.
Free CC0 source, 3 m original tile.
Use OpenGL tangent-space normals.

Start with 1024 square PBR maps.
Test 2048 separately.
Metalness zero.

General roughness 0.70.
Wheel paths 0.54 to 0.60.
Dusty edge 0.88.
Local variation approximately ±0.07.

Wheel paths centered on x = ±1.07 and ±2.63 m.
Width 0.25 to 0.45 m.
Brightness reduction 4 to 9 percent.
Irregular center drift up to 0.12 m.

Make a separate wear overlay at 1024 × 2048 for 12.6 × 30 m.
Include wheel tracks, one 1.1 × 2.8 m repair, one irregular
sealed crack 0.018 to 0.045 m wide, and dusty edge variation.

Preserve the present road tint for the initial comparison.

Keep 0.13 m paint width.
Keep the solid and dashed yellow arrangement.
Keep 3 m dashes every 12 m.
White RGB 195,192,180.
Yellow RGB 211,155,44.
Remove 3 to 8 percent of paint irregularly.
Apparent thickness 0.002 to 0.004 m.

Test SheenOn = 0.
If the real surface cannot supply the reflection, compare
0.05 and 0.10, centered roughly 10.5 m toward the sun.

Wheat-specific asphalt blur experiment.
Sharp through 20 mph.
20 to 50 mph, 0.035 m average.
50 to 100 mph, 0.10 m.
100 to 170 mph, 0.25 m.
Above 170 mph, 0.50 m.
Preserve the separate macro wear.
Do not edit the shared blur profile or traffic blur.

ROAD EDGE

Build both sides for 30 m.
Use one continuous modeled roadside strip per side.
Begin at x = ±5.95 m.
Cover or trim the existing straight visual asphalt boundary.
End the detailed strip around x = ±8.50 m.

Cross section from road center, distance m / height m.

5.80 / 0
6.30 / 0
6.45 / -0.04
6.80 / -0.10
7.15 / -0.18
7.55 / -0.14
7.80 / -0.09
8.50 / -0.03
9.50 / +0.02
11.00 / +0.08
13.00 / +0.15
15.00 / +0.22

Sample the eroded edge every 0.25 m.
Vary its lateral position by 0.02 to 0.06 m.
Occasional missing pieces up to 0.16 m.
Expose a lip 0.015 to 0.055 m high.
Keep the usable shoulder and collision unchanged.

Bake small stones 0.003 to 0.016 m into the texture.
Model occasional loose stones 0.02 to 0.055 m.
Vary dust intrusion from 0.04 to 0.20 m.
Add sparse straw 0.08 to 0.35 m.
Wild grass 0.08 to 0.30 m.
Occasional weeds 0.35 to 0.70 m.

Put visible weeds near the current crash boundary.
Fence approximately x = ±7.55 m.
Wheat begins approximately x = ±7.80 m.

Last 10 m of test, deepen ditch locally another 0.08 m.
All plants and fence posts follow the same ground height.

Remove speed-dependent soil darkening for this comparison.
Do not replace ground with nearly black blurred grass.

WHEAT

Remove current large standing cards, nearby PNG clumps and
six blurred rows from the experimental region.

Use actual opaque modeled plants.

Distance d is measured outward from the asphalt edge.

d = 1.5 to 2.5 m.
40 modeled stalks per square meter.
20 triangles per stalk.
6 stem triangles, 4 leaf triangles, 8 head triangles,
2 tapered beard triangles.

d = 2.5 to 5 m.
8 modeled stalks per square meter.
8 triangles per stalk.

d = 5 to 15 m.
2 modeled stems or tops per square meter.
4 triangles each.

d = 15 to 40 m.
0.2 modeled tips per square meter.
2 triangles each.

Add an opaque irregular crop surface from d = 2.1 to 40 m.
Start inside the stems near ground height.
Rise to 0.85 to 1.05 m above actual field height.
Vary height by 0.05 to 0.16 m.
Bake an overhead texture from the same modeled crop.
Keep silhouettes irregular.
Approximately 80 triangles per 5 m section per side.

Plant height 1.05 to 1.38 m.
Occasional height 1.48 m.
Stem width 0.005 to 0.008 m.
Head length 0.085 to 0.125 m.
Head width 0.016 to 0.024 m.
Beards 0.045 to 0.09 m.
Leaves 0.18 to 0.34 m long.
Stem lean 3 to 12 degrees.
Head bend another 8 to 22 degrees.

65 percent upright.
22 percent gently bowed.
10 percent heavy heads.
3 percent short or damaged.

Root RGB 69,49,31.
Lower stem RGB 124,91,49.
Upper stem RGB 178,137,72.
Head RGB 204,165,97.
Beard RGB 221,188,125.
Vary individual colors approximately 12 percent.

Use 5 m sections.
Six variations initially.
Separate animated foreground and static interior.
Keep every mesh below 20,000 triangles.

Expected 5,330 wheat triangles per section per side.
Expected 63,960 wheat triangles for both sides of 30 m.
Expected 191,880 wheat triangles for the full 90 m window.

Use a fixed root and four wind groups per foreground section.
Weight the roots to stay planted.
Idle bend 4 degrees.
Movement ±1.5 degrees.
Gust additional 3 to 7 degrees.
Occasional additional 10 degrees.
Wind wavelength 7 to 16 m.
Travel 2.5 to 4 m/s.
Update near groups at 30 Hz initially, farther groups at 15 Hz.
World-position-based wind continuous through the wrap.

First performance test with animation off.
Then enable animation.

Keep modeled wheat visible at speed for the first test.
Use a Wheat-specific scenery exposure target of 1/120 s
on the current default profile.

If necessary, soften the underlying crop-surface texture
and simplify fine modeled stalks at speed.

Only if still necessary, add one internal soft layer.
0 percent at 40 mph.
25 percent at 140 mph.
Maximum 35 percent.
Keep real foreground silhouettes in front of it.
Do not recreate the six full-opacity Beam rows.

SKY

Produce a new static Blender Cycles skybox.

Use the existing clouds.py volume pipeline as a starting point.
Replace the cloud arrangement and lighting.
Retire sky_photo.py daytime luminance recoloring for this test.

Sun 17 degrees left, 6.5 degrees above horizon.
Use one directional sun.
Linear sun color 1.0,0.48,0.18.
Start strength 8 and bracket at 5 and 12.
Angular diameter 0.6 degrees.
Volume anisotropy 0.35 to 0.55.
Cooler environment fill.
Remove the two artificial pink directional lights.

Main bank begins approximately 5 degrees right and extends
to 55 degrees right.
Second broken bank from 65 degrees left to 27 degrees left.
Main banks 9 to 22 degrees elevation.
Low broken clouds 2 to 7 degrees.
High fragments 20 to 36 degrees.
Clear opening of approximately 7 degrees around sun.
Visible forward sky cloud coverage 45 to 55 percent.

Long banks three to six times wider than tall.
Dark purple-gray interiors.
Directional orange-lit undersides.
A few pink passages.
Some visible cool blue-gray open sky.

Final screenshot targets approximately:
Dark interior RGB 65,58,79.
Gray sides RGB 112,96,111.
Pink RGB 184,110,118.
Orange underside RGB 240,137,69.
Bright edge RGB 255,195,115.
Cool sky RGB 109,128,155.

Render 8192 × 2048 upper hemisphere master.
Export six filtered 1024 × 1024 faces.
Keep master and seam check.

Preview at existing 96 degree vertical FOV and approximately
19 degrees down for the stopped seat.
Also inspect the actual tucked high-speed framing.

Keep current sun direction, glare alignment and global
Lighting settings for initial comparison.
No moving clouds.
No new runtime volumetric system.

TEST

Capture matching versions of 01, 02, 07, 08, 09, 10 and 11.

Compare existing scene, new static wheat, new animated wheat,
then candidate high-speed treatment.

Load three consecutive 30 m sections to measure the complete
90 m foreground budget.

Test at 9, 40, 70, 140 and 230 mph.
Warm assets first.
60 seconds per configuration.
10 minute final thermal test.

Record CPU, GPU where available, p99 frame time, triangles,
draw calls, memory and recycling spikes.

Target sustained 60 fps.
Target p99 at or below 18.5 ms.
No recurring 33 ms spikes.
No errors, floating plants, visible card boundaries,
two-meter asphalt stripes or solid high-speed wheat barrier.

Stop after showing Cade the test stretch and new sky.
Do not convert the whole map until the test passes.

DO NOT TOUCH

Handling.
Lean.
Field of view.
Camera tuning.
Matte black bike.
Red strap.
Gloves.
Windscreen.
Traffic blur length.
Crash behavior or black screen.
Menus.
Outskirts.
Shared materials used by Outskirts.
Road curvature or elevation in this experiment.
No farms, buildings or combine yet.
No Roblox store assets.
No real-world names, branding or logos.
```