"""R9 visible commercial flank and real offset terminal passage, source-only NOT native/AAA."""
from pathlib import Path
import hashlib,json,sys,importlib.util,collections,numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parents[3];R8=P.parent/'candidate_facade_alley_r8_vital_corner_source';ST=P.parent/'r7_groundfloor_storefront_bay_r2_source';REF=ROOT/'blender/openai_pass/storefront_refuse_cluster_r1_source';sys.dont_write_bytecode=True
def H(f):
 with f.open('rb')as q:return hashlib.file_digest(q,'sha256').hexdigest()
def load(n,p):s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
assert H(R8/'design_r8_vital_corner_draft_r1c.py')=='410332cdb9b8a5bfc075361e5e4904a278b8f83baf9c7b7e5a23501d72ad9dca'
A=load('r8_frozen_geometry',R8/'design_r8_vital_corner_draft_r1c.py');D=A.D;B=A.B;geom=A.geom

def make():
 o,old,ret,rem,ll,b8,c8,r8,a8,n8,m8,x8=A.make();prior=A.sanity(o,b8,c8,r8,a8,n8,ll);assert not prior['AABB_overlap_candidates_unresolved']and all(not x[1]for x in prior['new_route_positive_AABB_hits']);base={n:q for n,q in o.items()};changed=set();removed=set();allowed=set();new_routes=[];new_markers=list(m8);context={}
 def put(n,q):assert n not in o;o[n]=geom(q['v'],q['f'],q['role'],**{k:v for k,v in q.items()if k not in ('v','f','role','donor')});changed.add(n);return B(o[n]['v'])
 def box(n,lo,hi,r,fr=None):return put(n,D.box(lo,hi,r,fr))
 def remove(ns):
  for n in ns:assert n in o;del o[n];removed.add(n)
 def bounds(n):return B(o[n]['v'])
 # Measured NorthEast front plane x2.70..9.80,y.18; reuse actual continuous top-z0 slab, no duplicate storefront base.
 fr=D.frame((2.700000143051148,.18,0.),(1,0),(0,1));x0,y0,z0=fr[0];wx=7.100000476837159;dep=3.52
 oldplate=bounds('NorthEast_floorplate_0');assert abs(oldplate[0,2]-3.22)<1e-6 and abs(oldplate[1,2]-3.43)<1e-6
 remove([n for n in o if n.startswith(('NorthEast_front_0_','NorthEast_gallery_1_'))]+['NorthEast_floorplate_0','NorthEast_left_0_end_pier'])
 # Partition real plate and left side end pier at exact storefront depth .28. Keep actual upper structure and cable mounts unchanged.
 box('R9_NE_plate_0_rear',(0,.28,oldplate[0,2]),(wx,dep,oldplate[1,2]),'Concrete007',fr)
 box('R9_NE_plate_0_residual_front',(4.5,0,oldplate[0,2]),(wx,.28,oldplate[1,2]),'Concrete007',fr)
 box('R9_NE_spandrel_cap',(0,0,3.40),(4.5,.28,oldplate[1,2]),'Concrete007',fr)
 box('R9_NE_left_end_pier',(0,.28,0),(.26,.98,3.22),'Concrete007',fr)
 # Residual bay at east end of measured 7.1m frontage, different narrow opaque repair with real sill/lintel.
 a,b=4.50,wx;lx,hx=a+.28,b-.32;zl,zh=.72,2.65
 for n,lo,hi in [('left',(a,0,0),(lx,.26,3.22)),('right',(hx,0,0),(b,.26,3.22)),('sill',(lx,0,0),(hx,.26,zl)),('head',(lx,0,zh),(hx,.26,3.22))]:box('R9_NE_residual_'+n,lo,hi,'Concrete007',fr)
 box('R9_NE_residual_receiver',(lx,.20,zl),(hx,.26,zh),'Painted',fr);m=(lx+hx)/2
 box('R9_NE_residual_mullion',(m-.025,.13,zl),(m+.025,.20,zh),'SteelJoint',fr);box('R9_NE_residual_leaf_left',(lx,.16,zl),(m-.025,.20,zh),'Pane',fr);box('R9_NE_residual_leaf_right',(m+.025,.16,zl),(hx,.20,zh),'Painted',fr)
 sf=ST/'SOURCE_BAY_R2B_PROPOSAL.json';assert H(sf)=='31b7fc4a90acde1e5eac87c68c3e73caaf1be3865321e936c3bf80bf2ce51ded';p=json.loads(sf.read_bytes());mesh=load('r9_exact_storefront_geometry',ST/'source_closed_geometry.py')
 for n,q in p['parts'].items():
  if n=='slab':continue
  v,f=mesh.mesh(q);proof=p['actual_pure_source_mesh_audit']['source_meshes'][n];assert len(f)==proof['triangles']and hashlib.sha256(json.dumps([v,f],separators=(',',':')).encode()).hexdigest()==proof['geometry_sha256'];v=np.asarray(v,float)/1000;f=np.asarray(f,int);r=q['role'];more={}
  if r=='Shutter':r='Painted'
  if n in ('pier_left','pier_right','entry_header'):r='Concrete007'
  if n=='entry_parked_leaf':r='GlyphPale'
  if n.startswith('Awning_corrugated_panel_') and int(n.rsplit('_',1)[1])<=7:r='SteelJoint'
  if n in ('Awning_front_hem','display_glazing_sill','entry_parked_leaf_kick'):r='SteelPolish'
  # Local physical wear: sill, jamb/reveal and handles have real scuffed metal, not a uniform black frame or painted stripe.
  if r=='SteelJoint'and any(k in n for k in ('glazing_sill','reveal','entry_pull','door_handle','track','guide')):r='SteelPolish'
  if r in ('BladeCinder','BladeBoardRegistry'):
   axis=0 if r=='BladeCinder'else 1;lo=v.min(0);hi=v.max(0);ds=[i for i in range(3)if i!=axis];tri=v[f];nr=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);wide=abs(nr[:,axis])/np.linalg.norm(nr,axis=1)>.99999;uv=np.empty((len(f),3,2));uv[wide]=(tri[wide][:,:,ds]-lo[ds])/(hi[ds]-lo[ds]);uv[wide]=uv[wide]*.98+.01;uv[~wide]=0.;more={'atlas_uv':uv,'material_per_face':[r if x else'SteelJoint'for x in wide],'private_exact_existing_blade_map_source_only':True}
  put('R9_NE_store_'+n,geom(D.tf(v,fr),f,r,**more))
 rr=p['clear_source_player_route'];new_routes.append(('R9_NE_store_door',B(D.tf(np.array([rr['lo_mm'],rr['hi_mm']],float)/1000,fr)).tolist()));m=p['lens_owned_marker'];new_markers.append({'lens':'R9_NE_store_'+m['mesh'],'marker':D.tf(np.array([m['position_mm']],float)/1000,fr)[0].tolist(),'direction':(np.asarray(m['direction'])@fr[1].T).tolist(),'emission_RGB_linear':m['color_linear'],'source_marker_only_not_photometric_native':True})
 # Exact source refuse group against frontage. Skip optional weed until actual alpha shader support; no extra ground slab.
 rf=REF/'REFUSE_CLUSTER_SOURCE.json';assert H(rf)=='6e6942035c3fd7f0a8d27f02c61c17a09cc6069a8bc46ae4fee90c3d26572b5b';rj=json.loads(rf.read_bytes());ground_names=['North_third_ground_floor','NorthEast_ground_link','East_north_extension_apron']
 for n,q in rj['parts'].items():
  if q['source_asset']=='weed_plant_02':continue
  f=np.asarray(q['faces_triangles']);v=D.tf(np.asarray(q['vertices_f32']),fr);r='CC0Refuse_'+q['source_asset'];name='R9_refuse_'+n;put(name,geom(v,f,r,atlas_uv=np.asarray(q['renderer_bottom_left_uv'])[f],source_vertex_normals=(np.asarray(q['source_vertex_normals'])@fr[1].T).tolist(),actual_original_CC0_1K_only=True))
  for g in ground_names:
   aa,bb=bounds(name),bounds(g);ifov=np.minimum(aa[1],bb[1])-np.maximum(aa[0],bb[0]);
   if np.all(ifov>2e-6):allowed.add(tuple(sorted((name,g))))
 # Original three-node crate's exact internal assembly is rigid, source AABB may overlap; only these original same-asset pairs classified.
 crate=[n for n in changed if n.startswith('R9_refuse_wooden_crate_01')];allowed.update(tuple(sorted((a,b)))for i,a in enumerate(crate)for b in crate[i+1:])
 # New actual narrow public passage through EastTerminal from existing lane y[-5.15,-3.95], clear stack y>=-3.68.
 remove([n for n in o if n.startswith(('R8_EastTerminal_serviceL0_1_','EastTerminal_back_0_'))]);xe=13.180000619888307;xb=19.380000619888308;yl,yh=-5.15,-3.95;zhead=2.30
 for key,xl,xh in [('front',xe,xe+.26),('back',xb-.26,xb)]:
  # Existing right lower facade region y[-8.18,-3.68]; east rear wall spans entire y[-8.18,-.22]. Rebuild only after disconnection.
  yend=-3.68 if key=='front'else -.22
  box('R9_pass_'+key+'_south_pier',(xl,-8.18,0),(xh,yl,3.22),'Concrete007');box('R9_pass_'+key+'_north_pier',(xl,yh,0),(xh,yend,3.22),'Concrete007');box('R9_pass_'+key+'_real_head',(xl,yl,zhead),(xh,yh,3.22),'Concrete007')
  # Narrow actual frame jambs outside 1.2m physical aperture, local oxidized strips. No false solid portal or bright global wash.
  for j,a,b in [('S',yl-.045,yl),('N',yh,yh+.045)]:
   # Face trim projects outward only (external, clear from public body prism).
   ua,ub=(xl-.035,xl)if key=='front'else(xh,xh+.035);box('R9_pass_'+key+'_'+j+'_trim',(ua,a,0),(ub,b,zhead),'SteelPolish')
 # Actual side wall receivers connect existing front and back wall seats across depth; no overhang across player route.
 box('R9_pass_south_return',(xe+.26,yl-.13,0),(xb-.26,yl,2.65),'Concrete007');box('R9_pass_north_return',(xe+.26,yh,0),(xb-.26,yh+.13,2.65),'Concrete007')
 # Offset beyond existing terminal rear; continuation shares grade0 on old real footing, then bends north along far building.
 xf=21.30;box('R9_pass_far_continuation',(xb,-6.5,-.24),(xf,-2.20,0),'Floor');new_routes.append(('R9_terminal_passage',[[xe,-4.94,0],[xf-.12,-4.16,2.1]]));new_routes.append(('R9_terminal_offset_turn',[[20.26,-4.94,0],[21.04,-2.32,2.1]]))
 # Real farther mass, not a backdrop flat card or closed horizon: deep 3.7m, varied 2-floor roof, recessed aperture front and side/back.
 frb=D.frame((xf,-3.5,0.),(0,-1),(1,0));ww,dd=3.0,3.70;box('R9_far_foundation',(0,0,-.24),(ww,dd,0),'Floor',frb)
 for i,(zs,ze)in enumerate(((0.,3.0),(3.2,5.98))):
  k=f'R9_far_level{i}';lx,hx=.35,2.53;zl=zs+.66;zh=ze-.48
  for name,lo,hi in [('l',(0,0,zs),(lx,.26,ze)),('r',(hx,0,zs),(ww,.26,ze)),('sill',(lx,0,zs),(hx,.26,zl)),('head',(lx,0,zh),(hx,.26,ze))]:box(k+'_'+name,lo,hi,'Concrete007',frb)
  box(k+'_rear_receiver',(lx,.20,zl),(hx,.26,zh),'Painted',frb);mid=(lx+hx)/2;box(k+'_mullion',(mid-.025,.13,zl),(mid+.025,.20,zh),'SteelPolish',frb);box(k+'_leafL',(lx,.16,zl),(mid-.025,.20,zh),'Pane',frb);box(k+'_leafR',(mid+.025,.16,zl),(hx,.20,zh),'Painted'if i==0 else'Pane',frb)
  for n,a,b in [('L',0,.26),('R',ww-.26,ww)]:box(k+'_side_'+n,(a,.26,zs),(b,dd-.26,ze),'Concrete007',frb)
  box(k+'_back',(0,dd-.26,zs),(ww,dd,ze),'Concrete007',frb);box(k+'_floor',(0,0,ze),(ww,dd,ze+.20),'Concrete007',frb)
 # Actual T diagnostic world-edge notch pixels backproject to x9.31..9.73,y-13.05..-15.84 at road top-.06;
 # fill only contiguous missing footprint, exactly meets old apron edge x9.8,y-11.3 and R8 continuation y-15.8.
 box('R9_T_world_edge_ground_repair',(7.40,-15.80,-.24),(9.80,-11.30,-.06),'AsphaltBase')
 # Targeted brighter actual old stack metal contacts (not all dark/black). Existing geometry remains identical.
 for n,q in list(o.items()):
  if n.startswith('R8_stack_'):
   if any(x in n for x in ('AC_IndustrialFan_true_open_annular_face','Utility_RightLowerCabinet_separate_access_door')):o[n]={**q,'role':'GlyphPale'}
   elif any(x in n for x in ('horizontal_shell','IndustrialFan_side','OffsetCompactLouver_side','folded_body')):o[n]={**q,'role':'SteelJoint'}
   elif any(x in n for x in ('guard_rim','guard_center_medallion','wall_bracket','brace_shoe_actual_wall_plate','clip_3_actual_wall_plate','clip_7_actual_wall_plate'))and q['role']=='SteelJoint':o[n]={**q,'role':'SteelPolish'}
 # Distinct real vent/service core on measured NE roof, exact existing source 20 parts. No unproved old FBX tank injection.
 roof=ROOT/'blender/openai_pass/roof_service_module_r1_source/ROOF_SERVICE_MODULE_SOURCE_R1B.json';assert H(roof)=='2f0a1412de590508333f6f5f25195349e9d3436bf54564b0223dd56b7dda3e9a';rj2=json.loads(roof.read_bytes());rb=bounds('NorthEast_floorplate_4');rt=np.array([6.25,1.94,rb[1,2]-.12]);remove([n for n in o if n.startswith('NorthEast_roof_service_')]);roofnames=[]
 for n,q in rj2['mesh_parts'].items():
  if n in ('Roof_grade_cast_slab','Tank_cast_repair_plinth'):continue
  ff=np.asarray([(a[0],a[i],a[i+1])for a in q['faces']for i in range(1,len(a)-1)]);name='R9_roofcore_'+n;put(name,geom(np.asarray(q['vertices'])+rt,ff,q['material']));roofnames.append(n)
 # Existing independently proved source seat pairs within core carried rigidly; no blanket source collision exemption outside core.
 for k in rj2['positive_source_box_contacts']:
  a,b=k.split('|');
  if a in roofnames and b in roofnames:allowed.add(tuple(sorted(('R9_roofcore_'+a,'R9_roofcore_'+b))))
 assert abs(bounds('R9_roofcore_Service_cast_plinth')[0,2]-rb[1,2])<2e-6
 context={'r8_source_plan_sha':H(R8/'R8_EARLY_ART_PLAN.json'),'storefront_source_sha':H(sf),'refuse_source_sha':H(rf),'existing_ground_hosts':ground_names,'weed_optional_not_integrated':True,'near_store_width_m':4.5,'passage_width_m':1.2,'passage_headroom_m':2.30,'real_far_mass_depth_m':3.70,'T_notch_measured_ground_fill':[[7.4,-15.8,-.24],[9.8,-11.3,-.06]],'roof_service_core_exact_source_sha':H(roof),'roof_service_core_parts':len(roofnames),'existing_R8_tank_retained_no_new_tank_claim':True}
 return o,old,ret,rem,ll,base,changed,removed,allowed,n8+new_routes,new_markers,context

