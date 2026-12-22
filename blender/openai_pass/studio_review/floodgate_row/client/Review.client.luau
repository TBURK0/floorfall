local P=game:GetService("Players").LocalPlayer
local R=game:GetService("ReplicatedStorage")
local I=game:GetService("UserInputService")
local S=game:GetService("RunService")
local G=game:GetService("StarterGui")
for _,t in ipairs({Enum.CoreGuiType.Chat,Enum.CoreGuiType.PlayerList,Enum.CoreGuiType.Backpack,Enum.CoreGuiType.Health})do pcall(G.SetCoreGuiEnabled,G,t,false) end
local city=workspace:WaitForChild("Floodgate_Row")
local remote=R:WaitForChild("FloodgatePhase")
local hud=Instance.new("ScreenGui",P:WaitForChild("PlayerGui"));hud.ResetOnSpawn=false;hud.Name="Floodgate Review Controls"
local text=Instance.new("TextLabel",hud);text.AnchorPoint=Vector2.new(.5,1);text.Size=UDim2.new(.97,0,0,43);text.Position=UDim2.new(.5,0,1,-13)
text.BackgroundColor3=Color3.fromRGB(27,35,29);text.BackgroundTransparency=.16;text.BorderSizePixel=0;text.TextColor3=Color3.fromRGB(232,223,184);text.Font=Enum.Font.GothamMedium;text.TextSize=14;text.TextWrapped=true
local V=Vector3.new
local shots={
 {V(-6.8,5.45,-22),V(12.1,9.55,13),"ENTRY"},
 {V(-6.2,5.45,-4.4),V(11.5,9.7,11.2),"REVEAL"},
 {V(-3.5,5.72,13.0),V(15.7,4.6,22.45),"TURN"},
 {V(-2.9,5.72,29.1),V(11.6,10.2,11.8),"REVERSE"}
}
local idx,fixed=1,true
local camera
local walkReport=""
local busy=false
local function set()
 camera=workspace.CurrentCamera
 if not camera then return end
 camera.FieldOfView=68
 if fixed then
  P.CameraMode=Enum.CameraMode.Classic
  camera.CameraType=Enum.CameraType.Scriptable
  camera.CFrame=CFrame.lookAt(shots[idx][1],shots[idx][2]);camera.Focus=CFrame.new(shots[idx][2])
  I.MouseBehavior=Enum.MouseBehavior.Default
 else
  camera.CameraType=Enum.CameraType.Custom
  P.CameraMode=Enum.CameraMode.LockFirstPerson
  local char=P.Character
  if char and char:FindFirstChildOfClass("Humanoid") then camera.CameraSubject=char:FindFirstChildOfClass("Humanoid") end
 end
end
task.defer(set)
P.CharacterAdded:Connect(function() task.defer(set) end)
local function routeProbe()
 if busy or not P.Character then return end
 local char=P.Character
 local human=char:FindFirstChildOfClass("Humanoid")
 local root=char:FindFirstChild("HumanoidRootPart")
 if not human or not root then return end
 busy=true
 task.spawn(function()
  local controls=require(P.PlayerScripts:WaitForChild("PlayerModule")):GetControls()
  controls:Disable()
  fixed=false; set()
  char:PivotTo(CFrame.lookAt(V(-3.45,3.1,-21),V(-3.45,3.1,6)))
  root.AssemblyLinearVelocity=V(0,0,0)
  task.wait(.45)
  local checks={}
  for _,step in ipairs({
   {V(-3.45,.34,22.7),"curb out"},
   {V(14.35,.44,22.7),"landing out"},
   {V(-3.45,.34,22.7),"landing back"},
   {V(-3.45,0,-21),"curb back"}
  }) do
   human:MoveTo(step[1])
   local ok=human.MoveToFinished:Wait()
   local err=((root.Position-step[1])*V(1,0,1)).Magnitude
   table.insert(checks,step[2].."="..(ok and err<1.4 and "PASS" or ("FAIL %.1f studs"):format(err)))
   if not ok then break end
  end
  controls:Enable()
  walkReport=table.concat(checks," / ")
  print("[FLOODGATE AVATAR] "..walkReport)
  fixed=true;idx=3;set()
  busy=false
 end)
end
local cameraKeys={Enum.KeyCode.Z,Enum.KeyCode.X,Enum.KeyCode.C,Enum.KeyCode.V}
local phaseKeys={Enum.KeyCode.One,Enum.KeyCode.Two,Enum.KeyCode.Three}
I.InputBegan:Connect(function(i,b)
 if b then return end
 local s=table.find(cameraKeys,i.KeyCode)
 local p=table.find(phaseKeys,i.KeyCode)
 if s then idx=s;fixed=true;set()
 elseif p then remote:FireServer(p)
 elseif i.KeyCode==Enum.KeyCode.T then routeProbe()
 elseif i.KeyCode==Enum.KeyCode.F then fixed=not fixed;set()
 elseif i.KeyCode==Enum.KeyCode.H then hud.Enabled=not hud.Enabled end
end)
local t,frames=0,0
S.RenderStepped:Connect(function(dt)
 if workspace.CurrentCamera~=camera then set() end
 if fixed and P.Character then
  for _,d in ipairs(P.Character:GetDescendants())do if d:IsA("BasePart") then d.LocalTransparencyModifier=1 end end
 end
 t+=dt;frames+=1
 if t<.7 then return end
 local ph=city:GetAttribute("Phase") or 1
 local fps=math.floor(frames/t+.5);t=0;frames=0
 text.Text=("FLOODGATE ROW   /   %s   /   %s   /   %d FPS local sample\n1 clay  2 composed  3 revision   Z X C V cameras   F walk   T route-test   H hide   |   %s"):format(({"CLAY","COMPOSED","REVISION"})[ph],fixed and shots[idx][3] or "WALK",fps,walkReport~="" and walkReport or city:GetAttribute("Probe") or "Engine probe pending")
end)

