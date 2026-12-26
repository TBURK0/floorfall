"""Exact E2H saved-copy additive macro first actual diagnostic, source staging only until explicit guarded launch.
No old object/scene/material edits, no native or art claim.
"""
from pathlib import Path
import hashlib,json,os,stat,struct as _png_struct,zlib,ast,time,importlib.util,runpy,sys
import numpy as np
R=Path(__file__).absolute().parent; BASE=R.parent
GROUP=BASE/'floorfall_cloud_r12_macro_megablock_source'
H=BASE/'floorfall_cloud_r12_facade_E2H_R1B';E=BASE/'floorfall_cloud_r12_facade_E2F';G=BASE/'floorfall_cloud_r12_facade_E2G'
def sha(q):
 with Path(q).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def plain(q):
 q=Path(q);assert q.resolve(strict=True)==q and stat.S_ISREG(os.lstat(q).st_mode)and not q.is_symlink(),q
 return q
def verify(q,row):
 q=plain(q);assert sha(q)==row['sha256'] and q.stat().st_size==row['bytes'],q;return q
def read(q):return json.loads(plain(q).read_text())
def write(n,d):
 p=R/n;assert not os.path.lexists(p)
 with p.open('x')as f:json.dump(d,f,indent=2);f.flush();os.fsync(f.fileno())
PLAN=read(R/'SOURCE_PLAN.json');assert PLAN['state']=='SOURCE_ONLY_E3_EXACT_E2H_COPY_ADDITIVE_MACRO_NOT_LAUNCHED'
assert R.resolve(strict=True)==R and all(stat.S_ISDIR(os.lstat(p).st_mode)and not p.is_symlink()for p in (R,*R.parents))
for n,row in PLAN['inputs'].items():verify(BASE/n,row)
assert os.environ.get('FLOORFALL_E3_LOG')==str(R/'render_actual.log');plain(R/'render_actual.log')
for n in PLAN['planned_outputs']+['facade_r12E3_macro.blend1','facade_r12E3_macro.blend2','facade_r12E3_macro.blend@']:assert not os.path.lexists(R/n),n
input_=verify(R/'E2H_INPUT.blend',PLAN['inputs']['floorfall_cloud_r12_facade_E2H_R1B/facade_r12E2H.blend'])
# Source proof independent exact pins and peer reviewed geometry.
def import_from(n,p):
 spec=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
sys.dont_write_bytecode=True
GM=import_from('actual_macro_grouped_r4',GROUP/'grouped_macro_mesh_r4.py')
proof=read(GROUP/'GROUPED_PREFLIGHT_R4.json')
assert proof['source_sha256']==sha(GROUP/'grouped_macro_mesh_r4.py') and proof['state']=='SOURCE_GROUPING_CLEAR_NOT_ACTUAL_NOT_ART_NOT_NATIVE'
assert proof['all_generic_curves_procedural_distinct_emission_role_count']==158 and proof['max_triangles_per_chunk']<=16992
assert proof['unique_physical_part_graph']['legacy_ambiguous_label_refs_resolved_by_physical_overlap']==1856
assert proof['separate_exact_signature_graph']['positive_world_F32_seats']==142
source=read(GROUP/'SOURCE_PREFLIGHT_R2.json');assert source['state']=='SOURCE_CLEAR_SCOPED_ADDITIVE_MACRO_NOT_NATIVE_NOT_ART' and source['combined_F32_coplanar_count']==0
matmod=import_from('actual_macro_material_source',BASE/PLAN['material_adapter'])
import bpy
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
assert bpy.app.version==(4,3,2) and Path(bpy.data.filepath)==input_
s=bpy.context.scene;bpy.context.view_layer.update()
def exact(n):
 o=s.objects.get(n);assert o is not None and o.name==n,n;return o
def approx(a,b,t=2e-6):assert abs(a-b)<=t,(a,b)
def vals(a,b,t=2e-6):
 assert len(a)==len(b),(a,b)
 for x,y in zip(a,b):approx(x,y,t)
