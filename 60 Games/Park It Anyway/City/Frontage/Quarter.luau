-- Studio edit command, made for the existing Apex intersection
assert(game.PlaceId==106330967670341 and not game:GetService("RunService"):IsRunning())
local tower=workspace.ApexTower
local ss=game.ServerStorage
local archive=ss:FindFirstChild("BeforeStationQuarter") or Instance.new("Folder")
archive.Name="BeforeStationQuarter"
local root=Instance.new("Model")
root.Name="StationQuarter"
local function group(name)
 local g=Instance.new("Model")
 g.Name=name
 g.Parent=root
 return g
end
local g,frame=group("Sidewalks"),CFrame.identity
local V,C,R=Vector3.new,CFrame.new,CFrame.Angles
local ink,cream,brass,lit,wood,glass="253342","ffe6ba","d39043","ffcc76","985237","74b9cb"
local function b(name,x,y,z,w,h,d,color,rot,mat,solid)
 local p=Instance.new("Part")
 p.Name=name
 p.Size=V(w,h,d)
 p.CFrame=frame*C(x,y,z)*(rot or CFrame.identity)
 p.Anchored=true
 p.CanCollide=solid==true
 p.CanTouch=false
 p.CanQuery=p.CanCollide
 p.Material=mat or Enum.Material.SmoothPlastic
 p.Color=Color3.fromHex(color)
 p.CastShadow=w*h*d>4
 p.Parent=g
 return p
end
local function round(name,x,y,z,w,h,d,col)
 local p=b(name,x,y,z,w,h,d,col)
 local mesh=Instance.new('SpecialMesh') mesh.MeshType=Enum.MeshType.Sphere mesh.Parent=p
 return p
end
local function pipe(x,y,z,r,h,col)
 local p=b("Post",x,y,z,h,r,r,col,R(0,0,math.pi/2))
 p.Shape=Enum.PartType.Cylinder
 return p
end
local function sign(name,x,y,z,w,h,col,fg,font,rot)
 local p=b("Enamel",x,y,z,w,h,.38,col,rot)
 local ui=Instance.new("SurfaceGui")
 ui.Face=Enum.NormalId.Back
 ui.CanvasSize=Vector2.new(w*36,h*36)
 ui.LightInfluence=.18
 ui.Parent=p
 local l=Instance.new("TextLabel")
 l.Size=UDim2.fromScale(.94,.84)
 l.Position=UDim2.fromScale(.03,.08)
 l.BackgroundTransparency=1
 l.Font=font or Enum.Font.GothamBold
 l.Text=name
 l.TextScaled=true
 l.TextColor3=Color3.fromHex(fg)
 l.Parent=ui
 return p
end
local neon=Enum.Material.Neon
local function lamp(x,y,z)
 pipe(x,(y+12)/2,z,.13,12-y,ink)
 local shade=pipe(x,y,z,1.65,.69,lit)
 shade.Material=neon
 pipe(x,y+.48,z,2,.32,ink)
 local l=Instance.new("PointLight")
 l.Color=Color3.fromHex("ffbc79")
 l.Brightness=3
 l.Range=18
 l.Parent=shade
end
local rng=Random.new(120)
local source=archive:FindFirstChild("Corner") or tower.Corner
for _,v in source:GetChildren() do
 if v.Name=="Sidewalk" or v.Name=="Curb" then v:Clone().Parent=g end
