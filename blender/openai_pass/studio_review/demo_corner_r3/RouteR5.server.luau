-- Floorfall photo corner, reference-derived native look-development.
-- World source uses the signed Blender axes (+X east, +Z along street); V mirrors X once.
local W,L=workspace,game:GetService("Lighting")
local V=function(x,y,z)return Vector3.new(-x,y,z)end
local C=Color3.fromRGB
local M=Enum.Material
local hero=assert(W:FindFirstChild("ImportedPhotoCorner"))
local root=Instance.new("Folder",W);root.Name="PhotoCornerRoute"
local geo=Instance.new("Folder",root);geo.Name="Step-free support and contextual buildings"
local detail=Instance.new("Folder",root);detail.Name="Water paths and service details"
local rng=Random.new(814)
local function box(host,name,x,y,z,sx,sy,sz,col,mat,collision)
 local p=Instance.new("Part")
 p.Name=name;p.Size=Vector3.new(sx,sy,sz);p.CFrame=CFrame.new(V(x,y,z));p.Color=col
 p.TopSurface=Enum.SurfaceType.Smooth;p.BottomSurface=Enum.SurfaceType.Smooth
 p.Material=mat;p.Anchored=true;p.CanCollide=collision==true;p.CanTouch=false;p.CanQuery=collision==true
 p.Parent=host;return p
end
local function rod(host,name,a,b,w,col,mat)
 local p=box(host,name,0,0,0,w,w,(b-a).Magnitude,col,mat)
 p.CFrame=CFrame.lookAt((a+b)/2,b)
 return p
end
local brickA=C(124,85,65);local brickB=C(79,69,56)
local stone=C(121,116,96);local iron=C(46,49,43);local wet=C(42,45,40)
local curb=C(107,105,90);local sidewalk=C(101,99,86)
local m={
 [1]={M.Brick,brickA},[2]={M.Brick,brickB},[3]={M.Sandstone,C(100,94,77)},
 [4]={M.Limestone,C(126,119,102)},[5]={M.Metal,C(63,59,50)},[6]={M.Metal,C(59,66,57)},
 [7]={M.Concrete,C(39,41,36)},[8]={M.SmoothPlastic,C(51,62,58)},[9]={M.SmoothPlastic,C(75,81,67)},
 [10]={M.Metal,C(69,70,59)},[12]={M.Concrete,sidewalk},[16]={M.Cobblestone,C(59,62,52)},
 [17]={M.Brick,C(70,58,46)},[18]={M.Brick,C(65,60,48)}
}
for _,p in ipairs(hero:GetDescendants()) do if p:IsA("MeshPart") then
 local k=tonumber(p.Name:match("^%d+"));local d=m[k]
 assert(d,"Photo mesh role unmapped: "..p.Name)
 p.Material=d[1];p.Color=d[2];p.CastShadow=true
 p.Reflectance=(k==8 and .067) or (k==9 and .019) or 0
 if k==8 then p.Color=C(42,50,47) end
 if k==9 then p.Color=C(62,66,56) end
