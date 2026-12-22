--!strict
-- Client half of GO DRIFT. Follows the server-owned player attribute "Mode": covers the screen,
-- starts or pauses the driving controllers, then uncovers it once the other side is ready.
-- Dashboard renders driving hints. T retains the sedan test shortcut.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Joyride = ReplicatedStorage:WaitForChild("Joyride")
local RemoteRegistry = require(Joyride:WaitForChild("RemoteRegistry"))


local DriveOutController = require(script.Parent:WaitForChild("DriveOutController"))

local TravelController = {}

local player = Players.LocalPlayer

function TravelController.Init(startDriving: () -> any)
	local gui = Instance.new("ScreenGui")
	gui.Name = "Travel"
	gui.ResetOnSpawn = false
	gui.IgnoreGuiInset = true
	gui.DisplayOrder = 500
	local cover = Instance.new("Frame")
	cover.Name = "Cover"
	cover.Size = UDim2.fromScale(1, 1)
	cover.BackgroundColor3 = Color3.fromHex("191B20")
	cover.BackgroundTransparency = 1
	cover.BorderSizePixel = 0
	cover.ZIndex = 5
	cover.Parent = gui
	local row = Instance.new("Frame")
	row.Name = "Buttons"
	row.AnchorPoint = Vector2.new(0, 1)
	row.Size = UDim2.fromOffset(252, 76)
	row.BackgroundTransparency = 1
	row.Visible = false
	local dash = require(script.Parent:WaitForChild("Dashboard"))
 dash.strip(gui, row, function()
  RemoteRegistry.Get("Travel"):FireServer("Roof")
 end, function()
  RemoteRegistry.Get("ResetVehicle"):FireServer()
 end, function()
  RemoteRegistry.Get("Travel"):FireServer("TestLot")
 end)
 row.Parent = gui
	gui.Parent = player:WaitForChild("PlayerGui")

	UserInputService.InputBegan:Connect(function(input, processed)
		if processed or not row.Visible then
			return
		end
		if input.KeyCode == Enum.KeyCode.H then
			RemoteRegistry.Get("Travel"):FireServer("Roof")
		elseif input.KeyCode == Enum.KeyCode.T then
			RemoteRegistry.Get("Travel"):FireServer("TestLot")
		end
	end)

	local function fade(to: number, time: number)
		TweenService:Create(cover, TweenInfo.new(time, Enum.EasingStyle.Quad), { BackgroundTransparency = to }):Play()
	end
	local function waitFor(check: () -> boolean, limit: number)
		local started = os.clock()
		while not check() and os.clock() - started < limit do
			task.wait()
		end
	end

	local session: any = nil
	local current = "Lobby"
	local function sync()
		local mode = player:GetAttribute("Mode")
		if mode == current or (mode ~= "Driving" and mode ~= "Lobby") then
			return
		end
		current = mode
		fade(0, 0.2)
		row.Visible = false
		task.wait(0.22)
		if mode == "Driving" then
			if session then
				session.Resume()
			else
				session = startDriving()
			end
			waitFor(session.IsReady, 6)
			task.wait(0.25)
			-- the garage door scene; it uncovers the screen itself and hands over the wheel
			local calm = session.IsCalm ~= nil and session.IsCalm()
			if session.SetHud then
				session.SetHud(false)
			end
			local waitForWheel = DriveOutController.Play(calm)
			fade(1, 0.35)
			waitForWheel()
			if player:GetAttribute("Mode") == "Driving" then
				if session.SetHud then
					session.SetHud(true)
				end
				row.Visible = true
			end
		else
			local old = player.Character
			if session then
				session.Pause()
			end
			waitFor(function()
				local character = player.Character
				return character ~= nil and character ~= old and character:GetAttribute("LobbyPlaced") == true
			end, 8)
			local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
			if humanoid then
				workspace.CurrentCamera.CameraSubject = humanoid
			end
			task.wait(0.1)
		end
		fade(1, 0.35)
		if player:GetAttribute("Mode") ~= current then
			task.spawn(sync)
		end
	end
	player:GetAttributeChangedSignal("Mode"):Connect(sync)
	task.spawn(sync)
end

return TravelController
