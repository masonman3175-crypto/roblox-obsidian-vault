-- Studio build script (Edit mode, command bar or MCP). Rebuilds workspace.City, the train and the
-- street markings from ServerStorage.CityKitLite. Safe to run again: it replaces its own output.
-- Run BuildProps after it (parked cars, parking bays, street props).
-- Map: avenue A x 516-600, avenue B x 190-266, avenue C x -136 to -60, streets z 330-404 / 583-657 / 836-910.
-- +Z = south. Blocks between B and C: mall (drive-through) and park. West of C: boardwalk, then water.
-- Levels: car park roof x 276-390 z 412-575 (18), arcade roof x 390-476 z 459-575 (21, drive-through z 512-542
-- below it), market roof x 274-332 z 650-829 (18). Launch ramps are never on a street.
local SS = game.ServerStorage
local CollectionService = game:GetService("CollectionService")
local kit = SS.CityKitLite.City
local tower = workspace.ApexTower
local W, E, N, S = CFrame.Angles(0, -math.pi / 2, 0), CFrame.Angles(0, math.pi / 2, 0), CFrame.Angles(0, math.pi, 0), CFrame.identity
local WIDTH = { Brown = 28, RedBay = 30, Lime = 32, TealHouse = 28, Blush = 28, Ochre = 30, TenRed = 38, TenTan = 40, TenPlum = 36, CastCream = 60, CastSage = 56, Firehouse = 36, Theatre = 60, ShopCafe = 44, ShopRecords = 44, ShopMarket = 46, ShopWash = 40, ShopDonut = 40, PrewarTan = 66, PrewarRed = 60, ModernTeal = 52, ModernBlue = 48 }
local STOOP = { Brown = true, RedBay = true, Lime = true, TealHouse = true, Blush = true, Ochre = true }
local city = workspace:FindFirstChild("City")
if city then city:Destroy() end
city = Instance.new("Folder")
city.Name = "City"
local function group(name, mode)
	local m = Instance.new("Model")
	m.Name = name
	if mode then m.ModelStreamingMode = mode end
	m.Parent = city
	return m
end
local buildings, rail, sky, roads = group("Buildings"), group("Rail"), group("Skyline", Enum.ModelStreamingMode.Persistent), group("Streets", Enum.ModelStreamingMode.Persistent)
local levels = group("Levels", Enum.ModelStreamingMode.Persistent)
local colliders = group("Colliders", Enum.ModelStreamingMode.Persistent)
local big = Instance.new("Model")
big.Name, big.Parent = "Big", colliders
local walls = {}
local SLIDE = PhysicalProperties.new(1, 0.1, 0.1, 100, 1)
local function solid(parent, cf, size)
	local p = Instance.new("Part")
	p.Name, p.Size, p.CFrame = "Collider", size, cf
	p.Anchored, p.Transparency, p.CanTouch, p.CastShadow = true, 1, false, false
	p.CustomPhysicalProperties = SLIDE
	p.Parent = parent
	local s = cf:VectorToWorldSpace(size)
	if parent == big or size.Y > 2.5 then
		table.insert(walls, { cf.Position, Vector3.new(math.abs(s.X), size.Y, math.abs(s.Z)) })
	end
	return p
end
local function put(kind, cf, parent)
	local m = kit[kind]:Clone()
	m.WorldPivot = CFrame.identity
	m:PivotTo(cf)
	m.ModelStreamingMode = if parent == sky then Enum.ModelStreamingMode.Default else Enum.ModelStreamingMode.Atomic
	m.Parent = parent
	return m
end
-- front plane runs along the street, 25 in front of the middle
local function house(kind, x, z, face)
	local cf = CFrame.new(x, 0.1, z) * face
	put(kind, cf, buildings)
	local w = WIDTH[kind]
	-- display windows stand 2.4 out from the wall
	local out = if STOOP[kind] or kind == "Firehouse" then 0 else 2.4
	solid(big, cf * CFrame.new(0, 40, out / 2), Vector3.new(w, 80, 50 + out))
	if STOOP[kind] then
		solid(colliders, cf * CFrame.new(-w * 0.27, 2.6, 28.6), Vector3.new(8.4, 5.2, 7.4))
	end
