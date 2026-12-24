-- Who owns the OG pass. Puts it on the player as the "OG" attribute, so name tags can use it later.
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Config = require(ReplicatedStorage:WaitForChild("Moto"):WaitForChild("BikeConfig"))

local id = Config.Shop.Og
if id == 0 then
	return -- not made yet
end

local function check(player)
	local ok, owns = pcall(MarketplaceService.UserOwnsGamePassAsync, MarketplaceService, player.UserId, id)
	if ok and owns then
		player:SetAttribute("OG", true)
	end
end
MarketplaceService.PromptGamePassPurchaseFinished:Connect(function(player, pass, bought)
	if pass == id and bought then
		player:SetAttribute("OG", true)
	end
end)
Players.PlayerAdded:Connect(check)
for _, player in Players:GetPlayers() do
	task.spawn(check, player)
end