# Independently replay precise prior E2H digest function against retained original E2F scene subset.
# Extract only definitions from pinned source: no prior builder execution or mutation.
prior_tree=ast.parse((H/'retrofit_exact.py').read_text());needed={'vec','mat4','camera_state','val','node_graph','digest','material_state','obj_digest'}
nodes=[q for q in prior_tree.body if isinstance(q,ast.FunctionDef)and q.name in needed]
assert {q.name for q in nodes}==needed
exec(compile(ast.Module(body=nodes,type_ignores=[]),str(H/'retrofit_exact.py'),'exec'),globals())
prior=read(H/'PREFLIGHT_ACTUAL.json');final=read(H/'ACTUAL_E2H_RECEIPT.json');scan=read(E/'SCAN_BINDING_RECEIPT.json');wet=read(E/'WET_BINDING_RECEIPT.json')
assert final['actual_preflight_sha256']==sha(H/'PREFLIGHT_ACTUAL.json')and final['actual_editable_sha256']==sha(input_)
assert prior['input_sha256']==sha(E/'facade_r12E2F.blend') and prior['E2G_final_sha256']==sha(G/'ACTUAL_EXPLORATORY_RECEIPT.json')
old_removed=set(prior['actual_removed_exact_names']);assert len(old_removed)==36 and all(n.startswith('G_shop_')for n in old_removed)
newh={q['name']for q in prior['actual_closed_meshes']};assert len(newh)==prior['new_count']
newhcam={o.name for o in s.objects if o.type=='CAMERA'and o.name.startswith('E2H ')};assert len(newhcam)==2
assert not old_removed&set(o.name for o in s.objects) and newh<=set(o.name for o in s.objects)
retained={o.name:obj_digest(o)for o in s.objects if o.name not in newh|newhcam}
assert digest(retained)==prior['actual_existing_object_digests_sha256'],('E2H original retained geometry/relation snapshot mismatch',digest(retained),prior['actual_existing_object_digests_sha256'])
# Raw expected original E2F scan roles and all surviving exact named assignments remain intact.
removed_scans=set(prior['actual_removed_prior_scan_names']);retained_scans=0
for name,row in scan['actual_mesh_assignments'].items():
 if name=='Asphalt continuous east' or name in removed_scans:
  assert name not in s.objects;continue
 o=exact(name);assert o.type=='MESH' and len(o.data.polygons)==row['base_faces']and o.data.materials[0].name==row['new_role'] and o.data.uv_layers.get('ScanMetricPBR').active_render
 retained_scans+=1
assert retained_scans==prior['actual_retained_prior_scan_count']==1209
actual_old_role_file_receipts={}
for label,roles in prior['actual_scan_source_roles_retained'].items():
 expected_raw=scan['actual_roles'][label]['actual_file_roles'];assert roles=={k:v['sha256']for k,v in expected_raw.items()}
 m=bpy.data.materials.get(label);assert m is not None and m.name==label
 tex=[q for q in m.node_tree.nodes if q.type=='TEX_IMAGE'];assert len(tex)==len(expected_raw)
 seen={}
 for t in tex:
  im=t.image;q=Path(bpy.path.abspath(im.filepath)).resolve(strict=True)
  matches=[k for k,v in expected_raw.items()if q==(E/v['source_path']).resolve(strict=True)];assert len(matches)==1 and matches[0] not in seen
  k=matches[0];v=expected_raw[k];assert sha(q)==v['sha256'] and q.stat().st_size==v['bytes'] and list(im.size)==[2048,2048] and im.colorspace_settings.name==v['actual_colorspace']
  seen[k]={'sha256':v['sha256'],'bytes':v['bytes'],'dimensions':list(im.size),'colorspace':im.colorspace_settings.name,'exact_expected_path':True}
 assert set(seen)==set(expected_raw);actual_old_role_file_receipts[label]=seen
ivy=read(E/'IVY_BINDING_RECEIPT.json');ivm=[m for m in bpy.data.materials if m.name.startswith('R12_IVY_EXACT_CC0_LEAF_SEPARATE_OPACITY')];assert len(ivm)==3
for m in ivm:
 seen={}
 for k,row in ivy['exact_original_source_roles'].items():
  im=m.node_tree.nodes['Exact source '+k].image;q=Path(bpy.path.abspath(im.filepath)).resolve(strict=True)
  assert q==(E/row['relative_source_path']).resolve(strict=True) and sha(q)==row['sha256']and q.stat().st_size==row['bytes'] and list(im.size)==[2048,2048]and im.colorspace_settings.name==row['colorspace']
  seen[k]={'sha256':row['sha256'],'bytes':row['bytes'],'dimensions':list(im.size),'colorspace':im.colorspace_settings.name,'exact_expected_path':True}
 actual_old_role_file_receipts[m.name]=seen
