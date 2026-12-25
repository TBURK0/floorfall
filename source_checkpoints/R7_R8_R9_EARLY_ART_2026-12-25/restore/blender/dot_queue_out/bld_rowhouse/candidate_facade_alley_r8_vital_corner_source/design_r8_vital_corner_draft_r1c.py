"""R8 local street storytelling source draft, NOT native/AAA. No Blender or export."""
from pathlib import Path
import hashlib,json,sys,importlib.util,importlib,types,collections,math,numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parents[3];R7=P.parent/'candidate_facade_alley_r7_macro_material_source_r1b';ST=P.parent/'r7_groundfloor_storefront_bay_r2_source';VS=ROOT/'blender/openai_pass/vertical_service_stack_r1_source';RS=ROOT/'blender/openai_pass/roof_service_module_r1_source';TANK=ROOT/'blender/dot_queue_out/prop_tank_and_boiler_machine';sys.dont_write_bytecode=True
def H(f):
 with f.open('rb')as q:return hashlib.file_digest(q,'sha256').hexdigest()
def load(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
assert H(R7/'design_urban_depth_r7_draft.py')=='f2392d207b41ae0d5fbc11af234121f9beb5f9b1216cff475872f7077e3e90e7'
D=load('r7_frozen_design',R7/'design_urban_depth_r7_draft.py'); B=D.B
R7_REVIEW=R7/'EARLY_ART_DIAGNOSTIC'/'ACTUAL_EARLY_ART_DIAGNOSTIC.json'
def f32(v):return np.asarray(v,dtype='<f4').astype(float)
def geom(v,f,role,**more):return {'v':f32(v),'f':np.asarray(f,int),'role':role,'donor':None,**more}
def make():
 o,old,ret,rem,layout=D.make();base={n:q for n,q in o.items()};s7=D.draft_sanity(o,layout);assert {k:v for k,v in s7.items()if k not in ('facades','scope')}==json.loads((R7/'R7_EARLY_ART_PLAN.json').read_text())['exact_source_sanity_summary']
 changed=set();removed=set();allowed=[];context={};new_routes=[];markers=[]
 def put(n,q):assert n not in o;nq=geom(q['v'],q['f'],q['role'],**{k:v for k,v in q.items()if k not in ('v','f','role','donor')});o[n]=nq;changed.add(n);return B(nq['v'])
 def box(n,lo,hi,role,fr=None):return put(n,D.box(lo,hi,role,fr))
 def remove(ns):
  for n in ns:assert n in o;del o[n];removed.add(n)
 # Focal floor plates get coherent cast concrete, not broad dark repetitive paint stripes; geometry unchanged.
 for n,q in list(o.items()):
  if n.startswith(('EastTerminal_floorplate_','WestTerminal_floorplate_','EastTurnSouth_floorplate_','EastFarSouth_floorplate_')):o[n]={**q,'role':'Concrete007'}
 # Replace EastTerminal entire front ground+first wall panels with measured service pier and two residual real window bays; no overlay/glazing.
 remove([n for n in o if n.startswith(('EastTerminal_front_0_','EastTerminal_front_1_','EastTerminal_AC_1_'))]);fr=D.frame((13.180000619888307,-.22,0.),(0,-1),(1,0));s0,s1=.70,3.46;zband=[(0.,3.22),(3.43,6.46)]
 for i,(z0,z1)in enumerate(zband):
  k=f'R8_EastTerminal_serviceL{i}';box(k+'_continuous_pier',(s0,0,z0),(s1,.26,z1),'Concrete007',fr)
  for j,(a,b)in enumerate(((0,s0),(s1,7.96))):
   # Real recess, one small and one broad aperture per story. Wide side ground uses a dead shutter/opaque repair, not glass grid.
   lx=a+.18;hx=b-.18;zl=z0+(.7 if i else .55);zh=z1-.56;w=hx-lx
   box(f'{k}_{j}_pierL',(a,0,z0),(lx,.26,z1),'Concrete007',fr);box(f'{k}_{j}_pierR',(hx,0,z0),(b,.26,z1),'Concrete007',fr);box(f'{k}_{j}_sill',(lx,0,z0),(hx,.26,zl),'Concrete007',fr);box(f'{k}_{j}_head',(lx,0,zh),(hx,.26,z1),'Concrete007',fr)
   box(f'{k}_{j}_rear',(lx,.20,zl),(hx,.26,zh),'Painted',fr)
   for label,l,h in [('left',lx,lx+.055),('right',hx-.055,hx)]:box(f'{k}_{j}_{label}_jamb',(l,.13,zl),(h,.20,zh),'SteelJoint',fr)
   if j==1 and i==0:
    pitch=(zh-zl)/9
    for row in range(9):box(f'{k}_{j}_repair_shutter_{row}',(lx+.055,.125,zl+row*pitch+.003),(hx-.055,.20,zl+(row+1)*pitch-.003),'Painted',fr)
   else:
    m=(lx+hx)/2;box(f'{k}_{j}_mullion',(m-.025,.13,zl),(m+.025,.20,zh),'SteelJoint',fr);box(f'{k}_{j}_paneL',(lx+.055,.16,zl),(m-.025,.20,zh),'Pane',fr);box(f'{k}_{j}_paneR',(m+.025,.16,zl),(hx-.055,.20,zh),'Painted' if i==1 and j==0 else'Pane',fr)
 # R8 exact utility donor stack attaches to actual measured new solid bay. No duplicate donor host/apron; ground apron casts 60mm over existing road.
 S=VS/'VERTICAL_SERVICE_STACK_SOURCE.json';assert H(S)=='45626f0153dee57f29f9fa28ad58f6b186d55816ec84c94c6e3fe9958634effe';vs=json.loads(S.read_bytes());T=np.array([13.180000619888307,-2.30,0.]);box('R8_service_ground_apron',(T[0]-.65,T[1]-1.38,-.06),(T[0],T[1]+1.38,0),'Floor')
 for n,q in vs['parts'].items():
  if n in ('Host_solid_service_pier','Host_ground_apron'):continue
  name='R8_stack_'+n;role=q['material_role'];v=np.asarray(q['vertices_f32'])+T;f=np.asarray(q['faces_triangles']);more={}
  if role=='CC0_UtilityBox_OriginalAtlas_1K_ONLY':more={'atlas_uv':np.asarray(q['uv_corner_or_vertex'])[f],'source_vertex_normals':q['source_vertex_normals'],'actual_original_CC0_1K_only':True}
  put(name,geom(v,f,role,**more))
 # Prior1K donor/source utility nominal contact witnesses (not actual geometry gate). Original host is replaced by continuous new cast wall bands and actual floorplate.
 for row in vs['historical_positive_source_seats']:
  if 'Host_solid_service_pier' in (row['a'],row['b']):
   dn=row['b']if row['a']=='Host_solid_service_pier'else row['a'];n='R8_stack_'+dn
   for m in o:
    if m.startswith('R8_EastTerminal_serviceL')and m.endswith('_continuous_pier') or m.startswith('EastTerminal_floorplate_'):
     a,b=B(o[n]['v']),B(o[m]['v']);ov=np.minimum(a[1],b[1])-np.maximum(a[0],b[0]);
     if np.all(ov>2e-6):allowed.append(tuple(sorted((n,m))))
  else:allowed.append(tuple(sorted(('R8_stack_'+row['a'],'R8_stack_'+row['b']))))
 # T-end actual continuing pavement and next offset frontage. Existing source body route ends Y=-15.80; build a new turn apron beyond it.
 org=(11.90,-17.80,0.);fr2=D.frame(org,(-1,0),(0,-1));w,dep=4.50,4.10
 box('R8_turn_continuation',(7.40,-16.95,-.24),(11.90,-15.80,-.06),'AsphaltBase')
 box('R8_store_foundation_below_bay',(0,-.85,-.24),(w,1.25,-.12),'Floor',fr2);box('R8_store_foundation_deep',(0,1.25,-.24),(w,dep,0),'Floor',fr2)
 sf=ST/'SOURCE_BAY_R2B_PROPOSAL.json';p=json.loads(sf.read_bytes());assert p['state']=='SOURCE_ONLY_ISOLATED_R7B_COMMERCIAL_BAY_NOT_NATIVE_NOT_ART' and p['dimensions_mm']==[4500,2100,3520] and p['strict_positive_bbox_overlap_count']==0;mesh=load('r8_exact_storefront_geometry',ST/'source_closed_geometry.py')
 for n,q in p['parts'].items():
  v,f=mesh.mesh(q);proof=p['actual_pure_source_mesh_audit']['source_meshes'][n];assert len(f)==proof['triangles'] and hashlib.sha256(json.dumps([v,f],separators=(',',':')).encode()).hexdigest()==proof['geometry_sha256'];v=np.asarray(v,float)/1000;f=np.asarray(f,int);role=q['role'];more={}
  # Actual rolled dented shutter geometry, use verified painted metal metric set; original R6 Shutter atlas is a different donor, no fabricated atlas assignment.
  if role=='Shutter':role='Painted'
  if role in ('BladeCinder','BladeBoardRegistry'):
   # Broad exact skin faces use actual authored glyph atlas. Thin side faces retain metric metal in per-face role; no geometry split.
   axis=0 if role=='BladeCinder'else 1;lo=v.min(0);hi=v.max(0);ds=[i for i in range(3)if i!=axis];tri=v[f];nrm=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);wide=abs(nrm[:,axis])/np.linalg.norm(nrm,axis=1)>.99999;uv=np.empty((len(f),3,2));uv[wide]=(tri[wide][:,:,ds]-lo[ds])/(hi[ds]-lo[ds]);uv[wide]=uv[wide]*.98+.01;uv[~wide]=0.;more={'atlas_uv':uv,'material_per_face':[role if a else'SteelJoint'for a in wide],'private_exact_existing_blade_map_source_only':True}
  put('R8_store_'+n,geom(D.tf(v,fr2),f,role,**more))
 # Physical full depth shell behind true store bay. Solid walls at local y>=.28, not a screen.
 for side,a,b in [('L',0,.26),('R',w-.26,w)]:box('R8_store_ground_side_'+side,(a,.28,0),(b,dep-.26,3.40),'Concrete007',fr2)
 box('R8_store_ground_back',(0,dep-.26,0),(w,dep,3.40),'Concrete007',fr2)
 box('R8_store_floor_band_0',(0,0,3.40),(w,dep,3.61),'Concrete007',fr2)
 # Upper historical store: different broad window pair and one narrow repair panel. Third tier steps back, actual closed volume and roof.
 def upper(n,x0,x1,y0,y1,z0,z1,openings):
  cur=x0;zl=z0+.82;zh=z1-.55
  for j,(a,b,kind)in enumerate(openings):
   box(f'{n}_front_pier_{j}',(cur,y0,z0),(a,y0+.26,z1),'Concrete007',fr2);box(f'{n}_front_sill_{j}',(a,y0,z0),(b,y0+.26,zl),'Concrete007',fr2);box(f'{n}_front_head_{j}',(a,y0,zh),(b,y0+.26,z1),'Concrete005' if kind=='repair'else'Concrete007',fr2);box(f'{n}_receiver_{j}',(a,y0+.20,zl),(b,y0+.26,zh),'Painted',fr2)
   m=(a+b)/2;box(f'{n}_mullion_{j}',(m-.025,y0+.13,zl),(m+.025,y0+.20,zh),'SteelJoint',fr2);box(f'{n}_leafL_{j}',(a,y0+.16,zl),(m-.025,y0+.20,zh),'Pane',fr2);box(f'{n}_leafR_{j}',(m+.025,y0+.16,zl),(b,y0+.20,zh),'Painted' if kind=='repair'else'Pane',fr2);cur=b
  box(n+'_front_end',(cur,y0,z0),(x1,y0+.26,z1),'Concrete007',fr2)
  for sa,sb,t in [(x0,x0+.26,'L'),(x1-.26,x1,'R')]:box(n+'_side_'+t,(sa,y0+.26,z0),(sb,y1-.26,z1),'Concrete007',fr2)
  box(n+'_back',(x0,y1-.26,z0),(x1,y1,z1),'Concrete007',fr2);box(n+'_roof',(x0,y0,z1),(x1,y1,z1+.20),'Concrete007',fr2)
 upper('R8_store_upper_1',0,w,0,dep,3.61,6.43,[(.40,2.20,'pair'),(2.75,3.93,'repair')]);upper('R8_store_retreat_2',.35,4.10,.62,3.65,6.63,8.97,[(.72,2.00,'repair'),(2.46,3.70,'pair')])
 # Physical roof coping around actual stepped roof, not a painted sky card.
 for n,lo,hi in [('front',(.35,.62,9.17),(4.10,.76,9.42)),('back',(.35,3.51,9.17),(4.10,3.65,9.42)),('left',(.35,.76,9.17),(.49,3.51,9.42)),('right',(3.96,.76,9.17),(4.10,3.51,9.42))]:box('R8_store_roof_coping_'+n,lo,hi,'Concrete007',fr2)
 route=p['clear_source_player_route'];rr=B(D.tf(np.array([route['lo_mm'],route['hi_mm']],float)/1000,fr2));new_routes.append(('R8_store_door',rr.tolist()));m=p['lens_owned_marker'];markers.append({'lens':'R8_store_'+m['mesh'],'marker':D.tf(np.array([m['position_mm']],float)/1000,fr2)[0].tolist(),'direction':(np.asarray(m['direction'])@fr2[1].T).tolist(),'emission_RGB_linear':m['color_linear'],'source_marker_only_not_photometric_native':True})
 context['storefront_payload_sha']=H(sf);context['vertical_service_payload_sha']=H(S);context['storefront_actual_source_mesh_count']=len(p['parts'])
 # Optional roof island remains separate until exact old FBX source extraction/seat is finished. Do not mix a half-complete module into this speed-first street diagnostic.
 rf=RS/'ROOF_SERVICE_MODULE_SOURCE_R1B.json';assert H(rf)=='2f0a1412de590508333f6f5f25195349e9d3436bf54564b0223dd56b7dda3e9a';context['roof_service_payload_sha']=H(rf);context['roof_tank_status']='Roof island deferred from early street diagnostic, existing R7 roof preserved.'
 for n in changed:assert len(o[n]['f'])<17000
 return o,old,ret,rem,layout,base,changed,removed,allowed,new_routes,markers,context

