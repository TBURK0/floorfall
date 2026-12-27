"""Offline source component visibility diagnostic against exact actual Far eye/roof. No Blender."""
from pathlib import Path
import json,hashlib,collections
import numpy as np
from PIL import Image
D=Path(__file__).resolve().parent;W=D.parent;B=W.parent;S=W/'far_district_R2_source';A=W/'far_district_R2_actual_binder_V2/actual_1798348029157647727';M=W/'far_workshop_R3_source/MACRO_PLAN.json';P=W/'far_context_occupancy_probe_source/actual_1798343550209390559';O=W/'occupancy';read=lambda p:json.loads(Path(p).read_text());sha=lambda p:hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest();need=lambda v,m:None if v else (_ for _ in ()).throw(RuntimeError(str(m)))
j=read(S/'FAR_DISTRICT_PLAN.json');ch=read(S/'FAR_DISTRICT_CHUNK_PLAN.json');macro=read(M);removed=set(macro['removed_explicit_components']);arr=np.load(S/'FAR_DISTRICT_ARRAYS.npz',allow_pickle=False);actual=read(A/'ACTUAL_PREFLIGHT.json');factual=read(A/'FINAL_ACTUAL_RECEIPT.json');need(sha(A/'FAR_DISTRICT_R2_EDITABLE.blend')=='cfd82e258d7a9a40a74e60d377a4ebb31bdd08c19e786588820905d63cc12c38','exact Far actual predecessor bytes');need((A/'actual_natural_exit.txt').read_text().strip()=='0' and actual['actual_component_ranges']==4302,'actual exact source lineage');rows=[];tri=[];bounds=[]
for r in j['parts']:
 v=arr[r['id']+'_V'];f=arr[r['id']+'_F'];need(np.array_equal(v.min(0),np.float32(r['lo']))and np.array_equal(v.max(0),np.float32(r['hi'])),'exact bounds');rows.append(dict(r,kind='far_source'));tri.append(v[f].astype(float));bounds.append([v.min(0),v.max(0)])
# Include all existing available old actual evaluated occupancy sources, explicitly *not* whole current scene.
old={}
for qfile,nfile in [(O/'ACTUAL_WEST_SIDE_CITY_PROBE.json',O/'ACTUAL_SIDE_CITY_TRIANGLES.npz'),(P/'ACTUAL_FAR_OCCUPANCY_RECEIPT.json',P/'ACTUAL_FAR_EVALUATED_OCCUPANCY.npz')]:
 r=read(qfile);need(sha(nfile)==r['actual_npz_sha256'],'exact old actual query array');n=np.load(nfile,allow_pickle=False)
 for x in r['actual_object_records']:
  v=n[x['key']+'_V'];f=n[x['key']+'_F'];old[x['name']]=(v,f)
for n,(v,f)in old.items():
 rows.append({'name':n,'id':n,'kind':'old_actual_query','building':'old retained query','role':'old_unmodified','semantic':'old_evaluated'});tri.append(v[f].astype(float));bounds.append([v.min(0),v.max(0)])
lo,hi=np.asarray(bounds,float).transpose(1,0,2);T=[(q,q[:,1]-q[:,0],q[:,2]-q[:,0])for q in tri]
def ray(o,d):
 inv=1/np.where(abs(d)>1e-13,d,np.sign(d+1e-20)*1e-13);a=(lo-o)*inv;b=(hi-o)*inv;start=np.max(np.minimum(a,b),axis=1);end=np.min(np.maximum(a,b),axis=1);inds=np.where((end>=np.maximum(start,0))&(end>0))[0];inds=inds[np.argsort(start[inds])];best=np.inf;ii=None;ff=None
 for k in inds:
  if start[k]>best+1e-7:break
  q,e1,e2=T[k];p=np.cross(d,e2);det=np.einsum('ij,ij->i',e1,p);ok=abs(det)>1e-12;iv=np.divide(1.,det,out=np.zeros_like(det),where=ok);s=o-q[:,0];u=np.einsum('ij,ij->i',s,p)*iv;w=np.cross(s,e1);v=w@d*iv;t=np.einsum('ij,ij->i',e2,w)*iv;valid=ok&(u>=-1e-8)&(v>=-1e-8)&(u+v<=1+1e-8)&(t>1e-5);tt=np.where(valid,t,np.inf);k0=int(np.argmin(tt));t0=tt[k0]
  if t0<best:best=t0;ii=k;ff=k0
 if ii is None:return None
 q,e1,e2=T[ii];no=np.cross(e1[ff],e2[ff]);no/=np.linalg.norm(no);return ii,ff,o+d*best,no
result={}
for label,fname in [('eye','FAR_R2_SUPPORTED_PLAYER_EYE.png'),('roof','FAR_R2_WEST_R4_TERMINAL_R2_WEST_COMBINED_NORTH_T_ROOF_FULLFIT.png')]:
 p=A/fname;fr=read(A/(fname+'.frame.json'));need(sha(p)==fr['sha256'],'actual frame exact');img=np.asarray(Image.open(p).convert('RGB'));cam=np.array(fr['camera_matrix']);origin=cam[:3,3];lens=fr['lens_mm'];M0=cam[:3,:3];hits=[];counts=collections.Counter();
 for y in range(12,1080,24):
  for x in range(12,1920,24):
   d=M0@np.array([((x+.5)/1920-.5)*36,(.5-(y+.5)/1080)*36*1080/1920,-lens]);d/=np.linalg.norm(d);h=ray(origin,d)
   if not h:continue
   k,fi,pt,no=h;r=rows[k];rgb=img[y,x].tolist();gray=max(abs(np.array(rgb)-[209,214,215]))<=2
   rec={'pixel':[x,y],'kind':r['kind'],'id':r['id'],'building':r['building'],'semantic':r['semantic'],'role':r['role'],'world_hit':pt.tolist(),'normal':no.tolist(),'source_triangle':int(fi),'rgb':rgb,'cue_gray':bool(gray),'macro_removed':r['id'] in removed};hits.append(rec);counts[(r['building'],r['role'],r['semantic'])]+=1
 result[label]={'frame_sha256':sha(p),'sample_count':len(range(12,1080,24))*len(range(12,1920,24)),'hits':hits,'owner_role_semantic_counts':[[*k,v]for k,v in counts.most_common()]}
 print(label,counts.most_common(12),flush=True)
(D/'FAR_SOURCE_PROJECTION_RECEIPT.json').write_text(json.dumps({'state':'SOURCE_COMPONENT_TRIANGLE_AND_PRIOR_QUERY_PROJECTION_NOT_ACTUAL_CURRENT_FIRST_HIT','model_sha256':'cfd82e258d7a9a40a74e60d377a4ebb31bdd08c19e786588820905d63cc12c38','far_source_component_count':len(j['parts']),'prior_available_actual_query_object_count':len(old),'macro_removed_component_count':len(removed),'views':result,'scope':'Source exact triangles + prior old evaluated query arrays (not full actual current scene). Camera sensors 36mm, 24px sampled. No actual first-hit, image change, or shader claim.'},separators=(',',':'))+'\n')
