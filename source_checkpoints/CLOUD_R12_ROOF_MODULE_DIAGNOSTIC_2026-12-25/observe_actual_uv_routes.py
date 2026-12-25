"""Read-only/disposable actual UV observations; no project/native/export/render."""
import sys,os,json,hashlib,importlib.util,traceback
from pathlib import Path
import bpy
BASE=Path(__file__).resolve().parent.parent
SRC=BASE/'floorfall_cloud_r12_roof_service_cluster_R1B'/'roof_service_cluster_r1b.py'
PROOF=SRC.parent/'SOURCE_GEOMETRY_RECEIPT.json'
FAIL=BASE/'floorfall_cloud_r12_roof_service_review_R1B'/'actual_20261225T085944_631e7b38-7cd0-4138-abf2-aba036d8c72c.log'
PINS={SRC:'b76a6e1e81c4801c16a838eaac0ccf0ccf51273416f1923f8fb02433296da730',PROOF:'7614e406ee1941fe1e5c44685242023862b54d515cfdfcc67bcefc9943938086',FAIL:'99964cb83b986d75c541ab9e97b84dcec76e6e6d8a17c3c93990628e8e4fcaed'}
def H(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 assert bpy.app.version[:3]==(4,3,2)
 args=sys.argv[sys.argv.index('--')+1:];assert len(args)==2 and args[0]=='--observe-exact-r1b-uv'
 for p,h in PINS.items():assert H(p)==h
 out=Path(args[1]);assert out.is_absolute() and '..'not in out.parts and not os.path.lexists(out) and out.parent.is_dir()
 assert not any(p.is_symlink()for p in [out,*out.parents]);out.mkdir(exist_ok=False)
 spec=importlib.util.spec_from_file_location('roof_r1b',SRC);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
 parts,seats,host=mod.generate();maps=mod.source_maps()
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene
 coll=mod.build_bpy(s,origin=(0.,0.,0.),yaw_radians=0.)
 by={o.name:o for o in coll.objects if o.type=='MESH'};assert set(by)==set(parts)
 names=['Parapet_rear_west_cast','Parapet_rear_mid_repaired_cast','Tank_rolled_cylindrical_shell','Louver_real_angled_slats_0']
 def period(p):return maps['rusty_metal_04']['physical_width_m']if p['role']=='oxide'else maps['scuffed_cement']['physical_width_m']if p['role']=='repair_concrete'else 1.
 def expected_rows(me,p):
  rows=[]
  assert [tuple(q.vertices)for q in me.polygons]==list(p['f'])
  for poly in me.polygons:
   coords,U,V,N=mod.surface_uv(p,poly.index,period(p))
   for li,xy in zip(poly.loop_indices,coords):
    q=me.loops[li]
    rows.append({'index':li,'face_index':poly.index,'vertex_index':q.vertex_index,'vertex_actual':list(me.vertices[q.vertex_index].co),'expected_UV':list(xy),'expected_T':list(U),'expected_B':list(V),'expected_N':list(N)})
  assert [r['index']for r in rows]==list(range(len(me.loops)))
  return rows
 def read_route(layer,attr,rows):
  # Observe both deprecated RNA data.uv and modern layer.uv[].vector independently.
  try:
   vals=[list(layer.data[r['index']].uv)for r in rows]if attr=='legacy_data'else[list(layer.uv[r['index']].vector)for r in rows]
   assert len(vals)==len(rows)
   errors=[max(abs(a-b)for a,b in zip(v,r['expected_UV']))for v,r in zip(vals,rows)]
   return {'values':vals,'max_abs_error':max(errors),'bad_loop_count_gt_2e-6':sum(x>2e-6 for x in errors)}
  except Exception as e:return {'read_exception':repr(e)}
 def snapshots(me,retained,rows):
  fresh=me.uv_layers.get('ScanMetricPBR');assert fresh is not None
  return {'retained_legacy_data':read_route(retained,'legacy_data',rows),'fresh_legacy_data':read_route(fresh,'legacy_data',rows),
          'retained_modern_uv':read_route(retained,'modern_uv',rows),'fresh_modern_uv':read_route(fresh,'modern_uv',rows),
          'fresh_layer_name':fresh.name,'fresh_active_render':fresh.active_render}
 def tangent(me,rows):
  vals=[]
  for r in rows:
   q=me.loops[r['index']];T=list(q.tangent);B=list(q.bitangent)
   vals.append({'T':T,'B':B,'sign':q.bitangent_sign,'min_basis_dot':min(mod.dot(T,r['expected_T']),mod.dot(B,r['expected_B']),mod.dot(mod.cross(T,B),r['expected_N']),q.bitangent_sign)})
  return {'min_basis_dot':min(q['min_basis_dot']for q in vals),'loops':vals}
 def observe_existing(me,p):
  rows=expected_rows(me,p);uv=me.uv_layers.get('ScanMetricPBR');assert uv and uv.active_render
  x={'expected_loops':rows,'after_original_build_before_harness_calc':snapshots(me,uv,rows)}
  me.calc_tangents(uvmap='ScanMetricPBR')
  x['after_harness_calc']=snapshots(me,uv,rows);x['actual_tangent']=tangent(me,rows)
  me.free_tangents()
  x['after_harness_free']=snapshots(me,uv,rows)
  return x
 def observe_fresh_exact_author(p):
  # Exact source mesh creation and per-loop UV assignment copied from R1B build_bpy,
  # without material/scene mutation beyond a disposable unlinked mesh datablock.
  me=bpy.data.meshes.new('Disposable original UV calced observation')
  try:
   me.from_pydata(p['v'],[],p['f']);me.update();assert not me.validate(verbose=False)
   uv=me.uv_layers.new(name='ScanMetricPBR');uv.active_render=True;rows=expected_rows(me,p)
   for poly in me.polygons:
    coords,U,V,N=mod.surface_uv(p,poly.index,period(p))
    for li,xy in zip(poly.loop_indices,coords):uv.data[li].uv=xy
   x={'expected_loops':rows,'after_exact_author_write_before_calc':snapshots(me,uv,rows)}
   me.calc_tangents(uvmap='ScanMetricPBR');x['after_first_calc']=snapshots(me,uv,rows);x['actual_tangent']=tangent(me,rows)
   me.free_tangents();x['after_first_free']=snapshots(me,uv,rows)
   return x
  finally:bpy.data.meshes.remove(me)
 data={'state':'ACTUAL_UV_ROUTE_OBSERVATION_ONLY_NOT_ADMISSION','source_pins':{str(p.relative_to(BASE)):h for p,h in PINS.items()},
       'actual_original_module_build_completed_meshes':len(by),'observations':{}}
 for n in names:
  p=parts[n];data['observations'][n]={'role':p['role'],'existing_exact_module':observe_existing(by[n].data,p),'fresh_exact_author_observation':observe_fresh_exact_author(p)}
 (out/'ACTUAL_UV_OBSERVATION.json').write_text(json.dumps(data,indent=2)+'\n')
 print('ACTUAL_UV_OBSERVATION_COMPLETE',flush=True)
if __name__=='__main__':main()
