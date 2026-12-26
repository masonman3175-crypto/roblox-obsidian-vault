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
	{ x = -6.9, away = 1, tall = 0.4, soft = true },
	{ x = 6.9, away = -1, tall = 0.4, soft = true },
}
local KINDS = { "Suv", "Sedan", "Semi", "Wagon", "Van", "Hatchback", "Truck", "Coupe", "Minivan", "Compact" }
WheatHills.traffic = {
	lanes = {
		{ x = 1.85, way = 1, mph = Look.Slow, kinds = KINDS },
		{ x = -1.85, way = 1, mph = Look.Quick, kinds = KINDS },
	},
	cars = Look.Cars,
	oncoming = Look.Oncoming,
	sun = { left = math.rad(17), up = math.rad(6.5), dark = Look.CarShadow }, -- where it stands, for the long shadows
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
	L = { { -40, 132, 0.55, 0.49, 0.51 }, { -250, 70, 1.78, 2.77, 6.37 }, { -330, 200, 12.68, 2.53, 14.27 }, { -105, 35, 2.87, 1.73, 2.44 } },
	R = { { 70, 190, 11.37, 3.62, 2.11 }, { 250, 60, 27.42, 13.15, 13.9 }, { 330, 200, 16.2, 26.18, 22.36 }, { 125, 90, 21.1, 13.14, 3.32 } },
}
local TREES = { "rbxassetid://107748698652564", "rbxassetid://121727992900275" }
local WOODS = "rbxassetid://95968348101900"
-- The plants beside the road as a camera sees them at speed, and the shadow they throw over the shoulder (smear.py)
local SMEARED = {
	low = { "rbxassetid://73412801419859", "rbxassetid://109861807138622", "rbxassetid://71602466649599", "rbxassetid://120717931236698" },
	tall = { "rbxassetid://115698817646918", "rbxassetid://128727956793453", "rbxassetid://119440099854295", "rbxassetid://99347665822907" },
	shadow = { "rbxassetid://118046606864930", "rbxassetid://99317471056687", "rbxassetid://75121822443716" },
}
local SMEARS = { low = { 0.25, 0.6, 1.1, 1.8 }, tall = { 0.25, 0.6, 1.1, 1.8 }, shadow = { 0.08, 0.5, 1.6 } } -- m, how far each picture is smeared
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

-- The soil beside the asphalt follows the ditch: { m from the asphalt, height }, and the color from there to the next. Darker between the stalks.
local SOIL = {
	{ 0, -0.035, rgb(126, 110, 97) }, { 0.7, -0.05, rgb(118, 100, 84) }, { 1.8, -0.145, rgb(84, 68, 54) }, { 2.8, -0.2, rgb(70, 56, 44) },
	{ 3.8, -0.145, rgb(70, 56, 44) }, { 5.3, -0.04, rgb(80, 64, 48) }, { 8, -0.03 },
}
local SOILS = { "MotoGrass", "MotoGrass", "MotoGrass2", "MotoGrass3" } -- sharp, then smeared like the asphalt

