---
type: system
owner: flow
status: planned
sources:
  - https://arxiv.org/abs/2208.06155
  - https://www.sciencedirect.com/science/article/pii/S1875952118300879
  - https://www.unrealengine.com/developer-interviews/three-fields-entertainment-explains-how-they-evolved-burnout-arcade-racing-formula-dangerous-driving?lang=en-US
  - https://create.roblox.com/docs/production/publishing/accessibility
updated: 2026-12-20
---

# Park It Anyway Driving and Impact Feel

Design target for [[Park It Anyway]] · [[Park It Anyway Build Order]] · [[Park It Anyway Flying Cars and Dodges]]

**The driver should be able to tell a clean park from a graze by sound alone, then again with sound muted.** Let go, feel the weight transfer, watch the two ends fire, see the opening for the next drift. Keep the steering responsive throughout. Treat every new number below as a starting experiment (unverified).

## Evidence behind the choices

- [[Joyride Tuning Log]] and [[Joyride Test Results]] are our best local references. Joyride V2 reached 115 studs/s, recorded roughly 48° of slip in a test and rolled up to about 19° through a switch. The developer enjoyed sliding and group impacts. Measure the actual current build before copying those settings.
- The developer remembers a small pause right before contact. The notes confirm cosmetic slow motion during groups and describe custom audio as off. They do not confirm a separate pre-hit freeze. Capture frame time, contact time and playback speed on the old build before deciding which effect to reproduce.
- [Research on impact feedback](https://arxiv.org/abs/2208.06155) identifies hit stop, coherent sound and camera control as promising contributors in action games. The evidence is observational. A [3,018-player action RPG study](https://www.sciencedirect.com/science/article/pii/S1875952118300879) found worse results at both absent and extreme feedback than at intermediate settings. Neither study determines timing for this driving game.
- In a [Three Fields interview](https://www.unrealengine.com/developer-interviews/three-fields-entertainment-explains-how-they-evolved-burnout-arcade-racing-formula-dangerous-driving?lang=en-US), developers describe tuning the handling to make high-speed turns attainable. Use the same question here. Can a novice make the fun turn before mastering the brakes?

## One drift, broken down

| Moment | Driver action and response | What could fight it |
| --- | --- | --- |
| Takeoff | Throttle moves the truck immediately. Brief rear squat, front lift, engine pitch rising and ground stripes moving faster. | A big camera lurch hides the first gap. Keep the horizon level. |
| Speed | Tie pullback and field of view to smoothed forward speed. Use roadside posts and lane dashes to show motion even at fixed FOV. | Lateral drift, landing recoil or reversing should not pump the lens. Keep speed lines peripheral. |
| Turn-in | Front wheels bite first, body follows with a delayed lean. A wide trailing camera leads slightly toward the intended path. | A camera glued to chassis yaw whips around during a slide. Blend direction of travel with steering and cap yaw lag so the exit remains visible. |
| Drift | Keep Joyride's handbrake input. Drop lateral grip smoothly, retain forward momentum, let countersteering catch the slide. Tire squeal, smoke and continuous skid ribbons follow actual tire slip. | A held button at rest must not make smoke, charge power or score. Keep marks distance-spaced, skip airborne wheels and break trails across resets. |
| Load | Fold the bus progressively after a committed slide. Panels stack, wheel pairs track the ends, a short ratchet accelerates to a single ready click. | A repeating max-power alarm gets tiring. Do not make the car randomly twitch at full charge. Keep the full-strength opportunity on the first corner. |
| Aim | Mark where each bumper will land. One lit bracket means a graze, two brackets lock into a complete outline for a double. Include shape and distinct clicks. | Markers disagreeing with the server destroy trust. Share the same footprint and tolerances. A slight exit tolerance can stabilize the preview, but the authoritative window must match. |
| Release | Evaluate once at the start of the release, before expanding. The car unfolds along its own length and the targets move away from the two ends. | A long unfolding animation must not change which cars count as hit. Keep the chassis independent of decorative folds. |
| Land | Tires bite, suspension dips, shoulders of the bus settle and a small receipt appears by the meter. Give the driver a clean view out. | Forced camera cuts, a full-screen result or stopping the controls ruin linked drifts. |
| Leave | Brief stored boost on next forward throttle while aimed into clear pavement. Give it a short expiry and a visible cue. | Never auto-launch into a hazard. Suppress during reverse, recovery or immediately before an occupied crossing. No boost stacking. |

### Input and parking geometry

- **Keyboard.** Keep W/S, A/D and Space from Joyride. **Phone.** Offer auto-throttle plus left-thumb steering, right-thumb hold/release drift and a separate accessible brake/reverse. **Gamepad.** Analog steering, triggers for drive/brake and one drift button. Keep the parking action possible with two thumbs, no camera drag or third finger. Prevent accidental releases on UI focus loss or touch cancellation. Cancel the charge on reset, seat loss or disconnect.
- **The fold has to matter.** Measure normal length, compressed length and width on the actual rig. Make the first bay longer than the compressed vehicle but shorter than the extended one. Use soft target proxies and a stable drive collider so invisible ends cannot hit first. Keep solid scenery beyond the extended envelope. Never unfold into a wall.
- **Contact priority.** In an active bay, suppress the generic crash response for the two addressed cars during the approach. Otherwise the driver can launch both before releasing. A pass without a valid release gives at most an ordinary glancing hit and no park. Outside bays keep casual smashable props. Commit to the spring only near a marked target or valid prop, so a normal handbrake exit doesn't explode.
- **Try this first.** Full load after about 0.6 s of sustained lateral slip at speed. Give useful partial power immediately. Center in the painted rectangle with both compressed ends inside and heading within roughly 20° of the curb in either direction. Test a wider first bay. Use actual footprint corners for fit, not just the center dot. A full release sweep must reach one target at each end. Miss one and it is a graze. Display the missed end for one beat.
- **Avoid a one-frame trick.** A 6-stud margin along the approach at 60 studs/s gives only 100 ms. Measure the velocity component crossing the opening, not total speed. Lengthen the clear area or add gentle grip once a driver lines up. Aim for a measured 250–400 ms valid beginner window. Widen the geometry before adding hidden auto-parking.
- **Control comparison.** Start with the same chassis, view, approach and final blast. Version A compresses and has to fit. Version B uses a normal truck and a timed handbrake release through a wider marked pocket. Keep comparable success windows. The point is to discover whether squeezing adds an enjoyable decision.

## Impact choreography

Use one local director for the whole burst. These offsets are relative to contact. They overlap and never delay the actual result.

| Time | What to show and hear | Limits |
| --- | --- | --- |
| Last ~120 ms of alignment | Ratchet tightens, two outlines meet, engine briefly ducks in the mix. | Only when lined up. Cancel quietly if the driver pulls out. No prediction of a guaranteed score. |
| 0 ms | Trigger immediate suspension dip and spring snap on release. Play a short mechanical click. | Client can anticipate its own controls. Wait for confirmation to grant the park or broadcast a launch. |
| 0–50 ms at confirmed contact | The nearest cosmetic body visibly compresses against the bumper. One dry metallic crack over a bass thump. | Compare zero, 33 and 50 ms visual holds. At 60 FPS these are about zero, two and three frames. Never block a render frame or pause a shared car. |
| 50–220 ms | Front and rear cars separate. Short sparks at contact, wheel spin, one damped camera impulse. Next cars ripple outward at ~60 ms intervals. | Shift the whole local sequence to the confirmed start. Late events skip elapsed beats. No camera kick per car. |
| 220–650 ms | One hero tumble above the roofline, a loose hubcap and distant alarms. For exceptional doubles, stretch the local tumble briefly. | Slow only noninteractive flourishes. Do not slow shared car bodies, score windows, drivers or warnings. Skip this beat during a threat. |
| 650–1400 ms | Heavy landing, a lighter secondary clunk, suspension settles, parking confirmation, next target. | Let the driver steer away earlier. No mandatory wait. Distant players get a spatial impact, no borrowed camera shake. |

**Test the remembered stutter separately.** At 115 studs/s, a real 50 ms driving freeze shifts the expected position by 5.75 studs. Start with the anticipatory sound dip and a visual squash on contact. Compare against no dip and no hold on the same saved approach. If testers call it lag or start releasing early, remove the hold first. Never add an intentional frame stall.

## Give each material a personality

- **Compact.** Quick tip off the struck corner, high tumbling arc, tinny ping and a wobbling bumper. Good for teaching cause and effect.
- **Sedan.** Longer broadside slide and one roll. A pitched hood and scraping roof make the mass visible. Use this body for shared crossings.
- **Van.** Slow lean, reluctant lift, loud low landing. Keep the flight short so it doesn't cover the entire lane. Silhouette and timing should communicate weight before any stat label.
- **Driver.** A springy nudge on a graze, grounded double on a clean hit. Keep recoil visual at first. Do not randomly wrench steering or throw the player's own vehicle. Repair decorative wear automatically on the next clean park.

## Camera, mix and interruption rules

One camera controller owns the final transform and FOV. Joyride's documented starting reference is 17–37 studs back, height 9–16, FOV 67–95, speed lines above 55 studs/s. Compare with a calmer cap near 85° on phone. Freeze the zoom target during fine alignment, then ease out. Check fold silhouette, both ends, exit and incoming approach on the narrowest screen.

| Simultaneous events | Which wins |
| --- | --- |
| Warning during a celebration | Warning path stays visible. Cancel shake and slow effects, soften music and collision tails. Never hide an active marker behind a banner. |
| Multiple cars cascade | Play one main impact, two quieter staggered accents, one combo cue. Use distance attenuation, a limit on simultaneous voices and tiny pitch variation on repeated debris. |
| FOV kick plus camera shake plus body roll | Body carries the lean. Keep the horizon calm. Add at most one short camera impulse, then return to the existing follow spring. |
| Boost, skid and speed effects compete | Ground skid marks explain the line. Reduce smoke and streaks first. Keep arrows and the road clear. |
| Perfect park while another player drops a target | Only the accepted result celebrates. A lost target gets a clear lane and preserved streak. No false “miss.” |

Keep major flourish cooldown near Joyride's 3 s as a starting comparison. Each double still gets an immediate response during cooldown. Split engine, impacts and music controls. Test with all audio off. Follow [Roblox accessibility guidance](https://create.roblox.com/docs/production/publishing/accessibility) for reduced UI motion and non-color cues. Extend that preference to turn off shake, speed lines, aggressive FOV kicks and slowdown. Keep skid marks, silhouettes, directional warnings and score feedback. See [[Juice with an off switch]].

## Rewards that teach

A basic hit acknowledges contact. A graze shows which end connected. A clean park shows both rows and grants one streak step. A dodge gives a separate one-shot style acknowledgment. Award each confirmed event once, cap secondary contributions and never pay for damaging another driver. Show a brief local best after a run rather than a permanent wall of stats. Make score and shop disappear for early tests. If people stop wanting another run, the handling or outcome needs work.

A garage comes later. Grant challenges for different skills such as a reverse double, a three-bay route or a deliberate redirect. Test drift recovery versus launch strength as a reversible free choice. Normalize multiplayer comparisons. Never let upgrades change another person's warning time, collision rules or unavoidable risk.
