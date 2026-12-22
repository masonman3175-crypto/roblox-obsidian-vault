---
type: map
owner: shared
status: building
sources:
  - https://create.roblox.com/docs/discovery
  - https://create.roblox.com/docs/production/game-design/onboarding
  - https://create.roblox.com/docs/players/loading-screens
updated: 2026-12-21
---
# Rooftop Lobby Brief

> Built 2026-12-21 as the Sky Garden. What exists and how to test it: [[Park It Anyway - Sky Garden Lobby]]. The garage departure flow is still only a plan.

Developer questionnaire, 2026-12-21. This supersedes the previous showroom concept in [[Apex Tower]]. **Design only. Lobby only.** Wait for the developer's visual references and layout feedback before changing Studio. The prior screenshots show the rejected build.

## What the player should feel

A relaxed rooftop gathering above a city full of ridiculous vehicle stunts. Spawn on foot as yourself. Walk to the rail, see a bus fly across an intersection below, then find the way to join in. The view and scale of [[Park It Anyway City]] are the attraction. No stage, skyline-blocking monument, full-size truck on a podium or generic tuning machine.

## Proposed layout for review

Try three connected areas on one medium-large, open-air roof. Use the existing roughly 126-stud diameter deck as a first scale reference. All dimensions and placements are proposals (unverified). Keep the middle open.

~~~text
                 CITY AND ACTIVE INTERSECTION BELOW
              curved glass rail · uninterrupted view
            ╭─────────────────────────────────────╮
           /   shaded seating         open terrace  ╲
          │    low planting       sightline    GO DRIFT ›
          │                           ↑         walk-in gate
          │   CARS                    │                    │
          │   floating mini        gathering      EFFECTS  │
          │   rotating model         space        samples  │
           ╲                         ↑                    /
            ╰── records / rewards   SPAWN   roof access ─╯
~~~

- **Arrival and overlook.** Face outward from a recessed rooftop access door. Put the intersection below the player's eye line, visible on approach. Keep the glass railing narrow and low planting off the viewing axis. Arrange seating in conversational groups with room to walk behind. Leave a clear standing area at the edge. Chase an actual view of other players, with movement from the tram later when a server is quiet.
- **Shops.** Two staffed-looking counters built into opposite edges, each with its own silhouette. At Cars, float one miniature, fully colored, slowly rotating aspirational vehicle above the awning. Keep it small. A supercar can be a rare prize. Ice cream trucks, school buses and vans still define the game. At Effects, show a short sample of a trail or skid on a loop. Keep smoke away from the camera. Display products and use functional signs only.
- **Departure.** A bold architectural opening to the right of the view. Frame the skyline through it. Test a 25–35 stud walk from spawn with the gate visible immediately. Keep it optional to visit either shop. Try a checkered threshold and one clear label, **GO DRIFT**. No accidental launches just for walking past.

## Player flow

1. During real loading, show a designed title card over a city still. If the city is ready, a live view can replace it. End as soon as the roof, avatar and controls are ready. Do not enforce a 15–20 second delay. [Roblox discovery](https://create.roblox.com/docs/discovery) describes meaningful play and early exits. It does not establish a universal one-minute pass rule. [Onboarding](https://create.roblox.com/docs/production/game-design/onboarding) favors reaching enjoyable play quickly.
2. Spawn the player's own Roblox avatar on the rooftop, with a clean outline, readable custom nameplate and subtle equipped aura or trail. Use a matching identity card for the vehicle while driving. Check readability with a crowd and limit distant effects.
3. At the gate, show owned vehicles with a rotating preview, current selection and one Drive action. Default to the last driven vehicle or starter. Cancel returns to the roof. Keep purchasing at Cars. No paint, wheel or mechanical editing.
4. When the server confirms ownership and reserves a clear exit, cut to a short shot of the street-level door lifting and the chosen vehicle rolling out. Match to the chase camera and hand over control quickly. No long forced intro on repeat runs. If blocked, wait safely or return to selection.
5. Return route undecided. Prototype a stopped-only Return to Roof action first. A marked garage re-entry is an alternative. Prevent returning mid-impact or interrupting shared launches.

## Visual direction

- Midpoint on the realism scale. Familiar contemporary American city architecture in a fictional setting. Use Japanese or industrial details sparingly. Detail comes from construction, proportions, glazing depth, intentional silhouettes, shadows and usable furnishings. No photoreal texture downloads. Inspect at avatar height and close range.
- Mute the building colors slightly. Preserve bolder color and outlines on vehicles, parking targets, shop merchandise and the main entrance. Bright afternoon, golden hour and night are desired lighting moods. Test the same roof from spawn in all three before deciding a cycle. No global changes now.
- Prefer a mix of suitable existing assets and custom Blender pieces. Check materials, scale, joins, bench placement and railing seams. Test for flickering at multiple distances. The old truck's disconnected wheel guards are a separate vehicle fix.

## Feature decisions

| Priority | Decision |
|---|---|
| First proof after approval | Physical rooftop spawn, walkable sightlines and gathering space, two stand silhouettes, obvious gate, starter selection and garage handoff. No new economy required for this test. |
| Wanted later | Vehicle purchases, trails, auras, skid effects, smoke, tint, selected vehicle-specific skins, daily rewards and a leaderboard. Determine the ranking metric after the multiplayer loop is established. |
| Tentative | Gameplay-earned upgrades, very simple missions, paid private servers. 100 Robux was floated only. No price selected. Paid items stay cosmetic. |
| Excluded | Detailed paint and wheel editor, player vehicle inspection, driving parties, suspension test, drift practice, dedicated spectator system. |
| Deep backlog | Other rooftop viewing spots. Do not implement. |

## Before any implementation

- Collect references and compare two eye-level compositions from the same spawn. Include a phone crop. Ask whether the player can identify where to play and see the action below without UI arrows. Avoid committing to a theme or naming the building before review.
- The current server creates and seats a truck on join. The client camera follows that chassis. Review those dependencies before enabling on-foot spawn. Keep a reversible test switch. A lobby camera alone cannot meet the walking requirement.
- Check a quiet server, crowded roof, two drivers requesting the same exit, canceled selection and garage return. Measure join to movement, movement to gate, gate to driving and first satisfying collision. Keep the earlier city issues separate.
