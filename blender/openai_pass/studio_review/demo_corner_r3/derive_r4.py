from pathlib import Path
p=Path(__file__).parent
source=(p/'RouteR3.server.luau').read_text(encoding='utf-8-sig')
def change(a,b):
 global source
 assert source.count(a)==1,a
 source=source.replace(a,b)
change('local brickA=C(104,76,60);local brickB=C(79,73,60)','local brickA=C(124,85,65);local brickB=C(79,69,56)')
change('[5]={M.CorrodedMetal,iron}','[5]={M.Metal,C(63,59,50)}')
change('33,-1.15,47,210,1.4,299','32,-1.17,0,540,1.4,675')
change('37,-.66,42,31.2,1.05,260','37,-.66,0,31.2,1.05,484')
change('for i,s in ipairs({{33,178,21},{51,191,19},{8,178,26},{80,175,29},{31,200,31}}) do\n box(geo,"Distant stepping skyline "..i,s[1],s[3]/2,s[2],14,s[3],15,brickB,M.Brick,true)\nend', '''-- Interlocking distant silhouette: backs both forward and reverse view with lower foreground at junctions.
for i,t in ipairs({{4,201,29,31},{26,212,15,27},{48,222,20,22},{71,218,34,30},{90,211,30,27},
 {0,-164,24,36},{26,-187,18,32},{51,-176,23,28},{71,-181,28,35},{94,-196,21,30},
 {-18,218,19,30},{-21,-181,25,33},{108,217,26,29},{125,-177,31,32}}) do
 local x,z,h,w=table.unpack(t)
 local cc=C(99+i%3*7,102+i%3*5,93+i%3*5)
 box(geo,"Distant office silhouette "..i,x,h/2,z,w,h,12,cc,M.Concrete,true)
 box(geo,"Distant terraced rooftop bulkhead "..i,x+w*.11,h+2.3,z,7,4.6,10,cc,M.Concrete,true)
 for y=5,h-2,5.7 do
  box(detail,"Distant muted inset belt",x,y,z+(z>0 and -6.014 or 6.014),w*.83,.83,.06,C(75,81,73),M.Concrete)
 end
end''')
change('local x,z,y=14.49,-2.4,6.96','local x,z,y=14.65,-2.44,6.26')
change('light.Brightness=1.48;light.Range=12','light.Brightness=2.3;light.Range=12')
change('local a=fx("Atmosphere");a.Density=.39;a.Offset=.07;a.Haze=2;a.Glare=0;a.Color=C(182,188,178);a.Decay=C(131,145,128)','local a=fx("Atmosphere");a.Density=.43;a.Offset=.04;a.Haze=2.55;a.Glare=0;a.Color=C(177,183,169);a.Decay=C(140,152,133)')
change('sky.Cover=.97;sky.Density=.82;sky.Color=C(155,162,147)','sky.Cover=.934;sky.Density=.63;sky.Color=C(157,164,150)')
change('cc.Saturation=-.22;cc.Contrast=.034;cc.TintColor=C(242,242,232)','cc.Saturation=-.29;cc.Contrast=.025;cc.TintColor=C(244,240,228)')
change('L.EnvironmentDiffuseScale=.49;L.EnvironmentSpecularScale=.36','L.EnvironmentDiffuseScale=.56;L.EnvironmentSpecularScale=.30\npcall(function() L.LightingStyle=Enum.LightingStyle.Realistic end)')
change('-- Deep subdued overcast', '''-- Sheltered first-floor walls collect organic growth only at damp ground and old downspout.
for i=1,5 do
 local zx=({-12.93,-1.44,13.08,17.2,26.4})[i]
 local bx=i<4 and 14.04 or 14.85
 for j=1,5 do
  local z0=zx+rng:NextNumber(-.35,.35)
  local rr=rng:NextNumber(.17,.52)
  local pale=rng:NextInteger(41,75)
  rod(detail,"Rooted leaf stalk",V(bx,.019,z0),V(bx+rng:NextNumber(.04,.25),rr,z0+rng:NextNumber(-.23,.23)),.026,C(pale,pale+8,pale-18),M.Grass)
  for k=1,3 do
   local leaf=box(detail,"Sedge leaves in wall joint",bx+rng:NextNumber(.06,.31),rr*.70,z0+rng:NextNumber(-.26,.26),.030,.17,.104,C(pale,pale+9,pale-18),M.Grass)
   leaf.CFrame*=CFrame.Angles(rng:NextNumber(-.6,.6),rng:NextNumber(0,3.14),rng:NextNumber(.4,1.28))
  end
 end
end
-- Deep subdued overcast''')
change('[PHOTO R3 ENGINE]','[PHOTO R4 ENGINE]')
(p/'RouteR4.server.luau').write_text(source,encoding='utf-8')
build=(p/'build_place.py').read_text(encoding='utf-8-sig')
build=build.replace("Floorfall_Photo_Corner_R3.rbxlx","Floorfall_Photo_Corner_R4.rbxlx").replace("RouteR3.server.luau","RouteR4.server.luau").replace("[PHOTO R3 PERF]","[PHOTO R4 PERF]")
build=build.replace("assert '[PHOTO R4 PERF]' in review.text","review.text=review.text.replace('task.defer(setCam,Enum.KeyCode.X)', 'task.delay(1.10,setCam,Enum.KeyCode.X)')\nassert '[PHOTO R4 PERF]' in review.text")
(p/'build_place_r4.py').write_text(build,encoding='utf-8')

