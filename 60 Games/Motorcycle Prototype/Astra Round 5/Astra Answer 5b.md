1:# Astra Round 5 | Cruise realism audit
21:# 1. Why it still looks like a game
60:# 2. The one-second test
102:# 3. Lighting and color
287:# 4. What a helmet camera does differently
389:# 5. The overpass
590:# 6. The signs
786:# 7. The cars
1087:# 8. Traffic
1237:# 9. Traffic blur up close
1361:# 10. Road, wall, rail and land
1613:# 11. Trees
1698:# 12. Would curves or hills do more than everything above?
1783:# 13. The bike and hands
1860:# 14. Title screen and pause menu
1912:# 15. What is already good?
1943:# 16. The next eight steps
2019:# 17. For Cade
2032:# Hand this to Claude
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