# Existing original material graph replay. E2H local weather clones have explicit names, all prior E2F originals retained.
before_old_materials={m.name:digest(material_state(m))for m in bpy.data.materials if not m.name.startswith('E2H local ')}
assert digest(before_old_materials)==prior['actual_existing_material_digests_sha256'],('E2H prior original material snapshot mismatch',digest(before_old_materials),prior['actual_existing_material_digests_sha256'])
assert digest({'name':s.world.name,'graph':node_graph(s.world.node_tree)})==prior['actual_world_digest']
street=exact('Street eye');roof=exact('Actual rooftop macro silhouette');old_macro=exact('Actual secondary court full macro')
assert camera_state(street)==prior['actual_fixed_camera'] and s.camera==street
for o,eye,target,lens in [(street,(-6.85,-3.30,1.67),(2.38,-.20,3.09),27),(roof,(-30.,-48.,44.),(14.,-1.,8.),28),(old_macro,(-38.,-60.,50.),(18.,-5.,8.),28)]:
 vals(o.location,eye);approx(o.data.lens,lens);approx(o.data.clip_end,150)
 assert (o.matrix_world.to_quaternion()@Vector((0,0,-1))).dot((Vector(target)-o.location).normalized())>.999999
assert (s.render.engine,s.cycles.device,s.cycles.samples,s.cycles.use_denoising,s.cycles.max_bounces,s.cycles.diffuse_bounces,s.cycles.seed,s.cycles.use_animated_seed)==('CYCLES','CPU',40,False,8,4,0,False)
assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage,s.render.image_settings.file_format,s.render.image_settings.color_mode,s.render.image_settings.color_depth,s.render.threads_mode,s.render.threads)==(1920,1080,100,'PNG','RGB','8','FIXED',4)
assert s.view_settings.view_transform=='AgX'and s.view_settings.look=='AgX - Medium High Contrast';approx(s.view_settings.exposure,.58)
assert set(o.name for o in s.objects if o.type=='LIGHT')==set(prior['actual_light_names_unchanged'])
assert not exact(wet['actual_closed_water']).hide_render and exact(wet['actual_replacement_road']).data.materials[0].node_tree.nodes['D4E_R3_local_moisture_condition'].outputs[0].default_value==1.
# Exact roof anchors and actual previous R3 plates, including specialized signatures, measured at readback.
external={**proof['unique_physical_part_graph']['actual_prior_host_external_ids'],**proof['separate_exact_signature_graph']['prior_host_external_ids']}
ha={}
def bounds_world(o,evaluated=False):
 ob=o.evaluated_get(bpy.context.evaluated_depsgraph_get())if evaluated else o
 v=np.asarray([tuple(ob.matrix_world@p.co)for p in ob.data.vertices],dtype=float)
 return [v.min(0).tolist(),v.max(0).tolist()]
for pid,row in external.items():
 o=exact(row['exact_actual_existing_object_name']);assert o.type=='MESH'
 actual=bounds_world(o)
 for x,y in zip(actual,row['expected_base_bounds_m']):vals(x,y,2e-5)
 ev=bounds_world(o,True)
 for x,y in zip(ev,row['expected_base_bounds_m']):vals(x,y,2e-5)
 ha[pid]={'actual_object':o.name,'base_bounds_m':actual,'evaluated_bounds_m':ev}
