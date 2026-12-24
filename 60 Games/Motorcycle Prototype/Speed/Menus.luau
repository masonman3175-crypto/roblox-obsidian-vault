-- Every menu: the start screen, the pause menu (P), and the black screen after a crash.
-- mode: "start", "pause", "dead", or nil while you ride.
local GuiService = game:GetService("GuiService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local Config = require(script.Parent.BikeConfig)

local Menus = {}
Menus.__index = Menus

local PALE, GRAY = Color3.fromRGB(226, 228, 230), Color3.fromRGB(150, 153, 157) -- same as the loading screen
local LEAST, MOST = 60, 120 -- degrees up-down. 120 is the widest Roblox can go.
local WIDE, TALL = 380, 46 -- pixels, one row
local KEYS = {
	{ "Gas", "W" }, { "Brake", "S" }, { "Lean", "A / D" }, { "Get low", "Shift" },
	{ "Gear down / up", "Q / E" }, { "Automatic / manual", "M" }, { "Start over", "R" }, { "Pause", "P" },
}

local function make(class, parent, values)
	local thing = Instance.new(class)
	for name, value in values do
		thing[name] = value
	end
	thing.Parent = parent
	return thing
end

local function fade(thing, seconds, values)
	local tween = TweenService:Create(thing, TweenInfo.new(seconds, Enum.EasingStyle.Sine, Enum.EasingDirection.Out), values)
	tween:Play()
	return tween
end

-- changed(mode): called every time a menu opens or closes. restart(): puts the bike back at the start.
-- choices: { { name, get(), next() } }, settings you click through.
function Menus.new(playerGui, changed, restart, choices)
	local self = setmetatable({ changed = changed, restart = restart, choices = {}, first = {}, pages = {}, sounds = {} }, Menus)
	self.gui = make("ScreenGui", playerGui, { Name = "Menus", ResetOnSpawn = false, DisplayOrder = 10, ScreenInsets = Enum.ScreenInsets.None })
	self.dim = make("CanvasGroup", self.gui, { Name = "Dim", Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.fromRGB(8, 9, 10), BackgroundTransparency = 0.35, BorderSizePixel = 0, GroupTransparency = 1, Visible = false })
	self.black = make("Frame", self.gui, { Name = "Black", Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(), BorderSizePixel = 0, Visible = false })
	for name, sound in Config.Sounds do
		self.sounds[name] = make("Sound", self.gui, { Name = name, SoundId = sound.id, Volume = sound.volume })
	end

	local function text(class, parent, words, align)
		local label = make(class, parent, { Text = words, Size = UDim2.new(1, 0, 0, TALL), BackgroundTransparency = 1, TextColor3 = GRAY, TextSize = 24, TextXAlignment = align or Enum.TextXAlignment.Left })
		label.FontFace = Font.fromEnum(Enum.Font.BuilderSansMedium)
		return label
	end
	local function page(title)
		local frame = make("Frame", self.dim, { Name = title, AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromScale(0.08, 0.5), Size = UDim2.fromOffset(WIDE, 0), AutomaticSize = Enum.AutomaticSize.Y, BackgroundTransparency = 1, Visible = false })
		make("UIListLayout", frame, { SortOrder = Enum.SortOrder.LayoutOrder })
		local head = text("TextLabel", frame, title)
		head.Size, head.TextColor3, head.TextSize, head.TextYAlignment = UDim2.new(1, 0, 0, 72), PALE, 46, Enum.TextYAlignment.Top
		head.FontFace = Font.fromEnum(Enum.Font.BuilderSansBold)
		self.pages[title] = frame
		return frame
	end
	-- A row you can click. A lane dash shows up next to the one you point at.
	local function button(parent, words, sound, act)
		local row = text("TextButton", parent, words)
		row.Name, row.AutoButtonColor = words, false
		local dash = make("Frame", row, { Name = "Dash", AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(0, -14, 0.5, 0), Size = UDim2.fromOffset(28, 4), BackgroundColor3 = PALE, BorderSizePixel = 0, Visible = false })
		row.SelectionImageObject = make("Frame", nil, { BackgroundTransparency = 1 })
		local function light(on)
			return function()
				if on and not dash.Visible then
					self:play("Hover")
				end
				dash.Visible, row.TextColor3 = on, if on then PALE else GRAY
			end
		end
		row.MouseEnter:Connect(light(true))
		row.MouseLeave:Connect(light(false))
		row.SelectionGained:Connect(light(true))
		row.SelectionLost:Connect(light(false))
		row.Activated:Connect(function()
			self:play(sound)
			act()
		end)
		self.first[parent.Name] = self.first[parent.Name] or row
		return row
	end
	local function link(parent, title)
		button(parent, title, "Open", function()
			self:show(title)
		end)
	end
	local function back(parent)
		button(parent, "Back", "Close", function()
			self:show(if self.mode == "start" then "Ready?" else "Paused")
		end)
	end

	local start = page("Ready?")
	button(start, "Ride", "Close", function()
		self:set(nil)
	end)
	link(start, "Settings")
	link(start, "Controls")

	local main = page("Paused")
	button(main, "Resume", "Close", function()
		self:set(nil)
	end)
	button(main, "Start over", "Press", function()
		restart()
		self:set(nil)
	end)
	link(main, "Settings")
	link(main, "Controls")

	local controls = page("Controls")
	for _, key in KEYS do
		text("TextLabel", text("TextLabel", controls, key[1]), key[2], Enum.TextXAlignment.Right).TextColor3 = PALE
	end
	back(controls)

	-- Field of view
	local settings = page("Settings")
	local camera = Config.Camera
	local normal, eye, tuckEye = camera.Fov, camera.Eye, camera.TuckEye
	local number = text("TextLabel", text("TextLabel", settings, "Field of view"), "", Enum.TextXAlignment.Right)
	-- Taller than the line you see, so it's easy to grab.
	local bar = make("TextButton", settings, { Name = "Bar", Text = "", AutoButtonColor = false, Selectable = false, Size = UDim2.new(1, 0, 0, 30), BackgroundTransparency = 1 })
	local line = make("Frame", bar, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromScale(0, 0.4), Size = UDim2.new(1, 0, 0, 4), BackgroundColor3 = Color3.fromRGB(70, 74, 80), BorderSizePixel = 0 })
	local full = make("Frame", line, { BackgroundColor3 = PALE, BorderSizePixel = 0 })
	local knob = make("Frame", bar, { AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.fromOffset(16, 16), BackgroundColor3 = PALE, BorderSizePixel = 0 })
	make("UICorner", knob, { CornerRadius = UDim.new(1, 0) })
	local function setView(fov)
		camera.Fov = math.clamp(math.round(fov), LEAST, MOST)
		local forward = Vector3.new(0, 0, -camera.WideForward * (camera.Fov - normal))
		camera.Eye, camera.TuckEye = eye + forward, tuckEye + forward
		local share = (camera.Fov - LEAST) / (MOST - LEAST)
		number.Text = tostring(camera.Fov)
		knob.Position, full.Size = UDim2.fromScale(share, 0.4), UDim2.fromScale(share, 1)
	end
	setView(normal)
	local function drag(input)
		setView(LEAST + (MOST - LEAST) * (input.Position.X - bar.AbsolutePosition.X) / bar.AbsoluteSize.X)
	end
	local held = false
	local function press(input)
		return input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch
	end
	bar.InputBegan:Connect(function(input)
		if press(input) then
			held = true
			self:play("Press")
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
		local value
		local row = button(settings, choice.name, "Press", function()
			choice.next()
			value.Text = choice.get()
		end)
		value = text("TextLabel", row, "", Enum.TextXAlignment.Right)
		value.TextColor3 = PALE
		table.insert(self.choices, { value = value, get = choice.get })
	end
	button(settings, `View back to {normal}`, "Press", function()
		setView(normal)
	end)
	back(settings)

	-- After a crash
	self.again = button(self.black, "Respawn?", "Press", function()
		self:respawn()
	end)
	self.again.AnchorPoint, self.again.Position, self.again.Size = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5), UDim2.fromOffset(170, 64)
	self.again.TextSize, self.again.TextXAlignment = 34, Enum.TextXAlignment.Center
	return self
