-- Sunset Wheat Hills: a two lane road through tall grass at golden hour.
-- Same job as HighwayTest and MotionBlur together, for this map.
-- The land comes in pieces of 270 m that fit together in any order, so the hills never repeat the same way.
-- Pieces, grass and pictures are made by the scripts in the vault folder "Sunset Wheat Hills".
local Lighting = game:GetService("Lighting")
local Config = require(script.Parent.BikeConfig)
local MotionBlur = require(script.Parent.MotionBlur)
local Meshes = script.Parent.WheatMeshes

local WheatHills = {}

local S = Config.StudsPerMeter
local V = Vector3.new
local rgb = Color3.fromRGB
local Look = Config.Wheat
local LOOP = 540 -- m. The bike is moved back this far, like on the highway. The land isn't, it just moves along.
local LONG = 270 -- m, one piece of land
local PAVED = 6.3 -- m from the middle to the end of the asphalt
local LANE = 3.7
local tools = MotionBlur.tools
local AWAY = CFrame.new(0, -300, 0)
local TURN = CFrame.Angles(0, math.pi, 0) -- Roblox turned the meshes around when it imported them

WheatHills.start = 5 -- m from the middle: the right shoulder
-- The title screen: where the camera is, and how far it zooms
WheatHills.title = { eye = CFrame.new(V(6.15, 0.78, 2.7) * S) * CFrame.Angles(math.rad(3), math.rad(11), 0), zoom = 70 }
WheatHills.open = true -- no wall in the middle
WheatHills.walls = { -- where the grass starts
	{ x = -6.9, away = 1, tall = 0.4 },
	{ x = 6.9, away = -1, tall = 0.4 },
}
local KINDS = { "Suv", "Sedan", "Semi", "Wagon", "Van", "Hatchback", "Truck", "Coupe", "Minivan", "Compact" }
WheatHills.traffic = {
	lanes = {
		{ x = 1.85, way = 1, mph = Look.Mph, kinds = KINDS },
		{ x = -1.85, way = -1, mph = Look.Mph, kinds = KINDS },
	},
	cars = Look.Cars,
	oncoming = Look.Oncoming,
}

function WheatHills.wrap(s)
	local jumps = math.floor((s.z + LOOP / 2) / LOOP)
	s.z -= jumps * LOOP
	s.lap = (s.lap or 0) - jumps
end

function WheatHills.height()
	return 0
end

-- Trees: { x, m into the piece, height of the ground for each kind of piece }
local SPOTS = {
	L = { { -46, 150, 0.82, 0.62, 0.77 }, { -250, 70, 1.78, 2.77, 6.37 }, { -330, 200, 12.68, 2.53, 14.27 } },
	R = { { 70, 190, 11.37, 3.62, 2.11 }, { 250, 60, 27.42, 13.15, 13.9 }, { 330, 200, 16.2, 26.18, 22.36 } },
}
local TREES = { "rbxassetid://107748698652564", "rbxassetid://121727992900275" }
local WOODS = "rbxassetid://95968348101900"
-- The grass smeared along the road (smear.py): its side, looking over it, and plumes sticking out
local EDGE, TOP, WISP = "rbxassetid://136962846742868", "rbxassetid://123867403925706", "rbxassetid://116218548619070"
local GLOW = "rbxassetid://78654479314482" -- a soft round glow

-- Always the same random number for the same spot on the road
local function chance(n, seed)
	return Random.new(n * 7919 + seed * 104729):NextNumber()
end

-- Which of the 3 pieces comes at place n. Every 3 in a row are all different, and never twice the same.
local function kindAt(n, side)
	local function order(block)
		local first = math.floor(chance(block, side) * 3)
		local step = if chance(block, side + 50) < 0.5 then 1 else 2
		return { first, (first + step) % 3, (first + step * 2) % 3 }
	end
	local block = n // 3
	local list = order(block)
	if list[1] == order(block - 1)[3] then
		list[1], list[2] = list[2], list[1]
	end
	return list[n % 3 + 1]
end

local function part(parent, name, size, cframe, color, material)
	local p = Instance.new("Part")
	p.Name, p.Anchored = name, true
	p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = false, false, false, false
	p.Size, p.CFrame = size * S, CFrame.new(cframe.Position * S) * cframe.Rotation
	p.Color, p.Material = color, material or Enum.Material.SmoothPlastic
	p.Parent = parent
	return p
end

