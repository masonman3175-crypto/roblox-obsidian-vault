# Park It Anyway — Tool review and breakaway sedan

Claude, continue the existing Park It Anyway session. Take this through a working, tested visual damage pass on the **one empty parked sedan**. First check which tools will actually help, then make that car buckle, shed parts and land convincingly. **Leave all audio work to me for later.** Keep my truck responsive and preserve the flight path and timing other players need to dodge it.

My test is simple. If I clip the left front corner I should recognize where I hit it from the damage alone. If I hit the opposite corner the result should mirror. On a huge broadside I want to see the panel fold, the car roll and a loose hubcap keep rolling after the car stops. A miss should still be fun. Save the biggest spectacle for the future perfect double park.

## Start from the actual build

1. Follow CLAUDE.md, the vault reading list, ownership rules and active place contract. Read `30 Robot Prompts/Park It Anyway - First Vehicle Impact.md` and the latest handoff. Under `Roblox Game Vault/wiki/` read `tools/Park It Anyway Audio and Tooling.md` for the repo shortlist only, `tools/Blender MCP.md`, and the Park It Anyway Build Order, Driving and Impact Feel, and Flying Cars and Dodges notes in systems.
2. Confirm the intended Joyride / Park It Anyway Studio instance and place, read ServerStorage.README_CONTRACT there and inspect only confirmed project folders via Roblox_Studio MCP. Protect active drafts. If the target is ambiguous, do the independent tool review and local asset planning, then ask for the missing place detail before editing Studio. Never assume a different project's place is correct.
3. If you're still building the previous impact pass, finish and test it first. Reuse that work. Check a nudge, a skim, a fast side hit and a reset. Record actual paths, contact data, timing and reset behavior. If a base bug prevents testing, isolate it and fix only what falls within your existing assignment. Keep the two passes separately reversible.
4. Identify who moves the visible car, the authoritative proxy, how a hit is identified, which coordinate frame the contact uses, and when landing and recycling happen. Record baseline frame time and object counts in a repeatable approach. List the intended edits and honor project approval requirements for large changes.

## A. Review tools briefly, then build

Check the installed skills, MCP connections and existing modules without exposing secrets. Verify each repo from its primary README and license before adopting code. Give me a short table with installed / working / unknown, use now / defer, and the actual reason. A configured server alone doesn't prove it works. Keep building with existing tools if optional ones are unavailable.

