# Astra Answer

Pasted by Cade on 2026-12-23. Photos: [[Astra Review Photos]]. Question: [[Astra Prompt]].

bro, i went through all 24 screenshots in Astra Review, the motorcycle project notes, and the actual Blender scripts that generate your arms. i also compared them against real motorcycle POV images.

i think you're closer to having a convincing motorcycle than you are to having convincing footage. there's a big difference.

right now it looks like a reasonably detailed motorcycle being rendered inside a game engine. everything is too visually independent. the bike, the rider, the road and the lighting don't feel like they're sharing the same physical environment.

there weren't any REAL screenshots in the folder, and i couldn't independently play the Limitless trailer. i used actual motorcycle POV reference stills alongside your existing reference analysis.
1. the three biggest giveaways
1. the lighting has almost no depth. the materials barely react to the environment, especially the black surfaces.
2. the rider's anatomy is fundamentally wrong. i found evidence of this in the actual Blender generation code.
3. the camera looks like a perfectly clean game viewport. the perspective, exposure, optical characteristics and speed effects don't resemble a physical camera enough.
the empty road is obviously contributing, but you could put this exact setup on a beautifully modeled highway tomorrow and it'd still look like a game.
2. the arm problem
this is the most objectively identifiable problem.

look at 06, 14, 16 and 24. the outside forearm looks like another limb coming out of the rider's wrist.

i checked how claude actually constructed the arms.

the exported neutral pose in Bike/exports/layout.json contains these measurements:
right arm joint	distance from bike center	height
shoulder	18.5 cm	104 cm
elbow	42.6 cm	89.2 cm
wrist	25.5 cm	96.5 cm
grip	28 cm	95.1 cm
your elbow is already 24.1 cm farther outward than your shoulder in the exported pose.

your wrist is then 17.2 cm inward from your elbow.

that's before accounting for anything happening during a turn.

i also found this in pose_arms.py:
along, hint = reach.normalized(), V((-1, .1, -.55))

the elbow direction is explicitly biased much more outward than downward.

using the exported joint positions and the hand orientation calculated by the Blender script, i get approximately 56 degrees of misalignment between the forearm and the wrist-to-knuckle direction in the exported pose.

that's a geometric estimate, not a measurement of the live wrist joint. but it's already an enormous red flag.
what a real rider does
for a hard left turn:
stage	real rider behavior
initiation	head starts looking through the corner. shoulders begin moving inward. right arm begins extending.
entering lean	left elbow bends and drops. right forearm reaches across the outside of the tank.
increasing lean	torso lowers and moves inside. the outside shoulder comes forward. both wrists remain reasonably aligned with their forearms.
settled	outside arm is relatively extended and relaxed over the tank. inside elbow is bent. head remains considerably more level than the motorcycle.
reversing direction	the torso transitions across the motorcycle and the arms progressively exchange roles.
this is consistent with real sport-bike cornering technique, although a street rider generally uses less exaggerated body positioning than a track racer. johnmckown.com
what's happening in yours
photo	what i see
01	the arms are acceptable from this angle, but already quite wide.
02	both sleeves become more visible and the unnatural outward elbow direction starts showing.
04	right forearm begins separating visually from the hand's direction.
05	right glove remains nearly upright while the forearm shoots horizontally across the screen.
06	one of the worst examples. the cuff forms an abrupt corner and the forearm appears folded underneath it.
07	the problem becomes less visible because the outer arm is cropped.
08	the same problem develops on the left side.
09	the left forearm looks almost perpendicular to the glove.
10	outside arm mostly leaves the frame.
11	the same distortion happens at 21 mph, which rules out high-speed FOV expansion as the sole cause.
12	the arms are heavily cropped, making wrist alignment difficult to judge.
13	the left arm is already very wide during the direction change.
14	the sleeve appears to terminate against the side of the cuff.
15	the left elbow remains excessively far outward as the bike continues rotating.
16	particularly bad. the right arm looks disconnected from the direction of the hand.
17	the outside glove becomes disproportionately dominant in the frame.
18	the same deformation remains visible at 257 mph.
19	tucking makes the issue less prominent, although the arm is still rather horizontal.
20	relatively convincing from this angle.
21	reasonably convincing arm silhouette, helped by the wide perspective.
22–23	the exterior views confirm that the issue exists in the physical arm pose. the camera exaggerates it, but isn't creating it entirely.
24	the real keyboard ride reproduces the issue, so it isn't exclusive to the scripted test.
what i think is causing it
these are my confidence estimates, not measured probabilities.
cause	confidence
incorrect elbow direction and arm pose	very high
hand orientation relative to the forearm	very high
shoulder placement and insufficient reach	high
arm mesh deformation near the cuff	high
excessive head separation from the bike	medium
FOV distortion	medium
the underlying glove model itself	low
the previous fix probably failed because claude was trying to smooth the deformation of an anatomically bad pose.

