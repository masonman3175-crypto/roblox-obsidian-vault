-- Black screen while the road gets built. The dashes of a lane line light up one by one.
-- RideBike does the loading and says how far it is with the player's "Loaded" attribute.
local Players = game:GetService("Players")
local ReplicatedFirst = game:GetService("ReplicatedFirst")
local TweenService = game:GetService("TweenService")

local DASHES = 14
local GIVE_UP = 75 -- s. If something breaks, don't leave the player in the dark.
local FADE = TweenInfo.new(1.2, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)

local player = Players.LocalPlayer
local gui = Instance.new("ScreenGui")
gui.Name, gui.DisplayOrder, gui.ScreenInsets, gui.ResetOnSpawn = "Loading", 100, Enum.ScreenInsets.None, false
local back = Instance.new("CanvasGroup")
back.Size, back.BackgroundColor3, back.BorderSizePixel = UDim2.fromScale(1, 1), Color3.fromRGB(8, 9, 10), 0
back.Parent = gui
local text = Instance.new("TextLabel")
text.AnchorPoint, text.Position, text.Size = Vector2.new(0.5, 1), UDim2.new(0.5, 0, 0.8, -18), UDim2.fromOffset(300, 20)
text.BackgroundTransparency, text.TextColor3, text.TextSize = 1, Color3.fromRGB(150, 153, 157), 15
text.Text, text.FontFace = "Loading", Font.fromEnum(Enum.Font.Code)
text.Parent = back
local logo = Instance.new("ImageLabel")
logo.AnchorPoint, logo.Position, logo.Size = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.45), UDim2.fromScale(0.36, 0.36)
logo.BackgroundTransparency, logo.ScaleType, logo.Image = 1, Enum.ScaleType.Fit, "rbxassetid://92242216973375"
logo.Parent = back
local row = Instance.new("Frame")
row.AnchorPoint, row.Position, row.Size = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.8), UDim2.new(0.36, 0, 0, 4)
row.BackgroundTransparency = 1
row.Parent = back
local dashes = {}
for i = 1, DASHES do
	local dash = Instance.new("Frame")
	dash.Position, dash.Size = UDim2.fromScale((i - 1) / DASHES, 0), UDim2.fromScale(0.6 / DASHES, 1)
	dash.BackgroundColor3, dash.BackgroundTransparency, dash.BorderSizePixel = Color3.fromRGB(226, 228, 230), 0.88, 0
	dash.Parent = row
	dashes[i] = dash
end
gui.Parent = player:WaitForChild("PlayerGui")
ReplicatedFirst:RemoveDefaultLoadingScreen()

local start, shown = os.clock(), 0
repeat
	local dt = task.wait()
	local loaded = player:GetAttribute("Loaded") or 0
	shown += (loaded - shown) * (1 - math.exp(-6 * dt))
	for i, dash in dashes do
		dash.BackgroundTransparency = 0.88 - 0.88 * math.clamp(shown * DASHES - i + 1, 0, 1)
	end
until loaded == 1 and shown > 0.99 or os.clock() - start > GIVE_UP
task.wait(0.4) -- the first frames after building are the slow ones
local fade = TweenService:Create(back, FADE, { GroupTransparency = 1 })
fade:Play()
fade.Completed:Wait()
gui:Destroy()
