"""Exact original Far and new Gateway range mapping; scoped Gateway front faces only."""
import bpy,numpy as np,json,hashlib,collections
from pathlib import Path
from mathutils import Matrix
from r4_material_install import mesh_signature
from stable_snapshot_R1F import stable_obj_state
from typed_snapshot_R1E import typed_customs
H=Path(__file__).resolve().parent;W=H.parent;REC=W.parent;S=W/'gateway_frontage_material_R4_source';F=W/'far_district_R2_source';G=W/'far_gateway_R4_structured_source';FARACT=W/'far_district_R2_actual_binder_V2/actual_1798348029157647727';read=lambda p:json.loads(Path(p).read_text());ad=lambda a:hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(str(m))
def arrays(o):
 m=o.data;u=m.uv_layers['ScanMetricPBR'];return np.asarray([tuple(v.co)for v in m.vertices],dtype='<f4'),np.asarray([tuple(p.vertices)for p in m.polygons],dtype='<i4'),np.asarray([tuple(x.vector)for x in u.uv],dtype='<f4').reshape(-1,3,2)
def indices(o):return [p.material_index for p in o.data.polygons]
def smooth_flags(o):return [bool(p.use_smooth)for p in o.data.polygons]
def immutable_target(o):
 m=o.data;ms=mesh_signature(m);a=dict(ms['attributes']);a.pop('material_index',None);ms=dict(ms,attributes=a);ms.pop('face_flags');state=stable_obj_state(o);slots=state.pop('slot_links');need(all(x=='DATA'for x in slots),'actual mesh-linked slots only');return {'mesh':ms,'objects':state,'smooth_flags':smooth_flags(o),'mesh_users':m.users,'raw_mesh_name':m.name,'mesh_typed_custom':typed_customs(m)}
def component_remap():
 src=read(S/'GATEWAY_FRONTAGE_MATERIAL_PLAN.json');need(src['exact_gateway_predecessor_sha256']=='f81a3ffaeddc0430e78b9da79e7ba8c3f872b43c5b34bff7520b4932edbe6cd2','exact source-bound canonical predecessor');fch=read(F/'FAR_DISTRICT_CHUNK_PLAN.json');fca=np.load(F/'FAR_DISTRICT_CHUNKS.npz',allow_pickle=False);fa=np.load(F/'FAR_DISTRICT_ARRAYS.npz',allow_pickle=False);s=bpy.context.scene;mapping={};farlabels={};cache={};boxes={};source_rows=src['receivers'];need(len(source_rows)==192,'exact 192 Gateway components distinct')
 for q in fch['chunks']:
  k=q['chunk'];n='FarR2_'+k;o=s.objects[n];need(o.matrix_world==Matrix.Identity(4)and len(o.modifiers)==0,'actual Far raw geometry identity');V,F0,U=arrays(o);need(all(np.array_equal(a,fca[k+'_'+b])for a,b in ((V,'V'),(F0,'F'),(U,'UV'))),'actual original Far chunk byte identity; future macro changed chunk requires separate exact approved remapping plan');labels=np.empty(len(F0),object);cache[n]=(V,F0,U)
  for z in q['component_ranges']:
   v0=z['vertex_first'];v1=v0+z['vertex_count'];f0=z['triangle_first'];f1=f0+z['triangle_count'];k0=z['source_id'];v,f,u=V[v0:v1],F0[f0:f1]-v0,U[f0:f1];need(np.array_equal(v,fa[k0+'_V'])and np.array_equal(f,fa[k0+'_F'])and np.array_equal(u,fa[k0+'_UV']),'actual source component exact '+k0);need(k0 not in mapping,'unique source component');mapping[k0]=(n,f0,v,f,u);boxes[k0]=(v.min(0).astype(float),v.max(0).astype(float));labels[f0:f1]=k0
  farlabels[n]=labels
 need(len(mapping)==4302 and len(farlabels)==44,'all original source component ranges')
 g=read(G/'GATEWAY_CHUNK_PLAN.json');gp=read(G/'GATEWAY_PLAN.json');ga=np.load(G/'GATEWAY_ARRAYS.npz',allow_pickle=False);gc=np.load(G/'GATEWAY_CHUNKS.npz',allow_pickle=False);gatewaylabels={};count=0;selected=collections.defaultdict(dict);rows={};gateway_boxes={}
 for q in g['chunks']:
  n=q['chunk'];o=s.objects[n];need(o.matrix_world==Matrix.Identity(4) and len(o.modifiers)==0,'actual Gateway raw geometry identity');v,f,u=arrays(o);need(all(np.array_equal(x,gc[n+'_'+k])for x,k in ((v,'V'),(f,'F'),(u,'UV'))),'exact Gateway original geometry');labels=np.empty(len(f),object)
  for z in q['component_ranges']:
   k=z['source_name'];v0=z['vertex_first'];v1=v0+z['vertex_count'];f0=z['triangle_first'];f1=f0+z['triangle_count'];need(np.array_equal(v[v0:v1],ga[k+'_V']) and np.array_equal(f[f0:f1]-v0,ga[k+'_F'])and np.array_equal(u[f0:f1],ga[k+'_UV']),'exact Gateway range');labels[f0:f1]=k;count+=1;vv=v[v0:v1];ff=f[f0:f1]-v0;uu=u[f0:f1];lo,hi=vv.min(0).astype(float),vv.max(0).astype(float);gateway_boxes[k]=(lo,hi)
   if k in source_rows:
    r=source_rows[k];need(r['chunk']==n and r['family']==q['family'] and r['old_role']==q['role'] and [ad(vv),ad(ff),ad(uu)]==[r['source_raw_array_SHA256'][j]for j in ('V','F','UV')],'actual scoped Gateway range/role raw exact');need(o.data.users==1 and all(x.link=='DATA'for x in o.material_slots) and o.material_slots[0].material.name=='GatewayR4Mat_'+r['family']+'__'+r['old_role'],'exact original unique target source role')
    need(np.array_equal([lo,hi],r['bounds']),'actual declared receiver bounds exact');out=[]
    for i,j in zip(r['exact_local_faces'],r['exact_chunk_faces']):
     need(f0+i==j and j not in selected[n],'exact selected unique raw polygon range');t=vv[ff[i]].astype(float);nn=np.cross(t[1]-t[0],t[2]-t[0]);nn/=np.linalg.norm(nn);need(nn[1]<-.99999 and np.max(abs(t[:,1]-r['front_plane_y']))<2e-6,'actual exact southern selected triangle');selected[n][j]=r;out.append(j)
    rows[k]={'chunk':n,'source_component_id':k,'actual_polygon_indices':out,'actual_V_F_U_pinned':[ad(vv),ad(ff),ad(uu)],'actual_plane_y':r['front_plane_y']}

  for name,k in [('GatewayComponentMin',0),('GatewayComponentMax',1)]:
   a=o.data.attributes[name];need(a.domain=='CORNER'and a.data_type=='FLOAT_VECTOR','exact Gateway original attribute');v0=np.empty((len(o.data.loops),3),dtype='<f4');a.data.foreach_get('vector',v0.ravel())
   for z in q['component_ranges']:
    x=z['triangle_first']*3;y=x+z['triangle_count']*3;need(np.array_equal(v0[x:y],np.broadcast_to(np.asarray(gp['parts'][z['source_name']]['bounds'][k],dtype='<f4'),(y-x,3))),'actual Gateway attribute exact')
  gatewaylabels[n]=labels
 need(len(gatewaylabels)==115 and count==1152 and len(rows)==192 and len(selected)==33 and sum(len(v)for v in selected.values())==384 and not(set(selected)&set(farlabels)),'exact Gateway new-only scope; old Far unchanged')
 # Exact actual source receiver/beam and adjacent column face seats. All evaluated source chunks have no modifiers, exact F32 V/F/UV, identity matrix.
 for k,r in source_rows.items():
  lo,hi=gateway_boxes[k]
  for q in r['zones']:
   al,ah=gateway_boxes[q['source_beam']];over=np.minimum(hi[:2],ah[:2])-np.maximum(lo[:2],al[:2]);need(abs(al[2]-hi[2])<3e-6 and min(over)>0 and abs(float(np.prod(over))-q['source_beam_contact']['area'])<1e-8 and abs(lo[1]-al[1]-q['projection_m'])<1e-8 and max(abs(al[0]-lo[0]),abs(ah[0]-hi[0]))<3e-6,'actual full width beam contact and projecting source');need(len(q['source_column_contacts'])==2,'two actual end column seams')
   for col,proof in q['source_column_contacts']:
    cl,ch=gateway_boxes[col];oo=np.minimum(hi[1:],ch[1:])-np.maximum(lo[1:],cl[1:]);need(min(abs(hi[0]-cl[0]),abs(lo[0]-ch[0]))<3e-6 and min(oo)>0 and abs(float(np.prod(oo))-proof['area'])<1e-8,'actual adjacent positive cast seam')
 return src,selected,rows,farlabels,gatewaylabels

