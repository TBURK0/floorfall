local RS=game:GetService("ReplicatedStorage")
local Lighting=game:GetService("Lighting")
local A=game:GetService("AssetService")
local D=require(RS.Shared.OvergrownData)
local net=Instance.new("RemoteEvent",RS); net.Name="ReviewControl"
local stats=Instance.new("Folder",RS); stats.Name="ReviewStatus"
local city=Instance.new("Folder",workspace); city.Name="FLOORFALL_LOCAL_REVIEW"
local set=Instance.new("Folder",city); set.Name="Existing mesh assets"
local CC=Color3.fromRGB
local V=Vector3.new
local function block(name,v,cf,c,m,solid,parent)
 local p=Instance.new("Part"); p.Name=name; p.Anchored=true; p.CanCollide=solid~=false; p.CanQuery=solid~=false; p.CanTouch=false
 p.Size=v; p.CFrame=cf; p.Color=c; p.Material=m or Enum.Material.Concrete; p.CastShadow=solid~=false; p.Parent=parent or city
 return p
end
local function slab(n,s,pos,c,m,solid,parent) return block(n,s,CFrame.new(pos),c,m,solid,parent) end
local tarmac=CC(52,55,48)
local curb=CC(84,86,72)
local stain=CC(45,50,42)
local ruin=CC(70,74,64)
local rail=CC(68,60,46)
local ink=CC(168,158,119)
local lamp=CC(223,202,141)
local Layout={
 {name="Tenement_SiltCourt",x=-22,z=-32,yaw=-90,arch="Tenement"},
 {name="MarketArcade_RootArcade",x=22,z=-32,yaw=90,arch="Market"},
 {name="FabPlant_RailWreck",x=-22,z=8,yaw=-90,arch="Plant"},
 {name="Tenement_ShearedWing",x=22,z=8,yaw=90,arch="Tenement"},
 {name="CorpTower_RivenCrown",x=-22,z=48,yaw=-90,arch="Tower"},
 {name="MarketArcade_BrokenWalk",x=22,z=48,yaw=90,arch="Market"},
}
local colors={
 concrete={CC(130,133,112),Enum.Material.Concrete}, brick={CC(111,93,73),Enum.Material.Brick},
 zinc={CC(84,97,84),Enum.Material.Metal}, ivory={CC(145,140,114),Enum.Material.Concrete},
 rust={CC(112,87,60),Enum.Material.CorrodedMetal}, board={CC(89,93,71),Enum.Material.WoodPlanks},
 oldpaint={CC(168,155,119),Enum.Material.SmoothPlastic}, iron={CC(53,58,47),Enum.Material.CorrodedMetal},
 dark={CC(42,48,42),Enum.Material.Concrete}, darkglass={CC(32,45,38),Enum.Material.Glass},
 soot={CC(43,47,40),Enum.Material.Concrete}, fence={CC(55,64,49),Enum.Material.Metal},
 water={CC(48,58,49),Enum.Material.SmoothPlastic}, stem={CC(68,91,43),Enum.Material.Grass},
 leaf_a={CC(74,104,46),Enum.Material.Grass}, leaf_b={CC(96,119,59),Enum.Material.Grass},
 leaf_c={CC(61,84,40),Enum.Material.Grass}, glow_a={lamp,Enum.Material.Neon}
}
local function fx(klass,props)
 local o=Instance.new(klass)
 for k,v in props do o[k]=v end
 o.Parent=Lighting; return o
end
local atmosphere=fx("Atmosphere",{Density=.38,Offset=.08,Color=CC(119,143,103),Decay=CC(109,126,92),Haze=2.2})
local grade=fx("ColorCorrectionEffect",{TintColor=CC(222,233,208),Saturation=-.20,Contrast=.04})
fx("BloomEffect",{Intensity=.065,Size=10,Threshold=1.5})
local sky=Instance.new("Clouds",workspace.Terrain)
sky.Cover=.98; sky.Density=.92; sky.Color=CC(102,112,94)
local function profile(i)
 Lighting.ClockTime=15.55; Lighting.Brightness=i==1 and 1.65 or 2.1
 Lighting.ExposureCompensation=i==1 and .12 or .31
 Lighting.Ambient=i==1 and CC(87,99,79) or CC(128,135,120)
 Lighting.OutdoorAmbient=i==1 and CC(105,115,87) or CC(141,146,132)
 Lighting.EnvironmentDiffuseScale=.47; Lighting.EnvironmentSpecularScale=.33
 atmosphere.Density=i==1 and .39 or .34; atmosphere.Haze=i==1 and 2.2 or 1.53
 atmosphere.Color=i==1 and CC(119,143,103) or CC(158,170,148)
 Lighting.ColorShift_Top=CC(226,227,201)
 grade.Contrast=i==1 and .10 or .045
 stats:SetAttribute("Profile",i)