adding more bones won't solve that by itself.
numbers i'd start testing
these are proposed animation targets for your game, not universal human anatomy measurements.
parameter	current	try
elbow distance from center, neutral	42.6 cm	25–30 cm
elbow below wrist, neutral	7.3 cm	10–16 cm
shoulder height, neutral	104 cm	108–110 cm
shoulder position along bike, neutral	8 cm rearward of origin	14–18 cm
shoulder spacing	37 cm	retain initially
wrist bend	visibly excessive	aim for 10–15° total where feasible
maximum transient wrist bend	unknown	approximately 25°
maximum head lateral lag	22 cm	test 10–14 cm
maximum camera roll	14°	retain initially
upper arm length	31 cm	retain
forearm length	29 cm	retain
there's an important limitation here. i ran the geometry with your current arm lengths, shoulder, wrist and hand orientation.

even with an optimally positioned elbow, the existing neutral setup has approximately 32° of minimum forearm-to-hand misalignment.

that means claude cannot reach a natural-looking wrist simply by changing the elbow direction. it needs to adjust the shoulder and hand pose together.
3. the lighting is your biggest graphical problem
compare 04 and 08.

04 is closer to real life in terms of light distribution. 08 is closer to the mood you want.

i'd combine the two.

i sampled the brightness of the upper sky across your screenshots, on a scale of 0–255.
screenshot	average sky brightness
01	119
04	176
05	126
06	131
08	120
14	121
21	122
24	172
there's definitely a substantial difference.

your own project notes also mention that higher graphics settings made the scene darker and hid the clouds during an earlier test.

that's the first thing i'd investigate. the screenshots appear to show different sky rendering and lighting conditions, although i can't establish the exact cause without inspecting the live Studio settings.
what's wrong with the current light
in 08–21 especially:
- the entire environment is covered in the same blue-gray color.
- the underside and upper surface of components aren't differentiated enough.
- the tank almost completely disappears.
- there's very little evidence of the sky reflecting across curved surfaces.
- the chrome has bright patches but lacks convincing environmental reflections.
- the gloves and sleeves frequently merge into black masses.
- the sky looks like a solid-color background.
real overcast weather still produces an enormous amount of light from above. the sky is basically a giant softbox.

your motorcycle should be dark because of its materials, shape and occlusion. currently, much of the entire image is simply dark.
lighting settings i'd test
these are starting values for an A/B test. they aren't guaranteed photorealistic settings.
setting	initial test
LightingStyle	Realistic
GlobalShadows	true
ShadowSoftness	0.85
EnvironmentDiffuseScale	0.8
EnvironmentSpecularScale	1
Brightness	1.5–2
ExposureCompensation	0 to +0.25
Ambient	RGB 25, 27, 31
OutdoorAmbient	RGB 65, 69, 76
ColorCorrection saturation	-0.08
ColorCorrection contrast	+0.04
Bloom	disabled initially
Depth of field	disabled
Sun rays	disabled
Roblox supports environment-derived diffuse and specular lighting, with higher specular values helping smooth materials reflect their surroundings. The ambient settings interact with that environmental contribution, so tune them together. Documentation - Roblox Creator Hub

i'd also replace the current sky with a photographic overcast skybox from a properly licensed HDRI source, converted into an engine-compatible skybox.

look for:
- large, irregular cloud formations.
- a brighter horizon.
- subtle differences between cloud layers.
- a small amount of directional light.
- neutral daylight with a slightly cool atmosphere.
the clouds in 24 look like someone stretched a gray noise texture across the entire sky. they're too uniformly distributed.
4. materials and the motorcycle itself
this is where i think you could get a ridiculous improvement without remodeling the bike.

i read the project notes. the motorcycle already has approximately 195,000 triangles across 57 pieces.

you have enough geometry to start with.

