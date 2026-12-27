"""Stable Far R2 -> candidate Gateway R4, exact old/new geometry, route and rays. Canonical save only; no render."""
import bpy,numpy as np,json,os,hashlib,ast,runpy,zipfile,sys
from pathlib import Path
from mathutils import Matrix,Vector
H=Path(__file__).resolve().parent;W=H.parent;REC=W.parent;S=W/'far_gateway_R4_structured_source';sys.path.insert(0,str(H))
from materials import make_material,component_attributes
def sha(p):return hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()
def read(p):return json.load(open(p))
def write(p,d):
 with Path(p).open('x')as f:json.dump(d,f,indent=2,sort_keys=True);f.flush();os.fsync(f.fileno())
def ad(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
P=Path(os.environ['FLOORFALL_GATEWAY_R4_PLAN']);assert sha(P)==os.environ['FLOORFALL_GATEWAY_R4_PLAN_SHA256'];p=read(P);assert p['state']=='SEALED_GATEWAY_R4_ON_STABLE_FAR_CANONICAL_SAVE_NO_RENDER_NOT_LAUNCHED'
assert bpy.app.version==(4,3,2) and sha(bpy.app.binary_path)==p['binary_sha256']
model=Path(p['model']);assert Path(bpy.data.filepath).resolve()==model and sha(model)==p['model_sha256'];O=Path(p['out']);assert O==P.parent and not list(O.glob('*.blend'))and not list(O.glob('*.png'))
for n,q in p['pins'].items():
 x=REC/n;assert x.is_file()and not x.is_symlink()and x.stat().st_size==q['bytes']and sha(x)==q['sha256'],n
F=Path(p['far_dir']);A=Path(p['gateway_probe_dir']);ff=read(F/'FINAL_ACTUAL_RECEIPT.json');fr=read(F/'INDEPENDENT_REOPEN_V2.json');fp=read(F/'ACTUAL_PREFLIGHT.json');probe=read(A/'ACTUAL_GATEWAY_OCCUPANCY_RECEIPT.json');az=np.load(A/'ACTUAL_GATEWAY_EVALUATED_OCCUPANCY.npz',allow_pickle=False)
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
oldnames=set(s.objects.keys());oldobjects={n:objstate(s.objects[n])for n in oldnames};oldmats={m.name:matstate(m)for m in bpy.data.materials};world=nodestate(s.world.node_tree);oldgroups={c.name:sorted(o.name for o in c.objects)for c in bpy.data.collections};oldvis={n:(s.objects[n].hide_get(),s.objects[n].visible_get(),s.objects[n].hide_viewport,s.objects[n].hide_render)for n in oldnames}
oldretention={n:bool(bpy.data.materials[n].use_fake_user)for n in oldmats}
assert all(oldobjects[n]==v for n,v in fp['actual_old_object_digests'].items())and all(oldobjects[n]==v['digest']for n,v in fp['actual_new_chunk_meshes'].items())
assert oldnames==set(fp['actual_old_object_digests'])|set(fp['actual_new_chunk_meshes'])|set(fp['actual_new_pale_physical_lights'])and len(oldnames)==10094
assert all(oldretention[n]==v for n,v in fp['actual_old_material_fake_user_flags'].items())
canonical_capture=runpy.run_path(str(W/'north_terminal_R2_actual_binder/canonical_graph.py'))['capture'];canonical0=canonical_capture(sorted(oldmats));assert canonical0==fp['actual_all_canonical_material_world_groups']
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
oldimages,oldviewer=realimages();assert oldimages==fr['actual_image_bytes'] and len(oldimages)==59 and oldviewer and 'Render Result' not in canonical0['image_identity_cache']
src=read(S/'GATEWAY_PLAN.json');ch=read(S/'GATEWAY_CHUNK_PLAN.json');matplan=read(S/'MATERIAL_PLAN.json');ar=np.load(S/'GATEWAY_ARRAYS.npz',allow_pickle=False);ca=np.load(S/'GATEWAY_CHUNKS.npz',allow_pickle=False);parts=src['parts'];names=list(parts);lo=np.array([q['bounds'][0]for q in parts.values()]);hi=np.array([q['bounds'][1]for q in parts.values()]);assert len(parts)==1152 and len(ch['chunks'])==115
contacts=read(S/'CONTACT_AUDIT.json');seats=read(S/'ACTUAL_OLD_OCCUPANCY_SOURCE_REBIND.json');opt=read(S/'OLD_OPTICS_SOURCE_AUDIT.json');assert not contacts['undeclared_positive_pairs']and not contacts['unrooted']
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
# Exact new broad query re-evaluate two old candidates; old prior broad 27 retained separately via exact evaluated arrays.
zones=probe['actual_query_zones'];known={r['name']:r for r in probe['actual_evaluated_object_records']};dep=bpy.context.evaluated_depsgraph_get();seen=set();old_tri={}
def isvolume(o):
 if o.name!='Physical deep street air volume':return False
 n=o.data.materials[0].node_tree.nodes['Material Output'];assert not n.inputs['Surface'].is_linked and n.inputs['Volume'].is_linked;return True
def ev_arrays(ob):
 e=ob.evaluated_get(dep);m=e.to_mesh()
 try:
  m.calc_loop_triangles();return (np.array([tuple(e.matrix_world@v.co)for v in m.vertices],dtype='<f4'),np.array([tuple(t.vertices)for t in m.loop_triangles],dtype='<i4'),np.array([t.polygon_index for t in m.loop_triangles],dtype='<i4'),np.array([t.material_index for t in m.loop_triangles],dtype='<i4'))
 finally:e.to_mesh_clear()
for ob in s.objects:
 if ob.type not in {'MESH','CURVE'}or isvolume(ob):continue
 e=ob.evaluated_get(dep);bb=np.array([tuple(e.matrix_world@Vector(v))for v in e.bound_box])
 if not any((bb.max(0)>=a).all()and (bb.min(0)<=b).all()for a,b in zones.values()):continue
 assert ob.name in known,('unexpected actual broad candidate',ob.name);r=known[ob.name];x=ev_arrays(ob);V,F0=x[:2]
 assert all(np.array_equal(v,az[r['key']+'_'+k])for k,v in zip(['V','F','P','M'],x));assert not ((np.minimum(hi,V.max(0))-np.maximum(lo,V.min(0))>0).all(1)).any()
 seen.add(ob.name);old_tri[ob.name]=V[F0]
assert seen==set(known)and sum(len(x)for x in old_tri.values())==96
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
sample=read(fa_dir/'ROOF_WHITE_SAMPLE.json');roofeye=np.array(sample['eye_world']);roofold=fp['actual_white_roof_2079_old_no_hit_replayed_and_new_rows'];white=sample['rows'];assert len(white)==2079
roofbefore=[]
for q,b in zip(white,roofold):
 h=detail(roofeye,q['direction_world']);same(h,b['actual']);roofbefore.append(h)
fixed=read(W/'baseline/WEST_STREET_OIDN.png.frame.json');streeteye=np.array(fixed['matrix_world'])[:3,3];streetrows=occ['actual_white_ray_rows'];streetbefore=[]
for q,b in zip(streetrows,pf['actual_1649_terminal_white_same_first_owner_and_point']):
 h=detail(streeteye,q['direction_world']);assert h
 if b:eqhit([h['name'],h['point']],b[0])
 else:assert h['name']in far_labels
 streetbefore.append(h)
assert len(streetbefore)==1649
heroeye=np.array(ff['frames']['FAR_R2_SUPPORTED_PLAYER_EYE.png']['camera_matrix'])[:3,3];herorows=probe['actual_hero_gray_ray_rows'];assert len(herorows)==2172 and all(detail(heroeye,q['direction_world'])is None for q in herorows)
oldwalk=probe['actual_old_north_walk_seam_support_68']
def old_seam():
 for q in oldwalk:
  x,y=q['xy'];h=detail([x,y,.35],[0,0,-1],.75);b=q['actual_support'];assert h and h['name']==b['name']and h['face_index']==b['face_index']and np.linalg.norm(np.array(h['point'])-b['world_hit'])<2e-5 and detail([x,y,.025],[0,0,1],2.1)is None
old_seam();print('GATEWAY_R4_PREDECESSOR_PASS',len(oldnames),len(roofbefore),len(streetbefore),len(herorows),flush=True)
# New graphs and source-exact grouped mesh geometry/UV with physical weather component bounds.
look={(v['sha256'],v['colorspace']):bpy.data.images[n]for n,v in oldimages.items()if v['kind']in {'external','packed'}}
mats={};col=bpy.data.collections.new('Gateway_R4_Connected_Industry');s.collection.children.link(col);geom={};face_owner={};componentV={};componentF={};newnames=set()
for q in ch['chunks']:
 k=q['chunk'];name=k;assert name not in oldnames
 mk=(q['family'],q['role'])
 if mk not in mats:mats[mk]=make_material(*mk,matplan,look)
 V=ca[k+'_V'];F0=ca[k+'_F'];U=ca[k+'_UV'].reshape(-1,2);m=bpy.data.meshes.new(name+'_mesh');m.from_pydata(V.tolist(),[],F0.tolist());m.update();ob=bpy.data.objects.new(name,m);col.objects.link(ob);m.materials.append(mats[mk]);u=m.uv_layers.new(name='ScanMetricPBR')
 for i,v in enumerate(U):u.data[i].uv=v
 v,f,uv0=arrays_of(ob);assert ob.matrix_world==Matrix.Identity(4)and np.array_equal(v,V)and np.array_equal(f,F0)and np.array_equal(uv0,U.reshape(-1,3,2))and len(f)<=17000
 attrs=component_attributes(m,q['component_ranges'],parts,f);m.calc_tangents(uvmap='ScanMetricPBR');td=[];sgs=[]
 for j,t in enumerate(f):
  x=v[t].astype(float);g=uv0[j].astype(float);D=np.stack([g[1]-g[0],g[2]-g[0]]);T,B=np.linalg.solve(D,np.stack([x[1]-x[0],x[2]-x[0]]));N=np.cross(x[1]-x[0],x[2]-x[0]);N/=np.linalg.norm(N);T/=np.linalg.norm(T);sg=float(np.sign(np.dot(np.cross(N,T),B)))
  for i in m.polygons[j].loop_indices:td.append(float(np.array(m.loops[i].tangent)@T));sgs.append(float(m.loops[i].bitangent_sign)==sg)
 assert min(td)>.9999 and all(sgs),(name,min(td));labels=np.empty(len(f),object)
 for z in q['component_ranges']:
  n0=z['source_name'];v0=z['vertex_first'];v1=v0+z['vertex_count'];f0=z['triangle_first'];f1=f0+z['triangle_count'];assert n0 not in componentV
  a,b,c=v[v0:v1],f[f0:f1]-v0,uv0[f0:f1];assert np.array_equal(a,ar[n0+'_V'])and np.array_equal(b,ar[n0+'_F'])and np.array_equal(c,ar[n0+'_UV']);labels[f0:f1]=n0;componentV[n0]=a;componentF[n0]=b
 face_owner[name]=labels;newnames.add(name);geom[name]={'digest':objstate(ob),'material':mats[mk].name,'V_sha256':ad(v),'F_sha256':ad(f),'UV_sha256':ad(uv0),'attribute_SHA':{a:ad(b)for a,b in attrs.items()},'component_count':len(q['component_ranges']),'triangles':len(f),'actual_tangent_dot_min':min(td)}
assert len(newnames)==115 and set(componentV)==set(parts)and sum(x['triangles']for x in geom.values())==14172
# Mathematical contact parity from actual exact source component triangles; no authored geometry substitutions.
T=[componentV[n][componentF[n]].astype(float)for n in names];nameidx={n:i for i,n in enumerate(names)}
helpers(S/'audit.py',{'cross','polygon_area','clip','coplanar_area','declare'})
part=parts
for q in contacts['opposite_face_seats']:
 i,j=nameidx[q['a']],nameidx[q['b']];axis=q['axis'];z=(min(hi[i,axis],hi[j,axis])+max(lo[i,axis],lo[j,axis]))/2
 actual=coplanar_area(i,j,axis,z);assert abs(actual-q['area'])<1e-8,(q,actual)
for q in contacts['positive_seats']:
 i,j=nameidx[q['a']],nameidx[q['b']];d=np.minimum(hi[i],hi[j])-np.maximum(lo[i],lo[j]);assert (d>1e-6).all()and declare(i,j)and q['depth_m']>1e-6
# Actual identical geometry input to source convex hull physical seat proof; verify exact source kept and no unrooted.
assert len(contacts['positive_seats'])==455 and len(contacts['opposite_face_seats'])==1810
oldareas=[]
for q in seats['exact_old_opposed_triangle_face_contacts']:
 t=old_tri[q['old_object']][q['old_actual_triangle']].astype(float);n=componentV[q['new_part']][componentF[q['new_part']][q['new_source_triangle']]].astype(float)
 a=np.cross(t[1]-t[0],t[2]-t[0]);b=np.cross(n[1]-n[0],n[2]-n[0]);assert a@b<0 and np.max(abs(t[:,1]-n[0,1]))<2e-6 and np.max(abs(n[:,1]-n[0,1]))<2e-6
 area=clip(t[:,[0,2]],n[:,[0,2]]);assert abs(area-q['area_m2'])<1e-8;oldareas.append({**q,'actual_exact_area_m2':area})
assert len(oldareas)==19
lights={}
for q in src['physical_practicals']:
 n=q['lens'];assert parts[n]['role']=='glow_a';a,b=np.array(parts[n]['bounds']);c=(a+b)/2;target=np.array(q['source_center_world_m'])
 # Declared area-light center is exactly 2mm below physical lens underside, not its volume midpoint.
 half=np.asarray(q['area_m'],float)/2
 assert np.array_equal(a[:2].astype('<f4'),(target[:2]-half).astype('<f4')) and np.array_equal(b[:2].astype('<f4'),(target[:2]+half).astype('<f4')) and np.float32(a[2])==np.float32(target[2]+.002) and q['orientation']=='negative_Z'
 name='GatewayR4_Area_'+n;d=bpy.data.lights.new(name,'AREA');ob=bpy.data.objects.new(name,d);col.objects.link(ob);ob.location=target.tolist();d.shape='RECTANGLE';d.size=q['area_m'][0];d.size_y=q['area_m'][1];d.color=(1.,.86,.6);d.energy=q['initial_power_W'];lights[name]={'lens':n,'location':list(ob.location),'size':[d.size,d.size_y],'color':list(d.color),'power':d.energy}
assert len(lights)==2
bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get()
def unchanged():
 assert set(s.objects.keys())==oldnames|newnames|set(lights)and all(objstate(s.objects[n])==v for n,v in oldobjects.items())and oldmats=={n:matstate(bpy.data.materials[n])for n in oldmats}and world==nodestate(s.world.node_tree)
 assert oldgroups=={n:sorted(o.name for o in bpy.data.collections[n].objects)for n in oldgroups}and oldvis=={n:(s.objects[n].hide_get(),s.objects[n].visible_get(),s.objects[n].hide_viewport,s.objects[n].hide_render)for n in oldnames}
 assert canonical_capture(sorted(oldmats),sorted(canonical0['groups']))==canonical0 and realimages()[0]==oldimages and regional_exact()==reg0 and oldretention=={n:bool(bpy.data.materials[n].use_fake_user)for n in oldretention}
unchanged();print('GATEWAY_R4_ACTUAL_ARRAYS_AND_CONTACTS_PASS',len(newnames),len(componentV),len(oldareas),flush=True)
assert oldroutes()==oldroute0
for a,b in zip(far_routes(),farroute0):same(a,b)
old_seam()
# Actual full scene ray ownership and original exact source triangle first-hit proof.
def semantic(h):return face_owner[h['name']][h['face_index']]if h and h['name']in face_owner else None
Ts=T;helpers(S/'route_audit.py',{'hit'})
roof_after=[];roof_new=0
for q,b,e in zip(white,roofbefore,opt['roof_rows']):
 h=detail(roofeye,q['direction_world']);ex=e['new_source']
 if b:same(h,b)
 elif ex:
  assert h and semantic(h)in ex[1]and abs(h['distance']-ex[0])<.003,(q,h,ex);roof_new+=1
 else:assert h is None
 roof_after.append(h)
assert roof_new==105
street_after=[]
for q,b in zip(streetrows,streetbefore):
 h=detail(streeteye,q['direction_world']);same(h,b);street_after.append(h)
hero_after=[];count=central=0
for q,e in zip(herorows,seats['hero_ray_subset']):
 assert e['yx']==q['yx'];h=detail(heroeye,q['direction_world']);ex=e['source_new_first']
 if ex:
  assert h and semantic(h)in ex[1]and abs(h['distance']-ex[0])<.003,(q,h,ex);count+=1
  if 600<=q['yx'][1]<1100 and q['yx'][0]<950:central+=1
 else:assert h is None
 hero_after.append({'yx':q['yx'],'actual':h,'source_expected':ex})
assert count==1956 and central==1459,(count,central)
print('GATEWAY_R4_ACTUAL_OLD_OPTICS_ROUTES_AND_HERO_RAYS_PASS',roof_new,count,central,flush=True)
# All new source path exact actual full-scene rays; source grade and bridge clearance unchanged.
Y=src['exact_old_seam_y'];samples=[]
for x in np.linspace(-31.82,-28.78,17):
 for y in np.linspace(Y+.015,Y+1.25-.015,11):samples.append((x,y,-.05*(y-Y)/1.25,'Road_ShallowRamp'))
for x in np.linspace(-31.82,-28.78,17):
 for y in np.linspace(Y+1.25+.02,66.08,44):samples.append((x,y,-.05,'Road_Longitudinal'))
for x in np.linspace(-31.82,-18.28,70):
 for y in np.linspace(66.18,69.22,17):samples.append((x,y,-.05,'Road_EastDogleg'))
for x in np.linspace(-21.32,-18.28,17):
 for y in np.linspace(69.32,75.92,34):samples.append((x,y,-.05,'Road_EastTurn'))
for x,y,z,n in samples:
 h=detail([x,y,.35],[0,0,-1],.8);assert h and abs(h['point'][2]-z)<3e-5 and semantic(h)=='GatewayR4_'+n and detail([x,y,z+.025],[0,0,1],5.47)is None,(x,y,z,n,h)
env=read(W/'far_gateway_R3_envelope_source/GATEWAY_ENVELOPE_PLAN.json')['conditional_envelopes'];wall={'WestPlant':env['west_plant_forecourt'],'EastExchange':env['east_exchange_podium'],'TerminalDogleg':env['terminal_dogleg_mass'],'EastRemoteProcess':env['east_secondary_mass_distant']};doors=threshold=bridge=0
for q in src['openings']:
 if q['kind']!='ground_service_access':continue
 b=wall[q['tag']];side=q['side'];u,U=q['u'];x0,y0,_=b[0];x1,y1,_=b[1];f=y0 if side=='S'else y1 if side=='N'else x0 if side=='W'else x1;sgn=-1 if side in ('S','W')else 1
 for a in np.linspace(u+.14,U-.14,7):
  for h in np.linspace(.31,2.20,7):
   o=[a,f+sgn*.22,h]if side in ('N','S')else[f+sgn*.22,a,h];d=[0,-sgn,0]if side in('N','S')else[-sgn,0,0];assert detail(o,d,.46)is None;doors+=1
  for v in np.linspace(-.22,.66,7):
   x,y=(a,f+sgn*v)if side in('N','S')else(f+sgn*v,a);z=.18 if v<0 else .18*(1-v/.70)
   h=detail([x,y,.45],[0,0,-1],.8);assert h and semantic(h) and abs(h['point'][2]-z)<3e-5 and detail([x,y,z+.025],[0,0,1],2.1)is None;threshold+=1
for x in np.linspace(-33.25,-27.35,35):
 for y in np.linspace(61.53,63.07,9):
  h=detail([x,y,6.55],[0,0,-1],.5);assert h and abs(h['point'][2]-6.30)<2e-5 and semantic(h) in ['GatewayR4_Bridge_MainDeck','GatewayR4_WestPlant_Slab_6p30','GatewayR4_EastExchange_Slab_6p30']and detail([x,y,6.325],[0,0,1],2.1)is None;bridge+=1
assert len(samples)==2703 and doors==threshold==294 and bridge==315
# Supplemental supported street eye under connection, exact actual support/clearance.
ce=[-30.3,59.35,1.62];support=[]
for dx,dy in [(0,0),(.18,0),(-.18,0),(0,.18),(0,-.18)]:
 x,y=ce[0]+dx,ce[1]+dy;h=detail([x,y,.35],[0,0,-1],.8);assert semantic(h)=='GatewayR4_Road_Longitudinal' and abs(h['point'][2]+.05)<2e-5 and detail([x,y,.025],[0,0,1],2.1)is None;support.append(h)
allcanonical=canonical_capture(sorted(bpy.data.materials.keys()),sorted(canonical0['groups']));unchanged()
assert 'Render Result' not in allcanonical['image_identity_cache'] and all(m.users>0 for m in mats.values()) and sha(model)==p['model_sha256']
write(O/'ACTUAL_PREFLIGHT.json',{'state':'ACTUAL_GATEWAY_R4_ADDITIVE_TECHNICAL_SAVE_NOT_RENDER_NOT_ART','exact_input_sha256':sha(model),'actual_old_object_digests':oldobjects,'actual_old_canonical_graphs':canonical0,'actual_all_canonical_graphs':allcanonical,'actual_old_material_fake_flags':oldretention,'actual_old_real_image_bytes':oldimages,'actual_old_verified_empty_viewer_present':oldviewer,'actual_scene_thread_settings':{'mode':s.render.threads_mode,'threads':s.render.threads},'actual_old_150_and_27_and_2_evaluated_preserved':True,'actual_old_44_and_4302_source_components_preserved':True,'actual_new_115_chunks':geom,'actual_new_1152_components':len(componentV),'actual_455_positive_seat_source_input_arrays_exact':True,'actual_1810_coplanar_face_seat_replay':True,'actual_19_old_seam_triangle_contacts':oldareas,'actual_old_routes_320_wet_32_shutter_lens_mirror_1649_street_and_68_seam_preserved':True,'actual_old_2079_roof_first_216_preserved_plus_new_105':roof_new,'actual_2172_hero_prior_no_solid_1956_source_actual_new':hero_after,'actual_hero_new_hit_count':count,'actual_hero_central_new_hit_count':central,'actual_new_road_2703_door294_threshold294_bridge315':True,'actual_new_practical_lenses_and_lights':lights,'actual_supported_gateway_eye':{'eye':ce,'aim':[-29.4,70.8,4.9],'lens_mm':24,'supports':support}})
print('GATEWAY_R4_ACTUAL_PREFLIGHT_COMPLETE',len(samples),doors,bridge,flush=True)
dst=O/'GATEWAY_R4_EDITABLE.blend';bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=True,copy=True);assert sha(model)==p['model_sha256']
write(O/'FINAL_ACTUAL_RECEIPT.json',{'state':'ACTUAL_GATEWAY_R4_CANONICAL_EDITABLE_NO_RENDER_REOPEN_REQUIRED_NOT_ART','model_sha256':sha(dst),'bytes':dst.stat().st_size,'exact_input_sha256':sha(model),'actual_preflight_sha256':sha(O/'ACTUAL_PREFLIGHT.json'),'dynamic_plan_sha256':sha(P),'old_input_unchanged':True,'scope':'Canonical save before diagnostic render; independent reopen required.'})
print('GATEWAY_R4_CANONICAL_COMPLETE',flush=True)
