--!strict
-- SHOP and CONTROLS buttons on the left edge, the two windows they open, and small toasts.
-- Everything in the shop comes from ShopCatalog. The server decides what is owned or worn.

local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Joyride = ReplicatedStorage:WaitForChild("Joyride")
local Catalog = require(Joyride:WaitForChild("ShopCatalog"))
local RemoteRegistry = require(Joyride:WaitForChild("RemoteRegistry"))
local UIKit = require(Joyride:WaitForChild("UIKit"))
local make = UIKit.Make

local MenuController = {}
local Roof = require(script.Parent:WaitForChild("Rooftop"))
local syncDock: (boolean) -> ()

local player = Players.LocalPlayer
local STUDIO = RunService:IsStudio()
local gui: ScreenGui
local toasts: Frame
local windows: { [string]: { Frame: Frame, Pop: UIScale, Fit: () -> () } } = {}
local openName: string? = nil

function MenuController.Toast(message: string, icon: string)
	local card = UIKit.Card({ Size = UDim2.fromOffset(0, 52), AutomaticSize = Enum.AutomaticSize.X }, toasts, 16)
	make("UIPadding", { PaddingLeft = UDim.new(0, 12), PaddingRight = UDim.new(0, 18) }, card)
	make("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0, 10), SortOrder = Enum.SortOrder.LayoutOrder }, card)
	UIKit.Icon(icon, 34, { LayoutOrder = 1 }, card)
	UIKit.Text(message, 20, { LayoutOrder = 2, AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, 52) }, card)
	local scale = make("UIScale", { Scale = 0.6 }, card)
	TweenService:Create(scale, TweenInfo.new(0.22, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	task.delay(2.6, function()
		local out = TweenService:Create(scale, TweenInfo.new(0.15, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Scale = 0 })
		out:Play()
		out.Completed:Wait()
		card:Destroy()
	end)
end

function MenuController.Open(name: string?, silent: boolean?)
	openName = if name == openName then nil else name
	if syncDock then syncDock(openName ~= nil) end
	if not silent then
		UIKit.PlaySound(if openName then "Open" else "Close")
	end
	for key, window in windows do
		local show = key == openName
		if show and not window.Frame.Visible then
			window.Fit()
			window.Pop.Scale *= 0.92
			window.Frame.Visible = true
			local target = window.Pop.Scale / 0.92
			TweenService:Create(window.Pop, TweenInfo.new(0.18, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = target }):Play()
		elseif not show then
			window.Frame.Visible = false
		end
	end
end

-- A centred window with a title row and a scrolling body that always fits the screen.
local function makeWindow(name: string, width: number, height: number): ScrollingFrame
	local frame = UIKit.Card({ Name = name, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(width, height), Visible = false, Active = true }, gui, 22)
	Roof.header(frame,name,function() MenuController.Open(nil) end)
	local body = make("ScrollingFrame", { Name = "Body", Position = UDim2.fromOffset(18, 70), Size = UDim2.new(1, -36, 1, -86), BackgroundTransparency = 1, CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.Y, ScrollingDirection = Enum.ScrollingDirection.Y, ScrollBarThickness = 5, ScrollBarImageColor3 = UIKit.Muted, VerticalScrollBarInset = Enum.ScrollBarInset.ScrollBar }, frame)
	make("UIPadding", { PaddingLeft = UDim.new(0, 3), PaddingRight = UDim.new(0, 3), PaddingTop = UDim.new(0, 3), PaddingBottom = UDim.new(0, 3) }, body)
	make("UIListLayout", { Padding = UDim.new(0, 12), SortOrder = Enum.SortOrder.LayoutOrder }, body)
	local pop = make("UIScale", {}, frame)
	local function fit()
		local view = gui.AbsoluteSize -- the space below Roblox's top bar
		if view.X < 1 then
			return
		end
		local narrow = view.X < 500 and name ~= "Controls"
  local w = narrow and 424 or width
  local scale = math.clamp(math.min(view.X * 0.89 / w, view.Y * 0.87 / height), 0.79, 1.12)
		scale = math.min(scale, view.X * 0.89 / w)
		pop.Scale = scale
		frame.Size = UDim2.fromOffset(w, math.min((narrow and name == "Shop") and 770 or height, view.Y * 0.87 / scale))
  local grid = body:FindFirstChild("Flavours")
  if grid then
   local layout = grid:FindFirstChildOfClass("UIGridLayout")
   if layout then layout.CellSize = UDim2.new(narrow and 0.5 or 1/3, -9, 0, 180) end
  end
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	fit()
	windows[name] = { Frame = frame, Pop = pop, Fit = fit }
	return body
end

-- Shop ------------------------------------------------------------------------------------
local function buy(item: Catalog.Item)
	if item.Kind == "Pass" then
		MarketplaceService:PromptGamePassPurchase(player, item.Id)
	else
		MarketplaceService:PromptProductPurchase(player, item.Id)
	end
end

-- The real price can differ per player (regional pricing), so ask Roblox once it is on sale.
local function livePrice(item: Catalog.Item, done: (price: number) -> ())
	if item.Id == 0 then
		return
	end
	task.spawn(function()
		local ok, info = pcall(function()
			return MarketplaceService:GetProductInfoAsync(item.Id, if item.Kind == "Pass" then Enum.InfoType.GamePass else Enum.InfoType.Product)
		end)
		if ok and info and info.PriceInRobux then
			done(info.PriceInRobux)
		end
	end)
end

local function actionButton(parent: Instance, props: { [string]: any }, onClick: () -> ())
	local button = make("TextButton", { Name = "Action", BackgroundColor3 = UIKit.Yellow, Text = "" }, nil)
	for key, value in props do
		button[key] = value
	end
	UIKit.Round(button, 12, 2)
	make("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center, VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0, 6), SortOrder = Enum.SortOrder.LayoutOrder }, button)
	local icon = UIKit.Icon(UIKit.Icons.Robux, 24, { LayoutOrder = 1 }, button)
	local label = UIKit.Text("", 19, { LayoutOrder = 2, AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, 24) }, button)
	UIKit.Press(button, onClick)
	button.Parent = parent
	return function(text: string, image: string?, color: Color3)
		label.Text = text
		icon.Visible = image ~= nil
		icon.Image = image or ""
		button.BackgroundColor3 = color
	end
end

local function smokeCard(parent: Instance, item: Catalog.Item, order: number)
	local card = UIKit.Card({ Name = item.Key, LayoutOrder = order, BackgroundColor3 = Color3.new(1, 1, 1) }, parent, 16)
	Roof.card(card,item)
	local outline = card:FindFirstChildOfClass("UIStroke") :: UIStroke
	UIKit.Icon(item.Icon, 74, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 10) }, card)
	UIKit.Text(item.Name:gsub(" Smoke$", ""), 19, { FontFace = UIKit.Title, Position = UDim2.fromOffset(6, 86), Size = UDim2.new(1, -12, 0, 22), TextTruncate = Enum.TextTruncate.AtEnd }, card)
	-- a strip of the actual smoke colour
	local strip = make("Frame", { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 111), Size = UDim2.new(1, -56, 0, 10), BackgroundColor3 = Color3.new(1, 1, 1) }, card)
	UIKit.Round(strip, 5, 1.5)
	make("UIGradient", { Color = Catalog.SmokeColor(item.Key) }, strip)
	if item.Tag then
		local tag = make("Frame", { Position = UDim2.fromOffset(6, 6), Size = UDim2.fromOffset(52, 18), BackgroundColor3 = UIKit.Red }, card)
		UIKit.Round(tag, 7)
		UIKit.Text(item.Tag, 12, { Size = UDim2.fromScale(1, 1), TextColor3 = Color3.new(1, 1, 1) }, tag)
	end

	local price = item.Price
	local function owned(): boolean
		return item.Kind == "Free" or player:GetAttribute("Owns_" .. item.Key) == true
	end
	local set = actionButton(card, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -10), Size = UDim2.new(1, -20, 0, 40) }, function()
		if player:GetAttribute("Smoke") == item.Key then
			return
		elseif owned() or (STUDIO and item.Id == 0) then
			RemoteRegistry.Get("ShopEquip"):FireServer(item.Key)
		elseif item.Id ~= 0 then
			buy(item)
		else
			MenuController.Toast("Coming soon", UIKit.Icons.Lock)
		end
	end)
	local function refresh()
		local wearing = player:GetAttribute("Smoke") == item.Key
		outline.Thickness = if wearing then 4 else 2.5
		if wearing then
			set("Equipped", UIKit.Icons.Check, UIKit.Green)
		elseif owned() then
			set("Equip", nil, UIKit.Sand)
		elseif item.Id ~= 0 then
			set(tostring(price), UIKit.Icons.Robux, UIKit.Yellow)
		elseif STUDIO then
			set("TRY (" .. price .. ")", nil, UIKit.Yellow)
		else
			set("SOON", UIKit.Icons.Lock, UIKit.Sand)
		end
	end
	player:GetAttributeChangedSignal("Smoke"):Connect(refresh)
	player:GetAttributeChangedSignal("Owns_" .. item.Key):Connect(refresh)
	livePrice(item, function(value)
		price = value
		refresh()
	end)
	refresh()
