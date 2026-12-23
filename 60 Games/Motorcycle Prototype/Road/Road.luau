-- PROPOSED, not installed. Would live at ReplicatedStorage.Moto.Road.
-- Visual only: Ground.height, Ground.wrap and the blur's line positions do not change.
-- Every empty id keeps today's look for that piece.
--
-- 1) Upload maps/*.png, then paste the ids below.
-- 2) Make the asphalt material ONCE in Edit mode (command bar). Game scripts are not
--    allowed to set MaterialVariant maps, so this cannot happen while playing.
--
--    local v = Instance.new("MaterialVariant")
--    v.Name = "MotoAsphalt"
--    v.BaseMaterial = Enum.Material.Asphalt
--    v.ColorMap = "rbxassetid://COLOR_ID"
--    v.NormalMap = "rbxassetid://NORMAL_ID"
--    v.RoughnessMap = "rbxassetid://ROUGHNESS_ID"
--    v.StudsPerTile = 2 / 0.28 -- 2 m, 7.142857 studs
--    v.MaterialPattern = Enum.MaterialPattern.Regular
--    v.Parent = game:GetService("MaterialService")
--
-- 3) TestGround.build(), four small edits (Road = require(script.Parent.Road)):
--    a) make add() return p
--    b) ground loop:  Road.ground(add(...same arguments...))
--    c) edge lines:   Road.solidLine(add(...same arguments...))
--    d) just before "return folder":
--         for iz = -2, 2 do
--             Road.overlay(add(Vector3.new(16, 0.01, LOOP), Vector3.new(0, -0.004, iz * LOOP), Color3.new(), Enum.Material.SmoothPlastic))
--         end
-- 4) SpeedBlur.new(), dash loop only: after strip(self.dashHolder, ...) add
--         Road.dash(self.dashes[#self.dashes].beam)

local Config = require(script.Parent.BikeConfig)

local IDS = {
	color = "", -- only checked here to know the material was made
	macro = "",
	overlay = "",
	solid = "",
	dash = "",
}

local S = Config.StudsPerMeter
local PAINT = Color3.fromRGB(196, 198, 200)

local Road = {}

-- U runs across the road (X), V runs along it (Z). Meters.
local function texture(part, id, u, v, color)
	local t = Instance.new("Texture")
	t.Face = Enum.NormalId.Top
	t.Texture = id
	t.StudsPerTileU = u * S
	t.StudsPerTileV = v * S
	t.Color3 = color or Color3.new(1, 1, 1)
	t.Parent = part
end

-- Every tile length below divides the 560 m loop, so the wrap stays invisible.
function Road.ground(part)
	if IDS.color ~= "" then
		part.Material = Enum.Material.Asphalt
		part.MaterialVariant = "MotoAsphalt"
		part.Color = Color3.new(1, 1, 1) -- the darkness is already in the color map
	end
	if IDS.macro ~= "" then
		texture(part, IDS.macro, 112, 112)
	end
end

function Road.overlay(part)
	part.Transparency = 1
	part.CastShadow = false
	if IDS.overlay ~= "" then
		texture(part, IDS.overlay, 16, 80)
	end
end

function Road.solidLine(part)
	if IDS.solid == "" then
		return
	end
	-- the texture has a clear margin, so the part is a bit wider than the paint
	part.Size = Vector3.new(0.18 * S, part.Size.Y, part.Size.Z)
	part.Transparency = 1
	texture(part, IDS.solid, 0.18, 5.6, PAINT)
end

function Road.dash(beam)
	if IDS.dash == "" then
		return
	end
	beam.Texture = IDS.dash
	beam.TextureMode = Enum.TextureMode.Stretch -- so the wear smears with the dash
	beam.TextureLength = 1
	beam.TextureSpeed = 0
	beam.Width0, beam.Width1 = 0.15 * S, 0.15 * S
end

return Road
