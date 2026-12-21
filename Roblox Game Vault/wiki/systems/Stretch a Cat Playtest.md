---
type: system
owner: flow
status: idea
sources:
  - https://create.roblox.com/docs/production/game-design/onboarding
  - https://devforum.roblox.com/t/a-simpler-path-to-publish-plus-invite-early-testers/4930524
  - https://create.roblox.com/docs/production/analytics/funnel-events
  - https://create.roblox.com/docs/production/analytics/acquisition
  - https://create.roblox.com/docs/production/analytics/retention
  - https://create.roblox.com/docs/production/experiments
  - https://create.roblox.com/docs/monetize-experiences
  - https://create.roblox.com/docs/production/monetization/regional-pricing
  - https://create.roblox.com/docs/production/monetization
updated: 2026-12-20
---

# Stretch a Cat Playtest

**Pitch feedback, Dec 20.** The developer found the cat cute but felt little urge to try it. Keep this as an alternative. See [[What Made Us Want to Click]] for the next comparison.

**Hold to stretch across a gap. Release when your paws reach the roof. A rescued kitten runs across your back and curls up at home.**

This is a concept to test from zero. The working title, demand, timings and prices are (unverified). No game, ads or products are live. Research and publishing requirements are in [[Roblox Home and Repeat Play]].

## The two pitches

**A · Will I reach it?** The whole cat is a measuring stick. Can someone predict the input from this picture?

![[Assets/Stretch a Cat/2026-12-20-stretch-reach.png|560]]

**B · Who am I saving?** The destination gets the close-up. Does this make people expect a pet simulator instead of a timing game?

![[Assets/Stretch a Cat/2026-12-20-stretch-rescue.png|560]]

These are original AI concept sketches. Recreate the actual play and rescue camera beats in the prototype before using either idea in a listing. Use a close crop of the tabby reaching toward one roof for the square icon.

- **Working title** — Stretch a Cat!
- **Opening description** — Hold to stretch your cat across rooftops. Let go to land your paws and bring kittens home. How many can you save in a row?
- **Before building** — Show one image for two seconds at phone size among other game cards. Alternate the position and which image goes first. Ask “What would you do?” and “Which would you open?” Record their words before revealing the title. A good explanation beats a polite compliment. If people expect pet care from B, use A first and B on the details page. A preference test can't measure live play through rate.

## Why this one first

| Candidate | Image and decision | Reason to repeat | Biggest risk |
| --- | --- | --- | --- |
| **Stretch a Cat!** | Paws just short of the ledge. Release now or wait? | Try a narrower roof or complete a family | After a few landings, timing could become automatic |
| Unzip the Ocean | Drag a zipper down the water to uncover a buried toy. Which seam? | Reveal a new underwater scene | Each surprise needs art. A false choice becomes busywork |
| Don't Drop the Cake! | A cake taller than a doorway. Duck under or take the long path? | Keep one more layer intact on a faster route | Camera, steering and obstacle tuning cost more on phones |

All three should work in an empty server. The cat wins the first test because one control explains the image, skill and collection. The cake is my fallback if people understand the cat but don't care to repeat it.

## One playable minute

| Target from gaining control | What happens | What we learn |
| --- | --- | --- |
| 0–5 seconds | Fixed side view. A tabby on mint, a kitten on pink. One animated “Hold” cue. Press anywhere safe or use Space. | Does the player start without directions? |
| 5–15 seconds | Paws move while pressed. Stripes unfurl with a rising squeak. The first wide roof lights up and a “Release” cue appears. Brief slowdown over the roof. | Is the landing rule legible with sound off? |
| 15–25 seconds | Land and bump noses. The kitten scampers home along the cat. One empty window lights up. On a miss, show the paw print and roof edge together, then spring back in under a second. | Do people see why they succeeded or missed? |
| 25–45 seconds | Two roofs at different distances. Release early for a wide landing or hold past it for a narrow roof with a bow-tie kitten. Both count. Wait for an intentional new press. | Does anyone choose a harder shot? Does anyone initiate another attempt? |
| 45–60 seconds | The next gap varies. The home windows show a missing sibling and the roof where it lives. A free pattern unlocks when the family is together. | Can the player describe a goal beyond score? |

A miss costs only the attempt. Nothing earned disappears. Never start another attempt automatically. The next deliberate hold is the most useful evidence we can collect.

### Smallest build

One camera, two roof shapes reused at different distances, a single cat rig, three kitten variants, three home windows, a best streak and an instant retry. Start with session state only. No plaza, round wait, idle income, currencies, shop, trading, flags to claim or tutorial page.

For a future approved place, use a local input controller in `StarterPlayerScripts` and a shared roof layout in `ReplicatedStorage`. Render stretching locally with fixed head and paw sizes and repeated stripe segments. A server ModuleScript in `ServerScriptService` owns the current gap, validates start and release order, timing and reach, and awards a rescue once. Use a generous landing band and test touch under latency. Never let a client claim a kitten. Confirm the new place contract before implementation.

### What could bring someone back

- **Second attempt** — A near miss teaches “release a bit earlier.” A success opens a choice between a safe roof and a more interesting rescue.
- **Second visit** — Once retries are proven, save the home with three families and a visible next rescue. Make progress deterministic. Let a returning player finish the family they started. No reset for missing a day.
- **With a friend** — Give both players the same five gaps in adjacent lanes, with separate rewards and no waiting. On the last roof, both cats can make a double bridge for a family photo. Solo players still get every kitten.
- **First update** — Test a slowly moving rooftop with a clear arrival shadow. Reuse the same controls and artwork. Compare retries and exits to fixed roofs before producing another district.