function WheatHills.build()
	local folder = Instance.new("Folder")
	folder.Name = "WheatHills"
	local stage = { folder = folder, asphalt = {}, loop = LOOP, land = 1 }
	for i = -2, 2 do
		local z = i * LOOP
		local road = part(folder, "Road", V(PAVED * 2, 1, LOOP), CFrame.new(0, -0.5, z), Look.Road, Enum.Material.Asphalt)
		road.MaterialVariant = "MotoAsphalt"
		local wear = Instance.new("Texture")
		wear.Face, wear.Texture = Enum.NormalId.Top, "rbxassetid://130969521327811"
		wear.StudsPerTileU, wear.StudsPerTileV = 108 * S, 108 * S
		wear.Parent = road
		table.insert(stage.asphalt, road)
		for side = -1, 1, 2 do -- dirt under the edge of the asphalt, the land leaves a gap there
			part(folder, "Shoulder", V(0.4, 0.4, LOOP), CFrame.new(side * (PAVED + 0.1), -0.27, z), Look.Dirt, Enum.Material.Ground)
		end
		for _, line in { { -LANE, Look.White }, { LANE, Look.White }, { -0.14, Look.Yellow } } do
			part(folder, "Line", V(0.13, 0.01, LOOP), CFrame.new(line[1], 0.003, z), line[2])
		end
	end
	return folder, stage
end

-- Everything that moves or smears
local Blur = {}
Blur.__index = Blur
Blur.shutter = MotionBlur.shutter
WheatHills.Blur = Blur

local AHEAD, BEHIND = 4, 1 -- pieces of land you can see
local GRASS = 2 -- grass stands on this many pieces ahead
local ROWS = { 7.75, 9.4, 11.1, 12.8 } -- m from the middle: the clumps that move in the wind
local CLUMP, CLUMPS = 1.875, 48 -- m between them, how many in a row. Together 90 m, that fits 6 times into LOOP
-- The smeared grass at speed: { from x, y, to x, y, picture }. A slope next to the road, then flat over the tops,
-- and two rows of wisps sticking out of it.
local STREAKS = {
	{ 6.55, -0.08, 7.6, 0.8, EDGE },
	{ 7.6, 0.8, 9.4, 1.08, TOP },
	{ 9.4, 1.08, 13.8, 1.2, TOP },
	{ 8.1, 0.7, 8.3, 1.45, WISP },
	{ 10.6, 0.9, 10.8, 1.65, WISP },
}
local TILE = 27 -- m, one picture along the road
local DASH, DASH_EVERY, DASHES = 3, 12, 40
local POST, POSTS = 6, 36

local function strip(parent, width, color, segments)
	local beam, a, b = Instance.new("Beam"), Instance.new("Attachment"), Instance.new("Attachment")
	a.Parent, b.Parent = parent, parent
	beam.Attachment0, beam.Attachment1 = a, b
	beam.CurveSize0, beam.CurveSize1, beam.Segments = 0, 0, segments
	beam.FaceCamera, beam.LightInfluence = false, 1
	beam.Color = ColorSequence.new(color)
	beam.Width0, beam.Width1 = width * S, width * S
	beam.Parent = parent
	return { beam = beam, a = a, b = b }
end

local function card(parent, picture, wide, tall)
	local p = part(parent, "Tree", V(wide, tall, 0.05), CFrame.identity, Color3.new(1, 1, 1))
	p.Transparency = 1
	for _, face in { Enum.NormalId.Front, Enum.NormalId.Back } do
		local d = Instance.new("Decal")
		d.Face, d.Texture, d.Color3 = face, picture, Look.TreeTint
		d.Parent = p
	end
	return p
end

