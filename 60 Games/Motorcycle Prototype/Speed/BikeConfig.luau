--!strict
-- ALL TUNING LIVES HERE. Change a number, press Play, ride.
-- Real units: meters, seconds, kilograms, degrees. 1 stud = 0.28 m.
-- [SPEC] = made-up bike facts. [FEEL] = safe to play with.

local Config = {}

Config.Logo = "rbxassetid://92242216973375" -- Full Velo, shows on the start screen. LoadingScreen has it too
Config.HintRides = 3 -- the "P to pause" reminder shows on this many first rides
Config.StudsPerMeter = 1 / 0.28
Config.Gravity = 9.81 -- m/s^2. Real gravity. Roblox's own gravity is not used by the bike.

-- [SPEC] The motorcycle
Config.Bike = {
	Mass = 285, -- kg, bike + rider. Higher = slower to speed up.
	Wheelbase = 1.43, -- m between the axles
	WheelRadius = 0.32, -- m
	CenterOfMassHeight = 0.62, -- m. Higher = more weight shift when braking.
	CenterOfMassToRear = 0.70, -- m
	RollingResistance = 0.015,
	DragUpright = 0.175, -- Higher = lower top speed when sitting up.
	DragTucked = 0.12, -- Same, while tucked.
	Grip = 1.25, -- Tire grip, shared by braking and cornering.
}

-- [SPEC] Engine and gearbox
Config.Engine = {
	IdleRpm = 1300,
	LaunchRpm = 6500, -- RPM the assisted clutch holds at full throttle from a stop
	Redline = 14000,
	TorqueCurve = { -- { rpm, Nm }. Raise a number for more punch at that RPM.
		{ 0, 60 }, { 2000, 92 }, { 4000, 116 }, { 6000, 136 }, { 8000, 156 },
		{ 10000, 174 }, { 11000, 182 }, { 12500, 184 }, { 13500, 182 }, { 14000, 174 }, { 14500, 0 },
	},
	EngineBrakeBase = 5, -- Nm of drag with the throttle shut
	EngineBrakePerRpm = 0.0021, -- Higher = stronger slowing when you let go of W
	DrivetrainEfficiency = 0.92,
	ThrottleCurve = 0.75, -- Lower = more punch from a small amount of throttle
	FreeRevRate = 9, -- How quickly RPM follows. Higher = snappier.
}
Config.Gearbox = {
	Ratios = { 3.40, 2.55, 2.00, 1.63, 1.37, 1.18 },
	Primary = 1.65,
	Final = 1.70, -- Higher = quicker, lower top speed
	UpshiftTime = 0.12, -- s of cut power. Higher = a more noticeable shift.
	DownshiftTime = 0.16,
	AutoByDefault = true,
	AutoUpRpm = { 7500, 13600 }, -- shift up at: { gentle throttle, full throttle }
	AutoDownRpm = { 3800, 8500 }, -- shift down at: { gentle, full }
	BrakeDownRpm = 9000, -- while braking, drop a gear below this. Higher = more engine braking noise.
	AutoMinGap = 0.4, -- s between automatic shifts. Higher = less hunting.
}

-- [FEEL] How keys and sticks turn into inputs. Rates are per second.
Config.Input = {
	ThrottleOn = 4.0, -- Higher = W hits harder
	ThrottleOff = 7.0,
	BrakeOn = 5.0, -- Higher = brakes bite sooner
	BrakeOff = 12.0,
	-- A quick tap only reaches a light lean. Holding the key builds up to a hard one.
	SteerLight = 0.4, -- how much steering a tap gives, 0 to 1
	SteerOn = 5.0, -- How fast you reach the light lean
	SteerBuild = 1.7, -- How fast it builds from light to full while you hold
	SteerOff = 5.0, -- How fast steering lets go
	SteerReverse = 8.0, -- Going straight from A to D
	SteerOnFastScale = 0.65, -- SteerOn is multiplied by this at 150+ mph
	StickDeadzone = 0.12,
	StickCurve = 1.5, -- Higher = finer control near the middle of the stick
}

