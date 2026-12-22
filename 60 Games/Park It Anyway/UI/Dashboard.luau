-- Client artwork for Park It Anyway. Only the needle and crossed increments change at speed.
local kit = require(game.ReplicatedStorage.Joyride.UIKit)
local input = game:GetService("UserInputService")
local make = kit.Make
local off, ud = UDim2.fromOffset, UDim2.new
local center = Vector2.new(.5,.5)
local G = require(script.Parent.Glass)
local ink,white = G.Ink,G.White
local bold = G.Regular
local Dash = {}

local function panel(parent,name,x,y,w,h,c,r,rot)
 local f = make("Frame",{Name=name,Position=off(x,y),Size=off(w,h),AnchorPoint=center,BorderSizePixel=0,BackgroundColor3=c or ink,BackgroundTransparency=c and 0 or 1,Rotation=rot or 0},parent)
 if r then kit.Round(f,r) end
 return f
end
local function edge(f,c,w,alpha)
 return make("UIStroke",{Color=c,Thickness=w,Transparency=alpha or 0,ApplyStrokeMode=Enum.ApplyStrokeMode.Border},f)
end
local function label(f,t,x,y,w,h,size,color,font)
 return kit.Text(t,size,{Name=t=="" and "Value" or t,FontFace=font or bold,TextColor3=color,Position=off(x,y),AnchorPoint=center,Size=off(w,h)},f)
end
local function disc(f,x,y,d,c)
 return panel(f,"Disc",x,y,d,d,c,d/2)
end
local function stroke(f,x1,y1,x2,y2,t,c)
 local dx,dy=x2-x1,y2-y1
 return panel(f,"Line",(x1+x2)/2,(y1+y2)/2,math.sqrt(dx*dx+dy*dy)+.9,t,c,t/2,math.deg(math.atan2(dy,dx)))
end
local function dialPosition(i,r)
 local a=math.rad(-124+i*248/60)
 return 106+math.sin(a)*r,106-math.cos(a)*r
end

function Dash.new(gui,maximum)
 local root=panel(gui,"Speedometer",0,0,212,212)
 root.AnchorPoint=Vector2.one
 local scale=make("UIScale",{},root)
 local function fit()
  local v=gui.AbsoluteSize
  scale.Scale=math.clamp(math.min(v.X/1080,v.Y/775),.63,1.18)
  root.Position=ud(1,-math.min(28,v.X*.021),1,-math.min(26,v.Y*.035))
 end
 fit()
 gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
 G.surface(root,106,.74)
 local range=math.max(60,math.ceil(maximum/30)*30)
 local ticks={}
 for i=0,60 do
  local major=i%10==0
  local x,y=dialPosition(i,major and 87 or 91)
  local tick=panel(root,"Index",x,y,major and 2.3 or 1.65,major and 15 or 7,white,1,-124+i*248/60)
  tick.BackgroundTransparency=major and .23 or .64
  ticks[i]=tick
  if major then
   x,y=dialPosition(i,68)
   label(root,tostring(range*i/60),x,y,34,18,14,white,G.Regular)
  end
 end
 local rotor=panel(root,"Pointer",106,106,200,200)
 local hand=panel(rotor,"Needle",100,12,4,24,white,2)
 edge(hand,ink,1,.64)
 local value=label(root,"0",106,99,154,72,64,white,G.Light)
 value.Name="MPHValue"
 label(root,"MPH",106,137,74,19,14,G.Subtle,G.Medium)
 local status=panel(root,"State",106,175,62,25,white,14)
 status.BackgroundTransparency=.86
 local gear=label(status,"D",31,12,62,22,14,white,G.Medium)
 local previous=-1
 local smooth=0
 local last=""
 local function update(dt,speed,drifting)
  local target=math.abs(speed)
  smooth+=(target-smooth)*(1-math.exp(-18*dt))
  local part=math.clamp(smooth/range,0,1)
  rotor.Rotation=248*part-124
  local current=math.floor(part*60)
  if current~=previous then
   for i=math.min(previous,current)+1,math.max(previous,current) do
    ticks[i].BackgroundTransparency=i<=current and 0 or (i%10==0 and .23 or .64)
   end
   previous=current
  end
  local n=tostring(math.round(target))
  if value.Text~=n then value.Text=n end
  local mode=if drifting then "Drift" elseif speed < -1 then "R" elseif target<.5 then "N" else "D"
  if last~=mode then
   last=mode
   gear.Text=mode
   status.BackgroundTransparency=drifting and .04 or .86
   gear.TextColor3=drifting and ink or white
  end
 end
 update(0,0,false)
 return update
end

function Dash.score(sc)
 local base=panel(sc,"ScorePlate",91,23,146,46)
 G.surface(base,24)
 label(base,"Score",37,23,50,22,16,G.Subtle,G.Regular)
 local value=label(base,"0",98,23,70,31,24,white,G.Medium)
 value.TextScaled=true
 make("UITextSizeConstraint",{MaxTextSize=24},value)
 return value
end


-- Original line icons at 40x40, independent of uploaded images.
local function draw(icon,f)
 local function line(x,y,a,b) stroke(f,x,y,a,b,2.2,white) end
 if icon=="Drive" then
  edge(disc(f,20,20,31,nil),white,2.3)
  disc(f,20,20,10,white)
  line(5,16,20,20) line(20,20,35,16) line(20,21,20,35)
 elseif icon=="Drift" then
  local body=panel(f,"Car",22,13,32,19,nil,nil,12)
  edge(panel(body,"Cab",16,7,18,10,nil,4),white,2)
  panel(body,"Boot",16,14,29,11,white,4)
  for _,x in {7,25} do
   disc(body,x,14,4,ink)
   panel(body,"Tire",x,20,5,4,white,2)
  end
  for _,x in {5,21} do
   line(x+5,25,x,29) line(x,29,x+5,33) line(x+5,33,x,37)
  end
 elseif icon=="Reset" then
  for i=0,17 do
   local a,b=math.rad(-145+i*18),math.rad(-127+i*18)
   line(20+14*math.cos(a),20+14*math.sin(a),20+14*math.cos(b),20+14*math.sin(b))
  end
  line(7,3,7,13) line(7,13,18,13)
 else
  line(3,19,20,5) line(20,5,37,19)
  line(8,16,8,34) line(8,34,32,34) line(32,34,32,16)
  for y=23,29,6 do line(14,y,26,y) end
 end