function Blur.new(stage)
	local self = setmetatable({
		on = true,
		profile = Config.MotionBlur.Start,
		parts = { road = true, lines = true, posts = true, plants = true, bike = true, traffic = true },
		stage = stage, time = 0, level = 1,
		pool = {}, slots = {}, trees = {}, clumps = {}, moving = {}, frames = {}, streaks = {}, dashes = {}, posts = {},
	}, Blur)
	self.folder = Instance.new("Folder")
	self.folder.Name = "WheatLife"
	for _, mesh in Meshes:GetChildren() do
		local kind = mesh.Name:match("^(%a+)_[LR]%d$")
		if kind then
			local list = {}
			for i = 1, if kind == "land" then 3 else 2 do
				local m = mesh:Clone()
				m.Size *= S -- the file is in meters
				m.SurfaceAppearance.Color = if kind == "land" then Look.LandTint else Look.GrassTint
				m.CFrame = AWAY
				m.Parent = self.folder
				list[i] = m
			end
			self.pool[mesh.Name] = list
		end
	end
	self.holder = part(self.folder, "Lines", V(0.1, 0.1, 0.1), CFrame.identity, Look.Yellow)
	self.holder.Transparency = 1
	local random = Random.new(6)
	for side = -1, 1, 2 do
		for _, x in ROWS do
			for i = 0, CLUMPS - 1 do
				local size = random:NextNumber(0.85, 1.15)
				local mesh = Meshes["clump_" .. random:NextInteger(0, 2)]:Clone()
				mesh.Size *= S * size
				mesh.SurfaceAppearance.Color = Look.GrassTint:Lerp(Color3.new(), random:NextNumber(0, 0.2))
				mesh.Parent = self.folder
				table.insert(self.moving, mesh)
				table.insert(self.clumps, {
					i = i, x = side * (x + random:NextNumber(-0.35, 0.35)), off = random:NextNumber(-0.6, 0.6), seed = random:NextNumber(0, 50),
					turn = CFrame.Angles(0, random:NextNumber(-0.35, 0.35), 0), offset = CFrame.new(mesh:GetAttribute("Offset") * S * size) * TURN,
				})
			end
		end
		for _, row in STREAKS do
			local from, to = V(side * row[1], row[2], 0), V(side * row[3], row[4], 0)
			local item = strip(self.holder, (to - from).Magnitude, Look.StreakTint, 40)
			item.middle, item.across = (from + to) / 2, (from - to).Unit -- a Beam puts the top of the picture at the bottom
			local beam = item.beam
			beam.Texture, beam.TextureMode, beam.TextureLength, beam.TextureSpeed = row[5], Enum.TextureMode.Static, TILE * S, 0
			beam.LightInfluence, beam.Brightness, beam.Transparency = 0, Look.StreakLight, NumberSequence.new(1)
			table.insert(self.streaks, item)
		end
		for _, y in { 0.72, 1.12 } do
			part(self.folder, "Wire", V(0.018, 0.018, LOOP), CFrame.new(side * 10.2, y, 0), Look.Wire)
		end
	end
	for i = 0, DASHES - 1 do
		local item = strip(self.holder, 0.13, Look.Yellow, 20)
		item.i = i
		table.insert(self.dashes, item)
	end
	for i = 0, POSTS - 1 do
		for side = -1, 1, 2 do
			local item = strip(self.holder, 1.4, Look.Wood, 12)
			item.i, item.x = i, side * 10.2
			table.insert(self.posts, item)
		end
	end
	-- Every picture has to be on screen once, or it only loads when you first need it.
	self.warm = part(self.folder, "Warm", V(0.1, 0.1, 0.1), CFrame.new(0, -0.7, 0), Look.Yellow)
	for _, id in { EDGE, TOP, WISP, TREES[1], TREES[2], WOODS } do
		local d = Instance.new("Decal")
		d.Face, d.Texture = Enum.NormalId.Top, id
		d.Parent = self.warm
	end
	self.warmRoad = {}
	for _, name in tools.asphalt do
		local p = part(self.folder, "Warm", V(0.1, 0.1, 0.1), CFrame.new(0, -0.7, 0), Look.Road, Enum.Material.Asphalt)
		p.MaterialVariant = name
		table.insert(self.warmRoad, p)
	end
	self:lens()
	self.folder.Parent = workspace
	return self
end

-- Lens glare: a soft glow over the sun, and faint spots on the line from the sun through the middle of the view.
local GHOSTS = { { 0.45, 0.05, rgb(255, 190, 110) }, { 0.8, 0.1, rgb(255, 150, 120) }, { 1.25, 0.06, rgb(190, 220, 200) }, { 1.5, 0.17, rgb(255, 170, 110) }, { 1.9, 0.09, rgb(255, 130, 140) } }
function Blur:lens()
	self.gui = Instance.new("ScreenGui")
	self.gui.Name, self.gui.DisplayOrder, self.gui.ScreenInsets, self.gui.ResetOnSpawn = "SunGlare", -11, Enum.ScreenInsets.None, false
	local function dot(size, color, clear)
		local i = Instance.new("ImageLabel")
		i.AnchorPoint, i.BackgroundTransparency, i.SizeConstraint = Vector2.new(0.5, 0.5), 1, Enum.SizeConstraint.RelativeYY
		i.Size, i.Image, i.ImageColor3, i.ImageTransparency = UDim2.fromScale(size, size), GLOW, color, 1
		i.Parent = self.gui
		return { image = i, clear = clear }
	end
	self.glows = { dot(1.7, rgb(255, 170, 80), 0.72), dot(0.55, rgb(255, 214, 150), 0.5), dot(0.15, rgb(255, 250, 232), 0) }
	self.ghosts = {}
	for _, g in GHOSTS do
		local one = dot(g[2], g[3], 0.84)
		one.along = g[1]
		table.insert(self.ghosts, one)
	end
	self.gui.Parent = game:GetService("Players").LocalPlayer:WaitForChild("PlayerGui")