end end
-- Continuous pavement terminates well outside all locked views; explicit footway wraps the hero.
box(geo,"Underlying paved district",32,-1.17,0,540,1.4,675,C(70,69,59),M.Asphalt,true)
box(geo,"Asphalt spine",37,-.66,0,31.2,1.05,484,C(61,62,56),M.Asphalt,true)
box(geo,"Hero dry sidewalk",17.75,-.38,51,7.5,.76,170,sidewalk,M.Concrete,true)
box(geo,"Hero corner return sidewalk",-3.1,-.38,-17.67,34.2,.76,7.34,sidewalk,M.Concrete,true)
box(geo,"Hero shell support",-.4,-.415,.4,28.9,.83,29,sidewalk,M.Concrete,true)
box(geo,"Opposing sidewalk",55.37,-.38,39,6.14,.76,172,sidewalk,M.Concrete,true)
box(geo,"Left curb",21.46,-.083,51,.34,.17,170,curb,M.Limestone,true)
box(geo,"Right curb",52.48,-.083,39,.31,.17,172,curb,M.Limestone,true)
box(geo,"Corner return curb",-3.10,-.083,-21.4,34.4,.17,.31,curb,M.Limestone,true)
local function facade(x,z,w,h,bank,k)
 local facing=bank==1 and -1 or 1
 local front=x+8*facing
 local function f(name,u,y,d,su,sy,sd,col,mat,solid)
  return box(geo,name,front+facing*d,y,z+u,sd,sy,su,col,mat,solid)
 end
 local dark=k%2==0 and C(74,70,58) or C(86,74,61)
 local bays=k%4==1 and 3 or (k%4==3 and 5 or 4)
 local wip=(w-3)/bays
 local rise=k%3==0 and 6.79 or (k%3==1 and 6.14 or 6.46)
 local plinth=k%3==0 and 1.48 or 1.22
 local massMat=k==8 and M.Brick or (k%3==1 and M.Concrete or M.Brick)
 -- True cut-through to recessed rear panel: continuous masonry between apertures, not black cards.
 box(geo,"Context backing shell "..k,x-facing*.45,h/2,z,14.8,h,w,dark,massMat,true)
 local levels=math.floor((h-2)/rise)
 local last=0
 for tier=0,levels-1 do
  local bottom=tier*rise+plinth
  local wh=tier==0 and (k%4==1 and 3.58 or 3.12) or (k%4==1 and 3.73 or 3.22)
  local top=bottom+wh
  f("Masonry spandrel",0,(last+bottom)/2,-.34,w,bottom-last,.70,dark,massMat,true)
  f("Left end bearing pier",-w/2+.75,(bottom+top)/2,-.34,1.5,wh,.70,dark,massMat,true)
  f("End-corner bearing pier",w/2-.75,(bottom+top)/2,-.34,1.5,wh,.70,dark,massMat,true)
  for j=1,bays do
   local u=-w/2+1.5+wip*(j-.5)
   f("Bearing pier between bays",u-wip*.34,(bottom+top)/2,-.34,wip*.32,wh,.70,dark,massMat,true)
   local g=((j+2*tier+3*k)%7)
   f("Recessed sash glass",u+wip*.16,(bottom+top)/2,-.79,wip*.66,wh,.09,C(37+g*4,43+g*4,39+g*3),M.SmoothPlastic)
   if tier==0 and (j==2 and k%2==0) then
    f("Closed ground panel set behind the masonry",u+wip*.16,(bottom+top)/2,-.67,wip*.57,wh*.9,.10,C(53,56,49),M.Metal)
    f("Old panel head rail",u+wip*.16,top-.20,-.54,wip*.62,.17,.17,iron,M.Metal)
   end
   f("Dark sash meeting rail",u+wip*.16,(bottom+top)/2,-.65,wip*.67,.11,.12,iron,M.Metal)
   f("Long masonry sill",u+wip*.16,bottom-.08,-.035,wip*.70,.16,.53,stone,M.Limestone)
   f("Ledge drip body",u+wip*.16,top+.14,-.14,wip*.71,.25,.36,dark,massMat)
  end
  last=top
 end
 f("Top spandrel",0,(h+last)/2,-.34,w,h-last,.70,dark,massMat,true)
 f("Cap and drain edge",0,h-.25,.18,w+.21,.51,.8,stone,M.Concrete,true)
 if k%3~=2 then
  f("Deep top cornice shadow line",0,h-.91,.075,w+.23,.23,.67,C(63,62,53),M.Concrete)
  f("Continuous stone floor datum",0,rise-.12,.02,w+.10,.23,.39,stone,M.Concrete)
  for _,hand in ipairs({-1,1}) do
   f("Joined end pier relief",hand*(w*.5-.38),h*.47,.034,.60,h*.94,.16,dark,massMat)
  end
 end
 if k%3==0 then
  box(geo,"Roof stair headhouse "..k,x-.8,h+2.5,z+w*.22,6.8,5,6.6,dark,massMat,true)
  local tank=box(geo,"Elevated tank "..k,x+1,h+5.1,z-w*.21,4.6,4.2,4.2,C(81,76,56),M.CorrodedMetal)
  tank.Shape=Enum.PartType.Cylinder;tank.CFrame*=CFrame.Angles(0,0,math.pi/2)
  for _,dx in ipairs({-1.4,1.4}) do for _,dz in ipairs({-1.42,1.42}) do
   box(detail,"Tank cradle leg",x+1+dx,h+1.6,z-w*.21+dz,.15,3.2,.15,iron,M.CorrodedMetal)
  end end
 end
