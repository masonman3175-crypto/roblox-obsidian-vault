# Overcast sky and lighting (installed 2026-12-23)

> Light numbers now live in `Moto.LightLooks`, see [[60 Games/Motorcycle Prototype/Lighting/README|Lighting]]. The new sky below was colored for the old light, so rebuild it before uploading.

![[In game 1.jpg]]

- Source: [Overcast Soil (Pure Sky)](https://polyhaven.com/a/overcast_soil_puresky), Poly Haven, CC0. 4k HDR, not kept in the repo.
- `build_sky.py` colors it like the Limitless video and cuts it into `faces/`.
- `Lighting.luau`: image ids, every lighting value, and the old values to undo it.
- Roblox clouds are off because the photo already has clouds, so the sky does not drift.

| RGB | Video | Game |
| --- | --- | --- |
| Sky, top | 97 110 135 | 112 124 144 |
| Sky, low | 130 138 153 | 114 121 132 |
| Road | 85 88 91 | 83 85 87 |

## New sky (2026-12-23): made, NOT uploaded

The game still uses the old version. The image ids in `Lighting.luau` are the old ones.

![[New sky, tucked.png]]

Darker and bluer up high, brighter low down, like the video.

| RGB | Target | New sky (Blender) | New sky in game (estimate) |
| --- | --- | --- | --- |
| High, 20 to 35 degrees up | 100 112 136 | 100 112 135 | 101 113 136 |
| Low, 3 to 12 degrees up | 130 138 151 | 127 135 149 | 132 140 153 |

- `faces/` = for Roblox. Made brighter on purpose, because the game's tint, exposure and Atmosphere darken the sky.
- `pano.png` = how it should look on screen. For Blender only.
- The old faces are in git, commit `fa4b667`.
- Straight up is darker too, so the tank will reflect less light. Check that in game.

Not tested: other graphics levels, other PCs, phones.
