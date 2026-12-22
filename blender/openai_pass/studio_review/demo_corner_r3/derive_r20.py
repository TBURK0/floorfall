from pathlib import Path
p=Path(__file__).resolve().parent
s=(p/'RouteR19.server.luau').read_text(encoding='utf-8-sig')
def ch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
ch('{91,33,11}','{94.1,26.1,9.25}')
ch('65.6,29.17,85.16','65.6,27.04,85.16')
ch('65.58,31.59,85.16','65.58,29.47,85.16')
ch('70.75,31.08,97.23','70.75,29.37,97.23')
ch('walkSegment("Opposing sidewalk",55.37,6.14,-47,first)','''walkSegment("Opposing sidewalk before proper junction mouth",55.37,6.14,-47,57.92)
walkSegment("Opposing sidewalk resumes beyond physical turn",55.37,6.14,72.14,first)''')
ch('curbSegment("Right curb",52.48,-47,first)','''curbSegment("Right curb stops at the turn",52.48,-47,57.72)
curbSegment("Right curb starts again beyond the turn",52.48,72.22,first)''')
ch('-- Plate B | slip from the wider junction spine into an inhabited, narrow service cut.',(p/'PlateTerminalR20.luau').read_text(encoding='utf-8-sig')+'\n-- Plate B | slip from the wider junction spine into an inhabited, narrow service cut.')
ch('-- Road', '-- Road') if s.count('-- Road')==1 else None
ch('ab("Far threshold inset bright glass transom",6.88,4.39,-70.21,2.43,.50,.047,C(215,172,104),M.Glass)','''ab("Far threshold inset bright glass transom",6.88,4.39,-70.21,2.43,.50,.047,C(215,172,104),M.Glass)
ab("Raised service hatch ribbon for amber awning under daylight",6.85,6.98,-74.27,6.45,.27,1.21,C(151,90,57),M.Fabric)
ab("Offset distant stair silhouette steps away beyond door",.21,6.04,-77.05,5.86,12.08,8.12,C(105,92,74),M.Brick,true)
ab("Stair midlanding roof transitions behind light opening",.22,12.16,-77.12,6.06,.22,8.27,C(116,99,76),M.Concrete)
ab("Narrow right alley window in a physical far back band",1.46,8.06,-72.966,1.48,2.30,.106,C(75,74,58),M.Metal)
ab("Stepped far volumes not same roof height",3.54,8.86,-82.93,4.50,17.72,6.43,C(95,89,72),M.Concrete,true)''')
s=s.replace('PHOTO R19','PHOTO R20')
(p/'RouteR20.server.luau').write_text(s,encoding='utf-8')
b=(p/'build_place_r19.py').read_text(encoding='utf-8-sig').replace('R19','R20')
b=b.replace(' V(22.61,-.05,65.0),V(17.78,0,65.0)', ' V(91.0,-.05,66.3),V(70.0,-.05,66.3),V(47.0,-.05,66.0),V(22.61,-.05,65.0),V(17.78,0,65.0)')
(p/'build_place_r20.py').write_text(b,encoding='utf-8')
