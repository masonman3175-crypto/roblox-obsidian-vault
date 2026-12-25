-- Every menu: the title screen, the pause menu (P), and the black screen after a crash.
-- The title is flat on the screen. All other pages are on a tilted board in front of the camera.
-- mode: "start", "pause", "dead", "photo" (see FreeCam), or nil while you ride.
local GuiService = game:GetService("GuiService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local Config = require(script.Parent.BikeConfig)
local player = game:GetService("Players").LocalPlayer
local Keys = require(script.Parent.Keys)
local Shop = require(script.Parent.Shop)
local Snow = require(script.Parent.Snow)

local Menus = {}
Menus.__index = Menus

local PALE, GRAY = Color3.fromRGB(226, 228, 230), Color3.fromRGB(180, 183, 187)
local LEAST, MOST = 60, 120 -- degrees up-down. 120 is the widest Roblox can go.
local WIDE, TALL, GAP = 350, 32, 4 -- pixels, one row and the space between two
local TILT = 24 -- degrees the board turns away
local BOARD = Vector2.new(780, 760) -- pixels
local MADE_FOR = 900 -- pixels. On a taller or shorter screen everything grows or shrinks with it.
local CREDITS = {
	{ "Bike", "appsnation" },
	{ "Arms", "DJMaesen" },
	{ "Cars", "comrade1280, Max-5532" },
	{ "", "roy.gearloft.in" },
	{ "Truck", "Burhan3D" },
	{ "Trees, road, sky", "Poly Haven" },
	{ "Sounds", "Pro Sound Effects" },
	{ "", "Czlopek" },
	{ "Models: CC BY 4.0, edited", "" },
}
local FONT = "rbxasset://fonts/families/Inconsolata.json"
local SIGN = Font.new("rbxasset://fonts/families/HighwayGothic.json") -- the letters on American road signs
local PLAIN, BOLD = Font.new(FONT), Font.new(FONT, Enum.FontWeight.SemiBold)

local function make(class, parent, values)
	local thing = Instance.new(class)
	for name, value in values do
		thing[name] = value
	end
	thing.Parent = parent
	return thing
end

local function fade(thing, seconds, values, direction)
	local tween = TweenService:Create(thing, TweenInfo.new(seconds, Enum.EasingStyle.Sine, direction or Enum.EasingDirection.Out), values)
	tween:Play()
	return tween
end

-- changed(mode): called every time a menu opens or closes. restart(rolling): puts the bike back at the start.
-- choices: { { name, get(), next() } }, settings you click through. map: the same, for the button on the title.
function Menus.new(playerGui, changed, restart, choices, map)
	local self = setmetatable({ changed = changed, restart = restart, choices = {}, first = {}, pages = {}, cards = {}, sounds = {}, rides = 0, night = true }, Menus)
	self.gui = make("ScreenGui", playerGui, { Name = "Menus", ResetOnSpawn = false, DisplayOrder = 10, ZIndexBehavior = Enum.ZIndexBehavior.Sibling, ScreenInsets = Enum.ScreenInsets.None })
	self.title = make("CanvasGroup", self.gui, { Name = "Title", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, GroupTransparency = 1, Visible = false })
	self.board = make("Part", nil, { Name = "MenuBoard", Anchored = true, CanCollide = false, CanTouch = false, Transparency = 1 }) -- CanQuery stays on, clicks need it
	self.surface = make("SurfaceGui", playerGui, { Name = "MenuBoard", Adornee = self.board, Face = Enum.NormalId.Back, SizingMode = Enum.SurfaceGuiSizingMode.FixedSize, CanvasSize = BOARD, LightInfluence = 0, ResetOnSpawn = false })
	self.sheet = make("CanvasGroup", self.surface, { Name = "Sheet", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, GroupTransparency = 1, Visible = false })
	self.black = make("Frame", self.gui, { Name = "Black", Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(), BorderSizePixel = 0, Visible = false })
	for name, sound in Config.Sounds do
		self.sounds[name] = make("Sound", self.gui, { Name = name, SoundId = sound.id, Volume = sound.volume })
	end

	local function text(class, parent, words, align)
		local label = make(class, parent, { Text = words, Size = UDim2.new(1, 0, 0, TALL), BackgroundTransparency = 1, TextColor3 = GRAY, FontFace = PLAIN, TextSize = 18, TextXAlignment = align or Enum.TextXAlignment.Left })
		return label
	end
	-- The see-through black window behind a row
	local function strip(row)
		row.BackgroundColor3, row.BackgroundTransparency, row.BorderSizePixel = Color3.new(), 0.45, 0
		make("UIPadding", row, { PaddingLeft = UDim.new(0, 12), PaddingRight = UDim.new(0, 12) })
		return row
	end
	local function page(title)
		local frame = make("Frame", self.sheet, { Name = title, AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 50, 0.5, 0), Size = UDim2.fromOffset(WIDE, 0), AutomaticSize = Enum.AutomaticSize.Y, BackgroundTransparency = 1, Visible = false })
		make("UIListLayout", frame, { SortOrder = Enum.SortOrder.LayoutOrder, Padding = UDim.new(0, GAP) })
		local head = text("TextLabel", frame, title)
		head.Size, head.TextColor3, head.TextSize, head.TextYAlignment = UDim2.new(1, 0, 0, 46), PALE, 32, Enum.TextYAlignment.Top
		head.FontFace = BOLD
		self.pages[title] = frame
		return frame
	end
	-- A row you can click. A lane dash shows up next to the one you point at.
	local function button(parent, words, sound, act)
		local row = strip(text("TextButton", parent, words))
		row.Name, row.AutoButtonColor = words, false
		local dash = make("Frame", row, { Name = "Dash", AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(0, -22, 0.5, 0), Size = UDim2.fromOffset(20, 3), BackgroundColor3 = PALE, BorderSizePixel = 0, Visible = false })
		row.SelectionImageObject = make("Frame", nil, { BackgroundTransparency = 1 })
		local lit = false
		local function light(on)
			return function()
				if on and not lit then
					self:play("Hover")
				end
				lit, dash.Visible, row.TextColor3 = on, on and not dash:GetAttribute("Off"), if on then PALE else GRAY
				row.BackgroundTransparency = if on then 0.25 else 0.45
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
		return button(parent, title, "Open", function()
			self:show(title)
		end)
	end
	local function back(parent)
		button(parent, "Back", "Close", function()
			self:show(if self.mode == "start" then "Start" else "Paused")
		end)
	end

	-- Title screen: two by three, and snow
	local start = make("Frame", self.title, { Name = "Start", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.32), Size = UDim2.fromOffset(510, 200), BackgroundTransparency = 1 })
	self.scale = make("UIScale", start, {})
	self.pages.Start = start
	local head = text("TextLabel", start, Config.Title, Enum.TextXAlignment.Center)
	head.Size, head.TextColor3, head.TextSize, head.FontFace = UDim2.new(1, 0, 0, 56), PALE, 58, SIGN
	local place = button(start, "Map", "Open", function()
		self:cut(function()
			map.next()
			self:refresh()
			self.changed(self.mode) -- saves it
		end)
	end)
	table.insert(self.choices, { value = place, label = "Map: ", get = map.get, next = map.next, name = map.name })
	for i, row in {
		button(start, "Ride", "Close", function()
			self:cut(function()
				self:set(nil)
			end)
		end),
		place,
		link(start, "Shop"),
		link(start, "Settings"),
		link(start, "Controls"),
		link(start, "Credits"),
	} do
		row.AnchorPoint, row.TextXAlignment = Vector2.new(0.5, 0), Enum.TextXAlignment.Center
		row.Size = UDim2.fromOffset(249, TALL + 4)
		row.Position = UDim2.new(0.5, if i % 2 == 1 then -131 else 131, 0, 72 + (i - 1) // 2 * 50)
		row.Dash:SetAttribute("Off", true) -- would end up on the button next to it
		row.UIPadding:Destroy()
	end
	self.first.Start = start.Ride
	self.name = strip(text("TextLabel", self.title, ""))
	self.name.AnchorPoint, self.name.Position, self.name.Size = Vector2.new(0, 1), UDim2.new(0, 14, 1, -14), UDim2.fromOffset(0, 26)
	self.name.AutomaticSize, self.name.TextSize, self.name.RichText = Enum.AutomaticSize.X, 15, true
	self.snow = Snow.new(self.title)

	-- Shop: pick a section and what it sells pops up next to it
	local shop = page("Shop")
	local function section(title)
		local row
		row = button(shop, title, "Open", function()
			for _, card in self.cards do
				card.Visible = card.Parent == row and not card.Visible
			end
		end)
		return row
	end
	-- get: the words on the right, like the price
	local function card(row, thing, get, picture)
		thing.Name, thing.TextColor3, thing.RichText, thing.Visible = "Card", PALE, true, false
		thing.Position, thing.Size = UDim2.fromOffset(WIDE - 12 + 10, 0), UDim2.fromOffset(330, if picture then 230 else 56)
		thing.Parent = row
		local value = text("TextLabel", thing, "", Enum.TextXAlignment.Right)
		value.Size = UDim2.fromScale(1, 1)
		table.insert(self.choices, { value = value, get = get })
		table.insert(self.cards, thing)
		if picture then
			thing.UIPadding.PaddingBottom, thing.TextYAlignment, value.TextYAlignment = UDim.new(0, 8), Enum.TextYAlignment.Bottom, Enum.TextYAlignment.Bottom
			picture.Size, picture.Parent = UDim2.new(1, 0, 1, -26), thing
		end
	end
	local function always(words)
		return function()
			return words
		end
	end
	local names = section("Name tags")
	local og = button(names, Shop.name(true), "Press", Shop.buy)
	og.Dash:SetAttribute("Off", true)
	card(names, og, Shop.state)
	local tags = section("Key tags")
	card(tags, strip(text("TextLabel", tags, "Not Real")), always("Yours"), Shop.picture("tag"))
	local bikes = section("Bikes")
	card(bikes, strip(text("TextLabel", bikes, "Superbike")), always("Yours"), Shop.picture("bike"))
	local vip = section("VIP")
	card(vip, strip(text("TextLabel", vip, "VIP")), always("Soon"))
	back(shop)

	local credits = page("Credits")
	for _, credit in CREDITS do
		text("TextLabel", strip(text("TextLabel", credits, credit[1])), credit[2], Enum.TextXAlignment.Right).TextColor3 = PALE
	end
	back(credits)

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
	button(main, "Title screen", "Close", function()
		self:cut(function()
			restart()
			self:set("start")
		end)
	end)

	local controls = page("Controls")
	-- Click a row, then press the new key
	local asking
	local function done()
		if asking then
			asking.value.Text, asking.value.TextColor3 = Keys.label(asking), PALE
			asking = nil
			task.defer(function() -- the same key press may still reach the menu keys
				self.asking = asking ~= nil
			end)
		end
	end
	for _, key in Keys.List do
		local row = button(controls, key.name, "Press", function()
			done()
			asking, self.asking = key, true
			key.value.Text, key.value.TextColor3 = "press a key", GRAY
		end)
		key.value = text("TextLabel", row, Keys.label(key), Enum.TextXAlignment.Right)
		key.value.TextColor3 = PALE
		table.insert(self.choices, { value = key.value, get = function()
			return Keys.label(key)
		end })
	end
	button(controls, "Reset keys", "Press", function()
		done()
		Keys.reset()
		self:refresh()
	end)
	back(controls)

	-- Field of view
	local settings = page("Settings")
	local camera = Config.Camera
	local normal, eye, tuckEye = camera.Fov, camera.Eye, camera.TuckEye
	local number = text("TextLabel", strip(text("TextLabel", settings, "Field of view")), "", Enum.TextXAlignment.Right)
	-- Taller than the line you see, so it's easy to grab.
	local bar = strip(make("TextButton", settings, { Name = "Bar", Text = "", AutoButtonColor = false, Selectable = false, Size = UDim2.new(1, 0, 0, TALL) }))
	local line = make("Frame", bar, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromScale(0, 0.5), Size = UDim2.new(1, 0, 0, 3), BackgroundColor3 = Color3.fromRGB(70, 74, 80), BorderSizePixel = 0 })
	local full = make("Frame", line, { BackgroundColor3 = PALE, BorderSizePixel = 0 })
	local knob = make("Frame", bar, { AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.fromOffset(13, 13), BackgroundColor3 = PALE, BorderSizePixel = 0 })
	make("UICorner", knob, { CornerRadius = UDim.new(1, 0) })
	local function setView(fov)
		camera.Fov = math.clamp(math.round(fov), LEAST, MOST)
		local forward = Vector3.new(0, 0, -camera.WideForward * (camera.Fov - normal))
		camera.Eye, camera.TuckEye = eye + forward, tuckEye + forward
		local share = (camera.Fov - LEAST) / (MOST - LEAST)
		number.Text = tostring(camera.Fov)
		knob.Position, full.Size = UDim2.fromScale(share, 0.5), UDim2.fromScale(share, 1)
	end
	setView(normal)
	local function drag()
		setView(LEAST + (MOST - LEAST) * math.clamp((self:pointer() - line.AbsolutePosition.X) / line.AbsoluteSize.X, 0, 1))
	end
	local held = false
	local function press(input)
		return input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch
	end
	bar.InputBegan:Connect(function(input)
		if press(input) then
			held = true
			self:play("Press")
			drag()
		end
	end)
	local function name()
		self.name.Text = Shop.name(player:GetAttribute("OG"))
		self:refresh()
	end
	self.links = {
		player:GetAttributeChangedSignal("OG"):Connect(name),
		UserInputService.InputBegan:Connect(function(input)
			if asking and input.UserInputType == Enum.UserInputType.Keyboard and input.KeyCode ~= Enum.KeyCode.Unknown then
				if input.KeyCode ~= Enum.KeyCode.Escape then -- Escape belongs to Roblox, here it means never mind
					Keys.set(asking, input.KeyCode)
				end
				self:play("Press")
				done()
				self:refresh()
			end
		end),
		UserInputService.InputChanged:Connect(function(input)
			if held and (input.UserInputType == Enum.UserInputType.MouseMovement or input.UserInputType == Enum.UserInputType.Touch) then
				drag()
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
		table.insert(self.choices, { value = value, get = choice.get, next = choice.next, name = choice.name })
	end
	button(settings, `View back to {normal}`, "Press", function()
		setView(normal)
	end)
	back(settings)

	name()
	self.setView = setView
	self.stopAsking = done

	-- Small reminder at the bottom for the first few rides
	self.hint = make("TextLabel", self.gui, { Name = "Hint", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -14), Size = UDim2.fromOffset(0, 26), AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = Color3.new(), BorderSizePixel = 0, TextColor3 = PALE, FontFace = PLAIN, TextSize = 15, BackgroundTransparency = 1, TextTransparency = 1, ZIndex = 0 })

	-- After a crash
	self.again = button(self.black, "Respawn?", "Press", function()
		self:respawn()
	end)
	self.again.AnchorPoint, self.again.Position, self.again.Size = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5), UDim2.fromOffset(170, 64)
	self.again.Visible = false
	self.again.TextSize, self.again.TextXAlignment = 28, Enum.TextXAlignment.Center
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

