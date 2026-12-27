"""Physically scoped face/material source plan from exact Far arrays. No Blender or render."""
from pathlib import Path
import json,hashlib,collections,re
import numpy as np
D=Path(__file__).resolve().parent;W=D.parent;B=W.parent;S=W/'far_district_R2_source';A=W/'far_district_R2_actual_binder_V2/actual_1798348029157647727';M=W/'far_workshop_R3_source/MACRO_PLAN.json';G=W/'far_gateway_R3_envelope_source/GATEWAY_ENVELOPE_PLAN.json';PR=D/'FAR_SOURCE_PROJECTION_RECEIPT.json';read=lambda p:json.loads(Path(p).read_text());sha=lambda p:hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest();ad=lambda a:hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest();need=lambda v,msg:None if v else (_ for _ in ()).throw(RuntimeError(str(msg)))
j=read(S/'FAR_DISTRICT_PLAN.json');p={r['id']:r for r in j['parts']};c=read(S/'FAR_DISTRICT_CHUNK_PLAN.json');m=read(M);removed=set(m['removed_explicit_components']);arr=np.load(S/'FAR_DISTRICT_ARRAYS.npz',allow_pickle=False);ch=np.load(S/'FAR_DISTRICT_CHUNKS.npz',allow_pickle=False);source=read(PR);chunkmap={r['source_id']:(x,r)for x in c['chunks']for r in x['component_ranges']};need(len(chunkmap)==4302,'exact chunk ranges');byname={r['name']:r for r in p.values()};selected={};source_hits=collections.defaultdict(list)
for view,q in source['views'].items():
 for r in q['hits']:
  if r['kind']=='far_source' and not r['cue_gray']:source_hits[(view,r['id'],r['source_triangle'])].append(r)
def sm(a,b,x):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def normals(k):
 v=arr[k+'_V'];f=arr[k+'_F'];T=v[f].astype(float);N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);N/=np.linalg.norm(N,axis=1,keepdims=True);return T,N
def add(k,face_indices,recipe,params):
 r=p[k];need(k not in removed and r['building'] in ('FarW_Repair_Workshop','FarN_Service_Tenement'),'no macro or gateway overlap');q,rg=chunkmap[k];v=arr[k+'_V'];f=arr[k+'_F'];u=arr[k+'_UV'];a=rg['vertex_first'];t=rg['triangle_first'];name=q['chunk'];need(np.array_equal(ch[name+'_V'][a:a+len(v)],v)and np.array_equal(ch[name+'_F'][t:t+len(f)]-a,f)and np.array_equal(ch[name+'_UV'][t:t+len(f)],u),'exact component array range parity');need(face_indices and len(set(face_indices))==len(face_indices),'target faces exact');T,N=normals(k);old=j['materials'][r['role']];names=[t+i for i in face_indices]
 rec={'component_id':k,'component_name':r['name'],'building':r['building'],'old_role':r['role'],'semantic':r['semantic'],'chunk':'FarR2_'+name,'original_chunk_triangle_indices':names,'source_face_indices':face_indices,'source_face_normals':N[face_indices].tolist(),'source_face_planes':T[face_indices,0,:].tolist(),'old_component_V_F_UV_sha256':[ad(v),ad(f),ad(u)],'old_chunk_V_F_UV_sha256':[ad(ch[name+'_V']),ad(ch[name+'_F']),ad(ch[name+'_UV'])],'old_metric_repeat_m':old['repeat_m'],'old_exact_source_maps':old['exact_cc0_maps'],'recipe':recipe,'parameters':params}
 if k in selected:need(not set(selected[k]['source_face_indices']) & set(face_indices),'no duplicate face recipe')
 selected.setdefault(k,[]);selected[k].append(rec)

def front(k,directions):
 t,n=normals(k);out=[]
 for axis,sign,plane in directions:
  idx=np.flatnonzero((n[:,axis]*sign>.999999)&(np.max(abs(t[:,:,axis]-plane),axis=1)<1e-5)).tolist();out.extend(idx)
 return sorted(set(out))
# Coherent old load-bearing frame in the two context-specific near street faces.
# Choose only outward vertical faces of named lower tiers/actual old frame components; not all shared material users.
for k,r in p.items():
 n=r['name'];b=r['building'];sem=r['semantic'];role=r['role'];
 if k in removed or not re.search(r'_K0F[0-3]_',n) or sem not in ('structure_jamb','lintel','floor_plate') or role not in ('cast_field','cast_dark'):continue
 if b=='FarW_Repair_Workshop':
  dirs=[(0,1,-33.279998779296875)];tint=[.205,.245,.23]
  if k=='far_00085':continue  # distinct actual door/hood recipe below
 elif b=='FarN_Service_Tenement':dirs=[(0,-1,-23.670000076293945),(1,-1,41.380001068115234)];tint=[.278,.315,.295]
 else:continue
 f=front(k,dirs)
 if f:add(k,f,'old_structural_concrete_family',{'target_tint_linear':tint,'old_tint_linear':j['materials'][role]['tint'],'color_multiplier':[tint[i]/j['materials'][role]['tint'][i]for i in range(3)],'roughness_delta':.025,'scope':'same structural cast family only across actual outward vertical load-bearing bay/frame faces; original diffuse, normal, metal and UV retained; interiors/roof/other building untouched'})
