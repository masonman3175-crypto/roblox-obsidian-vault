---
type: ui
owner: shared
status: building
sources: []
updated: 2026-12-22
---

# Park It Anyway - UI Kit

> **Update 2026-12-22, round 2:** everything a bit smaller (`Glass.fit`). Painted stages behind pictures (`Glass.scene`, from `Crates/backdrops.py`). Crates and the tune shop room come from `Crates/crates2.py` and `Crates/tuneshop.py`, painted by `paintkit.py`. Panels that leave the game in view are tilted boards (`TiltBoard`).
>
> **Tune shop, city view:** `Crates/tuneshop.py` builds the room in eight sets, each under 18,500 triangles (the limit before `paintkit` thins it out and ruins round shapes). `finish(..., pbr=True)` also bakes how shiny and metallic things are. Pictures: `Screens/Tune shop *.jpg`.

> **Update 2026-12-22, later: pastel pink and blue.** Wins over everything below. No hanging art, no decorations breaking the window edge, no dark violet. Colours live in `Glass.Tones`. Pictures of outlines and auras use a car (`Glass.lined`). Big numbers are short (`Glass.short`). Crates come from `Crates/crates.py`, icons from `source/`.

> **Update 2026-12-22, "Neon Dusk":** Cade found Candy Dusk too chunky and too young. Same font, icons and press feel, but: darker violet glass, thin neon rims, slimmer lips and outlines, shiny gradient words, a faint pattern in every panel, drifting specks, a burst on click, and hanging or curling art that breaks out of the window edge. Rarity colours: grey, blue, purple, gold. Helpers in `Glass`: `window, hang, texture, motes, burst, glow, rays, rim, divider`. Where this differs from the rules below, this wins.
>
> ![[60 Games/Park It Anyway/UI Kit/Dusk/Screens/2026-12-22 Neon crates.jpg]]
> ![[60 Games/Park It Anyway/UI Kit/Dusk/Screens/2026-12-22 Your Ride.jpg]]
>
> Some icons come from the paid Gvesster pack. They live in Roblox only: do not commit or share the files.

**Look: Candy Dusk.** Blue, purple and pink like the sky at sunset. Soft candy surfaces, one dark navy outline round everything, fat white words, and pictures that poke out of their tiles. Any AI building a screen should start here, not from a plain rounded box.

![[60 Games/Park It Anyway/UI Kit/Dusk/Screens/Shop.jpg]]

Mockups we aimed for: `Dusk/Mockups/`. The real game: `Dusk/Screens/`. The older navy enamel sign look (`Board.png`, `Plates/`, `Icons/`, `Screens/`) is retired.

## The rules
1. **Surface:** outline, lip (a darker strip underneath), face with one smooth top to bottom gradient, thin light along the top edge. Nothing else. No gloss bands, dots or patterns.
2. **Outline:** `1B1740`, never black. Same colour on shapes, icons and words. 3 to 4 px.
3. **Words:** Fredoka One, white, dark edge about 1/11 of the letter height, small hard drop. Small lines use Builder Sans with no edge.
4. **Pink is for the one thing to press.** Purple for panels, dark purple for numbers, blue for "Equip", mint for "Equipped".
5. **Pictures poke out** past the top of their tile. This is what keeps it from looking flat.
6. **Clean beats busy:** few words, real gaps, one big thing per screen. If a part does not help you choose or press, leave it out.
7. **Motion:** hover lifts and tilts the picture, press sinks the face into the lip, windows and tiles pop in one after another. All of it turns off with Reduced Motion.
8. **Tilt** only things that celebrate: "Perfect!", the results ribbon, "Winter" tags.
9. **Behind a window:** blur plus dusk purple `3A2A88` over the whole screen, notch included.
10. **Never write "smoke shop"** on screen. It is a tobacco store and Roblox bans tobacco references. Say "Drift Shop" and "drift clouds".

## Colours (top, bottom, lip)
| Tone | Hex | Use |
| --- | --- | --- |
| Panel | `5249B8` `393287` `2A2468` | Cards, Settings |
| Deep | `403A92` `2D2869` `211D50` | Coins, score, prices |
| Peri | `9094FA` `666AE4` `4A4DB9` | Clock, Robux prices, second buttons |
| Pink | `FFA3D3` `FF6FB6` `D84C92` | Main button, close, streak |
| Sky | `8BDDFF` `52B8F7` `348DCD` | Equip, Truck |
| Grape | `C3A6FF` `9874F0` `7452C9` | Goals |
| Gold | `FFDF87` `FFC244` `D8952B` | You can afford it |
| Mint | `93F0C5` `55CC97` `38A276` | Equipped |

## In Studio
- `Controllers.Glass`: colours (`Tones`), picture ids (`Art`) and the parts: `slab` (surface), `button`, `big` (outlined words), `wide` (icon + word), `icon`, `coins`, `close`, `play`, `pop`, `tween`.
- `ShopScreen`: Drift Shop. `Rooftop`: lobby buttons and truck window. `MenuController`: opens windows, toasts. `RunHud`: driving, grades, results. `Dashboard`: speed.
- Surfaces are live shapes, so they stay sharp at any size. Pictures are only for illustrations. Asset ids live in `Glass.Art`, the files in `Dusk/Art/`.

## Making more (the disassemble method)
1. Have ChatGPT draw the **whole screen** first, in this style. Pick the one that feels right and save it in `Dusk/Mockups/`.
2. Take it apart: outline, face, lip, light, words, pictures.
3. Rebuild every surface and word live with `Glass`. Never paste the mockup in.
4. Ask ChatGPT for the pictures again on one sheet, flat green `#00FF00` background, dark navy outline. Cut with `source/cut-sheet.ps1`.
5. Upload, add the id to `Glass.Art`, then compare the game and the mockup side by side.
6. Check 1920x1080, a phone upright and a phone sideways.

Related: [[START HERE - Park It Anyway]], [[Park It Anyway - Launch Checklist]]

## Button sounds
Made by Cade in FL Studio, in `Sounds/`. Played by `UIKit.PlaySound`; ids and volumes are in `UIKit.Sounds`.

| File | Used for | Asset |
| --- | --- | --- |
| Click5 | Hover (mouse only) | `rbxassetid://110237901806270` |
| Click2 | Press | `rbxassetid://117503277225841` |
| Click4 | Window opens | `rbxassetid://75715242044218` |
| Click1 | Window closes | `rbxassetid://108727198804789` |
| Click3 | Spare | `rbxassetid://98643279696749` |

## Lobby buttons
- Bottom centre: **Play**, the only big button.
- Left side, top to bottom: **Shop** (Drift Shop), **Truck** (your truck), **Goals** (coming soon), **Settings** (coming soon).
- Top left: coins, in the lobby and while driving. Under the score on an upright phone.
- Driving, top centre: score, clock, points multiplier.
