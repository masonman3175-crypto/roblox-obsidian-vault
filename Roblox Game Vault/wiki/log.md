---
type: log
owner: shared
---

# Wiki Log

Append only, newest at the bottom. Entry header: `## [YYYY-MM-DD] op | Title (who)`.
Recent: `grep "^## \[" log.md | tail -5`

## [2026-10-16] setup | Vault set up as LLM wiki (claude)
- Added `raw/`, `wiki/` folders, [[index]], this log, devlog, `_templates/Reference Note.md`, `_templates/Devlog.md`
- Added Wiki schema to `CLAUDE.md` and `AGENTS.md`
- Added [[VFX Studio]] tool note

## [2026-10-16] update | Added weapons/ folder (claude)
- Schema in `CLAUDE.md`, `AGENTS.md`, and the Reference Note template now include `weapons/`

## [2026-10-16] ingest | First 5 references: guns, lighting, street (claude)
- raw: `2026-10-16-pink-sniper-skin.png`, `2026-10-16-color-grip-pistols-keyart.webp`, `2026-10-16-weapon-lineup.png`, `2026-10-16-night-porch-firefight.png`, `2026-10-16-overcast-rowhouse-street.png`
- New: [[Pink Sniper Skin]], [[Color Grip Pistols Key Art]], [[Weapon Lineup]], [[Night Porch Firefight]], [[Overcast Rowhouse Street]], [[Art Direction]]
- Updated: [[index]], [[2026-10-16]]

## [2026-10-16] update | Frequent pull/push rule (claude)
- Added git sync rule to `CLAUDE.md`, `AGENTS.md`, [[08 AI Workflow/Two Dev Rules|Two Dev Rules]]

## [2026-10-16] update | Attachments can be bought (claude)
- [[Weapon Lineup]]: recorded Cade's answer, flagged stat attachments must use earned currency, not Robux

## [2026-10-16] update | MCP connections tested, image rule (claude)
- Roblox Studio MCP: fixed launcher (full path to mcp.bat), 28 tools, finds open place. Noted in [[08 AI Workflow/Studio MCP Reference]]
- New [[Blender MCP]] tool note: tested scene read, reference image load, viewport look
- All 7 raw images verified intact on GitHub and readable by the AI (opened each one)
- Added "look at images, never guess from file names" rule to `CLAUDE.md` and `AGENTS.md`
- Index lists 3 partner raw files waiting for ingest

## [2026-10-16] ingest | Hood Warfare 2 reference pack (codex)
- New: [[Hood Warfare 2 Reference Pack]]
- Updated: [[index]]
- Added branches to art direction, map, weapon, VFX, Blender, and Studio workflow pages.

## [2026-10-16] update | Split Hood Warfare 2 pack into tiny pages (codex)
- New: [[Hood Warfare 2 Urban Routes]], [[Hood Warfare 2 Blockout Workflow]], [[Hood Warfare 2 Game Modes]], [[Hood Warfare 2 Combat Tuning]], [[Hood Warfare 2 HUD and Presentation]], [[Hood Warfare 2 Roblox Build Plan]]
- Updated: [[Hood Warfare 2 Reference Pack]], [[index]]
- Added small linked branches for maps, modes, combat, HUD, build order, and Roblox architecture.

## [2026-10-16] update | Map pass 1: Main Street Block (claude)
- New: [[Main Street Block]], 4 screenshots in `raw/2026-10-16-map-pass1-*.jpg`
- Built in Studio (hood warfare 1.2) from [[Overcast Rowhouse Street]], [[Night Porch Firefight]], [[Hood Warfare 2 Urban Routes]]
- Updated: [[index]], [[2026-10-16]], Home place info, assignment note in rules files

## [2026-10-16] update | Map pass 2: facade grime (claude)
- Updated [[Main Street Block]] with pass 2 notes and 3 screenshots (`raw/2026-10-16-map-pass2-*.jpg`)
- Updated: [[index]], [[2026-10-16]], session log

