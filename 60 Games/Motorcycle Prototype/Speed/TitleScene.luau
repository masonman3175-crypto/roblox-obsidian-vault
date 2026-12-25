-- What you see behind the title screen: the bike parked at the roadside at night.
-- Other maps have their own view and light instead, see use().
local Config = require(script.Parent.BikeConfig)
local LightLooks = require(script.Parent.LightLooks)
local HighwayTest = require(script.Parent.HighwayTest)
local Meshes = script.Parent.WorldMeshes

local TitleScene = {}
TitleScene.__index = TitleScene

local S = Config.StudsPerMeter
local V = Vector3.new
-- Numbers straight from the free camera (C in a test): spot, look, zoom
local EYE = CFrame.new(V(10.5, 0.5, 2.3) * S) * CFrame.Angles(0, math.rad(15), 0)
local ZOOM = 70

local function lamp(class, place, values)
	local part = Instance.new("Part")
	part.Name, part.Anchored, part.CanCollide, part.CanQuery, part.Transparency, part.Size = "TitleLamp", true, false, false, 1, V(0.2, 0.2, 0.2)
	part.CFrame = place
	local light = Instance.new(class)
	for name, value in values do
		light[name] = value
	end
	light.Parent = part
	return part
end

-- Real little clumps of grass where the bike is parked. The flat picture that does it on the
-- rest of the road is only good enough when you ride past.
local GRASS = { count = 900, from = -32, to = 2.2, size = { 0.1, 0.3 } } -- z in m
local TINT = { grass_a = Color3.new(1, 0.95, 0.8), grass_b = Color3.new(2.2, 2, 1.5) } -- this one's picture is dark
local function verge()
	local folder, random = Instance.new("Folder"), Random.new(4)
	folder.Name = "TitleGrass"
	for i = 1, GRASS.count do
		local out = random:NextNumber() ^ 1.3 -- 0 = at the asphalt. Most of it is close to you
		local x = 10.45 + 5 * out
		local name = if i % 3 == 0 then "grass_a" else "grass_b"
		local size = random:NextNumber(GRASS.size[1], GRASS.size[2]) * (0.6 + 0.8 * math.min(out * 4, 1)) -- shorter at the edge
		local mesh = Meshes[name]:Clone()
		mesh.Size *= S * size -- the file is in meters
		mesh.SurfaceAppearance.Color = TINT[name]:Lerp(Color3.new(), 0.35 * random:NextNumber())
		mesh.CastShadow = false -- so small that it only turned the clumps black
		mesh.CFrame = CFrame.new(V(x, HighwayTest.verge(math.max(x, 10.5)) - 0.02, GRASS.to - (GRASS.to - GRASS.from) * random:NextNumber() ^ 1.8) * S)
			* CFrame.Angles(0, random:NextNumber(0, 6.28), 0)
			* CFrame.new(mesh:GetAttribute("Offset") * S * size)
		mesh.Parent = folder
	end
	return folder
end

function TitleScene.new(model)
	local self = setmetatable({ on = false, model = model, grass = verge() }, TitleScene)
	self.lights = {
		lamp("SpotLight", CFrame.lookAt(V(11.5, 8, 1.5) * S, V(8.8, 0, -1.2) * S), { Color = Color3.fromRGB(255, 222, 180), Brightness = 4.5, Angle = 80, Range = 60, Shadows = true }), -- like a street lamp
		lamp("PointLight", CFrame.new(V(8.9, 0.85, 1.25) * S), { Color = Color3.fromRGB(255, 30, 20), Brightness = 1.9, Range = 7 }), -- tail light on the road
	}
	self.tail = model.folder:FindFirstChild("body__redLens_1", true)
	self.tailWas = { Material = self.tail.Material, Color = self.tail.Color }
	return self
end

-- title: { eye, zoom } of the map, light: its look. Nothing = the night at the highway.
function TitleScene:use(title, light)
	self:set(false, light or LightLooks.Title)
	self.title, self.light = title, light
	self.grass.Parent = nil
end

-- look: which light look to go back to
function TitleScene:set(on, look)
	if on == self.on then
		return
	end
	self.on = on
	LightLooks.apply(if on then self.light or LightLooks.Title else look)
	local night = on and not self.title
	for _, part in self.lights do
		part.Parent = if night then workspace else nil
	end
	for name, value in if night then { Material = Enum.Material.Neon, Color = Color3.fromRGB(255, 40, 30) } else self.tailWas do
		self.tail[name] = value
	end
	self:hideArms()
end

-- The arms end at the shoulders, so nobody may see them from outside.
function TitleScene:hideArms()
	for _, arm in self.model.arms do
		arm.mesh.LocalTransparencyModifier = if self.on then 1 else 0
	end
end

-- The grass stays until you have ridden away from it, and is back when you start over.
function TitleScene:update(s)
	if self.title then
		return
	end
	if self.on or math.abs(s.z) < 1 and s.speed < 1 then
		self.grass.Parent = workspace
	elseif s.z < GRASS.from - 5 or s.z > 5 then
		self.grass.Parent = nil
	end
end

function TitleScene:aim()
	local camera = workspace.CurrentCamera
	local eye = if self.title then self.title.eye else EYE
	camera.FieldOfView, camera.CFrame, camera.Focus = if self.title then self.title.zoom else ZOOM, eye, eye
end

function TitleScene:destroy()
	self.grass:Destroy()
	for _, part in self.lights do
		part:Destroy()
	end
end

return TitleScene