function Menus:refresh()
	for _, choice in self.choices do -- the keys may have changed them
		choice.value.Text = (choice.label or "") .. choice.get()
	end
end

-- night: snow on the title screen. Other maps have none.
function Menus:setNight(on)
	self.night = on
	self.snow:show(on)
end

-- Everything worth remembering, and putting it back
function Menus:export()
	local choices = {}
	for _, choice in self.choices do
		if choice.name then
			choices[choice.name] = choice.get()
		end
	end
	return { fov = Config.Camera.Fov, rides = self.rides, choices = choices, keys = Keys.export() }
end

function Menus:restore(data)
	self.rides = data.rides
	if data.fov then
		self.setView(data.fov)
	end
	Keys.restore(data.keys)
	for _, choice in self.choices do
		local want = choice.name and data.choices[choice.name]
		for _ = 1, if want then 8 else 0 do -- clicks through until it's right
			if choice.get() == want then
				break
			end
			choice.next()
		end
	end
	self:refresh()
end

-- "P to pause", only on the first rides
function Menus:remind()
	self.rides += 1
	if self.rides > Config.HintRides then
		return
	end
	local mine = {}
	self.reminder = mine
	self.hint.Text = `  {Keys.label(Keys.List[#Keys.List])} to pause  `
	fade(self.hint, 0.8, { TextTransparency = 0.1, BackgroundTransparency = 0.55 })
	task.delay(7, function()
		if self.reminder == mine then
			fade(self.hint, 1.5, { TextTransparency = 1, BackgroundTransparency = 1 })
		end
	end)