function WheatHills.build()
	local folder = Instance.new("Folder")
	folder.Name = "WheatHills"
	local stage = { folder = folder, asphalt = {}, soil = {}, loop = LOOP, land = 1 }
	for i = -2, 2 do
		local z = i * LOOP
		local road = part(folder, "Road", V(PAVED * 2, 1, LOOP), CFrame.new(0, -0.5, z), Look.Road, Enum.Material.Asphalt)
		road.MaterialVariant = "MotoAsphalt"
		local wear = Instance.new("Texture")
		wear.Face, wear.Texture = Enum.NormalId.Top, "rbxassetid://130969521327811"
		wear.StudsPerTileU, wear.StudsPerTileV = 108 * S, 108 * S
		wear.Parent = road
		table.insert(stage.asphalt, road)
		for side = -1, 1, 2 do
			for k = 1, #SOIL - 1 do
				local a, b = V(SOIL[k][1], SOIL[k][2] + 0.025, 0), V(SOIL[k + 1][1], SOIL[k + 1][2] + 0.025, 0)
				local tilt = CFrame.Angles(0, 0, side * math.atan2(b.Y - a.Y, b.X - a.X))
				local middle = (a + b) / 2
				local soil = part(folder, "Soil", V((b - a).Magnitude, 0.1, LOOP), CFrame.new(side * (PAVED + middle.X), middle.Y, z) * tilt * CFrame.new(0, -0.05, 0), SOIL[k][3], Enum.Material.Ground)
				soil.MaterialVariant = SOILS[1]
				table.insert(stage.soil, { part = soil, sharp = SOIL[k][3], smeared = SOIL[k][3]:Lerp(rgb(48, 46, 46), 0.45) })
			end
		end
		for _, line in { { -LANE, Look.Yellow }, { LANE, Look.White } } do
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
-- The plants that move in the wind: { m from the asphalt, which meshes }. Each stands on the ground at its own row.
local ROWS = { { 0.65, "verge", 1 }, { 1.25, "verge", 2 }, { 2, "verge", 3 }, { 2.9, "crop", 4 }, { 4.2, "crop", 5 } }
local CLUMP, CLUMPS = 1.875, 48 -- m between them, how many in a row. Together 90 m, that fits 6 times into LOOP
-- The same plants smeared, for speed: { m from the asphalt, height of the ground, picture, length of one picture, shift along the road, shade }.
-- None further than 4.1 m: there the pictures of the standing field begin, and those would stick out in front.
-- The lengths all fit into LOOP and differ, so you never see the same pattern twice.
local TALL_AS = 1.6 -- m
local STREAKS = {
	{ 0.8, -0.12, "low", 27, 0, 1 },
	{ 1.4, -0.17, "low", 22.5, 9, 0.95 },
	{ 2.1, -0.24, "tall", 30, 4, 0.9 },
	{ 2.8, -0.27, "tall", 27, 13, 0.94 },
	{ 3.5, -0.24, "tall", 22.5, 6, 0.97 },
	{ 4.1, -0.18, "tall", 30, 17, 1 },
}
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
		pool = {}, slots = {}, trees = {}, clumps = {}, moving = {}, frames = {}, streaks = {}, wires = {}, dashes = {}, posts = {},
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
	-- Roblox draws see-through things in order of how far their middle is. So the first length is centered on you,
	-- or the grass behind it would be drawn over it. part 1 continues where part 0 ends.
	local function smeared(from, to, name, tile, shift, piece)
		local item = strip(self.holder, (to - from).Magnitude, Color3.new(1, 1, 1), 40)
		item.middle, item.across = (from + to) / 2, (from - to).Unit -- a Beam puts the top of the picture at the bottom
		item.name, item.tile, item.shift, item.level = name, tile, shift, 1
		item.long = math.round(300 / tile) * tile
		item.ahead = piece * item.long
		local beam = item.beam
		beam.Texture, beam.TextureMode, beam.TextureLength, beam.TextureSpeed = SMEARED[name][1], Enum.TextureMode.Static, tile * S, 0
		beam.LightInfluence = 0
		table.insert(self.streaks, item)
		return item
	end
	for side = -1, 1, 2 do
		local letter = if side == 1 then "R" else "L"
		for _, row in ROWS do
			for i = 0, CLUMPS - 1 do
				local size = random:NextNumber(0.9, 1.12)
				local mesh = Meshes[`{row[2]}_{letter}{row[3]}_{random:NextInteger(0, 1)}`]:Clone()
				mesh.Size *= S * size
				mesh.SurfaceAppearance.Color = Look.GrassTint:Lerp(Color3.new(), random:NextInteger(0, 2) * 0.09)
				mesh.Parent = self.folder
				table.insert(self.moving, mesh)
				table.insert(self.clumps, {
					i = i, x = side * (PAVED + row[1] + random:NextNumber(-0.08, 0.12)), off = random:NextNumber(-0.5, 0.5), seed = random:NextNumber(0, 50),
					goes = random:NextNumber(0.45, 1), -- how far the smeared ones have come in when this one goes
					offset = CFrame.new(mesh:GetAttribute("Offset") * S * size) * TURN,
				})
			end
		end
		for _, row in STREAKS do
			local x = side * (PAVED + row[1])
			local tint = Look.StreakTint
			for piece = 0, 1 do
				local item = smeared(V(x, row[2], 0), V(x, row[2] + TALL_AS, 0), row[3], row[4], row[5] + side * 3, piece)
				item.beam.Color, item.beam.Brightness = ColorSequence.new(Color3.new(tint.R * row[6], tint.G * row[6], tint.B * row[6])), Look.StreakLight
				item.beam.Transparency, item.beam.Enabled = NumberSequence.new(1), false
				item.beam.ZOffset = 2 -- studs closer to you, for the few that still stick out
				item.plants = true
			end
		end
		for _, y in { 0.72, 1.12 } do
			table.insert(self.wires, part(self.folder, "Wire", V(0.011, 0.011, LOOP), CFrame.new(side * 10.2, y, 0), Look.Wire))
		end
	end
	-- The sun is low on the left, so the plants there throw a shadow over the shoulder.
	smeared(V(-PAVED - 0.6, 0.008, 0), V(-PAVED + 3, 0.008, 0), "shadow", 27, 0, 0).beam.Transparency = NumberSequence.new(1 - Look.ShadowDark)
	-- And it shines off the asphalt in front of you.
	self.sheen = strip(self.holder, 6, Look.Sheen, 20)
	self.sheen.beam.Texture, self.sheen.beam.TextureMode, self.sheen.beam.TextureLength, self.sheen.beam.TextureSpeed = GLOW, Enum.TextureMode.Stretch, 1, 0
	self.sheen.beam.LightEmission, self.sheen.beam.LightInfluence = 1, 0
	for i = 0, DASHES - 1 do
		local item = strip(self.holder, 0.13, Look.White, 20)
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
	for _, list in { SMEARED.low, SMEARED.tall, SMEARED.shadow, TREES, { WOODS } } do
		for _, id in list do
			local d = Instance.new("Decal")
			d.Face, d.Texture = Enum.NormalId.Top, id
			d.Parent = self.warm
		end
	end
	self.warmRoad = {}
	for _, name in tools.asphalt do
		local p = part(self.folder, "Warm", V(0.1, 0.1, 0.1), CFrame.new(0, -0.7, 0), Look.Road, Enum.Material.Asphalt)
		p.MaterialVariant = name
		table.insert(self.warmRoad, p)
	end
	for _, name in SOILS do
		local p = part(self.folder, "Warm", V(0.1, 0.1, 0.1), CFrame.new(0, -0.7, 0), Look.Road, Enum.Material.Ground)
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
	self.glows = { dot(1.7, rgb(255, 170, 80), 0.72), dot(0.55, rgb(255, 214, 150), 0.5), dot(0.09, rgb(255, 250, 232), 0) }
	self.ghosts = {}
	for _, g in GHOSTS do
		local one = dot(g[2], g[3], 0.9)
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

