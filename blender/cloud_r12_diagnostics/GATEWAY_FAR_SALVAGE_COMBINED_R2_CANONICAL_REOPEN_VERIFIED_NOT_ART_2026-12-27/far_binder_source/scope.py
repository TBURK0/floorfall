"""Actual exact Far component face remap and mask-support gates; no top-level Blender action."""
import bpy,numpy as np,json,hashlib,collections
from pathlib import Path
from mathutils import Matrix
from r4_material_install import mesh_signature
from stable_snapshot_R1F import stable_obj_state
from typed_snapshot_R1E import typed_customs
H=Path(__file__).resolve().parent;W=H.parent;REC=W.parent;S=W/'far_material_hierarchy_R1_source';F=W/'far_district_R2_source';G=W/'far_gateway_R4_structured_source';FARACT=W/'far_district_R2_actual_binder_V2/actual_1798348029157647727';read=lambda p:json.loads(Path(p).read_text());ad=lambda a:hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(str(m))
def arrays(o):
 m=o.data;u=m.uv_layers['ScanMetricPBR'];return np.asarray([tuple(v.co)for v in m.vertices],dtype='<f4'),np.asarray([tuple(p.vertices)for p in m.polygons],dtype='<i4'),np.asarray([tuple(x.vector)for x in u.uv],dtype='<f4').reshape(-1,3,2)
def indices(o):return [p.material_index for p in o.data.polygons]
def smooth_flags(o):return [bool(p.use_smooth)for p in o.data.polygons]
def immutable_target(o):
 m=o.data;ms=mesh_signature(m);a=dict(ms['attributes']);a.pop('material_index',None);ms=dict(ms,attributes=a);ms.pop('face_flags');state=stable_obj_state(o);slots=state.pop('slot_links');need(all(x=='DATA'for x in slots),'actual mesh-linked slots only');return {'mesh':ms,'objects':state,'smooth_flags':smooth_flags(o),'mesh_users':m.users,'raw_mesh_name':m.name,'mesh_typed_custom':typed_customs(m)}
