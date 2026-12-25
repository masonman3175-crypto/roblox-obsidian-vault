-- Overpasses, big overhead signs and roadside signs. Every new repeat of the road, far off in the
-- fog, gets some of them or none. How often: Config.Roadside.
-- Each one belongs to a lap and moves with it, so the text on a sign never changes while you look at it.
local Config = require(script.Parent.BikeConfig)
local Meshes = script.Parent.BridgeMeshes -- made by Highway/export_bridge.py
local Growth = require(script.Parent.BridgeGrowth)

local Roadside = {}
Roadside.__index = Roadside

local S = Config.StudsPerMeter
local V = Vector3.new
local rgb = Color3.fromRGB
local REACH = 2 -- repeats you can see each way
local BRIDGE_Z, SIGN_Z, GANTRY_Z = -90, 150, 60 -- m, where in a repeat they stand. The bridge is between two pylons
local MIDDLE, HALF = -9.75, 26 -- m. The bridge goes this far to both sides of the middle wall
local SHADE = 10 -- m. How far the shade on the road reaches from the middle of the bridge
local TOP, WIDE = 6.5, 11 -- m: height of the road on the bridge, how wide it is
local FONT = Font.new("rbxasset://fonts/families/HighwayGothic.json")
local GREEN, WHITE, STEEL = rgb(0, 95, 67), rgb(226, 228, 226), rgb(150, 154, 157)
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
local GANTRIES = { -- { left panel, right panel }. arrows = m from the middle of the panel, each one over its lane
	{ { big = "Port Ellery", arrows = { -1.7, 1.75 } }, { tab = "EXIT 45", big = "Harlow Creek", small = "1 MILE" } },
	{ { big = "Dunmoor", arrows = { -1.7, 1.75 } }, { tab = "EXIT 48", big = "Airport", small = "2 MILES" } },
	{ { big = "Route 9 North", arrows = { -1.7, 1.75 } }, { tab = "EXIT 52", big = "Route 30", small = "2 MILES" } },
}
local BRIDGE_NAMES = { "Quarry Rd", "Old Mill Rd", "Tanner Ln", "County Rd 12" }

-- Is this where something may stand? Then no plants there. z = place in one repeat
function Roadside.near(x, z)
	if math.abs(z - BRIDGE_Z) < 23 and math.abs(x) < 165 then
		return true
	end
	return x > 0 and x < 24 and z > SIGN_Z - 4 and z < SIGN_Z + 70 -- so you can see the sign coming
end

local function part(model, size, frame, color, material)
	local p = Instance.new("Part")
	p.Anchored = true
	p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = false, false, false, false
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Size = size * S
	p.CFrame = CFrame.new(frame.Position * S) * frame.Rotation
	p.Color, p.Material = color, material
	p.Parent = model
	return p
end

local function bar(model, a, b, thick, color)
	local up = if math.abs((b - a).Unit.Y) > 0.99 then Vector3.xAxis else Vector3.yAxis
	local p = part(model, V(thick, thick, (b - a).Magnitude), CFrame.lookAt((a + b) / 2, b, up), color or STEEL, Enum.Material.Metal)
	p.MaterialVariant = "MotoRail"
	return p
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
	line.Thickness, line.Color, round.CornerRadius = edge / 2, if what.limit then INK else WHITE, UDim.new(0, edge * 2.5)
	line.Parent, round.Parent, frame.Parent = frame, frame, gui
	local function text(words, y, size, ink)
		local t = Instance.new("TextLabel")
		t.BackgroundTransparency, t.FontFace, t.TextSize, t.TextColor3, t.Text = 1, FONT, size, ink or WHITE, words
		t.Size, t.Position = UDim2.new(1, 0, 0, size), UDim2.new(0, 0, y, -size / 2)
		t.Parent = gui
		return t
	end
	if what.only then
		text(what.only, 0.5, tall * 82)
	elseif what.limit then
		text("SPEED", 0.19, 37, INK)
		text("LIMIT", 0.38, 37, INK)
		text(what.limit, 0.71, 86, INK)
	else
		text(what.big, 0.32, tall * 41)
		if what.small then
			text(what.small, 0.72, tall * 30)
		end
		for _, x in what.arrows or {} do
			-- { across, down, long, turn }: the stem and the two sides of the head
			for _, piece in { { 0, -14, 72, 90 }, { -22, 8, 74, 45 }, { 22, 8, 74, -45 } } do
				local bit = Instance.new("Frame")
				bit.AnchorPoint, bit.Size, bit.Rotation = Vector2.new(0.5, 0.5), UDim2.fromOffset(piece[3], 21), piece[4]
				bit.Position = UDim2.new(0.5, x * 130 + piece[1], 0.75, piece[2])
				bit.BackgroundColor3, bit.BorderSizePixel, bit.Parent = WHITE, 0, gui
			end
		end
	end
	gui.Parent = board
	if what.tab then
		plate(model, at + V(wide / 2 - 1.45, tall / 2 + 0.4, 0), 2.9, 0.76, { only = what.tab })
	end
end

