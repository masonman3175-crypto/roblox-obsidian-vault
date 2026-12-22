-- Buildings of plan 3 (2026-12-22). Edit mode: require(this:Clone())(). Needs Streets3 and Levels3 built first.
-- Fills both sides of every street and the diagonal, keeps the older houses, stacks flats on the mall, car park and arcade.
-- Replaces its own output: City.Blocks, and everything with the attribute "Blocks" in City.Colliders. Units: studs.
local CS = game:GetService("CollectionService")
local SS = game.ServerStorage
local kit, detailed = SS.CityKitLite.City, SS.CityKit
-- colour sheets made by City Kit/source/palettes.js; false = the kit's own sheet
local SHEETS = { false, "119263123569499", "82130895599457", "82847723573416", "101524985650482", "137987959973261" }
-- wall width of each kind (front wall is 25 in front of the middle), group, has a stoop
local HOMES, SHOPS, TALL = 1, 2, 3
local KINDS = {
	Brown = { 28, HOMES, true }, RedBay = { 30, HOMES, true }, Lime = { 32, HOMES, true }, TealHouse = { 28, HOMES, true }, Blush = { 28, HOMES, true }, Ochre = { 30, HOMES, true },
	TenRed = { 38, SHOPS }, TenTan = { 40, SHOPS }, TenPlum = { 36, SHOPS }, CastCream = { 60, SHOPS }, CastSage = { 56, SHOPS }, ShopCafe = { 44, SHOPS }, ShopRecords = { 44, SHOPS },
	ShopMarket = { 46, SHOPS }, ShopWash = { 40, SHOPS }, ShopDonut = { 40, SHOPS }, Firehouse = { 36, SHOPS }, Theatre = { 60, SHOPS },
	PrewarTan = { 66, TALL }, PrewarRed = { 60, TALL }, ModernTeal = { 52, TALL }, ModernBlue = { 48, TALL },
}
local RARE = { Firehouse = 2, Theatre = 2, ShopDonut = 4, ShopRecords = 4, ModernTeal = 5, ModernBlue = 5 } -- eye-catchers: at most this many new ones
-- these can stand on a street corner: their front is repeated along the side street
local CORNER = { "CastCream", "CastSage", "TenTan", "Ochre", "RedBay", "TealHouse", "Brown", "Blush", "CastCream", "CastSage", "TenTan" }
local WALK, ALLEY = 11, 7 -- space between curb and front wall
local rng = Random.new(41)
local V2 = Vector2.new