end

-- loud: 0 to 1, pitch: 1 = as recorded
function Menus:play(name, loud, pitch)
	local sound, about = self.sounds[name], Config.Sounds[name]
	sound.Volume, sound.PlaybackSpeed, sound.TimePosition = about.volume * (loud or 1), pitch or 1, 0
	sound:Play()
	if about.long then
		task.delay(about.long / sound.PlaybackSpeed, sound.Stop, sound)
	end
end

function Menus:select(row)
	GuiService.SelectedObject = if row and UserInputService.PreferredInput == Enum.PreferredInput.Gamepad then row else nil
end

function Menus:show(title)
	for name, frame in self.pages do
		frame.Visible = name == title
	end
	for _, choice in self.choices do -- the keys may have changed them
		choice.value.Text = choice.get()
	end
	self:select(self.first[title])
end

function Menus:set(mode)
	self.mode = mode
	local open = mode == "start" or mode == "pause"
	self.dim.Interactable = open
	if open then
		self.dim.Visible = true
		self:show(if mode == "start" then "Ready?" else "Paused")
	else
		self:select(nil)
	end
	fade(self.dim, if open then 0.15 else 0.3, { GroupTransparency = if open then 0 else 1 }).Completed:Once(function(state)
		if state == Enum.PlaybackState.Completed then
			self.dim.Visible = self.mode == "start" or self.mode == "pause"
		end
	end)
	self.changed(mode)
end

-- The P key
function Menus:toggle()
	if self.mode == nil then
		self:play("Open")
		self:set("pause")
	elseif self.mode == "pause" then
		self:play("Close")
		self:set(nil)
	end
end

-- Straight to black. The button fades in after a moment.
function Menus:die()
	self:set("dead")
	self:play("Dead")
	self.black.BackgroundTransparency, self.black.Visible = 0, true
	self.again.Visible, self.again.Dash.Visible, self.again.TextColor3, self.again.TextTransparency = false, false, GRAY, 1
	task.delay(Config.Crash.Black, function()
		self.again.Visible = true
		fade(self.again, 0.8, { TextTransparency = 0 })
		self:select(self.again)
	end)
end

function Menus:respawn()
	if self.mode ~= "dead" or not self.again.Visible then
		return
	end
	self.again.Visible = false
	self.restart()
	self:set(nil)
	fade(self.black, 0.7, { BackgroundTransparency = 1 }).Completed:Once(function()
		self.black.Visible = self.mode == "dead"
	end)
end

function Menus:destroy()
	for _, link in self.links do
		link:Disconnect()
	end
	self.gui:Destroy()
end

return Menus