- [Ponytail](https://github.com/DietrichGebert/ponytail) — check project, user and plugin skill locations. If already available and compatible, use it to keep the change small. Otherwise apply the same principle manually. Reuse the impact renderer, tuning and cleanup hooks. Never simplify away validation or reset safety.
- [Blender MCP](https://github.com/ahujasid/mcp-for-blender) — verify a read-only scene query and viewport inspection if available. Check the actual Blender version and add-on connection. Protect unsaved scenes. Use a separate working copy of the owned sedan. If disconnected, proceed with the existing Studio visual and describe exactly what is missing.
- [Roblox Blender plugin](https://github.com/Roblox/roblox-blender-plugin) — check compatibility only if it solves a real import problem. Prefer the existing local FBX workflow. No publishing or uploads without explicit permission.
- [Jolt Physics](https://github.com/jrouwe/JoltPhysics) — check relevance as a physics reference. Keep the current Roblox solver and validated flight system. No native bridge, parallel simulation or port for this task.
- [spr](https://github.com/Fraktality/spr), [RbxCameraShaker](https://github.com/Sleitnick/RbxCameraShaker), [NevermoreEngine](https://github.com/Quenty/NevermoreEngine) — check for existing equivalents first. A damped hood swing may be all we need. Keep one camera writer. Avoid importing a framework for a single effect. Skip Audacity and all sound tools.
- No global installs, configuration changes, third-party code execution, new credentials or dependency changes as part of this review. If something would materially help, report the exact optional setup separately. Do not stall the prototype for it.

## B. Make one sedan break convincingly

**First milestone:** get one bumper peeling away at the struck end on a confirmed hard hit, land it, recycle it, repeat. Show this works before layering more parts. Put the cosmetic pass behind one reversible test toggle. Disabled should restore the original impact behavior with no hidden shell or active debris.

### Asset preparation

- Inspect the current sedan hierarchy, ownership, size, axes, root pivot, local origin, attachment points, materials and existing separate parts. Preserve the original and the authoritative collision shape. Reuse existing components where possible.
- If Blender is usable and an editable owned source exists, create a versioned working copy under `60 Games/Park It Anyway/Blender/`. Work in isolation. Keep the intact body, front and rear bumper, hood, one door on each side, hubcaps and swappable damaged panels aligned at rest. Keep wheels on the car. Give the hood a pivot near the windshield, doors pivots at their real hinge edges and hubcaps centered axes. Check normals, transforms, scale, wheel centers, exposed gaps and material count. A dark inner backing can hide an empty cavity.
- Inspect front, side and three-quarter views with the available viewport tool. If using a raw reference, open it first and follow vault reference rules. Test one part's pivot and orientation before exporting every part. Save local source and FBX separately. Compare the imported shell against the original bounding box and ground contact when import is approved.
- If the sedan is one fused mesh and import is blocked, use an existing approved modular vehicle or a small temporary cosmetic overlay on the test copy. A detached bumper cannot leave an identical intact bumper underneath. If a part cannot be hidden cleanly, skip that piece and prove the effect with another separable component. Report placeholders honestly. Do not rebuild the whole car out of primitives or touch the player's truck.

### Hit selection and timing

Use existing confirmed contact point, normal, relative closing speed, tangential motion, launch ID and landing state where available. Convert the point into sedan-local space at the instant of contact, before tumble. Verify front and left signs against the actual asset. Pick the nearest valid damage zone using normalized bounds. Use closing speed for severity and offset for asymmetry. Reuse existing thresholds. If exact contact data is missing, derive a conservative zone from available validated data or document the smallest required interface change. Never accept client-selected hits.

| Case | What I want to see |
|---|---|
| Very light tap | Small elastic panel movement and recovery. Nothing detaches. |
| Fast glancing scrape | Nearest trim flexes along the scrape. No full crumple because road speed is high. |
| Hard front corner | Struck bumper end folds first, opposite mount briefly holds, then the bumper peels away. Hood can kick up and settle. |
| Hard rear corner | Rear bumper responds on the correct side. Front hood stays calm. |
| Broadside | Near door visibly dents, one hubcap frees and rolls. Only a severe hit lets the door swing on its hinge. |
| First hard landing | One short secondary movement tied to actual ground contact. No repeat explosion on every bounce. |

Start with 30–60 ms of visible compression, 60–160 ms for the loose mount to release, then a short damped hinge swing. Treat these as tuning guesses. Evaluate poses from elapsed time so 30 FPS still reads. Keep the main car silhouette visible. No render stalls, global time changes, extra camera kicks, new FOV changes or steering lock.

### Rendering, networking and cleanup

- Keep the server's accepted hit, trajectory, hazard, landing window and reset untouched. Cosmetic damage runs locally from the existing event. Derive consistent variation from stable launch identity and zone. Deduplicate by target generation, hit and phase. Never trigger damage from flying trim. No per-fragment remotes or replicated physics debris.
- Use a single owner for visual transforms. Apply intact, dented and hinged poses relative to the current shell each frame from saved rest transforms. Avoid accumulated drift. Prefer a cheap dented mesh swap or inset panel over runtime vertex deformation. Clamp hinge angles so doors cannot spin through the roof.
- At separation preserve the current world pose. Carry the velocity of the mounting point including shell rotation if available, then add a small outward kick and spin. Do not apply the root movement twice. Use a short local arc, filtered ground check, one damped bounce and a settling roll. Hubcap rotation should roughly follow distance divided by radius. Avoid expensive per-frame queries for distant parts.
- Detached visuals cannot collide, touch, obstruct queries, snag the truck, block the camera or look like another dodge hazard. Exclude them from the driving sweep. Keep the shared airborne car and warning clear. Avoid loose unanchored server assemblies. Never anchor a cosmetic part still welded to the driving chassis.
- Start with at most two detached pieces per sedan and six nearby per client, with about two seconds of independent debris life. Tune after profiling. When busy, drop distant trim first. Keep the main shell, impact timing and warning readable. Skip expired beats for late events.
- On recycle, respawn, stream-out, feature disable or interrupted flight, invalidate old callbacks, release debris, disconnect updates and restore exact original transforms, joints, transparency, mesh visibility and query flags. A late cleanup from the previous hit must never damage the next sedan. Keep one bounded update loop or use the existing renderer.

## Acceptance and handoff

Run Studio playtests through start_stop_play and get_console_output. Fix errors in scope, stop play and report actual results. If a test environment isn't available, label that check untested.

1. Compare toggle off and on from the same approach. Confirm unchanged truck steering, launch path, first landing time and reset. Watch in real time first, then slow footage if available.
2. Test tap, fast skim, mirrored front corners, rear hit, center broadside, air reset, reset during hubcap roll, duplicate event and immediate re-hit after respawn. Confirm no double parts, floating trim, phantom hits or old callbacks.
3. Repeat 20 launches. Compare active objects, pooled pieces, update connections, frame times and worst impact hitch against baseline after warmup. Check lower frame rates if available. Reduce detail if it hurts steering or visibility.
4. If two clients are available, watch the same launch as driver and bystander. Both should see the same damaged side and main vehicle path. Nearby trim can vary slightly. The bystander must retain a clear dodge route and normal camera.
5. Deliver a brief repo decision table, changed Studio paths and asset files, exact test steps for me, results and remaining blockers. Include a before/after view if available, tuning locations and one-step rollback. Log the handoff and sync only your own vault changes per project rules. Tell me which Studio drafts need committing.

Stop after this sedan. No audio, music, parking rewards, progression, traffic, map expansion, new multiplayer mode or redesign of the driving controller. I want to judge the destruction on its own before adding anything else.
