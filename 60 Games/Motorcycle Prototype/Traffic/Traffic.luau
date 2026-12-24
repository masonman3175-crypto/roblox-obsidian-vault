-- Other cars. They hold their lane and their speed, and slow down behind a slower one.
-- Cars you leave behind are used again far ahead, with a new color.
-- shortcut: no crashes and no lane changes yet
local Config = require(script.Parent.BikeConfig)
local Meshes = script.Parent.TrafficMeshes

local Traffic = {}
Traffic.__index = Traffic

local S = Config.StudsPerMeter
local V = Vector3.new
local rgb = Color3.fromRGB
-- Driving is on the right, so the right lane is the slow one. mph = { slowest, fastest }
local LANES = {
	{ x = 5.6, way = 1, mph = { 52, 58 }, kinds = { "Semi", "Truck", "Van", "Compact" } },
	{ x = 1.9, way = 1, mph = { 64, 72 }, kinds = { "Van", "Hatchback", "Minivan", "Compact", "Wagon" } },
	{ x = -1.75, way = 1, mph = { 74, 82 }, kinds = { "Sedan", "Wagon", "Suv", "Hatchback", "Minivan" } },
	{ x = -5.2, way = 1, mph = { 86, 96 }, kinds = { "Sedan", "Wagon", "Suv", "Coupe" } },
	{ x = -25.1, way = -1, mph = { 52, 58 }, kinds = { "Semi", "Truck", "Van" } },
	{ x = -21.4, way = -1, mph = { 64, 72 }, kinds = { "Van", "Hatchback", "Minivan" } },
	{ x = -17.75, way = -1, mph = { 74, 82 }, kinds = { "Sedan", "Wagon", "Suv" } },
	{ x = -14.25, way = -1, mph = { 86, 96 }, kinds = { "Sedan", "Coupe" } },
}
local LONG = { Sedan = 4.4, Wagon = 4.4, Hatchback = 4, Compact = 3.3, Coupe = 4.2, Minivan = 4.6, Suv = 4.6, Van = 6, Truck = 14.2, Semi = 21.8 } -- m
local LOOK = Config.TrafficLook
local BOXES = { rgb(178, 180, 180), rgb(150, 153, 155), rgb(74, 88, 104), rgb(108, 60, 52) }
local LOOKS = { -- how each kind of part looks. Body and Wheels have a picture, the Body's gets tinted
	Body = { material = Enum.Material.SmoothPlastic, shine = 0.1 },
	Wheels = { material = Enum.Material.SmoothPlastic, shine = 0 },
	Paint = { material = Enum.Material.SmoothPlastic, shine = 0.12 },
	Box = { material = Enum.Material.SmoothPlastic, shine = 0.02 },
	Trailer = { material = Enum.Material.SmoothPlastic, shine = 0.02 },
	Cab = { material = Enum.Material.SmoothPlastic, shine = 0.1 },
	Chrome = { material = Enum.Material.Metal, shine = 0.35, color = rgb(178, 181, 185) },
	Glass = { material = Enum.Material.SmoothPlastic, shine = 0.22, color = rgb(16, 18, 21) },
	Dark = { material = Enum.Material.SmoothPlastic, shine = 0, color = rgb(22, 22, 23) },
	Pale = { material = Enum.Material.SmoothPlastic, shine = 0.1, color = rgb(132, 134, 136) },
	Rear = { material = Enum.Material.SmoothPlastic, shine = 0.1, lamp = true }, -- lamps have a picture, and a second one that says where they glow
	Front = { material = Enum.Material.SmoothPlastic, shine = 0.1, lamp = true },
}
local GAP = 25 -- m of free road a new car needs on both ends
local BLUR = Config.TrafficBlur
local TAKEOVER = 0.15 -- s. Copies fade in this fast when they jump to another car

local function paint(list, car)
	for _, body in list do
		if body.look == "Body" or body.look == "Cab" or body.look == "Trailer" then
			local skin = body.part:FindFirstChildOfClass("SurfaceAppearance")
			if skin then
				skin.Color = if body.look == "Trailer" then car.box else car.paint
			end
		elseif body.look == "Paint" or body.look == "Box" then
			body.part.Color = if body.look == "Paint" then car.paint else car.box
		end
	end
end

