-- A small stretch of the new highway for testing motion blur. Same job as TestGround:
-- it repeats every LOOP meters and the bike is quietly moved back by one repeat.
-- MotionBlur draws the lane dashes, posts, plants and standing grass, so they can smear.
local Config = require(script.Parent.BikeConfig)
local Land = require(script.Parent.Land)
local Meshes = script.Parent.HighwayMeshes
local Landmarks = require(script.Parent.Landmarks)
local Roadside = require(script.Parent.Roadside)

local HighwayTest = {}

local S = Config.StudsPerMeter
local LOOP = 540 -- m. Dashes (18), rails (20) and asphalt (2) all fit in it evenly.
local PIECE = 20
local V = Vector3.new
local GRASS = Config.Ground[Enum.Material.Ground].color
local PAINT = Color3.fromRGB(196, 198, 200) -- all white. Cade tried yellow by the wall and worn paint, and liked this better
local PANELS = { 1, 0.96, 1.03, 0.98, 1.02, 0.95, 1.01, 0.99, 1 } -- brightness of each 20 m of wall. 27 pieces per LOOP, so 9 fits
local ROAD = Color3.fromRGB(142, 136, 128) -- darkens the asphalt photo. Dry was 156, 149, 139
local DIRT = Config.MotionBlur.Dirt

-- What you can ride into. x = its face, away = which way it pushes you, tall = m
HighwayTest.walls = {
	{ x = -9.45, away = 1, tall = 1.15 },
	{ x = 10.88, away = -1, tall = 0.75 },
}

function HighwayTest.wrap(s)
	local jumps = math.floor((s.z + LOOP / 2) / LOOP)
	s.z -= jumps * LOOP
	s.lap = (s.lap or 0) - jumps -- how many repeats you have ridden. Up = forward
end

function HighwayTest.height()
	return 0
end

-- The strip of grass right beside the asphalt, from corner to corner { x, y }. Its far end dives
-- under the terrain that Land makes.
local RIGHT = { { 10.5, 0 }, { 25, -0.5 } }
local VERGE = 18 -- m, each piece of it. Half a picture of the patches on it, and 30 fit in LOOP
function HighwayTest.verge(x) -- height of the right strip
	return RIGHT[2][2] * (x - RIGHT[1][1]) / (RIGHT[2][1] - RIGHT[1][1])
end
local LEFT = { { -30, 0 }, { -35, -0.5 } }

local PLANTS = { -- how many per LOOP, where (x), size, how far a group spreads (m). under = mostly at the feet of the trees listed above it
	{ kind = "fir", count = 50, from = 28, to = 95, size = { 0.6, 1.25 }, spread = 13 },
	{ kind = "bare", count = 34, from = 20, to = 70, size = { 0.5, 1.05 }, spread = 11 },
	{ kind = "young", count = 22, from = 18, to = 60, size = { 0.5, 1.1 }, spread = 10 },
	{ kind = "shrub", count = 40, from = 15.5, to = 40, size = { 0.4, 1.3 }, spread = 5, under = true },
	{ kind = "bramble", count = 34, from = 14.5, to = 32, size = { 0.5, 1.2 }, spread = 5, under = true },
	{ kind = "fir", count = 70, from = -45, to = -115, size = { 0.6, 1.3 }, spread = 16 },
	{ kind = "bare", count = 38, from = -40, to = -85, size = { 0.5, 1.1 }, spread = 13 },
	{ kind = "shrub", count = 26, from = -37, to = -60, size = { 0.6, 1.4 }, spread = 6, under = true },
	{ kind = "turf", count = 280, from = 20, to = 44, size = { 0.7, 1.5 }, spread = 7 },
	{ kind = "turf", count = 60, from = -35, to = -52, size = { 0.8, 1.5 }, spread = 10 },
}
-- Dead grass. Many random clumps, thick in some spots and thin in others, never in rows.
-- count = per LOOP, x from and to, size, how even (1 = everywhere, 0 = only in the thick spots), which clumps
local TURF = {
	{ 820, 11, 12.2, 0.35, 0.75, 0.5, { "turf_tall", "turf_mid", "turf_tall" } }, -- under the rail, where no mower gets
	{ 260, 10.6, 11.2, 0.18, 0.38, 0.2, { "turf_mid", "turf_tall" } }, -- a few small ones up to the asphalt
	{ 560, 12, 17, 0.55, 1, 0.25, { "turf_low", "turf_mid", "turf_low", "turf_mid", "turf_tall" } },
	{ 470, 16, 25, 0.7, 1.25, 0.15, { "turf_mid", "turf_tall", "turf_low" } },
	{ 420, 22.5, 32, 0.7, 1.4, 0.1, { "turf_tall", "turf_mid", "turf_mid", "turf_low" } }, -- over the line where the strip meets the field
	{ 170, -8.75, -9.3, 0.22, 0.42, 0.6, { "turf_low", "turf_mid" } }, -- along the concrete wall

}
-- Groups of 5 trees that make the deep woods: how many per LOOP, where (x)
local WOODS = { { 210, 45, 290 }, { 210, -64, -295 } }
local WOODS_GAP = 8 -- m between groups