end
profile(2)
slab("Wet asphalt",V(250,1,250),V(0,-.5,7),tarmac,Enum.Material.Asphalt)
for _,x in ipairs({-31,31}) do
 slab("Sidewalk",V(50,.30,157),V(x,.15,7),curb,Enum.Material.Concrete)
 local xx=x>0 and 6.3 or -6.3
 slab("Stone curb",V(.56,.36,157),V(xx,.18,7),CC(99,99,83),Enum.Material.Concrete)
 for z=-65,81,4.2 do slab("Walkway expansion joint",V(4,.016,.059),V(xx+(xx>0 and 2.2 or -2.2),.31,z),stain,nil,false) end
end
local rng=Random.new(545405)
for i=1,38 do
 local x=(i%2==0 and -1 or 1)*rng:NextNumber(2.8,6)
 local z=rng:NextNumber(-59,80)
 local p=block("Wet road patch",V(rng:NextNumber(.56,1.5),.015,rng:NextNumber(1.1,4.0)),CFrame.new(x,.008,z)*CFrame.Angles(0,rng:NextNumber(-.5,.5),0),stain,Enum.Material.SmoothPlastic,false)
 p.Reflectance=.035
end
for i=1,14 do
 local sign=i%2==0 and 1 or -1
 local x=sign*(8+rng:NextNumber(0,4.7))
 local z=-61+i*9.6
 if math.abs(z+5)>4 and math.abs(z-14)>3 then
  for j=1,3 do
   local offset=rng:NextNumber(-1,1)
   block("Shed concrete rubble",V(.62,.4,.86),CFrame.new(x+offset,.49,z+j*.54)*CFrame.Angles(.2,rng:NextNumber(0,6),.16),ruin,nil,false)
  end
 end
end
local function sign(n,copy,x,y,z,w)
 local p=slab(n,V(w,1.45,.19),V(x,y,z),CC(57,65,53),Enum.Material.Metal,false)
 local ui=Instance.new("SurfaceGui",p); ui.Face=Enum.NormalId.Front; ui.PixelsPerStud=30; ui.LightInfluence=.15
 ui.SizingMode=Enum.SurfaceGuiSizingMode.PixelsPerStud
 local t=Instance.new("TextLabel",ui); t.Size=UDim2.fromScale(1,1); t.BackgroundTransparency=1; t.Text=copy; t.Font=Enum.Font.GothamBold; t.TextScaled=true; t.TextColor3=ink
 return p
end
sign("Entry","BLOCK 04 / TRANSFER",-6.4,2.7,-56,5.8)
local distant=Instance.new("Folder",city); distant.Name="Backdrop only"
for i=1,12 do
 local x=-81+(i-1)*15
 local z=96+(i%3)*10
 local h=13+(i*13)%25
 slab("Distant civic block",V(12,h,13),V(x,h/2,z),CC(71,79,68),nil,false,distant)
 slab("Roof block",V(4.2,3+(i%3),5.3),V(x-2,h+1.4,z+.5),CC(64,72,64),nil,false,distant)
end
for _,x in ipairs({-61,61}) do
 for z=-53,74,26 do
  local h=13+(z%15)
  slab("Edge silhouette",V(15,h,18),V(x,h/2,z),CC(64,72,64),nil,false,distant)
 end
end
local stairUp=Instance.new("Folder",city); stairUp.Name="Roof Approach"
for i=1,16 do
 local h=i*.48
 slab("Step_"..i,V(4.75,h,1.04),V(11,h*.5,-9+i*1.02),curb,Enum.Material.Concrete,true,stairUp)
end
slab("Scaffold Deck",V(5,.42,10),V(11,7.47,12.3),rail,Enum.Material.DiamondPlate,true,stairUp)
for _,x in ipairs({8.59,13.42}) do
 for _,z in ipairs({7.4,12.3,17.2}) do slab("Scaffold post",V(.19,8.6,.19),V(x,4.3,z),rail,Enum.Material.CorrodedMetal,true,stairUp) end
 slab("Scaffold guardrail",V(.14,.18,10),V(x,8.65,12.3),rail,Enum.Material.CorrodedMetal,true,stairUp)
end
local function column(name,x,z,c)
 slab(name,V(1.25,7.8,1.25),V(x,3.9,z),c,nil,true)
 slab("Sill",V(2.1,.25,2.1),V(x,.32,z),ruin,nil,true)
end
for _,x in ipairs({-7.3,7.3}) do
 column("Transit gantry",x,22,ruin)
 slab("Old traffic signal",V(.44,.95,.42),V(x,6.2,21.2),stain,Enum.Material.Metal,false)
end
slab("Gantry crossbar",V(15.8,1.3,2.4),V(0,7.5,22),ruin,nil,true)
sign("Gantry marker","TRANSFER   /   04",0,7.65,20.72,5.9)
local way=Instance.new("Folder",city); way.Name="Wayfinding pass B"
local function marker(n,copy,x,y,z,w)
 local p=sign(n,copy,x,y,z,w)
 p.Parent=way
 local line=slab("Muted painted marker",V(.16,.024,3.0),V(x,.02,z+1.3),ink,Enum.Material.SmoothPlastic,false,way)
 return p