# Actual old site exact world bearing retained; no overlapping new support slab below old.
bearing=exact('Continuous exploratory site bearing');assert bearing.type=='MESH'
for x,y in zip(bounds_world(bearing),[[-25.,-25.,-.42],[71.,25.,-.25]]):vals(x,y,2e-5)
# Preserve initial full E2H scene + material + world snapshots, including new shutters now canonical base.
before_obj={o.name:obj_digest(o)for o in s.objects};before_mat={m.name:digest(material_state(m))for m in bpy.data.materials}
before_world=digest({'name':s.world.name,'graph':node_graph(s.world.node_tree)})
def trace(pr):
 p=Vector(pr['from']);d=Vector(pr['direction']);dist=pr['distance']
 hit,x,nrm,i,o,mat=s.ray_cast(bpy.context.evaluated_depsgraph_get(),p,d,distance=dist)
 return {'label':pr['label'],'from':pr['from'],'direction':pr['direction'],'distance':dist,'hit':bool(hit),'object':o.name if hit else None,'point':vec(x)if hit else None}
def compare_route(a,b):
 assert len(a)==len(b)==28
 for x,y in zip(a,b):
  for k in ('label','hit','object'):assert x[k]==y[k],(x,y)
  if x['hit']:vals(x['point'],y['point'],2e-5)
before_route=[trace(q)for q in prior['actual_unchanged_28_route_trace']];compare_route(before_route,prior['actual_unchanged_28_route_trace'])
print('E3_ACTUAL_E2H_EXACT_RETENTION_PRECHECK_PASS',len(before_obj),retained_scans,len(ha),'ACTUAL_OLD_MATERIAL_IMAGE_ROLE_GROUPS_REHASHED',len(actual_old_role_file_receipts),flush=True)
# Materials new variants only; source chart and procedural-only role contract checked per actual chunk.
materials, material_receipt=matmod.build_materials(GM,s)
assert material_receipt['source_plan_sha256']==digest(read(BASE/PLAN['material_adapter_proof']))
assert all(digest(material_state(m))==before_mat[m.name]for m in bpy.data.materials if m.name in before_mat)
collection=bpy.data.collections.new('E3 additive dense megablock grouped geometry');s.collection.children.link(collection)
actual=GM.emit_bpy(collection,materials)
expected={q['actual_blender_object_name']:q for q in proof['chunks']}
assert len(actual)==len(expected) and set(q['actual_short_name_exact']for q in actual)==set(expected)
by_part={};mesh_records=[]
for a in actual:
 n=a['actual_short_name_exact'];row=expected[n];ob=exact(n)
 assert ob.data.name==n and ob.matrix_world==Matrix.Identity(4)and ob.data.materials and len(ob.data.materials)==1 and all(p.material_index==0 for p in ob.data.polygons)
 assert a['actual_triangles']==row['triangle_count'] and a['actual_tangent_signed_min']>.999
 assert all(v['actual_geometry_uv_sha256']==row['source_geometry_uv_sha256']for v in a['named_layer_readbacks'])
 # Strict raw direct UVMap input path, exact donor file path and exactly one image per role. 
 material=ob.data.materials[0];nt=material.node_tree;nodes=nt.nodes;bs=nodes.get('Principled BSDF')
 surface=next(v for v in nodes if v.type=='OUTPUT_MATERIAL' and v.is_active_output).inputs['Surface']
 assert len(surface.links)==1 and surface.links[0].from_node==bs
 raw=a['material_binding']['raw_scan_role'];tex=[t for t in nodes if t.type=='TEX_IMAGE']
 if raw:
  roles=scan['actual_roles'][raw]['actual_file_roles'];assert len(tex)==len(roles);seen=set()
  for t in tex:
   q=Path(bpy.path.abspath(t.image.filepath)).resolve(strict=True);matches=[k for k,v in roles.items()if q==(E/v['source_path']).resolve(strict=True)]
   assert len(matches)==1 and matches[0] not in seen,(n,t.name,q);seen.add(matches[0])
   assert len(t.inputs['Vector'].links)==1 and t.inputs['Vector'].links[0].from_node.type=='UVMAP'and t.inputs['Vector'].links[0].from_node.uv_map=='ScanMetricPBR'
  assert len(seen)==len(roles)
 else:assert not tex
 # Retain actual component arrays for independent per-component physical containment after emission.
 v=np.empty(row['vertex_count']*3,dtype='<f4');ob.data.vertices.foreach_get('co',v);v=v.reshape(-1,3)
 f=np.empty(row['triangle_count']*3,dtype='<i4');ob.data.loops.foreach_get('vertex_index',f);f=f.reshape(-1,3)
 for p in row['semantic_components']:
  vi=p['first_vertex'];fi=p['first_triangle'];V=v[vi:vi+p['vertex_count']];F=f[fi:fi+p['triangle_count']]-vi
  assert p['part_id']not in by_part and F.min()>=0 and F.max()<len(V)
  by_part[p['part_id']]=(n,V,F,p)
 mesh_records.append(a)
