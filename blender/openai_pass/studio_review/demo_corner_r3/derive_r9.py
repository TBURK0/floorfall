from pathlib import Path
p=Path(__file__).parent
s=(p/'RouteR8.server.luau').read_text(encoding='utf-8-sig')
def ch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
ch('box(geo,"Hero dry sidewalk",17.75,-.38,51,7.5,.76,170,sidewalk,M.Concrete,true)','''local first=133
local second=151
local function walkSegment(n,x,w,z0,z1)
 box(geo,n,x,-.38,(z0+z1)*.5,w,.76,z1-z0,sidewalk,M.Concrete,true)
end
local function curbSegment(n,x,z0,z1)
 box(geo,n,x,-.083,(z0+z1)*.5,.34,.17,z1-z0,curb,M.Limestone,true)
end
walkSegment("Hero dry sidewalk",17.75,7.5,-34,first)
walkSegment("Far west-bank sidewalk",17.75,7.5,second,245)
walkSegment("Far east-bank sidewalk",55.37,6.14,second,245)
curbSegment("Far west-bank curb",21.46,second,245)
curbSegment("Far east-bank curb",52.48,second,245)''')
ch('box(geo,"Opposing sidewalk",55.37,-.38,39,6.14,.76,172,sidewalk,M.Concrete,true)','walkSegment("Opposing sidewalk",55.37,6.14,-47,first)')
ch('box(geo,"Left curb",21.46,-.083,51,.34,.17,170,curb,M.Limestone,true)','curbSegment("Left curb",21.46,-34,first)')
ch('box(geo,"Right curb",52.48,-.083,39,.31,.17,172,curb,M.Limestone,true)','curbSegment("Right curb",52.48,-47,first)')
ch('{121,32,26},{155,32,20}','{119,25,26},{171,32,20},{208,30,30},{240,28,22},{279,32,27},{321,30,25}')
ch('{129,22,23},{156,23,19}','{120,23,23},{170,23,19},{198,24,25},{229,23,23},{265,34,31},{306,24,24}')
ch('box(geo,"Asphalt spine",37,-.66,0,31.2,1.05,484,C(61,62,56),M.Asphalt,true)','''box(geo,"Asphalt spine",37,-.66,91,31.2,1.05,668,C(61,62,56),M.Asphalt,true)
box(geo,"Real transverse intersection lane",41,-.656,142.0,178,1.05,18.1,C(67,67,59),M.Asphalt,true)
local function angleWalk(n,x,z,sx,sz)
 return box(geo,n,x,-.38,z,sx,.76,sz,sidewalk,M.Concrete,true)
end
for _,s in ipairs({{false,133},{true,151}}) do
 local dz=s[1] and 2.25 or -2.25
 angleWalk("Turned cross-street sidewalk",(-48+14.0)*.5,s[2]+dz,62,4.47)
 angleWalk("Turned cross-street sidewalk",(58.45+124)*.5,s[2]+dz,65.55,4.47)
 box(geo,"Continued curb at side turn",(-48+21.42)*.5,-.083,s[2],69.42,.17,.27,curb,M.Limestone,true)
 box(geo,"Continued curb at side turn",(52.50+124)*.5,-.083,s[2],71.5,.17,.27,curb,M.Limestone,true)
end''')
ch('for i,t in ipairs({{4,201,29,31},{26,212,15,27},{48,222,20,22},{71,218,34,30},{90,211,30,27},\n {0,-164,24,36},{26,-187,18,32},{51,-176,23,28},{71,-181,28,35},{94,-196,21,30},\n {-18,218,19,30},{-21,-181,25,33},{108,217,26,29},{125,-177,31,32}}) do','''for i,t in ipairs({{-16,195,29,31},{-14,242,15,27},{-10,290,25,26},{95,222,34,30},{92,272,30,27},
 {0,-172,24,35},{10,-247,23,31},{72,-180,24,29},{83,-232,28,36},{106,-196,21,30},
 {-29,261,19,28},{-31,-192,25,33},{120,251,26,27},{138,-177,31,31},
 {15,408,21,24},{54,441,24,14},{68,426,26,26},{-7,441,26,21}}) do''')
ch('local cc=C(99+i%3*7,102+i%3*5,93+i%3*5)','local cc=C(114+i%3*7,116+i%3*5,104+i%3*5)')
ch('for z=-25,145,5 do','for z=-25,130,5 do')
ch('for _,x in ipairs({36.77,37.26}) do for z=-33,165,4.8 do\n local len=rng:NextNumber(3.18,4.78)\n box(detail,"Worn centerline",x,-.128,z,.118,.013,len,C(136,123,75),M.Asphalt)\nend end','''for _,x in ipairs({36.77,37.26}) do for z=-33,342,4.8 do
 local len=rng:NextNumber(3.18,4.78)
 if z<129 or z>155 then box(detail,"Worn centerline",x,-.128,z,.118,.013,len,C(149,132,79),M.Asphalt) end
end end
for _,z in ipairs({131.1,152.9}) do
 box(detail,"Old junction stop bar",37,-.122,z,25,.017,.20,C(127,125,105),M.Asphalt).CastShadow=false
 for i=1,10 do
  local tone=rng:NextInteger(91,128)
  box(detail,"Worn crossing paint over asphalt",24.4+i*2.31,-.122,z+(z>142 and 1.08 or -1.08),rng:NextNumber(.36,.71),.016,1.35,
   C(tone,tone-1,tone-10),M.Asphalt).CastShadow=false
 end
end
for i=1,11 do
 local x=25+i*2.31;local z=141.5+rng:NextNumber(-4.8,4.8)
 for j=1,3 do
  local b=box(detail,"Broken pale sky film pooled at drainage flat",x+rng:NextNumber(-.22,.22),-.118,z+rng:NextNumber(-.50,.50),.013,
   rng:NextNumber(.23,.73),rng:NextNumber(.6,1.83),C(91,100,91),M.SmoothPlastic)
  b.Shape=Enum.PartType.Cylinder;b.CFrame*=CFrame.Angles(0,0,math.pi/2);b.Reflectance=.16;b.CastShadow=false
 end
end''')
ch('L.ClockTime=15.7;L.Brightness=1.25;L.GeographicLatitude=47;L.GlobalShadows=true','L.ClockTime=14.28;L.Brightness=1.60;L.GeographicLatitude=39;L.GlobalShadows=true')
ch('a.Density=.43;a.Offset=.04;a.Haze=2.55;a.Glare=0;a.Color=C(177,183,169);a.Decay=C(140,152,133)','a.Density=.49;a.Offset=.10;a.Haze=3.25;a.Glare=0;a.Color=C(190,195,182);a.Decay=C(146,159,137)')
ch('sky.Cover=.934;sky.Density=.63;sky.Color=C(157,164,150)','sky.Cover=.825;sky.Density=.49;sky.Color=C(175,181,170)')
ch('[PHOTO R8 ENGINE]','[PHOTO R9 ENGINE]')
ch('[PHOTO R8 ENTRY]','[PHOTO R9 ENTRY]')
(p/'RouteR9.server.luau').write_text(s,encoding='utf-8')
b=(p/'build_place_r8.py').read_text(encoding='utf-8-sig').replace('R8','R9')
(p/'build_place_r9.py').write_text(b,encoding='utf-8')

