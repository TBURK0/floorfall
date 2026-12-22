-- V4 utility evidence only. All instruments attach to accepted mass; no light/look/road writes.
local Clutter={}
local V=Vector3.new
local Y=V(0,1,0)
local RGB=Color3.fromRGB
local M=Enum.Material
local TONE={
 back=RGB(84,81,65), casing=RGB(92,90,72), lip=RGB(107,104,83), iron=RGB(57,63,56),
 bolt=RGB(126,120,98), bronze=RGB(127,102,71), dial=RGB(66,68,53), glass=RGB(108,106,83),
 stain=RGB(99,98,81), lower=RGB(88,91,75), repair=RGB(117,115,98),
 cool=RGB(84,98,92), coolDoor=RGB(96,106,98), coolSlat=RGB(58,71,65),
 paper=RGB(135,123,94), glue=RGB(108,108,86),
}
local function lot(p) return ("%d:%d"):format(p.ix,p.iz) end
local function v3(x) return V(x[1],x[2],x[3]) end
local function posArray(x) return {x.X,x.Y,x.Z} end
local function face(p,n)
 local b=p.volumes[1];if not b then return end
 local axisX=math.abs(n.X)>.8
 local o=axisX and V(n.X>0 and b.r or b.l,b.y0,(b.n+b.s)*.5) or V((b.l+b.r)*.5,b.y0,n.Z>0 and b.s or b.n)
 return o,axisX and b.s-b.n or b.r-b.l
end
local function halfProjection(q,n)
 return (math.abs(q.CFrame.XVector:Dot(n))*q.Size.X+math.abs(q.CFrame.YVector:Dot(n))*q.Size.Y
  +math.abs(q.CFrame.ZVector:Dot(n))*q.Size.Z)*.5
