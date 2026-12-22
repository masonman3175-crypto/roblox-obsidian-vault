---
type: system
owner: shared
status: building
sources: []
updated: 2026-12-21
---

# START HERE - Park It Anyway

**The game:** drift an ice cream truck into a gap that is too small, let go, and send the parked cars flying. The pitch is in [[Park It Anyway]].

**Names, all the same project:** Park It Anyway is the game. Project Joyride is the driving code it runs on, so every code folder is called `Joyride`. The Studio place is still named "ultimate msyteru". It started from the "Soft Serve: Rush Hour" build.

## Get set up
1. Pull this repo. Open the folder in Claude Code (it reads `CLAUDE.md`) or Codex (it reads `AGENTS.md`).
2. In Roblox Studio open **ultimate msyteru**, placeId `106330967670341`. You need edit access. If you can't see it, ask Cade.
3. Connect the Roblox Studio MCP so the AI can see the place. Blender and its MCP are only needed for models: [[Park It Anyway - Tools Setup]].
4. Press Play. You should land on a rooftop garden. Walk through the GO DRIFT arch to get in the truck.
5. Tell your AI: "Read START HERE - Park It Anyway, then look at the place in Studio and tell me what you see before changing anything."

**The game code lives in Studio, not in this repo.** Pulling the repo gets you notes, Blender files and a few script copies. The copies can be older than Studio, so Studio wins.

## Controls
| Key | Does |
| --- | --- |
| W A S D | Drive and steer |
| Space (hold) | Drift |
| R | Reset the truck |
| H | Back to the roof |
| T | Go to the sedan test lot |
| F3 | Debug info |
| F6 / F7 | Reset the test sedan / next test approach (Studio only) |

## What works now (2026-12-21)
- Driving, drifting, camera, skids, score.
- One test sedan you can launch, dent and hit again mid-air. Two players see the same crash.
- Rooftop lobby, loading screen, GO DRIFT into the garage, top scores board, day and night.
- GO DRIFT scene: the garage door opens, the truck drives itself out, the door shuts, then you get the wheel. Any key skips it.
- Smashable street around the garage: 13 parked cars and 90 props, including trees and traffic lights. See [[Park It Anyway - Interactive Street]].
- New York style blocks: brownstones, a theatre, a corner cafe, a market, a record shop, an elevated train, and a skyline behind it. See [[Park It Anyway - City Look]].
- Clear day, sunset and night, with city, engine, skid and crash sounds.

## Not built yet
- **Parking.** The gap, the fit check and the double launch are the main idea of the game and are not in Studio.
- Parked cars in the street launch, but do not dent like the test sedan. `SedanController` still handles one target.
- CARS and EFFECTS shops (display only), garage, saving anything except best scores, phone and gamepad driving.
- The rest of the city. Past these blocks it is skyline and baseplate.

## Do next
The order is in [[Park It Anyway Build Order]]. Steps 1 and 2 are built.
1. A person drives it and says how the hits feel. Tests so far used scripted input.
2. Step 3, **One bay**: two cars per side, an empty gap, a clean double, a miss and a graze. This proves the game is fun, so do it before more map.

`One Bay/` has a head start: `Play.html` is a browser prototype comparing two parking controls, and `BayJudge.luau` is the fit check written in Luau. Neither is in Studio. Browser prototyping was stopped in favor of Studio, so treat them as reference.

## Where the code is (Studio)
| Folder | What |
| --- | --- |
| `ReplicatedStorage.Joyride` | `Config` (every tuning number), `TargetPhysics` (flying cars), truck and sedan builders |
| `ServerScriptService.Joyride` | `Main` and `Services`: vehicles, hit checks, sedan target, score, lobby, leaderboard |
| `StarterPlayerScripts.Joyride` | `Main` and `Controllers`: driving, camera, effects, HUD, sedan, lobby, sky |
| `Workspace.ApexTower`, `Workspace.City`, `Workspace.StationQuarter` | Tower with the roof lobby and garage, the buildings and skyline, and the roads and train |
| `ServerStorage.Backups` | Copies from before each big change. Don't delete. |

To skip the lobby while testing driving, set `StartMode = "DrivingTest"` in `Config.Lobby`. Put it back to `"Lobby"` after.

## Rules that save you pain
- **Say what you're working on before you start.** Two AIs can be in this place at once. Don't edit the same script or model.
- **Commit your Studio drafts and save the place** when you finish something. Otherwise your partner's Team Test runs old code.
- The server decides every hit and score. Never trust the client.
- This place has no `README_CONTRACT`, and nobody has agreed who owns what here yet. Settle that in chat first.
- This repo is **public**. No passwords, keys or private info.
- Update this page when something big ships.

## Read more
- Buildings, train, light, sound: [[Park It Anyway - City Look]]
- Smashable street: [[Park It Anyway - Interactive Street]]
- Lobby, tower, sky: [[Park It Anyway - Sky Garden Lobby]]
- How crashes sync: [[Park It Anyway - Multiplayer Destruction]]
- Hit feel and damage: [[Park It Anyway - Impact Feel and Breakaway Sedan]]
- First sedan and what was removed: [[Park It Anyway - Milestone 1 Build]]
- City and street art: [[Park It Anyway City]], [[60 Games/Park It Anyway/City/Frontage/Plan]]
- Original driving prototype: [[Project Joyride - Game Hub]]

## Making images
With the Codex app installed and signed in to ChatGPT, you or your AI can run this from the repo folder. It uses that person's own ChatGPT plan.

```powershell
.\tools\make-image.ps1 -Prompt "ice cream truck icon, thick outline, transparent background" -Out "60 Games\Park It Anyway\Concepts\truck-icon.png"
```