assert len(by_part)==proof['total_unique_source_part_ids']
# Actual old hosts evaluated BVH and actual emitted vertices halfspace exact seats.
bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get();trees={}
def parity(tree,p):
 d=Vector((1.,.271,.391)).normalized();q=Vector(p);count=0
 for i in range(10000):
  x,n,idx,dist=tree.ray_cast(q,d,100.)
  if x is None:return count%2==1
  count+=1;q=x+d*.000002
 raise AssertionError('too many parity intersections')
external_coordinate_validation={}
def external_inside(pid,p):
 # Blender BVHTree.FromObject ray queries are object-local. Convert actual WORLD seat into exact evaluated host local coordinates.
 ob=exact(ha[pid]['actual_object']);ev=ob.evaluated_get(dep);matrix=ev.matrix_world.copy();inverse=matrix.inverted()
 if pid not in trees:
  trees[pid]=BVHTree.FromObject(ob,dep)
  local_vertices=np.asarray([tuple(v.co)for v in ev.data.vertices],dtype=float);lo=local_vertices.min(0);hi=local_vertices.max(0)
  center=Vector((lo+hi)/2);world_center=matrix@center;outside=Vector((center.x,center.y,hi[2]+.25));outside_world=matrix@outside
  assert (inverse@world_center-center).length<2e-5 and (inverse@outside_world-outside).length<2e-5
  assert parity(trees[pid],center) and not parity(trees[pid],outside),(pid,'actual local BVH center/exterior validation')
  external_coordinate_validation[pid]={'actual_object':ob.name,'evaluated_matrix_world':mat4(matrix),'local_interior_center':vec(center),'world_interior_center':vec(world_center),'local_exterior_control':vec(outside),'world_exterior_control':vec(outside_world),'actual_local_center_inside':True,'actual_local_exterior_outside':True,'roundtrip_max_abs_error_m':max((inverse@world_center-center).length,(inverse@outside_world-outside).length)}
 point=Vector(p);local=inverse@point;assert (matrix@local-point).length<2e-5,(pid,p,vec(local))
 return parity(trees[pid],local)
planes={}
def interior(pid,p):
 if pid in ha:return 1. if external_inside(pid,p)else -1.
 n,V,F,sem=by_part[pid]
 if pid not in planes:
  X=V.astype(float)[F];N=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]);N/=np.linalg.norm(N,axis=1)[:,None];planes[pid]=(X[:,0],N)
 A,N=planes[pid];return float(np.min(np.einsum('ni,ni->n',A-np.asarray(p),N)))
seatdata=proof['exact_emitted_triangle_contact_graph'];minmargin=1.;internal_n=external_n=0
for w in seatdata['exact_F32_seat_witnesses']:
 a,b,p=w['part_a'],w['part_b'],w['point_world_m'];z=min(interior(a,p),interior(b,p));assert z>.0001,(a,b,z)
 if a in ha or b in ha:external_n+=1
 else:internal_n+=1;assert abs(z-w['min_exact_emitted_F32_triangle_halfspace_margin_m'])<1e-7
 minmargin=min(minmargin,z)
for w in seatdata['exact_actual_stem_centerline_witnesses']:
 assert w['leaf_part_id'] in by_part and interior(w['stem_part_id'],w['leaf_source_root_m'])>.0001
# Signature kits exact actual closed non-convex meshes, use frozen source interior function on actual emitted arrays.
ks=import_from('actual_signature_interior',BASE/'floorfall_cloud_r12_roof_signature_kits_R1'/'roof_kits.py')
frozen=read(BASE/'floorfall_cloud_r12_roof_signature_kits_R1'/'FROZEN_WORLD.json')
sig_by_name={sem['source_name']:pid for pid,(_,_,_,sem)in by_part.items()if sem['component_type']=='signature'}
def sig_inside(name,p):
 pid=sig_by_name[name];_,v,f,_=by_part[pid];return ks.interior(p,{'v':v.tolist(),'f':f.tolist()})
