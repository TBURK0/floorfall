-- V1 only: masses, frontage, tier volumes, and colliders. No facade assets or dressing.
local R={}
local function edges(cx,cz,w,d,y0,y1)
 return {l=cx-w/2,r=cx+w/2,n=cz-d/2,s=cz+d/2,y0=y0,y1=y1}
end
local function part(model,n,b)
 local p=Instance.new("Part")
 p.Name=n;p.Anchored=true;p.CanCollide=true;p.CanQuery=true;p.CanTouch=false
 p.Size=Vector3.new(b.r-b.l,b.y1-b.y0,b.s-b.n)
 p.Position=Vector3.new((b.l+b.r)/2,(b.y0+b.y1)/2,(b.n+b.s)/2)
 p.Material=Enum.Material.Concrete;p.Color=Color3.fromRGB(119,117,106)
 p.TopSurface=Enum.SurfaceType.Smooth;p.BottomSurface=Enum.SurfaceType.Smooth;p.Parent=model
 return p
end
function R.plan(ix,iz,district,C,seed)
 local mid=(C.grid-1)/2;local dx,dz=ix-mid,iz-mid
 local lotX,lotZ=dx*C.tile,dz*C.tile
 local rng=Random.new(seed+8617+ix*11939+iz*51437)
 local wide=(ix+iz)%2==1
 local w=wide and rng:NextInteger(28,30) or rng:NextInteger(21,24)
 local d=wide and rng:NextInteger(21,25) or rng:NextInteger(26,30)
 local roadX=((ix+1-mid)%C.roadEvery==0) and 1 or -1
 local roadZ=((iz+1-mid)%C.roadEvery==0) and 1 or -1
 -- Two adjacent inferred street-facing planes share the same 5-stud public buffer.
 local lineX,lineZ=lotX+roadX*(C.tile/2-5),lotZ+roadZ*(C.tile/2-5)
 local cx,cz=lineX-roadX*w/2,lineZ-roadZ*d/2
 local floors
 if district=="capitol" then
  local accent=(dx*dz<0 or (math.abs(dx)==1 and dz<0))
  floors=accent and rng:NextInteger(18,22) or rng:NextInteger(12,16)
 elseif district=="vertical" then
  local lane=math.abs(dx)+math.abs(dz)
  floors=lane<=5 and (wide and rng:NextInteger(7,10) or rng:NextInteger(6,8)) or rng:NextInteger(5,7)
 else
  floors=wide and rng:NextInteger(4,5) or rng:NextInteger(2,3)
 end
 local base={ix=ix,iz=iz,x=lotX,z=lotZ,w=w,d=d,rx=roadX,rz=roadZ,floors=floors,profile=0,district=district}
 local h=.6+floors*C.floorH
 if floors<=2 then
  base.volumes={edges(cx,cz,w,d,.6,h)}
 else
  local podium= floors==3 and 2 or math.min(floors-1,rng:NextInteger(2,4))
  local top=.6+podium*C.floorH
  local sx=wide and rng:NextInteger(4,6) or rng:NextInteger(3,4)
  local sz=wide and rng:NextInteger(3,5) or 0
  base.volumes={edges(cx,cz,w,d,.6,top),edges(cx-roadX*sx/2,cz-roadZ*sz/2,w-sx,d-sz,top,h)}
  base.sx,base.sz,base.podium,base.profile=sx,sz,podium,wide and 2 or 1
 end
 return base
end
function R.add(plot,plan)
 local m=Instance.new("Model");m.Name="MassingV1";m.Parent=plot
 m:SetAttribute("Floors",plan.floors);m:SetAttribute("Profile",plan.profile)
 m:SetAttribute("Footprint",Vector2.new(plan.w,plan.d))
 m:SetAttribute("PodiumFloors",plan.podium or 0)
 m:SetAttribute("StreetSetback",Vector2.new(plan.sx or 0,plan.sz or 0))
 for k,b in ipairs(plan.volumes) do part(m,k==1 and "Main volume" or "Recessed occupied volume",b) end
 plan.model=m
end
function R.audit(plans,C)
 local by,counts,issues,trace,maxPairs={},{},0,{},0
 local tiered,edgeFails,pairFails,mins,maxs=0,0,0,{},{}
 local minGap,minChange = math.huge,math.huge
 for _,p in ipairs(plans) do
  by[p.ix..":"..p.iz]=p;counts[p.district]=(counts[p.district] or 0)+1
  mins[p.district]=math.min(mins[p.district] or math.huge,p.floors)
  maxs[p.district]=math.max(maxs[p.district] or -math.huge,p.floors)
  local t=p.district=="capitol" and {12,22} or p.district=="vertical" and {5,10} or {2,5}
  if p.floors<t[1] or p.floors>t[2] or p.w<20 or p.w>30 or p.d<20 or p.d>30 then issues+=1 end
  if p.podium then
   tiered+=1
   if p.podium<2 or p.podium>4 or p.podium>=p.floors or p.sx<3 or p.sx>6 or p.sz~=0 and (p.sz<3 or p.sz>6) then issues+=1 end
  end
  for i,b in ipairs(p.volumes) do
   if b.l<p.x-15.0001 or b.r>p.x+15.0001 or b.n<p.z-15.0001 or b.s>p.z+15.0001 then edgeFails+=1 end
   if i==2 then
    local a=p.volumes[1]
    if b.l<a.l-1e-4 or b.r>a.r+1e-4 or b.n<a.n-1e-4 or b.s>a.s+1e-4 or b.y0~=a.y1 then issues+=1 end
   end
  end
  table.insert(trace,table.concat({p.ix,p.iz,p.district,p.w,p.d,p.rx,p.rz,p.floors,p.profile,p.podium or 0,p.sx or 0,p.sz or 0},","))
 end
 for _,p in ipairs(plans) do
  for _,dn in ipairs({{1,0},{0,1}}) do
   local n=by[(p.ix+dn[1])..":"..(p.iz+dn[2])]
   if n then
    maxPairs+=1
    local a,b=p.volumes[1],n.volumes[1]
    local gap=dn[1]==1 and (b.l-a.r) or (b.n-a.s)
    local delta=math.max(math.abs(p.w-n.w),math.abs(p.d-n.d))
    minGap=math.min(minGap,gap);minChange=math.min(minChange,delta)
    if (p.profile==n.profile and math.abs(p.floors-n.floors)<2) or delta<3 or gap<10-1e-4 then pairFails+=1 end
   end
  end
 end
 return {lots=#plans,pairs=maxPairs,tiered=tiered,planErrors=issues,edgeFailures=edgeFails,pairFailures=pairFails,
  minGap=minGap,minFootprintDelta=minChange,counts=counts,rangeMin=mins,rangeMax=maxs,signature=table.concat(trace,";")}
end
return R