end

local function layer(group, on)
	group.Interactable = on
	if on then
		group.Visible = true
	end
	fade(group, if on then 0.15 else 0.3, { GroupTransparency = if on then 0 else 1 }).Completed:Once(function(state)
		if state == Enum.PlaybackState.Completed and not on then
			group.Visible = false
		end
	end)
end

-- title: which page. nil = none
function Menus:show(title)
	for name, frame in self.pages do
		frame.Visible = name == title or name == "Start"
	end
	for _, card in self.cards do
		card.Visible = false
	end
	self.stopAsking()
	self:refresh()
	layer(self.title, title == "Start")
	layer(self.sheet, title ~= nil and title ~= "Start")
	self:select(title and self.first[title])
end

-- Fade to black, do something, fade back in
function Menus:cut(act)
	if self.cutting then
		return
	end
	self.cutting = true
	self.black.BackgroundTransparency, self.black.Visible = 1, true
	fade(self.black, 0.4, { BackgroundTransparency = 0 }).Completed:Wait()
	act()
	task.wait(0.4) -- the light and the menu that fades away need a moment
	self.cutting = false
	self:unveil(0.9)
end

function Menus:unveil(seconds)
	self.veil = fade(self.black, seconds, { BackgroundTransparency = 1 })
	self.veil.Completed:Once(function()
		self.black.Visible = self.mode == "dead"
	end)