-- Everything but the name plate is the same for every bridge, so it's built once and copied.
local whole
local function build()
	local model = Instance.new("Model")
	model.Name = "Overpass"
	local center = CFrame.new(MIDDLE * S, 0, 0)
	local back = CFrame.Angles(0, math.pi, 0) -- Roblox turns uploaded files around
	local function put(source, frame, size)
		local p = source:Clone()
		p.Size *= S * (size or 1) -- the files are in meters
		p.CFrame = frame * CFrame.new((source:GetAttribute("Offset") or Vector3.zero) * S * (size or 1))
		p.Anchored = true
		p.CanCollide, p.CanQuery, p.CanTouch = false, false, false
		p.Parent = model
		return p
	end
	for _, source in Meshes:GetChildren() do
		if string.find(source.Name, "^Bridge_") then
			put(source, center * back).CastShadow = source.Name ~= "Bridge_Steel"
		end
	end
	-- Soft shade on the road. The real shadow stays, this takes the sky's shine off the asphalt too
	local floor = part(model, V(0.1, 0.1, 0.1), CFrame.new(MIDDLE, 0, 0), INK, Enum.Material.SmoothPlastic)
	floor.Transparency = 1
	local shade, a, b = Instance.new("Beam"), Instance.new("Attachment"), Instance.new("Attachment")
	local flat = CFrame.fromMatrix(Vector3.zero, Vector3.zAxis, -Vector3.xAxis)
	a.CFrame, b.CFrame = flat + V(0, 0.03, -SHADE) * S, flat + V(0, 0.03, SHADE) * S
	a.Parent, b.Parent = floor, floor
	shade.Attachment0, shade.Attachment1 = a, b
	shade.Width0, shade.Width1 = 2 * (HALF - 2.2) * S, 2 * (HALF - 2.2) * S
	shade.FaceCamera, shade.LightInfluence, shade.Segments = false, 1, 24
	shade.CurveSize0, shade.CurveSize1 = 0, 0
	shade.Color = ColorSequence.new(Color3.new())
	shade.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.18, 0.88),
		NumberSequenceKeypoint.new(0.36, 0.58),
		NumberSequenceKeypoint.new(0.5, 0.5),
		NumberSequenceKeypoint.new(0.64, 0.58),
		NumberSequenceKeypoint.new(0.82, 0.88),
		NumberSequenceKeypoint.new(1, 1),
	})
	shade.Parent = floor
	for _, turn in { 0, math.pi } do -- the same bank on both sides, turned around, so you never see its twin at once
		local wall = center * CFrame.Angles(0, turn, 0) * CFrame.new(HALF * S, 0, 0)
		for _, name in { "Bank_Near", "Bank_Far", "Bank_Road" } do
			put(Meshes[name], wall * back).CastShadow = name == "Bank_Near"
		end
		for _, plant in Growth.plants do -- { kind, away from the bridge, to the side, height, size, turn }
			local source = script.Parent.WorldMeshes[plant[1]]
			local p = put(source, wall * CFrame.new(V(plant[2], plant[4], -plant[3]) * S) * CFrame.Angles(0, plant[6], 0), plant[5])
			local tint = if string.find(plant[1], "grass") or string.find(plant[1], "weeds") then Config.MotionBlur.TuftTint else Config.MotionBlur.PlantTint
			p.SurfaceAppearance.Color = tint:Lerp(Color3.new(), 0.25 * (plant[6] * 7 % 1))
			p.CastShadow = false
		end
		-- Guardrail along the small road, following it down
		for i = 1, #Growth.rail - 1 do
			local a, b = Growth.rail[i], Growth.rail[i + 1]
			for _, side in { -1, 1 } do
				local from, to = V(a[1], a[2], side * 4.4) * S, V(b[1], b[2], side * 4.4) * S
				local frame = wall * CFrame.lookAt((from + to) / 2, to) * CFrame.Angles(0, if side == 1 then math.pi else 0, 0)
				for name, high in { RailBeam = 0.6, RailPosts = 0.3 } do
					local p = put(script.Parent.HighwayMeshes[name], frame * CFrame.new(0, high * S, 0))
					p.Color, p.Material, p.MaterialVariant, p.CastShadow = rgb(172, 176, 179), Enum.Material.Metal, "MotoRail", false
				end
			end
		end
	end
	return model
end

local function bridge(random)
	whole = whole or build()
	local model = whole:Clone()
	-- Road name, on the side you come from
	plate(model, V(1.9, TOP - 0.16, WIDE / 2 + 0.16), 2.9, 0.6, { only = BRIDGE_NAMES[random:NextInteger(1, #BRIDGE_NAMES)] })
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
	plate(model, V(-3.5, 7.4, 0.75), 5.6, 2.6, pair[1])
	plate(model, V(5.4, 7.4, 0.75), 5.6, 2.6, pair[2])
	return model, GANTRY_Z
end

local function sign(_, number)
	local model = Instance.new("Model")
	model.Name = "RoadSign"
	local what = SIGNS[number % #SIGNS + 1]
	local wide, tall = if what.limit then 1.22 else 4.6, if what.limit then 1.52 else 2.3
	local x, y = if what.limit then 12.7 else 14.8, 2.2 + tall / 2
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
