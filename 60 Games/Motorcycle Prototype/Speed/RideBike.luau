-- Starts the ride and runs everything once per frame, in order:
-- controls -> physics -> head -> bike model -> camera -> sound -> numbers.
-- Single-player prototype: all of this runs on your own computer.
local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local StarterGui = game:GetService("StarterGui")
local Stats = game:GetService("Stats")
local UserInputService = game:GetService("UserInputService")

local Moto = ReplicatedStorage:WaitForChild("Moto")
local Config = require(Moto:WaitForChild("BikeConfig"))
local BikeSim = require(Moto:WaitForChild("BikeSim"))
local BikeModel = require(Moto:WaitForChild("BikeModel"))
local RiderCamera = require(Moto:WaitForChild("RiderCamera"))
local highway = Config.World.HighwayTest
local TestGround = require(Moto:WaitForChild(if highway then "HighwayTest" else "TestGround"))
local Blur = require(Moto:WaitForChild(if highway then "MotionBlur" else "SpeedBlur"))
local BikeSmear = require(Moto:WaitForChild("BikeSmear"))
local ContactShadow = require(Moto:WaitForChild("ContactShadow"))
local LightLooks = require(Moto:WaitForChild("LightLooks"))
local Mist = require(Moto:WaitForChild("Mist"))
local BikeAudio = require(Moto:WaitForChild("BikeAudio"))
local Telemetry = require(Moto:WaitForChild("Telemetry"))
local Traffic = require(Moto:WaitForChild("Traffic"))
local Menus = require(Moto:WaitForChild("Menus"))
local Crash = require(Moto:WaitForChild("Crash"))
local FreeCam = require(Moto:WaitForChild("FreeCam"))
local TitleScene = require(Moto:WaitForChild("TitleScene"))
local Land = require(Moto:WaitForChild("Land"))
local WheatHills = require(Moto:WaitForChild("WheatHills"))

-- The maps you can pick on the title screen. look: its own light, nothing = the ones L goes through.
-- words and picture: what the card says and shows.
local MAPS = { { name = "Outskirts", words = "Gray highway, four lanes", picture = "rbxassetid://72428647023669", ground = TestGround, blur = Blur, mist = highway } }
if highway then
	table.insert(MAPS, { name = "Wheat Hills", words = "Golden hour, two lanes", picture = "rbxassetid://140292297944656", ground = WheatHills, blur = WheatHills.Blur, look = LightLooks.Wheat })
	if RunService:IsStudio() then -- not for players yet
		local WheatTest = require(Moto:WaitForChild("WheatTest"))
		table.insert(MAPS, { name = "Wheat Test", words = "The new Wheat Hills, only in Studio", picture = "rbxassetid://114918576964986", ground = WheatTest, blur = WheatTest.Blur, look = LightLooks.WheatTest })
	end
end
local map, wanted = MAPS[1], 1

local S = Config.StudsPerMeter
local player = Players.LocalPlayer
local context = ReplicatedStorage:WaitForChild("Inputs"):WaitForChild("RideContext")
local function action(name)
	return context:WaitForChild(name)
end
local throttle, brake, steer, tuck = action("Throttle"), action("Brake"), action("Steer"), action("Tuck")

local model = BikeModel.new()
model.folder.Parent = workspace
local audio = BikeAudio.new()
local telemetry = Telemetry.new(player:WaitForChild("PlayerGui"))
local ground, stage, blur, mist, traffic
local function build()
	ground, stage = map.ground.build()
	ground.Parent = workspace
	local old = blur
	blur = map.blur.new(stage)
	if old then -- your settings stay
		blur.on, blur.profile, blur.parts = old.on, old.profile, old.parts
	end
	mist = if map.mist then Mist.new(stage.loop) else nil
	traffic = if highway then Traffic.new(stage.loop, map.ground.traffic) else nil
	blur.cars = traffic and traffic.cars -- they can drive in front of the sun
end
build()
local smear = BikeSmear.new(model)
local shadow = ContactShadow.new()
local lens = Instance.new("ScreenGui")
lens.Name, lens.DisplayOrder, lens.ScreenInsets, lens.ResetOnSpawn = "Lens", -10, Enum.ScreenInsets.None, false
local dirt = Instance.new("ImageLabel")
dirt.Size, dirt.BackgroundTransparency, dirt.ScaleType = UDim2.fromScale(1, 1), 1, Enum.ScaleType.Crop
dirt.Image, dirt.ImageTransparency = Config.Lens.Picture, 1 - Config.Lens.Strength
dirt.Parent = lens
local fade = Instance.new("UIGradient") -- dirt only shows against light, so mostly on the sky
fade.Rotation = 90
fade.Transparency = NumberSequence.new({
	NumberSequenceKeypoint.new(0, 0),
	NumberSequenceKeypoint.new(0.45, 0.2),
	NumberSequenceKeypoint.new(0.75, 0.75),
	NumberSequenceKeypoint.new(1, 0.8),
})
fade.Parent = dirt
lens.Parent = player:WaitForChild("PlayerGui")
local look = LightLooks.Start
local function light()
	return map.look or LightLooks.List[look]
