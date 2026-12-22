from pathlib import Path
import ast
p=Path(r'C:\Users\thoma\outside-the-wall\blender\dot_queue_out\bld_hospital_polish\candidate_wardline_authored_frontage_r4_exact')
s=(p/'restored_chairs_review.py').read_text()
s=s.replace('--restored-chairs-review','--zero-face-review')
s=s.replace("P/'RESTORED_SEATING_PREFLIGHT.json'","P/'ZERO_FACE_SEATING_PREFLIGHT.json'")
s=s.replace("P/'RESTORED_LOD_PREFLIGHT.json'","P/'ZERO_FACE_LOD_PREFLIGHT.json'")
s=s.replace("P/'RESTORED_REPAIR_RECEIPT.json'","P/'ZERO_FACE_REPAIR_RECEIPT.json'")
s=s.replace("P/'restored_chairs_eevee'","P/'zero_face_eevee'")
s=s.replace(" bad=[f for f in bm.faces if f.calc_area()<5e-11]",""" def world_cross(f):
  a,b,c=[o.matrix_world@v.co for v in f.verts]
  return (b-a).cross(c-a).length
 bad=[f for f in bm.faces if f.calc_area()<5e-11]
 if o.name=='s_r4_growth_eq116_nettle_plant.002':
  # Match demonstrated world-coordinate check precisely, only one actual degenerate.
  bad=[f for f in bm.faces if world_cross(f)<1e-10]
  assert len(bad)==1,(o.name,'exact single measured world-degenerate face required',len(bad))
  assert all(world_cross(f)<1e-10 for f in bad)
  print('EXACT_DEGENERATE_WORLD_CROSS',world_cross(bad[0]),[list(o.matrix_world@v.co) for v in bad[0].verts],flush=True)""")
assert 'EXACT_DEGENERATE_WORLD_CROSS' in s
ast.parse(s);f=p/'zero_face_review.py';assert not f.exists();f.write_text(s,encoding='utf8')

