Astra's answer to [[Astra Pitch]], 2026-12-24. Start page: [[START HERE - Motorcycle Prototype]]. Nothing built yet, waiting for Cade's OK.

---

# Sunset Wheat Hills
* A new scene for Cruise, by Astra *

Cade, I like this idea more than the original Afterglow plan. Afterglow was a lighting change that would make our highway look beautiful. This could give Cruise a second place that people actually remember.

I want it to feel like you've been riding all afternoon, you're miles from the nearest town, and you've got about fifteen minutes of daylight left.

There's one thing I would push back on immediately. **Don't take our existing map, remove the trees and paint the grass yellow.** We tried something close to that in the first roadside experiment. It'll look like a highway through an empty field.

The hills are the whole scene.

## 1. What you see from the bike

Looking at photo 6, we've already got a really good composition. The black cockpit takes up the bottom, the road pulls your eye straight ahead, and there's a huge amount of sky. The biggest opportunity is that brown slope to the right of the bridge. Imagine it continuing up into an enormous golden hill, with curved harvesting lines running across it and sunlight catching the top.

I'd build the landscape in three layers.

| Distance | Right side | Left side |
|---|---|---|
| **Near, 0–30 m** | Zinc guardrail, sun-bleached grass, shallow drainage ditch, occasional wooden fence posts and tall weeds. | Existing concrete divider, opposing traffic, dry grass beyond the other carriageway. |
| **Middle, 30–250 m** | Big rolling wheat fields. Sometimes they rise above you, sometimes they fall away into a valley. Tractor tracks, harvested patches, occasional hay bales. | Broader, more distant hills. A little farm tucked into a hollow, grain silos, a handful of trees around the buildings. |
| **Far, 250–900 m and beyond** | Overlapping golden ridges fading into dusty peach and lavender. | Lower ridges against the sun, occasional distant wind turbines and a thin silhouette of farmland. |

The right side does more of the work because you can actually see the ground there. The divider hides a lot of the left side, so I'd spend the left-side detail higher up the hills.

**Don't make both sides equally hilly at the same time.** One side rises while the other opens up. Sometimes you ride through a shallow cutting with wheat above your head. Then suddenly you can see across an entire valley.

That change in scale will make a perfectly straight road feel like it's going somewhere.

## 2. The sunset

I'd keep the sky direction from [[Astra Answer 4]], with a few changes.

Put the sun **about 5° above the horizon and 12–15° left of straight ahead.** Close enough to appear in a vertical phone clip, far enough off the road that you can still see the cars you're approaching.

I'd try the same Poly Haven *Qwantani Sunset (Pure Sky)* photograph we picked for Afterglow. Keep a washed blue sky overhead, long peach-colored clouds, and a bright yellow-white area around the sun. Match the actual lighting direction to the photograph.

The palette I'd aim for:

- **Sunlit wheat** in honey gold and pale straw.
- **Shaded wheat** in muted brown and dusty olive.
- **Distant hills** in faded mauve.
- **Asphalt** in warm charcoal.
- **Bike** still almost completely black.

This is where I'd change my original Afterglow plan. I wanted damp asphalt reflecting a burning sunset. For this scene I'd go dry. It's harvest season, the grass is brittle and there's dust hanging over the fields.

The road gets a soft golden sheen at a grazing angle. The white lines catch the light. Cars throw long shadows back toward you. Their roofs, windows and upper edges pick up the bright sky, while their backs stay relatively dark. Red taillights still stand out.

On the bike, I want a little gold on the fork adjusters, the chrome center nut, the upper edge of the windscreen and the seams of the gloves. Keep the tank's soft shine that Cade picked.

Passing under the bridge should be gorgeous. For a fraction of a second the warm highlights disappear, the cockpit goes dark, and then you come out into all that gold again.

I'd hold the sunset at its best moment throughout the ride. We can experiment with a moving sun later.

## 3. How to make the wheat look real

The most important reference detail to capture is **the way farming follows the shape of the land.**

Huge curved bands run around hillsides. Tractor wheels leave pairs of darker lines. A field that's already been harvested is lighter and shorter than the standing wheat next to it. Sometimes there's a dark strip of exposed soil following the boundary between two farms.

Those patterns tell your brain what you're looking at, even when you're doing 250 mph.

I'd build it like this.

**The hills.** Make broad, smooth landscape meshes in Blender. Start with hills roughly 15–45 m tall and 150–400 m across, with a few larger distant ridges. Give them long uneven shoulders and shallow folds. Avoid evenly spaced round bumps. Remember the trapezoid problem we had with the bridge hill.

**The fields.** Make our own large field textures with the curved harvest patterns, subtle color differences and wheel tracks baked in. Add a smaller repeating wheat texture for surface detail. The big patterns need to follow the hills, and individual fields should have different orientations.

**The actual wheat.** Only build recognizable standing wheat where the rider can see its silhouette. A few overlapping strips of wheat heads along a nearby field edge, occasional clumps behind the fence and some broken-up standing crop along a crest. Reuse our existing speed-blur approach where appropriate.