end
LightLooks.apply(light())

local state, head
-- rolling: true after a crash, so you don't have to speed up from zero again
local function reset(rolling)
	local auto = if state then state.auto else Config.Gearbox.AutoByDefault
	local level = if head then head.level else 1
	state = BikeSim.new()
	state.auto = auto
	state.x = map.ground.start or (if highway then Config.Crash.StartX else 1.75)
	if rolling == true then
		BikeSim.roll(state, Config.Crash.RollMph)
	end
	head = RiderCamera.new()
	head.level = level
end
reset()

action("ShiftUp").Pressed:Connect(function()
	BikeSim.shift(state, 1)
end)
action("ShiftDown").Pressed:Connect(function()
	BikeSim.shift(state, -1)
end)
action("GearMode").Pressed:Connect(function()
	state.auto = not state.auto
end)
action("Reset").Pressed:Connect(function()
	reset()
end)
action("Telemetry").Pressed:Connect(function()
	telemetry:toggle()
end)
action("Effects").Pressed:Connect(function()
	head:nextLevel()
end)
action("Blur").Pressed:Connect(function()
	blur.on = not blur.on
	telemetry:say("Motion blur " .. (if blur.on then "on" else "off"))
end)
action("Light").Pressed:Connect(function()
	if not map.look then
		look = look % #LightLooks.List + 1
	end
	telemetry:say("Light: " .. LightLooks.apply(light()))
end)
if highway then
	action("BlurStrength").Pressed:Connect(function()
		blur.profile = blur.profile % #Config.MotionBlur.Shutters + 1
		telemetry:say("Motion blur: " .. Config.MotionBlur.Shutters[blur.profile].name)
	end)
	for name, part in { BlurRoad = "road", BlurLines = "lines", BlurPosts = "posts", BlurPlants = "plants", BlurBike = "bike" } do
		action(name).Pressed:Connect(function()
			blur.parts[part] = not blur.parts[part]
			telemetry:say(`Blur on {part}: ` .. (if blur.parts[part] then "on" else "off"))
		end)
	end
end

local ready = false
local scene = TitleScene.new(model)
local remotes = ReplicatedStorage:WaitForChild("Remotes")
local export
local shutters = Config.MotionBlur.Shutters
local switch -- goes to the map you want
local menus = Menus.new(player:WaitForChild("PlayerGui"), function(mode)
	context.Enabled = mode == nil -- the riding keys do nothing while a menu is open
	if mode ~= "photo" then
		scene:set(mode == "start", light())
	end
	if mode == "pause" or mode == "dead" then
		audio:quiet()
	end
	if ready then
		remotes.SaveSettings:FireServer(export())
	end
end, reset, {
	{
		name = "Camera shake",
		get = function()
			return ({ "Full", "Low", "Off" })[head.level]
		end,
		next = function()
			head:nextLevel()
		end,
	},
	{
		name = "Motion blur",
		get = function()
			local name = if highway then shutters[blur.profile].name else "on"
			return if blur.on then name:sub(1, 1):upper() .. name:sub(2) else "Off"
		end,
		next = function()
			if not blur.on then
				blur.on, blur.profile = true, 1
			elseif highway and blur.profile < #shutters then
				blur.profile += 1
			else
				blur.on = false
			end
		end,
	},
	{
		name = "Gears",
		get = function()
			return if state.auto then "Automatic" else "Manual"
		end,
		next = function()
			state.auto = not state.auto
		end,
	},
}, {
	name = "Map",
	list = MAPS,
	get = function()
		return MAPS[wanted].name
	end,
	pick = function(name)
		for i, one in MAPS do
			if one.name == name then
				wanted = i
			end
		end
		if ready then
			switch()
		end
	end,
	next = function()
		wanted = wanted % #MAPS + 1
		if ready then
			switch()
		end
	end,
})
export = function()
	return menus:export()
end
local free = if RunService:IsStudio() then FreeCam.new(player.PlayerGui) else nil
if free then
	local was
	UserInputService.InputBegan:Connect(function(input)
		if input.KeyCode ~= Enum.KeyCode.C or not ready or menus.asking or menus.mode == "dead" then
			return
		end
		if not free.on then
			was = menus.mode
			menus:set("photo")
			free:set(true)
		else
			free:set(false)
			menus:set(was)
			scene:hideArms()
		end
	end)
