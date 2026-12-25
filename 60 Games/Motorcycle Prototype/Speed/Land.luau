-- The land beside the road, made of Roblox terrain. Sometimes it climbs above you, sometimes it
-- drops away and you look out over it. Repeats every LOOP meters, like the road.
local Config = require(script.Parent.BikeConfig)

local Land = {}

Land.Plain = -0.55 -- m. Height of the flat ground past the hills, see HighwayTest

local S = Config.StudsPerMeter
local CELL = 4 -- studs, fixed by Roblox
local LOW, HIGH = -9, 24 -- cells, lowest and highest the land can go
local DRY, GREEN, FIELD, FOREST = Enum.Material.Ground, Enum.Material.Grass, Enum.Material.LeafyGrass, Enum.Material.Mud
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
	local away = if right then x - 23 else -33 - x -- flat up to there, that's the mowed strip HighwayTest makes
	local turn = 2 * math.pi * z / loop
	local level, wide
	if right then
		level = 0.3 + 1.6 * sin(turn + 0.7) + 1.1 * sin(2 * turn + 2.1)
		wide = 22 + 6 * sin(2 * turn + 1)
	else
		level = 0.9 + 2 * sin(turn + 3.4) + 1.2 * sin(2 * turn + 0.4)
		wide = 23 + 6 * sin(3 * turn + 2)
	end
	local side = if right then 0 else 40
	local height = -0.3
		+ level * ease(away / wide)
		- (if right then (0.9 + 0.3 * hills(x, turn, 5, loop, 61.3)) * (1 - ease((x - 20) / 4)) else 0) -- under the strip, with a ragged edge
		+ 1.3 * ease(away / 45) * hills(x, turn, 48, loop, side + 3.3)
		+ 0.12 * ease(away / 6) * hills(x, turn, 9, loop, side + 7.7)
		+ 9 * ease((away - 50) / 110) * (0.45 + 0.6 * hills(x, turn, 130, loop, side + 11.1))
	-- The last stretch sinks just under the plain, so the land never ends in a cliff.
	return height + (Land.Plain - 0.3 - height) * ease((math.abs(x) - 165) / 36)
end

-- The height the land really has at z, past the end of the hills too. reach: where the hills end.
function Land.ground(x, z, loop, reach)
	local height = Land.height(x, z, loop)
	return height + (Land.Plain - 0.3 - height) * ease((math.abs(z) - reach + 90) / 80)
end

-- Above 0 = deep woods here. More of them further from the road, with gaps to look through.
function Land.wood(x, z, loop)
	local away = if x > 0 then x - 13 else -33 - x
	if away < 20 then
		return -1
	end
	return hills(x, 2 * math.pi * z / loop, 60, loop, 31.9) + 0.75 * ease((away - 25) / 120) - 0.1
end

-- Dry like the mowed strip next to it, then green with dry patches, dead leaves under the woods, farm fields in the gaps.
local function cover(x, z, loop)
	local away = if x > 0 then x - 13 else -33 - x
	local turn = 2 * math.pi * z / loop
	if Land.wood(x, z, loop) > -0.08 then
		return FOREST
	end
	if away > 45 + 14 * hills(x, turn, 70, loop, 21.7) then
		return if hills(x, turn, 90, loop, 71.3) > 0.1 then FIELD else GREEN
	end
	local patch = hills(x, turn, 14, loop, 11.7) + 0.5 * hills(x, turn, 5, loop, 91.7)
	return if patch > 0.45 or (x > 0 and away < 14 + 6 * patch) then DRY else GREEN
end

-- Fills the terrain from z = -reach to reach, nearest first.
local turn = 0 -- goes up when the land is taken away, so a build that is still going stops
function Land.clear()
	turn += 1
	workspace.Terrain:Clear()
end

function Land.build(loop, reach, report)
	local terrain, mine = workspace.Terrain, turn
	for material, look in Config.Ground do -- never swapped while riding, that flashes white (tested)
		game:GetService("MaterialService"):SetBaseMaterialOverride(material, look.variant)
		terrain:SetMaterialColor(material, look.color)
	end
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
	for step, z0 in starts do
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
					local height = Land.ground(x, z, loop, reach)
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
			if turn ~= mine then
				return
			end
		end
		report(step / #starts)
	end
end

return Land
