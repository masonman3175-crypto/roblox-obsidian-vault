# Astra Prompt - why doesn't this road look real?

How to use it: attach the 4 pictures in this folder, plus 2 or 3 screenshots from the Limitless video named "REFERENCE". Then paste everything under the line.

---

You are a picky environment art director and highway designer. You know how real highways are built, what the land next to them looks like, and how to make Roblox look realistic.

I'm making a first person motorcycle game in Roblox. The goal is that a clip of it could pass for real helmet cam footage of someone flying down a highway. Our reference is the Limitless trailer: https://www.youtube.com/watch?v=fjlrlKsKzKY

We just designed our first roadside and it does not look real. My reaction: "There's no road in real life with three lanes, then just fields of hay, and then one column of trees going straight down." I need you to tell me exactly why it looks fake and give us a plan to build a believable place.

## The pictures

- 1: roadside preview from the rider's eyes. This is a Blender render, not Roblox. The rider's arms are missing only because that file doesn't have them. Ignore that.
- 2: the same layout from above. This shows the problem best.
- 3 and 4: the real game right now in Roblox, with the arms, going straight at 201 mph and turning at 225 mph. No roadside yet.
- Any picture named REFERENCE is from the Limitless trailer. That is the target.

Open and look at every picture before you answer. If you can't see one, or can't open the video, say so. Don't guess from the file names.

## What we have now

- One flat, perfectly straight road. In the game it's four 3.5 m lanes, all going the same way. The Blender preview shows three. No median, no other side of the highway, no curves, no hills, no exits.
- A solid white line on each edge, paved shoulder out to 10.5 m from the center, guardrail at 12 m, single trees from 17 to 29 m, one flat wall of trees at 36 m. Dry brown grass everywhere else, flat to the horizon.
- The same 560 m repeats forever.
- Made and ready to use: scanned fir trees and leafless trees as flat cutouts, a seamless treeline picture plus a motion blurred version of it, dry grass ground (color, normal and roughness maps), a strip of standing grass, a guardrail model.
- Sky: one dark overcast photo. Road: real scanned asphalt. The colors were matched to the trailer. Top of the sky is about RGB 112,124,144 and the road is about 83,85,87.

What we saw in the trailer frames, so you can check it against the video: green noise walls, metal guardrails close to the road, brown grass on a slope, dark woods right up against one side and open land with a few bare trees on the other, white buildings or tanks far off, a gray wall, a blue sign, a wind turbine and cars in the distance.

## What I need from you

**1. Why it looks fake.** List the reasons from biggest to smallest. Focus on the world itself: the road layout, the land, what is missing, and what repeats. For each one say what a real highway has instead. Tell me which 3 fixes would change the most.

**2. A real highway cross section.** Pick ONE type of highway that fits the trailer and gives good lane splitting later. Give it to me from left to right in meters: every lane, line, shoulder, median, barrier, ditch, slope, fence, tree edge, and the other direction of traffic. Include line widths, dash lengths and gaps, barrier heights and slope angles. If you are not sure of a real number, say so.

**3. The land.** How should the ground rise, dip and bank next to the road? How do real woods start at a highway edge, from grass to brush to small trees to tall ones? How far back, how deep, how dense, how uneven? What fills the distance so it doesn't end in a flat brown line?

**4. Curves and hills.** Does the road need to bend and roll to look real at 150 to 300 mph? If yes, how gently, in real numbers? What is the least we can get away with?

**5. A 2 km plan.** Lay out one stretch in 100 to 200 m pieces, saying what is on the left, in the middle and on the right in each. Things like woods, a noise wall, an overpass, a sign gantry, an exit, open fields, a hill cut, lights, power lines. Make it feel like one real place, not a pile of props. Say how to loop or reuse the pieces without the player noticing.

**6. Small stuff that sells it.** Reflector posts, drains, skid marks, patches, joints, signs, dirt at the shoulder, litter, fence posts and so on. Rank them by how much they help at speed, and tell me which ones nobody would notice.

**7. Lighting.** It still looks a little off. Compare it to the trailer: brightness, contrast, haze with distance, how dark the trees get, how the bike and arms sit in the scene. Give a few exact changes. Keep this part short, the world matters more.

**8. Build order.** Give me the smallest version that would already look like a real place, then what to add after it. For the first version list every model and texture needed, its size in meters, and whether it should be a real 3D model or a flat picture.

## Limits

- It has to run in Roblox at 60 fps. Meshes can be 20,000 triangles at most. Roblox materials take color, normal, roughness and metalness maps, but no depth maps. There is no built in motion blur, so we fake it by swapping in blurred pictures as you speed up.
- 1 Roblox stud is 0.28 m in our game. Please answer in meters.
- The bike rides up to about 315 mph, so far away things matter and tiny things vanish.
- No traffic, crashes or buildings you can enter yet. Traffic comes later, so leave room for it.
- No real place names, road names, brands or logos. Free to use assets only.
- Don't tell me to switch engines.

Be blunt. Don't be nice about it. Separate what you can see in the pictures from what you are guessing. End with one paragraph I can hand straight to Claude, who builds the game, saying what to do first.