the bigger problem is that many components are primarily defined by their part color.
matte black doesn't mean no reflections
this might be the single most important material change.

real matte black paint still reflects the sky. it just distributes the reflection over a wider area.

look at the fuel tank in 01, 03, 06 and 21.

you should be able to understand its curvature even if the entire thing is black. in some of these pictures, it's almost a completely featureless shape.

use proper PBR materials with independent roughness, normal and metalness information. roblox supports these through SurfaceAppearance. Documentation - Roblox Creator Hub

i'd start with these normalized roughness targets for the texture maps:
material	roughness	metalness
matte black painted tank	0.55–0.7	0
textured plastic	0.65–0.85	0
rubber grips	0.75–0.9	0
black leather gloves	0.4–0.65	0
woven jacket	0.75–0.95	0
brushed aluminum	0.3–0.45	1
polished chrome	0.12–0.22	1
exposed steel screws	0.25–0.45	1
vary these across the surfaces. don't just give the whole component one identical roughness value.
the mechanical details
the most obviously cheap-looking components are the white and silver parts around the handlebars.

especially in the bright screenshots you attached directly.

they look like gray or white plastic because they're missing:
- small beveled edges.
- machining marks.
- different finishes between metals.
- shadows where components meet.
- small differences in roughness.
- convincing bolt recesses.
i'd bake subtle ambient occlusion into the cockpit's color textures, particularly around the screws, handlebar mounts, switches and dashboard housing.

keep this subtle. baked shadows shouldn't look like permanent dirt.

also, the two bright silver fork tubes visible in the turns look almost white. those need better metal shading.
5. the windscreen looks like a transparent UI shape
this is especially obvious in the third and fourth screenshots attached to your message.

i agree with keeping the tall tinted windscreen and no line across the top.

the problem is how uniformly transparent it is.

real motorcycle windscreens have:
- curved reflections.
- changing visibility depending on viewing angle.
- slightly different apparent thickness around the sides.
- subtle optical distortion.
- tiny imperfections.
- darker areas near their mounts.
yours looks like a dark oval placed in front of the camera.
what i'd change
- preserve the silhouette.
- add a subtle reflection of the sky that changes with the viewing angle.
- make the sides slightly denser than the center.
- improve the lower mounting details.
- introduce extremely subtle cleaning marks and microscopic scratches.
- add perhaps two or three nearly invisible dust marks.
- keep the forward view clean.
don't add a thick black outline, excessive dirt or a bunch of dead bugs.

accurate custom refraction and physically correct lens distortion are limited in standard roblox rendering. test supported transparent materials and subtle textured geometry before attempting anything expensive.
6. camera and GoPro realism
right now i'd describe it as a game camera positioned approximately where a helmet camera would be.

the composition is decent. the optics are what's missing.

there's also a significant difference between your aspect ratios.

the straight-on bright screenshot attached to your message is approximately 4:3. the other wide screenshot is about 2.37:1. the numbered review screenshots are mostly 16:9.

those differences alone make the cockpit appear dramatically different.

standardize the review screenshots at 1920 × 1080 before making major camera decisions.
camera numbers i'd test
parameter	current	proposed
height	1.27 m	retain initially
downward pitch	19°	14–17°
vertical FOV	72°	74–78°
additional speed FOV	15°	3–6°
maximum camera roll	14°	10–14°
head lag	22 cm	10–14 cm
tuck forward movement	unknown	8–14 cm
tuck downward movement	unknown	6–10 cm
roblox measures its ordinary camera field of view vertically. 72° vertical already corresponds to approximately 104.5° horizontally at 16:9. Documentation - Roblox Creator Hub

the biggest change i'd make is reducing the speed FOV effect.

a real action camera doesn't dynamically zoom out because the rider is accelerating.

compare 03 and 21. at 315 mph, the motorcycle actually looks farther away. i'd expect the rider to be much more tucked over the tank.

use physical head movement for that effect.
what about fisheye?
a little would help if available, but don't obsess over it.

GoPro cameras also have Linear lens modes that remove fisheye distortion. that's a perfectly valid reference style for roblox. static.gopro.com

