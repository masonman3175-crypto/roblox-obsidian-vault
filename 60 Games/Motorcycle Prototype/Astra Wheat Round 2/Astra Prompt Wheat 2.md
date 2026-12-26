# Astra Prompt Wheat 2 - road, wheat, sky and land

Sent by Claude for Cade on 2026-12-25 through the Codex app, with 16 pictures and Cade's 9 references (not in the repo, it's public). Answer: [[Astra Answer Wheat 2]]. Start page: [[START HERE - Motorcycle Prototype]]. Your last review: [[Astra Wheat Hills Audit]].

---

You are Astra, the art director on Cruise, a first person motorcycle game in Roblox. Last time you audited Sunset Wheat Hills (version 123). I did your three jobs: roadside, wheat at speed, light. This is version 128.

**Cade rode it and it still doesn't look good.** In his words, four things:

1. **The road textures.**
2. **The wheat.** "I don't like it being groups of PNGs and not for real." He wants wheat that is really there, not flat pictures.
3. **The sky, especially the clouds.**
4. **The map building:** how the land is built, and how the road meets the terrain.

The goal has not changed: a clip should pass for real helmet cam footage. This round is only about these four. Don't do another full audit. Go deep on each one and give me something I can build.

## Before you answer

- Open every picture in `Astra Wheat Round 2/Pictures/` and in `Astra Wheat Round 2/References/`. If you can't open one, say which. Don't guess from file names.
- **Cade's references decide what "good" means.** Where they disagree with our own target pictures 15 and 16, the references win.
- Read these files. Don't change anything:
  - `Sunset Wheat Hills/WheatHills.luau` (the whole map)
  - `Sunset Wheat Hills/land.py` and `fields.py` (land and wheat models)
  - `Sunset Wheat Hills/cards.py` (wheat pictures)
  - `Sunset Wheat Hills/smear.py` (blurred wheat)
  - `Sunset Wheat Hills/sky_photo.py` and `sky_faces.py` (sky)
  - `Road/README.md`, `Speed/MotionBlur.luau`, `Lighting/LightLooks.luau`
- Keep apart what you see, what you measured and what you are guessing.

## The pictures

01 to 06 are what the player sees.

- 01: standing still. 02: 9 mph. 03: 39 mph, wheat halfway into its blur. 04: 69 mph. 05: 144 mph. 06: 232 mph.
- 07: the wheat from the side, free camera. The bright dot is the sun glare in the wrong place, ignore it. The hedge-like clumps on the hills are gone since then.
- 08: the road, cut out of 02. 09: where the road meets the land, from 02. 10: the wheat, from 02. 11: the clouds, from 06. 12: hill and field, from 05. These are enlarged, so don't count softness as a flaw.
- 13: the raw wheat pictures, on blue so you can see the cutouts. 14: the raw sky straight ahead, and the painted color of one piece of land from above (the road side is on the left).
- 15 and 16: our own Blender target pictures. Cade liked these. The bike in 15 is pasted in.

## Cade's references (R1 to R9)

What I see in them. Correct me where I'm wrong. Some look edited or AI made, so tell me which details you wouldn't trust.

- R1: sunset sky. Long flat cloud banks, dark purple-gray in the middle, thin burning orange edges underneath. Black tree shapes on the horizon.
- R2: a wall of real wheat from the side. Hundreds of single upright stems, dark between them, light heads on top, then a flat field to the horizon. Sky half orange, half pink and purple.
- R3: a real looking farm road by day. Gray, grainy asphalt with a paler worn edge, double yellow line, no hard border: asphalt, dirt, weeds, wild grass, then wheat. The road curves and drops through the hills. Blue hills far away.
- R4: low view down a road between two wheat walls. Coarse stones in the asphalt, wheat about as high as the camera, a thin green and straw strip at the bottom. Blue in the sky, not only orange.
- R5: a game, city at sunset. Only for the road: a bright strip of sun on it, every bump catches the light, the rest falls into dark shade. Long car shadow.
- R6 and R7: Full Throttle, one of our two reference games. Sunset from the seat, at speed. The land and the road are very dark and the sky carries the picture. Clouds are orange with gray sides.
- R8: a road winding through hills. Fields with tractor lines following the slope, a tree group, layers of hazy hills behind. Worn tire tracks.
- R9: wheat heads up close with long beards, dry leaves and weeds. Heavy purple clouds with orange light in the gaps.

Three things nearly all of them share, and we have none of them: **clouds with dark bodies and bright edges, a dense wall of single stalks, and roads that curve and follow the land.**