-- [FEEL] Leaning and turning
Config.Handling = {
	MaxLean = { -- { mph, degrees } at full steering
		{ 0, 8 }, { 10, 31 }, { 25, 46 }, { 50, 46 }, { 100, 45 }, { 150, 38 }, { 190, 32 }, { 300, 25 },
	},
	RollSpeed = { -- { mph, stiffness }. Higher = lighter, quicker to tip in.
		{ 0, 6.0 }, { 40, 6.5 }, { 100, 6.0 }, { 190, 4.6 }, { 300, 4.0 },
	},
	RollDamping = 0.95, -- Below 0.8 it wobbles past the target. Above 1.2 feels heavy.
	MaxRollRate = 130, -- degrees per second
	MaxRollAccel = 750, -- degrees per second^2. Lower = heavier to start leaning.
	TurnHelp = 1.2, -- How much grip a lean uses up. 1 = real physics with a still rider.
	-- How the bike moves across the road. None of these change how it leans.
	MoveHelp = { -- { mph, how hard it moves sideways for the same lean }
		{ 0, 1.2 }, { 60, 1.3 }, { 180, 1.7 }, { 300, 2.0 },
	},
	MoveLead = 0.7, -- 0 = waits for the lean, 1 = follows your keys
	MoveSpeed = 9, -- how fast it follows your keys, per second
	MaxBarAngle = 36, -- degrees, at walking pace
	BarSpeed = 10, -- How fast the bars turn at low speed
	LowSpeedEnd = 7, -- mph. Below this it steers with the bars.
	LeanSpeedStart = 20, -- mph. Above this only lean turns the bike.
	Straighten = 2.2, -- How hard it lines back up with the road when you let go. 0 = off.
	StraightenWithin = 28, -- degrees. Pointing further away than this, it leaves you alone.
	CountersteerShow = 3.0, -- degrees the bars visibly push the other way at tip-in
}

-- [FEEL] Suspension. Travel is in meters.
Config.Suspension = {
	FrontStiffness = 13, -- Higher = firmer
	RearStiffness = 14,
	Damping = 0.55, -- Lower = bouncier
	FrontDive = 0.055, -- m of dive per 1 g of braking
	RearSquat = 0.030, -- m of squat per 1 g of acceleration
	MaxTravel = 0.10,
}

-- [FEEL] The rider's head and the camera
Config.Rider = {
	ShoulderHeight = 1.10, -- m above the road, bike upright
	ShoulderBack = 0.27, -- m behind the middle of the bike
	ShoulderOut = 0.20, -- m from the middle of the chest to each shoulder
	HandTurn = 12, -- degrees the hands turn in on the grips, to line up with the forearms
	ElbowOut = 0.7, -- How far the elbows point out. 0 = straight down, 1 = 45 degrees out.
	TorsoSpeed = 9, -- Lower = the body follows the lean later
	TorsoInside = 0.045, -- m the chest moves into a full lean
	TorsoDrop = 0.04, -- m the chest drops in a full lean
	TorsoTurn = 13, -- degrees the chest turns into a full lean. Brings the outside shoulder forward.
	TorsoTilt = 6, -- degrees the inside shoulder drops in a full lean
}