-- Called last, when the camera of this frame is where it stays.
function Blur:glare(dt)
	local camera = workspace.CurrentCamera
	local view = camera.ViewportSize
	local sun = Lighting:GetSunDirection()
	local spot = camera:WorldToViewportPoint(camera.CFrame.Position + sun * 1000)
	local x, y = spot.X / view.X, spot.Y / view.Y
	local out = math.max(math.abs(x - 0.5), math.abs(y - 0.5)) - 0.5 -- above 0 = outside the picture
	local open = if self:covered(camera.CFrame.Position / S, sun) then 0 else 1
	self.sunny = math.clamp(open, (self.sunny or 1) - dt * 12, (self.sunny or 1) + dt * 12) -- fades in about 0.1 s
	local eye = camera.CFrame.Position / S
	local flat = V(sun.X, 0, sun.Z).Unit
	tools.place(self.sheen, V(eye.X, 0.016, eye.Z) + flat * 17, flat, flat:Cross(Vector3.yAxis), 32)
	self.sheen.beam.Transparency = NumberSequence.new(1 - Look.SheenOn * self.sunny)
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
			end
			for i, spot in SPOTS[letter] do
				local luck, size = chance(p, side * 10 + i), 0.8 + 0.5 * chance(p, side * 10 + i + 5)
				local at = V(spot[1], spot[3 + kind], z - spot[2])
				local opening = p == 0 and side == 1 -- the first view of a ride always has a tree on the left, and woods behind it
				if i == 1 and (opening or luck < (if side == 1 then 0.55 else 0.3)) then
					tree(TREES[1 + math.floor(luck * 100) % 2], 13 * size, 13 * size, at)
				elseif i == 4 and luck < 0.4 then
					tree(TREES[1 + math.floor(luck * 100) % 2], 11 * size, 11 * size, at)
				elseif (i == 2 or i == 3) and (opening or luck < (if side == 1 then 0.75 else 0.35)) then
					if at.Y < 4 then -- the row of trees is long and flat, on a hill its end would float
						tree(WOODS, 110, 13.75 * size, at - V(0, 1.5, 0), (if side == 1 then -1 else 1) * (math.pi / 2 - 0.6 + 0.5 * luck))
					else
						tree(TREES[1 + math.floor(luck * 100) % 2], 13 * size, 13 * size, at)
					end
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
		for _, soil in self.stage.soil do
			soil.part.MaterialVariant = SOILS[level]
			soil.part.Color = if level > 2 then soil.smeared else soil.sharp -- the smeared pictures are redder
		end
	end
	self:wind(s, forward * self:shutter("plants"))
	self:lines(s, eye, forward)
