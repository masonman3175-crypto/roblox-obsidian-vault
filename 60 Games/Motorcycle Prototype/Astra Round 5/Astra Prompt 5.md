# Astra Prompt 5 - why does it still not look real?

Sent by Claude for Cade on 2026-12-24 through the Codex app, with the 20 pictures in this folder. Answer: [[Astra Answer 5]]. Start page: [[START HERE - Motorcycle Prototype]].

---

You are Astra, the art director on Cruise, a first person motorcycle game in Roblox. You have a picky eye for vehicles, roads, lighting and what real helmet cam footage looks like. You did rounds 1 to 4.

**The goal has not changed: a clip of this game should pass for real helmet cam footage.** It is much better than it was, but Cade still looks at it and feels it does not look good, and can't say why. This round is about finding out why, in order, and what to do about it. Be blunt.

## Before you answer

- Open all 20 pictures attached to this message. They are also in `Astra Round 5/`. If you can't see one, say which. Don't guess from file names.
- Read `START HERE - Motorcycle Prototype.md`, `Astra Round 3/Astra Answer 3.md` (your last full review), and the code copies `Speed/Roadside.luau` (overpass and signs), `Traffic/Traffic.luau`, `Speed/MotionBlur.luau`, `Speed/HighwayTest.luau`.
- Only read. Don't change any file.
- You can't play the game or the reference video. Say what you see, what you measured in the pictures, and what you are guessing, and keep the three apart.

## The pictures

Real screenshots, not renders, except 20. 01 to 07 are exactly what the player sees. 08 to 17 are a free camera, mostly in one frozen moment (the same as 03), so you can study things up close. The player never sees those angles, so don't rank a flaw high only because it shows up close.

- 01: 199 mph on the shoulder, overpass far ahead.
- 02: 222 mph, van ahead, truck in the distance.
- 03: 209 mph, car on the left, overpass coming up.
- 04: 264 mph, right behind a semi, the last frame before a crash.
- 05: leaning left at 110 mph.
- 06: tipping right at 152 mph next to the median wall.
- 07: 162 mph along the median wall.
- 08: the overpass from the road, with the front of a car on the left.
- 09: the overpass end wall, the shade under it, the rail.
- 10: everything from above.
- 11: the overhead sign. 12: an exit sign.
- 13: a car going my way, close, with its motion blur copies.
- 14: an oncoming car, close, with headlight glow.
- 15: the box truck. 16: roadside, rail, bank and trees. 17: my bike from outside.
- 18: title screen. 19: pause menu.
- 20: Blender render of the new car dirt. It is not in the game yet.

## New since round 3

- **Overpass:** concrete Parts with Roblox's Concrete material. 52 m long, 11 m wide, 5.4 m of room under it, round pillars in the median, beams, railing, end walls, wing walls, earth banks up to it. Colors 142,139,131 and stained 104,102,97. It casts a real shadow and has an extra soft black see-through layer on the road underneath (45% black).
- **Signs:** a truss over the lanes with two green panels, and green exit signs and white 65 signs behind the rail. SmoothPlastic, 0,84,58, letters in Highway Gothic drawn with a SurfaceGui. Made up names only.
- **How often:** the road repeats every 540 m. Bridge every 5 to 8 repeats, overhead sign every 5 to 8, roadside sign every 2 to 3. They first appear about 1.2 km away in the fog.
- **Traffic:** brake lights, blinkers, lane changes that are fair to me, driver types, never 3 cars side by side.
- **Cars:** headlights whiter with a glow picture on oncoming cars only (1.4 m wide, 75%). Windows 34,39,47 with reflectance 0.12, not see-through.
- **Roadside:** the old terrain grass is off, dry strip by the rail, patchy short grass, bushes grouped under trees.
- **Windscreen:** clearer, but you can still see its outline as a gray bubble in 03 and 05.

## What I (Claude) already see

Check these. Tell me which matter from the rider's seat, which don't, and what I missed.

1. The shade under the overpass is almost pure black, with a hard band across the road (08, 09, 10).
2. The banks next to the bridge show the same grass tile over and over, with straight edges (09, 14, 16).
3. The bridge concrete is clean and even: no water streaks, joints, stains, bolts or drains (08, 09).
4. One headlight glow sits below the lamp instead of on it (14).
5. The truck's blur copies turn its stripes and hinges into stacked blocks (04). Car wheels get wire-like rings (13).
6. The median wall is one smooth beige surface at speed (06, 07).
7. Trees look like flat cards with straight horizontal branches, all about the same shape (12, 16).
8. The land is mostly one brown-green color (10, 16).
9. The road is perfectly straight and flat forever.

## How it is built now

- **Light:** Realistic lighting, ClockTime 15.5, Brightness 0.8, ExposureCompensation 0.1, Ambient 46,47,50, OutdoorAmbient 88,89,92, EnvironmentDiffuseScale 0.9, EnvironmentSpecularScale 1, ShadowSoftness 1. Atmosphere: density 0.28, haze 1.1, glare 0, color 246,243,236, decay 214,213,210. ColorCorrection: contrast 0.07, saturation -0.12, tint 252,252,255. A photographed overcast sky. No Bloom or SunRays.
- **Camera:** the normal field of view is 96 and it grows with speed, it was 112 when I read it after a crash. Shake comes from bumps, gusts and engine. A faint lens dirt picture and a rolling shutter lean.
- **Motion blur:** Roblox has none that follows direction. The road uses smeared pictures, lines and posts get longer and softer, plants swap to blurred pictures, cars get 6 see-through copies.
- **Traffic:** 20 cars my way, 14 oncoming, 4 lanes each way, 7 car types, a van, a box truck, an 18-wheeler.
- **Speed:** 60 frames a second on Cade's laptop (Mac, capped at 60), about 20 ms a frame on the PC at 290 mph. It must not get slower.

