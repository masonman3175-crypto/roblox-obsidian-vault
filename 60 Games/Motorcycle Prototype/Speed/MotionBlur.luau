-- Motion blur for everything that rushes past. Roblox has no real motion blur, so each kind of
-- thing is drawn the way a camera would see it while its shutter is open:
--   * Things that run along the road (asphalt, grass, concrete wall) swap to pictures of
--     themselves that were smeared ahead of time (Speed/build_maps.py).
--   * Things that stand alone (posts, trees, bushes) smear by how fast each one really crosses
--     your view, so near ones streak and far ones stay sharp.
--   * Lane dashes stretch and get fainter by the same amount.
--   * The bike and hands have their own script, BikeSmear.
local Config = require(script.Parent.BikeConfig)

local Meshes = script.Parent.WorldMeshes

local MotionBlur = {}
MotionBlur.__index = MotionBlur

local S = Config.StudsPerMeter
local V = Vector3.new
local WHITE, STEEL, DARK = Color3.fromRGB(196, 198, 200), Color3.fromRGB(92, 94, 97), Color3.fromRGB(34, 35, 37)

local LANES = { -23.25, -19.5, -16, -3.5, 0, 3.75 }
local DASH, DASH_WIDTH, DASH_EVERY = 6, 0.15, 18
local DASH_AHEAD, DASH_HALF = 350, 396 -- m. Dashes cover this far past the rider's middle point, plus HALF each way.

-- Upright things in rows along the road. strips: { middle height, height, color }
local ROWS = {
	{ x = 11.08, every = 2, first = 1, width = 0.12, ahead = 20, half = 40, rail = true, strips = { { 0.22, 0.46, STEEL } } },
	{ x = 11.7, every = 36, first = 0, width = 0.12, ahead = 350, half = 396, strips = { { 0.35, 0.7, WHITE }, { 0.82, 0.24, DARK }, { 0.995, 0.11, WHITE } } },
	{ x = -9.75, every = 36, first = 18, width = 0.09, ahead = 350, half = 396, strips = { { 1.21, 0.13, WHITE } } },
}

