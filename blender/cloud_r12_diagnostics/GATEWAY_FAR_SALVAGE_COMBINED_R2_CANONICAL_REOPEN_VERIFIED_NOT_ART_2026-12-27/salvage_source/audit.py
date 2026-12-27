from pathlib import Path
import ast,json,hashlib,numpy as np,collections
H=Path(__file__).resolve().parent;W=H.parent;G=W/'far_gateway_R4_structured_source';R=W.parent
def read(p):return json.load(open(p))
P=read(H/'SALVAGE_PLAN.json')['parts'];O=read(G/'GATEWAY_PLAN.json')['parts'];A=np.load(H/'SALVAGE_ARRAYS.npz');names=list(P);lo=np.array([q['bounds'][0]for q in P.values()]);hi=np.array([q['bounds'][1]for q in P.values()]);Ts=[A[n+'_V'][A[n+'_F']].astype(float)for n in names]
oldlo=np.array([q['bounds'][0]for q in O.values()]);oldhi=np.array([q['bounds'][1]for q in O.values()])
tree=ast.parse((G/'route_audit.py').read_text());fn=next(x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name=='hit');exec(compile(ast.Module(body=[fn],type_ignores=[]),'ray_helper','exec'),globals())
# Exact closed manifold and orientation. Native donor UV deliberately excluded from metric chart check.
rows=[];new_pos=[];old_pos=[];graph={n:set()for n in names};host_edges=[]
for i,n in enumerate(names):
 V=A[n+'_V'];F=A[n+'_F'];U=A[n+'_UV'];T=Ts[i];ee=collections.Counter((int(t[j]),int(t[(j+1)%3]))for t in F for j in range(3));assert all(k==1 and ee.get((b,a))==1 for (a,b),k in ee.items()),n
 vol=float(np.einsum('ij,ij->i',T[:,0],np.cross(T[:,1],T[:,2])).sum()/6);assert vol>0,n
 d=np.minimum(hi[i],oldhi)-np.maximum(lo[i],oldlo);assert not (d>1e-6).all(1).any(),n
 for j in np.where((d>=-1e-6).all(1))[0]:
  # Every actual contact only intended old floor top, exact source min z. Bag contact vertex vs structural face explicitly distinct.
  if abs(lo[i,2]-oldhi[j,2])<1e-6 and (d[j,:2]>0).all():host_edges.append([n,list(O)[j],float(lo[i,2]),'native donor vertex seat' if 'donor_native_UV' in P[n] else 'structural bottom face seat'])
 d=np.minimum(hi[i],hi)-np.maximum(lo[i],lo)
 for j in np.where((d>=-1e-6).all(1)&(np.arange(len(names))>i))[0]:
  if (d[j]>1e-6).all():new_pos.append([n,names[j]])
  if (d[j]>=-1e-6).all() and (d[j]>1e-6).sum()>=2:graph[n].add(names[j]);graph[names[j]].add(n)
 rows.append([n,len(F),vol])
assert new_pos==[['SalvageR1_WestShutter_TornSkin','SalvageR1_WestShutter_TornSkinFoot']]
seen={n for n,_,_,_ in host_edges};stack=list(seen)
while stack:
 for x in graph[stack.pop()]:
  if x not in seen:seen.add(x);stack.append(x)
assert len(seen)==len(names),set(names)-seen
# Copy exact predecessor route algorithms, evaluate only candidate intersections, not false support claims.
Y=read(G/'GATEWAY_PLAN.json')['exact_old_seam_y'];samples=[]
for x in np.linspace(-31.82,-28.78,17):
 for y in np.linspace(Y+.015,Y+1.25-.015,11):samples.append((x,y,-.05*(y-Y)/1.25))
for x in np.linspace(-31.82,-28.78,17):
 for y in np.linspace(Y+1.25+.02,66.08,44):samples.append((x,y,-.05))
for x in np.linspace(-31.82,-18.28,70):
 for y in np.linspace(66.18,69.22,17):samples.append((x,y,-.05))
for x in np.linspace(-21.32,-18.28,17):
 for y in np.linspace(69.32,75.92,34):samples.append((x,y,-.05))