end
-- row(axis, from, direction, front line, facing, kinds)
local function row(axis, at, dir, line, face, kinds)
	for _, kind in kinds do
		local w = WIDTH[kind] + 0.4
		local mid = at + dir * w / 2
		if axis == "x" then house(kind, mid, line, face) else house(kind, line, mid, face) end
		at += dir * w
	end
end
-- outer ring: one unbroken front, right up to the garage on both sides
row("z", 556, -1, 641, W, { "Ochre", "ShopCafe", "Brown", "ShopMarket", "TenRed", "TealHouse", "RedBay" })
row("z", 684, 1, 641, W, { "RedBay", "ShopRecords", "TenTan", "Brown", "ShopDonut", "TealHouse", "Lime" })
row("x", 515, 1, 291, S, { "Theatre", "Blush", "CastSage", "Lime" })
row("x", 469, -1, 291, S, { "PrewarRed", "TenRed", "Firehouse", "RedBay", "ModernTeal", "ShopDonut", "Ochre", "PrewarTan", "CastSage", "ShopCafe", "Brown", "TenTan", "ModernBlue", "Blush", "ShopRecords", "Lime" })
row("x", 515, 1, 949, N, { "CastCream", "Blush", "ModernBlue", "TenPlum" })
row("x", 469, -1, 949, N, { "PrewarTan", "ShopMarket", "TealHouse", "TenTan", "CastSage", "Blush", "ModernTeal", "Lime", "TenRed", "ShopWash", "CastCream", "Ochre", "ShopDonut", "TenPlum", "RedBay", "TealHouse", "Brown" })
house("ShopCafe", 450, 434, N)
-- backstop: nothing gets past this even over the roofs
for _, b in { { -203, 620, 2, 760 }, { 800, 620, 2, 760 }, { 298, 262, 1010, 2 }, { 298, 978, 1010, 2 } } do
	local p = solid(colliders, CFrame.new(b[1], 70, b[2]), Vector3.new(b[3], 140, b[4]))
	p.Name, p.CanQuery = "Edge", false
end

-- drivable levels ---------------------------------------------------------------------------------
local DECK, EDGE, RAMP, WOOD = "8D929B", "CFC9BC", "A3A8B0", "D9A057"
local function drive(class, cf, size, hex)
	local p = Instance.new(class)
	p.Name, p.Size, p.CFrame, p.Anchored, p.CanTouch = "Deck", size, cf, true, false
	p.Material, p.Color = Enum.Material.SmoothPlastic, Color3.fromHex(hex)
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.CustomPhysicalProperties = SLIDE
	CollectionService:AddTag(p, "DriveSurface")
	p.Parent = levels
	return p
end
local function deck(x0, z0, x1, z1, top, hex)
	return drive("Part", CFrame.new((x0 + x1) / 2, top - 0.75, (z0 + z1) / 2), Vector3.new(x1 - x0, 1.5, z1 - z0), hex or DECK)
end
-- solid ramp: foot = middle of the low edge, up = direction it climbs
local function wedge(foot, up, run, rise, width, hex)
	return drive("WedgePart", CFrame.lookAlong(foot + up * (run / 2) + Vector3.new(0, rise / 2, 0), -up), Vector3.new(width, rise, run), hex or RAMP)
end
-- launch ramp: pulls the truck up to `top` studs/s and throws it `kick` studs/s upward off the lip (DrivingController)
local function launch(foot, up, run, rise, width, top, kick)
	local p = wedge(foot, up, run, rise, width, "FFC24A")
	p.Name = "Launch"
	p:SetAttribute("BoostTop", top) p:SetAttribute("BoostKick", kick)
	local slope = (up * run + Vector3.new(0, rise, 0)).Unit
	for i = 1, 3 do
		local at = CFrame.lookAlong(foot + (up * run + Vector3.new(0, rise, 0)) * (i / 3 - 0.14) + Vector3.new(0, 0.12, 0), slope)
		for _, s in { 1, -1 } do
			local c = Instance.new("Part")
			c.Name, c.Size, c.CFrame = "Chevron", Vector3.new(width * 0.42, 0.12, 2), at * CFrame.new(s * width * 0.17, 0, 0) * CFrame.Angles(0, -s * math.rad(35), 0)
			c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch, c.CastShadow = true, false, false, false, false
			c.Material, c.Color = Enum.Material.Neon, Color3.fromHex("FF4F93")
			c:SetAttribute("Step", i)
			CollectionService:AddTag(c, "BoostChevron") -- AmbienceController runs a light up them
			c.Parent = levels
		end
	end
