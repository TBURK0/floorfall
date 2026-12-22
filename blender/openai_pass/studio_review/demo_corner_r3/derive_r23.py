from pathlib import Path
p=Path(__file__).resolve().parent
s=(p/'RouteR22.server.luau').read_text(encoding='utf-8-sig')
def ch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
ch('=4.95,11.70,-70.40,-72.80','=8.25,11.70,-70.40,-72.80')
# Existing gate assembly shifts as a unit onto the retained shoulder.
x=s.index('local aw=ab("Weathered ochre')
y=s.index('-- Matching cables',x)
block=s[x:y]
for a,b in [('6.82,','9.94,'),('6.87,','9.99,'),('6.88,','10.00,'),('4.61,9.04','8.58,11.30'),('4.62,.105','2.91,.105'),('4.64,.27','2.93,.27'),('4.63,.047','2.92,.047'),('3.12,4.81','2.94,4.81'),('3.80,5.80','2.40,5.80')]:
 block=block.replace(a,b)
s=s[:x]+block+s[y:]
ch('down("Warm recessed workshop light",4.23,4.74,-55.49,1.23,C(245,213,155),4.2)','''local oldLightZ=-55.49
ab("Physical shop bracket projects out to old curb edge",4.64,4.84,oldLightZ,1.35,.16,.32,C(79,69,53),M.CorrodedMetal)
down("Warm recessed workshop light",5.17,4.74,oldLightZ,1.23,C(245,213,155),4.2)''')
ch('V(5.73,.05,-52.55)','V(5.72,.05,-53.98)')
ch('rake.Angle=63;rake.Range=9;rake.Brightness=3.9','rake.Angle=63;rake.Range=11;rake.Brightness=5.0')
ch('-- Measured points; actual lane still requires an avatar run.','''-- Replace only the curb-top walk finish, not a fake emissive streak. Raised edge catches native practical.
for j=1,5 do
 local zz=-52.01-j*.90
 ab("Worn limestone cap on old west curb near practical",5.61+(j%2)*.073,.192,zz,.175,.021,.86,C(121,111,88),M.Limestone).CastShadow=false
end
-- Measured points; actual lane still requires an avatar run.''')
s=s.replace('PHOTO R22','PHOTO R23')
(p/'RouteR23.server.luau').write_text(s,encoding='utf-8')
b=(p/'build_place_r22.py').read_text(encoding='utf-8-sig').replace('R22','R23').replace('V(6.82,4.55,-69.05)','V(9.94,4.55,-69.05)').replace('V(4.23,4.74,-55.49)','V(5.17,4.74,-55.49)')
(p/'build_place_r23.py').write_text(b,encoding='utf-8')