end
local palette={"35485a","547089","f7bc78","304054","7290a2","415875"}
local function upper(width,floors,wall,trim,kind,escape)
 local top=16+floors*10
 local count=math.floor(width/9)
 local step=width/count
 for j=1,count do
  local x=(j-(count+1)/2)*step
  local w=step*(kind==3 and .75 or .57)
  for i=1,floors do
   local y=11+10*i
   local col=palette[rng:NextInteger(1,6)]
   b("Reveal",x,y,.14,w+.68,7,.4,ink)
   b("Sash",x,y,.4,w,6.35,.2,col,nil,col=="f7bc78" and neon or nil)
   b("Rail",x,y+.86,.57,w,.25,.19,ink)
   b("Sill",x,y-3.49,.42,w+1.13,.47,1.24,trim)
   if kind==1 or kind==4 then
    b("Cap",x,y+3.58,.36,w+1,.63,1,trim)
    b("Key",x,y+3.55,.72,.88,1.1,.59,cream)
   end
   local n=rng:NextNumber()
   if n<.12 then
    b("AC",x,y-2.45,1,3,1.58,1.9,"c1b9a7")
    for h=-1,1 do b("Vent",x,y-2.43+h*.32,2,2.5,.15,.13,ink) end
   elseif n<.43 then
    b("Blind",x,y+2.07,.56,w-.1,rng:NextNumber(1,2.1),.08,"cabca5")
   elseif n<.56 then
    b("Flower box",x,y-2.8,1,w,.78,.98,wood)
    for a=-1,1 do round("Basil",x+a*w*.3,y-2.14,1,2,1.44,1.21,a==0 and "779c52" or "46764f") end
   end
  end
 end
 for _,k in {-1,1} do b("Quoin",k*(width/2-.66),top/2+8,.23,1.1,top-16,.7,trim) end
 b("Crown",0,top,.4,width,1.18,1.65,trim)
 b("Cap",0,top+1,.6,width,1,2.5,ink)
 if kind==1 or kind==3 then
  for j=1,count*3 do b("Corbel",(j-.5)*step/3-width/2,top-1,.78,.67,1.23,1.08,trim) end
 end
 if escape then
  local x=-width*.14
  for f=1,floors do
   local y=7.32+f*10
   b("Landing",x,y,2.45,14,.32,4.7,ink)
   b("Handrail",x,y+3,4.7,14,.2,.22,ink)
   for j=-7,7 do b("Iron",x+j,y+1.5,4.7,.12,3,.14,ink) end
   for _,s in {-1,1} do b("Return",x+s*6.95,y+3,2.42,.14,.22,4.62,ink) end
   if f<floors then
    local dir=f%2==1 and 1 or -1
    for _,z in {1.36,3.72} do
     b("Stringer",x,y+5,z,14.15,.39,.19,ink,R(0,0,dir*math.pi/4))
     b("Rail",x,y+7.6,z,14.15,.18,.15,ink,R(0,0,dir*math.pi/4))
    end
    for j=1,9 do b("Step",x+(j-5)*dir,y+j,2.51,1.1,.16,2.5,ink) end
   end
  end
 end
end
local names={"SUNNY MARKET","Juniper","SIDE B","WASH CLUB"}
local accents={"196450","b63736","303052","247991"}
local secondary={"efa737","fff0ca","ff8757","9be1d9"}
local function shop(w,k,side)
 local a,hi=accents[k],secondary[k]
 local m=math.floor(w/10)
 local step=(w-1)/m
 b("Plinth",0,.8,0,w,1.4,.74,a)
 b("Canopy",0,13.65,.24,w,4.61,1.42,a)
 b("Gold edge",0,15.88,.52,w,.19,1.28,hi)
 b("Cornice",0,16.21,.33,w,.42,2.23,ink)
 sign(side and ({"FRESH  •  DAILY","COFFEE  &  BAKES","VINYL   /   TAPES","OPEN  24 HRS"})[k] or names[k],0,13.95,1.24,w*.81,3.38,a,k==3 and hi or cream,k==2 and Enum.Font.FredokaOne or Enum.Font.GothamBold)
 for j=0,m do
  local x=(j-m/2)*step
  b("Steel",x,5.94,.05,.58,11.6,.79,a)
  if j<m then
   local u=x+step/2
   local door=j==m-1 and not side
   local p=b("Glass",u,6.17,.01,step-.56,10.36,.16,glass,nil,nil,true)
   p.Transparency=.79
   p.Reflectance=.08
   b("Transom",u,9.15,.22,step,.3,.33,a)
   if door then
    b("Pull",u-2,4.7,.39,.22,2.95,.29,brass)
    sign("OPEN",u,7,.21,3.8,1.33,ink,cream)
   elseif k==1 then
    for r=1,3 do
     b("Shelf",u,r*1.68,-3,step-.5,.35,2.1,wood)
     for n=-1,1 do b("Stock",u+n*step*.28,r*1.68+.74,-3,step*.24,1.1,1.74,({"f2903d","aec764","c54933","ffd270"})[(n+r+j)%4+1]) end
    end
   elseif k==2 then
    pipe(u,3.2,-4.1,5,.3,wood)
    pipe(u,1.6,-4.1,.48,3,ink)
    pipe(u,3.72,-4.1,.67,.8,cream)
    b("Booth",u,2,-7,step,3.8,2.3,"a53e32")
   elseif k==3 then
    for n=-1,1 do
     b("Sleeve",u+n*2.7,4,-3.1,2.54,2.55,.3,({"e88a3a","bcc6be","c45d70"})[n+2])
     round("Vinyl",u+n*2.7,4,-2.86,2,2,.16,ink)
     round("Label",u+n*2.7,4,-2.75,.64,.64,.12,cream)
    end
    b("Crate",u,1.55,-3.2,step-.7,2.64,2,wood)
   else
    for _,s in {-1,1} do
     local v=u+s*step*.23
     b("Machine",v,3,-3.4,step*.44,5.7,3.4,"d9dfdb")
     round("Rim",v,2.9,-1.6,3.43,3.43,.42,ink)
     round("Spin",v,2.9,-1.37,2.78,2.78,.32,"598ba2")
     b("Display",v,5.16,-1.61,1,.43,.2,hi,nil,neon)
    end
   end
   if j%2==0 then lamp(u,8.6,-5.7) end
  end
 end
 if k<3 then
  for j=1,m*4 do
   local ww=(w-.7)/(m*4)
   local x=(j-.5-m*2)*ww
   local col=j%2==0 and a or hi
   b("Canvas",x,10.87,3,ww, .22,5.42,col,R(.34,0,0))
   b("Valance",x,9.61,5.51,ww,.84,.22,col)
  end
 else
  b("Marquee",0,11.38,2.51,w,.61,5,ink)
  b("Tube",0,11.38,5.07,w-.4,.26,.17,hi,nil,neon)
 end
