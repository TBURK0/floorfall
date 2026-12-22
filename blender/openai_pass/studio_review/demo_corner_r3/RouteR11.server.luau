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
 [10]={M.Metal,C(69,70,59)},[12]={M.Concrete,sidewalk},[16]={M.Asphalt,C(57,59,51)},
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
box(geo,"Underlying paved district",32,-1.17,0,1410,1.4,1418,C(70,69,59),M.Asphalt,true)
box(geo,"Asphalt spine",37,-.66,91,31.2,1.05,668,C(61,62,56),M.Asphalt,true)
-- Beyond the cross street, a true grade crest softens the sky-floor cutoff rather than blacking the route with a card.
local function grade(n,x,w,z1,z2,y1,y2,color,material)
 local dy=y2-y1;local dz=z2-z1;local angle=math.atan2(dy,dz)
 local a=box(geo,n,x,(y1+y2)*.5-.45,(z1+z2)*.5,w,.9,math.sqrt(dy*dy+dz*dz),color,material,true)
 a.CFrame*=CFrame.Angles(-angle,0,0)
 return a
end
local function slope(t) return -.117+13.9*t*t*(3-2*t) end
for i=0,7 do
 local a,b=i/8,(i+1)/8
 local z0,z1=256+a*355,256+b*355
 grade("Continuous distant rolling grade asphalt",37,31.2,z0-.09,z1+.09,slope(a),slope(b),C(84,88,79),M.Asphalt)
 grade("Left sidewalk follows rolling grade",17.75,7.5,z0-.09,z1+.09,slope(a)+.135,slope(b)+.135,C(103,106,95),M.Concrete)
 grade("Right sidewalk follows rolling grade",55.37,6.14,z0-.09,z1+.09,slope(a)+.135,slope(b)+.135,C(103,106,95),M.Concrete)
end
box(geo,"Continuous distant grade block",37,13.377,656,68,.81,90,C(98,101,93),M.Asphalt,true)
box(geo,"Distant building above lowered view horizon",53.4,19.4,639,13.0,12.0,14.0,C(142,147,131),M.Concrete,true)
box(geo,"Real transverse intersection lane",41,-.656,120.0,178,1.05,18.1,C(67,67,59),M.Asphalt,true)
local function angleWalk(n,x,z,sx,sz)
 return box(geo,n,x,-.38,z,sx,.76,sz,sidewalk,M.Concrete,true)
end
for _,s in ipairs({{false,133},{true,151}}) do
 local dz=s[1] and 2.25 or -2.25
 angleWalk("Turned cross-street sidewalk",(-48+14.0)*.5,s[2]+dz,62,4.47)
 angleWalk("Turned cross-street sidewalk",(58.45+124)*.5,s[2]+dz,65.55,4.47)
 box(geo,"Continued curb at side turn",(-48+21.42)*.5,-.083,s[2],69.42,.17,.27,curb,M.Limestone,true)
 box(geo,"Continued curb at side turn",(52.50+124)*.5,-.083,s[2],71.5,.17,.27,curb,M.Limestone,true)
end
local first=111
local second=129
local function walkSegment(n,x,w,z0,z1)
 box(geo,n,x,-.38,(z0+z1)*.5,w,.76,z1-z0,sidewalk,M.Concrete,true)
end
local function curbSegment(n,x,z0,z1)
 box(geo,n,x,-.083,(z0+z1)*.5,.34,.17,z1-z0,curb,M.Limestone,true)