-- flat convex shapes ------------------------------------------------------------------------------
local function rect(x0, z0, x1, z1) return { V2(x0, z0), V2(x1, z0), V2(x1, z1), V2(x0, z1) } end
local function hits(a, b)
	for _, s in { a, b } do
		for i, p in ipairs(s) do
			local e = s[i % #s + 1] - p
			local n = V2(-e.Y, e.X)
			local a0, a1, b0, b1 = math.huge, -math.huge, math.huge, -math.huge
			for _, q in ipairs(a) do local d = q:Dot(n) a0, a1 = math.min(a0, d), math.max(a1, d) end
			for _, q in ipairs(b) do local d = q:Dot(n) b0, b1 = math.min(b0, d), math.max(b1, d) end
			local eps = e.Magnitude * 0.05
			if a1 <= b0 + eps or b1 <= a0 + eps then return false end
		end
	end
	return true
end
-- keep the part of a shape where n.p <= d
local function cut(shape, n, d)
	local out = {}
	for i, p in shape do
		local q = shape[i % #shape + 1]
		local a, b = p:Dot(n) - d, q:Dot(n) - d
		if a <= 0 then table.insert(out, p) end
		if (a < 0 and b > 0) or (a > 0 and b < 0) then table.insert(out, p:Lerp(q, a / (a - b))) end
	end
	return out
end

return function()
	local city = workspace.City
	local S3 = require(SS.CityKitLite.Streets3:Clone())
	if city:FindFirstChild("Blocks") then city.Blocks:Destroy() end
	for _, p in city.Colliders:GetDescendants() do if p:GetAttribute("Blocks") then p:Destroy() end end
	local root = Instance.new("Model")
	root.Name = "Blocks"
	local walls = {}
	local SLIDE = PhysicalProperties.new(1, 0.1, 0.1, 100, 1)
	local function part(name, cf, size, parent, hex)
		local p = Instance.new("Part")
		p.Name, p.Size, p.CFrame, p.Anchored, p.CanTouch = name, size, cf, true, false
		p.CustomPhysicalProperties, p.Material = SLIDE, Enum.Material.SmoothPlastic
		p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		if hex then p.Color = Color3.fromHex(hex) else p.Transparency, p.CastShadow = 1, false end
		p:SetAttribute("Blocks", true)
		p.Parent = parent
		return p
	end
	local function wall(cf, size)
		local r = cf.Rotation:VectorToWorldSpace(Vector3.new(size.X, 0, 0))
		if math.abs(r.X) > 0.1 and math.abs(r.Z) > 0.1 then
			-- shortcut: prop walls cannot turn, so a slanted house gets a square inside it. Give StreetPhysics turned walls if props are seen sinking into fronts on the diagonal
			table.insert(walls, { cf.Position, Vector3.new(size.X * 0.72, size.Y, size.X * 0.72) })
		else
			if math.abs(r.X) < 0.1 then size = Vector3.new(size.Z, size.Y, size.X) end
			table.insert(walls, { cf.Position, size })
		end
	end
	-- clone a kit model, stretch it (sx, sy, sz) and stand it at cf
	local used = {}
	local function put(src, cf, sx, sy, sz)
		local m = src:Clone()
		m.WorldPivot = CFrame.identity
		local k = Vector3.new(sx, sy, sz)
		for _, p in m:GetDescendants() do if p:IsA("BasePart") then
			local r = p.CFrame.Rotation
			local s = r:VectorToObjectSpace(k) -- the kit only holds quarter turns
			p.Size *= Vector3.new(math.abs(s.X), math.abs(s.Y), math.abs(s.Z))
			p.CFrame = CFrame.new(p.Position * k) * r
			if sz < 0.5 or p.Name == "CityGlow" or src.Parent == detailed and p.Size.Y < 20 then p.CastShadow = false end -- the wall behind already throws it
		end end
		m:PivotTo(cf)
		m.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
		m.Parent = root
		return m
	end
	-- the colour sheet whose nearest use on this kind is furthest away
	local function paint(m, kind, at)
		local best, far
		for i, id in SHEETS do
			local d = 600 + rng:NextNumber(0, 300)
			for _, u in used do if u[1] == kind and u[2] == i then d = math.min(d, (u[3] - at).Magnitude) end end
			if not far or d > far then best, far = i, d end
		end
		if SHEETS[best] then m.Body.TextureID = "rbxassetid://" .. SHEETS[best] end
		table.insert(used, { kind, best, at })
	end
	-- the same front again on the wall that looks along `out`, pushed into the house
	local function sideFront(m, k, cf, w, depth, sy, out)
		local side = math.sign(cf.RightVector:Dot(out))
		local n = math.max(1, math.round(depth / KINDS[k][1]))
		for i = 1, n do
			local c = cf * CFrame.new(side * (w / 2 - 7.35), 0, ((i - 0.5) / n - 0.5) * depth * 0.985) * CFrame.Angles(0, side * math.pi / 2, 0)
			put(kit[k], c, depth * 0.985 / n / KINDS[k][1], sy * 0.998, 0.3).Body.TextureID = m.Body.TextureID
		end
	end
	for _, m in city.Buildings:GetChildren() do if KINDS[m.Name] then table.insert(used, { m.Name, 1, m:GetPivot().Position }) end end

	-- what is already there --------------------------------------------------------------------------
	local taken = {}
	local function block(x0, z0, x1, z1) table.insert(taken, rect(x0, z0, x1, z1)) end
	for _, p in city.Colliders:GetDescendants() do if p:IsA("BasePart") and p.Name ~= "Edge" then
		local s = p.CFrame:VectorToWorldSpace(p.Size)
		block(p.Position.X - math.abs(s.X) / 2, p.Position.Z - math.abs(s.Z) / 2, p.Position.X + math.abs(s.X) / 2, p.Position.Z + math.abs(s.Z) / 2)
	end end
	for _, p in city.Plan3:GetChildren() do if p.Name == "PierWall" or p.Name == "PortalWall" then block(p.Position.X - p.Size.X / 2, p.Position.Z - p.Size.Z / 2, p.Position.X + p.Size.X / 2, p.Position.Z + p.Size.Z / 2) end end
	block(-284, 27, -236, 1213) -- raised road
	block(600, 550, 786, 690) -- garage and its forecourt
	local HILL, MALL, PARK, LOT, PLAZA = V2(-552, 1070), V2(65, 493), V2(65, 746), V2(391, 493), V2(391, 746)
	local function has(b, p) return p.X > b[1] and p.X < b[3] and p.Y > b[2] and p.Y < b[4] end

	-- pieces of land: each block, cut in two by the diagonal ------------------------------------------
	local SL = 253 / 326
	local nrm = V2(-SL, 1) -- points south of the diagonal
	local mid = 620 + SL * 98
	local lands = {}
	for _, b in S3.Blocks() do
		if not (has(b, HILL) or has(b, MALL) or has(b, PARK) or has(b, LOT) or has(b, PLAZA)) then
			local r = rect(b[1], b[2], b[3], b[4])
			local parts = { r }
			if b[1] < 558 then parts = { cut(r, nrm, mid - 42), cut(r, -nrm, -(mid + 42)) } end
			for _, s in parts do if #s >= 3 then table.insert(lands, s) end end
		end
	end
	-- the rim of the map: one row of houses looking in, all the way round. Fronts 3.4 behind the invisible wall
	for _, r in { { 943.4, -45, 1023.4, 1285, 4 }, { -803.4, -45, -723.4, 1285, 2 }, { -734.4, -63.4, 954.4, 16.6, 3 }, { -734.4, 1223.4, 954.4, 1303.4, 1 } } do
		local land = rect(r[1], r[2], r[3], r[4])
		land.Rim = r[5] -- the only side with a street
		table.insert(lands, land)
	end
	-- space to the curb for the side a-b: wide on streets, narrow in alleys
	local function setback(a, b)
		local m = (a + b) / 2
		if math.abs(a.X - b.X) > 0.1 and math.abs(a.Y - b.Y) > 0.1 then return WALK end
		for _, r in S3.Alleys do if m.X > r[1] - 1 and m.X < r[3] + 1 and m.Y > r[2] - 1 and m.Y < r[4] + 1 then return ALLEY end end
		return WALK
	end
	local counts, total, corners = {}, 0, 0
	local spread = {}
	for _, land in lands do
		local sides = {}
		for i, a in ipairs(land) do
			local b = land[i % #land + 1]
			if (b - a).Magnitude > 4 and (not land.Rim or land.Rim == i) then
				local d = (b - a).Unit
				table.insert(sides, { a = a, b = b, d = d, inn = V2(-d.Y, d.X), back = setback(a, b), len = (b - a).Magnitude })
			end
		end
		local near = {}
		for _, t in taken do if hits(land, t) then table.insert(near, t) end end
		-- a shape stays its setback away from every side
		local function free(shape)
			for _, s in sides do for _, p in shape do if (p - s.a):Dot(s.inn) < s.back - 0.1 then return false end end end
			for _, t in near do if hits(shape, t) then return false end end
			return true
		end
		-- sharp corners get the pointed building
		for i, s in sides do
			local prev = sides[(i - 2) % #sides + 1]
			local angle = math.acos(math.clamp((-prev.d):Dot(s.d), -1, 1))
			if angle < math.rad(60) and corners < 9 and s.back == WALK and prev.back == WALK then
				local bis = (s.d - prev.d).Unit
				local k = math.tan(angle / 2) * 64 / 26.4
				local at = s.a + bis * (WALK / math.sin(angle / 2) + 4.6 * k / math.tan(angle / 2) + 33 + 0.5)
				local cross = V2(-bis.Y, bis.X)
				local shape = { at - bis * 33 - cross * 4.6 * k, at - bis * 33 + cross * 4.6 * k, at + bis * 31 + cross * 31 * k, at + bis * 31 - cross * 31 * k }
				if free(shape) then
					corners += 1
					local cf = CFrame.lookAlong(Vector3.new(at.X, 0.1, at.Y), Vector3.new(bis.X, 0, bis.Y))
					local sy = rng:NextNumber(0.72, 1)
					paint(put(kit.Flatiron, cf, k, sy, 1), "Flatiron", cf.Position)
					table.insert(near, shape)
					-- three steps follow the wedge
					for _, q in { { -31, -8, 31 }, { -8, 14, 21.5 }, { 14, 33, 12.4 } } do
						local size = Vector3.new(q[3] * 2 * k, 110 * sy, q[2] - q[1])
						local c = cf * CFrame.new(0, 55 * sy, (q[1] + q[2]) / 2)
						part("Collider", c, size, city.Colliders.Big) wall(c, size)
						-- dark roof inside the white edge
						local half = (4.6 + (33 - q[2]) / 64 * 26.4) * k - 1.5
						local top = part("Trim", cf * CFrame.new(0, 122 * sy + 0.1, (q[1] + q[2]) / 2 + 0.75), Vector3.new(half * 2, 0.4, q[2] - q[1] - (if q[1] < -30 then 3 else 0)), root, "5D6270")
						top.CanCollide, top.CanQuery, top.CastShadow = false, false, false
					end
				end
			end
		end
		table.sort(sides, function(p, q) if p.back ~= q.back then return p.back > q.back end return p.len > q.len end)
		for _, s in sides do for _, depth in { 50, 40 } do
			local function slot(t0, t1)
				local o = s.a + s.inn * (s.back + 0.02)
				return { o + s.d * t0, o + s.d * t1, o + s.d * t1 + s.inn * depth, o + s.d * t0 + s.inn * depth }
			end
			-- free stretches along this side
			local runs, from = {}, nil
			for t = 0, s.len, 1 do
				local ok = t + 1 <= s.len and free(slot(t, t + 1))
				if ok then from = from or t elseif from then if t - from >= 27 then table.insert(runs, { from, t }) end from = nil end
			end
			for _, run in runs do
				local need = run[2] - run[1]
				local best, score
				-- does the row end at a street corner, at the start and at the end
				local open = {}
				for _, o in sides do if o ~= s and o.back == WALK and s.back == WALK and math.abs(o.d:Dot(s.d)) < 0.1 then
					if (o.a - s.a).Magnitude < 1 or (o.b - s.a).Magnitude < 1 then open[1] = run[1] < 14 end
					if (o.a - s.b).Magnitude < 1 or (o.b - s.b).Magnitude < 1 then open[2] = run[2] > s.len - 14 end
				end end
				for _ = 1, 260 do
					local list, sum, last = {}, 0, {}
					while sum < need - 13 do
						local roll = rng:NextNumber()
						local group = if s.back == ALLEY then SHOPS elseif roll < 0.52 then HOMES elseif roll < 0.86 then SHOPS else TALL
						local pool = {}
						for k, v in KINDS do if v[2] == group and not table.find(last, k) and (counts[k] or 0) < (RARE[k] or 999) and not (RARE[k] and table.find(list, k)) then table.insert(pool, k) end end
						table.sort(pool)
						local k = if (sum == 0 and open[1]) or #pool == 0 then CORNER[rng:NextInteger(1, #CORNER)] else pool[rng:NextInteger(1, #pool)]
						table.insert(list, k) table.insert(last, k)
						if #last > 3 then table.remove(last, 1) end
						sum += KINDS[k][1]
					end
					if open[2] then
						sum -= KINDS[list[#list]][1]
						repeat list[#list] = CORNER[rng:NextInteger(1, #CORNER)] until list[#list] ~= list[#list - 1]
						sum += KINDS[list[#list]][1]
					end
					local f = need / sum
					local bad = math.abs(math.log(f)) * 10
					for _, k in list do bad += (spread[k] or 0) * 0.02 / #list end
					if not score or bad < score then best, score = list, bad end
				end
				local f, at = 1, run[1]
				local sum = 0
				for _, k in best do sum += KINDS[k][1] end
				f = need / sum
				local facing = -s.inn
				for i, k in best do
					local w = KINDS[k][1] * f
					local c = s.a + s.d * (at + w / 2) + s.inn * (s.back + 25 * depth / 50)
					local cf = CFrame.lookAlong(Vector3.new(c.X, 0.1, c.Y), Vector3.new(-facing.X, 0, -facing.Y))
					local sy = rng:NextNumber(0.94, 1.14)
					local m = put(kit[k], cf, f * 0.997, sy, depth / 50)
					paint(m, k, cf.Position)
					if land.Rim then for _, p in m:GetDescendants() do if p:IsA("BasePart") then p.CastShadow = false end end end
					if open[1] and i == 1 then sideFront(m, k, cf, w, depth, sy, Vector3.new(-s.d.X, 0, -s.d.Y)) end
					if open[2] and i == #best then sideFront(m, k, cf, w, depth, sy, Vector3.new(s.d.X, 0, s.d.Y)) end
					counts[k] = (counts[k] or 0) + 1
					spread[k] = (spread[k] or 0) + 1
					total += 1
					local stoop = KINDS[k][3]
					local out = if stoop or k == "Firehouse" then 0 else 2.4
					local size = Vector3.new(w, 80, depth + out)
					local cc = cf * CFrame.new(0, 40, out / 2)
					if not land.Rim then part("Collider", cc, size, city.Colliders.Big) end
					if math.abs(s.d.X) > 0.1 and math.abs(s.d.Y) > 0.1 then wall(cc, size) end
					if stoop then part("Collider", cf * CFrame.new(-KINDS[k][1] * f * 0.27, 2.6, depth / 2 + 3.6), Vector3.new(8.4, 5.2, 7.4), city.Colliders) end
					at += w
				end
				table.insert(near, slot(run[1], run[2]))
				if math.abs(s.d.X) < 0.1 or math.abs(s.d.Y) < 0.1 then -- one long wall per row for flying props
					local c = s.a + s.d * ((run[1] + run[2]) / 2) + s.inn * (s.back + depth / 2 - 1)
					wall(CFrame.lookAlong(Vector3.new(c.X, 40, c.Y), Vector3.new(s.inn.X, 0, s.inn.Y)), Vector3.new(need, 80, depth + 2))
				end
				task.wait()
			end
		end end
		land.near = near
	end

	-- flats on top: the mall roof, and on legs over the car park and the arcade so the roofs stay drivable
	local N, S, E = CFrame.Angles(0, math.pi, 0), CFrame.identity, CFrame.Angles(0, math.pi / 2, 0)
	-- the shop floor of the model is sunk into what it stands on: nobody needs a shop door up there
	local function flat(k, x, y, z, face, w, d, sy, out)
		local cf = CFrame.new(x, y - math.min(16.5 * sy, 15.8), z) * face
		local m = put(kit[k], cf, w / KINDS[k][1] * 0.997, sy, d / 50)
		paint(m, k, cf.Position)
		if out then sideFront(m, k, cf, w, d, sy, out) end
		local size, c = Vector3.new(w, 60, d), CFrame.new(x, y + 30, z) * face
		part("Collider", c, size, city.Colliders.Big) wall(c, size)
	end
	local X = Vector3.xAxis
	-- they stop 2 studs short of the mall's inner walls: on the same line the two walls flicker through each other
	flat("TenTan", -21, 34, 446, N, 35, 36, 1.05, -X) flat("TenRed", 117, 34, 446, N, 37, 36, 1) flat("CastSage", 151, 34, 446, N, 31, 36, 0.95, X) flat("ModernBlue", 15, 34, 446, N, 36, 36, 0.9)
	flat("CastCream", -21, 34, 544.5, S, 35, 33, 1, -X) flat("Ochre", 15, 34, 544.5, S, 34, 33, 1.1) flat("TenPlum", 117, 34, 544.5, S, 37, 33, 0.9) flat("TenTan", 151, 34, 544.5, S, 31, 33, 1, X)
	local LEG, SLAB = "B9B4A8", "D8CDB8"
	local function leg(x, z, y0, y1)
		part("Collider", CFrame.new(x, (y0 + y1) / 2, z), Vector3.new(3, y1 - y0, 3), city.Colliders.Big, LEG)
		table.insert(walls, { Vector3.new(x, (y0 + y1) / 2, z), Vector3.new(3, y1 - y0, 3) })
	end
	-- an upper parking floor on legs: closed box with dark slots, flats stand on it
	local function deck(x0, z0, x1, z1, y0, y1)
		local mid, size = Vector3.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), Vector3.new(x1 - x0, y1 - y0, z1 - z0)
		CS:AddTag(part("Collider", CFrame.new(mid), size, city.Colliders.Big, SLAB), "DriveSurface") -- props bounce off its underside
		table.insert(walls, { mid, size })
		local function trim(y, h, out, hex)
			local p = part("Trim", CFrame.new(mid.X, y, mid.Z), Vector3.new(size.X + out, h, size.Z + out), root, hex)
			p.CanCollide, p.CanQuery = false, false
		end
		trim(y0 + 5, 3, 0.2, "33405A") trim(y0 + 11, 3, 0.2, "33405A") trim(y1 + 0.4, 1.2, 1.6, "F6EBD6") trim(y0 + 0.5, 1, 1, "FFC24A")
		for x = x0 + 8, x1 - 4, 10.6 do trim(y0 + 8, 9, 0.5, SLAB) local p = root:GetChildren()[#root:GetChildren()] p.Size, p.Position = Vector3.new(1.6, 9.2, size.Z + 0.6), Vector3.new(x, y0 + 8, mid.Z) end
		for zz = z0 + 8, z1 - 4, 10.6 do trim(y0 + 8, 9, 0.5, SLAB) local p = root:GetChildren()[#root:GetChildren()] p.Size, p.Position = Vector3.new(size.X + 0.6, 9.2, 1.6), Vector3.new(mid.X, y0 + 8, zz) end
	end
	deck(275, 411, 355, 501, 37, 53)
	for _, z in { 413.5, 456, 499 } do leg(277.5, z, 18, 37) leg(352.5, z, 18, 37) end
	flat("CastCream", 296.75, 53, 437, N, 36.5, 38, 0.95, -X) flat("TenPlum", 334.5, 53, 437, N, 39, 38, 1.1)
	flat("TenTan", 296.75, 53, 475, S, 36.5, 38, 1.1, -X) flat("ModernBlue", 334.5, 53, 475, S, 39, 38, 1)
	deck(430, 460, 477, 574, 40, 56)
	for _, z in { 462, 499, 547, 572 } do leg(432, z, 21, 40) leg(475, z, 21, 40) end
	flat("TenPlum", 450, 56, 480, E, 38, 38, 0.9) flat("CastSage", 450, 56, 518, E, 38, 38, 1.05) flat("ShopRecords", 450, 56, 555, E, 36, 38, 1.15)

	-- the good street: the first houses you pass out of the garage are the detailed ones ----------------
	local z = 556
	for _, n in { "NycItalianate", "NycQueenAnne", "NycSandstone", "NycBay", "NycRomanesque" } do
		local w = 30.4
		put(detailed[n], CFrame.new(641, 0.1, z - w / 2) * CFrame.Angles(0, -math.pi / 2, 0), w / 28, 1, 1).Name = n
		z -= w
	end

	-- gardens in the middle of the blocks -------------------------------------------------------------
	local green = 0
	for _, land in lands do
		if land.Rim then continue end
		local lo, hi = land[1], land[1]
		for _, p in ipairs(land) do lo, hi = lo:Min(p), hi:Max(p) end
		for x = lo.X + 12, hi.X - 12, 17 do for zz = lo.Y + 12, hi.Y - 12, 17 do
			local spot = rect(x - 8.5, zz - 8.5, x + 8.5, zz + 8.5)
			local ok = true
			for i, a in ipairs(land) do
				local e = (land[i % #land + 1] - a)
				if e.Magnitude > 4 and (V2(x, zz) - a):Dot(V2(-e.Y, e.X).Unit) < 34 then ok = false break end
			end
			if ok then for _, t in land.near do if hits(spot, t) then ok = false break end end end
			if ok then
				green += 1
				local p = part("Garden", CFrame.new(x, 0.11, zz), Vector3.new(17, 0.12, 17), root, "86BE5E")
				p.CanCollide, p.CanQuery, p.CastShadow = false, false, false
				if green % 2 == 0 then
					local t = put(SS.CityKitLite.Street[if green % 6 == 0 then "Cherry" else "Tree"], CFrame.new(x, 0.1, zz) * CFrame.Angles(0, rng:NextNumber(0, 6), 0), 1, 1, 1)
					local g = rng:NextNumber(1.1, 1.7)
					t:ScaleTo(g)
				end
			end
		end end
	end
	root.Parent = city

	-- same solid boxes for flying props
	local W = game.ReplicatedStorage.Joyride.StreetWalls
	local src = W.Source
	local at = src:find("\t-- blocks", 1, true)
	local out = { (src:sub(1, (at or src:find("\n}", 1, true) + 1) - 1):gsub("%s+$", "")), "\t-- blocks: rows, corners, flats on the roofs (Buildings3)" }
	for _, w in walls do table.insert(out, string.format("\t{ Vector3.new(%.1f, %.1f, %.1f), Vector3.new(%.1f, %.1f, %.1f) },", w[1].X, w[1].Y, w[1].Z, w[2].X, w[2].Y, w[2].Z)) end
	table.insert(out, "}\n")
	W.Source = table.concat(out, "\n")
	assert(loadstring(W.Source))
	return string.format("houses %d corners %d gardens %d walls %d", total, corners, green, #walls)
end
