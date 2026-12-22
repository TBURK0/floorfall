local P=game:GetService("Players").LocalPlayer
local I=game:GetService("UserInputService")
local W=workspace
local G=game:GetService("StarterGui")
for _,item in ipairs({Enum.CoreGuiType.Chat,Enum.CoreGuiType.PlayerList,Enum.CoreGuiType.Backpack}) do pcall(G.SetCoreGuiEnabled,G,item,false) end
local V=Vector3.new
local axes={
 [Enum.KeyCode.Z]={V(37,13.5,-77),V(37,13.5,100),math.deg(2*math.atan(720/2200))},
 [Enum.KeyCode.X]={V(25,5.3,-21),V(11,8,0),math.deg(2*math.atan(math.tan(math.rad(34))*9/16))},
 [Enum.KeyCode.C]={V(26,5.3,22),V(12,7.5,1),math.deg(2*math.atan(math.tan(math.rad(34))*9/16))}
}
local pins={V(8,0,-18),V(17.8,0,-18),V(17.8,0,-9),V(17.8,0,8),V(17.8,0,20)}
local busy=false
local function setCam(key)
 local cam=W.CurrentCamera
 local d=axes[key]
 if d then
  P.CameraMode=Enum.CameraMode.Classic;cam.CameraType=Enum.CameraType.Scriptable;cam.FieldOfView=d[3];cam.CFrame=CFrame.lookAt(d[1],d[2]);cam.Focus=CFrame.new(d[2])
 else
  cam.CameraType=Enum.CameraType.Custom;cam.FieldOfView=68;P.CameraMode=Enum.CameraMode.LockFirstPerson
  local h=P.Character and P.Character:FindFirstChildOfClass("Humanoid")
  if h then cam.CameraSubject=h end
 end
end
local function test()
 if busy then return end
 busy=true
 local char=P.Character or P.CharacterAdded:Wait()
 local h=char:WaitForChild("Humanoid")
 char:PivotTo(CFrame.new(pins[1]+V(0,3,0)))
 h.WalkSpeed=14
 local tests={}
 local function move(k)
  h:MoveTo(pins[k])
  local hit=h.MoveToFinished:Wait()
  tests[#tests+1]=tostring(k)..":"..(hit and "PASS" or "FAIL")
  return hit
 end
 for i=2,#pins do if not move(i) then break end end
 if #tests==#pins-1 then for i=#pins-1,1,-1 do if not move(i) then break end end end
 print("[PHOTO CORNER AVATAR] "..table.concat(tests," / "))
 busy=false
end
I.InputBegan:Connect(function(key,processed)
 if processed then return end
 if axes[key.KeyCode] or key.KeyCode==Enum.KeyCode.F then setCam(key.KeyCode) elseif key.KeyCode==Enum.KeyCode.T then task.spawn(test) end
end)
task.defer(setCam,Enum.KeyCode.X)
