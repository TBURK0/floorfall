"""Conditional exact source route geometry/grade; all actual occupancy checks still required."""
from pathlib import Path
import json,numpy as np
H=Path(__file__).resolve().parent;W=H.parent;S=W/'far_gateway_R3_envelope_source';F=W/'far_district_R2_source'
P=json.load(open(H/'GATEWAY_PLAN.json'));parts=P['parts'];A=np.load(H/'GATEWAY_ARRAYS.npz');names=list(parts);lo=np.array([q['bounds'][0]for q in parts.values()]);hi=np.array([q['bounds'][1]for q in parts.values()]);Ts=[A[n+'_V'][A[n+'_F']].astype(float)for n in names]
Y=P['exact_old_seam_y'];src=json.load(open(F/'FAR_DISTRICT_PLAN.json'));old=np.asarray([[q['lo'],q['hi']]for q in src['parts']]);assert all(not ((np.minimum(old[:,1],hi[i])-np.maximum(old[:,0],lo[i])>1e-6).all(1)).any()for i in range(len(names)))
def hit(o,d,L=200):
 o=np.asarray(o,float);d=np.asarray(d,float);d/=np.linalg.norm(d);safe=np.where(abs(d)<1e-12,1e-12,d);a=(lo-o)/safe;b=(hi-o)/safe;tmin=np.minimum(a,b).max(1);tmax=np.maximum(a,b).min(1);cand=np.where((tmax>=np.maximum(tmin,0))&(tmax>0)&(tmin<L))[0]
 if not len(cand):return None
 T=np.concatenate([Ts[i]for i in cand]);owners=np.concatenate([[names[i]]*len(Ts[i])for i in cand]);u=T[:,1]-T[:,0];v=T[:,2]-T[:,0];h=np.cross(d,v);det=np.einsum('ij,ij->i',u,h);m=abs(det)>1e-9;inv=np.divide(1,det,out=np.zeros_like(det),where=m);e=o-T[:,0];uu=inv*np.einsum('ij,ij->i',e,h);q=np.cross(e,u);vv=inv*(q@d);t=inv*np.einsum('ij,ij->i',v,q);ok=m&(uu>=-1e-7)&(vv>=-1e-7)&(uu+vv<=1+1e-7)&(t>1e-6)&(t<L)
 if not ok.any():return None
 tt=float(t[ok].min());return [tt,sorted(set(owners[ok&(abs(t-tt)<.00002)]))]
# Shared grade target at original north walk, no old actual seam mutation.
samples=[]
for x in np.linspace(-31.82,-28.78,17):
 for y in np.linspace(Y+.015,Y+1.25-.015,11):samples.append((x,y,-.05*(y-Y)/1.25,'Road_ShallowRamp'))
for x in np.linspace(-31.82,-28.78,17):
 for y in np.linspace(Y+1.25+.02,66.08,44):samples.append((x,y,-.05,'Road_Longitudinal'))
for x in np.linspace(-31.82,-18.28,70):
 for y in np.linspace(66.18,69.22,17):samples.append((x,y,-.05,'Road_EastDogleg'))
for x in np.linspace(-21.32,-18.28,17):
 for y in np.linspace(69.32,75.92,34):samples.append((x,y,-.05,'Road_EastTurn'))
for x,y,z,n in samples:
 h=hit([x,y,.35],[0,0,-1],.8);assert h and abs(.35-h[0]-z)<3e-5 and 'GatewayR4_'+n in h[1],(x,y,z,n,h)
 assert hit([x,y,z+.025],[0,0,1],2.1)is None
 # entire protected road min 5.5m headroom, including crossing. Physical grade z0→−.05.
 assert hit([x,y,z+.025],[0,0,1],5.47)is None,(x,y,z)
# Ground access thresholds: source exact openings and ramps, outside and inside support continuously.
bounds={q.split('_')[0]:None for q in names};env=json.load(open(S/'GATEWAY_ENVELOPE_PLAN.json'))['conditional_envelopes'];wall={'WestPlant':env['west_plant_forecourt'],'EastExchange':env['east_exchange_podium'],'TerminalDogleg':env['terminal_dogleg_mass'],'EastRemoteProcess':env['east_secondary_mass_distant']}
threshold=[];doors=[]
for q in P['openings']:
 if q['kind']!='ground_service_access':continue
 b=wall[q['tag']];side=q['side'];u,U=q['u'];x0,y0,_=b[0];x1,y1,_=b[1];f=y0 if side=='S'else y1 if side=='N'else x0 if side=='W'else x1;sgn=-1 if side in ('S','W')else 1
 for a in np.linspace(u+.14,U-.14,7):
  for h in np.linspace(.31,2.20,7):
   o=[a,f+sgn*.22,h]if side in ('N','S')else[f+sgn*.22,a,h];d=[0,-sgn,0]if side in('N','S')else[-sgn,0,0];assert hit(o,d,.46)is None,(q,a,h);doors.append([q['tag'],a,h])
  for v in np.linspace(-.22,.66,7):
   x,y=(a,f+sgn*v)if side in('N','S')else(f+sgn*v,a);z=.18 if v<0 else .18*(1-v/.70)
   h=hit([x,y,.45],[0,0,-1],.8);assert h and abs(.45-h[0]-z)<3e-5,(q,x,y,h,z);assert hit([x,y,z+.025],[0,0,1],2.1)is None;threshold.append([x,y,z])
# Transfer bridge actual physical source floor and clear path between opposing new floor slabs.
bridge=[]
for x in np.linspace(-33.25,-27.35,35):
 for y in np.linspace(61.53,63.07,9):
  h=hit([x,y,6.55],[0,0,-1],.5);assert h and abs(h[0]-.25)<2e-5 and any(n in h[1] for n in ['GatewayR4_Bridge_MainDeck','GatewayR4_WestPlant_Slab_6p30','GatewayR4_EastExchange_Slab_6p30']),(x,y,h)
  assert hit([x,y,6.325],[0,0,1],2.1)is None,(x,y);bridge.append([x,y])
# Exact old Far north walk source seam y before new y. Actual old 68 support samples pending read-only probe.
for y in [55.18,55.6,56.0,56.18]:
 for x in np.linspace(-31.82,-28.78,17):assert hit([x,y,.35],[0,0,-1],.75)is None and hit([x,y,.025],[0,0,1],2.1)is None
out={'state':'SOURCE_ONLY_STRUCTURED_GATEWAY_ROUTES_NOT_ACTUAL','old_far_source_positive_AABB_overlap_count':0,'source_old_seam_no_intrusion68':68,'new_road_support_grade_headroom_count':len(samples),'source_road_min_headroom_m':5.5,'source_ground_opening_ray_count':len(doors),'source_threshold_support_headroom_count':len(threshold),'new_bridge_support_headroom_count':len(bridge),'source_bridge_clear_swept_width_m':1.54,'source_bridge_support_rows':bridge,'source_grade_transition_m':[0,-.05],'source_grade_ramp_length_m':1.25,'scope':'Source triangles first-hit exact grade/clearance with actual old source seam from prior Far plans. No full actual route or native proof. Transfer bridge level access between opposite new floors is source checked; no claim vertical navigation from grade yet.'}
(H/'ROUTE_AUDIT.json').write_text(json.dumps(out,indent=2)+'\n');print({k:v for k,v in out.items()if not isinstance(v,list)})
