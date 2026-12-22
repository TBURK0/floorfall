-- Photo-derived V2 relief only: grouped brick-era openings, shutter/transom, quiet concrete.
-- Backing V1 masses remain solid: recess depth is measured from applied jamb nose to inset panel.
local Facade={}
local V=Vector3.new
local RGB=Color3.fromRGB
local M=Enum.Material
local UP=V(0,1,0)
local COLORS={
 stone={RGB(104,100,86),RGB(103,105,94),RGB(101,93,79),RGB(106,102,94)},
 trim={RGB(135,127,107),RGB(137,139,121),RGB(128,119,98),RGB(143,137,119)},
 dark=RGB(38,46,42),window=RGB(66,78,72), warm=RGB(166,141,91),
 shutter=RGB(68,72,65), shutterHi=RGB(88,88,74),
 glass=RGB(66,72,64), moss=RGB(79,86,67), old=RGB(102,104,86), steel=RGB(55,59,53),
}
local function roll(p,n) return (p.ix*193+p.iz*73+n*29)%991 end
local function layout(p,b,axis)
 local side=axis=="x" and p.rx or p.rz
 local n=axis=="x" and V(side,0,0) or V(0,0,side)
 local a=UP:Cross(n)
 local o=axis=="x" and V(side>0 and b.r or b.l,0,(b.n+b.s)/2)
  or V((b.l+b.r)/2,0,side>0 and b.s or b.n)
 local span=axis=="x" and b.s-b.n or b.r-b.l
 return {normal=n,along=a,origin=o,span=span,axis=axis}
end
local function midpoint(pos,y)
 return V(pos.X,y,pos.Z)