## [2026-10-16] update | Map pass 3: real prop meshes (claude)
- Updated [[Main Street Block]] (template table, asset ids, pivot gotcha) + 3 screenshots `raw/2026-10-16-map-pass3-*.jpg`
- Updated: [[index]], [[2026-10-16]], session log

## [2026-10-16] update | First-person weapon import and polish (codex)
- Updated [[2026-10-16]] and [[08 AI Workflow/Session Logs/2026-10-16-codex|Codex session log]] with the Blender import, animated arms, Compact AK sight fix, pistol presentation and recoil tests.
- Map/spawns unchanged; all five weapon presentation tests pass. Damage/audio remain pending.

## [2026-10-16] ingest | Graffiti refs + map pass 4 fixes (claude)
- raw: `2026-10-16-graffiti-ref-*.webp` (3), `2026-10-16-graffiti-generated/` (13 PNGs + generator), `2026-10-16-map-pass4-*.jpg`
- New: [[Graffiti Style]]. Updated: [[Main Street Block]], [[Art Direction]], [[index]], [[2026-10-16]]

## [2026-10-16] update | Original graffiti uploaded and placed (claude)
- [[Graffiti Style]]: 13 image ids, 2 in-game screenshots. Updated [[Main Street Block]], [[index]], [[2026-10-16]]

## [2026-10-16] update | Lighting pass 1 (claude)
- New: [[Lighting And Atmosphere]] + 2 screenshots. Updated [[Main Street Block]], [[index]], [[2026-10-16]]

## [2026-10-16] update | Night lighting variant (claude)
- [[Lighting And Atmosphere]]: Night preset, LightingPresets module, 2 screenshots. Updated [[index]], [[2026-10-16]]

## [2026-10-16] update | Documented everything from the map session (claude)
- New: [[Map Tools]], [[Map Asset Registry]], [[Studio MCP Gotchas]], [[Store Asset Vetting]], [[Graffiti Generator]], [[Main Street Routes and Cover]]
- Updated: [[index]], Home dashboard, [[Main Street Block]] links, [[2026-10-16]]

## [2026-10-16] update | Map pass 5: hood not ghost town (claude)
- Updated [[Main Street Block]] (pass 5), session log, [[2026-10-16]]

## [2026-10-16] update | Pass 6 + Map VFX Library (claude)
- New [[Map VFX Library]]. Updated [[Main Street Block]], [[index]], session log

## [2026-10-16] update | Main menu, locker and aerial map view (codex)
- New [[Main Menu And Locker]], immutable main-menu reference image and source mirrors in 04 Scripts/Main Menu Source.
- Updated [[index]], [[2026-10-16]] and Codex session log. Tested four skins, six wraps, five previews, direct deploy, validation, respawn and isolated rollback; existing spawn transforms retained.

## [2026-10-16] ingest | 9 refs: FP guns, UI, VFX, skins (claude)
- New: [[First Person Gun Feel]], [[Neon Sniper Skin And HUD]], [[Custom Shop UI]], [[Stylized VFX References]]
- Updated: [[VFX Studio]] (install steps, how Claude uses it), [[index]]

## [2026-10-16] update | VFX Studio installed, vetted, used (claude)
- Updated [[VFX Studio]], [[Map VFX Library]] (retextured + gun VFX templates)

## [2026-10-16] update | Chainable slides and map perimeter (codex)
- New [[Sprint Slide And Map Boundary]] and source/test mirrors in 04 Scripts/Movement And Boundary Source.
- Updated [[index]], [[2026-10-16]] and Codex session log. Verified three chained slides, lower camera/restoration, 20-second sprint budget, wall collision, 840 gap checks and isolated rollback; original spawns retained.

## [2026-10-16] update | Claude AK: model, firing feel, server damage (claude)
- New [[Claude AK]]. Updated [[index]], [[2026-10-16]], session log, 06 Tasks/Next Pass

