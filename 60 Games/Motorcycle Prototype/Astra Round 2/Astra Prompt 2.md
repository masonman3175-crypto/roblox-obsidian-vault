# Astra Prompt 2 - what to fix next

How to use it: attach the 9 pictures in this folder, plus 2 or 3 screenshots from the Limitless video named "REFERENCE". Then paste everything under the line.

---

You are a picky vehicle, lighting and motion blur artist who knows how real helmet cam footage looks on an overcast highway, and how to get that look in Roblox.

This is round 2. You reviewed my first person Roblox motorcycle game before. The goal is still that a clip of it could pass for real helmet cam footage. Our reference is the Limitless trailer: https://www.youtube.com/watch?v=fjlrlKsKzKY

We did the first part of your list. Check it honestly, then tell me exactly what to do next.

## The pictures

All are real screenshots from the game, not renders. 01 to 04 are what the player sees. 02 to 04 are single frozen frames, so the motion blur is exactly what the game draws.

- 01: stopped.
- 02: passing the new 18-wheeler at 211 mph.
- 03: right behind a black car at 296 mph.
- 04: hard left lean at 190 mph.
- 05: a silver car from close by, near the ground, from a free camera.
- 06, 07: five cars from behind and from the front, free camera, lined up for the picture.
- 08, 09: the 18-wheeler from the front and the back, free camera.
- Any picture named REFERENCE is from the Limitless trailer. That is the target.

Open and look at every picture before you answer. If you can't see one, say so. Don't guess from the file names.

## What we did from your last list

- **Paint:** all car pictures now have the same neutral base, your 8 tints and your color shares. Roughness is one picture per car, metalness 0. The SUV is not black underneath anymore.
- **Black car on screen now:** roof 70,76,89 / upper door 24,27,32 / lower door 16,17,21. You wanted 65,70,78 / 38,42,48 / 18,20,24.
- **Lamps:** real lens, reflector and housing pictures with a small glowing part, instead of solid Neon blocks. A brake strip is in the picture but not used yet.
- **Trim, chrome and grilles** keep their own color now.
- **New:** an American 18-wheeler with chrome and road dirt, in the slow lane on both sides. 16,818 triangles.

## What we did not do yet

Motion blur copies, contact shadows, wet road, brake lights, lane changes, blinkers, uneven gaps, wheel spin, dirt on the cars, glass.

## What I already see

- **The blur on the truck looks like see-through copies** (02). You can count the edges at the back of the trailer.
- **The cars float** (05, 06). The dark patch is wide and weak, and the tires don't touch anything.
- **The road looks dry** even though it just rained.
- **Side windows are flat** and nearly black (05, 06).

## How it is built now

- **Traffic blur:** 4 see-through copies of the car at -0.5, -0.25, 0.25 and 0.5 of the streak, transparency 0.78, 0.62, 0.62, 0.78, plus the solid car in the middle. Streak length = speed difference x 1/60 s x 0.7. At 211 mph past a 55 mph truck that is about 0.8 m. Only the nearest car of each kind on each side of the road, within 45 m.
- **Bike blur:** 8 copies, strength 4, longest 0.018 m.
- **Shadow:** one soft smoke picture per car, 3.6 m wide, 1.36 times the car length, no darker spots under the tires. No real shadows from cars.
- **Road:** Roblox material with color, normal and roughness maps. Damp spots are flat dark patches, not shinier.
- **Glass:** smooth plastic, color 16,18,21, reflectance 0.22, not see-through.
- **Traffic:** 20 cars going my way, 14 oncoming, 4 lanes each way. Fixed lanes. Speeds 52-58, 64-72, 74-82 and 86-96 mph. They slow down behind a slower car. No crashes yet.
- **Light:** overcast after rain, light fog. Brightness 0.8, ExposureCompensation 0.1, Ambient 46,47,50, OutdoorAmbient 88,89,92, EnvironmentDiffuseScale 0.9, EnvironmentSpecularScale 1. Atmosphere density 0.27, haze 1.1.
- **View:** 96 degrees up-down, plus up to 18 at 300 mph. I picked 96 myself and like it.
- **Speed:** a 25 second ride near top speed took 22.9 ms per frame on average, usual frame 20.2, worst 1% 59. That is over the 60 fps budget, so I care about cost.

## What I need from you

**1. Did round 1 work?** For paint, black cars, tail lights and headlights: fixed, better but not done, or still wrong. Name the picture and where in it. Give corrected numbers only where it matters from the rider's seat.

**2. What gives it away now.** List it from biggest to smallest over all pictures. Tell me which 3 fixes would change the most.

**3. Motion blur on traffic.** This is the one I care about most. How do we get rid of the visible copies in 02? Compare these and pick one: more copies that are fainter, copies spaced by screen distance, a stretched picture of the car side, or only blurring the parts that move most on screen. Give exact numbers for copies, transparency and longest streak, for a car and for a 21.8 m truck.

**4. Sitting on the road.** Describe one shadow picture I can make per vehicle: size around the car, darkness in the middle, at the edges and under each tire, and how soft. Give numbers for the sedan, the SUV and the 18-wheeler.

**5. Wet road.** I don't want puddles or standing water. I had them and removed them. How do we make the asphalt look damp with only roughness, color and faint reflections of the car lights?

**6. Glass and dirt.** What is the cheapest change that makes the windows and the lower doors look real at speed?

**7. The 18-wheeler.** Does it look real in 02, 08 and 09? What gives it away? The highway looks central European and the truck is American. Does that break the picture, and if yes, what is the smallest change to the road, signs or cars that makes it fit? I want to keep the truck.

**8. Living traffic.** Brake lights, lane changes, blinkers, uneven gaps. Give exact rules and numbers I can code: when a car changes lanes, how long it takes, how big the gap must be, when the blinker starts, how hard it must brake before the brake lights come on. The player rides between lanes at 200+ mph, so it must feel fair.

**9. Frame time.** What would you cut or make cheaper first? Say what each of your fixes costs, and mark guesses as guesses.

**10. Build order.** The next 3 steps only, smallest first. For each one: what changes, exact numbers, and how I can tell from a screenshot that it worked.

## Limits

- It has to run in Roblox. Meshes can be 20,000 triangles at most. Materials take color, normal, roughness and metalness maps. There is no built in motion blur and no ray tracing. Don't make up Roblox features.
- 1 Roblox stud is 0.28 m in our game. Please answer in meters.
- No real car brands, logos, plates or place names. Free to use assets only.
- No global blur, no speed lines, no big screen overlays.
- Don't touch: the handling, the lean, the camera, the view of 96, the matte black bike, the red strap, the gloves, the clouds and the fog. I like those.
- Don't tell me to switch engines.

Be blunt. Don't be nice about it. Separate what you can see in the pictures from what you are guessing. End with one block I can hand straight to Claude, who builds the game, covering only step 1 of your build order, with exact numbers and what not to touch.
