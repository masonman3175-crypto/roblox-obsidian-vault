-- One compact instrument. Leave the rest of the road visible.
local G = require(script.Parent.Glass)
local make = require(game.ReplicatedStorage.Joyride.UIKit).Make
local off, ud = UDim2.fromOffset, UDim2.new
local Dash = {}

function Dash.new(gui, maximum)
    local panel = make("Frame", {
        Name = "Speedometer", AnchorPoint = Vector2.new(.5, 1), Size = off(242, 68)
    }, gui)
    G.surface(panel, 16, .61)
    local scale = make("UIScale", {}, panel)
    local function fit()
        local v = gui.AbsoluteSize
        scale.Scale = math.min(v.X * .74 / 242, math.clamp(v.Y / 800, .82, 1.12))
        panel.Position = ud(.5, 0, 1, -math.clamp(math.round(v.Y * .037), 12, 38))
    end
    gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
    fit()

    local value = G.text(panel, "0", 36, off(0, 3), off(242, 44), G.Light)
    value.Name = "MPHValue"
    local unit = G.text(panel, "MPH", 12, off(0, 21), off(32, 18), G.Medium)
    unit.TextXAlignment = Enum.TextXAlignment.Left
    -- Keep the entire number and its suffix centered as digit widths change.
    local function center()
        value.Position = off(-17, 3)
        unit.Position = off(111 + math.round(value.TextBounds.X / 2), 21)
    end
    value:GetPropertyChangedSignal("TextBounds"):Connect(center)
    center()

    local track = make("Frame", {
        Name = "Track", Position = off(18, 51), Size = off(206, 3),
        BackgroundColor3 = G.White, BackgroundTransparency = .71, BorderSizePixel = 0
    }, panel)
    local fill = make("Frame", {
        Name = "Fill", Size = off(0, 3), BackgroundColor3 = G.White, BorderSizePixel = 0
    }, track)
    for _, bar in {track, fill} do
        make("UICorner", {CornerRadius = UDim.new(.5, 0)}, bar)
    end
    local fraction = 0
    local range = math.max(maximum, 1)
    return function(dt, speed)
        local mph = math.abs(speed)
        local text = tostring(math.round(mph))
        if value.Text ~= text then value.Text = text end
        local target = if mph < .5 then 0 else math.clamp(mph / range, 0, 1)
        if target == fraction then return end
        fraction += (target - fraction) * (1 - math.exp(-22 * dt))
        if math.abs(fraction - target) < .002 or mph < .5 then
            fraction = target
        end
        fill.Size = ud(fraction, 0, 1, 0)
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
