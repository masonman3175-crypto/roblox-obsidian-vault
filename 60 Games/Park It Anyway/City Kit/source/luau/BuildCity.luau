-- Studio build script (Edit mode, command bar or MCP). Rebuilds workspace.City, the train and the
-- street markings from ServerStorage.CityKitLite. Safe to run again: it replaces its own output.
-- Map: avenue A x 500-600, avenue B x 190-280, streets z 330-415 / 575-665 / 825-910. +Z = south.
local SS = game.ServerStorage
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
local colliders = group("Colliders")
local big = Instance.new("Model")
big.Name, big.Parent = "Big", colliders
local walls = {}
local function solid(parent, cf, size)
	local p = Instance.new("Part")
	p.Name, p.Size, p.CFrame = "Collider", size, cf
	p.Anchored, p.Transparency, p.CanTouch, p.CastShadow = true, 1, false, false
	p.CustomPhysicalProperties = PhysicalProperties.new(1, 0.1, 0.1, 100, 1)
	p.Parent = parent
	local s = cf:VectorToWorldSpace(size)
	if parent == big or size.Y > 2.5 then
		table.insert(walls, { cf.Position, Vector3.new(math.abs(s.X), size.Y, math.abs(s.Z)) })
	end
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
row("z", 526, -1, 641, W, { "ShopCafe", "Brown", "ShopMarket", "TenRed", "Ochre" })
row("z", 714, 1, 641, W, { "ShopRecords", "RedBay", "TenTan", "TealHouse", "ShopWash" })
row("x", 515, 1, 291, S, { "Theatre", "Blush", "CastSage", "Lime" })
row("x", 469, -1, 291, S, { "PrewarRed", "TenRed", "Firehouse", "RedBay", "ModernTeal", "ShopDonut", "Ochre", "PrewarTan" })
row("x", 515, 1, 949, N, { "CastCream", "Brown", "ModernBlue", "TenPlum" })
row("x", 469, -1, 949, N, { "PrewarTan", "ShopMarket", "TealHouse", "TenTan", "CastSage", "Blush", "ModernTeal", "Lime" })
row("z", 593, -1, 151, E, { "Ochre", "ShopWash", "Firehouse", "Brown", "PrewarRed", "TealHouse", "TenTan" })
row("z", 647, 1, 151, E, { "RedBay", "CastCream", "Blush", "ShopRecords", "TenPlum", "Lime", "Ochre" })
row("x", 294, 1, 536, S, { "PrewarRed", "ShopDonut", "Brown", "CastSage" })
row("x", 294, 1, 454, N, { "Lime", "TenPlum", "RedBay", "Blush", "CastCream" })
house("Lime", 455, 495, E)
house("Ochre", 319, 495, W)
put("Flatiron", CFrame.new(146, 0.1, 620) * E, buildings)
for i = 0, 5 do solid(big, CFrame.new(121 + i * 9.6, 40, 620), Vector3.new(9.7, 80, 52 - i * 8.4)) end
solid(big, CFrame.new(100, 40, 620), Vector3.new(34, 80, 54))

-- elevated line down the west side of the avenue -------------------------------------------------
local LX, ALONG = 492, CFrame.Angles(0, -math.pi / 2, 0)
for i = 0, 12 do put("RailSpan", CFrame.new(LX, 36.6, 320 + i * 50) * ALONG, rail) end
for _, z in { 431, 480, 528, 572, 668, 716, 766, 812 } do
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
local ROAD, WALK, CURB, WHITE, YELLOW = "3F4454", "B4B2AE", "DDD8CE", "EEF1F5", "FFC24A"
slab("Road", 190, 330, 612, 910, 0.05, 0.05, ROAD)
local function walk(x0, z0, x1, z1, hex) slab("Sidewalk", x0, z0, x1, z1, 0.14, 0.14, hex or WALK) end
local function curb(x0, z0, x1, z1) slab("Curb", x0, z0, x1, z1, 0.2, 0.2, CURB) end
walk(60, 240, 740, 329) walk(60, 911, 740, 1000) walk(60, 329, 189, 911)
walk(601, 329, 700, 526) walk(601, 714, 700, 911)
walk(281, 416, 499, 574) walk(281, 666, 499, 824, "D9C6A5")
curb(190, 329, 601, 330.2) curb(190, 909.8, 601, 911) curb(188.8, 329, 190, 911)
curb(600, 329, 601.2, 526) curb(600, 714, 601.2, 911)
for _, b in { { 415, 575 }, { 665, 825 } } do
	curb(280, b[1], 500, b[1] + 1.2) curb(280, b[2] - 1.2, 500, b[2]) curb(280, b[1] + 1.2, 281.2, b[2] - 1.2) curb(498.8, b[1] + 1.2, 500, b[2] - 1.2)