end
function Clutter.build(root,plans,C,facadeFolder,shop,practicalStats)
 local folder=Instance.new("Folder");folder.Name="V4 Serviced and Patched"
 local stats={parts=0,visiblePieces=0,blocked=0,lights=0,overages=0,pilotLots=0,maxProjection=0,
  minClearance=4.34,clusters={},missing={},usedFrontage=0,partsPer10=0}
 local by={}
 for _,p in ipairs(plans) do by[lot(p)]=p end
 local approve={}
 if facadeFolder then
  for _,f in ipairs(facadeFolder:GetChildren()) do
   local a,b=string.match(f.Name,"^Facade %[(%-?%d+),(%-?%d+)%]$")
   if a then approve[a..":"..b]=f;stats.pilotLots+=1 end
  end
 end
 local traces={}
 for _,t in ipairs(practicalStats and practicalStats.trace or {}) do traces[t.role]=t end
 local function skip(role,reason) stats.missing[#stats.missing+1]={role=role,reason=reason} end
 local function selectBlank(role,t,minWidth)
  if not t or not approve[t.lot] then skip(role,"No approved practical/facade pilot lot");return end
  local p=by[t.lot]
  if not p or not p.model then skip(role,"No accepted model backing");return end
  local n=v3(t.normal)
  if n.Magnitude<.99 or math.abs(n.Y)>.01 then skip(role,"Invalid wall normal");return end
  local o,span=face(p,n)
  if not o or span<10 then skip(role,"No eligible street face");return end
  local a=Y:Cross(n)
  local radius=span*.5-.72
  local intervals={}
  for _,q in ipairs(approve[t.lot]:GetDescendants()) do
   if q:IsA("BasePart") then
    local v=q.Position-o
    if q.Position.Y-q.Size.Y*.5<o.Y+4.8 and q.Position.Y+q.Size.Y*.5>o.Y+.06 and
     v:Dot(n)>-.05 and v:Dot(n)<1.3 and q.CFrame.ZVector:Dot(n)>.94 then
     local u=v:Dot(a); local w=halfProjection(q,a)
     local l,r=math.max(-radius,u-w-.68),math.min(radius,u+w+.68)
     if r>l then intervals[#intervals+1]={l,r} end
    end
   end
  end
  table.sort(intervals,function(l,r)return l[1]<r[1] end)
  local free={}
  local cursor=-radius
  for _,q in ipairs(intervals) do
   if q[1]>cursor then free[#free+1]={cursor,q[1]} end
   cursor=math.max(cursor,q[2])
  end
  if radius>cursor then free[#free+1]={cursor,radius} end
  local target=(v3(t.support)-o):Dot(a)
  local best,bestCost,chosenSpan
  for _,gap in ipairs(free) do
   if gap[2]-gap[1]>=minWidth then
    local q=math.clamp(target,gap[1]+minWidth*.5,gap[2]-minWidth*.5)
    local d=math.abs(q-target)
    local cost=d-.16*math.min(gap[2]-gap[1],9)
    -- Keep the warm shop's actual aperture/landing and leave the cool lens visible.
    if role=="Warm" and shop and shop.lot==t.lot then
     local portal=(shop.mouth-o):Dot(a)
     if math.abs(q-portal)<3.55 then cost+=80 end
    end
    if role=="Cool" and d<1.12 then
     q=math.clamp(q+(q<0 and .85 or -.85),gap[1]+minWidth*.5,gap[2]-minWidth*.5)
    end
    if not bestCost or cost<bestCost then best,bestCost,chosenSpan=q,cost,gap end
   end
  end
  if not best or bestCost>=70 then skip(role,"No uncrowded frontage span");return end
  local param=RaycastParams.new();param.FilterType=Enum.RaycastFilterType.Include;param.FilterDescendantsInstances={p.model}
  local h=o+a*best+Y*2.55
  local hit=workspace:Raycast(h+n*.78,-n*1.23,param)
  if not hit or hit.Normal:Dot(n)<.99 or math.abs((hit.Position-h):Dot(n))>.05 then
   skip(role,"No measured solid backing at selected blank span");return
  end
  local group=Instance.new("Model");group.Name=role=="Warm" and "Meter and patched service run" or "Opposite maintenance vent"
  group.Parent=folder
  local spanMargin=C.tile*.5-math.abs((o-V(p.x,o.Y,p.z)):Dot(n))
  local s={role=role,lot=t.lot,parts=0,usedFrontage=0,maxProjection=0,
   normal=posArray(n),support=posArray(hit.Position),source=hit.Instance.Name,
   freeSpan=chosenSpan[2]-chosenSpan[1],offsetFromPractical=math.abs(best-target),
   practicalFixture=t.bulb,allocatedRouteWidth=math.min(4.34,spanMargin)}
  group:SetAttribute("Lot",t.lot);group:SetAttribute("Outward",n);group:SetAttribute("Support",hit.Position)
  group:SetAttribute("Source",hit.Instance.Name)
  return {group=group,n=n,a=a,origin=o+a*best,p=p,s=s,lo=math.huge,hi=-math.huge}
 end

 local function piece(k,name,u,y,d,w,h,t,col,mat)
  local low=u-w*.5;local high=u+w*.5
  k.lo=math.min(k.lo,low);k.hi=math.max(k.hi,high)
  local pos=k.origin+k.a*u+Y*y+k.n*d
  local p=Instance.new("Part");p.Name=name;p.Anchored=true;p.CanCollide=false;p.CanTouch=false;p.CanQuery=false
  p.CastShadow=false
  p.Size=V(w,h,t);p.CFrame=CFrame.fromMatrix(pos,k.a,Y,k.n)
  p.Color=TONE[col];p.Material=mat or M.Metal
  p.TopSurface=Enum.SurfaceType.Smooth;p.BottomSurface=Enum.SurfaceType.Smooth
  p.Parent=k.group
  local extent=(p.Position-k.origin):Dot(k.n)+halfProjection(p,k.n)
  k.s.maxProjection=math.max(k.s.maxProjection,extent);stats.maxProjection=math.max(stats.maxProjection,extent)
  if p.CanCollide or p.CanTouch or p.CanQuery then stats.blocked+=1 end
  stats.parts+=1;k.s.parts+=1
  return p
 end
 local function close(k)
  local s=k.s
  s.usedFrontage=k.hi-k.lo
  s.partsPer10=10*s.parts/s.usedFrontage
  s.clearance=s.allocatedRouteWidth-s.maxProjection
  stats.minClearance=math.min(stats.minClearance,s.clearance)
  stats.usedFrontage+=s.usedFrontage
  stats.clusters[#stats.clusters+1]=s
  k.group:SetAttribute("NormalProjection",s.maxProjection)
  k.group:SetAttribute("Clearance",s.clearance)
 end
 local function screw(k,x,y,d,col)
  piece(k,"Bolt head",x,y,d,.071,.062,.037,col)
  piece(k,"Recessed bolt slot",x,y,d+.021,.044,.014,.01,"iron")
 end
 local warm=selectBlank("Warm",traces.Warm,3.6)
 if warm then
  local q=warm
  piece(q,"Service mortar patch",0,2.54,.017,2.82,2.43,.032,"repair",M.Concrete)
  piece(q,"Lower mortar moisture mark",-.51,1.12,.024,1.31,.21,.021,"stain",M.Concrete)
  piece(q,"Meter enclosure back plate",0,2.58,.050,1.82,1.71,.095,"back")
  piece(q,"Meter assembly main folded case",0,2.55,.185,1.67,1.53,.257,"casing")
  piece(q,"Meter service door skin",.012,2.55,.350,1.48,1.36,.085,"lip")
  piece(q,"Deep dark door gasket",.01,3.20,.399,1.445,.050,.031,"iron")
  for _,x in ipairs({-.63,.64}) do
   for _,y in ipairs({2.01,3.06}) do screw(q,x,y,.408,"bolt") end
  end
  for _,y in ipairs({2.14,2.94}) do
   piece(q,"Rolled door hinge",-.738,y,.386,.103,.175,.145,"bronze")
   piece(q,"Pin knuckle",-.753,y-.014,.461,.065,.123,.044,"iron")
  end
  piece(q,"Inset register relief",-.17,2.71,.405,.61,.351,.047,"dial")
  piece(q,"Clouded register face",-.17,2.71,.432,.54,.271,.025,"glass",M.SmoothPlastic)
  for j=0,3 do piece(q,"Painted register segment",-.34+j*.109,2.7,.448,.061,.10,.009,"iron") end
  piece(q,"Door latch bed",.56,2.48,.425,.179,.30,.061,"iron")
  piece(q,"Bronze hinged meter handle",.56,2.47,.487,.093,.225,.077,"bronze")
  piece(q,"Grounded riser upper sleeve",-.43,1.73,.139,.254,.20,.223,"bronze")
  piece(q,"Conduit grounded to plinth",-.43,.85,.125,.141,1.62,.13,"iron")
  piece(q,"Conduit masonry lower shoe",-.43,.125,.139,.32,.25,.256,"back")
  for _,y in ipairs({.36,.83,1.24}) do
   piece(q,"Conduit wall clip",-.43,y,.124,.289,.078,.241,"lip")
   screw(q,-.54,y,.251,"bronze")
  end
  piece(q,"Low wall-fixed service case",.92,.38,.215,1.19,.57,.417,"back")
  piece(q,"Low casing lid",.92,.69,.218,1.24,.085,.433,"lip")
  piece(q,"Low casing front leash",.92,.43,.444,.193,.278,.058,"bronze")
  piece(q,"Conduit localized drip shadow",-.309,.68,.021,.13,.89,.021,"lower",M.Concrete)
  close(q)
 end
 local cool=selectBlank("Cool",traces.Cool,3.42)
 if cool then
  local q=cool
  piece(q,"Connected quiet utility plinth",-.31,.36,.139,1.97,.64,.276,"lower",M.Concrete)
  piece(q,"Maintenance patched perimeter",-.31,2.35,.020,2.23,1.71,.036,"lower",M.Concrete)
  piece(q,"Cold grille wall plate",-.30,2.37,.063,1.96,1.39,.114,"cool")
  piece(q,"Shallow duct chassis",-.30,2.37,.165,1.79,1.18,.267,"cool")
  piece(q,"Deep cool vent black pocket",-.30,2.44,.312,1.54,.83,.083,"coolSlat")
  for i=0,7 do
   piece(q,"Thin downward vent blades",-.30,2.092+i*.096,.369,1.41,.043,.08,"coolDoor")
  end
  for _,x in ipairs({-1.11,.51}) do
   screw(q,x,1.91,.323,"bolt");screw(q,x,2.82,.323,"bolt")
  end
  piece(q,"Small attached drain pipe downleg",.50,1.19,.093,.097,1.27,.125,"coolSlat")
  for _,y in ipairs({.79,1.56}) do piece(q,"Quiet drain clip",.50,y,.119,.192,.067,.16,"cool") end
  piece(q,"Poster old glue perimeter",1.054,2.27,.020,.58,.77,.024,"glue",M.Concrete)
  piece(q,"Faded paper intrusion",1.022,2.39,.039,.43,.49,.012,"paper",M.SmoothPlastic)
  piece(q,"Lost lower strip, retained edge",1.13,2.092,.041,.18,.18,.016,"paper",M.SmoothPlastic)
  piece(q,"Faded pressure stain",1.02,2.43,.049,.24,.071,.006,"repair",M.SmoothPlastic)
  close(q)
 end
 stats.visiblePieces=stats.parts
 if stats.usedFrontage>0 then stats.partsPer10=10*stats.parts/stats.usedFrontage end
 stats.overages=(stats.parts>140 and 1 or 0)+(stats.blocked>0 and 1 or 0)+(stats.maxProjection>.6501 and 1 or 0)
  +(stats.minClearance<3.6499 and 1 or 0)+(stats.lights>0 and 1 or 0)
 folder:SetAttribute("VisiblePieces",stats.parts);folder:SetAttribute("MaxProjection",stats.maxProjection)
 folder:SetAttribute("MinimumRouteClearance",stats.minClearance)
 if root then folder.Parent=root end
 return folder,stats
end
return Clutter
