local t=workspace.ApexTower
local a=game.ServerStorage.BeforeStationQuarter
assert(not game:GetService("RunService"):IsRunning() and a:FindFirstChild("Corner"))
local client=game.StarterPlayer.StarterPlayerScripts:FindFirstChild("StationQuarterRail")
if client then client:Destroy() end
for _,v in a.Originals:GetChildren() do v.Parent=t.Depot end
for _,v in a.Forecourt:GetChildren() do v.Parent=t.Forecourt end
a.Corner.Parent=t
workspace.StationQuarter:Destroy()
a:Destroy()