end
local menuKeys = ReplicatedStorage.Inputs:WaitForChild("MenuContext")
menuKeys:WaitForChild("Pause").Pressed:Connect(function()
	if ready then
		menus:toggle()
	end
end)
menuKeys:WaitForChild("Respawn").Pressed:Connect(function()
	menus:respawn()
end)

-- Bike, car, tree and road pictures can't be asked for ahead of time (PreloadAsync skips SurfaceAppearance
-- and MaterialVariant). They only load once they are on screen. So this shows them all behind the loading screen.
local function lineUp()
	local folder = Instance.new("Folder")
	folder.Name = "LineUp"
	local i, eye = 0, workspace.CurrentCamera.CFrame
	for _, mesh in Moto.TrafficMeshes:GetChildren() do
		if mesh:FindFirstChildOfClass("SurfaceAppearance") then
			local p = mesh:Clone()
			p.Size *= 9 / math.max(p.Size.X, p.Size.Y, p.Size.Z)
			p.CFrame = eye * CFrame.new((i % 8 - 3.5) * 10, 18 - i // 8 * 9, -20) * CFrame.Angles(0, math.rad(60), 0)
			p.Parent = folder
			i += 1
		end
	end
	folder.Parent = workspace
	return folder
end

-- Waits until nothing new has come in for a moment.
local function settle(late)
	local tracked = Stats.MemoryTrackingEnabled
	local quiet = if tracked then 1.5 else 3 -- s
	local function pictures()
		return if tracked then Stats:GetMemoryUsageMbForTag(Enum.DeveloperMemoryTag.GraphicsTexture) else 0
	end
	local since, before = os.clock(), pictures()
	while os.clock() - since < quiet and os.clock() < late do
		task.wait(0.1)
		local now = pictures()
		if ContentProvider.RequestQueueSize > 0 or math.abs(now - before) > 1 then
			since, before = os.clock(), now
		end
	end
end

function switch()
	if MAPS[wanted] == map then
		return
	end
	ground:Destroy()
	blur:destroy()
	if mist then
		mist:destroy()
	end
	traffic:destroy()
	Land.clear()
	map = MAPS[wanted]
	build()
	reset()
	local title = scene.on
	scene:use(map.ground.title, map.look)
	scene:set(title, light())
	if not title then
		LightLooks.apply(light())
	end
	menus:setNight(not map.look)
	if ready then -- it's black now, wait until everything is there
		repeat
			task.wait()
		until stage.land == 1
		pcall(ContentProvider.PreloadAsync, ContentProvider, { blur.folder })
		settle(os.clock() + 15)
	end
end

-- The loading screen (ReplicatedFirst) shows this number and goes away at 1.
task.spawn(function()
	local things = { Moto:GetDescendants(), workspace:GetDescendants(), menus.gui:GetDescendants(), game:GetService("MaterialService"):GetDescendants(), game:GetService("Lighting"):GetDescendants(), { dirt } }
	local done = 0
	for _, list in things do
		task.spawn(function()
			pcall(ContentProvider.PreloadAsync, ContentProvider, list)
			done += 1
		end)
	end
	local restored = false
	task.spawn(function()
		local ok, data = pcall(remotes.LoadSettings.InvokeServer, remotes.LoadSettings)
		if ok and data and not ready then
			menus:restore(data)
			switch()
		end
		restored = true
	end)
	local late = os.clock() + 60 -- never wait longer than this for a slow picture
	repeat
		local land = if highway then stage.land else 1
		player:SetAttribute("Loaded", land * 0.4 + done / #things * 0.3)
		task.wait()
	until land == 1 and (done == #things and restored or os.clock() > late)
	local line = lineUp()
	settle(late)
	line:Destroy()
	player:SetAttribute("Loaded", 0.85)
	settle(late) -- once more with nothing in front of the road
	menus:set("start")
	settle(late) -- and the title screen's view
	if MAPS[wanted] ~= map then -- you clicked the map button while it was still loading
		switch()
		settle(late)
	end
	ready = true
	player:SetAttribute("Loaded", 1)
end)

local function readInput()
	if not ready or menus.mode then
		return { throttle = 0, brake = 1, steer = 0, tuck = false, analog = false }
	end
	local c = Config.Input
	local analog = UserInputService.PreferredInput == Enum.PreferredInput.Gamepad
	local side = -steer:GetState().X -- left is positive in the physics
	if analog then
		local amount = math.clamp((math.abs(side) - c.StickDeadzone) / (1 - c.StickDeadzone), 0, 1)
		side = math.sign(side) * amount ^ c.StickCurve
	end
	local brakeAmount = math.clamp(brake:GetState(), 0, 1)
	return {
		throttle = math.clamp(throttle:GetState(), 0, 1) * (1 - brakeAmount), -- brakes win
		brake = brakeAmount,
		steer = math.clamp(side, -1, 1),
		tuck = tuck:GetState() == true,
		analog = analog,
	}
end

-- An action cam scans the picture from top to bottom. When it turns meanwhile, straight things come out bent.
local lastEye, slant, stretch = nil, 0, 0
local function wobble(eye, fov, dt)
	local c = Config.Lens
	if lastEye and dt > 0 then
		local up, side = (lastEye:Inverse() * eye.Rotation):ToEulerAnglesYXZ()
		local scale = c.Wobble / dt / (2 * math.tan(math.rad(fov / 2)))
		local soft = 1 - math.exp(-40 * dt)
		slant += (math.clamp(side * scale, -c.WobbleMost, c.WobbleMost) - slant) * soft
		stretch += (math.clamp(up * scale, -c.WobbleMost, c.WobbleMost) - stretch) * soft
	end
	lastEye = eye.Rotation
	return CFrame.new(0, 0, 0, 1, slant, 0, 0, 1 + stretch, 0, 0, 0, 1)
end

-- Puts the camera where the rider's eyes are.
local function aim(dt)
	local road = CFrame.new(state.x, 0, state.z) * CFrame.Angles(0, state.heading, 0)
	local eye, fov = head:update(state, road, dt)
	local camera = workspace.CurrentCamera
	camera.CameraType = Enum.CameraType.Scriptable
	camera.FieldOfView = math.min(fov, 120) -- the widest Roblox can go
	camera.CFrame = CFrame.new(eye.Position * S) * eye.Rotation * wobble(eye, camera.FieldOfView, dt)
	camera.Focus = CFrame.new(eye.Position * S)
	return road, eye
end

local function ride(dt)
	if menus.mode == "dead" then
		return
	elseif menus.mode == "pause" then
		local still = table.clone(head) -- even a step of 0 moves the head a hair
		aim(0) -- so you see the field of view change
		for name, value in still do
			head[name] = value
		end
		return
	end
	BikeSim.step(state, readInput(), dt, map.ground.height)
	if traffic and not menus.mode then
		local hit, hard, away = Crash.check(state, map.ground.walls, traffic.cars, dt, map.ground.open)
		if hit == "dead" then
			menus:die()
			return
		elseif hit then
			menus:play("Bump", 0.25 + 0.75 * hard, (if hit == "wall" then 0.75 else 0.95) + math.random() * 0.15)
			head:jolt(hard, away)
		end
	end
	map.ground.wrap(state)

	local road, eye = aim(dt)
	local pitch = math.atan((state.front - state.rear) / Config.Bike.Wheelbase)
	local bike = road
		* CFrame.Angles(0, 0, state.lean)
		* CFrame.new(Vector3.new(0, (state.front + state.rear) / 2, 0) + head:engineShake(state))
		* CFrame.Angles(pitch, 0, 0)
	model:pose(state, bike, road, eye, state.throttle, dt)
	model:updateDash(state)
	scene:update(state)
	shadow:update(state, road)

	blur:update(state, eye, dt)
	smear:update(bike, eye, if highway then blur:shutter("bike") else 0, dt)
	if mist then
		mist:update(state, eye, if scene.on then LightLooks.Title else light(), dt)
	end
	if traffic then
		traffic:update(state, eye, blur:shutter("traffic"), dt)
	end
	if ready then
		audio:update(state)
	end
	telemetry:update(state, head, dt)
end

local function frame(dt)
	ride(dt)
	if menus.mode == "start" then
		scene:aim()
	end
	if free and free.on then
		free:update(dt)
	end
	if blur.glare then
		blur:glare(dt) -- needs the camera where it ends up
	end
	menus:update(dt)
end

pcall(function()
	StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.All, false)
end)
RunService:BindToRenderStep("RideBike", Enum.RenderPriority.Camera.Value + 1, frame)

script.Destroying:Connect(function()
	RunService:UnbindFromRenderStep("RideBike")
	ground:Destroy()
	model.folder:Destroy()
	audio.folder:Destroy()
	telemetry.gui:Destroy()
	menus:destroy()
	scene:destroy()
	if free then
		free:destroy()
	end
	lens:Destroy()
	blur:destroy()
	smear:destroy()
	shadow:destroy()
	if mist then
		mist:destroy()
	end
	if traffic then
		traffic:destroy()
	end
end)
