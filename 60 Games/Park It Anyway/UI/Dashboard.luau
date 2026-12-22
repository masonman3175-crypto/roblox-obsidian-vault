-- Unboxed instrument. All feedback is local to the HUD.
local G = require(script.Parent.Glass)
local make = require(game.ReplicatedStorage.Joyride.UIKit).Make
local guiService = game:GetService("GuiService")
local off, ud = UDim2.fromOffset, UDim2.new
local hot = Color3.fromRGB(255, 72, 68)
local Dash = {}

local function shadow(label)
    label.TextStrokeColor3 = Color3.fromRGB(16, 19, 26)
    label.TextStrokeTransparency = .76
    local layer = label:Clone()
    layer.Name = "Shadow"
    layer.TextColor3 = Color3.new()
    layer.TextTransparency = .42
    layer.TextStrokeTransparency = .88
    layer.ZIndex = label.ZIndex
    label.ZIndex += 1
    layer.Position = label.Position + off(0, 1.5)
    layer.Parent = label.Parent
    return layer
end

function Dash.new(gui, maximum)
    local panel = make("Frame", {
        Name = "Speedometer", AnchorPoint = Vector2.new(.5, 1), Size = off(242, 68),
        BackgroundTransparency = 1, BorderSizePixel = 0
    }, gui)
    local scale = make("UIScale", {}, panel)
    local base, bottom = 1, 24
    local function fit()
        local v = gui.AbsoluteSize
        base = math.min(v.X * .74 / 242, math.clamp(v.Y / 800, .82, 1.12))
        bottom = math.clamp(math.round(v.Y * .03), 10, 32)
        scale.Scale = base
        panel.Position = ud(.5, 0, 1, -bottom)
    end
    gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
    fit()

    local value = G.text(panel, "0", 39, off(-17, 2), off(242, 44), G.Regular)
    value.Name = "MPHValue"
    local unit = G.text(panel, "MPH", 13, off(0, 21), off(34, 18), G.Medium)
    unit.TextXAlignment = Enum.TextXAlignment.Left
    local shade, unitShade = shadow(value), shadow(unit)
    local function center()
        unit.Position = off(111 + math.round(value.TextBounds.X / 2), 21)
        unitShade.Position = unit.Position + off(0, 1.5)
    end
    value:GetPropertyChangedSignal("TextBounds"):Connect(center)
    center()

    local track = make("Frame", {
        Name = "Track", Position = off(18, 51), Size = off(206, 3),
        BackgroundColor3 = Color3.fromRGB(187, 193, 205), BackgroundTransparency = .43,
        BorderSizePixel = 0
    }, panel)
    make("UIStroke", {Thickness = 1, Color = G.Ink, Transparency = .59}, track)
    local fill = make("Frame", {
        Name = "Fill", Size = off(0, 3), BackgroundColor3 = G.White, BorderSizePixel = 0
    }, track)
    local range = math.max(maximum, 1)
    local limit = math.min(100 / range, 1)
    local red = make("Frame", {
        Name = "Over100", Position = ud(limit, -1, 0, 0), Size = off(0, 3),
        Visible = false, BackgroundColor3 = hot, BorderSizePixel = 0
    }, track)
    for _, bar in {track, fill, red} do
        make("UICorner", {CornerRadius = UDim.new(.5, 0)}, bar)
    end

    local fraction, phase, lastMotion = 0, 0, 0
    return function(dt, speed)
        local mph = math.abs(speed)
        local reading = math.round(mph)
        local text = tostring(reading)
        if value.Text ~= text then
            value.Text, shade.Text = text, text
            unit.TextColor3 = if reading > 100 then hot else G.White
        end
        local target = if reading == 0 then 0 else math.clamp(mph / range, 0, 1)
        if target ~= fraction then
            fraction += (target - fraction) * (1 - math.exp(-25 * dt))
            if math.abs(fraction - target) < .002 or target == 0 then fraction = target end
            local over = reading > 100 and fraction > limit
            fill.Size = ud(if over then limit else fraction, 0, 1, 0)
            red.Visible = over
            if over then red.Size = ud(fraction - limit, 1, 1, 0) end
        end
        -- Grow by up to 7% near top speed. Only the readout moves, never the camera.
        local motion = if guiService.ReducedMotionEnabled then 0 else math.clamp((fraction * range - 77) / 38, 0, 1)
        if motion > 0 or lastMotion > 0 then
            phase += dt * 48
            local amplitude = motion * motion
            scale.Scale = base * (1 + .07 * motion)
            panel.Position = ud(.5, math.sin(phase) * amplitude, 1, -bottom + math.sin(phase * 1.43) * amplitude * 1.45)
            lastMotion = motion
        end
    end
end

function Dash.score(sc)
    local plate = make("Frame", {
        Name = "ScorePlate", AnchorPoint = Vector2.new(1, 0),
        Position = ud(1, 0, 0, 0), Size = off(124, 38), Visible = false
    }, sc)
    G.surface(plate, 11, .54)
    G.text(plate, "Score", 15, off(5, 0), off(50, 38), G.Regular, G.Subtle)
    local value = G.text(plate, "0", 19, off(53, 0), off(60, 38), G.Medium)
    value.TextXAlignment = Enum.TextXAlignment.Right
    value.TextScaled = true
    make("UITextSizeConstraint", {MaxTextSize = 19}, value)
    value:GetPropertyChangedSignal("Text"):Connect(function()
        plate.Visible = value.Text ~= "0"
    end)
    return value
end

return Dash
