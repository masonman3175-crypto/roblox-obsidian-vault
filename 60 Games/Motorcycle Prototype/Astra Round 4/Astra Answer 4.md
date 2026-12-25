# Astra Answer 4 · New scenes for Cruise

**Build sunset first, tunnel second.** Looking at Cade's screenshot, the sky occupies almost 40% of the picture. In a vertical TikTok crop, most of the interesting roadside disappears. Change what fills the space above the vanishing point.

## 1. The four scenes

| Rank | Scene | Why |
|---|---|---|
| 1 | **Afterglow** | Burning orange sunset, black motorcycle silhouette, gold on damp asphalt. Huge difference for very little work. |
| 2 | **Underpass** | Dark concrete tunnel, rushing ceiling lights, red taillights and a brilliant blue exit. The most distinctive footage. |
| 3 | **Canopy** | Bright blue afternoon, dry asphalt, sunlight breaking through dense trees. Alternating shadows make speed visible. |
| 4 | **First Snow** | White fields, frosted trees, dirty snowbanks and freshly cleared black asphalt. A completely different season using existing geometry. |

Keep the current cloudy scene as **Outskirts**.

## 2. Exact lighting presets

These are my starting numbers for `Moto.LightLooks`. RGB values throughout. Keep Realistic lighting and GlobalShadows enabled.

| Setting | Afterglow | Underpass exterior |
|---|---:|---:|
| ClockTime | 16.5 | 18.25 |
| GeographicLatitude | -56.5 | 23.5 |
| Sun direction | Ahead, 9° left | Beside you, below left horizon |
| Brightness | 2.4 | 0.55 |
| ExposureCompensation | -0.25 | -0.35 |
| Ambient | 37,35,43 | 30,35,49 |
| OutdoorAmbient | 91,83,88 | 65,76,105 |
| EnvironmentDiffuseScale | 0.72 | 0.65 |
| EnvironmentSpecularScale | 1 | 0.95 |
| ShadowSoftness | 0.35 | 0.85 |
| **Atmosphere** | | |
| Density | 0.27 | 0.29 |
| Offset | 0.04 | 0.03 |
| Haze | 1.45 | 1.15 |
| Glare | 0.22 | 0 |
| Color | 255,218,177 | 174,195,235 |
| Decay | 151,158,184 | 104,119,159 |
| **ColorCorrection** | | |
| Brightness | 0 | 0 |
| Contrast | 0.09 | 0.10 |
| Saturation | 0.04 | -0.06 |
| TintColor | 255,246,236 | 218,232,255 |
| **Bloom** | | |
| Intensity | 0.12 | 0.20 |
| Size | 22 | 16 |
| Threshold | 0.93 | 0.88 |
| **SunRays** | | |
| Intensity | 0.035 | 0 |
| Spread | 0.72 | 0 |

### Afterglow

