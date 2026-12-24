-- The soft dark patch under the bike. A cloudy sky lights from everywhere, so the only real
-- darkness is right underneath. You can't see it from the seat, only in outside views.
-- Each patch is a stack of see-through strips, big to small, so the edge fades with no picture needed.
local Config = require(script.Parent.BikeConfig)

local ContactShadow = {}
ContactShadow.__index = ContactShadow

local S = Config.StudsPerMeter
local HEIGHT = 0.016 -- m above the road, just over the lane paint
local FRONT, REAR = -0.7285, 0.7455 -- m, where the tires touch

-- m and 0 to 1. dark = how black the middle gets.
-- Astra's sizes and 0.14 to 0.35 were tried first: you couldn't see them on dark asphalt.
local PATCHES = {
	body = { long = 2, wide = 0.85, dark = 0.6, layers = 20 },
	front = { long = 0.6, wide = 0.34, dark = 0.7, layers = 12 },
	rear = { long = 0.65, wide = 0.4, dark = 0.7, layers = 12 },
}

function ContactShadow.new()
	local self = setmetatable({ on = true, patches = {} }, ContactShadow)
	self.folder = Instance.new("Folder")
	self.folder.Name = "ContactShadow"
	for name, spec in PATCHES do
		local part = Instance.new("Part")
		part.Name = name
		part.Size, part.Transparency, part.Anchored = Vector3.one * 0.1, 1, true
		part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = false, false, false, false
		part.Parent = self.folder
		local patch = { part = part, spec = spec, strips = {} }
		local each = 1 - (1 - spec.dark) ^ (1 / spec.layers) -- together they add up to dark
		for i = 1, spec.layers do
			local size = i / spec.layers
			local a, b = Instance.new("Attachment"), Instance.new("Attachment")
			-- A flat Beam is wide along the attachment's Y, so Y lies sideways on the road.
			local flat = CFrame.fromMatrix(Vector3.zero, Vector3.zAxis, Vector3.xAxis)
			a.CFrame = flat + Vector3.new(0, i * 0.0004, -spec.long * size / 2) * S
			b.CFrame = flat + Vector3.new(0, i * 0.0004, spec.long * size / 2) * S
			a.Parent, b.Parent = part, part
			local beam = Instance.new("Beam")
			beam.Attachment0, beam.Attachment1 = a, b
			beam.CurveSize0, beam.CurveSize1, beam.Segments = 0, 0, 12
			beam.FaceCamera, beam.LightInfluence, beam.LightEmission = false, 0, 0
			beam.Color = ColorSequence.new(Color3.new())
			beam.Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0, 1),
				NumberSequenceKeypoint.new(0.25, 1 - each),
				NumberSequenceKeypoint.new(0.75, 1 - each),
				NumberSequenceKeypoint.new(1, 1),
			})
			beam.Width0, beam.Width1 = spec.wide * size * S, spec.wide * size * S
			beam.Parent = part
			table.insert(patch.strips, { beam = beam, size = size })
		end
		self.patches[name] = patch
	end
	self.folder.Parent = workspace
	return self
end

-- s: bike state. road: upright frame on the ground, meters.
-- shortcut: no fade for a wheel in the air, the bike can't lift one yet. Add it with wheelies or jumps.
function ContactShadow:update(s, road)
	self.folder.Parent = if self.on then workspace else nil
	if not self.on then
		return
	end
	local front, rear = s.roadFront, s.roadRear
	local function place(name, frame)
		frame = road * frame
		self.patches[name].part.CFrame = CFrame.new(frame.Position * S) * frame.Rotation
	end
	local tilt = CFrame.Angles(math.atan((front - rear) / (REAR - FRONT)), 0, 0)
	place("front", CFrame.new(0, front + HEIGHT + 0.004, FRONT))
	place("rear", CFrame.new(0, rear + HEIGHT + 0.004, REAR))
	-- Leaned over, the body hangs out to one side, so its patch moves and gets wider.
	local side = math.sin(s.lean)
	place("body", CFrame.new(-side * 0.3, (front + rear) / 2 + HEIGHT, 0) * tilt)
	local wide = PATCHES.body.wide + math.abs(side) * 0.5
	if math.abs(wide - (self.wide or 0)) > 0.01 then
		self.wide = wide
		for _, strip in self.patches.body.strips do
			strip.beam.Width0, strip.beam.Width1 = wide * strip.size * S, wide * strip.size * S
		end
	end
end

function ContactShadow:destroy()
	self.folder:Destroy()
end

return ContactShadow
