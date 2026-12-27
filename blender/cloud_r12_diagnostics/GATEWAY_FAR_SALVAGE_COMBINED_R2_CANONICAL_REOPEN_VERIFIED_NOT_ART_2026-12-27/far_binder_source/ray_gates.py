"""Actual before/after/reopen protected ray replay, imported source only; no scene mutation."""
import bpy,numpy as np,json,zipfile,ast,hashlib
from pathlib import Path
from mathutils import Vector
from gateway_lineage import ast_hashes,sha
H=Path(__file__).resolve().parent;W=H.parent;REC=W.parent;G=W/'far_gateway_R4_actual_binder';S=W/'far_gateway_R4_structured_source';FAR=W/'far_district_R2_source';FARACT=W/'far_district_R2_actual_binder_V2/actual_1798348029157647727';read=lambda p:json.loads(Path(p).read_text())
def need(b,m):
 if not b:raise RuntimeError(str(m))
def helpers(path,names):
 tree=ast.parse(path.read_text());f=[x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name in names];need({x.name for x in f}==set(names),'exact imported function names');exec(compile(ast.Module(body=f,type_ignores=[]),str(path),'exec'),globals())
helpers(W/'shutter_R1C_source/actual_rebind.py',{'trace','eqhit','wet','right_routes','global_available'})
helpers(W/'north_t_actual_binder/driver.py',{'old_regional'})
helpers(W/'corner_combined_actual_binder/driver_v3_old_only_rays.py',{'north_routes','local_route'})
helpers(W/'north_terminal_R2_actual_binder/driver_v3_original_origin.py',{'terminal_routes'})
helpers(REC/'e10/ground_story_actual_proof_R3_fresh_UV_source/actual_ground_proof_R3.py',{'replay','eq','without_air'})
helpers(W/'street_edge_R4_actual_binder/driver.py',{'mirror_path'})


def configure(gateway_dir,farlabels,gatewlabels,p):
 driver=Path(p['gateway_actual_source_driver']);need(sha(driver)==p['gateway_actual_source_driver_sha256'] and ast_hashes(driver)==p['gateway_helper_ast_sha256'],'actual explicit latest Gateway ray helper exact source');helpers(driver,{'detail','same','oldroutes','far_routes','old_seam','semantic','oldsem','isvolume'})
 global s,cam,oldcam,dep,pre,routes,wetrows,shsrc,maskproof,gates,north_xy,newroads,far_labels,face_owner,fsp,oldwalk,camera,gateway_pf,heroeye,herorows,streeteye,streetrows,roofeye,white,gwsrc,bridge_env,farroof,roofopt,streetold
 s=bpy.context.scene;oldcam=cam=s.camera;need(cam.name=='Street eye','exact current actual camera');dep=bpy.context.evaluated_depsgraph_get();pre=read(REC/'e10/checkpoint/ACTUAL_MERGE_PREFLIGHT.json');routes=read(W/'shutter_R1C_source/RECOVERED_ROUTE_EVIDENCE.json');wetrows=pre['actual_320_wet_preserved']['actual_all_320_ray_trace_records'];need(len(wetrows)==320,'historical wet rays count');
 with zipfile.ZipFile(REC/'materials/Floorfall_E9_Final_Exploratory_Editable.zip')as z:shsrc=json.loads(z.read('source/visibility/SOURCE_RAY_VISIBILITY_PLAN_R1C.json'))
 need(len(shsrc['rays'])==32,'historical shutter rays count');r4=W/'street_edge_R4_actual_binder/retention_recovery_V5_1798347318379633963';maskproof=read(W/'street_edge_R4_source/WET_MASK_SOURCE_PROOF.json');gates=read(r4/'ACTUAL_PREFLIGHT.json')['actual_gate_exact_evaluated_top_domain'];camera=read(W/'baseline/floorfall_cloud_r12_West_corner_art_camera_source_R1/WEST_CAMERA_SOURCE_PROOF.json');northplan=read(W/'north_t_R1_source/SOURCE_PLAN.json');newroads=set('NorthT_'+q['name']for q in northplan['parts']if q['semantic']=='road');north_xy=[(x,y)for x in np.linspace(-12.12,-9.08,9)for y in np.linspace(25.02,27.7,14)]+[(x,y)for x in np.linspace(-24.9,1.9,55)for y in np.linspace(27.78,30.82,9)]+[(x,y)for y in [24.85,24.99,25.01,25.15]for x in np.linspace(-12.12,-9.08,9)]
 far_labels=farlabels;face_owner=gatewlabels;fsp=read(FAR/'FAR_DISTRICT_PLAN.json');gateway_pf=read(gateway_dir/'ACTUAL_PREFLIGHT.json');gp=read(gateway_dir/'DYNAMIC_PLAN.json');probe=read(Path(gp['gateway_probe_dir'])/'ACTUAL_GATEWAY_OCCUPANCY_RECEIPT.json');oldwalk=probe['actual_old_north_walk_seam_support_68'];need(len(oldwalk)==68,'gateway old seam rays');ff=read(FARACT/'FINAL_ACTUAL_RECEIPT.json');heroeye=np.array(ff['frames']['FAR_R2_SUPPORTED_PLAYER_EYE.png']['camera_matrix'])[:3,3];herorows=probe['actual_hero_gray_ray_rows'];need(len(herorows)==2172,'gateway hero rays');fixed=read(W/'baseline/WEST_STREET_OIDN.png.frame.json');streeteye=np.array(fixed['matrix_world'])[:3,3];streetrows=read(W/'occupancy/ACTUAL_WEST_SIDE_CITY_PROBE.json')['actual_white_ray_rows'];need(len(streetrows)==1649,'old street rays');fa=W/'far_context_occupancy_probe_source/actual_1798343550209390559';q=read(fa/'ROOF_WHITE_SAMPLE.json');roofeye=np.array(q['eye_world']);white=q['rows'];need(len(white)==2079,'roof rays');farroof=read(FARACT/'ACTUAL_PREFLIGHT.json')['actual_white_roof_2079_old_no_hit_replayed_and_new_rows'];roofopt=read(S/'OLD_OPTICS_SOURCE_AUDIT.json')['roof_rows'];streetold=read(r4/'ACTUAL_PREFLIGHT.json')['actual_1649_terminal_white_same_first_owner_and_point'];gwsrc=read(S/'GATEWAY_PLAN.json');bridge_env=read(W/'far_gateway_R3_envelope_source/GATEWAY_ENVELOPE_PLAN.json')['conditional_envelopes']

