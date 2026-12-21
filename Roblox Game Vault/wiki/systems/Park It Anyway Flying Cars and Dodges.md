---
type: system
owner: flow
status: planned
sources:
  - https://create.roblox.com/docs/physics/network-ownership
  - https://create.roblox.com/docs/scripting/security/client-server-boundary
  - https://create.roblox.com/docs/reference/engine/classes/WorldRoot
  - https://create.roblox.com/docs/workspace/collisions
  - https://create.roblox.com/docs/scripting/events/remote
  - https://create.roblox.com/docs/reference/engine/datatypes/DateTime
  - https://create.roblox.com/docs/studio/network-simulator
updated: 2026-12-20
---

# Park It Anyway Flying Cars and Dodges

For [[Park It Anyway Build Order]] and [[Park It Anyway Driving and Impact Feel]]. This is an engineering proposal for [[Park It Anyway]]. All quantities, flight tuning, names and player responses are (unverified) until tested. No live contract changes.

**One driver gets the thrill of launching a row. Another gets one fair chance to dodge. Everyone else gets the spectacle without losing control.** Treat the flying cars as a deliberately staged stunt. It should look loose and heavy, while the few decisions that matter stay predictable.

## What everyone shares

| Object | Who decides | What the player experiences |
| --- | --- | --- |
| Driven vehicle | Responsive local handling if the current rig supports it. Server checks plausible motion, ownership and outcomes. | Drive through other player vehicles without physics grief. Never let another driver resize, spin or launch your chassis. |
| Parked target | Server assigns a slot, proxy, version and readiness. Clients show intact body. | A stable thing to aim at. The target is queryable but cannot physically block the slide. |
| Shared flying shell | Server specifies the launch and ground contacts. Nearby clients play the same path at the same time. | Other people see which cars got launched, in the right direction. Most land in recessed prop areas away from traffic. |
| Marked crossing | At most one shared shell per qualifying park may enter a designed crossing. Server tracks its simple moving volume. | One striped car with a shadow and warning can produce a near miss. The rest of the pileup cannot score a collision. |
| Loose pieces | Client-only, short lived, no gameplay collision, no touch or ray queries. | A hood flicks, tires kick, glass glints and trim falls clear. Distant or slow devices can omit these without changing the outcome. |

