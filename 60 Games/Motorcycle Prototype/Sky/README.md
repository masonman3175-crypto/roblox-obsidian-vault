# Overcast sky and lighting (installed 2026-12-23)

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

Not tested: other graphics levels, other PCs, phones.
