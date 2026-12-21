local RunService = game:GetService("RunService")
if not RunService:IsStudio() then return end
local player = game.Players.LocalPlayer
local tower = script.Parent
local request = tower:WaitForChild("DriveRequest")
local gui = Instance.new("ScreenGui")
gui.Name = "ApexPreview"
gui.DisplayOrder = 90
gui.ResetOnSpawn = false
gui.Enabled = false
gui.Parent = player:WaitForChild("PlayerGui")
local function button(name,label,w,x,c)
 local b = Instance.new("TextButton")
 b.Name = name
 b.Text = label
 b.Size = UDim2.fromOffset(w,48)
 b.AnchorPoint = Vector2.new(0.5,1)
 b.Position = UDim2.new(.5,x,1,-42)
 b.BackgroundColor3 = Color3.fromHex(c)
 b.Font = Enum.Font.GothamBold
 b.TextColor3 = Color3.fromHex(c == "FFD150" and "172336" or "FFFFFF")
 b.TextSize = 16
 b.Parent = gui
 local corner = Instance.new("UICorner")
 corner.CornerRadius = UDim.new(0,12)
 corner.Parent = b
 return b
end
local drive = button("Drive","DRIVE   →",166,66,"FFD150")
local back = button("Back","BACK",118,-84,"172336")
local view = button("View","VIEW   /   CITY",158,0,"172336")
view.Position = UDim2.new(.5,0,1,-102)
view.Size = UDim2.fromOffset(152,34)
view.TextSize = 13
local city = false
view.Activated:Connect(function()
 city = not city
 view.Text = city and "VIEW   /   TRUCK" or "VIEW   /   CITY"
end)
local active = false
local waiting = false
local hidden = {}
local bind = "ApexPreviewView"
local function close()
 if not active then return end
 RunService:UnbindFromRenderStep(bind)
 active = false
 gui.Enabled = false
 waiting = false
 for _,v in hidden do if v.Parent then v.Enabled = true end end
 table.clear(hidden)
end
local function open()
 if active then return end
 city = false
 view.Text = "VIEW   /   CITY"
 active = true
 gui.Enabled = true
 drive.Text = "DRIVE   →"
 local began = os.clock()
 for _,s in gui.Parent:GetChildren() do
  if s ~= gui and s:IsA("ScreenGui") and s.Enabled and (s.Name:find("Joyride") or s.Name:find("RushHour")) then
   table.insert(hidden,s)
   s.Enabled = false
  end
 end
 RunService:BindToRenderStep(bind,Enum.RenderPriority.Last.Value-1,function()
  local cam = workspace.CurrentCamera
  if not cam then return end
  local t = os.clock()-began
  local f = tower:GetPivot()
  local a = -.18 + .33*math.sin(t*.16)
  local eye = f:PointToWorldSpace(Vector3.new(43*math.sin(a),234+2*math.sin(t*.35),18+43*math.cos(a)))
  local target = f:PointToWorldSpace(Vector3.new(0,223,14))
  if city then
   eye = f:PointToWorldSpace(Vector3.new(-18,231,57))
   target = f:PointToWorldSpace(Vector3.new(18+20*math.sin(t*.18),28,197))
  end
  cam.CameraType = Enum.CameraType.Scriptable
  cam.FieldOfView = city and 49 or 53
  cam.CFrame = CFrame.lookAt(eye,target)
  cam.Focus = CFrame.new(target)
 end)
end
local function launch()
 if not active or waiting then return end
 waiting = true
 drive.Text = "Opening…"
 request:FireServer()
 task.delay(3,function()
  if active and waiting then waiting = false drive.Text = "Retry" end
 end)
end
drive.Activated:Connect(launch)
back.Activated:Connect(close)
request.OnClientEvent:Connect(function(result)
 if result == true then close() else waiting = false drive.Text = tostring(result) end
end)
local input = game:GetService("UserInputService")
local key = input.InputBegan:Connect(function(event,processed)
 if processed or input:GetFocusedTextBox() then return end
 if event.KeyCode == Enum.KeyCode.F8 or event.KeyCode == Enum.KeyCode.L then
  if active then close() else open() end
 elseif active and event.KeyCode == Enum.KeyCode.V then city = not city view.Text = city and "VIEW   /   TRUCK" or "VIEW   /   CITY"
 elseif active and event.KeyCode == Enum.KeyCode.Return then launch() end
end)
player.CharacterRemoving:Connect(close)
script.Destroying:Connect(function()
 close()
 key:Disconnect()
 gui:Destroy()
end)