
-- R12: primary Kowloon layering / abandoned lightwell, not a US neighborhood.
-- All profile Zs derive from each wing envelope, with the original front and sidewalk datum untouched.
local habitat=Instance.new("Folder",root);habitat.Name="Floodgate megablock: brick plinth, infilled galleries, ruin and transfer"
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
  b("Continuous reinforced floor with actual one-bay truncation where failed",x,y,(zA+zB)/2+toward,depth+.32,.40,span,boundary,M.Concrete,true)
  if floor==Lv then
   b("Roof-grade cap",x,y+.37,(zA+zB)/2+toward,depth+.42,.14,span+.15,C(74,77,60),M.Asphalt,true)
   local edge=zB+toward+(span-length)*.5
   b("Weathered parapet ends before failed bay",front+.11,y+.83,(zA+edge)/2,.39,.88,edge-zA,boundary,M.Concrete)
   b("Stone coping without gap",front+.12,y+1.30,(zA+edge)/2,.55,.17,edge-zA+.11,mid,M.Sandstone)
  else
   local material=floor%3==1 and M.Brick or M.Concrete
   local zMid=(zA+zB)/2
   local storyTaper=(mode==0 and floor%2==0) and .38 or 0
   -- A real rear core and actual perpendicular returns/room shadow pockets, not a paper facade.
   b("Full-height live shear wall at rear",xA+.13,y+rise*.5,zMid,.53,rise,length,boundary,M.Concrete,true)
   for _,z in ipairs({zA-.07,failed and zB-bayWidth*1.35 or zB+.07}) do
    b("Room-depth masonry return",x,y+rise*.50,z,depth,rise,.49,boundary,material,true)
   end
   f("Visible slab edge cement and patch",zMid+toward,y+.27,.21,span,.31,mode==1 and boundary or shell,M.Concrete,.132)
   f("Healthy continuous front beam lintel",zMid+toward,y+rise-.36,.43,span,.69,boundary,M.Concrete,-.01)
   local vl=failed and bays-1 or bays
   for bay=1,vl do
    local z0=zA+.80+(bay-1)*bayWidth
    local zm=z0+bayWidth*.5
    local open=(mode==1 and floor>=Lv-2 and bay>=bays-2)
    local deep=(floor+bay+mode)%4==0
    local postZ=z0+.28
    f("Visible concrete column in grid bearing down to slab",postZ,y+rise*.5,.73,.49,rise,boundary,M.Concrete,-.052)
    if open then
     b("Side of abandoned room left readable through failure",front-1.79,y+rise*.43,postZ,3.4,rise-.57,.19,darkConcrete,M.Brick)
     f("Failure retained bottom wall nib",zm,y+.47,.50,bayWidth-.55,.64,darkConcrete,M.Concrete,-.18)
     if bay%2==0 then f("Nipped surviving old iron outboard rail",zm,y+1.1,.088,bayWidth*.7,.09,padIron,M.CorrodedMetal,.1) end
    else
     local d=deep and -.74 or -.46
     f("Actual sill apron under shutter and dead glass",zm,y+.70,.51,bayWidth-.53,1.03,storyTaper>0 and agedPlaster or boundary,material,-.04)
     f("Set-back opaque apartment door or glazing behind real reveals",zm,y+2.41,.13,bayWidth-.71,2.33,glassDead,M.SmoothPlastic,d)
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
-- Human-scale historic A cornice survives; later rear add-on lands on a thick transfer over the perimeter.
hp("Old parapet attachment transfer cross beam not over arches",-.25,33.30,-10.20,24.4,.67,1.88,darkConcrete,M.Concrete,true)
hp("Transferred rear workroom bearing beam",-.25,33.30,10.20,24.4,.67,1.88,darkConcrete,M.Concrete,true)
upper({"Retrofit overlooking the retained brick base", -12.6,9.7,-11.8,11.6,33.83,4,2})
upper({"Shared wall undercut wing and its collapsed crest", -13.3,14.30,16.4,43.0,0.05,10,1})
upper({"Rear workshop silhouette joins the high wing", -13.1,-7.10,20.7,42.61,51.70,2,2})
upper({"Reverse flank stair and topmost broken silhouette", -10.7,11.9,-37.1,-20.0,.06,7,2})
upper({"Reverse stepped additions, upright on stair flank", -11.1,6.45,-38.6,-22.6,36.10,2,0})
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
local trZ=47.04
local deckY=17.85
for _,x in ipairs({15.12,57.31}) do
 hp("Grounded rail viaduct stepped footing",x,.37,trZ,2.03,.74,3.54,mid,M.Concrete,true)
 hp("Abutment left rail-load bearing to grade",x,deckY*.48,trZ,1.38,deckY-.8,2.63,shell,M.Concrete,true)
 hp("Corbelled concrete seat for continuous bridge",x,deckY-.62,trZ,2.19,.81,4.02,darkConcrete,M.Concrete,true)
end
hp("Continuous heavy rail deck tying both visible abutments",36.17,deckY,trZ,43.55,1.05,4.09,darkConcrete,M.Concrete,true)
for _,q in ipairs({-1,1}) do
 local z=trZ+q*1.55
 hp("Rusted collector rail and worker edge",36.16,deckY+.68,z,42.2,.17,.15,padIron,M.CorrodedMetal)
 hp("Steel underdeck stiffener from seat to seat",36.17,deckY-.63,z,42.15,.13,.26,padIron,M.CorrodedMetal)
 for j=0,8 do
  local x=15.6+j*5.13
  hp("Bridge containment posts welded to strip edge",x,deckY+.78,z,.11,1.52,.11,padIron,M.CorrodedMetal)
 end
 hp("Bridge hand top rail",36.22,deckY+1.47,z,42.27,.09,.10,padIron,M.CorrodedMetal)
 for j=0,6 do
  local x=16.72+j*5.98
  lean("Lower exposed deck diagonal held at both ends",V(x,deckY-.09,z),V(x+4.68,deckY-1.09,trZ+q*.8),.115,padIron,M.CorrodedMetal)
 end
end
for j=0,19 do hp("Damp rail sleepers under running rails",16.35+j*2.11,deckY+.43,trZ,.45,.29,3.58,C(69,64,49),M.Wood) end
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
for _,t in ipairs({{14.26,40.93,17.57,17.8},{15.29,30.75,51.98,14.5},{15.29,20.85,49.83,10.3},{14.21,42.2,28.65,7.5},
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
print(string.format("[PHOTO R12 THEME] authored groups=%d hero retained=true viaduct supported=true oneCollapsedEdge=true",#habitat:GetChildren()))
