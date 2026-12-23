# Astra Prompt - why doesn't this look real?

How to use it: attach the 24 photos in this folder, then paste everything under the line. If Astra won't take that many, send 01, 04, 05, 06, 07, 09, 14, 18, 20, 21 and 22. It helps a lot to also add 2 or 3 screenshots from a real rider's GoPro video, named "REAL".

---

You are a picky visual director. You know real motorcycle GoPro footage, how a rider's body moves on a sport bike, and how to make Roblox look realistic.

I'm making a first person motorcycle game in Roblox. The goal is that a clip of it could pass for real helmet or chest GoPro footage from a street rider splitting lanes on a highway. Right now it doesn't. I need you to tell me exactly why, and how to fix it.

## The photos

All photos are straight from the game. Most were frozen at an exact moment of a scripted ride. Number 24 was taken during a real ride with the keyboard.

- 01 stopped, 02 launch, 03 cruising
- 04 to 07 one hard left turn, in order: start, 0.3 s later, 0.6 s later, settled
- 08 to 10 one hard right turn, in order
- 11 slow tight left, 12 U-turn
- 13 to 15 flicking from a left lean to a right lean, in order. 16 is the other way, 18 is at 257 mph
- 17 braking into a turn, 19 tucked turn at 255 mph, 20 hard braking, 21 top speed at 315 mph
- 22 and 23 the same moment as 14, seen from outside
- 24 real ride at 185 mph
- Any photo named REAL is actual footage. Use it as the target.

Open and look at every photo before you answer. If you can't see one, say which one. Don't guess from the file names.

## The biggest problem

When I take a hard turn, the arms look broken. Look at 05, 06, 09, 11, 14, 15, 16 and 18. The wrist seems to fold and the outside forearm shoots out sideways. We already tried to fix this once and it still looks wrong.

Tell me:

1. What a real rider's outside arm, inside arm, wrists, elbows, shoulders and head do in that same turn, step by step, from the start of the turn to settled.
2. What ours does instead, photo by photo.
3. Whether the main cause is the elbow direction, the shoulder position, how far the head trails the bike, how the hand sits on the grip, the arm model itself, or the camera. Pick the main one and say how sure you are.

How ours works now, so your fix fits:

- The hands are locked to the grips. The elbow is worked out from the shoulder and the hand (two bone IK).
- Each arm is one mesh with five bones: hand, wrist, forearm, elbow, upper arm.
- The shoulders follow the bike about halfway and the head the other half. The head can trail the bike by up to 22 cm sideways.
- The bike leans up to about 45 degrees. The camera only tilts up to 14 degrees.
- The camera is at the rider's eyes, 1.27 m up, tilted down 19 degrees. The vertical view angle is 72 degrees and widens by up to 15 at top speed.

## Then judge everything else

Go through each of these. Compare to real GoPro footage, not to other games.

1. **Camera:** height, angle, lens width, lens curve, tilt in turns, where the horizon sits. Does it read as a helmet cam, a chest cam, or a game camera?
2. **Hands, gloves and sleeves:** grip, fingers on the levers, cloth folds, thickness, color, seams, how the cuff meets the glove
3. **The bike:** paint, plastic, metal, tank shape and size on screen, screws, wear, dirt, reflections
4. **Windscreen:** tint, edges, reflections, scratches, bugs, bending of what's behind it
5. **Dash:** size, glow, glare, how readable it would be on a real camera
6. **Key strap:** weight, how it hangs, how the letters read
7. **Lighting:** sun direction, shadows on the bike and arms, contrast, exposure, black areas with no detail
8. **Road and world:** asphalt, lines, scale, horizon, sky, haze
9. **Speed:** do 21, 114 and 315 mph look different enough? Motion blur, shake, what should streak and what should stay sharp
10. **Camera feel:** grain, compression, sharpening, color, highlights, vignette, rolling shutter

Some photos are brighter than others (compare 04 and 08). We don't know why yet. Tell me which version looks closer to real, and what you think causes it.

## What you can't see

These are still photos, so you can't judge movement or sound. If you need video to be sure about something, say so and tell me exactly what to record.

## Keep these, I already decided

- Flat matte black bike. Not glossy.
- Tall tinted windscreen with no line across the top. No mirrors.
- Small lit dash, some chrome, white left switches, red horn button.
- Red key strap. The words on it are a placeholder for the game's name.
- Black gloves and black sleeves.
- The bike should feel heavy. The rider ducks in turns and at high speed.
- White lines should smear at speed. No fake smear painted on the road.
- The empty test road is on purpose. Traffic, buildings and the highway come later. Say what the world will need, but don't let "it's empty" be your main answer.

## Limits

- It has to run in Roblox Studio with Luau, at 60 fps on a normal PC. Phones may come later.
- No real motorcycle brands or logos.
- Don't invent Roblox features, settings or asset IDs. If you aren't sure something exists, mark it "check this".
- Tell me when Roblox can't do something, and give the closest thing that works.

## How to answer

Use simple words. I'm new to coding.

1. **The short answer:** the 3 things that most give it away as fake, in one line each.
2. **The arm problem:** your full answer to the section above, with target numbers I can use: wrist bend limits, elbow height and distance out, shoulder position, head trail, and how those change from the start of the turn to settled.
3. **Problem list:** a table sorted by how much each one hurts the realism. Columns: what's wrong, photo numbers, what real footage looks like, how to fix it in Roblox, how hard (easy, medium, hard), how sure you are.
4. **What already looks good:** so we don't break it.
5. **Fix order:** small steps, one at a time, with what I should see after each step so I can tell if it worked.
6. **A prompt for Claude Code:** one block I can paste to my coding AI with your fixes and exact numbers in it. Have it do only the arm problem first, then stop and show me photos.

Be blunt. Don't be nice about it. If something is fine, say it's fine and move on. Describe only what you can actually see.
