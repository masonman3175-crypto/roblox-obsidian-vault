return function(M, mph, seconds)
	local copy = M:Clone() copy.Parent = game.ServerStorage
	local Traffic, Crash = require(copy.Traffic), require(copy.Crash)
	local t = Traffic.new(540) t.random = Random.new(7)
	local s = { x = 30, z = 0, speed = mph / 2.237, heading = 0, lean = 0, lap = 0 }
	local dt, steps = 1 / 30, seconds * 30
	local rows, flips, empty, longest, speeds, n, lights, stop = { [0] = 0, [10] = 0, [20] = 0, [30] = 0 }, 0, 0, 0, 0, 0, 0, 0
	local gaps = {}
	for i = 1, steps do
		s.z -= s.speed * dt
		local j = math.floor((s.z + 270) / 540) s.z -= j * 540 s.lap -= j
		t:update(s, CFrame.identity, 0, dt)
		local list, first = {}, math.huge
		for _, c in t.cars do
			if c.lane.way == 1 and c.placed then
				table.insert(list, c)
				if s.z - c.z > 0 then first = math.min(first, s.z - c.z) end
				speeds += c.speed n += 1
				if c.speed < 12 then stop += 1 end
				if (c.lit or 0) > 0 then lights += 1 end
				local on = (c.lit or 0) > 0
				if on ~= c.tested then flips += 1 c.tested = on end
			end
		end
		if first > 250 then empty += dt longest = math.max(longest, empty) else empty = 0 end
		for room in rows do
			local bad = false
			for a = 1, #list do for b = a + 1, #list do local A, B = list[a], list[b]
				if A.lane ~= B.lane and math.abs(A.z - B.z) - (A.long + B.long) / 2 < room then
					for c = b + 1, #list do local C = list[c]
						if C.lane ~= A.lane and C.lane ~= B.lane and math.abs(A.z - C.z) - (A.long + C.long) / 2 < room and math.abs(B.z - C.z) - (B.long + C.long) / 2 < room then bad = true end
					end
				end
			end end
			if bad then rows[room] += 1 end
		end
		if i % 300 == 0 then task.wait() end
	end
	local out = string.format("%d mph: 3 abreast %% of time: touching %.1f, <10m %.1f, <20m %.1f, <30m %.1f | on road %.1f avg mph %.0f under27mph %.1f%% | longest empty 250m %.1fs | lit %.1f%% flips/car/min %.1f",
		mph, rows[0] / steps * 100, rows[10] / steps * 100, rows[20] / steps * 100, rows[30] / steps * 100, n / steps, speeds / n * 2.237, stop / n * 100, longest, lights / n * 100, flips / 20 / (seconds / 60))
	-- how close to the side of a sedan before it counts, at different leans
	local car
	for _, c in t.cars do if c.kind == "Sedan" and c.lane.way == 1 then car = c end end
	for _, lean in { 0, 25, 45 } do
		local at = 0
		for off = 300, 0, -1 do
			car.z, car.x, car.placed, car.gap = 0, 0, true, 0
			local b = { x = off / 100, z = 0, speed = 90, heading = 0, lean = math.rad(lean), lap = 0, leanRate = 0, frontRate = 0 }
			if Crash.check(b, {}, { car }, dt) then at = off / 100 break end
		end
		out ..= string.format("\nlean %d: hit when the bike's middle is %.2f m from the sedan's middle", lean, at)
	end
	t:destroy() copy:Destroy()
	return out
end
