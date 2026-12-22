-- Visual train only. Reverse inside the two covered sections.
local RunService=game:GetService("RunService")
local train=workspace:WaitForChild("StationQuarter"):WaitForChild("Local")
local origin=CFrame.new(526,43,620)
local elapsed=0
local connection
connection=RunService.Heartbeat:Connect(function(dt)
 if not train.Parent then connection:Disconnect() return end
 elapsed+=dt
 if elapsed<1/40 then return end
 elapsed=0
 local camera=workspace.CurrentCamera
 if camera and (camera.CFrame.Position-origin.Position).Magnitude>800 then return end
 local phase=workspace:GetServerTimeNow()%40
 local z=368-36.8*math.abs(phase-20)
 train:PivotTo(origin*CFrame.new(0,0,z))
end)
