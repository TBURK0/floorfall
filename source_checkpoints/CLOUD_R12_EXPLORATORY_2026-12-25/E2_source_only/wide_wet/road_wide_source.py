"""E2 wide integral shallow-road source proposal; no Blender entry point, no scene mutation.
Reuses exact E1/R3 proof and physical profile with wider asymmetric radial rings and local bounded shoulder weights. Pure source only.
"""
from pathlib import Path
import math,runpy,hashlib,ast,json
HERE=Path(__file__).resolve().parent; BASE=HERE.parent
PRIOR=BASE/'floorfall_cloud_r12_wet_street_integration_source'/'wet_street_integration.py'
E1=BASE/'floorfall_cloud_r12_facade_E1E'
PINS={'build_facade_E1E.py':'4d03d7b5adc04477dfc9943bcdfc171e3ceadc36b5352859fc4539def4674981','SOURCE_RECEIPT.json':'9190132d2b8af439cb5aac1d287d6fdb684448912e2992ee390d76550f77e09d','WET_BINDING_RECEIPT.json':'99540128e3a2319fbe132ccc8752a93bbe960f9dc6596f5fd7029a7d14867abd','street_eye.png':'7eb7b864b676d68fd4a7255e1e959167dd13d44a763fc607995e8966e2fc3ccc','street_eye_dry.png':'00f1c7a392818d68f76fcb901d43808d98f532cf9719eada5182a61295b4fd2b'}
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(PRIOR)=='d27f03f6f10da33730f796108576d9b05f89aa2e3c4962ca815e462f79b3014e'
assert sha(PRIOR.parent/'SOURCE_RECEIPT.json')=='05a3390cef602b886bd53ba4a7ed8945a7b742c9e34d770d7061b5243e564c0c'
for n,h in PINS.items():assert sha(E1/n)==h
old=runpy.run_path(str(PRIOR));g=old['proof'].__globals__;baseproof=old['proof'];ROAD=old['ROAD'];CENTER=(3.50,-2.02);RADII=(4.15,3.05,.59,1.02) # east,west,north,south

def rings():
 x0,y0,x1,y1=ROAD;C=CENTER;angles=set()
 # Turn parameterized ellipse samples into true world radial directions, then include rectangle corners.
 for i in range(128):
  t=2*math.pi*i/128;ca,sa=math.cos(t),math.sin(t)
  angles.add(math.atan2((RADII[2] if sa>=0 else RADII[3])*sa,(RADII[0] if ca>=0 else RADII[1])*ca)%(2*math.pi))
 angles.update(math.atan2(y-C[1],x-C[0])%(2*math.pi)for x in(x0,x1)for y in(y0,y1));angles=sorted(angles);inner=[];damp=[];outer=[]
 for a in angles:
  ca,sa=math.cos(a),math.sin(a);rx=RADII[0] if ca>=0 else RADII[1];ry=RADII[2] if sa>=0 else RADII[3];ell=1/math.sqrt((ca/rx)**2+(sa/ry)**2);t=math.atan2(sa/ry,ca/rx)
  r=ell*(1+.065*math.sin(3*t+.2)+.035*math.cos(5*t-.7)+.025*math.sin(7*t+.3));x,y=r*ca,r*sa;inner.append((C[0]+x,C[1]+y))
  fac=1.20+.06*max(0,ca)+.10*max(0,-sa);damp.append((C[0]+fac*x,C[1]+fac*y))
  rv=min((x1-C[0])/ca if ca>1e-10 else (x0-C[0])/ca if ca< -1e-10 else float('inf'),(y1-C[1])/sa if sa>1e-10 else (y0-C[1])/sa if sa< -1e-10 else float('inf'))
  outer.append((min(x1,max(x0,C[0]+rv*ca)),min(y1,max(y0,C[1]+rv*sa))))
 return inner,damp,outer

def geometry():
 r3=runpy.run_path(str(old['R3']/'road_wet_study.py'));rg=r3['mesh'].__globals__;rg.update({'C':CENTER,'ROAD':ROAD,'ROAD_BOTTOM':-.20,'WALL_GAP_FACTOR':.00060,'rings':rings})
 road,water,(lip,damp,outer)=rg['mesh']();n=len(lip)
 # Retain physical R3 geometry; adjust the source spatial damp shoulder only. Damping never changes dry control.
 radius=[math.hypot(x-CENTER[0],y-CENTER[1])for x,y in lip];lo,hi=min(radius),max(radius)
 rim=[.25+.18*(q-lo)/(hi-lo)for q in radius]
 wet=road['wetness'];wet[2*n:3*n]=[.52*q for q in rim];wet[3*n:4*n]=rim
 for k,(t,z) in enumerate(reversed(rg['PROFILE'][1:-1])):
  wet[(4+k)*n:(5+k)*n]=[rg['wetness_profile'](t,q)for q in rim]
 road['rim_wetness_range']=[min(rim),max(rim)];assert all(0<=x<=1 for x in wet) and all(x==0 for x in wet[:2*n]);
 for part in (road,water):part['vertices']=[(x,y,z+old['GRADE'])for x,y,z in part['vertices']]
 return road,water,(lip,damp,outer),r3

def bounds(poly):return [[min(p[i]for p in poly)for i in (0,1)],[max(p[i]for p in poly)for i in (0,1)]]

