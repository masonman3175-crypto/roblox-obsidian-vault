-- Wind turbines on the right and a power line on the left. They come and go, each at its own pace:
-- every new stretch of road, far off in the fog, gets them or doesn't.
local Config = require(script.Parent.BikeConfig)
local Land = require(script.Parent.Land)
local Meshes = script.Parent.WorldMeshes

local Landmarks = {}
Landmarks.__index = Landmarks

local S = Config.StudsPerMeter
local V = Vector3.new
local COPIES = 2 -- loops each way
local TURBINES = { { 225, -150, 1, 14 }, { 390, 20, 1.05, 14 } } -- { x, z, size, degrees turned }. One per loop, taking turns
-- Seconds: { shortest, longest } time they are there, then gone. first = how long the start lasts.
local TIMES = {
	turbines = { on = { 25, 35 }, off = { 105, 140 }, first = 35, start = false },
	line = { on = { 80, 120 }, off = { 35, 55 }, first = 70, start = true },
}
local HUB = V(0, 100, -4.4) -- m, the middle of the blades, seen from the foot
local SPIN = 0.9 -- radians per second
local LINE = { V(-112, 0, -180), V(-112, 0, 0), V(-112, 0, 180), V(-112, 0, 360) } -- the last one is the first of the next loop

local ARMS = { { 27, 6.5 }, { 33.5, 8.5 }, { 40, 5.5 } } -- m: height, how far out the wires hang
local SAG = 6 -- m
local WIRE = 0.1 -- m thick. Far away it is drawn wider but fainter, or it breaks up into dashes.
local PIXEL = 0.0017 -- how wide one dot on the screen is, per meter away
local CLEAR = 13 -- m without trees next to the wires

-- Is this under the wires? Nobody lets trees grow there.
function Landmarks.near(x)
	return math.abs(x - LINE[1].X) < CLEAR
end

