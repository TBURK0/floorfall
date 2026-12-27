# Reproducible source composition: reuse exact already-proved route helpers and actual scene query functions.
from pathlib import Path
H=Path(__file__).resolve().parent
s=(H.parent/'far_gateway_R4_actual_binder_V3/driver.py').read_text()
def cut(a,b):return s[s.index(a):s.index(b)]
out="""\""\"Exact stable Gateway -> narrowly additive measured salvage. Canonical save only, no render.\"\"\"
import bpy,numpy as np,json,os,hashlib,ast,runpy,zipfile,sys
from pathlib import Path
from mathutils import Matrix,Vector
H=Path(__file__).resolve().parent;W=H.parent;REC=W.parent;S=W/'gateway_salvage_R1_source';GS=W/'far_gateway_R4_structured_source';sys.path.insert(0,str(H))
from materials import bag_material,role_material
"""
out+=cut('def sha(p):','P=Path(os.environ')
out+="""P=Path(os.environ['FLOORFALL_GATEWAY_SALVAGE_PLAN']);assert sha(P)==os.environ['FLOORFALL_GATEWAY_SALVAGE_PLAN_SHA256'];p=read(P);assert p['state']=='SEALED_GATEWAY_SALVAGE_ON_EXACT_GATEWAY_V3_CANONICAL_SAVE_NO_RENDER_NOT_LAUNCHED'
assert bpy.app.version==(4,3,2) and sha(bpy.app.binary_path)==p['binary_sha256'];model=Path(p['model']);assert Path(bpy.data.filepath).resolve()==model and sha(model)==p['model_sha256'];O=Path(p['out']);assert O==P.parent and not list(O.glob('*.blend')) and not list(O.glob('*.png'))
for n,q in p['pins'].items():
 x=REC/n;assert x.is_file()and not x.is_symlink()and x.stat().st_size==q['bytes']and sha(x)==q['sha256'],n
G=Path(p['gateway_dir']);gf=read(G/'FINAL_ACTUAL_RECEIPT.json');gr=read(G/'INDEPENDENT_REOPEN.json');gp=read(G/'ACTUAL_PREFLIGHT.json');gd=read(G/'DYNAMIC_PLAN.json')
F=Path(gd['far_dir']);A=Path(gd['gateway_probe_dir']);ff=read(F/'FINAL_ACTUAL_RECEIPT.json');fr=read(F/'INDEPENDENT_REOPEN_V2.json');fp=read(F/'ACTUAL_PREFLIGHT.json');probe=read(A/'ACTUAL_GATEWAY_OCCUPANCY_RECEIPT.json');az=np.load(A/'ACTUAL_GATEWAY_EVALUATED_OCCUPANCY.npz',allow_pickle=False)
"""
out+=cut("s=bpy.context.scene;oldcam","oldnames=set(s.objects.keys())")
out+="""reg0=regional_exact();assert len(reg0)==150
oldnames=set(s.objects.keys());oldobjects={n:objstate(s.objects[n])for n in oldnames};oldmats={m.name:matstate(m)for m in bpy.data.materials};world=nodestate(s.world.node_tree);oldgroups={c.name:sorted(o.name for o in c.objects)for c in bpy.data.collections};oldvis={n:(s.objects[n].hide_get(),s.objects[n].visible_get(),s.objects[n].hide_viewport,s.objects[n].hide_render)for n in oldnames};oldretention={n:bool(bpy.data.materials[n].use_fake_user)for n in oldmats}
assert all(oldobjects[n]==v for n,v in gp['actual_old_object_digests'].items()) and all(oldobjects[n]==v['digest']for n,v in gp['actual_new_115_chunks'].items())
lights0=gp['actual_new_practical_lenses_and_lights'];assert oldnames==set(gp['actual_old_object_digests'])|set(gp['actual_new_115_chunks'])|set(lights0)and len(oldnames)==10211
for n,q in lights0.items():
 o=s.objects[n];d=o.data;assert o.type=='LIGHT'and d.type=='AREA'and list(o.location)==q['location']and [d.size,d.size_y]==q['size']and list(d.color)==q['color']and d.energy==q['power']
assert all(oldretention[n]==v for n,v in gp['actual_old_material_fake_flags'].items())
canonical_capture=runpy.run_path(str(W/'north_terminal_R2_actual_binder/canonical_graph.py'))['capture'];canonical0=canonical_capture(sorted(oldmats));assert canonical0==gp['actual_all_canonical_graphs']
"""
out+=cut('def realimages():','oldimages,oldviewer=realimages()')
out+="""oldimages,oldviewer=realimages();assert oldimages==gr['actual_real_images'] and len(oldimages)==59 and oldviewer==gr['actual_exact_empty_viewer_present'] and 'Render Result'not in canonical0['image_identity_cache']
gsrc=read(GS/'GATEWAY_PLAN.json');gch=read(GS/'GATEWAY_CHUNK_PLAN.json');ga=np.load(GS/'GATEWAY_ARRAYS.npz',allow_pickle=False);gca=np.load(GS/'GATEWAY_CHUNKS.npz',allow_pickle=False)
src=read(S/'SALVAGE_PLAN.json');ar=np.load(S/'SALVAGE_ARRAYS.npz',allow_pickle=False);parts=src['parts'];names=list(parts);lo=np.array([q['bounds'][0]for q in parts.values()]);hi=np.array([q['bounds'][1]for q in parts.values()]);assert len(parts)==48 and sum(q['triangles']for q in parts.values())==31930
"""
out+=cut("# Exact old current Far source grouped geometry"," # Exact new broad query").strip() if " # Exact new broad query" in s else cut("# Exact old current Far source grouped geometry","# Exact new broad query")
out+="""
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
"""
out+=cut('def isvolume(o):','for ob in s.objects:')
out+="""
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
 assert np.array_equal(V,gca[k+'_V'])and np.array_equal(F0,gca[k+'_F']) and np.array_equal(P0,np.arange(len(F0),dtype='<i4')) and np.count_nonzero(M0)==0
 seen.append(k)
assert seen and len(set(seen))==len(seen)
# Actual old Far regional and Gateway seam V/F/P/M receipt exact.
for q in probe['actual_evaluated_object_records']:
 x=ev_arrays(s.objects[q['name']]);assert all(np.array_equal(v,az[q['key']+'_'+k])for k,v in zip(['V','F','P','M'],x))
fa_dir=W/'far_context_occupancy_probe_source/actual_1798343550209390559';far0=read(fa_dir/'ACTUAL_FAR_OCCUPANCY_RECEIPT.json');fararr=np.load(fa_dir/'ACTUAL_FAR_EVALUATED_OCCUPANCY.npz',allow_pickle=False)
for q in far0['actual_object_records']:
 x=ev_arrays(s.objects[q['name']]);assert all(np.array_equal(v,fararr[q['key']+'_'+k])for k,v in zip(['V','F','P','M'],x))
"""
out+=cut("# Cached evaluated depsgraph once","heroeye=np.array")
# Above roof baseline must compare prior Far actual before Gateway; now changed 105 formerly blank. Replace exact old occupied still and source expected new first groups from old gateway source.
out=out.replace("h=detail(roofeye,q['direction_world']);same(h,b['actual']);roofbefore.append(h)","h=detail(roofeye,q['direction_world']);\n if b['actual']:same(h,b['actual'])\n else:\n  ex=opt['roof_rows'][len(roofbefore)]['new_source'];assert (h is None and ex is None)or(h is not None and ex is not None and gateway_labels[h['name']][h['face_index']]in ex[1] and abs(h['distance']-ex[0])<.003)\n roofbefore.append(h)")
out=out.replace("sample=read(fa_dir/'ROOF_WHITE_SAMPLE.json')","opt=read(GS/'OLD_OPTICS_SOURCE_AUDIT.json');sample=read(fa_dir/'ROOF_WHITE_SAMPLE.json')")
out+="""
heroeye=np.array(ff['frames']['FAR_R2_SUPPORTED_PLAYER_EYE.png']['camera_matrix'])[:3,3];herorows=probe['actual_hero_gray_ray_rows'];herobefore=[]
for q,b in zip(herorows,gp['actual_2172_hero_prior_no_solid_1956_source_actual_new']):
 assert q['yx']==b['yx'];h=detail(heroeye,q['direction_world']);same(h,b['actual']);herobefore.append(h)
assert len(herobefore)==2172
"""
out+=cut("oldwalk=probe['actual_old_north_walk_seam_support_68']","old_seam();print")
out+="""
old_seam()
def semantic(h):return gateway_labels[h['name']][h['face_index']]if h and h['name']in gateway_labels else None
# Reuse exact Gateway source path sample function in separate isolated scope, compare all original sampled support points after insertion.
def gateway_routes():
"""
block=cut("Y=src['exact_old_seam_y']","allcanonical=canonical_capture")
block=block.replace("Y=src['exact_old_seam_y']","Y=gsrc['exact_old_seam_y']").replace("for q in src['openings']:","for q in gsrc['openings']:")
# preserve exact support point and owner records, not merely counts
block=block.replace("samples=[]","samples=[];route_records=[]",1)
block=block.replace("and detail([x,y,z+.025],[0,0,1],5.47)is None,(x,y,z,n,h)","and detail([x,y,z+.025],[0,0,1],5.47)is None,(x,y,z,n,h);route_records.append(h)")
block=block.replace("threshold+=1","threshold+=1;route_records.append(h)").replace("bridge+=1","bridge+=1;route_records.append(h)")
block=block.replace("support.append(h)","support.append(h);route_records.append(h)")
out+='\n'.join(' '+ln if ln else ''for ln in block.splitlines())+'\n return route_records\n'
out+="""
gw0=gateway_routes();assert len(gw0)==3317 and all(h is not None for h in gw0)
print('SALVAGE_EXACT_GATEWAY_PREDECESSOR_PASS',len(oldnames),gc,len(seen),len(gw0),flush=True)
"""
# computed length 2703+294+315+5 =3317. Door opening horizontal clear included separately.
(H/'driver.py').write_text(out+(H/'driver_tail.py.txt').read_text())
