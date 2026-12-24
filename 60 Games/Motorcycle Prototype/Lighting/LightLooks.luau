-- Five lighting looks. L switches between them while riding. Change a number, press Play, look.
-- "old" is an exact copy of what was in the game before, so nothing is lost.
-- Bloom, sun rays, Roblox clouds and the sun disc stay off in all of them. The sky is the same too.
local Lighting = game:GetService("Lighting")
local rgb = Color3.fromRGB

local LightLooks = {}

LightLooks.Start = 5 -- which one you start with. 1 = how it was before

LightLooks.List = {
	{
		name = "old",
		light = {
			Brightness = 1.75, -- Strength of the sun behind the clouds
			ClockTime = 13, -- Where the sun is. 13 = high up
			ExposureCompensation = -0.2, -- Whole picture. Higher = brighter
			Ambient = rgb(25, 27, 31), -- Light in the darkest corners
			OutdoorAmbient = rgb(65, 69, 76), -- Light in shade outdoors
			EnvironmentDiffuseScale = 0.8, -- How much the sky lights things
			EnvironmentSpecularScale = 1, -- How much the sky shows in shiny things
			ShadowSoftness = 0.85,
		},
		air = { -- haze
			Density = 0.3, Offset = 0, Haze = 1, Glare = 0,
			Color = rgb(184, 188, 196), Decay = rgb(140, 145, 154),
		},
		grade = { Brightness = 0, Contrast = 0.04, Saturation = -0.08, TintColor = rgb(234, 245, 255) },
	},
	{
		name = "natural",
		light = {
			Brightness = 1.65, ClockTime = 13, ExposureCompensation = -0.05,
			Ambient = rgb(42, 43, 46), OutdoorAmbient = rgb(78, 79, 81),
			EnvironmentDiffuseScale = 0.9, EnvironmentSpecularScale = 1, ShadowSoftness = 1,
		},
		air = {
			Density = 0.26, Offset = 0, Haze = 1.4, Glare = 0,
			Color = rgb(200, 201, 205), Decay = rgb(154, 157, 163),
		},
		grade = { Brightness = 0, Contrast = 0.01, Saturation = -0.06, TintColor = rgb(255, 255, 255) },
	},
	{
		name = "after rain",
		light = {
			Brightness = 1.4, ClockTime = 15.5, ExposureCompensation = -0.12,
			Ambient = rgb(34, 35, 39), OutdoorAmbient = rgb(70, 71, 74),
			EnvironmentDiffuseScale = 0.85, EnvironmentSpecularScale = 1, ShadowSoftness = 1,
		},
		air = {
			Density = 0.3, Offset = 0, Haze = 1.8, Glare = 0,
			Color = rgb(192, 195, 201), Decay = rgb(145, 149, 157),
		},
		grade = { Brightness = 0, Contrast = 0.07, Saturation = -0.12, TintColor = rgb(252, 252, 255) },
	},
	{ -- "natural" with brighter haze. The haze color was what made the sky go dark at the horizon.
		name = "bright horizon",
		light = {
			Brightness = 1.65, ClockTime = 13, ExposureCompensation = -0.05,
			Ambient = rgb(42, 43, 46), OutdoorAmbient = rgb(78, 79, 81),
			EnvironmentDiffuseScale = 0.9, EnvironmentSpecularScale = 1, ShadowSoftness = 1,
		},
		air = {
			Density = 0.26, Offset = 0, Haze = 1.4, Glare = 0,
			Color = rgb(255, 255, 255), Decay = rgb(230, 232, 238),
		},
		grade = { Brightness = 0, Contrast = 0.01, Saturation = -0.06, TintColor = rgb(255, 255, 255) },
	},
	{ -- "after rain" with fog. Fog hides the sun, so the sun is weaker too.
		name = "after rain, foggy",
		mist = 0.85, -- drifting banks of mist, see Mist. 0.4 = faint, 1.2 = heavy
		light = {
			Brightness = 0.8, ClockTime = 15.5, ExposureCompensation = 0.1,
			Ambient = rgb(46, 47, 50), OutdoorAmbient = rgb(88, 89, 92),
			EnvironmentDiffuseScale = 0.9, EnvironmentSpecularScale = 1, ShadowSoftness = 1,
		},
		air = {
			Density = 0.27, Offset = 0, Haze = 1.1, Glare = 0, -- Density = how thick the fog is, Haze = how much it covers the sky
			Color = rgb(246, 243, 236), Decay = rgb(214, 213, 210),
		},
		grade = { Brightness = 0, Contrast = 0.07, Saturation = -0.12, TintColor = rgb(252, 252, 255) },
	},
}

-- Night, only behind the title screen. L doesn't reach it.
LightLooks.Title = {
	name = "title night",
	light = {
		Brightness = 0.25, ClockTime = 17.6, ExposureCompensation = -1.15,
		Ambient = rgb(20, 27, 44), OutdoorAmbient = rgb(56, 69, 100),
		EnvironmentDiffuseScale = 0.5, EnvironmentSpecularScale = 0.9, ShadowSoftness = 1,
	},
	air = {
		Density = 0.3, Offset = 0, Haze = 1.2, Glare = 0,
		Color = rgb(150, 175, 225), Decay = rgb(90, 112, 160),
	},
	grade = { Brightness = 0, Contrast = 0.12, Saturation = -0.18, TintColor = rgb(176, 202, 255) },
}

function LightLooks.apply(look)
	for target, values in { [Lighting] = look.light, [Lighting.Atmosphere] = look.air, [Lighting.Overcast] = look.grade } do
		for name, value in values do
			target[name] = value
		end
	end
	return look.name
end

return LightLooks
