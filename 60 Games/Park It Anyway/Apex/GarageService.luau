local RunService = game:GetService("RunService")
if not RunService:IsStudio() then return end
local tower = script.Parent
local request = tower:WaitForChild("DriveRequest")
local vehicles = require(game:GetService("ServerScriptService"):WaitForChild("Joyride"):WaitForChild("Services"):WaitForChild("VehicleService"))
local last = {}
local occupiedUntil = 0
game.Players.PlayerRemoving:Connect(function(player)
 last[player] = nil
end)
request.OnServerEvent:Connect(function(player, ...)
 if select("#", ...) ~= 0 then return end
 local now = os.clock()
 if last[player] and now - last[player] < 0.75 then return end
 last[player] = now
 local rec = vehicles.GetRecord(player)
 local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
 if not (rec and humanoid and humanoid.Health > 0 and humanoid.SeatPart == rec.Seat and rec.Chassis.Parent) then
  request:FireClient(player, "Wait for your truck")
  return
 end
 if rec.Chassis.AssemblyLinearVelocity.Magnitude > 4 then
  request:FireClient(player, "Stop the truck first")
  return
 end
 local frame = tower:GetPivot()
 local launch = frame:PointToWorldSpace(Vector3.new(0,0,30))
 if now < occupiedUntil then request:FireClient(player,"Exit busy") return end
 for owner, vehicle in vehicles.Vehicles do
  if owner ~= player and vehicle.Chassis.Parent and (vehicle.Chassis.Position-launch).Magnitude < 28 then
   request:FireClient(player,"Exit busy")
   return
  end
 end
 occupiedUntil = now + 1.5
 vehicles.Teleport(rec,launch,frame.ZVector)
 rec.LastResetTime = now
 rec.OverturnedTime = 0
 pcall(function() rec.Chassis:SetNetworkOwner(player) end)
 request:FireClient(player,true)
end)