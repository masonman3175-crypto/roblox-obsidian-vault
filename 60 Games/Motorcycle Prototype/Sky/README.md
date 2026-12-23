# Overcast sky and lighting (not installed)

## Files
- `faces/Skybox*.png`: six 1024 px images, named after the Sky properties.
- `preview.png`: the six faces unfolded.
- `Lighting.luau`: the recipe, old values in comments.
- `build_sky.py`: remakes the faces from the download.

## Install (needs Cade's OK to upload)
1. Upload the six images.
2. Paste the ids into `Lighting.luau` and run it in the command bar in Edit mode.

## Sources (all Poly Haven, [CC0](https://polyhaven.com/license), no credit required)
| Sky | Author | Use |
| --- | --- | --- |
| [Mud Road (Pure Sky)](https://polyhaven.com/a/mud_road_puresky) | Sergey Rudavin, Jarod Guest | **Used.** Broken clouds, neutral, slightly cool |
| [Overcast Soil (Pure Sky)](https://polyhaven.com/a/overcast_soil_puresky) | Sergej Majboroda, Jarod Guest | Backup. Moodier, warm strip on the horizon |
| [Snow Field (Pure Sky)](https://polyhaven.com/a/snow_field_puresky) | Sergej Majboroda, Jarod Guest | Backup. Softer, has a blue patch |

Source file: Poly Haven's tonemapped JPG (not the raw HDR), found through their official API. A Roblox skybox is a normal image, so the HDR range would be lost anyway.

Changed: white top dimmed 7%, horizon lifted about 8%, lower half painted flat asphalt grey.

## What to expect
Visible cloud shapes, a brighter band low in the sky, darker undersides on the bike, less blue-grey wash. The road will probably look darker (less ambient light). If too dark, raise `ExposureCompensation` first.

## Why photo 04 is bright and 08 is dark (unverified)
Measured sky brightness (0 to 255): 04 = 176, 24 = 174, most others 115 to 135. The road is brighter in 04 too.

**Most likely:** Roblox graphics quality is on Automatic (checked), so it changes while you play. High quality draws the thick clouds (Cover 0.97, Density 0.9) and haze (3) darker and greyer. Lower quality draws them bright.
- For: the earlier note "high graphics looks darker and hides clouds". No script touches lighting (checked). Photos 04 to 07 go from bright to darker at the same settings.
- Against: it could also be clouds or sky lighting still loading right after play starts.

**Test (whoever owns play mode):** stand still at one spot.
1. Roblox menu, Graphics Mode Manual. Screenshot at level 3 and level 10.
2. Wait 30 s at each level and screenshot again. A change over time means loading, not quality.
3. At level 10, turn `Terrain.Clouds.Enabled` off, screenshot. Then set `Atmosphere.Haze` to 0, screenshot. Whichever brightens it is the cause.

## Also unverified
- Nothing was run in Studio. All lighting numbers are first guesses (mostly Astra's). Frame rate not tested.
- Seams: the edges match exactly, using the face layout read from Roblox's own default sky files. Not yet seen in game.
- Which compass direction the bright patch faces in game.
- 1024 px: the usual skybox cap, from forum posts. The official page allows textures up to 4096 and says nothing specific for skyboxes.
- Atmosphere may still grey out the low part of the new sky. Lower `Density` if so.
- With Roblox clouds off the sky no longer drifts.