-- only: a list of looks, or nothing for the whole car
local function bodies(kind, folder, transparency, only)
	local list = {}
	for look, style in LOOKS do
		local source = Meshes:FindFirstChild(`{kind}_{look}`)
		if source and (not only or table.find(only, look)) then
			local p = source:Clone()
			p.Size *= S -- the file is in meters
			p.Material, p.Reflectance, p.Transparency = style.material, style.shine, transparency
			p.Color = style.color or Color3.new()
			if style.lamp then
				local skin = p:FindFirstChildOfClass("SurfaceAppearance")
				skin.EmissiveStrength = if look == "Rear" then LOOK.TailGlow else LOOK.HeadGlow
				skin.EmissiveTint = if look == "Rear" then LOOK.TailColor elseif LOOK.OldHeadlights[kind] then LOOK.HeadOld else LOOK.HeadNew
			end
			p.Anchored = true
			p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = false, false, false, false
			p.CFrame = CFrame.new(0, -300, 0)
			p.Parent = folder
			table.insert(list, { part = p, look = look, offset = CFrame.new(source:GetAttribute("Offset") * S) })
		end
	end
	return list
end

-- Two opposite corners of a car, in studs.
local function corners(list)
	local low, high = Vector3.one * math.huge, Vector3.one * -math.huge
	for _, body in list do
		low = low:Min(body.offset.Position - body.part.Size / 2)
		high = high:Max(body.offset.Position + body.part.Size / 2)
	end
	return low, high
end

-- How many pixels a car smears across the screen if it moves by slide (studs). Follows the four long edges
-- of the car to the closest spot you can still see, because that spot moves the most.
local function smeared(camera, frame, low, high, slide)
	local most = 0
	for i = 0, 3 do
		local x, y = if i % 2 == 0 then low.X else high.X, if i < 2 then low.Y else high.Y
		local far, near = frame * V(x, y, low.Z), frame * V(x, y, high.Z)
		local a, seen = camera:WorldToViewportPoint(far)
		local b, seenNear = camera:WorldToViewportPoint(near)
		if a.Z < b.Z then
			far, near, seen, seenNear = near, far, seenNear, seen
		end
		if seen then
			if not seenNear then -- it leaves the screen somewhere in between
				local out = near
				near = far
				for _ = 1, 6 do
					local middle = (near + out) / 2
					local _, inside = camera:WorldToViewportPoint(middle)
					if inside then
						near = middle
					else
						out = middle
					end
				end
			end
			a, b = camera:WorldToViewportPoint(near - slide / 2), camera:WorldToViewportPoint(near + slide / 2)
			if a.Z < 0.1 or b.Z < 0.1 then
				return math.huge -- behind the camera, the numbers mean nothing there
			end
			most = math.max(most, Vector2.new(a.X - b.X, a.Y - b.Y).Magnitude)
		end
	end
	return most
end

-- Each color comes up as often as its share says.
local total = 0
for _, color in LOOK.Paints do
	total += color.share
end
local function pickPaint(random)
	local n = random:NextNumber(0, total)
	for _, color in LOOK.Paints do
		n -= color.share
		if n <= 0 then
			return color.paint
		end
	end
	return LOOK.Paints[1].paint
end

-- The soft dark patch under a car.
local function shade(kind, folder)
	local part = Instance.new("Part")
	part.Name, part.Size, part.Transparency, part.Anchored = "Shade", Vector3.one * 0.1, 1, true
	part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = false, false, false, false
	local flat = CFrame.fromMatrix(Vector3.zero, Vector3.zAxis, Vector3.xAxis)
	local a, b, beam = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Beam")
	local half = LONG[kind] * 0.68
	a.CFrame, b.CFrame = flat + V(0, 0, -half) * S, flat + V(0, 0, half) * S
	a.Parent, b.Parent = part, part
	beam.Attachment0, beam.Attachment1 = a, b
	beam.CurveSize0, beam.CurveSize1, beam.Segments = 0, 0, 1
	beam.Width0, beam.Width1 = 3.6 * S, 3.6 * S
	beam.FaceCamera, beam.LightInfluence = false, 0
	beam.Texture, beam.TextureMode, beam.TextureLength, beam.TextureSpeed = "rbxasset://textures/particles/smoke_main.dds", Enum.TextureMode.Stretch, 1, 0
	beam.Color, beam.Transparency = ColorSequence.new(Color3.new()), NumberSequence.new(0)
	beam.Parent = part
	part.Parent = folder
	return { part = part, look = "Shade", offset = CFrame.new(0, 0.02 * S, 0) }
