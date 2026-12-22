from pathlib import Path
p=Path(__file__).resolve().parent
s=(p/'RouteR17.server.luau').read_text(encoding='utf-8-sig')
def ch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
ch('77.0-40*','41.4+20*')
ch('-240*t*(1-t)','120*t*(1-t)')
# Move center pier visibly behind the east curb along the raised near pier lot.
ch('{.015,.591,.96}','{.015,.577,.96}')
ch('49.6+k*.75' if '49.6+k*.75' in s else '16.0+k*.75','89.95+k*.95')
ch('box(detail,"Flaked pavement stripes span true east turn",55.83,-.114,z,2.30,.010,.51+(i%3)*.08,C(114,109,94),M.Asphalt)','box(detail,"Flaked pavement stripes span true east turn",55.83,-.100,z,2.30,.015,.51+(i%3)*.08,C(145,139,113),M.Asphalt)')
ch('local z=59.15+i*1.95','local z=59.15+i*1.95')
ch('for i=0,7 do\n local x=23+i*3.55','''for i=0,9 do
 local x=24.5+i*2.66
 local lean=(i%3-.8)*.043
 for _,z in ipairs({61.14,90.0}) do
  if i~=7 or z>=90 then
   local t=box(detail,"Split walk stripe gives depth to actual crossing",x,-.112,z+lean,.78,.012,1.81,C(148-i%4*5,140-i%3*3,118-i%2*6),M.Asphalt)
   t.CastShadow=false
  end
 end
end
for i=0,7 do
 local x=23+i*3.55''')
ch('-- Matching cables share true bolted wall landing brackets on each depth band.','''-- Matching cables share true bolted wall landing brackets on each depth band.''')
ch('-- Measured points; actual lane still requires an avatar run.',(p/'PlateFinishR18.luau').read_text(encoding='utf-8-sig')+'\n-- Measured points; actual lane still requires an avatar run.')
ch('L.ClockTime=16.92;L.Brightness=1.16','L.ClockTime=15.08;L.Brightness=1.68')
ch('L.Ambient=C(79,81,74);L.OutdoorAmbient=C(93,98,90);L.ExposureCompensation=.03','L.Ambient=C(70,71,64);L.OutdoorAmbient=C(118,116,103);L.ExposureCompensation=.17')
ch('a.Density=.49;a.Offset=.10;a.Haze=3.25','a.Density=.39;a.Offset=.13;a.Haze=2.6')
ch('sky.Cover=.825;sky.Density=.49','sky.Cover=.78;sky.Density=.44')
# Rail bridge endpoints need buildable landing structures, not a floating slice or dark band.
ch('-- East-facing true turn off the primary feed.', '''-- Big low roofs under the left rail and asymmetric inhabited additions at the right.
ak_unused=nil
hp("Riveted rail-side signal hut landed on layered left roof",65.6,33.1,85.16,8.55,4.55,7.15,C(116,93,74),M.Brick,true)
hp("Roof signal hut deep cap",65.58,35.42,85.16,9.15,.22,7.58,C(89,81,62),M.Slate)
hp("Aged platform annex in stepped grounded left roof",70.75,35.04,97.23,6.61,8.20,8.52,C(101,94,75),M.Concrete,true)
hp("Cutback rail-side shelter on south facing lot",66.52,6.43,48.59,12.8,12.87,7.96,C(104,85,66),M.Brick,true)
hp("Transfer pier stepped roof toe around load support",57.82,3.11,53.41,5.44,6.22,5.64,C(100,94,78),M.Concrete,true)
-- East-facing true turn off the primary feed.'''.replace('ak_unused=nil\n',''))
s=s.replace('PHOTO R17','PHOTO R18')
(p/'RouteR18.server.luau').write_text(s,encoding='utf-8')
b=(p/'build_place_r17.py').read_text(encoding='utf-8-sig').replace('R17','R18')
b=b.replace('V(48.7,68.2,-17.3),V(32.7,4.7,47.8),48','V(39.744,55.183,119.23),V(25.404,8.885,75.919),49.50').replace('V(8.38,5.05,-44.45),V(8.01,2.49,-69.88),55','V(8.19,4.32,-44.45),V(8.42,5.14,-69.88),57')
b=b.replace('89.9,18.5,36.70','75.0,18.5,61.5').replace('51.6,18.48,58.89','51.6,18.48,52.16').replace('15.94,18.48,77.30','15.94,18.48,40.80').replace('37.5,-.105,17.3','37.5,-.105,92').replace('56,-.102,65.2','51,-.102,61')
b=b.replace('if key.KeyCode==Enum.KeyCode.O then plate();return end','if key.KeyCode==Enum.KeyCode.U or key.KeyCode==Enum.KeyCode.B then setCam(key.KeyCode);task.delay(.30,plate);return end')
(p/'build_place_r18.py').write_text(b,encoding='utf-8')