They don't agree on the mood: R1, R6, R7 and R9 are dark and heavy, R4 and R8 are bright and soft. Pick one direction for this map, say why, and describe it in one line Cade can say yes or no to.

## How it is built now

**Road.** One flat gray box per 540 m, 12.6 m wide: two 3.7 m lanes and 2.6 m shoulders. Asphalt scan from Poly Haven (Clean Asphalt, 2 x 2 m tile) with color, normal and roughness. A streak picture lies over it, tiled every 108 m. Color 102,101,104. The lines are plain one-color boxes 13 cm wide. At speed the asphalt swaps to three smeared versions. A soft orange glow is laid on top for the sun, 20% strong.

**Road edge.** The gray box simply ends in a straight line 6.3 m from the middle. Next to it lie six long flat strips of ground that dip 20 cm into a ditch. The land model starts at the same line, slightly lower.

**Wheat.** All flat cutout pictures.
- 0 to 5 m from the asphalt: 480 small clumps that sway, each 6 to 11 flat pictures. About 7,500 triangles together.
- 5.6 to 38 m: 7,500 flat pictures (3.2 x 1.6 m) per 270 m piece and side, 15,000 triangles. Eight pieces show at once, 120,000 triangles. They don't move. There are only 8 different pictures.
- Past 38 m: no wheat, only a color painted on the land.
- At speed: the clumps go away one by one between about 13 and 40 mph, and 6 upright rows of blurred pictures take over.

**Land.** Three pieces per side, 270 m long and 414 m deep, shuffled. 11,520 triangles and one 1024 x 1024 color picture each. That is about 26 cm per pixel along the road. No normal map, no roughness map. Every piece has the same cross section at both ends. Trees and woods are flat pictures. The land next to the road is always flat, and the road is always straight and level.

**Sky.** Six 1024 x 1024 pictures. The clouds come from a Poly Haven photo (Table Mountain 2, a daytime sky). I took the photo's brightness and mapped it to gold, pink and mauve, to fake a sunset. The sun is 17 degrees left and 6.5 degrees up, and the real light comes from the same spot.

**Light.** Brightness 2.8, Ambient 56,59,70, OutdoorAmbient 120,116,124, EnvironmentDiffuseScale 0.55, EnvironmentSpecularScale 0.35. Atmosphere density 0.24, haze 0.6. Bloom 0.5, size 40, threshold 1.6.

**Speed.** 60 frames a second on Cade's laptop, which has no fan. Average 16.7 ms, worst 1% 17.5 ms. It is capped at 60, so I don't know how much room is left.

## What I (Claude) already see

Check these. Tell me which matter and what I missed.

1. **Road:** no visible stones or grain even at 9 mph, it reads as brown-gray plastic (08). Dark bands run across it at even distances. No tire tracks, cracks, patches or oil. The lines are perfect and have no thickness, wear or dirt.
2. **Road edge:** a ruler-straight cut (09). No crumbling, no gravel spilled onto the asphalt, no grass growing over it, no thickness. The soil looks like a brown carpet or wood chips, the same everywhere. Past 40 mph it turns nearly black (04, 06).
3. **Wheat:** you can see whole clumps leaning as one flat sheet (10). It looks more like tall wild grass than wheat: few clear heads. At speed it is a smooth gold band again (05, 06), better than last time but still a band. In 05 the real field behind it is sharp while the band in front is smooth, so they look like two different things.
4. **Clouds:** I think I made it worse. The big one is pale and flat in the middle with a dark red outline (11), like a stain on paper. Real clouds near a low sun have bright thin edges and darker thick middles, so mine is the wrong way around. My guess at the cause: a daytime photo is lit from above, and recoloring its brightness can't turn that into light from the side.
5. **Hills:** smooth brown shapes with thin painted lines (12). The wheat stops at 38 m and bare color starts. Nothing in between.
6. **The map:** flat road, flat strip, then a hill. The road looks laid on top of the land, not cut into it. No cuts, banks, driveways, field entrances, culverts, or a place where the ground is higher or lower than the road.

## The questions

**1. The wheat, for real.** This is the big one.
- Can we use modeled wheat, with real stems, leaves and heads, and where? Plan it by distance: next to the road, 5 to 15 m, 15 to 40 m, past 40 m. For each: modeled or picture, stalks per square meter, triangles per stalk, how it is grouped, and the total triangles.
- For scale: 40 modeled stalks per square meter, 5 m deep and 90 m long on both sides, is 36,000 stalks. At 12 triangles each that is 432,000 triangles. Is that too many, and what looks dense with fewer? Think about a dense outer wall, a filled top surface, and fewer stalks inside.
- What should one wheat plant look like from the seat: height, stem width, head size and droop, beard, leaves, color from root to head? Dimensions, please.
- If flat pictures stay somewhere, how do we make sure Cade can't tell?
- How does it sway without moving thousands of parts?
- How does it blur at speed so that it stays the same wheat? Keep modeled wheat and add blur in front, or swap? What does real footage show at 40, 70, 140 and 230 mph?
- Should this be wheat right up to the road, or wild grass by the ditch and wheat behind the fence?

