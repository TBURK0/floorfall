-- Massing-only review. Original seed/layout, lot count, plot footprint and top heights remain fixed.
local baseline = require(script.Parent.Massing)
local Revised = {}
local function edges(cx,cz,w,d,y0,y1)
 return {l=cx-w*.5,r=cx+w*.5,n=cz-d*.5,s=cz+d*.5,y0=y0,y1=y1}
end
-- Mark each deterministic 2x2 group as compressed or open; never use a screenshot-specific lot.
local function group(ix,iz,seed)
 local ax,az=math.floor(ix/2),math.floor(iz/2)
 local roll=(ax*31+az*73+(seed%997)*11)%20
 return roll,((ix%2)*2+iz%2),(ax+az)%2
end
function Revised.plan(ix,iz,district,C,seed)
 local p=baseline.plan(ix,iz,district,C,seed)
 local roll,pos,turn=group(ix,iz,seed)
 local relief=roll%4==0 or roll%4==1
 local thick=(ix+iz)%2==1
 -- A 30-stud base must stay centered; shorter bases can step coherently behind the
 -- street lines in an open group. Footprints remain identical width/depth.
 local inset=relief and 2 or 0
 p.insetX=math.min(inset,30-p.w)
 p.insetZ=math.min(inset,30-p.d)
 local cx=p.x+p.rx*(C.tile*.5-5-p.insetX-p.w*.5)
 local cz=p.z+p.rz*(C.tile*.5-5-p.insetZ-p.d*.5)
 local h=.6+p.floors*C.floorH
 if p.floors<=2 then
  p.profile=0;p.volumes={edges(cx,cz,p.w,p.d,.6,h)}
  return p
 end
 local podium=math.min(p.floors-1,relief and (turn==0 and 2 or 3) or 4)
 local sx=relief and (thick and 6 or 5) or (thick and 4 or 3)
 local sz=thick and (relief and 5 or 3) or 0
 local podiumTop=.6+podium*C.floorH
 local ux,uz=cx-p.rx*sx*.5,cz-p.rz*sz*.5
 local uw,ud=p.w-sx,p.d-sz
 local podiumBounds=edges(cx,cz,p.w,p.d,.6,podiumTop)
 p.sx,p.sz,p.podium=sx,sz,podium
 -- The group-leading taller wing has a real one/two-floor top shoulder. Every
 -- upper tier bears on the volume below. No decorative roof props/terrace bands.
 local crownSlot=turn==0 and 0 or 3
 local split=(roll%5<=2) and pos==crownSlot and p.floors>=podium+2
 if split then
  local rise=math.min(p.floors-podium-1,p.floors>=8 and 2 or 1)
  local breakY=h-rise*C.floorH
  local trimX=math.min(6,math.floor(uw*.33))
  local trimZ=math.min(5,math.floor(ud*.25))
  local side=turn==0 and -p.rx or p.rx
  p.volumes={
   podiumBounds,
   edges(ux,uz,uw,ud,podiumTop,breakY),
   edges(ux+side*trimX*.5,uz-p.rz*trimZ*.5,uw-trimX,ud-trimZ,breakY,h),
  }
  p.profile=3
 else
  p.volumes={podiumBounds,edges(ux,uz,uw,ud,podiumTop,h)}
  p.profile=sz>0 and 2 or 1
 end
 return p
end
return Revised
