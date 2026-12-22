--!strict
-- Moving cars: closed lanes with rounded corners, and one small record per car that gives its
-- place at any server time. Pure maths, shared by server and clients. PedestrianController
-- uses the same lanes for sidewalks. Units: studs, seconds, studs/s.

local StreetTraffic = {}

StreetTraffic.Cruise = 24
StreetTraffic.Accel = 12
StreetTraffic.Brake = 24 -- normal stop
StreetTraffic.HardBrake = 70 -- something dropped into the lane
StreetTraffic.Gap = 7 -- bumper to bumper when stopped
StreetTraffic.Look = 60 -- how far ahead a driver checks

export type Segment = { From: number, Long: number, At: Vector3, In: Vector3, Out: Vector3?, R: number }
export type Loop = { Length: number, Segments: { Segment } }
-- Speed goes V0 -> V1 evenly over Ramp seconds from T0, then holds V1.
export type Drive = { T0: number, S0: number, V0: number, V1: number, Ramp: number }

-- Corners must turn 90 degrees. radius: rounding of every corner.
function StreetTraffic.Loop(corners: { Vector3 }, radius: number): Loop
	local segments: { Segment }, length = {}, 0
	local n = #corners
	for i, corner in corners do
		local before, after = corners[(i - 2) % n + 1], corners[i % n + 1]
		local into, out = (corner - before).Unit, (after - corner).Unit
		assert(math.abs(into:Dot(out)) < 1e-3, "corners must be square")
		local straight = (corner - before).Magnitude - 2 * radius
		assert(straight > -1e-3, "radius too big")
		table.insert(segments, { From = length, Long = straight, At = before + into * radius, In = into, Out = nil, R = 0 })
		length += straight
		table.insert(segments, { From = length, Long = radius * math.pi / 2, At = corner + (out - into) * radius, In = into, Out = out, R = radius })
		length += radius * math.pi / 2
	end
	return { Length = length, Segments = segments }
end

-- Position and unit direction at a distance along the lane (any number, it wraps).
function StreetTraffic.At(loop: Loop, s: number): (Vector3, Vector3)
	s %= loop.Length
	for i = #loop.Segments, 1, -1 do
		local g = loop.Segments[i]
		if s >= g.From then
			if not g.Out then
				return g.At + g.In * (s - g.From), g.In
			end
			local a = (s - g.From) / g.R
			local sin, cos = math.sin(a), math.cos(a)
			return g.At - g.Out * (g.R * cos) + g.In * (g.R * sin), g.In * cos + g.Out * sin
		end
	end
	return loop.Segments[1].At, loop.Segments[1].In
end

-- Base of a car, nose along the lane.
function StreetTraffic.PoseAt(loop: Loop, s: number): CFrame
	local p, d = StreetTraffic.At(loop, s)
	return CFrame.lookAlong(p, d)
end

function StreetTraffic.SpeedAt(d: Drive, t: number): number
	return if d.Ramp <= 0 then d.V1 else d.V0 + (d.V1 - d.V0) * math.clamp((t - d.T0) / d.Ramp, 0, 1)
end

function StreetTraffic.DistanceAt(d: Drive, t: number): number
	local dt = t - d.T0
	if dt < 0 then
		return d.S0 + d.V0 * dt
	elseif dt < d.Ramp then
		return d.S0 + d.V0 * dt + (d.V1 - d.V0) / d.Ramp * dt * dt / 2
	end
	return d.S0 + (d.V0 + d.V1) / 2 * d.Ramp + d.V1 * (dt - d.Ramp)
end

function StreetTraffic.VelocityAt(loop: Loop, d: Drive, t: number): Vector3
	local _, dir = StreetTraffic.At(loop, StreetTraffic.DistanceAt(d, t))
	return dir * StreetTraffic.SpeedAt(d, t)
end

function StreetTraffic.Encode(d: Drive): string
	return string.format("%.4f,%.3f,%.3f,%.3f,%.4f", d.T0, d.S0, d.V0, d.V1, d.Ramp)