end

-- Is a car or truck in front of the sun? Every car counts as a box.
local TALL = { Semi = 4.1, Truck = 3.4, Van = 2.6, Suv = 1.8, Minivan = 1.7 } -- m
function Blur:covered(eye, sun)
	for _, car in self.cars or {} do
		if car.placed and car.z < eye.Z + car.half and eye.Z - car.z < 60 then
			local near, far = 0, math.huge
			local low = V(car.x - car.wide / 2, 0, car.z - car.half)
			local high = V(car.x + car.wide / 2, TALL[car.kind] or 1.45, car.z + car.half)
			for _, axis in { "X", "Y", "Z" } do
				local a, b = (low[axis] - eye[axis]) / sun[axis], (high[axis] - eye[axis]) / sun[axis]
				near, far = math.max(near, math.min(a, b)), math.min(far, math.max(a, b))
			end
			if near < far then
				return true
			end
		end
	end
	return false
end

function Blur:glare(dt)
	local camera = workspace.CurrentCamera
	local view = camera.ViewportSize
	local sun = Lighting:GetSunDirection()
	local spot = camera:WorldToViewportPoint(camera.CFrame.Position + sun * 1000)
	local x, y = spot.X / view.X, spot.Y / view.Y
	local out = math.max(math.abs(x - 0.5), math.abs(y - 0.5)) - 0.5 -- above 0 = outside the picture
	local open = if self:covered(camera.CFrame.Position / S, sun) then 0 else 1
	self.sunny = math.clamp(open, (self.sunny or 1) - dt * 12, (self.sunny or 1) + dt * 12) -- fades in about 0.1 s
	local shown = if spot.Z > 0 then math.clamp(1 - out / 0.25, 0, 1) * Look.Glare * self.sunny else 0
	self.gui.Enabled = shown > 0.01
	if shown <= 0.01 then
		return
	end
	for _, one in self.glows do
		one.image.Position, one.image.ImageTransparency = UDim2.fromScale(x, y), 1 - (1 - one.clear) * shown
	end
	for _, one in self.ghosts do
		one.image.Position = UDim2.fromScale(x + (0.5 - x) * one.along, y + (0.5 - y) * one.along)
		one.image.ImageTransparency = 1 - (1 - one.clear) * shown
	end
end

-- Puts the right pieces of land, grass and trees around the bike.
function Blur:lay(n, lap)
	self.n, self.lap = n, lap
	local used = {}
	local function put(name, z)
		local i = (used[name] or 0) + 1
		used[name] = i
		local m = self.pool[name][i]
		if m then
			m.CFrame = CFrame.new((m:GetAttribute("Offset") + V(0, 0, z)) * S) * TURN
		end
	end
	local trees = 0
	local function tree(picture, wide, tall, at, turn)
		trees += 1
		local t = self.trees[trees]
		if not t then
			t = { part = card(self.folder, picture, wide, tall) }
			self.trees[trees] = t
		end
		if t.picture ~= picture then
			t.picture = picture
			for _, d in t.part:GetChildren() do
				d.Texture = picture
			end
		end
		t.part.Size = V(wide, tall, 0.05) * S
		t.at, t.faces = at + V(0, tall / 2 - 0.3, 0), turn == nil
		t.part.CFrame = CFrame.new(t.at * S) * CFrame.Angles(0, turn or 0, 0)
	end
	for p = n - BEHIND, n + AHEAD do
		local z = lap * LOOP - p * LONG
		for side, letter in { "L", "R" } do
			local kind = kindAt(p, side)
			put(`land_{letter}{kind}`, z)
			if p <= n + GRASS then
				put(`near_{letter}{kind}`, z)
				put(`mid_{letter}{kind}`, z)
			end
			for i, spot in SPOTS[letter] do
				local luck, size = chance(p, side * 10 + i), 0.8 + 0.5 * chance(p, side * 10 + i + 5)
				local at = V(spot[1], spot[3 + kind], z - spot[2])
				if i == 1 and luck < (if side == 1 then 0.4 else 0.2) then
					tree(TREES[1 + math.floor(luck * 100) % 2], 13 * size, 13 * size, at)
				elseif i > 1 and luck < (if side == 1 then 0.75 else 0.35) then
					tree(WOODS, 110, 13.75 * size, at - V(0, 1.5, 0), (if side == 1 then -1 else 1) * (math.pi / 2 - 0.6 + 0.5 * luck))
				end
			end
		end
	end
	for name, list in self.pool do
		for i = (used[name] or 0) + 1, #list do
			list[i].CFrame = AWAY
		end
	end
	for i = trees + 1, #self.trees do
		self.trees[i].at = nil
		self.trees[i].part.CFrame = AWAY
	end
