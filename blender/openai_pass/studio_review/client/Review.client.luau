local Players=game:GetService("Players")
local RS=game:GetService("ReplicatedStorage")
local Run=game:GetService("RunService")
local Input=game:GetService("UserInputService")
local p=Players.LocalPlayer
local Gui=game:GetService("StarterGui")
for _,kind in ipairs({Enum.CoreGuiType.Chat,Enum.CoreGuiType.PlayerList,Enum.CoreGuiType.Backpack}) do pcall(Gui.SetCoreGuiEnabled,Gui,kind,false) end
local status=RS:WaitForChild("ReviewStatus")
local net=RS:WaitForChild("ReviewControl")
local ui=Instance.new("ScreenGui",p:WaitForChild("PlayerGui")); ui.ResetOnSpawn=false; ui.Name="Floorfall Review HUD"
local card=Instance.new("TextLabel",ui); card.Name="Review readout"; card.AnchorPoint=Vector2.new(.5,1)
card.Position=UDim2.new(.5,0,1,-18); card.Size=UDim2.new(.95,0,0,48); card.BorderSizePixel=0
card.BackgroundColor3=Color3.fromRGB(24,31,25); card.BackgroundTransparency=.2
card.TextColor3=Color3.fromRGB(230,223,187); card.Font=Enum.Font.Gotham; card.TextWrapped=true; card.TextSize=14
local checkpoints={
 {at=Vector3.new(0,5.4,-62),toward=Vector3.new(0,7,28)},
 {at=Vector3.new(3.1,5.4,-31),toward=Vector3.new(16,5,-23)},
 {at=Vector3.new(2.8,5.4,9),toward=Vector3.new(-17,7,8)},
 {at=Vector3.new(11,12.85,12.2),toward=Vector3.new(0,8,37)},
 {at=Vector3.new(0,5.4,59),toward=Vector3.new(0,5.4,77)},
}
local index=1
local mark={}
local cam
local fixed=true
local t=0;local count=0;local fps=0
local function avatarVisible(on)
 local c=p.Character
 if not c then return end
 for _,part in ipairs(c:GetDescendants()) do if part:IsA("BasePart") then part.LocalTransparencyModifier=on and 0 or 1 end end
end
local function setView()
 cam=workspace.CurrentCamera
 if not cam then return end
 cam.FieldOfView=68
 if fixed then
  avatarVisible(false)
  local d=checkpoints[index]
  cam.CameraType=Enum.CameraType.Scriptable
  cam.CFrame=CFrame.lookAt(d.at,d.toward)
  cam.Focus=CFrame.new(d.toward)
  p.CameraMode=Enum.CameraMode.Classic
  Input.MouseBehavior=Enum.MouseBehavior.Default
 else
  avatarVisible(true)
  p.CameraMode=Enum.CameraMode.LockFirstPerson
  cam.CameraType=Enum.CameraType.Custom
  local c=p.Character; local h=c and c:FindFirstChildWhichIsA("Humanoid")
  if h then cam.CameraSubject=h end
 end
end
local keys={Enum.KeyCode.One,Enum.KeyCode.Two,Enum.KeyCode.Three,Enum.KeyCode.Four,Enum.KeyCode.Five}
Input.InputBegan:Connect(function(i,processed)
 if processed then return end
 local j=table.find(keys,i.KeyCode)
 if j then index=j; fixed=true; setView()
 elseif i.KeyCode==Enum.KeyCode.F then fixed=not fixed; setView()
 elseif i.KeyCode==Enum.KeyCode.Tab then
  net:FireServer((status:GetAttribute("Profile") or 1)==1 and 2 or 1)
 elseif i.KeyCode==Enum.KeyCode.B then net:FireServer(2)
 elseif i.KeyCode==Enum.KeyCode.H then ui.Enabled=not ui.Enabled end
end)
task.defer(setView)
p.CharacterAdded:Connect(function(char)
 char.DescendantAdded:Connect(function(obj) if fixed and obj:IsA("BasePart") then obj.LocalTransparencyModifier=1 end end)
 task.defer(setView)
end)
Run.RenderStepped:Connect(function(dt)
 if not cam or workspace.CurrentCamera~=cam then setView() end
 if fixed then avatarVisible(false) end
 t+=dt; count+=1
 local c=p.Character; local root=c and c:FindFirstChild("HumanoidRootPart")
 if root and not fixed then
  if root.Position.Y>10 and root.Position.X>8 then mark.Stairs=true end
  if root.Position.Z>67 and math.abs(root.Position.X)<5 then mark.Exit=true end
 end
 if t>=.7 then
  fps=math.floor(count/t+.5); t=0; count=0
  local done=status:GetAttribute("Complete") and "finished" or "loading"
  local profile=(status:GetAttribute("Profile") or 1)==1 and "A / heavy haze" or "B / route clarity"
  card.Text=("BLOCK 04  /  %s   |   assets %d / %d, failed %d (%s)   |   %d FPS (local sample)\n1–5 cameras   F walk   B clarity   H HUD   |   scaffold: %s  exit: %s"):format(profile,
   status:GetAttribute("Loaded") or 0,status:GetAttribute("Requested") or 0,status:GetAttribute("Failed") or 0,done,fps,
   mark.Stairs and "reached" or "not reached",mark.Exit and "reached" or "not reached")
 end
end)