Config.Camera = {
	Fov = 96, -- Up-down field of view, degrees. Higher = wider, feels faster.
	WideForward = 0.0032, -- m your eyes move forward per degree you add on the settings page, so you don't see more of the arms
	FovAtTopSpeed = 18, -- extra degrees at 300 mph. Higher = the edges of the view stretch more.
	Eye = Vector3.new(0, 1.22, -0.186), -- m: right, up from road, back from middle of bike. Lower last number = closer to the windshield.
	TuckEye = Vector3.new(0, 1.14, -0.231),
	AutoTuck = 0.45, -- How low the rider gets on their own at speed. 0 = never, 1 = full tuck.
	AutoTuckFrom = 70, -- mph where they start getting low
	AutoTuckFull = 150, -- mph where they are fully down
	TurnDuckDown = 0.08, -- m the head drops in a full lean
	TurnDuckForward = 0, -- m the head moves forward in a full lean
	PitchDown = 19, -- degrees looking down. Higher = more bike, less road.
	TuckPitchDown = 6,
	TuckSpeed = 4, -- Higher = quicker tuck
	LeanFollow = 0.28, -- 0 = horizon locked level, 1 = camera glued to the bike
	MaxRoll = 14, -- degrees the view may tilt
	LateralFollow = 1.0, -- How far the head moves sideways with the bike
	HangInside = -0.05, -- m the head moves further into a full lean. Below 0 = stays more over the bike
	MaxLag = 0.24, -- m the bike can swing out from under the head in a hard flick
	LowestHead = 1.10, -- m above the road, bike upright. Lower and the tank blocks the view.
	LeanHeadRoom = 0.09, -- m, that limit goes up this much when leaned far over
	LookIntoTurn = 3, -- degrees the head turns into a full lean
	HeadSpeed = 9, -- Lower = head lags behind the bike more
	HeadDamping = 1.0,
	AccelPush = 0.040, -- m the head goes back per 1 g of acceleration
	BrakePush = 0.025, -- m the head goes forward per 1 g of braking
	BrakeNod = 1.8, -- degrees of nod per 1 g
	BumpFollow = 0.25, -- How much of the bike's bounce reaches the head
	BumpNod = 1.0, -- degrees the view nods per 0.1 m/s of head bounce
}

-- [FEEL] Shake. F4 switches between full, low and off (motion sickness setting).
-- There is no single shake. Each cause below comes and goes on its own.
Config.Effects = {
	Levels = { 1, 0.35, 0 }, -- full, low, off
	Quickness = 1, -- How fast all the shaking moves. Higher = faster, tighter shake.
	StraightShake = 0.6, -- Share of the shake left when riding straight. 1 = same as in a turn.
	-- Road: real height changes under the wheels, so the bike moves first and your head follows.
	RoadWaves = 0.022, -- m, long rolling waves in the road
	RoadGrain = 0.008, -- m, rough surface
	RoadHits = 0.08, -- m, biggest random patch or crack
	RoadHitEvery = 26, -- m between chances of a hit
	-- Wind: gusts shove your head sideways, then let go.
	WindShove = 0.165, -- m at 190 mph in a strong gust
	WindTilt = 1.25, -- degrees
	WindTuckScale = 0.5, -- how much wind is left when ducked behind the screen
	-- Helmet flutter: short bursts of fast shaking inside gusts.
	Flutter = 0.016, -- m
	EngineShake = 0.0011, -- m of bike vibration
	EngineShakeToHead = 0.2, -- share that reaches the head
	ShakeTurn = 0.3, -- How much bumps and wind also turn your view. That is what makes the sky shake. 1 = as it was, 0 = never
}

-- [FEEL] Motion blur. Lane dashes and posts smear along the road. B turns it off to compare.
Config.Blur = {
	From = 30, -- mph where it starts
	LinesMerge = 130, -- mph where the dashes have become one blurred line
	LineOpacity = 0.55, -- How solid the blurred line is. 1 = pure white paint.
	PostSmear = 0.05, -- s. Higher = longer streaks on the posts.
}

