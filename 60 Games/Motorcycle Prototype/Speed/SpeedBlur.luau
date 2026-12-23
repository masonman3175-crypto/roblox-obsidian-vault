-- Motion blur for the things that rush past: lane dashes and roadside posts.
-- A camera's shutter stays open for a moment, so a moving thing is spread along the way it
-- moves and gets fainter by the same amount. Spread in meters = speed x Config.Blur.Shutter.
-- Each dash and post is a strip (Beam) drawn exactly that way. Distance does the rest:
-- the same spread looks long up close and tiny far away.
local Config = require(script.Parent.BikeConfig)

local SpeedBlur = {}
SpeedBlur.__index = SpeedBlur

local S = Config.StudsPerMeter
local LANES = { -3.5, 0, 3.5 }
local DASH, DASH_WIDTH, DASH_EVERY = 4, 0.12, 14 -- m of paint, m wide, m from one dash to the next
local POST_X, POST_WIDTH, POST_EVERY = 13, 0.12, 28
local AHEAD = 120 -- m. Strips cover this far past the rider's middle point, plus HALF each way.
local HALF = 168
local GREY, RED = Color3.fromRGB(150, 152, 156), Color3.fromRGB(170, 40, 34)

-- How a thing `length` m long looks after moving `smear` m along itself: faint ends, full middle.
-- Once it moves further than its own length, the middle gets fainter too.
local function look(length, smear, dim)
	local clear = 1 - math.min(1, length / math.max(smear, 0.001)) * dim
	local ramp = math.min(length, smear) / (length + smear)
	if ramp < 0.002 then
		return NumberSequence.new(clear)
	end
	ramp = math.min(ramp, 0.499)
	return NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(ramp, clear),
		NumberSequenceKeypoint.new(1 - ramp, clear),
		NumberSequenceKeypoint.new(1, 1),
	})
end

function SpeedBlur.new()
	local self = setmetatable({ on = true, dashes = {}, posts = {}, along = math.huge, side = math.huge }, SpeedBlur)
	-- Everything hangs off one invisible part per spacing, so following the rider is one move.
	local function holder(name)
		local part = Instance.new("Part")
		part.Name = name
		part.Size = Vector3.one * 0.1
		part.Transparency = 1
		part.Anchored = true
		part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = false, false, false, false
		return part
	end
	self.folder = Instance.new("Folder")
	self.folder.Name = "SpeedBlur"
	self.dashHolder, self.postHolder = holder("Dashes"), holder("Posts")
	local function strip(parent, width, color)
		local beam = Instance.new("Beam")
		local a, b = Instance.new("Attachment"), Instance.new("Attachment")
		a.Parent, b.Parent = parent, parent
		beam.Attachment0, beam.Attachment1 = a, b
		beam.CurveSize0, beam.CurveSize1 = 0, 0
		beam.Segments = 40 -- the fade is only read at these points
		beam.FaceCamera = false
		beam.LightInfluence = 1
		beam.Color = ColorSequence.new(color)
		beam.Width0, beam.Width1 = width * S, width * S
		beam.Parent = parent
		return { beam = beam, a = a, b = b }
	end
	for z = -HALF, HALF - DASH_EVERY, DASH_EVERY do
		for _, x in LANES do
			local item = strip(self.dashHolder, DASH_WIDTH, Color3.fromRGB(196, 198, 200))
			item.middle = Vector3.new(x, 0.012, z + DASH_EVERY / 2)
			table.insert(self.dashes, item)
		end
	end
	for z = -HALF, HALF - POST_EVERY, POST_EVERY do
		for _, x in { -POST_X, POST_X } do
			-- The colors sit on top of each other, never overlapping, so faint streaks don't mix.
			table.insert(self.posts, {
				middle = Vector3.new(x, 0, z + POST_EVERY / 2),
				strips = { [0.47] = strip(self.postHolder, 0.94, GREY), [1.02] = strip(self.postHolder, 0.16, RED) },
			})
		end
	end
	self.dashHolder.Parent, self.postHolder.Parent = self.folder, self.folder
	self.folder.Parent = workspace
	return self
end

-- A Beam that doesn't face the camera is wide along the attachment's Y (tested in Studio).
local function place(item, middle, along, across, length)
	local turn = CFrame.fromMatrix(Vector3.zero, along, across)
	item.a.CFrame = turn + (middle - along * length / 2) * S
	item.b.CFrame = turn + (middle + along * length / 2) * S
end

function SpeedBlur:update(s)
	local z = s.z - math.cos(s.heading) * AHEAD
	self.dashHolder.Position = Vector3.new(0, 0, math.round(z / DASH_EVERY) * DASH_EVERY) * S
	local postZ = math.round(z / POST_EVERY) * POST_EVERY
	self.postHolder.Position = Vector3.new(0, 0, postZ) * S
	local moved = if self.on then s.speed * Config.Blur.Shutter else 0
	local moveX, moveZ = -math.sin(s.heading) * moved, -math.cos(s.heading) * moved

	-- Dashes: longer along the lane, wider and fainter when the bike crosses it.
	-- shortcut: the ends stay square when crossing at an angle, slant them if it ever shows
	local along, side = math.abs(moveZ), math.abs(moveX)
	if math.abs(along - self.along) + math.abs(side - self.side) > 0.01 then
		self.along, self.side = along, side
		local width = DASH_WIDTH + side
		local fade = look(DASH, along, DASH_WIDTH / width)
		for _, item in self.dashes do
			place(item, item.middle, Vector3.zAxis, Vector3.xAxis, DASH + along)
			item.beam.Width0, item.beam.Width1 = width * S, width * S
			item.beam.Transparency = fade
		end
	end

	-- Posts: a sheet turned to the rider. Only movement across the view spreads it, so far
	-- posts ahead stay sharp and near ones smear out as they pass.
	for _, post in self.posts do
		local toX, toZ = post.middle.X - s.x, post.middle.Z + postZ - s.z
		local away = math.max(math.sqrt(toX * toX + toZ * toZ), 0.01)
		local across = Vector3.new(toZ / away, 0, -toX / away)
		if across.Magnitude < 0.5 then
			across = Vector3.xAxis -- sitting exactly on the post
		end
		local smear = math.abs(across.X * moveX + across.Z * moveZ)
		local fade = look(POST_WIDTH, smear, 1)
		for height, item in post.strips do
			place(item, post.middle + Vector3.yAxis * height, across, Vector3.yAxis, POST_WIDTH + smear)
			item.beam.Transparency = fade
		end
	end
end

function SpeedBlur:destroy()
	self.folder:Destroy()
end

return SpeedBlur
