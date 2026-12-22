from pathlib import Path
import sys
p=Path(sys.argv[1]);b=p.with_name('massing_v1')
server=(b/'src/server/Review.server.luau').read_text('utf-8')
client=(b/'src/client/Review.client.luau').read_text('utf-8')
def rep(a,o,n):
 if a.count(o)!=1: raise ValueError(o)
 return a.replace(o,n)
server=rep(server,'local M=require(script.Parent.Massing)','''local M=require(script.Parent.Massing)
local N=require(script.Parent.MassingRevised)
local Grade=require(script.Parent.Grade)''')
server=rep(server,'Massing V1 review','Massing V1 reopened')
server=rep(server,'local function collect(source,seed)','local function collect(source,seed,revision)')
server=rep(server,'local p=M.plan(x,z,f:GetAttribute("District"),C,seed)','local p=(revision and N or M).plan(x,z,f:GetAttribute("District"),C,seed)')
server=rep(server,'''local plans,layout=collect(root,fixed)
local qa=M.audit(plans,C)
local qhash=hash(qa.signature)
local legacy={}''','''local originals,layout=collect(root,fixed,false)
local plans=collect(root,fixed,true)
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
local legacy={}''')
server=rep(server,''' M.add(p.plot,p)
end
local views''',''' M.add(p.plot,p)
 p.model.Name="Reopened structural mass"
end
local before={}
for _,p in ipairs(originals) do
 M.add(p.plot,p);p.model.Name="Original V1 structural mass"
 for _,q in ipairs(p.model:GetChildren()) do q.Transparency=1;q.CanCollide=false;q.CanQuery=false;before[#before+1]=q end
end
local views''')
server=rep(server,'''for _,p in ipairs(plans)do
  if p.district''','''for _,p in ipairs(originals)do
  if p.district''')
server=rep(server,'''for _,z in ipairs(plans)do
     local za''','''for _,z in ipairs(originals)do
     local za''')
server=rep(server,'''local st=assert(selectStreet())
local function roofChoice()''','''local st=assert(selectStreet())
local grade=Grade.build(root,C,st)
local function roofChoice()''')
server=rep(server,'''for _,p in ipairs(plans) do if p.podium and p.profile==2 then''','''for _,p in ipairs(originals) do if p.podium and p.profile==2 then''')
server=rep(server,'''camera("Terrace",rooftop,V(rooftop.X*.30,20,rooftop.Z*.30))
local across''','''camera("Terrace",rooftop,V(rooftop.X*.30,20,rooftop.Z*.30))
local edge=-st.sign*(C.grid-1)*C.tile*.5
local streetEdge=st.side=="x" and V(st.axis,5.4,edge) or V(edge,5.4,st.axis)
local edgeAim=st.side=="x" and (streetEdge+V(0,.4,-st.sign*100)) or (streetEdge+V(-st.sign*100,.4,0))
camera("Edge",streetEdge,edgeAim)
local function camTrace(n)
 local c=views:GetAttribute(n)
 local aa={c:GetComponents()}
 for i,k in ipairs(aa)do aa[i]=string.format("%.4f",k) end
 print("[V1R CAMERA] "..n.." VFOV=64 "..table.concat(aa,","))
end
for _,n in ipairs({"Street","Terrace","Edge"})do camTrace(n) end
local across''')
server=rep(server,'''local stepA=V(x,a.y1,(a.n+a.s)/2-4)
local stepB=V(x,a.y1,(a.n+a.s)/2+4)''','''local revisedRoof
for _,p in ipairs(plans)do if p.ix==roof.ix and p.iz==roof.iz then revisedRoof=p;break end end
local b=assert(revisedRoof).volumes[1]
local walkX=roof.rx==1 and b.r-revisedRoof.sx*.53 or b.l+revisedRoof.sx*.53
local stepA=V(walkX,b.y1,(b.n+b.s)/2-4)
local stepB=V(walkX,b.y1,(b.n+b.s)/2+4)''')
server=rep(server,'''for _,e in ipairs(legacy)do e[1].Transparency=v and 1 or e[2];e[1].CanCollide=not v and e[3];e[1].CanQuery=not v and e[4] end''','''for _,q in ipairs(before)do q.Transparency=v and 1 or 0;q.CanCollide=not v;q.CanQuery=not v end
 for _,q in ipairs(grade:GetChildren())do q.Transparency=v and 0 or 1 end''')
