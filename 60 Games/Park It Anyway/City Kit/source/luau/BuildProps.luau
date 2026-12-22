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
	{ 335, 562, 90, 2, 18 }, { 289, 540, 0, 2, 18 }, { 335, 425, 90, 2, 18 },
	{ 336, 421, 90, 2, 36 }, { 381, 464, 0, 2, 36 }, { 340, 566, 90, 2, 36 },
	{ 323, 716, 0, 3, 18 }, { 436, 566, 90, 3, 21 }, { 467, 512, 0, 3, 21 }, { 450, 468, 90, 3, 21 },
}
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
	p:SetAttribute("BayId", i) p:SetAttribute("Tier", b[4])
	for k, side in { -1, 1 } do
		local kind = CARS[(i * 2 + k) % #CARS + 1]
		local spot = at * Vector3.new(0, 0, side * (11.5 + LONG[kind] / 2))
		table.insert(list, { kind, spot.X, spot.Z, b[3], floor })
		p:SetAttribute(if side < 0 then "FrontProp" else "BackProp", #list)
	end
	p.Parent = bays
end
-- light the curbs
add("Lamp", 90, { { 604, 352 }, { 604, 480 }, { 604, 545 }, { 604, 695 }, { 604, 765 }, { 604, 835 }, { 186.5, 380 }, { 186.5, 500 }, { 186.5, 720 } })
add("Lamp", 0, { { 300, 326.5 }, { 385, 326.5 }, { 592, 326.5 }, { 300, 913.5 }, { 385, 913.5 }, { 560, 913.5 } })
add("Lamp", 0, { { 512, 500, 180 }, { 512, 700, 180 }, { 450, 406.8 }, { 440, 580.5 }, { 452, 660 }, { 460, 833.3 } })
add("TrafficLight", 180, { { 604, 562 }, { 604, 678 }, { 270, 580.5 }, { 270, 660 } })
add("TrafficLight", 0, { { 513, 406.5, 90 }, { 513, 833.5, -90 } })
add("Tree", 0, { { 603.5, 512 }, { 603.5, 728 }, { 603.5, 800 }, { 255, 326.5 }, { 345, 326.5 }, { 255, 913.5 }, { 345, 913.5 }, { 186.5, 440 }, { 186.5, 555 }, { 186.5, 790 }, { 512, 470 }, { 512, 725 } })
add("Cherry", 0, { { 352, 690 }, { 352, 775 }, { 474, 692 }, { 474, 805 }, { 435, 818 }, { 474, 750 } })
-- a few more cars along the curbs
add("Van", 0, { { 595.5, 365 }, { 194.5, 535, 180 }, { 310, 905.5, -90 } })
add("Suv", 0, { { 595.5, 858 }, { 250, 334.5, 90 } })
add("Taxi", 0, { { 595.5, 505 }, { 194.5, 712, 180 } })
add("Hatch", 0, { { 595.5, 735 }, { 194.5, 390, 180 } })
add("Meter", 90, { { 602.6, 430 }, { 602.6, 790 }, { 513.6, 440 } })
-- shop fronts
add("Table", 0, { { 607, 500 }, { 500, 436 }, { 607, 724 }, { 508, 536, 0 } })
add("Stall", -90, { { 608, 418 }, { 608, 436 } })
add("Crate", 90, { { 607, 427 }, { 484, 500 } })
add("Trolley", 30, { { 607, 449 }, { 484, 556 } })
add("NewsBox", -90, { { 604, 715 }, { 512, 582, 90 }, { 186.5, 575, 90 } })
add("Bench", -90, { { 607, 748 }, { 186.5, 605, 90 }, { 511, 685 } })
add("Can", 0, { { 604, 757 }, { 470, 326.5 }, { 604, 425 } })
add("Mailbox", -90, { { 604, 822 }, { 186.5, 470, 90 } })
add("Hydrant", 0, { { 604, 492 }, { 365, 326.5 }, { 186.5, 660 }, { 512, 810 } })
add("ParkSign", 0, { { 280, 326.5 }, { 272, 500, 90 } })
add("Planter", 0, { { 520, 326.8 }, { 570, 326.8 }, { 336, 700, 90 }, { 336, 760, 90 } })
-- market square: stalls, things to plough through, open ring round the fountain
add("Stall", 0, { { 368, 676 }, { 410, 676 }, { 438, 676 }, { 345, 720, 90 }, { 345, 733, 90 } })
add("Stack", 0, { { 394, 676 }, { 450, 684, 70 }, { 345, 752, 90 }, { 484, 562, 0 } })
add("Crate", 0, { { 375, 682 }, { 417, 682 }, { 351, 726.5 } })
add("Table", 0, { { 366, 800 }, { 450, 808 } })
add("Bench", 0, { { 412, 826, 180 }, { 470, 722, -90 }, { 470, 774, -90 } })
add("Barrier", 90, { { 480, 738 }, { 480, 752 }, { 404, 526 }, { 270, 690 } })
add("Cone", 0, { { 474, 730 }, { 478, 762 }, { 540, 480 }, { 572, 480 }, { 305, 356 }, { 305, 378 } })
-- loose stuff up on the levels
add("Cone", 0, { { 352, 478, 0, 18 }, { 318, 500, 0, 36 }, { 318, 520, 0, 36 }, { 382, 498, 0, 36 }, { 382, 542, 0, 36 } })
add("Crate", 0, { { 312, 800, 0, 18 }, { 312, 806, 40, 18 }, { 398, 560, 0, 21 }, { 430, 484, 0, 21 } })
add("Stack", 90, { { 325, 822, 90, 18 }, { 396, 550, 90, 21 } })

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
-- traffic: four cars a lane, evenly spread
local lanes = J.StreetTraffic:Clone()
local ST = require(lanes)
for _, m in folder:GetChildren() do
	local loop = m:GetAttribute("Loop")
	if loop then
		local n = (m:GetAttribute("PropId") - 501) % 4
		local s = 40 + n * ST.Loops[loop].Length / 4
		local home = ST.PoseAt(ST.Loops[loop], s)
		m:SetAttribute("S0", s) m:SetAttribute("Home", home)
		m:PivotTo(home)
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
	local block = p.X > 266 and p.X < 516 and ((p.Z > 404 and p.Z < 583) or (p.Z > 657 and p.Z < 836))
	local street = p.X > 190 and p.X < 600 and p.Z > 330 and p.Z < 910 and not block
	if street and not a[4] and not a[5] and not a[1]:find("Cone") then table.insert(bad, a[1] .. " in the road") end
	if a[4] and p.Y < 10 and not (p.X > 591 or p.X < 199 or p.Z < 339 or p.Z > 901 or near(p.X, 520.5) or near(p.X, 261.5) or near(p.Z, 587.5) or near(p.Z, 652.5)) then table.insert(bad, a[1] .. " in a lane") end
end
assert(#bad == 0, table.concat(bad, "\n"))
return #list .. " props placed, none overlapping, " .. #BAYS .. " bays"
