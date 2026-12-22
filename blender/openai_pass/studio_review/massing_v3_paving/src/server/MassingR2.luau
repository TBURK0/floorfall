-- Local figure/ground refinement over the existing reviewed plans. No layout/RNG mutation.
local R={}
local V=Vector3.new
local function point(t,x,z,y) return V(x,y,z) end
local function segmentHits(origin,dest,b)
 local dv=dest-origin
 local t0,t1=0,1
 for _,q in ipairs({{origin.X,dv.X,b.l,b.r},{origin.Y,dv.Y,b.y0,b.y1},{origin.Z,dv.Z,b.n,b.s}}) do
  local a,d,lo,hi=table.unpack(q)
  if math.abs(d)<1e-6 then
   if a<lo or a>hi then return false end
  else
   local x,y=(lo-a)/d,(hi-a)/d
   t0=math.max(t0,math.min(x,y));t1=math.min(t1,math.max(x,y))
   if t0>t1 then return false end
  end
 end
 return t0<.985 and t1>.01
end
local function visibility(p,list,cf)
 local roof=p.volumes[#p.volumes]
 local hits,total,weight=0,0,0
 local eye=cf.Position
 for _,a in ipairs({.20,.50,.80}) do
  for _,b in ipairs({.25,.75}) do
   local w=point(roof,roof.l+a*(roof.r-roof.l),roof.n+b*(roof.s-roof.n),roof.y1+.08)
   -- Sample the upper wall at its visible silhouette, not just roof points.
   if b>.5 then
    local vx,vz=eye.X-p.x,eye.Z-p.z
    local y=roof.y1-math.min((roof.y1-roof.y0)*.42,6)
    if math.abs(vx)>math.abs(vz) then
     w=V(vx>0 and roof.r+.07 or roof.l-.07,y,roof.n+a*(roof.s-roof.n))
    else
     w=V(roof.l+a*(roof.r-roof.l),y,vz>0 and roof.s+.07 or roof.n-.07)
    end
   end
   local q=cf:PointToObjectSpace(w)
   local depth=-q.Z
   if depth>16 and depth<260 then
    local out=math.abs(q.X)/(depth*1.12)
    local rise=math.abs(q.Y)/(depth*.625)
    if out<.94 and rise<.91 then
     total+=1
     local wall=false
     for _,o in ipairs(list) do
      if o~=p then
       for _,v in ipairs(o.volumes) do
        if segmentHits(eye,w,v) then wall=true;break end
       end
      end
      if wall then break end
     end
     if not wall then hits+=1;weight+=(1-out*.55)*(1-rise*.36)/(1+depth*.012) end
    end
   end
  end
 end
 return hits>0 and weight/hits*math.min(hits,4)+total*.04 or 0
end
local function groupId(p)
 return ("%02d:%02d"):format(math.floor(p.ix/2),math.floor(p.iz/2))
end
local function thick(p) return (p.ix+p.iz)%2==1 end
local function reason(p) return ("%d:%d"):format(p.ix,p.iz) end
local function shoulder(p,crown,eye,C)
 local a=p.volumes[1]
 local top=p.volumes[#p.volumes].y1
 local sx,sz=6,thick(p) and 6 or 0
 local b={l=a.l+(p.rx<0 and sx or 0),r=a.r-(p.rx>0 and sx or 0),
          n=a.n+(p.rz<0 and sz or 0),s=a.s-(p.rz>0 and sz or 0),y0=a.y1,y1=top}
 p.sx,p.sz=sx,sz
 p.podium=(a.y1-.6)/C.floorH
 if not crown then
  p.profile=2;p.volumes={a,b};p.r2Figure="shoulder"
 else
  local floorsAbove=math.floor((top-a.y1)/C.floorH+.01)
  local crownStoreys=math.min(floorsAbove-1,2)
  local cut=top-crownStoreys*C.floorH
  local c={l=b.l,r=b.r,n=b.n,s=b.s,y0=cut,y1=top}
  -- Always supported. Favor depth on the dominant seen side; avoid a crown that merges into a facade edge.
  local vx,vz=eye.X-p.x,eye.Z-p.z
  if math.abs(vx)>math.abs(vz) then
   local d=math.min(8,math.floor((b.r-b.l)*.48))
   if vx>0 then c.r-=d else c.l+=d end
   local dd=math.min(4,math.floor((b.s-b.n)*.25))
   if vz>0 then c.s-=dd else c.n+=dd end
  else
   local d=math.min(8,math.floor((b.s-b.n)*.40))
   if vz>0 then c.s-=d else c.n+=d end
   local dd=math.min(5,math.floor((b.r-b.l)*.28))
   if vx>0 then c.r-=dd else c.l+=dd end
  end
  b.y1=cut;p.profile=3;p.volumes={a,b,c};p.r2Figure="crown"
 end
end
function R.apply(plans,streetCF,terraceCF,C)
 local ordered={}
 for _,p in ipairs(plans) do ordered[#ordered+1]=p end
 table.sort(ordered,function(a,b) if a.ix==b.ix then return a.iz<b.iz end return a.ix<b.ix end)
 local wide,crowns={},{}
 local function ranked(p,t,s,crown)
  return {p=p,t=t,s=s,score=crown and t*2.20+s*.58 or t*1.15+s*.84}
 end
 for _,p in ipairs(ordered) do
  local a=p.volumes[1]
  local hostDist=(V(p.x,terraceCF.Position.Y,p.z)-terraceCF.Position).Magnitude
  if a and a.y1 and p.podium and hostDist>26 then
   local t=visibility(p,ordered,terraceCF)
   local s=visibility(p,ordered,streetCF)
   if thick(p) and t+s>0 then
    wide[#wide+1]=ranked(p,t,s,false)
   elseif not thick(p) and p.floors>=p.podium+2 and t+s>0 then
    crowns[#crowns+1]=ranked(p,t,s,true)
   end
  end
 end
 local best
 for _,w in ipairs(wide) do
  for _,c in ipairs(crowns) do
   local x,z=math.abs(w.p.ix-c.p.ix),math.abs(w.p.iz-c.p.iz)
   local separation=math.max(x,z)
   if separation<=2 then
    local score=w.score+c.score+.52/(x+z)+math.min(w.t,c.t)*.17
    if not best or score>best.score then
     best={wide=w,tower=c,score=score,reach=separation}
    end
   end
  end
 end
 if best then
  shoulder(best.wide.p,false,terraceCF.Position,C)
  shoulder(best.tower.p,true,terraceCF.Position,C)
  return {changed=2,group=groupId(best.tower.p),reach=best.reach,crown=reason(best.tower.p),shoulder=reason(best.wide.p),score=best.score}
 end
 local bestSingle,role
 for _,entry in ipairs(crowns) do
  if not bestSingle or entry.score>bestSingle.score then bestSingle,role=entry,"crown" end
 end
 for _,entry in ipairs(wide) do
  if not bestSingle or entry.score>bestSingle.score then bestSingle,role=entry,"shoulder" end
 end
 if bestSingle then
  shoulder(bestSingle.p,role=="crown",terraceCF.Position,C)
  local hit=reason(bestSingle.p)
  return {changed=1,group=groupId(bestSingle.p),[role]=hit,score=bestSingle.score}
 end
 return {changed=0,why="No supported profile has any unoccluded locked-view sample"}
end
-- Final single approved Terrace silhouette correction, layered over calibrated behavior.
local applyCalibrated=R.apply
local function hitDepth(origin,dir,b)
 local low,high=0,350
 for _,a in ipairs({{origin.X,dir.X,b.l,b.r},{origin.Y,dir.Y,b.y0,b.y1},{origin.Z,dir.Z,b.n,b.s}}) do
  local q,d,l,r=table.unpack(a)
  if math.abs(d)<1e-8 then
   if q<l or q>r then return nil end
  else
   local x,y=(l-q)/d,(r-q)/d
   low=math.max(low,math.min(x,y));high=math.min(high,math.max(x,y))
   if high<low then return nil end
  end
 end
 return low>.12 and low or nil
end
local function selectRays(plans,cf)
 local scores={}
 local vf=math.tan(math.rad(64)/2)
 local ar=1688/688
 for iy=0,12 do
  for ix=0,15 do
   local sx=.235+ix*.015
   local sy=.105+iy*.032
   local dir=cf:VectorToWorldSpace(V((2*sx-1)*vf*ar,(1-2*sy)*vf,-1)).Unit
   local seen,near,seenTier
   for _,p in ipairs(plans) do
    for i,b in ipairs(p.volumes) do
     local q=hitDepth(cf.Position,dir,b)
     if q and (not near or q<near-1e-6 or math.abs(q-near)<1e-6 and
       (p.ix<seen.ix or p.ix==seen.ix and p.iz<seen.iz)) then
      near,seen,seenTier=q,p,i
     end
    end
   end
   if seen then
    local rec=scores[seen] or {p=seen,score=0,visible=0,above=0}
    scores[seen]=rec
    rec.visible+=1
    if seenTier>1 then rec.above+=1 end
    rec.score+=(1.19-sy)+(seenTier>1 and .4 or 0)- math.abs(sx-.355)*.20
   end
  end
 end
 local order={}
 for _,x in pairs(scores) do order[#order+1]=x end
 table.sort(order,function(a,b)
  if a.score~=b.score then return a.score>b.score end
  if a.p.ix~=b.p.ix then return a.p.ix<b.p.ix end
  return a.p.iz<b.p.iz
 end)
 return order
end
local function contained(a,b)
 return b.l>=a.l-1e-5 and b.r<=a.r+1e-5 and b.n>=a.n-1e-5 and b.s<=a.s+1e-5 and b.r-b.l>=6 and b.s-b.n>=6
end
local function veto(p,plans,proposed)
 for _,n in ipairs(plans) do
  if math.abs(p.ix-n.ix)+math.abs(p.iz-n.iz)==1 then
   local a,b=proposed[1],n.volumes[1]
   local gap=p.ix==n.ix and math.max(b.n-a.s,a.n-b.s) or math.max(b.l-a.r,a.l-b.r)
   if gap<10-1e-4 or math.max(math.abs(p.w-n.w),math.abs(p.d-n.d))<3 then return true end
   if n.profile==4 and math.abs(n.floors-p.floors)<2 then return true end
  end
 end
 return false
end
local function step(p,plans,cf,C)
 local old=p.volumes[1]
 local f=p.floors
 if f<3 then return false end
 local top=p.volumes[#p.volumes].y1
 local pf=math.min(p.podium or 2,4,math.max(2,f-2))
 -- Keep unchanged plan base footprint and split within its existing height envelope.
 local seam=.6+pf*C.floorH
 if seam>=top then return false end
 local shiftZ=thick(p) and 6 or 0
 local a={l=old.l,r=old.r,n=old.n,s=old.s,y0=old.y0,y1=seam}
 local b={l=a.l+(p.rx<0 and 6 or 0),r=a.r-(p.rx>0 and 6 or 0),
  n=a.n+(p.rz<0 and shiftZ or 0),s=a.s-(p.rz>0 and shiftZ or 0),y0=seam,y1=top}
 local above=f-pf
 local c
 if above>=2 then
  local height=math.min(above-1,math.max(1,math.ceil(above*.58)))
  local cut=top-height*C.floorH
  c={l=b.l,r=b.r,n=b.n,s=b.s,y0=cut,y1=top};b.y1=cut
 else c=b end
 -- Expose a multi-storey shoulder in projection by shrinking diagonally away
 -- from the eye, keeping a solid tall wing and a true discontinuous sky edge.
 local vx,vz=cf.Position.X-p.x,cf.Position.Z-p.z
 local dx=math.min(math.floor((c.r-c.l)*.52),(c.r-c.l)-7)
 local dz=math.min(math.floor((c.s-c.n)*.48),(c.s-c.n)-7)
 if vx>=0 then c.r-=dx else c.l+=dx end
 if vz>=0 then c.s-=dz else c.n+=dz end
 local v=above>=2 and {a,b,c} or {a,b}
 if not contained(a,b) or above>=2 and not contained(b,c) or veto(p,plans,v) then return false end
 p.volumes=v;p.profile=4;p.r2Figure="dominant crown";p.sx=6;p.sz=shiftZ;p.podium=pf
 return true
end
local function keepHost(p,plans,cf,C)
 local a,b=p.volumes[1],p.volumes[2]
 if not b then return false end
 local top=p.volumes[#p.volumes].y1
 local available=top-b.y0
 if available<C.floorH*.86 then return false end
 local cut=b.y0+math.min(math.max(C.floorH*.48,available*.27),available*.53)
 local support={l=b.l,r=b.r,n=b.n,s=b.s,y0=b.y0,y1=cut}
 local c={l=b.l,r=b.r,n=b.n,s=b.s,y0=cut,y1=top}
 local vx,vz=cf.Position.X-p.x,cf.Position.Z-p.z
 local dx=math.min(math.floor((b.r-b.l)*.52),(b.r-b.l)-7)
 local dz=math.min(math.floor((b.s-b.n)*.48),(b.s-b.n)-7)
 if vx>=0 then c.r-=dx else c.l+=dx end
 if vz>=0 then c.s-=dz else c.n+=dz end
 local v={a,support,c}
 if not contained(a,support) or not contained(support,c) or veto(p,plans,v) then return false end
 p.volumes=v;p.profile=4;p.r2Figure="dominant crown; exact host podium and full next-tier footing"
 return true
end
function R.apply(plans,streetCF,terraceCF,C)
 local result=applyCalibrated(plans,streetCF,terraceCF,C)
 local ranked={}
 for _,rec in ipairs(selectRays(plans,terraceCF)) do
  local p=rec.p
  local eye=terraceCF.Position
  local a=p.volumes[1]
  local host=eye.X>=a.l-1 and eye.X<=a.r+1 and eye.Z>=a.n-1 and eye.Z<=a.s+1
  local id=reason(p)
  local why,accepted
  if rec.visible<2 then why="under two actual nearest-hit samples"
  elseif not p.volumes[2] then why="no upper mass"
  elseif host or id==result.shoulder then
   accepted=keepHost(p,plans,terraceCF,C)
   why=accepted and "same exact podium and next-tier footprint" or "host upper tier/support or adjacency veto"
  else
   accepted=step(p,plans,terraceCF,C)
   why=accepted and "non-host upper silhouette" or "upper tier/support or adjacency veto"
  end
  if #ranked<8 then ranked[#ranked+1]={lot=id,hit=rec.visible,upper=rec.above,floors=p.floors,host=host,reason=why} end
  if accepted then
   result.dominant=id;result.dominantHits=rec.visible;result.dominantUpperHits=rec.above
   result.dominantHost=host;result.dominantTrace=ranked
   if id~=result.crown and id~=result.shoulder then result.changed+=1 end
   return result
  end
 end
 result.dominantSkip="No supported crown survived explicit trace";result.dominantTrace=ranked
 return result
end
return R
