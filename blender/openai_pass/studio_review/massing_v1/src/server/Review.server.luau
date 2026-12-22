local R=game:GetService("ReplicatedStorage")
local C=require(R.Shared.CityConfig)
local G=require(R.Shared.Config)
local City=require(script.Parent.City)
local M=require(script.Parent.Massing)
local Http=game:GetService("HttpService")
local W=workspace
local V=Vector3.new
local root=Instance.new("Folder");root.Name="Massing V1 review";root.Parent=W
local seeds={20261220,1,446267238,987654321}
-- Massing never advances the vanilla layout generator's RNG.
local clear={G.Teams[1].base,G.Teams[2].base,G.Beacon.pos}
local fixed=seeds[1]
local function hash(s)
 local n=7
 for i=1,#s do n=(n*131+s:byte(i))%2147483647 end
 return string.format("%08x",n)
end
local function collect(source,seed)
 local city=source:FindFirstChild("City")
 local plans,layout={},{}
 local posBy={}
 for _,f in ipairs(city:GetChildren()) do
  local x,z=f:GetAttribute("ReviewIX"),f:GetAttribute("ReviewIZ")
  if x~=nil and z~=nil then
   table.insert(layout,("%d:%d:%s"):format(x,z,f.Name))
   if f.Name~="Plot_empty" then
    local p=M.plan(x,z,f:GetAttribute("District"),C,seed)
    p.plot=f;table.insert(plans,p)
   end
  elseif f:IsA("BasePart") and string.match(f.Name,"^Road") then
   table.insert(layout,"road:"..f.Name..tostring(f.CFrame)..tostring(f.Size))
  elseif f.Name=="Flyover" then
   for _,p in ipairs(f:GetChildren()) do if p:IsA("BasePart") then table.insert(layout,"fly:"..p.Name..tostring(p.CFrame)..tostring(p.Size)) end end
  elseif f:IsA("BasePart") then
   table.insert(layout,"cover:"..f.Name..tostring(f.CFrame)..tostring(f.Size))
  end
 end
 table.sort(plans,function(a,b)return a.ix==b.ix and a.iz<b.iz or a.ix<b.ix end)
 table.sort(layout)
 return plans,hash(table.concat(layout,";"))
end
local info=City.build(root,fixed,clear)
local plans,layout=collect(root,fixed)
local qa=M.audit(plans,C)
local qhash=hash(qa.signature)
local legacy={}
for _,p in ipairs(plans) do
 for _,child in ipairs(p.plot:GetDescendants())do
  if child:IsA("BasePart") and child.Name~="Slab" then
   table.insert(legacy,{child,child.Transparency,child.CanCollide,child.CanQuery})
   child.Transparency=1;child.CanCollide=false;child.CanQuery=false
  elseif child:IsA("PointLight") or child:IsA("SurfaceGui") then child.Enabled=false end
 end
 M.add(p.plot,p)
end
local views=Instance.new("Folder");views.Name="Views";views.Parent=root
-- Choose an outer street anchor with a connected low foreground and inward stepped heights behind it.
local function selectStreet()
 local best,score
 for _,p in ipairs(plans)do
  if p.district=="outer" or p.district=="industrial" then
   for _,side in ipairs({"x","z"})do
    local axis=side=="x" and p.x or p.z
    local line=axis+(side=="x" and p.rx or p.rz)*C.tile
    local along=side=="x" and p.z or p.x
    local sign=along>0 and -1 or 1
    local eyeAlong=along-sign*C.tile*.58
    local across=side=="x" and p.rx or p.rz
    local eye=(side=="x") and V(line-across*C.tile*.28,5.5,eyeAlong) or V(eyeAlong,5.5,line-across*C.tile*.28)
    local look=(side=="x") and V(line+across*C.tile*.05,12,eyeAlong+sign*C.tile*2.3) or V(eyeAlong+sign*C.tile*2.3,12,line+across*C.tile*.05)
    local c=0
    for _,z in ipairs(plans)do
     local za=side=="x" and z.z or z.x
     local zb=side=="x" and z.x or z.z
     local past=(za-eyeAlong)*sign
     if math.abs(zb-line)<=C.tile*1.1 and past>=0 and past<7*C.tile then
      if past<95 and z.floors<=5 then c+=5 elseif past>90 and z.floors>=6 then c+=4 end
     end
    end
    if math.abs(line)==120 then c-=15 end
    if not score or c>score then best={eye=eye,look=look,side=side,sign=sign,axis=line,p=p};score=c end
   end
  end
 end
 return best
end
local st=assert(selectStreet())
local function roofChoice()
 local best,score
 for _,p in ipairs(plans) do if p.podium and p.profile==2 then
  local d=(V(p.x,0,p.z)-V(st.eye.X,0,st.eye.Z)).Magnitude
  local s=-(d*.5)+math.sqrt(p.x*p.x+p.z*p.z)*.14
  if not score or s>score then best=p;score=s end
 end end
 return assert(best)
