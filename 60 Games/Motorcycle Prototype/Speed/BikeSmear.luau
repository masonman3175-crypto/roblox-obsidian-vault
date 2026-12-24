-- Motion blur for the bike and hands. They ride along with you, so they only blur when your
-- head and the bike shake against each other. See-through copies are spread along the path the
-- bike just moved across your view, which mixes into a streak in the right direction.
local Config = require(script.Parent.BikeConfig)

local BikeSmear = {}
BikeSmear.__index = BikeSmear

local S = Config.StudsPerMeter
local SPOTS = { -0.5, 0.5, -0.375, 0.375, -0.25, 0.25, -0.125, 0.125 } -- where each copy sits along the streak
local BUZZ = 0.0035 -- m
local HANDS = CFrame.new(0, 0.95, -0.55) -- m, the middle of the bars, seen from the bike
local SKIP = { -- never in view from the seat, or must stay readable
	"Wheel__", "Fork__", "Dash", "screen", -- the numbers blur in BikeModel:smearDash
	 "ens_", "amber", "leather", "body__steel", "body__alloy", "body__gold",
}

local function skipped(name)
	for _, word in SKIP do
		if name:find(word, 1, true) then
			return true
		end
	end
	return false
end

function BikeSmear.new(model)
	local self = setmetatable({ model = model, copies = {}, move = Vector3.zero, turn = Vector3.zero }, BikeSmear)
	self.folder = Instance.new("Folder")
	self.folder.Name = "BikeSmear"
	self.parts, self.targets = {}, {}
	for _, source in model.folder:GetChildren() do
		if skipped(source.Name) then
			continue
		end
		for i, spot in SPOTS do
			local part = source:Clone()
			-- Front to back: the first shows 1/9, the next 1/8 of what's left, and so on down to the
			-- real bike. That gives every one an equal share.
			part.Transparency = 1 - 1 / (#SPOTS + 2 - i)
			part.CastShadow = false
			part.Parent = self.folder
			local bones = {}
			for _, bone in source:GetDescendants() do
				if bone:IsA("Bone") then
					table.insert(bones, { from = bone, to = part:FindFirstChild(bone.Name, true) })
				end
			end
			table.insert(self.parts, part)
			table.insert(self.copies, { source = source, layer = i, bones = bones })
		end
	end
	return self
end

-- bike, eye: in the world, meters. shutter: seconds, 0 = off.
function BikeSmear:update(bike, eye, shutter, dt)
	local seat = bike:ToObjectSpace(eye)
	local old = self.seat or seat
	self.seat = seat
	local axis, angle = (old:Inverse() * seat):ToAxisAngle()
	local hands = seat:PointToObjectSpace(HANDS.Position)
	local moved = old:PointToObjectSpace(HANDS.Position) - hands
	if shutter == 0 or moved.Magnitude > 0.2 then -- off, or the bike was reset
		self.move, self.turn = Vector3.zero, Vector3.zero
		self.folder.Parent = nil
		self.model:smearDash(nil)
		return
	end
	local c = Config.MotionBlur
	local scale = shutter / math.max(dt, 1 / 1000) * c.Bike
	local soft = 1 - math.exp(-dt * 40)
	self.move += (moved * scale - self.move) * soft
	self.turn += (axis * angle * scale - self.turn) * soft
	-- The tiny buzz of the engine stays sharp, and too long a streak falls apart into separate copies.
	local long = self.move.Magnitude
	local cut = math.clamp(long - BUZZ, 0, c.BikeMost) / math.max(long, 1e-6)
	self.folder.Parent = workspace
	if cut == 0 then
		self.model:smearDash(nil)
		if not self.parked then -- out of sight. Taking them out of the world and back made the game stutter.
			self.parked = true
			workspace:BulkMoveTo(self.parts, table.create(#self.parts, CFrame.new(0, -300, 0)), Enum.BulkMoveMode.FireCFrameChanged)
		end
		return
	end
	self.parked = false

	local steps = {}
	for i, spot in SPOTS do
		local turn = self.turn * spot * cut
		local spin = if turn.Magnitude > 1e-6 then CFrame.fromAxisAngle(turn.Unit, turn.Magnitude) else CFrame.identity
		-- Each copy sits a hair closer to you, so it draws over the real bike and not into it.
		local lift = Vector3.new(0, 0, 0.0003 * (#SPOTS + 1 - i))
		local step = eye * CFrame.new(hands + self.move * spot * cut + lift) * spin * CFrame.new(-hands) * eye:Inverse()
		steps[i] = CFrame.new(step.Position * S) * step.Rotation
	end
	local dash = self.model.dash.Position
	self.model:smearDash(steps[2] * dash - steps[1] * dash) -- the two ends of the streak
	for i, copy in self.copies do
		self.targets[i] = steps[copy.layer] * copy.source.CFrame
		for _, pair in copy.bones do
			pair.to.Transform = pair.from.Transform
		end
	end
	workspace:BulkMoveTo(self.parts, self.targets, Enum.BulkMoveMode.FireCFrameChanged)
end

function BikeSmear:destroy()
	self.folder:Destroy()
end

return BikeSmear