for x,y,z in samples:
 assert hit([x,y,.35],[0,0,-1],.8)is None and hit([x,y,z+.025],[0,0,1],5.47)is None
env=read(W/'far_gateway_R3_envelope_source/GATEWAY_ENVELOPE_PLAN.json')['conditional_envelopes'];wall={'WestPlant':env['west_plant_forecourt'],'EastExchange':env['east_exchange_podium'],'TerminalDogleg':env['terminal_dogleg_mass'],'EastRemoteProcess':env['east_secondary_mass_distant']}
doors=threshold=0
for q in read(G/'GATEWAY_PLAN.json')['openings']:
 if q['kind']!='ground_service_access':continue
 b=wall[q['tag']];side=q['side'];u,U=q['u'];x0,y0,_=b[0];x1,y1,_=b[1];f=y0 if side=='S'else y1 if side=='N'else x0 if side=='W'else x1;sgn=-1 if side in ('S','W')else 1
 for a in np.linspace(u+.14,U-.14,7):
  for h in np.linspace(.31,2.20,7):
   o=[a,f+sgn*.22,h]if side in('N','S')else[f+sgn*.22,a,h];d=[0,-sgn,0]if side in('N','S')else[-sgn,0,0];assert hit(o,d,.46)is None;doors+=1
  for v in np.linspace(-.22,.66,7):
   x,y=(a,f+sgn*v)if side in('N','S')else(f+sgn*v,a);z=.18 if v<0 else .18*(1-v/.70);assert hit([x,y,.45],[0,0,-1],.8)is None and hit([x,y,z+.025],[0,0,1],2.1)is None;threshold+=1
for x,y in read(G/'ROUTE_AUDIT.json')['source_bridge_support_rows']:
 assert hit([x,y,6.55],[0,0,-1],.5)is None and hit([x,y,6.325],[0,0,1],2.1)is None
# All props west/east recess stay inside true structural face, not side walk.
for n,q in P.items():
 if 'WestShutter' in n:assert q['bounds'][1][0]<=O['GatewayR4_WestPlant_Slab_0p18']['bounds'][1][0]
 if 'EastShutter' in n:assert q['bounds'][0][0]>=O['GatewayR4_EastExchange_Slab_0p18']['bounds'][0][0]
# Prior optics original exactly measured and no new hits.
e=read(R/'e10/checkpoint/ACTUAL_MERGE_PREFLIGHT.json');eye=np.array(read(R/'e10/review/actual/STREET_FIXED_MERGED.png.frame.json')['matrix'])[:3,3]
for q in e['actual_320_wet_preserved']['actual_all_320_ray_trace_records']:
 t=np.array(q['actual_target_m']);d=t-eye
 assert hit(eye,d,np.linalg.norm(d)+.004)is None and hit(t+np.array(q['actual_geo_normal'])*.0005,q['actual_reflected_direction'])is None
w=read(W/'street_edge_R4_source/WET_MASK_SOURCE_PROOF.json');e=np.array(w['eye_actual_camera_origin_m']);t=np.array(w['reflected_mirror_target_road_m']);l=np.array(w['existing_actual_visible_pale_practical_source_center_m']);assert hit(e,t-e,np.linalg.norm(t-e)+.001)is None and hit(t+[0,0,.0005],l-t,np.linalg.norm(l-t)+.03)is None
# Prior fixed roof/street source positions from exact prior actual paths. No new geometry can become nearer than previously occupied source/actual.
I=W/'far_district_R2_actual_binder_V2/actual_1798348029157647727';q0=read(W/'far_context_occupancy_probe_source/actual_1798343550209390559/ACTUAL_FAR_OCCUPANCY_RECEIPT.json')
pf=read(I/'ACTUAL_PREFLIGHT.json');f=read(I/'FAR_R2_WEST_R4_TERMINAL_R2_WEST_COMBINED_NORTH_T_ROOF_FULLFIT.png.frame.json');eye=np.array(f['camera_matrix'])[:3,3]
roofn=0
for q,r in zip(q0['actual_roof_white_ray_rows'],pf['actual_white_roof_2079_old_no_hit_replayed_and_new_rows']):
 h=hit(eye,q['direction_world']);oldr=r['actual']
 if h:
  roofn+=1
  if oldr:assert h[0]>=oldr['distance']-.002
