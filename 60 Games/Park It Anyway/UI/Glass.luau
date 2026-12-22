-- Shared glass. Local blur is a Studio beta, never stored in the place.
local Glass = {}
local tween = game:GetService("TweenService")
local studio = game:GetService("RunService"):IsStudio()
local kit = require(game.ReplicatedStorage.Joyride.UIKit)
local make = kit.Make
local hex = Color3.fromHex
local family = "rbxasset://fonts/families/BuilderSans.json"
Glass.Light = Font.new(family, Enum.FontWeight.Light)
Glass.Regular = Font.new(family, Enum.FontWeight.Regular)
Glass.Medium = Font.new(family, Enum.FontWeight.Medium)
Glass.Ink = hex("141923")
Glass.White = hex("FDFEFF")
Glass.Subtle = hex("E2E6EE")
local white, ink = Glass.White, Glass.Ink
local O,S,D = UDim2.fromOffset,UDim2.fromScale,UDim2.new
local mid = Vector2.new(.5,.5)
local key = ColorSequenceKeypoint.new
local num = NumberSequenceKeypoint.new
local rimColors = ColorSequence.new({
    key(0,white), key(.25,hex("D3DFEE")), key(.49,hex("253147")),
    key(.71,hex("8796B1")), key(1,white)
})
local tint = ColorSequence.new({
    key(0,hex("535E71")), key(.43,hex("222A38")), key(1,hex("181F2B"))
})

function Glass.rim(f,alpha)
    local edge = make("UIStroke",{
        ApplyStrokeMode=Enum.ApplyStrokeMode.Border, Thickness=1,
        Color=white, Transparency=alpha or .28
    },f)
    make("UIGradient",{
        Rotation=62, Color=rimColors,
        Transparency=NumberSequence.new({
            num(0,.02), num(.25,.50), num(.52,.60), num(.82,.42), num(1,.08)
        })
    },edge)
    return edge
end

local function frost(f)
    if not studio then return end
    pcall(function()
        local blur = Instance.new("UIBlur")
        blur.Name = "Frost"
        blur.Parent = f
    end)
end

function Glass.surface(f,r,opacity)
    f.BackgroundColor3 = white
    f.BackgroundTransparency = 1 - (opacity or .64)
    f.BorderSizePixel = 0
    kit.Round(f,r)
    Glass.rim(f)
    make("UIGradient",{Rotation=82,Color=tint},f)
    frost(f)
    pcall(function()
        local shade = Instance.new("UIShadow")
        shade.Color = hex("070C15")
        shade.Transparency = .76
        shade.Offset = O(0,3)
        shade.BlurRadius = UDim.new(0,10)
        shade.Parent = f
    end)
    return f
end

function Glass.frame(parent,props,r)
    local f=make("Frame",props,parent)
    return Glass.surface(f,r or 18,.72)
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
 if name=="Garage" or (name=="Play" and parent.Name=="Dock") then
  Glass.surface(btn,12,name=="Play" and .64 or .53)
 else
  kit.Round(btn,10)
  Glass.rim(btn,primary and .6 or .49)
 end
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
 local b=Glass.button(parent,"Play","",pos,O(width,44),true,go)
 local color=parent.Name=="Dock" and white or ink
 Glass.text(b,t,18,D(0,10,0,0),S(1,1),Glass.Medium,color)
 local x=width/2-(t=="Play" and 28 or 40)
 for j=0,10 do
  make("Frame",{Size=O(1.6,15-j*1.3),Position=O(x+j,24),AnchorPoint=mid,BackgroundColor3=color,BorderSizePixel=0},b)
 end
 return b
end
return Glass
