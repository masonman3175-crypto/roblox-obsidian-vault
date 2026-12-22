--!strict
-- Minimal arcade HUD: score (top-right), live gauge (bottom-right), combo (right),
-- one centred banner at a time, plus the F3 debug overlay with scrolling target-vs-actual
-- graphs and a Park It Anyway line explaining the last sedan hit.
-- Bounces are springs, fades are eased. (Rush Hour timer/heat/health/garage UI removed.)

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Joyride = ReplicatedStorage:WaitForChild("Joyride")
local Config = require(Joyride.Config)
local Curves = require(Joyride.AnimationCurves)
local UIKit = require(Joyride:WaitForChild("UIKit"))

local HUDController = {}

local U = Config.UI
local Glass = require(script.Parent.Glass)
local DISPLAY = Glass.Regular
local ROUND = Glass.Medium
local LABEL = UIKit.Body

local gui: ScreenGui
local clusterScales: { UIScale } = {}
local scoreLabel: TextLabel
local scoreScale: UIScale
local scoreSpring = Curves.NewSpring(14, 0.42, 1)
local Dashboard = require(script.Parent:WaitForChild("Dashboard"))
local updateDial: (number,number,boolean) -> ()
local comboFrame: Frame
local comboNumber: TextLabel
local comboWord: TextLabel
local comboScale: UIScale
local comboSpring = Curves.NewSpring(12, 0.4, 0)
local comboTimer = math.huge
local comboVisible = 0
local banner: TextLabel
local bannerScale: UIScale
local bannerT = math.huge
local bannerShown = false

local function text(parent: Instance, value: string, font: Font, size: number, color: Color3, stroke: number): TextLabel
	local l = Instance.new("TextLabel")
	l.BackgroundTransparency = 1
	l.FontFace = font
	l.Text = value
	l.TextColor3 = color
	l.TextSize = size
	l.AutomaticSize = Enum.AutomaticSize.XY
	l.Size = UDim2.fromOffset(0, 0)
	if stroke > 0 then
		local s = Instance.new("UIStroke")
		s.Thickness = stroke
		s.Color = Glass.Ink
		s.LineJoinMode = Enum.LineJoinMode.Round
		s.Parent = l
	end
	l.Parent = parent
	return l
end

local function cluster(name: string, anchor: Vector2, pos: UDim2, size: UDim2): Frame
	local f = Instance.new("Frame")
	f.Name = name
	f.BackgroundTransparency = 1
	f.AnchorPoint = anchor
	f.Position = pos
	f.Size = size
	f.Parent = gui
	local s = Instance.new("UIScale")
	s.Parent = f
	table.insert(clusterScales, s)
	return f
end

-- Debug overlay ---------------------------------------------------------------------
type Series = { Dots: { Frame }, Values: { number } }
type Graph = { Frame: Frame, Series: { Series }, Range: number, Center: number }
local debugFrame: Frame
local debugText: TextLabel
local graphs: { Graph } = {}
local debugVisible = false
local head = 0

local function makeGraph(parent: Instance, title: string, y: number, range: number, center: number, colors: { Color3 }): Graph
	local n = Config.Debug.GraphSamples
	local f = Instance.new("Frame")
	f.Size = UDim2.fromOffset(300, 64)
	f.Position = UDim2.fromOffset(8, y)
	f.BackgroundColor3 = Color3.fromRGB(20, 20, 28)
	f.BackgroundTransparency = 0.25
	f.BorderSizePixel = 0
	f.ClipsDescendants = true
	f.Parent = parent
	local zero = Instance.new("Frame")
	zero.Size = UDim2.new(1, 0, 0, 1)
	zero.Position = UDim2.fromScale(0, 0.5)
	zero.BackgroundColor3 = Color3.fromRGB(90, 90, 110)
	zero.BorderSizePixel = 0
	zero.Parent = f
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency = 1
	t.Size = UDim2.new(1, -6, 0, 14)
	t.Position = UDim2.fromOffset(4, 2)
	t.Font = Enum.Font.Code
	t.TextSize = 12
	t.TextXAlignment = Enum.TextXAlignment.Left
	t.TextColor3 = Color3.fromRGB(220, 220, 230)
	t.Text = title
	t.Parent = f
	local g: Graph = { Frame = f, Series = {}, Range = range, Center = center }
	for _, c in colors do
		local s: Series = { Dots = {}, Values = table.create(n, center) }
		for i = 1, n do
			local d = Instance.new("Frame")
			d.Size = UDim2.fromOffset(2, 2)
			d.BorderSizePixel = 0
			d.BackgroundColor3 = c
			d.Position = UDim2.new((i - 1) / n, 0, 0.5, 0)
			d.Parent = f
			s.Dots[i] = d
		end
		table.insert(g.Series, s)
	end
	table.insert(graphs, g)
	return g
