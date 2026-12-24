-- The land beside the road, made of Roblox terrain. Sometimes it climbs above you, sometimes it
-- drops away and you look out over it. Repeats every LOOP meters, like the road.
local Config = require(script.Parent.BikeConfig)

local Land = {}

Land.Plain = -0.55 -- m. Height of the flat ground past the hills, see HighwayTest

local S = Config.StudsPerMeter
local CELL = 4 -- studs, fixed by Roblox
local LOW, HIGH = -9, 24 -- cells, lowest and highest the land can go
local GRASS, GREEN, SOIL = Enum.Material.Ground, Enum.Material.LeafyGrass, Enum.Material.Mud
local sin, cos, noise = math.sin, math.cos, math.noise

local function ease(t)
	t = math.clamp(t, 0, 1)
	return t * t * (3 - 2 * t)
end

-- Smooth random hills about `size` m across, the same again after one loop.
local function hills(x, turn, size, loop, seed)
	local round = loop / (2 * math.pi * size)
	return noise(x / size + seed, cos(turn) * round + seed, sin(turn) * round) * 2
end

-- Height in meters. right: starts at x = 13. left: past the other road, x = -33.
function Land.height(x, z, loop)
	local right = x > 0
	local away = if right then x - 13 else -33 - x
	local turn = 2 * math.pi * z / loop
	local level, wide
	if right then
		level = 0.2 + 1.7 * sin(turn + 0.7) + 1.2 * sin(2 * turn + 2.1) + 0.7 * sin(3 * turn + 4)
		wide = 13 + 5 * sin(2 * turn + 1)
	else
		level = 0.9 + 2.1 * sin(turn + 3.4) + 1.3 * sin(2 * turn + 0.4) + 0.6 * sin(5 * turn)
		wide = 15 + 6 * sin(3 * turn + 2)
	end
	local side = if right then 0 else 40
	local height = -0.3
		+ level * ease(away / wide)
		+ 1.8 * ease(away / 45) * hills(x, turn, 48, loop, side + 3.3)
		+ 0.3 * ease(away / 6) * hills(x, turn, 9, loop, side + 7.7)
		+ 9 * ease((away - 50) / 110) * (0.45 + 0.6 * hills(x, turn, 130, loop, side + 11.1))
	-- The last stretch sinks just under the plain, so the land never ends in a cliff.
	return height + (Land.Plain - 0.3 - height) * ease((math.abs(x) - 165) / 36)
end

-- Farm fields further out, so it isn't one color everywhere.
local function cover(x, z, loop)
	local away = if x > 0 then x - 13 else -33 - x
	local field = hills(x, 2 * math.pi * z / loop, 70, loop, 21.7)
	if away < 34 + 14 * field then
		return GRASS
	end
	return if field > 0.25 then GREEN elseif field < -0.35 then SOIL else GRASS
end

-- Fills the terrain from z = -reach to reach, nearest first.
function Land.build(loop, reach)
	local terrain = workspace.Terrain
	-- Always a little smeared along the road: swapping it while riding flashes white (tested).
	game:GetService("MaterialService"):SetBaseMaterialOverride(GRASS, "MotoGrass2")
	terrain:SetMaterialColor(GRASS, Color3.fromRGB(180, 187, 180))
	terrain:SetMaterialColor(GREEN, Color3.fromRGB(78, 82, 56))
	terrain:SetMaterialColor(SOIL, Color3.fromRGB(74, 63, 52))
	local low, high = LOW, HIGH
	local LONG = 64
	local first, last = math.floor(-reach * S / CELL), math.ceil(reach * S / CELL)
	local starts = {}
	for z0 = first, last, LONG do
		table.insert(starts, z0)
	end
	table.sort(starts, function(a, b)
		return math.abs(a + LONG / 2) < math.abs(b + LONG / 2)
	end)
	for _, z0 in starts do
		for _, span in { { 13, 205 }, { -205, -33 } } do
			local x0, x1 = math.floor(span[1] * S / CELL), math.ceil(span[2] * S / CELL)
			local materials, amounts = {}, {}
			for i = 1, x1 - x0 do
				local x = (x0 + i - 0.5) * CELL / S
				local m, a = {}, {}
				for j = 1, high - low do
					m[j], a[j] = table.create(LONG, Enum.Material.Air), table.create(LONG, 0)
				end
				for k = 1, LONG do
					local z = (z0 + k - 0.5) * CELL / S
					local height = Land.height(x, z, loop)
					height += (Land.Plain - 0.3 - height) * ease((math.abs(z) - reach + 90) / 80)
					local top = height * S / CELL - low -- cells above the lowest
					local kind = cover(x, z, loop)
					for j = math.max(math.ceil(top) - 3, 1), math.min(math.ceil(top), high - low) do
						m[j][k], a[j][k] = kind, math.min(top - j + 1, 1)
					end
				end
				materials[i], amounts[i] = m, a
			end
			terrain:WriteVoxels(
				Region3.new(Vector3.new(x0, low, z0) * CELL, Vector3.new(x1, high, z0 + LONG) * CELL),
				CELL, materials, amounts
			)
			task.wait()
		end
	end
end

return Land
