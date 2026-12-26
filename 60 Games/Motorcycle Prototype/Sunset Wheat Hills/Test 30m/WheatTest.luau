-- A test of the new Wheat Hills: modeled wheat, a crumbled road edge, new asphalt, new sky. Only in Studio.
-- Made from WheatHills, which is still the real map. One stretch of 30 m that repeats without a seam.
-- The meshes and pictures are made by the scripts in the vault folder "Sunset Wheat Hills/Test 30m".
local Lighting = game:GetService("Lighting")
local Config = require(script.Parent.BikeConfig)
local MotionBlur = require(script.Parent.MotionBlur)
local Meshes = script.Parent.StretchMeshes

local WheatTest = {}

local S = Config.StudsPerMeter
local V = Vector3.new
local rgb = Color3.fromRGB
local Look = setmetatable({
	SheenOn = 0, -- the asphalt shines by itself now
	ShadowDark = 0, -- the wheat throws its own shadow now
	WheatTint = Color3.new(1, 0.92, 0.8), -- lower = darker
	CropTint = Color3.new(1, 0.92, 0.8),
	EdgeTint = Color3.new(0.85, 0.83, 0.8), -- dirt and stones beside the road
	FastTint = Color3.new(1.25, 1.12, 0.98), -- the same, smeared at speed. It has no little stones that catch the sun, so brighter
	Wire = rgb(48, 41, 36),
	StreakTint = Color3.new(1, 0.9, 0.72), -- the smeared wheat at speed
}, { __index = Config.Wheat })
local LOOP = 540 -- m. The bike is moved back this far, like on the highway. The land isn't, it just moves along.
local LONG = 270 -- m, one piece of land
local PAVED = 6.3 -- m from the middle to the end of the asphalt
local LANE = 3.7
local tools = MotionBlur.tools
local AWAY = CFrame.new(0, -300, 0)
local TURN = CFrame.Angles(0, math.pi, 0) -- Roblox turned the meshes around when it imported them

WheatTest.start = 5 -- m from the middle: the right shoulder
-- The title screen: where the camera is, and how far it zooms
WheatTest.title = { eye = CFrame.new(V(6.15, 0.78, 2.7) * S) * CFrame.Angles(math.rad(3), math.rad(11), 0), zoom = 70 }
WheatTest.open = true -- no wall in the middle
WheatTest.walls = { -- where the grass starts
	{ x = -6.9, away = 1, tall = 0.4 },
	{ x = 6.9, away = -1, tall = 0.4 },
}
local KINDS = { "Suv", "Sedan", "Semi", "Wagon", "Van", "Hatchback", "Truck", "Coupe", "Minivan", "Compact" }
WheatTest.traffic = {
	lanes = {
		{ x = 1.85, way = 1, mph = Look.Mph, kinds = KINDS },
		{ x = -1.85, way = -1, mph = Look.Mph, kinds = KINDS },
	},
	cars = Look.Cars,
	oncoming = Look.Oncoming,
	sun = { left = math.rad(17), up = math.rad(6.5), dark = Look.CarShadow }, -- where it stands, for the long shadows
}

function WheatTest.wrap(s)
	local jumps = math.floor((s.z + LOOP / 2) / LOOP)
	s.z -= jumps * LOOP
	s.lap = (s.lap or 0) - jumps
end

function WheatTest.height()
	return 0
end

-- Trees: { x, m into the piece, height of the ground for each kind of piece }
local SPOTS = {
	L = { { -40, 132, 0.4, 0.4, 0.4 }, { -250, 70, 2.48, 3.47, 7.07 }, { -330, 200, 13.38, 3.23, 14.97 }, { -105, 35, 2.87, 2.07, 2.58 } },
	R = { { 70, 190, 7.36, 4, 3.36 }, { 250, 60, 28.12, 13.85, 14.6 }, { 330, 200, 16.9, 26.88, 23.06 }, { 125, 90, 21.91, 13.88, 3.79 } },
}
local TREES = { "rbxassetid://107748698652564", "rbxassetid://121727992900275" }
local WOODS = "rbxassetid://95968348101900"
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

local ROADS = { "WheatRoad0", "WheatRoad1", "WheatRoad2", "WheatRoad3", "WheatRoad4" } -- sharp, then smeared
local BORDERS = { 0.15, 0.37, 0.75, 1.27 } -- m the road moves while the shutter is open. At "aggressive": 20, 50, 100, 170 mph
local EDGE = 6.06 -- m from the middle: here the crumbled edge takes over
local PAINT = "rbxassetid://138383783395201"

