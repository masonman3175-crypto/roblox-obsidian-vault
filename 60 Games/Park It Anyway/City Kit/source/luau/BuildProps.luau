-- Studio build script (Edit mode). Refills workspace.StreetProps from ServerStorage.StreetKit and
-- workspace.ParkingBays. Safe to run again. Traffic cars (attribute "Loop") are left alone.
-- Run BuildCity first. { kind, x, z, yaw, floor }. Yaw 0 faces +Z (cars and lamp arms: nose -Z, arm +X).
local CollectionService = game:GetService("CollectionService")
local kit = game.ServerStorage.StreetKit
local folder = workspace.StreetProps
local J = game.ReplicatedStorage.Joyride
local list = {}
local function add(kind, yaw, spots)
	for _, s in spots do table.insert(list, { kind, s[1], s[2], s[3] or yaw, s[4] or 0 }) end
end
-- parking bays: { x, z, yaw (0 = along Z), tier, floor }. Each gets a car at both ends, so keep these first.
local BAYS = {
	{ 595.5, 440, 0, 1 }, { 595.5, 800, 0, 1 }, { 520.5, 450, 180, 1 }, { 520.5, 790, 180, 1 },
	{ 194.5, 450, 180, 1 }, { 194.5, 800, 180, 1 }, { 261.5, 470, 0, 1 },
	{ 440, 334.5, 90, 1 }, { 440, 587.5, -90, 1 }, { 420, 652.5, 90, 1 }, { 400, 905.5, -90, 1 },
	{ 316, 421, 90, 2, 18 }, { 284, 465, 0, 2, 18 }, { 346, 470, 0, 2, 18 },
	{ 281.5, 676, 0, 3, 18 }, { 449, 566, 90, 3, 21 }, { 467, 512, 0, 3, 21 },
	{ 60, 334.5, 90, 1 }, { 120, 587.5, -90, 1 }, { 0, 652.5, 90, 1 }, { 60, 905.5, -90, 1 },
	{ -64.5, 480, 0, 1 }, { -64.5, 780, 0, 1 }, { -131.5, 450, 180, 1 }, { -131.5, 800, 180, 1 },
	{ 132, 474, 90, 2 }, { -2, 518, 90, 2 }, { 150, 681, 90, 2 }, { -190, 740, 0, 2 }, { -190, 480, 0, 2 },
}
-- up on a level: the foot of the ramp that leads there, so the marker can point at it
local function via(x, z, floor)
	if (floor or 0) == 0 then return nil end
	return if z > 640 then Vector3.new(291, 0, 834) elseif x > 390 then Vector3.new(410, 0, 406) else Vector3.new(372, 0, 407)