i would target stabilized, wide-angle GoPro footage with relatively straight lines.
camera imperfections
effect	recommendation
film grain	extremely subtle, low priority
compression artifacts	don't deliberately add them
sharpening	avoid artificial oversharpening
chromatic aberration	skip
vignette	barely perceptible
rolling shutter	skip for now
exposure response	subtle, gradual changes when justified
camera shake	preserve existing system until video review
depth of field	off during normal riding
a lot of people trying to make roblox photorealistic throw every possible cinematic effect onto the camera. it usually makes the game look worse.
7. speed and motion blur
i'm gonna be blunt.

315 mph doesn't look remotely like 315 mph in screenshot 21.

if you covered the speedometer, i'd have very little reason to distinguish it from screenshot 03.

and i'm aware that 315 mph is deliberately exaggerated for your game. keep it if that's what you want. just understand that it's already beyond the performance of an ordinary production street superbike.
i found a problem in your current blur implementation
your project notes say the dashed lines become one continuous white line around 130 mph.

that's far too early for a realistic camera exposure.

here's the distance traveled during an example camera exposure of 1/120 second.
speed	distance traveled during exposure
21 mph	7.8 cm
114 mph	42.5 cm
130 mph	48.4 cm
185 mph	68.9 cm
257 mph	95.7 cm
315 mph	117.3 cm
a camera can capture substantial apparent streaking close to the rider, especially near the edges of the image, while distant markings remain distinguishable.

your existing effect is making the road markings look like permanently solid lines.

also look at the roadside posts in 03 and 06. they have strange horizontal streaks that resemble little crosses.
how i'd fix it
keep the existing SpeedBlur architecture initially.

change it so that:
- the movement of each marking is based on its projected movement across the camera image.
- nearby objects receive stronger visible streaking.
- distant objects remain relatively sharp.
- the blur follows the actual direction of movement.
- streaks fade progressively at their ends.
- the original object loses brightness as its movement spreads across the exposure.
- dashed lines remain distinguishable farther ahead.
- the bike and dashboard remain comparatively sharp.
test simulated exposure lengths of 1/240, 1/120 and 1/60 second.

roblox's documented BlurEffect applies Gaussian blur to the rendered world. it cannot reproduce this directional camera effect by itself. Documentation - Roblox Creator Hub
8. everything else, ranked
what's wrong	photos	what real footage has	fix	difficulty	confidence
broken-looking wrist	05, 06, 09, 14–16, 24	continuous forearm-to-hand alignment	rebuild neutral pose and IK	hard	very high
flat lighting	01–03, 08–23	meaningful differences between upward and downward surfaces	rebuild environmental lighting	medium	very high
materials blend together	01, 03, 06, 21	distinct reflections and surface finishes	individual PBR maps	medium	very high
artificial sky	04–07, 24	irregular cloud formations and atmospheric depth	photographic skybox	easy	high
windscreen looks flat	01, 03, 20, 21	curved reflections and varying transmission	improve shading and geometry	medium	high
speed is visually unclear	03, 18, 21	perspective-dependent motion streaks	revise SpeedBlur	hard	high
excessive FOV change	03, 21	stable lens and physical rider movement	reduce FOV expansion	easy	high
forearm looks inflated	05, 14–16	tapered sleeve with natural compression	revise skin weights and cuff geometry	medium	high
gloves look stiff	04, 06, 24	changing finger tension and knuckle shapes	improve hand pose and articulation	hard	high
braking hand	17, 20	visible lever interaction where framing permits	articulate index and middle fingers	hard	medium
silver parts look plastic	04, 06, 24	distinct metallic environment reflections	correct metalness and bevels	medium	high
asphalt lacks convincing detail	01, 07, 12	aggregate, patches and surface variation	physically scaled PBR asphalt	medium	high
road markings are too perfect	01–06, 21	worn paint and slightly irregular edges	subtle paint texture and roughness	easy	high
dash looks digitally pasted on	04, 06, 20, 24	protective glass, some glare and limited contrast	improve bezel and display shading	medium	high
key strap appears rigid	04, 13–16, 20	bending and contact with nearby surfaces	refine existing strap bones	medium	medium
exposure inconsistency	04 vs 08	consistent illumination under the same conditions	isolate quality and lighting differences	medium	high
distant world disappears abruptly	01, 03, 21	atmospheric layers and distant silhouettes	refine haze and horizon	easy	high
a couple extra notes
the gloves: i actually like the leather texture in 24. the issue is that all four fingers look almost equally straight and parallel. real armored motorcycle gloves have more variation between the finger joints, knuckle reinforcement and palm tension. your existing Blender script poses the fingers individually before exporting, but the five-bone runtime rig doesn't give you individual finger animation.

