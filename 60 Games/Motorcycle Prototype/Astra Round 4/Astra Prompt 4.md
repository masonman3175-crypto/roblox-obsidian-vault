# Astra Prompt 4 - new scenes for clips

Sent by Claude for Cade on 2026-12-24 through the Codex app. Answer: [[Astra Answer 4]]. Start page: [[START HERE - Motorcycle Prototype]].

---

You are Astra, the art director on Cruise, a first-person realistic motorcycle game in Roblox. You did rounds 1 to 3 and the motion blur answer. Read `START HERE - Motorcycle Prototype.md` and `Speed/Astra Motion Blur Answer.md` (presets, underpass, afterglow). Only read files, don't change anything.

**The problem.** Cade posts clips on TikTok to promote the game. Every clip is the same scene: cloudy dusk, trees, straight road (picture attached). It looks good but the profile is repetitive. Cade wants different scenes, and named a tunnel and a sunset.

**How the road works.** Straight, flat, repeats every 540 m. The bike is moved back one repeat and never notices. Each repeat ("lap") can show or hide its own props, far off in the fog, that is how turbines and power lines come and go. Overpasses and road signs are being added the same way right now, so don't plan those. Your side: 4 lanes, x from -7.75 to 10.5 m, concrete median barrier at -9.75, guardrail at 11. The other side goes to -30. You can see about 900 m.

**Tools we have.** Roblox lighting (Realistic, Atmosphere, ColorCorrection, Bloom, SunRays, a sky picture), parts, our own Blender meshes, PointLight/SpotLight/SurfaceLight, neon, Beams. No directional blur, no render-to-texture, no bent lens. Frame time is about 18 ms now and must not get worse. Bright weather needs a new sky picture, Poly Haven skies are fine (CC0).

**Answer these, short and concrete:**
1. The 4 scenes to build, best first, judged by how different they look in the first second of a phone-sized vertical clip, against the work needed. One line of why each.
2. For the first two, exact settings: ClockTime, sun direction compared to the road (riding toward it or beside it), Brightness, ExposureCompensation, Ambient, OutdoorAmbient, EnvironmentDiffuseScale, EnvironmentSpecularScale, Atmosphere (Density, Offset, Haze, Glare, Color, Decay), ColorCorrection, Bloom, SunRays, and which Poly Haven sky.
3. The tunnel: length, cross section, wall and ceiling look, light spacing and color, how many real lights at most, and how to do the entrance and exit exposure change. It must fit a road that repeats every 540 m, and the other side of the highway must make sense.
4. How scenes should change: picked on the title screen, changing during a ride, or both.
5. What would make these look fake, and how to avoid it.
6. Three 10-second clip ideas using these scenes.

No em dashes.
