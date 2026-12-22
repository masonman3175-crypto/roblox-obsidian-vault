--!strict
-- People strolling the sidewalks. Drawn on this client only and never part of any hit: their
-- place comes from the shared server clock, so everyone sees about the same crowd for free.
-- They step aside for trucks. Nothing here can touch, block or hurt anyone.
-- StreetPeople are plain anchored parts in classic avatar shape, no Humanoid, so a crowd stays cheap.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Joyride = ReplicatedStorage:WaitForChild("Joyride")
local StreetTraffic = require(Joyride:WaitForChild("StreetTraffic"))

local PedestrianController = {}

local GROUND = 0.16
local NEAR = 320 -- studs from the camera: people further off stand still
local SMOOTH = 130 -- studs from the camera: people further off move every 3rd frame
local CLEAR = 9 -- studs kept between a person and a truck's path
local BUCKET = 3 -- studs of sidewalk per side-step entry
-- limb: joint height, which way it swings
local LIMBS: { [string]: { number } } = { LegL = { 2, 0.6 }, LegR = { 2, -0.6 }, ArmL = { 3.5, -0.5 }, ArmR = { 3.5, 0.5 } }

-- { x0, z0, x1, z1, corner radius, people }. Thin ones are a stroll up the street and back.
local WALKS = {
	{ 336, 664, 503, 831, 3, 3 }, -- plaza edge
	{ 386, 722, 438, 774, 26, 2 }, -- round the fountain
}

-- rail piers that stand on a walking line
local PIERS: { Vector3 } = {}
local PER_PERSON = 130 -- studs of sidewalk each, on the walks round the blocks

type Walker = { Parts: { BasePart }, Rels: { CFrame }, Walk: number, Start: number, Speed: number, Push: Vector3, Side: number, Gait: number, Face: Vector3? }

function PedestrianController.Loops(): { StreetTraffic.Loop }
	local loops = {}
	for i, w in WALKS do
		local a, b, c, d = w[1], w[2], w[3], w[4]
		loops[i] = StreetTraffic.Loop({ Vector3.new(a, GROUND, b), Vector3.new(c, GROUND, b), Vector3.new(c, GROUND, d), Vector3.new(a, GROUND, d) }, w[5])
	end
	for _, walk in require(Joyride:WaitForChild("StreetLanes")).Walks do -- the sidewalk round every block
		local points = {}
		for i = 1, #walk.Points, 2 do
			table.insert(points, Vector3.new(walk.Points[i], GROUND, walk.Points[i + 1]))
		end
		table.insert(loops, StreetTraffic.Loop(points, walk.R))
	end
	return loops
end

-- The step that keeps a person CLEAR of the truck. In front of a moving truck it is always
-- sideways, so nobody runs ahead of the bumper.
function PedestrianController.Dodge(at: Vector3, truck: Vector3, velocity: Vector3): Vector3
	local flat = Vector3.new(velocity.X, 0, velocity.Z)
	local away = Vector3.new(at.X - truck.X, 0, at.Z - truck.Z)
	local dir = Vector3.xAxis
	if flat.Magnitude > 2 then
		local along = away:Dot(flat.Unit)
		if along < -CLEAR or along > CLEAR + flat.Magnitude * 0.45 then
			return Vector3.zero
		end
		away -= flat.Unit * along
		dir = Vector3.new(-flat.Z, 0, flat.X).Unit
	end
	local m = away.Magnitude
	if m >= CLEAR then
		return Vector3.zero
	end
	return (if m > 0.05 then away / m else dir) * (CLEAR - m)
end