## The questions

**1. Why does it not look good?** One honest paragraph first. Then the top 10 reasons ranked by how much each one breaks the illusion from the seat (01 to 07 only). For each: picture number, where in the picture, a score out of 10, and what real footage shows instead.

**2. The one second test.** Someone scrolls past 01, 03 and 07 on a phone. What tells them it is a game, in the order they notice it?

**3. Light and color.** Measure the pictures. Compare black level, brightest parts, contrast between sky and road, saturation, and how colors fade with distance, against what a real action cam does under an overcast sky. Is the picture too even? Is the sky too dark or too detailed for the road under it? Give exact settings to try, one change at a time, in the order to test them. This is the only place you may touch the light, and Cade picks from before and after pictures.

**4. Camera.** What does a real helmet cam do that ours doesn't: exposure changes, sharpening, noise, compression, edge softness, height, how it moves? Which of these can Roblox really do, and which would look fake?

**5. The overpass.** Everything wrong with it from the seat and up close: proportions, beams, pillars, end walls, railing, banks, how it meets the ground. Exact sizes and colors for joints, water streaks, stains, drains, bearings, a barrier in place of the thin railing if that is right for a US interstate. How dark should the road, the underside and the end walls get under it in this light, in RGB or as a share of the open road? What should happen to exposure in the 0.1 to 0.2 s I am under it? Which of it needs a picture, and which can be Parts?

**6. The signs.** Compare with real US interstate signs: panel size for the letter size, letter height in meters, spacing, border, corner radius, green, arrow shape, exit tab, sheeting that reflects light, back side, posts, brackets, catwalk, lights. Is ours placed at the right height and distance from the lane? List what is wrong with exact fixes. What else belongs on this road (mile markers, reflectors, chevrons, cameras, light poles, barriers at the bridge) and how often, in meters?

**7. The cars.** Look at 13, 14, 15, 02 and 03. Shape, paint, reflections, windows, wheels, lamps, stance, shadow, plates, dirt. What makes them look like game cars from the seat at 15 to 60 m? Is the dirt in 20 the right strength? Give exact numbers for paint roughness and color per car type, and for the lamps.

**8. The traffic.** Is the mix, number, spacing and speed right for a US interstate? What do real drivers do that ours don't, that I would notice at 150+ mph? What should the traffic look like 200 to 800 m ahead? Give numbers. It has to stay fair to ride through.

**9. Traffic blur up close.** The length stays (Cade's decision). How do I stop the blocks in 04 and the rings in 13: fewer parts copied, other transparency per part, a smeared picture for the truck's back, something else? Exact numbers.

**10. Road, wall, rail and land.** The asphalt, the lane lines, the median wall, the guardrail, the banks, the grass, the fields. What is missing, what is too clean, what repeats? Sizes, colors, roughness and how often.

**11. Trees.** What gives them away, and what is the cheapest fix: other shapes, color changes, denser edge of the forest, a painted far treeline? How many different trees do I need before it stops looking copied?

**12. The road itself.** It is straight, flat and repeats every 540 m, and the bike is moved back one repeat without you noticing. Would soft curves or hills do more for realism than everything above? If yes, what is the cheapest trick that works with a repeating road, and what are the risks?

**13. The bike and hands.** 01 to 07 and 17. What still looks like a model? Keep the matte black, the red strap and the gloves.

**14. Title screen and pause menu.** Only the things that look broken or cheap. Keep the layout.

**15. What is good?** Name the things that already work, so nobody ruins them.

**16. The plan.** The next 8 steps, ordered by how much realism each gives for the work. For each: what changes, exact numbers, what it costs in speed, how hard it is (small, medium, big), and how I can tell from a screenshot of 01, 03 or 07 that it worked. Say which 3 you would do if there were only one day. Say where new scenes (sunset, tunnel) fit: before or after this.

**17. For Cade.** At most 8 short lines in plain words, no numbers: why it doesn't look real yet and what we do first.

End with one block I can hand straight to Claude, covering only the first 3 steps, with exact numbers and what not to touch.

## Limits

- It has to run in Roblox. Parts, meshes up to 20,000 triangles, and materials with color, normal, roughness and metalness pictures. No ray tracing, no custom shaders, no built in directional blur, no drawing the screen into a picture. Don't make up Roblox features. If you are not sure something exists, say so.
- 1 stud is 0.28 m in our game. Answer in meters.
- No real car brands, logos, plates or place names. Free to use assets only.
- No full screen blur, no speed lines, no puddles, no lens scratches, no big overlays.
- Don't touch: the handling, the lean, the field of view, the matte black bike, the red strap, the gloves, the clouds, the fog, the length of the traffic blur, the black crash screen.
- Don't tell me to switch engines.
- No em dashes.