end
-- low wall or column that blocks the truck. Shown as a plain block only while the kit has no dressing for it
local dressed = kit:FindFirstChild("CarPark") ~= nil
local function block(x0, z0, x1, z1, y0, y1, hex)
	local p = solid(colliders, CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), Vector3.new(x1 - x0, y1 - y0, z1 - z0))
	p.Name, p.Transparency, p.CastShadow = "Block", if dressed then 1 else 0, not dressed
	p.Material, p.Color = Enum.Material.SmoothPlastic, Color3.fromHex(hex or EDGE)
	return p
end
-- wall beside a ramp: 3 high at the foot, then follows the slope so nothing can perch on it
local function cheek(x0, x1, foot, top, rise)
	block(x0, math.min(foot, top), x1, math.max(foot, top), 0, 3)
	local run = math.abs(top - foot)
	local p = Instance.new("WedgePart")
	p.Name, p.Size = "Block", Vector3.new(x1 - x0, rise, run)
	p.CFrame = CFrame.new((x0 + x1) / 2, 3 + rise / 2, (foot + top) / 2) * (if top > foot then S else N)
	p.Anchored, p.CanTouch, p.CastShadow, p.Transparency, p.CustomPhysicalProperties = true, false, false, 1, SLIDE
	p.Parent = colliders
	table.insert(walls, { Vector3.new((x0 + x1) / 2, rise * 0.4, top - math.sign(top - foot) * run / 3), Vector3.new(x1 - x0, rise * 0.8, run * 0.66) })
end
-- car park: long ramp up from the north street, one open roof, off the south edge or across to the arcade
deck(276, 412, 354, 502, 18) deck(276, 502, 390, 575, 18)
wedge(Vector3.new(372, 0, 412), Vector3.zAxis, 90, 18, 36)
wedge(Vector3.new(366, 18, 525), Vector3.xAxis, 24, 3, 36)
launch(Vector3.new(303, 18, 535), Vector3.zAxis, 40, 9, 40, 105, 30)
block(276, 412, 354, 413.5, 18, 22) block(276, 413.5, 277.5, 575, 18, 22) block(352.5, 413.5, 354, 502, 18, 22)
block(277.5, 573.5, 282, 575, 18, 22) block(324, 573.5, 390, 575, 18, 22) block(388.5, 502, 390, 507, 18, 22) block(388.5, 543, 390, 573.5, 18, 22)
cheek(352.5, 354, 412, 502, 18) cheek(390, 391, 412, 480, 14)
for _, c in { { 277.5, 413.5 }, { 315, 413.5 }, { 352.5, 413.5 }, { 277.5, 573.5 }, { 315, 573.5 }, { 352.5, 573.5 }, { 388.5, 573.5 } } do
	block(c[1] - 1.5, c[2] - 1.5, c[1] + 1.5, c[2] + 1.5, 0, 16.5, "B9B4A8")
end
-- market hall: land on the roof, roll down to the south street or drop into the plaza
deck(274, 650, 332, 762, 18) deck(306, 762, 332, 829, 18)
wedge(Vector3.new(291, 0, 829), -Vector3.zAxis, 67, 18, 30)
solid(big, CFrame.new(303, 8.2, 713.8), Vector3.new(62.8, 16.4, 96.4))
solid(big, CFrame.new(320.2, 8.2, 796.7), Vector3.new(28.4, 16.4, 69.4))
block(274, 650, 275.5, 696, 18, 22) block(274, 744, 275.5, 762, 18, 22) block(330.5, 650, 332, 690, 18, 22) block(330.5, 756, 332, 829, 18, 22)
block(306, 827.5, 330.5, 829, 18, 22) block(306, 763, 307.5, 827.5, 18, 20.6)
cheek(274, 276, 829, 762, 18)
-- arcade: drive through underneath, roof joined to the car park, ramp to the north street, jump into the plaza
deck(390, 480, 476, 575, 21) deck(424, 459, 476, 480, 21)
wedge(Vector3.new(410, 0, 410), Vector3.zAxis, 70, 21, 28)
launch(Vector3.new(410, 21, 545), Vector3.zAxis, 30, 6, 28, 80, 22)
solid(colliders, CFrame.new(434.2, 9.7, 496), Vector3.new(88.4, 19.4, 32))
solid(colliders, CFrame.new(434.2, 9.7, 559.7), Vector3.new(88.4, 19.4, 35.4))
solid(colliders, CFrame.new(451.2, 9.7, 469.5), Vector3.new(54.4, 19.4, 21))
block(390, 573.5, 396, 575, 21, 25) block(424, 573.5, 476, 575, 21, 25) block(474.5, 459, 476, 573.5, 21, 25) block(390, 480, 391.5, 497, 21, 25) block(390, 543, 391.5, 573.5, 21, 25)
block(390, 480, 396, 481.5, 21, 25) block(424, 459, 425.5, 481.5, 21, 25) block(425.5, 459, 474.5, 460.5, 21, 25)
cheek(391, 396, 410, 480, 21) cheek(424, 428, 410, 459, 14.7)
-- mall: four shop blocks round two 60 wide halls. The ramp in the south hall flies out over the street into the park
for _, b in { { -40, 420, 35, 466 }, { 95, 420, 170, 466 }, { -40, 526, 35, 567 }, { 95, 526, 170, 567 } } do
	solid(big, CFrame.new((b[1] + b[3]) / 2, 17, (b[2] + b[4]) / 2), Vector3.new(b[3] - b[1] + 4.8, 34, b[4] - b[2] + 4.8))
