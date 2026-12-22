--!strict
-- Procedural construction of the ice cream truck and the miniature dummies.
--
-- Truck rig (forward = -Z):
--   Chassis (invisible physics collider, PrimaryPart, the only massive part)
--     Motor6D "BodyJoint"  -> Body.BodyRoot (roll pivot)  -> every body part via WeldConstraint
--     Motor6D "Hub_XX"     -> Wheels.Hub_XX (steer yaw)  -> Motor6D "Spin" -> Wheels.Wheel_XX
--   Cosmetic animation only ever writes Motor6D.Transform, composed fresh every frame from
--   the rest pose (C0/C1 never change), so nothing accumulates.

local Config = require(script.Parent.Config)

local ModelFactory = {}

local DIM = Config.Vehicle.Dimensions
local COLLIDER = DIM.ColliderSize
local CHASSIS_Y = DIM.ColliderBottom + COLLIDER.Y / 2 -- chassis center height above ground
ModelFactory.ChassisHeight = CHASSIS_Y
ModelFactory.WheelRadius = DIM.WheelDiameter / 2

local C = {
	Cream = Color3.fromRGB(255, 251, 241),
	Blue = Color3.fromRGB(103, 201, 255),
	Pink = Color3.fromRGB(255, 89, 166),
	PinkLight = Color3.fromRGB(250, 170, 195),
	White = Color3.fromRGB(250, 250, 250),
	Glass = Color3.fromRGB(40, 60, 95),
	Tire = Color3.fromRGB(38, 38, 44),
	Dark = Color3.fromRGB(55, 55, 65),
	Grille = Color3.fromRGB(70, 60, 75),
	Headlight = Color3.fromRGB(255, 240, 170),
	Orange = Color3.fromRGB(255, 150, 40),
	Red = Color3.fromRGB(255, 60, 50),
	Cone = Color3.fromRGB(222, 160, 90),
	ConeDark = Color3.fromRGB(190, 125, 65),
	ScoopCream = Color3.fromRGB(255, 240, 205),
	ScoopPink = Color3.fromRGB(244, 120, 160),
	ScoopPinkLight = Color3.fromRGB(250, 185, 205),
}
ModelFactory.Colors = C

local SPRINKLE_COLORS = {
	Color3.fromRGB(110, 180, 255),
	Color3.fromRGB(255, 205, 70),
	Color3.fromRGB(170, 130, 230),
	Color3.fromRGB(242, 110, 150),
	Color3.fromRGB(120, 220, 170),
}

-- Ground-relative position (y measured from the ground) to chassis-local CFrame.
local function G(x: number, y: number, z: number): CFrame
	return CFrame.new(x, y - CHASSIS_Y, z)
end

local function decor(parent: Instance, name: string, size: Vector3, cf: CFrame, color: Color3, props: { [string]: any }?): BasePart
	local shape = props and props.Shape
	local p: BasePart
	if shape == "Wedge" then
		p = Instance.new("WedgePart")
	else
		local part = Instance.new("Part")
		if shape then
			part.Shape = shape
		end
		p = part
	end
	p.Name = name
	p.Size = size
	p.CFrame = cf
	p.Color = color
	p.Material = Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.Massless = true
	p.CastShadow = true
	p.CollisionGroup = "VehicleDecor"
	if props then
		for k, v in props do
			if k ~= "Shape" then
				(p :: any)[k] = v
			end
		end
	end
	p.Parent = parent
	return p
end

local function weldAll(root: BasePart, container: Instance)
	for _, d in container:GetDescendants() do
		if d:IsA("BasePart") and d ~= root then
			local w = Instance.new("WeldConstraint")
			w.Part0 = root
			w.Part1 = d
			w.Parent = d
		end
	end
end

-- Cylinder whose axis points along `dir` (Part cylinders use local X as their axis).
local function axisCF(pos: Vector3, dir: Vector3): CFrame
	return CFrame.lookAt(pos, pos + dir) * CFrame.Angles(0, math.rad(90), 0)
end

