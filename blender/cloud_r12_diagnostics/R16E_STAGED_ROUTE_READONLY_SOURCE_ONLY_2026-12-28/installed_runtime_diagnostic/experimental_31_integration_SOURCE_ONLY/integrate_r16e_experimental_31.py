"""R16E experimental 31-piece integration, installed-build diagnostic only.
No canonical edit. Save/reopen only after root grants Blender CPU2 slot.
PBR adapter and new light deliberately NOT included; use existing procedural fallbacks.
"""
import argparse, collections, hashlib, json, os, struct, sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector

HERE=Path(__file__).resolve().parent
MODEL_SHA='6a4d5558e4eb2fb825b512499c001f94cf9d633f82b6d23849b03bed0cac27d4'
PLAN_SHA='97026b011f666e38477bde80d2432bf2a698cecf9710118bb33836366126c0bd'
DIAGNOSTIC_SEAL_SHA='4bab354d669e72edde9f3ada945c26dffdeb9f6a32944462b64e945a32dc1ab0'
DIAGNOSTIC_DRIVER_SHA='2c43923374fb3dfc5013818893d3e35f252f1d3109b46184d171edacbccc2898'
GRAPH_SHA='5e855b7b7c94c9b440d87dc1057c569cede9f0fae19f0003f963efb045695a1e'
RUNTIME_SHA='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
RUNTIME_ID='INSTALLED_4_3_2_DISTRIBUTION_DIAGNOSTIC_NOT_EXACT_OFFICIAL'
STATE='R16E_EXPERIMENTAL_31_INSTALLED_BUILD_GEOMETRY_ONLY_NOT_CANONICAL_NOT_ART'
COLLECTION='R16E_Experimental_Validated_31'
ROLE_MAT={'dark_frame':'Corner_dark_frame','lantern_lens':'Corner_lantern_lens','panel_metal':'Corner_tank_metal','steel':'Corner_tank_metal'}
ROLE_COUNTS={'dark_frame':4,'lantern_lens':1,'panel_metal':5,'steel':21}
FALLBACK_ROLES={'panel_metal','steel'}