end
launch(Vector3.new(65, 0, 522), Vector3.zAxis, 44, 14, 24, 100, 26)
-- park: over avenue B onto the market roof
launch(Vector3.new(146, 0, 720), Vector3.xAxis, 42, 12, 40, 110, 32)
-- boardwalk: along the pier, past the big wheel
launch(Vector3.new(-149, 0, 420), Vector3.zAxis, 36, 10, 22, 95, 26)
if dressed then
	local wheel = put("Wheel", CFrame.new(-172, 47.6, 620) * E, levels)
	wheel.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	CollectionService:AddTag(wheel, "SpinWheel")
	put("WheelStand", CFrame.new(-172, 0.1, 620) * E, levels)
	put("Bandstand", CFrame.new(-10, 0.1, 752), buildings)
	for i, b in { { -262, 505, 30 }, { -330, 690, 110 }, { -246, 800, -40 } } do
		CollectionService:AddTag(put("Boat", CFrame.new(b[1], 0, b[2]) * CFrame.Angles(0, math.rad(b[3]), 0), levels), "BobBoat")
	end
end
solid(colliders, CFrame.new(-172, 8, 620), Vector3.new(24, 16, 42))
solid(colliders, CFrame.new(-10, 10, 752), Vector3.new(25, 20, 11)) solid(colliders, CFrame.new(-10, 10, 752), Vector3.new(11, 20, 25)) solid(colliders, CFrame.new(-10, 10, 752), Vector3.new(19, 20, 19))

-- elevated line down the west side of the avenue -------------------------------------------------
local LX, ALONG = 492, CFrame.Angles(0, -math.pi / 2, 0)
for i = 0, 12 do put("RailSpan", CFrame.new(LX, 36.6, 320 + i * 50) * ALONG, rail) end
for _, z in { 424, 478, 550, 576, 664, 712, 762, 812 } do
	put("RailPier", CFrame.new(LX, 0.1, z) * ALONG, rail)
	solid(big, CFrame.new(LX, 15, z), Vector3.new(6.4, 30, 6))
end
solid(big, CFrame.new(LX, 33, 620), Vector3.new(16, 6, 640)) -- the line itself, so neither truck nor camera goes through it
put("RailPortal", CFrame.new(LX, 0.1, 316) * S, rail)
put("RailPortal", CFrame.new(LX, 0.1, 924) * N, rail)
solid(big, CFrame.new(LX, 17, 299), Vector3.new(44, 34, 34))
solid(big, CFrame.new(LX, 17, 941), Vector3.new(44, 34, 34))
local SQ = workspace.StationQuarter
for i, t in SQ.Railway:GetChildren() do
	t.Size, t.CFrame, t.Color = Vector3.new(40, 78, 296), CFrame.new(LX, 39, if i == 1 then 1106 else 134), Color3.fromHex("D8C6A4")
