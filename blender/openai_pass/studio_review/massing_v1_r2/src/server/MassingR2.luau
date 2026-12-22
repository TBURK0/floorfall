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
 local groups={}
 for _,p in ipairs(plans) do
  local id=groupId(p)
  groups[id]=groups[id] or {}
  table.insert(groups[id],p)
 end
 local keys={}
 for k in pairs(groups) do keys[#keys+1]=k end
 table.sort(keys)
 local best
 for _,id in ipairs(keys) do
  local g=groups[id]
  table.sort(g,function(a,b) if a.ix==b.ix then return a.iz<b.iz end return a.ix<b.ix end)
  local wide,tower,wideScore,towerScore,low=nil,nil,0,0,0
  if #g>=2 then
   for _,p in ipairs(g) do
    local t=visibility(p,plans,terraceCF)
    local s=visibility(p,plans,streetCF)
    if thick(p) and p.floors<=5 then low+=math.sqrt(math.max(t,s))*.26 end
    local a=p.volumes[1]
    local d=(V(p.x,terraceCF.Position.Y,p.z)-terraceCF.Position).Magnitude
    if a.y1 and p.podium and d>27 then
     if thick(p) and t+s>0 then
      local value=t*1.05+s*.75
      if value>wideScore then wide,wideScore=p,value end
     elseif not thick(p) and p.floors>=p.podium+2 and t>0 then
      local value=t*2.20+s*.50
      if value>towerScore then tower,towerScore=p,value end
     end
    end
   end
   if wide and tower then
    local score=wideScore+towerScore+low
    if not best or score>best.score then best={id=id,wide=wide,tower=tower,score=score} end
   end
  end
 end
 if not best then return {changed=0,why="No camera-visible coherent support pair"} end
 shoulder(best.wide,false,terraceCF.Position,C)
 shoulder(best.tower,true,terraceCF.Position,C)
 return {changed=2,group=best.id,crown=reason(best.tower),shoulder=reason(best.wide),score=best.score}
end
return R