def reflection_envelopes(roadproof,wp,damp):
 # AABB directional *hypotheses only*: actual source bank shells may contain apertures and actual BVH may differ.
 # Use source literal bank calls, do not infer from pixels. No-hit means unclassified/open-sky candidate, never actual sky proof.
 src=ast.parse((E1/'build_facade_E1E.py').read_text());boxes=[]
 for n in src.body:
  if isinstance(n,ast.Expr)and isinstance(n.value,ast.Call)and isinstance(n.value.func,ast.Name)and n.value.func.id=='bank':
   try:name,x0,x1,y0,depth,orientation,levels=tuple(ast.literal_eval(a)for a in n.value.args[:7])
   except (TypeError,ValueError):continue
   y1=y0+depth*orientation;boxes.append((name,(x0,min(y0,y1),.05),(x1,max(y0,y1),sum(levels)+.05)))
 assert len(boxes)>=12
 boxes += [(n,tuple(a),tuple(b))for n,a,b in roadproof['source_scoped_optical_envelopes'] if 'clutter' not in n and 'cables' not in n]
 samples=[]; tally={}
 for ix in range(55):
  x=.5+.14*ix
  for iy in range(20):
   y=-3.45+.105*iy;p=(x,y,old['WATER_Z']);px=old['proj'](p)
   if not (0<px[0]<1920 and 0<px[1]<1080 and old['inside'](damp,p)):continue
   role='actual_source_water_footprint'if old['inside'](wp,p)else 'damp_shoulder_specular_direction_only';direction=old['unit']((x-old['EYE'][0],y-old['EYE'][1],old['EYE'][2]-p[2]));end=tuple(p[i]+160*direction[i]for i in range(3));hits=[]
   for name,lo,hi in boxes:
    hit=old['ray_box'](p,end,lo,hi)
    if hit is not None and hit[1]>1e-5:hits.append((hit[0],name))
   receiver=min(hits)[1]if hits else 'no_scoped_AABB_hit_open_sky_candidate_only';key=role+'|'+receiver;tally[key]=tally.get(key,0)+1
   samples.append({'p':p,'projected_px':px,'upward_specular_world_direction':direction,'scoped_first_AABB':receiver,'source_region':role})
 assert samples and any(s['source_region']=='actual_source_water_footprint'for s in samples)
 return {'scope':'literal bank and prior source envelope conservative AABB ray only, excludes unknown opaque shapes/apertures/scene BVH; not actual environment/reflection proof','source_boxes':boxes,'sample_count':len(samples),'tally':tally,'selected_witnesses':[samples[i]for i in range(0,len(samples),max(1,len(samples)//16))]}

def proof():
 g.update({'CENTER':CENTER,'RADII':RADII,'rings':rings,'geometry':geometry});r=baseproof();road,water,(lip,damp,outer),r3=geometry();n=len(lip);wp=[(x,y)for x,y,z in water['vertices'][:n]]
 # Additional exact radial wedge partition proof: all sectors nested, signed triangle area, no positive crossover.
 min_signed=1e9
 for i in range(n):
  j=(i+1)%n
  for a,b in ((outer,damp),(damp,lip)):
   v=(a[i],a[j],b[j],b[i]);s=[old['cross']((*old['sub'](v[k],v[0]),0),(*old['sub'](v[k+1],v[0]),0))[2]for k in (1,2)];assert min(s)>1e-10;min_signed=min(min_signed,*s)
 r.update({'state':'SOURCE_ONLY_E2_WIDE_WET_INSERT_HOLD_ACTUAL_PEER_INTEGRATION_NOT_NATIVE_NOT_ART','source_sha256':sha(Path(__file__)),'inherited_exact_E1_helper_sha256':sha(PRIOR),'E1_partial_actual_pins':PINS,'E1_damp_and_roof_final_pending_not_admitted':True,'new_shore_radius_xy_m':{'east':RADII[0],'west':RADII[1],'north':RADII[2],'south':RADII[3]},'lip_bounds':bounds(lip),'damp_bounds':bounds(damp),'water_bounds':bounds(wp),'actual_nested_wedge_min_signed_double_area':min_signed,'rim_wetness_range':road['rim_wetness_range'],'mid_shoulder_wetness_multiplier':.52,'original_dry_knob0_material_and_raw_scan_unchanged':True,'no_fake_light_or_overlay':True,'source_reflection_directional_hypotheses':reflection_envelopes(r,wp,damp),'actual_required_controls':['same fixed water','same fixed dry','same fixed damp','separate side/reverse lowpoint diagnostic no historical replacement'],'actual_required_gates':['peer source proof','current E2 exact host old east road removed once and true source scan role','actual evaluated clear eye-water-owned middle lens route and broad sample sky/facade paths','actual F32 mesh/metric signed tangents and no above-grade intrusion','actual all three same seed/camera/light controls, reflection only true water, no dark bowl or tiny blob; verify continuous wet shoulder at visible x4…9','dry-only width below 3.2m disclosed; no native collision claim, complete physical lane traversable geometrically only'],'no_Blender_entrypoint':True})
 return r
if __name__=='__main__':
 import sys
 assert sys.argv[1:]==['--proof'];print(json.dumps(proof(),indent=2,sort_keys=True))