## [2026-10-16] update | Open-vault sync and missing implementation archive (codex)
- Added [[Gameplay HUD]], [[HUD Minimap]], [[HUD Ammo And Weapon Display]], [[HUD Scores And Feed]], [[Weapon Build Archive]], [[Obsidian Vault Sync]], [[Current Test And Integration Backlog]] and [[00 Dashboard/Game Development Hub|Game Development Hub]].
- Updated [[index]], Home and [[2026-10-16]]; archived the missing Blender/FBX/import/polish files, earlier prototypes, HUD source and a read-only live source snapshot. Preserved newer [[Claude AK]] integration rather than overwriting it.
- Synced the actual open Obsidian checkout with the shared repository; original local files/settings preserved in backup/stashes. Vault-only task: no Studio gameplay edits or new gameplay test claims.
## [2026-10-16] update | Claude AK v2 model: real proportions + baked PBR (claude)
- Updated [[Claude AK]] (model v2, texture ids)

## [2026-10-16] update | Claude AK installed in game (claude)
- Updated [[Claude AK]] (installed, offsets, status shipped)

## [2026-10-17] update | Ground finish and diagonal team spawns (codex)
- Updated [[Main Street Block]], [[index]], [[2026-10-17]] and Codex session log for the confirmed property-only ground/spawn change.
- Archived baseline, installer, tests, verification and isolated rollback in [[04 Scripts/Ground And Team Spawns/Implementation|implementation evidence]].
- Both actual PLAY deployments/protection expiry, 162 spawn samples and 1590 floor rays passed. Live update retained after isolated restore test.
## [2026-10-17] update | Game audio and 25 percent music (codex)
- New [[Game Audio And Music]] and source/test/asset archive; updated [[index]], [[2026-10-17]] and Codex session log.
- All 14 sounds load; all five weapon shot/reload tests, movement/idle, hit confirmations, real F8, cancellation, teardown/restart and isolated rollback passed.
- Existing nine inspected source strings unchanged; simultaneous two-client listening remains a follow-up.

## [2026-10-17] update | Crouch, compact map, floor repair and quiet music (codex)
- New [[Crouch And Compact Map]] and implementation/source/test archive; updated [[Sprint Slide And Map Boundary]], [[Main Street Block]], [[Game Audio And Music]], [[index]], devlog and session log.
- Verified 1.55-stud crouch eye drop, speed 8, six-cycle recovery, headroom, slide chains, crouched combat, both spawns, death/menu resets, 900 wall rays and 242 pad rays. Floor pairs 12 -> 0; music 5%.
- Isolated rollback restored original geometry/source fingerprints; unrelated dynamic-lighting error handed to map owner.
## [2026-10-17] update | Latest game work synchronized to Obsidian (codex)
- Updated [[00 Dashboard/Game Development Hub|Game Development Hub]], [[Current Test And Integration Backlog]] and [[index]] so current crouch, compact boundary, floor repair, team pads and 5% music are visible from the entry points.
- Verified 52 archived implementation/source/test/evidence files against local originals: all SHA256 hashes match across the three latest bundles. Historical snapshots remain labeled; personal settings and unrelated notes are preserved.
- Vault-only sync; no new Studio edits, gameplay tests or public publish claimed.

## [2026-10-17] update | Restore sound effects without background music (codex)
- Updated [[Game Audio And Music]], [[Crouch And Compact Map]], [[Current Test And Integration Backlog]], [[00 Dashboard/Game Development Hub|Game Development Hub]] and [[index]]; archived the effects-only repair, baseline, exact tests and rollback.
- Fixed deleted-music startup dependency. Fresh Client Play: 12 effects decode, all five guns one shot cue/reload each, real movement/idle, confirmations/death, validation, cancel and restart 65 ->65 pass. Music/mix/button absent.
- Retested after concurrent native gun updates; only audio-owned sources changed. Isolated rollback restores original broken baseline while live repair remains.

## [2026-10-17] update | Claude Beretta in W3 (claude)
- New [[Claude Beretta]]. Updated [[index]], [[2026-10-17]], session log

