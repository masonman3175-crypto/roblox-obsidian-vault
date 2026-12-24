-- The one thing for sale so far: the OG tag. The server decides who has it (ServerScriptService.Passes).
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local Config = require(script.Parent.BikeConfig)

local Shop = {}

local player = Players.LocalPlayer
local price
if Config.Shop.Og ~= 0 then
	task.spawn(function()
		local ok, info = pcall(MarketplaceService.GetProductInfoAsync, MarketplaceService, Config.Shop.Og, Enum.InfoType.GamePass)
		price = ok and info.PriceInRobux or nil
	end)
end

-- What the buy button says
function Shop.state()
	if player:GetAttribute("OG") then
		return "Yours"
	elseif Config.Shop.Og == 0 then
		return "Soon"
	end
	return if price then `{price} Robux` else "Buy"
end

function Shop.buy()
	if Config.Shop.Og ~= 0 and not player:GetAttribute("OG") then
		MarketplaceService:PromptGamePassPurchase(player, Config.Shop.Og)
	end
end

function Shop.name(og)
	return (if og then `<font color="#E8B64C">[OG]</font> ` else "") .. player.DisplayName
end

-- A little 3D picture of the bike or its key tag
local VIEWS = {
	bike = { from = Vector3.new(-9, 4.2, -10), at = Vector3.new(0, 1.95, 0), zoom = 20 },
	tag = { from = Vector3.new(-0.05, 2.7, -1.1), at = Vector3.new(-0.193, 3.478, -1.25), zoom = 29, up = -Vector3.xAxis }, -- from below, that side reads right
}
function Shop.picture(what)
	local view = VIEWS[what]
	local frame = Instance.new("ViewportFrame")
	frame.BackgroundTransparency = 1
	frame.Ambient, frame.LightColor, frame.LightDirection = Color3.fromRGB(120, 126, 136), Color3.fromRGB(255, 250, 240), view.at - view.from + Vector3.new(0, -3, 0)
	for _, mesh in script.Parent.BikeMeshes:GetChildren() do
		local isTag = mesh.Name:match("^tag") ~= nil
		if not mesh.Name:match("^arm") and (what == "bike" or isTag) then
			mesh:Clone().Parent = frame
		end
	end
	local camera = Instance.new("Camera")
	camera.CFrame, camera.FieldOfView = CFrame.lookAt(view.from, view.at, view.up or Vector3.yAxis), view.zoom
	camera.Parent = frame
	frame.CurrentCamera = camera
	return frame
end

return Shop
