---
type: system
owner: flow
status: idea
sources: []
updated: 2026-12-20
---

# Park It Anyway

**Start with [[Park It Anyway Build Order]].** The updated free-drive plan lets multiple drivers use open bays in one lot. A few clearly marked cars can cross another driver's route. The gold taxi relay below is an optional later mode. See [[Park It Anyway Driving and Impact Feel]] and [[Park It Anyway Flying Cars and Dodges]] for the current mechanics and tests.

**Drift a bus sideways into a space made for a scooter. Let go. Both rows of cars go flying and you drive away with the spot.**

Revised after the developer's blind test in [[Three Games Worth Testing]]. This is a proposed solo-first arcade driving game. All tuning, feasibility and retention predictions are (unverified). The first test is whether a precise hit feels better than a glorious miss.

## What the player does

Picture a parking lot with a long curb, two lines of empty toy cars parked nose to tail along it, and a glaring green gap between the lines. The bus comes in from across the lot. A clean drift puts its nose and tail in line with the two rows. The painted gap stays visible from the chase camera.

1. **Enter at speed.** Spawn already rolling toward a forgiving first gap. Steer with a thumb or keys. Hold the drift button while turning to swing the rear out. The bus scrunches lengthwise, the suspension leans, and a rising squeak tells you the springs are loading. Sliding builds power. Waiting stationary adds none.
2. **Choose the moment.** The projected front and rear bumpers mark who will get hit. Both light up when centered and aligned. Release the same button to expand along the bus's length. No separate parking brake or power meter.
3. **Make room.** The lot checks the compressed footprint at release, before the panels pop open. On a clean park the tires bite, the spot flashes green, the bus snaps to full length and BOTH ends launch the adjacent cars down their rows. A split-second freeze on the flying cars sells the double hit. A little receipt pops out of a meter reading “PARKED.” Keep steering live.
4. **Leave in style.** A clean park gives a short boost as soon as you accelerate. Steer back into the open lot toward the next gap. No forced pause, results screen or teleport. Keep rolling or take a moment to watch the pileup.

| Release | Immediate feedback | What the driver learns |
| --- | --- | --- |
| Early or sideways in open space | A springy hop and tire chirp, no forced reset | Get closer or rotate farther |
| One end lined up | Launch a nearby car, recoil away and keep drifting | The other end could have reached the second row |
| Both ends lined up in the gap | Two chains of cars tumble outward, clean park sound, exit boost | Aim the next pullout toward another gap for a streak |

The double launch should be the best feeling in the game even with the score hidden. Cap secondary impacts from a one-ended hit so a lucky graze never outperforms a deliberate double. Keep the fun part of missing.

## Why the next lap changes

Each run starts with the full spring effect. Alternate short easy gaps, angled rows and narrow bays beside ramps. Try banking a launched car over a fence into a stack of empty delivery vans. Take the nearby easy park to extend a streak or carry more speed through a bend to reach a valuable double row. Use tire marks and a brief marker at the previous release point to help the player correct their next attempt.

**Progression after the driving works.** Earn vehicle sidegrades through driving challenges. A short ice cream truck turns sharply, a bus reaches farther and a limo can sweep the widest row but needs a better angle. Try a free tuning tree with tradeoffs such as quick drift recovery versus stronger launch, or acceleration versus top speed. Let players swap setups freely. Keep friend challenges on equal specs. Sell cosmetics such as paint, tire trails or horn sounds only if players want them.

## Earlier multiplayer pitch for a later relay mode

Start with a friendly **tandem run**. Drive the same small lot together, with separate marked bays and no collisions between players. A clean hit sends a distinctive gold taxi across the middle ramp toward a partner's lane. They can time a spring release to volley it through a rooftop goal. Either player can start the chain. A miss rolls harmlessly into a return chute. Both keep their individual scores. Solo players get a banked return off a backboard for the same trick.

Prototype the solo shot before promising the tandem feature. For a first two-player test, just compare both players' best three-park streaks in adjacent lanes. Confirm one player's launch never removes another player's target. Keep outbound cars out of active bays until they reset. Refill a row only when its approach is clear and no driver is lining it up. Always leave a second bay open.

## Smallest experiment

- One open lot, a stock bus, three resettable gaps, a ramp, and two rows of six empty props per gap. No free-roam city, police chase, progression or store. Give a first-time driver a big double launch within the first bend.
- Compare two versions on the same course. A uses the folding spring above. B uses a normal drifting truck whose perfectly timed handbrake release in the bay kicks both rows outward. Match the payoff and keep the score hidden. Alternate which one people try first. If the spring makes handling worse and nobody misses it, keep the simpler control and drop the folding promise from the artwork.
- Watch five fresh players, including at least three on phones. Proposed decision rule — at least three deliberately line up another double after experiencing a miss and a clean park. Record what they repeat without being asked. If free smashing wins, test a stunt-driving score attack with parking bays as optional launch pads. Do not force parking by adding a bigger number.
- Check for accidental activation during ordinary drifting, low-speed farming, awkward camera occlusion, overlapping resets and confusing recoil. Test a full double launch on a modest phone before expanding the lot.

## What Joyride gives us

[[Project Joyride - Game Hub]], [[Joyride Tuning Log]] and [[Joyride Test Results]] describe arcade steering, a 16-degree drift roll target, predicted impacts, grouped launches, skids and a camera that responds to speed. These are starting references. The developer remembers a later police and garage variant. Its source and current status are (unverified). [[Joyride Known Issues]] reports Studio-only source and untested multiplayer in the recorded version.

For a future approved Studio prototype, verify the active place and contract first. Keep the driving chassis stable while the visual panels fold. Use a separate simple footprint for aiming and release tests. Give the server authority over hit eligibility, speed limits, target availability and rewards. Let clients animate bounded arcs for most empty cars. A shared gold taxi needs one server-validated path and timing window. Avoid a fleet of networked physics cars. This plan has not been performance tested.

## Thumbnail brief

Keep the yellow accordion silhouette from the [original concept](../../../Assets/Game%20Shortlist/2026-12-20-parking.png). Show the exact instant it springs open with smoke curling off the tires, a red car flipping left and a blue car flying right. Keep the green parking outline visible under the bus. Without that outline the image could promise a generic crash sandbox.

Related · [[What Made Us Want to Click]] · [[First Playtest Protocol]]