-- [FEEL] The new motion blur, used on the highway test. Config.Blur above is the old one.
-- time = how long the pretend camera shutter stays open, in seconds. Longer = longer streaks.
Config.MotionBlur = {
	Shutters = { -- N switches between these
		{ name = "subtle", time = 1 / 240 },
		{ name = "natural", time = 1 / 120 },
		{ name = "cinematic", time = 1 / 80 },
		{ name = "aggressive", time = 1 / 60 },
	},
	Start = 4, -- which one you start with
	Bike = 4, -- How long the bike and hands streak when your head shakes. 1 = like a real camera, 0 = off.
	BikeMost = 0.018, -- m. The longest that streak can get.
	DashMost = 0.0035, -- m. Same for the numbers on the speedometer. Higher = harder to read.
	PlantTint = Color3.fromRGB(255, 255, 255), -- darker = darker trees and bushes
	TuftTint = Color3.fromRGB(190, 165, 120), -- same for the brown weeds and the grass by the signs, or they look frozen
	SmearTint = Color3.fromRGB(235, 240, 255), -- the smeared ones, so they match the real ones
	Dirt = Color3.fromRGB(80, 73, 62), -- thin dirt washed onto the asphalt
	TurfTints = { -- the dead grass clumps, from faded straw to dark
		Color3.fromRGB(235, 226, 196),
		Color3.fromRGB(208, 203, 176),
		Color3.fromRGB(186, 188, 150),
		Color3.fromRGB(164, 154, 128),
	},
	TurfSmear = Color3.new(1, 1.06, 1.27), -- the smeared clumps next to the real ones, so they match. Lower = darker
	PatchTint = Color3.new(1, 1, 1), -- straw, olive and dirt patches on the ground. Lower = darker
	GroundNear = 28, -- m. The ground behind the rail blurs fully up to here, then less and less. Higher = blurry further away
	EdgeTint = Color3.new(0.9, 0.9, 0.87), -- dirt and gravel along the asphalt. Lower = darker
}

-- [LOOK] The Sunset Wheat Hills map. The light itself is LightLooks.Wheat.
Config.Wheat = {
	Slow = { 50, 57 }, -- mph, how fast the cars in the right lane drive
	Quick = { 62, 72 }, -- mph, the left lane
	Cars = 13, -- in both lanes together, all going your way. Higher = busier
	Oncoming = 0, -- nobody comes at you (Cade)
	Lean = 0.05, -- how far the grass always leans, radians
	Gust = 0.3, -- how much further the wind pushes it. Higher = stormier
	Glare = 1, -- lens glare around the sun. 0 = none
	ShadowDark = 0.45, -- the shadow of the plants on the left shoulder. 0 = none
	CarShadow = 0.4, -- the long shadow behind every car
	Sheen = Color3.fromRGB(255, 176, 96), -- the sun on the asphalt
	SheenOn = 0.2, -- how strong. 0 = none
	Road = Color3.fromRGB(102, 101, 104),
	White = Color3.fromRGB(205, 200, 190),
	Yellow = Color3.fromRGB(214, 150, 34),
	Wood = Color3.fromRGB(74, 56, 42),
	Wire = Color3.fromRGB(84, 72, 62),
	GrassTint = Color3.new(1, 1, 1), -- above 1 = brighter than its picture
	StreakTint = Color3.new(0.95, 0.88, 0.8), -- the smeared grass at speed
	StreakLight = 1,
	LandTint = Color3.new(1, 1, 1),
	TreeTint = Color3.new(1, 1, 1),
}

-- What the land is covered with. variant = a picture in MaterialService, color = tint (lower = darker).
Config.Ground = {
	[Enum.Material.Grass] = { variant = "MotoGreen", color = Color3.fromRGB(222, 205, 168) }, -- past the mowed strip
	[Enum.Material.Ground] = { variant = "MotoDry", color = Color3.fromRGB(198, 203, 164) }, -- dry patches
	[Enum.Material.LeafyGrass] = { variant = "MotoField", color = Color3.fromRGB(190, 195, 175) }, -- farm fields
	[Enum.Material.Mud] = { variant = "MotoForest", color = Color3.fromRGB(255, 250, 220) }, -- under the woods
}

-- Overpasses and signs. Counted in repeats of the road, 540 m each (about 8 s at 150 mph).
-- first = where the first one of a ride comes, every = how far to the next. { closest, furthest }
Config.Roadside = {
	Bridge = { first = { 2, 3 }, every = { 8, 12 } },
	Gantry = { first = { 5, 7 }, every = { 8, 12 } }, -- the big sign over the lanes
	Sign = { first = { 1, 2 }, every = { 4, 5 } },
}