def sanity(o,base,changed,removed,allowed,new_routes,layout):
 bs={n:B(q['v'])for n,q in o.items()};names=list(o);arr=np.array([bs[n]for n in names]);allowed=set(allowed);coll=[];inherited=[]
 # Rigid source donor group internal AABB intersections can be false for annular openings, fan blades, and collars.
 # Exact old nominal source audit reports zero foreign positive; classify only pairs WITHIN the unchanged original rigid group.
 vs=json.loads((VS/'VERTICAL_SERVICE_STACK_SOURCE.json').read_bytes());g={'R8_stack_'+n:q['group']for n,q in vs['parts'].items() if q['group'] in ('lower_fan','upper_louver','seated_conduit')};nom=ROOT/'blender/dot_queue_out/kit_cable_pipe_and_utility_clutter/r1j_win/PURE_FINAL_NOMINAL_CONTACTS.json';prior=json.loads(nom.read_bytes());assert not prior['foreign_positive'] and not prior['foreign_tangent'] and not prior['missing_or_degenerate']
 for n in sorted(changed):
  lo,hi=bs[n];over=np.minimum(hi,arr[:,1])-np.maximum(lo,arr[:,0]);ix=np.where(np.all(over>2e-6,axis=1))[0]
  for j in ix:
   m=names[j];pair=tuple(sorted((n,m)))
   if m!=n and (m not in changed or n<m) and pair not in allowed:
    row=[n,m,over[j].tolist()]
    if n in g and m in g and g[n]==g[m]:inherited.append(row)
    else:coll.append(row)
 route=[]
 for rr in layout['new_routes']:
  lo,hi=np.asarray(rr['lo']),np.asarray(rr['hi']);hits=[n for n in changed if np.all(np.minimum(bs[n][1],hi)-np.maximum(bs[n][0],lo)>2e-6)];route.append([rr['name'],hits])
 for n,(lo,hi) in new_routes:route.append([n,[k for k in o if np.all(np.minimum(bs[k][1],hi)-np.maximum(bs[k][0],lo)>2e-6)]])
 return {'state':'R8_SOURCE_DRAFT_AABB_SANITY_NOT_NATIVE_NOT_AAA','parts':len(o),'triangles':sum(len(q['f'])for q in o.values()),'changed_parts':len(changed),'removed_parts':len(removed),'max_part_triangles':max(len(q['f'])for q in o.values()),'source_extent':B(np.concatenate([q['v']for q in o.values()])).tolist(),'AABB_overlap_candidates_unresolved':coll,'inherited_same_rigid_donor_AABB_candidates_not_actual_collision_claim':inherited,'donor_nominal_prior_sha':H(nom),'new_route_positive_AABB_hits':route,'scope':'Coarse source diagnostic. Prior nominal seats are not actual native. No Blender or FBX.'}
if __name__=='__main__':
 o,old,ret,rem,ll,b,c,r,a,n,m,x=make();print(json.dumps({'sanity':sanity(o,b,c,r,a,n,ll),'markers':m,'context':x}),flush=True)
