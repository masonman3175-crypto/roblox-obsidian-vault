# Astra Prompt - full look audit: lighting, motion, map, arms, puddles

How to use it: attach the 9 pictures in this folder (A to I). Then add 2 or 3 screenshots from the Limitless video named "REFERENCE", with at least one that shows the puddles or wet road. Paste everything under the line.

---

You are a picky lighting artist, environment art director and motion/camera expert. You know what real helmet cam footage looks like, and you know what Roblox can and can't do.

I'm making a first person motorcycle game in Roblox. The goal is that a clip could pass for real helmet cam footage of someone flying down a highway. Reference: the Limitless trailer, https://www.youtube.com/watch?v=fjlrlKsKzKY

Something still looks off. I want a full audit of what we have right now, then a plan. **I think lighting is the biggest problem, so start there and tell me if I'm wrong.**

## What I said after riding it

- "I think it's the lighting that's, like, throwing me off right now."
- "The motion blur doesn't look real because while your screen is shaking around, the actual bike and your hands in front of you don't blur at all." (Claude just added a first try at this, see below.)
- "The hands just going, like, straight down doesn't look really real."
- "Still got kind of the same issue of there being a row of trees, except now there's a couple different rows and then the background row."
- "I'm not seeing the street signs or the highway or whatever."
- "Little puddle things, like in the references, those puddles you see right after rain happens. It looks pretty cool, especially with these overcast clouds."

## The pictures

Every picture has a number on it. Use the numbers when you point at something.

- 1 to 15 are the real game in Roblox, right now.
  - 1, 2, 3: rider view at 0, 134 and 300 mph
  - 4, 5: hard left and hard right at 100 mph
  - 6, 7: looking out to the left and right while stopped. The tilt comes from the test camera, ignore it.
  - 8, 9: from above. In 8 the trees look flat because they are flat pictures that turn to face the camera. Ignore that part, but do judge the layout.
  - 10, 11: roadside and road surface up close
  - 12, 13, 14: the bike and arms from outside. The player never sees this. The missing body is normal. Use them to judge the arm pose and how the bike sits on the road.
  - 15: zoomed far down the road
- 16 to 21 are Blender renders of the 600 m highway you already approved, with the woods, sign, bridge, bank, fences and turbines. **It is not in the game yet.** The game only has a simple repeating test stretch we made to try motion blur. That's why there are no signs.
- REFERENCE pictures are from the trailer. That is the target.

Open and look at every picture before you answer. If you can't see one, or can't open the video, say so. Don't guess from the file names. Still pictures can't show flicker or shake, so say when something needs a video.

## What is in the game now

**Lighting (exact Roblox settings).** LightingStyle Realistic. Brightness 1.75. ClockTime 13. Ambient RGB 25,27,31. OutdoorAmbient RGB 65,69,76. ExposureCompensation -0.2. EnvironmentDiffuseScale 0.8, EnvironmentSpecularScale 1. ShadowSoftness 0.85. Atmosphere: Density 0.3, Haze 1, Glare 0, Offset 0, Color RGB 184,188,196, Decay RGB 140,145,154. ColorCorrection: Contrast 0.04, Saturation -0.08, Tint RGB 234,245,255. The sky is one dark overcast photo. No Bloom, no SunRays, no clouds.

**Things Claude noticed in these pictures. Check them, don't just agree:**
- The bike has no visible shadow or dark patch under it (12, 13), so it looks like it floats. Its biggest parts are set to cast shadows, but none shows. The road, grass and trees are set to cast none.
- The bike and arms are almost pure black and lose their shape (12, 13, 14).
- Everything is tinted blue. The white lines look light blue.
- There's a dark flat band where the sky meets the land (9, 15).
- The grass is one repeating texture with a visible pattern (8, 9), and the banks are perfectly straight.
- The trees look like separate cutouts on bare ground instead of the edge of a forest (6, 9, 10).