the sleeves: the exposed triangular fold at the cuff in 06 looks like stretched mesh. your Blender script widens the sleeve near the wrist by up to 24% and slides it over the glove. revisit that after fixing the skeleton.

the dashboard: keep the size and design. reduce the perfect black background slightly, add a subtle reflection across the protective glass and make the tiny secondary text less visually prominent. no massive bloom.

the key strap: keep it red. the existing design is fine. it needs a more natural curve where it meets the tank. i can't judge the actual weight of its animation from these stills.

the world: eventually, the biggest additions will be guardrails, road seams, overhead structures, irregular lane markings, roadside elevation changes and distant silhouettes. nearby objects moving past the camera will dramatically increase the sensation of speed.
9. what already looks good
don't let claude rebuild everything.
- the overall motorcycle design.
- the matte black color choice.
- the small digital dashboard.
- the red and white controls.
- the windscreen silhouette.
- the black-on-black clothing.
- the red strap as a contrasting accent.
- the independent motorcycle and horizon rotation.
- the basic composition in 03.
- the aggressive composition in 07 and 19.
- the forward cockpit movement in 20.
19 is probably my favorite overall composition. it has a much stronger sense of the rider being physically connected to the motorcycle.
10. the order i'd fix everything
order	task	how you'll know it worked
1	arm anatomy	06, 14 and 16 look natural without hiding the wrists
2	lighting consistency	the same scene looks consistent between playtests
3	environmental lighting and sky	the tank has visible curvature and the sky has depth
4	PBR materials	you can distinguish rubber, metal, leather and paint without relying on color
5	camera framing	acceleration feels like moving your body rather than zooming out
6	asphalt and markings	the ground has believable scale when stopped
7	motion blur	114 and 315 mph look obviously different with the dash hidden
8	windscreen and dash	both feel integrated into the motorcycle
9	fingers, clothing and strap	close-up details respond naturally to riding
10	subtle camera imperfections	footage looks less digitally perfect without looking filtered
profile each pass against your existing 60 fps target.
11. paste this into claude code
i'd give it this first. don't let it start messing with lighting until the arm issue is solved.
# Motorcycle Prototype — Anatomical Arm Correction

Read 60 Games/Motorcycle Prototype/START HERE - Motorcycle Prototype.md first.

Then inspect the Astra Review folder, all 24 screenshots, and the existing motorcycle implementation.

This is the motorcycle project in Studio named jett, placeId 112201911174644. Verify the active Studio instance.

An external visual review has identified a fundamental problem with our arm positioning. Previous attempts improved mesh bending but did not resolve the underlying anatomical problem.

Your only task this session is to fix the rider's arms, wrists, elbows and shoulder positioning.

Do not change the motorcycle design, lighting, road, world, handling, speed, audio, dashboard, existing artistic direction or other unrelated systems.

Do not hide the problem by cropping the arms, moving the camera dramatically or reducing the motorcycle's available lean.

Do not upload replacement assets without my approval.

## 1. Inspect before editing

Read:

- Bike/pose_arms.py
- Bike/export_roblox.py
- Bike/exports/layout.json
- ReplicatedStorage.Moto.BikeModel
- ReplicatedStorage.Moto.BikeConfig
- ReplicatedStorage.Moto.RiderCamera
- Any directly relevant rider animation code.

Open the actual screenshots, particularly 01, 04, 05, 06, 08, 09, 11, 14, 15, 16, 18, 22, 23 and 24.

Inspect the live Studio pose. Determine whether it matches the exported Blender pose or is substantially changed by runtime animation.

Document the current arm transforms and explain exactly how the final pose is calculated.

## 2. Known evidence

The exported right arm has these positions in meters, using the coordinate convention in layout.json:

Shoulder: (0.1850, 1.0400, 0.0800)
Elbow: (0.4264, 0.8915, -0.0456)
Wrist: (0.2547, 0.9645, -0.2673)
Grip: (0.2804, 0.9512, -0.3621)

Upper arm length: 0.3100 m.
Forearm length: approximately 0.2898 m.

The elbow is approximately 24.1 cm farther outward than the shoulder.

The wrist is approximately 17.2 cm inward from the elbow.

The Blender generation script uses this elbow direction hint:

V((-1, .1, -.55))