end

-- s: bike state. eye: camera in meters. dt: seconds since the last frame.
function Blur:update(s, eye, dt)
	self.time += dt
	local lap = s.lap or 0
	local n = math.floor((lap * LOOP - s.z) / LONG)
	if n ~= self.n or lap ~= self.lap then
		self:lay(n, lap)
	end
	for _, t in self.trees do
		if t.at and t.faces then
			t.part.CFrame = CFrame.new(t.at * S) * CFrame.Angles(0, math.atan2(eye.X - t.at.X, eye.Z - t.at.Z) + math.pi, 0)
		end
	end
	self.warm.Position = V(s.x, -0.6, s.z - 12) * S
	for _, p in self.warmRoad do
		p.Position = self.warm.Position
	end

	local forward = math.abs(s.speed * math.cos(s.heading))
	local level = tools.pick(tools.along, forward * self:shutter("road"), self.level)
	if level ~= self.level then
		self.level = level
		for _, road in self.stage.asphalt do
			road.MaterialVariant = tools.asphalt[level]
		end
	end
	self:wind(s, forward * self:shutter("plants"))
	self:lines(s, eye, forward)
	self:glare(dt)
end

-- The clumps beside the road lean with gusts that roll through them. When they rush past, smeared pictures take over.
function Blur:wind(s, smear)
	local streak = math.clamp((smear - 0.12) / 0.3, 0, 1)
	if math.abs(streak - (self.streak or -1)) > 0.01 then
		self.streak = streak
		for _, one in self.streaks do
			one.beam.Transparency = NumberSequence.new(1 - streak)
		end
	end
	local z = math.round((s.z - 200) / TILE) * TILE -- whole pictures, so they stay where they are
	if z ~= self.streakZ then
		self.streakZ = z
		for _, one in self.streaks do
			tools.place(one, one.middle + V(0, 0, z), Vector3.zAxis, one.across, LOOP)
		end
	end
	local hide = streak == 1
	if hide ~= self.hidden then
		self.hidden = hide
		for _, mesh in self.moving do
			mesh.Transparency = if hide then 1 else 0
		end
	end
	if hide then
		return
	end
	local t, long = self.time, CLUMP * CLUMPS
	local from = s.z + 9 -- a little behind you
	local noise = math.noise
	local lap = (s.lap or 0) * LOOP -- so the wind doesn't jump when the bike is moved back
	for i, c in self.clumps do
		local at = from - (from + c.i * CLUMP) % long
		local gust = noise((at - lap) * 0.045 + c.x * 0.03, c.x * 0.09 - t * 0.55, t * 0.12)
		local lean = Look.Lean + Look.Gust * gust + 0.022 * math.sin(t * 5.2 + c.seed)
		self.frames[i] = CFrame.new(c.x * S, 0.02 * S, (at + c.off) * S) * CFrame.Angles(0, 0, -lean) * c.turn * c.offset
	end
	workspace:BulkMoveTo(self.moving, self.frames, Enum.BulkMoveMode.FireCFrameChanged)
end

function Blur:lines(s, eye, forward)
	local smear = forward * self:shutter("lines")
	local first = math.floor((s.z + 24) / DASH_EVERY)
	if first ~= self.first or math.abs(smear - (self.dashSmear or -1)) > 0.01 then
		self.first, self.dashSmear = first, smear
		local fade = tools.look(DASH, smear, 1)
		for _, item in self.dashes do
			tools.place(item, V(0.14, 0.012, (first - item.i) * DASH_EVERY), Vector3.zAxis, Vector3.xAxis, DASH + smear)
			item.beam.Transparency = fade
		end
	end
	smear = forward * self:shutter("posts")
	local start = math.floor((s.z + 12) / POST)
	for _, item in self.posts do
		local at = V(item.x, 0.62, (start - item.i) * POST)
		local x, z = at.X - eye.X, at.Z - eye.Z
		local away = math.sqrt(x * x + z * z)
		local across = V(-z / away, 0, x / away)
		local slide = smear * math.abs(across.Z)
		tools.place(item, at, across, Vector3.yAxis, 0.11 + slide)
		item.beam.Transparency = tools.look(0.11, slide, 1)
	end
end

function Blur:destroy()
	self.folder:Destroy()
	self.gui:Destroy()
end

return WheatHills
