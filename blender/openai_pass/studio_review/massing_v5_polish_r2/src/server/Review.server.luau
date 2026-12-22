local R=game:GetService("ReplicatedStorage")
local C=require(R.Shared.CityConfig)
local G=require(R.Shared.Config)
local City=require(script.Parent.City)
local M=require(script.Parent.Massing)
local N=require(script.Parent.MassingRevised)
local Grade=require(script.Parent.Grade)
local Facade=require(script.Parent.Facade)
local StageLook=require(script.Parent.StageLook)
local Practicals=require(script.Parent.Practicals)
local FacadeReference=require(script.Parent.FacadeReference)
local Select=require(script.Parent.MassingR2)
local Http=game:GetService("HttpService")
local W=workspace
local V=Vector3.new
local root=Instance.new("Folder");root.Name="Massing V1 reopened";root.Parent=W
local seeds={20261220,1,446267238,987654321}
-- Massing never advances the vanilla layout generator's RNG.
local clear={G.Teams[1].base,G.Teams[2].base,G.Beacon.pos}
local fixed=seeds[1]
local function hash(s)
 local n=7
 for i=1,#s do n=(n*131+s:byte(i))%2147483647 end
 return string.format("%08x",n)
end
local function collect(source,seed,revision)
 local city=source:FindFirstChild("City")
 local plans,layout={},{}
 local posBy={}
 for _,f in ipairs(city:GetChildren()) do
  local x,z=f:GetAttribute("ReviewIX"),f:GetAttribute("ReviewIZ")
  if x~=nil and z~=nil then
   table.insert(layout,("%d:%d:%s"):format(x,z,f.Name))
   if f.Name~="Plot_empty" then
    local p=(revision and N or M).plan(x,z,f:GetAttribute("District"),C,seed)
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
local originals,layout=collect(root,fixed,false)
local views=Instance.new("Folder");views.Name="Views";views.Parent=root
-- Choose an outer street anchor with a connected low foreground and inward stepped heights behind it.
local function selectStreet()
 local best,score
 for _,p in ipairs(originals)do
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
    for _,z in ipairs(originals)do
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
local grade=Grade.build(root,C,st)
local grd={count=#grade:GetChildren(),blocked=0,outside=0}
for _,part in ipairs(grade:GetChildren()) do
 if part.CanCollide or part.CanTouch or part.CanQuery then grd.blocked+=1 end
 for _,x in ipairs({-.5,.5}) do
  for _,z in ipairs({-.5,.5}) do
   local w=part.CFrame:PointToWorldSpace(V(x*part.Size.X,0,z*part.Size.Z))
   if math.max(math.abs(w.X),math.abs(w.Z))>360+C.tile*3+.01 then grd.outside+=1 end
  end
 end
end
print("[V4 GRADE] "..Http:JSONEncode(grd))
local function roofChoice()
 local best,score
 for _,p in ipairs(originals) do if p.podium and p.profile==2 then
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
local edge=-st.sign*(C.grid-1)*C.tile*.5
local streetEdge=st.side=="x" and V(st.axis,5.4,edge) or V(edge,5.4,st.axis)
local edgeAim=st.side=="x" and (streetEdge+V(0,.4,-st.sign*100)) or (streetEdge+V(-st.sign*100,.4,0))
camera("Edge",streetEdge,edgeAim)
local approach=streetEdge:Lerp(edgeAim,-.34)
approach=Vector3.new(approach.X,5.4,approach.Z)
camera("Approach",approach,edgeAim)
local plans=collect(root,fixed,true)
local streetCF,terraceCF=views:GetAttribute("Street"),views:GetAttribute("Terrace")
local selection=Select.apply(plans,streetCF,terraceCF,C)
print("[V4 SHAPE] "..Http:JSONEncode(selection or {}))
local qa=M.audit(plans,C)
local function exactPulse(list)
 local s={}
 for _,plan in ipairs(list) do
  local t={plan.ix,plan.iz,plan.w,plan.d,plan.floors,plan.profile,plan.insetX or 0,plan.insetZ or 0}
  for _,v in ipairs(plan.volumes) do table.insert(t,string.format("%.3f,%.3f,%.3f,%.3f,%.3f,%.3f",v.l,v.r,v.n,v.s,v.y0,v.y1)) end
  s[#s+1]=table.concat(t,"|")
 end
 table.sort(s)
 return table.concat(s,";")
end
local pulse=exactPulse(plans)
local qhash=hash(pulse)
local legacy={}
for _,p in ipairs(plans) do
 for _,child in ipairs(p.plot:GetDescendants())do
  if child:IsA("BasePart") and child.Name~="Slab" then
   table.insert(legacy,{child,child.Transparency,child.CanCollide,child.CanQuery})
   child.Transparency=1;child.CanCollide=false;child.CanQuery=false
  elseif child:IsA("PointLight") or child:IsA("SurfaceGui") then child.Enabled=false end
 end
 M.add(p.plot,p)
 p.model.Name="Reopened structural mass"
end
local before={}
for _,p in ipairs(originals) do
 M.add(p.plot,p);p.model.Name="Original V1 structural mass"
 for _,q in ipairs(p.model:GetChildren()) do q.Transparency=1;q.CanCollide=false;q.CanQuery=false;before[#before+1]=q end
end
local function camTrace(n)
 local c=views:GetAttribute(n)
 local aa={c:GetComponents()}
 for i,k in ipairs(aa)do aa[i]=string.format("%.4f",k) end
 print("[V4 CAMERA] "..n.." VFOV=64 "..table.concat(aa,","))
end
for _,n in ipairs({"Street","Terrace","Edge","Approach"})do camTrace(n) end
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
local revisedRoof
for _,p in ipairs(plans)do if p.ix==roof.ix and p.iz==roof.iz then revisedRoof=p;break end end
local b=assert(revisedRoof).volumes[1]
local walkX=roof.rx==1 and b.r-revisedRoof.sx*.53 or b.l+revisedRoof.sx*.53
local stepA=V(walkX,b.y1,(b.n+b.s)/2-4)
local stepB=V(walkX,b.y1,(b.n+b.s)/2+4)
views:SetAttribute("RoofA",stepA);views:SetAttribute("RoofB",stepB)
local spawn=Instance.new("SpawnLocation");spawn.Name="Street Spawn";spawn.Anchored=true;spawn.CanCollide=false;spawn.Transparency=1
spawn.Neutral=true;spawn.Duration=0;spawn.Size=V(2,.12,2);spawn.Position=(streetPoints and streetPoints[1] or roadBase)+V(0,.28,0)
spawn.Parent=root
local f,facadeStats,r2Shop=Facade.build(root,plans,st.p,C,st,terraceCF)
local reference,_,shop=FacadeReference.build(nil,plans,st.p,C,st)
reference:Destroy()
shop=shop or r2Shop
local store=Instance.new("Folder")
store.Name="Inactive facade review geometry";store.Parent=game:GetService("ServerStorage")
if shop and shop.mouth and shop.outward and shop.along then
 local m,n,side=shop.mouth,shop.outward,shop.along
 local at=V(m.X,5.4,m.Z)
 local center=m+V(0,2.2,0)
 camera("Shop",at+n*12+side*13,center)
 camera("Pocket",at+n*4.0+side*5.8,m)
 camTrace("Shop"); camTrace("Pocket")
 print("[V4 SHOP] lot="..tostring(shop.lot).." nominalDepth="..tostring(shop.measuredDepth))
end
local L=game:GetService("Lighting")

local practical,practicalStats=Practicals.build(root,plans,st,C,f,shop)
local applyLook,lookValues=StageLook.build(root,practicalStats)
local phys={parts=0,newLights=0,neon=0,blocked=0}
for _,q in ipairs(practical:GetDescendants()) do
 if q:IsA("BasePart") then
  phys.parts+=1
  if q.Material==Enum.Material.Neon then phys.neon+=1 end
  if q.CanCollide or q.CanTouch or q.CanQuery then phys.blocked+=1 end
 elseif q:IsA("Light") then phys.newLights+=1 end
end
print("[V4 PRACTICAL] "..Http:JSONEncode({actual=phys,detail=practicalStats}))
assert(phys.parts<=10 and phys.newLights<=8 and phys.neon<=2 and phys.blocked==0,"V3 bounded light/physics gate failed")
local clutter,clutterStats=require(script.Parent.Clutter).build(root,plans,C,f,shop,practicalStats)
local own={parts=0,physics=0,lights=0,visible=0}
for _,q in ipairs(clutter:GetDescendants()) do
 if q:IsA("BasePart") then
  own.parts+=1
  if not q.Anchored or q.CanCollide or q.CanQuery or q.CanTouch then own.physics+=1 end
  if q.Transparency<.95 then own.visible+=1 end
  if q.Material==Enum.Material.Neon then own.lights+=1 end
 elseif q:IsA("Light") or q:IsA("ParticleEmitter") then own.lights+=1 end
end
assert(own.visible>0 and own.parts<=140 and own.physics==0 and own.lights==0,"V4 stage scope gate failed")
print("[V4 DRESSING] "..Http:JSONEncode({actual=own,placement=clutterStats}))

local function lookTrace()
 local cls=workspace.Terrain:FindFirstChildOfClass("Clouds")
 return string.format("clock=%.4f brightness=%.3f fog=%s shadows=%s clouds=%s",L.ClockTime,L.Brightness,tostring(L.FogColor),tostring(L.GlobalShadows),cls and tostring(cls.Enabled) or "none")
end
local function signature()
 local tuples={}
 for _,p in ipairs(root:GetDescendants()) do
  if p:IsA("BasePart") and not p:IsDescendantOf(f) and not p:IsDescendantOf(practical) and not p:IsDescendantOf(clutter) then
   tuples[#tuples+1]=p:GetFullName().."|"..tostring(p.CFrame)..tostring(p.Size)..tostring(p.CanCollide)..tostring(p.CanQuery)..tostring(p.CanTouch)
  elseif p:IsA("Light") and not p:IsDescendantOf(f) and not p:IsDescendantOf(practical) and not p:IsDescendantOf(clutter) then
   tuples[#tuples+1]=p:GetFullName().."|"..p.ClassName..tostring(p.Enabled)..tostring(p.Brightness)
  end
 end
 table.sort(tuples);return hash(table.concat(tuples,";"))
end
local n,blocked,lights=0,0,0
for _,p in ipairs(f:GetDescendants())do
 if p:IsA("BasePart") then
  n+=1
  if p.CanQuery or p.CanCollide or p.CanTouch then blocked+=1 end
 elseif p:IsA("Light") then lights+=1 end
end
local gauge={openings=0,bad=0,warm=0,glazing=0,min=1,max=0}
local function front(part,normal)
 local cf,sz=part.CFrame,part.Size
 return part.Position:Dot(normal)+.5*(sz.X*math.abs(cf.RightVector:Dot(normal))+
    sz.Y*math.abs(cf.UpVector:Dot(normal))+sz.Z*math.abs(cf.LookVector:Dot(normal)))
end
for _,model in ipairs(f:GetDescendants()) do
 if model:IsA("Model") and model:GetAttribute("PocketDepth") then
  local normal=model:GetAttribute("Outward")
  local frame,pane=nil,nil
  for _,part in ipairs(model:GetChildren()) do
   if part:IsA("BasePart") then
    if part:GetAttribute("Frame") then local z=front(part,normal);frame=not frame and z or math.max(frame,z) end
    if part:GetAttribute("Infill") then local z=front(part,normal);pane=not pane and z or math.max(pane,z) end
   end
  end
  gauge.openings+=1
  local dist=frame and pane and frame-pane or -1
  if dist<.449 or dist>.801 then gauge.bad+=1 end
  gauge.min=math.min(gauge.min,dist);gauge.max=math.max(gauge.max,dist)
  local kind=model:GetAttribute("GroupKind") or ""
  if string.find(string.lower(kind),"window") then
   gauge.glazing+=1
   if model:GetAttribute("Warm")==true then gauge.warm+=1 end
  end
 end
end
print("[V4 FACADE] "..Http:JSONEncode({baseParts=n,blocking=blocked,newLights=lights,actualDepth=gauge,details=facadeStats}))
assert(n<=650 and blocked==0 and lights==0 and gauge.bad==0 and gauge.openings>0,"V2 facade budget/physics/depth gate failed")
local function ab(v)
 practical.Parent=v and root or store
 applyLook(v)
 root:SetAttribute("LookOn",v)
 print("[V4 AB] practical="..tostring(v).." structuralSignature="..signature().." "..lookTrace().." "..Http:JSONEncode(lookValues()))
end
local function setClutter(on)
 clutter.Parent=on and root or store
 root:SetAttribute("ClutterOn",on)
 local lightsNow={}
 for _,l in ipairs(practical:GetDescendants()) do if l:IsA("Light") then lightsNow[#lightsNow+1]=l.Name..":"..l.Brightness..":"..l.Range..":"..tostring(l.Color) end end
 table.sort(lightsNow)
 print("[V4 AB] dressing="..tostring(on).." base="..signature().." "..lookTrace().." practical="..hash(table.concat(lightsNow,",")).." "..Http:JSONEncode(lookValues()))
end
local re=Instance.new("RemoteEvent");re.Name="MassingMode";re.Parent=R
re.OnServerEvent:Connect(function(_,value)
 if value=="V1" or value=="Before" then setClutter(value=="V1") end
end)
root:SetAttribute("Mode","V1")
ab(true);setClutter(false);setClutter(true)

local function routeProof(start,finish)
 if not start or not finish then return {samples=0,bad=1} end
 local d=finish-start
 local along=Vector3.new(d.X,0,d.Z)
 local cross=along.Unit:Cross(Vector3.yAxis)
 local r=RaycastParams.new();r.FilterType=Enum.RaycastFilterType.Include;r.FilterDescendantsInstances={root,assert(W:FindFirstChild("Baseplate"))};r.RespectCanCollide=true
 local params=OverlapParams.new();params.FilterType=Enum.RaycastFilterType.Include;params.FilterDescendantsInstances={clutter}
 local report={samples=0,bad=0,gradeMin=math.huge,gradeMax=-math.huge,visualIntrusions=0}
 local insets=math.ceil(along.Magnitude/.5)
 for i=0,insets do
  local a=start+d*(i/insets)
  local box=CFrame.lookAt(a+Vector3.new(0,2.63,0),a+Vector3.new(0,2.63,0)+along)
  -- Non-query artwork does not appear in native overlap queries; use conservative oriented corner projections.
  for _,p in ipairs(clutter:GetDescendants()) do
   if p:IsA("BasePart") and p.Transparency<.95 then
    local lo,hi=Vector3.new(math.huge,math.huge,math.huge),Vector3.new(-math.huge,-math.huge,-math.huge)
    for _,x in ipairs({-1,1}) do for _,y in ipairs({-1,1}) do for _,z in ipairs({-1,1}) do
      local corner=box:PointToObjectSpace(p.CFrame*Vector3.new(x*p.Size.X*.5,y*p.Size.Y*.5,z*p.Size.Z*.5))
      lo=Vector3.new(math.min(lo.X,corner.X),math.min(lo.Y,corner.Y),math.min(lo.Z,corner.Z))
      hi=Vector3.new(math.max(hi.X,corner.X),math.max(hi.Y,corner.Y),math.max(hi.Z,corner.Z))
    end end end
    if lo.X<1.825 and hi.X> -1.825 and lo.Y<2.31 and hi.Y> -2.31 and lo.Z<.25 and hi.Z> -.25 then report.visualIntrusions+=1 end
   end
  end
  for _,o in ipairs({-1.75,0,1.75}) do
   local hit=W:Raycast(a+cross*o+Vector3.new(0,1.3,0),Vector3.new(0,-2.65,0),r)
   report.samples+=1
   if not hit then report.bad+=1 else
    report.gradeMin=math.min(report.gradeMin,hit.Position.Y);report.gradeMax=math.max(report.gradeMax,hit.Position.Y)
   end
  end
 end
 if report.gradeMin==math.huge then report.gradeMin=nil;report.gradeMax=nil end
 return report
end
local routeV4={street=routeProof(views:GetAttribute("WalkA"),views:GetAttribute("WalkB")),roof=routeProof(views:GetAttribute("RoofA"),views:GetAttribute("RoofB"))}
print("[V4 CLEAR] "..Http:JSONEncode(routeV4))
assert(routeV4.street.samples>0 and routeV4.roof.samples>0 and routeV4.street.bad+routeV4.roof.bad+routeV4.street.visualIntrusions+routeV4.roof.visualIntrusions==0,"Dressing intrudes on fixed traversal envelope")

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
  local highest=p.volumes[#p.volumes]
  local hit2=W:Raycast(V((highest.l+highest.r)/2,highest.y1+.8,(highest.n+highest.s)/2),V(0,-2,0),only)
  if not hit2 or math.abs(hit2.Position.Y-highest.y1)>.01 then scans.ceilingGaps+=1 end
 end
 for _,out in ipairs({{p.rx,0},{0,p.rz}}) do
  local q=V(p.x+out[1]*17,3,p.z+out[2]*17)
  local overlap=OverlapParams.new();overlap.FilterType=Enum.RaycastFilterType.Include;overlap.FilterDescendantsInstances={p.model}
  scans.streetProbes+=1
  if #W:GetPartBoundsInBox(CFrame.new(q),V(2,4.5,2),overlap)>0 then scans.streetMisses+=1 end
 end
end
root:SetAttribute("Ready",true)
local baseSignatures={[20261220]="318f7113",[1]="10925af2",[446267238]="5c83503b",[987654321]="1df46ddd"}
local function strict(list,seed)
 local groups={}
 local q={signedInsetErrors=0,supportFailures=0,lotDeltaFailures=0,shuffledReplay=true,
  offsetMin=2,offsetMax=0,profileCounts={0,0,0,0,0},realSplits=0,distinctBlocks=0}
 local rng=Random.new(3393)
 local order=table.clone(list)
 for i=#order,2,-1 do local j=rng:NextInteger(1,i);order[i],order[j]=order[j],order[i] end
 local shuffled={}
 for _,p in ipairs(order) do
  shuffled[#shuffled+1]=N.plan(p.ix,p.iz,p.district,C,seed)
  local old=M.plan(p.ix,p.iz,p.district,C,seed)
  local a,f=old.volumes[1],p.volumes[1]
  local xx=(p.rx==1) and (a.r-f.r) or (f.l-a.l)
  local zz=(p.rz==1) and (a.s-f.s) or (f.n-a.n)
  if math.abs(xx-p.insetX)>1e-4 or math.abs(zz-p.insetZ)>1e-4 or xx < -1e-4 or zz < -1e-4 or xx>2.0001 or zz>2.0001 then q.signedInsetErrors+=1 end
  q.offsetMin=math.min(q.offsetMin,xx,zz);q.offsetMax=math.max(q.offsetMax,xx,zz)
  if old.w~=p.w or old.d~=p.d or old.floors~=p.floors then q.lotDeltaFailures+=1 end
  q.profileCounts[p.profile+1]+=1
  local g=math.floor((p.ix-1)/3)..":"..math.floor((p.iz-1)/3)
  groups[g]=groups[g] or {};groups[g][p.profile]=true
  for i=2,#p.volumes do
   local a2,b2=p.volumes[i-1],p.volumes[i]
   if b2.l<a2.l-1e-4 or b2.r>a2.r+1e-4 or b2.n<a2.n-1e-4 or b2.s>a2.s+1e-4 or math.abs(b2.y0-a2.y1)>1e-4 or b2.y1<=b2.y0 then q.supportFailures+=1 end
   if i==3 and math.max(b2.l-a2.l,a2.r-b2.r,b2.n-a2.n,a2.s-b2.s)>=3 and b2.y1-b2.y0>=4 then q.realSplits+=1 end
  end
 end
 Select.apply(shuffled,streetCF,terraceCF,C)
 q.shuffledReplay=exactPulse(shuffled)==exactPulse(list)
 for _,g in pairs(groups)do local c=0;for _ in pairs(g)do c+=1 end;if c>=3 then q.distinctBlocks+=1 end end
 return q
end
local function report(seed,q,l,t)
 local hard=strict(t,seed)
 print("[V4 QA] seed="..seed.." layout="..l.." volumesSignature="..hash(exactPulse(t)).." "..Http:JSONEncode({lots=q.lots,pairs=q.pairs,tiered=q.tiered,adjacencyViolations=q.pairFailures,parameters=q.planErrors,envelope=q.edgeFailures,minGap=q.minGap,minFootprintDelta=q.minFootprintDelta,unchangedLayout=l==baseSignatures[seed],strict=hard}))
end
report(fixed,qa,layout,plans)
print("[V4 ENGINE] "..Http:JSONEncode(scans).." eligibleRoadRoute="..tostring(streetPoints~=nil).." visibleStreetLot="..st.p.ix..":"..st.p.iz.." visibleRoofLot="..roof.ix..":"..roof.iz)
task.defer(function()
 for i=2,5 do
  local seed=seeds[i] or fixed
  local scratch=Instance.new("Folder")
  City.build(scratch,seed,clear)
  local t,l=collect(scratch,seed,true)
  Select.apply(t,streetCF,terraceCF,C)
  report(seed,M.audit(t,C),l,t)
  if i==5 then print("[V4 REPEAT] layoutExact="..tostring(l==layout).." realVolumeExact="..tostring(exactPulse(t)==pulse).." hash="..qhash) end
  scratch:Destroy()
 end
end)
