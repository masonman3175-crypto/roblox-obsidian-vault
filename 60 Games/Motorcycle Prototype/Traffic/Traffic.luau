-- Other cars. They hold their lane and their speed, and slow down behind a slower one.
-- Cars you leave behind are used again far ahead, with a new color.
-- Hitting them is in Crash.
-- To pass, they blink, check that it's safe (Traffic:clear) and move over one lane.
-- shortcut: they don't move when you hit them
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
local HIGHWAY = { lanes = LANES, cars = Config.Traffic.Cars, oncoming = Config.Traffic.Oncoming }
-- Every lane knows the ones next to it.
local function link(lanes)
	for i, lane in lanes do
		local after = lanes[i + 1]
		lane.left = if lane.way == 1 and after and after.way == 1 then after else nil
		lane.right = if lane.way == 1 then lanes[i - 1] else nil
	end
end
-- Where the right blinker is, m. Measured on the models. The left one is the mirror image.
local BLINKERS = {
	Compact = V(0.53, 0.71, 1.43), Coupe = V(0.52, 0.69, 1.94), Hatchback = V(0.6, 0.83, 1.71), Minivan = V(0.72, 0.89, 2.14), Sedan = V(0.61, 0.67, 2.06),
	Suv = V(0.68, 0.94, 2.18), Wagon = V(0.63, 0.68, 2.01), Van = V(0.87, 1.05, 2.78), Truck = V(1.12, 0.97, 6.98), Semi = V(1.1, 1.1, 10.94),
}
local LONG = { Sedan = 4.4, Wagon = 4.4, Hatchback = 4, Compact = 3.3, Coupe = 4.2, Minivan = 4.6, Suv = 4.6, Van = 6, Truck = 14.2, Semi = 21.8 } -- m
local HOVER = { Van = 0.083 } -- m. This model's wheels hang above the road, so it gets lowered.
-- The shadow on the road, one picture per kind, front at the bottom. Baked from the models by Traffic/shadows.js. Sizes in m.
local SHADOWS = {
	Compact = { long = 3.99, wide = 2.24, picture = "rbxassetid://129740403783073" },
	Coupe = { long = 4.89, wide = 2.51, picture = "rbxassetid://138082268876190" },
	Hatchback = { long = 4.67, wide = 2.28, picture = "rbxassetid://109753907645424" },
	Minivan = { long = 5.23, wide = 2.33, picture = "rbxassetid://85112311904887" },
	Sedan = { long = 4.96, wide = 2.29, picture = "rbxassetid://86152990828498" },
	Suv = { long = 5.25, wide = 2.42, picture = "rbxassetid://107179762064294" },
	Truck = { long = 14.61, wide = 3.32, picture = "rbxassetid://95864242911237" },
	Van = { long = 6.77, wide = 2.59, picture = "rbxassetid://86977834301852" },
	Wagon = { long = 5.09, wide = 2.32, picture = "rbxassetid://88573096423037" },
	Semi = { long = 22.42, wide = 3.12, picture = "rbxassetid://96171188460457" },
}
local LOOK = Config.TrafficLook
local BOXES = { rgb(178, 180, 180), rgb(150, 153, 155), rgb(74, 88, 104), rgb(108, 60, 52) }
local LOOKS = { -- how each kind of part looks. Body and Wheels have a picture, the Body's gets tinted
	Body = { material = Enum.Material.SmoothPlastic, shine = 0.1 },
	Wheels = { material = Enum.Material.Rubber, shine = 0 }, -- dull, or the sky draws a white line around the tires
	Paint = { material = Enum.Material.SmoothPlastic, shine = 0.12 },
	Box = { material = Enum.Material.SmoothPlastic, shine = 0.02 },
	Trailer = { material = Enum.Material.SmoothPlastic, shine = 0.02 },
	Cab = { material = Enum.Material.SmoothPlastic, shine = 0.1 },
	Chrome = { material = Enum.Material.Metal, shine = 0.35, color = rgb(178, 181, 185) },
	Glass = { material = Enum.Material.SmoothPlastic, shine = LOOK.GlassShine, color = LOOK.Glass },
	Dark = { material = Enum.Material.SmoothPlastic, shine = 0, color = rgb(22, 22, 23) },
	Pale = { material = Enum.Material.SmoothPlastic, shine = 0.1, color = rgb(132, 134, 136) },
	Rear = { material = Enum.Material.SmoothPlastic, shine = 0.1, lamp = true }, -- lamps have a picture, and a second one that says where they glow
	Front = { material = Enum.Material.SmoothPlastic, shine = 0.1, lamp = true },
}
local SOLID = { Body = 0.2, Wheels = 0, Paint = 0, Box = 0, Trailer = 0, Cab = 0 } -- what you can hit from the side, minus this much for mirrors (m)
local GAP = 25 -- m of free road a new car needs on both ends
local BLUR = Config.TrafficBlur
local TAKEOVER = 0.15 -- s. Copies fade in this fast when they jump to another car

