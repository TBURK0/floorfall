-- V5 local-only pilot effects. No network calls, new lights, assets or physics.
local RunService=game:GetService("RunService")
local Input=game:GetService("UserInputService")
local RS=game:GetService("ReplicatedStorage")
local W=require(RS:WaitForChild("Shared"):WaitForChild("Weather"))
local root=workspace:WaitForChild("Massing V1 reopened")
local dressing=root:WaitForChild("V4 Serviced and Patched",12)
if not dressing then
 for _,c in ipairs(root:GetChildren()) do if c:GetAttribute("VisiblePieces") then dressing=c;break end end
end
if not dressing then warn("[V5 EFFECTS] no existing service assemblies");return end
local warm=dressing:FindFirstChild("Meter and patched service run")
local cool=dressing:FindFirstChild("Opposite maintenance vent")
local face=warm and warm:FindFirstChild("Clouded register face")
local vent=cool and cool:FindFirstChild("Shallow duct chassis")
if not (face and vent) then warn("[V5 EFFECTS] exact approved V4 anchors missing");return end
local normal=cool:GetAttribute("Outward")
local along=Vector3.yAxis:Cross(normal)
local o=vent.Position+normal*(vent.Size.Z*.55)
local anchor={origin=o,normal=normal,street=along,floorOffset=1.75}
local vs=Instance.new("Folder")
vs.Name="V5 local weather pool";vs.Parent=root
local rain,steam={},{}
local roofTest=RaycastParams.new()
roofTest.FilterType=Enum.RaycastFilterType.Include
roofTest.FilterDescendantsInstances={root}
roofTest.RespectCanCollide=true
local visible,clipped=0,0
local function underCover(low,high)
 return workspace:Raycast(low,high-low,roofTest) or workspace:Raycast(high,Vector3.yAxis*120,roofTest)
end
local function coverProof()
 local include=RaycastParams.new()
 include.FilterType=Enum.RaycastFilterType.Include;include.FilterDescendantsInstances={root}
 include.RespectCanCollide=true
 local hit=workspace:Raycast(o+normal*.8,-normal*3,include)
 if not hit then print("[V5 POLISH] shelterPositive=unverified no solid wall found");return end
 local inside=hit.Position-normal*.6
 local side=workspace:Raycast(inside+Vector3.yAxis*119,Vector3.yAxis*-120,include)
 if not side or side.Position.Y<inside.Y then print("[V5 POLISH] shelterPositive=unverified no covering roof found");return end
 local top=side.Position.Y
 -- Cast at the actual cover from the street-facing edge across the roof lip,
 -- even if the solid mass means a below-roof cast would start inside the hit part.
 local found=underCover(inside+Vector3.yAxis*(top-inside.Y+1),inside+Vector3.yAxis*(top-inside.Y-1))
 print(string.format("[V5 POLISH] shelterPositive=%s probe=%s",tostring(found~=nil),found and found.Instance.Name or "none"))
end
local function part(name,mat,color,shape)
 local p=Instance.new("Part")
 p.Name=name;p.Material=mat;p.Color=color;p.Shape=shape
 p.Anchored=true;p.CanTouch=false;p.CanQuery=false;p.CanCollide=false;p.CastShadow=false;p.Transparency=1
 p.Parent=vs
 return p
end
for i=1,W.RAIN_CAP do
 rain[i]=part("Rain strand "..i,Enum.Material.SmoothPlastic,Color3.fromRGB(156,163,155),Enum.PartType.Block)