server=rep(server,'''local hit2=W:Raycast(V((up.l+up.r)/2,up.y1+.8,(up.n+up.s)/2),V(0,-2,0),only)
  if not hit2 or math.abs(hit2.Position.Y-up.y1)>.01 then scans.ceilingGaps+=1 end''','''local highest=p.volumes[#p.volumes]
  local hit2=W:Raycast(V((highest.l+highest.r)/2,highest.y1+.8,(highest.n+highest.s)/2),V(0,-2,0),only)
  if not hit2 or math.abs(hit2.Position.Y-highest.y1)>.01 then scans.ceilingGaps+=1 end''')
server=server[:server.index('local function report(seed,q,l)')]+'''local baseSignatures={[20261220]="318f7113",[1]="10925af2",[446267238]="5c83503b",[987654321]="1df46ddd"}
local function strict(list,seed)
 local groups={}
 local q={signedInsetErrors=0,supportFailures=0,lotDeltaFailures=0,shuffledReplay=true,
  offsetMin=2,offsetMax=0,profileCounts={0,0,0,0},realSplits=0,distinctBlocks=0}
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
 q.shuffledReplay=exactPulse(shuffled)==exactPulse(list)
 for _,g in pairs(groups)do local c=0;for _ in pairs(g)do c+=1 end;if c>=3 then q.distinctBlocks+=1 end end
 return q
end
local function report(seed,q,l,t)
 local hard=strict(t,seed)
 print("[V1R QA] seed="..seed.." layout="..l.." volumesSignature="..hash(exactPulse(t)).." "..Http:JSONEncode({lots=q.lots,pairs=q.pairs,tiered=q.tiered,adjacencyViolations=q.pairFailures,parameters=q.planErrors,envelope=q.edgeFailures,minGap=q.minGap,minFootprintDelta=q.minFootprintDelta,unchangedLayout=l==baseSignatures[seed],strict=hard}))
end
report(fixed,qa,layout,plans)
print("[V1R ENGINE] "..Http:JSONEncode(scans).." eligibleRoadRoute="..tostring(streetPoints~=nil).." visibleStreetLot="..st.p.ix..":"..st.p.iz.." visibleRoofLot="..roof.ix..":"..roof.iz)
task.defer(function()
 for i=2,5 do
  local seed=seeds[i] or fixed
  local scratch=Instance.new("Folder")
  City.build(scratch,seed,clear)
  local t,l=collect(scratch,seed,true)
  report(seed,M.audit(t,C),l,t)
  if i==5 then print("[V1R REPEAT] layoutExact="..tostring(l==layout).." realVolumeExact="..tostring(exactPulse(t)==pulse).." hash="..qhash) end
  scratch:Destroy()
 end
end)
'''
client=rep(client,'Massing V1 review','Massing V1 reopened')
client=rep(client,'elseif k==Enum.KeyCode.X then frame("Terrace")','elseif k==Enum.KeyCode.X then frame("Terrace")\n elseif k==Enum.KeyCode.E then frame("Edge")')
client=client.replace('[MASSING WALK]', '[V1R WALK]')
for path,value in {
 'src/server/Review.server.luau':server,
 'src/client/Review.client.luau':client,
 'default.project.json':(b/'default.project.json').read_text('utf-8').replace('FloorfallMassingV1Review','FloorfallMassingV1Reopened'),
 'build_place.py':(b/'build_place.py').read_text('utf-8').replace('Floorfall_Massing_V1.rbxlx','Floorfall_Massing_V1_Reopened.rbxlx')
}.items():
 x=p/path
 with x.open('x',encoding='utf-8') as f:f.write(value)