end

function Dash.strip(gui,row,roof,reset,lot)
 local touch=false
 local scale=make("UIScale",{},row)
 local plate=panel(row,"Commands",216,44,432,88)
 G.surface(plate,27,.76)
 local widgets={}
 for i,data in {{"Drive","WASD",130},{"Drift","SPACE",110},{"Reset","R",96},{"Roof","H",96}} do
  local name,key,w=data[1],data[2],data[3]
  local x=({65,185,288,384})[i]
  local active=name=="Roof" or name=="Reset"
  local tile=make(active and "TextButton" or "Frame",{Name=name,Position=off(x,44),Size=off(w-4,86),AnchorPoint=center,BackgroundTransparency=1},row)
  if active then
   tile.Text=""
   G.bind(tile,name=="Roof" and roof or reset)
  end
  if i>1 then
   panel(plate,"Divider",x-w/2,44,1,36,white).BackgroundTransparency=.75
  end
  local art=panel(tile,"Icon",w/2-2,19,40,40)
  make("UIScale",{Scale=.68},art)
  draw(name,art)
  local caption=label(tile,name,w/2-2,43,w-6,18,15,white)
  local accent=panel(tile,"Indicator",w/2-2,0,26,2,white,2)
  accent.Visible=false
  local keys={}
  local letters=i==1 and {"W","A","S","D"} or {key}
  for j,letter in letters do
   local size=i==1 and 22 or (i==2 and 68 or 32)
   local xKey=w/2-2+(j-(#letters+1)*.5)*26
   local cap=panel(tile,"Key",xKey,68,size,22,white,6)
   cap.BackgroundTransparency=.91
   edge(cap,white,1,.72)
   label(cap,letter,size/2,11,size,22,14,white,G.Medium)
   keys[j]=cap
  end
  widgets[i]={tile=tile,keys=keys,caption=caption,accent=accent,art=art}
 end
 local test=G.button(row,"TestLot","Test lot",off(96,-30),off(114,40),false,lot)
 test.BackgroundColor3=ink test.BackgroundTransparency=.18
 local function place()
  local v=gui.AbsoluteSize
  touch=input.PreferredInput==Enum.PreferredInput.Touch
  local dial=math.clamp(math.min(v.X/1080,v.Y/775),.63,1.18)*212
  local available=v.X-dial-57
  local narrow=available<(touch and 172 or 310)
  local width=touch and 192 or 432
  row.Size=off(width,touch and 64 or 88)
  scale.Scale=math.min(math.clamp(v.Y/850,.72,1.02), (narrow and v.X-24 or available)/width)
  row.AnchorPoint=Vector2.new(.5,1)
  row.Position=ud(0,narrow and v.X*.5 or math.min(v.X*.5,available-width*scale.Scale*.5+15),1,narrow and -dial-32 or -22)
  plate.Position=off(width/2,touch and 32 or 44)
  plate.Size=row.Size
  for _,child in plate:GetChildren() do
   if child.Name=="Divider" then child.Visible=not touch end
  end
  for i,w in widgets do
   w.tile.Visible=not touch or i>=3
   if i>=3 then
    w.tile.Position=off((i-3)*96+(touch and 48 or 288),touch and 32 or 44)
    w.tile.Size=off(92,touch and 62 or 86)
   end
   for _,k in w.keys do k.Visible=not touch end
  end
  test.Visible=touch and game:GetService("RunService"):IsStudio()
  test.Position=off(96,-30)
 end
 gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(place)
 input:GetPropertyChangedSignal("PreferredInput"):Connect(place)
 place()
 local held={}
 local focused=true
 local function update()
  if touch then return end
  local function down(key) return focused and input:IsKeyDown(key) and input:GetFocusedTextBox()==nil end
  local k=Enum.KeyCode
  local flags={down(k.W) or down(k.Up),down(k.A) or down(k.Left),down(k.S) or down(k.Down),down(k.D) or down(k.Right),down(k.Space) or down(k.LeftShift),down(k.R),down(k.H)}
  for i,value in flags do
   if value~=held[i] then
    held[i]=value
    local w=widgets[math.max(1,i-3)]
    local cap=w.keys[i<=4 and i or 1]
    cap.BackgroundTransparency=value and .04 or .91
    cap:FindFirstChildOfClass("TextLabel").TextColor3=value and ink or white
    local on=value
    if i<=4 then
     on=flags[1] or flags[2] or flags[3] or flags[4]
     w.art.Rotation=(flags[2] and -32 or 0)+(flags[4] and 32 or 0)
    end
    w.accent.Visible=on
    w.caption.FontFace=on and G.Medium or G.Regular
   end
  end
 end
 input.InputBegan:Connect(update)
 input.InputEnded:Connect(function() task.defer(update) end)
 input.WindowFocusReleased:Connect(function() focused=false update() end)
 input.WindowFocused:Connect(function() focused=true update() end)
 input.TextBoxFocused:Connect(function() task.defer(update) end)
 row:GetPropertyChangedSignal("Visible"):Connect(update)
end
return Dash