end

-- Every frame, after the camera: snow, and the board stays in front of the camera.
function Menus:update(dt)
	local camera = workspace.CurrentCamera
	local view = camera.ViewportSize
	self.scale.Scale = view.Y / MADE_FOR
	if self.title.Visible and self.night then
		self.snow:update(dt)
	end
	self.board.Parent = if self.sheet.Visible then workspace else nil
	if self.sheet.Visible then
		local away = 0.6 -- studs, so close that the bike can't be in front of it
		local pixel = 2 * away * math.tan(math.rad(camera.FieldOfView / 2)) / view.Y
		local size = BOARD * pixel * view.Y / MADE_FOR
		self.surface.Brightness = if self.mode == "start" and self.night then 4 else 1.3 -- the night darkens it too
		self.board.Size = Vector3.new(size.X, size.Y, 0.01)
		self.board.CFrame = camera.CFrame:Orthonormalize() * CFrame.new(-0.47 * view.X * pixel, 0, -away) * CFrame.Angles(0, math.rad(TILT), 0) * CFrame.new(size.X / 2, 0, 0)
	end
end

-- Where the mouse is on the tilted board, in pixels from its left side
function Menus:pointer()
	local mouse = UserInputService:GetMouseLocation()
	local ray = workspace.CurrentCamera:ViewportPointToRay(mouse.X, mouse.Y)
	local from, way = self.board.CFrame:PointToObjectSpace(ray.Origin), self.board.CFrame:VectorToObjectSpace(ray.Direction)
	return ((from.X - way.X * from.Z / way.Z) / self.board.Size.X + 0.5) * BOARD.X