def need(x,m):
 if not x:raise RuntimeError(str(m))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def exact(p,h):
 q=Path(p);need(q.is_file()and not q.is_symlink()and q.resolve(strict=True)==q and sha(q)==h,('exact file pin',p));return q
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 with Path(p).open('x') as f:json.dump(x,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n');f.flush();os.fsync(f.fileno())
 fd=os.open(Path(p).parent,os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
def ad(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def raw(m):
 return (np.asarray([v.co[:]for v in m.vertices],dtype='<f4'),
 np.asarray([f.vertices[:]for f in m.polygons],dtype='<i4'),
 np.asarray([[m.uv_layers['ScanMetricPBR'].data[i].uv[:] for i in f.loop_indices]for f in m.polygons],dtype='<f4'))
def bounds(v):return [v.min(0).astype(float).tolist(),v.max(0).astype(float).tolist()]
def graph(m):
 n=m.node_tree
 return {'fake':bool(m.use_fake_user),'use_nodes':bool(m.use_nodes),'nodes':sorted([x.name,x.bl_idname,getattr(getattr(x,'image',None),'name',None)]for x in n.nodes),
 'links':sorted([x.from_node.name,x.from_socket.name,x.to_node.name,x.to_socket.name]for x in n.links)}
def graph_and_roles(expected,part_count=0):
 roles={}
 for name in sorted(set(ROLE_MAT.values())):
  m=bpy.data.materials.get(name);want=expected[name]
  need(m and m.use_nodes and m.node_tree and graph(m)=={k:want[k]for k in ('fake','use_nodes','nodes','links')},('unchanged verified procedural graph',name))
  need(all(x.bl_idname not in ('ShaderNodeTexImage','ShaderNodeGroup')for x in m.node_tree.nodes),('no missing media/group dependency on new piece',name))
  roles[name]=m
 return roles
def nonmesh_manifest(s):
 return sorted([o.name,o.type,getattr(o.data,'name',None)]for o in s.objects if o.type!='MESH')
def image_manifest():
 return sorted([i.name,i.source,i.filepath,bool(i.packed_file)]for i in bpy.data.images if i.source!='VIEWER')
def missing_media():
 return sorted(i.name for i in bpy.data.images if i.source=='FILE' and not i.packed_file and not Path(bpy.path.abspath(i.filepath)).is_file())
def old_inventory(s,O,allowed_new):
 old=O['actual_native_all_world_AABBs'];inc=O['exact_current_mesh_object_to_data'];rows=O['actual_native_all_VFU_slots']
 need(len(old)==6082 and set(old)==set(inc)==set(rows) and {o.name for o in s.objects if o.type=='MESH'}==set(old)|set(allowed_new),'exact old/new scene mesh-name scope')
 for n,want in old.items():
  o=s.objects[n];m=o.data
  need(o.matrix_world.is_identity and len(o.modifiers)==0 and m.name==inc[n] and len(m.materials)==1 and m.materials[0].name==rows[n]['material'],'unchanged old data/transform/material '+n)
  flat=np.empty(len(m.vertices)*3,dtype='<f4');m.vertices.foreach_get('co',flat)
  need(bounds(flat.reshape(-1,3))==want,'unchanged incumbent bounds '+n)
 return np.asarray(list(old.values()))
def build(s,E,A,materials):
 need(bpy.data.collections.get(COLLECTION)is None,'fresh experimental collection')
 c=bpy.data.collections.new(COLLECTION);s.collection.children.link(c)
 for n,q in E['parts'].items():
  v,f,u=(A[n+'_'+k]for k in ('V','F','UV'))
  need(bpy.data.objects.get(n)is None and bpy.data.meshes.get(n+'__R16E_EXPERIMENTAL_MESH')is None,('no name conflict',n))
  need([ad(x)for x in (v,f,u)]==q['arrays_sha256'] and len(f)==q['triangles'] and 0<len(f)<17000 and bounds(v)==q['bounds'],'exact validated candidate source '+n)
  m=bpy.data.meshes.new(n+'__R16E_EXPERIMENTAL_MESH');m.from_pydata(v.tolist(),[],f.tolist());m.update(calc_edges=True)
  need(not m.validate(verbose=False,clean_customdata=False),'native geometry validation changed source '+n)
  uv=m.uv_layers.new(name='ScanMetricPBR')
  for face,uvtri in zip(m.polygons,u):
   for idx,coord in zip(face.loop_indices,uvtri):uv.data[idx].uv=coord
  m.materials.append(materials[ROLE_MAT[q['role']]])
  o=bpy.data.objects.new(n,m);c.objects.link(o)
  o['R16E_source_role']=q['role'];o['R16E_procedural_diagnostic_fallback']=q['role']in FALLBACK_ROLES;o['R16E_not_canonical']=True
 bpy.context.view_layer.update()
def new_inventory(s,E,oldA):
 c=bpy.data.collections.get(COLLECTION);need(c and set(x.name for x in c.objects)==set(E['parts']),'exact experimental collection')
 rows={}
 for n,q in E['parts'].items():
  o=s.objects[n];m=o.data;v,f,u=raw(m)
  need(o.matrix_world.is_identity and len(o.modifiers)==0 and m.name==n+'__R16E_EXPERIMENTAL_MESH' and len(m.materials)==1 and m.materials[0].name==ROLE_MAT[q['role']] and all(x.material_index==0 for x in m.polygons),'exact new native object/material '+n)
  need([ad(x)for x in (v,f,u)]==q['arrays_sha256'] and len(f)==q['triangles'] and bounds(v)==q['bounds'],'exact new native V/F/UV/bounds '+n)
  l,h=np.asarray(bounds(v));overlap=np.minimum(oldA[:,1],h)-np.maximum(oldA[:,0],l)
  need(not np.any(np.all(overlap>2e-6,axis=1)),'no positive incumbent AABB overlap '+n)
  need(o.get('R16E_source_role')==q['role'] and bool(o.get('R16E_procedural_diagnostic_fallback'))==(q['role']in FALLBACK_ROLES) and bool(o.get('R16E_not_canonical')),'explicit source role flags '+n)
  rows[n]={'role':q['role'],'material':m.materials[0].name,'procedural_material_fallback':q['role']in FALLBACK_ROLES,'VFU_sha256':q['arrays_sha256'],'bounds':q['bounds'],'triangles':len(f)}
 need(len(rows)==31 and sum(x['triangles']for x in rows.values())==380 and sum(x['procedural_material_fallback']for x in rows.values())==26,'exact 31-piece/380-triangle/26-fallback scope')
 return rows
def check_routes(s,E,J):
 dg=bpy.context.evaluated_depsgraph_get();rows=[]
 for q in E['fresh_local_corridor_volumes']+J['joints']:
  n=q['name'];l,h=np.asarray(q['bounds']);grade=q['grade_m'];axis=q.get('long_axis',0 if n=='fresh_W_close_entry'else 1);trans=1-axis
  names=q.get('sources',[q['source_floor']]if 'source_floor'in q else [])
  supported=set(q['support_owners'])if 'support_owners'in q else {x for x in names if x in ('R6_ground_west_walk','R6_ground_west_receiver_foundation')or x==q.get('source_floor')}
  need(supported,'known route grade source '+n);body=feet=0;owners=collections.Counter()
  # Bounded post-install 3x3 checks per route, NOT the full diagnostic or historical route.
  for x in np.linspace(l[trans],h[trans],3):
   for z in np.linspace(l[2],h[2],3):
    p=l.copy();p[trans]=x;p[2]=z;d=np.zeros(3);d[axis]=1.
    hit=s.ray_cast(dg,Vector(p),Vector(d),distance=float(h[axis]-l[axis]))
    need(not hit[0],('post-install native body hit',n,p.tolist(),hit[4].name if hit[0] else None));body+=1
   for y in np.linspace(l[axis],h[axis],3):
    p=l.copy();p[trans]=x;p[axis]=y;p[2]=grade+.055;hit=s.ray_cast(dg,Vector(p),Vector((0,0,-1)),distance=.13)
    need(hit[0] and hit[4].name in supported and abs(hit[1].z-grade)<2e-5 and hit[2].z>.9995,('post-install grade',n,p.tolist(),hit[4].name if hit[0] else None));owners[hit[4].name]+=1
    up=s.ray_cast(dg,Vector((p[0],p[1],l[2])),Vector((0,0,1)),distance=float(h[2]-l[2]))
    need(not up[0],('post-install headroom',n,p.tolist()));feet+=1
  rows.append({'name':n,'body_rays':body,'grade_headroom_pairs':feet,'grade_owners':dict(owners)})
 need(len(rows)==13 and all(r['body_rays']==r['grade_headroom_pairs']==9 for r in rows),'bounded post-install route scope')
 return rows
def main():
 p=argparse.ArgumentParser()
 p.add_argument('--mode',choices=('save','reopen','preview'),required=True)
 for k in ('plan','seal','graph-projection','driver-sha','output-dir'):p.add_argument('--'+k,required=True)
 for k in ('save-receipt','save-receipt-sha','save-natural','reopen-receipt','reopen-receipt-sha','reopen-natural','camera'):p.add_argument('--'+k)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=Path(a.output_dir)
 need(out.resolve(strict=True)==out and out.parent==HERE and not any(out.iterdir()),'fresh unique output')
 need(sha(__file__)==a.driver_sha,'exact experimental driver source')
 P=read(exact(a.plan,PLAN_SHA));S=read(exact(a.seal,DIAGNOSTIC_SEAL_SHA));G=read(exact(a.graph_projection,GRAPH_SHA))
 need(P['runtime_identity']==S['runtime_identity']==RUNTIME_ID and P['blender_sha256']==S['runtime_sha256']==RUNTIME_SHA and S['source_plan_sha256']==PLAN_SHA and S['staged_driver_sha256']==DIAGNOSTIC_DRIVER_SHA and P['model_sha256']==S['exact_input_current_model_sha256']==MODEL_SHA and S['state']=='R16E_INSTALLED_RUNTIME_DIAGNOSTIC_FOUR_RECEIPT_CHAIN_VERIFIED_NOT_ART_NOT_OFFICIAL_NOT_HISTORICAL'and S['official_runtime_recertified']is False and S['candidate_native_installed']is False and S['historical_route_recertification']is False,'exact four-stage installed diagnostic seal')
 need(S['witness_summary']=={'body_rays':1755,'bounded_optical_rows':846,'contact_patches':119,'fresh_routes_joints':13,'grade_headroom_sample_pairs':2601,'inventory_incumbents':6082,'opposed_contact_pairs':33},'exact diagnostic counts')
 need(len(P['pins'])==21,'exact installed diagnostic pin count')
 for f,h in P['pins'].items():exact(f,h)
 need(bpy.app.version==(4,3,2)and Path(bpy.app.binary_path).resolve()==Path(P['blender']) and sha(bpy.app.binary_path)==RUNTIME_SHA and '-t'in sys.argv and sys.argv[sys.argv.index('-t')+1]=='2','installed build CPU2 only')
 E=read(P['geometry_plan']);O=read(P['actual_native_inventory']);J=read(P['fresh_joint_source_plan']);A=np.load(P['candidate_arrays'],allow_pickle=False)
 need(E['actual_current_model_sha256']==MODEL_SHA and E['state']=='FRESH_EXPERIMENTAL_SOURCE_FROM_ACTUAL_NATIVE_RECEIVERS_NOT_ACTUAL_NOT_HISTORICAL_ADMISSION' and E['light_proposal']['actual_light_creation_authorized']is False and E['historical_sweep_recertification']is False and dict(collections.Counter(q['role']for q in E['parts'].values()))==ROLE_COUNTS,'exact source-only geometry roles and no light')
 for n,q in E['parts'].items():need([ad(A[n+'_'+k])for k in ('V','F','UV')]==q['arrays_sha256'],'exact source arrays every mode '+n)
 s=bpy.context.scene;need(s.camera.name=='STREET_EYE'and s.render.threads==2,'fixed original camera and runtime thread count')
 old_model=Path(P['model']);need(sha(old_model)==MODEL_SHA,'immutable original predecessor')
 mats=graph_and_roles(G['native_graph_projection'])
 if a.mode=='save':
  need(Path(bpy.data.filepath).resolve()==old_model,'exact original loaded for save')
  old_inv=old_inventory(s,O,[]);original={'nonmesh':nonmesh_manifest(s),'images':image_manifest(),'materials':sorted(m.name for m in bpy.data.materials),'camera':s.camera.name,'world':s.world.name}
  previous_users={n:m.users for n,m in mats.items()}
  build(s,E,A,mats)
  old_inventory(s,O,E['parts']);new=new_inventory(s,E,old_inv);routes=check_routes(s,E,J)
  need(original=={'nonmesh':nonmesh_manifest(s),'images':image_manifest(),'materials':sorted(m.name for m in bpy.data.materials),'camera':s.camera.name,'world':s.world.name},'no old nonmesh/image/material/camera/world change')
  graph_and_roles(G['native_graph_projection'])
  additions=collections.Counter(ROLE_MAT[x['role']]for x in E['parts'].values())
  need(all(mats[n].users==previous_users[n]+additions[n]for n in mats),'only intended new material users')
  candidate=out/'R16E_31_Experimental_ProceduralFallback_NOT_ART.blend';need(not candidate.exists(),'fresh candidate only')
  status=bpy.ops.wm.save_as_mainfile(filepath=str(candidate),copy=True,relative_remap=False,check_existing=False)
  need('FINISHED'in status and candidate.is_file() and sha(old_model)==MODEL_SHA and Path(bpy.data.filepath).resolve()==old_model,'new copy saved, original immutable')
  data={'state':STATE,'mode':'save','original_model_sha256':MODEL_SHA,'installed_runtime_sha256':RUNTIME_SHA,'diagnostic_seal_sha256':DIAGNOSTIC_SEAL_SHA,'integration_driver_sha256':a.driver_sha,'candidate_path':str(candidate),'candidate_sha256':sha(candidate),'candidate_meshes':new,'bounded_post_install_routes':routes,'original_scene_manifest':original,'original_material_users':previous_users,'runtime_media_missing_names':missing_media(),'candidate_texture_adapter_included':False,'fallback_materials_not_final':True,'new_actual_light_count':0,'historical_route_recertification':False,'official_runtime_recertified':False}
  write(out/'EXPERIMENTAL_SAVE_RECEIPT.json',data);print('R16E_EXPERIMENTAL_SAVE_COMPLETE',sha(out/'EXPERIMENTAL_SAVE_RECEIPT.json'),flush=True);return
 need(a.save_receipt and a.save_receipt_sha and a.save_natural,'prior actual save evidence required')
 save=read(exact(a.save_receipt,a.save_receipt_sha));need(Path(a.save_natural).is_file()and Path(a.save_natural).read_text().strip()=='0','external natural0 save')
 need(save['state']==STATE and save['mode']=='save'and save['original_model_sha256']==MODEL_SHA and save['installed_runtime_sha256']==RUNTIME_SHA and save['diagnostic_seal_sha256']==DIAGNOSTIC_SEAL_SHA and save['integration_driver_sha256']==a.driver_sha and save['official_runtime_recertified']is False,'exact experimental save scope')
 candidate=exact(save['candidate_path'],save['candidate_sha256']);need(Path(bpy.data.filepath).resolve()==candidate,'exact candidate loaded')
 old_inv=old_inventory(s,O,E['parts']);new=new_inventory(s,E,old_inv);need(new==save['candidate_meshes'],'same native 31-piece arrays/materials on reopen')
 original={'nonmesh':nonmesh_manifest(s),'images':image_manifest(),'materials':sorted(m.name for m in bpy.data.materials),'camera':s.camera.name,'world':s.world.name}
 need(original==save['original_scene_manifest'],'old nonmesh/image/material/camera/world same on reopen')
 additions=collections.Counter(ROLE_MAT[x['role']]for x in E['parts'].values())
 need(all(mats[n].users==save['original_material_users'][n]+additions[n]for n in mats),'same intended new material users on reopen')
 if a.mode=='reopen':
  routes=check_routes(s,E,J);need(routes==save['bounded_post_install_routes'],'same bounded route checks on reopen')
  write(out/'EXPERIMENTAL_REOPEN_RECEIPT.json',{'state':STATE,'mode':'reopen','save_receipt_sha256':sha(a.save_receipt),'original_model_sha256':MODEL_SHA,'candidate_sha256':sha(candidate),'diagnostic_seal_sha256':DIAGNOSTIC_SEAL_SHA,'integration_driver_sha256':a.driver_sha,'installed_runtime_sha256':RUNTIME_SHA,'bounded_post_install_routes':routes,'candidate_count':len(new),'candidate_triangles':sum(x['triangles']for x in new.values()),'runtime_media_missing_names':missing_media(),'candidate_texture_adapter_included':False,'fallback_materials_not_final':True,'historical_route_recertification':False,'official_runtime_recertified':False});print('R16E_EXPERIMENTAL_REOPEN_COMPLETE',sha(out/'EXPERIMENTAL_REOPEN_RECEIPT.json'),flush=True);return
 # Optional short review only if missing original image sources are restored.
 need(a.reopen_receipt and a.reopen_receipt_sha and a.reopen_natural and a.camera in ('STREET_EYE','CANYON_STREET'),'actual independent reopen and supported fixed review camera')
 rr=read(exact(a.reopen_receipt,a.reopen_receipt_sha));need(Path(a.reopen_natural).is_file()and Path(a.reopen_natural).read_text().strip()=='0' and rr['state']==STATE and rr['mode']=='reopen' and rr['candidate_sha256']==save['candidate_sha256'] and rr['save_receipt_sha256']==a.save_receipt_sha and rr['integration_driver_sha256']==a.driver_sha,'exact experimental independent reopen')
 need(not missing_media(),('visual preview HOLD until all original images available',missing_media()))
 need(s.render.engine=='CYCLES'and s.objects[a.camera].type=='CAMERA','existing camera/Cycles only')
 s.camera=s.objects[a.camera];s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100;s.cycles.samples=12;s.cycles.use_denoising=True
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8';s.render.filepath=str(out/'EXPERIMENTAL_1280_TECHNICAL_NOT_ART.png')
 need('FINISHED'in bpy.ops.render.render(write_still=True),'technical preview render completion')
 png=Path(s.render.filepath);head=png.read_bytes()[:29];need(head[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',head[16:24])==(1280,720)and head[24:26]==bytes((8,2))and sha(candidate)==save['candidate_sha256']and sha(old_model)==MODEL_SHA,'genuine RGB8 technical output, unchanged source')
 write(out/'EXPERIMENTAL_TECHNICAL_PREVIEW_RECEIPT.json',{'state':'R16E_EXPERIMENTAL_1280_TECHNICAL_PREVIEW_NOT_ART','candidate_sha256':sha(candidate),'view':a.camera,'png_sha256':sha(png),'samples':12,'resolution':[1280,720],'procedural_fallbacks_not_final':True,'official_runtime_recertified':False,'historical_route_recertification':False,'no_model_save':True})
if __name__=='__main__':main()
