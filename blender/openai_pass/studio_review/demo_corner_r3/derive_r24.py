from pathlib import Path
p=Path(__file__).resolve().parent
s=(p/'RouteR23.server.luau').read_text(encoding='utf-8-sig')
def ch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
ch('ak("Left entry brick wing",.0,4.42,-51.75,-44.11,10.9,C(112,83,69),M.Brick)','''-- Change the closest right bay in the original wing, not the camera or street width.
local nearFront,nearBack,near0,near1,nearHeight=4.42,0,-51.75,-44.11,10.9
local len=near1-near0
local j0,j1=near1-len*.51,near1-len*.12
ak("Older brick backing remains behind rebuilt service bay",nearBack,nearFront-.62,near0,near1,nearHeight,C(111,89,72),M.Brick)
ak("Between-bay board-formed concrete pier",nearFront-.62,nearFront,near0,j0,nearHeight,C(97,91,76),M.Concrete)
ak("Near entry return advances to existing brick datum",nearFront-.62,nearFront,j1,near1,nearHeight,C(110,98,80),M.Concrete)
ab("Original slab spans a genuinely recessed paneled service bay",nearFront-.31,8.15,(j0+j1)/2,.62,5.50,j1-j0,C(107,99,83),M.Concrete,true)
ab("Low aluminum service liner inboard of new jamb",nearFront-.52,2.57,(j0+j1)/2,.12,4.91,j1-j0-.18,C(83,78,63),M.Metal,true)
for k=1,5 do
 ab("Oxidized zinc folded cladding inside near service recess",nearFront-.439,.34+k*.83,(j0+j1)/2,.069,.76,j1-j0-.20,C(84+k*2,80+k,68+k),k%3==0 and M.CorrodedMetal or M.Metal)
end
ab("Concrete rebuilt threshold and drip edge",nearFront-.25,.24,(j0+j1)/2,.47,.34,j1-j0,C(95,85,69),M.Limestone)
ab("Old exposed shop bressummer between brick and concrete",nearFront-.28,5.37,(j0+j1)/2,.76,.20,j1-j0+.22,C(119,106,85),M.Sandstone)''')
ch('ab("Raised service hatch ribbon for amber awning under daylight",6.85,6.98,-74.27,6.45,.27,1.21,C(151,90,57),M.Fabric)','''-- A layered raised service gallery. Its deck and two back legs meet the existing far wing.
-- Keep the through turn below unobstructed; no new collider below head height in its aperture.
local xg0,xg1,zg0,zg1,yg=3.40,8.10,-79.34,-75.96,8.28
local cx=(xg0+xg1)/2
local zc=(zg0+zg1)/2
local w=xg1-xg0
ab("Service gallery deck joins rear service platform",cx,yg,zc,w+.27,.36,zg1-zg0,C(101,95,77),M.Concrete,true)
ab("Service gallery masonry bulkhead on far end",xg0+.31,yg+2.1,zc,.60,4.2,zg1-zg0,C(97,91,74),M.Brick,true)
ab("Service gallery side return toward masonry pocket",xg1-.34,yg+2.1,zc,.62,4.20,zg1-zg0,C(103,97,80),M.Concrete,true)
ab("Deeper rooms back the glazing, not flat front card",cx,yg+2.2,zg0+.18,w,4.63,.49,C(79,78,65),M.Concrete,true)
ab("Gallery cap shallow fall sits on real rear wall",cx,yg+4.33,zc,w+.37,.28,zg1-zg0+.25,C(115,104,86),M.Concrete,true)
for k=1,3 do
 local xx=xg0+.91+k*.73
 ab("Wide inset dark Gallery window",xx,yg+2.15,zg1-.51,.65,2.12,.089,C(66+k*2,69+k*2,60+k),M.SmoothPlastic)
 ab("Layered Gallery upright reveal",xx+.31,yg+2.13,zg1-.31,.13,2.41,.48,C(98,94,77),M.Concrete)
 ab("Service Gallery canvas drawn across selected pane",xx+.12,yg+2.11,zg1-.448,.23,1.84,.047,C(101,93,71),M.Fabric)
end
ab("Gallery limestone sill sticks past actual glass return",cx,yg+.91,zg1-.11,w-.54,.14,.69,C(113,108,89),M.Limestone)
ab("Gallery dark parapet across its common footing",cx,yg+.32,zg1,w+.17,.57,.34,C(79,79,67),M.Concrete)
beam(alley,"Old gallery structural brace to the return",V(xg0+.15,yg-.16,zg0+.12),V(xg0+.15,yg-.16,zg1),.23,.28,padIron,M.CorrodedMetal)
beam(alley,"Gallery cantilever under far wall stays above lane",V(xg1-.16,yg-.61,zg0+.11),V(xg1-.16,yg-.16,zg1-.12),.19,.19,padIron,M.Metal)
-- Pavement and wall-foot stain continue around the pocket; curb is not painted light.
for j=0,3 do
 ab("Rough concrete walk recedes after the turn",7.37-.22*j,courtY-.074,-72.54-1.10*j,.94,.18,1.08,C(98-j*3,92-j*2,74-j*2),M.Concrete,true)
end''')
s=s.replace('PHOTO R23','PHOTO R24')
(p/'RouteR24.server.luau').write_text(s,encoding='utf-8')
(p/'build_place_r24.py').write_text((p/'build_place_r23.py').read_text(encoding='utf-8-sig').replace('R23','R24'),encoding='utf-8')