end

local function tipRow(parent: Instance, item: Catalog.Item)
	local row = UIKit.Card({ Name = item.Key, LayoutOrder = 3, Size = UDim2.new(1, 0, 0, 66), BackgroundColor3 = Color3.new(1, 1, 1) }, parent, 16)
	UIKit.Icon(item.Icon, 44, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 14, 0.5, 0) }, row)
	UIKit.Text(item.Name, 20, { Position = UDim2.fromOffset(70, 10), Size = UDim2.new(1, -220, 0, 24), TextXAlignment = Enum.TextXAlignment.Left }, row)
	UIKit.Text("Optional tip. No items.", 15, { Position = UDim2.fromOffset(70, 34), Size = UDim2.new(1, -220, 0, 20), TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = UIKit.Muted }, row)
	local set = actionButton(row, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -12, 0.5, 0), Size = UDim2.fromOffset(120, 40) }, function()
		if item.Id ~= 0 then
			buy(item)
		else
			MenuController.Toast("Coming soon", UIKit.Icons.Lock)
		end
	end)
	if item.Id ~= 0 then
		set(tostring(item.Price), UIKit.Icons.Robux, UIKit.Yellow)
		livePrice(item, function(value)
			set(tostring(value), UIKit.Icons.Robux, UIKit.Yellow)
		end)
	else
		set("SOON", UIKit.Icons.Lock, UIKit.Sand)
	end
