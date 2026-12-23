-- Checks SpeedBlur without playing. Run in Studio's Edit mode (command bar or execute_luau).
-- Works on copies and removes them. Fails with a message if something is off.
-- Before SpeedBlur is installed, put the text of SpeedBlur.luau in shared.SBSrc first.
local Moto = game.ReplicatedStorage.Moto
local box = Instance.new("Folder")
Moto.BikeConfig:Clone().Parent = box
local copy = Moto.SpeedBlur:Clone()
if shared.SBSrc then
	copy.Source = shared.SBSrc
end
copy.Parent = box
local Config = require(box.BikeConfig)
local blur = require(copy).new()

local MPH, M = 0.44704, 0.28
local EYE, PITCH, FOV, PIXELS = 1.27, math.rad(19), math.rad(72), 1080
local out = {}
local function say(...)
	table.insert(out, string.format(...))
end
local function near(a, b, what)
	assert(math.abs(a - b) < 0.011, `{what}: got {a}, wanted {b}`)
end
local function length(item)
	return (item.a.WorldPosition - item.b.WorldPosition).Magnitude * M
end
-- Average brightness of a strip, fade included.
local function light(item)
	local keys, sum = item.beam.Transparency.Keypoints, 0
	for i = 2, #keys do
		sum += (keys[i].Time - keys[i - 1].Time) * (2 - keys[i].Value - keys[i - 1].Value) / 2
	end
	return sum
end
-- Where a spot on the road lands on a 1080p screen. x: m to the side, z: m ahead.
local function screen(x, z)
	local depth = z * math.cos(PITCH) + EYE * math.sin(PITCH)
	local down = EYE * math.cos(PITCH) - z * math.sin(PITCH)
	local scale = PIXELS / 2 / math.tan(FOV / 2) / depth
	return Vector2.new(x * scale, down * scale)
end
-- Pixels a spot moves while the shutter is open.
local function pixels(x, z, smear)
	return (screen(x, z - smear / 2) - screen(x, z + smear / 2)).Magnitude
end

local ok, problem = pcall(function()
	for _, shutter in { 1 / 240, 1 / 120, 1 / 60 } do
		Config.Blur.Shutter = shutter
		say("Shutter 1/%d: mph | dash spread m | dash length m | gap m | px at 4 m | px at 40 m | px at 100 m | post beside: length m, light", math.round(1 / shutter))
		for _, mph in { 21, 114, 185, 257, 315 } do
			local speed = mph * MPH
			local smear = speed * shutter
			-- Second update puts a post right beside the rider.
			local row = blur.posts[1].middle.Z
			blur:update({ x = 1.75, z = 0, heading = 0, speed = speed })
			local postZ = blur.postHolder.Position.Z * M
			blur:update({ x = 1.75, z = (row + postZ) % 28, heading = 0, speed = speed })
			local dash = blur.dashes[1]
			near(length(dash), 4 + smear, "dash length")
			near(light(dash) * length(dash), 4, "dash keeps its light")
			assert(length(dash) < 14, "dashes merged into one line")
			local beside, bz = nil, math.huge
			for _, post in blur.posts do
				local away = math.abs(post.strips[0.47].a.WorldPosition.Z * M - (row + postZ) % 28)
				if away < bz then
					beside, bz = post.strips[0.47], away
				end
			end
			near(length(beside), 0.12 + smear, "post beside")
			near(light(beside) * length(beside), 0.12, "post keeps its light")
			say("%d | %.2f | %.2f | %.2f | %.0f | %.1f | %.1f | %.2f, %.0f%%", mph, smear, length(dash), 14 - length(dash),
				pixels(1.75, 4, smear), pixels(1.75, 40, smear), pixels(1.75, 100, smear), length(beside), light(beside) * 100)
		end
	end

	-- Crossing the lanes: wider and fainter, still along the lane.
	local h = math.rad(10)
	blur:update({ x = 1.75, z = 0, heading = h, speed = 100 })
	near(blur.dashes[1].beam.Width0 * M, 0.12 + 100 / 60 * math.sin(h), "dash width when crossing")
	-- A Beam is wide along its attachment's Y: up for posts, level for dashes.
	assert(blur.posts[1].strips[0.47].a.WorldCFrame.UpVector.Y > 0.99, "post streak is lying flat")
	assert(math.abs(blur.dashes[1].a.WorldCFrame.UpVector.Y) < 0.01, "dash is standing on its edge")
	-- Sitting exactly on a post must not break anything (a bad number is never equal to itself).
	local spot = blur.posts[1].strips[0.47]
	blur:update({ x = -13, z = blur.posts[1].middle.Z + blur.postHolder.Position.Z * M, heading = 0, speed = 0 })
	assert(length(spot) == length(spot), "bad number on top of a post")
	-- B key: everything sharp again.
	blur.on = false
	blur:update({ x = 1.75, z = 0, heading = 0, speed = 140 })
	near(length(blur.dashes[1]), 4, "blur off")

	-- Cost of the script part, worst case: speed and heading change every frame.
	blur.on = true
	local start = os.clock()
	for i = 1, 300 do
		blur:update({ x = 1.75, z = i % 280, heading = i * 0.001, speed = 60 + i * 0.25 })
	end
	local cost = (os.clock() - start) / 300 * 1000
	local count = {}
	for _, d in blur.folder:GetDescendants() do
		count[d.ClassName] = (count[d.ClassName] or 0) + 1
	end
	say("Script cost %.3f ms a frame. Parts %d, Beams %d, Attachments %d, triangles about %d", cost,
		count.Part, count.Beam, count.Attachment, count.Beam * blur.dashes[1].beam.Segments * 2)
end)
blur:destroy()
box:Destroy()
return if ok then "PASS\n" .. table.concat(out, "\n") else `FAIL {problem}\n` .. table.concat(out, "\n")
