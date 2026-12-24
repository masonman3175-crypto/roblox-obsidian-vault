# Astra Prompt 3 - round 2 is built, what now

How to use it: attach the 9 pictures in this folder, plus 2 or 3 screenshots from the Limitless video named "REFERENCE". Then paste everything under the line.

---

You are a picky vehicle, lighting and game menu artist who knows how real helmet cam footage looks on an overcast highway, and how to get that look in Roblox.

This is round 3. You reviewed my first person Roblox motorcycle game twice. The goal is still that a clip of it could pass for real helmet cam footage. Reference is the Limitless trailer: https://www.youtube.com/watch?v=fjlrlKsKzKY

Your three main fixes from round 2 are built. Check them honestly, then tell me exactly what to do next.

## The pictures

All are real screenshots from the game, not renders. Open every one before you answer. If you can't see one, say so. Don't guess from the file names.

- 01: title screen. Night, falling snow. The title "NOT REAL" is a placeholder.
- 02: shop, with a section opened.
- 03: pause menu. The menu pages are tilted on purpose.
- 04: riding between two lanes at 119 mph.
- 05: coming up on traffic at 193 mph.
- 06: on the shoulder at 136 mph, just after a respawn.
- 07: hard right lean at 151 mph, next to the rail.
- 08: the same frozen moment as 05, from a free camera behind the first car. The player never sees it from here. It shows how the traffic blur is made.
- 09: the same moment, looking back at the front of the traffic. Free camera.
- Any picture named REFERENCE is from the Limitless trailer. That is the target.

## What we did since round 2

- **Traffic blur:** I tried your capped version (2 copies, 4 pixels). I liked the old strong one better, so it is back at full length with 6 faint copies instead of 4. This is my call. Don't cap it again. You can tell me how to make the copies blend better at the same length.
- **Shadows:** one picture per vehicle, dark at every tire, made from our own models. Darker than your numbers, because yours could barely be seen: about 0.6 under the body and 0.9 under the tires.
- **Damp road:** one see-through layer on top of the asphalt. Damp parts are darker and smoother, along wheel tracks and the shoulder. Shinier than your numbers. No puddles.
- **New:** crashes, instant black screen, respawn already rolling at 80 mph, title screen, shop, settings, own keys, a lens that wobbles a little when the view shakes.

## Not done yet

Brake lights, lane changes, blinkers, uneven gaps, window insides, dirt on the cars, smaller headlights, light reflections in the road, the American highway idea.

## What I already see

- **Side bushes and some trees turn into dark green smudges** (06, 07, 09) while the trees behind them stay sharp.
- **The grass strip behind the rail** looks like big plastic blades up close (07).
- **The road is empty between groups of cars** (04).
- **Headlights** are still small white dots (09).
- **The windscreen** shows as a gray bubble with a hard edge (04 to 07).

## How it is built now

- **Traffic blur:** 6 see-through copies plus the solid car. Streak = speed difference x 1/60 s x 0.7. Only near cars. The heaviest truck parts and the 18-wheeler's small lights are not copied.
- **Traffic:** 20 cars going my way, 14 oncoming, 4 lanes each way. Fixed lanes, 52 to 96 mph. They slow down behind a slower car. They don't move when I hit them.
- **Glass on cars:** smooth plastic, color 16,18,21, reflectance 0.22, not see-through.
- **Light while riding:** overcast after rain, light fog. Brightness 0.8, ExposureCompensation 0.1, Ambient 46,47,50, OutdoorAmbient 88,89,92, EnvironmentDiffuseScale 0.9, EnvironmentSpecularScale 1. Atmosphere density 0.27, haze 1.1.
- **Light on the title screen only:** ClockTime 17.6, Brightness 0.25, ExposureCompensation -1.15, blue tint 176,202,255, one warm lamp on the bike, one red light at the tail.
- **Menus:** Inconsolata 18 px, black strips at 45% see-through, title in Highway Gothic (road sign letters), pages tilted 24 degrees.
- **Speed:** near 290 mph about 18.5 ms per frame on average, the slowest 1% around 35 ms, on my PC. The biggest part is Roblox's own render work on the CPU, 12 to 20 ms in an earlier test.

## What I need from you

**1. Did round 2 work?** Traffic blur, shadows, damp road: fixed, better but not done, or still wrong. Name the picture and where in it.

**2. What gives it away now.** Pictures 04 to 07 only, because that is what the player sees. Biggest to smallest. Which 3 fixes would change the most?

**3. The roadside.** How do I fix the smudged bushes, the grass and the empty edges cheaply? Give exact numbers for size, distance, density and fade.

**4. Windscreen.** How should a clear, slightly dirty windscreen look from behind it, and what exact settings get rid of the gray bubble look?

**5. Living traffic.** Your brake light and gap rules from round 2 still stand. Now give me the order to build brake lights, uneven gaps, lane changes and blinkers, and what must be true before each next one. I ride between lanes at 200+ mph, so it must feel fair.

**6. Windows, dirt and headlights.** One cheap pass over all car pictures. Exact colors and sizes.

**7. The menus.** Look at 01, 02 and 03 like a player who sees this game for the first time. Is it clear, does it fit the game, what looks unfinished? I want to keep: night, falling snow in the background, the bike on the shoulder, the tilt, the black see-through strips, the button layout. No snow on the buttons.

**8. The shop.** Sections now: name tags, key tags, bikes, VIP. Only looks, nothing that makes you faster. What would players really want here, and what should wait until other players can see each other?

**9. The name.** Riding a superbike between cars on a gray, overcast highway. It must say what the game is, sound like a real Roblox game, and not try too hard. I turned down: Triple Digits, Night Pulls, Project 299, Full Tuck, Project Slab, Pinned. Ideas on the table: Through Traffic, Highway Riders, Between Lanes, Rush Hour Riders. Pick one or beat them. 5 ideas at most, and say if you know a game with that name.

**10. Build order.** The next 3 steps only, smallest first. For each one: what changes, exact numbers, what it costs, and how I can tell from a screenshot that it worked. Mark guesses as guesses.

## Limits

- It has to run in Roblox. Meshes can be 20,000 triangles at most. Materials take color, normal, roughness and metalness maps. There is no built in motion blur and no ray tracing. Don't make up Roblox features.
- 1 Roblox stud is 0.28 m in our game. Please answer in meters.
- No real car brands, logos, plates or place names. Free to use assets only.
- No global blur, no speed lines, no puddles, no lens scratches, no big screen overlays.
- Don't touch: the handling, the lean, the camera, the view of 96, the matte black bike, the red strap, the gloves, the clouds, the fog, the length of the traffic blur, the black crash screen. I like those.
- Don't tell me to switch engines.

Be blunt. Don't be nice about it. Separate what you can see in the pictures from what you are guessing. End with one block I can hand straight to Claude, who builds the game, covering only step 1 of your build order, with exact numbers and what not to touch.
