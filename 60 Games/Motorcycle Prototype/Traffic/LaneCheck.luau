-- Simulated traffic with a rider who keeps speeding up and slowing down. Returns what went wrong.
return function(M, slow, fast, x, seconds, seed)
	local copy = M:Clone() copy.Parent = game.ServerStorage
	local t = require(copy.Traffic).new(540) t.random = Random.new(seed)
	local s = { x = x, z = 0, speed = slow / 2.237, heading = 0, lean = 0, lap = 0 }
	local dt, steps = 1 / 30, seconds * 30
	local rows, crash, changes, blinks, cut, seen, sum, n, moving, lit = 0, 0, 0, 0, 0, 0, 0, 0, {}, 0
	local nearest = math.huge
	local log, lastBad = {}, false
	for i = 1, steps do
		s.speed = (slow + (fast - slow) * (0.5 - 0.5 * math.cos(i * dt * 0.35))) / 2.237
		s.z -= s.speed * dt
		local j = math.floor((s.z + 270) / 540) s.z -= j * 540 s.lap -= j
		t:update(s, CFrame.identity, 0, dt)
		local list = {}
		for _, c in t.cars do if c.lane.way == 1 and c.placed then table.insert(list, c) end end
		local bad = false
		for a, A in list do
			sum += A.speed n += 1
			if A.lit > 0 then lit += 1 end
			local was = moving[A]
			if A.move and not (was and was.move) then blinks += 1 end
			if A.to and not (was and was.to) then
				changes += 1
				if s.z - A.z > 0 and s.z - A.z < 300 then seen += 1 end
			end
			moving[A] = { move = A.move, to = A.to }
			local behind = s.z - A.z
			if A.to and math.abs(A.x - A.to.x) > 0.6 and math.abs(behind) < A.long / 2 + 8 and math.min(math.abs(s.x - A.x), math.abs(s.x - A.to.x)) < 4 then cut += 1 end
			if A.to and behind > 0 and math.abs(s.x - A.to.x) < 4 then nearest = math.min(nearest, behind / math.max(s.speed - A.speed, 0.1)) end
			for b = a + 1, #list do
				local B = list[b]
				if math.abs(A.z - B.z) < (A.long + B.long) / 2 and math.abs(A.x - B.x) < 2 then crash += 1 end
				for c = b + 1, #list do
					local C, lanes, count = list[c], {}, 0
					local function near(p, q) return math.abs(p.z - q.z) - (p.long + q.long) / 2 < 20 end
					if near(A, B) and near(B, C) and near(A, C) then
						for _, q in { A, B, C } do lanes[q.lane] = true if q.to then lanes[q.to] = true end end
						for _ in lanes do count += 1 end
						if count > 2 then
							bad = true
							if #log < 6 and not lastBad then
								local w = `t{math.floor(i * dt)} rider{math.floor(s.speed)}:`
								for _, q in { A, B, C } do w ..= string.format(" [%s x%.1f->%s z%.0f v%.0f long%.0f rest%.1f you%.0f]", q.kind, q.lane.x, q.to and q.to.x or "-", q.z, q.speed, q.long, q.rest, s.z - q.z) end
								table.insert(log, w)
							end
						end
					end
				end
			end
		end
		lastBad = bad
		if bad then rows += 1 end
		if i % 150 == 0 then task.wait() end
	end
	t:destroy() copy:Destroy()
	return string.format("%d-%d mph at x %.1f: changes/min %.1f (seen within 300 m ahead %.1f), cancelled %d, 3-wide %.2f%% of time, cars through each other %d, moved into you %d frames, closest you got to a moving car in your path %.1f s, avg %.0f mph, brake lights %.0f%%",
		slow, fast, x, changes / seconds * 60, seen / seconds * 60, blinks - changes, rows / steps * 100, crash, cut, nearest, sum / n * 2.237, lit / n * 100) .. "\n" .. table.concat(log, "\n")
end
