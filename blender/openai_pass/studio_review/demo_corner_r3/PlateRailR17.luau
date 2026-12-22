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
for _,t in ipairs({.015,.565,.92}) do
 local p=railPt(t,0,0)
 local x,z=-p.X,p.Z
 box(rail,"Pier footing seated on the lot, not in a vehicle lane",x,.24,z,3.5,.48,4.29,mid,M.Concrete,true)
 box(rail,"Tall pier in line with recessed lot edge",x,yRail*.50,z,1.53,yRail-.48,2.04,shell,M.Concrete,true)
 box(rail,"Transverse pier bearing",x,yRail-.66,z,1.77,.90,5.32,darkConcrete,M.Concrete,true)
end
-- Broken paint at the north entry to a modest raised pier lot, outside the route probe.
for i=0,7 do
 local x=23+i*3.55
 if i~=2 and i~=6 then
  for _,k in ipairs({1,2}) do
   local p=box(detail,"Broken pedestrian paint over asphalt grit",x+((k==2) and .23 or 0),-.125,49.6+k*.75,.82,.008,.58-(i%3)*.075,C(117,111,88),M.Asphalt)
   p.CFrame*=CFrame.Angles(0,((i%3)-1)*.032,0)
  end
 end
end
