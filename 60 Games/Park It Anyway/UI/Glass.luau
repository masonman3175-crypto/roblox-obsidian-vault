-- Shared interface primitives. Screen-space glass, never a blur over the road.
local Glass = {}
local tween = game:GetService("TweenService")
local kit = require(game.ReplicatedStorage.Joyride.UIKit)
local make = kit.Make
local hex = Color3.fromHex
local family = "rbxasset://fonts/families/BuilderSans.json"
Glass.Light = Font.new(family, Enum.FontWeight.Light)
Glass.Regular = Font.new(family, Enum.FontWeight.Regular)
Glass.Medium = Font.new(family, Enum.FontWeight.Medium)
Glass.Ink = hex("16181D")
Glass.White = hex("FCFCFD")
Glass.Subtle = hex("D6D8DE")
local white, ink = Glass.White, Glass.Ink
local O,S,D = UDim2.fromOffset,UDim2.fromScale,UDim2.new
local mid = Vector2.new(.5,.5)

function Glass.rim(f,alpha)
 return make("UIStroke",{ApplyStrokeMode=Enum.ApplyStrokeMode.Border,Thickness=1,Color=white,Transparency=alpha or .68},f)
end

function Glass.surface(f,r,opacity)
 f.BackgroundColor3=white
 f.BackgroundTransparency=1-(opacity or .76)
 f.BorderSizePixel=0
 kit.Round(f,r)
 local edge=Glass.rim(f,.58)
 make("UIGradient",{Rotation=65,Color=ColorSequence.new(hex("51545C"),hex("101115"))},f)
 make("UIGradient",{Rotation=80,Transparency=NumberSequence.new(.04,.62)},edge)
 return f
end

function Glass.frame(parent,props,r)
 local f=make("Frame",props,parent)
 return Glass.surface(f,r or 24,.9)
end

function Glass.text(parent,t,size,pos,bounds,font,color)
 return kit.Text(t,size,{FontFace=font or Glass.Regular,TextColor3=color or white,Position=pos,Size=bounds},parent)
end

function Glass.bind(btn,action,silent)
 btn.AutoButtonColor=false
 local initial=btn.BackgroundTransparency
 local motion=make("UIScale",{},btn)
 local function animate(n,a)
  local ti=TweenInfo.new(.13,Enum.EasingStyle.Quad)
  tween:Create(motion,ti,{Scale=game:GetService("GuiService").ReducedMotionEnabled and 1 or n}):Play()
  tween:Create(btn,ti,{BackgroundTransparency=a}):Play()
 end
 btn.MouseEnter:Connect(function() animate(1.015,math.max(0,initial-.08)) end)
 btn.MouseLeave:Connect(function() animate(1,initial) end)
 btn.InputBegan:Connect(function(i)
  if i.UserInputType==Enum.UserInputType.MouseButton1 or i.UserInputType==Enum.UserInputType.Touch then animate(.97,initial*.85) end
 end)
 btn.InputEnded:Connect(function() animate(1,initial) end)
 btn.Activated:Connect(function()
  if not silent then kit.PlaySound("Tap") end
  action()
 end)
end
function Glass.button(parent,name,t,pos,size,primary,action)
 local btn=make("TextButton",{Name=name,Text=t,Position=pos,Size=size,AnchorPoint=mid,TextSize=18,FontFace=Glass.Medium,TextColor3=primary and ink or white,BackgroundColor3=white,BackgroundTransparency=primary and .035 or .9,BorderSizePixel=0},parent)
 kit.Round(btn,40)
 Glass.rim(btn,primary and .84 or .74)
 Glass.bind(btn,action,true)
 return btn
end

function Glass.line(f,x,y,a,b,t,color)
 local dx,dy=a-x,b-y
 local p=make("Frame",{AnchorPoint=mid,Position=O((x+a)/2,(y+b)/2),Size=O(math.sqrt(dx*dx+dy*dy)+.6,t),Rotation=math.deg(math.atan2(dy,dx)),BackgroundColor3=color or white,BorderSizePixel=0},f)
 kit.Round(p,2)
 return p
end

function Glass.play(parent,pos,width,t,go)
 local b=Glass.button(parent,"Play","",pos,O(width,48),true,go)
 local l=Glass.text(b,t,19,D(0,10,0,0),S(1,1),Glass.Medium,ink)
 local x=width/2-(t=="Play" and 28 or 40)
 for j=0,10 do
  make("Frame",{Size=O(1.6,15-j*1.3),Position=O(x+j,24),AnchorPoint=mid,BackgroundColor3=ink,BorderSizePixel=0},b)
 end
 return b
end
return Glass