sig_count=0;sig_min=1.
for z in frozen.values():
 extpid=next(k for k,v in external.items()if v['exact_actual_existing_object_name']==z['host_plate_name'])
 for w in z['seat_witnesses']:
  p=w['point_world_m'];a,x=sig_inside(w['child'],p)
  if w['parent']==z['host_plate_name']:b=external_inside(extpid,p);y=1.
  else:b,y=sig_inside(w['parent'],p)
  assert a and b and min(x,y)>.0001,(w,a,b,x,y);sig_count+=1;sig_min=min(sig_min,x,y)
assert sig_count==142 and set(external_coordinate_validation)==set(ha)
print('E3_ACTUAL_GROUPED_GEOMETRY_AND_SEAT_GATE_PASS',len(actual),len(by_part),internal_n,external_n,sig_count,flush=True)
# Real original route snapshot unchanged, plus sampled actual new open road/walk corridors at human heights.
after_route=[trace(q)for q in prior['actual_unchanged_28_route_trace']];compare_route(before_route,after_route)
def first_clear(p,d,l):
 p=Vector(p);d=Vector(d).normalized();end=p+d*l
 for i in range(16):
  remain=(end-p).dot(d)
  if remain<=0:return None
  hit,x,n,j,o,mat=s.ray_cast(dep,p,d,distance=remain)
  if not hit:return None
  if o.name=='Physical deep street air volume':
   m=o.data.materials[0];node=m.node_tree.nodes.get('Material Output')
   assert not node.inputs['Surface'].is_linked and node.inputs['Volume'].is_linked
   p=x+d*.005;continue
  return [o.name,vec(x)]
 raise AssertionError('unresolved volume trace')
new_roads=[]
for k,q in GM.source_parts():
 if k!='box' or q['kind'] not in ('new_road','new_walk'):continue
 lo,hi=q['lo'],q['hi'];wide=[hi[i]-lo[i]for i in(0,1)];axis=0 if wide[0]>=wide[1] else 1;cross=1-axis;D=[0.,0.,0.];D[axis]=1.
 actual_hits=[]
 for ratio in (.25,.5,.75):
  for z in (.35,1.,1.8,2.1):
   P=[0.,0.,z];P[axis]=lo[axis]+.08;P[cross]=lo[cross]+ratio*wide[cross]
   hit=first_clear(P,D,wide[axis]-.16)
   if hit:actual_hits.append({'from':P,'hit':hit})
 assert not actual_hits,(q['part_id'],q['n'],actual_hits[:4])
 new_roads.append({'id':q['part_id'],'source_name':q['n'],'samples':12,'nominal_rect_m':[lo[:2],hi[:2]],'actual_obstructions':0})
# Preserve original selected water-lens path after architecture insertion, no identical broad reflections assumed.
W=BASE/'floorfall_cloud_r12_wet_street_E2_adapter_R1B'/'wet_street_E2_adapter.py';wm=runpy.run_path(str(W));pr=wm['load']();wide,wp,helper,gl=pr['load']();gl['proof']=wide['proof'];gl['geometry']=wide['geometry']
road_o=exact(wet['actual_replacement_road']);water_o=exact(wet['actual_closed_water']);knob=road_o.data.materials[0].node_tree.nodes['D4E_R3_local_moisture_condition']
assert len(road_o.data.materials)==len(water_o.data.materials)==1
assert road_o.data.materials[0].name=='D4E R3 local physical asphalt moisture diagnostic' and water_o.data.materials[0].name=='D4E R3 real shallow clear dielectric water'
assert knob.type=='VALUE' and knob.outputs[0].default_value==1 and not water_o.hide_render
road,water,*_=wide['geometry']()
assert len(road_o.data.attributes['bounded_wetness'].data)==len(road['wetness'])
assert max(abs(road_o.data.attributes['bounded_wetness'].data[i].value-v)for i,v in enumerate(road['wetness']))<1e-7
for ob,model in ((road_o,road),(water_o,water)):
 assert ob.matrix_world==Matrix.Identity(4) and len(ob.data.vertices)==len(model['vertices'])
 assert max(abs(v.co[i]-model['vertices'][v.index][i])for v in ob.data.vertices for i in range(3))<2e-6