# Right visible two actual adjacent large solid panel faces. Distinct old concrete/repair history, not generic random dirt.
# Ground foundation planar support and top slab joints derived from exact named source parts.
foundation=byname['FarN_Service_Tenement_foundation'];cap=[r for r in p.values()if r['building']=='FarN_Service_Tenement'and 'K0F0_floorcap_'in r['name']]
for k,axis,sgn,plane,corner in [('far_01516',1,-1,41.380001068115234,-23.43000030517578),('far_01603',0,-1,-23.670000076293945,41.81999969482422)]:
 r=p[k];l=np.array(r['lo']);h=np.array(r['hi']);u=1-axis;need(abs(l[2]-foundation['hi'][2])<2e-6,'physical foundation planar seat');a=np.maximum(l[:2],foundation['lo'][:2]);b=np.minimum(h[:2],foundation['hi'][:2]);area=float(np.prod(b-a));need(area>.35,'actual sill/foundation seat positive');seams=[];adj=[]
 for z in cap:
  zl=np.array(z['lo']);zh=np.array(z['hi']);out=zl[axis]if sgn<0 else zh[axis]
  if abs(out-plane)>2e-6 or abs(zl[2]-h[2])>2e-6:continue
  q0=max(l[u],zl[u]);q1=min(h[u],zh[u]);
  if q1-q0>.005:
   adj.append({'source_cap':z['id'],'overlap_m':float(q1-q0),'u_minmax':[float(q0),float(q1)],'exact_z_seam':float(h[2])})
   for edge in [q0,q1]:
    if l[u]+.12<edge<h[u]-.12:seams.append(float(edge))
 seams=sorted(set(seams));need(adj and abs(sum(x['overlap_m']for x in adj)-(h[u]-l[u]))<.003,'actual full contiguous cap seat')
 # Ground adjacent panels old distinct tonal field + mineral splash mask, long seam cascade only at actual internal cap edges.
 params={'horizontal_axis':u,'world_plane_axis':axis,'front_plane':plane,'front_normal_sign':sgn,'foundation_id':foundation['id'],'positive_planar_ground_contact_m2':area,'base_z':float(l[2]),'top_z':float(h[2]),'u_bounds':[float(l[u]),float(h[u])],'corner_u':corner,'actual_top_cap_support':adj,'source_true_internal_cap_joint_u':seams,'base_tint_multiplier':([.78,.78,.86]if k=='far_01516' else [.86,.88,.92]),'capillary_mask':'H=.40+.12*exp(-((u-corner)/.34)^2); Wd=.78*(1-s(H-.12,H+.10,z-base)); salt W=.18*exp(-((z-base-H)/.055)^2) dry edge only; top joint streak Wj=.65*max(exp(-((u-j)/(.085+.05*clamp((top-z)/.72,0,1)))^2)) * (1-s(.48,.92,top-z)); no active water','scope':'actual ground supported old cement panel, retained metric scuffed cement maps; no fake arbitrary stain or damage hole; flush slab construction joint dirty rain only; no hydraulic claim'}
 add(k,front(k,[(axis,sgn,plane)]),'old_panel_ground_capillary_and_actual_slab_joint_weather',params)
# Actual sheltered workshop door head: existing hood seated on same external plane, overlapping physically.
r=p['far_00085'];hood=p['far_00132'];l=np.array(r['lo']);h=np.array(r['hi']);hl=np.array(hood['lo']);hh=np.array(hood['hi']);need(abs(h[0]-hl[0])<2e-6,'actual hood seat front plane');u0=max(l[1],hl[1]);u1=min(h[1],hh[1]);z0=max(l[2],hl[2]);z1=min(h[2],hh[2]);need((u1-u0)*(z1-z0)>.40,'positive hood contact');tint=[.205,.245,.23];old=j['materials'][r['role']]['tint'];add(r['id'],front(r['id'],[(0,1,h[0])]),'sheltered_doorhead_dust_under_actual_hood',{'contact_hood_id':hood['id'],'positive_planar_seat_m2':float((u1-u0)*(z1-z0)),'u_overlap':[float(u0),float(u1)],'hood_lower_z':float(hl[2]),'old_frame_color_multiplier':[tint[i]/old[i]for i in range(3)],'mask':'W=.60*s(u0,u0+.12,y)*(1-s(u1-.12,u1,y))*(1-s(.18,.62,hood_lower_z-z)) for z<=hood_lower_z; no application otherwise','scope':'sheltered grime around physically existing seated hood; no unsupported smoke, fire, or long rain trail'})
# Workshop floor 1 bay1 two actual contiguous louver slats, physically independent components; older salvaged coated galvanized segment.
for k in ('far_00208','far_00209'):
 r=p[k];l=np.array(r['lo']);h=np.array(r['hi']);need(r['semantic']=='vent_louver'and r['role']=='steel_dull','actual distinct slat');add(k,front(k,[(0,1,h[0])]),'salvaged_metal_louver_two_courses',{'front_plane':float(h[0]),'z_bounds':[float(l[2]),float(h[2])],'base_tint_multiplier':[.86,.97,1.04],'roughness_delta':-.06,'oxide_under_edge_mask':'W=.40*(1-s(.008,.035,z-bottom_z)) only selected front face','scope':'two actual distinct existing louvers, not a random stripe. Original CC0 rusty-metal maps, existing UV/normal/metal preserved'})
