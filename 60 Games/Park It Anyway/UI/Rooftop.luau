-- Lobby presentation only. MenuController owns navigation and catalog actions.
local RS = game:GetService("ReplicatedStorage").Joyride
local UI = require(RS.UIKit)
local make = UI.Make
local player = game.Players.LocalPlayer
local input = game:GetService("UserInputService")
local run = game:GetService("RunService")
local O, S, D = UDim2.fromOffset, UDim2.fromScale, UDim2.new
local mid = Vector2.new(.5,.5)
local hex = Color3.fromHex
local ink, paper, white = hex("30243e"),hex("fff7e5"),hex("ffffff")
local gold, pink, mint, sky = hex("ffc425"),hex("ff689a"),hex("46e1bc"),hex("65caff")
local Rooftop = {}

local function box(parent,pos,size,color,radius,stroke)
 local f=make("Frame",{Position=pos,Size=size,BackgroundColor3=color,BorderSizePixel=0},parent)
 UI.Round(f,radius,stroke)
 return f
end
local function text(parent,t,pos,size,pt,color,border)
 local l=UI.Text(t,pt,{Position=pos,Size=size,FontFace=UI.Title,TextColor3=color},parent)
 if border then make("UIStroke",{Color=ink,Thickness=border},l) end
 return l
end
local function wash(parent,a,b,rotation)
 return make("UIGradient",{Color=ColorSequence.new(a,b),Rotation=rotation or 90},parent)
end
local function flags(parent,side,px,y,alpha)
 for i=0,4 do
  for j=0,2 do
   if (i+j)%2==0 then
    local x=14+px*i
    local f=box(parent,D(side,side==0 and x or -x-px,.5,y+(j-1.5)*px),O(px,px),ink,0)
    f.BackgroundTransparency=alpha
   end
  end
 end
end
local function key(parent,name,pos,w,h,c,click)
 local btn=make("TextButton",{Name=name,AnchorPoint=mid,Position=pos,Size=O(w,h),Text="",BackgroundColor3=c:Lerp(ink,.32),AutoButtonColor=false},parent)
 UI.Round(btn,math.min(18,h*.34),3.5)
 local face=box(btn,O(0,0),D(1,0,1,-6),c,math.min(17,h*.32))
 face.Name="Face"
 face.Active=false
 wash(face,white,hex("ffece3"))
 local shine=box(face,O(9,4),D(1,-18,0,4),white,3)
 shine.BackgroundTransparency=.55
 UI.Press(btn,click,true)
 return face
end
local function car(p,x,y)
 local function part(a,b,w,h,c,r,o)
  return box(p,O(x+a,y+b),O(w,h),c,r,o)
 end
 for _,s in {-1,1} do
  part(18*s-5,7,10,14,ink,4)
  part(25*s-4,-7,8,7,ink,3)
 end
 part(-19,-19,38,26,ink,9)
 part(-15,-15,30,15,hex("91edff"),6)
 part(-11,-13,10,4,white,3)
 part(-25,-4,50,20,hex("ff695a"),8,3)
 for _,a in {-19,11} do part(a,1,8,7,paper,4) end
 part(-7,6,14,4,ink,3)
end
local function smoke(p,x,y)
 for i,d in {{-20,4,17,"f198ff"},{18,-7,21,"83e4ff"},{4,4,26,"c399ff"},{-10,-7,24,"fff1fd"}} do
  local u,v,r,h=d[1],d[2],d[3],d[4]
  box(p,O(x+u-r/2,y+v-r/2),O(r,r),hex(h),30,2.4)
 end
 text(p,"✦",O(x+3,y-28),O(17,19),18,gold,1.6)
end
local function play(p,title)
 for s=0,1 do flags(p,s,10,0,.78) end
 text(p,title,S(0,0),S(1,1),36,white,3)
end

