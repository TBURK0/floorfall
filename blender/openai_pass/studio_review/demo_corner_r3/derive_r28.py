from pathlib import Path
p=Path(__file__).resolve().parent
s=(p/'RouteR27.server.luau').read_text(encoding='utf-8-sig')
a='upper({"Older reverse service return follows distant west curb", -4.8,19.72,-135.0,-98.4,.09,4,2})'
assert s.count(a)==1
s=s.replace(a,a+'''
-- B sight ray through the alley bend sees the short return at z=-98.4.
-- Replace only the first two story end finishes. A single horizontal pour datum,
-- coincident with the original mezzanine, makes large formwork scale unambiguous.
do
 local x0,x1,z=-4.8,19.72,-98.4
 local seam=.09+5.15
 for _,t in ipairs({{.09,seam-.045,C(105,109,104)},{seam+.045,seam+5.15,C(113,116,109)}}) do
  hp("Continuous large cast finish on far service return",(x0+x1)*.5,(t[1]+t[2])*.5,z+.288,x1-x0,t[2]-t[1],.135,t[3],M.Concrete)
 end
 hp("One deep shadow joint between large concrete pours",(x0+x1)*.5,seam,z+.235,x1-x0,.068,.062,C(74,80,75),M.Concrete)
end
''')
s=s.replace('PHOTO R27','PHOTO R28')
(p/'RouteR28.server.luau').write_text(s,encoding='utf-8')
b=(p/'build_place_r27.py').read_text(encoding='utf-8-sig').replace('R27','R28')
b=b.replace('for _,m in ipairs(marks) do','''for _,v in ipairs({.44,.47,.50}) do
   local ray=d:ViewportPointToRay(d.ViewportSize.X*.465,d.ViewportSize.Y*v)
   local hit=W:Raycast(ray.Origin,ray.Direction*300)
   if hit then print(("[PHOTO R28 BAND] v%.2f %s %s"):format(v,hit.Instance:GetFullName(),tostring(hit.Position))) end
 end
 for _,m in ipairs(marks) do''')
(p/'build_place_r28.py').write_text(b,encoding='utf-8')