## [2026-10-17] update | Beretta hands back to Roblox-blocky (claude)
- Updated [[Claude Beretta]] (hands style rule)

## [2026-10-17] update | Curb z-fight fix and dynamic lighting (claude)
- Updated [[Main Street Block]], [[Lighting And Atmosphere]], [[Store Asset Vetting]]
- Devlog [[2026-10-17]], session log 2026-10-17-claude

## [2026-10-17] update | Co-op zombie lobby and queues (codex)
- New [[Zombie Lobby And Co-op Queues]] and source/scene/test/rollback archive. Updated design direction, retired [[Main Menu And Locker]], hub/index/backlog, [[Main Street Block]], [[Game Audio And Music]], tasks, devlog and session log.
- Physical compact lobby, session leaderboard, cooperative 1/2/3/4-player queues, one Survivors team and shared spawn. Verified fresh join, actual Leave/M return, Solo deploy, larger waiting pads, pure full-group dispatch cases, audio/combat/respawn and 140 floor rays.
- Original menu/teams/spawns/audio restore on isolated copies; live co-op lobby retained. No zombie AI/waves, persistence or cross-server matching claimed; multiplayer acceptance remains.

## [2026-10-17] update | Gritty lighting retune (claude)
- Updated [[Lighting And Atmosphere]]

## [2026-10-17] update | Lobby movement, camera and eight queue circles (codex)
- New [[Lobby Movement And Queue Circles]] and source/reference-hash/test/rollback archive; updated [[Zombie Lobby And Co-op Queues]], [[Sprint Slide And Map Boundary]], hub/index/backlog, tasks, devlog and session log.
- Lobby sprint/slide, V first/third, top banner removed; eight independent reference-style circles/two per mode with floating count/15-second timer. Actual leave/second-Solo deploy/camera/body/fire/return checks plus pure8-group cases and232 floor rays pass.
- Five sources and old4-gate subtree restore exactly on isolated fixtures; live update retained. Real multi-client and comprehensive third-person aim/mobile acceptance remain.

## [2026-10-17] update | Third person combat (claude)
- New [[Third Person Combat]]. Updated [[index]], [[2026-10-17]], session log, Next Pass

## [2026-10-17] update | Slide animation and two-handed hold (codex)
- New [[Slide Animation And Two-Handed Hold]], immutable clip descriptor and source/test/rollback archive; updated index, lobby-camera supersession note, hub, tasks, devlog and session log.
- Real AnimationConstraint rig, normal client-owned arena/lobby travel,15 weapon/pitch cases, crouch cycles, fire/reload and return pass; bounded pose integration explicitly approved by user.
- Isolated installer/rollback and executable copy rollback pass; five live modified sources retained, four unrelated combat/camera sources unchanged.

## [2026-10-17] update | Private sessions and zombie opening (codex)
- New [[Private Sessions And Zombie Opening]], immutable research/asset record and full18-source/test/rollback archive; updated design/index/hub/queue/stance notes, devlog/tasks/session handoff.
- Real partial Duos10s intro, all cinematic stages/audio, one pistol, orbit/crouch/tap checks, owned-house fixtures, authoritative NPC kill and12-damage/blocked-wall tests pass.
- Full isolated rollback and executable copy rollback pass. Studio preview is labelled; real private teleport/2-4-player/multi-device acceptance still pending.

## [2026-12-20] query | Roblox Home and Repeat Play (codex)
- Added [[Roblox Home and Repeat Play]] with a four-screenshot review, listing comparisons and current discovery and audience requirements.
- Added [[Stretch a Cat Playtest]] and two original thumbnail sketches. Updated [[index]]. No game changes.

## [2026-12-20] query | What Made Us Want to Click (codex)
- Compared 24 first impressions in [[What Made Us Want to Click]], linked from [[Roblox Home and Repeat Play]], [[Stretch a Cat Playtest]] and [[index]].