end

local function buildDebug()
	debugFrame = Instance.new("Frame")
	debugFrame.Name = "DebugOverlay"
	debugFrame.BackgroundTransparency = 1
	debugFrame.Size = UDim2.fromOffset(320, 640)
	debugFrame.Position = UDim2.fromOffset(8, 50)
	debugFrame.Visible = false
	debugFrame.Parent = gui
	debugText = Instance.new("TextLabel")
	debugText.BackgroundColor3 = Color3.fromRGB(20, 20, 28)
	debugText.BackgroundTransparency = 0.25
	debugText.BorderSizePixel = 0
	debugText.Size = UDim2.fromOffset(300, 176)
	debugText.Position = UDim2.fromOffset(8, 0)
	debugText.Font = Enum.Font.Code
	debugText.TextSize = 12
	debugText.TextColor3 = Color3.fromRGB(230, 230, 240)
	debugText.TextXAlignment = Enum.TextXAlignment.Left
	debugText.TextYAlignment = Enum.TextYAlignment.Top
	debugText.Parent = debugFrame
	local yellow, blue, pink, white, green = Color3.fromRGB(255, 200, 80), Color3.fromRGB(110, 220, 255), U.Pink, Color3.new(1, 1, 1), Color3.fromRGB(120, 230, 140)
	local A = Config.Animation
	makeGraph(debugFrame, "Roll  target(yellow) actual(blue)", 182, math.rad(A.Roll.DriftMaxDegrees) * 1.2, 0, { yellow, blue })
	makeGraph(debugFrame, "Pitch target(yellow) actual(blue)", 252, math.rad(A.Pitch.BrakingDegrees) * 1.2, 0, { yellow, blue })
	makeGraph(debugFrame, "Drift blend (pink)", 322, 0.5, 0.5, { pink })
	makeGraph(debugFrame, "Cam distance 17-37 (yellow) FOV 67-98 (blue)", 392, 0.5, 0.5, { yellow, blue })
	makeGraph(debugFrame, "Speedlines(white) group(pink) slowmo(green)", 462, 0.5, 0.5, { white, pink, green })
end

function HUDController.ToggleDebug()
	if not Config.Debug.Enabled then
		return
	end
	debugVisible = not debugVisible
	debugFrame.Visible = debugVisible
end

local function pushGraph(g: Graph, values: { number })
	local n = Config.Debug.GraphSamples
	for si, s in g.Series do
		s.Values[head] = values[si] or g.Center
		for i = 1, n do
			local idx = (head + i - 1) % n + 1 -- oldest -> newest, left -> right
			local v = math.clamp((s.Values[idx] - g.Center) / g.Range, -1, 1)
			s.Dots[i].Position = UDim2.new((i - 1) / n, 0, 0.5 - v * 0.45, 0)
		end
	end
end

export type Extras = { CamDistance: number, Fov: number, SpeedLines: number, Group: number, SlowMo: number, Park: string }

local function updateDebug(dt: number, state: any, rig: any, x: Extras)
	if not debugVisible or not rig then
		return
	end
	local d = rig.Debug
	debugText.Text = string.format(
		" JOYRIDE DEBUG (F3)\n fwd %7.2f  lat %7.2f studs/s\n slip %6.1f deg  yaw %6.2f rad/s\n latAcc %7.1f  longAcc %7.1f\n roll tgt %5.2f act %5.2f  pitch tgt %5.2f act %5.2f\n drift %4.2f  cam %5.1f studs  fov %5.1f\n lines %4.2f  group %4.2f  slowmo %4.2f\n dt %5.2f ms (%3d fps)\n %s",
		state.ForwardSpeed, state.LateralSpeed, state.SlipAngleDegrees, state.YawRate,
		rig.LatAccel, rig.LongAccel,
		math.deg(d.RollTarget), math.deg(d.Roll), math.deg(d.PitchTarget), math.deg(d.Pitch),
		state.DriftBlend, x.CamDistance, x.Fov, x.SpeedLines, x.Group, x.SlowMo,
		dt * 1000, math.floor(1 / math.max(dt, 1e-3)), x.Park
	)
	head = head % Config.Debug.GraphSamples + 1
	pushGraph(graphs[1], { d.RollTarget, d.Roll })
	pushGraph(graphs[2], { d.PitchTarget, d.Pitch })
	pushGraph(graphs[3], { state.DriftBlend })
	pushGraph(graphs[4], { (x.CamDistance - 17) / 20, (x.Fov - 67) / 31 })
	pushGraph(graphs[5], { x.SpeedLines, x.Group, x.SlowMo })
end

