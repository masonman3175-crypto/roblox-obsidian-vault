-- Studio only: fly around the road to find a good shot. C turns it on and off.
-- It shows where it is, so a screenshot is enough to put a camera in the same spot.
local UserInputService = game:GetService("UserInputService")
local Config = require(script.Parent.BikeConfig)

local FreeCam = {}
FreeCam.__index = FreeCam

local S = Config.StudsPerMeter
local HELP = "W A S D fly   Q/E down/up   arrows or right mouse to look   Shift faster   scroll zoom   H arms   C back"

function FreeCam.new(playerGui)
	local self = setmetatable({ on = false, at = Vector3.zero, pitch = 0, yaw = 0, fov = 70, arms = true }, FreeCam)
	self.gui = Instance.new("ScreenGui")
	self.gui.Name, self.gui.Enabled, self.gui.ResetOnSpawn, self.gui.DisplayOrder = "FreeCam", false, false, 20
	self.text = Instance.new("TextLabel")
	self.text.AnchorPoint, self.text.Position, self.text.Size = Vector2.new(0.5, 1), UDim2.new(0.5, 0, 1, -10), UDim2.fromOffset(980, 44)
	self.text.BackgroundColor3, self.text.BackgroundTransparency, self.text.BorderSizePixel = Color3.new(), 0.45, 0
	self.text.TextColor3, self.text.TextSize, self.text.Font = Color3.fromRGB(230, 235, 240), 15, Enum.Font.Code
	self.text.Parent, self.gui.Parent = self.gui, playerGui
	self.links = {
		UserInputService.InputChanged:Connect(function(input)
			if not self.on then
				return
			elseif input.UserInputType == Enum.UserInputType.MouseWheel then
				self.fov = math.clamp(self.fov - input.Position.Z * 3, 15, 110)
			elseif input.UserInputType == Enum.UserInputType.MouseMovement and UserInputService:IsMouseButtonPressed(Enum.UserInputType.MouseButton2) then
				self.yaw -= input.Delta.X * 0.004 * self.fov / 70
				self.pitch = math.clamp(self.pitch - input.Delta.Y * 0.004 * self.fov / 70, -1.5, 1.5)
			end
		end),
		UserInputService.InputBegan:Connect(function(input)
			if self.on and input.KeyCode == Enum.KeyCode.H then
				self:show(not self.arms)
			end
		end),
	}
	return self
end

-- The arms end at the shoulders, so from outside they look odd.
function FreeCam:show(arms)
	self.arms = arms
	for _, part in workspace:GetDescendants() do
		if part:IsA("MeshPart") and part.Name:find("^arm[LR]__") then
			part.LocalTransparencyModifier = if arms then 0 else 1
		end
	end
end

function FreeCam:set(on)
	self.on, self.gui.Enabled = on, on
	if on then
		local camera = workspace.CurrentCamera
		local look = camera.CFrame.LookVector
		self.at, self.pitch, self.yaw = camera.CFrame.Position, math.asin(look.Y), math.atan2(-look.X, -look.Z)
	else
		UserInputService.MouseBehavior = Enum.MouseBehavior.Default
	end
	self:show(not on)
end

function FreeCam:update(dt)
	local function key(name)
		return if UserInputService:IsKeyDown(Enum.KeyCode[name]) then 1 else 0
	end
	UserInputService.MouseBehavior = if UserInputService:IsMouseButtonPressed(Enum.UserInputType.MouseButton2) then Enum.MouseBehavior.LockCurrentPosition else Enum.MouseBehavior.Default
	self.yaw += (key("Left") - key("Right")) * dt * self.fov / 70
	self.pitch = math.clamp(self.pitch + (key("Up") - key("Down")) * dt * self.fov / 70, -1.5, 1.5)
	local turn = CFrame.Angles(0, self.yaw, 0) * CFrame.Angles(self.pitch, 0, 0)
	local move = Vector3.new(key("D") - key("A"), key("E") - key("Q"), key("S") - key("W"))
	self.at += turn * move * (if key("LeftShift") == 1 then 90 else 18) * dt
	self.at = Vector3.new(self.at.X, math.max(self.at.Y, 0.3), self.at.Z)
	local camera = workspace.CurrentCamera
	camera.FieldOfView = self.fov
	camera.CFrame = CFrame.new(self.at) * turn
	camera.Focus = CFrame.new(self.at)
	local m = self.at / S
	self.text.Text = string.format("%s\nspot %.1f %.1f %.1f   look %.0f %.0f   zoom %.0f", HELP, m.X, m.Y, m.Z, math.deg(self.pitch), math.deg(self.yaw), self.fov)
end

function FreeCam:destroy()
	for _, link in self.links do
		link:Disconnect()
	end
	self.gui:Destroy()
end

return FreeCam