-- Damp road, no water: Cade didn't like the puddles. One picture per side of the highway, dark and smooth
-- where it's damp, see-through where it's dry. Made by Road/build_wet.py. It's a ready-made Texture because
-- a running game may not set RoughnessMapContent, only copy it.
local DAMP = script.Parent.DampRoad

function HighwayTest.build()
	local folder = Instance.new("Folder")
	folder.Name = "HighwayTest"
	local stage = { folder = folder, asphalt = {}, grass = {}, verge = {}, barriers = {}, posts = {}, plants = {}, ends = {} }

	local function add(size, cframe, color, material)
		local p = Instance.new("Part")
		p.Anchored = true
		p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = false, false, false, false
		p.Size = size * S
		p.CFrame = CFrame.new(cframe.Position * S) * cframe.Rotation
		p.Color, p.Material = color, material
		p.Parent = folder
		return p
	end
	local function road(x0, x1, z)
		local p = add(V(x1 - x0, 1, LOOP), CFrame.new((x0 + x1) / 2, -0.5, z), ROAD, Enum.Material.Asphalt)
		p.MaterialVariant = "MotoAsphalt"
		local streaks = Instance.new("Texture") -- faint tire wear
		streaks.Face = Enum.NormalId.Top
		streaks.Texture = "rbxassetid://130969521327811"
		streaks.StudsPerTileU, streaks.StudsPerTileV = 108 * S, 108 * S
		streaks.Parent = p
		local wet = DAMP:Clone()
		wet.Rotation = if x0 < -10 then 180 else 0 -- the far side drives the other way
		wet.Parent = p
		table.insert(stage.asphalt, p)
	end
	-- A strip of grass between two corners.
	local function slope(a, b, z, long)
		local from, to = V(a[1], a[2], z), V(b[1], b[2], z)
		local along = (to - from).Unit * math.sign(b[1] - a[1])
		local turn = CFrame.fromMatrix((from + to) / 2, along, Vector3.zAxis:Cross(along), Vector3.zAxis)
		local p = add(V((to - from).Magnitude, 0.4, long or LOOP), turn * CFrame.new(0, -0.2, 0), GRASS, Enum.Material.Ground)
		p.MaterialVariant = "MotoDry"
		return p
	end
	-- Thin dirt washed onto the asphalt, gone a little way in. The ragged edge itself is in MotionBlur. One wide Beam per side.
	local dirt = add(V(0.1, 0.1, 0.1), CFrame.identity, GRASS, Enum.Material.SmoothPlastic)
	dirt.Transparency = 1
	local function wash(from, to, z)
		local beam, a, b = Instance.new("Beam"), Instance.new("Attachment"), Instance.new("Attachment")
		local along = V(math.sign(to - from), 0, 0)
		local flat = CFrame.fromMatrix(Vector3.zero, along, Vector3.zAxis)
		a.CFrame, b.CFrame = flat + V(from, 0.006, z) * S, flat + V(to, 0.006, z) * S
		a.Parent, b.Parent = dirt, dirt
		beam.Attachment0, beam.Attachment1 = a, b
		beam.Width0, beam.Width1 = LOOP * S, LOOP * S
		beam.FaceCamera, beam.LightInfluence, beam.Segments = false, 1, 10
		beam.CurveSize0, beam.CurveSize1 = 0, 0
		beam.Color = ColorSequence.new(DIRT)
		beam.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.5),
			NumberSequenceKeypoint.new(0.4, 0.8),
			NumberSequenceKeypoint.new(1, 1),
		})
		beam.Parent = dirt
	end
	local function mesh(name, x, y, z, turn)
		local m = Meshes[name]:Clone()
		m.Size *= S -- the file is in meters
		m.CFrame = CFrame.new(V(x, y, z) * S) * CFrame.Angles(0, turn, 0)
		if name == "Barrier" then
			m.Material, m.Color = Enum.Material.SmoothPlastic, Color3.fromRGB(139, 140, 137)
		else
			m.Material, m.MaterialVariant, m.Color = Enum.Material.Metal, "MotoRail", Color3.fromRGB(172, 176, 179)
		end
		m.Parent = folder
		return m
	end

	for i = -2, 2 do
		local z = i * LOOP
		road(-7.75, 10.5, z)
		road(-30, -11.75, z)
		table.insert(stage.grass, slope({ -11.75, -0.02 }, { -7.75, -0.02 }, z))
		wash(10.5, 9.1, z)
		wash(-7.75, -7.2, z)
		table.insert(stage.grass, slope(LEFT[1], LEFT[2], z))
		for _, x in { -27, -12.5, -7, 7.5 } do
			add(V(0.3, 0.01, LOOP), CFrame.new(x, 0.003, z), PAINT, Enum.Material.SmoothPlastic)
		end
	end
	for i = 0, LOOP * 5 / VERGE - 1 do
		local z = -LOOP * 2.5 + (i + 0.5) * VERGE
		local p = slope(RIGHT[1], RIGHT[2], z, VERGE)
		local patch = Instance.new("Texture") -- MotionBlur fills in the picture
		patch.Face = Enum.NormalId.Top
		patch.StudsPerTileU, patch.StudsPerTileV = p.Size.X, VERGE * 2 * S
		patch.OffsetStudsV = i % 2 * VERGE * S
		patch.Parent = p
		table.insert(stage.verge, { part = p, patch = patch, z = z, long = VERGE })
	end
	for z = -LOOP * 2.5 + PIECE / 2, LOOP * 2.5, PIECE do -- long enough that the end is never seen
		local concrete = Instance.new("Decal") -- a Decal can be brightened, a mesh's own texture can't
		concrete.Face = Enum.NormalId.Right -- the side you ride on
		local bright = PANELS[math.round((z + LOOP * 2.5 - PIECE / 2) / PIECE) % #PANELS + 1] * 0.96
		concrete.Color3 = Color3.new(bright, bright * 0.995, bright * 0.97)
		concrete.Parent = mesh("Barrier", -9.75, 0.45, z, 0)
		table.insert(stage.barriers, concrete)
		mesh("RailBeam", 10.96, 0.595, z, 0)
		mesh("RailBeam", -30.46, 0.595, z, math.pi)
		mesh("RailPosts", -30.55, 0.3, z, math.pi) -- behind the barrier, too far to need blur
		table.insert(stage.posts, { part = mesh("RailPosts", 11.05, 0.3, z, 0), z = z })
	end

	-- Tree lines far away. The ones across the road ride along, like the sky.
	local function far(x, y, z, turn, size)
		size = size or 1
		local p = add(V(90, 22.5, 0.05 / size) * size, CFrame.new(x, y + 11 * size, z) * CFrame.Angles(0, turn, 0), GRASS, Enum.Material.SmoothPlastic)
		p.Transparency = 1
		local d = Instance.new("Decal")
		d.Texture = "rbxassetid://133816885765340"
		d.Face = Enum.NormalId.Front
		d.Parent = p
		return p
	end
	-- Flat ground from the end of the hills to the horizon, with a forest on it. Without it the
	-- land just stops and the far trees hang in the air.
	local function plain(x0, x1, z0, z1)
		local p = add(V(x1 - x0, 1, z1 - z0), CFrame.new((x0 + x1) / 2, Land.Plain - 0.5, (z0 + z1) / 2), GRASS, Enum.Material.Ground)
		p.MaterialVariant = "MotoDry"
	end
	local BIG, LAND = 570, LOOP * 1.3 -- m. A Part can't be longer than 573
	for i = -3, 2 do
		for j = 0, 1 do
			plain(198 + j * BIG, 198 + (j + 1) * BIG, i * BIG, (i + 1) * BIG)
			plain(-198 - (j + 1) * BIG, -198 - j * BIG, i * BIG, (i + 1) * BIG)
		end
	end
	for _, z in { LAND - 12, LAND - 12 + BIG, -LAND + 12 - BIG, -LAND + 12 - BIG * 2 } do
		plain(14, 198, z, z + BIG)
		plain(-198, -34, z, z + BIG)
	end
	for z = -LOOP * 2.5 + 30, LOOP * 2.5, 60 do
		local wave = 2 * math.pi * z / LOOP
		far(320 + 30 * math.sin(wave + 1) + 20 * math.sin(3 * wave), Land.Plain - 1.5, z, math.pi / 2 + 0.15 * math.cos(2 * wave), 1.2 + 0.2 * math.sin(2 * wave))
		far(-330 + 30 * math.sin(wave + 2) + 20 * math.sin(2 * wave), Land.Plain - 1.5, z, -math.pi / 2 + 0.15 * math.sin(2 * wave), 1.2 + 0.2 * math.cos(3 * wave))
	end
	for x = -720, 720, 72 do
		for _, side in { -1, 1 } do
			local p = far(x, Land.Plain - 1.5, side * 900, if side < 0 then math.pi else 0)
			table.insert(stage.ends, { part = p, z = side * 900 })
		end
	end

	-- Same plants every time. Groups of 1 to 12, not an even spread.
	local random = Random.new(11)
	local function around(spread) -- mostly near the middle
		return (random:NextNumber() + random:NextNumber() - 1) * spread * 1.5
	end
	local trees = {}
	local own = Random.new(23) -- the grass has its own dice, so the trees stay where they are
	local tints = Config.MotionBlur.TurfTints
	local function tint(x, z) -- neighbors look alike, with a stranger here and there
		local tone = math.noise(x / 4, z / 6, 77) * 1.6 + 0.5 + own:NextNumber(-0.25, 0.25)
		return tints[math.clamp(math.ceil(tone * #tints), 1, #tints)]
	end
	for _, spec in PLANTS do
		local low, high = math.min(spec.from, spec.to), math.max(spec.from, spec.to)
		local middle, side, left = 0, 0, 0
		for i = 1, spec.count do
			if left == 0 then
				left = math.ceil(12 * random:NextNumber() ^ 1.6)
				middle, side = random:NextNumber(-LOOP / 2, LOOP / 2), random:NextNumber(low, high)
				if spec.under and random:NextNumber() < 0.75 then
					local tree
					repeat
						tree = trees[random:NextInteger(1, #trees)]
					until tree.X * low > 0
					middle, side = tree.Z, math.clamp(tree.X, low, high)
				elseif not spec.under and spec.kind ~= "turf" then
					table.insert(trees, V(side, 0, middle))
				end
			end
			left -= 1
			local x = math.clamp(side + around(spec.spread), low, high)
			local z = (middle + around(spec.spread) + LOOP / 2) % LOOP - LOOP / 2
			if not Landmarks.near(x) and not Roadside.near(x, z) then
				local weeds = spec.kind == "turf" and (#stage.plants + 1) % 4 == 2 -- brown weeds, every fourth one
				local turf = spec.kind == "turf" and not weeds
				table.insert(stage.plants, {
					kind = if weeds then "weeds" elseif turf then (if i % 3 == 0 then "turf_mid" else "turf_tall") else spec.kind,
					size = random:NextNumber(spec.size[1], spec.size[2]),
					at = V(x, 0, z),
					tint = if turf then tint(x, z) else nil,
				})
			end
		end
	end
	local groups = {}
	for _, spec in WOODS do
		local tries, left = 0, spec[1]
		while left > 0 and tries < 4000 do
			tries += 1
			local x, z = spec[2] + (spec[3] - spec[2]) * random:NextNumber(), random:NextNumber(-LOOP / 2, LOOP / 2)
			local free = Land.wood(x, z, LOOP) > 0 and not Landmarks.near(x) and not Roadside.near(x, z)
			for _, other in groups do
				local dz = math.abs(z - other.Z)
				if not free or (x - other.X) ^ 2 + math.min(dz, LOOP - dz) ^ 2 < WOODS_GAP ^ 2 then
					free = false
					break
				end
			end
			if free then
				left -= 1
				table.insert(groups, V(x, 0, z))
				table.insert(stage.plants, { kind = "woods", size = random:NextNumber(0.8, 1.2), at = V(x, 0, z) })
			end
		end
	end
	-- After the trees: which tree you get depends on its place in the list.
	for number, spec in TURF do
		local kinds, tries, left = spec[7], 0, spec[1]
		while left > 0 and tries < spec[1] * 8 do
			tries += 1
			local x, z = own:NextNumber(math.min(spec[2], spec[3]), math.max(spec[2], spec[3])), own:NextNumber(-LOOP / 2, LOOP / 2)
			local thick = math.noise(x / 3.5, z / 5, number) + 0.6 * math.noise(x / 1.4, z / 2, number + 40)
			if own:NextNumber() < spec[6] + math.clamp(thick * 2.2 + 0.15, 0, 1) and (x < 24 or not Roadside.near(x, z)) then
				left -= 1
				table.insert(stage.plants, {
					kind = kinds[own:NextInteger(1, #kinds)],
					size = own:NextNumber(spec[4], spec[5]),
					at = V(x, 0, z),
					tint = tint(x, z),
				})
			end
		end
	end
	stage.landmarks = Landmarks.new(folder, LOOP)
	stage.roadside = Roadside.new(folder, LOOP)

	-- Not longer: Roblox simplifies terrain about 1 km away, and then it closes over the road.
	stage.land = 0 -- how much of the land is built, 0 to 1
	task.spawn(Land.build, LOOP, LAND, function(part)
		stage.land = part
	end)
	stage.loop = LOOP
	function stage.ground(x, z)
		local height = Land.ground(x, z, LOOP, LAND)
		return if x > RIGHT[1][1] and x < RIGHT[2][1] then math.max(height, HighwayTest.verge(x)) else height
	end
	return folder, stage
end

return HighwayTest