end

function Traffic.new(loop)
	local c = Config.Traffic
	local self = setmetatable({ cars = {}, ghosts = {}, parts = {}, targets = {}, loop = loop, lap = 0, random = Random.new() }, Traffic)
	self.folder = Instance.new("Folder")
	self.folder.Name = "Traffic"
	local count = { [1] = c.Cars, [-1] = c.Oncoming }
	local first = self.random:NextInteger(0, 99)
	for _, way in { 1, -1 } do
		local lanes = {}
		for _, lane in LANES do
			if lane.way == way then
				table.insert(lanes, lane)
			end
		end
		for i = 1, count[way] do
			local lane = lanes[(i - 1) % #lanes + 1]
			local kind = lane.kinds[((i - 1) // #lanes + first) % #lane.kinds + 1] -- takes turns, so there is always an 18-wheeler somewhere
			local list = bodies(kind, self.folder, 0)
			table.insert(list, shade(kind, self.folder))
			local car = { kind = kind, lane = lane, long = LONG[kind], list = list, first = #self.parts, z = 0, speed = 0, want = 0 }
			for _, body in list do
				table.insert(self.parts, body.part)
			end
			table.insert(self.cars, car)
		end
	end
	-- See-through copies, one set per kind and side, lent to whichever car is rushing past you.
	for kind in LONG do
		for _, way in { 1, -1 } do
			local style = BLUR[kind] or BLUR.Cars
			local set = { style = style, layers = {}, parts = {}, targets = {}, away = {}, shown = 0 }
			for i in style.Spots do
				set.layers[i] = bodies(kind, self.folder, style.Clear, style.Copy)
				for _, body in set.layers[i] do
					table.insert(set.parts, body.part)
					table.insert(set.away, CFrame.new(0, -300, 0))
				end
			end
			set.low, set.high = corners(set.layers[1])
			self.ghosts[kind .. way] = set
		end
	end
	self.folder.Parent = workspace
	return self
end

-- Puts a car somewhere free between two distances ahead of you.
function Traffic:drop(car, s, from, to)
	local way = car.lane.way
	for _ = 1, 12 do
		local z = s.z - self.random:NextNumber(from, to)
		local free = true
		for _, other in self.cars do
			if other ~= car and other.lane == car.lane and other.placed and math.abs(other.z - z) < (other.long + car.long) / 2 + GAP then
				free = false
				break
			end
		end
		if free then
			local mph = car.lane.mph
			car.z, car.placed = z, true
			car.want = self.random:NextNumber(mph[1], mph[2]) * 0.44704
			car.speed = car.want
			car.x = car.lane.x + self.random:NextNumber(-0.25, 0.25) * (if car.long > 10 then 0.4 else 1)
			car.turn = if way == 1 then CFrame.identity else CFrame.Angles(0, math.pi, 0)
			car.paint, car.box = pickPaint(self.random), BOXES[self.random:NextInteger(1, #BOXES)]
			paint(car.list, car)
			return
		end
	end
	-- No room: it waits out of sight and tries again next frame.
	car.placed = false
end

function Traffic:drive(car, s, mine, dt)
	local way = car.lane.way
	-- Who is in front of me? Distances count in the direction this lane drives.
	local gap, ahead = math.huge, 0
	for _, other in self.cars do
		if other ~= car and other.placed and other.lane == car.lane then
			local free = (car.z - other.z) * way - (car.long + other.long) / 2
			if free > -1 and free < gap then
				gap, ahead = free, other.speed
			end
		end
	end
	if way == 1 and math.abs(s.x - car.x) < 1.5 then -- you are in this lane
		local free = car.z - s.z - car.long / 2 - 1
		if free > -1 and free < gap then
			gap, ahead = free, math.max(mine, 0)
		end
	end
	local want = car.want
	local room = 6 + car.speed * 1.1
	if gap < room * 1.6 then
		want = math.min(want, ahead + (gap - room) * 0.5)
	end
	car.speed = math.max(0, car.speed + math.clamp((want - car.speed) * 1.5, -8, 2) * dt)
	car.z -= car.speed * way * dt
end

-- s: bike state. shutter: seconds, 0 = no streaks.
function Traffic:update(s, eye, shutter, dt)
	local c = Config.Traffic
	local lap = s.lap or 0
	if s ~= self.state then -- the start, or you pressed reset
		self.state, self.lap = s, lap
		for _, car in self.cars do
			car.placed = false
		end
		for _, car in self.cars do
			self:drop(car, s, if car.lane.way == 1 then 60 else -c.Behind, c.Ahead)
		end
	end
	local jump = (lap - self.lap) * self.loop -- the road was moved back by a repeat, so the cars move too
	self.lap = lap
	local mine = s.speed * math.cos(s.heading)
	for _, set in self.ghosts do
		set.car, set.far = nil, math.huge
	end
	for _, car in self.cars do
		if car.placed then
			car.z += jump
			self:drive(car, s, mine, dt)
			local ahead = s.z - car.z
			if car.lane.way == -1 then
				if ahead < -c.Behind then
					self:drop(car, s, c.Ahead, c.Ahead + 150)
				end
			elseif ahead < -c.Behind - 40 then
				self:drop(car, s, c.Ahead, c.Ahead + 150)
			elseif ahead > c.Ahead + 200 then -- you are slower than they are, so they come from behind
				self:drop(car, s, -c.Behind - 30, -c.Behind)
			end
		else
			self:drop(car, s, c.Ahead, c.Ahead + 150)
		end
		car.frame = if car.placed then CFrame.new(V(car.x, 0, car.z) * S) * car.turn else CFrame.new(0, -300, 0)
		for i, body in car.list do
			self.targets[car.first + i] = car.frame * body.offset
		end
		if car.placed then
			local set = self.ghosts[car.kind .. car.lane.way]
			local far = math.max(0, math.abs(car.z - s.z) - car.long / 2) -- to its closest end
			if far < set.style.Near and far < set.far then
				set.car, set.far = car, far
			end
		end
	end
	local camera = workspace.CurrentCamera
	local scale = camera.ViewportSize.Y / 1080
	for _, set in self.ghosts do
		local car, style = set.car, set.style
		local streak = if car then math.min(math.abs(mine - car.speed * car.lane.way) * shutter * c.Smear, style.Most) else 0
		local show = 0
		if streak > 0.01 then
			local pixels = smeared(camera, car.frame, set.low, set.high, V(0, 0, streak * S)) / scale
			for _ = 1, 3 do -- shrinking isn't perfectly even, so check again
				if pixels <= style.MostPixels then
					break
				end
				streak *= math.max(style.MostPixels / pixels, 0.05)
				pixels = smeared(camera, car.frame, set.low, set.high, V(0, 0, streak * S)) / scale
			end
			if pixels <= style.MostPixels * 1.1 then
				show = math.clamp(pixels / style.LeastPixels - 1, 0, 1) * math.clamp((style.Near - set.far) / BLUR.Fade, 0, 1)
			end
		end
		if show == 0 then
			if set.used then
				set.used = nil
				workspace:BulkMoveTo(set.parts, set.away, Enum.BulkMoveMode.FireCFrameChanged)
			end
			continue
		end
		set.shown = math.min(show, (if set.used == car then set.shown else 0) + dt / TAKEOVER)
		local clear = math.round((1 - (1 - style.Clear) * set.shown) * 100) / 100
		if clear ~= set.clear then
			set.clear = clear
			for _, part in set.parts do
				part.Transparency = clear
			end
		end
		local n = 0
		for i, layer in set.layers do
			local frame = car.frame + V(0, 0, style.Spots[i] * streak * S)
			for _, body in layer do
				n += 1
				set.targets[n] = frame * body.offset
			end
			if set.used ~= car or set.paint ~= car.paint then
				paint(layer, car)
			end
		end
		set.used, set.paint = car, car.paint
		workspace:BulkMoveTo(set.parts, set.targets, Enum.BulkMoveMode.FireCFrameChanged)
	end
	workspace:BulkMoveTo(self.parts, self.targets, Enum.BulkMoveMode.FireCFrameChanged)
end

function Traffic:destroy()
	self.folder:Destroy()
end

return Traffic
