-- Snow for the title screen: little dots that fall and pile up on the buttons.
local Snow = {}
Snow.__index = Snow

local FLAKES = 150
local WIDE = 3 -- pixels, one column of a pile
local MOST = 9 -- pixels, the highest a pile gets
local START = 2.5 -- pixels that already lie there
local WHITE = Color3.fromRGB(236, 241, 248)

local function dot(parent, layer)
	local f = Instance.new("Frame")
	f.BackgroundColor3, f.BorderSizePixel, f.ZIndex, f.Parent = WHITE, 0, layer, parent
	return f
end

-- parent: covers the whole screen. ledges: the buttons snow lands on.
function Snow.new(parent, ledges)
	local self = setmetatable({ parent = parent, flakes = {}, piles = {}, time = 0 }, Snow)
	for i = 1, FLAKES do
		local near = math.random() ^ 2 -- mostly small ones, far away
		local size = math.round(2 + 3 * near)
		local f = dot(parent, 0)
		f.Size, f.BackgroundTransparency = UDim2.fromOffset(size, size), 0.65 - 0.5 * near
		local round = Instance.new("UICorner")
		round.CornerRadius, round.Parent = UDim.new(1, 0), f
		self.flakes[i] = { frame = f, x = math.random(), y = math.random(), fall = 45 + 95 * near, sway = math.random() * 6, size = size }
	end
	for _, ledge in ledges do
		local pile = { ledge = ledge, columns = {} }
		local count = ledge.Size.X.Offset // WIDE
		for i = 1, count do
			local edge = math.min(i, count + 1 - i)
			local f = dot(ledge, 5)
			f.AnchorPoint, f.Position = Vector2.new(0, 1), UDim2.fromOffset((i - 1) * WIDE, 1)
			-- lower at the ends, a bit bumpy in between
			pile.columns[i] = { frame = f, high = 0, most = math.min(MOST, edge * 1.6) * (0.75 + 0.5 * math.noise(i * 0.09, #self.piles * 7.3)) }
			self:grow(pile, i, START + math.noise(i * 0.17, #self.piles * 3.1) * 3)
		end
		table.insert(self.piles, pile)
	end
	return self
end

function Snow:grow(pile, i, amount)
	local column = pile.columns[i]
	if column then
		column.high = math.clamp(column.high + amount, 0, column.most)
		column.frame.Size = UDim2.fromOffset(WIDE, math.round(column.high) + 1)
	end
end

-- Did it land on a button? from and to: where the flake was and is, in pixels of the screen.
function Snow:land(x, from, to)
	for _, pile in self.piles do
		local at, size = pile.ledge.AbsolutePosition - self.parent.AbsolutePosition, pile.ledge.AbsoluteSize
		if x > at.X and x < at.X + size.X and from < at.Y and to >= at.Y - MOST / 2 then
			local i = math.ceil((x - at.X) / size.X * #pile.columns)
			for away = -2, 2 do
				self:grow(pile, i + away, 1.8 - 0.6 * math.abs(away))
			end
			return true
		end
	end
	return false
end

function Snow:update(dt)
	self.time += dt
	local screen = self.parent.AbsoluteSize
	for _, flake in self.flakes do
		local from = flake.y * screen.Y
		local to = from + flake.fall * dt
		flake.x = (flake.x + (12 + 22 * math.sin(self.time * 0.7 + flake.sway)) * dt / screen.X) % 1
		flake.y = to / screen.Y
		if flake.y > 1 or self:land(flake.x * screen.X, from, to) then
			flake.x, flake.y = math.random(), -0.01
		end
		flake.frame.Position = UDim2.fromScale(flake.x, flake.y)
	end
end

return Snow