-- [FEEL] Crashes. Softer than these numbers = you bounce off. Harder = the ride is over.
Config.Shop = {
	Og = 2132318045, -- game pass id of the OG tag. 0 = not made yet, the shop says "Soon"
}

Config.Crash = {
	ClipMph = 180, -- Touching the side of a car faster than this ends it. Higher = more forgiving.
	SquareMph = 45, -- Same for hitting the back of one, counted as how much faster than the car you are
	WallMph = 35, -- Same for the wall and the rail, counted as how fast you go sideways into them
	WallMphFast = 7, -- That limit when you ride faster than ClipMph
	SoftSlow = 0.3, -- The wheat and its fence never end the ride, a hard hit costs this share of your speed instead
	SoftDrag = 0.6, -- How much scraping along it slows you down. 0 = not at all
	Clip = 0.35, -- m. Overlapping less than this with a car's corner is a clip, not a straight hit.
	HalfWide = 0.3, -- m, the bike from the middle to the side. Lower = squeeze through smaller gaps.
	HalfLong = 1.0, -- m, from the middle to the front
	Forgive = 0.1, -- m. Only against cars: the bike counts as this much slimmer on each side. Higher = more forgiving.
	ForgiveLong = 0.3, -- m. Same for the front and the back
	LeanReach = 0.35, -- m. Only against cars: how far leaning makes you stick out. The real bars are 0.95.
	Black = 1, -- s of black and silence before the respawn button
	FadeIn = 0.7, -- s the button takes to fade in
	RollMph = 80, -- How fast you already go after a respawn
	StartX = 8.9, -- m from the middle. Where you start: the right shoulder.
}

-- [FEEL] The other cars.
Config.Traffic = {
	Cars = 20, -- going your way. Higher = busier. 0 = none
	Oncoming = 14, -- on the other side of the wall
	Ahead = 950, -- m. New cars come out of the fog this far away.
	Behind = 180, -- m. Cars further behind you than this get used again up ahead.
	Row = 30, -- m. Never cars in 3 lanes within this distance of each other, so there is always a way through
	LaneChanges = false, -- off: cars hold their lane while you swerve (Cade). true = they blink first, then move over
	Blink = 1.5, -- s of blinking before they move over
	ChangeTime = { 3.4, 4.5 }, -- s it takes. Trucks take 1.5 times as long
	Restless = { 4, 20 }, -- s between lane changes of one car. Lower = busier
	Drivers = { -- how many seconds they stay behind the car in front. share = how many out of 100
		{ share = 25, time = { 2, 2.8 } }, -- relaxed
		{ share = 55, time = { 1.4, 2 } }, -- normal
		{ share = 20, time = { 1, 1.4 } }, -- impatient
	},
	Smear = 0.7, -- how long they streak when they rush past. 1 = like a real camera, 0 = off
}

-- [FEEL] The streaks on the other cars, made of see-through copies. Config.Traffic.Smear above is how long they are.
Config.TrafficBlur = {
	Copies = 6, -- More = smoother, fewer = you start to see double edges. More is also heavier to draw.
	Parts = { "Body", "Paint", "Box", "Trailer", "Cab", "Glass" }, -- What gets copied: only the big smooth shapes. Wheels, lamps and hinges turn into rings and rows of dots.
	Skip = {}, -- Meshes to leave out by name, like "Van_Glass"
	Near = 45, -- m. Only cars closer than this streak
	Fade = 10, -- m. It fades in over this distance
}