## Decide before spending

These are our proposed work limits. They aren't Roblox benchmarks or proof of demand.

1. **Usability.** Run five silent, fresh sessions, including at least three on phones. Use [early tester access](https://devforum.roblox.com/t/a-simpler-path-to-publish-plus-invite-early-testers/4930524) where eligible. Ask people to try the game and stop whenever they want. Provide no instructions. Target four of five making a first rescue unaided within 30 seconds of control. Fix input or readability first if fewer do.
2. **Repeat play.** For ten new testers after fixes, target seven reaching a second voluntary attempt and five starting a third within 90 seconds of control. Include all ten in the denominator, even if they quit. Log load failures separately. Record who retries after a miss and who continues after a win. Ask “What would you change on your next try?” after they stop.
3. **Decision.** If controls are clear but fewer than half start a third attempt, change one thing, such as adding a visible choice of rescue. Repeat with ten fresh players. If it still misses, shelve it and try the cake. If it passes, test a saved family and a return visit with no reminder. Ten testers justify another small build, never a revenue forecast.
4. **Small release.** After checking audience eligibility, show two honest short clips to relevant players where sharing is welcome. One clip shows a miss corrected on the next try, the other a kitten crossing home. Use separate [share links](https://create.roblox.com/docs/production/analytics/acquisition) to compare qualified players, seven-day playtime, D7 returns and 30-day revenue. Keep friends, ads, external traffic and Home separate. Spend zero on ads until a stable build has repeat play and mature cohorts.

### Record one row per test

| Build / source / device | Load seconds | First hold | First outcome and time | Second hold | Third hold | Quit point | What they expected |
| --- | ---: | ---: | --- | ---: | ---: | --- | --- |
| | | | | | | | |

Record elapsed seconds from control, use “never” for actions that didn't occur, omit personal details. Use [[First Playtest Protocol]] for the interview.

### Live measurement

Use a first-session [funnel](https://create.roblox.com/docs/production/analytics/funnel-events) with `AnalyticsService` on the server in a published test. Studio needs local counters. Track join → controls ready → first hold → first resolved attempt → second hold → third hold. Stop at the end of that first session. Keep success, miss distance, first rescue time, which roof, and home completion as separate events. Roblox can automatically fill earlier skipped funnel steps, so putting a successful rescue before a retry would hide failure.

| See this | First thing to investigate |
| --- | --- |
| Few impressions | Audience eligibility, moderation or visibility banner, initial relevant traffic |
| Impressions but low Home PTR | Thumbnail legibility and exact title promise |
| Starts but exits before input | Join latency, phone UI collisions, camera and misleading art |
| Holds but few rescues | Compare release timing on phone vs desktop. Widen the first landing zone |
| Rescues but few retries | Make the next target visible during the celebration. Cut downtime |
| Retries but weak D1 | Verify saves, then test showing the missing family member before exit |
| D1 holds but D7 drops | Test whether one new roof rule changes choices after mastery |
| Good returns, little revenue | Check preview usage, displayed price, ownership and successful grants before adding SKUs |

Use [Creator Hub Experiments](https://create.roblox.com/docs/production/experiments) once traffic can detect a useful difference. Compare one change at a time, for example a wide fixed roof against a wide roof with slowdown. Keep art and rewards fixed. Set the goal, duration and smallest worthwhile change first. Check the estimated detectable effect. Inspect mobile exits and D1 for harm. A noisy result is inconclusive.

## What five Robux can do

Give every player a good-looking free cat. Once they use earned patterns, test one optional permanent sprinkle pattern with a matching tail effect. Show it stretching on their own cat, in an intentionally opened wardrobe with the actual [current price](https://create.roblox.com/docs/production/monetization/regional-pricing). No purchase prompt after failure, paid rescues, better reach, mystery rewards or countdowns. See [Roblox monetization guidance](https://create.roblox.com/docs/production/monetization).

**Illustrative 30-day arithmetic** for 10,000 new players and one purchase per buyer. These conversion rates are invented examples for comparison. Roblox documents a [70% creator share for your own pass sold in your own game](https://create.roblox.com/docs/monetize-experiences). Treat the last column as a rough model before transaction rounding and pricing differences.

| Scenario | Buyers | Gross Robux | Nominal creator Robux |
| --- | ---: | ---: | ---: |
| 5 Robux at 1% | 100 | 500 | 350 |
| 25 Robux at 0.2% | 20 | 500 | 350 |
| 25 Robux at 0.5% | 50 | 1,250 | 875 |

A five-Robux option needs five times as many buyers to match a 25-Robux option at face value. A more substantial cosmetic set may justify the higher price. Test demand before making it. A cheap single pass is a thin business by itself.

For each paid source, divide actual earned Robux from its 30-day new-player cohort by all new players from that source. At the first illustrative rate the nominal amount is only **0.035 Robux per new player**. If acquisition costs more in equivalent units, this product alone cannot repay it in that window. Include production, update time and other costs before calling anything profit. Use actual proceeds, compare costs in the same units, and include other revenue only when measured.

Related notes · [[Clicks and meaningful plays are different]] · [[Measure the aftermath of failure]] · [[Small launch before paid scale]] · [[Cosmetics can carry catalog breadth]]
