-- Studio build script (Edit mode, command bar or MCP). Rebuilds workspace.City, the train and the
-- street markings from ServerStorage.CityKitLite. Safe to run again: it replaces its own output.
-- Run BuildProps after it (parked cars, parking bays, street props).
-- Map: avenue A x 516-600, avenue B x 190-266, streets z 330-404 / 583-657 / 836-910. +Z = south.
-- Levels: car park x 276-390 z 412-575 (0 / 18 / 36), market roof x 274-332 z 668-829 (18),
-- arcade roof x 390-476 z 459-575 (21, drive-through z 512-542 below it).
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
	solid(big, cf * CFrame.new(0, 40, 0), Vector3.new(w, 80, 50))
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
row("x", 469, -1, 291, S, { "PrewarRed", "TenRed", "Firehouse", "RedBay", "ModernTeal", "ShopDonut", "Ochre", "PrewarTan" })
row("x", 515, 1, 949, N, { "CastCream", "Blush", "ModernBlue", "TenPlum" })
row("x", 469, -1, 949, N, { "PrewarTan", "ShopMarket", "TealHouse", "TenTan", "CastSage", "Blush", "ModernTeal", "Lime" })
row("z", 593, -1, 151, E, { "Ochre", "ModernTeal", "Firehouse", "Brown", "PrewarRed", "TealHouse", "TenTan" })
row("z", 647, 1, 151, E, { "RedBay", "CastCream", "Blush", "CastSage", "TenPlum", "Lime", "Ochre" })
house("ShopCafe", 450, 434, N)
put("Flatiron", CFrame.new(146, 0.1, 620) * E, buildings)
for i = 0, 5 do solid(big, CFrame.new(121 + i * 9.6, 40, 620), Vector3.new(9.7, 80, 52 - i * 8.4)) end
solid(big, CFrame.new(100, 40, 620), Vector3.new(34, 80, 54))
-- backstop: nothing gets past this even over the roofs
for _, b in { { 128, 620, 2, 760 }, { 800, 620, 2, 760 }, { 464, 262, 680, 2 }, { 464, 978, 680, 2 } } do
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
-- open ramp: a plank whose top runs from a to b
local function plank(a, b, width, hex)
	local mid = CFrame.lookAt((a + b) / 2, b)
	return drive("Part", mid * CFrame.new(0, -0.5, 0), Vector3.new(width, 1, (b - a).Magnitude), hex or RAMP)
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
-- car park. The ground lane z 512-542 runs straight through to the arcade tunnel. East lane climbs north, west lane climbs south, then the launch ramp over the street
deck(276, 412, 362, 575, 18) deck(362, 412, 390, 448, 18) deck(362, 502, 390, 575, 18)
deck(304, 412, 390, 575, 36) deck(276, 412, 304, 450, 36) deck(276, 504, 304, 575, 36)
wedge(Vector3.new(375, 0, 512), -Vector3.zAxis, 64, 18, 26)
wedge(Vector3.new(291, 18, 440), Vector3.zAxis, 64, 18, 26)
-- Main jump: lip z 603 y 46, market roof starts z 650 y 18, so 47 across and 28 down. Gravity in the air is 95.
-- Measured in Play, coasting: entry 65 and 78 both land on the roof, 45 drops upright into the street.
plank(Vector3.new(291, 36, 565), Vector3.new(291, 37.1, 573), 26, "FFC24A")
plank(Vector3.new(291, 37.1, 573), Vector3.new(291, 46.3, 603), 26, "FFC24A")
for _, y in { 18, 36 } do
	block(276, 412, 390, 413.5, y, y + 4)
	block(276, 413.5, 277.5, 575, y, y + 4)
	block(if y == 36 then 304.5 else 277.5, 573.5, 390, 575, y, y + 4)
