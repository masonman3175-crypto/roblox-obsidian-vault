-- Overpasses, big overhead signs and roadside signs. Every new repeat of the road, far off in the
-- fog, gets some of them or none. How often: Config.Roadside.
-- Each one belongs to a lap and moves with it, so the text on a sign never changes while you look at it.
local Config = require(script.Parent.BikeConfig)

local Roadside = {}
Roadside.__index = Roadside

local S = Config.StudsPerMeter
local V = Vector3.new
local rgb = Color3.fromRGB
local REACH = 2 -- repeats you can see each way
local BRIDGE_Z, SIGN_Z, GANTRY_Z = -90, 150, 60 -- m, where in a repeat they stand. The bridge is between two pylons
local MIDDLE, HALF = -9.75, 26 -- m. The bridge goes this far to both sides of the middle wall
local CLEAR, DECK, WIDE = 5.4, 1.3, 11 -- m: room under the bridge, how thick, how wide its road is
local TOP = CLEAR + DECK
local FONT = Font.new("rbxasset://fonts/families/HighwayGothic.json")
local GREEN, WHITE, STEEL = rgb(0, 84, 58), rgb(226, 228, 226), rgb(112, 116, 119)
local CONCRETE, STAINED = rgb(142, 139, 131), rgb(104, 102, 97)
local ARROW = "\u{2193}"
local INK = rgb(20, 20, 20)

-- All places are made up. big = town, small = the line under it, tab = the little plate on top
local SIGNS = {
	{ tab = "EXIT 41", big = "Pine Hollow", small = "1 MILE" },
	{ tab = "EXIT 44", big = "Harlow Creek", small = "2 MILES" },
	{ big = "Rest Area", small = "NEXT RIGHT" },
	{ tab = "EXIT 47", big = "Mill Road", small = "1/2 MILE" },
	{ limit = "65" },
	{ big = "Dunmoor  18", small = "Port Ellery  52" },
	{ limit = "65" },
}
local GANTRIES = { -- { left panel, right panel }
	{ { big = "Port Ellery", small = ARROW .. "        " .. ARROW }, { tab = "EXIT 45", big = "Harlow Creek", small = "1 MILE" } },
	{ { big = "Dunmoor", small = ARROW .. "        " .. ARROW }, { tab = "EXIT 48", big = "Airport", small = "EXIT ONLY  " .. ARROW, yellow = true } },
	{ { big = "Route 9 North", small = ARROW .. "        " .. ARROW }, { tab = "EXIT 52", big = "Route 30", small = "2 MILES" } },
}
local BRIDGE_NAMES = { "Quarry Rd", "Old Mill Rd", "Tanner Ln", "County Rd 12" }

-- Is this where something may stand? Then no plants there. z = place in one repeat
function Roadside.near(x, z)
	if math.abs(z - BRIDGE_Z) < 19 and math.abs(x) < 165 then
		return true
	end
	return x > 0 and x < 24 and z > SIGN_Z - 4 and z < SIGN_Z + 70 -- so you can see the sign coming
end

local function part(model, size, frame, color, material, class)
	local p = Instance.new(class or "Part")
	p.Anchored = true
	p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = false, false, false, false
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Size = size * S
	p.CFrame = CFrame.new(frame.Position * S) * frame.Rotation
	p.Color, p.Material = color, material or Enum.Material.Concrete
	p.Parent = model
	return p
end

local function bar(model, a, b, thick, color)
	local up = if math.abs((b - a).Unit.Y) > 0.99 then Vector3.xAxis else Vector3.yAxis
	return part(model, V(thick, thick, (b - a).Magnitude), CFrame.lookAt((a + b) / 2, b, up), color or STEEL, Enum.Material.Metal)
end

