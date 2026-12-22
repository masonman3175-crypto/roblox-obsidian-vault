--!strict
-- Loading screen: a real screenshot of the rooftop (taken in this game) over plain cream.
-- The bar is honest: it counts every mesh, picture and sound in the city that has finished
-- downloading here. The screen leaves only when all of it is in, the character is standing on
-- the roof and the camera is on it. It stays up at least MIN_SHOW so it can be seen, and offers
-- a way in after STUCK_AFTER. Shown once per join, never on reset.

local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ReplicatedFirst = game:GetService("ReplicatedFirst")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local SHOT = "rbxassetid://102486091382144"
local PRELOAD_MAX = 90 -- s: hard stop, so nobody is ever locked out
local MIN_SHOW = 4 -- s: long enough to see the picture
local SLOW_AFTER = 25 -- s: say it is taking longer
local STUCK_AFTER = 35 -- s: be honest and offer a way in
local WORKERS = 60 -- downloads side by side
local FADE = 0.45 -- s

local player = Players.LocalPlayer
while not player do
	task.wait()
	player = Players.LocalPlayer
end

local connections: { RBXScriptConnection } = {}

local function make(class: string, props: { [string]: any }, parent: Instance?): any
	local object = Instance.new(class)
	for key, value in props do
		(object :: any)[key] = value
	end
	object.Parent = parent
	return object
end
local hex = Color3.fromHex
local FONT = "rbxasset://fonts/families/BuilderSans.json"

local gui: ScreenGui = make("ScreenGui", {
	Name = "LobbyLoadingCard",
	DisplayOrder = 1000,
	IgnoreGuiInset = true,
	ScreenInsets = Enum.ScreenInsets.None,
	ResetOnSpawn = false,
	ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
})
local card: CanvasGroup = make("CanvasGroup", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = hex("202226"), BorderSizePixel = 0, Active = true }, gui)
local shot: ImageLabel = make("ImageLabel", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Image = SHOT, ImageTransparency = 1, ScaleType = Enum.ScaleType.Crop }, card)
make("UIScale", { Name = "Zoom", Scale = 1 }, shot)
-- dark only at the foot, so the words read and the picture stays clean
local shade = make("Frame", { AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1), Size = UDim2.fromScale(1, 0.42), BackgroundColor3 = hex("16181D"), BorderSizePixel = 0, ZIndex = 2 }, card)
make("UIGradient", { Rotation = 90, Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.55, 0.55), NumberSequenceKeypoint.new(1, 0.12) }) }, shade)

local foot = make("Frame", { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0.045, 0, 1, -34), Size = UDim2.new(0.91, 0, 0, 92), BackgroundTransparency = 1, ZIndex = 3 }, card)
local title = make("TextLabel", { Size = UDim2.new(0.7, 0, 0, 44), BackgroundTransparency = 1, FontFace = Font.new(FONT, Enum.FontWeight.Regular), Text = "Park It Anyway", TextColor3 = hex("FCFCFD"), TextScaled = true, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 3 }, foot)
make("UITextSizeConstraint", { MaxTextSize = 40, MinTextSize = 18 }, title)
local status = make("TextLabel", { Position = UDim2.fromOffset(0, 48), Size = UDim2.new(0.75, 0, 0, 20), BackgroundTransparency = 1, FontFace = Font.new(FONT, Enum.FontWeight.Medium), Text = "Building the city", TextColor3 = hex("D6D8DE"), TextSize = 16, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 3 }, foot)
local percent = make("TextLabel", { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, 0, 0, 48), Size = UDim2.fromOffset(80, 20), BackgroundTransparency = 1, FontFace = Font.new(FONT, Enum.FontWeight.Medium), Text = "0%", TextColor3 = hex("D6D8DE"), TextSize = 16, TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 3 }, foot)
local track = make("Frame", { AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1), Size = UDim2.new(1, 0, 0, 3), BackgroundColor3 = hex("FCFCFD"), BackgroundTransparency = 0.72, BorderSizePixel = 0, ZIndex = 3 }, foot)
make("UICorner", { CornerRadius = UDim.new(1, 0) }, track)
local fill = make("Frame", { Size = UDim2.fromScale(0, 1), BackgroundColor3 = hex("FCFCFD"), BorderSizePixel = 0, ZIndex = 4 }, track)
make("UICorner", { CornerRadius = UDim.new(1, 0) }, fill)

gui.Parent = player:WaitForChild("PlayerGui")
ReplicatedFirst:RemoveDefaultLoadingScreen()

-- the picture itself, first and alone
task.spawn(function()
	ContentProvider:PreloadAsync({ shot })
	if gui.Parent then
		TweenService:Create(shot, TweenInfo.new(0.3), { ImageTransparency = 0 }):Play()
		TweenService:Create((shot :: any).Zoom, TweenInfo.new(14, Enum.EasingStyle.Sine, Enum.EasingDirection.Out), { Scale = 1.06 }):Play()
	end
end)