end

local function buildShop()
	local body = makeWindow("Shop", 660, 604)
	UIKit.Text("Choose your drift smoke.", 17, { LayoutOrder = 1, Size = UDim2.new(1, 0, 0, 22), TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = UIKit.Muted }, body)
	local grid = make("Frame", { Name = "Flavours", LayoutOrder = 2, Size = UDim2.fromScale(1, 0), AutomaticSize = Enum.AutomaticSize.Y, BackgroundTransparency = 1 }, body)
	make("UIGridLayout", { CellSize = UDim2.new(1 / 3, -9, 0, 180), CellPadding = UDim2.fromOffset(12, 12), SortOrder = Enum.SortOrder.LayoutOrder }, grid)
	for i, item in Catalog.Items do
		if item.Smoke then
			smokeCard(grid, item, i)
		else
			tipRow(body, item)
		end
	end
end

-- Controls ----------------------------------------------------------------------------------
local function buildControls()
	local body = makeWindow("Controls", 480, 470)
	local rows = {
		{ "W A S D", "Drive and steer" },
		{ "SPACE", "Hold to drift" },
		{ "R", "Reset the truck" },
		{ "H", "Back to the roof" },
		{ "T", "Test lot" },
		{ "B", "Shop" },
	}
	for i, row in rows do
		local line = make("Frame", { LayoutOrder = i, Size = UDim2.new(1, 0, 0, 44), BackgroundTransparency = 1 }, body)
		local chip = make("Frame", { Size = UDim2.fromOffset(120, 40), BackgroundColor3 = UIKit.Ink }, line)
		UIKit.Round(chip, 11)
		UIKit.Text(row[1], 19, { Size = UDim2.fromScale(1, 1), TextColor3 = UIKit.Cream }, chip)
		UIKit.Text(row[2], 20, { Position = UDim2.fromOffset(138, 0), Size = UDim2.new(1, -138, 0, 40), TextXAlignment = Enum.TextXAlignment.Left }, line)
	end
	UIKit.Text("Press PLAY or walk through GO DRIFT on the roof.", 16, { LayoutOrder = 9, Size = UDim2.new(1, 0, 0, 24), TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = UIKit.Muted }, body)
