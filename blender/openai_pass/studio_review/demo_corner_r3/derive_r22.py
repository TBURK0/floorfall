from pathlib import Path
p=Path(__file__).resolve().parent
s=(p/'RouteR21.server.luau').read_text(encoding='utf-8-sig')
def ch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
ch('ak("Far threshold wall return kept open around left",-1.8,11.7,-72.8,-70.4,8.8,C(107,90,66),M.Brick)','''-- The tested turn runs from x=5.75 toward x=1.60 at z=-68.50. Reveal that turn,
-- keeping the old leaf and canopy on the retained shoulder and layering real yard beyond.
local farWallMin,farWallMax,farFront,farBack=4.95,11.70,-70.40,-72.80
ak("Far shutter masonry shoulder stops at the actual return",farWallMin,farWallMax,farBack,farFront,8.8,C(106,94,75),M.Concrete)
ab("Stone curb wraps existing turn without crossing its aisle",farWallMin-.09,.035,-71.53,.16,.20,2.25,C(115,108,87),M.Limestone,true)
ab("Old flagstone yard continutes behind the visible turn",3.96,courtY-.375,-73.72,6.9,.75,4.84,C(82,81,67),M.Concrete,true)
ab("Drain joint physically rounds turn shoulder",farWallMin-.22,courtY+.012,-71.39,.36,.023,2.03,C(59,59,50),M.Slate)
ab("Utility return presents a second lit-by-sky plane past turn",3.80,5.80,-77.83,1.20,11.60,4.68,C(103,96,76),M.Concrete,true)
ab("Existing cut leads the eye to a deeper low graded yard",5.91,courtY-.34,-78.82,7.15,.67,7.49,C(86,84,71),M.Asphalt,true)''')
ch('down("Warm recessed workshop light",4.23,4.74,-55.49,1.23,C(241,187,113),4.2)','''down("Warm recessed workshop light",4.23,4.74,-55.49,1.23,C(245,213,155),4.2)
-- Directional reflector shares the same visible frosted lens; no extra visible fixture or ambient lift.
local workshopLens=alley:FindFirstChild("Warm recessed workshop light visible frosted lens")
if workshopLens then
 local aim=Instance.new("Attachment",workshopLens)
 aim.CFrame=workshopLens.CFrame:ToObjectSpace(CFrame.lookAt(workshopLens.Position,V(5.73,.05,-52.55)))
 local rake=Instance.new("SpotLight",aim)
 rake.Name="Focused shop reflector toward right curb";rake.Color=C(245,213,155)
 rake.Face=Enum.NormalId.Front;rake.Angle=63;rake.Range=9;rake.Brightness=3.9;rake.Shadows=true
end''')
ch('band("Low used shop dispatch counter",3.91,1.15,-54.31,.64,.13,1.69,C(102,79,53),M.Wood,true)','''band("Used shop dispatch counter nearer the jamb",4.30,1.15,-54.26,.68,.15,1.82,C(109,88,59),M.Wood,true)
band("Counter front has a real recessed toe",4.37,.66,-54.26,.45,.83,1.69,C(78,69,52),M.Wood,true)
for i=1,2 do
 band("Short interior shelving follows recess",3.70,1.61+i*.52,-53.93,.51,.083,1.52,C(103,86,58),M.Wood)
 for j=1,3 do band("Small stock silhouettes above shelf",3.75+(j%2)*.077,1.77+i*.52,-54.46+j*.30,.158,.24+j*.015,.154,C(94+i*11,83+j*4,58+j*5),M.Metal) end
end''')
s=s.replace('3.89+(i%2)*.13,1.38','4.42+(i%2)*.09,1.38').replace('PHOTO R21','PHOTO R22')
(p/'RouteR22.server.luau').write_text(s,encoding='utf-8')
(p/'build_place_r22.py').write_text((p/'build_place_r21.py').read_text(encoding='utf-8-sig').replace('R21','R22'),encoding='utf-8')