end
local train = SQ.Local
train:ClearAllChildren()
train.WorldPivot = CFrame.new(LX, 43, 620)
for _, t in { { "TrainCar", 0, false }, { "TrainCar", 53.6, false }, { "TrainCar", -53.6, false }, { "TrainCab", 107.6, false }, { "TrainCab", -107.6, true } } do
	local m = kit[t[1]]:Clone()
	m:PivotTo(CFrame.new(LX, 36.8, 620 + t[2]) * ALONG * CFrame.Angles(0, if t[3] then math.pi else 0, 0))
	for _, p in m:GetChildren() do p.Parent = train end
	m:Destroy()
end
train.WorldPivot = CFrame.new(LX, 43, 620)

-- ground ------------------------------------------------------------------------------------------
local function slab(name, x0, z0, x1, z1, top, thick, hex)
	local p = Instance.new("Part")
	p.Name, p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = name, true, false, false, false, false
	p.Material, p.Color = Enum.Material.SmoothPlastic, Color3.fromHex(hex)
	p.TopSurface = Enum.SurfaceType.Smooth
	p.Size, p.CFrame = Vector3.new(x1 - x0, thick, z1 - z0), CFrame.new((x0 + x1) / 2, top - thick / 2, (z0 + z1) / 2)
	p.Parent = roads
	return p
end
local ROAD, WALK, CURB, WHITE, YELLOW, PAVE = "3F4454", "B4B2AE", "DDD8CE", "EEF1F5", "FFC24A", "D9C6A5"
slab("Road", -136, 330, 672, 910, 0.05, 0.05, ROAD)
local function walk(x0, z0, x1, z1, hex) slab("Sidewalk", x0, z0, x1, z1, 0.14, 0.14, hex or WALK) end
local function curb(x0, z0, x1, z1) slab("Curb", x0, z0, x1, z1, 0.2, 0.2, CURB) end
walk(-201, 240, 740, 329) walk(-201, 911, 740, 1000)
walk(601, 329, 700, 556) walk(601, 684, 700, 911)
walk(267, 405, 515, 582) walk(267, 658, 332, 835) walk(332, 658, 515, 835, PAVE)
walk(-59, 405, 189, 582) walk(-59, 658, 189, 835)
curb(-136, 329, 601, 330.2) curb(-136, 909.8, 601, 911) curb(-137.2, 329, -136, 911)
curb(600, 329, 601.2, 556) curb(600, 684, 601.2, 911)
for _, x in { { 266, 516 }, { -60, 190 } } do
	for _, b in { { 404, 583 }, { 657, 836 } } do
		curb(x[1], b[1], x[2], b[1] + 1.2) curb(x[1], b[2] - 1.2, x[2], b[2]) curb(x[1], b[1] + 1.2, x[1] + 1.2, b[2] - 1.2) curb(x[2] - 1.2, b[1] + 1.2, x[2], b[2] - 1.2)
	end
end
-- mall floor: cream halls with a coral line down each and a star in the middle
slab("Floor", -40, 466, 170, 526, 0.17, 0.05, "F1E4CB") slab("Floor", 35, 420, 95, 466, 0.17, 0.05, "F1E4CB") slab("Floor", 35, 526, 95, 567, 0.17, 0.05, "F1E4CB")
for _, z in { 478, 514 } do slab("Floor", -40, z - 0.8, 170, z + 0.8, 0.19, 0.05, "F0897A") end
for _, x in { 47, 83 } do slab("Floor", x - 0.8, 420, x + 0.8, 466, 0.19, 0.05, "3FA7A0") slab("Floor", x - 0.8, 526, x + 0.8, 567, 0.19, 0.05, "3FA7A0") end
for i = 0, 2 do
	local p = slab("Floor", 0, 0, 22, 22, 0.21 + i * 0.01, 0.05, if i == 2 then "FFF6E6" else "F0B23C")
	p.CFrame = CFrame.new(65, 0.19 + i * 0.01, 496) * CFrame.Angles(0, i * math.pi / 4, 0)
	if i == 2 then p.Size = Vector3.new(12, 0.05, 12) end
end
-- park: lawn, a ring road round the bandstand, a pond, the run-up to the jump
local LAWN, PATH = "86BE5E", "E3CFA2"
slab("Lawn", -52, 665, 182, 828, 0.18, 0.06, LAWN)
slab("Path", 40, 703, 146, 737, 0.2, 0.05, PATH) slab("Path", 57, 665, 73, 828, 0.2, 0.05, PATH) slab("Path", -52, 744, 40, 760, 0.2, 0.05, PATH)
local function round(x, z, radius, top, hex)
	local p = slab("Ring", 0, 0, 1, 1, 0, 1, hex)
	p.Shape, p.Size = Enum.PartType.Cylinder, Vector3.new(0.1, radius * 2, radius * 2)
	p.CFrame = CFrame.new(x, top - 0.05, z) * CFrame.Angles(0, 0, math.pi / 2)