end
walkSegment("Hero dry sidewalk",17.75,7.5,-34,first)
walkSegment("Far west-bank sidewalk",17.75,7.5,second,245)
walkSegment("Far east-bank sidewalk",55.37,6.14,second,245)
curbSegment("Far west-bank curb",21.46,second,245)
curbSegment("Far east-bank curb",52.48,second,245)
box(geo,"Hero corner return sidewalk",-3.1,-.38,-17.67,34.2,.76,7.34,sidewalk,M.Concrete,true)
box(geo,"Hero shell support",-.4,-.415,.4,28.9,.83,29,sidewalk,M.Concrete,true)
walkSegment("Opposing sidewalk",55.37,6.14,-47,first)
curbSegment("Left curb",21.46,-34,first)
curbSegment("Right curb",52.48,-47,first)
box(geo,"Corner return curb",-3.10,-.083,-21.4,34.4,.17,.31,curb,M.Limestone,true)
-- Clear signal silhouette marks the physically connected interruption in the street before the receding blocks.
-- This non-luminous decommissioned installation is supported entirely outside the center roadway.
local mx,mz,my=53.4,109.9,10.72
box(geo,"Concrete traffic mast footing",mx,.16,mz,1.12,.32,1.12,C(101,101,85),M.Concrete,true)
box(geo,"Steel flagpole signal mast fixed to footing",mx,my*.5+.28,mz,.27,my,.27,C(58,61,49),M.Metal,true)
rod(detail,"Mast cantilever transverse to side street",V(mx,my,mz),V(31.2,my,mz),.163,C(67,68,55),M.Metal)
rod(detail,"Above-mast load tie",V(mx,my+1.35,mz),V(32.6,my,mz),.075,C(76,76,61),M.Metal)
box(detail,"Raised mast cap for stay",mx,my+.6,mz,.23,1.50,.23,C(66,67,54),M.Metal)
for _,x in ipairs({33.25,43.7}) do
 box(detail,"Braced signal housing no emission",x,my-.48,mz,.49,.96,.29,C(53,56,43),M.Metal)
 for j=0,2 do
  local y=my-.20-.27*j
  box(detail,"Dirty signal lens no emission",x,y,mz-.165,.191,.175,.053,
    ({C(74,61,43),C(82,72,48),C(61,67,49)})[j+1],M.Glass).CastShadow=false
  box(detail,"Signal lens rain visor",x,y+.08,mz-.20,.227,.062,.137,C(61,62,47),M.Metal)
 end
end
-- A-mesh roof datum is measured from the authored roof slab: top = 32.74, full edge behind parapet.
local roof=32.74
for _,x in ipairs({-10.3,-5.20,-.10,5.00,10.1}) do
 box(detail,"Lapped roofing sheet membrane joint",x,roof+.014,.04,.052,.031,26.34,C(50,50,44),M.Asphalt).CastShadow=false
end
for _,z in ipairs({-6.2,3.8,11.32}) do
 box(detail,"Transverse roof membrane stagger joint",.12,roof+.016,z,26.12,.035,.048,C(67,66,56),M.Asphalt).CastShadow=false
end
box(detail,"Low roof access curb",-.10,roof+.18,4.83,2.21,.36,1.54,C(76,71,56),M.Concrete)
box(detail,"Closed tarred roof hatch",-.10,roof+.405,4.83,2.04,.12,1.39,C(64,65,50),M.Metal)
box(detail,"Hatch hinge supported on access curb",-.99,roof+.48,4.83,.13,.11,1.18,C(78,70,55),M.CorrodedMetal)
for _,z in ipairs({-12.39,10.82}) do
 box(detail,"Recessed roof scupper floor plate",11.82,roof+.023,z,.49,.067,.94,C(53,55,47),M.Metal)
 for j=1,5 do box(detail,"Attached roof scupper grille",11.82,roof+.061,z-.42+j*.14,.49,.047,.032,iron,M.Metal) end
end
for i=1,7 do
 local x=11.45+rng:NextNumber(-.48,.40);local z=-12.33+rng:NextNumber(-.28,.34)
 local p=box(detail,"Still water on roof around scupper",x,roof+.025,z,.015,rng:NextNumber(.39,.95),rng:NextNumber(.61,1.75),C(60,62,53),M.SmoothPlastic)
 p.Shape=Enum.PartType.Cylinder;p.CFrame*=CFrame.Angles(0,0,math.pi/2);p.Reflectance=.06;p.CastShadow=false
end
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
for k,s in ipairs({{-31,24,26},{-4,27,29},{22.8,24,31},{52,31,25},{86,33,34},{145,25,26},{174,30,20},{208,30,30},{240,28,22},{279,32,27},{321,30,25}}) do
 facade(65,s[1],s[2],s[3],1,k)
