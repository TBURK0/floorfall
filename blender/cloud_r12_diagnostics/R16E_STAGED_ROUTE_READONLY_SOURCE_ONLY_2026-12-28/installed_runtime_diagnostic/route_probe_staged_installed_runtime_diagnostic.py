"""Staged R16E installed-build diagnostic read-only probe. NOT official-runtime proof.
Each subprocess proves one phase, then returns; archive its receipt and natural0
before requesting the next. Historical admission HOLD; no install/save/render.
"""
from pathlib import Path
import argparse,collections,hashlib,json,os,sys,numpy as np,bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).resolve().parent
PHASES=('inventory','routes','contacts','optics')
EXPECTED_PLAN='97026b011f666e38477bde80d2432bf2a698cecf9710118bb33836366126c0bd'
BASE_PLAN_SHA='92be6d293d930c663781cd0df8b20a24290be4d6f54cfa81d748d8f70aa4d1b2'
RUNTIME_SHA='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
RUNTIME_ID='INSTALLED_4_3_2_DISTRIBUTION_DIAGNOSTIC_NOT_EXACT_OFFICIAL'
STAGED_STATE='R16E_INSTALLED_RUNTIME_DIAGNOSTIC_STAGE_COMPLETE_NOT_OFFICIAL_NOT_HISTORICAL_NOT_ART'
def receipt_name(phase):return 'STAGE_%02d_%s.json'%(PHASES.index(phase)+1,phase.upper())
def fsync_dir(p):
 fd=os.open(p,os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
def need(x,m):
 if not x:raise RuntimeError(str(m))
def sha(p):return hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 with Path(p).open('x')as f:json.dump(x,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n');f.flush();os.fsync(f.fileno())
def ad(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def h3(v):return hashlib.sha256(b''.join(np.ascontiguousarray(x).tobytes()for x in v)).hexdigest()
def raw(m):
 v=np.asarray([x.co[:]for x in m.vertices],dtype='<f4');f=np.asarray([x.vertices[:]for x in m.polygons],dtype='<i4');u=np.asarray([[m.uv_layers['ScanMetricPBR'].data[i].uv[:]for i in x.loop_indices]for x in m.polygons],dtype='<f4');return v,f,u
def main():
 p=argparse.ArgumentParser()
 for n in ('plan','plan-sha','output','staged-sha'):p.add_argument('--'+n,required=True)
 p.add_argument('--phase',choices=PHASES,required=True)
 p.add_argument('--prior',nargs=3,action='append',default=[],metavar=('RECEIPT','SHA256','NATURAL_EXIT'))
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=Path(a.output);need(out.resolve(strict=True)==out and out.parent==H and not any(out.iterdir()),'fresh unique output')
 need(sha(a.plan)==a.plan_sha==EXPECTED_PLAN,'exact prior dynamic plan')
 need(sha(__file__)==a.staged_sha,'exact new staged driver')
 P=read(a.plan);need(P['state']=='SEALED_R16E_INSTALLED_RUNTIME_DIAGNOSTIC_NOT_OFFICIAL_NOT_HISTORICAL_ADMISSION','diagnostic source plan')
 base=read(P['base_plan_path'])
 need(sha(P['base_plan_path'])==P['base_plan_sha256']==BASE_PLAN_SHA and base['state']=='SEALED_R16E_CURRENT_FRESH_ROUTE_READONLY_PROBE_NOT_HISTORICAL_ADMISSION','exact official base plan provenance, not re-run')
 need(P['official_runtime_sha256']==base['blender_sha256'] and P['official_runtime_path']==base['blender'] and P['blender']=='/usr/bin/blender' and P['blender_sha256']==RUNTIME_SHA and P['runtime_identity']==RUNTIME_ID and RUNTIME_SHA!=P['official_runtime_sha256'],'separate installed diagnostic runtime')
 want={k:v for k,v in base['pins'].items()if k!=base['blender']}
 want.update({P['blender']:RUNTIME_SHA,P['base_plan_path']:BASE_PLAN_SHA,P['base_staged_driver']:P['base_staged_driver_sha256']})
 need(P['pins']==want and P['base_staged_driver_sha256']=='9e1e2e5f11e4f0d2196489ed819abc31b9459df363d8e199e24d0e55c7e8c086' and all(P[k]==v for k,v in base.items()if k not in ('pins','blender','blender_sha256','state')),'all 18 original input pins and model/source references unchanged')
 idx=PHASES.index(a.phase);need(len(a.prior)==idx,'all previous phases in order, no skipped phases')
 chain=[]
 for phase,(prior_path,prior_sha,natural_path) in zip(PHASES[:idx],a.prior):
  pr,nat=Path(prior_path),Path(natural_path)
  need(pr.is_file()and not pr.is_symlink()and pr.resolve(strict=True)==pr and pr.name==receipt_name(phase) and sha(pr)==prior_sha,'exact archived prior receipt '+phase)
  need(nat.is_file()and not nat.is_symlink()and nat.resolve(strict=True)==nat and nat.read_text().strip()=='0','actual external prior natural0 '+phase)
  r=read(pr);need(r['state']==STAGED_STATE and r['phase']==phase and r['source_plan_sha256']==a.plan_sha and r['staged_driver_sha256']==a.staged_sha and r['exact_input_current_model_sha256']==P['model_sha256'] and r['prior_chain']==chain and r['candidate_native_installed']is False and r['historical_route_recertification']is False and r['no_save_render_edit']is True and r['runtime_sha256']==RUNTIME_SHA and r['runtime_identity']==RUNTIME_ID and r['official_runtime_recertified']is False and r['base_official_plan_sha256']==BASE_PLAN_SHA,'exact successful prior diagnostic phase scope '+phase)
  chain.append({'phase':phase,'receipt_sha256':prior_sha,'natural_sha256':sha(nat)})
 def partial(name,payload):
  write(out/name,{'state':'R16E_INSTALLED_DIAGNOSTIC_PARTIAL_WITNESS_NOT_PHASE_COMPLETION','phase':a.phase,'exact_input_current_model_sha256':P['model_sha256'],'source_plan_sha256':a.plan_sha,'staged_driver_sha256':a.staged_sha,'runtime_sha256':RUNTIME_SHA,'runtime_identity':RUNTIME_ID,'official_runtime_recertified':False,'base_official_plan_sha256':BASE_PLAN_SHA,'record':payload})
  fsync_dir(out)
 def finish(payload):
  need(sha(model)==P['model_sha256'] and s.camera.name=='STREET_EYE','no edit to current input')
  q={'state':STAGED_STATE,'phase':a.phase,'exact_input_current_model_sha256':sha(model),'source_plan_sha256':a.plan_sha,'staged_driver_sha256':a.staged_sha,'prior_chain':chain,'candidate_native_installed':False,'historical_route_recertification':False,'no_save_render_edit':True,'runtime_sha256':RUNTIME_SHA,'runtime_identity':RUNTIME_ID,'official_runtime_recertified':False,'base_official_plan_sha256':BASE_PLAN_SHA,'evidence':payload}
  f=out/receipt_name(a.phase);write(f,q);fsync_dir(out)
  print('R16E_INSTALLED_DIAGNOSTIC_STAGE_COMPLETE_ARCHIVE_BEFORE_NEXT',a.phase,sha(f),flush=True)
 for n,h in P['pins'].items():
  q=Path(n);need(q.is_file()and not q.is_symlink()and q.resolve(strict=True)==q and sha(q)==h,'exact file '+n)
 model=Path(P['model']);need(Path(bpy.data.filepath).resolve()==model and sha(model)==P['model_sha256']=='6a4d5558e4eb2fb825b512499c001f94cf9d633f82b6d23849b03bed0cac27d4' and bpy.app.version==(4,3,2)and Path(bpy.app.binary_path).resolve()==Path(P['blender']) and sha(bpy.app.binary_path)==P['blender_sha256']==RUNTIME_SHA and '-t'in sys.argv and sys.argv[sys.argv.index('-t')+1]=='2','exact input model, installed diagnostic runtime CPU2 only')
 sr=read(P['save_receipt']);rr=read(P['reopen_receipt']);need(sha(P['save_receipt'])=='0bf4fbf23fbc21765af968ac3b5561cfcca51248c97a080544aa61bbe5890f70' and sha(P['reopen_receipt'])=='690bc80bb946c9c374f0ef18cd4bd5023753e7894f0bcfcb20679fd4b74ee935' and sr['model_sha256']==rr['model_sha256']==P['model_sha256'] and rr['candidate_receipt_sha256']==sha(P['save_receipt'])and Path(P['save_natural']).read_text().strip()==Path(P['reopen_natural']).read_text().strip()=='0','exact inherited independent saved reopen natural0')
 E=read(P['geometry_plan']);O=read(P['actual_native_inventory']);A=np.load(P['candidate_arrays'],allow_pickle=False);V=[];F=[];owner=[];offset=0;parts={}
 need(E['state']=='FRESH_EXPERIMENTAL_SOURCE_FROM_ACTUAL_NATIVE_RECEIVERS_NOT_ACTUAL_NOT_HISTORICAL_ADMISSION'and E['actual_current_model_sha256']==P['model_sha256'] and sha(P['candidate_arrays'])==E['arrays_sha256'] and E['historical_sweep_recertification']is False,'source-only scope')
 hold=read(P['actual_receiver_receipt']);need(sha(P['actual_receiver_receipt'])=='3b912ae60533fe85bc317fc3f4de54288f8bc177317a77eb801b1752c724510f'and hold['model_sha256']==P['model_sha256']and sha(P['actual_native_inventory'])==hold['actual_current_native_geometry_inventory_sha256'],'exact prior actual current native receipt')
 for n,q in E['parts'].items():
  v,f,u=(A[n+'_'+k]for k in ('V','F','UV'));need([ad(x)for x in (v,f,u)]==q['arrays_sha256'],'exact source component '+n);V.append(v);F.append(f+offset);offset+=len(v);owner.extend([n]*len(f));parts[n]=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True,epsilon=0.)
 newV=np.concatenate(V);newF=np.concatenate(F);B=BVHTree.FromPolygons(newV.tolist(),newF.tolist(),all_triangles=True,epsilon=0.);need(len(parts)==31 and len(newF)==380,'exact proposed source parts')
 s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();need(s.camera.name=='STREET_EYE'and s.render.threads==2,'exact current camera/runtime')
 old=O['actual_native_all_world_AABBs'];inc=O['exact_current_mesh_object_to_data'];rows=O['actual_native_all_VFU_slots'];need(set(old)==set(inc)==set(rows)=={o.name for o in s.objects if o.type=='MESH'}and len(old)==6082,'exact current native occupancy')
 if a.phase=='inventory':
  for n,bo in old.items():
   o=s.objects[n];need(o.data.name==inc[n] and o.matrix_world.is_identity and len(o.modifiers)==0 and len(o.data.materials)==1 and o.data.materials[0].name==rows[n]['material'],'old source identity '+n)
   e=o.evaluated_get(dg);m=e.to_mesh()
   try:
    v,f,u=raw(m);need(h3((v,f,u))==rows[n]['VFU_sha256']and [v.min(0).astype(float).tolist(),v.max(0).astype(float).tolist()]==bo,'actual evaluated old arrays/bounds '+n)
   finally:e.to_mesh_clear()
  oldA=np.array(list(old.values()));newA={n:np.asarray(q['bounds'])for n,q in E['parts'].items()}
  for n,(l,h)in newA.items():
   ov=np.minimum(oldA[:,1],h)-np.maximum(oldA[:,0],l);need(not np.any(np.all(ov>2e-6,axis=1)),'no actual positive incumbent AABB overlap '+n)
  print('R16E_CURRENT_ALL6082_AND_SOURCE_AABB_SCOPE_CLEAR',flush=True)
  finish({'actual_current_incumbent_6082_VFU_AABBs_exact':True,'all_source_new_positive_AABB_overlap_zero':True,'actual_incumbent_count':len(old),'candidate_part_count':len(parts),'candidate_triangle_count':len(newF)})
  return
 if a.phase=='routes':
  joint=read(P['fresh_joint_source_plan']);need(joint['state']=='FRESH_CURRENT_ACTUAL_AABB_SOURCE_ONLY_JOINT_PLAN_NOT_HISTORICAL_REPLAY'and len(joint['joints'])==5 and joint['geometry_source_plan_sha256']==sha(P['geometry_plan'])and joint['actual_native_input_receipt_sha256']==sha(P['actual_receiver_receipt']),'exact fresh five joints')
  route=[]
  for q in E['fresh_local_corridor_volumes']+joint['joints']:
   n=q['name'];l,h=np.asarray(q['bounds']);grade=q['grade_m'];axis=q.get('long_axis',0 if n=='fresh_W_close_entry'else 1);trans=1-axis
   names=q.get('sources',[q['source_floor']]if 'source_floor'in q else [])
   supported=set(q['support_owners'])if 'support_owners'in q else set(x for x in names if x in ('R6_ground_west_walk','R6_ground_west_receiver_foundation')or x==q.get('source_floor'))
   need(supported,'known actual grade owners '+n);z0,z1=l[2],h[2];body=feet=0;owners=collections.Counter();witness=[]
   # exact new broad source route scope, native body line grid including edges.
   for x in np.linspace(l[trans],h[trans],9):
    for z in np.linspace(z0,z1,15):
     a0=l.copy();a0[trans]=x;a0[2]=z;u=np.zeros(3);u[axis]=1;L=h[axis]-l[axis]
     oldhit=s.ray_cast(dg,Vector(a0),Vector(u),distance=L);newhit=B.ray_cast(Vector(a0),Vector(u),L);need(not oldhit[0]and newhit[2]is None,(n,'fresh native/candidate body',a0.tolist(),oldhit[4].name if oldhit[0]else None));body+=1
    for y in np.linspace(l[axis],h[axis],max(2,int(np.ceil((h[axis]-l[axis])/.15))+1)):
     a0=l.copy();a0[trans]=x;a0[axis]=y;a0[2]=grade+.055;d=Vector((0,0,-1));oldhit=s.ray_cast(dg,Vector(a0),d,distance=.13);newhit=B.ray_cast(Vector(a0),d,.13)
     need(oldhit[0]and oldhit[4].name in supported and abs(oldhit[1].z-grade)<2e-5 and oldhit[2].z>.9995 and newhit[2]is None,(n,'fresh native grade owner or candidate intrusion',a0.tolist(),oldhit[4].name if oldhit[0]else None));owners[oldhit[4].name]+=1;feet+=1
     # Exact route bounding height, not longer accidental head ray.
     origin=Vector((a0[0],a0[1],z0));up=Vector((0,0,1));L=float(z1-z0)
     oh=s.ray_cast(dg,origin,up,distance=L);nh=B.ray_cast(origin,up,L);need(not oh[0]and nh[2]is None,(n,'fresh native/candidate headroom',a0.tolist()))
     if feet==1:witness.append({'grade_query':a0.tolist(),'actual_owner':oldhit[4].name,'actual_point':list(oldhit[1]),'actual_normal':list(oldhit[2]),'actual_face':int(oldhit[3])})
   route.append({'name':n,'actual_native_body_rays':body,'actual_native_grade_and_headroom_samples':feet,'actual_grade_owners':dict(owners),'actual_minimum_checked_headroom_m':float(z1-grade),'candidate_source_body_grade_headroom_rays_clear':True,'bounds':q['bounds'],'first_witness':witness})
   partial('PARTIAL_ROUTE_%02d.json'%len(route),route[-1])
  need(len(route)==13 and all(q['actual_native_body_rays']==135 for q in route),'exact 8 fresh routes +5 joint volumes')
  print('R16E_FRESH_EIGHT_NATIVE_ROUTES_AND_FIVE_JOINTS_CLEAR',flush=True)
  finish({'actual_fresh_routes_and_joints':route})
  return
 if a.phase=='contacts':
  contacts=[]
  for n,rr0 in E['actual_native_receiver_triangle_opposed_seats'].items():
   for x in rr0:
    m=x['root'];newroot=m in parts;rs=[]
    for w in x['patches']:
     p0=Vector(w['center_world']);normal=Vector(w['opposed_normal']);h=parts[n].ray_cast(p0+normal*.003,-normal,.007)
     need(h[2]is not None and int(h[2])==w['new_face']and np.linalg.norm(np.array(h[0])-np.array(p0))<2e-5 and h[1].dot(normal)>.9995,(n,m,'source candidate direct triangle contact'))
     if newroot:
      z=parts[m].ray_cast(p0-normal*.003,normal,.007);need(z[2]is not None and int(z[2])==w['root_face']and np.linalg.norm(np.array(z[0])-np.array(p0))<2e-5 and z[1].dot(normal)<-.9995,(n,m,'candidate root direct contact'));rf=int(z[2]);rp=list(z[0]);rn=list(z[1])
     else:
      z=s.objects[m].ray_cast(p0-normal*.003,normal,distance=.007);need(z[0]and int(z[3])==w['root_face']and np.linalg.norm(np.array(z[1])-np.array(p0))<2e-5 and z[2].dot(normal)<-.9995,(n,m,'actual native receiver direct contact'));rf=int(z[3]);rp=list(z[1]);rn=list(z[2])
     rs.append({'candidate_face':int(h[2]),'candidate_point':list(h[0]),'root_face':rf,'root_point':rp,'root_normal':rn,'source_patch_area_m2':w['patch_m2']})
    contacts.append({'candidate':n,'root':m,'root_actual_native':not newroot,'patches':rs})
    partial('PARTIAL_CONTACT_%02d.json'%len(contacts),contacts[-1])
  need(len(contacts)==33 and sum(len(x['patches'])for x in contacts)==119,'all exact physical triangle patches')
  finish({'actual_native_and_source_component_contact_witnesses':contacts})
  return
 need(a.phase=='optics','known final phase')
 opt=read(P['source_optics']);optrows={}
 for name,r in opt['rows'].items():
  o=s.objects[name];eye=o.matrix_world.translation;hits=[]
  for w in r['witness_rows']:
   d=Vector(w['actual_old_point'])-eye;d.normalize();h=s.ray_cast(dg,eye,d,distance=150.)
   need(h[0]and h[4].name==w['actual_old_owner']and np.linalg.norm(np.array(h[1])-w['actual_old_point'])<2e-5,'actual current old measured owner/point')
   nh=B.ray_cast(eye,d,150.);need(nh[2]is not None and owner[nh[2]]==w['proposed_nearer_source_owner']and np.linalg.norm(np.array(nh[0])-w['source_point'])<2e-5 and nh[3]<(h[1]-eye).length-1e-5,'candidate source nearer exact')
   hits.append({'pixel':w['pixel'],'old_native_owner':h[4].name,'actual_old_point':list(h[1]),'candidate_source_owner':owner[nh[2]],'candidate_source_point':list(nh[0])})
   if len(hits)%64==0:partial('PARTIAL_OPTICS_%s_%04d.json'%(name,len(hits)),{'view':name,'start_index':len(hits)-64,'rows':hits[-64:]})
  optrows[name]=hits
  partial('PARTIAL_OPTICS_%s_FINAL.json'%name,{'view':name,'rows':hits})
 need({k:len(v)for k,v in optrows.items()}=={'CANYON_STREET':782,'STREET_EYE':64},'exact bounded forecast actual old + candidate source rows')
 finish({'actual_native_old_and_source_candidate_optical_subset':optrows})
if __name__=='__main__':main()
