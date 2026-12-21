---
type: tool
owner: shared
status: planned
sources:
  - https://nieobie.itch.io/free-icons
  - https://kenney.nl/assets/input-prompts
  - https://kenney.nl/assets/particle-pack
  - https://cs5475.itch.io/free-retro-3d-effects
  - https://devforum.roblox.com/t/flipdeck-a-vfx-library-organizer-plugin/4911866
  - https://create.roblox.com/docs/effects/particle-emitters
updated: 2026-12-21
---
# Park It Anyway Asset Library

Start with [[Park It Anyway - Milestone 1 Build]] and [[VFX Studio]]. The current sedan already separates into parts. Keep it for the damage pass. These resources are optional. Listings reviewed, downloads and Studio compatibility untested.

## Pick by task

| Need | Source | First trial |
|---|---|---|
| Consistent HUD | [Nieobie Game Icon Pack](https://nieobie.itch.io/free-icons) · CC0 · 800+ rounded icons | Choose PNG v1.4. Look for reset, camera, settings and directional arrows in the white 128 px set. Tint a single style. Check the silhouette at 24 px on a phone. |
| Controller and keyboard prompts | [Kenney Input Prompts](https://kenney.nl/assets/input-prompts) · CC0 · 1,500 files | Map the actual reset and drift bindings. Hide desktop keys on touch. Keep the text action name if an icon fails. |
| Contact spark and ground dust | [Kenney Particle Pack](https://kenney.nl/assets/particle-pack) · CC0 · 80 files | Look for a narrow streak and soft puff. Try one small burst at the struck corner and dust only on the first hard landing. |
| Animated alternative | [North Star Studio Retro 3D Effects](https://cs5475.itch.io/free-retro-3d-effects) · CC0 | Use the hit spark or smoke PNG sheet, 4×4 layout, 16 frames. Ignore the Godot project. Test for frame bleed and stylistic fit. |
| More realistic smoke | [SEAMPROOF sampler](https://seamproof.itch.io/free-vfx-sampler) · custom commercial terms | Test one effect using loose PNG frames. Retain the included terms. Keep source pack out of the shared repo and do not redistribute it. |
| Later parking lot | [Kenney City Kit Roads](https://kenney.nl/assets/city-kit-roads) · CC0 · 90 files | Try a single lane segment against the truck turning circle. Preserve the smooth driving surface under decorative seams. |
| Later vehicle silhouettes | [Kenney Car Kit](https://kenney.nl/assets/car-kit) · CC0 · 45 files | Compare dimensions and separable pieces before adopting. Breakaway pivots unverified. |

## Studio tools

- [Flipdeck in Creator Store](https://create.roblox.com/store/asset/84974299259759/Flipdeck-VFX-Library) · [author walkthrough](https://devforum.roblox.com/t/flipdeck-a-vfx-library-organizer-plugin/4911866). Free organizer for existing effects. Import selected emitters, preview flipbooks and export collections to ServerStorage.Flipdeck. Use approved emitters as templates Claude can inspect via Studio MCP. Do not assume it can click plugin controls. A collection export does not grant texture rights.
- [Roblox Icon Library](https://devforum.roblox.com/t/roblox-icon-library-collection-of-4015-roblox-icons/3297926) searches local Roblox icons and copies identifiers. Try it for the F3 debug panel. Verify a chosen icon resolves on a client before depending on it. Keep CC0 artwork for the player HUD.
- [TerrainPaths](https://devforum.roblox.com/t/v30-terrainpaths-create-smooth-roadspaths-for-terrain/2983354) shapes terrain along splines. Try on a duplicate terrain patch only if the map needs a graded approach. Skip for a level parking lot.
- Defer [CIX Library](https://devforum.roblox.com/t/over-600-free-particle-with-cix-library-a-particle-library-plugin/2864815). Discussion disputes asset provenance. Check individual rights before use.

## First reusable collection

1. After the unadorned breakaway test, pick three approved textures at most. Record source URL, original filename, license, experience, approved asset ID and preview result. Ask before uploads. No need to import an entire library.
2. Author three named emitter presets in a test copy. BumperSpark follows metal contact, TireDust follows hard landing, and PanelScrape follows tangential contact. Compare each against no VFX on the same F7 approach. Reject effects that obscure the first loose part or make a graze look like a full launch.
3. Save approved templates where the project permits and tell Claude the exact Explorer paths. Have it clone the existing emitters onto local attachments and use the existing collision event. Cancel on F6 reset. No new server hits. Preserve visible dodge warnings without particles. [Roblox documents low-memory flipbook deactivation](https://create.roblox.com/docs/effects/particle-emitters).