end
for k,s in ipairs({{-45,27,27},{27.7,23,22},{54,24,30},{77,20,25},{100,17,28},{145,26,23},{172,23,19},{198,24,25},{229,23,23},{265,34,31},{306,24,24}}) do
 if k==1 then
  -- Remove the camera-side occluder from the locked left foreground; street wraps the observed corner.
  -- The retained party wall and former loading plot read at eye height without stealing the fire escape.
  facade(-10.8,s[1]-.6,22,16,-1,k+7)
  box(geo,"Set-back former loading apron",-1.2,-.35,s[1],24,.7,23,C(78,78,67),M.Concrete,true)
  box(geo,"Loading wall under two feet",9.9,.43,s[1]+2,.64,.86,14,C(92,83,66),M.Brick,true)
 else facade(5.4,s[1],s[2],s[3],-1,k+7) end
end
-- Interlocking distant silhouette: backs both forward and reverse view with lower foreground at junctions.
for i,t in ipairs({{-16,195,29,31},{-14,242,15,27},{-10,290,25,26},{95,222,34,30},{92,272,30,27},
 {0,-172,24,35},{10,-247,23,31},{72,-180,24,29},{83,-232,28,36},{106,-196,21,30},
 {-29,261,19,28},{-31,-192,25,33},{120,251,26,27},{138,-177,31,31},
 {15,408,21,24},{54,441,24,14},{68,426,26,26},{-7,441,26,21}}) do
 local x,z,h,w=table.unpack(t)
 local cc=C(114+i%3*7,116+i%3*5,104+i%3*5)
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
for z=-25,109,5 do
 box(detail,"Sidewalk transverse expansion joint",17.75,.006,z,6.9,.013,.046,C(79,77,66),M.Concrete)
 box(detail,"Opposite sidewalk expansion joint",55.37,.006,z,5.8,.013,.046,C(78,78,67),M.Concrete)
end
for _,x in ipairs({36.77,37.26}) do for z=-33,342,4.8 do
 local len=rng:NextNumber(3.18,4.78)
 if z<107 or z>133 then box(detail,"Worn centerline",x,-.128,z,.118,.013,len,C(149,132,79),M.Asphalt) end
end end
for _,z in ipairs({109.1,130.9}) do
 box(detail,"Old junction stop bar",37,-.122,z,25,.018,.61,C(151,146,122),M.Asphalt).CastShadow=false
 for i=1,10 do
  local tone=rng:NextInteger(91,128)
  box(detail,"Worn crossing paint over asphalt",24.4+i*2.31,-.122,z+(z>120 and 1.08 or -1.08),rng:NextNumber(.56,.91),.016,1.62,
   C(tone,tone-1,tone-10),M.Asphalt).CastShadow=false
 end
end
for i=1,11 do
 local x=25+i*2.31;local z=119.5+rng:NextNumber(-4.8,4.8)
 for j=1,3 do
  local b=box(detail,"Broken pale sky film pooled at drainage flat",x+rng:NextNumber(-.22,.22),-.118,z+rng:NextNumber(-.50,.50),.013,
   rng:NextNumber(.23,.73),rng:NextNumber(.6,1.83),C(91,100,91),M.SmoothPlastic)
  b.Shape=Enum.PartType.Cylinder;b.CFrame*=CFrame.Angles(0,0,math.pi/2);b.Reflectance=.16;b.CastShadow=false
 end
end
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
-- Replace the two identical gates by an unambiguous service threshold and a single original-size industrial gate.
-- Front datum and openings copied from the existing reference-derived A wall generator.
local frontWall=assert(hero:FindFirstChild("01 Old red pressed brick"))
local oldGates=assert(hero:FindFirstChild("10 Dull galvanized rolling gate"))
oldGates.Transparency=1;oldGates.CanCollide=false;oldGates.CanQuery=false
frontWall.CanCollide=false;frontWall.CanQuery=false
local venue=Instance.new("Folder",root);venue.Name="Registry storefront and correct front-wall colliders"
local A=-12.25;local B=-2.35;local D0=.10;local D1=12.40;local H0=.65;local H1=5.55
local function vb(n,x,y,z,sx,sy,sz,col,mat,solid)
 return box(venue,n,x,y,z,sx,sy,sz,col,mat,solid)
end
local function collider(n,z0,z1,y0,y1)
 local p=vb(n,13.62,(y0+y1)*.5,(z0+z1)*.5,.82,y1-y0,z1-z0,brickA,M.Brick,true)
 p.Transparency=1;p.CastShadow=false
