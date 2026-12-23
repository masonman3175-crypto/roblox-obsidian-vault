-- Overcast recipe. NOT installed. Paste into the Studio command bar (Edit mode) after Cade OKs the uploads.
-- "was:" = value on 2026-12-23, put it back to undo. Start values, not tuned in game.
local IDS = { -- paste "rbxassetid://..." from Sky/faces
	SkyboxBk = "", -- was: rbxassetid://6444884337
	SkyboxDn = "", -- was: rbxassetid://6444884785
	SkyboxFt = "", -- was: rbxassetid://6444884337
	SkyboxLf = "", -- was: rbxassetid://6444884337
	SkyboxRt = "", -- was: rbxassetid://6444884337
	SkyboxUp = "", -- was: rbxassetid://6412503613
}
for name, id in IDS do
	assert(id ~= "", "Missing image id: " .. name) -- stops before anything changes
end

local Lighting = game:GetService("Lighting")

-- LightingStyle is already Realistic and GlobalShadows already true.
Lighting.Brightness = 1.75 -- was: 2
Lighting.ExposureCompensation = 0.1 -- was: 0.25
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
grade.TintColor = Color3.new(1, 1, 1) -- was: 250, 251, 250
