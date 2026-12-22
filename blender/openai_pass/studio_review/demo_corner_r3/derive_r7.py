from pathlib import Path
p=Path(__file__).parent
s=(p/'RouteR6.server.luau').read_text(encoding='utf-8-sig')
def change(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
change('local doorW=2.90;local dorY=H0+2.19;local dX=11.97','''local doorW=2.90;local dorY=H0+2.19
-- Original A slat plane is 14 - 0.49. Leaf/sidelights slightly streetward of those hidden slats,
-- then set the real external return face ahead of both to retain depth without editing the import.
local oldSlatFront=14-.49
local dX=oldSlatFront+.20
local mouthX=14.61
vb("Supported masonry streetward header",14.26,H1-.06,(A+B)*.5,.70,.19,B-A+.19,brickA,M.Brick)
vb("Sandstone entrance threshold with beveled traffic edge",14.22,floorH-.055,(A+B)*.5,.90,.109,B-A+.10,C(112,103,83),M.Sandstone,true)
for _,z in ipairs({A-.03,B+.03}) do
 vb("Structural sandstone framed frontage return",14.25,(H0+H1)*.5,z,.72,H1-H0,.28,C(97,87,69),M.Sandstone)
end''')
change('if hit and hit.Distance>2.2 and hit.Distance<3.5 then deepest=math.min(deepest,hit.Distance);mouth+=1 end','if hit and hit.Distance>.85 and hit.Distance<2.2 then deepest=math.min(deepest,mouthX-(-hit.Position.X));mouth+=1 end')
change('minDoorRecessFrom15','minDoorRecessFromMouth')
change('local lens=box(detail,"Frosted pale industrial lamp glass",x+.05,y-.14,z,.38,.079,.84,C(219,207,154),M.SmoothPlastic)\nlens.CFrame=CFrame.lookAt(V(x+.05,y-.14,z),V(13.62,1.12,z-.06))\nlocal light=Instance.new("SpotLight",lens)','''local lens=box(detail,"Frosted pale industrial lamp glass",x+.03,y-.14,z,.37,.086,.82,C(217,203,145),M.SmoothPlastic)
local beam=box(detail,"Invisible fixture-contained optical source",x+.10,y-.20,z,.045,.045,.045,C(217,203,145),M.SmoothPlastic)
beam.CFrame=CFrame.lookAt(beam.Position,V(15.03,1.02,z-.06));beam.Transparency=1;beam.CastShadow=false
local light=Instance.new("SpotLight",beam)''')
change('[PHOTO R6 ENGINE]','[PHOTO R7 ENGINE]')
change('[PHOTO R6 ENTRY]','[PHOTO R7 ENTRY]')
(p/'RouteR7.server.luau').write_text(s,encoding='utf-8')
b=(p/'build_place_r6.py').read_text(encoding='utf-8-sig')
b=b.replace("Floorfall_Photo_Corner_R6.rbxlx","Floorfall_Photo_Corner_R7.rbxlx").replace("RouteR6.server.luau","RouteR7.server.luau").replace("[PHOTO R6 PERF]","[PHOTO R7 PERF]").replace("axes[Enum.KeyCode.O]","axes[Enum.KeyCode.H]")
(p/'build_place_r7.py').write_text(b,encoding='utf-8')