end
block(388.5, 413.5, 390, 573.5, 18, 22)
block(388.5, 413.5, 390, 498, 36, 40) block(388.5, 542, 390, 573.5, 36, 40)
block(360.5, 448, 362, 503.5, 18, 21.5) block(362, 502, 388.5, 503.5, 18, 21.5)
block(304, 449, 305.5, 504, 36, 39.5) block(277.5, 448.5, 305.5, 450, 36, 39.5)
for _, y in { 0, 18 } do
	for _, c in { { 277.5, 413.5 }, { 305, 413.5 }, { 333, 413.5 }, { 361, 413.5 }, { 388.5, 413.5 }, { 277.5, 573.5 }, { 305, 573.5 }, { 333, 573.5 }, { 361, 573.5 }, { 388.5, 573.5 }, { 277.5, 454 }, { 277.5, 494 }, { 277.5, 547 }, { 388.5, 454 }, { 388.5, 494 }, { 388.5, 547 } } do
		block(c[1] - 1.5, c[2] - 1.5, c[1] + 1.5, c[2] + 1.5, y, y + 16.5, "B9B4A8")
	end
end
-- market hall: land on the roof, roll down to the south street
deck(274, 650, 332, 762, 18) deck(306, 762, 332, 829, 18)
wedge(Vector3.new(291, 0, 829), -Vector3.zAxis, 67, 18, 30)
solid(big, CFrame.new(303, 8.2, 715), Vector3.new(58, 16.4, 94))
solid(big, CFrame.new(319, 8.2, 795.5), Vector3.new(26, 16.4, 67))
block(274, 650, 275.5, 762, 18, 22) block(330.5, 650, 332, 829, 18, 22) block(306, 827.5, 330.5, 829, 18, 22) block(306, 763, 307.5, 827.5, 18, 20.6)
block(312, 650, 330.5, 651.5, 18, 22)
cheek(274, 276, 829, 762, 18)
-- arcade: jump in from the car park roof, drive through underneath, ramp down to the north street
deck(390, 480, 476, 575, 21) deck(424, 459, 476, 480, 21)
wedge(Vector3.new(410, 0, 410), Vector3.zAxis, 70, 21, 28)
solid(colliders, CFrame.new(433, 9.7, 496), Vector3.new(86, 19.4, 32))
solid(colliders, CFrame.new(433, 9.7, 558.5), Vector3.new(86, 19.4, 33))
solid(colliders, CFrame.new(450, 9.7, 469.5), Vector3.new(52, 19.4, 21))
block(390, 573.5, 476, 575, 21, 25) block(474.5, 459, 476, 573.5, 21, 25) block(390, 480, 391.5, 497, 21, 25) block(390, 543, 391.5, 573.5, 21, 25)
block(390, 480, 396, 481.5, 21, 25) block(424, 459, 425.5, 481.5, 21, 25) block(425.5, 459, 474.5, 460.5, 21, 25)
cheek(391, 396, 410, 480, 21) cheek(424, 428, 410, 459, 14.7)
-- green gates across the two notches beside the Flatiron
for _, z in { { 593, 612 }, { 628, 647 } } do
	block(158, z[1], 160, z[2], 0, 9, "1F6A50").Transparency = 0
	block(157.6, z[1], 160.4, z[2], 9, 10, "F6EBD6").Transparency = 0
	solid(big, CFrame.new(159, 45, (z[1] + z[2]) / 2), Vector3.new(2, 70, 19))
end
-- street kickers: up one side, off the top, down the other
for _, k in { { 556, 505, Vector3.zAxis }, { 556, 735, Vector3.zAxis }, { 228, 745, Vector3.zAxis }, { 330, 367, Vector3.xAxis } } do
	for _, s in { 1, -1 } do wedge(Vector3.new(k[1], 0, k[2]) - k[3] * (26 * s), k[3] * s, 26, 7, 14, WOOD) end
	if dressed then put("Kicker", CFrame.new(k[1], 0, k[2]) * CFrame.Angles(0, if k[3].X > 0 then math.pi / 2 else 0, 0), levels) end
end

-- elevated line down the west side of the avenue -------------------------------------------------
local LX, ALONG = 492, CFrame.Angles(0, -math.pi / 2, 0)
for i = 0, 12 do put("RailSpan", CFrame.new(LX, 36.6, 320 + i * 50) * ALONG, rail) end
for _, z in { 424, 478, 550, 576, 664, 712, 762, 812 } do
	put("RailPier", CFrame.new(LX, 0.1, z) * ALONG, rail)
	solid(big, CFrame.new(LX, 15, z), Vector3.new(6.4, 30, 6))