end
function StreetTraffic.Decode(text: string): Drive
	local n = string.split(text, ",")
	return { T0 = tonumber(n[1]) :: number, S0 = tonumber(n[2]) :: number, V0 = tonumber(n[3]) :: number, V1 = tonumber(n[4]) :: number, Ramp = tonumber(n[5]) :: number }
end

-- New record that carries on smoothly from the old one towards another speed.
function StreetTraffic.Change(loop: Loop, d: Drive, t: number, speed: number, rate: number): Drive
	local v = StreetTraffic.SpeedAt(d, t)
	return { T0 = t, S0 = StreetTraffic.DistanceAt(d, t) % loop.Length, V0 = v, V1 = speed, Ramp = math.abs(speed - v) / rate }
end

-- The driver. gap: free road ahead, bumper to bumper. ahead: speed of whatever is there.
-- Returns a new record, or nil to carry on.
function StreetTraffic.Decide(loop: Loop, d: Drive, t: number, gap: number, ahead: number): Drive?
	local v = StreetTraffic.SpeedAt(d, t)
	local need = StreetTraffic.Gap + v * 0.25 + math.max(0, v * v - ahead * ahead) / (2 * StreetTraffic.Brake)
	if d.V1 > 0 then
		if gap >= need then
			return nil
		end
		local rate = math.clamp(v * v / (2 * math.max(gap - StreetTraffic.Gap, 0.5)), StreetTraffic.Brake, StreetTraffic.HardBrake)
		return StreetTraffic.Change(loop, d, t, 0, if ahead > 1 then StreetTraffic.Brake else rate)
	end
	if gap > need + 10 then
		return StreetTraffic.Change(loop, d, t, StreetTraffic.Cruise, StreetTraffic.Accel)
	end
	if v > 0.5 and d.Ramp > 0 and v * v / (2 * d.V0 / d.Ramp) > gap - 3 and d.V0 / d.Ramp < StreetTraffic.HardBrake - 1 and ahead < 1 then
		return StreetTraffic.Change(loop, d, t, 0, StreetTraffic.HardBrake)
	end
	return nil
end

-- Free road from a car's nose to a box, or nil when the box is not in its lane.
function StreetTraffic.GapTo(loop: Loop, s: number, size: Vector3, box: CFrame, boxSize: Vector3): number?
	for d = 0, StreetTraffic.Look, 3 do
		local p, dir = StreetTraffic.At(loop, s + d)
		local rel = box.Position - p
		local along = rel:Dot(dir)
		if math.abs(along) <= 1.6 then
			local side = Vector3.new(-dir.Z, 0, dir.X)
			local function reach(axis: Vector3): number
				return (math.abs(box.RightVector:Dot(axis)) * boxSize.X + math.abs(box.UpVector:Dot(axis)) * boxSize.Y + math.abs(box.LookVector:Dot(axis)) * boxSize.Z) / 2
			end
			if math.abs(rel:Dot(side)) < reach(side) + size.X / 2 + 0.8 then
				return d + along - size.Z / 2 - reach(dir)
			end
		end
	end
	return nil
end

local Y = 0.04
local function corners(...: number): { Vector3 }
	local n, out = { ... }, {}
	for i = 1, #n, 2 do
		table.insert(out, Vector3.new(n[i], Y, n[i + 1]))
	end
	return out
end
-- Right-hand traffic: the outer lane runs north on the avenue, the inner lane the other way.
StreetTraffic.Loops = {
	Outer = StreetTraffic.Loop(corners(578, 890, 578, 350, -118, 350, -118, 890), 24),
	Inner = StreetTraffic.Loop(corners(534, 384, 534, 856, 246, 856, 246, 384), 18),
	West = StreetTraffic.Loop(corners(210, 384, 210, 856, -80, 856, -80, 384), 18), -- round the mall and the park
} :: { [string]: Loop }

