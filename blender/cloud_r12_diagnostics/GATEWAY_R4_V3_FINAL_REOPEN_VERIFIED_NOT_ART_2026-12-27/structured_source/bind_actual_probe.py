"""Read exact V2 actual occupancy receipt and independently prove source geometry old seam contacts; no Blender."""
from pathlib import Path
import json,hashlib,numpy as np
H=Path(__file__).resolve().parent;W=H.parent
I=W/'far_gateway_R3_envelope_source/actual_probe_V2_source/actual_1798350517964992637';F=W/'far_district_R2_source';S=W/'far_gateway_R3_envelope_source'
def read(p):return json.load(open(p))
def sha(p):return hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()
R=read(I/'ACTUAL_GATEWAY_OCCUPANCY_RECEIPT.json');Z=np.load(I/'ACTUAL_GATEWAY_EVALUATED_OCCUPANCY.npz');P=read(H/'GATEWAY_PLAN.json');A=np.load(H/'GATEWAY_ARRAYS.npz');C=read(F/'FAR_DISTRICT_CHUNK_PLAN.json');CA=np.load(F/'FAR_DISTRICT_CHUNKS.npz');src=read(F/'FAR_DISTRICT_PLAN.json')
assert (I/'actual_natural_exit.txt').read_text().strip()=='0'and sha(I/'ACTUAL_GATEWAY_OCCUPANCY_RECEIPT.json')=='7f7c6cb15d2f968f7152fa1f69746c6d213b483870019b5aa736e2fe57352237'
assert sha(I/'ACTUAL_GATEWAY_EVALUATED_OCCUPANCY.npz')==R['actual_npz_sha256']=='6ee13ef0ec7b6d3751b975f0775443386196c99b2244e1834f5a259fe2da79c4'
assert R['exact_model_sha256']==P['exact_far_actual_nat0_model_sha256']=='cfd82e258d7a9a40a74e60d377a4ebb31bdd08c19e786588820905d63cc12c38'
assert R['actual_current_candidate_count']==2 and R['actual_hero_gray_first_solid_counts']=={'NO_SOLID_HIT':2172}and len(R['actual_old_north_walk_seam_support_68'])==68
Y=P['exact_old_seam_y'];names={q['id']:q['name']for q in src['parts']}
def cross(a,b):return a[0]*b[1]-a[1]*b[0]
def area(p):
 p=np.array(p);return abs(np.sum(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1)))/2 if len(p)>2 else 0.
def clip(A,B):
 if cross(B[1]-B[0],B[2]-B[0])<0:B=B[::-1]
 p=list(A)
 for a,b in zip(B,np.roll(B,-1,axis=0)):
  out=[];e=b-a
  for u,v in zip(p,p[1:]+p[:1]):
   du=cross(e,u-a);dv=cross(e,v-a)
   if du>=-1e-10:out.append(u)
   if (du>=-1e-10)!=(dv>=-1e-10):out.append(u+(v-u)*du/(du-dv))
  p=out
  if not p:return 0.
 return area(p)
contacts=[];unknown=[];oldparity=[];aggregate={}
for q in R['actual_evaluated_object_records']:
 k=q['key'];name=q['name'];ck=name.removeprefix('FarR2_');V=Z[k+'_V'];FF=Z[k+'_F'];PP=Z[k+'_P'];M=Z[k+'_M']
 for t,a in [('V',V),('F',FF),('P',PP),('M',M)]:assert hashlib.sha256(a.tobytes()).hexdigest()==q['array_sha256'][t]
 # Direct actual evaluated loops parity with exact original semantic chunk triangle soup.
 assert np.array_equal(V,CA[ck+'_V'])and np.array_equal(FF,CA[ck+'_F'])and np.array_equal(PP,np.arange(len(FF),dtype=PP.dtype)) and not M.any()
 c=next(v for v in C['chunks']if v['chunk']==ck);own=np.empty(len(FF),object)
 for a in c['component_ranges']:own[a['triangle_first']:a['triangle_first']+a['triangle_count']]=names[a['source_id']]
 T=V[FF].astype(float);oldparity.append({'object':name,'triangles':len(FF),'exact_array_V_F_P_M':True,'semantic_ranges':len(c['component_ranges'])})
 old_bounds=np.asarray(q['actual_bounds'])
 for n,p in P['parts'].items():
  l,h=np.asarray(p['bounds']);d=np.minimum(h,old_bounds[1])-np.maximum(l,old_bounds[0]);assert not (d>1e-6).all(),(n,name,d)
  if np.any(d<-1e-6):continue
  vv=A[n+'_V'];ff=A[n+'_F'];tt=vv[ff].astype(float)
  for i,t in enumerate(T):
   if np.max(abs(t[:,1]-Y))>1e-6:continue
   no=np.cross(t[1]-t[0],t[2]-t[0]);no/=np.linalg.norm(no)
   for j,u in enumerate(tt):
    if np.max(abs(u[:,1]-Y))>1e-6:continue
    ar=clip(t[:,[0,2]],u[:,[0,2]])
    if ar>1e-8:
     nn=np.cross(u[1]-u[0],u[2]-u[0]);nn/=np.linalg.norm(nn)
     assert no@nn<-1+1e-8,(n,name,i,j)
     contacts.append({'old_object':name,'old_semantic':own[i],'old_actual_triangle':i,'new_part':n,'new_source_triangle':j,'area_m2':ar,'opposite_facing':True})
     key=(own[i],n);aggregate[key]=aggregate.get(key,0)+ar