-- Smeared pictures of plants, drawn over the real 3D ones when they rush past: [1] sharp, then smeared by LEVELS meters. wide, tall: size of the sharp one in meters.
local LEVELS = { 0, 0.4, 1.0, 2.2 }
local KINDS = {
	fir = { wide = 7.28, tall = 19.4, ids = { 139808368604726, 91427241190295, 129466254186958, 116136536121124 }, tint = Color3.fromRGB(235, 240, 255), bright = 1.3 },
	bare = { wide = 9, tall = 18, ids = { 138021337430295, 74301529196545, 91754459860354, 140064981304892 } },
	shrub = { wide = 3.2, tall = 3.2, ids = { 94735214807734, 94697848417281, 70686171436354, 114109168954336 } },
	bramble = { wide = 3.4, tall = 1.7, ids = { 130709234951299, 122663981113164, 74941534979946, 71801500998510 } },
	-- Dead grass, Speed/build_turf.py. Only ever drawn smeared, so there is no sharp picture. sink = m of the picture that is under the ground
	turf_mid = { wide = 2.8, tall = 0.7, sink = 0.12, ids = { 84716845820781, 84716845820781, 84716845820781, 109114518780272 } },
	turf_low = { wide = 2.8, tall = 0.7, sink = 0.12, ids = { 110214130170949, 110214130170949, 110214130170949, 89352019728566 } },
	turf_tall = { wide = 2.8, tall = 0.7, sink = 0.12, ids = { 82678396789698, 82678396789698, 82678396789698, 90056156751235 } },
}
-- The 3D plants: { mesh, which smeared picture, that picture's size next to the mesh }. No picture = never smeared.
local PLANTS = {
	fir = { { "fir_a", "fir", 1 }, { "fir_b", "fir", 0.75 }, { "fir_c", "fir", 0.77 }, { "fir_a", "fir", 1 } },
	bare = { { "bare_0", "bare", 1 }, { "bare_1", "bare", 0.83 }, { "bare_2", "bare", 1.03 } },
	young = { { "fir_young0", "fir", 0.3 }, { "sapling", "bare", 0.42 }, { "fir_young1", "fir", 0.3 }, { "beech", "shrub", 1.2 } },
	shrub = { { "shrub_0", "shrub", 1 }, { "shrub_1", "shrub", 1 } },
	bramble = { { "bramble_0", "bramble", 1 }, { "bramble_1", "bramble", 1 } },
	weeds = { { "weeds_a" } },
	turf_mid = { { "turf_mid", "turf_mid", 1 } },
	turf_low = { { "turf_low", "turf_low", 1 } },
	turf_tall = { { "turf_tall", "turf_tall", 1 } },
	woods = { { "cluster_fir0" }, { "cluster_bare0" }, { "cluster_fir1" }, { "cluster_fir2" }, { "cluster_bare1" }, { "cluster_fir1" } },
}
local PLANTS_REACH = 880 -- m
local TURF_REACH = 430 -- m. Further away grass is smaller than a dot on the screen
local NOTICED = 0.02 -- a smear smaller than this, next to how far away it is, can't be seen
local SMEARED = 3 -- the first of LEVELS that is drawn as a picture. Below it you see the real plant.
-- Pictures of things that run along the road.
local ALONG = { 0, 0.1, 0.35, 1.2 }
local ASPHALT = { "MotoAsphalt", "MotoAsphalt1", "MotoAsphalt2", "MotoAsphalt3" }
local GRASS = { "MotoDry", "MotoDry", "MotoDry2", "MotoDry3" } -- MotoGrass with the dark blotches evened out, they turned into streaks on low graphics
local BARRIER = { 106626356384150, 87952837436926, 92619133898414, 76753452372959 } -- 20 m long. Speed/build_wall.py
-- Straw, olive, dirt and shadow on the ground behind the rail. 36 m long. Speed/build_patches.py
local PATCHES = { 71061476543329, 71061476543329, 92998860035765, 138179747727738 }
-- Ragged edge of the asphalt: dirt, gravel and grass seen from above. 10 m long.
local EDGE = { 125335729432545, 132795992724737, 122490481085129, 77111088799690 }
local EDGE_ROWS = { { 10.1, 3.2 }, { -7.65, 2.4 } } -- { x of the middle, width }. Wider = more ragged
local EDGE_LONG = 560

-- The picture whose smear is closest. Sticks to the old one near the border, so it can't flicker between two.
local function pick(levels, smear, old)
	local best = 1
	for i = 2, #levels do
		local border = if i == 2 then levels[2] / 2 else math.sqrt(levels[i - 1] * levels[i])
		if smear > border * (if i <= old then 0.88 else 1.12) then
			best = i
		end
	end
	return best
end

-- How a thing `length` m long looks after moving `smear` m along itself: faint ends, full middle.
-- Once it moves further than its own length, the middle gets fainter too.
local function look(length, smear, dim)
	local whole = length + smear
	-- Long streaks get softer ends than real, or they look like pasted boxes.
	local ramp = math.max(math.min(length, smear) / whole, 0.4 * math.min(1, smear / length / 3))
	ramp = math.min(ramp, 0.499)
	local clear = 1 - math.min(1, length / whole / (1 - ramp)) * dim -- keeps the total light the same
	if ramp < 0.002 then
		return NumberSequence.new(clear)
	end
	return NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(ramp, clear),
		NumberSequenceKeypoint.new(1 - ramp, clear),
		NumberSequenceKeypoint.new(1, 1),
	})
end

local function asset(id)
	return "rbxassetid://" .. id
end

-- A Beam that doesn't face the camera is wide along the attachment's Y (tested in Studio).
local function place(item, middle, along, across, length)
	local turn = CFrame.fromMatrix(Vector3.zero, along, across)
	item.a.CFrame = turn + (middle - along * length / 2) * S
	item.b.CFrame = turn + (middle + along * length / 2) * S