function Landmarks.new(folder, loop)
	local self = setmetatable({ rotors = {}, targets = {}, hubs = {}, wires = {}, turn = 0, z = 0, random = Random.new() }, Landmarks)
	self.copies = {} -- what stands in each repeat of the road
	self.plan = {} -- lap -> what is there. Kept, so it's the same if you turn around.
	self.now = {}
	for name, times in TIMES do
		self.now[name] = { on = times.start, till = os.clock() + times.first }
	end
	local function mesh(name, frame, size, color)
		local p = Meshes[name]:Clone()
		p.Size *= S * size
		p.CFrame = frame * CFrame.new(p:GetAttribute("Offset") * S * size)
		p.Color = color
		p.Parent = folder
		return p
	end
	local wires = Instance.new("Part")
	wires.Name = "PowerLines"
	wires.Anchored, wires.Transparency, wires.Size = true, 1, Vector3.one * 0.1
	wires.CanCollide, wires.CanQuery, wires.CanTouch, wires.CastShadow = false, false, false, false
	wires.Position = Vector3.zero
	wires.Parent = folder
	local function wire(a, b, copy)
		local beam, from, to = Instance.new("Beam"), Instance.new("Attachment"), Instance.new("Attachment")
		-- A Beam is a curve with two handles, a third of the way in. Lowering both makes it sag.
		local third, down = (b - a) / 3, V(0, SAG / 0.75, 0)
		from.CFrame = CFrame.fromMatrix(a * S, (third - down).Unit, Vector3.yAxis:Cross(third).Unit)
		to.CFrame = CFrame.fromMatrix(b * S, (third + down).Unit, Vector3.yAxis:Cross(third).Unit)
		from.Parent, to.Parent = wires, wires
		beam.Attachment0, beam.Attachment1 = from, to
		beam.CurveSize0, beam.CurveSize1 = (third - down).Magnitude * S, (third + down).Magnitude * S
		beam.Segments = 14
		beam.FaceCamera, beam.LightInfluence = true, 1
		beam.Color = ColorSequence.new(Color3.fromRGB(38, 40, 43))
		beam.Parent = wires
		table.insert(self.wires, { beam = beam, from = a * S, to = b * S })
		table.insert(copy.beams, beam)
	end
	local function line(spots, shift, copy)
		local feet = {}
		for i, spot in spots do
			feet[i] = V(spot.X, Land.height(spot.X, spot.Z, loop), spot.Z + shift)
		end
		local way = (feet[#feet] - feet[1]) * V(1, 0, 1)
		local frame = CFrame.lookAlong(Vector3.zero, way)
		for i = 1, #feet do
			copy.pylons[i] = mesh("Pylon", frame + feet[i] * S, 1, Color3.fromRGB(104, 108, 112))
		end
		for i = 1, #feet - 1 do
			wire(feet[i] + V(0, 44, 0), feet[i + 1] + V(0, 44, 0), copy)
			for _, arm in ARMS do
				for _, side in { -arm[2], arm[2] } do
					local off = frame.RightVector * side + V(0, arm[1] - 2, 0)
					wire(feet[i] + off, feet[i + 1] + off, copy)
				end
			end
		end
	end
	for number = -COPIES, COPIES do
		local shift = number * loop
		local copy = { pylons = {}, beams = {}, turbines = {} }
		self.copies[number] = copy
		line(LINE, shift, copy)
		for i, spot in TURBINES do
			local foot = CFrame.new(V(spot[1], Land.Plain, spot[2] + shift) * S) * CFrame.Angles(0, math.rad(180 + spot[4]), 0)
			local white = Color3.fromRGB(205, 208, 211)
			local tower = mesh("TurbineTower", foot, spot[3], white)
			local rotor = mesh("TurbineRotor", foot, spot[3], white)
			table.insert(self.rotors, rotor)
			copy.turbines[i] = { tower, rotor }
			local hub = foot * CFrame.new(HUB * S * spot[3])
			-- The same turbine in every loop turns the same way, so the jump back is not seen.
			table.insert(self.hubs, { frame = hub, blades = hub:ToObjectSpace(rotor.CFrame), start = i * 1.3, speed = SPIN * (1 + 0.07 * i) })
		end
	end
	return self
end

-- Is there one right now? Moves on to the next stretch of time when this one is over.
function Landmarks:there(name)
	local now = self.now[name]
	while os.clock() > now.till do
		now.on = not now.on
		local span = TIMES[name][if now.on then "on" else "off"]
		now.till += self.random:NextNumber(span[1], span[2])
	end
	return now.on
end

-- lap: how many repeats you have ridden. Forward is -z, so repeat -1 is the next lap.
function Landmarks:arrange(lap)
	for number = COPIES, -COPIES, -1 do
		if not self.plan[lap - number] then
			self.plan[lap - number] = { turbines = self:there("turbines"), line = self:there("line") }
		end
	end
	for number, copy in self.copies do
		local plan, after = self.plan[lap - number], self.plan[lap - number + 1]
		for _, beam in copy.beams do
			beam.Enabled = plan.line
		end
		for i, pylon in copy.pylons do
			-- The first one stands where the next lap's last one is, so it's only needed when that has no line.
			pylon.Transparency = if plan.line and not (i == 1 and number > -COPIES and after.line) then 0 else 1
		end
		for i, turbine in copy.turbines do
			local seen = plan.turbines and (lap - number) % #TURBINES == i - 1
			turbine[1].Transparency, turbine[2].Transparency = if seen then 0 else 1, if seen then 0 else 1
		end
	end
end

function Landmarks:update(lap)
	if lap ~= self.lap then
		self.lap = lap
		self:arrange(lap)
	end
	local now = os.clock()
	for i, hub in self.hubs do
		self.targets[i] = hub.frame * CFrame.Angles(0, 0, hub.start + now * hub.speed) * hub.blades
	end
	local eye = workspace.CurrentCamera.CFrame.Position
	local jumped = math.abs(eye.Z - self.z) > 100 * S
	self.z, self.turn = eye.Z, (self.turn + 1) % 12
	for i, wire in self.wires do
		if jumped or i % 12 == self.turn then
			local a = math.max(WIRE * S, (wire.from - eye).Magnitude * PIXEL)
			local b = math.max(WIRE * S, (wire.to - eye).Magnitude * PIXEL)
			wire.beam.Width0, wire.beam.Width1 = a, b
			wire.beam.Transparency = NumberSequence.new(1 - 0.75 * (WIRE * S / a) ^ 0.7, 1 - 0.75 * (WIRE * S / b) ^ 0.7)
		end
	end
	workspace:BulkMoveTo(self.rotors, self.targets, Enum.BulkMoveMode.FireCFrameChanged)
end

return Landmarks
