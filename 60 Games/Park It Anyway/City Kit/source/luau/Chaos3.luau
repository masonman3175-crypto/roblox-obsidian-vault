-- Fills plan 3 with traffic, parked cars and things to smash (2026-12-22). Edit mode: require(this:Clone())().
-- Run Streets3 and Buildings3 first. Safe to run again: replaces its own output (attribute "Chaos").
-- Also writes ReplicatedStorage.Joyride.StreetLanes: car lanes and sidewalk walks round every block.
local CollectionService = game:GetService("CollectionService")
local J = game.ReplicatedStorage.Joyride
local S = require(script.Parent and script.Parent:FindFirstChild("Streets3") and script.Parent.Streets3:Clone() or game.ServerStorage.CityKitLite.Streets3:Clone())
local kit = game.ServerStorage.StreetKit
local SLOPE = 253 / 326
local LANES = { { Off = 14, Cruise = 24, Every = 185 }, { Off = 27, Cruise = 36, Every = 240 } } -- Off: studs from the curb
local GARAGE = { 590, 535, 690, 705 } -- the way out of the garage stays clear

local function V(x, z) return Vector3.new(x, 0, z) end

-- shapes ---------------------------------------------------------------------------------------
-- keep the part of a polygon where side * (z - line(x)) > 42
local function clip(poly, side)
	local out = {}
	local function f(p) return side * (p.Z - S.Line(p.X)) - 42 end
	for i, a in poly do
		local b = poly[i % #poly + 1]
		local fa, fb = f(a), f(b)
		if fa > 0 then table.insert(out, a) end
		if (fa > 0) ~= (fb > 0) then table.insert(out, a:Lerp(b, fa / (fa - fb))) end
	end
	return out
end
-- driving order: the block is on the right. Every edge moved out by d, corners mitred.
local function grow(poly, d)
	local out, n = {}, #poly
	for i, p in poly do
		local a, b = (p - poly[(i - 2) % n + 1]).Unit, (poly[i % n + 1] - p).Unit
		local na, nb = V(a.Z, -a.X), V(b.Z, -b.X) -- left of travel = away from the block
		table.insert(out, p + (na + nb) * (d / (1 + na:Dot(nb))))
	end
	return out
end
local function around(poly)
	local len = 0
	for i, p in poly do len += (poly[i % #poly + 1] - p).Magnitude end
	return len
end
local function shapes()
	local alleys = S.Alleys
	S.Alleys = {}
	local rects = { { 600, 404, 867, 836 } } -- the garage and its shops count as one block
	for _, r in S.Blocks() do
		if not (r[1] >= 600 and r[2] >= 404 and r[4] <= 836) then table.insert(rects, r) end
	end
	S.Alleys = alleys
	local out = {}
	for _, r in rects do
		local poly = { V(r[1], r[4]), V(r[1], r[2]), V(r[3], r[2]), V(r[3], r[4]) }
		if r[1] > 558 then table.insert(out, poly) continue end
		for _, side in { -1, 1 } do
			local p = clip(poly, side)
			if #p >= 3 and around(p) > 170 then table.insert(out, p) end
		end
	end
	return out
end

-- lanes ----------------------------------------------------------------------------------------
local function flat(poly)
	local n = {}
	for _, p in poly do table.insert(n, string.format("%.3f, %.3f", p.X, p.Z)) end
	return "{ " .. table.concat(n, ", ") .. " }"
end
local hill = RaycastParams.new()
hill.FilterType = Enum.RaycastFilterType.Include
local function ground(x, z)
	local hit = workspace:Raycast(Vector3.new(x, 17.5, z), Vector3.new(0, -17.4, 0), hill)
	return if hit and hit.Position.Y > 0.3 then hit.Position.Y else 0
end
local function bake(list)
	hill.FilterDescendantsInstances = { workspace.City.Plan3 }
	local cars, walks = {}, {}
	local T = script.Parent and nil
	local temp = Instance.new("Folder")
	local stub = Instance.new("ModuleScript")
	stub.Name, stub.Source, stub.Parent = "StreetLanes", "return { Cars = {}, Walks = {} }", temp
	J.StreetTraffic:Clone().Parent = temp
	T = require(temp.StreetTraffic)
	local function lane(name, poly, r, cruise)
		local ok, loop = pcall(T.Loop, poly, r, cruise)
		assert(ok, name .. ": " .. tostring(loop))
		local heights, last, before = {}, 0, nil
		for s = 0, loop.Length, 2 do
			local p = T.At(loop, s)
			local h = ground(p.X, p.Z)
			assert(math.abs(h - last) < 1.5 or s == 0, name .. string.format(" drives off a ledge at %d, %d", p.X, p.Z))
			table.insert(heights, { s, h })
			last = h
		end
		-- keep only the bends
		local keep = {}
		for i, h in heights do
			local a, b = heights[i - 1], heights[i + 1]
			if a and b and math.abs(a[2] + b[2] - 2 * h[2]) > 0.02 then table.insert(keep, string.format("{ %d, %.2f }", h[1], h[2])) end
		end
		table.insert(cars, string.format("\t\t{ Name = %q, R = %g, Cruise = %g, Points = %s%s },", name, r, cruise, flat(poly), if #keep > 0 then ", Heights = { " .. table.concat(keep, ", ") .. " }" else ""))
	end
	for i, poly in list do
		for k, l in LANES do lane(string.format("B%02d%s", i, if k == 1 then "a" else "b"), grow(poly, l.Off), l.Off, l.Cruise) end
		local walk = grow(poly, -4.2)
		if around(poly) > 260 and pcall(T.Loop, walk, 1.8) then
			local dry = true
			for _, p in walk do dry = dry and ground(p.X, p.Z) == 0 end
			if dry then table.insert(walks, string.format("\t\t{ R = 1.8, Points = %s },", flat(walk))) end
		end
	end
	local A = S.Area
	for k, l in LANES do -- the outside of the last streets, the other way round
		local o = l.Off
		lane("Ring" .. (if k == 1 then "a" else "b"), { V(A[1] + o, A[2] + o), V(A[1] + o, A[4] - o), V(A[3] - o, A[4] - o), V(A[3] - o, A[2] + o) }, 40 - o, l.Cruise)
	end
	local m = J:FindFirstChild("StreetLanes") or Instance.new("ModuleScript")
	m.Name = "StreetLanes"
	m.Source = "-- Written by ServerStorage.CityKitLite.Chaos3, do not edit by hand.\nreturn {\n\tCars = {\n" .. table.concat(cars, "\n") .. "\n\t},\n\tWalks = {\n" .. table.concat(walks, "\n") .. "\n\t},\n}\n"
	m.Parent = J
	return #cars, #walks
end

-- props ----------------------------------------------------------------------------------------
return function()
	local rng = Random.new(26)
	local folder, bays = workspace.StreetProps, workspace.ParkingBays
	for _, m in folder:GetChildren() do if m:GetAttribute("Chaos") or m:GetAttribute("Loop") then m:Destroy() end end
	for _, b in bays:GetChildren() do if b:GetAttribute("Chaos") then b:Destroy() end end
	local list = shapes()
	local nCars, nWalks = bake(list)
	local fresh = Instance.new("Folder")
	for _, n in { "Config", "StreetWalls", "StreetConfig", "TargetPhysics", "StreetPhysics", "StreetLanes", "StreetTraffic" } do J[n]:Clone().Parent = fresh end
	local SC, SP, TP, ST = require(fresh.StreetConfig), require(fresh.StreetPhysics), require(fresh.TargetPhysics), require(fresh.StreetTraffic)

	-- everything already standing, in 40 stud squares
	local grid = {}
	local function cell(p) return (p.X // 40) .. "," .. (p.Z // 40) end
	local function note(cf, size)
		local k = cell(cf.Position)
		grid[k] = grid[k] or {}
		table.insert(grid[k], { cf, size })
	end
	for _, m in folder:GetChildren() do local k = m:GetAttribute("Kind") note(SP.CentreOf(k, m:GetAttribute("Home")), SC.Get(k).Size) end
	for _, b in bays:GetChildren() do note(b.CFrame * CFrame.new(0, 2, 0), Vector3.new(9, 4, 21)) end
	local ov = OverlapParams.new()
	ov.FilterType = Enum.RaycastFilterType.Include
	ov.FilterDescendantsInstances = { workspace.City.Colliders, workspace.City.Plan3, workspace.City.Levels, workspace.City.Rail }
	local function free(cf, size, pad, base) -- base: height of the ground it stands on
		base = base or 0
		local p = cf.Position
		if p.X > GARAGE[1] and p.Z > GARAGE[2] and p.X < GARAGE[3] and p.Z < GARAGE[4] then return false end
		if math.abs(ground(p.X, p.Z) - base) > 0.1 then return false end
		local big = size + Vector3.new(pad, 0, pad)
		for x = -1, 1 do for z = -1, 1 do
			for _, o in grid[(p.X // 40 + x) .. "," .. (p.Z // 40 + z)] or {} do if TP.BoxesOverlap(cf, big, o[1], o[2]) then return false end end
		end end
		for _, w in SC.Walls do if (w[1] - p).Magnitude < 160 and TP.BoxesOverlap(cf, size, CFrame.new(w[1]), w[2]) then return false end end
		for _, q in workspace:GetPartBoundsInBox(cf * CFrame.new(0, 0.4, 0), size, ov) do if q.Position.Y + q.Size.Y / 2 > base + 0.6 then return false end end
		return true
	end
	local PAINT = { "D9463E", "3E7FD9", "F2EDE2", "3FA77A", "F08A3C", "7A5BC7", "E37FA6", "2F9E9A" }
	local id, counts = 2000, {}
	local SMALL = { Cone = true, Chair = true, Trolley = true, NewsBox = true, Mailbox = true, Hydrant = true, Can = true }
	local function make(model, home, loop, s)
		id += 1
		local kind = model:gsub("%d+$", "")
		local m = kit[model]:Clone()
		m.Name, m.WorldPivot = string.format("%s_%d", kind, id), CFrame.identity
		local hex = if kind == "Taxi" then "FFC234" else PAINT[rng:NextInteger(1, #PAINT)]
		for _, p in m:GetChildren() do if p:GetAttribute("Tone") == "Paint" then p.Color = Color3.fromHex(hex) end end
		-- only the biggest piece of big things throws a shadow, and lamps are not lit by day
		local main
		for _, p in m:GetChildren() do if p:IsA("BasePart") and (not main or p.Size.Magnitude > main.Size.Magnitude) then main = p end end
		for _, p in m:GetDescendants() do
			if p:IsA("Light") then p:Destroy()
			elseif p:IsA("BasePart") then p.CastShadow = p.CastShadow and (kind == "Tree" or kind == "Cherry" or p == main and SMALL[kind] == nil) end
		end
		m:PivotTo(home)
		m:SetAttribute("Kind", kind) m:SetAttribute("Home", home) m:SetAttribute("PropId", id) m:SetAttribute("Chaos", true)
		if loop then m:SetAttribute("Loop", loop) m:SetAttribute("S0", s) end
		m.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
		CollectionService:AddTag(m, "StreetProp")
		m.Parent = folder
		counts[kind] = (counts[kind] or 0) + 1
		if id % 150 == 0 then task.wait() end
		return id
	end
	-- facing: the way +Z looks. Returns the id, or nil when something is in the way.
	local function put(model, p, facing, pad, base)
		local kind = model:gsub("%d+$", "")
		local home = CFrame.lookAlong(V(p.X, p.Z) + Vector3.new(0, (base or 0) + 0.1, 0), -facing)
		local box, size = SP.CentreOf(kind, home), SC.Get(kind).Size
		if not free(box, size, pad or 1, base) then return nil end
		note(box, size)
		return make(model, home)
	end
	local function pick(t) return t[rng:NextInteger(1, #t)] end
	local function turn(v, a) return CFrame.Angles(0, a, 0) * v end
	local function crossing(p, pad) -- distance-ish test: is this near where two main roads meet
		local n = if S.OnDiagonal(p.X, p.Z, pad) then 1 else 0
		for _, r in S.Main do if p.X > r[1] - pad and p.X < r[3] + pad and p.Z > r[2] - pad and p.Z < r[4] + pad then n += 1 end end
		return n > 1
	end
	local function alleyMouth(p, pad)
		for _, r in S.Alleys do if p.X > r[1] - pad and p.X < r[3] + pad and p.Z > r[2] - pad and p.Z < r[4] + pad then return true end end
		return false
	end

	-- 1. parking spots, a car at both ends
	local LONG = { Sedan = 12.2, Taxi = 12.2, Hatch = 10, Suv = 12.2, Van = 14 }
	local KINDS = { "Sedan", "Taxi", "Hatch", "Suv", "Sedan", "Van", "Hatch", "Taxi" }
	local nBays, firstId = 0, #bays:GetChildren()
	local function edges(each)
		for _, poly in list do for i, a in poly do
			local b = poly[i % #poly + 1]
			local dir = (b - a).Unit
			each(a, dir, V(dir.Z, -dir.X), (b - a).Magnitude)
		end end
	end
	local function kerb(p, dir, size) return CFrame.lookAlong(p + Vector3.new(0, size.Y / 2 + 0.2, 0), dir) end
	edges(function(a, dir, out, len)
		if len < 150 or nBays >= 14 or rng:NextNumber() > 0.5 then return end
		local c = a + dir * (len * pick({ 0.3, 0.4, 0.65 })) + out * 4.5
		for _, b in bays:GetChildren() do if (b.Position * Vector3.new(1, 0, 1) - c).Magnitude < 170 then return end end
		if alleyMouth(c, 26) or crossing(c, 30) or not free(kerb(c, dir, Vector3.new(9, 4, 52)), Vector3.new(7, 4, 52), 0) then return end
		nBays += 1
		local at = CFrame.lookAlong(c + Vector3.new(0, 0.5, 0), dir)
		local p = Instance.new("Part")
		p.Name, p.Size, p.CFrame = string.format("Bay_%02d", firstId + nBays), Vector3.new(9, 1, 21), at
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow, p.Transparency = true, false, false, false, false, 1
		p:SetAttribute("BayId", firstId + nBays) p:SetAttribute("Tier", 1) p:SetAttribute("Chaos", true)
		for _, side in { -1, 1 } do
			local kind = pick(KINDS)
			local got = put(kind, at * Vector3.new(0, 0, side * (11.5 + LONG[kind] / 2)), -dir, 0)
			p:SetAttribute(if side < 0 then "FrontProp" else "BackProp", assert(got, "bay car blocked"))
		end
		note(at * CFrame.new(0, 2, 0), Vector3.new(9, 4, 21))
		p.Parent = bays
	end)

	-- 2. parked cars, in little rows
	edges(function(a, dir, out, len)
		local d = rng:NextNumber(18, 40)
		while d < len - 16 do
			for _ = 1, rng:NextInteger(1, 3) do
				local p = a + dir * d + out * 4.6
				if d < len - 16 and not alleyMouth(p, 10) and not crossing(p, 12) then put(pick(KINDS), p, -dir, 1) end
				d += 15.5
			end
			d += rng:NextNumber(90, 190)
		end
	end)

	-- 3. the curb: trees and lamps in turn, junk between
	local JUNK = { "Can", "NewsBox", "Hydrant", "Crate", "Stack", "Table", "Bench", "Mailbox", "Can", "Stall", "Trolley", "Box", "Table", "Crate", "Cone", "Planter" }
	edges(function(a, dir, out, len)
		local n = rng:NextInteger(0, 3)
		for d = 10, len - 8, 15 do
			local p = a + dir * (d + rng:NextNumber(-2, 2)) - out * 2.6
			if alleyMouth(p, 4) or S.InRoad(p.X, p.Z, 0.6) then continue end
			n += 1
			if n % 4 == 1 then put(if rng:NextNumber() < 0.3 then "Cherry" else "Tree", p, out, 7)
			elseif n % 4 == 3 then put("Lamp", p, out, 9)
			else
				local kind = pick(JUNK)
				if kind == "Stall" then p -= out * 1.2 end
				if put(kind, p, out) and (kind == "Box" or kind == "Cone" or kind == "Crate") then
					put(kind, p + dir * 3.4, turn(out, 0.5), 0) put(if kind == "Cone" then "Barrier" else "Box", p - dir * 5, turn(out, -0.4), 0)
				end
			end
		end
	end)

	local function inMain(p, pad)
		for _, r in S.Main do if p.X > r[1] - pad and p.X < r[3] + pad and p.Z > r[2] - pad and p.Z < r[4] + pad then return true end end
		return S.OnDiagonal(p.X, p.Z, pad)
	end
	-- 4. alleys: a lane of rubbish to plough through, scaffolding over some of them
	local TRASH = { "Box", "Can", "Stack", "Crate", "Box", "Can", "Trolley", "Stack", "Barrier", "Chair", "Table" }
	for i, r in S.Alleys do
		local long = r[3] - r[1] > r[4] - r[2]
		local from, to, mid = if long then r[1] else r[2], if long then r[3] else r[4], if long then (r[2] + r[4]) / 2 else (r[1] + r[3]) / 2
		local dir = if long then Vector3.xAxis else Vector3.zAxis
		local side = V(dir.Z, dir.X)
		local function at(d, o) return dir * d + side * (mid + o) end
		if i % 3 == 1 and not inMain(at((from + to) / 2, 0), 12) then put("Scaffold1", at((from + to) / 2, 0), dir, 1) end
		for d = from + 9, to - 9, 9 do
			if inMain(at(d, 0), 6) then continue end
			put(pick(TRASH), at(d + rng:NextNumber(-2, 2), rng:NextNumber(-10, 10)), turn(dir, rng:NextNumber(-3, 3)), 1.5)
			if rng:NextNumber() < 0.12 then put(pick({ "Tank1", "Tank2" }), at(d, pick({ -10, 10 })), dir) end
		end
	end

	-- 5. down the middle of the wide streets: road works, movers, a street market
	local SHOW = {
		{ "Barrier", "Cone", "Cone", "Barrier", "Cone", "Tank1", "Cone", "Cone" },
		{ "Stack", "Box", "Trolley", "Stack", "Box", "Chair", "Stack", "Box" },
		{ "Stall", "Crate", "Crate", "Table", "Stall", "Crate", "Table", "Can" },
	}
	local shows = 0
	for i, r in S.Main do
		local wide = math.min(r[3] - r[1], r[4] - r[2])
		if wide < 70 or i == 16 then continue end
		local long = r[3] - r[1] > r[4] - r[2]
		local from, to, mid = if long then r[1] else r[2], if long then r[3] else r[4], if long then (r[2] + r[4]) / 2 else (r[1] + r[3]) / 2
		local dir = if long then Vector3.xAxis else Vector3.zAxis
		local side = V(dir.Z, dir.X)
		local d = from + rng:NextNumber(40, 90)
		while d < to - 90 do
			shows += 1
			local kinds = SHOW[shows % #SHOW + 1]
			for n = 0, 9 do
				local kind = kinds[n % #kinds + 1]
				local p = dir * (d + n * 9) + side * (mid + (if kind == "Cone" or kind == "Box" then (n % 2 * 2 - 1) * 1.6 else 0))
				if not crossing(p, 22) then put(kind, p, side, 0.5) end
			end
			d += rng:NextNumber(170, 260)
		end
	end

	-- 6. the outer sidewalk, in front of the houses on the rim
	do
		local A = S.Area
		local rim = { V(A[1], A[2]), V(A[3], A[2]), V(A[3], A[4]), V(A[1], A[4]) }
		for i, a in rim do
			local b = rim[i % 4 + 1]
			local dir = (b - a).Unit
			local inn = V(-dir.Z, dir.X)
			for n = 1, (b - a).Magnitude // 21 - 1 do
				local p = a + dir * (n * 21) - inn * 3.4
				put(if n % 4 == 1 then "Tree" elseif n % 4 == 3 then "Lamp" else pick(JUNK), p, inn, 2)
			end
		end
	end

	-- 7. empty corners the diagonal leaves over: little squares with trees and cafe tables
	local SQUARE = { "Table", "Planter", "Tree", "Bench", "Table", "Cherry", "Planter", "Stall" }
	local squares = 0
	local OPEN = { { 65, 493 }, { 65, 746 }, { 391, 493 }, { 391, 746 }, { -552, 1070 } } -- mall, park, car park, plaza, hill: have their own things
	for _, poly in list do
		local lo, hi = poly[1], poly[1]
		for _, p in poly do lo, hi = lo:Min(p), hi:Max(p) end
		local own = false
		for _, o in OPEN do own = own or o[1] > lo.X and o[1] < hi.X and o[2] > lo.Z and o[2] < hi.Z end
		if own or lo.X == 600 and lo.Z == 404 then continue end
		for x = lo.X + 6, hi.X - 6, 12 do for z = lo.Z + 6, hi.Z - 6, 12 do
			local p, near, face = V(x, z), math.huge, nil
			for i, a in poly do
				local dir = (poly[i % #poly + 1] - a).Unit
				local depth = -(p - a):Dot(V(dir.Z, -dir.X))
				if depth < near then near, face = depth, V(dir.Z, -dir.X) end
			end
			if near < 9 or near > 40 or alleyMouth(p, 6) then continue end
			if put(SQUARE[squares % #SQUARE + 1], p, face, 5) then squares += 1 end
		end end
	end

	-- 8. the fair round the big wheel, on top of the hill (grass at 14, wheel at -552, 1050)
	do
		local H = 14
		for _, p in workspace.City.Plan3:GetChildren() do if p.Name == "Fairground" then p:Destroy() end end
		for _, r in { { -552, 1047.5, 74, 100, "EBDCC0" }, { -552, 1047.5, 62, 88, "F4B6A6" }, { -552, 1047.5, 58, 84, "EBDCC0" }, { -620, 1070, 40, 54, "EBDCC0" } } do
			local p = Instance.new("Part")
			p.Name, p.Size, p.Color = "Fairground", Vector3.new(r[3], 0.1, r[4]), Color3.fromHex(r[5])
			p.CFrame = CFrame.new(r[1], H + (if r[5] == "F4B6A6" then 0.03 elseif r[3] == 58 then 0.06 else 0), r[2])
			p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow, p.Material = true, false, false, false, false, Enum.Material.SmoothPlastic
			p.Parent = workspace.City.Plan3
		end
		local E, So = Vector3.xAxis, Vector3.zAxis
		local fair = 0
		local function set(k, x, z, f, pad) if put(k, V(x, z), f, pad or 0.5, H) then fair += 1 end end
		-- stands on both sides look at the wheel, tables in front of them
		for i, z in { 1008, 1027, 1046, 1065, 1084 } do
			local big = i % 2 == 0
			set(if big then "Kiosk" .. i / 2 else "Stall", -595, z, E)
			set(if big then "Kiosk" .. i / 2 + 2 else "Stall", -510, z, -E)
			set("Table", -577, z + 8, E) set("Table", -527, z + 8, -E)
			set(if big then "Bench" else "Planter", -572, z - 3, E) set(if big then "Bench" else "Planter", -532, z - 3, -E)
		end
		-- the way in from the street, and the back row
		for i = 0, 7 do
			local x = -594 + i * 12
			set(if i % 2 == 0 then "Lamp" else "Planter", x, 997, -So)
			set(if i % 2 == 0 then "Cherry" else "Tree", x, 1098.5, -So)
		end
		-- picnic corner
		for x = -636, -606, 10 do for z = 1050, 1092, 10.5 do set(if (x + z // 1) % 3 == 0 then "Planter" else "Table", x, z, E) end end
		for _, z in { 1045, 1097 } do for x = -640, -604, 12 do set(if z == 1097 then "Tree" else "Bench", x, z, -So) end end
		counts["(fair)"], counts["(squares)"] = fair, squares
	end

	-- 9. traffic, in bunches
	local traffic = 0
	for name, loop in ST.Loops do
		local l = LANES[if name:sub(-1) == "a" then 1 else 2]
		local want, s, first = math.max(1, math.floor(loop.Length / l.Every)), rng:NextNumber(0, 60), nil
		first = s
		while want > 0 do
			local bunch = math.min(want, rng:NextInteger(1, 2))
			for _ = 1, bunch do
				if s - first > loop.Length - 34 then want = 0 break end
				make(pick(KINDS), ST.PoseAt(loop, s), name, s)
				traffic += 1 want -= 1
				s += 30
			end
			s += bunch * (l.Every - 30) * rng:NextNumber(0.6, 1)
		end
	end

	-- check: lanes keep a car's width apart, nothing stands in one
	local pts, bad = {}, {}
	for name, loop in ST.Loops do for s = 0, loop.Length, 6 do
		local p = ST.At(loop, s)
		local k = cell(p)
		pts[k] = pts[k] or {}
		table.insert(pts[k], { name, p })
	end end
	for _, c in pts do for i, a in c do for j = i + 1, #c do
		if a[1] ~= c[j][1] and (a[2] - c[j][2]).Magnitude < 7 then table.insert(bad, string.format("%s meets %s at %d, %d", a[1], c[j][1], a[2].X, a[2].Z)) end
	end end end
	for name, loop in ST.Loops do for s = 0, loop.Length, 5 do
		local pose = ST.PoseAt(loop, s) * CFrame.new(0, 2.6, 0)
		local p = pose.Position
		if p.Y > 3 then continue end
		for x = -1, 1 do for z = -1, 1 do for _, o in grid[(p.X // 40 + x) .. "," .. (p.Z // 40 + z)] or {} do
			if o[1].Position.Y < 14 and TP.BoxesOverlap(pose, Vector3.new(5.8, 4.4, 12), o[1], o[2]) then table.insert(bad, string.format("%s hits a prop at %d, %d", name, o[1].Position.X, o[1].Position.Z)) end
		end end end
		for _, q in workspace:GetPartBoundsInBox(pose, Vector3.new(5.8, 4, 12), ov) do if q.Position.Y + q.Size.Y / 2 > 0.6 and q.CanCollide and not (loop.Heights and q:IsDescendantOf(workspace.City.Plan3)) then table.insert(bad, string.format("%s hits %s at %d, %d", name, q:GetFullName(), p.X, p.Z)) end end
	end end
	local sum = {}
	for k, n in counts do table.insert(sum, k .. " " .. n) end
	table.sort(sum)
	return string.format("%d blocks, %d lanes, %d walks, %d driving, %d new bays, %d models in all\n%s\nproblems %d\n%s", #list, nCars, nWalks, traffic, nBays, #folder:GetChildren(), table.concat(sum, ", "), #bad, table.concat(bad, "\n", 1, math.min(#bad, 25)))
end
