-- Fog that isn't the same everywhere. Two parts:
--   * Low banks of mist over the fields and sometimes the road. Each is a few soft puffs that
--     swell, sink and slide over each other all the time, so the shape keeps breaking up.
--   * The haze itself gets thicker and thinner as you ride through it.
-- Only for light looks that have a `mist` number.
local Lighting = game:GetService("Lighting")
local Config = require(script.Parent.BikeConfig)
local Land = require(script.Parent.Land)

local Mist = {}
Mist.__index = Mist

local S = Config.StudsPerMeter
local V = Vector3.new
local noise = math.noise
local BANKS, PUFFS = 24, 3 -- banks per loop, puffs in each
local SOFT = "rbxasset://textures/particles/smoke_main.dds" -- comes with Roblox

function Mist.new(loop)
	local self = setmetatable({ loop = loop, puffs = {}, time = 0, turn = 0 }, Mist)
	self.part = Instance.new("Part")
	self.part.Name = "Mist"
	self.part.Size = Vector3.one * 0.1
	self.part.Transparency = 1
	self.part.Anchored = true
	self.part.CanCollide, self.part.CanQuery, self.part.CanTouch, self.part.CastShadow = false, false, false, false
	self.part.Position = Vector3.zero
	local random = Random.new(5)
	for bank = 1, BANKS do
		local spot = random:NextNumber()
		local x = if spot < 0.45 then random:NextNumber(20, 85) elseif spot < 0.9 then random:NextNumber(-100, -40) else random:NextNumber(-12, 10)
		local z = random:NextNumber(0, loop)
		local ground = if x > 13 or x < -33 then Land.height(x, z, loop) else 0
		for _ = 1, PUFFS do
			local beam, a, b = Instance.new("Beam"), Instance.new("Attachment"), Instance.new("Attachment")
			a.Parent, b.Parent = self.part, self.part
			beam.Attachment0, beam.Attachment1 = a, b
			beam.CurveSize0, beam.CurveSize1, beam.Segments = 0, 0, 1
			beam.FaceCamera, beam.LightInfluence = true, 1
			beam.Texture, beam.TextureMode, beam.TextureLength, beam.TextureSpeed = SOFT, Enum.TextureMode.Stretch, 1, 0
			beam.Color = ColorSequence.new(Color3.fromRGB(214, 217, 222))
			beam.Transparency = NumberSequence.new(1)
			beam.Parent = self.part
			table.insert(self.puffs, {
				beam = beam, a = a, b = b, seed = #self.puffs * 3.7,
				x = x + random:NextNumber(-9, 9), z = z + random:NextNumber(-14, 14), ground = ground,
				wide = random:NextNumber(16, 38), tall = random:NextNumber(4, 9),
				thick = random:NextNumber(0.5, 1),
			})
		end
	end
	self.part.Parent = workspace
	return self
end

-- s: bike state. eye: camera in meters. look: the light look in use.
function Mist:update(s, eye, look, dt)
	self.time += dt
	self.part.Parent = if look.mist then workspace else nil
	if not look.mist then
		return
	end
	local t = self.time
	local around = 2 * math.pi * s.z / self.loop -- so nothing jumps when the road repeats
	local patch = noise(math.cos(around) * 1.6, math.sin(around) * 1.6, t * 0.03) * 2
	Lighting.Atmosphere.Density = look.air.Density * (1 + 0.3 * patch)

	local center = s.z - math.cos(s.heading) * self.loop * 0.4 -- most of them ahead of you
	self.turn = (self.turn + 1) % 8
	for i, puff in self.puffs do
		local z = puff.z + math.round((center - puff.z) / self.loop) * self.loop
		if i % 8 ~= self.turn and z == puff.shown then
			continue -- slow stuff, an eighth of them each frame is enough
		end
		puff.shown = z
		local n = puff.seed
		local x = puff.x + noise(t * 0.09, n) * 16
		local wide = puff.wide * (1 + 0.7 * noise(t * 0.13, n + 50))
		local tall = puff.tall * (1 + 0.9 * noise(t * 0.17, n + 90))
		local low = puff.ground - tall * 0.3 + noise(t * 0.12, n + 130) * 1.5
		local along = z + noise(t * 0.08, n + 170) * 16
		puff.a.Position, puff.b.Position = V(x, low + tall, along) * S, V(x, low, along) * S
		puff.beam.Width0, puff.beam.Width1 = wide * S, wide * S
		local gone = math.sqrt((x - eye.X) ^ 2 + (along - eye.Z) ^ 2)
		local shown = math.clamp((gone - 12) / 45, 0, 1) -- thins out as you ride into it, like real fog
		local pulse = 0.75 + 0.8 * noise(t * 0.15, n + 210)
		puff.beam.Transparency = NumberSequence.new(1 - math.clamp(look.mist * puff.thick * pulse * shown, 0, 1))
	end
end

function Mist:destroy()
	self.part:Destroy()
end

return Mist