end
for k,s in ipairs({{-31,24,26},{-4,27,29},{22.8,24,31},{52,31,25},{86,33,34},{121,32,26},{155,32,20}}) do
 facade(65,s[1],s[2],s[3],1,k)
end
for k,s in ipairs({{-45,27,27},{27.7,23,22},{54,24,30},{80,23,25},{104,21,28},{129,22,23},{156,23,19}}) do
 facade(5.4,s[1],s[2],s[3],-1,k+7)
end
-- Interlocking distant silhouette: backs both forward and reverse view with lower foreground at junctions.
for i,t in ipairs({{4,201,29,31},{26,212,15,27},{48,222,20,22},{71,218,34,30},{90,211,30,27},
 {0,-164,24,36},{26,-187,18,32},{51,-176,23,28},{71,-181,28,35},{94,-196,21,30},
 {-18,218,19,30},{-21,-181,25,33},{108,217,26,29},{125,-177,31,32}}) do
 local x,z,h,w=table.unpack(t)
 local cc=C(99+i%3*7,102+i%3*5,93+i%3*5)
 box(geo,"Distant office silhouette "..i,x,h/2,z,w,h,12,cc,M.Concrete,true)
 box(geo,"Distant terraced rooftop bulkhead "..i,x+w*.11,h+2.3,z,7,4.6,10,cc,M.Concrete,true)
 local face=z+(z>0 and -6.02 or 6.02)
 local floor=3.7+i%3*.64
 local distantGlass=C(80,87,77)
 for y=floor,h-2,5.9+i%2*.30 do
  local bays=i%2==0 and 5 or 4
  for j=1,bays do
   local bx=x-w*.38+(j-1)*(w*.76/(bays-1))
   box(detail,"Muted distant opening",bx,y,face,w/(bays*2.17),1.94,.054,distantGlass,M.SmoothPlastic)
  end
 end
 box(detail,"Distant roof sill",x,h-.22,face,w+.17,.25,.26,cc,M.Concrete)
end

-- Native ground treatment: discontinuous repairs, water along gutter, litter on the outside of the walk lane.
for z=-25,145,5 do
 box(detail,"Sidewalk transverse expansion joint",17.75,.006,z,6.9,.013,.046,C(79,77,66),M.Concrete)
 box(detail,"Opposite sidewalk expansion joint",55.37,.006,z,5.8,.013,.046,C(78,78,67),M.Concrete)
end
for _,x in ipairs({36.77,37.26}) do for z=-33,165,4.8 do
 local len=rng:NextNumber(3.18,4.78)
 box(detail,"Worn centerline",x,-.128,z,.118,.013,len,C(136,123,75),M.Asphalt)
end end
for i=1,26 do
 local side=i%2==1
 local x=(side and 21.95 or 52.05)+rng:NextNumber(-.13,.12);local z=rng:NextNumber(-39,136)
 local l=rng:NextNumber(.7,3.8)
 for j=1,4 do
  local p=box(detail,"Collected gutter water",x+rng:NextNumber(-.17,.50),-.121,z+rng:NextNumber(-.55,.55),.009,rng:NextNumber(.24,1.15),l*rng:NextNumber(.48,1),wet,M.SmoothPlastic)
  p.Shape=Enum.PartType.Cylinder;p.CFrame*=CFrame.Angles(0,0,math.pi/2)
  p.Reflectance=.08;p.CastShadow=false
 end
end
for i=1,14 do
 local z=-18+i*4.9+rng:NextNumber(-1,1);local edge=i%3==0 and 15.46 or 21.04
 local count=rng:NextInteger(2,5)
 for j=1,count do
  local y=rng:NextNumber(.035,.079);local tone=rng:NextInteger(60,105)
  local p=box(detail,j==count and "Crushed packaging edge" or "Gutter brick and leaf fragments",
   edge+rng:NextNumber(-.18,.20),y*.5,z+rng:NextNumber(-1,1),rng:NextNumber(.13,.39),y,rng:NextNumber(.09,.26),
   C(tone,tone-rng:NextInteger(4,14),tone-24),j==count and M.Cardboard or M.Slate)
  p.CFrame*=CFrame.Angles(0,rng:NextNumber(0,3.14),0)
 end