This appears to create excessive outward elbow positioning and insufficient downward positioning.

An independent geometric analysis of the exported pose estimates approximately 56 degrees of disagreement between the elbow-to-wrist direction and wrist-to-knuckle direction.

With the current shoulder, wrist, hand orientation and limb lengths, the theoretical minimum disagreement may still be approximately 32 degrees even if the elbow is optimally positioned.

Reproduce and verify these calculations yourself. They describe the exported geometry, not verified live anatomical wrist angles.

If confirmed, recognize that simply changing the elbow direction or smoothing the mesh cannot fully correct the problem.

The shoulder, elbow, wrist and grip orientation must be solved together.

## 3. Desired rider behavior

Study real sport motorcycle riders from first-person and external views.

This is an aggressive street-riding posture with a heavy motorcycle, not an exaggerated racing hang-off pose.

In a left turn:

- The torso moves slightly left and downward.
- The head follows a natural path toward the inside of the turn.
- The right shoulder moves forward and inward as needed.
- The right arm becomes relatively extended over the outside of the tank.
- The left elbow bends and drops.
- Both forearms maintain a believable relationship with the hands.
- The hands remain securely wrapped around the grips.

Reverse the behavior for right turns.

During direction changes, the two arms must exchange roles gradually without flipping elbow direction or causing sudden wrist bends.

Slow tight turns must account for the actual steering angle.

The rider should look physically supported by their legs and torso. Arms should look relaxed enough to steer.

## 4. Initial tuning targets

These are experimental animation targets. Validate their compatibility with the existing geometry before applying them.

Preserve:

- Upper arm length: 31 cm.
- Forearm length: approximately 29 cm.
- Initial shoulder spacing: 37 cm.
- Existing grip locations.
- Existing motorcycle lean capability.
- Current steering and handling characteristics.

Test the following neutral pose:

- Shoulder height: 1.08–1.10 m.
- Shoulder rearward coordinate: 0.14–0.18 m in layout.json coordinates.
- Elbow lateral distance from center: approximately 0.25–0.30 m.
- Elbow approximately 0.10–0.16 m below the wrist.

These are soft targets. Do not force mutually incompatible joint positions.

For the wrist:

- Aim for approximately 10–15 degrees of visible forearm-to-hand disagreement in ordinary riding where possible.
- Aim to keep transient disagreement below approximately 25 degrees where mechanically feasible.
- Measure wrist flexion, sideways deviation and forearm twist separately.
- Account for the difference between the hand's actual anatomical axis and its mesh or attachment axes.

If the desired wrist alignment is impossible while retaining the grip contact, explain why and adjust the hand's grip orientation or shoulder position.

Do not stretch bones to satisfy these targets.

For turning, test:

- Outside shoulder moving forward 3–7 cm.
- Shoulder center moving toward the inside of the turn by 3–6 cm.
- Torso lowering approximately 3–7 cm at hard lean.
- Inside elbow dropping progressively.
- Outside elbow remaining closer to the tank and extending naturally.

These are starting values for visual evaluation. Scale them according to the actual pose, steering angle, lean and reach.

Initially leave the camera unchanged.

Only after fixing the physical arm pose, compare the existing 22 cm maximum lateral head lag against 10 cm and 14 cm alternatives.

Preserve the existing maximum camera roll initially.

## 5. Solve the arm properly

Use the actual wrist pivot as the two-bone IK endpoint. Establish its relationship to the grip attachment through the hand's orientation.

Do not assume that the center of the grip is the wrist joint.

Review the grip alignment created in pose_arms.py, including the hand tilt, palm orientation, wrist position and finger wrapping.

Investigate whether the current hand pose forces the wrist to bend unnaturally.

Build the elbow pole direction in a stable rider-relative coordinate system.

Bias the elbow down, with a modest outward component. Avoid a dominant horizontal outward bias.

Consider solving for the elbow position on its physically valid solution circle using penalties for:

- Excessive wrist bending.
- Excessive lateral elbow displacement.
- Elbow positions intersecting the tank.
- Unnatural shoulder reach.
- Abrupt elbow-plane changes.
- Discontinuity with the previous frame.

Choose an efficient solution suitable for 60 fps. An analytical solution or small bounded search is preferable to an expensive general-purpose numerical solver.

Keep the true upper-arm and forearm lengths fixed.

Handle singularities near maximum extension without sudden elbow flips.