def weights(r,xyz):
 x,y,z=xyz;out=[];hi=r['bounds'][1];dz=hi[2]-z
 for zz in r['zones']:
  h=zz['run_m'];half=zz['half_width_m'];taper=max(.45,1-.55*dz/h);a=max(0,1-abs(x-zz['center_x'])/(half*taper));b=max(0,min(1,1-dz/h));out.append(a*a*b*b if 0<=dz<=h else 0.)
 return out

def actual_camera_support(src,selected,remap,detail):
 source=np.load(W/'far_gateway_R3_envelope_source/GATEWAY_HERO_RAYS.npz',allow_pickle=False);origin=source['origin'];dirs=source['directions'];pix=source['sample_yx'];a=[];counter=collections.Counter();mask=collections.Counter();strong=collections.Counter();allrows=src['source_witnesses'];need(len(allrows)==9108,'exact source sample count')
 for q in allrows:
  k=q['source_receiver'];r=src['receivers'][k];i=q['source_index'];need(pix[i].tolist()==q['yx'],'source pixel exact ray ID');h=detail(origin,dirs[i]);ok=bool(h and h['name']==r['chunk'] and h['face_index'] in remap[k]['actual_polygon_indices'] and np.linalg.norm(np.array(h['point'])-q['source_position'])<.003 and h['normal'][1]<-.99999)
  ww=[]
  if ok:
   ww=weights(r,h['point']);counter[k]+=1
   if any(x>0 for x in ww):mask[k]+=1
   if any(x>.2 for x in ww):strong[k]+=1
  a.append({'source_component':k,'pixel':q['yx'],'actual_hit':h,'actual_selected_face_qualifies':ok,'actual_mask_weights_from_exact_recipe':ww})
 need(sum(counter.values())>=8653,'actual 95% source first-hit coverage HOLD')
 for k,r in src['receivers'].items():
  if r['zones']:need(mask[k]>=24 and strong[k]>=6,('actual localized beam seam evidence HOLD',k,mask[k],strong[k]))
  if r['old_role']=='dark_steel':need(counter[k]>=17,('actual contiguous salvage louver source HOLD',k,counter[k]))
 return {'actual_receipt_rows':a,'actual_qualified_counts':dict(counter),'actual_nonzero_mask_counts':dict(mask),'actual_strong_mask_counts':dict(strong)}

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
