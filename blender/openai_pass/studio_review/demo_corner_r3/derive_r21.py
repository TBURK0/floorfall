from pathlib import Path
p=Path(__file__).resolve().parent
s=(p/'RouteR20.server.luau').read_text(encoding='utf-8-sig')
a=s.index('ak("Right lower masonry separates street and alley"')
b=s.index('\nab("Right upper cement',a)
s=s[:a]+'''-- Preserve the imported alley shell limits. The pedestrian side is its low-X face.
local face,back,zFar,zNear,H=11.93,16.25,-66.23,-46.42,17.5
local frontage=zNear-zFar
local head=4.98
local rear=face+1.15
local piers={{0,.035},{.243,.264},{.373,.398},{.677,.699},{.965,1}}
local slab=C(99,94,80)
local function bayWall(n,x0,x1,y0,y1,q0,q1,co,mat,solid)
 return ab(n,(x0+x1)/2,(y0+y1)/2,zNear-frontage*(q0+q1)/2,x1-x0,y1-y0,frontage*(q1-q0),co,mat,solid)
end
bayWall("Continuous cast-concrete structural back",rear,back,0,H,0,1,slab,M.Concrete,true)
bayWall("Shared weathered concrete lintel meets actual piers",face,rear,head,H,0,1,slab,M.Concrete,true)
for i,t in ipairs(piers) do
 bayWall("Solid concrete jamb returns into bearing wall",face,rear,0,head,t[1],t[2],i%2==0 and C(108,104,89) or slab,M.Concrete,true)
end
for i=1,#piers-1 do
 local lo,hi=piers[i][2],piers[i+1][1]
 local x=face+({.56,.73,.64,.81})[i]
 local width=(hi-lo)*frontage
 local jamb=.09/frontage
 local finish=i==3 and C(79,76,67) or C(91,87,73)
 bayWall("Recessed bay interior floor stoop",face,rear,0,.075,lo,hi,C(85,81,70),M.Concrete,true)
 bayWall(i==2 and "Closed recessed personnel door" or "Recessed steel roller backing leaf",x,x+.13,.09,head-.13,lo,hi,C(57,57,48),M.Metal,true)
 for _,q in ipairs({lo,hi-jamb}) do
  bayWall("Oxidized roller guide fixed deep in reveal",x-.06,x+.05,.09,head,q,q+jamb,C(69,65,54),M.CorrodedMetal)
 end
 if i==2 then
  bayWall("Personnel lock escutcheon",x-.11,x-.031,2.1,2.37,hi-2*jamb,hi-jamb,C(100,88,68),M.Metal)
 else
  local num=22
  local pitch=(head-.24)/num
  for j=1,num do
   local bot=.10+(j-1)*pitch
   bayWall("Folded shutter slat set back past the concrete jamb",x-.065,x+.012,bot,bot+pitch*.84,lo+jamb,hi-jamb,j%7==0 and finish:Lerp(C(70,61,50),.21) or finish,M.Metal)
  end
  bayWall("Old sill depth edge protects roller toe",face,face+.13,0,.105,lo,hi,C(77,73,60),M.Concrete)
 end
end
for i,q in ipairs({.11,.44,.72,.84}) do
 bayWall("Restricted runoff stain below joint in cast wall",face-.012,face+.008,head+.13,head+.75+i*.4,q,q+.018,C(76,74,61),M.Concrete).Transparency=.38
end
''' + s[b:]
a=s.index('-- Entry-side roller visually')
b=s.index('-- Other wall',a)
s=s[:a]+s[b:]
s=s.replace('down("Pale threshold fixture under cloth",6.88,4.13,-69.76,1.71,C(255,206,137),4.9)','ab("Unlit old threshold lens under cloth",6.88,4.10,-69.76,.27,.066,1.52,C(91,82,66),M.Glass)')
s=s.replace('C(215,172,104),M.Glass','C(121,105,79),M.Glass')
s=s.replace('(.89+j*.05)','(({.74,1.03,.90})[band]+j*.05)')
s=s.replace(' {11.827,-53.73,2.78,5.29,C(97,93,77),M.Concrete},{11.827,-57.47,2.10,5.29,C(94,90,74),M.Concrete},\n {11.834,-60.59,.46,7.62,C(80,77,68),M.Concrete},',' ')
s=s.replace('PHOTO R20','PHOTO R21')
(p/'RouteR21.server.luau').write_text(s,encoding='utf-8')
(p/'build_place_r21.py').write_text((p/'build_place_r20.py').read_text(encoding='utf-8-sig').replace('R20','R21'),encoding='utf-8')