end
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
slab("Road", 190, 330, 672, 910, 0.05, 0.05, ROAD)
local function walk(x0, z0, x1, z1, hex) slab("Sidewalk", x0, z0, x1, z1, 0.14, 0.14, hex or WALK) end
local function curb(x0, z0, x1, z1) slab("Curb", x0, z0, x1, z1, 0.2, 0.2, CURB) end
walk(60, 240, 740, 329) walk(60, 911, 740, 1000) walk(60, 329, 189, 911)
walk(601, 329, 700, 556) walk(601, 684, 700, 911)
walk(267, 405, 515, 582) walk(267, 658, 332, 835) walk(332, 658, 515, 835, PAVE)
curb(190, 329, 601, 330.2) curb(190, 909.8, 601, 911) curb(188.8, 329, 190, 911)
curb(600, 329, 601.2, 556) curb(600, 684, 601.2, 911)
for _, b in { { 404, 583 }, { 657, 836 } } do
	curb(266, b[1], 516, b[1] + 1.2) curb(266, b[2] - 1.2, 516, b[2]) curb(266, b[1] + 1.2, 267.2, b[2] - 1.2) curb(514.8, b[1] + 1.2, 516, b[2] - 1.2)
end
-- paint: one solid centre line and one row of long dashes a side, nothing else
local function line(x0, z0, x1, z1, hex, y) slab("Paint", x0, z0, x1, z1, (y or 0) + 0.09, 0.03, hex) end
local function dashesZ(x, z0, z1) for z = z0, z1 - 10, 26 do line(x - 0.35, z, x + 0.35, z + 11, WHITE) end end
for _, z in { { 415, 572 }, { 668, 825 } } do
	for _, x in { 556, 228 } do line(x - 0.9, z[1], x - 0.4, z[2], YELLOW) line(x + 0.4, z[1], x + 0.9, z[2], YELLOW) end
	dashesZ(537, z[1], z[2]) dashesZ(575, z[1], z[2])
end
for _, z in { 367, 620, 873 } do line(277, z - 0.9, 505, z - 0.4, YELLOW) line(277, z + 0.4, 505, z + 0.9, YELLOW) end
local function zebraX(z, x0, x1) for x = x0, x1, 7.4 do line(x, z - 4, x + 3.7, z + 4, WHITE) end end
local function zebraZ(x, z0, z1) for z = z0, z1, 7.4 do line(x - 4, z, x + 4, z + 3.7, WHITE) end end
zebraX(576, 522, 592) zebraX(664, 522, 592) zebraZ(509, 589, 648) zebraZ(273, 589, 648)
-- car park floor: dark ground, stall lines, big arrows up the ramps
slab("Lot", 276, 412, 390, 575, 0.17, 0.05, "596070")
slab("Lot", 390, 512, 515, 542, 0.17, 0.05, "596070")
local function arrow(x, z, y, dir)
	for _, s in { 1, -1 } do
		local p = slab("Paint", 0, 0, 1.6, 8, 0, 0.05, YELLOW)
		p.CFrame = CFrame.new(x + s * 2.4, y + 0.03, z) * CFrame.Angles(0, s * dir * math.rad(42), 0)
	end
end
for _, a in { { 375, 556, 0.17, 1 }, { 347, 430, 18, 1 }, { 291, 428, 18, -1 }, { 291, 515, 36, -1 }, { 291, 530, 36, -1 }, { 291, 545, 36, -1 } } do arrow(a[1], a[2], a[3], a[4]) end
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
if dressed then put("CarPark", CFrame.new(333, 0, 493), levels) put("Arcade", CFrame.new(433, 0, 517), levels) put("Market", CFrame.new(303, 0, 748), levels) end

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
for x = 60, 820, 76 do
	for _, z in { 215, 135, 1026, 1106 } do if math.abs(x - LX) > 58 then mid(x, z) end end
end
for z = 300, 940, 76 do for _, x in { 74, -6 } do if x < 70 or math.abs(z - 620) > 60 then mid(x, z) end end end
for z = 330, 910, 76 do if math.abs(z - 620) > 118 then mid(742, z) end mid(842, z) end
local placed = {}
for i = 1, 44 do
	for _ = 1, 30 do
		local a, r = (i + rng:NextNumber(0, 0.7)) / 44 * math.pi * 2, rng:NextNumber(560, 900)
		local p = Vector3.new(440 + math.cos(a) * r, 0, 620 + math.sin(a) * r)
		local free = p.X < -80 or p.X > 920 or p.Z < 60 or p.Z > 1180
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
