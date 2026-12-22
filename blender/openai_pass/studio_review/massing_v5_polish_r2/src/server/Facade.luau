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
 dark=RGB(38,46,42),window=RGB(66,78,72), warm=RGB(152,128,83),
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
function Facade.build(root,plans,anchor,C,st,terraceCF)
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
 -- Ground story uses adjacent openings within one continuous shop facade, not separate boxes.
 local function skin(f,u,y,w,h,d,ma,mat,name)
  return emit(f,name,u,y,d,w,h,.14,ma,mat)
 end
 local function shopGround(f,b,u,stone,trim,doorSign,isPilot)
  local y=b.y0+2.14
  local across=u+doorSign*3.82
  local center=(u+across)*.5-doorSign*.30
  local storefront=RGB(95,94,81)
  -- Low contrast wall-color deep cheeks, dark metal inner face and continuous upper fascia.
  skin(f,center,b.y0+.16,8.9,.28,.09,RGB(83,87,73),M.Concrete,"Continuous dark storefront plinth")
  local fascia=skin(f,center,y+2.39,8.9,.64,.19,storefront,M.Brick,"Single warm-gray brick fascia")
  if isPilot then
   local board=Instance.new("SurfaceGui")
   board.Name="Fascia stencil and small mortar repair"
   board.Face=Enum.NormalId.Back
   board.LightInfluence=1;board.Brightness=1
   board.AlwaysOnTop=false;board.CanvasSize=Vector2.new(890,64)
   board.Parent=fascia
   local patch=Instance.new("Frame")
   patch.Name="Repointed mounting scar"
   patch.Size=UDim2.fromOffset(160,46)
   patch.Position=UDim2.fromOffset(445+(across-center)*100-80,9)
   patch.BorderSizePixel=0;patch.BackgroundColor3=RGB(85,83,70)
   patch.ZIndex=1;patch.Parent=board
   local typeLabel=Instance.new("TextLabel")
   typeLabel.Name="Non-emissive service stencil"
   typeLabel.Size=UDim2.fromOffset(148,38);typeLabel.Position=UDim2.fromOffset(6,4)
   typeLabel.BorderSizePixel=0;typeLabel.BackgroundColor3=RGB(55,56,48)
   typeLabel.Text="REPAIR 04";typeLabel.Font=Enum.Font.GothamBold
   typeLabel.TextSize=25;typeLabel.TextColor3=RGB(200,187,150)
   typeLabel.ZIndex=2;typeLabel.Parent=patch
   print("[V5 POLISH] shopStencil=1 fascia=1.60x0.46 collision=0 emittedLight=0")
  end
  skin(f,center,y+2.78,8.9,.22,.36,stone,M.Concrete,"Continuous connected shop lintel")
  skin(f,center,y+2.21,8.72,.18,.30,COLORS.steel,M.Metal,"Shared storefront transom rail")
  if isPilot then
   local side=-doorSign
   local extension=u+side*4.32
   local inner=u+side*1.45
   local joining=(extension+inner)*.5
   local clearanceY=b.y0+.38
   if math.abs(extension)+1.55<f.span*.5-.40 then
    emit(f,"Grounded masonry shop kick course",joining,clearanceY,.157,5.87,.72,.27,RGB(96,91,77),M.Brick)
    emit(f,"Closed service recess dark inner skin",extension,y-.02,.155,2.23,2.98,.16,RGB(66,70,60),M.Concrete)
    emit(f,"Locked utility shutter plate",extension,y-.02,.259,1.87,2.74,.08,RGB(77,78,65),M.Metal)
    for i=0,4 do
     emit(f,"Service shutter horizontal seam",extension,y-.91+i*.42,.309,1.85,.037,.036,RGB(63,66,57),M.Metal)
    end
    for _,sign in ipairs({-1,1}) do
     emit(f,"Closed bay masonry return",extension+sign*1.12,y-.02,.256,.19,3.06,.29,RGB(105,99,84),M.Concrete)
     emit(f,"Cornice support bed joint",extension+sign*.98,y+1.48,.259,.16,.29,.31,RGB(90,85,71),M.Concrete)
    end
    emit(f,"Closed service bay dark low kick plate",extension,y-1.14,.306,1.84,.40,.041,RGB(76,72,61),M.Metal)
    emit(f,"Quiet asymmetric storefront cornice",extension-side*.08,y+1.76,.310,2.83,.20,.30,RGB(87,83,71),M.Concrete)
    print(string.format("[V5 POLISH] closedServiceBay=1 added=14 width=2.83 corniceProjection=0.460 floorToSoffit=%.3f sameAxisDoor=true",y+1.66-b.y0))
   end
  end
  beginGroup(f,"WideShopShutter")
  pocket(f,u,y,4.70,3.75,stone,RGB(56,60,51),true)
  for i=1,8 do
   emit(f,"Broad dark shutter corrugation",u,y-1.64+i*.38,.128,4.51,.043,.057,RGB(80,81,69),M.Metal)
  end
  for _,ss in ipairs({-1,1}) do
   emit(f,"Dark steel shutter channel",u+ss*2.34,y,.188,.071,3.62,.091,COLORS.steel,M.Metal)
  end
  emit(f,"Broad shutter transom glass",u,y+2.17,.092,4.31,.45,.06,RGB(65,66,56),M.SmoothPlastic)
  active.group=nil
  beginGroup(f,"ShopEntry")
  pocket(f,across,y+.14,1.79,4.02,storefront,RGB(52,61,55),false)
  skin(f,across,y+.53,1.47,2.05,.138,RGB(75,78,64),M.SmoothPlastic,"Dull upper service glass")
  skin(f,across,y-1.16,1.55,1.09,.134,RGB(65,64,53),M.Metal,"Dark lower entry kickplate")
  emit(f,"Service door pull",across+doorSign*.56,y-.41,.252,.072,.42,.103,RGB(110,107,84),M.Metal)
  for _,ss in ipairs({-1,1}) do
   emit(f,"Narrow steel entry jamb",across+ss*.867,y+.14,.171,.06,3.82,.08,COLORS.steel,M.Metal)
  end
  active.group=nil
  stats.baseGroups+=2;active.row.baseGroups+=2
 end
 local function utilityGround(f,b,u,stone,trim,kind)
  local y=b.y0+2.04
  local offset=kind%2==0 and .61 or -.61
  skin(f,u+offset,b.y0+.15,5.2,.28,.085,RGB(81,85,73),M.Concrete,"Utility wall base")
  skin(f,u+offset,y+2.29,5.2,.29,.275,stone,M.Concrete,"Utility lintel band")
  beginGroup(f,"UtilityDoor")
  pocket(f,u,y,1.66,3.60,stone,RGB(51,58,50),false)
  emit(f,"Opaque utility door kickplate",u,y-1.21,.13,1.52,.69,.087,RGB(67,68,59),M.Metal)
  emit(f,"Quiet door pull",u+.62,y-.55,.205,.078,.40,.092,RGB(101,103,86),M.Metal)
  active.group=nil
  emit(f,"Dark blank service vent",u+offset*3.8,y+.64,.067,1.03,.55,.10,RGB(58,64,55),M.Metal)
  for j=0,3 do emit(f,"Small utility grille slat",u+offset*3.8,y+.44+.10*j,.132,1,.027,.038,COLORS.steel,M.Metal) end
  stats.baseGroups+=1;active.row.baseGroups+=1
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
 local terrace
 if typeof(terraceCF)=="CFrame" then
  local hits=RaycastParams.new();hits.FilterType=Enum.RaycastFilterType.Include
  local masses={}
  for _,q in ipairs(plans) do if q.model then masses[#masses+1]=q.model end end
  hits.FilterDescendantsInstances=masses
  local best=-math.huge
  for _,candidate in ipairs(chosen) do
   local p=candidate.p
   for j,b in ipairs(p.volumes) do
    for _,axis in ipairs({"x","z"}) do
     local f=layout(p,b,axis)
     for level=1,math.min(5,math.floor((b.y1-b.y0)/C.floorH)) do
      local y=b.y0+(level-.45)*C.floorH
      local pos=midpoint(f.origin,y)+f.normal*.72
      local delta=pos-terraceCF.Position
      local cam=terraceCF:PointToObjectSpace(pos)
      local depthCam=-cam.Z
      local visible=depthCam>9 and math.abs(cam.X/depthCam)<.83 and math.abs(cam.Y/depthCam)<.58
      local facing=delta.Magnitude>1 and -delta.Unit:Dot(f.normal) or 0
      if f.span>=14 and y>=6 and y+1<b.y1 and visible and facing>.22 and
       not workspace:Raycast(terraceCF.Position,delta.Unit*(math.max(0,delta.Magnitude-.7)),hits) then
       local score=80*facing-1.05*depthCam-40*math.abs(cam.X/depthCam)-12*math.abs(cam.Y/depthCam)
       if score>best then best=score;terrace={p=p,tier=j,axis=axis,y=y} end
      end
     end
    end
   end
  end
  if terrace then stats.terraceBand={lot=("%d:%d"):format(terrace.p.ix,terrace.p.iz),tier=terrace.tier,axis=terrace.axis,y=terrace.y} end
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
    local selectedTerrace=terrace and terrace.p==p and terrace.axis==axis and terrace.tier==tier
    if f.span>=12 and (tier==1 or (tier==2 and candidate.d<=1) or selectedTerrace) then
     local h=b.y1-b.y0
     local baseTier=tier==1
     if baseTier and h>=7.9 then
      local u=(roll(p,faceIndex)%3-1)*1.16
      local kind=(roll(p,faceIndex+4)%4)
      -- Preserve original metadata inputs exactly, even where we replace visual composition.
      tx(f,u,b.y0+2.14)
      local hasSecond=(candidate.d==0 or faceIndex==1) and f.span>21
      local su=u<0 and 5.04 or -5.04
      if hasSecond then tx(f,su,b.y0+2.14) end
      if active.anchorD==0 and (not st or axis==st.side) then
       local shopU=u
       if hasSecond and target and target.outward==f.normal and
        (target.mouth-midpoint(f.origin,b.y0+2.14)-f.along*su-f.normal*.66).Magnitude<.1 then
        shopU=su
       end
       local same=target and target.outward==f.normal and
        (target.mouth-midpoint(f.origin,b.y0+2.14)-f.along*shopU-f.normal*.66).Magnitude<.1
       shopGround(f,b,shopU,stone,trim,shopU<-.65 and 1 or -1,same)
      else
       utilityGround(f,b,u,stone,trim,kind)
      end
     end
     if selectedTerrace then
      for i=-1,1 do
       window(f,i*4.05,terrace.y,2.54,2,stone,roll(p,tier*41+faceIndex*7+math.floor((i+1)/2))*1000)
      end
      emit(f,"Quiet terrace band continuous stone sill",0,terrace.y-1.17,.145,12.3,.115,.15,stone)
     end
     local rowCount=baseTier and (h>10 and 2 or 1) or 1
     for rr=1,rowCount do
      local yy=b.y0+(baseTier and 6.62 or 2.02)+(rr-1)*C.floorH
      if yy+1.18<b.y1 and (not selectedTerrace or math.abs(yy-terrace.y)>2.25) then
       local half=math.min(3,math.floor((f.span-4)/8))
       for bay=-half,half do
        local v=bay*4.05
        local code=roll(p,faceIndex*17+rr*7+tier*11+bay*13)%12
        local middle=math.abs(bay)<1
        local density=baseTier and (rr==1 and (candidate.d<=1 and 8 or 7) or 6) or 5
        if (code<density or middle) and stats.parts<=650-(#chosen-lotIndex)*58-86 then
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