-- Run by hand in Studio: require(...).SelfTest()
function StreetTraffic.SelfTest(): string
	local T = StreetTraffic
	for name, loop in T.Loops do
		local last, lastDir = T.At(loop, 0)
		for s = 0.5, loop.Length, 0.5 do
			local p, d = T.At(loop, s)
			assert(math.abs((p - last).Magnitude - 0.5) < 0.01, name .. " jumps at " .. s)
			assert(math.abs(d.Magnitude - 1) < 1e-3 and d:Dot(lastDir) > 0.999 and (p - last).Unit:Dot(d) > 0.999, name .. " direction at " .. s)
			last, lastDir = p, d
		end
		assert((T.At(loop, loop.Length - 1e-4) - T.At(loop, 0)).Magnitude < 0.01, name .. " does not close")
	end
	-- records: distance is the integral of speed, a change is seamless, encoding survives
	local loop = T.Loops.Outer
	local rec: Drive = { T0 = 1.7e9, S0 = 10, V0 = 24, V1 = 0, Ramp = 1 }
	local sum = rec.S0
	for i = 0, 1999 do
		sum += T.SpeedAt(rec, rec.T0 + (i + 0.5) / 1000) / 1000
	end
	assert(math.abs(sum - T.DistanceAt(rec, rec.T0 + 2)) < 0.01, "ramp integral")
	local swap = T.Change(loop, rec, rec.T0 + 0.4, 24, 12)
	assert(math.abs(T.DistanceAt(swap, rec.T0 + 0.4) - T.DistanceAt(rec, rec.T0 + 0.4)) < 1e-6 and math.abs(T.SpeedAt(swap, swap.T0) - T.SpeedAt(rec, swap.T0)) < 1e-6, "change is not seamless")
	assert(math.abs(T.DistanceAt(T.Decode(T.Encode(swap)), swap.T0 + 3) - T.DistanceAt(swap, swap.T0 + 3)) < 0.02, "encode")
	-- a queue of four behind a leader that stops and goes, ten decisions a second
	local size = Vector3.new(5.6, 4.5, 12.2)
	local cars: { Drive } = {}
	for i = 1, 4 do
		cars[i] = { T0 = 0, S0 = 300 - i * 45, V0 = 24, V1 = 24, Ramp = 0 }
	end
	local closest, changes, wall = math.huge, 0, nil :: number?
	for step = 1, 1200 do
		local t = step / 10
		if step == 100 or step == 500 then
			wall = T.DistanceAt(cars[1], t) + 45
		elseif step == 300 then
			wall = nil
		end
		local ds = {}
		for i, d in cars do
			ds[i] = T.DistanceAt(d, t)
		end
		-- S0 is wrapped by Change, so compare round the lane
		for i, d in cars do
			local gap, ahead = math.huge, 0
			if i > 1 then
				gap, ahead = (ds[i - 1] - ds[i]) % loop.Length - size.Z, T.SpeedAt(cars[i - 1], t)
			elseif wall then
				gap = (wall - ds[1]) % loop.Length - size.Z / 2
			end
			closest = math.min(closest, gap)
			local new = T.Decide(loop, d, t, gap, ahead)
			if new then
				cars[i] = new
				changes += 1
			end
		end
	end
	assert(closest > T.Gap - 1, "cars got too close: " .. closest)
	assert(T.SpeedAt(cars[4], 120) == 0, "queue should be stopped")
	-- lane check: a truck across the lane 40 ahead is seen, one a lane away is not
	local p, dir = T.At(loop, 100)
	local side = Vector3.new(-dir.Z, 0, dir.X)
	local truck = Vector3.new(6.6, 2.6, 12.6)
	local seen = T.GapTo(loop, 60, size, CFrame.lookAlong(p, side), truck)
	assert(seen and math.abs(seen - (40 - 6.1 - 3.3)) < 0.1, "gap to truck")
	assert(not T.GapTo(loop, 60, size, CFrame.lookAlong(p + side * 14, dir), truck), "sees the next lane")
	return string.format("ok: outer %.0f inner %.0f closest %.1f changes %d", T.Loops.Outer.Length, T.Loops.Inner.Length, closest, changes)
end

return StreetTraffic
