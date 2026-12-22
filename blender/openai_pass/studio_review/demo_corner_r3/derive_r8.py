from pathlib import Path
p=Path(__file__).parent
s=(p/'RouteR7.server.luau').read_text(encoding='utf-8-sig')
def replace(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
replace('[16]={M.Cobblestone,C(59,62,52)}','[16]={M.Asphalt,C(57,59,51)}')
replace('facade(5.4,s[1],s[2],s[3],-1,k+7)','''if k==1 then
  -- Remove the camera-side occluder from the locked left foreground; street wraps the observed corner.
  -- The retained party wall and former loading plot read at eye height without stealing the fire escape.
  facade(-10.8,s[1]-.6,22,16,-1,k+7)
  box(geo,"Set-back former loading apron",-1.2,-.35,s[1],24,.7,23,C(78,78,67),M.Concrete,true)
  box(geo,"Loading wall under two feet",9.9,.43,s[1]+2,.64,.86,14,C(92,83,66),M.Brick,true)
 else facade(5.4,s[1],s[2],s[3],-1,k+7) end''')
replace('box(geo,"Underlying paved district",32,-1.17,0,540,1.4,675','box(geo,"Underlying paved district",32,-1.17,0,1410,1.4,1418')
replace('local function facade(x,z,w,h,bank,k)','''-- A-mesh roof datum is measured from the authored roof slab: top = 32.74, full edge behind parapet.
local roof=32.74
for _,x in ipairs({-10.3,-5.20,-.10,5.00,10.1}) do
 box(detail,"Lapped roofing sheet membrane joint",x,roof+.014,.04,.052,.031,26.34,C(50,50,44),M.Asphalt).CastShadow=false
end
for _,z in ipairs({-6.2,3.8,11.32}) do
 box(detail,"Transverse roof membrane stagger joint",.12,roof+.016,z,26.12,.035,.048,C(67,66,56),M.Asphalt).CastShadow=false
end
box(detail,"Low roof access curb",-.10,roof+.18,4.83,2.21,.36,1.54,C(76,71,56),M.Concrete)
box(detail,"Closed tarred roof hatch",-.10,roof+.405,4.83,2.04,.12,1.39,C(64,65,50),M.Metal)
box(detail,"Hatch hinge supported on access curb",-.99,roof+.48,4.83,.13,.11,1.18,C(78,70,55),M.CorrodedMetal)
for _,z in ipairs({-12.39,10.82}) do
 box(detail,"Recessed roof scupper floor plate",11.82,roof+.023,z,.49,.067,.94,C(53,55,47),M.Metal)
 for j=1,5 do box(detail,"Attached roof scupper grille",11.82,roof+.061,z-.42+j*.14,.49,.047,.032,iron,M.Metal) end
end
for i=1,7 do
 local x=11.45+rng:NextNumber(-.48,.40);local z=-12.33+rng:NextNumber(-.28,.34)
 local p=box(detail,"Still water on roof around scupper",x,roof+.025,z,.015,rng:NextNumber(.39,.95),rng:NextNumber(.61,1.75),C(60,62,53),M.SmoothPlastic)
 p.Shape=Enum.PartType.Cylinder;p.CFrame*=CFrame.Angles(0,0,math.pi/2);p.Reflectance=.06;p.CastShadow=false
end
local function facade(x,z,w,h,bank,k)''')
replace('vb("Existing opaque divided hardwood service leaf",dX+.23,dorY,nearDoor,.19,4.30,doorW,C(70,70,56),M.WoodPlanks,true)','''vb("Existing opaque divided hardwood service leaf",dX+.23,dorY,nearDoor,.19,4.30,doorW,C(78,73,55),M.Wood,true)
for _,z in ipairs({nearDoor-1.31,nearDoor+1.31}) do vb("Quiet edge stile of access leaf",dX+.337,dorY,z,.038,4.15,.11,C(67,65,52),M.Wood) end
vb("Dark lower door panel rail",dX+.339,H0+1.13,nearDoor,.045,.147,2.62,C(69,65,51),M.Wood)''')
replace('opaque and M.WoodPlanks or M.SmoothPlastic','opaque and M.Wood or M.SmoothPlastic')
replace('light.Color=C(246,226,175);light.Brightness=4.1;light.Range=13','light.Color=C(249,226,164);light.Brightness=5.2;light.Range=12')
replace('[PHOTO R7 ENTRY]','[PHOTO R8 ENTRY]')
replace('[PHOTO R7 ENGINE]','[PHOTO R8 ENGINE]')
(p/'RouteR8.server.luau').write_text(s,encoding='utf-8')
b=(p/'build_place_r7.py').read_text(encoding='utf-8-sig')
b=b.replace("Floorfall_Photo_Corner_R7.rbxlx","Floorfall_Photo_Corner_R8.rbxlx").replace("RouteR7.server.luau","RouteR8.server.luau").replace("[PHOTO R7 PERF]","[PHOTO R8 PERF]")
(p/'build_place_r8.py').write_text(b,encoding='utf-8')

