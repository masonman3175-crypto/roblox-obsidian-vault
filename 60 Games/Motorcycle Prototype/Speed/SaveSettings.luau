-- Remembers each player's settings, keys and how many rides they started.
-- In Studio this only works if "Studio Access to API Services" is on. Without it nothing is kept.
local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local remotes = ReplicatedStorage:WaitForChild("Remotes")
local cache = {} -- [player] = what to save. Only there once loading worked, so a failed load never wipes anything.
local changed = {}
local loading = {}

local function store()
	return DataStoreService:GetDataStore("Rider")
end

-- Short text to short text, nothing else.
local function words(list)
	local clean, count = {}, 0
	if type(list) == "table" then
		for name, value in list do
			if type(name) == "string" and type(value) == "string" and #name <= 24 and #value <= 24 and utf8.len(name) and utf8.len(value) and count < 16 then
				clean[name] = value
				count += 1
			end
		end
	end
	return clean
end
local function number(value, least, most, otherwise)
	return if type(value) == "number" and value == value then math.clamp(math.round(value), least, most) else otherwise
end
local function check(data)
	data = if type(data) == "table" then data else {}
	return { fov = number(data.fov, 60, 120, nil), rides = number(data.rides, 0, 1000, 0), choices = words(data.choices), keys = words(data.keys) }
end

function remotes.LoadSettings.OnServerInvoke(player)
	if loading[player] then
		return cache[player]
	end
	loading[player] = true
	local ok, data = pcall(function()
		return store():GetAsync(player.UserId)
	end)
	if not ok then
		return nil
	end
	if player.Parent then
		cache[player] = check(data)
	end
	return cache[player]
end

remotes.SaveSettings.OnServerEvent:Connect(function(player, data)
	if cache[player] then
		cache[player] = check(data)
		changed[player] = true
	end
end)

local function save(player)
	local data = if changed[player] then cache[player] else nil
	cache[player], changed[player], loading[player] = nil, nil, nil
	if data then
		local ok, problem = pcall(function()
			store():SetAsync(player.UserId, data, { player.UserId })
		end)
		if not ok then
			warn("Settings not saved: " .. tostring(problem))
		end
	end
end
Players.PlayerRemoving:Connect(save)
game:BindToClose(function()
	local left = 0
	for _, player in Players:GetPlayers() do
		left += 1
		task.spawn(function()
			save(player)
			left -= 1
		end)
	end
	while left > 0 do
		task.wait()
	end
end)