end
local roof=roofChoice()
local a=roof.volumes[1]
local x=roof.rx==1 and a.r-roof.sx*.53 or a.l+roof.sx*.53
local z=(a.n+a.s)/2
local rooftop=V(x,a.y1+5.4,z)
local function camera(name,eye,target) views:SetAttribute(name,CFrame.lookAt(eye,target)) end
camera("Street",st.eye,st.look)
camera("Terrace",rooftop,V(rooftop.X*.30,20,rooftop.Z*.30))
local across=st.side=="x" and V(0,0,st.sign) or V(st.sign,0,0)
local lane=st.side=="x" and V(0,0,1) or V(1,0,0)
local roadBase=st.side=="x" and V(st.axis,0,st.eye.Z) or V(st.eye.X,0,st.axis)
local streetPoints=nil
local cap=OverlapParams.new();cap.FilterType=Enum.RaycastFilterType.Include
cap.FilterDescendantsInstances={root}
for _,displacement in ipairs({0,6,-6,12,-12,18,-18}) do
 for _,offset in ipairs({-11,-7,0,7,11}) do
  local center=roadBase+across*displacement+(st.side=="x" and V(offset,0,0) or V(0,0,offset))
  local paths={center-across*13,center+across*13}
  local box=st.side=="x" and V(3.4,4.65,28) or V(28,4.65,3.4)
  local clean=true
  for _,o in ipairs(W:GetPartBoundsInBox(CFrame.new(center+V(0,2.8,0)),box,cap)) do if o.CanCollide then clean=false;break end end
  if clean then streetPoints=paths;break end
 end
 if streetPoints then break end
end
if streetPoints then views:SetAttribute("WalkA",streetPoints[1]);views:SetAttribute("WalkB",streetPoints[2]) end
local stepA=V(x,a.y1,(a.n+a.s)/2-4)
local stepB=V(x,a.y1,(a.n+a.s)/2+4)
views:SetAttribute("RoofA",stepA);views:SetAttribute("RoofB",stepB)
local spawn=Instance.new("SpawnLocation");spawn.Name="Street Spawn";spawn.Anchored=true;spawn.CanCollide=false;spawn.Transparency=1
spawn.Neutral=true;spawn.Duration=0;spawn.Size=V(2,.12,2);spawn.Position=(streetPoints and streetPoints[1] or roadBase)+V(0,.28,0)
spawn.Parent=root
local re=Instance.new("RemoteEvent");re.Name="MassingMode";re.Parent=R
re.OnServerEvent:Connect(function(_,value)
 if value~="V1" and value~="Before" then return end
 local v=value=="V1"
 for _,e in ipairs(legacy)do e[1].Transparency=v and 1 or e[2];e[1].CanCollide=not v and e[3];e[1].CanQuery=not v and e[4] end
 for _,p in ipairs(plans)do for _,q in ipairs(p.model:GetChildren())do q.Transparency=v and 0 or 1;q.CanCollide=v;q.CanQuery=v end end
 root:SetAttribute("Mode",value)
end)
root:SetAttribute("Mode","V1")
local scans={volumes=0,visibleSolids=0,ceilingGaps=0,terraceExpected=0,terraceClear=0,streetProbes=0,streetMisses=0}
for _,p in ipairs(plans) do
 local only=RaycastParams.new();only.FilterType=Enum.RaycastFilterType.Include;only.FilterDescendantsInstances={p.model}
 local b=p.volumes[1]
 for _,part in ipairs(p.model:GetChildren())do
  scans.volumes+=1
  if part.CanCollide and part.CanQuery and part.Transparency==0 and part.Anchored then scans.visibleSolids+=1 end
 end
 if p.podium then
  local edge=p.rx==1 and b.r-p.sx*.5 or b.l+p.sx*.5
  local midz=(b.n+b.s)/2
  local point=V(edge,b.y1,midz)
  local hit=W:Raycast(point+V(0,1,0),V(0,-2,0),only)
  scans.terraceExpected+=1
  if hit and math.abs(hit.Position.Y-b.y1)<.01 and not W:Raycast(point+V(0,.30,0),V(0,5.1,0),only) then scans.terraceClear+=1 end
  local up=p.volumes[2]
  local hit2=W:Raycast(V((up.l+up.r)/2,up.y1+.8,(up.n+up.s)/2),V(0,-2,0),only)
  if not hit2 or math.abs(hit2.Position.Y-up.y1)>.01 then scans.ceilingGaps+=1 end
 end
 for _,out in ipairs({{p.rx,0},{0,p.rz}}) do
  local q=V(p.x+out[1]*17,3,p.z+out[2]*17)
  local overlap=OverlapParams.new();overlap.FilterType=Enum.RaycastFilterType.Include;overlap.FilterDescendantsInstances={p.model}
  scans.streetProbes+=1
  if #W:GetPartBoundsInBox(CFrame.new(q),V(2,4.5,2),overlap)>0 then scans.streetMisses+=1 end
 end
end
root:SetAttribute("Ready",true)
local function report(seed,q,l)
 print("[MASSING QA] seed="..seed.." layout="..l.." volumesSignature="..hash(q.signature).." "..Http:JSONEncode({lots=q.lots,pairs=q.pairs,tiered=q.tiered,adjacencyViolations=q.pairFailures,parameters=q.planErrors,envelope=q.edgeFailures,minGap=q.minGap,minFootprintDelta=q.minFootprintDelta,counts=q.counts,rangeMin=q.rangeMin,rangeMax=q.rangeMax}))
end
report(fixed,qa,layout)
print("[MASSING ENGINE] "..Http:JSONEncode(scans).." eligibleRoadRoute="..tostring(streetPoints~=nil).." visibleStreetLot="..st.p.ix..":"..st.p.iz.." visibleRoofLot="..roof.ix..":"..roof.iz)
task.defer(function()
 for i=1,5 do
  local seed=seeds[i] or fixed
  if i~=1 then
   local scratch=Instance.new("Folder")
   City.build(scratch,seed,clear)
   local t,l=collect(scratch,seed);local a2=M.audit(t,C)
   report(seed,a2,l)
   if i==5 then print("[MASSING REPEAT] layoutExact="..tostring(l==layout).." volumeExact="..tostring(a2.signature==qa.signature).." hash="..qhash) end
   scratch:Destroy()
  end
 end
end)