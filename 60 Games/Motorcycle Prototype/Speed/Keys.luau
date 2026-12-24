-- Which keyboard key does what. The player can change them on the Controls page.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local Inputs = ReplicatedStorage:WaitForChild("Inputs")

local Keys = {}

-- In the order they show up. slot = which property of the binding holds the key.
Keys.List = {
	{ name = "Gas", action = "Throttle" },
	{ name = "Brake", action = "Brake" },
	{ name = "Lean left", action = "Steer", slot = "Left" },
	{ name = "Lean right", action = "Steer", slot = "Right" },
	{ name = "Get low", action = "Tuck" },
	{ name = "Gear down", action = "ShiftDown" },
	{ name = "Gear up", action = "ShiftUp" },
	{ name = "Auto / manual", action = "GearMode" },
	{ name = "Start over", action = "Reset" },
	{ name = "Pause", action = "Pause", context = "MenuContext" },
}

local ours = {}
for _, key in Keys.List do
	key.slot = key.slot or "KeyCode"
	key.binding = Inputs:WaitForChild(key.context or "RideContext"):WaitForChild(key.action):WaitForChild("Keyboard")
	key.normal = key.binding[key.slot]
	ours[key.binding] = true
end

function Keys.get(key)
	return key.binding[key.slot]
end

-- What to call it on screen. Letters follow the player's own keyboard layout.
function Keys.label(key)
	local code = Keys.get(key)
	local typed = UserInputService:GetStringForKeyCode(code)
	if typed:match("^%w$") then
		return typed:upper()
	end
	return (code.Name:gsub("(%l)(%u)", "%1 %2"))
end

-- If another row already has that key, the two trade places.
function Keys.set(key, code)
	local old = Keys.get(key)
	for _, other in Keys.List do
		if other ~= key and Keys.get(other) == code then
			other.binding[other.slot] = old
		end
	end
	key.binding[key.slot] = code
	-- The test keys (blur, light and so on) give way
	for _, binding in Inputs.RideContext:GetDescendants() do
		if binding:IsA("InputBinding") and not ours[binding] and binding.KeyCode == code then
			binding.KeyCode = Enum.KeyCode.Unknown
		end
	end
end

function Keys.reset()
	for _, key in Keys.List do
		key.binding[key.slot] = key.normal
	end
end

function Keys.export()
	local list = {}
	for _, key in Keys.List do
		if Keys.get(key) ~= key.normal then
			list[key.name] = Keys.get(key).Name
		end
	end
	return list
end

function Keys.restore(list)
	for _, key in Keys.List do
		local ok, code = pcall(function()
			return Enum.KeyCode[list[key.name]]
		end)
		if ok then
			key.binding[key.slot] = code
		end
	end
end

return Keys