-- readiness ---------------------------------------------------------------------------------
local function lobbyMode(): boolean
	local joyride = ReplicatedStorage:FindFirstChild("Joyride")
	local module = joyride and joyride:FindFirstChild("Config")
	if not module then
		return true
	end
	local ok, config = pcall(require, module)
	return not ok or (config :: any).Lobby.StartMode == "Lobby"
end

local progress, preloaded = 0, false
task.spawn(function()
	if not game:IsLoaded() then
		game.Loaded:Wait()
	end
	local tower = workspace:WaitForChild("ApexTower", 10)
	local garden = tower and lobbyMode() and tower:WaitForChild("SkyGarden", 10)
	if garden then
		-- one part per mesh is enough: copies share the download
		local seen: { [string]: boolean } = {}
		local queue: { Instance } = {}
		local found, done = 0, 0
		local function note(d: Instance)
			local key: string? = nil
			if d:IsA("MeshPart") then
				key = d.MeshId
			elseif d:IsA("Decal") then
				key = d.Texture
			elseif d:IsA("ImageLabel") or d:IsA("ImageButton") then
				key = d.Image
			elseif d:IsA("Sound") then
				key = d.SoundId
			end
			if key and key ~= "" and not seen[key] then
				seen[key] = true
				found += 1
				-- what you see from the roof goes first (the end of the list is taken first)
				if d:IsDescendantOf(tower) or d:FindFirstAncestor("Skyline") then
					table.insert(queue, d)
				else
					table.insert(queue, 1, d)
				end
			end
		end
		-- the map streams in while we look, so keep listening until it goes quiet
		local lastNew = os.clock()
		local roots = { workspace :: Instance, game:GetService("SoundService"), player:WaitForChild("PlayerGui") }
		local listen = {}
		for _, root in roots do
			table.insert(listen, root.DescendantAdded:Connect(function(d)
				local before = found
				note(d)
				if found > before then
					lastNew = os.clock()
				end
			end))
			for _, d in root:GetDescendants() do
				note(d)
			end
		end
		local quiet = false
		local running = WORKERS
		for _ = 1, WORKERS do
			task.spawn(function()
				while true do
					local item = table.remove(queue)
					if item then
						pcall(function()
							ContentProvider:PreloadAsync({ item })
						end)
						done += 1
					elseif quiet then
						break
					else
						task.wait(0.1)
					end
				end
				running -= 1
			end)
		end
		while running > 0 do
			task.wait(0.1)
			-- never run backwards when the map brings more in
			progress = math.max(progress, done / math.max(found, 1) * (if quiet then 1 else 0.92))
			if #queue == 0 and os.clock() - lastNew > 1.5 then
				quiet = true
			end
		end
		for _, c in listen do
			c:Disconnect()
		end
		player:SetAttribute("LobbyLoadCount", found)
		task.wait(0.4) -- a few frames for the last ones to be drawn
	end
	progress, preloaded = 1, true
end)

local function ready(): boolean
	if not game:IsLoaded() then
		return false
	end
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not character or not humanoid or not root then
		return false
	end
	if not lobbyMode() then
		return true
	end
	if not character:GetAttribute("LobbyPlaced") then
		return false
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { character }
	if not workspace:Raycast(root.Position, Vector3.new(0, -16, 0), params) then
		return false
	end
	local current = workspace.CurrentCamera
	local subject = current and current.CameraSubject
	return subject == humanoid or (subject ~= nil and subject:IsDescendantOf(character))
end

local skip = false
local started = os.clock()
local stage, shown = 0, 0
while not skip do
	local elapsed = os.clock() - started
	-- dev: attribute HoldLoading on workspace keeps the screen up so it can be looked at
	if not workspace:GetAttribute("HoldLoading") and ready() and elapsed > MIN_SHOW and (preloaded or elapsed > PRELOAD_MAX) then
		break
	end
	local dt = task.wait()
	shown += (progress - shown) * math.min(dt * 12, 1)
	fill.Size = UDim2.fromScale(shown, 1)
	percent.Text = math.floor(shown * 100 + 0.5) .. "%"
	if stage == 0 and elapsed > SLOW_AFTER then
		stage = 1
		status.Text = "The first visit takes longest. Nearly there."
	elseif stage == 1 and elapsed > STUCK_AFTER then
		stage = 2
		status.Text = "You can go in now. Some streets may still be loading."
		local button = make("TextButton", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(200, 50), BackgroundColor3 = hex("FCFCFD"), Text = "Continue", TextColor3 = hex("16181D"), TextSize = 18, FontFace = Font.new(FONT, Enum.FontWeight.Medium), ZIndex = 5 }, card)
		make("UICorner", { CornerRadius = UDim.new(0, 12) }, button)
		table.insert(connections, button.Activated:Connect(function()
			skip = true
		end))
	end
end

player:SetAttribute("LobbyLoadSeconds", math.round((os.clock() - started) * 100) / 100)
fill.Size = UDim2.fromScale(1, 1)
percent.Text = "100%"
card.Active = false
local fade = TweenService:Create(card, TweenInfo.new(FADE, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { GroupTransparency = 1 })
fade:Play()
fade.Completed:Wait()
for _, connection in connections do
	connection:Disconnect()
end
gui:Destroy()
