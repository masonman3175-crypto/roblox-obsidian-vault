-- Lobby navigation and vehicle preview. No catalog IDs or grants here.
local RS=game.ReplicatedStorage.Joyride
local UI=require(RS.UIKit)
local G=require(script.Parent.Glass)
local make=UI.Make
local player=game.Players.LocalPlayer
local input=game:GetService("UserInputService")
local O,S,D=UDim2.fromOffset,UDim2.fromScale,UDim2.new
local mid=Vector2.new(.5,.5)
local Roof={}
local names={Cookie="Pearl",Lemon="Yellow",Blueberry="Blue",BubbleGum="Pink",Frost="Ice",CandyCane="Red & white"}
function Roof.name(item)
 return names[item.Key] or item.Name
end

-- Route around the kiosks. The existing arch still owns the actual trip.
local trip=0
local function drive(toast)
 if player:GetAttribute("Mode")~="Lobby" then return end
 local char=player.Character
 local human=char and char:FindFirstChildOfClass("Humanoid")
 local root=char and char:FindFirstChild("HumanoidRootPart")
 local tower=workspace:FindFirstChild("ApexTower")
 local garden=tower and tower:FindFirstChild("SkyGarden")
 local arch=garden and garden:FindFirstChild("Arch",true)
 if not human or not root or not arch then toast("Walk through the arch to drive") return end
 human.Sit=false
 trip+=1
 local id=trip
 local function current()
  return id==trip and player.Character==char and human.Health>0 and player:GetAttribute("Mode")=="Lobby"
 end
 local pivot=arch:GetPivot()
 local approach=pivot*Vector3.new(0,2,7)
 local path=game:GetService("PathfindingService"):CreatePath({AgentCanJump=false,AgentRadius=2.2,WaypointSpacing=16})
 local ok=pcall(function() path:ComputeAsync(root.Position,approach) end)
 local points=if ok and path.Status==Enum.PathStatus.Success then path:GetWaypoints() else {}
 path:Destroy()
 for i,point in points do
  if not current() then return end
  if i>1 then
   human:MoveTo(point.Position)
   if not human.MoveToFinished:Wait() then
    if current() and human.MoveDirection.Magnitude<.1 then toast("Walk through the arch to drive") end
    return
   end
  end
 end
 if not current() then return end
 human:MoveTo(pivot*Vector3.new(0,2,-4))
 task.delay(4,function()
  if current() then toast("Walk through the arch to drive") end
 end)
end

function Roof.mount(gui,open,toast)
 local blur=make("BlurEffect",{Name="MenuFocus",Size=0,Enabled=false},game:GetService("Lighting"))
 local hiddenOutline
 local function restoreOutline()
  if hiddenOutline and hiddenOutline.Parent then hiddenOutline.Enabled=true end
  hiddenOutline=nil
 end
 gui.Destroying:Connect(function()
  restoreOutline()
  blur:Destroy()
 end)
 local shade=make("TextButton",{Name="Shade",Size=S(1,1),Text="",Visible=false,BackgroundColor3=G.Ink,BackgroundTransparency=.78,AutoButtonColor=false,Selectable=false},gui)
 make("Frame",{Name="TopInset",Position=D(0,0,0,-100),Size=D(1,0,0,100),BackgroundTransparency=.78,BackgroundColor3=G.Ink,BorderSizePixel=0},shade)
 local dock=make("Frame",{Name="Dock",AnchorPoint=Vector2.new(.5,1),Size=O(260,44),BackgroundTransparency=1},gui)
 local scale=make("UIScale",{},dock)
 local function resize()
  local v=gui.AbsoluteSize
  scale.Scale=math.min(1.12,v.X*.91/260,math.max(.84,v.Y/820))
  dock.Position=D(.5,0,1,v.Y<520 and -14 or -32)
 end
 gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(resize)
 resize()
 local garage=G.button(dock,"Garage","",O(64,22),O(128,44),false,function() open("Garage") end)
 G.text(garage,"Garage",18,O(12,0),S(1,1),G.Regular)
 local gl=G.line
 gl(garage,16,20,25,14,1.5) gl(garage,25,14,34,20,1.5)
 gl(garage,17,20,17,30,1.5) gl(garage,33,20,33,30,1.5)
 for i=0,2 do gl(garage,20,22+i*4,30,22+i*4,1.5) end
 G.play(dock,O(199,22),122,"Play",function() UI.PlaySound("Tap") drive(toast) end)
 local function sync(active)
  dock.Visible=player:GetAttribute("Mode")=="Lobby" and not active
  if shade.Visible~=active then
   restoreOutline()
   local outline=player.Character and player.Character:FindFirstChild("LobbyOutline")
   if active and outline and outline:IsA("Highlight") and outline.Enabled then
    hiddenOutline=outline
    outline.Enabled=false
   end
   blur.Enabled=active
   blur.Size=0
   if active then
    game:GetService("TweenService"):Create(blur,TweenInfo.new(.16),{Size=18}):Play()
   end
  end
  shade.Visible=active
 end
 shade.Activated:Connect(function() open(nil) end)
 input.InputBegan:Connect(function(i,used)
  if not used and shade.Visible and i.KeyCode==Enum.KeyCode.ButtonB then open(nil) end
 end)
 player:GetAttributeChangedSignal("Mode"):Connect(function() sync(shade.Visible) end)
 sync(false)
 return sync
