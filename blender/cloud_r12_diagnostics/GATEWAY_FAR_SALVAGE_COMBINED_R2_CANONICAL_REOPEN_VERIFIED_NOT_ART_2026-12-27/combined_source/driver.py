"""Exact stable Gateway -> narrowly additive measured salvage. Canonical save only, no render."""
import bpy,numpy as np,json,os,hashlib,ast,runpy,zipfile,sys
from pathlib import Path
from mathutils import Matrix,Vector
CH=Path(__file__).resolve().parent;H=CH.parent/'gateway_salvage_R1_actual_binder_V2';W=H.parent;REC=W.parent;S=W/'gateway_salvage_R1_source';GS=W/'far_gateway_R4_structured_source';sys.path.insert(0,str(H))
from materials import bag_material,role_material
from material_lineage import exact_baseline,additive_native_delta
def sha(p):return hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()
def read(p):return json.load(open(p))
def write(p,d):
 with Path(p).open('x')as f:json.dump(d,f,indent=2,sort_keys=True);f.flush();os.fsync(f.fileno())
def ad(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
P=Path(os.environ['FLOORFALL_GATEWAY_SALVAGE_PLAN']);assert sha(P)==os.environ['FLOORFALL_GATEWAY_SALVAGE_PLAN_SHA256'];p=read(P);assert p['state']=='SEALED_GATEWAY_SALVAGE_ON_EXACT_GATEWAY_MATERIAL_R4_CANONICAL_SAVE_NO_RENDER_NOT_LAUNCHED'
assert bpy.app.version==(4,3,2) and sha(bpy.app.binary_path)==p['binary_sha256'];model=Path(p['model']);assert Path(bpy.data.filepath).resolve()==model and sha(model)==p['model_sha256'];O=Path(p['out']);assert O==P.parent and not list(O.glob('*.blend')) and not list(O.glob('*.png'))
for n,q in p['pins'].items():
 x=REC/n;assert x.is_file()and not x.is_symlink()and x.stat().st_size==q['bytes']and sha(x)==q['sha256'],n
G=Path(p['gateway_dir']);gf=read(G/'FINAL_ACTUAL_RECEIPT.json');gr=read(G/'INDEPENDENT_REOPEN.json');gp=read(G/'ACTUAL_PREFLIGHT.json');gd=read(G/'DYNAMIC_PLAN.json')
F=Path(gd['far_dir']);A=Path(gd['gateway_probe_dir']);ff=read(F/'FINAL_ACTUAL_RECEIPT.json');fr=read(F/'INDEPENDENT_REOPEN_V2.json');fp=read(F/'ACTUAL_PREFLIGHT.json');probe=read(A/'ACTUAL_GATEWAY_OCCUPANCY_RECEIPT.json');az=np.load(A/'ACTUAL_GATEWAY_EVALUATED_OCCUPANCY.npz',allow_pickle=False)
s=bpy.context.scene;oldcam=s.camera;cam=oldcam;assert cam.name=='Street eye'
occ=read(W/'occupancy/ACTUAL_WEST_SIDE_CITY_PROBE.json');oldarr=np.load(W/'occupancy/ACTUAL_SIDE_CITY_TRIANGLES.npz',allow_pickle=False);camera=read(W/'baseline/floorfall_cloud_r12_West_corner_art_camera_source_R1/WEST_CAMERA_SOURCE_PROOF.json');pre=read(REC/'e10/checkpoint/ACTUAL_MERGE_PREFLIGHT.json');routes=read(W/'shutter_R1C_source/RECOVERED_ROUTE_EVIDENCE.json')
def helpers(path,names):
 tree=ast.parse(path.read_text());f=[x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name in names];assert {x.name for x in f}==set(names);exec(compile(ast.Module(body=f,type_ignores=[]),str(path),'exec'),globals())
helpers(W/'shutter_R1C_source/actual_rebind.py',{'regional_exact','digest','seq','objstate','nodestate','matstate','trace','eqhit','wet','right_routes','global_available'})
helpers(W/'north_t_actual_binder/driver.py',{'image_byte_receipts','old_regional'})
helpers(W/'corner_combined_actual_binder/driver_v3_old_only_rays.py',{'north_routes','local_route'})
helpers(W/'north_terminal_R2_actual_binder/driver_v3_original_origin.py',{'terminal_routes'})
helpers(REC/'e10/ground_story_actual_proof_R3_fresh_UV_source/actual_ground_proof_R3.py',{'replay','eq','without_air'})
helpers(W/'street_edge_R4_actual_binder/driver.py',{'mirror_path'})
def need(ok,msg):
 if not ok:raise AssertionError(msg)
origin_proof=read(REC/'e10/ground_story_actual_proof_R2_origin_source/RECONSTRUCTED_WET_RAY_ORIGIN_PROOF.json');assert origin_proof['ray_count']==320 and origin_proof['fixed_normal_half_mm_line_residual_max_m']<1.2e-6
with zipfile.ZipFile(REC/'materials/Floorfall_E9_Final_Exploratory_Editable.zip')as z:shsrc=json.loads(z.read('source/visibility/SOURCE_RAY_VISIBILITY_PLAN_R1C.json'))
assert len(shsrc['rays'])==32
R4=W/'street_edge_R4_actual_binder/retention_recovery_V5_1798347318379633963';pf=read(R4/'ACTUAL_PREFLIGHT.json');maskproof=read(W/'street_edge_R4_source/WET_MASK_SOURCE_PROOF.json');gates=pf['actual_gate_exact_evaluated_top_domain'];reg0=regional_exact();assert len(reg0)==150
reg0=regional_exact();assert len(reg0)==150
oldnames=set(s.objects.keys());oldobjects={n:objstate(s.objects[n])for n in oldnames};oldmats={m.name:matstate(m)for m in bpy.data.materials};world=nodestate(s.world.node_tree);oldgroups={c.name:sorted(o.name for o in c.objects)for c in bpy.data.collections};oldvis={n:(s.objects[n].hide_get(),s.objects[n].visible_get(),s.objects[n].hide_viewport,s.objects[n].hide_render)for n in oldnames};oldretention={n:bool(bpy.data.materials[n].use_fake_user)for n in oldmats}
latest,latestpf=exact_baseline(p);targets=set(latestpf['actual_expected_new_slots']);assert len(targets)==33 and oldobjects==latest['objects'] and all(oldobjects[n]==v for n,v in gp['actual_old_object_digests'].items()) and all(oldobjects[n]==v['digest']for n,v in gp['actual_new_115_chunks'].items()if n not in targets) and set(n for n,v in gp['actual_new_115_chunks'].items()if oldobjects[n]!=v['digest'])==targets
lights0=gp['actual_new_practical_lenses_and_lights'];assert oldnames==set(gp['actual_old_object_digests'])|set(gp['actual_new_115_chunks'])|set(lights0)and len(oldnames)==10211
for n,q in lights0.items():
 o=s.objects[n];d=o.data;assert o.type=='LIGHT'and d.type=='AREA'and list(o.location)==q['location']and [d.size,d.size_y]==q['size']and list(d.color)==q['color']and d.energy==q['power']
assert all(oldretention[n]==v for n,v in gp['actual_old_material_fake_flags'].items())
canonical_capture=runpy.run_path(str(W/'north_terminal_R2_actual_binder/canonical_graph.py'))['capture'];canonical0=canonical_capture(sorted(oldmats));assert canonical0==latest['canonical'] and len(oldmats)==716
def realimages():
 raw=image_byte_receipts(bpy.data.images);viewer=raw.pop('Render Result',None)
 if viewer is not None:
  i=bpy.data.images['Render Result'];assert viewer=={'source':'VIEWER','colorspace':'','dimensions':[0,0],'kind':'non_file'}and i.type=='RENDER_RESULT'and i.users==0 and not i.use_fake_user and not i.use_extra_user and not i.has_data and len(i.pixels)==0 and not i.packed_file and not i.filepath and i.library is None
  assert not bpy.data.user_map().get(i,set())
  for x in list(bpy.data.materials)+list(bpy.data.worlds)+list(bpy.data.lights)+list(bpy.data.scenes)+list(bpy.data.node_groups):
   t=x if isinstance(x,bpy.types.NodeTree)else getattr(x,'node_tree',None)
   if t:assert not any(getattr(n,'image',None)==i for n in t.nodes)
  assert not any(isinstance(o.data,bpy.types.Image)and o.data==i for o in bpy.data.objects)
 return raw,viewer is not None
oldimages,oldviewer=realimages();assert oldimages==latest['real_images']==gr['actual_real_images'] and len(oldimages)==59 and oldviewer==latest['exact_real_empty_viewer_presence']==gr['actual_exact_empty_viewer_present'] and 'Render Result'not in canonical0['image_identity_cache']
gsrc=read(GS/'GATEWAY_PLAN.json');gch=read(GS/'GATEWAY_CHUNK_PLAN.json');ga=np.load(GS/'GATEWAY_ARRAYS.npz',allow_pickle=False);gca=np.load(GS/'GATEWAY_CHUNKS.npz',allow_pickle=False)
src=read(S/'SALVAGE_PLAN.json');ar=np.load(S/'SALVAGE_ARRAYS.npz',allow_pickle=False);parts=src['parts'];names=list(parts);lo=np.array([q['bounds'][0]for q in parts.values()]);hi=np.array([q['bounds'][1]for q in parts.values()]);assert len(parts)==48 and sum(q['triangles']for q in parts.values())==31930
# Exact old current Far source grouped geometry all44 raw and component ranges, preserve full source.
fsp=read(W/'far_district_R2_source/FAR_DISTRICT_PLAN.json');fch=read(W/'far_district_R2_source/FAR_DISTRICT_CHUNK_PLAN.json');fca=np.load(W/'far_district_R2_source/FAR_DISTRICT_CHUNKS.npz',allow_pickle=False);fa=np.load(W/'far_district_R2_source/FAR_DISTRICT_ARRAYS.npz',allow_pickle=False)
far_labels={};old_component_count=0
def arrays_of(o):
 m=o.data;u=m.uv_layers['ScanMetricPBR'];return (np.asarray([tuple(v.co)for v in m.vertices],dtype='<f4'),np.asarray([tuple(x.vertices)for x in m.polygons],dtype='<i4'),np.asarray([tuple(x.vector)for x in u.uv],dtype='<f4').reshape(-1,3,2))
for q in fch['chunks']:
 k=q['chunk'];n='FarR2_'+k;ob=s.objects[n];V,F0,U=arrays_of(ob);assert all(np.array_equal(x,fca[k+'_'+a])for x,a in [(V,'V'),(F0,'F'),(U,'UV')]);labels=np.empty(len(F0),object)
 for z in q['component_ranges']:
  v0=z['vertex_first'];v1=v0+z['vertex_count'];f0=z['triangle_first'];f1=f0+z['triangle_count'];k0=z['source_id'];assert np.array_equal(V[v0:v1],fa[k0+'_V'])and np.array_equal(F0[f0:f1]-v0,fa[k0+'_F'])and np.array_equal(U[f0:f1],fa[k0+'_UV']);labels[f0:f1]=k0;old_component_count+=1
 far_labels[n]=labels
assert old_component_count==4302
# Joint exact Far source setup while original stable Gateway baseline still loaded.
sys.path.insert(0,str(CH));from combined_helpers import far_modules,selected_endpoints,delta_for_61
CP=Path(os.environ['FLOORFALL_GATEWAY_COMBINED_PLAN']);assert sha(CP)==os.environ['FLOORFALL_GATEWAY_COMBINED_PLAN_SHA256'];cp=read(CP);assert cp['model_sha256']==p['model_sha256'] and cp['salvage_dynamic_sha256']==sha(P) and CP.parent==O
for rel,row in cp['pins'].items():
 x=REC/rel;assert x.is_file() and not x.is_symlink() and x.stat().st_size==row['bytes'] and sha(x)==row['sha256'],rel
fp0=read(cp['far_dynamic_path']);assert sha(cp['far_dynamic_path'])==cp['far_dynamic_sha256']
fsv,fsc,fgi,frays=far_modules();fd,fb=fsv.verify_gateway_chain(fp0);assert fb==latest
fsrc,fscope,fremap,flabels,glabels=fsc.component_remap();fnames=sorted(fscope);ftargets={n:set(v)for n,v in fscope.items()};assert not set(fnames)&set(names)
frays.configure(fd,flabels,glabels,fp0);fendpoint0=selected_endpoints(frays,ftargets);fvis0=fsc.actual_camera_support(fsrc,fscope,fremap,frays.detail)


# Existing source Gateway old all115 groups/1152 exact component V/F/UV and physical attributes, no modifier or transform.
gateway_labels={};Gtri={};hostowner={};gc=0
for q in gch['chunks']:
 k=q['chunk'];o=s.objects[k];V,F0,U=arrays_of(o);assert o.matrix_world==Matrix.Identity(4)and not o.modifiers and all(np.array_equal(x,gca[k+'_'+a])for x,a in [(V,'V'),(F0,'F'),(U,'UV')]);labels=np.empty(len(F0),object)
 for z in q['component_ranges']:
  n=z['source_name'];v0=z['vertex_first'];v1=v0+z['vertex_count'];f0=z['triangle_first'];f1=f0+z['triangle_count'];v=V[v0:v1];f=F0[f0:f1]-v0;u=U[f0:f1];assert np.array_equal(v,ga[n+'_V'])and np.array_equal(f,ga[n+'_F'])and np.array_equal(u,ga[n+'_UV']);Gtri[n]=v[f].astype(float);hostowner[n]=k;labels[f0:f1]=n;gc+=1
 for an,i in [('GatewayComponentMin',0),('GatewayComponentMax',1)]:
  a=o.data.attributes[an];assert a.domain=='CORNER' and a.data_type=='FLOAT_VECTOR';b=np.empty((len(o.data.loops),3),dtype='<f4');a.data.foreach_get('vector',b.ravel());assert ad(b)==gp['actual_new_115_chunks'][k]['attribute_SHA'][an]
 gateway_labels[k]=labels
assert gc==1152 and len(gateway_labels)==115
dep=bpy.context.evaluated_depsgraph_get()
def isvolume(o):
 if o.name!='Physical deep street air volume':return False
 n=o.data.materials[0].node_tree.nodes['Material Output'];assert not n.inputs['Surface'].is_linked and n.inputs['Volume'].is_linked;return True
def ev_arrays(ob):
 e=ob.evaluated_get(dep);m=e.to_mesh()
 try:
  m.calc_loop_triangles();return (np.array([tuple(e.matrix_world@v.co)for v in m.vertices],dtype='<f4'),np.array([tuple(t.vertices)for t in m.loop_triangles],dtype='<i4'),np.array([t.polygon_index for t in m.loop_triangles],dtype='<i4'),np.array([t.material_index for t in m.loop_triangles],dtype='<i4'))
 finally:e.to_mesh_clear()

# Broad actual evaluated insertion query all current old objects. Existing Gateway components independently exact and each positive AABB disjoint. No fallback/ignored solids.
glands=np.array([x.min((0,1))for x in Gtri.values()]);ghands=np.array([x.max((0,1))for x in Gtri.values()])
assert all(not ((np.minimum(hi[i],ghands)-np.maximum(lo[i],glands)>1e-6).all(1)).any()for i in range(len(names)))
seen=[]
for ob in s.objects:
 if ob.type not in {'MESH','CURVE'} or isvolume(ob):continue
 e=ob.evaluated_get(dep);bb=np.array([tuple(e.matrix_world@Vector(v))for v in e.bound_box]);d=np.minimum(hi,bb.max(0))-np.maximum(lo,bb.min(0))
 if not (d>=-1e-6).all(1).any():continue
 assert ob.name in gateway_labels,('unarchived evaluated salvage candidate',ob.name)
 V,F0,P0,M0=ev_arrays(ob);k=ob.name
 # Exact latest material-scoped Gateway evaluated polygon indices. Legacy all-zero
 # expectation is only true of original unscoped chunks; geometry and polygon IDs unchanged.
 scoped=latestpf['actual_old_and_new_polygon_indices'];assert len(scoped)==33 and set(scoped)==targets
 if k in scoped:
  row=scoped[k];expected_M=np.asarray(row['changed'],dtype='<i4')
  assert len(expected_M)==len(F0) and np.count_nonzero(row['original'])==0 and set(np.flatnonzero(expected_M))==set(row['selected']) and [slot.material.name for slot in ob.material_slots]==latestpf['actual_expected_new_slots'][k]
 else:expected_M=np.zeros(len(F0),dtype='<i4')
 assert np.array_equal(V,gca[k+'_V'])and np.array_equal(F0,gca[k+'_F']) and np.array_equal(P0,np.arange(len(F0),dtype='<i4')) and np.array_equal(M0,expected_M)
 seen.append(k)
assert seen and len(set(seen))==len(seen)
# Actual old Far regional and Gateway seam V/F/P/M receipt exact.
for q in probe['actual_evaluated_object_records']:
 x=ev_arrays(s.objects[q['name']]);assert all(np.array_equal(v,az[q['key']+'_'+k])for k,v in zip(['V','F','P','M'],x))
fa_dir=W/'far_context_occupancy_probe_source/actual_1798343550209390559';far0=read(fa_dir/'ACTUAL_FAR_OCCUPANCY_RECEIPT.json');fararr=np.load(fa_dir/'ACTUAL_FAR_EVALUATED_OCCUPANCY.npz',allow_pickle=False)
for q in far0['actual_object_records']:
 x=ev_arrays(s.objects[q['name']]);assert all(np.array_equal(v,fararr[q['key']+'_'+k])for k,v in zip(['V','F','P','M'],x))
# Cached evaluated depsgraph once per unchanged scene phase, original origins and full unmodified scene ray semantics.
def detail(origin,direction,L=200):
 o=Vector(origin);d=Vector(direction).normalized();start=o.copy();end=o+d*L
 for _ in range(128):
  rem=(end-o).dot(d)
  if rem<=1e-7:return None
  ok,x,n,i,ob,m=s.ray_cast(dep,o,d,distance=rem)
  if not ok:return None
  if isvolume(ob):o=x+d*.00003;continue
  return {'name':ob.name,'point':list(x),'normal':list(n),'face_index':int(i),'distance':float((x-start).length)}
 raise RuntimeError('full scene ray exhausted')
def same(a,b):
 assert bool(a)==bool(b),(a,b)
 if a:assert a['name']==b['name']and a['face_index']==b['face_index']and np.linalg.norm(np.array(a['point'])-b['point'])<2e-5 and np.linalg.norm(np.array(a['normal'])-b['normal'])<2e-5,(a,b)
def oldsem(h):
 return far_labels[h['name']][h['face_index']]if h and h['name']in far_labels else None
def oldroutes():
 wetrows=pre['actual_320_wet_preserved']['actual_all_320_ray_trace_records']
 # helpers depend on wetrows global in upstream; assign from module if needed
 return [wet(),replay(),mirror_path(),right_routes(),global_available(),old_regional(),north_routes(),local_route(),terminal_routes()]
wetrows=pre['actual_320_wet_preserved']['actual_all_320_ray_trace_records'];northplan=read(W/'north_t_R1_source/SOURCE_PLAN.json');newroads=set('NorthT_'+q['name']for q in northplan['parts']if q['semantic']=='road');north_xy=[(x,y)for x in np.linspace(-12.12,-9.08,9)for y in np.linspace(25.02,27.7,14)]+[(x,y)for x in np.linspace(-24.9,1.9,55)for y in np.linspace(27.78,30.82,9)]+[(x,y)for y in [24.85,24.99,25.01,25.15]for x in np.linspace(-12.12,-9.08,9)]
oldroute0=oldroutes();assert len(oldroute0[6])==657 and len(oldroute0[7])==116 and len(oldroute0[8])==726 and len(oldroute0[1]['wet320'])==320
def far_routes():
 rows=[];road={q['id']for q in fsp['parts']if q['semantic']=='road'};floor={q['id']for q in fsp['parts']if q['semantic']=='floor_plate'}
 samples=[(x,y)for x in np.linspace(-25.2,-30.3,26)for y in np.linspace(27.78,30.82,9)]+[(x,y)for x in np.linspace(-31.82,-28.78,9)for y in np.linspace(29.3,53.55,96)]+[(x,y)for x in np.linspace(-30.3,1.9,110)for y in np.linspace(52.03,55.07,9)]
 for x,y in samples:
  h=detail([x,y,2.2],[0,0,-1],2.6);assert h and oldsem(h)in road and abs(h['point'][2]+.05)<2e-5 and detail([x,y,h['point'][2]+.025],[0,0,1],2.1)is None;rows.append(h)
 for q in fsp['actual_ground_door_intent']:
  side=q['side'];u,U=q['u'];z,Z=q['z'];x,X,y,Y=q['wall_datum']
  for a in np.linspace(u+.055,U-.055,9):
   for h in np.linspace(z+.15,min(Z-.05,z+2.02),9):
    if side in('N','S'):yy=Y if side=='N'else y;o=[a,yy-.22,h];d=[0,1,0]
    else:xx=X if side=='E'else x;o=[xx-.22,a,h];d=[1,0,0]
    assert detail(o,d,.44)is None
 for q in fsp['roof_planes']:
  L,X,hy,Hy=q['hole'];z=q['level_top']
  for x in np.linspace(L+.08,X-.08,5):
   y=hy-.12;h=detail([x,y,z+.20],[0,0,-1],.35);assert h and oldsem(h)in floor and abs(h['point'][2]-z)<2e-5 and detail([x,y,z+.025],[0,0,1],2.0)is None;rows.append(h)
 for q in fsp['physical_access']:
  L,X,hy,Hy=q['hole'];za,zb=q['rail_interval']
  for x in np.linspace(L+.10,X-.10,4):
   for y in np.linspace(hy+.04,Hy-.16,4):assert detail([x,y,za+.08],[0,0,1],zb-za-.16)is None
 return rows
farroute0=far_routes();assert len(farroute0)==2128
# Original former gray roof and street rays baseline from current stable Far, plus actual gray player-eye 2172 no solid.
opt=read(GS/'OLD_OPTICS_SOURCE_AUDIT.json');sample=read(fa_dir/'ROOF_WHITE_SAMPLE.json');roofeye=np.array(sample['eye_world']);roofold=fp['actual_white_roof_2079_old_no_hit_replayed_and_new_rows'];white=sample['rows'];assert len(white)==2079
roofbefore=[]
for q,b in zip(white,roofold):
 h=detail(roofeye,q['direction_world']);
 if b['actual']:same(h,b['actual'])
 else:
  ex=opt['roof_rows'][len(roofbefore)]['new_source'];assert (h is None and ex is None)or(h is not None and ex is not None and gateway_labels[h['name']][h['face_index']]in ex[1] and abs(h['distance']-ex[0])<.003)
 roofbefore.append(h)
fixed=read(W/'baseline/WEST_STREET_OIDN.png.frame.json');streeteye=np.array(fixed['matrix_world'])[:3,3];streetrows=occ['actual_white_ray_rows'];streetbefore=[]
for q,b in zip(streetrows,pf['actual_1649_terminal_white_same_first_owner_and_point']):
 h=detail(streeteye,q['direction_world']);assert h
 if b:eqhit([h['name'],h['point']],b[0])
 else:assert h['name']in far_labels
 streetbefore.append(h)
assert len(streetbefore)==1649

heroeye=np.array(ff['frames']['FAR_R2_SUPPORTED_PLAYER_EYE.png']['camera_matrix'])[:3,3];herorows=probe['actual_hero_gray_ray_rows'];herobefore=[]
for q,b in zip(herorows,gp['actual_2172_hero_prior_no_solid_1956_source_actual_new']):
 assert q['yx']==b['yx'];h=detail(heroeye,q['direction_world']);same(h,b['actual']);herobefore.append(h)
assert len(herobefore)==2172
oldwalk=probe['actual_old_north_walk_seam_support_68']
def old_seam():
 for q in oldwalk:
  x,y=q['xy'];h=detail([x,y,.35],[0,0,-1],.75);b=q['actual_support'];assert h and h['name']==b['name']and h['face_index']==b['face_index']and np.linalg.norm(np.array(h['point'])-b['world_hit'])<2e-5 and detail([x,y,.025],[0,0,1],2.1)is None

old_seam()
def semantic(h):return gateway_labels[h['name']][h['face_index']]if h and h['name']in gateway_labels else None
# Reuse exact Gateway source path sample function in separate isolated scope, compare all original sampled support points after insertion.
def gateway_routes():
 Y=gsrc['exact_old_seam_y'];samples=[];route_records=[]
 for x in np.linspace(-31.82,-28.78,17):
  for y in np.linspace(Y+.015,Y+1.25-.015,11):samples.append((x,y,-.05*(y-Y)/1.25,'Road_ShallowRamp'))
 for x in np.linspace(-31.82,-28.78,17):
  for y in np.linspace(Y+1.25+.02,66.08,44):samples.append((x,y,-.05,'Road_Longitudinal'))
 for x in np.linspace(-31.82,-18.28,70):
  for y in np.linspace(66.18,69.22,17):samples.append((x,y,-.05,'Road_EastDogleg'))
 for x in np.linspace(-21.32,-18.28,17):
  for y in np.linspace(69.32,75.92,34):samples.append((x,y,-.05,'Road_EastTurn'))
 for x,y,z,n in samples:
  h=detail([x,y,.35],[0,0,-1],.8);assert h and abs(h['point'][2]-z)<3e-5 and semantic(h)=='GatewayR4_'+n and detail([x,y,z+.025],[0,0,1],5.47)is None,(x,y,z,n,h);route_records.append(h)
 env=read(W/'far_gateway_R3_envelope_source/GATEWAY_ENVELOPE_PLAN.json')['conditional_envelopes'];wall={'WestPlant':env['west_plant_forecourt'],'EastExchange':env['east_exchange_podium'],'TerminalDogleg':env['terminal_dogleg_mass'],'EastRemoteProcess':env['east_secondary_mass_distant']};doors=threshold=bridge=0
 for q in gsrc['openings']:
  if q['kind']!='ground_service_access':continue
  b=wall[q['tag']];side=q['side'];u,U=q['u'];x0,y0,_=b[0];x1,y1,_=b[1];f=y0 if side=='S'else y1 if side=='N'else x0 if side=='W'else x1;sgn=-1 if side in ('S','W')else 1
  for a in np.linspace(u+.14,U-.14,7):
   for h in np.linspace(.31,2.20,7):
    o=[a,f+sgn*.22,h]if side in ('N','S')else[f+sgn*.22,a,h];d=[0,-sgn,0]if side in('N','S')else[-sgn,0,0];assert detail(o,d,.46)is None;doors+=1
   for v in np.linspace(-.22,.66,7):
    x,y=(a,f+sgn*v)if side in('N','S')else(f+sgn*v,a);z=.18 if v<0 else .18*(1-v/.70)
    h=detail([x,y,.45],[0,0,-1],.8);assert h and semantic(h) and abs(h['point'][2]-z)<3e-5 and detail([x,y,z+.025],[0,0,1],2.1)is None;threshold+=1;route_records.append(h)
 for x in np.linspace(-33.25,-27.35,35):
  for y in np.linspace(61.53,63.07,9):
   h=detail([x,y,6.55],[0,0,-1],.5);assert h and abs(h['point'][2]-6.30)<2e-5 and semantic(h) in ['GatewayR4_Bridge_MainDeck','GatewayR4_WestPlant_Slab_6p30','GatewayR4_EastExchange_Slab_6p30']and detail([x,y,6.325],[0,0,1],2.1)is None;bridge+=1;route_records.append(h)
 assert len(samples)==2703 and doors==threshold==294 and bridge==315
 # Supplemental supported street eye under connection, exact actual support/clearance.
 ce=[-30.3,59.35,1.62];support=[]
 for dx,dy in [(0,0),(.18,0),(-.18,0),(0,.18),(0,-.18)]:
  x,y=ce[0]+dx,ce[1]+dy;h=detail([x,y,.35],[0,0,-1],.8);assert semantic(h)=='GatewayR4_Road_Longitudinal' and abs(h['point'][2]+.05)<2e-5 and detail([x,y,.025],[0,0,1],2.1)is None;support.append(h);route_records.append(h)
 return route_records

gw0=gateway_routes();assert len(gw0)==3317 and all(h is not None for h in gw0)
print('SALVAGE_EXACT_GATEWAY_PREDECESSOR_PASS',len(oldnames),gc,len(seen),len(gw0),flush=True)
# Verify actual old supporting triangles from measured source contacts. New Blender geometry immutable and native normals exact.
contact=read(S/'EXACT_CONTACTS.json');assert contact['root_count']==48
helpers(GS/'audit.py',{'cross','polygon_area','clip'})
def facearea(a,b,axis,z):
 dims=[i for i in range(3)if i!=axis];a=[t[:,dims]for t in a if np.max(np.abs(t[:,axis]-z))<1e-6];b=[t[:,dims]for t in b if np.max(np.abs(t[:,axis]-z))<1e-6];return sum(clip(x,y)for x in a for y in b)
preseats=[]
for n,old,kind,v in contact['actual_planned_host_exact_contacts']:
 assert old in Gtri;V=ar[n+'_V'];z=float(V[:,2].min());T0=Gtri[old];hostz=float(T0[:,:,2].max());assert abs(hostz-z)<1e-6
 if kind=='exact donor min-z vertex seat':
  Q=V[abs(V[:,2]-z)<1e-6];assert len(Q)==v
  for pos in Q:
   h=detail(pos+[0,0,.06],[0,0,-1],.15);assert h and semantic(h)==old and abs(h['point'][2]-z)<2e-5,(n,old,h)
 else:
  Q=V[ar[n+'_F']].astype(float);area=facearea(Q,T0,2,z);assert abs(area-v)<1e-8 and area>0
 preseats.append([n,old,kind,v])
assert len(preseats)==18
# Existing source role graph use required. Exact official native donor normal/ARM only new two image identities.
bag=bag_material(REC,oldimages);normals=np.load(H/'DONOR_NORMALS.npz',allow_pickle=False)
col=bpy.data.collections.new('GatewaySalvageR1_Measured_Service_Dressing');s.collection.children.link(col);geom={};newnames=set();newT={}
for n,q in parts.items():
 v=ar[n+'_V'];f=ar[n+'_F'];u=ar[n+'_UV'];assert n not in oldnames and len(f)<=17000
 m=bpy.data.meshes.new(n+'_mesh');m.from_pydata(v.tolist(),[],f.tolist());m.update();o=bpy.data.objects.new(n,m);col.objects.link(o);mat=role_material(n,q['role'],bag);m.materials.append(mat);uv=m.uv_layers.new(name='ScanMetricPBR')
 for i,xy in enumerate(u.reshape(-1,2)):uv.data[i].uv=xy
 attrs={}
 if q['role']!='trashbag_cc0':
  for an,idx in [('GatewayComponentMin',0),('GatewayComponentMax',1)]:
   a=m.attributes.new(an,'FLOAT_VECTOR','CORNER');x=np.broadcast_to(np.asarray(q['bounds'][idx],dtype='<f4'),(len(m.loops),3)).copy();a.data.foreach_set('vector',x.ravel());got=np.empty_like(x);a.data.foreach_get('vector',got.ravel());assert np.array_equal(x,got);attrs[an]=ad(got)
 normalreceipt=None
 if q['role']=='trashbag_cc0':
  for po in m.polygons:po.use_smooth=True
  target=normals[n+'_N'].reshape(-1,3);m.normals_split_custom_set(target.tolist());m.update()
  actual=np.asarray([tuple(x.vector)for x in m.corner_normals],dtype='<f4');dot=np.sum(actual*target,axis=1);assert len(actual)==len(target) and float(dot.min())>.9999
  normalreceipt={'native_target_sha256':ad(target),'actual_encoded_loop_normal_sha256':ad(actual),'min_dot':float(dot.min()),'max_component_error':float(abs(actual-target).max())}
 V,F0,U=arrays_of(o);assert o.matrix_world==Matrix.Identity(4)and np.array_equal(V,v)and np.array_equal(F0,f)and np.array_equal(U,u)
 m.calc_tangents(uvmap='ScanMetricPBR');td=[];sgs=[]
 if normalreceipt:
  for j,t in enumerate(F0):
   x=V[t].astype(float);g=U[j].astype(float);D=np.stack([g[1]-g[0],g[2]-g[0]]);T0,B0=np.linalg.solve(D,np.stack([x[1]-x[0],x[2]-x[0]]))
   for i in m.polygons[j].loop_indices:
    a=np.array(m.loops[i].tangent);N=np.array(m.corner_normals[i].vector);assert np.isfinite(a).all()and abs(np.linalg.norm(a)-1)<1e-4 and abs(a@N)<1e-4
    # Native Mikk smooth tangent sign is UV orientation (geometric-face determinant), including exact donor's eleven native split normals opposed to face. Preserve donor normals; no false per-face tangent identity.
    sg=float(np.sign(np.linalg.det(D)));assert sg!=0;sgs.append(float(m.loops[i].bitangent_sign)==sg)
  assert all(sgs),(n,sum(sgs),len(sgs));td=[1.]
 else:
  for j,t in enumerate(F0):
   x=V[t].astype(float);g=U[j].astype(float);D=np.stack([g[1]-g[0],g[2]-g[0]]);T0,B0=np.linalg.solve(D,np.stack([x[1]-x[0],x[2]-x[0]]));N=np.cross(x[1]-x[0],x[2]-x[0]);N/=np.linalg.norm(N);T0/=np.linalg.norm(T0);sg=float(np.sign(np.dot(np.cross(N,T0),B0)))
   for i in m.polygons[j].loop_indices:td.append(float(np.array(m.loops[i].tangent)@T0));sgs.append(float(m.loops[i].bitangent_sign)==sg)
  assert min(td)>.9999 and all(sgs)
 newT[n]=V[F0].astype(float);newnames.add(n);geom[n]={'digest':objstate(o),'material':mat.name,'V_sha256':ad(V),'F_sha256':ad(F0),'UV_sha256':ad(U),'attributes':attrs,'native_normals':normalreceipt,'triangles':len(F0),'flat_tangent_min_dot':None if normalreceipt else min(td),'tangent_sign_count':len(sgs)}
assert len(newnames)==48 and sum(q['triangles']for q in geom.values())==31930
# Exact new source seat replay from actual arrays, only intended positive pair preserved; no unsupported procedural bag or vertex substitution.
for n,m,a in contact['new_opposed_face_contacts']:
 qa=np.array(parts[n]['bounds']);qb=np.array(parts[m]['bounds']);d=np.minimum(qa[1],qb[1])-np.maximum(qa[0],qb[0]);axis=int(np.argmin(abs(d)));z=(min(qa[1,axis],qb[1,axis])+max(qa[0,axis],qb[0,axis]))/2
 assert abs(facearea(newT[n],newT[m],axis,z)-a)<1e-8
for n,m,depth in contact['declared_positive_seat']:
 qa=np.array(parts[n]['bounds']);qb=np.array(parts[m]['bounds']);assert (np.minimum(qa[1],qb[1])-np.maximum(qa[0],qb[0])>1e-6).all()and depth>1e-6
assert len(contact['new_opposed_face_contacts'])==51 and len(contact['declared_positive_seat'])==1
bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get()
def unchanged():
 assert set(s.objects.keys())==oldnames|newnames and all(objstate(s.objects[n])==v for n,v in oldobjects.items())and oldmats=={n:matstate(bpy.data.materials[n])for n in oldmats}and world==nodestate(s.world.node_tree)
 assert oldgroups=={n:sorted(o.name for o in bpy.data.collections[n].objects)for n in oldgroups}and oldvis=={n:(s.objects[n].hide_get(),s.objects[n].visible_get(),s.objects[n].hide_viewport,s.objects[n].hide_render)for n in oldnames}
 assert canonical_capture(sorted(oldmats),sorted(canonical0['groups']))==canonical0 and regional_exact()==reg0 and oldretention=={n:bool(bpy.data.materials[n].use_fake_user)for n in oldretention}
 raw,view=realimages();assert all(raw[n]==v for n,v in oldimages.items()) and set(raw)-set(oldimages)=={'GatewaySalvageR1_CC0_Trashbag_normal','GatewaySalvageR1_CC0_Trashbag_arm'} and len(raw)==61
 assert s.camera==oldcam
 return raw
allimages=unchanged();print('SALVAGE_ACTUAL_ARRAYS_NATIVE_NORMALS_AND_CONTACTS_PASS',len(newnames),len(preseats),flush=True)
assert oldroutes()==oldroute0
for a,b in zip(far_routes(),farroute0):same(a,b)
for a,b in zip(gateway_routes(),gw0):same(a,b)
old_seam()
# Fixed roof + West prior rays no source salvage hits. Full scene exact same owners/positions.
for q,b in zip(white,roofbefore):same(detail(roofeye,q['direction_world']),b)
for q,b in zip(streetrows,streetbefore):same(detail(streeteye,q['direction_world']),b)
# Exact actual historical Gateway hero rays may change only where actual source candidate is physically closer. Prove old behind via all new hidden original origin, restore exact.
Ts=[newT[n]for n in names];helpers(GS/'route_audit.py',{'hit'})
heroafter=[];changed=0
for q,b in zip(herorows,herobefore):
 ex=hit(heroeye,q['direction_world']);h=detail(heroeye,q['direction_world'])
 if ex and (b is None or ex[0]<b['distance']-.002):
  assert h and h['name']in ex[1]and abs(h['distance']-ex[0])<.003,(q,h,ex);changed+=1
 else:same(h,b)
 heroafter.append({'yx':q['yx'],'actual':h,'source_expected':ex})
# Original actual hero subset had source forecast only two possible near points full17376; fail closed broader insertion.
assert changed<=2
for n in newnames:s.objects[n].hide_set(True)
bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get()
for q,b in zip(herorows,herobefore):same(detail(heroeye,q['direction_world']),b)
for n in newnames:s.objects[n].hide_set(False)
bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get()
for q,b in zip(herorows,heroafter):same(detail(heroeye,q['direction_world']),b['actual'])
allimages=unchanged();allcanon=canonical_capture(sorted(bpy.data.materials.keys()),sorted(canonical0['groups']));assert all(allcanon['materials'][n]==v for n,v in canonical0['materials'].items())and allcanon['groups']==canonical0['groups']and allcanon['world']==canonical0['world']and set(allcanon['materials'])-set(canonical0['materials'])=={bag.name}
assert bag.users==7 and len(allimages)==61 and sha(model)==p['model_sha256']
latest_after,native_delta=additive_native_delta(p,latest,geom)
write(O/'ACTUAL_FULL_NATIVE_CANDIDATE.json',latest_after);write(O/'ACTUAL_LATEST_MATERIAL_NATIVE_DELTA.json',native_delta)
write(O/'ACTUAL_PREFLIGHT.json',{'state':'ACTUAL_GATEWAY_SALVAGE_TECHNICAL_SAVE_NOT_RENDER_NOT_ART','exact_input_sha256':sha(model),'actual_old_object_digests':oldobjects,'actual_old_canonical_graphs':canonical0,'actual_all_canonical_graphs':allcanon,'actual_old_material_fake_flags':oldretention,'actual_old_real_image_bytes':oldimages,'actual_all_real_images':allimages,'actual_scene_thread_settings':{'mode':s.render.threads_mode,'threads':s.render.threads},'actual_old_115_groups_1152_source_components_verified':True,'actual_old_44_groups_4302_source_components_verified':True,'actual_old_150_27_2_evaluated_preserved':True,'actual_old_broad_salvage_candidate_objects':seen,'actual_new_48':geom,'actual_18_exact_host_seats':preseats,'actual_51_opposed_and_one_positive_input_replay':True,'actual_old_routes_320_wet_32_shutter_lens_mirror_1649_street_2079_roof_68_seam_preserved':True,'actual_gateway_2703_294_294_315_plus_eye5_preserved':True,'actual_2172_hero_old_only_recast_and_restored':heroafter,'actual_hero_new_nearer_count':changed})
print('SALVAGE_ACTUAL_PREFLIGHT_COMPLETE',changed,flush=True)
def install_far_after_salvage():
 from r4_material_install import verify_declared_graph
 from rna_signatures import graph_snapshot
 s=bpy.context.scene;scope=fscope;names=fnames
 immutable_target=fsc.immutable_target;indices=fsc.indices;tangent_receipt=fsc.tangent_receipt;clone_name=fgi.clone_name;build_clone=fgi.build_clone
 old={};tangent={};original_slots={};orig_indices={}
 assert selected_endpoints(frays,ftargets)==fendpoint0 and fsc.actual_camera_support(fsrc,fscope,fremap,frays.detail)==fvis0, 'actual salvage must leave ALL Far source visibility and protected endpoint witnesses exact'
 before=fsv.full_capture();assert before==latest_after,'independent capture of exact intermediate additive salvage state'
 for n in names:
  o=s.objects[n];old[n]=immutable_target(o);orig_indices[n]=indices(o);original_slots[n]=[x.material.name for x in o.material_slots];need(len(original_slots[n])==1 and set(orig_indices[n])=={0},'all exact original one-slot Far source');tangent[n]=tangent_receipt(o,scope[n]);need(immutable_target(o)==old[n],'read-only tangent check preserved raw signatures')
 # No mutation before all actual physical/optical/source support and predecessor checks pass.
 clones={};clone_rec={};expected_clones={};changed_indices={};expected_slots={}
 for n in names:
  o=s.objects[n];m=o.data;oldmat=m.materials[0];rows=scope[n];kinds={clone_name(r):r for r in rows.values()};expected_clones[n]=sorted(kinds)
  need(o.active_material_index==0,'original active slot zero');
  for key in sorted(kinds):
   r=kinds[key];need(oldmat.name=='FarR2_'+r['old_role'],'exact actual source role');
   if key not in clones:
    mm,rr=build_clone(oldmat,r);need(mm.name==key,'exact clone identity');clones[key]=mm;clone_rec[key]=rr
   else:need(clone_rec[key]['old_material']==oldmat.name and clone_rec[key]['source_parameters']==r['parameters'],'same exact clone recipe only')
   m.materials.append(clones[key]);need(m.materials[-1].name==key,'actual appended dedicated clone slot')
  o.active_material_index=0;slots=[x.material.name for x in o.material_slots];need(slots==original_slots[n]+expected_clones[n],'exact appended slot names');expected_slots[n]=slots;expected=list(orig_indices[n])
  for pi,r in rows.items():
   k=slots.index(clone_name(r));need(k>0,'new slot index');expected[pi]=k;m.polygons[pi].material_index=k
  m.update();need(indices(o)==expected and immutable_target(o)==old[n],'only exact selected polygon material IDs changed');changed_indices[n]={'original':orig_indices[n],'changed':expected,'selected':sorted(rows)}
  need(tangent_receipt(o,rows)==tangent[n],'actual same exact source tangent/sign after material assignment')

 bpy.context.view_layer.update();fsv.actual_old_regions(fd);after=fsv.full_capture()
 assert before['exact_real_empty_viewer_presence']==after['exact_real_empty_viewer_presence']
 delta=delta_for_61(fsv,before,after,names,clone_rec,expected_clones)
 assert selected_endpoints(frays,ftargets)==fendpoint0 and fsc.actual_camera_support(fsrc,fscope,fremap,frays.detail)==fvis0
 for n,q in clone_rec.items():need(graph_snapshot(clones[n])==q['new_graph']and verify_declared_graph(clones[n],q['new_graph_contract'])==q['actual_declared_graph'],'actual new declared exact clone graph')
 write(O/'COMBINED_FINAL_CANONICAL.json',after)
 write(O/'FAR_COMBINED_SCOPE.json',{'target_non_material_state':old,'target_tangent_parity':tangent,'old_new_indices':changed_indices,'original_slots':original_slots,'expected_slots':expected_slots,'graph_clones':clone_rec,'scope_delta':delta,'source_remap':fremap,'source_visibility':fvis0,'protected_endpoints':fendpoint0})
 print('COMBINED_FAR_SCOPE_PASS',len(clone_rec),flush=True)
install_far_after_salvage()

dst=O/'GATEWAY_FAR_SALVAGE_COMBINED_EDITABLE.blend';bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=True,copy=True);assert sha(model)==p['model_sha256']
write(O/'FINAL_ACTUAL_RECEIPT.json',{'state':'ACTUAL_GATEWAY_FAR_SALVAGE_COMBINED_CANONICAL_EDITABLE_REOPEN_REQUIRED_NOT_ART','combined_plan_sha256':sha(CP),'combined_canonical_sha256':sha(O/'COMBINED_FINAL_CANONICAL.json'),'far_scope_sha256':sha(O/'FAR_COMBINED_SCOPE.json'),'model_sha256':sha(dst),'bytes':dst.stat().st_size,'exact_input_sha256':sha(model),'actual_preflight_sha256':sha(O/'ACTUAL_PREFLIGHT.json'),'dynamic_plan_sha256':sha(P),'old_input_unchanged':True,'scope':'Actual canonical geometry only; independent reopen required before any separately authorized render.'})
print('SALVAGE_CANONICAL_COMPLETE',flush=True)
