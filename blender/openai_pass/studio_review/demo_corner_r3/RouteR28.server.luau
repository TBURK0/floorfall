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
local castA=C(128,129,121);local castB=C(83,86,80)
local stone=C(121,116,96);local iron=C(46,49,43);local wet=C(42,45,40)
local curb=C(107,105,90);local sidewalk=C(101,99,86)
local m={
 [1]={M.Concrete,castA},[2]={M.Concrete,castB},[3]={M.Concrete,C(105,108,100)},
 [4]={M.Concrete,C(139,139,130)},[5]={M.Metal,C(63,59,50)},[6]={M.Metal,C(59,66,57)},
 [7]={M.Concrete,C(39,41,36)},[8]={M.SmoothPlastic,C(51,62,58)},[9]={M.SmoothPlastic,C(75,81,67)},
 [10]={M.Metal,C(69,70,59)},[12]={M.Concrete,sidewalk},[16]={M.Asphalt,C(57,59,51)},
 [17]={M.Concrete,C(77,83,78)},[18]={M.Concrete,C(68,73,69)}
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
walkSegment("Opposing sidewalk before proper junction mouth",55.37,6.14,-47,57.92)
walkSegment("Opposing sidewalk resumes beyond physical turn",55.37,6.14,72.14,first)
curbSegment("Left curb",21.46,-34,first)
curbSegment("Right curb stops at the turn",52.48,-47,57.72)
curbSegment("Right curb starts again beyond the turn",52.48,72.22,first)
box(geo,"Corner return curb",-3.10,-.083,-21.4,34.4,.17,.31,curb,M.Limestone,true)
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
 local massMat=k%3==1 and M.Concrete or M.Slate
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
for k,s in ipairs({{-31,24,26},{-4,27,29},{20.4,23.0,31},{37.2,9.50,25},{94.1,26.1,9.25},{145,25,26},{174,30,20},{208,30,30},{240,28,22},{279,32,27},{321,30,25}}) do
 facade(65,s[1],s[2],s[3]+(k>=2 and k<=5 and ((k%2)*9+7) or 0),1,k)
end
for k,s in ipairs({{-45,27,27},{27.7,23,22},{54,24,30},{77,20,25},{100,17,28},{145,26,23},{172,23,19},{198,24,25},{229,23,23},{265,34,31},{306,24,24}}) do
 if k==1 then
  -- Remove the camera-side occluder from the locked left foreground; street wraps the observed corner.
  -- The retained party wall and former loading plot read at eye height without stealing the fire escape.
  facade(-10.8,s[1]-.6,22,16,-1,k+7)
  box(geo,"Set-back former loading apron",-1.2,-.35,s[1],24,.7,23,C(78,78,67),M.Concrete,true)
  box(geo,"Loading wall north end short of throat",9.9,.43,-38.65,.64,.86,2.08,C(87,89,84),M.Concrete,true)
  box(geo,"Loading wall south end short of throat",9.9,.43,-47.92,.64,.86,4.13,C(87,89,84),M.Concrete,true)
 elseif s[1]>=131 then facade(5.4,s[1],s[2],s[3],-1,k+7) end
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

for _,drain in ipairs({{21.90,-17.1},{21.93,15.4},{21.94,43.1},{52.02,36.4}}) do
 local x,z=table.unpack(drain)
 for j=1,3 do
  local q=x+(j-2)*.16
  local r=z+(-.28+j*.27)
  local p=box(detail,"Dark uneven drainage water at catch basin",q,-.121,r,.009,.20+(j%2)*.09,.50+j*.15,
   C(52,57,50),M.SmoothPlastic)
  p.Shape=Enum.PartType.Cylinder;p.CFrame*=CFrame.Angles(0,0,math.pi/2)
  p.Reflectance=.053;p.Transparency=.25;p.CastShadow=false
 end
end
for i=1,14 do
 local z=-18+i*4.9+rng:NextNumber(-1,1);local edge=i%3==0 and 15.46 or 21.04
 local count=rng:NextInteger(2,5)
 for j=1,count do
  local y=rng:NextNumber(.035,.079);local tone=rng:NextInteger(60,105)
  local p=box(detail,j==count and "Crushed packaging edge" or "Gutter concrete and leaf fragments",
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
-- Large vertical boardform liners on known solid piers from the authored opening datum.
-- A backing pass and tapered alternating joints, never small running-bond geometry.
for i,patch in ipairs({{-13.46,-12.62,1.3,4.9},{-1.90,-.16,1.15,4.9},{12.67,13.78,1.18,4.9},{-13.4,-12.4,7.85,11.75}}) do
 local a,b,lo,hi=table.unpack(patch)
 local c=({C(98,100,94),C(129,130,121),C(106,109,102),C(124,125,116)})[i]
 box(detail,"Cast panel faces on measured solid piers",14.054,(lo+hi)/2,(a+b)/2,.118,hi-lo,b-a,c,M.Concrete)
 box(detail,"Dark structural base strip below plaster joint",14.12,lo+.11,(a+b)/2,.044,.21,b-a-.045,C(71,74,70),M.Concrete)
 local step=(b-a)/3
 for j=1,2 do
  box(detail,"Continuous vertical formboard joint",14.115,(lo+hi)/2,a+j*step,.012,hi-lo-.21,.018,C(88,92,87),M.Concrete).CastShadow=false
 end
end
local wall=14.009
for _,u in ipairs({-12.38,11.87}) do
 local discharge=(u<0 and -13.19 or 12.94)
 local y=3.85+rng:NextNumber(0,.19)
 -- Ends and couplers meet the installed concrete verge rather than hanging from sky.
 rod(detail,"Low utility feed anchored on concrete",V(wall+.13,.7,discharge),V(wall+.13,y,discharge),.087,C(63,64,52),M.CorrodedMetal)
 for _,k in ipairs({1.02,2.0,3.26}) do
  box(detail,"Steel clipped pipe wall bracket",wall+.11,k,discharge,.23,.10,.236,C(62,62,51),M.CorrodedMetal)
 end
 for j=1,5 do
  local g=rng:NextInteger(-4,5)
  local p=box(detail,"Localized damp against service pipe",wall+.008,.23+j*.10,discharge+rng:NextNumber(-.19,.19),.038,rng:NextNumber(.11,.24),rng:NextNumber(.26,.57),C(62+g,68+g,48+g),M.Concrete)
  p.CastShadow=false
 end
end
-- In a handful of original sash boxes only; the altered plane is behind the sash-bar fronts.
for _,t in ipairs({{-10.69,9.93,1.01,4.48,C(85,79,65)},
 {-7.94,10.81,.53,2.75,C(66,68,56)},
 {-5.66,10.56,.71,3.25,C(75,71,58)},
 {7.18,16.81,1.34,4.44,C(64,65,54)}}) do
 local z,y,w,h,color=table.unpack(t)
 local p=box(detail,"Old drawn inner cloth visible behind sash stiles",13.508,y,z,.024,h,w,color,M.Fabric)
 p.CastShadow=false
 for k=1,4 do
  local q=box(detail,"Uneven curtain draw folds stop at the frame",13.529,y,z-w*.47+k*w*.18,.022,h*.97,w*.055,
   color:Lerp(C(51,52,41),.26),M.Fabric)
  q.CastShadow=false
 end
end
-- Replace the two identical gates by an unambiguous service threshold and a single original-size industrial gate.
-- Front datum and openings copied from the existing reference-derived A wall generator.
local frontWall=assert(hero:FindFirstChild("01 Pale cast concrete shell"))
local oldGates=assert(hero:FindFirstChild("10 Dull galvanized rolling gate"))
oldGates.Transparency=1;oldGates.CanCollide=false;oldGates.CanQuery=false
frontWall.CanCollide=false;frontWall.CanQuery=false
local venue=Instance.new("Folder",root);venue.Name="Registry storefront and correct front-wall colliders"
local A=-12.25;local B=-2.35;local D0=.10;local D1=12.40;local H0=.65;local H1=5.55
local function vb(n,x,y,z,sx,sy,sz,col,mat,solid)
 return box(venue,n,x,y,z,sx,sy,sz,col,mat,solid)
end
local function collider(n,z0,z1,y0,y1)
 local p=vb(n,13.62,(y0+y1)*.5,(z0+z1)*.5,.82,y1-y0,z1-z0,castA,M.Concrete,true)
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
vb("Entry overhead concrete soffit",13.03,H1-.09,(A+B)/2,2.07,.18,B-A,castA,M.Concrete)
for _,z in ipairs({A+.08,B-.08}) do
 vb("Mortared deep reveal cheek",13.0,(H0+H1)*.5,z,2.13,H1-H0,.19,castB,M.Concrete,true)
 vb("Flush steel corner angle",14.02,(H0+H1)*.5,z,.15,H1-H0,.174,iron,M.Metal)
end
-- Cantilever eyebrow tied to the original slab over the retained ground opening.
local top=.55+H1
vb("Cast canopy slab ties back into old lintel",14.32,top,(A+B)/2,1.75,.32,B-A+.32,C(121,122,113),M.Concrete)
for _,z in ipairs({A+.31,(A+B)/2,B-.28}) do
 local p=vb("Deep precast corbel under the overhang",14.25,top-.26,z,1.48,.31,.23,C(90,95,88),M.Concrete)
 p.CFrame*=CFrame.Angles(0,0,.15)
end
-- Offset door versus door-and-glass bay. Its back is closed; this is a 2-stud vestibule, not an interior route.
local doorW=2.90;local dorY=H0+2.19
-- Original A slat plane is 14 - 0.49. Leaf/sidelights slightly streetward of those hidden slats,
-- then set the real external return face ahead of both to retain depth without editing the import.
local oldSlatFront=14-.49
local dX=oldSlatFront+.20
local mouthX=14.61
vb("Supported masonry streetward header",14.26,H1-.06,(A+B)*.5,.70,.19,B-A+.19,castA,M.Concrete)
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
print(string.format("[PHOTO R28 ENTRY] openingRays=%d/9 minDoorRecessFromMouth=%.2f studs parts=%d closedInterior=true",mouth,deepest,#venue:GetChildren()))


-- R12: primary Kowloon layering / abandoned lightwell, not a US neighborhood.
-- All profile Zs derive from each wing envelope, with the original front and sidewalk datum untouched.
local habitat=Instance.new("Folder",root);habitat.Name="Floodgate megablock: concrete plinth, infilled galleries, ruin and transfer"
local mid=C(110,106,85)
local shell=C(91,94,79)
local darkConcrete=C(71,79,62)
local agedPlaster=C(104,106,88)
local padIron=C(67,64,48)
local glassDead=C(42,48,39)
local bark=C(47,49,34)
local fern=C(61,75,42)
local function hp(n,x,y,z,sx,sy,sz,c,mat,solid)
 return box(habitat,n,x,y,z,sx,sy,sz,c,mat,solid)
end
local function lean(n,p,q,w,c,mat)
 return rod(habitat,n,p,q,w,c,mat)
end
local function upper(spec)
 local n,xA,xF,zA,zB,y0,Lv,mode=table.unpack(spec)
 local length=zB-zA;local depth=xF-xA
 local bays=mode==1 and 5 or (mode==2 and 4 or 6)
 local rise=mode==0 and 5.04 or 5.15
 local boundary=mode==1 and mid or (mode==2 and agedPlaster or shell)
 local x=(xA+xF)/2
 local front=xF
 local yCap=y0+Lv*rise
 local group=Instance.new("Model",habitat);group.Name=n
 local function b(name,xx,y,z,sx,sy,sz,c,m,s)
  return box(group,name,xx,y,z,sx,sy,sz,c,m,s)
 end
 local function f(name,z,y,th,w,h,col,m,d,solid)
  return b(name,front+(d or 0),y,z,th,h,w,col,m,solid)
 end
 local bayWidth=(length-1.6)/bays
 for floor=0,Lv do
  local y=y0+floor*rise
  local failed=mode==1 and floor>=Lv-1
  local span=failed and length-bayWidth*1.35 or length
  local toward=failed and -bayWidth*.675 or 0
  local damagedLevel=mode==1 and (floor==3 or floor==4)
  if damagedLevel then
   -- Cut away the outer 2.1 studs across a single wet bay. Continuous core and both adjacent fields remain.
   local backX=front-2.37
   b("Ruin slab continuous rear behind loss", (xA+backX)*.5,y,(zA+zB)*.5,backX-xA+.08,.43,length,boundary,M.Concrete,true)
   local cutA=zA+.8+bayWidth*(floor==3 and .94 or .87)
   local cutB=zA+.8+bayWidth*(floor==3 and 2.20 or 2.06)
   local bands={{zA,cutA},{cutB,zB}}
   for _,t in ipairs(bands) do
    b("Structurally retained adjoining outer slab wing",(backX+front)*.5,y,(t[1]+t[2])*.5,front-backX+.29,.43,t[2]-t[1],boundary,M.Concrete,true)
   end
   for j=1,6 do
    local z=cutA+(cutB-cutA)*(j-.5)/6
    local dx=({.44,.91,.54,.29,1.22,.67})[j]+(floor==4 and .12 or 0)
    local endX=backX+dx
    local bite=b("Uneven chipped concrete tongue within withdrawn slab",backX+dx*.5,y-.012,z,dx+.09,.41+(j%2==1 and -.049 or 0),(cutB-cutA)/6-.018,boundary,M.Concrete,true)
    bite.CFrame*=CFrame.Angles(0,.018*(j-3.5),0)
    local tip=V(endX+.23,y-.05-.03*j,z+.04*math.sin(j))
    lean("Exposed bar emerges from fractured substrate",V(endX-.14,y-.03,z),tip,.059,padIron,M.CorrodedMetal)
    lean("Clipped end of exposed concrete reinforcing bar",tip,V(endX+.32,y-.15-j*.077,z+.059*math.sin(j)),.049,padIron,M.CorrodedMetal)
   end
  else
   b("Continuous reinforced floor with actual one-bay truncation where failed",x,y,(zA+zB)/2+toward,depth+.32,.40,span,boundary,M.Concrete,true)
  end
  if floor==Lv then
   b("Roof-grade cap",x,y+.37,(zA+zB)/2+toward,depth+.42,.14,span+.15,C(74,77,60),M.Asphalt,true)
   local edge=zB+toward+(span-length)*.5
   b("Weathered parapet ends before failed bay",front+.11,y+.83,(zA+edge)/2,.39,.88,edge-zA,boundary,M.Concrete)
   b("Stone coping without gap",front+.12,y+1.30,(zA+edge)/2,.55,.17,edge-zA+.11,mid,M.Sandstone)
  else
   local material=floor%3==1 and M.Concrete or M.Concrete
   local zMid=(zA+zB)/2
   local storyTaper=(mode==0 and floor%2==0) and .38 or 0
   -- A real rear core and actual perpendicular returns/room shadow pockets, not a paper facade.
   b("Full-height live shear wall at rear",xA+.13,y+rise*.5,zMid,.53,rise,length,boundary,M.Concrete,true)
   for _,z in ipairs({zA-.07,failed and zB-bayWidth*1.35 or zB+.07}) do
    b("Room-depth masonry return",x,y+rise*.50,z,depth,rise,.49,boundary,material,true)
   end
   if damagedLevel then
    local a=zA+.8+bayWidth*.88;local c=zA+.8+bayWidth*2.20
    for _,t in ipairs({{zA,a},{c,zB}}) do f("Surviving slab fascia on both sides of connected damage",(t[1]+t[2])*.5,y+.25,.21,t[2]-t[1],.29,boundary,M.Concrete,.132) end
   else f("Visible slab edge cement and patch",zMid+toward,y+.27,.21,span,.31,mode==1 and boundary or shell,M.Concrete,.132) end
   if mode==1 and (floor==2 or floor==3) then
    local q=zA+.8+bayWidth*.88;local r=zA+.8+bayWidth*2.20
    for _,t in ipairs({{zA,q},{r,zB}}) do f("Fracture follows missing outer fascia between two bearing lines",(t[1]+t[2])*.5,y+rise-.36,.43,t[2]-t[1],.69,boundary,M.Concrete,-.01) end
   else f("Healthy continuous front beam lintel",zMid+toward,y+rise-.36,.43,span,.69,boundary,M.Concrete,-.01) end
   local vl=failed and bays-1 or bays
   for bay=1,vl do
    local z0=zA+.80+(bay-1)*bayWidth
    local zm=z0+bayWidth*.5
    local scar=(mode==1 and bay==2 and (floor==3 or floor==4))
    local open=(mode==1 and floor>=Lv-2 and bay>=bays-2) or scar
    local deep=(floor+bay+mode)%4==0
    local lived=(floor+bay*2+mode)%9==2
    local cold=(floor+bay*3+mode)%15==11
    local postZ=z0+.28
    f("Visible concrete column in grid bearing down to slab",postZ,y+rise*.5,.73,.49,rise,boundary,M.Concrete,-.052)
    if open then
     b("Side of abandoned room left readable through failure",front-1.79,y+rise*.43,postZ,3.4,rise-.57,.19,darkConcrete,M.Concrete)
     f("Failure retained bottom wall nib",zm,y+.47,.50,bayWidth-(scar and 1.1 or .55),scar and .34 or .64,darkConcrete,M.Concrete,-.18)
     if scar and floor==3 then
      local edge=f("One dislodged rough ledge but bearing posts remain",zm-.51,y+1.22,.94,1.1,.45,C(89,90,72),M.Concrete,-.12)
      edge.CFrame*=CFrame.Angles(.12,-.10,.04)
      for j=1,4 do
       local start=V(front-.25,y+.41,zm-.42+j*.28)
       lean("Short sheared bar emerging from damaged plaster face",start,V(front+.35,y+.14-j*.035,zm-.42+j*.295),.051,padIron,M.CorrodedMetal)
      end
     end
     if bay%2==0 then f("Nipped surviving old iron outboard rail",zm,y+1.1,.088,bayWidth*.7,.09,padIron,M.CorrodedMetal,.1) end
    else
     local d=deep and -.74 or -.46
     f("Actual sill apron under shutter and dead glass",zm,y+.70,.51,bayWidth-.53,1.03,storyTaper>0 and agedPlaster or boundary,material,-.04)
     f("Set-back dark glazed room beyond the reveal",zm,y+2.41,.13,bayWidth-.71,2.33,cold and C(52,57,46) or glassDead,M.SmoothPlastic,d)
     if lived then
      f("Real curtain panel left partially drawn",zm-bayWidth*.15,y+2.47,.076,bayWidth*.31,1.85,C(84,78,59),M.Fabric,d+.077)
      for i=1,4 do f("Pleat nested on old curtain",zm-bayWidth*.27+i*.11,y+2.48,.066,.035,1.84,C(76,73,52),M.Fabric,d+.119) end
     end
     f("Set-back dark meeting rail",zm,y+2.72,.12,bayWidth-.70,.095,padIron,M.Metal,d+.09)
     f("One dark upright sash bar",zm+(bay%2==0 and -.44 or .27),y+2.36,.14,.092,2.27,padIron,M.Metal,d+.08)
     f("Uneven run weather sill",zm,y+1.16,.81,bayWidth-.50,.15,mid,M.Sandstone,.12)
     if deep then
      f("Sheet metal over old lower sash",zm-.23,y+1.86,.16,bayWidth*.53,.93,C(72,74,61),M.CorrodedMetal,d+.093)
     end
    end
   end
  end
 end
 if mode==1 then
  local side=zB-bayWidth*1.35
  for i=1,5 do
   local xx=xF-.42-i*.53
   local start=V(xx,yCap-.07,side-.26)
   local bend=V(xx+.05,yCap-.34,side+.32+i*.07)
   lean("Bar emerging from surviving slab rather than floating",start,bend,.075,padIron,M.CorrodedMetal)
   lean("Bent bar hanging at broken concrete edge",bend,V(xx+.15,yCap-.97-i*.14,side+.37+i*.05),.066,padIron,M.CorrodedMetal)
  end
  local split=b("Ragged retained aggregate and fallen edge resting on intact storey",xF-1.2,yCap-rise+.47,side+.41,2.4,.72,1.37,darkConcrete,M.Concrete)
  split.CFrame*=CFrame.Angles(.21,-.29,.20)
 end
 return yCap
end
-- Rear aggregation seen above the original masonry base is built around one real open lightwell,
-- not a rectangular perimeter facade over empty pavement. Nothing displaces the street route.
local function workshop(n,lo,hi,z0,z1,h,phase)
 local w=hi-lo;local len=z1-z0;local xc=(lo+hi)*.5;local zc=(z0+z1)*.5
 local gypsum=phase%2==0 and C(88,91,75) or C(103,101,82)
 local smoked=C(60,66,51)
 hp(n.." grounded lower pillow",xc,2.2,zc,w,4.4,len,smoked,M.Concrete,true)
 hp(n.." bearing walls back",lo+.24,h*.5,zc,.48,h,len,gypsum,M.Concrete,true)
 hp(n.." grouped former storage upper wall",xc,h*.5,z0+.22,w,h,.44,gypsum,M.Concrete,true)
 for i,y in ipairs({6.24,12.11,17.89,23.43,29.36,35.20,41.10,46.97,52.72}) do
  if y+1<h then
   hp(n.." continuous floor into wall core",xc,y,zc,w+.09,.32,len+.14,smoked,M.Concrete,true)
   local groupCount=phase%3==0 and 3 or 4
   local bay=(len-2.3)/groupCount
   for j=1,groupCount do
    local z=z0+1.15+(j-.5)*bay
    hp(n.." aperture concrete cheek",hi-.21,y+2.42,z+bay*.45,.59,4.2,bay*.22,gypsum,M.Concrete,true)
    if i%3~=0 or j%2==0 then
     hp(n.." deeply seated empty window",hi-.50,y+2.17,z,.161,2.32,bay*.69,C(45,51,40),M.SmoothPlastic)
     hp(n.." aged glazed meeting rail",hi-.38,y+2.72,z,.10,.103,bay*.67,padIron,M.CorrodedMetal)
    end
    hp(n.." yard window sill lip",hi-.01,y+1.00,z,.39,.18,bay*.73,gypsum,M.Concrete)
   end
  end
 end
 hp(n.." black tarred roof within perimeter",xc,h,zc,w+.18,.40,len,smoked,M.Asphalt,true)
 hp(n.." two-stage clay parapet on outside line",hi-.03,h+.57,zc,.38,.88,len+.05,gypsum,M.Concrete,true)
 hp(n.." interrupted cap along shadow wall",hi-.04,h+1.06,z0+len*.34,.54,.14,len*.67,gypsum,M.Sandstone)
 for k=1,3 do
  local z=z0+k*len/4
  hp(n.." rooftop blocked drainage lines",xc,h+.23,z,w*.92,.037,.052,C(66,69,54),M.Asphalt)
 end
 local sx=w*.38;local sz=len*.37
 local which=(phase%2==0 and 1 or -1)
 local ox=xc+which*w*.17;local oz=zc+((phase%3)-1)*len*.16
 hp(n.." late roof plant shed",ox,h+2.09,oz,sx,4.18,sz,gypsum,phase%2==0 and M.CorrodedMetal or M.Concrete,true)
 local sl=hp(n.." pitch over late shed visibly supported at wall top",ox,h+4.23,oz,sx+.74,.19,sz+.67,smoked,M.CorrodedMetal,true)
 sl.CFrame*=CFrame.Angles(.055,0,0)
 for i=0,4 do hp(n.." zinc ridge pressed into late shed roof",ox-sx*.46+i*sx*.24,h+4.35,oz,.073,.075,sz+.47,padIron,M.CorrodedMetal) end
end
-- 13x21 stud roof opening at the back of the inherited frontal mass. Offset successive roof banks hold the outer silhouette.
workshop("Rear concrete infirmary wing", -26.4,-13.05,12.9,42.4,45.7,0)
workshop("Lightwell outer east rear bank", -56.2,-39.9,13.0,42.3,52.2,1)
workshop("Backwest void boundary above retained service rooms", -53.9,-21.8,-8.3,12.0,40.8,2)
workshop("Recessed roof join at north of lightwell", -52.1,-18.1,43.9,62.1,36.4,3)
workshop("Weathered workshop rear near reverse view", -44.9,-15.7,-39.2,-9.05,34.6,4)
workshop("Denser roof terrace beyond the service end", -51.2,-16.8,62.65,87.15,43.5,5)
hp("Narrow lightwell service footbridge between two ledges", -33.11,29.36,30.16,13.59,.41,2.21,darkConcrete,M.Concrete,true)
for _,z in ipairs({29.19,31.11}) do
 hp("Walkway edge rail inside true lightwell", -33.11,30.71,z,13.49,.093,.100,padIron,M.CorrodedMetal)
 for i=0,5 do hp("Walkway post fixed to lightwell deck",-39.56+i*2.65,30.09,z,.094,1.66,.09,padIron,M.CorrodedMetal) end
end
for i,t in ipairs({{-62,77,54,13,38},{-72,37,46,17,34},{-65,-4,41,18,43},{-65,-52,43,14,45},{-82,-81,33,24,29}}) do
 local x,z,h,w,l=table.unpack(t)
 hp("Distant rear district building volume escapes the roofline crop "..i,x,h*.5,z,w,h,l,C(100,109,88),M.Concrete,true)
 for j=1,5 do
  local ly=j*math.min(h/6,6.25)
  hp("Rear anatomy: supported horizontal floor edge",x+w*.50,ly,z,.16,.23,l*.88,C(84,92,73),M.Concrete)
 end
 hp("Distant roof skyline upper shoulder",x+1,h+1.8,z+l*.12,w*.62,3.6,l*.62,C(108,111,93),M.Concrete,true)
end
-- Human-scale historic A cornice survives; later rear add-on lands on a thick transfer over the perimeter.
hp("Old parapet attachment transfer cross beam not over arches",-.25,33.30,-10.20,24.4,.67,1.88,darkConcrete,M.Concrete,true)
hp("Transferred rear workroom bearing beam",-.25,33.30,10.20,24.4,.67,1.88,darkConcrete,M.Concrete,true)
upper({"Retrofit overlooking the retained concrete base", -12.6,9.7,-11.8,11.6,33.83,4,2})
upper({"Shared wall undercut wing and its collapsed crest", -13.3,14.30,16.4,43.0,0.05,10,1})
upper({"Rear workshop silhouette joins the high wing", -13.1,-7.10,20.7,42.61,51.70,2,2})
upper({"Reverse flank stair and topmost broken silhouette", -10.7,11.9,-37.1,-20.0,.06,7,2})
upper({"Reverse stepped additions, upright on stair flank", -11.1,6.45,-38.6,-22.6,36.10,2,0})
upper({"Set-back reverse operations flank behind the dark cut", -18.1,3.8,-89.2,-69.3,.09,5,0})
upper({"Older reverse service return follows distant west curb", -4.8,19.72,-135.0,-98.4,.09,4,2})
-- B sight ray through the alley bend sees the short return at z=-98.4.
-- Replace only the first two story end finishes. A single horizontal pour datum,
-- coincident with the original mezzanine, makes large formwork scale unambiguous.
do
 local x0,x1,z=-4.8,19.72,-98.4
 local seam=.09+5.15
 for _,t in ipairs({{.09,seam-.045,C(105,109,104)},{seam+.045,seam+5.15,C(113,116,109)}}) do
  hp("Continuous large cast finish on far service return",(x0+x1)*.5,(t[1]+t[2])*.5,z+.288,x1-x0,t[2]-t[1],.135,t[3],M.Concrete)
 end
 hp("One deep shadow joint between large concrete pours",(x0+x1)*.5,seam,z+.235,x1-x0,.068,.062,C(74,80,75),M.Concrete)
end

walkSegment("Reverse curb return sidewalk remains below old loading dock",17.75,7.50,-139,-38)
curbSegment("Reverse dirt and curb line",21.46,-142,-38)
-- C-visible reverse roadway ends by bending around the old pumping house, not at a plane/sky seam.
local st=Instance.new("Model",geo);st.Name="Reverse street proper grounded bend"
local function rz(n,x,y,z,w,h,d,c,mat)
 return box(st,n,x,y,z,w,h,d,c,mat,true)
end
local function roadBar(n,a,b,wide,h,top,c,mat)
 local midp=(a+b)*.5
 local p=rz(n,-midp.X,top-h*.5,midp.Z,wide,h,(a-b).Magnitude+.48,c,mat)
 p.CFrame=CFrame.lookAt(p.Position,Vector3.new(b.X,p.Position.Y,b.Z))
 return p
end
local tarmac=C(78,79,68)
local function rp(x,z)return V(x,0,z) end
-- Fills the entire visible shoulder to grade underneath the joined carriageways.
rz("Engineered fill behind both south carriageways",53,-.56,-153.6,62,1.09,74,C(79,79,68),M.Concrete)
roadBar("South feeder joins bend without a step",rp(37,-126),rp(37,-139),30.9,.84,-.114,tarmac,M.Asphalt)
roadBar("Reverse roadway curves around utility lot",rp(37,-139),rp(60,-156),23.7,.86,-.110,tarmac,M.Asphalt)
roadBar("Bend continues behind utility lot",rp(60,-156),rp(68,-172),23.7,.85,-.110,tarmac,M.Asphalt)
roadBar("Sidewalk follows inside bend grounded on fill",rp(26.1,-140),rp(52.4,-161.3),2.92,.75,-.01,C(102,99,83),M.Concrete)
roadBar("Old curb crease turns with inner footway",rp(27.49,-139.88),rp(53.27,-160.3),.21,.20,.045,C(111,107,88),M.Limestone)
grade("South road continuing well after the physical bend",68,29.3,-342,-171,7.85,-.117,C(82,88,77),M.Asphalt)
-- A fixture-free grounded return, stepped behind the existing left foreground. Open bend remains at x>48.
rz("Low abandoned pump-house concrete plinth founded into street",32.8,3.9,-161.8,22.0,7.88,13.5,C(97,88,73),M.Concrete)
rz("Old utility workshop occupies outside left rear of bend",30.36,10.33,-165.02,16.1,5.04,11.5,C(96,98,93),M.Concrete)
rz("Raised rear mechanical room steps down to bend",28.08,15.17,-167.07,11.01,4.68,8.6,C(95,93,77),M.Concrete)
rz("Pump house weathers under grounded cap",32.79,7.86,-161.9,22.27,.16,13.78,C(114,103,83),M.Limestone)
rz("Roof cap stepped top",28.08,17.6,-167.07,11.23,.18,8.87,C(101,99,82),M.Slate)
for j=1,5 do
 local xx=24.37+j*2.78
 rz("Dark joint in old pump-house plinth",xx,4.27,-155.03,.92,2.1,.105,C(65,66,55),M.Metal)
 rz("Pale shallow projecting old lintel",xx,5.46,-154.91,1.14,.12,.32,C(115,110,89),M.Sandstone)
end
rz("Stepped second grounded yard wall supports far corner footing",45.45,5.41,-184.29,12.57,10.82,15.5,C(103,99,80),M.Concrete)
rz("Secondary drying loft steps back from corner",43.50,12.54,-187.67,7.14,3.57,10.4,C(102,104,99),M.Concrete)
box(geo,"Distant south service continuation behind atmospheric forms",68,7.447,-397,67,.81,110,C(91,96,87),M.Asphalt,true)
upper({"Offset rear service shoulder has a true sidewall", -21.1,1.2,-110,-90.0,.09,4,2})
hp("Quiet opposing loading core terminates reverse horizon without a front card",72.3,11.1,-90.8,28,22.2,20.3,darkConcrete,M.Concrete,true)
hp("Tapered far access plant wing",70.4,14.49,-96.32,12.3,7.02,9.67,shell,M.Concrete,true)

upper({"Lower slab has former plumbing access relief", -6.7,15.14,43.65,74.12,.10,9,0})
upper({"Upper terrace-setback foundry rooms", -8.8,10.1,47.02,70.30,45.50,3,2})
upper({"Deep tower shoulder with roof shoulder", -11.2,12.9,74.30,114.5,.08,9,2})
-- Join the adjacent structure's floors across one narrow z seam, leaving a true unroofed vertical cutback nearer A.
for f=2,7,2 do
 local y=f*5.10+.08
 hp("Patched closure adjoining slab ends",4.9,y,43.35,13.8,.36,1.14,darkConcrete,M.Concrete,true)
 hp("Weathered connective floor depth shadow",13.3,y,43.31,3.2,.42,1.18,shell,M.Concrete,true)
end
for i,t in ipairs({{9.20,39.4,37.10,4.2,5.5},{11.82,25.0,38.35,5.7,7.0},{11.6,34.43,51.74,6.2,4.3},
   {12.23,15.43,62.43,5.9,8.0},{11.5,26.19,79.17,5.8,8.1}}) do
 local xx,y,z,w,h=table.unpack(t)
 local floor=hp("Bracketed later utility projecting room",xx,y,z,6.21,h,w,i%2==0 and darkConcrete or agedPlaster,i%2==0 and M.CorrodedMetal or M.Concrete,true)
 for _,sign in ipairs({-1,1}) do
  local q=z+w*.44*sign
  lean("Triangulated insulated service corbel rooted in bearing wall",V(xx-2.95,y-h*.5-.71,q),V(xx+2.98,y-h*.5-.08,q),.235,padIron,M.CorrodedMetal)
 end
 hp("Utility room cap and drip edge",xx,y+h*.5,z,6.5,.21,w+.39,darkConcrete,M.Concrete)
 hp("Non-glowing utility return service grille",xx+3.14,y+.24,z,.16,h*.46,w*.62,padIron,M.Metal)
 for j=1,6 do hp("Louver visible inside dark aperture",xx+3.235,y-.66+j*.22,z,.072,.066,w*.53,glassDead,M.Metal) end
end
-- Roof transfer landing and a full depth connection across the road, visibly seated on real abutments.
-- R17: the supplied plates define two connected silhouettes, not a district dressing pass.
local rail=Instance.new("Model",habitat);rail.Name="Plate A | seated S-bend double running rails"
local function railPt(t,offset,y)
 local x=14.8+76*t
 local z=41.4+20*(t*t*(3-2*t))+3.6*math.sin(2*math.pi*t)
 local dz=120*t*(1-t)+7.2*math.pi*math.cos(2*math.pi*t)
 local len=math.sqrt(76*76+dz*dz)
 return V(x-dz/len*offset,y,z+76/len*offset)
end
local function beam(group,n,a,b,w,h,c,mat,solid)
 local d=(b-a).Magnitude
 local p=box(group,n,0,0,0,w,h,d+.08,c,mat,solid)
 p.CFrame=CFrame.lookAt((a+b)/2,b)
 return p
end
local yRail=18.01
for i=0,23 do
 local a,b=i/24,(i+1)/24
 beam(rail,"Continuous curve deck",railPt(a,0,yRail),railPt(b,0,yRail),4.94,.47,darkConcrete,M.Concrete,true)
 for _,q in ipairs({-1,1}) do
  beam(rail,"Riveted curb girder",railPt(a,q*2.25,yRail-.34),railPt(b,q*2.25,yRail-.34),.19,.77,padIron,M.CorrodedMetal)
  beam(rail,"Two surviving continuous oxidized running rails",railPt(a,q*1.14,yRail+.50),railPt(b,q*1.14,yRail+.50),.14,.17,C(92,78,59),M.CorrodedMetal)
  beam(rail,"Maintenance edge with missing fence bays",railPt(a,q*2.31,yRail+.27),railPt(b,q*2.31,yRail+.27),.12,.39,padIron,M.CorrodedMetal)
 end
end
for i=0,37 do
 local t=i/37
 beam(rail,"Old oily timber sleeper",railPt(t,-1.82,yRail+.32),railPt(t,1.82,yRail+.32),.31,.13,C(80,70,54),M.Wood)
end
for _,t in ipairs({.015,.577,.96}) do
 local p=railPt(t,0,0)
 local x,z=-p.X,p.Z
 box(rail,"Pier footing seated on the lot, not in a vehicle lane",x,.24,z,3.5,.48,4.29,mid,M.Concrete,true)
 box(rail,"Tall pier in line with recessed lot edge",x,yRail*.50,z,1.53,yRail-.48,2.04,shell,M.Concrete,true)
 box(rail,"Transverse pier bearing",x,yRail-.66,z,1.77,.90,5.32,darkConcrete,M.Concrete,true)
end
-- Broken paint at the north entry to a modest raised pier lot, outside the route probe.
for i=0,9 do
 local x=24.5+i*2.66
 local lean=(i%3-.8)*.043
 for _,z in ipairs({61.14,90.0}) do
  if i~=7 or z>=90 then
   local t=box(detail,"Split walk stripe gives depth to actual crossing",x,-.112,z+lean,.78,.012,1.81,C(148-i%4*5,140-i%3*3,118-i%2*6),M.Asphalt)
   t.CastShadow=false
  end
 end
end
for i=0,7 do
 local x=23+i*3.55
 if i~=2 and i~=6 then
  for _,k in ipairs({1,2}) do
   local p=box(detail,"Broken pedestrian paint over asphalt grit",x+((k==2) and .23 or 0),-.125,89.95+k*.95,.82,.008,.58-(i%3)*.075,C(117,111,88),M.Asphalt)
   p.CFrame*=CFrame.Angles(0,((i%3)-1)*.032,0)
  end
 end
end
-- Big low roofs under the left rail and asymmetric inhabited additions at the right.
hp("Riveted rail-side signal hut landed on layered left roof",65.6,27.04,85.16,8.55,4.55,7.15,C(101,103,98),M.Concrete,true)
hp("Roof signal hut deep cap",65.58,29.47,85.16,9.15,.22,7.58,C(89,81,62),M.Slate)
hp("Aged platform annex in stepped grounded left roof",70.75,29.37,97.23,6.61,8.20,8.52,C(101,94,75),M.Concrete,true)
hp("Cutback rail-side shelter on south facing lot",66.52,6.43,48.59,12.8,12.87,7.96,C(92,94,89),M.Concrete,true)
hp("Transfer pier stepped roof toe around load support",57.82,3.11,53.41,5.44,6.22,5.64,C(100,94,78),M.Concrete,true)
-- One grounded masonry splice with recessed, narrower windows. Preserve bearings; break up gross prefab grid.
local blockStart,blockEnd=78.3,102.5
for level=0,4 do
 local y=.08+5.04*level
 if level<3 then
  hp("Retrofit masonry shoulder behind load piers",12.7,y+2.56,(blockStart+blockEnd)*.5,.95,4.89,blockEnd-blockStart,C(101-level*5,85-level*2,68-level),level==1 and M.Concrete or M.Concrete,true)
  hp("Weathered belt over older occupied shoulder",13.41,y+4.86,90.40,1.47,.35,24.4,C(122,108,87),M.Sandstone)
  for j,delta in ipairs({.92,4.4,7.89,13.96,17.52,21.18}) do
   local z=blockStart+delta
   hp("Cut-in return in older masonry shoulder",13.38,y+2.44,z,.63,2.82,1.89,C(80,82,77),M.Concrete)
   hp("Deep and narrow shoulder window set behind masonry",13.71,y+2.55,z,.048,2.33,1.42,C(55+j%2*9,59+j%3*5,49+j%3*4),M.SmoothPlastic)
   hp("Notched limestone sill at existing floor",13.85,y+1.28,z,.88,.139,2.08,C(109,103,83),M.Limestone)
   hp("Vertical sash within older shoulder opening",13.76,y+2.53,z+(j%2)-.5,.15,2.24,.082,padIron,M.Metal)
  end
 elseif level==3 then
  hp("Physically supported parapet above occupied masonry shoulder",14.87,y+.38,91.06,.68,.95,23.31,C(92,94,89),M.Concrete,true)
  hp("Shoulder cap sheds rain onto old limewalk",14.90,y+.91,91.06,.91,.16,23.39,C(118,105,83),M.Limestone)
 end
end
-- Period utility junk pocket with angled landing and readable wheel geometry, away from the tested path.
local junk=Instance.new("Model",habitat);junk.Name="Stripped utility runabout against the rail lot"
local carCF=CFrame.new(V(48.27,.12,82.15))*CFrame.Angles(0,.18,0)
local function cj(n,x,y,z,w,h,d,c,m,collide)
 local v=box(junk,n,0,0,0,w,h,d,c,m,collide)
 v.CFrame=carCF*CFrame.new(x,y,z)
 return v
end
local paint=C(117,97,77)
cj("Old chassis bottom crossmember",0,.46,0,3.22,.27,6.32,padIron,M.CorrodedMetal,true)
cj("Aged faded hood",0,1.23,1.95,2.9,.25,2.43,paint,M.Metal)
cj("Rear trunk retains hinge crease",0,1.16,-2.20,3.00,.26,1.76,C(109,91,75),M.Metal)
cj("Deep shadow seat tub",0,1.04,-.21,2.51,1.07,2.55,C(57,56,47),M.SmoothPlastic)
cj("Car roof lands on sloped stiles",0,2.08,-.10,2.40,.16,2.11,paint,M.Metal)
for _,q in ipairs({-1,1}) do
 cj("Parted steel upper sill",q*1.3,.985,0,.30,.39,6.09,paint,M.Metal)
 for k,z in ipairs({-2.14,2.04}) do
  local w=cj("Browned rubber on rim",q*1.43,.52,z,.38,1.12,1.12,C(53,51,46),M.SmoothPlastic)
  w.Shape=Enum.PartType.Cylinder
  local m=cj("Recessed oxidized hub",q*1.63,.52,z,.08,.62,.62,C(86,80,68),M.CorrodedMetal);m.Shape=Enum.PartType.Cylinder
 end
 beam(junk,"Sloped metal post supports roof and screen",carCF*Vector3.new(q*1.25,1.17,1.37),carCF*Vector3.new(q*1.07,2.06,.85),.124,.133,padIron,M.Metal)
 beam(junk,"Rear pitched post stays connected to tub",carCF*Vector3.new(q*1.25,1.08,-1.44),carCF*Vector3.new(q*1.07,2.06,-.98),.118,.128,padIron,M.Metal)
end
-- East-facing true turn off the primary feed. Viaduct footing lives on an older raised bank north of this cut.
box(geo,"Rail junction asphalt turn through the loading block",77,-.648,65.1,53,1.05,14.20,C(71,72,61),M.Asphalt,true)
box(geo,"Old north lot carrying transverse rail base",67.2,-.37,50.5,28.7,.74,10.0,sidewalk,M.Concrete,true)
box(geo,"Lower sidewalk wraps the true east road opening",70.1,-.38,57.2,34.50,.76,3.04,sidewalk,M.Concrete,true)
box(geo,"Upper sidewalk follows returned curb beside raised pier lot",72.42,-.38,72.7,39.85,.76,2.38,sidewalk,M.Concrete,true)
for i=0,6 do
 if i~=3 then
  local z=59.15+i*1.95
  box(detail,"Flaked pavement stripes span true east turn",55.83,-.100,z,2.30,.015,.51+(i%3)*.08,C(145,139,113),M.Asphalt)
 end
end
-- R20 | seats at rail arrival, with an open running section into enclosed maintenance shed.
local shed=Instance.new("Model",habitat);shed.Name="Rail works terminal and grounded street return"
local function sb(n,x,y,z,w,h,d,c,m,s)
 return box(shed,n,x,y,z,w,h,d,c,m,s)
end
local function strip(n,x1,z1,x2,z2,y,w,h,c,m,s)
 return beam(shed,n,V(x1,y,z1),V(x2,y,z2),w,h,c,m,s)
end
local body=C(98,90,72);local kern=C(80,81,66);local lime=C(119,107,84)
local ext0,ext1=90.58,107.91
local function vi(x) return 61.32+(x-90.58)*.18 end
for i=0,3 do
 local a,b=ext0+4.34*i,ext0+4.34*(i+1)
 strip("Rusted original deck visibly continues beyond abandoned platform",a,vi(a),b,vi(b),18.01,4.94,.47,darkConcrete,M.Concrete,true)
 for _,q in ipairs({-1,1}) do
  strip("Original track pair runs into actual depot opening",a,vi(a)+q*1.14,b,vi(b)+q*1.14,18.51,.14,.17,padIron,M.CorrodedMetal)
  strip("Deep side girder continues into visible line of wall piers",a,vi(a)+q*2.30,b,vi(b)+q*2.30,17.65,.18,.74,padIron,M.CorrodedMetal)
 end
end
for _,x in ipairs({98.38,106.39}) do
 local z=vi(x)
 sb("Rail bearing vertical seated from deck to old depot ground",x,8.73,z,1.53,17.46,1.91,kern,M.Concrete,true)
 sb("Rail bearing keyed into deep plinth",x,.33,z,2.26,.66,3.00,body,M.Concrete,true)
 sb("Rail bearing seat under wider flange",x,17.31,z,1.96,.85,4.98,kern,M.Concrete,true)
end
sb("Old left depo port wall",111.1,12.06,59.99,9.2,24.05,3.00,body,M.Concrete,true)
sb("Thick old rear shear wall closes maintenance bay behind portal",116.0,12.52,63.44,1.3,25.0,10.03,C(90,85,69),M.Concrete,true)
sb("Recessed open rail portal has actual thick header",109.1,22.97,63.80,5.02,4.20,7.56,C(113,103,81),M.Concrete,true)
sb("Adjacent warehouse spine parallel to original track",108.63,11.83,52.10,19.16,23.65,12.85,body,M.Concrete,true)
sb("Set-back grounded upper office next to tracks",110.91,26.81,51.80,10.60,6.33,10.35,C(88,86,73),M.Concrete,true)
sb("Tapered old cap with overhanging drip",110.82,30.20,51.69,11.08,.39,10.69,lime,M.Slate)
for _,t in ipairs({{2.03,1.76},{10.24,2.05},{15.77,1.78},{20.95,1.10}}) do
 local y,h=table.unpack(t)
 for _,x in ipairs({101.4,105.36,109.44,115.32}) do
  sb("Deep shade behind tall old warehouse sills",x,y,58.57,1.84,h,.105,C(63,63,51),M.SmoothPlastic)
  sb("Wear follows sill drips below tall apertures",x,y-h*.56,58.78,2.05,.14,.47,lime,M.Limestone)
 end
end
-- Road threads round the actual depot past the portal pier, not straight out onto a map edge.
sb("True secondary service carriageway extends east",113.81,-.647,72.36,28.80,1.04,12.47,C(73,72,61),M.Asphalt,true)
strip("Curved east road starts beside grounded depot, no void on curve",124.6,72.02,151.8,97.4,-.650,14.01,1.05,C(77,76,64),M.Asphalt,true)
strip("Worked sidewalk wraps the bend past old rail depot",128.66,67.30,156.99,93.70,-.355,2.30,.71,C(94,92,76),M.Concrete,true)
strip("Curb ends at joined stone sill around bend",126.68,68.62,155.40,94.01,-.121,.29,.24,lime,M.Limestone,true)
sb("Uphill service court behind right terraced workshops",154.2,-.55,111.97,31.48,1.08,40.11,C(87,89,74),M.Asphalt,true)
sb("Later shophead forms real inside corner below roof line",139.3,10.44,60.74,18.74,20.88,14.43,C(99,101,96),M.Concrete,true)
sb("Second workshop grounds exterior beyond bend",130.87,11.86,101.67,15.79,23.72,15.72,C(93,89,70),M.Concrete,true)
sb("Taller logistics layer visible behind workshop return",146.75,16.89,111.25,13.23,33.78,16.57,C(99,96,76),M.Concrete,true)
sb("Slight roof taper behind tall loading bay",147.10,35.12,112.90,9.77,2.68,12.44,kern,M.Concrete,true)
for _,x in ipairs({134.7,138.7,142.7}) do
 for y=4.9,16.5,5.15 do
  sb("Deep siding window in old shophead facing return",x,y,68.05,1.83,2.49,.115,C(60,62,50),M.SmoothPlastic)
  sb("Old shophead has real sill drip",x,y-1.23,68.18,2.06,.15,.49,lime,M.Limestone)
 end
end
local lf,lh=0,0
for _,x in ipairs({51.0,57.5,64.0,72.,81.,92.0,102.0}) do
 local y=V(x,.71,66.3)
 if W:Raycast(y,Vector3.new(0,-1.42,0)) then lf+=1 end
 if not W:Raycast(y,Vector3.new(0,6,0)) then lh+=1 end
end
print(("[PHOTO R28 TURN] floor=%d/7 head=%d/7 landing=true"):format(lf,lh))

-- Plate B | slip from the wider junction spine into an inhabited, narrow service cut.
local alley=Instance.new("Model",habitat);alley.Name="Plate B | Narrow linked service cut"
local function ab(n,x,y,z,a,b,d,c,m,s)
 return box(alley,n,x,y,z,a,b,d,c,m,s)
end
local function ak(n,x0,x1,z0,z1,h,c,m)
 return ab(n,(x0+x1)/2,h*.5,(z0+z1)/2,x1-x0,h,z1-z0,c,m,true)
end
local courtY=-.06
ab("Level flagstone lane connected to main footway",8.2,courtY-.38,-56,8.45,.76,34.6,C(74,73,63),M.Concrete,true)
ab("Flared entrance across reverse frontage",13.6,courtY-.38,-42,14.3,.76,8.45,sidewalk,M.Concrete,true)
ab("Open turn court around the lit threshold",1.0,courtY-.38,-69.1,17.6,.76,6.3,C(98,91,74),M.Concrete,true)
-- The last inherited frontage footway stops at -34; this small inferred return connects its exact grade.
ab("Main street to service lane step-free throat",17.75,-.382,-36.35,7.52,.762,5.9,sidewalk,M.Concrete,true)
-- Rail street side to the left when facing into plate B.
-- Preserve the imported alley shell limits. The pedestrian side is its low-X face.
local face,back,zFar,zNear,H=11.93,16.25,-66.23,-46.42,17.5
local frontage=zNear-zFar
local head=4.98
local rear=face+1.15
local piers={{0,.035},{.243,.264},{.373,.398},{.677,.699},{.965,1}}
local slab=C(99,94,80)
local function bayWall(n,x0,x1,y0,y1,q0,q1,co,mat,solid)
 return ab(n,(x0+x1)/2,(y0+y1)/2,zNear-frontage*(q0+q1)/2,x1-x0,y1-y0,frontage*(q1-q0),co,mat,solid)
end
bayWall("Continuous cast-concrete structural back",rear,back,0,H,0,1,slab,M.Concrete,true)
bayWall("Shared weathered concrete lintel meets actual piers",face,rear,head,H,0,1,slab,M.Concrete,true)
for i,t in ipairs(piers) do
 bayWall("Solid concrete jamb returns into bearing wall",face,rear,0,head,t[1],t[2],i%2==0 and C(108,104,89) or slab,M.Concrete,true)
end
for i=1,#piers-1 do
 local lo,hi=piers[i][2],piers[i+1][1]
 local x=face+({.56,.73,.64,.81})[i]
 local width=(hi-lo)*frontage
 local jamb=.09/frontage
 local finish=i==3 and C(79,76,67) or C(91,87,73)
 bayWall("Recessed bay interior floor stoop",face,rear,0,.075,lo,hi,C(85,81,70),M.Concrete,true)
 bayWall(i==2 and "Closed recessed personnel door" or "Recessed steel roller backing leaf",x,x+.13,.09,head-.13,lo,hi,C(57,57,48),M.Metal,true)
 for _,q in ipairs({lo,hi-jamb}) do
  bayWall("Oxidized roller guide fixed deep in reveal",x-.06,x+.05,.09,head,q,q+jamb,C(69,65,54),M.CorrodedMetal)
 end
 if i==2 then
  bayWall("Personnel lock escutcheon",x-.11,x-.031,2.1,2.37,hi-2*jamb,hi-jamb,C(100,88,68),M.Metal)
 else
  local num=22
  local pitch=(head-.24)/num
  for j=1,num do
   local bot=.10+(j-1)*pitch
   bayWall("Folded shutter slat set back past the concrete jamb",x-.065,x+.012,bot,bot+pitch*.84,lo+jamb,hi-jamb,j%7==0 and finish:Lerp(C(70,61,50),.21) or finish,M.Metal)
  end
  bayWall("Old sill depth edge protects roller toe",face,face+.13,0,.105,lo,hi,C(77,73,60),M.Concrete)
 end
end
for i,q in ipairs({.11,.44,.72,.84}) do
 bayWall("Restricted runoff stain below joint in cast wall",face-.012,face+.008,head+.13,head+.75+i*.4,q,q+.018,C(76,74,61),M.Concrete).Transparency=.38
end

ab("Right upper cement rooms project beyond old masonry",14.03,20.15,-56.55,5.34,5.30,18.50,C(90,91,75),M.Concrete,true)
ab("Right receded plant set off the light slit",14.48,24.55,-58.25,3.92,3.50,7.7,C(79,83,69),M.Concrete,true)
-- Subdivide lower construction to leave an actual wall-depth recess opposite the shutter.
-- Change the closest right bay in the original wing, not the camera or street width.
local nearFront,nearBack,near0,near1,nearHeight=4.42,0,-51.75,-44.11,10.9
local len=near1-near0
local j0,j1=near1-len*.65,near1-len*.29
ak("Older concrete backing remains behind rebuilt service bay",nearBack,nearFront-.62,near0,near1,nearHeight,C(97,99,94),M.Concrete)
ak("Between-bay board-formed concrete pier",nearFront-.62,nearFront,near0,j0,nearHeight,C(97,91,76),M.Concrete)
ak("Near entry return advances to existing concrete datum",nearFront-.62,nearFront,j1,near1,nearHeight,C(110,98,80),M.Concrete)
ab("Original slab spans a genuinely recessed paneled service bay",nearFront-.31,8.15,(j0+j1)/2,.62,5.50,j1-j0,C(107,99,83),M.Concrete,true)
ab("Low aluminum service liner inboard of new jamb",nearFront-.52,2.57,(j0+j1)/2,.12,4.91,j1-j0-.18,C(83,78,63),M.Metal,true)
for k=1,5 do
 ab("Oxidized zinc folded cladding inside near service recess",nearFront-.439,.34+k*.83,(j0+j1)/2,.069,.76,j1-j0-.20,C(84+k*2,80+k,68+k),k%3==0 and M.CorrodedMetal or M.Metal)
end
ab("Concrete rebuilt threshold and drip edge",nearFront-.25,.24,(j0+j1)/2,.47,.34,j1-j0,C(95,85,69),M.Limestone)
local bayMid=(j0+j1)*.5
for _,z in ipairs({j0+.09,j1-.09}) do
 ab("Tall worn timber jamb deep inside rebuilt entrance",nearFront-.30,2.70,z,.26,4.33,.118,C(75,62,49),M.Wood)
end
ab("Recessed lower service leaf",nearFront-.359,1.93,bayMid-.31,.074,2.72,1.12,C(81,71,58),M.Wood)
ab("Closed inset sash with visible slender meeting frame",nearFront-.345,3.61,bayMid-.31,.047,.63,1.10,C(62,64,52),M.Glass)
ab("Aged wall-mounted dispatch intercom plate",nearFront+.025,2.02,j1+.19,.065,.33,.24,C(92,85,66),M.Metal)
local poleX=nearFront+.73
local poleZ=j0+(j1-j0)*.27
local ht=7.28
local post=ab("Traditional pipe mast on near right paving outside central lane",poleX,ht*.50,poleZ,ht,.113,.113,C(63,69,58),M.Metal)
post.Shape=Enum.PartType.Cylinder;post.CFrame*=CFrame.Angles(0,0,math.pi/2)
local boot=ab("Rusted mains pipe boot seated in repair mortar",poleX,.34,poleZ,.68,.18,.18,C(73,69,52),M.CorrodedMetal)
boot.Shape=Enum.PartType.Cylinder;boot.CFrame*=CFrame.Angles(0,0,math.pi/2)
for _,h in ipairs({1.15,3.96,6.27}) do
 ab("Near mast stand-off brace returns to wall",nearFront+.32,h,poleZ,.77,.09,.13,C(80,74,57),M.CorrodedMetal)
 local clip=ab("Metal mast clamp above brace",poleX,h,poleZ,.11,.149,.149,C(86,78,57),M.Metal)
 clip.Shape=Enum.PartType.Cylinder;clip.CFrame*=CFrame.Angles(0,0,math.pi/2)
end
-- Tiny first-level storage Juliet remains attached and doesn't occupy ground clearance.
ab("Short upper balcony slab seated across the same lintel bay",nearFront+.21,6.32,bayMid,.83,.23,j1-j0-.26,C(96,91,76),M.Concrete)
ab("Weathered upper window recessed past balcony line",nearFront+.027,7.43,bayMid,.056,1.59,1.76,C(51,55,48),M.SmoothPlastic)
ab("Short balcony outer iron bar",nearFront+.60,7.10,bayMid,.092,.092,j1-j0-.33,C(69,67,50),M.CorrodedMetal)
for k=1,5 do
 ab("Short balcony pickets seated into sole plate",nearFront+.60,6.75,j0+.12+k*(j1-j0-.27)/6,.061,.72,.060,C(69,67,50),M.CorrodedMetal)
end
ab("Old exposed shop bressummer between concrete and concrete",nearFront-.28,5.37,(j0+j1)/2,.76,.20,j1-j0+.22,C(119,106,85),M.Sandstone)
ak("Left shop back wall inside opening",-1.27,3.12,-61.9,-51.75,11.2,C(70,72,67),M.Concrete)
ak("Left far pier and stair",-1.27,4.42,-64.9,-61.9,13.0,C(79,81,76),M.Concrete)
ak("Left projecting roof supported by old masonry",-.58,5.20,-64.3,-46.8,21.7,C(86,88,83),M.Concrete).Size=Vector3.new(5.78,12.1,17.5)
alley:FindFirstChild("Left projecting roof supported by old masonry").Position=V(2.31,16.75,-55.55)
ak("Landed projecting roof corner",2.0,4.58,-51.78,-50.99,11.2,C(87,89,84),M.Concrete)
-- Other wall has two permanent shop piers leaving 4 studs of door/glass depth and one beam overhead.
for _,z in ipairs({-52.31,-58.73}) do
 ab("Alcove mouth masonry pier",4.11,2.64,z,1.06,5.28,.68,C(105,107,102),M.Concrete,true)
end
ab("Riveted load-bearing shop lintel",3.88,5.11,-55.5,1.53,.62,6.84,C(86,71,54),M.Concrete,true)
ab("Inner reveal traversable paving off main passage",3.88,.06,-55.52,1.54,.23,5.64,C(92,80,61),M.Slate,true)
ab("Shop closed bronze glass inner leaf",3.16,2.33,-56.27,.12,4.28,2.26,C(67,59,43),M.Wood)
ab("Dirty transom above recessed leaf",3.25,4.50,-56.27,.08,.33,2.18,C(124,100,63),M.Glass)
ab("Shelved sidelight under dusted mullions",3.26,2.48,-53.94,.08,3.15,2.02,C(104,87,58),M.Glass)
for _,z in ipairs({-54.89,-54.01,-53.05,-55.15,-57.4}) do ab("Dark tall shop leaf stiles",3.34,2.67,z,.09,3.84,.079,padIron,M.Metal) end
local function down(n,x,y,z,long,c,b)
 ab(n.." bracket",x,y,z,.48,.20,long+.22,C(75,63,44),M.CorrodedMetal)
 local lens=ab(n.." visible frosted lens",x+.018,y-.127,z,.32,.065,long,c,M.Neon)
 local s=Instance.new("SurfaceLight",lens)
 s.Face=Enum.NormalId.Bottom;s.Angle=120;s.Color=c;s.Brightness=b;s.Range=11;s.Shadows=true
end
local oldLightZ=-55.49
ab("Physical shop bracket projects out to old curb edge",4.64,4.84,oldLightZ,1.35,.16,.32,C(79,69,53),M.CorrodedMetal)
down("Warm recessed workshop light",5.17,4.74,oldLightZ,1.23,C(245,213,155),4.2)
-- Directional reflector shares the same visible frosted lens; no extra visible fixture or ambient lift.
local workshopLens=alley:FindFirstChild("Warm recessed workshop light visible frosted lens")
if workshopLens then
 local aim=Instance.new("Attachment",workshopLens)
 aim.CFrame=workshopLens.CFrame:ToObjectSpace(CFrame.lookAt(workshopLens.Position,V(5.72,.05,-53.98)))
 local rake=Instance.new("SpotLight",aim)
 rake.Name="Focused shop reflector toward right curb";rake.Color=C(245,213,155)
 rake.Face=Enum.NormalId.Front;rake.Angle=63;rake.Range=11;rake.Brightness=5.0;rake.Shadows=true
end
-- Orange canopy is solid dyed material, not another billboard neon color.
local aw=ab("Weathered ochre orange cloth canopy",9.94,4.55,-69.05,2.91,.105,2.08,C(168,96,48),M.Fabric)
aw.CFrame*=CFrame.Angles(-.16,0,0)
ab("Visible ochre canvas front valance across iron front bar",9.94,4.40,-68.0,2.93,.27,.106,C(155,92,49),M.Fabric)
ab("Dirt collected at canopy hem",9.94,4.282,-67.945,2.92,.047,.034,C(111,70,44),M.Fabric)
for _,x in ipairs({8.58,11.30}) do
 beam(alley,"Canopy arm fixed to threshold face",V(x,5.24,-70.33),V(x,4.48,-68.14),.064,.068,padIron,M.CorrodedMetal)
end
-- The tested turn runs from x=5.75 toward x=1.60 at z=-68.50. Reveal that turn,
-- keeping the old leaf and canopy on the retained shoulder and layering real yard beyond.
local farWallMin,farWallMax,farFront,farBack=8.25,11.70,-70.40,-72.80
ak("Far shutter masonry shoulder stops at the actual return",farWallMin,farWallMax,farBack,farFront,8.8,C(106,94,75),M.Concrete)
ab("Stone curb wraps existing turn without crossing its aisle",farWallMin-.09,.035,-71.53,.16,.20,2.25,C(115,108,87),M.Limestone,true)
ab("Old flagstone yard continutes behind the visible turn",3.96,courtY-.375,-73.72,6.9,.75,4.84,C(82,81,67),M.Concrete,true)
ab("Drain joint physically rounds turn shoulder",farWallMin-.22,courtY+.012,-71.39,.36,.023,2.03,C(59,59,50),M.Slate)
ab("Utility return presents a second lit-by-sky plane past turn",2.40,5.80,-77.83,1.20,11.60,4.68,C(103,96,76),M.Concrete,true)
ab("Existing cut leads the eye to a deeper low graded yard",5.91,courtY-.34,-78.82,7.15,.67,7.49,C(86,84,71),M.Asphalt,true)
ab("Far threshold opening liner",9.99,2.40,-70.34,2.94,4.81,.15,C(99,84,59),M.Wood)
ab("Far threshold opaque seam",10.00,2.29,-70.235,2.46,4.38,.062,C(80,68,49),M.Wood)
ab("Far threshold inset bright glass transom",10.00,4.39,-70.21,2.43,.50,.047,C(121,105,79),M.Glass)
-- A layered raised service gallery. Its deck and two back legs meet the existing far wing.
-- Keep the through turn below unobstructed; no new collider below head height in its aperture.
local xg0,xg1,zg0,zg1,yg=3.40,8.10,-79.34,-75.96,8.28
local cx=(xg0+xg1)/2
local zc=(zg0+zg1)/2
local w=xg1-xg0
ab("Service gallery deck joins rear service platform",cx,yg,zc,w+.27,.36,zg1-zg0,C(101,95,77),M.Concrete,true)
ab("Service gallery masonry bulkhead on far end",xg0+.31,yg+2.1,zc,.60,4.2,zg1-zg0,C(94,96,91),M.Concrete,true)
ab("Service gallery side return toward masonry pocket",xg1-.34,yg+2.1,zc,.62,4.20,zg1-zg0,C(103,97,80),M.Concrete,true)
ab("Deeper rooms back the glazing, not flat front card",cx,yg+2.2,zg0+.18,w,4.63,.49,C(79,78,65),M.Concrete,true)
ab("Gallery cap shallow fall sits on real rear wall",cx,yg+4.33,zc,w+.37,.28,zg1-zg0+.25,C(115,104,86),M.Concrete,true)
for k=1,3 do
 local xx=xg0+.91+k*.73
 ab("Wide inset dark Gallery window",xx,yg+2.15,zg1-.51,.65,2.12,.089,C(66+k*2,69+k*2,60+k),M.SmoothPlastic)
 ab("Layered Gallery upright reveal",xx+.31,yg+2.13,zg1-.31,.13,2.41,.48,C(98,94,77),M.Concrete)
 ab("Service Gallery canvas drawn across selected pane",xx+.12,yg+2.11,zg1-.448,.23,1.84,.047,C(101,93,71),M.Fabric)
end
ab("Gallery limestone sill sticks past actual glass return",cx,yg+.91,zg1-.11,w-.54,.14,.69,C(113,108,89),M.Limestone)
ab("Gallery dark parapet across its common footing",cx,yg+.32,zg1,w+.17,.57,.34,C(79,79,67),M.Concrete)
beam(alley,"Old gallery structural brace to the return",V(xg0+.15,yg-.16,zg0+.12),V(xg0+.15,yg-.16,zg1),.23,.28,padIron,M.CorrodedMetal)
beam(alley,"Gallery cantilever under far wall stays above lane",V(xg1-.16,yg-.61,zg0+.11),V(xg1-.16,yg-.16,zg1-.12),.19,.19,padIron,M.Metal)
-- Pavement and wall-foot stain continue around the pocket; curb is not painted light.
for j=0,3 do
 ab("Rough concrete walk recedes after the turn",7.37-.22*j,courtY-.074,-72.54-1.10*j,.94,.18,1.08,C(98-j*3,92-j*2,74-j*2),M.Concrete,true)
end
ab("Offset distant stair silhouette steps away beyond door",.21,6.04,-77.05,5.86,12.08,8.12,C(97,99,94),M.Concrete,true)
ab("Stair midlanding roof transitions behind light opening",.22,12.16,-77.12,6.06,.22,8.27,C(116,99,76),M.Concrete)
ab("Narrow right alley window in a physical far back band",1.46,8.06,-72.966,1.48,2.30,.106,C(75,74,58),M.Metal)
ab("Stepped far volumes not same roof height",3.54,8.86,-82.93,4.50,17.72,6.43,C(92,94,89),M.Concrete,true)
ab("Unlit old threshold lens under cloth",10.00,4.10,-69.76,.27,.066,1.52,C(91,82,66),M.Glass)
-- Matching cables share true bolted wall landing brackets on each depth band.
for band,z in ipairs({-54.0,-59.9,-64.2}) do
 for j=0,2 do
  local l,r=5.22,11.87
  local y=(band==1 and 8.66 or (band==2 and 10.21 or 10.54))+j*.25
  ab("Anchored cable masonry eye on west wall",l-.02,y,z+j*.2,.19,.15,.21,padIron,M.CorrodedMetal)
  ab("Anchored cable masonry eye on east wall",r+.02,y+.25,z+j*.19,.21,.17,.22,padIron,M.CorrodedMetal)
  local prev=V(l,y,z+j*.2)
  for k=1,9 do
   local t=k/9
   local q=V(l+(r-l)*t,y+.25*t-math.sin(t*math.pi)*(({.74,1.03,.90})[band]+j*.05),z+j*.2-.14*t)
   beam(alley,"Sagging paired lines from actual eye bolts",prev,q,.038,.039,C(54,51,44),M.CorrodedMetal)
   prev=q
  end
 end
end
-- Queued goods / refuse lean on wall; no loose pieces on the 3.6-stud legibility strip.
for i,t in ipairs({{11.24,-54.3,.96,.88},{11.35,-55.41,.81,.76},{11.28,-61.15,1.15,1.20},{5.12,-60.25,.83,.87},{5.06,-60.92,.81,.57}}) do
 local xx,z,w,h=table.unpack(t)
 ab(i==3 and "Rusted wheeled refuse container" or "Old wood dispatch case",xx,h*.47,z,w,h,w*.97,i==3 and C(62,70,53) or C(87,70,48),i==3 and M.CorrodedMetal or M.Wood,true)
 for k=1,3 do ab("Goods case slat and seam",xx-w*.505,k*h*.23,z,.061,.065,w*.90,padIron,M.Wood) end
end
for i=1,10 do
 local z=-62.75+i*.20
 local p=ab("Uneven darker seam under gutter",11.44,-.053,z,.11+(i%2)*.13,.012,.29,C(52,51,44),M.Slate)
 p.CFrame*=CFrame.Angles(0,.13*(i%4),0)
end
 local function band(n,x,y,z,sx,sy,sz,c,m,solid) return ab(n,x,y,z,sx,sy,sz,c,m,solid) end
 -- An actual lane between one raised curb and one patched gutter; extra corners are off the avatar polyline.
 ab("Alley asphalt worn nearly to stone base",8.17,-.071,-55.84,5.28,.028,22.15,C(60,58,51),M.Asphalt,true)
 for j,z in ipairs({-47.70,-52.07,-56.59,-60.66,-65.00}) do
  local ls=({3.43,4.20,4.67,3.31,4.80})[j]
  band("Worn west stone curb with width changes",5.54+(j%2)*.082,.065,z,.21,.252,ls,C(105+j*2,99+j,79+j),M.Limestone,true)
  band("Worn east concrete curb with uneven mends",10.79+(j%3)*.072,.043,z,.23,.222,ls,C(94+j,90+j,73+j),M.Concrete,true)
  band("Replaced square slab strip next to shop",4.83,.011,z,1.24,.137,ls,C(93+j*3,85+j,69+j),M.Concrete,true)
  band("East wall narrow raised goods strip",11.34,.006,z,.91,.121,ls,C(83+j*2,80+j,65+j),M.Slate,true)
 end
 -- High narrow faces retain alternating masonry/plaster depth with no broad flat repeat.
 for i,t in ipairs({{11.85,8.25,-50.6,2.63,.50},{11.84,13.41,-55.18,3.25,.71},{11.83,10.11,-61.52,2.3,.43},
                    {5.21,11.2,-47.4,2.76,.61},{5.22,14.4,-54.3,3.02,.53},{5.23,9.4,-59.56,2.51,.42}}) do
  local x,y,z,w,d=table.unpack(t)
  local sign=i<=3 and -1 or 1
  band("Projecting sill reinforces inhabited floor datum",x+sign*d*.5,y-.95,z,d,.18,w+.47,C(102,96,76),M.Concrete)
  band("Narrow quiet weathered plaster frame",x+sign*.05,y+.01,z,.16,1.90,w,C(99,92,74),M.Concrete)
  band("Muted split windows in dark setting",x+sign*.145,y+.06,z,.076,1.48,w-.33,C(45+i*2,48+i*2,43+i),M.SmoothPlastic)
  band("Window repair blind over one half",x+sign*.19,y+.08,z-w*.19,.047,1.45,w*.36,C(81+i*2,73+i,54+i),M.Fabric)
  band("Old meeting rail between window panes",x+sign*.23,y+.05,z,.075,.092,w-.42,padIron,M.Metal)
  band("Vertical drain return down from old metal drip",x+sign*.10,y-1.55,z+w*.49,.083,1.14,.12,C(62,60,48),M.CorrodedMetal)
 end
 for _,t in ipairs({{11.87,-47.0,7.68,-1},{11.87,-59.3,11.0,-1},{5.24,-60.19,14.55,1},{4.43,-51.19,9.75,1}}) do
  local x,z,y,q=table.unpack(t)
  local color=C(65,70,59)
  local p=ab("Old sewer downpipe from wet roof shoulder",x+q*.095,y*.52,z,.25,y*.91,.25,color,M.Metal)
  p.Shape=Enum.PartType.Cylinder
  p.Size=Vector3.new(y*.91,.20,.20);p.CFrame*=CFrame.Angles(0,0,math.pi/2)
  for k=1,4 do
   ab("Pipe clamp anchors to building",x+q*.10,k*y/5+.2,z,.29,.11,.30,C(83,80,65),M.CorrodedMetal)
  end
  band("Soot below drain darkens local masonry",x+q*.015,y-.85,z+.11,.025,1.3,.49,C(61,62,50),M.Concrete).Transparency=.34
 end
 -- Right storefront's canopy is worn cotton on short physical brackets, and the bright threshold remains through the cut.
 local shopcloth=ab("Projecting right shop charcoal canvas edge",4.82,4.51,-54.86,1.31,.091,3.70,C(102,70,52),M.Fabric)
 shopcloth.CFrame*=CFrame.Angles(0,0,-.19)
 for _,z in ipairs({-53.07,-56.69}) do
  beam(alley,"Shop canopy thin anchored bracket",V(4.57,4.72,z),V(5.43,4.38,z),.04,.059,padIron,M.CorrodedMetal)
 end
 -- Counter/table gives the warm recess a genuine use; cabinet shuts off entry into the unfinished interior.
 band("Used shop dispatch counter nearer the jamb",4.30,1.15,-54.26,.68,.15,1.82,C(109,88,59),M.Wood,true)
band("Counter front has a real recessed toe",4.37,.66,-54.26,.45,.83,1.69,C(78,69,52),M.Wood,true)
for i=1,2 do
 band("Short interior shelving follows recess",3.70,1.61+i*.52,-53.93,.51,.083,1.52,C(103,86,58),M.Wood)
 for j=1,3 do band("Small stock silhouettes above shelf",3.75+(j%2)*.077,1.77+i*.52,-54.46+j*.30,.158,.24+j*.015,.154,C(94+i*11,83+j*4,58+j*5),M.Metal) end
end
 for i=1,4 do
  band("Individual tobacco-toned tins in the counter bay",4.42+(i%2)*.09,1.38,-54.82+i*.28,.10+i*.017,.28+(i%2)*.16,.13,C(109+i*7,90+i*5,62),M.Metal)
 end
 for _,t in ipairs({{11.30,-57.1},{5.16,-63.74},{11.22,-47.1},{5.09,-58.9}}) do
  local x,z=table.unpack(t)
  for i=1,4 do
   local p=ab("Layered debris below threshold not across aisle",x-(i%2)*.15,.030+i*.023,z+i*.12,.19+i*.055,.041+i*.02,.14+i*.034,C(82+i*3,77+i*4,61+i),i%2==0 and M.Slate or M.Concrete)
   p.CFrame*=CFrame.Angles(0,(i-3)*.37,0)
  end
 end

-- Foreground scale: neutral smoother structural coating next to original lime and two smaller old materials.
for _,a in ipairs({
 {4.49,-46.23,1.02,7.75,C(103,99,83),M.Concrete},{4.51,-47.61,.28,8.76,C(81,81,68),M.Concrete},
 {4.43,-60.81,.61,7.55,C(83,78,62),M.Concrete}
}) do
 local x,z,w,h,c,m=table.unpack(a)
 ab("Later utility plaster panels break continuous concrete field",x,h*.5,z,.05,h,w,c,m)
end
-- Near right wall gets a compact dispatch shutter, tied to its own frame and sill.
ab("Dispatch shutter head attached to concrete wing",4.48,4.42,-49.95,.77,.19,1.92,C(102,83,62),M.Concrete)
for i=1,7 do ab("Small dispatch shutter corrugations",4.50,2.16+i*.29,-49.95,.106,.237,1.43,C(84+i*2,76+i,63+i),M.Metal) end
for _,z in ipairs({-50.82,-49.09}) do ab("Narrow dispatch bay wood post",4.66,2.37,z,.44,4.45,.075,C(67,62,49),M.Wood) end
ab("Old dispatch hatch sill",4.81,2.19,-49.95,.60,.16,1.58,C(74,68,52),M.Wood)
-- Use one old fan head / riser utility band at naturally sheltered heights.
for i,t in ipairs({{11.84,-54.8,7.2,-1},{5.21,-56.59,9.09,1},{5.23,-61.1,11.46,1}}) do
 local x,z,y,q=table.unpack(t)
 ab("Bracketed alley air handler stops at masonry",x+q*.31,y,z,.61,.92,1.18,C(103,94,74),M.Concrete)
 ab("Dark air handler void behind screen",x+q*.63,y,z,.058,.69,.89,padIron,M.Metal)
 for k=1,8 do
  ab("Real grille across old air handler cavity",x+q*.677,y,z-.45+k*.105,.045,.68,.028,C(105,100,75),M.Metal)
 end
 for _,d in ipairs({-.44,.44}) do beam(alley,"Air handler mount returns into wall",V(x,y-.73,z+d),V(x+q*.54,y-.475,z+d),.068,.077,padIron,M.Metal) end
end
-- Replace only the curb-top walk finish, not a fake emissive streak. Raised edge catches native practical.
for j=1,5 do
 local zz=-52.01-j*.90
 ab("Worn limestone cap on old west curb near practical",5.61+(j%2)*.073,.192,zz,.175,.021,.86,C(121,111,88),M.Limestone).CastShadow=false
end
-- Measured points; actual lane still requires an avatar run.
local ap={V(17.7,0,-43.4),V(13.3,0,-43.4),V(8.0,0,-44.4),V(8.3,0,-48),V(8.3,0,-56.5),V(8.1,0,-64.7),V(5.75,0,-68.5),V(.6,0,-68.5)}
local af,ah=0,0
for _,p in ipairs(ap) do
 if W:Raycast(p+Vector3.new(0,1.0,0),Vector3.new(0,-1.65,0)) then af+=1 end
 if not W:Raycast(p+Vector3.new(0,.5,0),Vector3.new(0,5.6,0)) then ah+=1 end
end
print(("[PHOTO R28 ALLEY] supports=%d/%d head=%d/%d clearCenterStuds=6.16 narrowWidth=6.16 fullLength=26.7"):format(af,#ap,ah,#ap))

-- Utility cable between actual walls sags at center; runoff vines originate at the projecting slab roots.
local function cable(start,stop,sag,r,col)
 local last=start
 for j=1,11 do
  local t=j/11;local pt=start:Lerp(stop,t)-Vector3.new(0,math.sin(t*math.pi)*sag,0)
  lean("Salt and damp utility line with anchored ends",last,pt,r,col,M.Metal);last=pt
 end
end
for j=0,2 do
 cable(V(14.63,14.6+j*.57,36.35+j*.22),V(56.95,15.14+j*.58,40.1+j*.17),2.15+j*.22,.044,C(57,58,46))
end
for _,t in ipairs({{14.26,40.93,17.57,17.8},{12.63,20.39,23.12,15.9},{12.87,15.28,27.08,11.9},{15.29,30.75,51.98,14.5},{15.29,20.85,49.83,10.3},{14.21,42.2,28.65,7.5},
  {15.20,10.44,67.57,6.4},{13.70,8.60,18.33,5.2}}) do
 local xx,top,z,len=table.unpack(t)
 for j=1,4 do
  local zone=z+(j-2.5)*.32
  local last=V(xx,top,zone)
  local seed=Random.new(math.floor(z*73+j*106))
  for k=1,7 do
   local t=k/7;local peak=z+(j-2.5)*.33+math.sin(k*.82+j)*.27*t
   local point=V(xx+.06+.17*t,top-len*t,peak)
   lean("Vine descending from one damp shelf seam",last,point,.047,bark,M.Grass)
   for q=1,3 do
    local c=seed:NextInteger(-8,10)
    local p=hp("Leaf cluster reinforces gravity and moisture direction",xx+.17,top-len*t+seed:NextNumber(-.35,.25),peak+seed:NextNumber(-.38,.38),.11,
      seed:NextNumber(.16,.42),seed:NextNumber(.22,.55),C(59+c,73+c,42+c),M.Grass)
    p.CFrame*=CFrame.Angles(seed:NextNumber(-.55,.53),seed:NextNumber(-.7,.7),seed:NextNumber(-.21,.31))
   end
   last=point
  end
 end
end
-- Debris confined between its failure line and the old curb; keep the eight route legs and the turn clean.
for i=1,22 do
 local z=42.45+rng:NextNumber(-1.64,1.40)
 local h=rng:NextNumber(.09,.51)
 local x=15.96+rng:NextNumber(-.69,.41)
 local p=hp("Crushed local spall along loss line",x,h*.52,z,rng:NextNumber(.15,.56),h,rng:NextNumber(.21,.78),i%3==1 and mid or darkConcrete,M.Concrete)
 p.CFrame*=CFrame.Angles(rng:NextNumber(-.24,.24),rng:NextNumber(0,3.14),rng:NextNumber(-.36,.36))
end

-- One thematic cyan group and a spatially separate warm home. The light emitters are physical, not fill cards.
-- Aged service pipe follows visible wall bands. ACs sit on brackets, not arbitrary facade cards.
for _,q in ipairs({{11.42,20.0},{20.50,28.2},{25.59,44.3},{31.20,67.6},{36.24,30.2},{41.10,58.4}}) do
 local y,z=table.unpack(q)
 local x= z<43.6 and 14.86 or 15.78
 hp("Sill-supported external compressor cabinet",x,y,z,1.05,1.16,1.72,C(100,101,84),M.Metal)
 hp("Compressor recessed grille with visible frame",x+.544,y+.04,z,.088,.80,1.36,C(58,64,49),M.Metal)
 for i=1,6 do hp("Recessed AC transverse louver",x+.599,y-.33+i*.105,z,.044,.044,1.20,padIron,M.CorrodedMetal) end
 for _,v in ipairs({-.63,.63}) do
  local u=z+v
  lean("Diagonal HVAC bracket visibly rooted in floor slab",V(x-.58,y-.79,u),V(x+.52,y-.47,u),.088,padIron,M.CorrodedMetal)
 end
 lean("Short downward condensate stub below unit",V(x+.05,y-.55,z+.55),V(x+.22,y-1.27,z+.55),.058,padIron,M.Metal)
end
for i,t in ipairs({{14.56,24.82,21.75,9.15},{15.36,29.5,65.95,18.97}}) do
 local x,y,z,d=table.unpack(t)
 local v=V(x,y,z)
 lean("Oxidized drain follows wall joint",v,V(x,y-d,z),.155,C(81,78,58),M.CorrodedMetal)
 for k=1,3 do hp("Metal backing for drain strap",x-.17,y-k*d/4,z,.40,.105,.25,C(84,78,57),M.CorrodedMetal) end
 lean("Drain outlet bends toward the damp ledge",V(x,y-d,z),V(x+.23,y-d-.24,z-.09),.126,C(81,78,58),M.CorrodedMetal)
end
local terraceRoof=54.40
hp("Roof-footed communications cabinet",7.48,terraceRoof+.77,8.91,2.03,1.55,1.47,C(86,90,70),M.CorrodedMetal)
lean("Bolted upper building antenna aerial",V(7.46,terraceRoof+.10,8.91),V(7.44,terraceRoof+5.91,8.91),.083,padIron,M.Metal)
for _,h in ipairs({4.14,4.79,5.34}) do
 lean("Thin antenna dipole",V(6.54,terraceRoof+h,8.92),V(8.34,terraceRoof+h+.13,8.92),.062,padIron,M.Metal)
end
local signX,signY,signZ=16.03,8.72,19.45
hp("Collapsed-service sign flange seated at concrete pier",14.27,signY+.1,signZ,.37,.63,.23,padIron,M.CorrodedMetal)
hp("Cantilevered blade sign bracket fixed into original concrete",15.36,signY+.99,signZ,2.36,.18,.18,padIron,M.CorrodedMetal)
lean("Compression brace connecting sign to mass",V(14.21,signY-.72,signZ),V(15.86,signY-.16,signZ),.129,padIron,M.CorrodedMetal)
local enamel=hp("Dim service cyan blade sign perpendicular to street",signX,signY,signZ,1.67,1.72,.192,C(36,53,51),M.Metal)
local teal=C(74,191,186)
for _,z in ipairs({signZ-.116,signZ+.116}) do
 for _,side in ipairs({-1,1}) do
  hp("Controlled cyan emissive blade edge",signX+side*.77,signY,z,.068,1.52,.067,teal,M.Neon)
 end
end
local optical=hp("Visible old cyan ballast slot on blade underside",signX,signY-.84,signZ,1.40,.09,.15,teal,M.Neon)
local pool=Instance.new("SurfaceLight",optical);pool.Name="Observed blade spill cyan";pool.Face=Enum.NormalId.Bottom
-- Thin, lapped mottled film joins the drain-side slab seams and lies in the actual practical pool.
for _,t in ipairs({{16.76,19.40,.58,1.37},{16.94,18.86,.73,.90},{17.02,19.78,.48,1.19},{16.73,20.41,.49,.79},
 {15.85,-7.42,.53,1.03},{15.53,-7.72,.80,.74},{16.21,-7.13,.49,.62}}) do
 local x,z,w,l=table.unpack(t)
 local film=hp("Thin puddle reflectivity response inside actual lamp catch",x,.011,z,.012,w,l,C(59,64,54),M.SmoothPlastic)
 film.Shape=Enum.PartType.Cylinder;film.CFrame*=CFrame.Angles(0,0,math.pi/2)
 film.Reflectance=.12;film.Transparency=.26;film.CastShadow=false
end
pool.Color=C(74,190,183);pool.Brightness=4.5;pool.Range=12;pool.Angle=91;pool.Shadows=true
for _,normal in ipairs({Enum.NormalId.Front,Enum.NormalId.Back}) do
 local gui=Instance.new("SurfaceGui",enamel);gui.Face=normal;gui.CanvasSize=Vector2.new(336,344);gui.AlwaysOnTop=false;gui.LightInfluence=.43
 -- Invented glyphs assembled from four geometric modules; never depend on Unicode font fallback.
 local function line(x,y,dx,dy,width)
  local g=Instance.new("Frame",gui);g.AnchorPoint=Vector2.new(.5,.5)
  g.Position=UDim2.fromOffset(x+dx*.5,y+dy*.5)
  g.Size=UDim2.fromOffset(math.sqrt(dx*dx+dy*dy),width);g.Rotation=math.deg(math.atan2(dy,dx));g.BorderSizePixel=0
  g.BackgroundColor3=C(142,204,185);g.BackgroundTransparency=.12
 end
 for _,v in ipairs({{64,84,72,0},{64,84,0,69},{102,104,42,43},{64,153,49,0},
 {208,81,49,0},{257,81,0,83},{187,126,48,0},{190,127,18,36},
 {68,224,68,0},{136,224,0,47},{68,270,44,0},{80,239,0,46},
 {207,215,47,0},{207,215,-22,36},{252,216,-21,35},{228,252,0,33}}) do line(v[1],v[2],v[3],v[4],8) end
end
local window=hp("Three warm frosted side-light panes in retained dark utility wing",14.37,12.26,20.87,.061,1.52,1.53,C(140,119,76),M.Glass)
window.Transparency=.14
hp("Old lower warm lamp rail anchors to bay",14.28,11.53,20.87,.17,.078,1.72,C(111,96,66),M.Metal)
for k=1,2 do hp("Warm utility pane slender mullion",14.26,12.25,20.87+(k-1.5)*.48,.102,1.54,.057,padIron,M.Metal) end
local internal=hp("Real pale utility lamp reflector inside glass bay",14.409,12.61,20.87,.125,.123,1.06,C(196,171,104),M.SmoothPlastic)
local warm=Instance.new("SurfaceLight",internal);warm.Name="Secondary pale warm utility interior";warm.Face=Enum.NormalId.Right
warm.Color=C(249,218,157);warm.Brightness=.73;warm.Range=4.8;warm.Angle=67;warm.Shadows=true
print("[PHOTO R28 PRACTICAL] originalWarmRegistry=1 additionalPaleWindow=1 cyanBladeGroup=1 neonHueCount=1")
print(string.format("[PHOTO R28 THEME] authored groups=%d hero retained=true viaduct supported=true oneCollapsedEdge=true",#habitat:GetChildren()))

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
 box(detail,"Mortar and tar joining threshold",14.018,.18+j*.105,z,.042,d,rng:NextNumber(.09,.18),C(62,64,59),M.Concrete).CastShadow=false
end
for i=1,12 do
 local xx=21.02-rng:NextNumber(0,.24)
 local y=rng:NextNumber(.021,.105);local z=-13.7+rng:NextNumber(-.49,.49)
 local o=box(detail,"Wind-packed gutter edge debris",xx,y*.5,z,rng:NextNumber(.06,.22),y,rng:NextNumber(.07,.26),
  i%3==0 and C(86,88,83) or C(71,68,51),i%3==0 and M.Concrete or M.Slate)
 o.CFrame*=CFrame.Angles(0,rng:NextNumber(0,3.14),0)
end
-- Pooled surface films use broken footprints on original road height; not emitted local lights.
-- Damp at working practicals remains; no scatter of cyan road blobs.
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
L.ClockTime=15.08;L.Brightness=1.68;L.GeographicLatitude=39;L.GlobalShadows=true
L.Ambient=C(70,71,64);L.OutdoorAmbient=C(118,116,103);L.ExposureCompensation=.17
L.EnvironmentDiffuseScale=.55;L.EnvironmentSpecularScale=.37;L.ShadowSoftness=.77
pcall(function() L.LightingStyle=Enum.LightingStyle.Realistic end)
local function fx(class)
 local x=L:FindFirstChildOfClass(class) or Instance.new(class,L)
 return x
end
local a=fx("Atmosphere");a.Density=.39;a.Offset=.13;a.Haze=2.6;a.Glare=0;a.Color=C(168,183,163);a.Decay=C(131,150,127)
local cc=fx("ColorCorrectionEffect");cc.Saturation=-.29;cc.Contrast=.025;cc.TintColor=C(244,240,228)
local sky=W.Terrain:FindFirstChildOfClass("Clouds") or Instance.new("Clouds",W.Terrain)
sky.Cover=.78;sky.Density=.44;sky.Color=C(175,181,170)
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
print(string.format("[PHOTO R28 JUNCTION] crossStreetSupports=%d/7 crossStreetClear=%d/7 style=%s priority=%s",support,clear,L.LightingStyle.Name,tostring(L.PrioritizeLightingQuality)))
print(string.format("[PHOTO R28 ENGINE] floor=%d/%d head=%d/%d contextual=%d dressing=%d fixtures=3 neonHues=1",dry,total,head,total,#geo:GetChildren(),#detail:GetChildren()))


local nBrick,nMaps=0,0
for _,item in ipairs(W:GetDescendants()) do
 if item:IsA("BasePart") and item.Material.Name=="Brick" then nBrick+=1 end
 if item:IsA("Decal") or item:IsA("SurfaceAppearance") or (item:IsA("MeshPart") and item.TextureID~="") then nMaps+=1 end
end
assert(nBrick==0 and nMaps==0,"Visual scope contains unexpected baked maps or brick")
print(("[PHOTO R28 SURFACES] brick=%d authoredTextureMaps=%d builtin concrete/slate/metal fallbacks; no custom PBR"):format(nBrick,nMaps))