local function drive(toast)
  if player:GetAttribute("Mode")~="Lobby" then return end
  local char=player.Character
  local human=char and char:FindFirstChildOfClass("Humanoid")
  local tower=workspace:FindFirstChild("ApexTower")
  local arch=tower and tower:FindFirstChild("SkyGarden") and tower.SkyGarden:FindFirstChild("Arch",true)
  if not human or not arch then toast("Walk through GO DRIFT",UI.Icons.Pin) return end
  human.Sit=false
  local dest=arch:GetPivot()*Vector3.new(0,2,-4)
  human:MoveTo(dest)
  task.delay(5,function()
   if player.Character==char and player:GetAttribute("Mode")=="Lobby" then
    toast("Walk through GO DRIFT",UI.Icons.Pin)
   end
  end)
end

function Rooftop.mount(gui,open,toast)
 local shade=make("TextButton",{Name="Shade",Size=S(1,1),Text="",Visible=false,BackgroundColor3=ink,BackgroundTransparency=.36,AutoButtonColor=false,Selectable=false},gui)
 local dock=make("Frame",{Name="Dock",BackgroundTransparency=1,AnchorPoint=Vector2.new(.5,1),Position=D(.5,0,1,-22),Size=O(476,94)},gui)
 local scale=make("UIScale",{},dock)
 local function resize()
  local v=gui.AbsoluteSize
  scale.Scale=math.min(1.14,v.X*.92/476,math.max(.72,v.Y/770))
  dock.Position=D(.5,0,1,v.Y<520 and -10 or -22)
 end
 gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(resize)
 resize()
 local garage=key(dock,"Cars",O(53,46),98,86,mint,function() open("Garage") end)
 car(garage,49,29)
 text(garage,"Cars",O(0,47),O(98,30),23,white,2)
 local go=key(dock,"Play",O(238,49),236,80,gold,function() UI.PlaySound("Tap") drive(toast) end)
 play(go,"PLAY")
 local fx=key(dock,"Effects",O(423,46),98,86,pink,function() open("Shop") end)
 smoke(fx,49,30)
 text(fx,"Effects",O(0,47),O(98,30),22,white,2)
 local info=key(gui,"Help",D(1,-46,0,44),54,56,sky,function() open("Controls") end)
 UI.Icon(UI.Icons.Info,37,{AnchorPoint=mid,Position=S(.5,.52)},info)
 local function sync(active)
  local lobby=player:GetAttribute("Mode")=="Lobby"
  dock.Visible=lobby and not active
  info.Parent.Visible=dock.Visible and input.PreferredInput~=Enum.PreferredInput.Touch
  shade.Visible=active
  gui.Rail.Visible=not lobby and not active
 end
 shade.Activated:Connect(function() open(nil) end)
 input.InputBegan:Connect(function(i,used)
  if not used and shade.Visible and i.KeyCode==Enum.KeyCode.ButtonB then open(nil) end
 end)
 input:GetPropertyChangedSignal("PreferredInput"):Connect(function() sync(shade.Visible) end)
 player:GetAttributeChangedSignal("Mode"):Connect(function() sync(shade.Visible) end)
 sync(false)
 return sync
end

function Rooftop.header(frame,name,close)
 local c=if name=="Garage" then mint elseif name=="Shop" then pink else sky
 local header=box(frame,O(0,0),D(1,0,0,66),c,20)
 box(header,O(0,40),D(1,0,0,26),c,0)
 box(header,O(0,64),D(1,0,0,3),ink,0)
 flags(header,0,13,0,.83)
 flags(header,1,13,0,.83)
 local title=if name=="Shop" then "Drift Effects" elseif name=="Garage" then "My Garage" else "Controls"
 text(header,title,S(0,0),S(1,1),37,white,3)
 local exit=key(frame,"Close",D(1,-18,0,15),50,51,hex("ff535d"),close)
 text(exit,"×",O(0,-2),S(1,1),39,white,2)
end