end
marker("Scaffold sign","STAIRS  >",6.6,2.84,-5.1,4.4)
marker("Clear gate","EXIT  /  BLOCK 05",0,3.83,68.9,7.4)
marker("Cold lane","LOWER  /  TRANSFER",-.1,2.32,33.6,5.0)
local function visible(i)
 for _,p in ipairs(way:GetDescendants()) do
  if p:IsA("BasePart") then p.Transparency=i==2 and 0 or 1 elseif p:IsA("SurfaceGui") then p.Enabled=i==2 end
 end
end
visible(2)
local spawn=Instance.new("SpawnLocation",city)
spawn.Name="Street start"; spawn.Size=V(4,.2,4); spawn.CFrame=CFrame.new(0,.11,-63)*CFrame.Angles(0,math.pi,0)
spawn.Transparency=1; spawn.Anchored=true; spawn.CanCollide=false; spawn.Neutral=true; spawn.Duration=0
local materialSource=game:GetService("ServerStorage"):FindFirstChild("TexSA")
local total,success,fail=0,0,0
local entries={}
for _,lot in ipairs(Layout) do
 local cf=CFrame.new(lot.x,.3,lot.z)*CFrame.Angles(0,math.rad(lot.yaw),0)
 local m=Instance.new("Model",set); m.Name=lot.name
 local defs=assert(D[lot.name],"Missing existing template "..lot.name)
 local fallback=Instance.new("Folder",m); fallback.Name="Fallback (visible if failed)"
 local h=lot.arch=="Tower" and 30 or (lot.arch=="Market" and 10 or (lot.arch=="Plant" and 15 or 16))
 local function b(n,size,pos,col,colEnabled,parent)
  return block(n,size,cf*CFrame.new(pos),col,nil,colEnabled,parent)
 end
 b("Proxy Walkable plot",V(29.42,.22,29.42),V(0,.11,0),curb,true)
 -- Conservative simple collision; keep the market's interior and the scaffold route open.
 local proxies={}
 if lot.arch=="Market" then
  proxies={{V(9.3,h,20),V(-8,h/2,1.25)},{V(9.3,h,20),V(8,h/2,1.25)}}
 elseif lot.arch=="Plant" then
  proxies={{V(15,9.5,14),V(4.7,4.75,2.7)},{V(3.8,2.9,9.6),V(-8.8,1.45,-3.1)}}
 else
  proxies={{V(16.2,h,17.5),V(2,h/2,1.1)}}
 end
 for _,pair in ipairs(proxies) do
  local p=b("Collision proxy",pair[1],pair[2],ruin,true); p.Transparency=1
  b("Proxy mass",pair[1],pair[2],ruin,false,fallback)
 end
 for _,def in ipairs(defs) do
  table.insert(entries,{model=m,cf=cf,def=def,fallback=fallback})
 end
 lot.fallback=fallback; lot.model=m; lot.defs=#defs
 total+=#defs
end
stats:SetAttribute("Requested",total); stats:SetAttribute("Loaded",0); stats:SetAttribute("Failed",0)
local at=0
local function refresh()
 stats:SetAttribute("Loaded",success); stats:SetAttribute("Failed",fail)
end
for worker=1,20 do
 task.spawn(function()
  while at<#entries do
   at+=1; local e=entries[at]; local d=e.def
   local ok,mesh=pcall(A.CreateMeshPartAsync,A,Content.fromUri(d.mesh))
   if ok and mesh then
    mesh.Name=d.mat
    mesh.Size=d.size; mesh.CFrame=e.cf*CFrame.new(d.pos); mesh.Anchored=true
    mesh.CanCollide=false; mesh.CanQuery=false; mesh.CanTouch=false
    local c=colors[d.mat] or colors.dark
    mesh.Color=c[1]; mesh.Material=c[2]; mesh.CastShadow=not string.find(d.mat,"leaf") and d.mat~="water"
    local sa=d.tex and materialSource and materialSource:FindFirstChild(d.mat)
    if sa then
     mesh.Color=CC(210,215,193)
     sa:Clone().Parent=mesh
    end
    mesh.Parent=e.model
    e.model:SetAttribute("Loaded",(e.model:GetAttribute("Loaded") or 0)+1)
    success+=1
   else
    e.model:SetAttribute("Failed",(e.model:GetAttribute("Failed") or 0)+1)
    fail+=1
    if fail<=3 then warn("[REVIEW] Existing asset failed",d.mesh,mesh) end
   end
   refresh()
  end
 end)
end
task.spawn(function()
 while success+fail<total do task.wait(.25) end
 for _,lot in pairs(Layout) do
  if (lot.model:GetAttribute("Loaded") or 0)==lot.defs then lot.fallback:Destroy() end
 end
 stats:SetAttribute("Complete",true)
 print(("[REVIEW] Requested %d existing asset chunks; resolved %d; failed %d"):format(total,success,fail))
end)
net.OnServerEvent:Connect(function(_,n)
 if n==1 or n==2 then profile(n); visible(n) end
end)