end

MotionBlur.tools = { pick = pick, look = look, place = place, along = ALONG, asphalt = ASPHALT } -- WheatHills uses these too

function MotionBlur.new(stage)
	local self = setmetatable({
		on = true,
		profile = Config.MotionBlur.Start,
		parts = { road = true, lines = true, posts = true, plants = true, bike = true, traffic = true },
		stage = stage,
		dashes = {},
		rows = {},
		plants = {},
		edges = {},
		roadLevel = 1,
		turn = 0,
	}, MotionBlur)
	self.folder = Instance.new("Folder")
	self.folder.Name = "MotionBlur"
	local function holder(name)
		local part = Instance.new("Part")
		part.Name = name
		part.Size = Vector3.one * 0.1
		part.Transparency = 1
		part.Anchored = true
		part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = false, false, false, false
		part.Position = Vector3.zero
		part.Parent = self.folder
		return part
	end
	local function strip(parent, width, color, segments)
		local beam = Instance.new("Beam")
		local a, b = Instance.new("Attachment"), Instance.new("Attachment")
		a.Parent, b.Parent = parent, parent
		beam.Attachment0, beam.Attachment1 = a, b
		beam.CurveSize0, beam.CurveSize1 = 0, 0
		beam.Segments = segments -- the fade is only read at these points
		beam.FaceCamera = false
		beam.LightInfluence = 1
		beam.Color = ColorSequence.new(color)
		beam.Width0, beam.Width1 = width * S, width * S
		beam.Parent = parent
		return { beam = beam, a = a, b = b }
	end

	self.dashHolder = holder("Dashes")
	for z = -DASH_HALF, DASH_HALF - DASH_EVERY, DASH_EVERY do
		for _, x in LANES do
			local item = strip(self.dashHolder, DASH_WIDTH, WHITE, 40)
			item.middle = V(x, 0.012, z + DASH_EVERY / 2)
			table.insert(self.dashes, item)
		end
	end
	for _, spec in ROWS do
		local row = { spec = spec, holder = holder("Row"), items = {} }
		for z = -spec.half, spec.half - spec.every, spec.every do
			local strips = {}
			for _, s in spec.strips do
				local item = strip(row.holder, s[2], s[3], 20)
				item.height = s[1]
				table.insert(strips, item)
			end
			table.insert(row.items, { x = spec.x, z = z + spec.first, strips = strips })
		end
		table.insert(self.rows, row)
	end
	local ids = {}
	local plantHolder = holder("Plants")
	for number, plant in stage.plants do
		local choice = PLANTS[plant.kind][number % #PLANTS[plant.kind] + 1]
		local turf = plant.tint ~= nil
		-- Turned a different way each, and it stays that way.
		local pose = CFrame.Angles(0, number * 2.4, 0) * CFrame.new(Meshes[choice[1]]:GetAttribute("Offset") * S * plant.size)
		local shade = 0.15 * (number * 0.618 % 1) -- not all the same. The smeared picture gets the same one
		-- One in every repeat of the road. They never move: moving them all when the road jumps back made it stutter.
		local copies = {}
		for copy = -2, 2 do
			local z = plant.at.Z + copy * stage.loop
			if math.abs(z) < (if turf then TURF_REACH else PLANTS_REACH) then
				local mesh = Meshes[choice[1]]:Clone()
				mesh.Size *= S * plant.size -- the file is in meters
				-- Only a few different colors of grass: Roblox draws equal ones together, that keeps it fast.
				mesh.SurfaceAppearance.Color = plant.tint or (if plant.kind == "weeds" then Config.MotionBlur.TuftTint else Config.MotionBlur.PlantTint):Lerp(Color3.new(), shade)
				local x, lie = plant.at.X, CFrame.identity
				local foot = V(x, stage.ground(x, z) - (if turf then 0 else 0.1), z)
				if turf then -- lies on the slope
					local up = V(stage.ground(x - 0.6, z) - stage.ground(x + 0.6, z), 1.2, stage.ground(x, z - 0.6) - stage.ground(x, z + 0.6)).Unit
					if up.Y > 0.9 then -- steeper means it measured over the edge of the road
						lie = CFrame.fromMatrix(Vector3.zero, up:Cross(Vector3.zAxis).Unit, up)
					end
				end
				mesh.CFrame = CFrame.new(foot * S) * lie * pose
				mesh.Parent = self.folder
				copies[copy] = { mesh = mesh, foot = foot }
			end
		end
		if not choice[2] then
			continue
		end
		local kind, size = KINDS[choice[2]], plant.size * choice[3]
		local tall = kind.tall * size
		local tint = (kind.tint or Config.MotionBlur.SmearTint):Lerp(Color3.new(), shade)
		if turf then
			local a, b = plant.tint, Config.MotionBlur.TurfSmear
			tint = Color3.new(a.R * b.R, a.G * b.G, a.B * b.B)
		end
		local item = strip(plantHolder, tall, tint, 1)
		item.beam.Brightness = kind.bright or 1
		local clear = if turf then 0.08 else 0.32 -- a bit see-through, like the haze on the real ones
		-- The very top is hidden: the picture wraps around there and drew a line over the tree.
		item.beam.Segments = 40
		item.beam.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.025, clear),
			NumberSequenceKeypoint.new(1, clear),
		})
		item.beam.TextureMode = Enum.TextureMode.Stretch
		item.beam.TextureLength, item.beam.TextureSpeed = 1, 0
		item.beam.Texture = asset(kind.ids[1])
		item.beam.Enabled = false
		item.z, item.copies = plant.at.Z, copies
		item.kind, item.size, item.tall, item.level = kind, size, tall, 1
		item.middle = tall / 2 - (kind.sink or 0) * size -- above its foot
		table.insert(self.plants, item)
	end
	for _, kind in KINDS do
		for _, id in kind.ids do
			table.insert(ids, asset(id))
		end
	end
	for _, piece in stage.verge do
		piece.level = 1
		piece.patch.Texture = asset(PATCHES[1])
		piece.patch.Color3 = Config.MotionBlur.PatchTint
	end
	for _, row in EDGE_ROWS do
		local x, wide = row[1], row[2]
		local part = holder("Edge")
		part.Size = V(EDGE_LONG, 0.02, wide) * S
		part.CFrame = CFrame.Angles(0, -math.sign(x) * math.pi / 2, 0) -- grass side of the picture away from the road
		local t = Instance.new("Texture")
		t.Face = Enum.NormalId.Top
		t.StudsPerTileU, t.StudsPerTileV = 10 * S, wide * S
		t.Texture = asset(EDGE[1])
		t.Color3 = Config.MotionBlur.EdgeTint
		t.Parent = part
		table.insert(self.edges, { part = part, texture = t, x = x })
	end
	for _, list in { BARRIER, PATCHES, EDGE } do
		for _, id in list do
			table.insert(ids, asset(id))
		end
	end
	for _, decal in stage.barriers do
		decal.Texture = asset(BARRIER[1])
	end
	-- Everything blur can swap to rides along on tiny blocks under the road. Otherwise a picture only
	-- loads the first time you need it, and the wall is plain gray until then.
	self.warm = holder("Warm")
	for _, id in ids do
		local tiny = strip(self.warm, 0.02, WHITE, 1) -- plants are Beams, and Beams load on their own
		tiny.b.Position = V(0, 0, 0.1)
		tiny.beam.Texture = id
		local decal = Instance.new("Decal")
		decal.Face = Enum.NormalId.Top
		decal.Texture = id
		decal.Parent = self.warm
	end
	self.warmBlocks = {}
	for material, list in { [Enum.Material.Asphalt] = ASPHALT, [Enum.Material.Ground] = GRASS } do
		for _, name in list do
			local block = holder("Warm")
			block.Transparency = 0
			block.Material = material
			block.MaterialVariant = name
			table.insert(self.warmBlocks, block)
		end
	end
	self.folder.Parent = workspace
	return self