end
for _,z in ipairs({-17.1,15.4,43.1}) do
 box(detail,"Gutter catch basin surround",21.93,-.111,z,.63,.026,1.23,C(66,65,54),M.Concrete)
 box(detail,"Gutter catch basin cavity",21.96,-.096,z,.50,.020,1.04,C(34,37,31),M.Metal)
 for i=1,8 do box(detail,"Catch basin steel rib",21.96,-.084,z-.5+i*.114,.48,.033,.036,iron,M.CorrodedMetal) end
end
-- Only dress uninterrupted masonry: opening data taken directly from authored A geometry.
-- Restitch a thin isolated repair in alternating brick courses, lateral first, then ground runoff.
local frontX=14.006
for _,patch in ipairs({{-13.46,-12.62,1.3,4.9},{-1.90,-.16,1.15,4.9},{12.67,13.78,1.18,4.9},{-13.4,-12.4,7.85,11.75}}) do
 local a,b,lo,hi=table.unpack(patch)
 local h=.278
 for j=0,math.floor((hi-lo)/h) do
  for u=a-(j%2==1 and .21 or 0),b,.52 do
   local l,r=math.max(a,u),math.min(b,u+.48)
   if r-l>.09 then
    local g=rng:NextInteger(-10,11)
    local d=box(detail,"Mixed repointed pressed brick",frontX+.018,lo+j*h,(l+r)/2,.058,.249,r-l,C(107+g,79+g,63+g),M.Brick)
    d.CastShadow=false
   end
  end
 end
end
local wall=14.009
for _,u in ipairs({-12.38,11.87}) do
 local discharge=(u<0 and -13.19 or 12.94)
 local y=3.85+rng:NextNumber(0,.19)
 -- Ends and couplers meet the installed brick verge rather than hanging from sky.
 rod(detail,"Low utility feed anchored on brick",V(wall+.13,.7,discharge),V(wall+.13,y,discharge),.087,C(63,64,52),M.CorrodedMetal)
 for _,k in ipairs({1.02,2.0,3.26}) do
  box(detail,"Steel clipped pipe wall bracket",wall+.11,k,discharge,.23,.10,.236,C(62,62,51),M.CorrodedMetal)
 end
 for j=1,5 do
  local g=rng:NextInteger(-4,5)
  local p=box(detail,"Localized damp against service pipe",wall+.008,.23+j*.10,discharge+rng:NextNumber(-.19,.19),.038,rng:NextNumber(.11,.24),rng:NextNumber(.26,.57),C(62+g,68+g,48+g),M.Brick)
  p.CastShadow=false
 end
end
-- One rare pale fixture: lens and shadowed downwash are children of its fitted service hood.
local x,z,y=14.66,-2.44,6.10
box(detail,"Hand-bent cast rain hood",x,y,z,.50,.23,1.11,C(49,49,39),M.CorrodedMetal)
box(detail,"Tapered fixture mounting foot",14.18,y,z,.37,.36,.72,C(58,57,47),M.CorrodedMetal)
local lens=box(detail,"Frosted pale industrial lamp glass",x+.05,y-.14,z,.38,.079,.84,C(219,207,154),M.SmoothPlastic)
lens.CFrame=CFrame.lookAt(V(x+.05,y-.14,z),V(15.01,1.02,z-.21))
local light=Instance.new("SpotLight",lens)
light.Name="Pale yellow localized downwash";light.Color=C(246,226,175);light.Brightness=4.1;light.Range=13
light.Angle=73;light.Shadows=true;light.Face=Enum.NormalId.Front
-- Capillary staining pools beneath the blocked shop threshold; stair and clear walk remain unaltered.
local zEnd=-3.47
local joint=box(detail,"Sill runoff wet band",14.59,.012,zEnd,1.16,.025,2.31,C(66,68,57),M.Concrete)
joint.CastShadow=false
for j=1,9 do
 local u=zEnd+rng:NextNumber(-1.03,.86)
 local dr=rng:NextNumber(.19,.65)
 local p=box(detail,"Dirty runoff raked from sill",14.57+dr*.5,.029,u,dr,.018,rng:NextNumber(.07,.24),C(57,60,48),M.Slate)
 p.CFrame*=CFrame.Angles(0,rng:NextNumber(-.25,.25),0);p.CastShadow=false