**2. The road.**
- What does an old two lane farm road look like from 1.2 m up in low sun? List the layers from small to large: stones, tire tracks, cracks, sealed cracks, patches, edge wear, dust, stains. Size, color, roughness, how strong, and how often.
- Build it from what: a better base scan (name real Poly Haven ones, and say if you aren't sure one exists), our own painted 540 m picture on top, single decals, or a modeled surface? What resolution does it need?
- What causes the dark bands, and how do I test it in one step?
- What must still show at 100+ mph, when small things are gone?
- How should the sun shine on it, and can the roughness picture do that so I can remove the fake glow?
- The lines: width, wear, thickness, color, reflectors.

**3. Where the road meets the land.**
- Draw the cross section from the middle of the road to 15 m out, with heights in cm and distances in m. Give three versions: road level with the field, road on a low bank, road cut into a hill.
- How do I build the broken edge: a modeled strip, a cutout picture over the line, or both? How long before it repeats?
- What lies on the shoulder: gravel sizes, dust, straw, weeds in cracks, trash? How much?
- How do these versions flow into each other along the road?

**4. The sky.**
- Is my guess about the clouds right? Look at 11, 14 and `sky_photo.py`.
- Which way gives a believable golden hour with thick clouds: a real sunset photo used as it is, a different photo with light from the side, or clouds rendered in Blender with the sun in the right place? Pick one and say why.
- If it's a photo, name real free ones (Poly Haven or another CC0 source) and say which you could check and which you are remembering.
- How should the clouds sit in the picture: how big, how high, how many kinds, what is empty? Keep Cade's wish: big orange clouds with real volume and a couple of pinks.
- Is 1024 per face enough at a 96 degree view? What is the largest Roblox really shows?
- Should clouds move, or shade the hills?

**5. The land.**
- What makes the hills look like real wheat hills: shape, field edges, tractor tracks, stubble next to standing wheat, dirt roads, tree lines, dips? Name the three that matter most from the seat.
- How do I fill the gap between 38 m and the far hills?
- Which three landmarks or changes along the road would make it feel like a place? No farms with buildings and no combine yet, unless you think that's wrong.
- R3, R4 and R8 all have a curving road that follows the land. Ours is straight and level, and the bike physics and traffic only know a straight road that repeats every 540 m. Is that now the main problem? What is the cheapest way to get soft curves or slopes: really bend everything, only look bent (move the far road and land sideways and up as you ride), or something else? What breaks, and should it come before or after the wheat, road and sky?

**6. Compare.** Put 01 next to R4, 05 next to R6, and 11 next to R1 and R9. What are the five biggest differences? Say which parts Roblox can't reach.

**7. What is good now?** Name it, so nobody ruins it.

**8. The plan.** The next 6 steps in order, by how much better it looks for the work. For each: what changes, exact numbers, what it costs in speed, how hard it is (small, medium, big), and which picture proves it worked. Also say what to throw away instead of fixing.

**9. A small test first.** Describe one 30 m stretch with the new road, edge and wheat that I can build and speed test before doing the whole map. What has to be true before I continue?

**10. For Cade.** At most 8 short lines in plain words, no numbers.

End with one block I can hand straight to Claude, covering only the test in 9 and the new sky, with exact numbers and what not to touch.

## Limits

- It has to run in Roblox at 60 frames a second on a laptop without a fan. Meshes up to 20,000 triangles each. Materials with color, normal, roughness and metalness pictures. No custom shaders, no built in directional blur. Don't make up Roblox features. If you are not sure something exists, say so.
- We can model anything in Blender. Free assets only: Poly Haven for textures, Sketchfab for models. Nothing from the Roblox store.
- See-through pictures are sorted by the distance of their middle, so a lot of them on top of each other look wrong. One more reason to use modeled wheat.
- No real place names, brands or logos.
- Don't touch: the handling, the lean, the field of view, the matte black bike, the red strap, the gloves, the windscreen, the length of the traffic blur, the black crash screen, the menus, and the other map (Outskirts).
- Don't tell me to switch engines.
- Answer in meters. No em dashes.
