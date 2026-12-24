-- Test only: exact same places and poses for every picture. Not used by the game.
return function()
	local player = game.Players.LocalPlayer
	local RS = game:GetService("RunService")
	RS:UnbindFromRenderStep("RideBike")
	player.PlayerScripts.RideBike:Destroy()
	task.wait(0.3)
	for _, n in { "HighwayTest", "MotionBlur", "PlayerBike", "ContactShadow" } do
		local f = workspace:FindFirstChild(n)
		if f then f:Destroy() end
	end
	local d = game.Lighting:FindFirstChild("BikeBlur")
	if d then d:Destroy() end
	local gui = player.PlayerGui:FindFirstChild("BikeTelemetry")
	if gui then gui:Destroy() end
	local Moto = game.ReplicatedStorage.Moto
	local Config = require(Moto.BikeConfig)
	local Sim, Model, Cam = require(Moto.BikeSim), require(Moto.BikeModel), require(Moto.RiderCamera)
	local Ground, Blur, Shadow = require(Moto.HighwayTest), require(Moto.MotionBlur), require(Moto.ContactShadow)
	local S, V = Config.StudsPerMeter, Vector3.new
	local ground, stage = Ground.build()
	ground.Parent = workspace
	local model = Model.new()
	model.folder.Parent = workspace
	local st, head = Sim.new(), Cam.new()
	st.auto, head.level = true, 3
	local T = { blur = Blur.new(stage), shadow = Shadow.new(), looks = require(Moto.LightLooks), ground = ground, model = model, st = st, mph = 0, lean = 0, heading = 0, x = 1.875, z = 130, dts = {}, cost = {} }
	RS:BindToRenderStep("TestDrive", 201, function(dt)
		st.speed = T.mph / 2.23694
		Sim.step(st, { throttle = T.mph > 0 and 0.6 or 0, brake = 0, steer = 0, tuck = T.tuck == true, analog = true }, dt, Ground.height)
		st.speed = T.mph / 2.23694
		st.front, st.rear = 0, 0
		st.lean, st.heading, st.x = T.lean, T.heading, T.x
		Ground.wrap(st)
		if T.z then st.z = T.z end
		local road = CFrame.new(st.x, 0, st.z) * CFrame.Angles(0, st.heading, 0)
		local eye, fov = head:update(st, road, dt)
		model:pose(st, road * CFrame.Angles(0, 0, st.lean), road, eye, 0.6, dt)
		model:updateDash(st)
		local c = workspace.CurrentCamera
		c.CameraType, c.FieldOfView = Enum.CameraType.Scriptable, T.cam and (T.cam[3] or 60) or fov
		c.CFrame = CFrame.new(eye.Position * S) * eye.Rotation
		if T.cam then c.CFrame = CFrame.lookAt(T.cam[1] * S, T.cam[2] * S) end
		if T.z then T.blur.old = eye + V(0, 0, st.speed * dt) end
		T.blur.on = not T.cam
		T.blur:update(st, if T.cam then CFrame.new(T.cam[1]) else eye, dt)
		local t = os.clock()
		T.shadow:update(st, road)
		table.insert(T.cost, (os.clock() - t) * 1000)
		table.insert(T.dts, dt * 1000)
	end)
	local views = {
		still = { 0 }, fast = { 134 }, tuck = { 300, tuck = true }, left = { 100, lean = 0.6, heading = 0.12, x = 0 },
		side = { 0, cam = { V(4.6, 1.3, 127.6), V(1.875, 0.55, 130), 45 } },
		close = { 0, cam = { V(2.25, 1.45, 130.15), V(2.0, 0.93, 129.55), 50 } },
		horizon = { 0, cam = { V(1.875, 1.0, 120), V(1.875, 3.2, 100), 60 } },
		high = { 0, cam = { V(30, 35, 190), V(-8, 12, 60), 60 } },
	}
	function T.view(name)
		local v = views[name]
		T.mph, T.tuck, T.lean, T.heading, T.x, T.z, T.cam = v[1], v.tuck, v.lean or 0, v.heading or 0, v.x or 1.875, 130, v.cam
	end
	shared.T = T
	return T
end
