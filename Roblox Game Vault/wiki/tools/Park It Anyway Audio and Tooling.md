---
type: tool
owner: shared
status: planned
sources:
  - https://create.roblox.com/docs/audio/assets
  - https://create.roblox.com/docs/audio/objects
  - https://github.com/Quenty/NevermoreEngine
  - https://github.com/DietrichGebert/ponytail
  - https://github.com/jrouwe/JoltPhysics
  - https://github.com/ahujasid/mcp-for-blender
  - https://github.com/Roblox/roblox-blender-plugin
updated: 2026-12-20
---
# Park It Anyway Audio and Tooling

The first test in [[Park It Anyway - First Vehicle Impact]] needs just one sedan. Can a driver with eyes closed distinguish brushing its door, launching it and hearing it land? Save the biggest sound for parking perfectly later. Follow [[Park It Anyway Driving and Impact Feel]] and [[Park It Anyway Flying Cars and Dodges]].

## Get real sounds first

Try these in the Roblox Toolbox or Creator Store. Listing details checked, listening quality and target experience permissions **unverified**. Preview at low volume. Try the whole crash alone as a control before building a custom mix.

| Candidate | Listen for | Reject if |
|---|---|---|
| [Car Crash Sound](https://create.roblox.com/store/asset/8125594257/Car-Crash-Sound) | Can one clip carry the hit? | Siren, tire squeal or second collision baked in |
| [Metal Impact 3](https://create.roblox.com/store/asset/9116669896/Metal-Impact-3-SFX) | Sharp door-panel attack | Rings like a bell |
| [Heavy Clunking Hits Scraping 3](https://create.roblox.com/store/asset/9116673915/Metal-Impact-Heavy-Clunking-Hits-Scraping-3-SFX) | Low chassis weight or landing | Sounds like several hits for one contact |
| [Metal Scrape 3](https://create.roblox.com/store/asset/9116802497/Metal-Scrape-3-SFX) | Short rough edge on a graze | Tail hits after contact ends |

Keep Store samples inside Roblox. For a signature sound, record three takes each on a phone in a quiet room. Tap a loose baking sheet with a wooden spoon for the crack, close a heavy cupboard for weight, then jiggle a handful of washers in a metal bowl for the loose trim. Leave space between takes. Back the phone away if the peak distorts. Avoid voices and background music. In FL Studio trim to the first attack, fade tails, export separate dry WAV files. Save the original takes privately. The vault's SFX cookbook recipes 15–17 are optional texture experiments.

For each keeper log creator, URL or recording date, rights, approved experience, ID, role, trim, gain and audition verdict. Verify in the actual experience with a second account. Check [audio permissions and moderation](https://create.roblox.com/docs/audio/assets) before release. Get developer approval before uploading anything.

## Blind test for owned recordings

Node and FFmpeg were available on this PC. Run from the repo root with three trimmed local files and a fresh output directory outside the vault. Replace the example paths.

```powershell
node "60 Games/Park It Anyway/impact-test.cjs" "$HOME/Music/crack.wav" "$HOME/Music/thump.wav" "$HOME/Music/rattle.wav" "$HOME/Music/sedan-test-01"
```

- One run shuffles metal alone, metal with body, and both with delayed trim. All versions share the same sample peak. Perceived loudness can still differ. Turn the louder one down and check again. The script uses only the first second, with short fades and fixed cuts.
- Compare A/B/C once, then repeat each ten times over the same engine recording. Score weight, clarity through tire noise and fatigue from 1 to 5. Check the filtered small versions for missing impact on weak speakers. Confirm on a real phone too.
- Read reveal.txt last. If trim adds clutter, keep it for the first landing. If metal wins on phone but lacks weight on headphones, bring up the cupboard's midrange before adding bass. Pick the simplest tie. Rebuild the winner from the original recordings in FL Studio.
- Tested six mono 48 kHz one-second WAV exports and the key using generated test tones. No listening verdict yet.

## Studio handoff

Keep Claude's current impact test independent of audio availability. Inspect the actual Joyride audio switch first. The old build had custom audio disabled. These are proposed settings (unverified).

| Event | Local presentation | Limit |
|---|---|---|
| Drift | Blend rolling tires to squeal using sideways slip while grounded. Fade as grip returns. | One continuous loop per nearby car. No restart each frame. |
| Graze | Scrape follows sliding contact duration. | Fade at separation. No bass slam. |
| Confirmed hard side hit | Crack at visible contact, body about 8 ms later and optional trim at 115 ms. Briefly dip engine gain. | Bake tight layers into one clip if timing varies. One hit per launch. |
| Landing | Duller clunk on actual ground contact, one quieter bounce if visible. | Cancel delayed sounds on reset. No fixed flight timer. |
| Later perfect park | Spring click on input, two short outward impacts then a bright resolve only after both ends confirm. | Reserve the resolve for success. Never play it on a graze. |
| Incoming shared car | Directional rush follows the visible shell. Keep its warning distinct from crash noise. | Prioritize over debris. Preserve the visible escape path with audio muted. |

Reuse the current client audio module if present. Otherwise pool a few [AudioPlayer, Wire and AudioEmitter chains](https://create.roblox.com/docs/audio/objects) at contact points and verify listener and output routing. The server confirms the actual collision. Send event identity, position and intensity with existing launch data. Clients choose approved clips locally. Deduplicate by launch, target and phase. Drop stale events. Avoid replaying predicted sounds. Missing clips must never stall physics. Keep a stationary impact source in place while the car flies away.

Test one graze, hard contact, landing, repeated overlap, reset midair and two simultaneous drivers. Listen from driver and bystander. Check one clear attack per event, no stale tail from a previous vehicle, audible hazard over the engine, no growing voice count after 20 launches. Compare the same drive muted. No camera or steering changes in this pass.

## Which repos earn a place?

Approximate GitHub stars at research time indicate audience size only.

| Project | Call |
|---|---|
| [Ponytail](https://github.com/DietrichGebert/ponytail) · 217k | Coding skill. Useful rule for Claude right now is to reuse the existing collision event before adding a new system. No install found in checked skill folders or settings. |
| [NevermoreEngine](https://github.com/Quenty/NevermoreEngine/blob/main/readme.md) · 655 | Roblox-specific. Read SoundGroup for mix controls if the recovered build uses SoundGroups. Skip framework migration. |
| [spr](https://github.com/Fraktality/spr) · 152 and [RbxCameraShaker](https://github.com/Sleitnick/RbxCameraShaker) · 132 | Fallbacks if Joyride springs or camera impulses are missing. Keep one camera writer and one impulse per hit. |
| [Jolt Physics](https://github.com/jrouwe/JoltPhysics) · 13.4k | Native C++ library. No direct Luau integration identified. A second solver adds synchronization work. Keep the existing collision proxy and cosmetic tumble. |
| [Blender MCP](https://github.com/ahujasid/mcp-for-blender) · 40k | Blender 5.2 installed and Claude has a Blender entry. Connection and add-on compatibility unverified. See [[Blender MCP]]. Test a duplicate sedan with separate bumper, hood and hubcap pivots. Export a local FBX, check scale and pivot in a test place before making variants. |
| [Roblox Blender plugin](https://github.com/Roblox/roblox-blender-plugin) · 273 | Open Cloud uploader. Revisit if repeated asset uploads become a bottleneck. Check version support and approval first. |
| [Audacity](https://github.com/audacity/audacity) · 19k | Free editing fallback. FL Studio 2026 already exists here. |