function Rooftop.card(card,item)
 local c=item.Smoke[1]
 local tint=if c.R>.89 and c.G>.88 then (item.Key=="Frost" and sky or hex("edbd8d")) else c
 local field=box(card,O(4,4),D(1,-8,0,80),white,13)
 wash(field,tint:Lerp(white,.55),tint,55)
 for i=1,3 do
  local bubble=box(field,O(13+i*9,55-i*9),O(10+i*4,10+i*4),white,20)
  bubble.BackgroundTransparency=.55
 end
 text(field,"✦",D(1,-40,0,8),O(26,26),26,white)
 text(field,"✦",D(1,-24,0,32),O(14,14),14,white)
end

function Rooftop.garage(body,open,toast)
 local row=make("Frame",{Name="Showcase",Size=D(1,0,0,380),BackgroundTransparency=1},body)
 local stage=box(row,O(0,2),D(1,0,0,280),white,18,2)
 wash(stage,hex("71ddff"),hex("d0ffec"))
 for _,d in {{.11,.22,32},{.22,.32,14},{.84,.27,40},{.9,.44,18},{.17,.56,22}} do
  text(stage,"✦",S(d[1],d[2]),O(d[3],d[3]),d[3],white)
 end
 local shadow=box(stage,S(.5,.86),S(.51,.11),hex("418b98"),60)
 shadow.AnchorPoint=mid
 shadow.BackgroundTransparency=.53
 local view=make("ViewportFrame",{Name="Truck",Size=S(1,1),BackgroundTransparency=1,Ambient=hex("9091a5"),LightColor=hex("e5d6c9"),LightDirection=Vector3.new(-1,-1,.5)},stage)
 local cam=make("Camera",{FieldOfView=30},view)
 view.CurrentCamera=cam
 local badge=box(stage,O(12,12),O(112,30),ink,10)
 text(badge,"Equipped",S(0,0),S(1,1),18,white)
 for i=1,3 do
  local glint=box(stage,S(.06+i*.032,.27+i*.125),O(i*10+21,6),white,5)
  glint.BackgroundTransparency=.35
  glint.Rotation=-9
 end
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
   cam.CFrame=CFrame.lookAt(center+Vector3.new(math.sin(angle)*32,7,-math.cos(angle)*32),center)
  end
  aim()
  if not game:GetService("GuiService").ReducedMotionEnabled then
   connection=run.RenderStepped:Connect(function(dt) angle+=dt*.28 aim() end)
  end
 end
 frame:GetPropertyChangedSignal("Visible"):Connect(show)
 local title=text(row,"Ice Cream Truck",O(5,298),D(.52,0,0,40),29,ink)
 title.TextXAlignment=Enum.TextXAlignment.Left
 local flavor=text(row,"",O(6,338),D(.54,0,0,24),17,UI.Muted)
 flavor.TextXAlignment=Enum.TextXAlignment.Left
 local function refresh()
  local catalog=require(RS.ShopCatalog)
  flavor.Text="Drift  /  "..(catalog.ByKey[player:GetAttribute("Smoke")] or catalog.ByKey[catalog.Default]).Name
 end
 player:GetAttributeChangedSignal("Smoke"):Connect(refresh)
 refresh()
 local go=key(row,"GoDrift",D(1,-137,0,332),250,66,gold,function()
  open(nil)
  drive(toast)
 end)
 play(go,"GO DRIFT")
 local function layout()
  local narrow=frame.Size.X.Offset<520
  local short=frame.Size.Y.Offset<425 and not narrow
  local height=if narrow then 212 elseif short then math.max(124,frame.Size.Y.Offset-194) else 280
  stage.Size=D(1,0,0,height)
  row.Size=D(1,0,0,height+(narrow and 159 or 96))
  title.Size=D(narrow and 1 or .52,0,0,40)
  flavor.Size=D(narrow and 1 or .54,0,0,24)
  title.Position=O(5,height+9)
  flavor.Position=O(6,height+49)
  go.Parent.Position=if narrow then D(.5,0,0,height+116) else D(1,-137,0,height+47)
 end
 frame:GetPropertyChangedSignal("Size"):Connect(layout)
 layout()
end
return Rooftop
