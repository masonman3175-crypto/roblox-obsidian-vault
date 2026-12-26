-- What happens when you hit something. Just numbers, in meters, like BikeSim.
-- Soft hits bounce you off, hard ones end the ride. The limits are in Config.Crash.
local Config = require(script.Parent.BikeConfig)

local Crash = {}

local MPH = 2.23694
local TALL = 0.95 -- m, the bars. When you lean, they reach this far sideways.
local AGAIN = 0.35 -- s. One hit counts once, even if you keep touching.
local rad = math.rad

-- How far the bike sticks out to each side and to the front. toward: 1 = right, -1 = left, nil = upright.
local function reach(s, toward, tall)
	local c = Config.Crash
	local tip = if toward then math.max(0, -s.lean * toward) else 0
	local across, along = math.abs(math.cos(s.heading)), math.abs(math.sin(s.heading))
	local side = c.HalfWide * math.cos(tip) + math.min(TALL, tall or TALL) * math.sin(tip)
	return side * across + c.HalfLong * along, c.HalfLong * across + c.HalfWide * along
end

-- Knocks the bike away. away: 1 = to the right, -1 = to the left.
local function shove(s, away, strength)
	s.leanRate = -away * rad(30 + 70 * strength)
	s.steer, s.path = 0, 0
	s.frontRate -= 0.5 * strength
	s.speed *= 1 - 0.1 * strength
end

-- Turns until it points a little away from the thing you touch. Not in one frame, that would snap the view.
local function turnAway(s, away, extra, dt)
	if math.sin(s.heading) * away <= 0 then -- a positive heading goes left, so above 0 = pointing into it
		return
	end
	local along = if math.cos(s.heading) >= 0 then 0 else math.pi -- whichever way you were going
	local off = (s.heading - along + math.pi) % (2 * math.pi) - math.pi
	local nose = math.abs(off) > rad(35)
	local turn = if nose then rad(90) * dt else math.min(math.abs(off) + rad(extra), rad(300) * dt)
	s.heading -= math.sign(off) * turn
	s.speed *= if nose then math.exp(-12 * dt) else math.cos(turn) -- nose first stops you
end

local function walls(s, sides, dt)
	local c = Config.Crash
	for _, wall in sides do
		local out = reach(s, -wall.away, wall.tall)
		local deep = (wall.x + out * wall.away - s.x) * wall.away
		if deep <= 0 then
			continue
		end
		s.x += deep * wall.away
		if wall.soft and s.speed > 25 then
			s.speed *= math.exp(-c.SoftDrag * dt)
		end
		local into = math.max(0, math.sin(s.heading) * wall.away * s.speed) * MPH
		if not wall.soft and into > (if s.speed * MPH > c.ClipMph then c.WallMphFast else c.WallMph) then
			return "dead", 1, wall.away
		end
		local strength = math.clamp(into / c.WallMph, 0, 1)
		turnAway(s, wall.away, 0.5 + 2 * strength, dt)
		if s.lean * wall.away > 0 then -- leaning into it: stand the bike up
			s.leanRate = -wall.away * math.max(rad(40), math.abs(s.leanRate))
			s.steer, s.path = 0, 0
		end
		if (s.touched or 0) <= 0 and into > 1.5 then
			s.touched = AGAIN
			shove(s, wall.away, strength)
			if wall.soft then
				s.speed *= 1 - c.SoftSlow * strength
			end
			return "wall", strength, wall.away
		end
		s.touched = math.max(s.touched or 0, 0.1)
	end
	return nil
end

-- open: nothing stands between you and the cars coming at you, so those count too
local function cars(s, list, dt, open)
	local c = Config.Crash
	local mine = s.speed * math.cos(s.heading)
	local kind, strength, away
	for _, car in list do
		if not car.placed or car.lane.way == -1 and not open then -- the other side is behind the wall
			continue
		end
		local theirs = car.speed * car.lane.way -- below 0 = coming at you
		-- Above 0 = the car is ahead. Cars move after you do, so this looks at where it will be.
		local gap = s.z - (car.z - theirs * dt)
		local before = car.gap or gap
		if math.abs(gap - before) > 30 then
			before = gap
		end
		car.gap = gap
		local dir = if s.x >= car.x then 1 else -1
		local out, long = reach(s, -dir, c.LeanReach)
		out, long = out - c.Forgive, long - c.ForgiveLong
		local deep = car.wide / 2 + out - math.abs(s.x - car.x)
		local touch = car.half + long
		if deep <= 0 or math.min(gap, before) >= touch or math.max(gap, before) <= -touch then
			continue
		end
		if math.abs(before) < touch - 0.05 or deep < c.Clip then
			-- Side by side, or just a corner
			if math.max(s.speed, math.abs(mine - theirs)) * MPH > c.ClipMph then
				return "dead", 1, dir
			end
			s.x += dir * math.min(deep, 5 * dt) -- pushed out, not teleported
			turnAway(s, dir, 1.5, dt)
			if (s.touched or 0) <= 0 then
				s.touched = AGAIN
				strength = math.clamp(math.max(s.speed, math.abs(mine - theirs)) * MPH / c.ClipMph, 0.15, 1)
				shove(s, dir, strength)
				kind, away = "car", dir
			end
		else
			-- Straight into the back of it, or it runs into you
			local closing = math.abs(mine - theirs)
			if closing * MPH > c.SquareMph then
				return "dead", 1, dir
			end
			local behind = before > 0
			s.z = car.z - theirs * dt + (touch + 0.02) * (if behind then 1 else -1)
			car.gap = s.z - (car.z - theirs * dt)
			s.speed = if math.cos(s.heading) > 0.5 then math.max(0, theirs + (if behind then -1 - closing * 0.25 else 1)) else 0
			if (s.touched or 0) <= 0 and closing > 0.7 then
				s.touched = AGAIN
				strength = math.clamp(closing * MPH / c.SquareMph, 0.1, 1)
				s.frontRate -= 0.8 * strength
				kind, away = "car", 0
			end
		end
	end
	return kind, strength, away
end

-- Call after every physics step, before the road jumps back. Returns nothing, or
-- what you hit ("wall", "car" or "dead"), how hard (0 to 1), and which way it pushes you.
function Crash.check(s, sides, list, dt, open)
	s.touched = math.max(0, (s.touched or 0) - dt)
	local kind, strength, away = cars(s, list, dt, open)
	if kind == "dead" then
		return kind, strength, away
	end
	local hit, hard, side = walls(s, sides, dt)
	if hit then
		return hit, hard, side
	end
	return kind, strength, away
end

return Crash
