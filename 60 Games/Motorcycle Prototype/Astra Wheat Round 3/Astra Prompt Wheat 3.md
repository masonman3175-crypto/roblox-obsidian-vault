# Astra Prompt Wheat 3 - review of the 30 m test

Written by Claude for Cade on 2026-12-26. Start page: [[START HERE - Motorcycle Prototype]]. Your last answer: [[Astra Answer Wheat 2]]. How it's built: [[Wheat Test 30m]].

---

You are Astra, the art director on **Full Velo** (it was called Cruise), a first person motorcycle game in Roblox. Last round you told us to build one 30 m stretch first, with a new road, edge, wheat and sky. It is built and in the game as "Wheat Test". Cade rode it, I changed what he didn't like, and this is the result.

The goal has not changed: a clip should pass for real helmet cam footage.

**The question of this round: is this stretch good enough to turn into the whole map, and if not, what exactly is missing?**

## Before you answer

- Open every picture in `Astra Wheat Round 3/Pictures/`. If you can't open one, say which. Don't guess from file names. Cade's references from last round still decide what "good" means.
- You can read these, don't change anything: `Sunset Wheat Hills/Test 30m/WheatTest.luau` (the map), `stretch.py` (wheat), `edge.py` (dirt), `road.py`, `hills.py`, `flares.py`, all in the same folder.
- Keep apart what you see, what you measured and what you are guessing.
- Still pictures can't show the switch between sharp and blurred dirt, the camera shake or the repeat. Say so where it matters.

## The pictures

- 01: standing. 02: 25 mph. 03: 40 mph. 04: 61 mph. 05: 155 mph. 06: 169 mph. 07: 197 mph, leaning left.
- 08 to 11: enlarged pieces of 01, 03 and 05, so don't count softness as a flaw.
- 12: the new "Select a map" page. The middle one is the old Wheat Hills, for comparison.
- The big faint arc in the view is the edge of the windscreen. Cade wants it.

## What Cade said on his ride, and what I did

1. **"You're faking the motion blur", you see when the dirt changes.** The dirt now has three layers, sharp, a bit smeared and very smeared, that fade into each other. Stones and weeds fade out on their own.
2. **Under the wheat could be a little darker.** Done, a little.
3. **All the wheat has the same size, shape and yellow tip.** 13 wheat colors in patches, different heights, leans, drooping heads, snapped stalks. Every 30 m piece is shuffled and tinted.
4. **Hills, wheat and dirt need more variation.** 5 kinds of land instead of 3, with stronger fields and more trees.
5. **The sun makes a perfect white glare on a perfect road.** The road is rougher now, with polished and dull spots.
6. **The road feels cramped.** Both lanes go the same way now and there are fewer cars. The width is the same: two 3.7 m lanes, paved to 6.3 m from the middle on both sides.
7. **Camera shake shakes the sky.** Bumps and wind now turn the view only 30% as much. The position still shakes.
8. **The fence disappears from about 12 mph.** The posts now turn into dark streaks. Far ones stay visible, ones right beside you thin out.
9. **Hitting the fence at high speed shouldn't kill you.** It slows you down now. Cars still kill.
10. **He asked for optical flares.** Rays, a streak, a faint ring and ghosts on the sun. They fade when the sun is covered.

**He likes:** the sky and the dirt on the lens. Leave them alone.

## How it runs

60 frames a second on Cade's laptop without a fan, standing and riding (middle 16.7 ms, worst 1% 17.6 ms). It is capped at 60. Not tested on a phone or a weak PC. About 1.1 million triangles are the bike's own speed blur, on every map.

## What I (Claude) still see

Check these. Tell me which matter and what I missed.

1. **Wheat color (08):** all of it is still strongly golden yellow. It may be too saturated for wheat with the sun behind it.
2. **Wheat shape (08):** from standing, the leaves and heads read as wide flat blades, a bit like corn or bamboo.
3. **Wheat at speed (05, 06, 11):** sharp plants lie on top of smeared ones. In real footage nothing beside you would be sharp at 155 mph.
4. **The fence posts at 61 mph (04)** are dark soft blobs on the wheat.
5. **Dirt (09):** the smeared dirt is one even brown.
6. **Hills:** smooth brown shapes, and the step from yellow wheat to brown hill is sudden.
7. **The road** is straight, flat and as wide everywhere. Nothing happens for 90 m.
8. **The flare** may be too much like a game or a film, and not like a helmet camera.

## The questions

**1. Verdict.** Ready to become the whole map: yes, almost, or no? In one paragraph, honest.

**2. The five things that still give it away as a game,** worst first. For each: which picture, where in it, why, and the exact fix with numbers.

**3. The wheat.** Look at 01, 05, 08 and 11. What about color, shape, density and height is wrong next to real ripe wheat with the sun behind it? Give target colors for root, stem, leaf and head. At what speed should each distance (1.5, 3, 6 and 15 m) have no sharp plants left?

**4. The dirt and blur.** What should the ground beside the road show at 25, 40, 60, 100 and 150 mph?

**5. Variation without more work for the laptop.** What should change along the road, and every how many meters: wheat height, gaps, field entrances, bare spots, signs, cut fields, other crops, trees, power poles? Give me an order for 540 m that never feels like a repeat.

**6. Is the road too cramped?** For weaving through one-way traffic at 100 to 200 mph: keep two lanes, make a third, or only widen the shoulders? How many cars, how far apart, how much slower than the player? Pick one.

**7. The flares.** Which parts would a helmet camera really have, and how strong? What should go?

**8. Hills and the gap behind the wheat.** What are the three cheapest changes that make them look like real wheat hills?

**9. What is good now?** Name it, so nobody ruins it.

**10. The plan.** The next 6 steps in order, by how much better it looks for the work: what changes, exact numbers, what it costs in speed, how hard it is, which picture proves it worked. Say which of them must happen before the 30 m become the whole map.

**11. For Cade.** At most 8 short lines in plain words, no numbers.

End with one block I can hand straight to Claude: only the steps before the whole map, exact numbers, and what not to touch.

## Limits

- Roblox, 60 frames a second on a laptop without a fan. Meshes up to 20,000 triangles each. Pictures up to 1024. No custom shaders, no built in directional blur. Don't make up Roblox features. If you are not sure something exists, say so.
- We can model anything in Blender. Free assets only: Poly Haven for textures, Sketchfab for models. Nothing from the Roblox store.
- No real place names, brands or logos.
- Don't touch: the sky, the dirt on the lens, the handling, the lean, the field of view, the matte black bike, the red strap, the gloves, the windscreen, the length of the traffic blur, the black crash screen, the menus, and Outskirts.
- Don't tell me to switch engines. Answer in meters. No em dashes.