-- One sign plate that faces you. at = the middle of the plate. what.only = one line of text
local function plate(model, at, wide, tall, what)
	local board = part(model, V(wide, tall, 0.05), CFrame.new(at), if what.limit then WHITE else GREEN, Enum.Material.SmoothPlastic)
	local gui = Instance.new("SurfaceGui")
	gui.Face, gui.SizingMode, gui.CanvasSize = Enum.NormalId.Back, Enum.SurfaceGuiSizingMode.FixedSize, Vector2.new(wide, tall) * 130
	gui.LightInfluence, gui.MaxDistance = 1, 900 * S
	local edge = if what.only then 8 else 12
	local frame, line, round = Instance.new("Frame"), Instance.new("UIStroke"), Instance.new("UICorner")
	frame.Size, frame.Position, frame.BackgroundTransparency = UDim2.new(1, -edge * 2, 1, -edge * 2), UDim2.fromOffset(edge, edge), 1
	line.Thickness, line.Color, round.CornerRadius = edge / 2, if what.limit then INK else WHITE, UDim.new(0, edge * 2)
	line.Parent, round.Parent, frame.Parent = frame, frame, gui
	local function text(words, y, size, ink)
		local t = Instance.new("TextLabel")
		t.BackgroundTransparency, t.FontFace, t.TextSize, t.TextColor3, t.Text = 1, FONT, size, ink or WHITE, words
		t.Size, t.Position = UDim2.new(1, 0, 0, size), UDim2.new(0, 0, y, -size / 2)
		t.Parent = gui
		return t
	end
	if what.only then
		text(what.only, 0.5, 46)
	elseif what.limit then
		text("SPEED", 0.19, 46, INK)
		text("LIMIT", 0.38, 46, INK)
		text(what.limit, 0.72, 100, INK)
	else
		text(what.big, 0.32, tall * 41)
		local small = text(what.small, 0.72, if string.find(what.small, ARROW .. " ") then 120 else tall * 30, if what.yellow then INK else nil)
		if what.yellow then
			small.BackgroundTransparency, small.BackgroundColor3 = 0, rgb(232, 178, 32)
			small.Size, small.Position = UDim2.new(1, -48, 0, 92), UDim2.new(0, 24, 0.72, -46)
		end
	end
	gui.Parent = board
	if what.tab then
		plate(model, at + V(wide / 2 - 0.85, tall / 2 + 0.29, 0), 1.7, 0.55, { only = what.tab })
	end
end

-- Earth that carries the small road up to the bridge. from, to = m from the end of the bridge, side = 1 right, -1 left
local function earth(model, side, from, to, high, low)
	local deep, core = 9, WIDE + 2 -- m
	local a, b = V(MIDDLE + side * (HALF + from), high, 0), V(MIDDLE + side * (HALF + to), low, 0)
	local long = (b - a).Magnitude
	local turn = CFrame.lookAt((a + b) / 2, b)
	local function dirt(size, offset, class)
		local p = part(model, size, turn * offset, Config.Ground[Enum.Material.Ground].color, Enum.Material.Ground, class)
		p.MaterialVariant = "MotoGrass"
	end
	dirt(V(core, deep, long), CFrame.new(0, -deep / 2, 0))
	for _, way in { 1, -1 } do -- a WedgePart is highest at its back (+Z), so its back leans on the core
		dirt(V(long, deep, deep * 1.7), CFrame.new(way * (core / 2 + deep * 0.85), -deep / 2, 0) * CFrame.Angles(0, -way * math.pi / 2, 0), "WedgePart")
	end
	local road = part(model, V(8.2, 0.1, long), turn * CFrame.new(0, 0.02, 0), rgb(92, 92, 92), Enum.Material.Asphalt)
	road.MaterialVariant = "MotoAsphalt"
end