controls={'road':road_o,'water':water_o,'wetness_knob':knob,'_wide':wide,'_old':helper,'_prior_adapter':pr}
# Reuse the exact successful E2G named-UV readback function, not the broken original PNG guard.
recover_tree=ast.parse((G/'recover_exact.py').read_text());fresh=[n for n in recover_tree.body if isinstance(n,ast.FunctionDef)and n.name=='exact_fresh_uv']
assert len(fresh)==1
exec(compile(ast.Module(body=fresh,type_ignores=[]),str(G/'recover_exact.py'),'exec'),globals())
exact_fresh_uv()
optics=wm['verify_actual_optical_path'](s,controls)
assert optics['actual_broad_grid_count']==824 and optics['actual_eye_visible_water_samples']==283
# New architecture may change secondary reflected destinations, but original direct owned-lens path must remain.
for k in ('actual_eye_to_water_first_hit','actual_water_to_owned_lens_first_hit'):
 oldtrace=wet['actual_evaluated_optical_path'][k];newtrace=optics[k];assert len(oldtrace)==len(newtrace)
 for a,b in zip(oldtrace,newtrace):assert a[0]==b[0];vals(a[1],b[1],2e-5)
# All old scene meshes/cameras/materials, transforms, links and old world preserved exactly after actual inserts.
assert before_obj=={o.name:obj_digest(o)for o in s.objects if o.name in before_obj}
assert before_mat=={m.name:digest(material_state(m))for m in bpy.data.materials if m.name in before_mat}
assert digest({'name':s.world.name,'graph':node_graph(s.world.node_tree)})==before_world
assert set(o.name for o in s.objects if o.type=='LIGHT')==set(prior['actual_light_names_unchanged'])
# New full-fit diagnostic only, original roof/street remain exact. Source projection includes actual near extension.
fit=source['combined_projection_envelope_nominal_not_rendered']['whole_fit_including_future_east_extent']['camera']
name='E3 whole context full-fit';assert name not in bpy.data.objects and name not in bpy.data.cameras
cd=bpy.data.cameras.new(name);cam=bpy.data.objects.new(name,cd);s.collection.objects.link(cam);cam.location=fit['eye'];cam.rotation_euler=(Vector(fit['target'])-cam.location).to_track_quat('-Z','Y').to_euler();cd.lens=fit['lens'];cd.clip_end=150;cd.sensor_width=36;cd.sensor_fit='HORIZONTAL'
bpy.context.view_layer.update()
# Fit all actual new architectural vertices (exclude explicitly site roads/walk/bearing). Old base source volume proxy fit separately.
proj_lo=[1.,1.];proj_hi=[0.,0.]
for row in expected.values():
 if row['owner']=='Cross street and walk surfaces':continue
 ob=exact(row['actual_blender_object_name'])
 for v in ob.data.vertices:
  q=world_to_camera_view(s,cam,ob.matrix_world@v.co);assert q.z>0
  for i in (0,1):proj_lo[i]=min(proj_lo[i],q[i]);proj_hi[i]=max(proj_hi[i],q[i])