local function buildBody(body: Model, rnd: Random)
	local L = DIM.BodyLength / 2 -- 6.5
	local W = DIM.BodyWidth / 2 -- 3.5
	local top = 0.9 + DIM.BodyHeight -- roof height above ground

	-- Main volumes ------------------------------------------------------------
	decor(body, "Skirt", Vector3.new(W * 2, 1.4, L * 2 - 0.4), G(0, 1.6, 0.1), C.Blue)
	-- Hollow service body. Wall sections leave true openings even without EditableMesh.
	local function panel(name: string, x: number, y: number, z: number, w: number, h: number, d: number, color: Color3)
		decor(body, name, Vector3.new(w,h,d), G(x,y,z), color)
	end
	local mint = Color3.fromRGB(122,243,211)
	local lemon = Color3.fromRGB(255,216,71)
	local tile = Color3.fromRGB(80,138,168)
	panel("ServiceBase",0,3.1,L-4.15,2*W,1.6,8.3,C.Cream)
	panel("Roof",0,(top+6.25)/2,L-4.15,2*W,top-6.25,8.3,C.Cream)
	panel("CabDivider",0,5.075,L-8.2,2*W,2.35,.2,C.Cream)
	panel("RightWall",W-.1,5.075,L-4.15,.2,2.35,7.9,C.Cream)
	panel("HatchFront",.1-W,5.075,-.7,.2,2.35,1.8,C.Cream)
	panel("HatchRear",.1-W,5.075,5.05,.2,2.35,2.5,C.Cream)
	panel("HatchTop",.1-W,6.1,2,.2,.3,3.6,C.Cream)
	panel("RearSill",0,4.175,L-.1,2*W,.55,.2,C.Cream)
	panel("DoorPost",0,5.35,L-.1,.72,1.8,.2,C.Cream)
	for _,s in {-1,1} do
		panel("Corner",s*(W+2.3)/2,5.35,L-.1,W-2.3,1.8,.2,C.Cream)
		panel("DoorPull",s*.32,3.43,L+.085,.17,.57,.18,C.Dark)
		panel("WindowTrim",s*1.33,4.45,L+.035,2.12,.10,.10,C.Glass)
		panel("WindowTrim",s*1.33,6.25,L+.035,2.12,.10,.10,C.Glass)
		for _,edge in {.36,2.30} do
			panel("WindowTrim",s*edge,5.35,L+.035,.10,1.7,.10,C.Glass)
		end
	end
	panel("GalleyFloor",0,3.925,2.34,2*W-.4,.05,7.9,tile)
	for row = 0, 5 do
		for col = 0, 3 do
			if (row + col)%2 == 0 then
				panel("Tile",-2.8+col*1.38,3.956,-.94+row*1.31,1.38,.03,1.31,mint)
			end
		end
	end
	panel("Freezer",2.65,4.24,2.64,1.3,.58,6.9,C.Pink)
	panel("Worktop",2.56,4.56,2.64,1.45,.09,6.9,C.White)
	for _,y in {4.68,5.44} do
		panel("Shelf",2.73,y,2,1.13,.09,3.92,C.White)
		for i,color in {C.Pink,lemon,mint,C.Blue,C.PinkLight} do
			local z = .52+(i-1)*.74
			decor(body,"Tub",Vector3.new(.49,.56,.56),G(2.66,y+.29,z)*CFrame.Angles(0,0,math.pi/2),color,{Shape=Enum.PartType.Cylinder})
			panel("TubLabel",2.38,y+.29,z,.04,.14,.25,C.White)
		end
	end
	panel("SoftServe",-1.4,5.05,-1,1.96,2.2,1.2,C.White)
	panel("MachineFace",-1.4,5.12,-.38,1.78,1.58,.1,C.Glass)
	panel("Tray",-1.4,4.37,-.12,1.84,.14,.73,C.Pink)
	panel("CupShelf",1.29,4.49,5.19,1.46,.13,1.21,C.White)
	for i,color in {C.Pink,C.Blue} do
		local x = .56+i*.5
		panel("Flavor",x-2.7,5.6,-.19,.32,.55,.32,color)
		panel("Tap",x-2.7,5.18,-.19,.19,.32,.21,C.White)
		local height = .38+.17*i
		decor(body,"Cup",Vector3.new(height,.39,.39),G(x,4.555+height/2,5.27)*CFrame.Angles(0,0,math.pi/2),color,{Shape=Enum.PartType.Cylinder})
		decor(body,"CupLip",Vector3.new(.075,.43,.43),G(x,4.555+height,5.27)*CFrame.Angles(0,0,math.pi/2),C.White,{Shape=Enum.PartType.Cylinder})
	end
	for i,color in {mint,C.Pink,lemon} do
		local y = if i==2 then 5.23 else 4.95
		local z = .36+i*.85
		panel("Stick",W+.055,y-.79,z,.12,.4,.16,C.Cone)
		panel("IcePop",W+.13,y,z,.27,1.25,.69,color)
		panel("Shine",W+.27,y+.28,z-.15,.045,.39,.08,C.White)
	end
	panel("Plate",0,1.44,L+.62,1.82,.51,.09,lemon)
	panel("BrakeStrip",0,top-.26,L+.11,1.62,.15,.1,C.Red)
	decor(body, "Cab", Vector3.new(W * 2, 3.5, 2.5), G(0, 4.05, -3.05), C.Cream)
	decor(body, "CabRoofWedge", Vector3.new(W * 2, top - 5.8, 2.5), G(0, (top + 5.8) / 2, -3.05), C.Cream, { Shape = "Wedge" })
	decor(body, "Hood", Vector3.new(W * 2, 1.5, 2.2), G(0, 3.05, -5.4), C.Cream)
	decor(body, "HoodBlue", Vector3.new(W * 2 + 0.02, 0.6, 2.22), G(0, 2.6, -5.4), C.Blue)
	decor(body, "Windshield", Vector3.new(W * 2 - 1, 1.75, 0.16), G(0, 4.75, -4.33), C.Glass, { Reflectance = 0.15 })
	decor(body, "WindshieldPillar", Vector3.new(0.3, 1.75, 0.18), G(0, 4.75, -4.34), C.Cream)
	for _, s in { -1, 1 } do
		decor(body, "CabWindow", Vector3.new(0.16, 1.5, 1.7), G(s * (W + 0.02), 4.8, -3.05), C.Glass, { Reflectance = 0.15 })
		decor(body, "DoorWindow", Vector3.new(0.16, 1.7, 1.1), G(s * (W + 0.02), 5.0, -1.2), C.Glass)
		decor(body, "DoorHandle", Vector3.new(0.18, 0.25, 0.45), G(s * (W + 0.05), 3.7, -1.2), C.Dark)
		-- Mirrors on short arms.
		decor(body, "MirrorArm", Vector3.new(0.6, 0.15, 0.15), G(s * (W + 0.3), 4.5, -4.1), C.Dark)
		decor(body, "Mirror", Vector3.new(0.3, 1.0, 0.65), G(s * (W + 0.65), 4.6, -4.1), C.Dark)
		-- Headlights (round), indicator and bumper caps.
		decor(body, "Headlight", Vector3.new(0.2, 1.0, 1.0), axisCF(Vector3.new(s * 2.4, 3.0 - CHASSIS_Y, -L - 0.12), Vector3.zAxis), C.Headlight, { Shape = Enum.PartType.Cylinder, Material = Enum.Material.Neon })
		decor(body, "HeadlightRim", Vector3.new(0.16, 1.25, 1.25), axisCF(Vector3.new(s * 2.4, 3.0 - CHASSIS_Y, -L - 0.06), Vector3.zAxis), C.PinkLight, { Shape = Enum.PartType.Cylinder })
		decor(body, "Indicator", Vector3.new(0.7, 0.3, 0.14), G(s * 2.4, 2.25, -L - 0.08), C.Orange, { Material = Enum.Material.Neon })
		decor(body, "BumperCap", Vector3.new(0.6, 1.0, 1.05), G(s * 2.3, 1.45, -L - 0.25), C.White)
		decor(body, "RearBumperCap", Vector3.new(0.6, 0.9, 0.95), G(s * 2.3, 1.45, L + 0.2), C.White)
		decor(body, "TailLight", Vector3.new(0.6, 0.9, 0.14), G(s * 2.9, 3.4, L + 0.08), C.Red, { Material = Enum.Material.Neon })
		decor(body, "TailIndicator", Vector3.new(0.6, 0.45, 0.14), G(s * 2.9, 2.7, L + 0.08), C.Orange, { Material = Enum.Material.Neon })

		-- Roof marker lights.
		decor(body, "Marker", Vector3.new(0.45, 0.25, 0.25), G(s * 2.9, top + 0.12, -1.6), C.Orange, { Material = Enum.Material.Neon })
		decor(body, "MarkerRear", Vector3.new(0.45, 0.25, 0.25), G(s * 2.9, top + 0.12, L - 0.4), C.Orange, { Material = Enum.Material.Neon })
		decor(body, "CabMarker", Vector3.new(0.45, 0.22, 0.22), G(s * 2.6, 5.85, -4.25), C.Orange, { Material = Enum.Material.Neon })
		-- Roof rack rails.
		decor(body, "RoofRail", Vector3.new(0.3, 0.3, 7.4), G(s * 3.0, top + 0.3, L - 4.2), C.Pink)
	end
	decor(body, "RearDoorSeam", Vector3.new(0.08, top - 2.5, 0.12), G(0, (top + 2.3) / 2, L + 0.05), C.Dark)
	decor(body, "Grille", Vector3.new(3.4, 1.2, 0.16), G(0, 3.0, -L - 0.08), C.PinkLight)
	for i = -1, 1 do
		decor(body, "GrilleSlat", Vector3.new(3.0, 0.2, 0.18), G(0, 3.0 + i * 0.32, -L - 0.12), C.Grille)
	end
	decor(body, "FrontBumper", Vector3.new(W * 2 + 0.4, 1.0, 1.0), G(0, 1.45, -L - 0.2), C.Pink)
	decor(body, "RearBumper", Vector3.new(W * 2 + 0.3, 0.85, 0.9), G(0, 1.45, L + 0.15), C.Pink)
	for _, z in { -2.2, 1.2, 4.6 } do
		decor(body, "RoofBar", Vector3.new(6.3, 0.25, 0.3), G(0, top + 0.3, z), C.Pink)
	end

	-- Wheel arches: inverted U of pink blocks above each wheel.
	for _, s in { -1, 1 } do
		panel("Sill",s*(W+.11),1.42,0,.35,.25,4.1,C.Pink)
		for _, wz in { -DIM.Wheelbase / 2, DIM.Wheelbase / 2 } do
			local x = s * (W + 0.15)
			decor(body, "WheelWell", Vector3.new(.19, 3.08, 3.08), G(s*(W+.06), ModelFactory.WheelRadius+.34, wz), C.Tire, { Shape = Enum.PartType.Cylinder })
			local R = ModelFactory.WheelRadius + 0.45
			for _, deg in { -72, -36, 0, 36, 72 } do
				-- Tangential segments on a semicircle around the wheel center.
				local a = math.rad(deg)
				decor(body, "Arch", Vector3.new(if deg%72==0 then .84 else .81, .46, 1.46), G(x, ModelFactory.WheelRadius + math.cos(a) * R, wz + math.sin(a) * R) * CFrame.Angles(a, 0, 0), C.Pink)
			end
		end
	end

	-- Serving window on the left (-X) side with striped awning and counter.
	local sx = -(W + 0.03)


	decor(body, "Counter", Vector3.new(0.9, 0.25, 3.9), G(sx - 0.4, 3.85, 2.0), C.Pink)
	local stripes = 7
	for i = 0, stripes - 1 do
		local z = 2.0 - 1.95 + (i + 0.5) * (3.9 / stripes)
		local col = if i % 2 == 0 then C.Pink else C.White
		decor(body, "Awning", Vector3.new(1.4, 0.18, 3.9 / stripes + 0.01), G(sx - 0.62, 6.25, z) * CFrame.Angles(0, 0, math.rad(28)), col)
		decor(body, "AwningScallop", Vector3.new(0.18, 0.4, 0.4), axisCF(Vector3.new(sx - 1.22, 5.9 - CHASSIS_Y, z), Vector3.xAxis), col, { Shape = Enum.PartType.Cylinder })
	end
	-- Little cones on the counter.
	for i, scoop in { C.ScoopCream, C.ScoopPink } do
		local z = 1.2 + i * 0.6
		decor(body, "MiniCone", Vector3.new(0.4, 0.55, 0.4), G(sx - 0.35, 4.25, z), C.Cone)
		decor(body, "MiniScoop", Vector3.new(0.55, 0.55, 0.55), G(sx - 0.35, 4.7, z), scoop, { Shape = Enum.PartType.Ball })
	end
	-- Menu sign with a painted cone.
	decor(body, "MenuSign", Vector3.new(0.12, 2.3, 1.3), G(sx, 4.6, 4.85), C.White)
	decor(body, "MenuBorder", Vector3.new(0.1, 2.5, 1.5), G(sx + 0.02, 4.6, 4.85), C.Pink)
	decor(body, "MenuCone", Vector3.new(0.14, 0.8, 0.4), G(sx - 0.02, 4.15, 4.85), C.Cone)
	decor(body, "MenuScoop", Vector3.new(0.6, 0.6, 0.6), G(sx + 0.1, 4.75, 4.85), C.ScoopPink, { Shape = Enum.PartType.Ball })
	decor(body, "MenuScoop2", Vector3.new(0.5, 0.5, 0.5), G(sx + 0.1, 5.2, 4.85), C.Blue, { Shape = Enum.PartType.Ball })
	-- Side step.
	decor(body, "Step", Vector3.new(0.7, 0.25, 2.4), G(sx - 0.2, 1.05, 0.0), C.White)

	-- Sprinkles on both sides.
	for _, s in { -1, 1 } do
		for i = 0, 5 do
			local z = -1.45 + (i%3)*.55
			local y = 2.72 + math.floor(i/3)*.52
			decor(body, "Sprinkle", Vector3.new(.12,.14,.41), G(s * (W + 0.05), y, z) * CFrame.Angles(rnd:NextNumber(-1.2, 1.2), 0, 0), SPRINKLE_COLORS[(i % #SPRINKLE_COLORS) + 1])
		end
	end

	-- Megaphone, front-left of the roof, pointing forward.
	decor(body, "MegaphoneMount", Vector3.new(0.3, 0.6, 0.3), G(-2.3, top + 0.4, -1.2), C.Dark)
	decor(body, "MegaphoneBody", Vector3.new(1.0, 0.6, 0.6), axisCF(Vector3.new(-2.3, top + 0.85 - CHASSIS_Y, -1.4), -Vector3.zAxis), C.Pink, { Shape = Enum.PartType.Cylinder })
	decor(body, "MegaphoneBell", Vector3.new(0.5, 1.2, 1.2), axisCF(Vector3.new(-2.3, top + 0.85 - CHASSIS_Y, -2.05), -Vector3.zAxis), C.Pink, { Shape = Enum.PartType.Cylinder })
	decor(body, "MegaphoneMouth", Vector3.new(0.1, 0.9, 0.9), axisCF(Vector3.new(-2.3, top + 0.85 - CHASSIS_Y, -2.32), -Vector3.zAxis), C.Dark, { Shape = Enum.PartType.Cylinder })

	-- Giant roof cone: scoops at the front, waffle cone tilting up toward the rear.
	local mouth = Vector3.new(0.3, top + 1.94 - CHASSIS_Y, 0.6)
	local coneDir = Vector3.new(1, 0.35, 0.3).Unit -- tip points back, up and to the right like the art
	local segments = 7
	for i = 0, segments - 1 do
		local t = i / segments
		local r = 1.50 * (1 - t) + 0.05
		local pos = mouth + coneDir * (0.28 + i * 0.56)
		decor(body, "Cone", Vector3.new(0.56, r * 2, r * 2), axisCF(pos, coneDir), if i % 2 == 0 then C.Cone else C.ConeDark, { Shape = Enum.PartType.Cylinder })
	end
	decor(body, "ConeTip", Vector3.new(0.5, 0.5, 0.5), CFrame.new(mouth + coneDir * 3.95), C.ConeDark, { Shape = Enum.PartType.Ball })
	decor(body, "ConeMount", Vector3.new(2.4, 0.77, 2.4), G(0.2, top + 0.38, 1.0), C.Pink)
	local right = coneDir:Cross(Vector3.yAxis).Unit
	local up = right:Cross(coneDir)
	local scoops: {{any}} = {
		{ right * .55 - up * .27, C.ScoopCream },
		{ -right * .55 - up * .22, C.White },
		{ up * .67, C.ScoopPink },
	}
	for _, sc in scoops do
		local p = mouth - coneDir * .69 + (sc[1] :: Vector3)
		decor(body, "Scoop", Vector3.one * 1.82, CFrame.new(p), sc[2] :: Color3, { Shape = Enum.PartType.Ball })
		for k = 1, 4 do
			local dir = Vector3.new(rnd:NextNumber(-1, 1), rnd:NextNumber(0.2, 1), rnd:NextNumber(-1, 0.3)).Unit
			if dir:Dot(coneDir) > .22 then continue end
			local sp = p + dir * .88
			decor(body, "ScoopSprinkle", Vector3.new(0.12, 0.12, 0.45), CFrame.lookAt(sp, sp + dir) * CFrame.Angles(0, 0, rnd:NextNumber(0, 3)) * CFrame.Angles(math.rad(90), 0, 0), SPRINKLE_COLORS[k])
		end
	end
end

local function buildWheel(wheels: Folder, name: string, side: number): (BasePart, BasePart)
	local R = ModelFactory.WheelRadius
	local hub = decor(wheels, "Hub_" .. name, Vector3.new(0.2, 0.2, 0.2), CFrame.new(), C.Dark, { Transparency = 1 })
	local tire = decor(wheels, "Wheel_" .. name, Vector3.new(DIM.WheelWidth, R * 2, R * 2), CFrame.new(), C.Tire, { Shape = Enum.PartType.Cylinder })
	local holder = Instance.new("Folder")
	holder.Name = "Trim_" .. name
	holder.Parent = wheels
	local ox = side * (DIM.WheelWidth / 2)
	decor(holder, "RimOuter", Vector3.new(0.14, R * 1.35, R * 1.35), CFrame.new(ox, 0, 0), C.White, { Shape = Enum.PartType.Cylinder })
	decor(holder, "Rim", Vector3.new(0.2, R * 1.1, R * 1.1), CFrame.new(ox + side * 0.02, 0, 0), C.Pink, { Shape = Enum.PartType.Cylinder })
	decor(holder, "HubCap", Vector3.new(0.26, R * 0.4, R * 0.4), CFrame.new(ox + side * 0.04, 0, 0), C.Dark, { Shape = Enum.PartType.Cylinder })
	decor(holder,"HubRing",Vector3.new(.07,R*.68,R*.68),CFrame.new(ox+side*.1,0,0),C.White,{Shape=Enum.PartType.Cylinder})
	for k = 0, 5 do
		local a = k * math.pi / 3
		decor(holder, "Lug", Vector3.new(.09,.15,.15), CFrame.new(ox+side*.14, math.cos(a)*R*.435, math.sin(a)*R*.435), C.White,{Shape=Enum.PartType.Cylinder})
	end
	-- Inner rim visible from the other side too.
	decor(holder, "RimInner", Vector3.new(0.12, R * 1.1, R * 1.1), CFrame.new(-ox, 0, 0), C.Pink, { Shape = Enum.PartType.Cylinder })
	for _, d in holder:GetChildren() do
		local w = Instance.new("WeldConstraint")
		w.Part0 = tire
		w.Part1 = d :: BasePart
		w.Parent = d
	end
	return hub, tire
end

local function motor(name: string, p0: BasePart, p1: BasePart, c0: CFrame): Motor6D
	local m = Instance.new("Motor6D")
	m.Name = name
	m.Part0 = p0
	m.Part1 = p1
	m.C0 = c0
	m.C1 = CFrame.identity
	m.Parent = p0
	return m
end

-- Builds the truck at the origin (chassis center at CHASSIS_Y). Caller pivots and parents.
function ModelFactory.BuildTruck(seed: number?): Model
	local rnd = Random.new(seed or 7)
	local model = Instance.new("Model")
	model.Name = "IceCreamTruck"

	local chassis = Instance.new("Part")
	chassis.Name = "Chassis"
	chassis.Size = COLLIDER
	chassis.CFrame = CFrame.new(0, CHASSIS_Y, 0)
	chassis.Transparency = 1
	chassis.CanCollide = true
	chassis.CanQuery = true
	chassis.CanTouch = false
	chassis.CollisionGroup = "Vehicle"
	-- Frictionless: all traction is synthesized by the arcade controller.
	chassis.CustomPhysicalProperties = PhysicalProperties.new(DIM.ChassisDensity, 0, 0, 100, 100)
	chassis.Parent = model
	model.PrimaryPart = chassis

	local rootAtt = Instance.new("Attachment")
	rootAtt.Name = "RootAttachment"
	rootAtt.Parent = chassis

	-- Body (cosmetic) ---------------------------------------------------------
	local body = Instance.new("Model")
	body.Name = "Body"
	body.Parent = model
	local pivotY = Config.Animation.Suspension.PivotHeight - CHASSIS_Y
	local bodyRoot = decor(body, "BodyRoot", Vector3.new(0.2, 0.2, 0.2), CFrame.new(0, CHASSIS_Y + pivotY, 0), C.Dark, { Transparency = 1 })
	local parts = Instance.new("Folder")
	parts.Name = "Parts"
	parts.Parent = body
	local partsModel = Instance.new("Model")
	partsModel.Name = "Shell"
	partsModel.Parent = parts
	buildBody(partsModel, rnd)
	-- buildBody works in chassis-local space; shift into world space at origin.
	for _, d in partsModel:GetDescendants() do
		if d:IsA("BasePart") then
			d.CFrame = chassis.CFrame * d.CFrame
		end
	end

	local seat = Instance.new("Seat")
	seat.Name = "DriverSeat"
	seat.Size = Vector3.new(1.6, 0.4, 1.6)
	seat.CFrame = chassis.CFrame * G(1.6, 2.6, -2.4)
	seat.Transparency = 1
	seat.CanCollide = false
	seat.CanTouch = false
	seat.CanQuery = false
	seat.Massless = true
	seat.CollisionGroup = "VehicleDecor"
	seat.Parent = body

	weldAll(bodyRoot, body)
	motor("BodyJoint", chassis, bodyRoot, CFrame.new(0, pivotY, 0))

	-- Wheels ------------------------------------------------------------------
	local wheels = Instance.new("Folder")
	wheels.Name = "Wheels"
	wheels.Parent = model
	local wy = ModelFactory.WheelRadius - CHASSIS_Y
	local hx, hz = DIM.TrackWidth / 2, DIM.Wheelbase / 2
	for _, info in { { "FL", -1, -hz }, { "FR", 1, -hz }, { "RL", -1, hz }, { "RR", 1, hz } } do
		local name, side, z = info[1] :: string, info[2] :: number, info[3] :: number
		local hub, tire = buildWheel(wheels, name, side)
		local c0 = CFrame.new(side * hx, wy, z)
		hub.CFrame = chassis.CFrame * c0
		tire.CFrame = hub.CFrame
		for _, d in (wheels:FindFirstChild("Trim_" .. name) :: Folder):GetChildren() do
			local bp = d :: BasePart
			bp.CFrame = tire.CFrame * bp.CFrame
		end
		motor("Hub_" .. name, chassis, hub, c0)
		-- Physical contact sphere (frictionless, invisible) at the wheel position.
		local contact = Instance.new("Part")
		contact.Name = "Contact_" .. name
		contact.Shape = Enum.PartType.Ball
		contact.Size = Vector3.one * DIM.WheelDiameter
		contact.CFrame = chassis.CFrame * c0
		contact.Transparency = 1
		contact.Massless = true
		contact.CanQuery = false
		contact.CanTouch = false
		contact.CollisionGroup = "Vehicle"
		contact.CustomPhysicalProperties = PhysicalProperties.new(DIM.ChassisDensity, 0, 0, 100, 100)
		contact.Parent = model
		local cw = Instance.new("WeldConstraint")
		cw.Part0 = chassis
		cw.Part1 = contact
		cw.Parent = contact
		motor("Spin", hub, tire, CFrame.identity)
		-- Ground-contact attachments for skid trails / smoke on the rear wheels.
		if name == "RL" or name == "RR" then
			for k, dx in { -0.5, 0.5 } do
				local a = Instance.new("Attachment")
				a.Name = "Ground_" .. name .. k
				a.Position = Vector3.new(side * hx + dx, -CHASSIS_Y + 0.06, z)
				a.Parent = chassis
			end
		end
	end
	-- Weld trims after their final placement.
	for _, f in wheels:GetChildren() do
		if f:IsA("Folder") then
			local tire = wheels:FindFirstChild("Wheel_" .. f.Name:sub(6)) :: BasePart
			for _, d in f:GetChildren() do
				local w = d:FindFirstChildOfClass("WeldConstraint")
				if w then
					w:Destroy()
				end
				local nw = Instance.new("WeldConstraint")
				nw.Part0 = tire
				nw.Part1 = d :: BasePart
				nw.Parent = d
			end
		end
	end

	-- Cartoon ink outline like the reference art.
	local outline = Instance.new("Highlight")
	outline.Name = "Outline"
	outline.FillTransparency = 1
	outline.OutlineColor = Color3.fromRGB(30, 25, 40)
	outline.OutlineTransparency = 0.25
	outline.DepthMode = Enum.HighlightDepthMode.Occluded
	outline.Parent = model

	return model
end

-- Dummies -------------------------------------------------------------------
local TORSO_COLORS = {
	Color3.fromRGB(255, 95, 95),
	Color3.fromRGB(80, 170, 255),
	Color3.fromRGB(90, 210, 120),
	Color3.fromRGB(255, 160, 60),
	Color3.fromRGB(180, 110, 240),
	Color3.fromRGB(255, 120, 200),
}
ModelFactory.DummyColorCount = #TORSO_COLORS

local YELLOW = Color3.fromRGB(255, 220, 80)

-- Dummy pivot sits at the feet. Hitbox is the PrimaryPart; visuals are anchored, non-colliding.
function ModelFactory.BuildDummy(colorIndex: number): Model
	local h = Config.Dummies.Height
	local s = h / 2.5
	local torsoCol = TORSO_COLORS[((colorIndex - 1) % #TORSO_COLORS) + 1]
	local legCol = torsoCol:Lerp(Color3.new(0.1, 0.1, 0.2), 0.45)
	local m = Instance.new("Model")
	m.Name = "Dummy"
	local function piece(name: string, size: Vector3, y: number, x: number, col: Color3): BasePart
		local p = Instance.new("Part")
		p.Name = name
		p.Size = size * s
		p.CFrame = CFrame.new(x * s, y * s, 0)
		p.Color = col
		p.Material = Enum.Material.SmoothPlastic
		p.TopSurface = Enum.SurfaceType.Smooth
		p.BottomSurface = Enum.SurfaceType.Smooth
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.CastShadow = true
		p.CollisionGroup = "DummyIdle"
		p.Parent = m
		return p
	end
	local hitbox = piece("Hitbox", Vector3.new(1.6, 2.5, 1.0), 1.25, 0, Color3.new(1, 0, 0))
	hitbox.Transparency = 1
	hitbox.CanQuery = true
	hitbox.CastShadow = false
	m.PrimaryPart = hitbox
	piece("LeftLeg", Vector3.new(0.42, 0.9, 0.45), 0.45, -0.23, legCol)
	piece("RightLeg", Vector3.new(0.42, 0.9, 0.45), 0.45, 0.23, legCol)
	piece("Torso", Vector3.new(0.9, 0.95, 0.48), 1.375, 0, torsoCol)
	piece("LeftArm", Vector3.new(0.4, 0.9, 0.42), 1.4, -0.66, YELLOW)
	piece("RightArm", Vector3.new(0.4, 0.9, 0.42), 1.4, 0.66, YELLOW)
	local head = piece("Head", Vector3.new(0.62, 0.62, 0.62), 2.17, 0, YELLOW)
	local face = Instance.new("Decal")
	face.Name = "Face"
	face.Texture = "rbxasset://textures/face.png"
	face.Face = Enum.NormalId.Front
	face.Parent = head
	-- With a PrimaryPart the model pivot is PrimaryPart.CFrame * PivotOffset: put it at the feet.
	hitbox.PivotOffset = CFrame.new(0, -1.25 * s, 0)
	return m
end

return ModelFactory
