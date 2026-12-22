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
return R