**Motion blur.** Roblox has no real motion blur and no custom shaders. So: the road, grass, wall and trees swap to pictures that were smeared ahead of time, and posts and lane dashes stretch and fade. The amount follows real speed, turning and head movement, for a camera shutter of 1/60 second. New today: when your head shakes compared to the bike, the bike and hands go soft using Roblox's DepthOfField near blur (3 shows it). It is soft in all directions, not streaky, and it can't blur things farther away by direction. It costs about 1 ms of script time a frame and runs at 60 fps on my PC.

**Camera.** Up-down view 72 degrees, up to 15 more at 300 mph. Eye 1.27 m above the road, 1.11 m tucked, looking down 19 degrees (6 tucked). Head shake comes from road bumps, wind gusts and engine buzz. It's now 40% calmer when going straight than when leaning.

**Arms.** A detailed glove and sleeve model. The hands are locked to the grips, and elbows and shoulders are worked out from there. Shoulders are 1.075 m above the road and 0.16 m behind the middle of the bike. Elbows point out by 0.18, where 0 is straight down and 1 is 45 degrees out.

**Test road.** Two sides with 3 lanes each, a concrete wall in the middle, a guardrail, grass banks 2.4 and 4.8 m high, flat and perfectly straight, repeating every 540 m.

## What I need from you

**1. Lighting.** Compare 1, 2 and 3 with the REFERENCE pictures. List what is wrong from biggest to smallest. Then give two full sets of exact Roblox settings to try, one safe and one bold. Cover: brightness and exposure, blue tint, contrast, haze with distance, the dark band at the horizon, how to put a believable soft shadow under a moving bike on an overcast day, and how to make a flat black bike and black gloves show their shape **without making them glossy**. I already decided on flat black.

**2. What gives it away in motion.** Rank the reasons it doesn't feel like real footage: blur, shake, camera height, view width, lens, hands, light, or something else. Is the bike and hand blur the right idea? How strong should it be at 100, 200 and 300 mph? Should the hands blur more than the dash? Would a real helmet cam at 1/60 shutter blur them at all? If a cheap trick would beat what we have, describe it in enough detail to build.

**3. Arms.** Look at 1, 2, 3, 13 and 14. Why do they look like they hang straight down? Tell me where the elbows and shoulders of a real sport bike rider sit, sitting up and tucked, in centimeters from the grips. Say what the rider would actually see in this view.

**4. The map.** We have two choices: put the approved Blender highway (16 to 21) in the game, or fix the test road first. Pick one. Then say what still looks fake in 16 to 21, so we fix it before moving it over. How do we stop trees reading as "rows"? Give real spacing, depth and layers for a forest edge. Say what to put along each 100 m, including where the signs go.

**5. Puddles and wet road.** I want it to look like the rain just stopped. Where does water really sit on a highway like this (wheel tracks, shoulder edge, low spots, joints)? How big, how often, and how much of the road should be damp versus standing water? How should it look from the rider's eyes at 0, 100 and 300 mph, and how should it blur? As far as we know Roblox materials can only reflect the sky picture and not nearby objects, so tell me how to make it convincing with that. Also cover spray, wet tire marks, drops on the windscreen and wet guardrails, and say which are worth it. Riding stays the same for now, no slipping.

**6. Order.** Put all of this in order by how much realism each one buys for the work. Tell me what to skip.

## Limits

- 60 fps in Roblox. 20,000 triangles per mesh at most. Materials take color, normal, roughness and metalness maps, no depth maps. No custom shaders, no real motion blur.
- Don't invent Roblox settings or features. If you aren't sure one exists or how it acts, mark it "check this".
- 1 stud is 0.28 m in our game. Answer in meters and centimeters.
- Keep: the bike model, flat black, tinted windscreen, small lit dash, chrome bits, NOT REAL strap, black gloves, and the way the bike handles.
- No traffic, crashes, menus or new bikes yet.
- No real place names, road names, brands or logos. Free to use assets only.
- Don't tell me to switch engines.

Be blunt. Separate what you can see in the pictures from what you're guessing. End with one prompt I can paste straight to Claude, who builds the game. It should cover only the first milestone, with exact numbers, how to test it, and where to stop and show me.
