-- A small stretch of the new highway for testing motion blur. Same job as TestGround:
-- it repeats every LOOP meters and the bike is quietly moved back by one repeat.
-- MotionBlur draws the lane dashes, posts, plants and standing grass, so they can smear.
local Config = require(script.Parent.BikeConfig)
local Meshes = script.Parent.HighwayMeshes

local HighwayTest = {}

local S = Config.StudsPerMeter
local LOOP = 540 -- m. Dashes (18), rails (20) and asphalt (2) all fit in it evenly.
local PIECE = 20
local V = Vector3.new
local GRASS = Color3.fromRGB(180, 187, 180) -- darkens the MotoGrass photo texture
local PAINT = Color3.fromRGB(196, 198, 200)
local ROAD = Color3.fromRGB(142, 136, 128) -- darkens the asphalt photo. Dry was 156, 149, 139
local DIRT = Config.MotionBlur.Dirt

function HighwayTest.wrap(s)
	-- shortcut: you slide along the wall and the rail with no crash, until crashes get built
	s.x = math.clamp(s.x, -8.8, 10.3)
	s.z = (s.z + LOOP / 2) % LOOP - LOOP / 2
end

function HighwayTest.height()
	return 0
end

-- Grass height beside the road: { x, y } corners from the asphalt outward.
local RIGHT = { { 10.5, 0 }, { 14, -0.25 }, { 23, 2.4 }, { 270, 2.4 } }
local LEFT = { { -30, 0 }, { -34, -0.3 }, { -47, 4.8 }, { -270, 4.8 } }