## [2026-12-20] query | Second Home round and game shortlist (codex)
- Added the second 24 reactions and ad pricing check to [[What Made Us Want to Click]]. Updated [[Roblox Home and Repeat Play]] and [[index]].
- Added [[Three Games Worth Testing]] with independent reviews and three original thumbnail concepts.

## [2026-12-20] update | Park It Anyway (codex)
- Recorded blind click order and play preference in [[Three Games Worth Testing]]. Added [[Park It Anyway]] and updated [[index]].

## [2026-12-20] query | Park It Anyway mechanics and logistics (codex)
- Added [[Park It Anyway Build Order]], [[Park It Anyway Driving and Impact Feel]] and [[Park It Anyway Flying Cars and Dodges]].
- Updated [[Park It Anyway]] and [[index]]. The free-drive crossing test precedes the optional relay.

## [2026-12-20] query | Park It Anyway Audio and Tooling (codex)
- Added [[Park It Anyway Audio and Tooling]] and updated [[index]]. Linked the offline impact test and four Creator Store candidates.

## [2026-12-21] query | Park It Anyway Asset Library (codex)
- Added [[Park It Anyway Asset Library]] and updated [[index]]. Included a three-effect trial and license notes.

## [2026-12-21] update | Park It Anyway approved tools (codex)
- Narrowed [[Park It Anyway Asset Library]] and [[index]] to the developer's picks. Added [[Park It Anyway - Install Approved Tools]].

## [2026-12-21] update | Sundae Loop (codex)
- Added [[Sundae Loop]] and updated [[index]]. Separate Blender map prototype with ground anchors and previews.

## [2026-12-21] update | Park It Anyway City (codex)
- Added [[Park It Anyway City]], archived [[Sundae Loop]], updated [[index]] and [[Park It Anyway Build Order]]. Browser prototype verified separately from Studio.

## [2026-12-21] update | Apex Tower (codex)
- Added [[Apex Tower]], updated [[Park It Anyway City]] and [[index]]. Recorded Studio tests and browser changes.

## [2026-12-21] update | Lobby design review (codex)
- Recorded developer feedback in [[Apex Tower]] and updated [[index]]. Lobby design questions come first. City work is deferred.

## [2026-12-21] query | Rooftop lobby direction (codex)
- Added [[Rooftop Lobby Brief]] and linked it from [[Apex Tower]] and [[index]]. Separated confirmed preferences from proposals and deferred features.

## [2026-12-21] update | Ice cream truck (codex)
- Added [[2026-12-21]] and updated [[index]] with the truck art pass.

## [2026-12-21] update | Truck interior (codex)
- Updated [[2026-12-21]] with parts fallback verification and client screenshots.

## [2026-12-21] update | Sky Garden lobby built (claude)
- Updated [[Rooftop Lobby Brief]], [[2026-12-21]] and [[index]]. Build notes: [[Park It Anyway - Sky Garden Lobby]].

## [2026-12-21] update | Truck glass and lighting (codex)
- Updated [[2026-12-21]] with client verification and overlay notes.

## [2026-12-21] update | Station Quarter (codex)
- Updated [[2026-12-21]] with street art, moving train and Studio checks.

## [2026-12-21] update | Matching tower, GO DRIFT and day cycle (claude)
- Updated [[Apex Tower]], [[2026-12-21]] and [[index]]. Build notes: [[Park It Anyway - Sky Garden Lobby]].

## [2026-12-21] update | Park It Anyway handoff (claude)
- Added [[START HERE - Park It Anyway]], linked it from [[index]], CLAUDE.md, AGENTS.md, README and [[Project Joyride - Game Hub]]. Committed the One Bay prototype files.

## [2026-12-21] update | Interactive street (claude)
- Added [[Park It Anyway - Interactive Street]]. Updated [[index]], [[2026-12-21]], [[START HERE - Park It Anyway]] and [[Park It Anyway - Sky Garden Lobby]].

