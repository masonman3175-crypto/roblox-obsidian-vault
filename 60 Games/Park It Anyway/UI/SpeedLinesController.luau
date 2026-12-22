--!strict
-- Anime-style screen-space speed streaks. A fixed pool of thin Frames radiates from a
-- vanishing point; each streak lives a fraction of a second, sliding outward while its
-- opacity follows sin(pi * t). A clear radius keeps the middle of the screen open.
-- Intensity comes from speed keyframes (SmoothStep) and is exponentially smoothed.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Joyride = ReplicatedStorage:WaitForChild("Joyride")
local Config = require(Joyride.Config)
local Curves = require(Joyride.AnimationCurves)

local SpeedLinesController = {}
SpeedLinesController.Intensity = 0

type Streak = { Frame: Frame, Angle: number, Radius: number, Length: number, Life: number, Age: number }
local streaks: { Streak } = {}
local gui: ScreenGui
local rng = Random.new()
local keys: { { any } } = {}

local function respawn(s: Streak)
	local C = Config.SpeedLines
	-- Bias travel toward the sides, leaving the horizon and readout unobstructed.
	local side = if rng:NextInteger(0, 1) == 0 then 0 else math.pi
	s.Angle = side + rng:NextNumber(-1.08, 1.08)
	s.Radius = rng:NextNumber(math.max(C.ClearRadius, 0.53), 0.77)
	s.Length = rng:NextNumber(C.Length[1], C.Length[2])
	s.Life = rng:NextNumber(C.Lifetime[1], C.Lifetime[2])
	s.Age = rng:NextNumber(0, s.Life * 0.5)
	s.Frame.Size = UDim2.fromOffset(10, rng:NextNumber(C.Thickness[1], C.Thickness[2]))
	s.Frame.BackgroundColor3 = C.Colors[rng:NextInteger(1, #C.Colors)]
	s.Frame.Rotation = math.deg(s.Angle)
end

function SpeedLinesController.Init()
	local C = Config.SpeedLines
	for i, k in C.Keys do
		keys[i] = { k[1], k[2], "SmoothStep" }
	end
	gui = Instance.new("ScreenGui")
	gui.Name = "JoyrideSpeedLines"
	gui.IgnoreGuiInset = true
	gui.ResetOnSpawn = false
	gui.DisplayOrder = -1 -- under the HUD
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	for _ = 1, C.Count do
		local f = Instance.new("Frame")
		f.AnchorPoint = Vector2.new(0.5, 0.5)
		f.BorderSizePixel = 0
		f.BackgroundTransparency = 1
		-- Taper: transparent inner tip -> solid body -> soft outer end.
		local g = Instance.new("UIGradient")
		g.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.45, 0.1),
			NumberSequenceKeypoint.new(0.85, 0.35),
			NumberSequenceKeypoint.new(1, 1),
		})
		g.Parent = f
		local corner = Instance.new("UICorner")
		corner.CornerRadius = UDim.new(1, 0)
		corner.Parent = f
		f.Parent = gui
		local s: Streak = { Frame = f, Angle = 0, Radius = 0, Length = 0, Life = 1, Age = 0 }
		respawn(s)
		table.insert(streaks, s)
	end
end

function SpeedLinesController.Step(dt: number, speed: number, boost: number)
	local C = Config.SpeedLines
	if not C.Enabled then
		gui.Enabled = false
		return
	end
	local target = math.clamp(Curves.EvaluateKeys(keys, speed) + boost * C.ComboBoost, 0, 1)
	if game:GetService("GuiService").ReducedMotionEnabled or speed <= 0 then target = 0 end
	local intensity = Curves.ExpSmooth(SpeedLinesController.Intensity, target, C.Response * 2, dt)
	SpeedLinesController.Intensity = intensity
	if intensity < 0.005 then
		if gui.Enabled then
			gui.Enabled = false
		end
		return
	end
	gui.Enabled = true
	local cam = workspace.CurrentCamera
	local vp = cam.ViewportSize
	local center = Vector2.new(vp.X * C.VanishingPoint.X, vp.Y * C.VanishingPoint.Y)
	if vp.X < 1 or vp.Y < 1 then return end
	local active = math.ceil(#streaks * math.sqrt(intensity))
	for i, s in streaks do
		s.Age += dt * (1 + 0.35 * intensity)
		if s.Age >= s.Life then
			respawn(s)
			s.Age = 0
		end
		if i > active then
			s.Frame.BackgroundTransparency = 1
			continue
		end
		local t = s.Age / s.Life
		local dir = Vector2.new(math.cos(s.Angle), math.sin(s.Angle))
		-- Distance along this ray to the viewport, including on ultrawide displays.
		local dx = if dir.X < 0 then center.X else vp.X - center.X
		local dy = if dir.Y < 0 then center.Y else vp.Y - center.Y
		local edge = math.min(dx / math.max(.001, math.abs(dir.X)), dy / math.max(.001, math.abs(dir.Y)))
		local r = (s.Radius + C.Travel * Curves.EaseInQuad(t)) * edge
		local len = s.Length * edge * (0.52 + 0.52 * intensity)
		local mid = center + dir * (r + len / 2)
		s.Frame.Position = UDim2.fromOffset(mid.X, mid.Y)
		s.Frame.Size = UDim2.fromOffset(len, s.Frame.Size.Y.Offset)
		s.Frame.BackgroundTransparency = 1 - C.MaxOpacity * intensity * math.sin(math.pi * t) * 0.84
	end
end

return SpeedLinesController