local function picture(p, id, wide, long, color)
	local t = Instance.new("Texture")
	t.Face, t.Texture, t.Color3 = Enum.NormalId.Top, id, color or Color3.new(1, 1, 1)
	t.StudsPerTileU, t.StudsPerTileV = wide * S, long * S
	t.Parent = p
	return t
end

function WheatTest.build()
	local folder = Instance.new("Folder")
	folder.Name = "WheatTest"
	local stage = { folder = folder, asphalt = {}, loop = LOOP, land = 1 }
	for i = -2, 2 do
		local z = i * LOOP
		local road = part(folder, "Road", V(EDGE * 2, 1, LOOP), CFrame.new(0, -0.5, z), Look.Road, Enum.Material.Asphalt)
		road.MaterialVariant = ROADS[1]
		picture(road, "rbxassetid://118788433171071", 12.6, 30).OffsetStudsU = 0.24 * S -- repairs, cracks, oil, dust
		table.insert(stage.asphalt, road)
		for _, line in { { -LANE, Look.White }, { LANE, Look.White }, { -0.14, Look.Yellow } } do
			local paint = part(folder, "Line", V(0.17, 0.01, LOOP), CFrame.new(line[1], 0.003, z), line[2])
			paint.Transparency = 1
			picture(paint, PAINT, 0.17, 15, line[2])
		end
	end
	return folder, stage
end

-- Everything that moves or smears
local Blur = {}
Blur.__index = Blur
Blur.shutter = MotionBlur.shutter
WheatTest.Blur = Blur

local AHEAD, BEHIND = 4, 1 -- pieces of land you can see
local TILE, NEAR, FAR = 30, 3, 9 -- m, how many with every plant, and how many simple ones after that. FAR has to fit into LOOP / TILE
local SMEARED = { "rbxassetid://126645057916481", "rbxassetid://116349533373836", "rbxassetid://114980643317086" } -- the wheat from the side, 10 m long. Turned 90 degrees: a Beam runs along the picture's height
local SMEARS = { 0.35, 1, 2.4 } -- m, how far each is smeared
local LONG_AS, TALL_AS = 10, 1.6 -- m, the size of those pictures
local STREAKS = { { 1.4, -0.31, 0.8 }, { 2.4, -0.23, 0.6 }, { 4, -0.14, 0.5 }, { 7, -0.04, 0.4 } } -- m from the asphalt, height of the ground, how solid
local SWAY = 45 -- m. Wheat closer than this moves in the wind
local FRONT, DEEP = 1.25, 0.8 -- m from the asphalt to the first plants, and to the middle of a piece
local POST_X = PAVED + 1.3
local POST_FEET = { R = { -0.135, -0.123, -0.127, -0.139, -0.14 }, L = { -0.129, -0.126, -0.13, -0.143, -0.139 } }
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
		pool = {}, slots = {}, trees = {}, near = {}, far = {}, streaks = {}, wires = {}, dashes = {}, posts = {},
	}, Blur)
	self.folder = Instance.new("Folder")
	self.folder.Name = "WheatLife"
	for _, mesh in Meshes:GetChildren() do
		local kind = mesh.Name:match("^(%a+)_[LR]%d$")
		if kind == "land" then
			local list = {}
			for i = 1, 3 do
				local m = mesh:Clone()
				m.Size *= S -- the file is in meters
				m.SurfaceAppearance.Color = Look.LandTint
				m.CFrame = AWAY
				m.Parent = self.folder
				list[i] = m
			end
			self.pool[mesh.Name] = list
		end
	end
	self.holder = part(self.folder, "Lines", V(0.1, 0.1, 0.1), CFrame.identity, Look.Yellow)
	self.holder.Transparency = 1
	for slot = 0, NEAR - 1 do
		self.near[slot] = self:tile(true)
	end
	for slot = 0, FAR - 1 do
		self.far[slot] = self:tile(false)
	end
	-- The wheat smeared, for speed. Roblox draws see-through things in order of how far their middle is, so one length is
	-- centered on you and the other continues where it ends.
	for side = -1, 1, 2 do
		for i, row in STREAKS do
			for piece = 0, 1 do
				local item = strip(self.holder, TALL_AS, Color3.new(1, 1, 1), 40)
				item.middle = V(side * (PAVED + row[1]), row[2] + TALL_AS / 2, 0)
				item.shift, item.solid, item.level, item.ahead = i * 3.7 + side * 1.3, row[3], 1, piece * 300
				local beam = item.beam
				beam.Texture, beam.TextureMode, beam.TextureLength, beam.TextureSpeed = SMEARED[1], Enum.TextureMode.Static, LONG_AS * S, 0
				beam.Color, beam.LightInfluence, beam.ZOffset, beam.Enabled = ColorSequence.new(Look.StreakTint), 0, 1, false
				table.insert(self.streaks, item)
			end
		end
	end
	for side = -1, 1, 2 do
		for _, y in { 0.62, 1.02 } do
			table.insert(self.wires, part(self.folder, "Wire", V(0.011, 0.011, LOOP), CFrame.new(side * POST_X, y, 0), Look.Wire))
		end
	end
	-- And it shines off the asphalt in front of you.
	self.sheen = strip(self.holder, 6, Look.Sheen, 20)
	self.sheen.beam.Texture, self.sheen.beam.TextureMode, self.sheen.beam.TextureLength, self.sheen.beam.TextureSpeed = GLOW, Enum.TextureMode.Stretch, 1, 0
	self.sheen.beam.LightEmission, self.sheen.beam.LightInfluence = 1, 0
	for i = 0, DASHES - 1 do
		local item = strip(self.holder, 0.13, Look.Yellow, 20)
		item.i = i
		table.insert(self.dashes, item)
	end
	for i = 0, POSTS - 1 do
		for side = -1, 1, 2 do
			local item = strip(self.holder, 1.4, Look.Wood, 12)
			item.i, item.x = i, side * POST_X
			table.insert(self.posts, item)
		end
	end
	-- Every picture has to be on screen once, or it only loads when you first need it.
	self.warm = part(self.folder, "Warm", V(0.1, 0.1, 0.1), CFrame.new(0, -0.7, 0), Look.Yellow)
	for _, list in { TREES, SMEARED, { WOODS } } do
		for _, id in list do
			local d = Instance.new("Decal")
			d.Face, d.Texture = Enum.NormalId.Top, id
			d.Parent = self.warm
		end
	end
	self.warmRoad = {}
	for _, name in ROADS do
		local p = part(self.folder, "Warm", V(0.1, 0.1, 0.1), CFrame.new(0, -0.7, 0), Look.Road, Enum.Material.Asphalt)
		p.MaterialVariant = name
		table.insert(self.warmRoad, p)
	end
	self:lens()
	self.folder.Parent = workspace
	return self