end
local panels={{-14,A},{B,D0},{D1,14}}
for _,pair in ipairs(panels) do collider("Ground wall bearing collider",pair[1],pair[2],.2,H1) end
collider("Upper wall volume collider",-14,14,H1,32.49)
collider("Original low masonry threshold",-14,14,.2,H0)
-- Left: real return cheeks and dark depth, full arch and opening retained.
local nearDoor=-7.18
local floorH=.649
vb("Entry floor sill and weathered ramp lip",13.24,floorH-.054,(A+B)/2,2.32,.105,B-A-.18,stone,M.Limestone,true)
vb("Entry overhead brick soffit",13.03,H1-.09,(A+B)/2,2.07,.18,B-A,brickA,M.Brick)
for _,z in ipairs({A+.08,B-.08}) do
 vb("Mortared deep reveal cheek",13.0,(H0+H1)*.5,z,2.13,H1-H0,.19,brickB,M.Brick,true)
 vb("Flush steel corner angle",14.02,(H0+H1)*.5,z,.15,H1-H0,.174,iron,M.Metal)
end
-- Offset door versus door-and-glass bay. Its back is closed; this is a 2-stud vestibule, not an interior route.
local doorW=2.90;local dorY=H0+2.19
-- Original A slat plane is 14 - 0.49. Leaf/sidelights slightly streetward of those hidden slats,
-- then set the real external return face ahead of both to retain depth without editing the import.
local oldSlatFront=14-.49
local dX=oldSlatFront+.20
local mouthX=14.61
vb("Supported masonry streetward header",14.26,H1-.06,(A+B)*.5,.70,.19,B-A+.19,brickA,M.Brick)
vb("Sandstone entrance threshold with beveled traffic edge",14.22,floorH-.055,(A+B)*.5,.90,.109,B-A+.10,C(112,103,83),M.Sandstone,true)
for _,z in ipairs({A-.03,B+.03}) do
 vb("Structural sandstone framed frontage return",14.25,(H0+H1)*.5,z,.72,H1-H0,.28,C(97,87,69),M.Sandstone)
end
vb("Service door actual raised frame",dX+.09,dorY,nearDoor,.23,4.55,doorW+.28,C(65,63,50),M.Metal,true)
vb("Existing opaque divided hardwood service leaf",dX+.23,dorY,nearDoor,.19,4.30,doorW,C(78,73,55),M.Wood,true)
for _,z in ipairs({nearDoor-1.31,nearDoor+1.31}) do vb("Quiet edge stile of access leaf",dX+.337,dorY,z,.038,4.15,.11,C(67,65,52),M.Wood) end
vb("Dark lower door panel rail",dX+.339,H0+1.13,nearDoor,.045,.147,2.62,C(69,65,51),M.Wood)
vb("Heavy brass footplate",dX+.351,H0+.41,nearDoor,.075,.53,doorW-.18,C(97,82,60),M.Metal)
vb("Deep glazing pocket behind door transom",dX+.34,H0+2.92,nearDoor,.06,1.20,doorW-.47,C(43,49,40),M.SmoothPlastic)
for k=1,3 do
 local p=vb("Old service transom real glass",dX+.391,H0+2.92,nearDoor+(k-2)*.77,.032,1.12,.736,
     C(72+k*3,76+k*2,66),M.Glass)
 p.Transparency=k==1 and .37 or .21;p.Reflectance=.09;p.CastShadow=false