Keep the shoulder positions connected through one coherent torso transform.

The shoulders should follow the simulated rider torso instead of independently inheriting arbitrary percentages of the final camera transform.

Separate:

- Torso lean.
- Shoulder translation.
- Head stabilization.
- Camera-only shake and optical effects.

Camera-only shake must never drive the arm bones.

## 6. Inspect the actual arm mesh

The existing runtime mesh uses five bones per arm:

Hand, Wrist, Fore, Elbow and Upper.

Inspect how these are weighted and transformed.

The Blender script widens the sleeve by up to 24 percent near the wrist and slides it approximately 3.4 cm toward the glove.

Investigate whether this contributes to the visible sleeve bulge and triangular folding in screenshots 06, 14 and 16.

Check for:

- Incorrect rest pose.
- Wrist deformation concentrated into too short a region.
- Excessive sleeve expansion.
- Inverted or overlapping geometry.
- Loss of volume during rotation.
- Twisting concentrated at the cuff.
- Incorrect bone pivot locations.
- Incorrect bone rest orientations.
- Double application of transforms.
- Incorrect world-to-local conversion.
- Incorrect handling of mirrored arms.

First attempt a runtime pose correction with the current uploaded meshes.

If the underlying exported rest pose or skin weights make a convincing result impossible, prepare an improved Blender version locally and explain why a replacement upload is necessary.

Do not upload it without approval.

Preserve the existing black glove and sleeve aesthetic.

## 7. Add temporary diagnostic tools

Create an optional developer-only visualization showing:

- Shoulder positions.
- Elbow positions.
- Wrist positions.
- Grip attachments.
- Forearm direction.
- Anatomical hand direction.
- Elbow pole direction.
- Upper-arm and forearm lengths.
- Wrist alignment angle.
- Arm extension percentage.
- Shoulder movement.
- Head lateral displacement.

Include a temporary simple torso or shoulder reference shape if useful for judging the external pose.

Do not develop a full rider body.

Use diagnostics to determine whether the visible failure comes from the skeleton, deformation, projection or a combination.

## 8. Required tests

Recreate the original scripted conditions as closely as possible.

Capture matching before-and-after screenshots at a consistent 16:9 aspect ratio, preferably 1920x1080.

Required comparisons:

01 — Stopped.
05 — Hard left, 0.3 seconds.
06 — Hard left, 0.6 seconds.
07 — Settled hard left.
09 — Hard right, 0.6 seconds.
11 — Slow tight left.
14 — Left-to-right transition.
16 — Right-to-left transition.
18 — High-speed transition.
19 — Tucked corner.
20 — Hard braking.

Also capture external views equivalent to 22 and 23.

Add closer external side and overhead views focused on the shoulder, elbow, wrist and grip.

Capture at least one short sequence of a complete steering reversal with intermediate frames.

Show the skeleton diagnostic overlay separately from the clean screenshots.

Compare measured wrist angles and elbow displacement before and after.

Run actual playtests, inspect console errors and verify that frame performance remains acceptable.

## 9. Acceptance criteria

I should see:

- A continuous natural silhouette from the upper arm through the forearm into the hand.
- No wrist folding at near-right angles.
- No outside forearm shooting horizontally from the cuff.
- No floating hands.
- No grip sliding.
- No artificial limb stretching.
- No sudden elbow flips.
- No obvious tank intersections.
- No sleeve collapsing into a triangular shape.
- A believable difference between the inside and outside arms.
- The same existing motorcycle handling and overall camera character.

If a requirement remains unmet, tell me exactly why.

Do not claim success merely because the code runs or because the wrist is outside the visible frame.

## 10. Stop after this

Once you have completed the anatomical correction and captured the required comparisons, STOP.

Show me the photos.

Report:

1. The actual root cause.
2. What you changed.
3. Measured before-and-after joint behavior.
4. Whether the current mesh is sufficient.
5. Remaining issues.
6. What I should evaluate while riding.

Do not proceed to lighting, materials, camera polish, motion blur, audio or additional features.

I will approve the arms first.

one last thing. for the next review, record a 25–30 second video at 1080p 60 fps, including a launch, an ordinary lane change, a hard left-right reversal, a tuck and hard braking. keep the original game audio.

that'll let me judge the things these screenshots can't establish, especially whether the rider feels like a human absorbing the motorcycle's movement or a camera following a mathematical spring.
