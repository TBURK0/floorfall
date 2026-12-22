from pathlib import Path
import ast
p=Path(r'C:\Users\thoma\outside-the-wall\blender\dot_queue_out\bld_hospital_polish\candidate_wardline_authored_frontage_r4_exact')
s=(p/'lod_review.py').read_text()
s=s.replace("assert '--lod-review' in sys.argv","assert '--restored-chairs-review' in sys.argv")
s=s.replace("if '_eq' not in r:continue","if '_eq' not in r or 'wheelchair_01' in o.name:continue",1)
s=s.replace("P/'SEATING_PREFLIGHT.json'","P/'RESTORED_SEATING_PREFLIGHT.json'")
s=s.replace("P/'LOD_PREFLIGHT.json'","P/'RESTORED_LOD_PREFLIGHT.json'")
s=s.replace("P/'lod_review_eevee'","P/'restored_chairs_eevee'")
spot=s.index('\np=P\n')
repair='''\n# Repair only measured source-degenerate faces and UV triangle areas in the reduced donor geometry.
prior=json.loads((P/'LOD_PREFLIGHT.json').read_text());badnames={r[0] for k in ('geo','uvbad') for r in prior[k]}
repaired=[]
for r,o in prod:
 if o.name not in badnames:continue
 deps=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(deps);me=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=deps)
 for mo in list(o.modifiers):o.modifiers.remove(mo)
 o.data=me;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.triangulate(bm,faces=list(bm.faces))
 bad=[f for f in bm.faces if f.calc_area()<5e-11]
 if bad:bmesh.ops.delete(bm,geom=bad,context='FACES')
 count=len(bad);bm.to_mesh(me);bm.free();me.update();me.calc_loop_triangles()
 uv=me.uv_layers.active;assert uv is not None;fix=0
 for t in me.loop_triangles:
  a,b,c=[uv.data[i].uv for i in t.loops]
  if abs((b-a).cross(c-a))>=1e-12 and all(math.isfinite(x) for v in (a,b,c) for x in v):continue
  v0,v1,v2=[me.vertices[i].co for i in t.vertices];u=(v1-v0).normalized();n=(v1-v0).cross(v2-v0).normalized();v=n.cross(u)
  for i,w in zip(t.loops,(v0,v1,v2)):uv.data[i].uv=((w-v0).dot(u)/2,(w-v0).dot(v)/2)
  fix+=1
 repaired.append([o.name,count,fix])
bpy.context.view_layer.update()
(P/'RESTORED_REPAIR_RECEIPT.json').write_text(json.dumps(repaired,indent=2),encoding='utf8')
assert not defects,('measured supports',defects)
'''
s=s[:spot]+repair+s[spot:]
s=s.replace("assert not fails and sum(counts.values())<=500000,('LOD or route gate',len(fails),sum(counts.values()))","assert not fails and not geo and not uvbad and sum(counts.values())<=500000,('LOD route or degenerate gate',len(fails),len(geo),len(uvbad),sum(counts.values()))")
ast.parse(s);f=p/'restored_chairs_review.py';assert not f.exists();f.write_text(s,encoding='utf8')