function PedestrianController.Init()
	local people = Joyride:WaitForChild("StreetPeople")
	local folder = Instance.new("Folder")
	folder.Name = "PeopleLocal"
	folder.Parent = workspace
	local rng = Random.new(7) -- same crowd on every client
	local kinds = people:GetChildren()
	table.sort(kinds, function(a, b)
		return a.Name < b.Name
	end)
	local loops = PedestrianController.Loops()
	local walkers: { Walker } = {}
	for i, loop in loops do
		local count = if WALKS[i] then WALKS[i][6] else math.floor(loop.Length / PER_PERSON)
		for n = 1, count do
			local parts, rels = {}, {}
			for _, p in kinds[#walkers % #kinds + 1]:Clone():GetChildren() do
				table.insert(parts, p)
				table.insert(rels, p.CFrame)
				p.Parent = folder
			end
			table.insert(walkers, {
				Parts = parts, Rels = rels, Walk = i, Start = loops[i].Length * (n + rng:NextNumber(-0.3, 0.3)) / count,
				Speed = rng:NextNumber(4.5, 6.5) * (if n % 2 == 0 then -1 else 1), Push = Vector3.zero, Side = 0, Gait = n, Face = nil,
			})
		end
	end

	-- Side-steps round lamps, trees and benches, worked out from where the props stand.
	local street = workspace:WaitForChild("StreetProps")
	local steps: { { number } } = {}
	local function survey()
		local spots = {}
		for _, p in PIERS do
			table.insert(spots, { p, 4.7 })
		end
		for _, m in street:GetChildren() do
			local home = m:GetAttribute("Home")
			if typeof(home) == "CFrame" and not m:GetAttribute("Loop") and m:IsA("Model") then
				local kind = m:GetAttribute("Kind")
				table.insert(spots, { home.Position, if kind == "Bench" or kind == "Stall" then 5.5 elseif kind == "Table" or kind == "Planter" or kind == "Barrier" then 4 else 2.7 })
			end
		end
		-- sorted into 16 stud squares, so each step only looks at what is close
		local grid: { [string]: { any } } = {}
		for _, s in spots do
			for x = -1, 1 do
				for z = -1, 1 do
					local key = (s[1].X // 16 + x) .. "," .. (s[1].Z // 16 + z)
					grid[key] = grid[key] or {}
					table.insert(grid[key], s)
				end
			end
		end
		for i, loop in loops do
			local row = {}
			for b = 0, math.ceil(loop.Length / BUCKET) do
				local p, dir = StreetTraffic.At(loop, b * BUCKET)
				local side = Vector3.new(-dir.Z, 0, dir.X)
				local step = 0
				for _, s in grid[(p.X // 16) .. "," .. (p.Z // 16)] or {} do
					local rel = (s[1] - p) * Vector3.new(1, 0, 1)
					if rel.Magnitude < s[2] + 1 then
						local lateral = rel:Dot(side)
						local need = s[2] - math.abs(lateral)
						if need > math.abs(step) then
							step = if lateral > 0 then -need else need
						end
					end
				end
				row[b] = step
			end
			steps[i] = row
		end
	end
	-- shortcut: a side-stepping person may brush a wall, add wall checks if it shows
	task.spawn(function()
		while true do
			survey()
			task.wait(20) -- props stream in and out
		end
	end)

	local parts, frames = {}, {}
	local tick = 0
	RunService.PreSimulation:Connect(function(dt)
		table.clear(parts)
		table.clear(frames)
		tick += 1
		local now = workspace:GetServerTimeNow()
		local eye = workspace.CurrentCamera.CFrame.Position
		local trucks = {}
		local all = workspace:FindFirstChild("Trucks")
		for _, m in if all then all:GetChildren() else {} do
			local c = m:FindFirstChild("Chassis")
			if c and c:IsA("BasePart") and c.Position.Y < 15 then
				table.insert(trucks, c)
			end
		end
		for i, w in walkers do
			local loop = loops[w.Walk]
			local s = (w.Start + w.Speed * now) % loop.Length
			local base, dir = StreetTraffic.At(loop, s)
			local far = (base - eye).Magnitude
			if w.Face and (far > NEAR or (far > SMOOTH and (tick + i) % 3 ~= 0)) then -- everyone is placed once
				continue
			end
			local step = if far > SMOOTH then dt * 3 else dt
			local row = steps[w.Walk]
			local lane = if row then row[math.floor(s / BUCKET)] or 0 else 0
			w.Side += (lane - w.Side) * (1 - math.exp(-4 * step))
			base += Vector3.new(-dir.Z, 0, dir.X) * w.Side
			-- trucks: move away from where they are now, drift back when the way is clear
			local before = w.Push
			local away, calm = Vector3.zero, true
			for _, c in trucks do
				away += PedestrianController.Dodge(base + w.Push, c.Position, c.AssemblyLinearVelocity)
				calm = calm and PedestrianController.Dodge(base, c.Position, c.AssemblyLinearVelocity).Magnitude == 0
			end
			if away.Magnitude > 0 then
				w.Push += away * (1 - math.exp(-16 * step))
			elseif calm then
				w.Push *= math.exp(-1.6 * step)
			end
			-- feet and body follow the way they really move, a full stride is about 4.5 studs
			local move = (if w.Speed > 0 then dir else -dir) * math.abs(w.Speed) + (w.Push - before) / math.max(step, 1e-3)
			w.Gait += math.min(move.Magnitude, 14) * 1.4 * step
			local face = (w.Face or move.Unit):Lerp(if move.Magnitude > 0.5 then move.Unit else w.Face or dir, 1 - math.exp(-8 * step))
			w.Face = if face.Magnitude > 0.05 then face.Unit else dir
			local at = base + w.Push + Vector3.new(0, math.abs(math.cos(w.Gait)) * 0.12, 0)
			-- the models look along +Z
			local pose = CFrame.lookAlong(at, -w.Face :: Vector3)
			for n, p in w.Parts do
				local rel = w.Rels[n]
				local limb = LIMBS[p.Name]
				if limb then
					rel = CFrame.new(0, limb[1], 0) * CFrame.Angles(math.sin(w.Gait) * limb[2], 0, 0) * CFrame.new(0, -limb[1], 0) * rel
				end
				table.insert(parts, p)
				table.insert(frames, pose * rel)
			end
		end
		if #parts > 0 then
			workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
		end
	end)
end

return PedestrianController