assert 0<proj_lo[0]<proj_hi[0]<1 and 0<proj_lo[1]<proj_hi[1]<1,(proj_lo,proj_hi)
assert camera_state(street)==prior['actual_fixed_camera']
pre={'state':'ACTUAL_E3_ADDITIVE_MACRO_PRE_RENDER_NOT_NATIVE_NOT_ART','input_exact_E2H_sha256':sha(input_),'E2H_final_receipt_sha256':sha(H/'ACTUAL_E2H_RECEIPT.json'),'actual_E2H_prior_retained_original_digest':digest(retained),'actual_original_scan_assignments_preserved':retained_scans,'actual_old_material_image_roles_rehashed':actual_old_role_file_receipts,'actual_original_scene_digest_before_after':digest(before_obj),'actual_original_material_digest_before_after':digest(before_mat),'actual_world_digest':before_world,'actual_old_lights_unchanged':prior['actual_light_names_unchanged'],'old_roof_host_actual_bounds':ha,'old_roof_host_evaluated_BVH_local_world_coordinate_validation':external_coordinate_validation,'actual_grouped_chunks':mesh_records,'actual_unique_parts':len(by_part),'actual_new_triangles':sum(q['actual_triangles']for q in mesh_records),'actual_max_chunk_triangles':max(q['actual_triangles']for q in mesh_records),'actual_positive_convex_internal_seats':internal_n,'actual_positive_convex_external_evaluated_seats':external_n,'min_actual_internal_seat_margin_m':minmargin,'actual_signature_nonconvex_seats':sig_count,'actual_signature_min_margin_m':sig_min,'actual_rooted_stem_checks':len(seatdata['exact_actual_stem_centerline_witnesses']),'old_route_actual_28_match':after_route,'new_actual_sampled_routes':new_roads,'actual_selected_and_full_wet_optical_recheck':optics,'actual_material_adapter_receipt':material_receipt,'fixed_street_camera':camera_state(street),'fixed_roof_camera':camera_state(roof),'old_secondary_camera_preserved_not_rendered_this_round':camera_state(old_macro),'actual_new_full_fit_camera':camera_state(cam),'actual_new_geometry_full_fit_projected_normalized_bounds':[proj_lo,proj_hi],'scope':'Exact E2H copy additive grouped macro, source whole-fit architecture proxy + actual new geometry fit. Sampled route rays not continuous swept mesh or gameplay traversal. Actual new world appearance separate art critique; no native/AAA/pass.'}
write('ACTUAL_MACRO_PREFLIGHT.json',pre)
s.camera=street;s.render.filepath=str(R/'STREET_FIXED.png')
save=R/'facade_r12E3_macro.blend';assert not os.path.lexists(save);bpy.ops.wm.save_as_mainfile(filepath=str(save));plain(save);saved=sha(save)
print('E3_ACTUAL_MACRO_MODEL_SAVED',saved,len(mesh_records),pre['actual_new_triangles'],flush=True)
def png(p):
 d=plain(p).read_bytes();assert d[:8]==b'\x89PNG\r\n\x1a\n';o=8;n=0;types=[]
 while o<len(d):
  k=_png_struct.unpack('>I',d[o:o+4])[0];t=d[o+4:o+8];v=d[o+8:o+8+k]
  assert len(v)==k and zlib.crc32(t+v)==_png_struct.unpack('>I',d[o+8+k:o+12+k])[0]
  if n==0:assert t==b'IHDR' and _png_struct.unpack('>II',v[:8])==(1920,1080)and v[8:10]==bytes((8,2))
  types.append(t);n+=1;o+=12+k
 assert o==len(d)and types[-1]==b'IEND'and b'IDAT'in types
 return {'sha256':sha(p),'bytes':len(d),'crc_chunks':n,'dimensions':[1920,1080],'mode':'RGB8'}
frames={}
for o,n in [(roof,'ROOF_FIXED.png'),(cam,'WHOLE_FIT.png'),(street,'STREET_FIXED.png')]:
 p=R/n;assert not os.path.lexists(p);s.camera=o;s.render.filepath=str(p);t=time.perf_counter();bpy.ops.render.render(write_still=True)
 row=png(p);row.update(camera=o.name,elapsed_seconds=time.perf_counter()-t,matrix=mat4(o.matrix_world),lens=o.data.lens)
 frames[n]=row;write(n+'.frame.json',row);print('E3_FRAME_PASS',n,row,flush=True)
for n,row in PLAN['inputs'].items():verify(BASE/n,row)
assert sha(input_)==final['actual_editable_sha256'] and sha(save)==saved
write('ACTUAL_E3_RECEIPT.json',{'state':'ACTUAL_E3_THREE_VIEW_EXPLORATORY_NOT_NATIVE_NOT_ART','preflight_sha256':sha(R/'ACTUAL_MACRO_PREFLIGHT.json'),'editable_sha256':saved,'frames':frames,'old_E2H_input_unchanged':True})
print('E3_ACTUAL_THREE_VIEW_COMPLETED',flush=True)