end

-- Pretend shutter time in seconds. 0 = everything sharp.
function MotionBlur:shutter(part)
	if not self.on or not self.parts[part] then
		return 0
	end
	return Config.MotionBlur.Shutters[self.profile].time
end

-- s: bike state. eye: camera in meters. dt: seconds since the last frame.
function MotionBlur:update(s, eye, dt)
	local loop = self.stage.loop
	-- When the ground jumps back one loop, move the old camera with it. That jump is not motion.
	local old = self.old or eye
	old += V(math.round((eye.X - old.X) / loop), 0, math.round((eye.Z - old.Z) / loop)) * loop
	if (old.Position - eye.Position).Magnitude > 30 then
		old = eye -- the bike was reset
	end
	self.old = eye
	local rate = 1 / math.max(dt, 1 / 1000)

	-- How many meters a spot slides sideways across the view while the shutter is open. Counts
	-- riding, turning, leaning and head movement, at any frame rate.
	local function slide(spot, across, shutter)
		if shutter == 0 then
			return 0
		end
		local moved = eye:PointToObjectSpace(spot) - old:PointToObjectSpace(spot)
		return math.abs(moved:Dot(eye:VectorToObjectSpace(across))) * rate * shutter
	end
	-- Level direction square to the line from the eye to the spot, so a sheet there faces the rider.
	local function facing(spot)
		local x, z = spot.X - eye.X, spot.Z - eye.Z
		local away = math.sqrt(x * x + z * z)
		if away < 0.05 then
			return Vector3.xAxis
		end
		return V(-z / away, 0, x / away)
	end

	self:updateRoad(s, eye)
	self:updateDashes(s)
	local forward = -math.cos(s.heading)

	local shutter = self:shutter("posts")
	for _, row in self.rows do
		local spec = row.spec
		local base = math.round((s.z + forward * spec.ahead) / spec.every) * spec.every
		if spec.rail then
			base = math.round((s.z + forward * spec.ahead) / 20) * 20 -- whole rail pieces
		end
		row.holder.Position = V(0, 0, base) * S
		if spec.rail and shutter == 0 then
			row.holder.Parent = nil
			continue
		end
		row.holder.Parent = self.folder
		for _, item in row.items do
			local across = facing(V(item.x, 0, base + item.z))
			local smear = slide(V(item.x, 0.4, base + item.z), across, shutter)
			local fade = look(spec.width, smear, 1)
			local foot = V(item.x, 0, item.z)
			for _, one in item.strips do
				place(one, foot + Vector3.yAxis * one.height, across, Vector3.yAxis, spec.width + smear)
				one.beam.Transparency = fade
			end
		end
		if spec.rail then
			self.railFrom, self.railTo = base - spec.half, base + spec.half
		end
	end
	-- The real 3D posts step aside where the smeared ones are drawn.
	for _, piece in self.stage.posts do
		local hidden = shutter > 0 and piece.z > self.railFrom and piece.z < self.railTo
		if hidden ~= piece.hidden then
			piece.hidden = hidden
			piece.part.Transparency = if hidden then 1 else 0
		end
	end

	-- Near plants every frame, far ones take turns.
	shutter = self:shutter("plants")
	self.turn = (self.turn + 1) % 8
	for i, item in self.plants do
		local copy = math.round((s.z - item.z) / loop) -- the closest one. Only close ones smear.
		local near = math.abs(item.z + copy * loop - eye.Z) < 60
		if not near and i % 8 ~= self.turn and copy == item.copy then
			continue
		end
		local plant = item.copies[copy]
		if not plant then -- grass past TURF_REACH was never made
			if item.copy then
				item.copies[item.copy].mesh.Transparency = 0
				item.beam.Enabled = false
				item.level, item.copy = 1, nil
			end
			continue
		end
		local shown = plant.foot + Vector3.yAxis * item.middle
		local across = facing(shown)
		local smear = slide(shown, across, shutter)
		local seen = smear / (shown - eye.Position).Magnitude > NOTICED
		local level = if seen then pick(LEVELS, smear / item.size, item.level) else 1
		if level ~= item.level or copy ~= item.copy then
			if item.copy then
				item.copies[item.copy].mesh.Transparency = 0
			end
			item.level, item.copy = level, copy
			item.beam.Texture = asset(item.kind.ids[level])
			item.beam.Enabled = level >= SMEARED
			plant.mesh.Transparency = if level >= SMEARED then 1 else 0
		end
		if level < SMEARED then
			continue
		end
		-- The smeared pictures are wider by their own smear. Stretching to the exact one hides the steps.
		local wide = item.kind.wide * item.size + smear
		item.beam.Width0, item.beam.Width1 = wide * S, wide * S
		place(item, shown, -Vector3.yAxis, across, item.tall) -- a Beam's picture hangs down along the Beam
	end
	self.stage.landmarks:update(s.lap or 0)
	self.stage.roadside:update(s.lap or 0)
	for _, item in self.stage.ends do
		local at = item.part.Position
		item.part.Position = V(at.X, at.Y, (s.z + item.z) * S)
	end
