-- INSTALLED 2026-12-23, tuned against the Limitless video. "was:" = the old value, put it back to undo.
local IDS = {
	SkyboxBk = "rbxassetid://113726542589299", -- was: rbxassetid://6444884337
	SkyboxDn = "rbxassetid://93642095094622", -- was: rbxassetid://6444884785
	SkyboxFt = "rbxassetid://75919283916536", -- was: rbxassetid://6444884337
	SkyboxLf = "rbxassetid://97972217151681", -- was: rbxassetid://6444884337
	SkyboxRt = "rbxassetid://131046988182226", -- was: rbxassetid://6444884337
	SkyboxUp = "rbxassetid://115272948221287", -- was: rbxassetid://6412503613
}
for name, id in IDS do
	assert(id ~= "", "Missing image id: " .. name) -- stops before anything changes
end

local Lighting = game:GetService("Lighting")

-- LightingStyle is already Realistic and GlobalShadows already true.
Lighting.Brightness = 1.75 -- was: 2
Lighting.ExposureCompensation = -0.2 -- was: 0.25
Lighting.ShadowSoftness = 0.85 -- was: 1
Lighting.EnvironmentDiffuseScale = 0.8 -- was: 1
Lighting.EnvironmentSpecularScale = 1 -- was: 1
Lighting.Ambient = Color3.fromRGB(25, 27, 31) -- was: 84, 84, 86
Lighting.OutdoorAmbient = Color3.fromRGB(65, 69, 76) -- was: 122, 122, 124

local sky = Lighting.Sky
for name, id in IDS do
	sky[name] = id
end
sky.CelestialBodiesShown = false -- was: true
sky.SkyboxOrientation = Vector3.new(0, 0, 0) -- was: 0, 0, 0. Change Y to move the bright patch

local atmosphere = Lighting.Atmosphere
atmosphere.Density = 0.3 -- was: 0.42
atmosphere.Offset = 0 -- was: 0
atmosphere.Haze = 1 -- was: 3
atmosphere.Glare = 0 -- was: 0
atmosphere.Color = Color3.fromRGB(184, 188, 196) -- was: 168, 170, 174
atmosphere.Decay = Color3.fromRGB(140, 145, 154) -- was: 120, 122, 126

-- The photo already has clouds, and Roblox clouds looked different between shots.
workspace.Terrain.Clouds.Enabled = false -- was: true (Cover 0.97, Density 0.9, Color 150, 152, 156)

local grade = Lighting.Overcast -- the existing ColorCorrectionEffect
grade.Brightness = 0 -- was: 0
grade.Contrast = 0.04 -- was: 0.1
grade.Saturation = -0.08 -- was: -0.62
grade.TintColor = Color3.fromRGB(234, 245, 255) -- was: 250, 251, 250

--[[ TEST SET 2, not installed. Astra's values. Everything not listed stays as above.
atmosphere.Density = 0.25 -- look for: far trees and road stay clearer, but still fade to blue-gray
atmosphere.Haze = 1.4 -- look for: a softer, brighter horizon with no hard line where sky meets land
grade.Contrast = 0.06 -- look for: a bit more punch in the clouds and road, with the black gloves still readable
The new faces were matched to the installed Atmosphere, so check the low sky (130, 138, 151) again with this set.
]]