end
function Facade.build(root,plans,anchor,C,st)
 local folder=Instance.new("Folder");folder.Name="V2 Facade Relief"
 local stats={parts=0,groups=0,warmGroups=0,darkGroups=0,baseGroups=0,maxDepth=0,minDepth=0,
  lotCount=0,perLot={},clearanceMin=math.huge,noncollidingFailures=0,recessFailures=0,
  extentFailures=0,budgetDropped=0,plotHalf=C.tile*.5}
 if not anchor then return folder,stats,nil end
 local cix,ciz=anchor.ix,anchor.iz
 -- Canonical st.axis is the road center in world space, one full tile from st.p;
 -- st.sign points along the approved view. Include both banks and near distance.
 if st and st.side=="x" then
  cix+=anchor.rx;ciz+=st.sign or 0
 elseif st and st.side=="z" then
  ciz+=anchor.rz;cix+=st.sign or 0
 end
 stats.center=(("%d:%d"):format(cix,ciz))
 local chosen={}
 for _,p in ipairs(plans) do
  local dx,dz=p.ix-cix,p.iz-ciz
  if math.abs(dx)<=1 and math.abs(dz)<=1 then chosen[#chosen+1]={p=p,d=math.abs(dx)+math.abs(dz),anchorD=math.abs(p.ix-anchor.ix)+math.abs(p.iz-anchor.iz)} end
 end
 table.sort(chosen,function(l,r)
  if l.d~=r.d then return l.d<r.d end
  if l.p.ix~=r.p.ix then return l.p.ix<r.p.ix end
  return l.p.iz<r.p.iz
 end)
 local views=root and root:FindFirstChild("Views")
 local street=views and views:GetAttribute("Street")
 local active
 local function emit(f,name,u,y,d,w,h,t,col,mat)
  local pos=midpoint(f.origin,y)+f.along*u+f.normal*d
  local halfX=(math.abs(f.along.X)*w+math.abs(f.normal.X)*t)*.5
  local halfZ=(math.abs(f.along.Z)*w+math.abs(f.normal.Z)*t)*.5
  local clearance=stats.plotHalf-math.max(math.abs(pos.X-active.p.x)+halfX,math.abs(pos.Z-active.p.z)+halfZ)
  if clearance<4.19 then stats.extentFailures+=1 end
  assert(clearance>=4.19,"Facade exceeds reserved lot setback")
  assert(stats.parts<650,"Facade budget invariant")
  stats.clearanceMin=math.min(stats.clearanceMin,clearance)
  local a=Instance.new("Part")
  a.Name=name;a.Anchored=true;a.CanCollide=false;a.CanTouch=false;a.CanQuery=false
  a.CastShadow=false
  a.Size=V(w,h,t);a.CFrame=CFrame.fromMatrix(pos,f.along,UP,f.normal)
  a.Material=mat or M.Concrete;a.Color=col
  a.TopSurface=Enum.SurfaceType.Smooth;a.BottomSurface=Enum.SurfaceType.Smooth
  a.Parent=active.group or active.folder
  stats.parts+=1;active.row.parts+=1
  if a.CanCollide or a.CanTouch or a.CanQuery then stats.noncollidingFailures+=1 end
  return a
 end
 local depth,nose,pane=.56,.66,.10
 local function measure()
  local d=nose-pane
  if d<.45 or d>.8 then stats.recessFailures+=1 end
  if stats.minDepth==0 then stats.minDepth=d else stats.minDepth=math.min(stats.minDepth,d) end
  stats.maxDepth=math.max(stats.maxDepth,d)
  return d
 end
 local function beginGroup(f,name)
  local group=Instance.new("Model");group.Name=name;group.Parent=active.folder
  group:SetAttribute("GroupKind",name)
  group:SetAttribute("Warm",false)
  group:SetAttribute("Outward",f.normal)
  group:SetAttribute("PocketDepth",depth)
  active.group=group
  return group
 end
 local function frame(p) p:SetAttribute("Frame",true) end
 local function pocket(f,u,y,w,h,trim,coll,shutter)
  local pf=emit(f,"Infill",u,y,.067,w,h,.066,coll,shutter and M.Metal or M.SmoothPlastic)
  local extra=.16
  frame(emit(f,"Frame lintel",u,y+h/2+extra*.48,.342,w+.28,extra,.636,trim))
  frame(emit(f,"Frame sill",u,y-h/2-extra*.48,.351,w+.31,extra,.618,trim))
  for _,s in ipairs({-1,1}) do
   frame(emit(f,"Frame jamb",u+s*(w/2+extra*.44),y,.344,extra,h,.632,trim))
  end
  pf:SetAttribute("Infill",true);pf:SetAttribute("MeasuredRelief",measure())
  return pf
 end
 local windows={}
 local target,targetScore
 local function tx(f,u,y)
  local pos=midpoint(f.origin,y)+f.along*u+f.normal*nose
  local cost=active.anchorD*100
  if typeof(street)=="CFrame" then
   local v=street.Position-pos
   cost+=v.Magnitude*.22
   if v:Dot(f.normal)<0 then cost+=40 else cost-=(v.Unit:Dot(f.normal))*15 end
  end
  if not targetScore or cost<targetScore then
   targetScore=cost
   target={mouth=pos,outward=f.normal,along=f.along,lot=active.row.lot,measuredDepth=depth}
  end
 end
 local function base(f,b,u,kind,trim)
  local y=b.y0+2.14
  local w=kind==1 and 3 or 2.59
  beginGroup(f,kind==1 and "AwningShutter" or kind==2 and "BladeShutter" or "PlainShutter")
  pocket(f,u,y,w,3.7,trim,COLORS.shutter,true)
  for i=1,5 do emit(f,"Horizontal shutter lamella",u,y-1.63+i*.54,.124,w-.14,.053,.048,COLORS.shutterHi,M.Metal) end
  emit(f,"Dark upper transom",u,y+2.22,.074,w,.58,.074,COLORS.glass,M.SmoothPlastic)
  emit(f,"Transom lintel",u,y+2.56,.30,w+.31,.109,.57,trim)
  emit(f,"Transom midbar",u,y+2.23,.119,.057,.55,.049,COLORS.steel,M.Metal)
  if kind==1 then
   emit(f,"Quiet weathered canopy",u,y+2.91,.37,w+.73,.136,.58,COLORS.steel,M.Metal)
  elseif kind==2 then
   emit(f,"Muted faded address blade",u+w*.61,y+2.16,.363,.096,.62,.564,COLORS.old,M.Metal)
  end
  tx(f,u,y)
  stats.baseGroups+=1;active.row.baseGroups+=1;active.group=nil
 end
 local function window(f,u,y,w,kind,trim,score)
  local h=kind==2 and 1.87 or 1.58
  local group=beginGroup(f,kind==2 and "WindowPair" or kind==1 and "UprightWindow" or "ServiceWindow")
  local q=pocket(f,u,y,w,h,trim,COLORS.window,false)
  if kind==2 then
   emit(f,"Pair central vertical muntin",u,y,.157,.115,h,.106,COLORS.steel,M.Metal)
   emit(f,"Paired window horizontal rail",u,y-.18,.155,w,.076,.106,COLORS.steel,M.Metal)
  elseif kind==3 then
   emit(f,"Service bay narrow division",u,y,.15,.08,h,.082,COLORS.steel,M.Metal)
  end
  windows[#windows+1]={part=q,score=score,row=active.row,group=group}
  active.row.groups+=1;active.group=nil
 end
 for lotIndex,candidate in ipairs(chosen) do
  local p=candidate.p
  local item=Instance.new("Folder");item.Name=("Facade [%d,%d]"):format(p.ix,p.iz);item.Parent=folder
  local row={lot=("%d:%d"):format(p.ix,p.iz),parts=0,groups=0,warmGroups=0,baseGroups=0,weather=0}
  stats.perLot[#stats.perLot+1]=row;stats.lotCount+=1
  active={p=p,row=row,folder=item,d=candidate.d,anchorD=candidate.anchorD}
  local style=1+roll(p,4)%4
  local stone,trim=COLORS.stone[style],COLORS.trim[style]
  for faceIndex,axis in ipairs({"x","z"}) do
   for tier,b in ipairs(p.volumes) do
    local f=layout(p,b,axis)
    -- Material-ranked frontage and terrace tiers only; don't dress setbacks outside camera reach.
    if f.span>=12 and (tier==1 or (tier==2 and candidate.d<=1)) then
     local h=b.y1-b.y0
     local baseTier=tier==1
     if baseTier and h>=7.9 then
      local u=(roll(p,faceIndex)%3-1)*1.16
      local kind=(roll(p,faceIndex+4)%4)
      base(f,b,u,kind,trim)
      emit(f,"Low wet-proof plinth",u,b.y0+.13,.091,math.min(f.span-1.5,8.5),.24,.17,stone)
      if (candidate.d==0 or faceIndex==1) and f.span>21 then
       local su=u<0 and 5.04 or -5.04
       base(f,b,su,3,trim)
      end
     end
     local rowCount=baseTier and (h>10 and 2 or 1) or 1
     for rr=1,rowCount do
      local yy=b.y0+(baseTier and 6.62 or 2.02)+(rr-1)*C.floorH
      if yy+1.18<b.y1 then
       local half=math.min(3,math.floor((f.span-4)/8))
       for bay=-half,half do
        local v=bay*4.05
        local code=roll(p,faceIndex*17+rr*7+tier*11+bay*13)%12
        local middle=math.abs(bay)<1
        local density=baseTier and (rr==1 and (candidate.d<=1 and 8 or 7) or 6) or 5
        if (code<density or middle) and stats.parts<=650-(#chosen-lotIndex)*58-62 then
         local kind=code<4 and 2 or code<7 and 1 or 3
         local width=kind==2 and 2.64 or kind==1 and 1.28 or 1.79
         -- Contiguous two-bay bands on particular stories, not independent coin flips.
         local band=math.floor((bay+half)/2)*19+rr*23+faceIndex*17+tier*13
         local score=(roll(p,band)%29)*1000+stats.parts%1000*.001
         window(f,v,yy,width,kind,trim,score)
         if tier==1 and code==1 and row.weather<2 then
          emit(f,"Damp under projecting sill",v-.44,yy-1.17,.019,.17,.39,.026,COLORS.moss)
          row.weather+=1
         end
        elseif code<density or middle then stats.budgetDropped+=1 end
       end
      end
     end
    end
   end
  end
 end
 table.sort(windows,function(a,b)return a.score<b.score end)
 local warm=math.floor(#windows*.5+.5)
 for i,q in ipairs(windows) do
  if i<=warm then
   q.part.Color=COLORS.warm;q.part:SetAttribute("WarmPaintedInfill",true);q.group:SetAttribute("Warm",true)
   q.row.warmGroups+=1
  end
 end
 stats.groups=#windows;stats.warmGroups=warm;stats.darkGroups=#windows-warm
 if stats.parts==0 then stats.clearanceMin=0 end
 folder:SetAttribute("FacadeParts",stats.parts)
 folder:SetAttribute("EligibleWindowGroups",stats.groups)
 folder:SetAttribute("WarmPaintedGroups",stats.warmGroups)
 folder:SetAttribute("MeasuredRelief",stats.minDepth)
 folder:SetAttribute("LotClearance",stats.clearanceMin)
 if root then folder.Parent=root end
 return folder,stats,target
end
return Facade