**Sky:** [Qwantani Sunset (Pure Sky)](https://polyhaven.com/a/qwantani_sunset_puresky), CC0.

Use the existing sky conversion script with a new color treatment. Preserve orange clouds near the horizon and cooler blue overhead. Open up the woods into fields so the sunset has room.

The unusual latitude is intentional. Cruise travels toward negative Z. These numbers target a sun about 4° above the horizon, slightly left of center. Verify with `Lighting:GetSunDirection()` and align the photographic sun with it. [Sun position calculation](https://devforum.roblox.com/t/formula-for-converting-lighting-data-to-sun-direction-python/3921848/29)

Disable the Roblox sun disc if the photograph contains one. Rotating the skybox alone does not rotate sunlight. [Roblox skybox documentation](https://create.roblox.com/docs/environment/skybox)

### Underpass

**Sky:** [Qwantani Dusk 1 (Pure Sky)](https://polyhaven.com/a/qwantani_dusk_1_puresky), CC0.

Grade toward deep cobalt blue. Keep a luminous horizon and nearly black trees. The existing red traffic lamps should become much more prominent.

## 3. The tunnel

I'd build a rectangular, twin-bore motorway tunnel through a wooded embankment.

| Feature | Specification |
|---|---|
| Length | 360 m |
| Position | 90 to 450 m through one 540 m repeat |
| Ceiling clearance | 6 m |
| Right outer wall | x = 11.75 |
| Central dividing wall | x = -9.75, 0.6 m thick |
| Opposite outer wall | x = -31.25 |
| Interior width | 21.2 m per bore |
| Entry and exit | 90 m of approach and open road at each end of the repeat |
| Construction | 12 identical 30 m shell sections |

Both carriageways enter separate openings in the same hillside. Continue the median barrier into the central wall. Keep the existing riding boundaries.

**Walls:** dirty ivory ceramic panels for the bottom 3.5 m, charcoal concrete above, grime along the base, thin horizontal amber stripe.

**Ceiling:** almost black concrete, two cable trays, occasional ventilation fans. Bake the shadows and grime into the textures.

**Lights:**

- Two longitudinal rows above the middle lanes.
- 5 m fluorescent fixtures every 12 m.
- Warm white RGB `255,224,184`.
- One 36 m maintenance section with deep red illumination, RGB `255,65,38`.
- Neon fixture faces and baked pools of light on the walls.
- **Maximum two additional real SurfaceLights**, shadowless, softly crossfading between nearby fixture positions to illuminate the motorcycle.
- Stretch nearby fixtures with the existing Beam blur technique.

Hide the vegetation, mist, turbines and power lines occupying the tunnel. Use a solid shadow-casting roof.

Reserve the tunnel lap before it enters the 900 m viewing distance. Keep its identity when the road wraps or the rider turns around. Leave four to seven ordinary laps between tunnels.

### Exposure

| Moment | Adjustment |
|---|---|
| Entering | Let the roof naturally darken the picture. |
| First 0.4 s inside | Ease exposure from -0.35 to +0.15. |
| Fully inside | Reduce environment diffuse to 0.35 and specular to 0.45. |
| Approaching exit | Let the opening become briefly overexposed. |
| First 0.25 s outside | Restore the exterior preset. |

The light needs to move across the gloves, tank and chrome. That's what will sell the footage.

At 135 mph the tunnel lasts 6 seconds. At 300 mph it lasts 2.7 seconds.

## 4. How scenes should change

**Both.**

Add a small selection underneath Ride.

`‹  AFTERGLOW  ›`

Offer Outskirts, Afterglow, Underpass, Canopy, First Snow and Random.

Keep weather fixed during a ride. Let tunnels and changes in roadside density happen naturally along the route. Underpass guarantees a tunnel on the first full lap ahead.

Keep Cade's existing nighttime title background.

## 5. What would make it look fake

| Problem | Fix |
|---|---|
| Everything turns orange | Keep shadows cool and the gloves black. |
| Two suns or sideways shadows | Match the photograph and actual sun direction. |
| Tunnel looks like a neon racing game | Dirty concrete, restrained bloom, mostly ordinary white lights. |
| Tunnel lights flicker violently | Long fixtures, overlapping illumination, no whole-screen brightness pulses. |
| Bike stays blue inside a warm tunnel | Reduce sky reflections and illuminate the cockpit locally. |
| Snow looks like white grass | Flatten the vegetation, expose dirty soil and vary snow coverage. |
| Frame time gets worse | Bake lighting, reuse meshes and remove hidden scenery. Cut real lights first. |

Require matched traffic tests against the existing scene. Average frame time and worst 1% must stay level or improve.

## 6. Three ten-second TikToks

**01 · Chasing the sun**

- 0–3 s: Start behind an 18-wheeler blocking the sunset.
- 3–6 s: Lean left and reveal the entire orange horizon.
- 6–10 s: Tuck, accelerate past it, sunlight across the tank.

**02 · Into the tunnel**

- 0–2 s: Blue twilight, black tunnel mouth filling the screen.
- 2–8 s: Hold 135 mph through the lights, overtake a car through the red section.
- 8–10 s: Burst into blue daylight as the exposure recovers.

**03 · Same bike, four worlds**

Four 2.5-second shots, matching speed, camera position and lean. Cut on each gear change.

Bright forest → snow-covered highway → orange sunset → dark tunnel.

I'd pin that one to the profile.

---

**My priority:** Afterglow is the cheapest way to make Cruise look twice as varied. Underpass is the scene I'd use to make people ask what game they're watching.

The lighting values and performance budget remain untested. I checked the project notes, screenshot and sky listings. No files or Studio content changed.