-- The settings page. P opens and closes it. You keep riding, so you see every change right away.
local UserInputService = game:GetService("UserInputService")
local Config = require(script.Parent.BikeConfig)

local Settings = {}
Settings.__index = Settings

local PALE, BLUE = Color3.fromRGB(230, 235, 240), Color3.fromRGB(95, 180, 255)
local LEAST, MOST = 60, 120 -- degrees up-down. 120 is the widest Roblox can go.

local function make(class, parent, values)
	local thing = Instance.new(class)
	for name, value in values do
		thing[name] = value
	end
	thing.Parent = parent
	return thing
end

function Settings.new(playerGui)
	local self = setmetatable({}, Settings)
	local camera = Config.Camera
	local normal, eye, tuckEye = camera.Fov, camera.Eye, camera.TuckEye
	self.gui = make("ScreenGui", playerGui, { Name = "Settings", ResetOnSpawn = false, Enabled = false, DisplayOrder = 10 })
	local page = make("Frame", self.gui, {
		AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -20, 0, 20), Size = UDim2.fromOffset(340, 170),
		BackgroundColor3 = Color3.new(0, 0, 0), BackgroundTransparency = 0.3, BorderSizePixel = 0,
	})
	make("UICorner", page, { CornerRadius = UDim.new(0, 8) })
	local function text(class, words, x, y, w, align)
		return make(class, page, {
			Text = words, Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(w, 28), BackgroundTransparency = 1,
			TextColor3 = PALE, Font = Enum.Font.Code, TextSize = 17, TextXAlignment = align or Enum.TextXAlignment.Left,
		})
	end
	text("TextLabel", "SETTINGS", 20, 12, 150)
	local close = text("TextButton", "P  close", 200, 12, 120, Enum.TextXAlignment.Right)
	text("TextLabel", "Field of view", 20, 50, 200)
	local number = text("TextLabel", "", 220, 50, 100, Enum.TextXAlignment.Right)
	-- Taller than the line you see, so it's easy to grab.
	local bar = make("TextButton", page, { Text = "", AutoButtonColor = false, Position = UDim2.fromOffset(20, 80), Size = UDim2.new(1, -40, 0, 36), BackgroundTransparency = 1 })
	local line = make("Frame", bar, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromScale(0, 0.5), Size = UDim2.new(1, 0, 0, 4), BackgroundColor3 = Color3.fromRGB(70, 78, 88), BorderSizePixel = 0 })
	local full = make("Frame", line, { BackgroundColor3 = BLUE, BorderSizePixel = 0 })
	local knob = make("Frame", bar, { AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.fromOffset(16, 16), BackgroundColor3 = PALE, BorderSizePixel = 0 })
	make("UICorner", knob, { CornerRadius = UDim.new(1, 0) })
	local back = text("TextButton", `Back to {normal}`, 20, 126, 150)
	back.TextColor3 = BLUE

	local function set(fov)
		camera.Fov = math.clamp(math.round(fov), LEAST, MOST)
		local forward = Vector3.new(0, 0, -camera.WideForward * (camera.Fov - normal))
		camera.Eye, camera.TuckEye = eye + forward, tuckEye + forward
		local share = (camera.Fov - LEAST) / (MOST - LEAST)
		number.Text = tostring(camera.Fov)
		knob.Position, full.Size = UDim2.fromScale(share, 0.5), UDim2.fromScale(share, 1)
	end
	set(normal)
	local function drag(input)
		set(LEAST + (MOST - LEAST) * (input.Position.X - bar.AbsolutePosition.X) / bar.AbsoluteSize.X)
	end
	local held = false
	local function press(input)
		return input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch
	end
	bar.InputBegan:Connect(function(input)
		if press(input) then
			held = true
			drag(input)
		end
	end)
	self.links = {
		UserInputService.InputChanged:Connect(function(input)
			if held and (input.UserInputType == Enum.UserInputType.MouseMovement or input.UserInputType == Enum.UserInputType.Touch) then
				drag(input)
			end
		end),
		UserInputService.InputEnded:Connect(function(input)
			if press(input) then
				held = false
			end
		end),
	}
	back.Activated:Connect(function()
		set(normal)
	end)
	close.Activated:Connect(function()
		self:toggle()
	end)
	return self
end

function Settings:toggle()
	self.gui.Enabled = not self.gui.Enabled
end

function Settings:destroy()
	for _, link in self.links do
		link:Disconnect()
	end
	self.gui:Destroy()
end

return Settings