end

-- The plants beside the road lean with gusts that roll through them. When they rush past, one after the other
-- makes room for smeared pictures of the same plants.
function Blur:wind(s, smear)
	local streak = math.clamp((smear - 0.1) / 0.2, 0, 1)
	if streak ~= self.streak and (streak == 0 or streak == 1 or math.abs(streak - (self.streak or -1)) > 0.01) then
		self.streak = streak
		local soft = NumberSequence.new(1 - math.min(1, streak * 1.6)) -- they are there before the last real ones go
		for _, one in self.streaks do
			if one.plants then
				one.beam.Transparency, one.beam.Enabled = soft, streak > 0
			end
		end
		for i, c in self.clumps do
			local gone = streak >= c.goes
			if gone ~= c.gone then
				c.gone = gone
				self.moving[i].Transparency = if gone then 1 else 0
			end
		end
	end
	for _, one in self.streaks do
		local level = tools.pick(SMEARS[one.name], smear, one.level)
		if level ~= one.level then
			one.level = level
			one.beam.Texture = SMEARED[one.name][level]
		end
		local z = math.round(s.z / one.tile) * one.tile + one.shift - one.ahead -- whole pictures, so they stay where they are
		if z ~= one.z then
			one.z = z
			tools.place(one, one.middle + V(0, 0, z), Vector3.zAxis, one.across, one.long)
		end
	end
	for _, wire in self.wires do
		wire.Position = V(wire.Position.X / S, wire.Position.Y / S, s.z - 200) * S
	end
	if self.streak == 1 then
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
		self.frames[i] = CFrame.new(c.x * S, 0, (at + c.off) * S) * CFrame.Angles(0, 0, -lean) * c.offset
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
			tools.place(item, V(0, 0.012, (first - item.i) * DASH_EVERY), Vector3.zAxis, Vector3.xAxis, DASH + smear)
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
		local own = (start - item.i) % (LOOP / POST) + item.x -- every post is a bit different, and stays that way
		local tilt = 0.05 * math.sin(own * 7.3)
		at += V(0, 0.07 * math.sin(own * 4.1), 0)
		tools.place(item, at, (across - Vector3.yAxis * tilt).Unit, (Vector3.yAxis + across * tilt).Unit, 0.11 + slide)
		item.beam.Transparency = tools.look(0.11, slide, 1)
	end
end

function Blur:destroy()
	self.folder:Destroy()
	self.gui:Destroy()
end

return WheatHills