-- Public ------------------------------------------------------------------------------
function HUDController.SetVisible(on: boolean)
	gui.Enabled = on
end

function HUDController.OnScore(score: number, combo: number, milestone: number?)
	scoreLabel.Text = tostring(score)
	scoreSpring.Velocity += if milestone then 7 else 3
	comboTimer = 0
	if combo >= 2 then
		comboNumber.Text = "x" .. combo
		comboSpring.Target = 1
		comboSpring.Velocity += if milestone then 10 else 3
		comboNumber.TextColor3 = if milestone then U.Gold else Color3.new(1, 1, 1)
	end
end

function HUDController.ShowBanner(message: string, colorKey: string, tier: number)
	banner.Text = message
	banner.TextColor3 = Glass.White
	banner.TextSize = 24 + tier * 3
	bannerT = 0
	bannerShown = true
end

function HUDController.Step(dt: number, state: any, rig: any, x: Extras)
	-- Keep the HUD a constant fraction of the screen on any resolution.
	local vp = workspace.CurrentCamera.ViewportSize
	local uiScale = math.clamp(vp.Y / 900, 0.7, 1.35)
	for _, s in clusterScales do
		s.Scale = uiScale
	end

	scoreScale.Scale = Curves.StepSpring(scoreSpring, dt)
	updateDial(dt, state.ForwardSpeed * Config.HUD.SpeedDisplayFactor, state.IsDrifting)

	comboTimer += dt
	if comboTimer > Config.Hits.ComboWindow then
		comboSpring.Target = 0
	end
	local c = Curves.StepSpring(comboSpring, dt)
	comboVisible = Curves.ExpSmooth(comboVisible, comboSpring.Target, 10, dt)
	comboScale.Scale = math.max(c, 0) * (1 + 0.35 * x.Group)
	comboFrame.Visible = c > 0.02 or comboSpring.Target > 0
	comboNumber.TextTransparency = 1 - comboVisible
	comboWord.TextTransparency = 1 - comboVisible

	-- Banner: EaseOutBack pop (0.22 s), hold, EaseInQuad fade (0.25 s).
	if bannerShown then
		bannerT += dt
		local hold = U.BannerHold
		local popT, fadeT = 0.22, 0.25
		if bannerT < popT then
			bannerScale.Scale = .96 + .04 * bannerT / popT
			banner.TextTransparency = 0
		elseif bannerT < popT + hold then
			bannerScale.Scale = 1
		elseif bannerT < popT + hold + fadeT then
			local f = Curves.EaseInQuad((bannerT - popT - hold) / fadeT)
			bannerScale.Scale = 1
			banner.TextTransparency = f
		else
			bannerShown = false
			banner.TextTransparency = 1
		end
		(banner:FindFirstChildOfClass("UIStroke") :: UIStroke).Transparency = banner.TextTransparency
	end

	updateDebug(dt, state, rig, x)
end

function HUDController.Init()
	gui = Instance.new("ScreenGui")
	gui.Name = "JoyrideHUD"
	gui.ResetOnSpawn = false
	gui.IgnoreGuiInset = false
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")

	local sc = cluster("Score", Vector2.new(1, 0), UDim2.new(1, -20, 0, 14), UDim2.fromOffset(164, 52))
 scoreLabel = Dashboard.score(sc)
 scoreScale = Instance.new("UIScale")
 scoreScale.Parent = scoreLabel
 updateDial = Dashboard.new(gui, Config.Vehicle.Speed.MaxForward * Config.HUD.SpeedDisplayFactor)

 comboFrame = cluster("Combo", Vector2.new(1, 0.5), UDim2.new(1, -24, 0.42, 0), UDim2.fromOffset(220, 90))
	comboFrame.Visible = false
	comboScale = comboFrame:FindFirstChildOfClass("UIScale") :: UIScale
	table.remove(clusterScales) -- combo scale is animated, not resolution-driven
	comboNumber = text(comboFrame, "x2", DISPLAY, 44, Glass.White, 1)
	comboNumber.AnchorPoint = Vector2.new(1, 0)
	comboNumber.Position = UDim2.new(1, 0, 0, 0)
	comboWord = text(comboFrame, "Combo", ROUND, 17, Glass.White, 1)
	comboWord.AnchorPoint = Vector2.new(1, 0)
	comboWord.Position = UDim2.new(1, -2, 0, 46)

	banner = text(gui, "", ROUND, 30, Glass.White, 1)
	banner.AnchorPoint = Vector2.new(0.5, 0.5)
	banner.Position = UDim2.fromScale(0.5, 0.2)
	banner.TextTransparency = 1
	banner.Rotation = 0
	bannerScale = Instance.new("UIScale")
	bannerScale.Parent = banner

	buildDebug()
end

return HUDController
