# Lighting and contact shadow (2026-12-23)

## Latest: no water, no map edge (place version 52)

![[6 No more map edge.jpg]]

- Cade didn't like the puddles. Water is gone, the dark damp spots stay (`WET` in `HighwayTest`). `PuddleShine` and `Moto.Puddles` are deleted.
- The land was a strip that stopped in midair. Now flat ground runs to the horizon (`plain` in `HighwayTest`), the hills sink into it (`Land.Plain`), and a second forest line stands about 300 m out.

## Drifting mist, open land, puddles (place version 50)

![[5 Mist, land and puddles.jpg]]

| What | Where | Now | Before |
| --- | --- | --- | --- |
| Fog over everything | look 5 in `LightLooks` | `Density` 0.27, `Haze` 1.1 | 0.36, 2.2 |
| Drifting mist banks | `Moto.Mist`, `mist` in look 5 | 0.85 | none |
| View width | `BikeConfig` `Fov`, `FovAtTopSpeed` | 82, +13 | 72, +15 |
| Camera height | `Eye` y, `TuckEye` y | 1.30, 1.14 | 1.27, 1.11 |
| Windshield | `BikeMeshes.body__screen_1` | Transparency 0.85, Reflectance 0.1, color 20,24,28 | 0.70, 0.03, 28,32,36 |
| Puddles | `WET` in `HighwayTest`, `World.PuddleShine` 0.5, shapes in `Moto.Puddles` | new | none |
| Land | `Moto.Land` | Roblox terrain that rises and drops | straight grass banks |

- Mist: soft puffs that swell and slide over each other. The haze also gets thicker and thinner as you ride.
- Puddles only reflect the sky, not trees or the bike.
- The first seconds after loading look darker, probably while the sky light loads (unverified).

## Earlier: after rain, foggy

![[4 Fog and bike blur.jpg]]

- Look 5 in `Moto.LightLooks`, the game starts on it. Fog thickness is `Density`. The old look is still number 1, key **L**.
- The K key is gone. You can't see the bike's shadow from the seat, it only shows in outside views.
- Road is darker and a little shiny, like it just rained. This part shows in all five looks. Dry again: `ROAD` = 156, 149, 139 and `Reflectance` = 0 in `Moto.HighwayTest`.
- Uneven dirt on the edge of the asphalt, `stage.edge` in `Moto.HighwayTest`. Replaced by the ragged edge pictures, see Motion blur.
- Fixed thin lines floating over the trees.
- Bike blur: see [[60 Games/Motorcycle Prototype/Speed/README|Motion blur]].

## Earlier: the four looks

![[1 Before and after.jpg]]

Looks 1 to 4 in `Moto.LightLooks`. Press **L** while riding to switch.

| # | Look | Verdict |
| --- | --- | --- |
| 1 | old | Exactly how it was. Blue and dark |
| 2 | natural (Astra A, exact numbers) | Good, but the horizon is still a bit dark |
| 3 | after rain (Astra B, exact numbers) | Moody, but the low sun turns grass yellow and throws a shadow off to the side |
| 4 | bright horizon | Look 2 with brighter haze. Was my pick |

- **Undo:** `LightLooks.Start = 1`, and `ContactShadow.new()` has `on = true`, set it to false.
- Bloom, sun rays, clouds and the sun disc are off in all four. Same sky pictures. Nothing uploaded.

## What was wrong
- **Dark horizon:** mostly the haze color. It was darker than the sky, so far away things faded to dark. The sky picture is also dark below the horizon, where there is no land. The blue tint made it bluer.
- **Floating bike:** the wheels really were about 2 cm off the road when stopped, and up to about 9 cm off at speed, because the road bumps you feel also moved the drawn wheels. Now they touch within 1 mm. The bumps still feel the same.
- **No shadow:** a cloudy sky gives almost no sun shadow, and nothing darkened the road under the bike. `Moto.ContactShadow` adds that. Astra's sizes and strengths were invisible on this asphalt, so it is bigger and darker.

## Measured (RGB from the same camera spots)
| | Old | Natural | After rain | Bright horizon |
| --- | --- | --- | --- | --- |
| Sky, high | 135 151 174 | 155 164 180 | 151 159 178 | 156 165 181 |
| Sky, low | 113 119 131 | 122 124 133 | 99 104 118 | 139 142 151 |
| Road | 82 86 89 | 99 98 97 | 71 71 73 | 101 100 98 |
| White line | 140 148 156 | 160 160 162 | 140 142 147 | 161 161 163 |

| Frame time, ms | Median | Worst 1% | Worst |
| --- | --- | --- | --- |
| Old, 134 mph | 16.62 | 18.27 | 18.54 |
| Old, 300 mph | 16.62 | 18.54 | 18.82 |
| Bright horizon + shadow, 134 mph | 16.65 | 18.24 | 19.18 |
| Bright horizon + shadow, 300 mph | 16.59 | 18.39 | 18.85 |

Studio on Cade's PC, 8 seconds each, screen capped at 60 fps. The shadow takes about 0.015 ms a frame.

## Known and not checked
- The road is now lighter than the Limitless video (101 against 88).
- Console prints "No asset content representation found". 9 of our pictures it or a load check flagged all showed up fine on screen. Three ids it lists (136763161576863, 129472770807790, 134509887819616) are not in our scripts or materials. What they are is unknown.
- Not checked: other PCs, phones, low graphics levels, flicker while moving.

## Files
- `LightLooks.luau`, `ContactShadow.luau`: copies of the Studio scripts. Small edits were also made in `Moto.BikeSim` (`roadFront`, `roadRear`), `Moto.BikeModel` (wheels sit there) and `RideBike` (keys L and K).
- `LookTestDriver.luau`: the camera spots for the pictures. Not in the game. Put it in `Moto` as a ModuleScript to shoot again, then delete it.

![[2 All four looks, riding.jpg]]
![[3 All four looks, outside.jpg]]