end
for _,dz in ipairs({-.76,0,.76}) do vb("Subtle glazing bar",dX+.394,H0+2.92,nearDoor+dz,.072,1.24,.068,C(70,70,56),M.Metal) end
local pull=vb("Tall vertical worn access pull",dX+.43,H0+1.63,nearDoor-.98,.09,.491,.12,C(120,110,78),M.Metal)
for _,dy in ipairs({-.215,.215}) do vb("Pull standoff",dX+.39,H0+1.63+dy,nearDoor-.98,.155,.066,.12,C(120,110,78),M.Metal) end
local function sidelight(a,b,opaque)
 local mid=(a+b)*.5;local span=b-a;local depth=dX+(opaque and .09 or -.12)
 if opaque then
  vb("Recessed blanked side screen",depth,dorY,mid,.15,4.38,span,C(65,62,51),M.Wood,true)
 else
  vb("Deep dark shutter behind the side glazing",depth+.025,dorY,mid,.105,4.38,span,C(43,46,35),M.Metal,true)
  for k=1,3 do
   local position=a+span*(k-.5)/3
   local pane=vb("Leaded physical old side glazing",depth+.123,dorY+.12,position,.033,3.86,span/3-.044,
       k==1 and C(75,82,68) or C(68,72,63),M.Glass)
   pane.Transparency=(k==3 and .32 or .21);pane.Reflectance=.10;pane.CastShadow=false
  end
  vb("Supported side glass bottom stop",depth+.130,H0+.53,mid,.10,.081,span,C(67,65,49),M.Metal)
 end
 vb("Metal reinforced side screen bottom",depth+.12,H0+.48,mid,.12,.84,span-.1,C(68,64,48),M.Metal)
 vb("Sightline horizontal bronze rail",depth+.11,H0+2.58,mid,.095,.075,span-.06,C(73,69,52),M.Metal)
 for j=0,3 do
  local u=a+.12+(span-.24)*j/3
  vb("Recessed side screen jamb",depth+.115,dorY,u,.11,4.39,.075,C(60,61,48),M.Metal)
 end
end
sidelight(A+.12,nearDoor-doorW*.56,true)
sidelight(nearDoor+doorW*.56,B-.12,false)
local placard=vb("Registry location enamel placard",14.30,6.54,-7.2,.12,.58,2.84,C(61,62,50),M.Metal)
placard.CFrame=CFrame.lookAt(placard.Position,placard.Position+V(1,0,0))
placard.Size=Vector3.new(2.84,.58,.12)
local ui=Instance.new("SurfaceGui",placard);ui.Name="Non-emissive lettering";ui.Face=Enum.NormalId.Front
ui.LightInfluence=1;ui.AlwaysOnTop=false;ui.CanvasSize=Vector2.new(568,116)
local label=Instance.new("TextLabel",ui);label.Font=Enum.Font.GothamBold;label.Text="DISTRICT REGISTRY"
label.TextScaled=false;label.TextSize=43;label.Size=UDim2.fromScale(1,1);label.BackgroundTransparency=1;label.TextColor3=C(190,179,148)
-- Right: single closed industrial gate for contrast; doorway not visually advertised as accessible.
local gX=13.43;local gZ=(D0+D1)*.5
vb("Single intact steel delivery gate",gX,(H0+H1)*.5,gZ,.16,H1-H0,D1-D0,C(58,59,49),M.Metal,true)
for j=1,21 do
 vb("Rolled steel fitted corrugation",gX+.091,H0+.17+j*.211,gZ,.074,.056,D1-D0-.38,C(62+j%5,64+j%4,53+j%6),M.Metal)
end
for _,z in ipairs({D0+.12,D1-.12}) do
 vb("Recessed delivery track side",gX+.04,(H0+H1)*.5,z,.29,H1-H0,.21,iron,M.Metal)
end
vb("Oxidized gate kick / reinforces bottom",gX+.104,H0+.31,gZ,.088,.44,D1-D0-.34,C(74,70,49),M.CorrodedMetal)
-- Budgeted proof rays point through the vestibule mouth; no invisible shutter collision may block it.
local probe=RaycastParams.new();probe.FilterType=Enum.RaycastFilterType.Include;probe.FilterDescendantsInstances={venue}
local mouth=0;local deepest=math.huge
for _,dz in ipairs({-.87,0,.87}) do
 for _,hy in ipairs({1.0,2.4,4.1}) do
  local hit=W:Raycast(V(15,hy,nearDoor+dz),V(-7,0,0),probe)
  if hit and hit.Distance>.85 and hit.Distance<2.2 then deepest=math.min(deepest,mouthX-(-hit.Position.X));mouth+=1 end
 end