def gateway_routes():
 Y=gwsrc['exact_old_seam_y'];samples=[]
 for x in np.linspace(-31.82,-28.78,17):
  for y in np.linspace(Y+.015,Y+1.25-.015,11):samples.append((x,y,-.05*(y-Y)/1.25,'Road_ShallowRamp'))
 for x in np.linspace(-31.82,-28.78,17):
  for y in np.linspace(Y+1.25+.02,66.08,44):samples.append((x,y,-.05,'Road_Longitudinal'))
 for x in np.linspace(-31.82,-18.28,70):
  for y in np.linspace(66.18,69.22,17):samples.append((x,y,-.05,'Road_EastDogleg'))
 for x in np.linspace(-21.32,-18.28,17):
  for y in np.linspace(69.32,75.92,34):samples.append((x,y,-.05,'Road_EastTurn'))
 road=[];doors=[];thresh=[];bridge=[];neweye=[]
 for x,y,z,n in samples:
  h=detail([x,y,.35],[0,0,-1],.8);need(h and abs(h['point'][2]-z)<3e-5 and semantic(h)=='GatewayR4_'+n and detail([x,y,z+.025],[0,0,1],5.47)is None,'gateway road support/headroom');road.append(h)
 env=bridge_env;wall={'WestPlant':env['west_plant_forecourt'],'EastExchange':env['east_exchange_podium'],'TerminalDogleg':env['terminal_dogleg_mass'],'EastRemoteProcess':env['east_secondary_mass_distant']}
 for q in gwsrc['openings']:
  if q['kind']!='ground_service_access':continue
  b=wall[q['tag']];side=q['side'];u,U=q['u'];x0,y0,_=b[0];x1,y1,_=b[1];f=y0 if side=='S'else y1 if side=='N'else x0 if side=='W'else x1;sgn=-1 if side in ('S','W')else 1
  for a in np.linspace(u+.14,U-.14,7):
   for h in np.linspace(.31,2.20,7):
    o=[a,f+sgn*.22,h]if side in ('N','S')else[f+sgn*.22,a,h];d=[0,-sgn,0]if side in('N','S')else[-sgn,0,0];need(detail(o,d,.46)is None,'gateway real door clearance');doors.append(None)
   for v in np.linspace(-.22,.66,7):
    x,y=(a,f+sgn*v)if side in('N','S')else(f+sgn*v,a);z=.18 if v<0 else .18*(1-v/.70);h=detail([x,y,.45],[0,0,-1],.8);need(h and semantic(h) and abs(h['point'][2]-z)<3e-5 and detail([x,y,z+.025],[0,0,1],2.1)is None,'gateway door threshold');thresh.append(h)
 for x in np.linspace(-33.25,-27.35,35):
  for y in np.linspace(61.53,63.07,9):
   h=detail([x,y,6.55],[0,0,-1],.5);need(h and abs(h['point'][2]-6.30)<2e-5 and semantic(h)in ['GatewayR4_Bridge_MainDeck','GatewayR4_WestPlant_Slab_6p30','GatewayR4_EastExchange_Slab_6p30']and detail([x,y,6.325],[0,0,1],2.1)is None,'gateway bridge clearance');bridge.append(h)
 ce=gateway_pf['actual_supported_gateway_eye']['eye']
 for dx,dy in [(0,0),(.18,0),(-.18,0),(0,.18),(0,-.18)]:
  x,y=ce[0]+dx,ce[1]+dy;h=detail([x,y,.35],[0,0,-1],.8);need(semantic(h)=='GatewayR4_Road_Longitudinal' and abs(h['point'][2]+.05)<2e-5 and detail([x,y,.025],[0,0,1],2.1)is None,'gateway eye support');neweye.append(h)
 need((len(road),len(doors),len(thresh),len(bridge),len(neweye))==(2703,294,294,315,5),'exact gateway route counts');return {'road':road,'door':doors,'threshold':thresh,'bridge':bridge,'eye':neweye}

