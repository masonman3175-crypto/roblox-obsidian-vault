-- The pause menu. P opens and closes it. The ride freezes behind it, so a new field of view shows right away.
local GuiService = game:GetService("GuiService")
local UserInputService = game:GetService("UserInputService")
local Config = require(script.Parent.BikeConfig)

local PauseMenu = {}
PauseMenu.__index = PauseMenu

local PALE, GRAY = Color3.fromRGB(226, 228, 230), Color3.fromRGB(150, 153, 157) -- same as the loading screen
local LEAST, MOST = 60, 120 -- degrees up-down. 120 is the widest Roblox can go.
local WIDE, TALL = 380, 46 -- pixels, one row

local function make(class, parent, values)
	local thing = Instance.new(class)
	for name, value in values do
		thing[name] = value
	end
	thing.Parent = parent
	return thing
end

-- toggled(open): called when it opens or closes. restart(): start the ride over.
-- choices: { { name, get(), next() } }, settings you click through.
function PauseMenu.new(playerGui, toggled, restart, choices)
	local self = setmetatable({ open = false, toggled = toggled, choices = {} }, PauseMenu)
	self.gui = make("ScreenGui", playerGui, { Name = "PauseMenu", ResetOnSpawn = false, Enabled = false, DisplayOrder = 10, ScreenInsets = Enum.ScreenInsets.None })
	local dim = make("Frame", self.gui, { Name = "Dim", Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.fromRGB(8, 9, 10), BackgroundTransparency = 0.35, BorderSizePixel = 0 })

	local function page(title)
		local frame = make("Frame", dim, { Name = title, AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromScale(0.08, 0.5), Size = UDim2.fromOffset(WIDE, 0), AutomaticSize = Enum.AutomaticSize.Y, BackgroundTransparency = 1 })
		make("UIListLayout", frame, { SortOrder = Enum.SortOrder.LayoutOrder })
		local head = make("TextLabel", frame, { Text = title, Size = UDim2.new(1, 0, 0, 72), BackgroundTransparency = 1, TextColor3 = PALE, TextSize = 46, TextXAlignment = Enum.TextXAlignment.Left, TextYAlignment = Enum.TextYAlignment.Top })
		head.FontFace = Font.fromEnum(Enum.Font.BuilderSansBold)
		return frame
	end
	local function text(class, parent, words, align)
		local label = make(class, parent, { Text = words, Size = UDim2.new(1, 0, 0, TALL), BackgroundTransparency = 1, TextColor3 = GRAY, TextSize = 24, TextXAlignment = align or Enum.TextXAlignment.Left })
		label.FontFace = Font.fromEnum(Enum.Font.BuilderSansMedium)
		return label
	end
	-- A row you can click. A lane dash shows up next to the one you point at.
	local function button(parent, words, act)
		local row = text("TextButton", parent, words)
		row.Name, row.AutoButtonColor = words, false
		local dash = make("Frame", row, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(0, -14, 0.5, 0), Size = UDim2.fromOffset(28, 4), BackgroundColor3 = PALE, BorderSizePixel = 0, Visible = false })
		row.SelectionImageObject = make("Frame", nil, { BackgroundTransparency = 1 })
		local function light(on)
			return function()
				dash.Visible, row.TextColor3 = on, if on then PALE else GRAY
			end
		end
		row.MouseEnter:Connect(light(true))
		row.MouseLeave:Connect(light(false))
		row.SelectionGained:Connect(light(true))
		row.SelectionLost:Connect(light(false))
		row.Activated:Connect(act)
		return row
	end

	local main, settings = page("Paused"), page("Settings")
	local first, second
	function self.show(inSettings)
		main.Visible, settings.Visible = not inSettings, inSettings
		if UserInputService.PreferredInput == Enum.PreferredInput.Gamepad then
			GuiService.SelectedObject = if inSettings then second else first
		end
	end
	first = button(main, "Resume", function()
		self:toggle()
	end)
	button(main, "Restart", function()
		restart()
		self:toggle()
	end)
	button(main, "Settings", function()
		self.show(true)
	end)

	-- Field of view
	local camera = Config.Camera
	local normal, eye, tuckEye = camera.Fov, camera.Eye, camera.TuckEye
	local view = text("TextLabel", settings, "Field of view")
	local number = text("TextLabel", view, "", Enum.TextXAlignment.Right)
	-- Taller than the line you see, so it's easy to grab.
	local bar = make("TextButton", settings, { Name = "Bar", Text = "", AutoButtonColor = false, Selectable = false, Size = UDim2.new(1, 0, 0, 30), BackgroundTransparency = 1 })
	local line = make("Frame", bar, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromScale(0, 0.4), Size = UDim2.new(1, 0, 0, 4), BackgroundColor3 = Color3.fromRGB(70, 74, 80), BorderSizePixel = 0 })
	local full = make("Frame", line, { BackgroundColor3 = PALE, BorderSizePixel = 0 })
	local knob = make("Frame", bar, { AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.fromOffset(16, 16), BackgroundColor3 = PALE, BorderSizePixel = 0 })
	make("UICorner", knob, { CornerRadius = UDim.new(1, 0) })
	local function set(fov)
		camera.Fov = math.clamp(math.round(fov), LEAST, MOST)
		local forward = Vector3.new(0, 0, -camera.WideForward * (camera.Fov - normal))
		camera.Eye, camera.TuckEye = eye + forward, tuckEye + forward
		local share = (camera.Fov - LEAST) / (MOST - LEAST)
		number.Text = tostring(camera.Fov)
		knob.Position, full.Size = UDim2.fromScale(share, 0.4), UDim2.fromScale(share, 1)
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

	for _, choice in choices do
		local row, value
		row = button(settings, choice.name, function()
			choice.next()
			value.Text = choice.get()
		end)
		value = text("TextLabel", row, "", Enum.TextXAlignment.Right)
		value.TextColor3 = PALE
		table.insert(self.choices, { value = value, get = choice.get })
		second = second or row
	end
	button(settings, `View back to {normal}`, function()
		set(normal)
	end)
	button(settings, "Back", function()
		self.show(false)
	end)
	return self
end

function PauseMenu:toggle()
	self.open = not self.open
	self.gui.Enabled = self.open
	if self.open then
		self.show(false)
		for _, choice in self.choices do -- the keys may have changed them
			choice.value.Text = choice.get()
		end
	else
		GuiService.SelectedObject = nil
	end
	self.toggled(self.open)
end

function PauseMenu:destroy()
	for _, link in self.links do
		link:Disconnect()
	end
	self.gui:Destroy()
end

return PauseMenu