end
local LONG = { Sedan = 12.2, Taxi = 12.2, Hatch = 10, Suv = 12.2, Van = 14 }
local CARS = { "Sedan", "Taxi", "Hatch", "Suv", "Sedan", "Van", "Hatch" }
local bays = workspace:FindFirstChild("ParkingBays")
if bays then bays:Destroy() end
bays = Instance.new("Folder")
bays.Name = "ParkingBays"
for i, b in BAYS do
	local floor = b[5] or 0
	local at = CFrame.new(b[1], floor + 0.5, b[2]) * CFrame.Angles(0, math.rad(b[3]), 0)
	local p = Instance.new("Part")
	p.Name, p.Size, p.CFrame = string.format("Bay_%02d", i), Vector3.new(9, 1, 21), at
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow, p.Transparency = true, false, false, false, false, 1
	p:SetAttribute("BayId", i) p:SetAttribute("Tier", b[4]) p:SetAttribute("Via", via(b[1], b[2], b[5]))
	for k, side in { -1, 1 } do
		local kind = CARS[(i * 2 + k) % #CARS + 1]
		local spot = at * Vector3.new(0, 0, side * (11.5 + LONG[kind] / 2))
		table.insert(list, { kind, spot.X, spot.Z, b[3], floor })
		p:SetAttribute(if side < 0 then "FrontProp" else "BackProp", #list)
	end
	p.Parent = bays
end
-- light the curbs
add("Lamp", 90, { { 604, 352 }, { 604, 480 }, { 604, 545 }, { 604, 695 }, { 604, 765 }, { 604, 835 }, { 186.5, 420 }, { 186.5, 460 }, { 186.5, 685 } })
add("Lamp", 0, { { 300, 326.5 }, { 385, 326.5 }, { 592, 326.5 }, { 300, 913.5 }, { 385, 913.5 }, { 560, 913.5 } })
add("Lamp", 0, { { 512, 500, 180 }, { 512, 700, 180 }, { 486, 406.8 }, { 440, 580.9 }, { 452, 660 }, { 460, 833.3 } })
add("TrafficLight", 180, { { 604, 562 }, { 604, 678 }, { 270, 580.5 }, { 270, 660 } })
add("TrafficLight", 0, { { 513, 406.5, 90 }, { 513, 833.5, -90 } })
add("Tree", 0, { { 603.5, 512 }, { 603.5, 728 }, { 603.5, 800 }, { 255, 326.5 }, { 345, 326.5 }, { 255, 913.5 }, { 345, 913.5 }, { 186.5, 440 }, { 186.5, 555 }, { 186.5, 790 }, { 512, 470 }, { 512, 725 } })
add("Cherry", 0, { { 352, 690 }, { 352, 775 }, { 474, 692 }, { 474, 805 }, { 435, 818 }, { 474, 750 } })
-- a few more cars along the curbs
add("Van", 0, { { 595.5, 365 }, { 194.5, 535, 180 }, { 310, 905.5, -90 } })
add("Suv", 0, { { 595.5, 858 }, { 250, 334.5, 90 } })
add("Taxi", 0, { { 595.5, 505 }, { 194.5, 712, 180 } })
add("Hatch", 0, { { 595.5, 735 }, { 194.5, 700, 180 } })
add("Meter", 90, { { 602.6, 430 }, { 602.6, 790 }, { 513.6, 440 } })
-- shop fronts
add("Table", 0, { { 607, 500 }, { 500, 444 }, { 607, 724 }, { 508, 536, 0 } })
add("Stall", -90, { { 608, 418 }, { 608, 436 } })
add("Crate", 90, { { 607, 427 }, { 484, 500 } })
add("Trolley", 30, { { 607, 449 }, { 484, 556 } })
add("NewsBox", -90, { { 604, 715 }, { 512, 582, 90 }, { 186.5, 575, 90 } })
add("Bench", -90, { { 607, 748 }, { 511, 685 } })
add("Can", 0, { { 604, 757 }, { 470, 326.5 }, { 604, 425 } })
add("Mailbox", -90, { { 604, 822 }, { 186.5, 470, 90 } })
add("Hydrant", 0, { { 604, 492 }, { 365, 326.5 }, { 186.5, 730 }, { 512, 810 } })
add("ParkSign", 0, { { 280, 326.5 }, { 272, 500, 90 } })
add("Planter", 0, { { 520, 326.8 }, { 570, 326.8 }, { 336, 700, 90 }, { 336, 760, 90 } })
-- market square: a slalom of stalls, tables and planters round the fountain, open enough to slide through
add("Stall", 0, { { 366, 676 }, { 440, 676 }, { 345, 720, 90 }, { 345, 733, 90 }, { 452, 790, 30 }, { 372, 806, -20 } })
add("Stack", 0, { { 452, 688, 70 }, { 345, 752, 90 }, { 484, 562, 0 }, { 384, 700, 30 }, { 440, 802, 15 } })
add("Crate", 0, { { 373, 683 }, { 446, 683 }, { 352, 726.5 }, { 390, 705, 40 }, { 446, 807 } })
add("Table", 0, { { 366, 716 }, { 366, 734 }, { 456, 716 }, { 456, 734 }, { 456, 756 }, { 392, 792 }, { 412, 800 }, { 430, 790 } })
add("Planter", 0, { { 378, 748, 90 }, { 446, 748, 90 }, { 412, 780 }, { 388, 772, 45 }, { 436, 772, -45 }, { 388, 724, -45 }, { 436, 724, 45 } })
add("Bench", 0, { { 412, 828, 180 }, { 470, 722, -90 }, { 470, 774, -90 } })
add("Barrier", 90, { { 480, 738 }, { 480, 752 }, { 270, 690 } })
add("Cone", 0, { { 474, 730 }, { 478, 762 }, { 374, 762 }, { 380, 782 }, { 444, 782 }, { 450, 766 }, { 398, 676 }, { 422, 676 } })
-- car park and roofs: easy to miss, fun to hit
add("Cone", 0, { { 340, 540, 0, 18 }, { 340, 556, 0, 18 }, { 312, 786, 0, 18 }, { 326, 800, 0, 18 }, { 312, 814, 0, 18 } })
add("Crate", 0, { { 344, 566, 0, 18 }, { 430, 484, 0, 21 }, { 436, 484, 30, 21 } })
add("Stack", 90, { { 382, 566, 90, 18 }, { 322, 820, 90, 18 }, { 456, 486, 90, 21 } })
-- the tunnel: things to weave round
add("Can", 0, { { 414, 516 }, { 450, 538 } })
add("Box", 0, { { 432, 537 }, { 436, 516, 30 }, { 464, 517, 10 } })
-- mall: planters and seats down the halls, kiosks at the corners of the middle
add("Planter", 90, { { 112, 496 }, { 140, 496 }, { 18, 496 }, { -14, 496 } })
add("Bench", 0, { { 126, 489 }, { 126, 503, 180 }, { 2, 489 }, { 2, 503, 180 } })
add("Stall", 0, { { 41, 474, 135 }, { 89, 474, -135 }, { 41, 518, 45 } })
add("Table", 0, { { 154, 485 }, { 154, 507 }, { -28, 485 }, { -28, 507 } })
add("Can", 0, { { 104, 473 }, { 26, 519 } })
add("Stack", 0, { { 44, 440, 90 }, { 87, 452, 90 } })
add("Crate", 0, { { 44, 447 }, { 87, 459, 20 } })
add("Cone", 0, { { 58, 430 }, { 72, 430 }, { 50, 556 }, { 80, 556 } })
-- mall sidewalks
add("Lamp", 90, { { -56.5, 430 }, { -56.5, 560 }, { -56.5, 672 }, { -56.5, 820 } })
add("Lamp", 0, { { 20, 408 }, { 120, 408 }, { 20, 580 }, { 150, 580 }, { 30, 660.5, 180 }, { 110, 660.5, 180 }, { 20, 832.5 }, { 110, 832.5 } })
add("Tree", 0, { { -12, 408 }, { 160, 409 }, { -50, 545 }, { 186.5, 545 }, { -12, 578 }, { 104, 578 } })
add("TrafficLight", 180, { { 186.5, 580 }, { 186.5, 661 }, { -56.5, 580 }, { -56.5, 661 } })
-- park: groves, picnic lawn, flower planters round the ring road
add("Tree", 0, { { -44, 675 }, { -28, 672 }, { 20, 674 }, { -46, 815 }, { -30, 822 }, { 24, 818 }, { 44, 800 }, { 86, 818 }, { 100, 676 }, { 170, 760 }, { 176, 780 }, { 172, 805 }, { 90, 760 }, { 158, 822 } })
add("Cherry", 0, { { -48, 700 }, { 36, 694 }, { 40, 780 }, { 92, 794 }, { 106, 756 }, { 150, 754 }, { 164, 815 }, { -48, 794 }, { 118, 822 } })
add("Table", 0, { { 88, 675 }, { 112, 672 }, { 46, 768 }, { 52, 786 }, { 88, 776 } })
add("Bench", 0, { { -10, 702 }, { -10, 802, 180 }, { 98, 806, 60 }, { 130, 758 } })
add("Planter", 0, { { -34, 728, 45 }, { 14, 728, -45 }, { -34, 776, -45 }, { 14, 776, 45 } })
add("Stall", 0, { { 48, 690, 90 }, { 80, 752, -90 } })
add("Hydrant", 0, { { -56.5, 700 }, { 104, 409 } })
-- boardwalk: stalls and lamps down the sea side, seats facing the water
add("Lamp", -90, { { -141, 350 }, { -141, 410 }, { -141, 500 }, { -141, 560 }, { -141, 690 }, { -141, 760 }, { -141, 850 } })
add("Stall", 90, { { -192, 380 }, { -192, 398 }, { -192, 416 }, { -192, 700 }, { -192, 800 }, { -192, 818 }, { -192, 836 } })
add("Bench", 90, { { -196, 530 }, { -196, 560 }, { -196, 672 }, { -196, 780 }, { -196, 870 } })
add("Table", 0, { { -176, 384 }, { -176, 402 }, { -176, 806 }, { -168, 826 }, { -180, 850 }, { -164, 862 } })
add("Crate", 0, { { -186, 389 }, { -186, 407 }, { -186, 809 }, { -186, 827 } })
add("Can", 0, { { -196, 545 }, { -141, 720 } })
add("Cone", 0, { { -160, 700 }, { -150, 716 }, { -160, 732 }, { -150, 748 }, { -160, 764 }, { -150, 780 }, { -160, 796 } })
-- cars along the new curbs
add("Sedan", 0, { { -64.5, 540 }, { -64.5, 700 }, { 10, 334.5, 90 }, { -20, 905.5, -90 } })
add("Hatch", 0, { { -131.5, 520, 180 }, { 130, 334.5, 90 }, { 10, 587.5, -90 } })
add("Van", 0, { { -131.5, 710, 180 }, { 130, 905.5, -90 } })
add("Taxi", 0, { { -131.5, 380, 180 }, { 104, 652.5, 90 } })

for _, m in folder:GetChildren() do
	if not m:GetAttribute("Loop") then m:Destroy() end
end
local PAINT = { "D9463E", "3E7FD9", "F2EDE2", "3FA77A", "F08A3C", "7A5BC7", "E37FA6", "2F9E9A" }
for id, spec in list do
	local kind = spec[1]
	local m = kit[kind]:Clone()
	local home = CFrame.new(spec[2], spec[5] + 0.1, spec[3]) * CFrame.Angles(0, math.rad(spec[4]), 0)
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
bays.Parent = workspace
-- traffic: { lane, cars }, spread evenly. Extra cars are copied from the ones already here
local ST = require(J.StreetTraffic:Clone())
local spare, id = {}, 501
for _, m in folder:GetChildren() do if m:GetAttribute("Loop") then table.insert(spare, m) end end
table.sort(spare, function(a, b) return a:GetAttribute("PropId") < b:GetAttribute("PropId") end)
for _, lane in { { "Outer", 6 }, { "Inner", 4 }, { "West", 4 } } do
	for n = 0, lane[2] - 1 do
		local m = spare[id - 500] or spare[(id - 501) % 8 + 1]:Clone()
		local loop = ST.Loops[ lane[1] ]
		local s = 40 + n * loop.Length / lane[2]
		local home = ST.PoseAt(loop, s)
		m:SetAttribute("Loop", lane[1]) m:SetAttribute("PropId", id) m:SetAttribute("S0", s) m:SetAttribute("Home", home)
		m.Name = string.format("%s_Traffic%d", m:GetAttribute("Kind"), id - 500)
		m:PivotTo(home)
		m.Parent = folder
		id += 1
	end
end
-- self-check: nothing may start inside a wall, the forecourt, the driving lanes, a bay or another prop
local fresh = Instance.new("Folder")
for _, n in { "Config", "StreetWalls", "StreetConfig", "TargetPhysics", "StreetPhysics" } do J[n]:Clone().Parent = fresh end
local SC, SP, TP = require(fresh.StreetConfig), require(fresh.StreetPhysics), require(fresh.TargetPhysics)
local bad, boxes = {}, {}
for _, b in bays:GetChildren() do table.insert(boxes, { b.Name, b.CFrame * CFrame.new(0, 2, 0), Vector3.new(9, 4, 21), false, true }) end
for _, m in folder:GetChildren() do
	if m:GetAttribute("Loop") then continue end
	local kind = m:GetAttribute("Kind")
	table.insert(boxes, { m.Name, SP.CentreOf(kind, m:GetAttribute("Home")), SC.Get(kind).Size, SC.Get(kind).Class == "Vehicle" })
end
local function near(v, at) return math.abs(v - at) < 2 end
local DECKS = {}
for _, d in workspace.City.Levels:GetDescendants() do if d:IsA("BasePart") and CollectionService:HasTag(d, "DriveSurface") then table.insert(DECKS, d) end end
for i, a in boxes do
	local p = a[2].Position
	for _, w in SC.Walls do
		if TP.BoxesOverlap(a[2], a[3], CFrame.new(w[1]), w[2]) then table.insert(bad, a[1] .. " in wall " .. tostring(w[1])) end
	end
	for _, d in DECKS do
		if d:IsA("Part") and TP.BoxesOverlap(a[2] * CFrame.new(0, 0.3, 0), a[3], d.CFrame, d.Size) then table.insert(bad, a[1] .. " in a deck") end
	end
	for j = i + 1, #boxes do
		if TP.BoxesOverlap(a[2], a[3], boxes[j][2], boxes[j][3]) then table.insert(bad, a[1] .. " in " .. boxes[j][1]) end
	end
	if p.X > 610 and p.Z > 556 and p.Z < 684 then table.insert(bad, a[1] .. " on forecourt") end
	local blockX = (p.X > 266 and p.X < 516) or (p.X > -60 and p.X < 190)
	local block = blockX and ((p.Z > 404 and p.Z < 583) or (p.Z > 657 and p.Z < 836))
	local street = p.X > -136 and p.X < 600 and p.Z > 330 and p.Z < 910 and not block
	if street and not a[4] and not a[5] and not a[1]:find("Cone") then table.insert(bad, a[1] .. " in the road") end
	if a[4] and p.Y < 10 and not (block or p.X > 591 or p.X < -137 or near(p.X, 194.5) or near(p.X, -64.5) or near(p.X, -131.5) or p.Z < 339 or p.Z > 901 or near(p.X, 520.5) or near(p.X, 261.5) or near(p.Z, 587.5) or near(p.Z, 652.5)) then table.insert(bad, a[1] .. " in a lane") end
end
assert(#bad == 0, table.concat(bad, "\n"))
return #list .. " props placed, none overlapping, " .. #BAYS .. " bays"