end
local function address(z,w,f,k,side)
 g=group(names[k])
 frame=C(609.5,0,z)*R(0,-math.pi/2,0)
 local wall=({"ad5845","e2bc8d","8a433a","bb8970"})[k]
 local trim=({"ffd196","faf0cd","e9b389","f7d6af"})[k]
 local top=16+f*10
 b("Apartments",0,top/2+8,-36.5,w,top-16,73,wall,nil,nil,true)
 b("Shop core",0,8,-42.5,w,16,61,"765042",nil,nil,true)
 b("Ceiling",0,13.98,-6,w,4.04,12,cream)
 b("Floor",0,.18,-6,w,.26,12,"c48958")
 for _,s in {-1,1} do b("End",s*(w/2-.29),6,-6,.57,12,12,ink,nil,nil,true) end
 upper(w,f,wall,trim,k,k==1 or k==3)
 shop(w,k,false)
 b("Roof access",5,top+3,-46,14,6,18,trim)
 if k==1 or k==4 then
  for _,s in {-1,1} do b("Tank feet",s*4,top+3,-15,.65,6,8,ink) end
  pipe(0,top+11,-15,13,13,wood)
  for i=1,3 do pipe(0,top+3+i*4,-15,13.38,.39,ink) end
  for i=1,5 do pipe(0,top+17+i*.68,-15,16-i*2.85,.71,ink) end
 end
 if side then
  frame=C(646,0,z+side*w/2)*R(0,side==1 and 0 or math.pi,0)
  upper(73,f,wall,trim,k,k==2)
  -- Set the side displays into the end of the core.
  local core=g:FindFirstChild("Shop core")
  core.Size=V(w-10,16,61)
  core.CFrame*=C(-side*5,0,0)
  frame*=C(side*6,0,0)
  shop(61,k,true)
  b("Back",side*30,6,-5,.85,12,10,ink,nil,nil,true)
    frame*=C(-side*30.5,0,0)
  b("Corner trim",0,13.7,.1,12,4.64,1.46,accents[k])
  b("Corner cap",0,16.21,.36,12,.42,2.18,ink)
  b("Frame",0,5.93,.28,8.8,9.67,.54,brass)
  sign(k==2 and "HOUSE\nBLEND\n-  -  -\nESPRESSO\nMOCHA\nLATTE" or "LIVE\nFRIDAY\n-  -  -\nSIDE B",0,5.92,.76,8.45,9.34,ink,cream)
  for _,s in {-1,1} do b("Trim",s*5.7,5.81,.18,.46,11.31,.78,accents[k]) end
  frame*=C(-side*6,0,0)
  b("Bracket",0,21.35,3.35,.29,.28,7.6,ink)
  for _,s in {-1,1} do
   sign(k==2 and "CAFÉ" or "33 RPM",s*.25,19,3.6,7,3.85,accents[k],cream,nil,R(0,s*math.pi/2,0))
  end
 end