def sanity(o,base,changed,removed,allowed,new_routes,ll):
 bs={n:B(q['v'])for n,q in o.items()};N=list(o);arr=np.array([bs[n]for n in N]);coll=[]
 for n in sorted(changed):
  lo,hi=bs[n];ov=np.minimum(hi,arr[:,1])-np.maximum(lo,arr[:,0]);ix=np.where(np.all(ov>2e-6,axis=1))[0]
  for j in ix:
   m=N[j];pair=tuple(sorted((n,m)))
   if m!=n and (m not in changed or n<m) and pair not in allowed:coll.append([n,m,ov[j].tolist()])
 route=[]
 for rr in ll['new_routes']:
  lo,hi=np.asarray(rr['lo']),np.asarray(rr['hi']);route.append([rr['name'],[n for n in changed if np.all(np.minimum(bs[n][1],hi)-np.maximum(bs[n][0],lo)>2e-6)]])
 for n,(lo,hi)in new_routes:route.append([n,[k for k in o if np.all(np.minimum(bs[k][1],hi)-np.maximum(bs[k][0],lo)>2e-6)]])
 return {'state':'R9_SOURCE_DRAFT_AABB_SANITY_NOT_NATIVE_NOT_AAA','parts':len(o),'triangles':sum(len(q['f'])for q in o.values()),'max_part_triangles':max(len(q['f'])for q in o.values()),'changed_parts':len(changed),'removed_parts':len(removed),'source_extent':B(np.concatenate([q['v']for q in o.values()])).tolist(),'unresolved_new_AABB_overlap_candidates':coll,'source_allowed_grounded_refuse_pair_count':len(allowed),'route_positive_AABB_hits':route,'scope':'Source-only coarse new collision/route sanity; no production native/FBX/AAA.'}
if __name__=='__main__':
 o,old,ret,rem,ll,b,c,r,a,n,m,x=make();print(json.dumps({'sanity':sanity(o,b,c,r,a,n,ll),'markers':m,'context':x}),flush=True)