Do not let unmarked shells appear to strike a player and pass through them. Keep them inside prop bays, past the curb or visibly above clearance. If the lane is occupied, choose an alternate outward arc before launch. Use collision groups and explicit query filters. [[Joyride Test Results]] records a prior group mismatch that silently broke hits. Keep a fixture that proves proxies are found and visual parts are excluded. [Roblox collision filtering](https://create.roblox.com/docs/workspace/collisions).

## How an empty car should break loose

1. **Resolve contact.** Identify the side struck, point relative to the center, driver's travel direction and speed into the contact. Use the contact-normal component for force and tangential speed for scrape and spin. A grazing corner should pivot the car. A square broadside should shove it sideways. On spring release add bounded outward speed along the vehicle's front and rear axes.
2. **Show resistance.** Tilt the shell away, squash the struck suspension, let the far wheels lift first. A brief bumper flex says “heavy.” Do not switch from parked to a generic spinning cube at full speed.
3. **Animate a body, not a debris explosion.** One rigid central shell, sprung wheel offsets, a hood with a limited hinge animation and one loose trim piece. Corner impacts yaw, low broadside impacts roll, rear lifts pitch. Pick spin sign from the contact offset. Cap rotation so the car silhouette is still readable. The wheel on the ground stops spinning first.
4. **Stage destruction by severity.** Scrape gets paint streak and rattle. Medium hit swaps a bumper to a dented variant. Hard launch buckles one panel and pops a hubcap on landing. Keep a small pool of pre-authored swaps. Never fragment the entire mesh or simulate every bolt. Cap persistent damage at the current attempt.
5. **Land with a second beat.** A leading corner reaches the ground, the shell rocks onto its side, rebounds smaller, scrapes and settles. A van can skid while a compact tumbles. Clip flight at ground geometry and cap bounces. Do not run tires directly through the floor. Reset all wheels, panels, transparency, trails, audio and damage when recycling.
6. **Chain intentionally.** For a first bay, allow each primary end to trigger at most one neighbor outward after a short delay. Mark those slots in a single server transaction. Secondary effects cannot start another chain or spawn another crossing. Expand to a six-car row only after profiling. Use one event for the burst, with staggered offsets. No physical domino reaction across the whole server.

### Geometry and time

Use an authored flat landing pad first. For an arcade path, interpolate horizontally from launch to landing over duration T. For normalized time u = elapsed / T, add **4 × height × u × (1 − u)** to the straight vertical interpolation. That gives zero offset at the ends and the chosen height halfway through. Place the pivot above the road by the shell's supported extent at touch. Add one shorter arc and a braking slide if clear. Avoid steering the path toward a particular player after launch.

Starting illustration: 48 studs sideways in 1.2 s with a 12-stud rise gives 40 studs/s horizontal speed. With equal-height endpoints, halfway through it is 12 studs above the start. A driver safely below that arc must never be called hit by its ground shadow. Differentiate the projected path from the actual low landing band. Sample the swept volume against scenery and reject routes through signs, exits or overhangs. A decorative throw and a shared crossing can use different flight lengths.

## A fair crossing in free mode

### Route design

Design one open crossing on a straight away from spawning, turn-in, parking, exit boosts and blind corners. Paint a lane with an escape shoulder and a second line for drivers who want to pass underneath. Mark the landing strip permanently, then animate it only when a flight is committed. Give the car a distinctive striped roof and a moving shadow. Use a directional whistle plus a shape cue on the correct edge of the screen. No mandatory camera turn.

The **source** is another player's confirmed perfect park. The **destination** is always a prebuilt piece of road. A good dodge should feel like seeing a stunt coming, never like a homing attack. Where more warning is needed, let the launched car hit a visible ramp and travel along a raised chute before its low pass. Count that travel as part of the warning. A 1.2-second arc alone may be too short. Do not hold the shooter's impact to buy time.

### Decide whether the crossing is safe before enabling it

1. **Predict the conflict.** At release, project nearby drivers' plausible routes over the next short interval. Compare their arrival windows with the low part of the selected flight. Require continuous visibility and a clear lateral escape or measured stopping distance. Check both directions. Exclude new spawns, reset drivers, parking attempts and drivers already reacting to a threat. Never select the same driver repeatedly to increase difficulty.
2. **Reserve the lane.** Start with one active crossing for the entire prototype lot, one at a time per driver, at least six seconds between warnings for any driver and an eight-second crossing cooldown after clearance. These are conservative experiments. If two launches coincide, both keep their parking payoff. Only the first eligible one uses the crossing. The other goes into the safe prop area.
3. **Give enough usable notice.** Measure time from the first visible or audible cue on the receiving device to the earliest possible overlap. Start by testing at least 1.5 seconds of usable notice. Add observed network/render allowance and increase the budget if actual steering needs longer. Keep an unoccupied lane or brake zone open. If the test cannot guarantee room, keep the launch decorative.
4. **Lock the path.** Announce direction, landing band and time. No retargeting. Newcomers entering after the warning receive visual-only treatment. A delayed event, missed warning or obstructed escape must never cost points, steering or a streak. If the server cannot establish eligibility, withhold the bonus and keep the result harmless. Do not use client claims to grant a dodge.
5. **Resolve once.** The driver can pass before, beside, safely underneath, or brake short. Give a close whoosh and a little trail for a real near miss. A clip gets a soft clang and cosmetic wobble, with no forced spin, damage, lost progress or attacker reward. Safe driving earns a clean pass. A bonus requires a real, close, avoided conflict. No penalty system until testers consistently report control.
6. **Clear.** The crossing shell slides into a fenced runout. Remove its marker promptly. Cooldown starts at clearance. All drivers keep playing. Do not let a distant event trigger danger UI or cinematic slow motion on everyone's screen.

### Worked layout check

Measure the response of the actual vehicle first. Let required lead be noticing time + measured time to move one safe lane + safety margin. Add network/render allowance for scheduling. For example, 0.40 s to notice + 0.80 s to move + 0.30 s margin = 1.50 s usable. With 0.25 s allowance the server needs 1.75 s before potential contact.

| Approach speed | Minimum travel at constant speed over 1.75 s |
| ---: | ---: |
| 45 studs/s | 78.75 studs |
| 75 studs/s | 131.25 studs |
| 115 studs/s | 201.25 studs |
| 140 studs/s hypothetical boost | 245 studs |

These are sightline starting points before vehicle lengths, changing speed and the length of the landing zone. Use the fastest plausible approach, including boosts. If there are only 100 clear studs at 115 studs/s, the driver arrives in about 0.87 s. **Remove that threat route.** Do not tell the player to react faster. At that speed start the blockout with a clear straight longer than 201.25 studs plus the buffers. Use a slower measured approach or a longer route when space is limited.

## Shared state and server decisions

- **Intents only.** Driver inputs may request drift start and release with a bounded sequence ID. Validate driver, seat, current vehicle generation, finite values, rate, input order, plausible route, speed, heading, duration and distance. Never accept a client's hit list, launch force, park grade or score. Discard impossible jumps and clear movement history on a legitimate reset. See [network ownership](https://create.roblox.com/docs/physics/network-ownership) and [client/server validation](https://create.roblox.com/docs/scripting/security/client-server-boundary).
- **Resolve moving contacts.** Keep a short server history of plausible poses. Use a bounded delay allowance from measured playtests. Test initial overlaps and sweep between accepted poses. At 115 studs/s, a 100 ms sample gap spans 11.5 studs. A single point check can miss a car. Rotation and spring expansion also move the ends, so sweep both ends in substeps and deduplicate target IDs. [WorldRoot.Blockcast](https://create.roblox.com/docs/reference/engine/classes/WorldRoot#Blockcast) returns the first collision and misses initial overlaps. Use nearby proxy overlap queries followed by precise footprint checks for multiple targets. Do not count a bounding-box overlap alone as a perfect park.
- **Claim a bay once.** Use an approach gate and short nonrenewable reservation only for a driver actually lining up. A second driver sees a busy outline and a suggested alternative. Release on timeout, exit, reset or disconnect. Close calls decided on the server retain the losing driver's previous streak and do not consume their attempt. A reserved pair cannot also be scattered by a free impact.
- **One decision per action.** Commit the release result, occupied slots, path IDs, crossing reservation and reward once. Broadcast a [RemoteEvent](https://create.roblox.com/docs/scripting/events/remote) with event ID, slot IDs and versions, release class, start time, endpoints, duration, arc height, spin, optional bounce, crossing and effect seed. Do not rely on unreliable delivery for a warning, score or reset. Keep local previews reversible and merge confirmation by ID. Never launch the same car twice while waiting for the server.
- **Shared playback.** Use [Workspace:GetServerTimeNow()](https://create.roblox.com/docs/reference/engine/datatypes/DateTime) as a common playback clock. Sample the current phase instead of accumulating local frame deltas. A late packet seeks to the current phase. Never replay an expired collision. On join or streaming re-entry, request active slot states and paths. Ignore older versions after reset. Missing art gets a lightweight visible proxy and the same marker.
- **Determine near misses.** Consider only a moving, warned driver on a predicted collision course at cue time. Sweep the vehicle and shared core over the same interval, checking vertical separation as well as horizontal clearance. Use a forgiving inner collision volume and a small outer band. Compare with the initial projected route. Grant at most one style award per driver and flight for a changed path that narrowly clears it. No farming by idling under an overpass. If timings are ambiguous, never penalize. Keep the first test entirely cosmetic.
- **Lifecycle.** Parked → claimed → airborne → settling → clear → ready, with a version bump on reuse. A driver leaving does not erase a committed flight. Release abandoned reservations and finish existing paths. Refill only when no driver occupies or is approaching the slot. If busy, keep it closed and open another. Disconnect old listeners and reset pooled props. Never return a slot to service just because a fixed number of seconds elapsed.

## Failure cases to force

| Scenario | Required behavior |
| --- | --- |
| Two drivers release on one pair | One accepted result, one reroute, zero double launches |
| Full-speed hit begins already overlapping | Exactly one reasonable outcome, no tunneling or duplicate contact |
| Launcher resets while cars are in flight | Shared flight finishes. No new reward on respawn |
| Driver joins or streams into crossing mid-flight | Correct current pose, no retrospective hit, no late dodge payment |
| One device has reduced motion or slow frames | Same path, timing and clear lane, fewer cosmetic objects |
| Local cinematic is active as a hazard approaches | Cinematic yields immediately. Shared clock and steering continue |
| Car passes overhead | No planar false hit. Shadow agrees with shell height |
| Four drivers trigger back-to-back doubles | One reserved crossing, other launches stay safe, no dense warning storm |
| Target bay cannot refill | No spawning under wheels, clear alternate target, possible recovery when empty |

Use [Network Simulator](https://create.roblox.com/docs/studio/network-simulator) and compare recorded driver and observer views. In the first shared test, a passenger car crossing a lane on time matters more than six detachable wheels. See [[Spatial validation under latency]] and [[Two-client and bad-network scenarios]].
