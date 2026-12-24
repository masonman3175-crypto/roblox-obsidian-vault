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

return Shop
