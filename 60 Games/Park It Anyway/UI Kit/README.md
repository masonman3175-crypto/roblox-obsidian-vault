---
type: ui
owner: shared
status: building
sources: []
updated: 2026-12-21
---

# Park It Anyway - UI Kit

**Look: toy enamel parking signs.** Navy stamped-metal signs with a cream rim and a chunky lip, plus ice cream truck pink and sunny yellow. Any AI building a screen should pull from here, not start from a plain rounded box.

![[60 Games/Park It Anyway/UI Kit/Board.png]]

Screenshots from the game are in `Screens/`.

## The rules
Taken from looking at the real references in `Roblox References/Source/ui-styles` (09 cartoon, 10 candy, 11 glossy, 40 racing HUD) and the button notes in Ultimate Slop Hub.

1. **Outline:** near-black navy, not black. About 5% of the plate height, all the way round.
2. **Lip:** a solid darker strip under the face, 8% of the height on plates and 14% on buttons. This is what makes it feel like a toy.
3. **Rim:** one thin cream line set in from the edge, half as thick as the outline. Navy plates only.
4. **Two flat tones, no airbrush:** the top half of the face is one step lighter, with a hard line between.
5. **Highlight:** one short white tick in the top left corner of yellow buttons and pills. Never a full gloss band.
6. **Corners:** cut at 45 degrees like a road sign, then softened. The run clock is the only shape with pointed ends.
7. **Type:** Fredoka One. White with an ink edge about 1/12 of the letter height. On yellow, plain ink with no edge. Small labels use Builder Sans.
8. **Tilt:** only things that celebrate are tilted (grade band 4 degrees, combo 5). Plates that stay on screen sit straight.
9. **Icons:** one ink outline around the whole shape, 2 or 3 flat colours, one white shine. They are a bit bigger than the text beside them.
10. **One big thing per screen:** yellow is for the main action only. Everything else is navy.
11. **Press:** the face sinks into the lip (swap to the Pressed picture). Don't just darken it.
12. **Words:** few and plain. "Time's up", "New best!", "Clean".

## Colours
| Role | Hex |
| --- | --- |
| Face, lighter half, lip | `22305F`, `2C3D74`, `141C3D` |
| Outline and dark text | `12172E` |
| Rim, soft labels | `FFF4DE` |
| Main action, perfect, medium bay | `FFC928` (lip `D98A12`) |
| Streak, combo, hard bay | `FF4F93` (lip `C92A69`) |
| Parking, clean, easy bay | `4FC3FF` (lip `1F86C9`) |

## Plates
Slice left and right only, and set `SliceScale` to height / picture height. That keeps the rim and lip in proportion. `Glass.plate` does it for you.

| Picture | Size | Slice X | Asset id |
| --- | --- | --- | --- |
| Sign | 256x176 | 60, 196 (big cards also slice Y 60, 100) | 113322378331484 |
| Timer | 384x176 | 90, 294 | 128669623260552 |
| Ticket | 320x144 | 56, 264 | 100020294934445 |
| Pill | 192x96 | 46, 146 | 108674349167053 |
| Button / Pressed | 256x144 | 74, 182 | 111292912293357 / 95696705454258 |
| ButtonNavy / Pressed | 256x144 | 60, 196 | 131372378451381 / 116441463714093 |
| Burst (white, tint it) | 512x512 | don't slice | 72492233961817 |
| Awning (small cards only: it grows with the width) | 1024x176 | don't slice | 97372500293873 |
| Pin (white, tint it) | 256x256 | don't slice | 107874186485220 |

## Icons (256x256)
| Icon | Asset id |
| --- | --- |
| Clock | 139850371340617 |
| Streak | 115298272911164 |
| Trophy | 132686921977106 |
| Jump | 113304532408487 |
| Parking | 104950786049325 |
| Garage | 74760152099505 |
| Coin | 100822626041324 |
| Shop | 113340315216714 |
| Settings | 128941332500603 |
| Play | 133932309206443 |
| Arrow (white, tint it) | 84888980441953 |

## In Studio
`Controllers.Glass` holds the ids, colours and helpers: `plate`, `icon`, `big` (outlined text), `button`, `wide` (icon + word), `card`, `awning`. `Controllers.RunHud` is the driving HUD. The loading screen and the speed line keep their own thin white look on purpose.

## Making more
- **Drawn as code:** add the shape to `source/draw.mjs`, then run `node source/draw.mjs`. It needs Edge or Chrome, writes transparent PNGs and checks the transparency.
- **With ChatGPT:** `source/chatgpt-board-prompt.txt` has the prompt for a full design board in this style. It was not used: ChatGPT's image limit was reached on 2026-12-21, so everything here is drawn by `draw.mjs`.

Related: [[START HERE - Park It Anyway]]

## Button sounds
Made by Cade in FL Studio, in `Sounds/`. Played by `UIKit.PlaySound`; ids and volumes are in `UIKit.Sounds`.

| File | Used for | Asset |
| --- | --- | --- |
| Click5 | Hover (mouse only) | `rbxassetid://110237901806270` |
| Click2 | Press | `rbxassetid://117503277225841` |
| Click4 | Window opens | `rbxassetid://75715242044218` |
| Click1 | Window closes | `rbxassetid://108727198804789` |
| Click3 | Spare | `rbxassetid://98643279696749` |

## Lobby buttons (layout decided, art still placeholder)
- Bottom centre: **Play**, the only big button.
- Left side, top to bottom: **Shop** (smoke flavours), **Truck** (your truck), **Goals** (coming soon), **Settings** (coming soon).
- Top left: coins, in the lobby and while driving.
- Driving, top centre: score, clock, points multiplier.