local function bridge(random)
	local model = Instance.new("Model")
	model.Name = "Overpass"
	local function add(size, x, y, z, color)
		local p = part(model, size, CFrame.new(x, y, z), color or CONCRETE)
		p.CastShadow = true
		return p
	end
	local long = HALF * 2
	add(V(long, 0.25, WIDE - 0.6), MIDDLE, TOP - 0.125, 0)
	for z = -4, 4, 2 do -- beams you see from below
		add(V(long, DECK - 0.25, 0.55), MIDDLE, CLEAR + (DECK - 0.25) / 2, z, STAINED)
	end
	for _, side in { 1, -1 } do
		local z = side * (WIDE / 2)
		add(V(long + 1, 0.75, 0.35), MIDDLE, TOP - 0.1, z)
		part(model, V(long + 1, 0.1, 0.37), CFrame.new(MIDDLE, TOP - 0.43, z), STAINED) -- a dirty lower edge
		for _, y in { 0.35, 0.65, 0.95, 1.2 } do
			bar(model, V(MIDDLE - HALF, TOP + y, z), V(MIDDLE + HALF, TOP + y, z), if y == 1.2 then 0.09 else 0.04)
		end
		for x = -HALF, HALF, 2 do
			bar(model, V(MIDDLE + x, TOP + 0.2, z), V(MIDDLE + x, TOP + 1.2, z), 0.07)
		end
		-- The wall at the end, a ledge, and wings that hold back the earth
		local face = MIDDLE + side * (HALF - 2.2)
		add(V(2.2, CLEAR + 1, WIDE + 0.6), face + side * 1.1, (CLEAR - 1) / 2 - 0.05, 0)
		add(V(1.4, DECK + 0.1, WIDE + 0.6), face + side * 1.9, CLEAR + DECK / 2, 0)
		local tall = TOP + 1
		for _, way in { 1, -1 } do
			local wing = CFrame.new(face + side * 0.45, (TOP - 1) / 2, way * (WIDE / 2 + 0.3 + tall * 0.85)) * CFrame.Angles(0, if way == 1 then math.pi else 0, 0)
			part(model, V(0.5, tall, tall * 1.7), wing, CONCRETE, nil, "WedgePart").CastShadow = true
		end
		earth(model, side, -0.6, 22, TOP, TOP)
		earth(model, side, 22, 130, TOP, -3)
	end
	-- Pillars in the middle wall, no thicker than it, so they never stick out into your lane
	add(V(1.2, 0.95, WIDE - 1.4), MIDDLE, CLEAR - 0.48, 0)
	for z = -3.9, 3.9, 2.6 do
		local pillar = add(V(CLEAR, 0.58, 0.58), MIDDLE, CLEAR / 2 - 0.4, z)
		pillar.Shape = Enum.PartType.Cylinder
		pillar.CFrame *= CFrame.Angles(0, 0, math.pi / 2)
	end
	-- Road name, on the side you come from
	plate(model, V(1.9, TOP - 0.08, WIDE / 2 + 0.22), 2.9, 0.62, { only = BRIDGE_NAMES[random:NextInteger(1, #BRIDGE_NAMES)] })
	-- It is darker on the road underneath, softer toward both ends
	local shade = part(model, V(0.1, 0.1, 0.1), CFrame.identity, Color3.new())
	shade.Transparency = 1
	for _, half in { { -30, -11.75 }, { -7.75, 10.5 } } do
		local a, b, beam = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Beam")
		local flat, x = CFrame.fromMatrix(Vector3.zero, Vector3.zAxis, Vector3.xAxis), (half[1] + half[2]) / 2
		a.CFrame, b.CFrame = flat + V(x, 0.016, -WIDE / 2 - 3) * S, flat + V(x, 0.016, WIDE / 2 + 3) * S
		a.Parent, b.Parent = shade, shade
		beam.Attachment0, beam.Attachment1, beam.CurveSize0, beam.CurveSize1, beam.Segments = a, b, 0, 0, 20
		beam.Width0, beam.Width1 = (half[2] - half[1]) * S, (half[2] - half[1]) * S
		beam.FaceCamera, beam.LightInfluence, beam.Color = false, 0, ColorSequence.new(Color3.new())
		beam.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.3, 0.55),
			NumberSequenceKeypoint.new(0.7, 0.55),
			NumberSequenceKeypoint.new(1, 1),
		})
		beam.Parent = shade
	end
	return model, BRIDGE_Z
end

local function gantry(random, number)
	local model = Instance.new("Model")
	model.Name = "OverheadSign"
	local left, right, low, high = MIDDLE, 12.6, 7, 8.5
	for _, x in { left, right } do
		local wide = if x == left then 0.4 else 1 -- the left one stands on the narrow middle wall
		for _, z in { -0.55, 0.55 } do
			bar(model, V(x, if x == left then 1.1 else -1, z * wide), V(x, high, z), 0.2)
		end
		for y = 1.5, high - 1, 1.5 do
			bar(model, V(x, y, -0.5), V(x, y + 1.2, 0.5), 0.07)
		end
	end
	local step = (right - left) / 12
	for _, z in { -0.55, 0.55 } do
		for _, y in { low, high } do
			bar(model, V(left, y, z), V(right, y, z), 0.14)
		end
		for i = 0, 11 do
			local up = i % 2 == 0
			bar(model, V(left + i * step, if up then low else high, z), V(left + (i + 1) * step, if up then high else low, z), 0.06)
		end
	end
	local pair = GANTRIES[number % #GANTRIES + 1]
	plate(model, V(-3.5, 7.75, 0.75), 5.6, 3, pair[1])
	plate(model, V(5.4, 7.75, 0.75), 5.6, 3, pair[2])
	return model, GANTRY_Z
end

local function sign(_, number)
	local model = Instance.new("Model")
	model.Name = "RoadSign"
	local what = SIGNS[number % #SIGNS + 1]
	local wide, tall = if what.limit then 1.5 else 4.6, if what.limit then 1.9 else 2.5
	local x, y = if what.limit then 12.7 else 14.8, 2.1 + tall / 2
	plate(model, V(x, y, 0), wide, tall, what)
	for _, side in if what.limit then { 0 } else { -0.3, 0.3 } do
		bar(model, V(x + side * wide, -1.5, -0.09), V(x + side * wide, y + tall / 2 - 0.1, -0.09), 0.12)
	end
	return model, SIGN_Z
end

local MAKE = { Bridge = bridge, Gantry = gantry, Sign = sign }

function Roadside.new(folder, loop)
	local self = setmetatable({ folder = folder, loop = loop, made = {} }, Roadside)
	self:fresh()
	self:update(0)
	return self
end

-- A new ride: other gaps, other signs.
function Roadside:fresh()
	for _, thing in self.made do
		thing.model:Destroy()
	end
	self.made, self.plan, self.planned, self.lap = {}, {}, 0, nil
	self.random = Random.new()
	self.next, self.count = {}, {}
	for name, spec in Config.Roadside do
		self.next[name] = self.random:NextInteger(spec.first[1], spec.first[2])
		self.count[name] = self.random:NextInteger(0, 20)
	end
end

-- Decides what stands in every lap up to this one.
function Roadside:prepare(lap)
	while self.planned <= lap do
		local n, things = self.planned, {}
		for _, name in { "Bridge", "Gantry", "Sign" } do
			-- Never a big overhead sign and a bridge together, it would hide the bridge. It comes one lap later.
			if n >= self.next[name] and not (name == "Gantry" and things.Bridge) then
				local gap = Config.Roadside[name].every
				self.next[name] = n + self.random:NextInteger(gap[1], gap[2])
				self.count[name] += 1
				things[name] = self.count[name]
			end
		end
		self.plan[n] = things
		self.planned += 1
	end
end

-- lap: how many repeats you have ridden. Forward is -z, so the next lap stands one repeat further that way.
function Roadside:update(lap)
	if lap == self.lap then
		return
	end
	if self.lap and lap < self.lap - 1 then -- you started over
		self:fresh()
	end
	self.lap = lap
	self:prepare(lap + REACH)
	for key, thing in self.made do
		if math.abs(thing.lap - lap) > REACH then
			thing.model:Destroy()
			self.made[key] = nil
		end
	end
	for n = lap - REACH, lap + REACH do
		for name, number in self.plan[n] or {} do
			local key = `{name}{n}`
			local thing = self.made[key]
			if not thing then
				local model, z = MAKE[name](self.random, number)
				model.WorldPivot = CFrame.identity
				thing = { model = model, z = z, lap = n }
				self.made[key] = thing
			end
			thing.model:PivotTo(CFrame.new(0, 0, (thing.z + (lap - n) * self.loop) * S))
			thing.model.Parent = self.folder
		end
	end
end

return Roadside
