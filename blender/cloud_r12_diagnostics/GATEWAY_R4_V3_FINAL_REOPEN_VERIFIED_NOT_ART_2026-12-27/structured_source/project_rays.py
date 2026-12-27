"""Source triangle first-hit forecast for exact actual Far gray pixels; not actual render or occupancy."""
from pathlib import Path
import json,hashlib,numpy as np
from PIL import Image,ImageDraw
H=Path(__file__).resolve().parent;W=H.parent;S=W/'far_gateway_R3_envelope_source';I=W/'far_district_R2_actual_binder_V2/actual_1798348029157647727'
p=json.load(open(H/'GATEWAY_PLAN.json'));P=p['parts'];A=np.load(H/'GATEWAY_ARRAYS.npz');names=list(P);lo=np.array([q['bounds'][0]for q in P.values()]);hi=np.array([q['bounds'][1]for q in P.values()]);Ts=[A[n+'_V'][A[n+'_F']].astype(float)for n in names]
D=np.load(S/'GATEWAY_HERO_RAYS.npz');eye=D['origin'];dirs=D['directions'];yx=D['sample_yx']
def hit(o,d):
 safe=np.where(abs(d)<1e-12,1e-12,d);a=(lo-o)/safe;b=(hi-o)/safe;tmin=np.minimum(a,b).max(1);tmax=np.maximum(a,b).min(1);cand=np.where((tmax>=np.maximum(tmin,0))&(tmax>0))[0]
 if not len(cand):return None
 T=np.concatenate([Ts[i]for i in cand]);owners=np.concatenate([[names[i]]*len(Ts[i])for i in cand]);u=T[:,1]-T[:,0];v=T[:,2]-T[:,0];h=np.cross(d,v);det=np.einsum('ij,ij->i',u,h);m=abs(det)>1e-9;inv=np.divide(1,det,out=np.zeros_like(det),where=m);e=o-T[:,0];uu=inv*np.einsum('ij,ij->i',e,h);q=np.cross(e,u);vv=inv*(q@d);t=inv*np.einsum('ij,ij->i',v,q);ok=m&(uu>=-1e-7)&(vv>=-1e-7)&(uu+vv<=1+1e-7)&(t>0)&(t<200)
 if not ok.any():return None
 tt=float(t[ok].min());return [tt,sorted(set(owners[ok&(abs(t-tt)<.002)]))]
rows=[{'yx':q.tolist(),'source_triangle_first':hit(eye,d)}for q,d in zip(yx,dirs)]
roi=np.array([(600<=q[1]<1100 and q[0]<950)for q in yx]);mask=np.array([q['source_triangle_first']is not None for q in rows]);assert len(rows)==17376
cat={}
def bucket(n):
 n=n.removeprefix('GatewayR4_')
 return next((x for x in ['WestPlant','WestProcessStack','EastExchange','EastSetbackStack','TerminalDogleg','TerminalSetbackStack','EastRemoteProcess','EastRearPlantStack','Bridge','Road','Site']if n.startswith(x)),'other')
for q in rows:
 if q['source_triangle_first']:
  n=bucket(q['source_triangle_first'][1][0]);cat[n]=cat.get(n,0)+1
image=I/'FAR_R2_SUPPORTED_PLAYER_EYE.png';frame=json.load(open(str(image)+'.frame.json'));assert hashlib.file_digest(image.open('rb'),'sha256').hexdigest()==frame['sha256'];im=np.asarray(Image.open(image).convert('RGB'),float).copy();colors={'WestPlant':[160,110,70],'WestProcessStack':[145,95,65],'EastExchange':[130,150,110],'EastSetbackStack':[108,146,140],'TerminalDogleg':[180,100,60],'TerminalSetbackStack':[165,110,75],'Bridge':[70,160,185],'EastRemoteProcess':[109,126,120],'EastRearPlantStack':[95,125,125],'Site':[100,100,100],'Road':[110,110,110]}
for q in rows:
 if not q['source_triangle_first']:continue
 y,x=q['yx'];n=bucket(q['source_triangle_first'][1][0]);b=im[max(0,y-3):y+3,max(0,x-3):x+3];b[:]=b*.24+np.array(colors.get(n,[160,120,70]))*.76
img=Image.fromarray(np.uint8(np.clip(im,0,255))).resize((1280,720));draw=ImageDraw.Draw(img);draw.rectangle((0,0,580,26),fill=(15,15,15));draw.text((6,6),'SOURCE TRIANGLE FORECAST OVER ACTUAL FAR HERO / NOT RENDER',fill=(255,255,255));img.save(H/'SOURCE_GATEWAY_HERO_OVERLAY_NOT_RENDER.png')
out={'state':'SOURCE_ONLY_GATEWAY_TRIANGLE_FIRST_HIT_FORECAST_NOT_OCCUPANCY_OR_RENDER','actual_hero_frame_sha256':frame['sha256'],'total_actual_gray_samples':len(rows),'source_triangle_hits':int(mask.sum()),'source_all_gray_fraction':float(mask.mean()),'central_actual_gray_samples':int(roi.sum()),'source_central_triangle_hits':int((roi&mask).sum()),'source_central_fraction':float((roi&mask).sum()/roi.sum()),'source_first_group_counts':cat,'source_rows':rows,'scope':'Exact new physical source triangle first hits from existing actual supported Far hero camera gray samples only; not actual old no-solid visibility. Actual strategy read-only occupancy hero-ray proof and old route rebind mandatory.'}
(H/'SOURCE_RAY_FORECAST.json').write_text(json.dumps(out,indent=2)+'\n');print({k:v for k,v in out.items()if k!='source_rows'})
