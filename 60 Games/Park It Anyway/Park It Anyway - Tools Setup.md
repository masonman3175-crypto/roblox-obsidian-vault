---
type: tool
owner: shared
status: building
sources:
  - "30 Robot Prompts/Park It Anyway - Install Approved Tools.md"
updated: 2026-12-21
---

# Park It Anyway - Tools Setup (2026-12-21)

Claude's install pass for `30 Robot Prompts/Park It Anyway - Install Approved Tools.md`. Downloads live in a private asset folder **outside the vault** in each dev's user folder. Nothing raw is committed here.

| Tool | Status | Notes |
| --- | --- | --- |
| VFX Studio plugin | Kept | Already installed, untouched. |
| Blender MCP | Installed and verified | Add-on `blender_mcp` is enabled and up to date (protocol 23/23, Blender 5.2.3 LTS, telemetry off). Scene read and viewport screenshot both worked. The old add-on file was backed up first. |
| Ponytail (Claude Code plugin) | **Manual** | The install was blocked by Claude's safety check, so Cade must run the two commands below. |
| Flipdeck (Studio plugin) | **Manual** | Needs a signed-in Creator Store "Get Plugin" click, then a check in Studio's Plugins tab. |
| Gvesster Free Icon Pack v3.1 (Basic) | Downloaded and verified | Free edition only. 64px and 256px sets. The license allows use in games. **No resale, repacking, AI training or uploading the pack as-is.** |
| Kenney City Kit Roads | Downloaded and verified | CC0. GLB/FBX/OBJ. Not added to the map (map work is on hold). |

## Ponytail commands (run in a terminal)
```
claude plugin marketplace add DietrichGebert/ponytail
claude plugin install ponytail@ponytail
```

## Icon shortlist (Gvesster, 256px "1st Outline")
- Reset: `Main/Rebirth and Auto Open` (circular arrows).
- Settings: `Main/Settings` (gear).
- Rewards: `Item/Gift` (also Chest and Trophy).
- Garage: **missing** from the pack. The closest is `Main/House`. A car or garage icon still needs a source.

## Kenney road pieces to try first
- Straight: `road-straight`. Corner: `road-bend`. Also square, barrier and sidewalk variants.

Related: [[Park It Anyway - Multiplayer Destruction]].