def component_remap():
 src=read(S/'FAR_MATERIAL_SCOPE_PLAN.json');fch=read(F/'FAR_DISTRICT_CHUNK_PLAN.json');fca=np.load(F/'FAR_DISTRICT_CHUNKS.npz',allow_pickle=False);fa=np.load(F/'FAR_DISTRICT_ARRAYS.npz',allow_pickle=False);s=bpy.context.scene;mapping={};farlabels={};cache={};boxes={};source_rows={x['component_id']:x for x in src['selected_components']};need(len(source_rows)==126,'exact 126 components distinct')
 for q in fch['chunks']:
  k=q['chunk'];n='FarR2_'+k;o=s.objects[n];need(o.matrix_world==Matrix.Identity(4)and len(o.modifiers)==0,'actual Far raw geometry identity');V,F0,U=arrays(o);need(all(np.array_equal(a,fca[k+'_'+b])for a,b in ((V,'V'),(F0,'F'),(U,'UV'))),'actual original Far chunk byte identity; future macro changed chunk requires separate exact approved remapping plan');labels=np.empty(len(F0),object);cache[n]=(V,F0,U)
  for z in q['component_ranges']:
   v0=z['vertex_first'];v1=v0+z['vertex_count'];f0=z['triangle_first'];f1=f0+z['triangle_count'];k0=z['source_id'];v,f,u=V[v0:v1],F0[f0:f1]-v0,U[f0:f1];need(np.array_equal(v,fa[k0+'_V'])and np.array_equal(f,fa[k0+'_F'])and np.array_equal(u,fa[k0+'_UV']),'actual source component exact '+k0);need(k0 not in mapping,'unique source component');mapping[k0]=(n,f0,v,f,u);boxes[k0]=(v.min(0).astype(float),v.max(0).astype(float));labels[f0:f1]=k0
  farlabels[n]=labels
 need(len(mapping)==4302 and len(farlabels)==44,'all original source component ranges')
 # Scope remap by exact verified component range, not guessed actual indices. Confirm each exact original outward face normal and plane.
 selected=collections.defaultdict(dict);rows={}
 for k,r in source_rows.items():
  n,f0,v,f,u=mapping[k];need(n==r['chunk']and [ad(v),ad(f),ad(u)]==r['old_component_V_F_UV_sha256']and [ad(a)for a in cache[n]]==r['old_chunk_V_F_UV_sha256'],'actual source exact scope component and role chunk');o=s.objects[n];need(o.data.users==1 and all(x.link=='DATA'for x in o.material_slots),'actual unique target data links');need(o.material_slots[0].material.name=='FarR2_'+r['old_role'],'actual original material role changed');face_ids=[]
  for i,nn,pos in zip(r['source_face_indices'],r['source_face_normals'],r['source_face_planes']):
   t=v[f[i]].astype(float);normal=np.cross(t[1]-t[0],t[2]-t[0]);normal/=np.linalg.norm(normal);need(np.array_equal(normal,np.array(nn)) and np.array_equal(t[0],np.array(pos)),'exact actual F32 selected face plane and normal');pi=f0+i;need(pi not in selected[n] and pi in r['original_chunk_triangle_indices'],'unique actual exact scope face');selected[n][pi]=r;face_ids.append(pi)
  rows[k]={'chunk':n,'source_component_id':k,'actual_polygon_indices':face_ids,'actual_V_F_UV_sha256':[ad(v),ad(f),ad(u)],'actual_source_face_normals':r['source_face_normals'],'actual_source_face_planes':r['source_face_planes']}
 need(len(selected)==6 and sum(len(v)for v in selected.values())==268,'exact six chunks 268 faces')
 # Positive actual source physical contacts rechecked using all existing actual raw F32 exact boxes.
 for k,r in source_rows.items():
  rec=r['parameters'];l,h=boxes[k]
  if r['recipe']=='old_panel_ground_capillary_and_actual_slab_joint_weather':
   fl,fh=boxes[rec['foundation_id']];delta=np.minimum(h[:2],fh[:2])-np.maximum(l[:2],fl[:2]);area=float(np.prod(delta));need(abs(l[2]-fh[2])<2e-6 and min(delta)>0 and abs(area-rec['positive_planar_ground_contact_m2'])<1e-8,'actual panel foundation support');u=rec['horizontal_axis'];axis=rec['world_plane_axis'];covered=[]
   for q in rec['actual_top_cap_support']:
    a,b=boxes[q['source_cap']];u0=max(l[u],a[u]);u1=min(h[u],b[u]);need(abs(a[2]-h[2])<2e-6 and abs(a[axis]-rec['front_plane'])<2e-6 and np.array_equal([u0,u1],q['u_minmax']) and abs(u1-u0-q['overlap_m'])<1e-8,'exact actual cap seam support');covered.append(u1-u0)
   need(abs(sum(covered)-(h[u]-l[u]))<.003,'full actual panel cap support')
  if r['recipe']=='sheltered_doorhead_dust_under_actual_hood':
   a,b=boxes[rec['contact_hood_id']];d=np.minimum(h[1:],b[1:])-np.maximum(l[1:],a[1:]);need(abs(h[0]-a[0])<2e-6 and min(d)>0 and abs(float(np.prod(d))-rec['positive_planar_seat_m2'])<1e-8,'actual hood seating')
 # Exact new Gateway raw geometry/UV/attributes all source ranges and light IDs remain unchanged, no target selected.
 g=read(G/'GATEWAY_CHUNK_PLAN.json');gp=read(G/'GATEWAY_PLAN.json');ga=np.load(G/'GATEWAY_ARRAYS.npz',allow_pickle=False);gc=np.load(G/'GATEWAY_CHUNKS.npz',allow_pickle=False);gatewaylabels={};count=0
 for q in g['chunks']:
  n=q['chunk'];o=s.objects[n];v,f,u=arrays(o);need(all(np.array_equal(x,gc[n+'_'+k])for x,k in ((v,'V'),(f,'F'),(u,'UV'))),'exact Gateway original geometry');labels=np.empty(len(f),object)
  for z in q['component_ranges']:
   k=z['source_name'];v0=z['vertex_first'];v1=v0+z['vertex_count'];f0=z['triangle_first'];f1=f0+z['triangle_count'];need(np.array_equal(v[v0:v1],ga[k+'_V']) and np.array_equal(f[f0:f1]-v0,ga[k+'_F'])and np.array_equal(u[f0:f1],ga[k+'_UV']),'exact Gateway range');labels[f0:f1]=k;count+=1
  for name,k in [('GatewayComponentMin',0),('GatewayComponentMax',1)]:
   a=o.data.attributes[name];need(a.domain=='CORNER'and a.data_type=='FLOAT_VECTOR','exact Gateway original attribute');v0=np.empty((len(o.data.loops),3),dtype='<f4');a.data.foreach_get('vector',v0.ravel())
   for z in q['component_ranges']:
    x=z['triangle_first']*3;y=x+z['triangle_count']*3;need(np.array_equal(v0[x:y],np.broadcast_to(np.asarray(gp['parts'][z['source_name']]['bounds'][k],dtype='<f4'),(y-x,3))),'actual Gateway attribute exact')
  gatewaylabels[n]=labels
 need(len(gatewaylabels)==115 and count==1152 and not(set(selected)&set(gatewaylabels)),'never mutate new Gateway geometry or roles');return src,selected,rows,farlabels,gatewaylabels