end
round(-10, 752, 44, 0.21, PATH) round(-10, 752, 26, 0.22, LAWN) round(-10, 752, 16, 0.23, PATH)
round(130, 790, 27, 0.21, PATH) round(130, 790, 23, 0.22, "58B8D6") round(124, 785, 10, 0.23, "7ACBE4")
-- boardwalk, railing and the sea
slab("Boards", -201, 329, -137.2, 911, 0.14, 0.14, "C99A66")
for z = 341, 905, 14 do slab("Boards", -199, z - 0.2, -137.6, z + 0.2, 0.16, 0.03, "9C7146") end
block(-201.5, 329, -200, 911, 0, 4, "F6EBD6").Transparency = 0
for z = 332, 908, 36 do block(-202, z - 1, -199.5, z + 1, 0, 5.5, "3FA7A0").Transparency = 0 end
for _, z in { { -1024, 620 }, { 620, 2264 } } do
	local p = slab("Water", -2048, z[1], -202, z[2], 0.08, 0.06, "3E9FC4")
	p.Reflectance = 0.12
end
-- far shore under the towers across the bay
slab("Shore", -1200, 60, -610, 1180, 0.6, 0.6, "8FBF7A")
-- paint: one solid centre line and one row of long dashes a side, nothing else
local function line(x0, z0, x1, z1, hex, y) slab("Paint", x0, z0, x1, z1, (y or 0) + 0.09, 0.03, hex) end
local function dashesZ(x, z0, z1) for z = z0, z1 - 10, 26 do line(x - 0.35, z, x + 0.35, z + 11, WHITE) end end
for _, z in { { 415, 572 }, { 668, 825 } } do
	for _, x in { 556, 228, -98 } do line(x - 0.9, z[1], x - 0.4, z[2], YELLOW) line(x + 0.4, z[1], x + 0.9, z[2], YELLOW) end
	dashesZ(537, z[1], z[2]) dashesZ(575, z[1], z[2])
end
for _, z in { 367, 620, 873 } do for _, x in { 277, -49 } do line(x, z - 0.9, x + 228, z - 0.4, YELLOW) line(x, z + 0.4, x + 228, z + 0.9, YELLOW) end end
local function zebraX(z, x0, x1) for x = x0, x1, 7.4 do line(x, z - 4, x + 3.7, z + 4, WHITE) end end
local function zebraZ(x, z0, z1) for z = z0, z1, 7.4 do line(x - 4, z, x + 4, z + 3.7, WHITE) end end
zebraX(576, 522, 592) zebraX(664, 522, 592) zebraZ(509, 589, 648) zebraZ(273, 589, 648) zebraZ(183, 589, 648) zebraZ(-53, 589, 648) zebraX(576, -130, -66) zebraX(664, -130, -66)
-- car park floor: dark ground, stall lines, big arrows up the ramps
slab("Lot", 276, 412, 390, 575, 0.17, 0.05, "596070")
slab("Lot", 390, 512, 515, 542, 0.17, 0.05, "596070")
-- plaza paving: rings round the fountain
for _, r in { { 46, "C9AE86" }, { 43, "E8D9BC" }, { 30, "C9AE86" }, { 28, PAVE } } do
	local p = slab("Ring", 0, 0, 1, 1, 0, 1, r[2])
	p.Shape, p.Size = Enum.PartType.Cylinder, Vector3.new(0.1, r[1] * 2, r[1] * 2)
	p.CFrame = CFrame.new(412, 0.14 + (50 - r[1]) * 0.002, 748) * CFrame.Angles(0, 0, math.pi / 2)
