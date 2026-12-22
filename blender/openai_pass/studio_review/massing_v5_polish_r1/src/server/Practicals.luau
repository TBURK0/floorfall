-- V3 practical sources only. Do not modify any approved facade, structural or road instance.
local Practicals={}
local V=Vector3.new
local RGB=Color3.fromRGB
local Y=V(0,1,0)
local IRON=RGB(63,57,48)
local CYAN_CASE=RGB(53,66,62)
local AMBER=RGB(255,185,99)
local COOL=RGB(126,183,172)

local function flat(v) return V(v.X,0,v.Z) end
local function raw(v) return {v.X,v.Y,v.Z} end
local function footprintFace(p,b,side)
 local s=side=="x" and p.rx or p.rz
 local n=side=="x" and V(s,0,0) or V(0,0,s)
 local o=side=="x" and V(s>0 and b.r or b.l,b.y0,(b.n+b.s)/2) or V((b.l+b.r)/2,b.y0,s>0 and b.s or b.n)
 return o,n,Y:Cross(n),side=="x" and b.s-b.n or b.r-b.l
end

function Practicals.build(root,plans,st,C,facadeRoot,shop)
 local folder=Instance.new("Folder");folder.Name="V3 Attached Practicals"
 local stats={parts=0,surfaces=0,housings=0,lights=0,neon=0,blocked=0,trace={},overages=0}
 local anchorFolder
 if facadeRoot and shop then
  local ix,iz=string.match(shop.lot,"^(%-?%d+):(%-?%d+)$")
  if ix then anchorFolder=facadeRoot:FindFirstChild(("Facade [%s,%s]"):format(ix,iz)) end
 end
 local function part(name,cf,size,color,mat,job)
  local p=Instance.new("Part")
  p.Name=name;p.Size=size;p.CFrame=cf;p.Anchored=true
  p.CanCollide=false;p.CanTouch=false;p.CanQuery=false;p.CastShadow=false
  p.Material=mat;p.Color=color;p.TopSurface=Enum.SurfaceType.Smooth;p.BottomSurface=Enum.SurfaceType.Smooth
  p.Parent=folder;p:SetAttribute("FixtureRole",job)
  stats.parts+=1;stats.surfaces+=1
  if job=="housing" then stats.housings+=1 end
  if mat==Enum.Material.Neon then stats.neon+=1 end
  if p.CanCollide or p.CanTouch or p.CanQuery then stats.blocked+=1 end
  return p
 end
 local function light(name,host,cls,color,brightness,range,angle,shadows)
  local l=Instance.new(cls)
  l.Name=name;l.Color=color;l.Brightness=brightness;l.Range=range;l.Shadows=shadows
  if cls=="SpotLight" then l.Face=Enum.NormalId.Front;l.Angle=angle end
  l.Parent=host;stats.lights+=1
  return l
 end
 local function fixture(role,support,n,castTo,color,case,width,br,range,angle,neon,ambient)
  local x=Y:Cross(n)
  local bracketCenter=support+n*.062
  local hoodCenter=support+n*.21+Y*.025
  local bulb=support+n*.36-Y*.055
  local face=CFrame.fromMatrix(bracketCenter,x,Y,n)
  part(role.." mounting flange",face,V(width*.70,.29,.138),case,Enum.Material.Metal,"housing")
  part(role.." rain hood",CFrame.fromMatrix(hoodCenter,x,Y,n),V(width,.165,.31),case,Enum.Material.Metal,"housing")
  local lens=part(role.." recessed lens",CFrame.lookAt(bulb,castTo),V(width*.72,.10,.052),color,
   neon and Enum.Material.Neon or Enum.Material.SmoothPlastic,"lens")
  light(role.." directional downwash",lens,"SpotLight",color,br,range,angle,true)
  if ambient>0 then light(role.." local filament bounce",lens,"PointLight",color,ambient,range*.54,0,false) end
  return bulb
 end
 local function record(role,support,bulb,n,hit,lot,name)
  local item={role=role,support=raw(support),bulb=raw(bulb),normal=raw(n),aim=raw(hit),lot=lot,source=name}
  stats.trace[#stats.trace+1]=item
  folder:SetAttribute(role.."Support",support)
  folder:SetAttribute(role.."Fixture",bulb)
  folder:SetAttribute(role.."Aim",hit)
  folder:SetAttribute(role.."Source",name)
  folder:SetAttribute(role.."Lot",lot)
 end
 if shop and anchorFolder then
  local n=shop.outward
  local best,bestCost
  for _,q in ipairs(anchorFolder:GetDescendants()) do
   if q:IsA("BasePart") and (q.Name=="Continuous connected shop lintel" or q.Name=="Transom lintel") then
    local offset=q.Position-shop.mouth
    local cost=flat(offset).Magnitude+(q.Name=="Continuous connected shop lintel" and 0 or 16)
    if flat(offset).Magnitude<9 and offset.Y>1.0 and offset.Y<4.1 and math.abs(offset:Dot(n))<.9 and
     q.CFrame.ZVector:Dot(n)>.9 and (not bestCost or cost<bestCost) then
     best,bestCost=q,cost
    end
   end
  end
  if best then
   -- Project the current hero shutter bay onto the actual installed fascia face.
   local along=best.CFrame.XVector
   local trim=math.clamp((shop.mouth-best.Position):Dot(along),-best.Size.X*.38,best.Size.X*.38)
   local support=best.Position+along*trim+n*(best.Size.Z*.5)
   local castTo=V(support.X,shop.mouth.Y-.70,support.Z)+n*.70
   local bulb=fixture("Warm",support,n,castTo,AMBER,IRON,1.06,4.75,15.5,104,true,1.0)
   record("Warm",support,bulb,n,castTo,shop.lot,best.Name)
  else stats.warmMissing="No attached hero lintel on selected shop face" end
 else stats.warmMissing="No selected facade or shop" end

 if shop and st and st.p then
  local center=st.axis
  local axis=st.side
  local eye=st.eye
  local sideUnit=axis=="x" and V(1,0,0) or V(0,0,1)
  local streetDir=axis=="x" and V(0,0,st.sign) or V(st.sign,0,0)
  local best,bestScore
  local shopAxis=shop.mouth:Dot(sideUnit)
  for _,p in ipairs(plans) do
   local b=p.volumes[1]
   if b and p.model and p.ix~=nil and p.iz~=nil then
    local o,n,a,span=footprintFace(p,b,axis)
    local section=o:Dot(sideUnit)
    local roadSide=(center-section)*n:Dot(sideUnit)
    local depth=(o-eye):Dot(streetDir)
    local across=(section-center)*(shopAxis-center)<0
    local nearBank=roadSide>=3 and roadSide<=C.tile*.72
    local valid=(o-shop.mouth).Magnitude<C.tile*2.2 and depth>6 and depth<C.tile*2.9 and b.y1-b.y0>4.8 and nearBank
    if valid then
     local at=o+streetDir*span*.20
     local p3=V(at.X,b.y0+3.65,at.Z)
     local into=workspace:Raycast(p3+n*.53,-n*1.12,(function()
      local r=RaycastParams.new();r.FilterType=Enum.RaycastFilterType.Include;r.FilterDescendantsInstances={p.model};return r
     end)())
     if into and into.Normal:Dot(n)>.97 then
      local score=(across and 40 or 0)-math.abs(depth-C.tile*.85)*.70
         -math.abs(roadSide-C.tile*.57)*.31
      if not bestScore or score>bestScore then
       bestScore=score;best={pos=into.Position,n=n,along=a,lot=("%d:%d"):format(p.ix,p.iz),part=into.Instance}
      end
     end
    end
   end
  end
  if best then
   local castTo=best.pos+best.n*.46-Y*2.86+streetDir*.35
   local bulb=fixture("Cool",best.pos,best.n,castTo,COOL,CYAN_CASE,.88,2.75,13.6,101,false,.43)
   record("Cool",best.pos,bulb,best.n,castTo,best.lot,best.part.Name)
  else stats.coolMissing="No ray-verified existing low mass in the canonical street lane" end
 else stats.coolMissing="No canonical street/shop target" end
 stats.overages=(stats.lights>8 and 1 or 0)+(stats.surfaces>10 and 1 or 0)+(stats.housings>6 and 1 or 0)
  +(stats.neon>2 and 1 or 0)+(stats.blocked>0 and 1 or 0)
 folder:SetAttribute("Lights",stats.lights);folder:SetAttribute("Surfaces",stats.surfaces)
 folder:SetAttribute("Housings",stats.housings);folder:SetAttribute("Neon",stats.neon)
 if root then folder.Parent=root end
 return folder,stats
end
return Practicals
