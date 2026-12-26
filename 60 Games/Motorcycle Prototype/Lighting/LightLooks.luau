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

-- Golden hour, for Sunset Wheat Hills. The sky is our own: 3D clouds from Blender (clouds.py in the vault).
-- The sun of the light stands exactly where the sun in the picture is: 17 degrees left, 6.5 up.
LightLooks.Wheat = {
	name = "golden hour",
	light = {
		Brightness = 2.8, ClockTime = 16.6, GeographicLatitude = -48, ExposureCompensation = 0,
		Ambient = rgb(56, 59, 70), OutdoorAmbient = rgb(120, 116, 124),
		EnvironmentDiffuseScale = 0.55, EnvironmentSpecularScale = 0.35, ShadowSoftness = 0.4,
	},
	air = {
		Density = 0.24, Offset = 0, Haze = 0.6, Glare = 0,
		Color = rgb(238, 207, 180), Decay = rgb(203, 158, 135),
	},
	grade = { Brightness = 0, Contrast = 0.03, Saturation = -0.04, TintColor = rgb(255, 253, 250) },
	bloom = { Intensity = 0.5, Size = 40, Threshold = 1.6 },
	sky = {
		SkyboxBk = "rbxassetid://85231682946150", SkyboxDn = "rbxassetid://134750458871497", SkyboxFt = "rbxassetid://129974458618732",
		SkyboxLf = "rbxassetid://83723662477157", SkyboxRt = "rbxassetid://92171679296962", SkyboxUp = "rbxassetid://106290084034433",
	},
}

-- The same for the test of the new Wheat Hills, with a real sunset photo as the sky (sky.py in the vault).
LightLooks.WheatTest = table.clone(LightLooks.Wheat)
LightLooks.WheatTest.name = "sky on fire"
LightLooks.WheatTest.grade = { Brightness = 0, Contrast = 0.03, Saturation = 0, TintColor = rgb(255, 250, 236) } -- a bit more yellow
LightLooks.WheatTest.sky = {
	SkyboxBk = "rbxassetid://102076661558259", SkyboxDn = "rbxassetid://74178949507876", SkyboxFt = "rbxassetid://94166159802307",
	SkyboxLf = "rbxassetid://98648753847108", SkyboxRt = "rbxassetid://132553645005978", SkyboxUp = "rbxassetid://134500193863174",
}

local usual = { sky = {}, latitude = Lighting.GeographicLatitude, stars = Lighting.Sky.StarCount } -- what the other looks use
for name in LightLooks.Wheat.sky do
	usual.sky[name] = Lighting.Sky[name]
end

function LightLooks.apply(look)
	Lighting.GeographicLatitude = usual.latitude
	for name, id in look.sky or usual.sky do
		if Lighting.Sky[name] ~= id then
			Lighting.Sky[name] = id
		end
	end
	Lighting.Sky.StarCount = if look.sky then 0 else usual.stars -- the wheat skies are photos, stars would show through
	local bloom = Lighting:FindFirstChild("SunBloom")
	if look.bloom then
		bloom = bloom or Instance.new("BloomEffect")
		bloom.Name, bloom.Intensity, bloom.Size, bloom.Threshold = "SunBloom", look.bloom.Intensity, look.bloom.Size, look.bloom.Threshold
		bloom.Parent = Lighting
	elseif bloom then
		bloom:Destroy()
	end
	for target, values in { [Lighting] = look.light, [Lighting.Atmosphere] = look.air, [Lighting.Overcast] = look.grade } do
		for name, value in values do
			target[name] = value
		end
	end
	return look.name
end

return LightLooks
