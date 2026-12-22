local W = workspace
local L = game:GetService("Lighting")
local V = Vector3.new
local stage=Instance.new("Folder",W); stage.Name="PhotoCornerRoute"
local function box(name,lo,hi,color,mat)
 local p=Instance.new("Part")
 p.Name=name;p.Anchored=true;p.Size=hi-lo;p.Position=(lo+hi)/2;p.Color=Color3.fromRGB(table.unpack(color));p.Material=mat;p.Parent=stage
 return p
end
box("Asphalt road",V(20,-1,-58),V(71,-.21,83),{63,62,56},Enum.Material.Asphalt)
box("Hero floor support",V(-22,-1,-18),V(15,0,21),{81,79,69},Enum.Material.Concrete)
box("Footway facing the street",V(15,-1,-52),V(20,0,61),{134,128,110},Enum.Material.Concrete)
box("Footway wraps the hero",V(-24,-1,-20.5),V(15,0,-15),{134,128,110},Enum.Material.Concrete)
box("Quiet right side pad",V(45,-1,-58),V(63,0,83),{99,96,82},Enum.Material.Concrete)
local s=Instance.new("SpawnLocation",stage);s.Anchored=true;s.Size=V(2,.1,2);s.Position=V(8,.08,-18);s.Transparency=1;s.CanCollide=false;s.Duration=0
L.ClockTime=15.2;L.Brightness=2.0
L.Ambient=Color3.fromRGB(113,110,101)
L.OutdoorAmbient=Color3.fromRGB(137,136,119)
local a=Instance.new("Atmosphere",L);a.Density=.29;a.Haze=1.1;a.Color=Color3.fromRGB(165,179,162)
task.delay(12,function()
 local p=RaycastParams.new()
 p.FilterType=Enum.RaycastFilterType.Include
 p.FilterDescendantsInstances={stage}
 local dry,head,total=0,0,0
 for _,pt in ipairs({V(8,0,-18),V(15.8,0,-18),V(17.8,0,-17),V(17.8,0,-14),V(17.8,0,-8),V(17.8,0,0),V(17.8,0,8),V(17.8,0,15),V(17.8,0,20)}) do
  total+=1
  if W:Raycast(pt+V(0,1,0),V(0,-2,0),p) then dry+=1 end
  if not W:Raycast(pt+V(0,.6,0),V(0,5,0)) then head+=1 end
 end
 local meshCount=0;for _,o in ipairs(W:GetDescendants())do if o:IsA("MeshPart") then meshCount+=1 end end
 print(string.format("[PHOTO CORNER ENGINE] floor %d/%d / headroom %d/%d / present mesh parts %d",dry,total,head,total,meshCount))
end)
