---
type: system
owner: shared
status: building
sources: []
updated: 2026-12-22
---

# START HERE - Park It Anyway

**The game:** drive an ice cream truck (or a car you unlock) through a city that breaks. Smash things for a growing chain, and drift-park into tiny gaps for extra time and coins. The pitch is in [[Park It Anyway]].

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
| Space (hold) | Drift. Longer slides charge a boost |
| Let go of Space near a glowing space | Park |
| R | Reset the truck |
| H | Back to the roof |
| T | Go to the sedan test lot |
| F3 | Debug info |
| F6 / F7 | Reset the test sedan / next test approach (Studio only) |

## What works now (2026-12-22)
- **Smash runs:** the first smash or park starts a 26 s clock. Every hit pops a "+50" that stacks into a chain with a multiplier. Kiosks, scaffolds, water towers and soda tanks break or explode and set each other off. See [[Park It Anyway - Interactive Street]].
- **Parking** is now the bonus: drift into a glowing space, both neighbour cars launch, more time and coins. See [[Park It Anyway - Parking Loop]]. Play in the lobby puts you on the street, Play there starts a round. Score pays coins 1 to 1, prices are in the tens and hundreds of thousands; the one multiplier for later is `Config.Parking.Coins.Multiplier`.
- **Map is being rebuilt (street plan 3):** the roads, buildings, traffic, people and street props are done. Gameplay and UI fixes come next. See the last part of [[Park It Anyway - City Look]]. The old four blocks with a drive-through mall, a park, a car park, rooftops and a boardwalk with a big wheel. Five launch ramps, none on a street. See [[Park It Anyway - City Look]].
- **Shop:** five loot crates, one per kind of thing (earned coins only, odds shown, pity). Cars only come from the Car Crate, ones you do not have are silhouettes. Every car has its own power and four upgrades (`ShopCatalog.Cars`), and each upgrade is a part on the car (`CarLook.Parts`, models in `Joyride.CarParts`). **Your Ride** shows what the car wears. The **Upgrades** button opens the tune shop, a service floor inside the parking tower with your car on a turntable and the real city behind the window (`TuneRoom`, `UpgradeScreen`). **Settings:** music (twelve chill songs), sound effects, menu clicks, camera shake. Goals is still a placeholder.
- **Admin window** (the place owner, and everyone in Studio): coins, luck, unlocks, max upgrades, smash sounds to pick from. The server checks who asks (`WalletService`).
- Rooftop lobby, loading screen, GO DRIFT into the garage. Driving back into the garage returns you to the lobby.
- Smashable street, traffic and people, same for every player. See [[Park It Anyway - Interactive Street]].
- Day, sunset and night. City sounds only: engine, tyre and hit sounds are off until Cade handles them.
- **Look, pastel pink and blue (was "Neon Dusk"):** lobby buttons, Drift Shop, truck window, driving display and results. Rules and parts in `UI Kit/README.md`. Use it for every new screen.

## Not built yet
- The CARS and EFFECTS stands on the roof are still display only. Saving of cars, upgrades and settings is written but has never run on a live server.
- Phone and gamepad driving are not tested.
- Street cars launch but do not dent like the test sedan.

## Do next

The full list from Cade is in [[TO DO - Park It Anyway]]. Start there.
1. A person drives it and says how parking and jumps feel. Tests so far used scripted input. Tune in `Config.Parking` and `Config.Air`.
2. Goals window in the Neon Dusk look. Launch steps: [[Park It Anyway - Launch Checklist]].
3. More breakable buildings if the smashing feels good (Cade's call). Order: [[Park It Anyway Build Order]].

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
- Parking, scoring, jumps: [[Park It Anyway - Parking Loop]]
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