end

-- Everything that stands along 30 m of road. frames: where each part is when the stretch starts at 0.
function Blur:tile(near)
	local tile = { parts = {}, frames = {}, wheat = {}, posts = {}, sharp = {}, fast = {} }
	local function add(mesh, frame, tint)
		local m = mesh:Clone()
		m.Size *= S -- the file is in meters
		local skin = m:FindFirstChildOfClass("SurfaceAppearance")
		if skin and tint then
			skin.Color = tint
		end
		m.CFrame = AWAY
		m.Parent = self.folder
		table.insert(tile.parts, m)
		table.insert(tile.frames, frame * CFrame.new(m:GetAttribute("Offset") * S) * TURN)
		return m
	end
	local wheat, crop, dirt = Look.WheatTint, Look.CropTint, Look.EdgeTint
	local tints = if near
		then { back = wheat, weeds = wheat, crop = crop, edge = dirt, fast = Look.FastTint, stones = Color3.new(1, 1, 1) }
		else { farback = wheat, farwall = wheat, farcrop = crop, fast = Look.FastTint }
	for _, mesh in Meshes:GetChildren() do
		local kind = mesh.Name:match("^(%a+)_[LR]%d$")
		if tints[kind] then
			local ground = kind == "edge" or kind == "fast"
			local m = add(mesh, CFrame.new(0, if ground then -0.006 * S else 0, 0), tints[kind]) -- the asphalt covers the first bit of it
			if near and kind == "fast" then
				m.Transparency = 1
				table.insert(tile.fast, m)
			elseif kind == "edge" or kind == "weeds" or kind == "stones" then
				table.insert(tile.sharp, m)
			end
		end
	end
	for side = -1, 1, 2 do
		local turn = CFrame.Angles(0, if side == 1 then 0 else math.pi, 0)
		for i = 0, if near then 11 else -1 do
			local kind = (i * 5 + (if side < 0 then 2 else 0) + i // 6) % 6
			local z = -(1.25 + 2.5 * i)
			local m = add(Meshes[`front_{kind}`], CFrame.new(side * (PAVED + FRONT) * S, 0, z * S) * turn, Look.WheatTint)
			m.CastShadow = true
			local middle = CFrame.new(side * (PAVED + FRONT + DEEP) * S, 0, z * S)
			table.insert(tile.wheat, { part = m, x = side * (PAVED + FRONT + DEEP), z = z, rest = middle:Inverse() * tile.frames[#tile.frames] })
		end
		for i = 0, 4 do
			local feet = POST_FEET[if side == 1 then "R" else "L"][i + 1]
			local m = add(Meshes[`post_{i % 3}`], CFrame.new(V(side * POST_X, feet, -(3 + 6 * i)) * S) * CFrame.Angles(0, i * 1.7, 0))
			m.CastShadow = true
			table.insert(tile.posts, m)
		end
	end
	return tile
end

-- Puts the stretches around the bike. Only the ones that have to move do.
function Blur:roll(s)
	local first = math.floor((-s.z - 6) / TILE)
	if first == self.first30 then
		return
	end
	self.first30 = first
	local parts, frames = {}, {}
	local function lay(tiles, count, from)
		for k = from, from + count - 1 do
			local tile = tiles[k % count]
			if tile.k ~= k then
				tile.k = k
				local at = CFrame.new(0, 0, -TILE * k * S)
				for i, p in tile.parts do
					table.insert(parts, p)
					table.insert(frames, at * tile.frames[i])
				end
			end
		end
	end
	lay(self.near, NEAR, first)
	lay(self.far, FAR, first + NEAR)
	workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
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
	local moved, level = forward * self:shutter("road"), 1
	for i, border in BORDERS do
		if moved > border * (if i < self.level then 0.9 else 1.1) then -- sticks to the old one near a border
			level = i + 1
		end
	end
	if level ~= self.level then
		self.level = level
		for _, road in self.stage.asphalt do
			road.MaterialVariant = ROADS[level]
		end
	end
	self:roll(s)
	self:wind(s)
	self:rushing(s, moved, forward * self:shutter("plants"))
	self:lines(s, eye, forward)
end

-- The wheat beside the road moves with gusts that roll through it.
function Blur:wind(s)
	for _, wire in self.wires do
		wire.Position = V(wire.Position.X / S, wire.Position.Y / S, s.z - 200) * S
	end
	local t, noise = self.time, math.noise
	local lap = (s.lap or 0) * LOOP -- so the wind doesn't jump when the bike is moved back
	local parts, frames = {}, {}
	for _, tile in self.near do
		local start = -TILE * tile.k
		if start < s.z - SWAY or start - TILE > s.z + 8 then
			continue
		end
		for i, w in tile.wheat do
			local z = start + w.z
			local gust = noise((z - lap) * 0.045 + w.x * 0.03, w.x * 0.09 - t * 0.55, t * 0.12)
			local lean = 0.01 + 0.07 * gust + 0.008 * math.sin(t * 4.1 + i * 1.7)
			table.insert(parts, w.part)
			table.insert(frames, CFrame.new(w.x * S, 0, z * S) * CFrame.Angles(0.02 * math.sin(t * 2.3 + i * 2.1), 0, -lean) * w.rest)
		end
	end
	workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
end

-- When the wheat rushes past, a smeared picture of the same wheat lies over it, and the ground beside the road smears too.
function Blur:rushing(s, ground, plants)
	local fast = ground > (if self.fast then 0.4 else 0.5)
	if fast ~= self.fast then
		self.fast = fast
		for _, tile in self.near do
			for _, m in tile.sharp do
				m.Transparency = if fast then 1 else 0
			end
			for _, m in tile.fast do
				m.Transparency = if fast then 0 else 1
			end
		end
	end
	local streak = math.clamp((plants - 0.12) / 0.6, 0, 1)
	if streak ~= self.streak and (streak == 0 or streak == 1 or math.abs(streak - (self.streak or -1)) > 0.01) then
		self.streak = streak
		for _, one in self.streaks do
			one.beam.Transparency, one.beam.Enabled = NumberSequence.new(1 - streak * one.solid), streak > 0
		end
	end
	if self.streak == 0 then
		return
	end
	for _, one in self.streaks do
		local level = tools.pick(SMEARS, plants, one.level)
		if level ~= one.level then
			one.level = level
			one.beam.Texture = SMEARED[level]
		end
		local z = math.round(s.z / LONG_AS) * LONG_AS + one.shift - one.ahead -- whole pictures, so they stay where they are
		if z ~= one.z then
			one.z = z
			tools.place(one, one.middle + V(0, 0, z), Vector3.zAxis, -Vector3.yAxis, 300) -- the other way round, the wheat stands on its head
		end
	end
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
	local rush = smear > (if self.rush then 0.06 else 0.08) -- real posts when slow, streaks when fast
	if rush ~= self.rush then
		self.rush = rush
		for _, tiles in { self.near, self.far } do
			for _, tile in tiles do
				for _, m in tile.posts do
					m.Transparency = if rush then 1 else 0
				end
			end
		end
		for _, item in self.posts do
			item.beam.Enabled = rush
		end
	end
	if not rush then
		return
	end
	local start = math.floor((s.z + 12) / POST)
	for _, item in self.posts do
		local at = V(item.x, 0.45, (start - item.i) * POST - 3)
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

return WheatTest