end
address(485,30,5,1)
address(520,40,3,2,1)
address(719,38,4,3,-1)
address(754,32,6,4)
frame=CFrame.identity
g=group("Street")
local function tree(x,y,z,pink)
 pipe(x,y+4,z,1.13,8,"624338")
 for i=1,5 do
  local angle=i*2.51
  local off=V(math.cos(angle),0,math.sin(angle))
  local base=V(x,y+5,z)
  local tip=base+off*(i==5 and .4 or 3.7)+V(0,i==5 and 10 or 4.8+i*.65,0)
  local v=(base+tip)/2
  local p=b("Branch",v.X,v.Y,v.Z,.58,.58,(tip-base).Magnitude,"674739")
  p.CFrame=CFrame.lookAt(v,tip)
  local col=(pink and {"e88094","ef98af","ffb8c0","e5849e","ffb7be"} or {"3b775e","77a456","649945","39765a","90b95c"})[i]
  round("Leaf",tip.X,tip.Y,tip.Z,8.8,5.4,7.8,col)
  round("Leaf",tip.X+off.X*2.1,tip.Y+1.55,tip.Z+off.Z*2.1,6,3.8,5.6,col)
 end
end
for _,p in (archive:FindFirstChild('Forecourt') or tower.Forecourt):GetChildren() do
 if p.Name=="Trunk" and p.Position.X~=635 then tree(p.Position.X,2.1,p.Position.Z,p.Position.Z<620) end
end
for _,p in (archive:FindFirstChild('Originals') or tower.Depot):GetChildren() do
 if p.Name=="Bark" then tree(p.Position.X,.4,p.Position.Z,false) end
end
for _,z in {472,539,703,765} do
 b("Planter",598.8,.86,z,5,1.5,6,ink)
 tree(598.8,1.5,z,z==539 or z==765)
end
for _,z in {550,690} do
 for _,x in {619,634,649} do
  if z==550 then
   pipe(x,3,z,5.4,.38,wood)
   pipe(x,1.5,z,.5,3,ink)
   pipe(x,5.4,z,.26,5,ink)
   for i=1,4 do pipe(x,7.55+i*.46,z,12-i*2.38,.54,"cb3b35") end
   for _,s in {-1,1} do
    pipe(x+s*4,1,z,1,2,ink)
    pipe(x+s*4,2,z,2.7,.34,wood)
   end
  else
   for _,s in {-1,1} do b("Seat frame",x+s*3,1,z,.53,2,2.61,ink) end
   for i=1,4 do b("Slat",x,2,z-1.75+i*.7,9,.26,.59,wood) end
   for i=1,3 do b("Backrest",x,2+i*.72,z-1.3,9,.56,.27,wood) end
  end
 end
end
for i=0,2 do
 local z=476+i*4.6
 b("Fruit stand",603,1.7,z,3.7,3.2,4.4,wood)
 for j=-1,1 do for k=-1,1 do round("Fruit",603+j,3.58,z+k*1.18,1.13,1.13,1.13,({"fb982f","abc64c","da4931"})[i+1]) end end
end
for _,z in {501,738} do
 pipe(598,8,z,.48,16,ink)
 pipe(598,1.6,z,1.1,3,ink)
 pipe(598,15,z,2,3,lit).Material=neon
 pipe(598,16.6,z,2.61,.45,ink)
 local light=Instance.new("PointLight") light.Color=Color3.fromHex(lit) light.Range=23 light.Brightness=2 light.Parent=pipe(598,14,z,.28,.28,ink)
end
g=group("Arcade")
frame=C(469,0,577)*R(0,0,0)
b("Canopy",0,12,3.4,33,1.2,8,ink)
b("Trim",0,12,7.46,33,.41,.16,brass,nil,neon)
sign("THE  MERIDIAN",0,14.34,1.4,32,3.66,ink,cream)
for i=-2,2 do
 b("Entry",i*5.7,5.7,.51,5.45,11.4,1,"648290")
 b("Mullion",i*5.7+2.74,5.7,1.1,.26,11.4,.38,brass)
 b("Lobby glow",i*5.7,9.5,1.16,5.27,.33,.17,lit,nil,neon)