end

-- Road and wall slide along themselves, so one number does all of them.
function MotionBlur:updateRoad(s, eye)
	local under = V(s.x, -0.6, s.z - math.cos(s.heading) * 12) * S
	self.warm.Position = under
	for _, block in self.warmBlocks do
		block.Position = under
	end
	local z = math.round((s.z - math.cos(s.heading) * 230) / 10) * 10 -- whole pictures, so the gravel stays where it is
	for _, row in self.edges do
		row.part.Position = V(row.x, 0, z) * S
	end
	local smear = math.abs(s.speed * math.cos(s.heading)) * self:shutter("road")
	-- The ground behind the rail comes in pieces. It rushes past next to you and hardly moves far ahead, so far pieces stay sharp.
	for _, piece in self.stage.verge do
		local away = math.max(math.abs(piece.z - eye.Z) - piece.long / 2, 1)
		local level = pick(ALONG, smear * math.min(1, (Config.MotionBlur.GroundNear / away) ^ 2), piece.level)
		if level ~= piece.level then
			piece.level = level
			piece.part.MaterialVariant = GRASS[level]
			piece.patch.Texture = asset(PATCHES[level])
		end
	end
	local level = pick(ALONG, smear, self.roadLevel)
	if level == self.roadLevel then
		return
	end
	self.roadLevel = level
	for _, part in self.stage.asphalt do
		part.MaterialVariant = ASPHALT[level]
	end
	for _, part in self.stage.grass do
		part.MaterialVariant = GRASS[level]
	end
	for _, decal in self.stage.barriers do
		decal.Texture = asset(BARRIER[level])
	end
	for _, row in self.edges do
		row.texture.Texture = asset(EDGE[level])
	end
end

-- Dashes: longer along the lane, wider and fainter when the bike crosses it.
-- shortcut: the ends stay square when crossing at an angle, slant them if it ever shows
function MotionBlur:updateDashes(s)
	local z = s.z - math.cos(s.heading) * DASH_AHEAD
	self.dashHolder.Position = V(0, 0, math.round(z / DASH_EVERY) * DASH_EVERY) * S
	local moved = s.speed * self:shutter("lines")
	local along, side = math.abs(math.cos(s.heading)) * moved, math.abs(math.sin(s.heading)) * moved
	if self.along and math.abs(along - self.along) + math.abs(side - self.side) < 0.01 then
		return
	end
	self.along, self.side = along, side
	local width = DASH_WIDTH + side
	local fade = look(DASH, along, DASH_WIDTH / width)
	for _, item in self.dashes do
		place(item, item.middle, Vector3.zAxis, Vector3.xAxis, DASH + along)
		item.beam.Width0, item.beam.Width1 = width * S, width * S
		item.beam.Transparency = fade
	end
end

function MotionBlur:destroy()
	self.folder:Destroy()
end

return MotionBlur
