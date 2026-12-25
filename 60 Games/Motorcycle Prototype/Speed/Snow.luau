-- Snow for the title screen: little dots that fall behind the buttons.
local Snow = {}
Snow.__index = Snow

local FLAKES = 150
local WHITE = Color3.fromRGB(236, 241, 248)

-- parent: covers the whole screen.
function Snow.new(parent)
	local self = setmetatable({ parent = parent, flakes = {}, time = 0 }, Snow)
	for i = 1, FLAKES do
		local near = math.random() ^ 2 -- mostly small ones, far away
		local size = math.round(2 + 3 * near)
		local f = Instance.new("Frame")
		f.BackgroundColor3, f.BorderSizePixel, f.ZIndex = WHITE, 0, 0
		f.Size, f.BackgroundTransparency = UDim2.fromOffset(size, size), 0.65 - 0.5 * near
		local round = Instance.new("UICorner")
		round.CornerRadius, round.Parent = UDim.new(1, 0), f
		f.Parent = parent
		self.flakes[i] = { frame = f, x = math.random(), y = math.random(), fall = 45 + 95 * near, sway = math.random() * 6 }
	end
	return self
end

function Snow:show(on)
	for _, flake in self.flakes do
		flake.frame.Visible = on
	end
end

function Snow:update(dt)
	self.time += dt
	local screen = self.parent.AbsoluteSize
	for _, flake in self.flakes do
		flake.x = (flake.x + (12 + 22 * math.sin(self.time * 0.7 + flake.sway)) * dt / screen.X) % 1
		flake.y += flake.fall * dt / screen.Y
		if flake.y > 1 then
			flake.x, flake.y = math.random(), -0.01
		end
		flake.frame.Position = UDim2.fromScale(flake.x, flake.y)
	end
end

return Snow