end

function Roof.header(frame,name,open)
 local back=name=="Shop"
 if back then
  local b=G.button(frame,"Back","",O(39,36),O(35,35),false,function() open("Garage") end)
  G.line(b,20,10,13,17.5,1.7) G.line(b,13,17.5,20,25,1.7)
 end
 local t=G.text(frame,back and "Smoke color" or "Garage",24,O(back and 70 or 26,13),D(1,-136,0,44),G.Medium)
 t.TextXAlignment=Enum.TextXAlignment.Left
 local close=G.button(frame,"Close","",D(1,-38,0,36),O(35,35),false,function() open(nil) end)
 G.line(close,11.5,11.5,23.5,23.5,1.7) G.line(close,11.5,23.5,23.5,11.5,1.7)
end

function Roof.garage(body,open,toast)
 local row=make("Frame",{Name="Showcase",BackgroundTransparency=1},body)
 local stage=make("Frame",{BackgroundColor3=G.White,BackgroundTransparency=.925,Size=D(1,0,0,270)},row)
 UI.Round(stage,12)
 G.rim(stage,.88)
 local view=make("ViewportFrame",{Name="Truck",Size=S(1,1),BackgroundTransparency=1,Ambient=Color3.fromHex("A4A2B0"),LightColor=Color3.fromHex("E5D6C9"),LightDirection=Vector3.new(-1,-1,.5)},stage)
 local cam=make("Camera",{FieldOfView=30},view)
 view.CurrentCamera=cam
 local angle=-1.14
 local frame=body.Parent
 local connection
 local built=false
 local function show()
  if connection then connection:Disconnect() connection=nil end
  if not frame.Visible then return end
  if not built then
   local truck=require(RS.ModelFactory).BuildTruck(0)
   truck.Parent=view
   built=true
  end
  local center=Vector3.new(0,5.3,0)
  local function aim()
   cam.CFrame=CFrame.lookAt(center+Vector3.new(math.sin(angle)*33,7,-math.cos(angle)*33),center)
  end
  aim()
  if not game:GetService("GuiService").ReducedMotionEnabled then
   connection=game:GetService("RunService").RenderStepped:Connect(function(dt) angle+=dt*.18 aim() end)
  end
 end
 frame:GetPropertyChangedSignal("Visible"):Connect(show)
 local title=G.text(row,"Ice Cream Truck",24,O(5,298),D(.54,0,0,34),G.Medium)
 title.TextXAlignment=Enum.TextXAlignment.Left
 local status=G.text(row,"Current vehicle",16,O(6,337),D(.54,0,0,24),G.Regular,G.Subtle)
 status.TextXAlignment=Enum.TextXAlignment.Left
 local edit=G.button(stage,"Customize","",D(0,92,1,-30),O(142,34),false,function() open("Shop") end)
 edit.BackgroundColor3=G.Ink
 edit.BackgroundTransparency=.4
 G.text(edit,"Smoke color",16,O(9,0),S(1,1),G.Regular)
 local chip=make("Frame",{Position=O(13,9),Size=O(16,16),BackgroundColor3=G.White},edit)
 UI.Round(chip,8)
 local grad=make("UIGradient",{},chip)
 local function refresh() grad.Color=require(RS.ShopCatalog).SmokeColor(player:GetAttribute("Smoke")) end
 player:GetAttributeChangedSignal("Smoke"):Connect(refresh)
 refresh()
 local go=G.play(row,O(0,0),150,"Play",function() open(nil) drive(toast) end)
 go.Name="GoDrift"
 local function layout()
  local w,h=frame.Size.X.Offset,frame.Size.Y.Offset
  local narrow=w<520
  local height=narrow and 225 or math.clamp(h-187,115,280)
  stage.Size=D(1,0,0,height)
  row.Size=D(1,0,0,height+(narrow and 141 or 82))
  title.Position=O(6,height+12)
  status.Position=O(7,height+44)
  go.Position=narrow and D(.5,0,0,height+106) or D(1,-81,0,height+42)
 end
 frame:GetPropertyChangedSignal("Size"):Connect(layout)
 layout()
end
return Roof