def complete_protected(selected_faces):
 global dep
 dep=bpy.context.evaluated_depsgraph_get();a=oldroutes();need(len(a[1]['wet320'])==320 and len(a[1]['shutter32'])==32 and len(a[6])==657 and len(a[7])==116 and len(a[8])==726,'exact old route counts');b=far_routes();need(len(b)==2128,'exact Far routes');old_seam();gateway=gateway_routes();roof=[detail(roofeye,q['direction_world'])for q in white];street=[detail(streeteye,q['direction_world'])for q in streetrows];hero=[detail(heroeye,q['direction_world'])for q in herorows];exp=gateway_pf['actual_2172_hero_prior_no_solid_1956_source_actual_new'];need(len(hero)==len(exp)==2172 and sum(x is not None for x in hero)==1956,'actual preserved gateway hero closure');
 for x,r in zip(hero,exp):same(x,r['actual'])
 need(len(farroof)==len(roofopt)==2079 and sum(x is not None for x in roof)==321,'actual old216 plus new105 roof fills')
 for h,r,e in zip(roof,farroof,roofopt):
  b=r['actual'];ex=e['new_source']
  if b:same(h,b)
  elif ex:need(h and semantic(h)in ex[1] and abs(h['distance']-ex[0])<.003,'actual Gateway roof source owner/point')
  else:need(h is None,'actual unfilled roof ray remains empty')
 need(len(streetold)==1649 and all(x is not None for x in street),'actual prior street fills unchanged')
 for h,b in zip(street,streetold):
  if b:eqhit([h['name'],h['point']],b[0])
  else:need(h['name']in far_labels,'actual original Far25 new fill owner')
 # Protected old wet reflection endpoint material must not be one of newly recolored faces. Geometric replay alone cannot establish radiometry.
 protected=[];eye=cam.matrix_world.translation
 def avoid(h):
  if h:need(h['face_index']not in selected_faces.get(h['name'],set()),'protected wet/lens/shutter/mirror actual endpoint material would change')
 for q in wetrows:
  target=Vector(q['actual_target_m']);d=target-eye;h=detail(eye,d,d.length+.004);need(h,'old wet target');avoid(h);rd=Vector(q['actual_reflected_direction']);h2=detail(Vector(h['point'])+Vector(q['actual_geo_normal'])*.0005,rd);avoid(h2);protected.append([h,h2])
 lens=pre['actual_320_wet_preserved']['actual_exact_original_owned_lens_ray'];target=Vector(lens['actual_eye_to_water_first_hit'][0][1]);dd=target-eye;h=detail(eye,dd,dd.length+.004);avoid(h);lenshit=without_air(lens['actual_water_to_owned_lens_first_hit'])[0];ld=Vector(lenshit[1])-target;h2=detail(target+ld.normalized()*.00003,ld,ld.length+.02);avoid(h2);protected.append([h,h2]);
 for q in shsrc['rays']:
  h=detail(q['start'],[0,1,0],q['source_donor_distance_m']+.012);avoid(h);protected.append(h)
 t=np.asarray(maskproof['reflected_mirror_target_road_m']);e=np.asarray(maskproof['eye_actual_camera_origin_m']);d=t-e;h=detail(e,d,float(np.linalg.norm(d))+.004);need(h,'actual mirror road hit');avoid(h);nr=Vector(h['normal']);rd=Vector(d).normalized().reflect(nr);h2=detail(Vector(h['point'])+nr*.0005,rd);avoid(h2);protected.append([h,h2]);
 return {'original_routes_and_exact_320_wet_32_shutter_lens_mirror':a,'far_routes_2128':b,'gateway_routes':gateway,'roof_2079':roof,'street_1649':street,'hero_2172':hero,'protected_material_endpoint_checks':protected,'scope':'actual geometry first-hit/route parity and selected protected endpoint exclusion; no photometric/render claim'}