-- Where copy i sits along the streak, -0.5 to 0.5: the two ends first, then inward.
local function spot(i)
	return (0.5 - (i - 1) // 2 / BLUR.Copies) * (if i % 2 == 1 then -1 else 1)
end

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

-- How much of copy i you see: the same on both ends, most near the car itself.
local WEIGHTS = { 0.09, 0.15, 0.24 }
local function solid(i, look, shown)
	return 1 - WEIGHTS[math.min((i + 1) // 2, #WEIGHTS)] * shown * (if look == "Glass" then 0.65 else 1)
end

-- only: a list of looks, or nothing for the whole car
local function bodies(kind, folder, transparency, only)
	local list = {}
	for look, style in LOOKS do
		local source = Meshes:FindFirstChild(`{kind}_{look}`)
		if source and (not only or (table.find(only, look) and not table.find(BLUR.Skip, source.Name))) then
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
			if only and look == "Trailer" then -- copies are a plain box, so its tape and hinges don't show up 7 times
				local box = Instance.new("Part")
				box.Size, box.Material = V(2.6, 2.9, 16.15) * S, Enum.Material.SmoothPlastic
				box.Anchored, box.CanCollide, box.CanQuery, box.CanTouch, box.CastShadow = true, false, false, false, false
				box.Transparency, box.CFrame, box.Parent = transparency, p.CFrame, folder
				p:Destroy()
				table.insert(list, { part = box, look = "Box", offset = CFrame.new(V(0, 2.65, 2.82) * S) })
				continue
			end
			table.insert(list, { part = p, look = look, offset = CFrame.new((source:GetAttribute("Offset") - V(0, HOVER[kind] or 0, 0)) * S) })
		end
	end
	return list
end

-- Each one comes up as often as its share says.
local function pick(list, random)
	local total = 0
	for _, one in list do
		total += one.share
	end
	local n = random:NextNumber(0, total)
	for _, one in list do
		n -= one.share
		if n <= 0 then
			return one
		end
	end
	return list[1]
end

local function glow(list, on)
	for _, body in list do
		if body.look == "Rear" then
			body.part:FindFirstChildOfClass("SurfaceAppearance").EmissiveStrength = if on then LOOK.BrakeGlow else LOOK.TailGlow
		end
	end
end

-- The shadow under a car.
local function shade(kind, folder)
	local part = Instance.new("Part")
	part.Name, part.Size, part.Transparency, part.Anchored = "Shade", Vector3.one * 0.1, 1, true
	part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = false, false, false, false
	local flat = CFrame.fromMatrix(Vector3.zero, Vector3.zAxis, Vector3.xAxis)
	local a, b, beam = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Beam")
	local shadow = SHADOWS[kind]
	local half = shadow.long / 2
	a.CFrame, b.CFrame = flat + V(0, 0, half) * S, flat + V(0, 0, -half) * S
	a.Parent, b.Parent = part, part
	beam.Attachment0, beam.Attachment1 = a, b
	beam.CurveSize0, beam.CurveSize1, beam.Segments = 0, 0, 1
	beam.Width0, beam.Width1 = shadow.wide * S, shadow.wide * S
	beam.FaceCamera, beam.LightInfluence = false, 0
	beam.Texture, beam.TextureMode, beam.TextureLength, beam.TextureSpeed = shadow.picture, Enum.TextureMode.Stretch, 1, 0
	beam.Color, beam.Transparency = ColorSequence.new(Color3.new()), NumberSequence.new(0)
	beam.Parent = part
	part.Parent = folder
	return { part = part, look = "Shade", offset = CFrame.new(0, 0.02 * S, 0) }
end

-- The long shadow a car throws when the sun is low. sun: plan.sun of the map. way: which way it drives.
local HIGH = { Semi = 3.2, Truck = 3, Van = 2.4, Suv = 1.75, Minivan = 1.7 } -- m, the rest is 1.45
local function longShade(kind, way, sun, folder)
	local item = shade(kind, folder)
	local beam = item.part:FindFirstChildOfClass("Beam")
	local a, b = beam.Attachment0, beam.Attachment1
	local along = V(math.sin(sun.left), 0, math.cos(sun.left)) -- away from the sun
	local flat = CFrame.fromMatrix(Vector3.zero, along, along:Cross(Vector3.yAxis))
	local reach = (HIGH[kind] or 1.45) / math.tan(sun.up)
	a.CFrame, b.CFrame = flat, flat + along * reach * S
	local wide = SHADOWS[kind].wide * 0.8 * math.cos(sun.left) + LONG[kind] * math.sin(sun.left)
	beam.Width0, beam.Width1, beam.Segments = wide * S, wide * S, 10
	beam.Texture = "rbxassetid://89341157022965"
	beam.Transparency = NumberSequence.new({ -- it begins under the car, softly
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.2, 1 - sun.dark),
		NumberSequenceKeypoint.new(1, 1 - sun.dark),
	})
	item.offset = (if way == 1 then CFrame.identity else CFrame.Angles(0, math.pi, 0)) + V(0, 0.013, 0) * S
	return item
end

-- A small dim amber dot. Only seen from close by, a far one pulled your eyes away (Cade).
local function blinker(kind, side, folder)
	local part = Instance.new("Part")
	part.Name, part.Size, part.Transparency, part.Anchored = "Blinker", Vector3.one * 0.1, 1, true
	part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = false, false, false, false
	local gui = Instance.new("BillboardGui")
	gui.Size, gui.StudsOffset, gui.LightInfluence, gui.MaxDistance = UDim2.new(0.34 * S, 0, 0.34 * S, 0), V(0, 0, 0.2), 0, 90 * S
	gui.Brightness, gui.Enabled = 0.8, false
	local dot = Instance.new("ImageLabel")
	dot.Size, dot.BackgroundTransparency = UDim2.fromScale(1, 1), 1
	dot.ImageTransparency = 0.3
	dot.Image, dot.ImageColor3 = "rbxassetid://78654479314482", LOOK.BlinkColor -- Traffic/exports/blinker_glow.png
	dot.Parent = gui
	gui.Parent = part
	part.Parent = folder
	return { part = part, look = "Blinker", side = side, gui = gui, offset = CFrame.new(BLINKERS[kind] * V(side, 1, 1) * S) }
end

-- Middle of the brightest spot in each headlight, measured on the models (m from the middle of the car)
local HEADLIGHTS = {
	Compact = V(0.456, 0.616, -1.45), Coupe = V(0.413, 0.609, -1.93), Hatchback = V(0.479, 0.704, -1.82), Minivan = V(0.648, 0.627, -2.13),
	Sedan = V(0.473, 0.641, -2.02), Suv = V(0.637, 0.741, -2.15), Wagon = V(0.475, 0.644, -2.08), Van = V(0.73, 0.951, -2.59),
	Truck = V(0.785, 0.792, -6.9), Semi = V(0.89, 1.192, -10.86),
}

-- The glow around an oncoming headlight. At least a few pixels big, so you see lights coming through the fog.
local function glare(kind, side, folder)
	local part = Instance.new("Part")
	part.Name, part.Size, part.Transparency, part.Anchored = "Glare", Vector3.one * 0.1, 1, true
	part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = false, false, false, false
	local gui = Instance.new("BillboardGui")
	local wide = LOOK.GlareSize * S
	gui.Size, gui.StudsOffset, gui.LightInfluence, gui.MaxDistance = UDim2.new(wide, 5, wide, 5), V(0, 0, 0.2), 0, 700 * S
	local dot = Instance.new("ImageLabel")
	dot.Size, dot.BackgroundTransparency = UDim2.fromScale(1, 1), 1
	dot.Image, dot.ImageTransparency = "rbxassetid://78654479314482", 1 - LOOK.Glare -- Traffic/exports/blinker_glow.png
	dot.ImageColor3 = if LOOK.OldHeadlights[kind] then LOOK.HeadOld else LOOK.HeadNew
	dot.Parent = gui
	gui.Parent = part
	part.Parent = folder
	return { part = part, look = "Glare", offset = CFrame.new(HEADLIGHTS[kind] * V(side, 1, 1) * S) }
end

-- plan: { lanes, cars, oncoming } of another map. Nothing = the highway.
function Traffic.new(loop, plan)
	plan = plan or HIGHWAY
	link(plan.lanes)
	local self = setmetatable({ cars = {}, ghosts = {}, parts = {}, targets = {}, loop = loop, lap = 0, random = Random.new() }, Traffic)
	self.folder = Instance.new("Folder")
	self.folder.Name = "Traffic"
	local count = { [1] = plan.cars, [-1] = plan.oncoming }
	local first = self.random:NextInteger(0, 99)
	for _, way in { 1, -1 } do
		local lanes = {}
		for _, lane in plan.lanes do
			if lane.way == way then
				table.insert(lanes, lane)
			end
		end
		for i = 1, count[way] do
			local lane = lanes[(i - 1) % #lanes + 1]
			local kind = lane.kinds[((i - 1) // #lanes + first) % #lane.kinds + 1] -- takes turns, so there is always an 18-wheeler somewhere
			local list = bodies(kind, self.folder, 0)
			local wide, half = 0, 0 -- m, for crashes
			for _, body in list do
				local at, size = body.offset.Position / S, body.part.Size / S
				if SOLID[body.look] then
					wide = math.max(wide, 2 * math.abs(at.X) + size.X - SOLID[body.look])
				end
				half = math.max(half, math.abs(at.Z) + size.Z / 2)
			end
			table.insert(list, shade(kind, self.folder))
			if plan.sun then
				table.insert(list, longShade(kind, way, plan.sun, self.folder))
			end
			if way == 1 then
				table.insert(list, blinker(kind, 1, self.folder))
				table.insert(list, blinker(kind, -1, self.folder))
			elseif LOOK.Glare > 0 then
				table.insert(list, glare(kind, 1, self.folder))
				table.insert(list, glare(kind, -1, self.folder))
			end
			local car = { home = lane, wide = wide, half = half, kind = kind, lane = lane, long = LONG[kind], list = list, first = #self.parts, z = 0, speed = 0, want = 0 }
			for _, body in list do
				table.insert(self.parts, body.part)
			end
			table.insert(self.cars, car)
		end
	end
	-- See-through copies, one set per kind and side, lent to whichever car is rushing past you.
	for kind in LONG do
		for _, way in { 1, -1 } do
			local set = { layers = {}, parts = {}, targets = {}, away = {}, shown = 0 }
			for i = 1, BLUR.Copies do
				set.layers[i] = bodies(kind, self.folder, 1, BLUR.Parts)
				for _, body in set.layers[i] do
					table.insert(set.parts, body.part)
					table.insert(set.away, CFrame.new(0, -300, 0))
				end
			end
			self.ghosts[kind .. way] = set
		end
	end
	self.folder.Parent = workspace
	return self
end

-- Puts a car somewhere free between two distances ahead of you.
function Traffic:drop(car, s, from, to)
	local way = car.lane.way
	car.lane, car.to, car.move, car.rest = car.home, nil, nil, self.random:NextNumber(0, Config.Traffic.Restless[2])
	self:blink(car)
	for _ = 1, 20 do
		local z = s.z - self.random:NextNumber(from, to)
		local free, beside = true, nil
		for _, other in self.cars do
			if other == car or not other.placed or other.lane.way ~= way then
				continue
			end
			local gap = math.abs(other.z - z) - (other.long + car.long) / 2
			if other.lane == car.lane or other.to == car.lane then
				free = gap > GAP
			elseif gap < Config.Traffic.Row * 2 then -- twice, so they have room to brake
				free = not other.to and (not beside or beside == other.lane)
				beside = other.lane
			end
			if not free then
				break
			end
		end
		if free then
			local mph = car.lane.mph
			car.z, car.placed, car.gap = z, true, nil
			car.want = self.random:NextNumber(mph[1], mph[2]) * 0.44704
			car.speed = car.want
			local time = pick(Config.Traffic.Drivers, self.random).time
			car.headway = self.random:NextNumber(time[1], time[2])
			car.braking, car.lit = 0, 0
			car.x = car.lane.x + self.random:NextNumber(-0.25, 0.25) * (if car.long > 10 then 0.4 else 1)
			car.turn = if way == 1 then CFrame.identity else CFrame.Angles(0, math.pi, 0)
			car.paint, car.box = pick(LOOK.Paints, self.random).paint, BOXES[self.random:NextInteger(1, #BOXES)]
			paint(car.list, car)
			return
		end
	end
	-- No room: it waits out of sight and tries again next frame.
	car.placed = false
end

-- Turns the right blinker (1), the left one (-1) or none on.
function Traffic:blink(car, side)
	if side ~= car.blinking then
		car.blinking = side
		for _, body in car.list do
			if body.gui then
				body.gui.Enabled = body.side == side
			end
		end
	end
end

-- Is it safe to move over to this lane?
function Traffic:clear(car, lane, s, mine, time)
	local c = Config.Traffic
	for _, other in self.cars do
		if other == car or not other.placed or other.lane.way ~= lane.way then
			continue
		end
		local off = car.z - other.z -- above 0 = it's in front
		local free = math.abs(off) - (car.long + other.long) / 2
		if other.lane == lane or other.to == lane then
			local closing = if off > 0 then car.speed - other.speed else other.speed - car.speed
			local need = if off > 0 then math.max(25, 1.2 * car.speed) else math.max(35, 1.5 * other.speed)
			if free < math.max(need, closing * 5) then
				return false
			end
		end
		-- It fills two lanes while it moves over. Nobody may be in a third one next to it, or get there soon.
		local soon = math.max(0, if off > 0 then car.speed - other.speed else other.speed - car.speed) * 2.5
		for _, taken in { other.lane, other.to } do
			if taken ~= lane and taken ~= car.lane and free < c.Row + 10 + soon then
				return false
			end
		end
	end
	-- You: never start if you could get here before it's done, even when you speed up (4 m/s2).
	local behind = s.z - car.z
	local closing = math.max(0, mine - car.speed)
	local away = math.min(math.abs(s.x - lane.x), math.abs(s.x - car.x))
	local left = if away > 4.5 then 2.5 else time + 1 -- s. Less when it stays far from the lane you're in
	return behind < -30 or behind > closing * left + 2 * left * left + 15 + car.long / 2
end

-- Wanting to pass, blinking, and moving over. gap, ahead: the car in front.
function Traffic:change(car, s, mine, gap, ahead, dt)
	local c = Config.Traffic
	local move = car.move
	if not move then
		car.rest -= dt
		if car.rest > 0 or not c.LaneChanges then
			return
		end
		local lane
		if gap < 80 and car.want - ahead > 1 then
			lane = car.lane.left -- stuck behind a slower one
		elseif car.lane ~= car.home then
			lane = if car.home.x < car.lane.x then car.lane.left else car.lane.right
		else
			lane = if self.random:NextNumber() < 0.5 then car.lane.left else car.lane.right
		end
		if not lane or car.long > 10 and lane.right and lane.right.right then -- trucks stay in the two slow lanes
			return
		end
		local time = self.random:NextNumber(c.ChangeTime[1], c.ChangeTime[2]) * (if car.long > 10 then 1.5 else 1)
		if self:clear(car, lane, s, mine, c.Blink + time) then
			car.move = { lane = lane, side = if lane == car.lane.left then -1 else 1, time = time, t = 0 }
		else
			car.rest = 0.5 -- looks again in a moment
		end
		return
	end
	move.t += dt
	self:blink(car, if move.t % 0.66 < 0.33 then move.side else nil)
	if move.t < c.Blink then
		if not self:clear(car, move.lane, s, mine, c.Blink - move.t + move.time) then -- changed its mind
			car.move, car.rest = nil, 3
			self:blink(car)
		end
		return
	end
	if not move.from then
		car.to, move.from, move.goal = move.lane, car.x, move.lane.x + self.random:NextNumber(-0.25, 0.25) * (if car.long > 10 then 0.4 else 1)
	end
	local p = math.min((move.t - c.Blink) / move.time, 1)
	local x = move.from + (move.goal - move.from) * p * p * p * (p * (6 * p - 15) + 10) -- starts and ends softly
	car.turn = CFrame.Angles(0, math.clamp((car.x - x) / math.max(car.speed * dt, 0.01), -0.08, 0.08), 0)
	car.x = x
	if p == 1 and car.to then
		car.lane, car.to, car.turn = move.lane, nil, CFrame.identity
	end
	if move.t > c.Blink + move.time + 0.3 then
		car.move, car.rest = nil, self.random:NextNumber(c.Restless[1], c.Restless[2])
		self:blink(car)
	end
end

function Traffic:drive(car, s, mine, dt)
	local way = car.lane.way
	-- Who is in front of me? Distances count in the direction this lane drives.
	local gap, ahead = math.huge, 0
	-- And in the other lanes: the closest car, and the closest one in yet another lane
	local lane1, gap1, speed1, gap2, speed2 = nil, math.huge, 0, math.huge, 0
	for _, other in self.cars do
		if other == car or not other.placed or other.lane.way ~= way then
			continue
		end
		local off = (car.z - other.z) * way
		local free = off - (car.long + other.long) / 2
		if other.lane == car.lane or other.to == car.lane or car.to and (other.lane == car.to or other.to == car.to) then
			if free > -1 and free < gap then
				gap, ahead = free, other.speed
			end
		elseif off > 0 then
			for _, lane in { other.lane, other.to } do -- one that moves over fills both
				if free < gap1 then
					if lane ~= lane1 then
						gap2, speed2 = gap1, speed1
					end
					lane1, gap1, speed1 = lane, free, other.speed
				elseif lane ~= lane1 and free < gap2 then
					gap2, speed2 = free, other.speed
				end
			end
		end
	end
	if way == 1 then
		self:change(car, s, mine, gap, ahead, dt)
		if car.to then
			gap2, speed2 = gap1, speed1
		end
	end
	if way == 1 and math.abs(s.x - car.x) < 1.5 then -- you are in this lane
		local free = car.z - s.z - car.long / 2 - 1
		if free > -1 and free < gap then
			gap, ahead = free, math.max(mine, 0)
		end
	end
	local want = car.want
	local room = 4 + car.speed * car.headway
	if gap < room * 1.6 then
		want = math.min(want, ahead + (gap - room) * 0.5)
	end
	-- Two lanes are taken up ahead: stay behind until one of them is gone, or it would be a wall for you.
	local row = Config.Traffic.Row
	if way == 1 and gap2 < row * 2 then
		want = math.min(want, speed2 + math.max((gap2 - row) * 0.5, -5))
	end
	local push = math.clamp((want - car.speed) * 1.5, -8, 2) -- m/s2
	car.speed = math.max(0, car.speed + push * dt)
	-- Brake lights: only when it slows down for real, then on for a moment so they never flicker.
	if push < -0.8 then
		car.braking += dt
		if car.braking > 0.12 then
			car.lit = 0.35
		end
	elseif push > -0.35 then
		car.braking = 0
		car.lit = if car.speed < 0.5 then 0.35 else math.max(0, car.lit - dt)
	end
	if (car.lit > 0) ~= car.glow then
		car.glow = car.lit > 0
		glow(car.list, car.glow)
	end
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
	for _, car in self.cars do -- all of them first, because they look at each other below
		car.z += jump
	end
	local mine = s.speed * math.cos(s.heading)
	for _, set in self.ghosts do
		set.car, set.far = nil, math.huge
	end
	for _, car in self.cars do
		if car.placed then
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
			if far < BLUR.Near and far < set.far then
				set.car, set.far = car, far
			end
		end
	end
	for _, set in self.ghosts do
		local car = set.car
		local streak = if car then math.abs(mine - car.speed * car.lane.way) * shutter * c.Smear else 0
		local show = if streak < 0.03 then 0 else math.clamp((BLUR.Near - set.far) / BLUR.Fade, 0, 1)
		if show == 0 then
			if set.used then
				set.used = nil
				workspace:BulkMoveTo(set.parts, set.away, Enum.BulkMoveMode.FireCFrameChanged)
			end
			continue
		end
		set.shown = math.min(show, (if set.used == car then set.shown else 0) + dt / TAKEOVER)
		local shown = math.round(set.shown * 20) / 20
		-- Right behind a truck its flat back fills your view, and six copies of it look like stacked blocks.
		-- Its real blur there is tiny anyway: you look along the way it moves. Next to it they come back.
		if car.long > 10 and set.far > 0 and math.abs(s.x - car.x) < 2.6 then
			shown *= math.clamp((set.far - 7) / 14, 0, 1)
			shown = math.round(shown * 20) / 20
		end
		if shown ~= set.last then
			set.last = shown
			for i, layer in set.layers do
				for _, body in layer do
					body.part.Transparency = solid(i, body.look, shown)
				end
			end
		end
		local n = 0
		for i, layer in set.layers do
			local frame = car.frame + V(0, 0, spot(i) * streak * S)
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
