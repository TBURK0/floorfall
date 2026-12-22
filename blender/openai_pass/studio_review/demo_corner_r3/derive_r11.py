from pathlib import Path
p=Path(__file__).parent
s=(p/'RouteR10.server.luau').read_text(encoding='utf-8-sig')
def ch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
ch('local first=133\nlocal second=151','local first=111\nlocal second=129')
ch('41,-.656,142.0,178,1.05,18.1','41,-.656,120.0,178,1.05,18.1')
ch('{119,25,26},{171,32,20}','{145,25,26},{174,30,20}')
ch('{80,23,25},{104,21,28},{120,23,23},{170,23,19}','{77,20,25},{100,17,28},{145,26,23},{172,23,19}')
ch('for z=-25,130,5 do','for z=-25,109,5 do')
ch('if z<129 or z>155','if z<107 or z>133')
ch('{131.1,152.9}','{109.1,130.9}')
ch('z>142 and 1.08','z>120 and 1.08')
ch('142.0+rng:NextNumber(-4.8,4.8)' if '142.0+rng:NextNumber(-4.8,4.8)' in s else '141.5+rng:NextNumber(-4.8,4.8)','119.5+rng:NextNumber(-4.8,4.8)')
ch('local sample=V(x,.32,142)','local sample=V(x,.32,120)')
ch('grade("Continuous distant grade crest asphalt",37,31.2,342,459,-.117,15.6,C(97,100,88),M.Asphalt)\ngrade("Left sidewalk rises with distant grade",17.75,7.5,342,459,.018,15.75,C(106,108,96),M.Concrete)\ngrade("Right sidewalk rises with distant grade",55.37,6.14,342,459,.018,15.75,C(106,108,96),M.Concrete)\nbox(geo,"Graded far block continuation",36,15.19,511,68,.81,104,C(98,101,93),M.Asphalt,true)','''local function slope(t) return -.117+13.9*t*t*(3-2*t) end
for i=0,7 do
 local a,b=i/8,(i+1)/8
 local z0,z1=256+a*355,256+b*355
 grade("Continuous distant rolling grade asphalt",37,31.2,z0-.09,z1+.09,slope(a),slope(b),C(84,88,79),M.Asphalt)
 grade("Left sidewalk follows rolling grade",17.75,7.5,z0-.09,z1+.09,slope(a)+.135,slope(b)+.135,C(103,106,95),M.Concrete)
 grade("Right sidewalk follows rolling grade",55.37,6.14,z0-.09,z1+.09,slope(a)+.135,slope(b)+.135,C(103,106,95),M.Concrete)
end
box(geo,"Continuous distant grade block",37,13.377,656,68,.81,90,C(98,101,93),M.Asphalt,true)
box(geo,"Distant building above lowered view horizon",53.4,19.4,639,13.0,12.0,14.0,C(142,147,131),M.Concrete,true)''')
ch('-- A-mesh roof datum','''-- Clear signal silhouette marks the physically connected interruption in the street before the receding blocks.
-- This non-luminous decommissioned installation is supported entirely outside the center roadway.
local mx,mz,my=53.4,109.9,10.72
box(geo,"Concrete traffic mast footing",mx,.16,mz,1.12,.32,1.12,C(101,101,85),M.Concrete,true)
box(geo,"Steel flagpole signal mast fixed to footing",mx,my*.5+.28,mz,.27,my,.27,C(58,61,49),M.Metal,true)
rod(detail,"Mast cantilever transverse to side street",V(mx,my,mz),V(31.2,my,mz),.163,C(67,68,55),M.Metal)
rod(detail,"Above-mast load tie",V(mx,my+1.35,mz),V(32.6,my,mz),.075,C(76,76,61),M.Metal)
box(detail,"Raised mast cap for stay",mx,my+.6,mz,.23,1.50,.23,C(66,67,54),M.Metal)
for _,x in ipairs({33.25,43.7}) do
 box(detail,"Braced signal housing no emission",x,my-.48,mz,.49,.96,.29,C(53,56,43),M.Metal)
 for j=0,2 do
  local y=my-.20-.27*j
  box(detail,"Dirty signal lens no emission",x,y,mz-.165,.191,.175,.053,
    ({C(74,61,43),C(82,72,48),C(61,67,49)})[j+1],M.Glass).CastShadow=false
  box(detail,"Signal lens rain visor",x,y+.08,mz-.20,.227,.062,.137,C(61,62,47),M.Metal)
 end
end
-- A-mesh roof datum''')
ch('C(76,79,69),M.SmoothPlastic)\n  b.Shape','C(55,61,54),M.SmoothPlastic)\n  b.Transparency=.18\n  b.Shape')
ch('b.Reflectance=.18;b.CastShadow=false','b.Reflectance=.093;b.CastShadow=false')
ch('L.ClockTime=14.28;L.Brightness=1.60;L.GeographicLatitude=39;L.GlobalShadows=true','L.ClockTime=14.28;L.Brightness=1.28;L.GeographicLatitude=39;L.GlobalShadows=true')
ch('L.Ambient=C(91,90,83);L.OutdoorAmbient=C(111,114,104)','L.Ambient=C(96,94,86);L.OutdoorAmbient=C(119,120,109)')
ch('L.ShadowSoftness=.52','L.ShadowSoftness=.77')
ch('L.EnvironmentSpecularScale=.48','L.EnvironmentSpecularScale=.37')
s=s.replace('PHOTO R10','PHOTO R11')
(p/'RouteR11.server.luau').write_text(s,encoding='utf-8')
b=(p/'build_place_r10.py').read_text(encoding='utf-8-sig').replace('R10','R11')
(p/'build_place_r11.py').write_text(b,encoding='utf-8')