end
-- paint: one solid centre line and one row of long dashes a side, nothing else
local function line(x0, z0, x1, z1, hex) slab("Paint", x0, z0, x1, z1, 0.09, 0.03, hex) end
local function dashesZ(x, z0, z1) for z = z0, z1 - 10, 26 do line(x - 0.35, z, x + 0.35, z + 11, WHITE) end end
local function dashesX(z, x0, x1) for x = x0, x1 - 10, 26 do line(x, z - 0.35, x + 11, z + 0.35, WHITE) end end
for _, z in { { 426, 564 }, { 676, 814 } } do
	for _, x in { 550, 235 } do line(x - 0.9, z[1], x - 0.4, z[2], YELLOW) line(x + 0.4, z[1], x + 0.9, z[2], YELLOW) end
	dashesZ(525, z[1], z[2]) dashesZ(575, z[1], z[2])
end
for _, z in { 372.5, 620, 867.5 } do line(291, z - 0.9, 489, z - 0.4, YELLOW) line(291, z + 0.4, 489, z + 0.9, YELLOW) end
local function zebraX(z, x0, x1) for x = x0, x1, 7.4 do line(x, z - 4, x + 3.7, z + 4, WHITE) end end
local function zebraZ(x, z0, z1) for z = z0, z1, 7.4 do line(x - 4, z, x + 4, z + 3.7, WHITE) end end
zebraX(568, 506, 592) zebraX(672, 506, 592) zebraZ(493, 581, 657) zebraZ(287, 581, 657)
-- plaza paving: rings round the fountain
for _, r in { { 46, "C9AE86" }, { 43, "E8D9BC" }, { 30, "C9AE86" }, { 28, "D9C6A5" } } do
	local p = slab("Ring", 0, 0, 1, 1, 0, 1, r[2])
	p.Shape, p.Size = Enum.PartType.Cylinder, Vector3.new(0.1, r[1] * 2, r[1] * 2)
	p.CFrame = CFrame.new(390, 0.14 + (50 - r[1]) * 0.002, 745) * CFrame.Angles(0, 0, math.pi / 2)
end
put("Fountain", CFrame.new(390, 0.1, 745), buildings)
solid(colliders, CFrame.new(390, 4, 745), Vector3.new(24, 8, 33)) solid(colliders, CFrame.new(390, 4, 745), Vector3.new(33, 8, 24))
put("Kiosk", CFrame.new(300, 0.1, 806) * CFrame.Angles(0, math.rad(135), 0), buildings)
solid(colliders, CFrame.new(300, 6, 806) * CFrame.Angles(0, math.rad(135), 0), Vector3.new(12, 12, 8))
table.remove(walls) table.insert(walls, { Vector3.new(300, 6, 806), Vector3.new(13, 12, 13) })

-- old street pieces that this replaces
if SQ:FindFirstChild("Sidewalks") then SQ.Sidewalks:Destroy() end
if tower:FindFirstChild("Depot") then tower.Depot:Destroy() end
for _, p in tower.Forecourt:GetChildren() do
	if table.find({ "Drive", "Cross street", "Divider", "Line", "Outer", "Crossing", "Exit line" }, p.Name) then p:Destroy() end
end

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