def sm(a,b,x):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def weights(r,xyz):
 x,y,z=xyz;p=r['parameters'];rule=r['recipe'];e={}
 if rule=='old_panel_ground_capillary_and_actual_slab_joint_weather':
  u=[x,y][p['horizontal_axis']];h=.40+.12*np.exp(-((u-p['corner_u'])/.34)**2);d=z-p['base_z'];g=p['top_z']-z;e={'ground_mask':float(.78*(1-sm(h-.12,h+.10,d))),'salt_edge':float(.18*np.exp(-((d-h)/.055)**2)),'joint_mask':float(.65*max((np.exp(-((u-j)/(.085+.05*np.clip(g/.72,0,1)))**2)for j in p['source_true_internal_cap_joint_u']),default=0)*(1-sm(.48,.92,g)))}
 elif rule=='sheltered_doorhead_dust_under_actual_hood':
  a,b=p['u_overlap'];h=p['hood_lower_z'];e={'hood_mask':float(.60*sm(a,a+.12,y)*(1-sm(b-.12,b,y))*(1-sm(.18,.62,h-z))if z<=h else 0.)}
 elif rule=='salvaged_metal_louver_two_courses':e={'oxide_edge_mask':float(.40*(1-sm(.008,.035,z-p['z_bounds'][0])))}
 return e

def actual_camera_support(src,selected,remap,detail):
 rows={r['component_id']:r for r in src['selected_components']};result={};
 for view,fn in [('eye','FAR_R2_SUPPORTED_PLAYER_EYE.png'),('roof','FAR_R2_WEST_R4_TERMINAL_R2_WEST_COMBINED_NORTH_T_ROOF_FULLFIT.png')]:
  fr=read(FARACT/(fn+'.frame.json'));cam=np.array(fr['camera_matrix']);origin=cam[:3,3];lens=fr['lens_mm'];a=[];counter=collections.Counter()
  for q in src['source_camera_witnesses'][view]:
   r=rows[q['component_id']];x,y=q['source_pixel'];d=cam[:3,:3]@np.array([((x+.5)/1920-.5)*36,(.5-(y+.5)/1080)*36*1080/1920,-lens]);d/=np.linalg.norm(d);h=detail(origin,d);n=remap[q['component_id']]['chunk'];ok=bool(h and h['name']==n and h['face_index']in remap[q['component_id']]['actual_polygon_indices'] and np.linalg.norm(np.array(h['point'])-q['world'])<.003)
   if ok:
    ww=weights(r,h['point']);counter[r['recipe']]+=1
    for k,v in ww.items():
     if v>.20:counter[k+'_strong']+=1
   else:ww={}
   a.append({'source_component':q['component_id'],'pixel':q['source_pixel'],'actual_hit':h,'actual_selected_face_qualifies':ok,'actual_mask_weights_from_exact_SDF_recipe':ww})
  if view=='eye':
   minimum={'old_structural_concrete_family':330,'old_panel_ground_capillary_and_actual_slab_joint_weather':235,'sheltered_doorhead_dust_under_actual_hood':50,'salvaged_metal_louver_two_courses':20,'ground_mask_strong':25,'joint_mask_strong':4,'hood_mask_strong':20,'oxide_edge_mask_strong':3}
   need(all(counter[k]>=v for k,v in minimum.items()),('actual selected source material support HOLD',dict(counter),minimum))
  result[view]={'actual_receipt_rows':a,'actual_qualified_counts':dict(counter)}
 return result

def tangent_receipt(o,selected):
 V,F,U=arrays(o);m=o.data;before=[ad(V),ad(F),ad(U)];m.calc_tangents(uvmap='ScanMetricPBR');td=[];bd=[];signs=[]
 try:
  for j in sorted(selected):
   v=V[F[j]].astype(float);uv=U[j].astype(float);a=uv[1]-uv[0];b=uv[2]-uv[0];det=a[0]*b[1]-a[1]*b[0];need(abs(det)>1e-10,'actual nondegenerate selected metric UV');e=v[1]-v[0];f=v[2]-v[0];t=(e*b[1]-f*a[1])/det;bt=(f*a[0]-e*b[0])/det
   for i in m.polygons[j].loop_indices:
    n=np.asarray(m.corner_normals[i].vector,float);te=t-n*(n@t);te/=np.linalg.norm(te);be=bt-n*(n@bt)-te*(te@bt);be/=np.linalg.norm(be);actual=np.asarray(m.loops[i].tangent,float);actualb=np.asarray(m.loops[i].bitangent,float);td.append(float(actual@te));bd.append(float(actualb@be));signs.append(float(m.loops[i].bitangent_sign)==float(np.sign(np.cross(n,te)@be)))
  need(min(td)>.9995 and min(bd)>.9995 and all(signs),'actual selected tangent/bitangent parity')
 finally:m.free_tangents()
 need(before==[ad(a)for a in arrays(o)],'tangent validation no source array mutation');return {'selected_face_count':len(selected),'actual_corner_tangent_min':min(td),'actual_corner_bitangent_min':min(bd),'all_bitangent_sign_exact':True,'all_V_F_UV_exact':True}
