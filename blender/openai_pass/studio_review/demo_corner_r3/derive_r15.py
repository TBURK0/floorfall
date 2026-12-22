from pathlib import Path
p=Path(__file__).parent
s=(p/'RouteR14.server.luau').read_text(encoding='utf-8-sig')
mark='-- Human-scale historic A cornice survives'
assert s.count(mark)==1
s=s.replace(mark,'''-- Rear aggregation seen above the original masonry base is built around one real open lightwell,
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
 hp(n.." late roof plant shed",ox,h+2.09,oz,sx,4.18,sz,gypsum,phase%2==0 and M.CorrodedMetal or M.Brick,true)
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
 hp("Distant roof skyline upper shoulder",x+1,h+1.8,z+l*.12,w*.62,3.6,l*.62,C(108,111,93),M.Brick,true)
end
'''+mark)
s=s.replace('PHOTO R14','PHOTO R15')
(p/'RouteR15.server.luau').write_text(s,encoding='utf-8')
b=(p/'build_place_r14.py').read_text(encoding='utf-8-sig').replace('R14','R15')
key='axes[Enum.KeyCode.G]={V(46,68,-48),V(0,27,30),49}'
assert b.count(key)==1
b=b.replace(key,key+"\\naxes[Enum.KeyCode.K]={V(23.4,9.2,12.9),V(13.18,18.2,24.54),49}\\naxes[Enum.KeyCode.Y]={V(-36,69,-11),V(-33,28,29.5),48}")
(p/'build_place_r15.py').write_text(b,encoding='utf-8')