I wouldn't spend a single frame animating millions of individual stalks. At 270 mph you're travelling 121 meters every second. The rider will see the shape and color of the field long before they see a stalk.

**The horizon.** Replace the existing distant forest pictures with several overlapping, inexpensive ridge meshes. The furthest ones should be so soft and pale that you barely notice where they meet the sky.

## 4. Hiding the repeat

This is the biggest technical problem.

I looked at `Speed/Land.luau`. Our existing hills repeat every 540 m, just like the pavement. The forest currently hides a lot of that.

At 270 mph, a 540 m landscape repeats every **4.5 seconds**. And with 900 m of visibility, you could see the same distinctive hill twice in one picture.

I'd keep the road loop exactly as it is and give the landscape its own sequence.

- Build six to eight different 540 m landscape sections with compatible ends.
- Give each side its own sequence so the same hills aren't always paired together.
- Mix broad valleys, close hills, open farms and shallow cuttings.
- Let some field patterns continue across section boundaries.
- Use the same lap-tracking idea we're already using for bridges and signs. Assign the scenery before it becomes visible and keep it consistent if the rider turns around.

Only keep the nearby sections loaded. Reuse the landscape pieces and move them as the road wraps.

The far ridges should change much more slowly than the fields beside you. That's what gives the place its enormous scale.

## 5. What stays and what goes

| Keep | Remove for this scene | Add |
|---|---|---|
| Current highway and white paint | Dense fir forests | Rolling farmland |
| Gray divider and zinc rails | Blue-gray fog banks | Warm distant haze |
| Clean bridge with baked shade | Wet-looking road patches | Dry asphalt treatment |
| Existing traffic and handling | Frequent electrical pylons | Farm buildings and grain silos |
| Current cockpit and camera | Continuous dark tree horizon | Layered distant hills |
| Fictional green highway signs | Repeating turbine groups | Occasional rural landmarks |

I'd keep the existing cloudy map completely intact as **Outskirts**. Sunset Wheat Hills becomes another choice under Ride, using the same nighttime title screen.

## 6. Give it a little life

My favorite idea for this scene is a **combine harvester working its way across a distant hillside, trailing a long cloud of golden dust.**

You see it for a few seconds as you approach. The sun shines through the dust. Then the hill hides it.

That's the kind of detail someone notices on their third ride and records on their fourth.

A few other things I'd scatter very sparingly:

- A faded red barn with a silver roof and three grain silos.
- Round hay bales casting ridiculously long shadows across a cut field.
- A narrow dirt track winding up a hill.
- A group of tall trees around a farmhouse, with nothing else growing nearby.
- A small flock of birds crossing the bright part of the sky.
- An occasional distant wind farm silhouetted against the sunset.

Most of the time, let the land be empty. That's part of the appeal.

## 7. What would make it look fake?

- **Bright yellow everywhere.** Real farmland has dozens of shades of brown, gold, green and gray.
- **Perfect grassy hills with a wheat texture.** The field boundaries and harvesting patterns are essential.
- **A giant orange filter.** Keep cool shadows, a blue upper sky and a black motorcycle.
- **Farms every few hundred meters.** You'll recognize the same barn immediately.
- **Sharp wheat flickering past the camera.** Soften the fine detail at speed, just like we had to do with the road.
- **A sun that does nothing to the world.** The light needs to touch the cars, bridge, rail and bike.
- **Hills that all stop at the same distance.** The overlapping horizon is what makes it feel endless.

## 8. What I'd build first

I'd give Cade three things to judge before building the entire scene.

**First, the money shot.** Make one rider's-eye view in Blender using our existing highway and bike. One enormous wheat hill on the right, an open valley on the left, a little silver grain silo in the distance and the new sky. No animated wheat, no elaborate farm assets. Get the scale, color and light right.

**Second, a playable stretch.** Put three different landscape sections into the game, with the actual sunset lighting, dry road, current traffic and one bridge. Ride it at 150 and 270 mph. Record a ten-second clip and crop it vertically. The golden hills should still be unmistakable.

**Third, performance and repetition.** Ride for two minutes with normal traffic and compare against the current map on Cade's laptop. Our last recorded result was 16.7 ms average and 17.5 ms for the worst 1% of frames. That's the target to protect. Check the landscape changes especially. Add the farms, dust and moving details only once the base scene holds up.

---

**The shot I'd want for the first Cruise trailer:** You're tucked behind a dark truck, climbing through the gears. You lean out to pass it just as you clear the bridge. The entire valley opens up, sunlight hits the cockpit, and there's a combine throwing dust across a golden hillside.

Same bike. Same highway. Completely different feeling.

That's the scene I'd build next.

*I reviewed both photos, including photo 6 with the comma in its filename, the project notes, the existing landscape code and the Afterglow plan. The proposed dimensions and lighting are starting points to test. No files or Studio content changed.*