end
put("Fountain", CFrame.new(412, 0.1, 748), buildings)
solid(colliders, CFrame.new(412, 4, 748), Vector3.new(24, 8, 33)) solid(colliders, CFrame.new(412, 4, 748), Vector3.new(33, 8, 24))
put("Kiosk", CFrame.new(354, 0.1, 816) * CFrame.Angles(0, math.rad(135), 0), buildings)
solid(colliders, CFrame.new(354, 6, 816) * CFrame.Angles(0, math.rad(135), 0), Vector3.new(12, 12, 8))
table.remove(walls) table.insert(walls, { Vector3.new(354, 6, 816), Vector3.new(13, 12, 13) })
-- dressing for the levels, see build/levels.py
if dressed then put("CarPark", CFrame.new(333, 0, 493), levels) put("Arcade", CFrame.new(433, 0, 517), levels) put("Market", CFrame.new(303, 0, 748), levels) put("Mall", CFrame.new(65, 0, 493.5), levels) end

-- skyline: calm blocks behind the front rows, towers further out ---------------------------------
local rng = Random.new(12)
local MID, TALL = { "MidTan", "MidRed", "MidGlass", "MidCream" }, { "SkyDeco", "SkyBlue", "SkyBrick", "SkyTeal", "SkyRose", "SkyViolet" }
local lastKind
local function pick(list)
	local k
	repeat k = list[rng:NextInteger(1, #list)] until k ~= lastKind
	lastKind = k
	return k
end
local TURN = { S, W, N, E }
local function mid(x, z) put(pick(MID), CFrame.new(x + rng:NextNumber(-4, 4), -rng:NextInteger(0, 3) * 9, z + rng:NextNumber(-4, 4)) * TURN[rng:NextInteger(1, 4)], sky) end
for x = -168, 820, 76 do
	for _, z in { 215, 135, 1026, 1106 } do if math.abs(x - LX) > 58 then mid(x, z) end end
end
for z = 330, 910, 76 do if math.abs(z - 620) > 118 then mid(742, z) end mid(842, z) end
local placed = {}
for i = 1, 44 do
	for _ = 1, 30 do
		local a, r = (i + rng:NextNumber(0, 0.7)) / 44 * math.pi * 2, rng:NextNumber(560, 980)
		local p = Vector3.new(280 + math.cos(a) * r, 0, 620 + math.sin(a) * r)
		local free = p.X > 920 or (p.X > -210 and (p.Z < 60 or p.Z > 1180)) or p.X < -640 -- the bay stays open, with a far shore
		for _, q in placed do free = free and (q - p).Magnitude > 86 end
		if free then
			table.insert(placed, p)
			put(pick(TALL), CFrame.new(p) * CFrame.new(0, -rng:NextInteger(0, 4) * 14, 0) * TURN[rng:NextInteger(1, 4)], sky)
			break
		end
	end
end
-- ground out to the horizon
for _, x in { -2048, 0, 2048 } do for _, z in { -2048, 0, 2048 } do
	if x ~= 0 or z ~= 0 then
		local p = Instance.new("Part")
		p.Name, p.Anchored, p.Size, p.Position = "FarGround", true, Vector3.new(2048, 2, 2048), Vector3.new(x, -1.02, z)
		p.Material, p.Color, p.CastShadow = Enum.Material.SmoothPlastic, workspace.Baseplate.Color, false
		p.Parent = sky
	end
end end
city.Parent = workspace
-- solid boxes for flying props: same list on server and clients
local out = { "--!strict", "-- Generated by City Kit/source/luau/BuildCity.luau. { centre, size } of every solid block props bounce off.", "return {" }
table.insert(walls, 1, { Vector3.new(718, 20, 620), Vector3.new(122, 60, 128) })
table.insert(walls, { Vector3.new(635, 1, 671), Vector3.new(29, 2, 12) }) table.insert(walls, { Vector3.new(635, 1, 569), Vector3.new(29, 2, 12) })
for _, w in walls do table.insert(out, string.format("\t{ Vector3.new(%.1f, %.1f, %.1f), Vector3.new(%.1f, %.1f, %.1f) },", w[1].X, w[1].Y, w[1].Z, w[2].X, w[2].Y, w[2].Z)) end
table.insert(out, "}")
local J = game.ReplicatedStorage.Joyride
local mod = J:FindFirstChild("StreetWalls") or Instance.new("ModuleScript")
mod.Name, mod.Source, mod.Parent = "StreetWalls", table.concat(out, "\n") .. "\n", J
local parts = 0
for _, d in city:GetDescendants() do if d:IsA("BasePart") then parts += 1 end end
return string.format("parts %d walls %d sky %d", parts, #walls, #sky:GetChildren())