end
for j=1,6 do
 local z=-2.12-rng:NextNumber(.02,.13)
 local d=rng:NextNumber(.06,.17)
 box(detail,"Mortar and tar joining threshold",14.018,.18+j*.105,z,.042,d,rng:NextNumber(.09,.18),C(64,59,49),M.Brick).CastShadow=false
end
for i=1,12 do
 local xx=21.02-rng:NextNumber(0,.24)
 local y=rng:NextNumber(.021,.105);local z=-13.7+rng:NextNumber(-.49,.49)
 local o=box(detail,"Wind-packed gutter edge debris",xx,y*.5,z,rng:NextNumber(.06,.22),y,rng:NextNumber(.07,.26),
  i%3==0 and C(99,79,59) or C(71,68,51),i%3==0 and M.Brick or M.Slate)
 o.CFrame*=CFrame.Angles(0,rng:NextNumber(0,3.14),0)
end
-- Sheltered first-floor walls collect organic growth only at damp ground and old downspout.
for i=1,5 do
 local zx=({-12.93,-1.44,13.08,17.2,26.4})[i]
 local bx=i<4 and 14.04 or 14.85
 for j=1,5 do
  local z0=zx+rng:NextNumber(-.35,.35)
  local rr=rng:NextNumber(.17,.52)
  local pale=rng:NextInteger(41,75)
  rod(detail,"Rooted leaf stalk",V(bx,.019,z0),V(bx+rng:NextNumber(.04,.25),rr,z0+rng:NextNumber(-.23,.23)),.026,C(pale,pale+8,pale-18),M.Grass)
  for k=1,3 do
   local leaf=box(detail,"Sedge leaves in wall joint",bx+rng:NextNumber(.06,.31),rr*.70,z0+rng:NextNumber(-.26,.26),.030,.17,.104,C(pale,pale+9,pale-18),M.Grass)
   leaf.CFrame*=CFrame.Angles(rng:NextNumber(-.6,.6),rng:NextNumber(0,3.14),rng:NextNumber(.4,1.28))
  end
 end
end
-- Deep subdued overcast with a silver vanishing point, not the prior solid olive sky.
L.ClockTime=15.7;L.Brightness=1.25;L.GeographicLatitude=47;L.GlobalShadows=true
L.Ambient=C(91,90,83);L.OutdoorAmbient=C(111,114,104);L.ExposureCompensation=.03
L.EnvironmentDiffuseScale=.56;L.EnvironmentSpecularScale=.30
pcall(function() L.LightingStyle=Enum.LightingStyle.Realistic end)
local function fx(class)
 local x=L:FindFirstChildOfClass(class) or Instance.new(class,L)
 return x
end
local a=fx("Atmosphere");a.Density=.43;a.Offset=.04;a.Haze=2.55;a.Glare=0;a.Color=C(177,183,169);a.Decay=C(140,152,133)
local cc=fx("ColorCorrectionEffect");cc.Saturation=-.29;cc.Contrast=.025;cc.TintColor=C(244,240,228)
local sky=W.Terrain:FindFirstChildOfClass("Clouds") or Instance.new("Clouds",W.Terrain)
sky.Cover=.934;sky.Density=.63;sky.Color=C(157,164,150)
local b=fx("BloomEffect");b.Intensity=.06;b.Size=16;b.Threshold=2.1
local s=Instance.new("SpawnLocation",root);s.Name="Clear native sidewalk spawn";s.Anchored=true;s.Size=Vector3.new(2,.1,2)
s.Position=V(8,.08,-18);s.Transparency=1;s.CanCollide=false;s.CanQuery=false;s.CanTouch=false;s.Duration=0
local dry,head,total=0,0,0
local good={V(8,0,-18),V(15.8,0,-18),V(17.8,0,-17),V(17.8,0,-14),V(17.8,0,-8),V(17.8,0,0),V(17.8,0,8),V(17.8,0,15),V(17.8,0,20)}
for _,p in ipairs(good) do
 total+=1
 if W:Raycast(p+Vector3.new(0,1,0),Vector3.new(0,-2,0)) then dry+=1 end
 if not W:Raycast(p+Vector3.new(0,.61,0),Vector3.new(0,5.4,0)) then head+=1 end
end
print(string.format("[PHOTO R5 ENGINE] floor=%d/%d head=%d/%d contextual=%d dressing=%d lights=1 noNeon=true",dry,total,head,total,#geo:GetChildren(),#detail:GetChildren()))

