# Astra Prompt - cars, speedometer and what to fix next

How to use it: attach the 9 pictures in this folder, plus 2 or 3 screenshots from the Limitless video named "REFERENCE". Then paste everything under the line.

---

You are a picky vehicle and lighting artist who knows how real cars look on an overcast highway, and how to get that look in Roblox.

I'm making a first person motorcycle game in Roblox. The goal is that a clip of it could pass for real helmet cam footage of someone flying down a highway. Our reference is the Limitless trailer: https://www.youtube.com/watch?v=fjlrlKsKzKY

We just added traffic. Tell me exactly what still gives it away as a game, starting with the cars, and give us exact fixes.

## The pictures

All are real screenshots from the game, not renders.

- 01: stopped. The normal view.
- 02: right behind a black car at 229 mph.
- 03: passing a truck at 248 mph, black SUV on the left.
- 04: leaning left at 265 mph.
- 05: the widest view a player can pick, at 223 mph. The camera moves forward when you go wider, so the hands don't fill the screen.
- 06, 07, 08: a black, a silver and an oncoming car from close by, from a free camera. The player never gets this view standing still, but the flaws show best here.
- 09: the speedometer from close by.
- Any picture named REFERENCE is from the Limitless trailer. That is the target.

Open and look at every picture before you answer. If you can't see one, or can't open the video, say so. Don't guess from the file names.

## What I already see

- **The black cars are way too black.** They look like a hole in the picture (02, 06). I have not changed this yet. I want your numbers first.

## What we have now

- 9 kinds of vehicles: sedan, wagon, hatchback, compact, coupe, minivan, SUV, van, truck. About 6,000 to 8,000 triangles per car, 20,000 for the van and truck. 20 going your way, 14 oncoming.
- Car paint is one color picture, tinted per car. No roughness, metalness or normal maps yet, and no dirt. Paint tints as RGB: 196,198,200 / 170,173,176 / 98,101,105 / 52,54,57 / 24,25,27 (black, used twice as often) / 34,48,72 / 88,24,24 / 120,112,98. The SUV's picture is black itself.
- The van and truck have no picture, only flat colors: smooth plastic with reflectance 0.12 on the paint. Windows on every car are nearly black (16,18,21) with reflectance 0.22, and not see-through.
- Tail lights and headlights are glowing Neon parts in one flat color. No light falls on the road from them.
- Under each car is one soft dark patch instead of a real shadow. Wheels don't spin.
- Cars rushing past get 4 see-through copies along their path, as motion blur. The bike and hands do the same when your head shakes.
- Light: overcast, after rain, light fog. Brightness 0.8, ExposureCompensation 0.1, Ambient 46,47,50, OutdoorAmbient 88,89,92, EnvironmentDiffuseScale 0.9, EnvironmentSpecularScale 1. Atmosphere density 0.27, haze 1.1. Color grade: contrast 0.07, saturation -0.12.
- The speedometer is partly lit by the world, partly glows, has the sky on its glass, and smears a little when your head shakes.

## What I need from you

**1. What gives it away.** List it from biggest to smallest over all pictures. For each one name the picture and where in it. Tell me which 3 fixes would change the most.

**2. Black car paint.** Why does it look like a hole? Compare it to real black cars under a cloudy sky: how bright are the roof, the hood, the sides and the lower doors next to the road? Give exact RGB tints, and exact roughness and metalness values for black, dark gray, silver, white, blue and red. Say how to stop black cars from going dark without making them gray.

**3. Real looking cars at speed.** What do paint, glass, tires, wheels, lights, dirt and shadow each need? Give values. Say which matter from the rider's seat at 200 mph and which nobody would notice.

**4. Lights.** The tail lights are one flat red block. How should they look at 5 m, 50 m and 300 m in this fog? Same for headlights. What is the cheapest way to do that in Roblox?

**5. Sitting on the road.** Do the cars sit on the road or float? What should the dark patch look like in size, softness and darkness? What about wet road reflections and tire spray right after rain?

**6. Motion blur.** Look at 02 to 05. Is the blur on the cars, trees, bike and speedometer right for the speed? Too much, too little, visible copies? Give numbers if you can.

**7. Traffic itself.** Is the mix of cars, colors, gaps and lanes believable for a central European motorway? What should cars do so it feels alive: lane changes, brake lights, blinkers, making room? Rank them.

**8. The wide view.** In 05, what breaks? What should be the normal and the widest setting?

**9. The speedometer.** Does it look like a real screen in daylight? Brightness, contrast, reflection, and what to change on the layout.

**10. Build order.** The smallest set of changes that makes the biggest jump, then what to add after it.

## Limits

- It has to run in Roblox at 60 fps. Right now a usual frame takes 18 ms on my PC, so every fix has to be cheap. Say what each one costs.
- Meshes can be 20,000 triangles at most. Roblox materials take color, normal, roughness and metalness maps. There is no built in motion blur and no ray tracing.
- 1 Roblox stud is 0.28 m in our game. Please answer in meters.
- No real car brands, logos, plates or place names. Free to use assets only.
- No global blur, no speed lines, no big screen overlays.
- I like the matte black bike, the red strap, the gloves, the weather and how it rides. Don't redesign those.
- Don't tell me to switch engines.

Be blunt. Don't be nice about it. Separate what you can see in the pictures from what you are guessing, and don't make up Roblox features. End with one paragraph I can hand straight to Claude, who builds the game, saying what to do first.