end
print(string.format("[PHOTO R11 ENTRY] openingRays=%d/9 minDoorRecessFromMouth=%.2f studs parts=%d closedInterior=true",mouth,deepest,#venue:GetChildren()))

-- One rare pale fixture: lens and shadowed downwash are children of its fitted service hood.
local x,z,y=14.66,-7.18,6.15
box(detail,"Hand-bent cast rain hood",x,y,z,.50,.23,1.11,C(49,49,39),M.CorrodedMetal)
box(detail,"Tapered fixture mounting foot",14.18,y,z,.37,.36,.72,C(58,57,47),M.CorrodedMetal)
local lens=box(detail,"Frosted pale industrial lamp glass",x+.03,y-.14,z,.37,.086,.82,C(217,203,145),M.SmoothPlastic)
local beam=box(detail,"Invisible fixture-contained optical source",x+.10,y-.20,z,.045,.045,.045,C(217,203,145),M.SmoothPlastic)
beam.CFrame=CFrame.lookAt(beam.Position,V(15.49,.11,z-.17));beam.Transparency=1;beam.CastShadow=false
local light=Instance.new("SpotLight",beam)
light.Name="Pale yellow localized downwash";light.Color=C(246,224,169);light.Brightness=5.8;light.Range=12
light.Angle=79;light.Shadows=true;light.Face=Enum.NormalId.Front
-- Capillary staining pools beneath the blocked shop threshold; stair and clear walk remain unaltered.
local zEnd=-7.37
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
-- Pooled surface films use broken footprints on original road height; not emitted local lights.
for i,t in ipairs({{21.93,-9.4,1.4},{22.72,-1.9,.91},{23.42,8.1,1.8},{23.07,12.5,1.23},{26.2,20,2.11},{50.17,29.8,1.4}}) do
 local xx,zz,span=table.unpack(t)
 for j=1,5 do
  local u=xx+(j-3)*.34+rng:NextNumber(-.2,.2)
  local v=zz+rng:NextNumber(-.78,.78)
  local b=box(detail,"Wet low-spot lobe above asphalt",u,-.115,v,.010,span*rng:NextNumber(.30,.75),span*rng:NextNumber(1.19,1.75),C(55,61,54),M.SmoothPlastic)
  b.Transparency=.18
  b.Shape=Enum.PartType.Cylinder;b.CFrame*=CFrame.Angles(0,0,math.pi/2);b.Reflectance=.093;b.CastShadow=false
 end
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
L.ClockTime=14.28;L.Brightness=1.28;L.GeographicLatitude=39;L.GlobalShadows=true
L.Ambient=C(96,94,86);L.OutdoorAmbient=C(119,120,109);L.ExposureCompensation=.03
L.EnvironmentDiffuseScale=.55;L.EnvironmentSpecularScale=.37;L.ShadowSoftness=.77
pcall(function() L.LightingStyle=Enum.LightingStyle.Realistic end)
local function fx(class)
 local x=L:FindFirstChildOfClass(class) or Instance.new(class,L)
 return x
end
local a=fx("Atmosphere");a.Density=.49;a.Offset=.10;a.Haze=3.25;a.Glare=0;a.Color=C(190,195,182);a.Decay=C(146,159,137)
local cc=fx("ColorCorrectionEffect");cc.Saturation=-.29;cc.Contrast=.025;cc.TintColor=C(244,240,228)
local sky=W.Terrain:FindFirstChildOfClass("Clouds") or Instance.new("Clouds",W.Terrain)
sky.Cover=.825;sky.Density=.49;sky.Color=C(175,181,170)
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
local road=RaycastParams.new();road.FilterType=Enum.RaycastFilterType.Include;road.FilterDescendantsInstances={geo}
local support,clear=0,0
for _,x in ipairs({-38,-15,17.8,37,55,86,117}) do
 local sample=V(x,.32,120)
 if W:Raycast(sample,Vector3.new(0,-2,0),road) then support+=1 end
 if not W:Raycast(sample,Vector3.new(0,6,0),road) then clear+=1 end
end
print(string.format("[PHOTO R11 JUNCTION] crossStreetSupports=%d/7 crossStreetClear=%d/7 style=%s priority=%s",support,clear,L.LightingStyle.Name,tostring(L.PrioritizeLightingQuality)))
print(string.format("[PHOTO R11 ENGINE] floor=%d/%d head=%d/%d contextual=%d dressing=%d lights=1 noNeon=true",dry,total,head,total,#geo:GetChildren(),#detail:GetChildren()))