q0=read(W/'occupancy/ACTUAL_WEST_SIDE_CITY_PROBE.json');f=read(W/'baseline/WEST_STREET_OIDN.png.frame.json');eye=np.array(f['matrix_world'])[:3,3]
oldrows=read(W/'street_edge_R4_actual_binder/retention_recovery_V5_1798347318379633963/ACTUAL_PREFLIGHT.json')['actual_1649_terminal_white_same_first_owner_and_point'];streetn=0
for q,r in zip(q0['actual_white_ray_rows'],oldrows):
 h=hit(eye,q['direction_world'])
 if h:
  streetn+=1
  if r:assert h[0]>=np.linalg.norm(np.array(r[0][1])-eye)-.002
# Source-only close eye from exact protected longitudinal travel center x and preserved grade, forward along north. No Blender render.
# Camera geometry physical ray sampled from 60° HFOV and 16:9, eye z=grade+1.62.
OA=np.load(G/'GATEWAY_ARRAYS.npz');onames=list(O);oldTs=[OA[n+'_V'][OA[n+'_F']].astype(float)for n in onames]
env0=dict(hit.__globals__);env0.update(names=onames,lo=oldlo,hi=oldhi,Ts=oldTs);import types
old_hit=types.FunctionType(hit.__code__,env0)
close=[]
for eye0,look in [([-30.3,58.15,1.57],[-32.95,62.05,.8]),([-30.3,64.65,1.57],[-35.6,67.45,.72]),([-25.0,67.7,1.57],[-35.9,69.83,.53])]:
 eye0=np.array(eye0);fwd=np.array(look)-eye0;fwd/=np.linalg.norm(fwd);right=np.cross(fwd,[0,0,1.]);right/=np.linalg.norm(right);up=np.cross(right,fwd);k=np.tan(np.pi/6);near=0
 for u in np.linspace(-1,1,64):
  for v in np.linspace(-1,1,36):
   d=fwd+right*u*k+up*v*k*9/16;d/=np.linalg.norm(d);h=hit(eye0,d)
   if h:
    prev0=old_hit(eye0,d,200)
    if prev0 is None or h[0]<prev0[0]-.002:near+=1
 close.append({'actual_future_route_source_eye':eye0.tolist(),'look_at_source_cluster':look,'nearer_pixels':near,'sample_count':2304,'scope':'source only local physical camera, not inherited actual camera or render'})
# Exact prior hero gray-ray sample already computed by Gateway, now candidate nearer source count.
D=np.load(W/'far_gateway_R3_envelope_source/GATEWAY_HERO_RAYS.npz');prev=read(G/'SOURCE_RAY_FORECAST.json')['source_rows'];vis=[];behind=0
for q,d in zip(prev,D['directions']):
 h=hit(D['origin'],d)
 if h:
  if q['source_triangle_first'] is None or h[0]<q['source_triangle_first'][0]-.002:vis.append([q['yx'],h,q['source_triangle_first']])
  else:behind+=1
out={'state':'SOURCE_ONLY_NOT_ACTUAL','geometry':rows,'new_positive_AABB_only_declared_skin_foot':new_pos,'old_positive_AABB':0,'source_contact_AABB_host_candidates':host_edges,'source_root_connectivity_candidate_count':len(seen),'new_road_grade_headroom_no_intrusion':len(samples),'doors_no_intrusion':doors,'threshold_no_intrusion':threshold,'bridge_no_intrusion':315,'old_east_wet_320_legs_clear':640,'old_west_mirror_legs_clear':2,'roof_2079_candidate_hit_count':roofn,'street_1649_candidate_hit_count':streetn,'close_route_source_visibility':close,'hero_predicted_nearer_source_rows':vis,'hero_source_hits_behind':behind,'scope':'AABB contact graph is conservative not exact physical contact area. Native donor has exact min z vertex grounding. Actual full routes, poses, optical exact old owner and source visibility mandatory before adoption.'};(H/'AUDIT.json').write_text(json.dumps(out,indent=2)+'\n');print(len(names),sum(q[1]for q in rows),'hero nearer',len(vis),'behind',behind,'root',len(seen))
