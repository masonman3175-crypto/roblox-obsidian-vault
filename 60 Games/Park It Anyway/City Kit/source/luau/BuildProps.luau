-- Studio build script (Edit mode). Refills workspace.StreetProps from ServerStorage.StreetKit.
-- Safe to run again. Traffic cars (attribute "Loop") are left alone. Run BuildCity first.
-- { kind, x, z, yaw }. Yaw 0 faces +Z (cars and lamp arms: nose -Z, arm +X).
local CollectionService = game:GetService("CollectionService")
local kit = game.ServerStorage.StreetKit
local folder = workspace.StreetProps
local J = game.ReplicatedStorage.Joyride
local list = {}
local function add(kind, yaw, spots)
	for _, s in spots do table.insert(list, { kind, s[1], s[2], s[3] or yaw }) end
end
-- light the curbs
add("Lamp", 90, { { 604, 352 }, { 604, 505 }, { 604, 735 }, { 604, 805 }, { 604, 880 }, { 186.5, 380 }, { 186.5, 720 }, { 186.5, 840 } })
add("Lamp", 0, { { 300, 326.5 }, { 385, 326.5 }, { 455, 326.5 }, { 592, 326.5 }, { 300, 913.5 }, { 385, 913.5 }, { 455, 913.5 }, { 560, 913.5 } })
add("Lamp", 0, { { 430, 418 }, { 330, 572 }, { 430, 572 }, { 320, 668.7 }, { 440, 668.7 }, { 450, 821.3 } })
add("TrafficLight", 180, { { 604, 540 }, { 604, 700 }, { 283.5, 570 }, { 283.5, 670 } })
add("TrafficLight", 0, { { 497, 417.5, 90 }, { 497, 822.5, -90 } })
add("Tree", 0, { { 603.5, 388 }, { 603.5, 467 }, { 603.5, 843 }, { 255, 326.5 }, { 345, 326.5 }, { 255, 913.5 }, { 375, 418 }, { 375, 572 }, { 186.5, 440 }, { 186.5, 555 }, { 186.5, 690 }, { 186.5, 790 } })
add("Cherry", 0, { { 300, 688 }, { 300, 765 }, { 478, 692 }, { 478, 795 }, { 365, 812 }, { 425, 812 } })
-- parked nose first along the outer curbs
add("Sedan", 0, { { 595.8, 365 }, { 595.8, 850 }, { 194.2, 410, 180 } })
add("Taxi", 0, { { 595.8, 440 }, { 320, 334.2, 90 }, { 194.2, 740, 180 } })
add("Van", 0, { { 595.8, 485 }, { 194.2, 530, 180 }, { 440, 905.8, -90 } })
add("Hatch", 0, { { 595.8, 755 }, { 240, 334.2, 90 }, { 194.2, 815, 180 } })
add("Suv", 0, { { 595.8, 795 }, { 420, 334.2, 90 }, { 240, 905.8, -90 } })
add("Meter", 90, { { 602.6, 447 }, { 602.6, 762 } })
-- shop fronts
add("Table", 0, { { 607, 491 }, { 607, 516 } })
add("Chair", 0, { { 607, 487.2, 180 }, { 607, 512.2, 180 } })
add("Stall", -90, { { 608, 419 }, { 608, 440 } })
add("Crate", 90, { { 607, 427 }, { 607, 432 } })
add("Trolley", 30, { { 607, 448.5 } })
add("NewsBox", -90, { { 604, 724 }, { 283.5, 555 } })
add("Bench", -90, { { 607, 748 }, { 186.5, 605, 90 } })
add("Can", 0, { { 604, 755 }, { 470, 326.5 }, { 325, 913.5 } })
add("Mailbox", -90, { { 604, 819 }, { 186.5, 470, 90 } })
add("Hydrant", 0, { { 604, 478 }, { 365, 326.5 }, { 186.5, 640 } })
add("ParkSign", 0, { { 280, 326.5 }, { 480, 913.5 } })
add("Planter", 0, { { 520, 326.8 }, { 570, 326.8 } })
-- market square: stalls along the north side, things to plough through, open ring round the fountain
add("Stall", 0, { { 345, 684 }, { 360, 684 }, { 420, 684 }, { 435, 684 } })
add("Stack", 0, { { 374, 684 }, { 384, 684, 20 }, { 448, 700, 70 }, { 330, 757, 90 }, { 326, 768, 60 } })
add("Crate", 0, { { 352.5, 689 }, { 427.5, 689 } })
add("Table", 0, { { 318, 795 }, { 330, 805 } })
add("Chair", 0, { { 333.8, 805, 90 } })
add("Bench", 0, { { 395, 814, 180 }, { 293, 725, 90 } })
add("Barrier", 90, { { 466, 738 }, { 466, 752 } })
add("Cone", 0, { { 460, 730 }, { 456, 741 }, { 460, 760 } })
add("Box", 25, { { 471, 748, 50 } })

