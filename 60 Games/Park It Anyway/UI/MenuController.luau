--!nonstrict
-- Garage, optional existing catalog and purchase notices.
-- Everything in the shop comes from ShopCatalog. The server decides what is owned or worn.

local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")


local Joyride = ReplicatedStorage:WaitForChild("Joyride")
local Catalog = require(Joyride:WaitForChild("ShopCatalog"))
local RemoteRegistry = require(Joyride:WaitForChild("RemoteRegistry"))
local UIKit = require(Joyride:WaitForChild("UIKit"))
local make = UIKit.Make

local MenuController = {}
local G = require(script.Parent.Glass)
local Roof = require(script.Parent:WaitForChild("Rooftop"))
local syncDock: (boolean) -> ()

local player = Players.LocalPlayer
local STUDIO = RunService:IsStudio()
local gui: ScreenGui
local toasts: Frame
local windows: { [string]: { Frame: Frame, Pop: UIScale, Fit: () -> () } } = {}
local openName: string? = nil

function MenuController.Toast(message: string, icon: string)
	local card = G.frame(toasts,{Size=UDim2.fromOffset(0,44),AutomaticSize=Enum.AutomaticSize.X},22)
 make("UIPadding",{PaddingLeft=UDim.new(0,21),PaddingRight=UDim.new(0,21)},card)
 G.text(card,message,17,UDim2.new(),UDim2.fromOffset(0,44)).AutomaticSize=Enum.AutomaticSize.X
 local scale=make("UIScale",{},card)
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
			window.Pop.Scale *= 0.985
			window.Frame.Visible = true
			local target = window.Pop.Scale / 0.985
			TweenService:Create(window.Pop, TweenInfo.new(0.18, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Scale = target }):Play()
		elseif not show then
			window.Frame.Visible = false
		end
	end
end

-- A centred window with a title row and a scrolling body that always fits the screen.
local function makeWindow(name: string, width: number, height: number): ScrollingFrame
	local frame = G.frame(gui,{ Name = name, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(width, height), Visible = false, Active = true }, 22)
	Roof.header(frame,name, MenuController.Open)
	local body = make("ScrollingFrame", { Name = "Body", Position = UDim2.fromOffset(18, 70), Size = UDim2.new(1, -36, 1, -86), BackgroundTransparency = 1, CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.Y, ScrollingDirection = Enum.ScrollingDirection.Y, ScrollBarThickness = 3, ScrollBarImageColor3 = G.Subtle, VerticalScrollBarInset = Enum.ScrollBarInset.ScrollBar }, frame)
	make("UIPadding", { PaddingLeft = UDim.new(0, 3), PaddingRight = UDim.new(0, 3), PaddingTop = UDim.new(0, 3), PaddingBottom = UDim.new(0, 3) }, body)
	make("UIListLayout", { Padding = UDim.new(0, 0), SortOrder = Enum.SortOrder.LayoutOrder }, body)
	local pop = make("UIScale", {}, frame)
	local function fit()
		local view = gui.AbsoluteSize -- the space below Roblox's top bar
		if view.X < 1 then
			return
		end
		local narrow = view.X < 500
  local w = narrow and 424 or width
  local scale = math.clamp(math.min(view.X * 0.89 / w, view.Y * 0.87 / height), 0.79, 1.12)
		scale = math.min(scale, view.X * 0.89 / w)
		pop.Scale = scale
		frame.Size = UDim2.fromOffset(w, math.min(height, view.Y * 0.87 / scale))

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

-- Color names are presentation only. Pass IDs and ownership stay with ShopCatalog.
local function entry(body,item,i)
 local row=make("Frame",{Name=item.Key,LayoutOrder=i,Size=UDim2.new(1,0,0,60),BackgroundTransparency=1},body)
 local line=make("Frame",{Size=UDim2.new(1,-6,0,1),Position=UDim2.fromOffset(3,59),BackgroundColor3=G.White,BackgroundTransparency=.87,BorderSizePixel=0},row)
 local title=G.text(row,Roof.name(item),19,UDim2.fromOffset(58,0),UDim2.new(1,-198,1,0),G.Regular)
 title.TextXAlignment=Enum.TextXAlignment.Left
 if item.Smoke then
  local sample=make("Frame",{Position=UDim2.fromOffset(9,12),Size=UDim2.fromOffset(34,34),BackgroundColor3=Color3.new(1,1,1)},row)
  UIKit.Round(sample,17)
  G.rim(sample,.52)
  make("UIGradient",{Color=Catalog.SmokeColor(item.Key),Rotation=40},sample)
 else
  line.Visible=false
  title.Position=UDim2.fromOffset(8,4)
  title.Size=UDim2.new(1,-154,0,25)
  G.text(row,"Optional tip. No items.",15,UDim2.fromOffset(8,30),UDim2.new(1,-150,0,20),G.Regular,G.Subtle).TextXAlignment=Enum.TextXAlignment.Left
 end
 local function owned()
  return item.Kind=="Free" or player:GetAttribute("Owns_"..item.Key)==true
 end
 local price=item.Price
 local btn=G.button(row,"Action","",UDim2.new(1,-70,0,29),UDim2.fromOffset(128,38),false,function()
  if item.Smoke and player:GetAttribute("Smoke")==item.Key then return end
  if item.Smoke and (owned() or (STUDIO and item.Id==0)) then
   RemoteRegistry.Get("ShopEquip"):FireServer(item.Key)
  elseif item.Id~=0 then
   buy(item)
  else
   MenuController.Toast("Coming soon")
  end
 end)
 btn.TextSize=16
 local function refresh()
  local wearing=item.Smoke and player:GetAttribute("Smoke")==item.Key
  btn.BackgroundColor3=wearing and G.Ink or G.White
  if wearing then btn.Text="Selected"
  elseif owned() then btn.Text="Select"
  elseif item.Id~=0 then btn.Text=tostring(price).." Robux"
  elseif STUDIO and item.Smoke then btn.Text="Try"
  else btn.Text="Unavailable" end
 end
 if item.Smoke then
  player:GetAttributeChangedSignal("Smoke"):Connect(refresh)
  player:GetAttributeChangedSignal("Owns_"..item.Key):Connect(refresh)
 end
 livePrice(item,function(n) price=n refresh() end)
 refresh()
end

local function buildShop()
 local body=makeWindow("Shop",482,524)
 for i,item in Catalog.Items do entry(body,item,i) end
end


function MenuController.Init()
	UIKit.LoadSounds() -- early, so the first click is not late
	gui = make("ScreenGui", { Name = "JoyrideMenu", ResetOnSpawn = false, DisplayOrder = 20, ZIndexBehavior = Enum.ZIndexBehavior.Sibling }, nil)
	toasts = make("Frame", { Name = "Toasts", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -28), Size = UDim2.fromOffset(420, 180), BackgroundTransparency = 1, ZIndex = 10 }, gui)
	make("UIListLayout", { HorizontalAlignment = Enum.HorizontalAlignment.Center, VerticalAlignment = Enum.VerticalAlignment.Bottom, Padding = UDim.new(0, 8) }, toasts)
	UIKit.AutoScale(toasts)
	syncDock = Roof.mount(gui, MenuController.Open, MenuController.Toast)
	Roof.garage(makeWindow("Garage", 640, 470),MenuController.Open,MenuController.Toast)
	buildShop()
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
		if player:GetAttribute("Mode") == "Lobby" then MenuController.Open("Shop") end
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
			MenuController.Toast(Roof.name(item) .. " unlocked", item.Icon)
		end
	end)
end

return MenuController