end

function Menus:set(mode)
	if mode == nil and (self.mode == "start" or self.mode == "dead") then
		self:remind()
	end
	self.mode = mode
	UserInputService.MouseIconEnabled = mode ~= nil and mode ~= "dead" -- back when the button fades in
	self.hint.Visible = mode == nil
	self:show(if mode == "start" then "Start" elseif mode == "pause" then "Paused" else nil)
	self.changed(mode)
end

-- The P key
function Menus:toggle()
	if self.asking or self.cutting then
		return
	elseif self.mode == nil then
		self:play("Open")
		self:set("pause")
	elseif self.mode == "pause" then
		self:play("Close")
		self:set(nil)
	end
end

-- Straight to black and silence. The button comes up slowly after a moment.
function Menus:die()
	if self.veil then
		self.veil:Cancel()
	end
	self:set("dead")
	self.black.BackgroundTransparency, self.black.Visible = 0, true
	self.again.Visible, self.again.Dash.Visible, self.again.TextColor3, self.again.TextTransparency = false, false, GRAY, 1
	task.delay(Config.Crash.Black, function()
		self.again.Visible = true
		UserInputService.MouseIconEnabled = true
		fade(self.again, Config.Crash.FadeIn, { TextTransparency = 0 }, Enum.EasingDirection.InOut)
		self:select(self.again)
	end)
end

function Menus:respawn()
	if self.mode ~= "dead" or not self.again.Visible then
		return
	end
	self.again.Visible = false
	self.restart(true)
	self:set(nil)
	self:unveil(0.7)
end

function Menus:destroy()
	for _, link in self.links do
		link:Disconnect()
	end
	UserInputService.MouseIconEnabled = true
	self.gui:Destroy()
	self.surface:Destroy()
	self.board:Destroy()
end

return Menus