# Compute source-camera support including analytic mask W, but never equate source projections to actual current first hits or rendered visual coverage.
recs=[r for x in selected.values()for r in x];ids={r['component_id']for r in recs};need(not(ids&removed),'zero macro removed overlap');sc=collections.defaultdict(lambda:collections.Counter());samples={}
for r in recs:
 for view in ('eye','roof'):
  for f in r['source_face_indices']:
   for q in source_hits[(view,r['component_id'],f)]:
    x,y,z=q['world_hit'];p0=r['parameters'];rule=r['recipe'];W0=1.;extra={}
    if rule=='old_panel_ground_capillary_and_actual_slab_joint_weather':
     u=[x,y][p0['horizontal_axis']];h=.40+.12*np.exp(-((u-p0['corner_u'])/.34)**2);d=z-p0['base_z'];g=p0['top_z']-z;wd=.78*(1-sm(h-.12,h+.10,d));salt=.18*np.exp(-((d-h)/.055)**2);jw=max((np.exp(-((u-j)/(.085+.05*np.clip(g/.72,0,1)))**2)for j in p0['source_true_internal_cap_joint_u']),default=0);wj=.65*jw*(1-sm(.48,.92,g));extra={'ground_mask':float(wd),'salt_edge':float(salt),'joint_mask':float(wj)}
    elif rule=='sheltered_doorhead_dust_under_actual_hood':
     a,b=p0['u_overlap'];h=p0['hood_lower_z'];extra={'hood_mask':float(.60*sm(a,a+.12,y)*(1-sm(b-.12,b,y))*(1-sm(.18,.62,h-z))if z<=h else 0.)}
    elif rule=='salvaged_metal_louver_two_courses':extra={'oxide_edge_mask':float(.40*(1-sm(.008,.035,z-p0['z_bounds'][0])))}
    sc[view][rule]+=1
    for n,w in extra.items():
     if w>.20:sc[view][n+'_strong']+=1
    samples.setdefault(view,[]).append({'component_id':r['component_id'],'source_face':f,'source_pixel':q['pixel'],'world':q['world_hit'],'recipe':rule,'causal_extra_weights':extra})
need(sc['eye']['old_structural_concrete_family']>=200 and sc['eye']['old_panel_ground_capillary_and_actual_slab_joint_weather']>=250 and sc['eye']['sheltered_doorhead_dust_under_actual_hood']>=30 and sc['eye']['salvaged_metal_louver_two_courses']>=20,'minimum raw source camera support')
# Scope exactly named face IDs and current original chunks; bind only after geometry sequencing verifies retained ranges on actual successor.
allpins={str(x.relative_to(B)):sha(x)for x in (S/'FAR_DISTRICT_PLAN.json',S/'FAR_DISTRICT_ARRAYS.npz',S/'FAR_DISTRICT_CHUNK_PLAN.json',S/'FAR_DISTRICT_CHUNKS.npz',A/'ACTUAL_PREFLIGHT.json',A/'FINAL_ACTUAL_RECEIPT.json',M,G,PR)}
for r in recs:
 for q in r['old_exact_source_maps'].values():v=Path(q['path']);need(sha(v)==q['sha256'],'exact CC0 map');allpins[str(v.relative_to(B))]=sha(v)
chunks=collections.defaultdict(set)
for r in recs:chunks[r['chunk']].update(r['original_chunk_triangle_indices'])
q={'state':'SOURCE_ONLY_FAR_NEAR_MATERIAL_HIERARCHY_COMPONENT_FACE_PLAN_NOT_ACTUAL_NOT_RENDER','exact_far_model_sha256':'cfd82e258d7a9a40a74e60d377a4ebb31bdd08c19e786588820905d63cc12c38','component_count':len(ids),'selected_face_count':sum(len(r['source_face_indices'])for r in recs),'selected_chunk_count':len(chunks),'affected_exact_chunks':{k:sorted(v)for k,v in chunks.items()},'macro_removed_overlap_count':len(ids&removed),'selected_components':recs,'source_camera_support_counts':{k:dict(v)for k,v in sc.items()},'source_camera_witnesses':samples,'exact_pins':allpins,'scope':'Material-only source. Exact V/F/UV/tangent geometry retained, only explicit outward chunk polygon slots or strictly equivalent per-face masks; do not mutate old shared material globally. After Macro geometry, remap retained source component ranges by exact arrays before any actual preflight. No route/occlusion or light changes.'};(D/'FAR_MATERIAL_SCOPE_PLAN.json').write_text(json.dumps(q,indent=2)+'\n');print('components',len(ids),'faces',q['selected_face_count'],'chunks',len(chunks),'source counts',q['source_camera_support_counts'])
