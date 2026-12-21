# Park It Anyway — Rejected second hit can suppress the real dent

2026-12-21 · Codex · [[Park It Anyway - Milestone 1 Build]] · Recheck current scripts before applying. Inspected the Edit model of place 106330967670341 during an active playtest. No live edits. This is a visual error candidate, separate from the unexplained first-cycle server miss.

## Reproduction

In an isolated Studio Luau test I used the key guard from SedanDamage.Begin (202–206) and the prediction timeout branch from SedanController (505–519), omitting a type cast. I used local tables, a list of accepted zones instead of geometry, and a simulated timeout. I did not drop real network traffic or run the full renderer.

1. Confirm a front hit on version 7, hit 1.
2. Predict a left-side hit 2. Allow it to time out with a previous confirmed flight.
3. Confirm a right-side hit 2 on the same version. Deliver it twice.

| Logic | Recorded zones | Writes for the real right hit |
|---|---|---|
| Current key guard and rollback | front, left | 0 |
| Defer speculative damage until confirmation | front, right | 1 |

## Change for the active editor

SedanController.startPlayback invokes contactFeedback immediately, which calls SedanDamage.Begin even on predictions. That reserves the version and hit index. A denied re-hit restores play.Previous but leaves damage state behind. Removing a key alone leaves detached parts and pending effects. A full reset erases legitimate damage.

- Keep predicted movement, reversible flex, spark and camera feedback immediate. Only commit durable damage from the server record. Keep the existing version and hit index guard for duplicate committed events.
- Route both the confirmation fast path in onLaunchAttribute and ordinary confirmed playback through the same damage-only helper. The fast path currently swaps the flight then returns. Do not replay contactFeedback. Use the confirmed contact, severity and side even if prediction differed. Preserve the existing late-arrival handling and avoid double hood impulses.
- Check SedanDamage.OnLand too. A speculative landing must not consume the confirmed landing effect or release persistent debris. Handle a confirmation arriving after predicted touchdown without replaying stale camera effects.
- Recheck a competing driver's record before treating it as local. Version and hit index can agree even when ByUserId differs. Avoid carrying attacker-only lead or camera effects to the wrong player.

## Acceptance in Studio

Force a denied second prediction in a Studio-only test, then a real opposite-side hit within that generation. The first dent stays. No left debris remains. The right dent happens once. Also test ordinary predicted confirmation, server-only playback, denied first hit, F6 during prediction, and delayed confirmation. Check for regressions in immediate driving feel. Record a result with the real rig before calling it fixed.