local function bank(x)
	local line = if x > 0 then RIGHT else LEFT
	for i = 2, #line do
		local a, b = line[i - 1], line[i]
		if math.abs(x) <= math.abs(b[1]) then
			return math.map(x, a[1], b[1], a[2], b[2])
		end
	end
	return line[#line][2]
end

local PLANTS = { -- how many per LOOP, where (x), size
	{ kind = "fir", count = 26, from = 25, to = 62, size = { 0.75, 1.1 } },
	{ kind = "bare", count = 24, from = 22, to = 48, size = { 0.5, 0.95 } },
	{ kind = "shrub", count = 34, from = 16, to = 27, size = { 0.6, 1.25 } },
	{ kind = "bramble", count = 34, from = 14.5, to = 24, size = { 0.6, 1.1 } },
	{ kind = "fir", count = 60, from = -48, to = -85, size = { 0.8, 1.15 } },
	{ kind = "bare", count = 34, from = -44, to = -70, size = { 0.6, 1 } },
	{ kind = "shrub", count = 22, from = -38, to = -50, size = { 0.8, 1.3 } },
}

function HighwayTest.build()
	local folder = Instance.new("Folder")
	folder.Name = "HighwayTest"
	local stage = { folder = folder, asphalt = {}, grass = {}, barriers = {}, posts = {}, plants = {}, ends = {} }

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
		p.Reflectance = 0.12 -- damp: the sky shows in it a little
		p.MaterialVariant = "MotoAsphalt"
		local streaks = Instance.new("Texture") -- faint tire wear
		streaks.Face = Enum.NormalId.Top
		streaks.Texture = "rbxassetid://130969521327811"
		streaks.StudsPerTileU, streaks.StudsPerTileV = 108 * S, 108 * S
		streaks.Parent = p
		table.insert(stage.asphalt, p)
	end
	-- A strip of grass between two corners.
	local function slope(a, b, z)
		local from, to = V(a[1], a[2], z), V(b[1], b[2], z)
		local along = (to - from).Unit * math.sign(b[1] - a[1])
		local turn = CFrame.fromMatrix((from + to) / 2, along, Vector3.zAxis:Cross(along), Vector3.zAxis)
		local p = add(V((to - from).Magnitude, 0.4, LOOP), turn * CFrame.new(0, -0.2, 0), GRASS, Enum.Material.Ground)
		p.MaterialVariant = "MotoGrass"
		table.insert(stage.grass, p)
	end
	-- Dirt washed onto the asphalt: solid at the edge, gone a little way in. One wide Beam per side.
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
			NumberSequenceKeypoint.new(0, 0.1),
			NumberSequenceKeypoint.new(0.3, 0.55),
			NumberSequenceKeypoint.new(1, 1),
		})
		beam.Parent = dirt
	end
	local function mesh(name, x, y, z, turn)
		local m = Meshes[name]:Clone()
		m.Size *= S -- the file is in meters
		m.CFrame = CFrame.new(V(x, y, z) * S) * CFrame.Angles(0, turn, 0)
		m.Material = Enum.Material.SmoothPlastic
		m.Color = if name == "Barrier" then Color3.fromRGB(150, 147, 140) else Color3.fromRGB(128, 131, 134)
		m.Parent = folder
		return m
	end

	for i = -2, 2 do
		local z = i * LOOP
		road(-7.75, 10.5, z)
		road(-30, -11.75, z)
		slope({ -11.75, -0.02 }, { -7.75, -0.02 }, z)
		wash(10.5, 9.1, z)
		wash(-7.75, -7.2, z)
		for k = 2, 4 do
			slope(RIGHT[k - 1], RIGHT[k], z)
			slope(LEFT[k - 1], LEFT[k], z)
		end
		for _, x in { -27, -12.5, -7, 7.5 } do
			add(V(0.3, 0.01, LOOP), CFrame.new(x, 0.003, z), PAINT, Enum.Material.SmoothPlastic)
		end
	end
	for z = -LOOP * 2.5 + PIECE / 2, LOOP * 2.5, PIECE do -- long enough that the end is never seen
		local concrete = Instance.new("Decal") -- a Decal can be brightened, a mesh's own texture can't
		concrete.Face = Enum.NormalId.Right -- the side you ride on
		concrete.Color3 = Color3.new(1.5, 1.42, 1.28)
		concrete.Parent = mesh("Barrier", -9.75, 0.45, z, 0)
		table.insert(stage.barriers, concrete)
		mesh("RailBeam", 10.96, 0.595, z, 0)
		mesh("RailBeam", -30.46, 0.595, z, math.pi)
		mesh("RailPosts", -30.55, 0.3, z, math.pi) -- behind the barrier, too far to need blur
		table.insert(stage.posts, { part = mesh("RailPosts", 11.05, 0.3, z, 0), z = z })
	end

	-- Tree lines far away. The ones across the road ride along, like the sky.
	local function far(x, y, z, turn)
		local p = add(V(90, 22.5, 0.05), CFrame.new(x, y + 11, z) * CFrame.Angles(0, turn, 0), GRASS, Enum.Material.SmoothPlastic)
		p.Transparency = 1
		local d = Instance.new("Decal")
		d.Texture = "rbxassetid://133816885765340"
		d.Face = Enum.NormalId.Front
		d.Parent = p
		return p
	end
	for z = -LOOP * 2.5 + 45, LOOP * 2.5, 90 do
		local wave = 2 * math.pi * z / LOOP -- repeats with the loop
		far(150 + 20 * math.sin(wave), 2, z, math.pi / 2)
		far(-150 + 20 * math.cos(wave), 4, z, -math.pi / 2)
	end
	for x = -405, 405, 90 do
		for _, side in { -1, 1 } do
			local p = far(x, 0, side * 900, if side < 0 then math.pi else 0)
			table.insert(stage.ends, { part = p, z = side * 900 })
		end
	end

	-- Same plants every time. Groups, not an even spread.
	local random = Random.new(11)
	for _, spec in PLANTS do
		local middle = 0
		for i = 1, spec.count do
			if i % 5 == 1 then
				middle = random:NextNumber(-LOOP / 2, LOOP / 2)
			end
			local t = random:NextNumber()
			local x = spec.from + (spec.to - spec.from) * t
			table.insert(stage.plants, {
				kind = spec.kind,
				size = random:NextNumber(spec.size[1], spec.size[2]),
				at = V(x, bank(x) - 0.1, (middle + random:NextNumber(-22, 22) + LOOP / 2) % LOOP - LOOP / 2),
			})
		end
	end
	-- Dirt patches that make the edge of the asphalt uneven.
	-- shortcut: soft patches only. A ragged grass edge needs a new picture uploaded.
	stage.edge = {}
	for _, x in { 10.5, -7.75 } do
		local z = -LOOP / 2
		while z < LOOP / 2 do
			local long = random:NextNumber(1, 7)
			table.insert(stage.edge, {
				x = x, z = z + long / 2, long = long,
				reach = random:NextNumber() ^ 1.5 * 0.9 + 0.1, -- m onto the asphalt. Mostly short, sometimes far
				turn = random:NextNumber(-0.09, 0.09),

			})
			z += long * random:NextNumber(0.3, 1)
		end
	end
	stage.loop = LOOP
	return folder, stage
end

return HighwayTest