end

function MenuController.Init()
	task.spawn(function()
  local images = { UIKit.Icons.Robux, UIKit.Icons.Check }
  for _, item in Catalog.Items do table.insert(images,item.Icon) end
  pcall(function() game:GetService("ContentProvider"):PreloadAsync(images) end)
 end)
 UIKit.LoadSounds() -- early, so the first click is not late
	gui = make("ScreenGui", { Name = "JoyrideMenu", ResetOnSpawn = false, DisplayOrder = 20, ZIndexBehavior = Enum.ZIndexBehavior.Sibling }, nil)
	local rail = make("Frame", { Name = "Rail", AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 16, 0.42, 0), Size = UDim2.fromOffset(76, 164), BackgroundTransparency = 1 }, gui)
	make("UIListLayout", { Padding = UDim.new(0, 12), SortOrder = Enum.SortOrder.LayoutOrder }, rail)
	UIKit.AutoScale(rail)
	UIKit.IconButton(rail, "ShopButton", UIKit.Icons.Cart, "Shop", "B", 1, function()
		MenuController.Open("Shop")
	end, true)
	UIKit.IconButton(rail, "ControlsButton", UIKit.Icons.Info, "Controls", nil, 2, function()
		MenuController.Open("Controls")
	end, true)
	-- The window lists keyboard keys, so touch players don't get the button.
	local controlsButton = rail:FindFirstChild("ControlsButton") :: GuiObject
	local function showControls()
		controlsButton.Visible = UserInputService.PreferredInput ~= Enum.PreferredInput.Touch
	end
	showControls()
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(showControls)
	toasts = make("Frame", { Name = "Toasts", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -28), Size = UDim2.fromOffset(420, 180), BackgroundTransparency = 1, ZIndex = 10 }, gui)
	make("UIListLayout", { HorizontalAlignment = Enum.HorizontalAlignment.Center, VerticalAlignment = Enum.VerticalAlignment.Bottom, Padding = UDim.new(0, 8) }, toasts)
	UIKit.AutoScale(toasts)
	syncDock = Roof.mount(gui, MenuController.Open, MenuController.Toast)
	Roof.garage(makeWindow("Garage", 640, 470),MenuController.Open,MenuController.Toast)
	buildShop()
	buildControls()
	gui.Parent = player:WaitForChild("PlayerGui")

	local context = Instance.new("InputContext")
	context.Name = "MenuInput"
	local action = Instance.new("InputAction")
	action.Name = "ToggleShop"
	action.Type = Enum.InputActionType.Bool
	local binding = Instance.new("InputBinding")
	binding.KeyCode = Enum.KeyCode.B
	binding.Parent = action
	action.Parent = context
	context.Parent = ReplicatedStorage
	action.Pressed:Connect(function()
		MenuController.Open("Shop")
	end)

	-- Changing trips closes the menu, so it never covers the road.
	player:GetAttributeChangedSignal("Mode"):Connect(function()
		if openName then
			MenuController.Open(nil, true)
		end
	end)
	RemoteRegistry.Get("ShopNotice").OnClientEvent:Connect(function(key: string)
		local item = Catalog.ByKey[key]
		UIKit.PlaySound("Success")
		if key == "Tip" then
			MenuController.Toast("Thank you!", UIKit.Icons.Heart)
		elseif item then
			MenuController.Toast(item.Name .. " is yours", item.Icon)
		end
	end)
end

return MenuController