# Exact expected original contacts: full bearing width and full grade continuous old walk excluding no spaces.
assert abs(sum(v for (n,m),v in aggregate.items()if m=='GatewayR4_Site_Bearing')-41*.17)<3e-5
assert abs(sum(v for (n,m),v in aggregate.items()if m!='GatewayR4_Site_Bearing')-41*.25)<3e-5
# Every exact actual no-hit hero ray is a subset of source all-gray rays; source direction/origin and screen coordinate same.
f=read(H/'SOURCE_RAY_FORECAST.json');D=np.load(S/'GATEWAY_HERO_RAYS.npz');rows=f['source_rows'][::8]
assert len(rows)==len(R['actual_hero_gray_ray_rows'])==2172
hits=0;center=0;centerhits=0;out=[]
for a,b,dy in zip(rows,R['actual_hero_gray_ray_rows'],D['directions'][::8]):
 assert a['yx']==b['yx']and b['actual_first_solid'] is None and np.max(abs(np.asarray(b['direction_world'])-dy))<1e-12
 y,x=a['yx'];inside=(600<=x<1100 and y<950);center+=inside
 if a['source_triangle_first']:hits+=1;centerhits+=inside
 out.append({'yx':a['yx'],'actual_old_no_solid':True,'source_new_first':a['source_triangle_first']})
# Exact old seam support evidence owner/grade, new parts all y at/after the old seam.
for r in R['actual_old_north_walk_seam_support_68']:
 assert r['actual_headroom_clear'] and r['actual_support']['name']=='FarR2_site__walk__00'and abs(r['actual_support']['world_hit'][2])<2e-5 and r['xy'][1]<Y
out={'state':'SOURCE_EXACT_ACTUAL_GATEWAY_OCCUPANCY_REBIND_OLD_SEAM_NO_ACTUAL_NEW_GEOMETRY','exact_stable_far_model_sha256':R['exact_model_sha256'],'actual_probe_receipt_sha256':sha(I/'ACTUAL_GATEWAY_OCCUPANCY_RECEIPT.json'),'actual_probe_npz_sha256':sha(I/'ACTUAL_GATEWAY_EVALUATED_OCCUPANCY.npz'),'actual_old96_triangle_parity':oldparity,'zero_actual_old_positive_AABB_overlaps':True,'exact_old_opposed_triangle_face_contacts':contacts,'aggregate_exact_semantic_contacts':[{'old_semantic':n,'new_part':m,'area_m2':a}for (n,m),a in aggregate.items()],'exact_old_bearing_contact_total_m2':sum(v for (n,m),v in aggregate.items()if m=='GatewayR4_Site_Bearing'),'exact_old_walk_contact_total_m2':sum(v for (n,m),v in aggregate.items()if m!='GatewayR4_Site_Bearing'),'old_actual_north_walk68_support_and_headroom_preserved_source':True,'actual_old_gray_no_solid_sample_count':len(rows),'these_actual_no_solid_source_new_hit_count':hits,'these_actual_central_no_solid_count':center,'these_actual_central_source_new_hit_count':centerhits,'hero_ray_subset':out,'scope':'Exact latest Far actual read-only capture current old 96 triangles V/F/P/M and physical old seam contact by actual triangles; exact same old hero ray prior no hit and source new triangle predictions only. Actual final geometry, routes, material/world and optics must independently rebind; no source render/native claim.'}
(H/'ACTUAL_OLD_OCCUPANCY_SOURCE_REBIND.json').write_text(json.dumps(out,indent=2)+'\n');print('contacts',len(contacts),'bearing/walk',out['exact_old_bearing_contact_total_m2'],out['exact_old_walk_contact_total_m2'],'source actual old nohit subset',hits,'of',len(rows),centerhits,'of',center)
