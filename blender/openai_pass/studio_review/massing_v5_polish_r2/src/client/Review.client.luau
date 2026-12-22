local P=game:GetService("Players").LocalPlayer
local RS=game:GetService("ReplicatedStorage")
local I=game:GetService("UserInputService")
local G=game:GetService("StarterGui")
for _,t in ipairs({Enum.CoreGuiType.Chat,Enum.CoreGuiType.PlayerList,Enum.CoreGuiType.Backpack,Enum.CoreGuiType.Health})do pcall(G.SetCoreGuiEnabled,G,t,false) end
local root=workspace:WaitForChild("Massing V1 reopened")
local modes=RS:WaitForChild("MassingMode")
local cam=workspace.CurrentCamera
local views=root:WaitForChild("Views")
local v=Vector3.new
local busy=false
local runService=game:GetService("RunService")
local stats=game:GetService("Stats")
local function memory()
 local ok, mb=pcall(function() return stats:GetTotalMemoryUsageMb() end)
 return ok and string.format("%.1f",mb) or "unavailable"
end
local function frame(k)
 cam=workspace.CurrentCamera
 local c=views:GetAttribute(k)
 if c then P.CameraMode=Enum.CameraMode.Classic;cam.CameraType=Enum.CameraType.Scriptable;cam.FieldOfView=64;cam.CFrame=c;cam.Focus=c*CFrame.new(0,0,-24) end
end
local function avatar()
 local char=P.Character or P.CharacterAdded:Wait()
 return char,char:WaitForChild("Humanoid")
end
local function test(a,b,label)
 if busy then return end
 if root:GetAttribute("Mode")~="V1" then print("[V4 WALK] enable V1 first");return end
 if not a or not b then print("[V4 WALK] "..label.." no clear route found");return end
 busy=true
 local ch,h=avatar()
 ch:PivotTo(CFrame.new(a+v(0,3.0,0)))
 h.WalkSpeed=13
 local function go(p)
  h:MoveTo(p)
  local ok=h.MoveToFinished:Wait()
  local at=ch:GetPivot().Position
  return ok and (v(at.X,0,at.Z)-v(p.X,0,p.Z)).Magnitude<2.5
 end
 local samples={}
 local conn
 local startMemory=memory()
 local weather=script.Parent:FindFirstChild("Weather")
 local startMode=weather and weather:GetAttribute("ReviewWeatherMode") or "unknown"
 if label=="street" then
  conn=runService.RenderStepped:Connect(function(dt) if #samples<1800 then samples[#samples+1]=dt*1000 end end)
 end
 local o=go(b);local back=o and go(a)
 if conn then
  conn:Disconnect()
  table.sort(samples);local n=#samples
  local applied="unavailable"
  pcall(function() applied=UserSettings():GetService("UserGameSettings").SavedQualityLevel.Name end)
  if n>0 then
   print(string.format("[V5 PERF] route=street mode=%s endMode=%s qualityPreference=%s viewport=%dx%d n=%d medianMs=%.2f p95Ms=%.2f clientMemoryMb=%s/%s",startMode,weather and weather:GetAttribute("ReviewWeatherMode") or "unknown",applied,cam.ViewportSize.X,cam.ViewportSize.Y,n,samples[math.ceil(n*.5)],samples[math.ceil(n*.95)],startMemory,memory()))
  end
 end
 print(("[V4 WALK] %s out=%s back=%s"):format(label,tostring(o),tostring(back)))
 busy=false
end
I.InputBegan:Connect(function(ev,typed)
 if typed then return end
 local k=ev.KeyCode
 if k==Enum.KeyCode.Z then frame("Street")
 elseif k==Enum.KeyCode.X then frame("Terrace")
 elseif k==Enum.KeyCode.E then frame("Edge")
 elseif k==Enum.KeyCode.R then frame("Approach")
 elseif k==Enum.KeyCode.C then frame("Shop")
 elseif k==Enum.KeyCode.V then frame("Pocket")
 elseif k==Enum.KeyCode.B then
  local clouds=workspace.Terrain:FindFirstChildOfClass("Clouds")
  if clouds then clouds.Enabled=not clouds.Enabled
   print("[V4 CAPTURE] temporary local cloud draw="..tostring(clouds.Enabled))
  end
 elseif k==Enum.KeyCode.Three then modes:FireServer("Before")
 elseif k==Enum.KeyCode.Four then modes:FireServer("V1")
 elseif k==Enum.KeyCode.F then local ch,h=avatar();cam.CameraType=Enum.CameraType.Custom;cam.CameraSubject=h;P.CameraMode=Enum.CameraMode.LockFirstPerson
 elseif k==Enum.KeyCode.T then task.spawn(test,views:GetAttribute("WalkA"),views:GetAttribute("WalkB"),"street")
 elseif k==Enum.KeyCode.Y then task.spawn(test,views:GetAttribute("RoofA"),views:GetAttribute("RoofB"),"terrace") end
end)
task.wait(.8)
frame("Street")