-- [LOOK] Paint and lamps of the other cars. Only how they look, not how they drive.
Config.TrafficLook = {
	Paints = { -- share = how many cars out of 100 get this color. The shares can be anything, they don't have to add up to 100.
		{ share = 20, paint = Color3.fromRGB(60, 63, 69) }, -- black
		{ share = 14, paint = Color3.fromRGB(76, 80, 86) }, -- charcoal
		{ share = 14, paint = Color3.fromRGB(103, 108, 115) }, -- gray
		{ share = 15, paint = Color3.fromRGB(172, 178, 185) }, -- silver
		{ share = 20, paint = Color3.fromRGB(218, 219, 217) }, -- white
		{ share = 9, paint = Color3.fromRGB(48, 65, 91) }, -- dark blue
		{ share = 4, paint = Color3.fromRGB(119, 38, 38) }, -- dark red
		{ share = 4, paint = Color3.fromRGB(144, 135, 119) }, -- beige
	},
	TailGlow = 3, -- How bright the lit strip in the tail lights is. 0 = lamps off
	BrakeGlow = 9, -- Same while they brake
	BlinkColor = Color3.fromRGB(255, 148, 30),
	TailColor = Color3.fromRGB(255, 255, 255), -- White = the red of the picture itself
	HeadGlow = 3, -- How bright the lit spot in the headlights is. 0 = lamps off
	HeadNew = Color3.fromRGB(241, 242, 235), -- white, newer cars
	Glare = 0.42, -- Glow around oncoming headlights. 0 = none, 1 = blinding
	GlareSize = 0.85, -- m
	Glass = Color3.fromRGB(34, 39, 47), -- car windows
	GlassShine = 0.12, -- How much sky shows in them
	HeadOld = Color3.fromRGB(225, 208, 174), -- warm white, older cars
	OldHeadlights = { Sedan = true, Wagon = true, Coupe = true, Minivan = true, Semi = true }, -- which cars are the older ones
}

-- [FEEL] The speedometer screen
Config.Dash = {
	Light = 0.65, -- How much the light around it changes the screen. 0 = glows the same everywhere, 1 = like paper.
	Glow = 1.6, -- Its own light
	Glass = 0.3, -- How strong the sky shows on the glass
}

-- [FEEL] The camera lens
Config.Lens = {
	Picture = "rbxassetid://105721581776055", -- soft light spots, dust and dark corners
	Strength = 0.14, -- 0 = clean lens, 1 = very dirty
	Wobble = 0.03, -- s. How long the camera takes to scan one picture. Shakes bend it a little, like a real action cam. 0 = off.
	WobbleMost = 0.035, -- the most it may bend
}

-- Cade's own sounds for the menus, and the bump from Pro Sound Effects
Config.Sounds = {
	Hover = { id = "rbxassetid://110237901806270", volume = 0.35 },
	Press = { id = "rbxassetid://117503277225841", volume = 0.6 },
	Open = { id = "rbxassetid://75715242044218", volume = 0.6 },
	Close = { id = "rbxassetid://108727198804789", volume = 0.6 },
	Bump = { id = "rbxassetid://9120387358", volume = 1.2, long = 0.35 }, -- long = s, only the first kick of the recording
}

-- PLACEHOLDER SOUND for Phase 1. One car loop stretched over all RPM. Replaced in Phase 4.
Config.Audio = {
	EngineAsset = "rbxassetid://6667206753", -- "Engine Sound Loop 2", Czlopek / Kristian Grundstrom
	EngineSampleRpm = 6200, -- Higher = deeper engine everywhere.
	EnginePitchRange = 0.9, -- Lower = pitch climbs less with RPM
	EngineVolume = 0.5, -- the deep part
	EngineScream = 0.7, -- the smooth high part on top
	WindAsset = "rbxassetid://9120610020", -- airy rush, Pro Sound Effects
	WindVolume = 1.1,
	RumbleAsset = "rbxassetid://9118747824", -- low roar, Pro Sound Effects
	RumbleVolume = 1.6,
	EngineUnderWind = 0.5, -- share of the engine you still hear at top speed
}

Config.World = {
	HighwayTest = true, -- true = new highway stretch with the new blur. false = old test ground and old blur.
	RoadHeading = 0, -- degrees. The way the lanes run.
	LoopMeters = 560, -- the ground repeats every this many meters
	TestBump = true, -- yellow bump strip right of the lanes
	BumpHeight = 0.035, -- m
	BumpLength = 0.5, -- m
}

return Config