for _, m in folder:GetChildren() do
	if not m:GetAttribute("Loop") then m:Destroy() end
end
local PAINT = { "D9463E", "3E7FD9", "F2EDE2", "3FA77A", "F08A3C", "7A5BC7", "E37FA6", "2F9E9A" }
for id, spec in list do
	local kind = spec[1]
	local m = kit[kind]:Clone()
	local home = CFrame.new(spec[2], 0.1, spec[3]) * CFrame.Angles(0, math.rad(spec[4]), 0)
	m.Name, m.WorldPivot = string.format("%s_%03d", kind, id), CFrame.identity
	for _, p in m:GetChildren() do
		if p:GetAttribute("Tone") == "Paint" then p.Color = Color3.fromHex(if kind == "Taxi" then "FFC234" else PAINT[id % #PAINT + 1]) end
	end
	m:PivotTo(home)
	m:SetAttribute("Kind", kind) m:SetAttribute("Home", home) m:SetAttribute("PropId", id)
	m.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	CollectionService:AddTag(m, "StreetProp")
	m.Parent = folder
end
-- self-check: nothing may start inside a wall, the forecourt, the driving lanes or another prop
local fresh = Instance.new("Folder")
for _, n in { "Config", "StreetWalls", "StreetConfig", "TargetPhysics", "StreetPhysics" } do J[n]:Clone().Parent = fresh end
local SC, SP, TP = require(fresh.StreetConfig), require(fresh.StreetPhysics), require(fresh.TargetPhysics)
local bad, boxes = {}, {}
for _, m in folder:GetChildren() do
	if m:GetAttribute("Loop") then continue end
	local kind = m:GetAttribute("Kind")
	table.insert(boxes, { m.Name, SP.CentreOf(kind, m:GetAttribute("Home")), SC.Get(kind).Size, SC.Get(kind).Class == "Vehicle" })
end
for i, a in boxes do
	local p = a[2].Position
	for _, w in SC.Walls do
		if TP.BoxesOverlap(a[2], a[3], CFrame.new(w[1]), w[2]) then table.insert(bad, a[1] .. " in wall " .. tostring(w[1])) end
	end
	for j = i + 1, #boxes do
		if TP.BoxesOverlap(a[2], a[3], boxes[j][2], boxes[j][3]) then table.insert(bad, a[1] .. " in " .. boxes[j][1]) end
	end
	if p.X > 610 and p.Z > 545 and p.Z < 695 then table.insert(bad, a[1] .. " on forecourt") end
	local street = (p.X > 500 and p.X < 600) or (p.X > 190 and p.X < 280) or (p.Z > 330 and p.Z < 415) or (p.Z > 575 and p.Z < 665) or (p.Z > 825 and p.Z < 910)
	if street and p.X > 190 and p.X < 600 and p.Z > 330 and p.Z < 910 and not a[4] then table.insert(bad, a[1] .. " in the road") end
	if a[4] and not (p.X > 591 or p.X < 199 or p.Z < 339 or p.Z > 901) then table.insert(bad, a[1] .. " in a lane") end
end
assert(#bad == 0, table.concat(bad, "\n"))
return #boxes .. " props placed, none overlapping"