## [2026-12-21] update | Rooftop menus (codex)
- Updated [[2026-12-21]] with Play and shop interface work.

## [2026-12-21] update | City look pass (claude)
- Added [[Park It Anyway - City Look]]. Updated [[index]], [[2026-12-21]], [[START HERE - Park It Anyway]] and [[Park It Anyway - Interactive Street]].

## [2026-12-21] update | Minimal driving interface (codex)
- Updated [[2026-12-21]] and [[Rooftop UI Plan]] with current Studio captures, navigation and test coverage.

## [2026-12-21] update | Speed line and glass (codex)
- Updated [[Rooftop UI Plan]] and [[2026-12-21]] with the current driving display and blur test.

## [2026-12-21] update | Wider low-triangle city (claude)
- Updated [[Park It Anyway - City Look]], [[Park It Anyway - Interactive Street]], [[index]] and [[2026-12-21]].

## [2026-12-21] update | Parking loop, levels and UI kit (claude)
- New [[Park It Anyway - Parking Loop]]. Updated [[START HERE - Park It Anyway]], [[Park It Anyway - City Look]], [[index]] and [[2026-12-21]].

## [2026-12-21] update | Feel pass, coins and a bigger map (claude)
- Updated [[Park It Anyway - Parking Loop]], [[Park It Anyway - City Look]], [[START HERE - Park It Anyway]], [[index]] and [[2026-12-21]].

## [2026-12-22] update | Candy Dusk UI and launch checklist (claude)
- Rewrote `60 Games/Park It Anyway/UI Kit/README.md`. New [[Park It Anyway - Launch Checklist]] and [[2026-12-22]]. Updated [[START HERE - Park It Anyway]] and [[index]].

## [2026-12-22] update | Archived speed test (codex)
- Recorded the earlier HUD test in [[2026-12-21]] and [[Rooftop UI Plan]].

## [2026-12-22] update | Neon Dusk, crates, destruction and downtown (claude)
- Updated [[START HERE - Park It Anyway]], [[Park It Anyway - City Look]], [[Park It Anyway - Interactive Street]], [[Park It Anyway - Parking Loop]], `UI Kit/README.md`, [[index]] and [[2026-12-22]].

## [2026-12-22] update | Street plan 3, roads (claude)
- Updated [[Park It Anyway - City Look]], [[START HERE - Park It Anyway]] and [[2026-12-22]].

## [2026-12-22] update | Street plan 3, buildings (claude)
- Updated [[Park It Anyway - City Look]], [[START HERE - Park It Anyway]] and [[2026-12-22]].

## [2026-12-22] update | Street plan 3, traffic and chaos (claude)
- Updated [[Park It Anyway - City Look]], [[START HERE - Park It Anyway]] and [[2026-12-22]].

## [2026-12-22] update | Park It Anyway balance round (claude)
- Devlog 2026-12-22 and session log: traffic, map edge, fairground, people, Play button, coin economy.

## [2026-12-22] update | Park It Anyway UI round, playtested (claude)
- Updated [[START HERE - Park It Anyway]], [[TO DO - Park It Anyway]], [[2026-12-22]] and the session log.

## [2026-12-22] update | Park It Anyway UI round 2, playtested (claude)
- Updated [[START HERE - Park It Anyway]], [[TO DO - Park It Anyway]], [[2026-12-22]] and the session log.

## [2026-12-22] update | Park It Anyway tune shop with the real city view, playtested (claude)
- Updated [[START HERE - Park It Anyway]], [[TO DO - Park It Anyway]], [[2026-12-22]] and the session log.

## [2026-12-22] update | Park It Anyway chill music and button sounds (claude)
- Updated [[START HERE - Park It Anyway]], [[TO DO - Park It Anyway]], [[2026-12-22]] and the session log.

## [2026-12-22] update | Park It Anyway UI round 3: car powers, visible upgrades, new crates (claude)
- Updated [[START HERE - Park It Anyway]], [[TO DO - Park It Anyway]], [[2026-12-22]] and the session log.