end
for _,s in {-1,1} do
 b("Portal",s*15.3,5.7,2,1.8,11.4,6,ink)
 b("Lantern",s*15.3,7,5.1,.47,5,.3,lit,nil,neon)
end
frame=C(469,0,666)*R(0,math.pi,0)
sign("P   /   PUBLIC PARKING",0,11.4,.32,33,3.5,"265272",cream)
for _,s in {-1,1} do
 b("Shutter",s*9,5,.3,16,9.6,1,ink)
 for j=1,6 do b("Slat",s*9,j*1.34,.89,15.68,.14,.19,"5e6c78") end
 b("Beam",s*9,9,.95,14,.22,.53,lit,nil,neon)
end
frame=C(0,0,620)*R(0,math.pi/2,0)
for j=-4,4 do
 local x=51*j
 local h=rng:NextInteger(6,15)*10
 local z=200-math.abs(j)*16
 b("Distant masonry",x,h/2,z,50,h,55,({"97766a","5e758a","9e8f78"})[j%3+1])
 b("Coping",x,h,z,51,2.1,56,ink)
 b("Setback",x,h+6,z,31,12,32,"626979")
 for i=1,h/10 do
  b("Glazing",x,i*10-5,z+27.6,43,6,.51,"374962")
 end
 for a=-2,2 do b("Pilaster",x+a*8,h/2,z+28,1.3,h,.8,"9f917e") end
end
frame=CFrame.identity
g=group("Railway")
local depot=tower.Depot
local train=group("Local")
train.ModelStreamingMode=Enum.ModelStreamingMode.Persistent
local function car(p)
 return p.Name=="Coach" or p.Name=="Roof" or p.Name=="Rooftop AC" or p.Name=="Window ribbon" or p.Name=="Stripe" or (p.Name=="Window" and p.Position.X>510)
end
for _,p in (archive:FindFirstChild("Originals") or depot):GetChildren() do
 if car(p) then
  local v=p:Clone()
  v.CanCollide=false
  v.CanTouch=false
  v.CanQuery=false
  v.Parent=train
 end
end
assert(#train:GetChildren()==105,#train:GetChildren())
train.WorldPivot=C(526,43,641)
g=root.Railway
for _,s in {-1,1} do
 local z=620+s*224
 b("Tunnel",526,51,z+s*148,40,102,296,"494956")
 b("Portal",526,43,z-s*.2,18,17,.64,ink)
 b("Arch",526,52,z-s*.6,24,2,2,"be9977")
 for j=-3,3 do
  if j~=0 then
   local h=rng:NextInteger(6,18)*8
   local x=526+j*55
   local depth=rng:NextInteger(0,34)
   local front=z+s*(depth+15)
   b("Skyline",x,h/2,front+s*33,54,h,66,({"94685c","696778","777987","b59272"})[rng:NextInteger(1,4)])
   b("Rooftop",x,h+4,front+s*34,29,8,34,ink)
      if j%2==0 then
    b("Setback",x,h+9,front+s*35,43,18,51,"806761")
    b("Pinnacle",x,h+23,front+s*35,27,11,29,ink)
    pipe(x,h+37,front+s*35,.94,19,ink)
   end
   for i=1,h/10 do
    b("Shadow",x,i*10-5,front,49,5,1,"425167")
    if i==1 then for a=-1,1 do b("Fin",x+a*15,h/2,front-s*.6,1.3,h,1,"999398") end end
   end
  end
 end
end
-- Keep the original geometry intact for one-step restoration.
if not archive.Parent then
 local bin=Instance.new("Folder")
 bin.Name="Originals"
 bin.Parent=archive
 for _,p in depot:GetChildren() do
  if car(p) or p.Name=="Tree" or p.Name=="Bark" then p.Parent=bin end
 end
 local leaves=Instance.new("Folder")
 leaves.Name="Forecourt"
 leaves.Parent=archive
 for _,p in (archive:FindFirstChild('Forecourt') or tower.Forecourt):GetChildren() do
  if p.Name=="Foliage" or p.Name=="Trunk" then p.Parent=leaves end
 end
 tower.Corner.Parent=archive
 archive.Parent=ss
end
local old=workspace:FindFirstChild(root.Name)
if old then old:Destroy() end
root.Parent=workspace
return {parts=#root:GetDescendants(),train=#train:GetChildren()}