end
for i=1,W.STEAM_CAP do
 local host=part("Steam plume sample "..i,Enum.Material.SmoothPlastic,Color3.new(1,1,1),Enum.PartType.Ball)
 host.Size=Vector3.new(.01,.01,.01)
 local plane=Instance.new("BillboardGui");plane.Name="Soft steam silhouette";plane.Adornee=host
 plane.AlwaysOnTop=false;plane.MaxDistance=44;plane.Parent=host
 local cells={}
 for j=1,4 do
  local f=Instance.new("Frame");f.Name="Vapor layer "..j
  local inset=(j-1)*.092
  f.Size=UDim2.fromScale(1-inset*2,(.74-inset*1.25))
  f.Position=UDim2.fromScale(inset,.15+inset*.70)
  f.BackgroundColor3=Color3.fromRGB(189,191,182);f.BackgroundTransparency=1;f.BorderSizePixel=0;f.Parent=plane
  local corner=Instance.new("UICorner");corner.CornerRadius=UDim.new(1,0);corner.Parent=f
  local fade=Instance.new("UIGradient");fade.Rotation=95
  fade.Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,.96),NumberSequenceKeypoint.new(.33,.28),NumberSequenceKeypoint.new(.57,0),NumberSequenceKeypoint.new(.80,.43),NumberSequenceKeypoint.new(1,1)})
  fade.Parent=f
  cells[j]=f
 end
 steam[i]={host=host,plane=plane,cells=cells}
end
local base=face.Color
local neutral=Color3.fromRGB(173,164,127)
local samples={rain={},steam={}}
local t=0
local mode="standard"
local function stamp(modeNow)
 print(string.format("[V5 MODE] mode=%s t=%.2f rain=%d steam=%d fixture=%s",modeNow,t,#samples.rain,#samples.steam,face.Name))
end
local function apply()
 local active=dressing:IsDescendantOf(workspace) and mode or "off"
 W.describe(anchor,t,active,samples)
 local drift=(Vector3.yAxis+normal*.11+along*.083).Unit
 visible,clipped=0,0
 for i,p in ipairs(rain) do
  local s=samples.rain[i]
  if s then
   local low=s.position-drift*(s.length*.5+.04)
   local high=s.position+drift*(s.length*.5+.04)
   local above=underCover(low,high)
   if above then
    clipped+=1;p.Transparency=1
   else
    visible+=1
    p.Size=Vector3.new(.039,s.length,.039)
    local right=along:Cross(drift).Unit
    p.CFrame=CFrame.fromMatrix(s.position,right,drift)
    p.Transparency=1-s.alpha
   end
  else p.Transparency=1 end
 end
 for i,r in ipairs(steam) do
  local s=samples.steam[i]
  r.plane.Enabled=s~=nil
  if s then
   r.host.Position=s.position;r.plane.Size=UDim2.new(s.width,0,s.height,0)
   for j,layer in ipairs(r.cells) do layer.BackgroundTransparency=1-s.alpha*(.47+.12*j) end
  end
 end
 face.Color=base:Lerp(neutral,samples.indicator)
end
local function set(m)
 mode=m;script:SetAttribute("ReviewWeatherMode",mode);apply();stamp(mode)
end
Input.InputBegan:Connect(function(e,processed)
 if processed then return end
 if e.KeyCode==Enum.KeyCode.One then set("off")
 elseif e.KeyCode==Enum.KeyCode.Two then set("standard")
 elseif e.KeyCode==Enum.KeyCode.M then set(mode=="standard" and "reduced" or mode=="reduced" and "off" or "standard")
 elseif e.KeyCode==Enum.KeyCode.J then
  local s=samples.rain[1]
  print(string.format("[V5 POLISH] visibleRain=%d roofBlocked=%d",visible,clipped))
  print(string.format("[V5 SAMPLE] mode=%s t=%.2f rain=%d steam=%d alpha=%.3f first=%s",mode,t,#samples.rain,#samples.steam,samples.indicator,s and tostring(s.position) or "off"))
 end
end)
Input.InputBegan:Connect(function(e,processed) if not processed and e.KeyCode==Enum.KeyCode.K then coverProof() end end)
local step=0
RunService.Heartbeat:Connect(function(dt)
 t=t+dt;step=step+dt
 if step>=1/30 then
  step=step-1/30
  apply()
 end
end)
set(mode)

