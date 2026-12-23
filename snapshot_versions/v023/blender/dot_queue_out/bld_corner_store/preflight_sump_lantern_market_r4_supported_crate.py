"""Actual source-only pre-export audit. No export, blend save, textures writes, or renders."""
import hashlib,json,math
from pathlib import Path
P=Path(__file__).resolve().parent
source=P/'source_sump_lantern_market_r4_supported_crate.py'
assert hashlib.sha256(source.read_bytes()).hexdigest()=='f6fc8296dd0138ea5e5a5b718eeb62996a7b2059e8a747c32b16c9069ac6731d'
whole=source.read_text(encoding='utf-8')
marker='# Context only: authentic geometry'
assert whole.count(marker)==1
exec(compile(whole.split(marker)[0],str(source),'exec'),globals())
from mathutils.bvhtree import BVHTree
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
# Actual evaluated mesh surfaces, including bevels and donor material partitions.
objects={};roles_by_name={};tris={};bboxes={};rawgeom=[];uvbad=[]
for (role,tag),obs in groups.items():
 for ob in obs:
  assert ob.name not in objects and ob.type=='MESH'
  me=bpy.data.meshes.new_from_object(ob.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
  vs=[ob.matrix_world@v.co for v in me.vertices];me.calc_loop_triangles()
  fs=[tuple(t.vertices) for t in me.loop_triangles];u=me.uv_layers.active
  zero=sum((vs[b]-vs[a]).cross(vs[c]-vs[a]).length<1e-11 for a,b,c in fs)
  bad=0
  if u:
   for t in me.loop_triangles:
    a,b,c=[u.data[i].uv for i in t.loops];x=b-a;y=c-a
    bad+=abs(x.x*y.y-x.y*y.x)<1e-12 or not all(math.isfinite(v) for k in (a,b,c) for v in k)
  else:bad=len(fs)
  objects[ob.name]=(vs,fs);roles_by_name[ob.name]=role;tris[ob.name]=len(fs)
  bboxes[ob.name]=[[min(a[i] for a in vs) for i in range(3)],[max(a[i] for a in vs) for i in range(3)]]
  if zero:rawgeom.append((ob.name,zero))
  if bad:uvbad.append((ob.name,bad))
  bpy.data.meshes.remove(me)
def tree(names):
 v=[];f=[];labels=[]
 for name in names:
  pts,fs=objects[name];i=len(v);v+=pts;f += [tuple(i+j for j in z) for z in fs];labels += [name]*len(fs)
 assert f
 return BVHTree.FromPolygons(v,f,all_triangles=True),labels
T,labels=tree(objects)
def hit(p,v,D,tr=T,ln=labels):
 a,n,i,s=tr.ray_cast(Vector(p),Vector(v),D);return (a,ln[i],s) if a is not None else None
def pref(*p):return [n for n in objects if n.startswith(p)]
checks=[]
for name,points in routes.items():
 stair=name=='stair_flight'
 for direction in (1,-1):
  pts=points if direction==1 else list(reversed(points))
  for offset in (-.43,0,.43):
   fails=[];sample=0;sweeps=0;minhead=99.
   for a,b in zip(pts,pts[1:]):
    a,b=Vector(a),Vector(b);d=b-a;horiz=Vector((d.x,d.y,0))
    if horiz.length<1e-8:continue
    right=Vector((-d.y,d.x,0)).normalized()*offset;steps=max(1,math.ceil(horiz.length/.20));prev=None
    for i in range(steps+1):
     q=a.lerp(b,i/steps)+right;r=hit((q.x,q.y,q.z+.21),(0,0,-1),.47);sample+=1
     if not r:fails.append(['missing floor',list(q)]);prev=None;continue
     z=r[0].z;tol=.18 if stair else .055
     if abs(z-q.z)>tol:fails.append(['floor elevation',list(q),z,r[1]])
     h=hit((q.x,q.y,z+.027),(0,0,1),10);space=h[2]+.027 if h else 10;minhead=min(minhead,space)
     if h and space<2.10:fails.append(['headroom',list(q),space,h[1]])
     if prev:
      for dz in (.17,1.0,2.035):
       aa=prev+Vector((0,0,dz));bb=Vector((q.x,q.y,z+dz));dv=bb-aa;sweeps+=1
       if dv.length>1e-9:
        hh=hit(aa,dv.normalized(),dv.length)
        if hh:fails.append(['sweep',list(q),dz,hh[1]])
     prev=Vector((q.x,q.y,z))
   checks.append({'name':name,'direction':direction,'offset':offset,'floor_head_samples':sample,'sweep_samples':sweeps,'minimum_headroom_m':minhead,'failure':fails})
te=[]
for x,y,z in treads:
 for xx in (x-.48,x,x+.48):
  r=hit((xx,y,z+.08),(0,0,-1),.18);h=hit((xx,y,z+.025),(0,0,1),2.075)
  te.append({'xyz':[xx,y,z],'support':r[1] if r else None,'z_hit':r[0].z if r else None,'head':h[1] if h else None,'ok':bool(r and abs(r[0].z-z)<.018 and not h)})
door_checks=[]
for d in doors:
 x,y,z=d['xyz'];axis=d['axis'];along=Vector((1,0,0) if axis=='X' else (0,1,0));side=Vector((0,1,0) if axis=='X' else (1,0,0));f=[]
 for off in (-.43,0,.43):
  q=Vector((x,y,z))+off*side
  for travel in (-.32,0,.32):
   p=q+travel*along;g=hit(p+Vector((0,0,.10)),(0,0,-1),.22);h=hit(p+Vector((0,0,.025)),(0,0,1),2.075)
   if not g or abs(g[0].z-z)>.045 or h:f.append(['door_floor_head',list(p),g[1] if g else None,h[1] if h else None])
  for h0 in (.17,1.0,2.035):
   q0=q+Vector((0,0,h0))-.40*along;hh=hit(q0,along,.80)
   if hh:f.append(['door_sweep',list(q0),hh[1]])
 door_checks.append({'name':d['name'],'width':d['width'],'height':d['height'],'failures':f,'pass':not f and d['height']>=2.1 and d['width']>=1.0})
slot_checks=[]
for d in slots:
 x,y,z=d['xyz'];r=hit((x,y,z+.05),(0,0,-1),.13);h=hit((x,y,z+.025),(0,0,1),.5)
 slot_checks.append({'name':d['name'],'hit':r[1] if r else None,'height':r[0].z if r else None,'pass':bool(r and r[1].startswith('CacheSupport') and abs(r[0].z-z)<.02 and not h)})
support=[]
def nearest(name,tr,lab):
 t,_=tree([name])
 if t.overlap(tr):return 0.
 return min((q[3] for p in objects[name][0] if (q:=tr.find_nearest(p))[0] is not None),default=999.)
def contact(label,subjects,targets,tol):
 if not subjects or not targets:
  support.append({'group':label,'pass':False,'reason':'empty'});return
 tr,lab=tree(targets)
 for name in subjects:
  dist=nearest(name,tr,lab);support.append({'group':label,'name':name,'nearest_m':dist,'limit_m':tol,'pass':dist<=tol})
floor_names=pref('GroundStoreSlab','FrontCoveredArcadeSlab','SideLoadPaving','SideCornerLink','RearGroundApron','UpperFrontSlab','UpperRearSlab','UpperWestSlab','UpperEastSlab','MainStructuralRoof')
contact('footed shop/canopy supports',pref('ArcadeFooting','RoofShantySeat','TankBearingPad','RoofPlantFoot','RoofPumpBearing','RoofShadeBearing','RoofRecoveryStackBase','DisplayTableLeg','CheckoutCounterLeg','ServiceCounterLeg','CaretakerWashLeg','MarketReclaimedPlanter','DiscardedFoodDrum','CacheSupport'),floor_names,.025)
contact('arcade column base',pref('ArcadeBearingColumn'),pref('ArcadeFooting'),.025)
contact('arcade capitals',pref('ArcadeCapital'),pref('ArcadeBearingColumn'),.03)
contact('roof posts base',pref('RoofShantyPost','RoofShadePost'),pref('RoofShantySeat','RoofShadeBearing'),.028)
contact('roof plant and tanks',pref('RoofPumpHousing','RoofPlantCase','TankLoadLeg'),pref('RoofPumpBearing','RoofPlantFoot','TankBearingPad'),.03)
# Shelf wall supports need a contact with structural wall AND actual shelf, not merely overlap stock.
contact('market shelf knees wall',pref('ShelfWallBearing'),pref('RearStockPartition','RearWall'),.025)
contact('market shelf knees deck',pref('ShelfWallBearing'),pref('MarketWallShelf'),.025)
contact('caretaker shelf knees wall',pref('CaretakerShelfKnee'),pref('FrontOccupiedUpperFacade'),.025)
contact('caretaker shelf knees deck',pref('CaretakerShelfKnee'),pref('CaretakerWallShelf'),.025)
# Each sealed tin/bottle/parcel and cup sits on a real support surface, no self-hit.
surfaces=pref('ServiceStoneCounterSill','CheckoutCounterTop','DisplayTableTop','MarketWallShelf','CaretakerWallShelf','CaretakerNightstandTop','CC0_MarketRack_')
tr,lab=tree(surfaces)
for name in pref('SealedFoodTin','ReclaimedBottle','WrappedFoodParcel','CaretakerCup'):
 lo,hi=bboxes[name];center=[(lo[j]+hi[j])/2 for j in range(2)];p=(center[0],center[1],lo[2]+.015)
 q=hit(p,(0,0,-1),.040,tr,lab)
 support.append({'group':'actual stock base','name':name,'seat':q[1] if q else None,'delta_z':lo[2]-q[0].z if q else None,'pass':bool(q and abs(lo[2]-q[0].z)<=.018)})
# Each lamp housing has actual mount and ceiling; each mount should touch both a housing and slab.
contact('lamp mounts ceiling',pref('LampMount'),floor_names,.025)
contact('lamp mounts housing',pref('LampMount'),pref('Housing_Lantern_'),.025)
for r in lights:
 names=pref(r['mesh']);housing=pref('Housing_'+r['mesh']);assert len(names)==1 and len(housing)==1
 contact('lamp lens on case',names,housing,.020)
 # Native glowing mesh actual Principled emission checked.
 ma=bpy.data.objects[names[0]].data.materials[0];bs=ma.node_tree.nodes.get('Principled BSDF')
 support.append({'group':'lamp practical emission','name':r['mesh'],'pass':bool(bs.inputs['Emission Strength'].default_value>0 and 'glow_a' in ma.name)})
# Donor bases: actual geometry footprint, not guessed model sizes. All floor-seated assemblies have real floor/support.
donor_checks=[]
floorT,floorL=tree(floor_names)
for r in donor_used:
 tag=r['tag']
 names=pref(tag)
 # Official facade modules contact adjacent structural frame; require exact geometry exists + physical host proximity.
 if tag.startswith('PH_'):
  walls=pref('FrontOccupiedUpperFacade','WestUpperFacade','WestLoadFacade','RecessedStorefront','UpperWindowDrainSill','UpperApertureDeadBacking','ShutterDarkBacking','WestShutterBacking','ArcadeLongTransferBeam','MainStructuralRoof')
  tr,ln=tree(walls);dist=min(nearest(n,tr,ln) for n in names)
  donor_checks.append({'tag':tag,'kind':'official facade','nearest_host_m':dist,'pass':bool(dist<=.14)});continue
 pts=[p for n in names for p in objects[n][0]]
 lo=[min(p[j] for p in pts) for j in range(3)];hi=[max(p[j] for p in pts) for j in range(3)]
 center=[(lo[j]+hi[j])/2 for j in range(2)];g=hit((center[0],center[1],lo[2]+.04),(0,0,-1),.12,floorT,floorL)
 donor_checks.append({'tag':tag,'kind':'floor donor','lo':lo,'hi':hi,'floor':g[1] if g else None,'delta_z':lo[2]-g[0].z if g else None,'pass':bool(g and abs(lo[2]-g[0].z)<=.06)})
# Real rack and furniture meshes cannot intersect the wall shelf or one another except approved assembly subparts.
# BVH overlap test excludes deliberate authored rack/stock contact; collisions tested between structures.
overlap_checks=[]
rack_names=pref('CC0_MarketRack_')
for n in pref('MarketWallShelf','CaretakerWallShelf','DisplayTableTop','DisplayTableLeg','ShelfWallBearing','CaretakerShelfKnee'):
 a,_=tree([n])
 for r in rack_names:
  lo,hi=bboxes[n];rl,rh=bboxes[r]
  if any(hi[j]<rl[j] or rh[j]<lo[j] for j in range(3)):continue
  b,_=tree([r]);hits=a.overlap(b)
  if hits:overlap_checks.append({'furniture':n,'rack':r,'surface_triangle_intersections':len(hits),'pass':False})
# R3 strict independent checks on every physical replacement crate; original R2 evidence stays untouched.
prior_corrected=P.parent/'candidate_sump_lantern_market_r2_exact/PRE_EXPORT_CORRECTED_ACTUAL.json'
assert hashlib.sha256(prior_corrected.read_bytes()).hexdigest()=='19b01859ffb429dc076a6f31233d9ffc5604312428124404534581d8c3960cc3'
prior=json.loads(prior_corrected.read_text())
prior_groups={x['tag']:x for x in prior['donor_supports']}
r3_path=P.parent/'candidate_sump_lantern_market_r3_crate_source/PRE_EXPORT_R3_CRATE_ACTUAL.json'
assert hashlib.sha256(r3_path.read_bytes()).hexdigest()=='417522db15911db6f0c4d89e335aa05fdfaab898f121e4c7c8b54ea06f9a103a'
r3=json.loads(r3_path.read_text());assert not r3['pass'] and r3['budget_ok'] and not r3['raw_geometry_degenerate'] and not r3['raw_uv_degenerate']
assert [x['name'] for x in r3['individual_replacement_crate_supports'] if not x['pass']]==['CC0_Supply_Crates_038_ExactCrate2'] and not r3['replacement_intersections']
r3_groups={x['tag']:x for x in r3['replacement_group_checks']};assert set(crate_move_receipt)=={'CC0_Supply_Crates_038'}
moved_crate_check=None
assert set(cheap_stock_records)==CHEAP_STOCK_TAGS
assert len(cheap_template_records)==2
replacement_checks=[];replaced_group_checks=[];replacement_intersections=[]
critical_names=pref('CC0_MarketRack_','DisplayTableTop','DisplayTableLeg','CheckoutCounterLeg','CheckoutCounterTop','CheckoutPanel','MarketWallShelf','CaretakerWallShelf','CC0_Supply_Crates_')
for tag,record in sorted(cheap_stock_records.items()):
 old=prior_groups[tag];new=next(x for x in donor_checks if x['tag']==tag)
 # Stay within original measured occupied world AABBs (2cm tolerance for actual different crate corner shape).
 envelope=all(new['lo'][i]>=old['lo'][i]-.020 and new['hi'][i]<=old['hi'][i]+.020 for i in range(3))
 if tag=='CC0_Supply_Crates_038':
  # Intentional genuine physical reposition, not a relaxed contact test: only this group may leave old failed envelope.
  # Prove the original pre-move geometry is exactly the frozen R3 measured placement, then require final crate bounds
  # wholly inside actual evaluated upper slab / inner wall clearances, and unchanged crate1.
  rm=crate_move_receipt[tag];previous=r3_groups[tag]['new_actual_bounds']
  premove_exact=all(abs(rm['premove_group_bounds'][i][j]-previous[i][j])<1e-5 for i in range(2) for j in range(3))
  one,two=record['objects'];a1=bboxes[one];a2=bboxes[two]
  one_exact=all(abs(a1[i][j]-rm['crate1_unchanged_bounds'][i][j])<1e-5 for i in range(2) for j in range(3))
  two_expected=all(abs(a2[i][j]-rm['crate2_after_bounds'][i][j])<1e-5 and abs((a2[i][j]-rm['crate2_premove_bounds'][i][j])-rm['translation_xyz'][j])<1e-5 for i in range(2) for j in range(3))
  def bounds_of_actual(prefix):
   pts=[v for n in pref(prefix) for v in objects[n][0]]
   assert pts,(prefix,'missing actual evaluated host')
   return [[min(v[j] for v in pts) for j in range(3)],[max(v[j] for v in pts) for j in range(3)]]
  sl=bounds_of_actual('UpperRearSlab');ew=bounds_of_actual('EastUpperRetainingWall');rw=bounds_of_actual('RearUpperWall')
  gap=rm['edge_gap_m'];tol=1e-5
  allowed_xmax=min(sl[1][0],ew[0][0])-gap;allowed_ymax=min(sl[1][1],rw[0][1],a1[0][1])-gap
  full_inside=bool(a2[0][0]>=sl[0][0]+gap-tol and a2[0][1]>=sl[0][1]+gap-tol and a2[1][0]<=allowed_xmax+tol and a2[1][1]<=allowed_ymax+tol and abs(a2[0][2]-sl[1][2])<tol)
  target_exact=abs(a2[1][0]-allowed_xmax)<tol and abs(a2[1][1]-allowed_ymax)<tol
  envelope=premove_exact and one_exact and two_expected and full_inside and target_exact
  moved_crate_check={'tag':tag,'previous_premove_exact':premove_exact,'crate1_unchanged':one_exact,'crate2_translated_only':two_expected,'actual_crate2_full_footprint_inside_slab_and_wall_clearance':full_inside,'actual_target_matches':target_exact,'actual_slab_bounds':sl,'actual_wall_bounds':[ew,rw],'final_actual_bounds':a2,'allowed_max_xy':[allowed_xmax,allowed_ymax],'required_gap_m':gap,'translation_xyz':rm['translation_xyz'],'pass':envelope}
 # Recomputed actual evaluated triangle count, not merely source manifest.
 counts=[tris[n] for n in record['objects']]
 replaced_group_checks.append({'tag':tag,'old_actual_bounds':[old['lo'],old['hi']],'new_actual_bounds':[new['lo'],new['hi']],'old_source_triangles':27528,'actual_new_triangles':counts,'footprint_policy':'reconstructed old envelope + actual relocated full slab/wall/neighbor bounds' if tag=='CC0_Supply_Crates_038' else 'old envelope containment','footprint_and_placement_pass':envelope,'same_supported_floor':new.get('floor')==old.get('floor'),'pass':envelope and new.get('floor')==old.get('floor') and counts==[6576,5176]})
 for n in record['objects']:
  lo,hi=bboxes[n];bottom=[v for v in objects[n][0] if v.z<=lo[2]+.015]
  # Sample six actual extremal points plus distributed vertices, using only real crate geometry.
  assert bottom
  cand=[min(bottom,key=lambda v:v.x),max(bottom,key=lambda v:v.x),min(bottom,key=lambda v:v.y),max(bottom,key=lambda v:v.y)]
  cand.extend(bottom[::max(1,len(bottom)//25)])
  samples=[];supported=[]
  for v in cand:
   q=hit((v.x,v.y,v.z+.04),(0,0,-1),.11,floorT,floorL)
   delta=v.z-q[0].z if q else None
   good=bool(q and abs(delta)<=.020 and q[1]==old['floor'])
   samples.append({'xyz':list(v),'support':q[1] if q else None,'delta_z':delta,'pass':good})
   if good:supported.append(v)
  span=[max(v[i] for v in supported)-min(v[i] for v in supported) for i in range(2)] if supported else [0.,0.]
  # Distinct physical contact distribution, not only a single center ray.
  distinct=len({(round(v.x,4),round(v.y,4)) for v in supported})
  channels_ok=(bpy.data.objects[n].data.materials[0]==WOOD and all(f.material_index==0 for f in bpy.data.objects[n].data.polygons))
  result=all(x['pass'] for x in samples) and distinct>=3 and all(span[i]>=.15*(hi[i]-lo[i]) for i in range(2)) and channels_ok
  replacement_checks.append({'name':n,'samples':samples,'distinct_support_xy':distinct,'support_span_xy':span,'wood_material_and_face_slots':channels_ok,'pass':result})
  a,_=tree([n])
  extra=pref('EastUpperRetainingWall','RearUpperWall','UpperWellSideGuard','UpperWellSouthGuard','CC0_Junk_Bags_','CC0_Bedroll_Bunk_','CacheSupport','CaretakerWashLeg','CaretakerWashBasin','CaretakerNightstand') if n=='CC0_Supply_Crates_038_ExactCrate2' else []
  for other in sorted(set(critical_names+extra)):
   if other==n:continue
   ol,oh=bboxes[other]
   if any(hi[j]<ol[j] or oh[j]<lo[j] for j in range(3)):continue
   b,_=tree([other]);hits=a.overlap(b)
   if hits:replacement_intersections.append({'crate':n,'other':other,'triangle_intersections':len(hits)})
assert len(replaced_group_checks)==4 and len(replacement_checks)==8 and moved_crate_check is not None

# Actual authored source PBR graph, direct pin and role evidence. glTF packed ARM must map G roughness/B metallic;
# no grade here, no texture sidecar writes. For exact export split these channels losslessly and verify pixels.
channels={};channel_fail=[]
mats={m for n in objects for m in bpy.data.objects[n].data.materials if m}
for ma in sorted(mats,key=lambda x:x.name):
 if not ma.node_tree:channel_fail.append([ma.name,'no shader']);continue
 bs=[n for n in ma.node_tree.nodes if n.type=='BSDF_PRINCIPLED']
 if len(bs)!=1:channel_fail.append([ma.name,'principled count',len(bs)]);continue
 bs=bs[0];rr={}
 for ch in ('Base Color','Normal','Roughness','Metallic','Alpha'):
  li=bs.inputs[ch].links
  if not li:continue
  if len(li)!=1:channel_fail.append([ma.name,ch,'multiple links']);continue
  link=li[0];node=link.from_node;chain=[node.type,link.from_socket.name]
  if ch=='Normal':
   if node.type!='NORMAL_MAP' or link.from_socket.name!='Normal':channel_fail.append([ma.name,ch,'bad normal',chain]);continue
   if not node.inputs['Color'].links:
    c=tuple(node.inputs['Color'].default_value);strength=node.inputs['Strength'].default_value
    if c!=(.5,.5,1.,1.) or strength!=0 or node.space!='TANGENT' or node.inputs['Strength'].is_linked:channel_fail.append([ma.name,ch,'unproven neutral',list(c),strength])
    else:rr[ch]={'neutral':True,'value':list(c),'strength':strength}
    continue
   link=node.inputs['Color'].links[0];node=link.from_node;chain += [node.type,link.from_socket.name]
  if node.type in ('SEPARATE_COLOR','SEPRGB'):
   expected_color={'Roughness':('Green','G'),'Metallic':('Blue','B')}.get(ch,())
   if link.from_socket.name not in expected_color:channel_fail.append([ma.name,ch,'wrong ARM channel',chain]);continue
   inp=node.inputs[0]
   if len(inp.links)!=1:channel_fail.append([ma.name,ch,'missing ARM image',chain]);continue
   link=inp.links[0];node=link.from_node;chain += [node.type,link.from_socket.name]
  if node.type!='TEX_IMAGE' or not node.image:channel_fail.append([ma.name,ch,'no real image',chain]);continue
  im=node.image;actual=Path(bpy.path.abspath(im.filepath));pinned(actual)
  if tuple(im.size)!=(2048,2048) or im.colorspace_settings.name!=('sRGB' if ch=='Base Color' else 'Non-Color'):channel_fail.append([ma.name,ch,'texture size/color space',list(im.size),im.colorspace_settings.name])
  if 'brick' in actual.name.lower() or 'graffiti' in actual.name.lower():channel_fail.append([ma.name,ch,'forbidden texture',actual.name])
  rr[ch]={'source':actual.relative_to(REPO).as_posix(),'sha256':hashlib.sha256(actual.read_bytes()).hexdigest(),'chain':chain,'colorspace':im.colorspace_settings.name}
 channels[ma.name]=rr
 if any(n.type=='TEX_IMAGE' and n.image for n in ma.node_tree.nodes) and not all(x in rr for x in ('Base Color','Normal','Roughness')):channel_fail.append([ma.name,'missing full PBR roles',list(rr)])
bounds=[[min(bb[k][i] for bb in bboxes.values()) if k==0 else max(bb[k][i] for bb in bboxes.values()) for i in range(3)] for k in range(2)]
total=sum(tris.values());big=max(tris.values())
# UV-only issues may be normalized deterministically on exact export; geometry count and UV raw rows explicit.
budget_ok=total<=500000 and big<=17000 and bounds[0][0]>=-12.0001 and bounds[0][1]>=-12.0001 and bounds[1][0]<=12.0001 and bounds[1][1]<=12.0001
passed=budget_ok and moved_crate_check['pass'] and total==476590 and len(objects)==3219 and not rawgeom and not uvbad and all(x['pass'] for x in replaced_group_checks+replacement_checks) and not replacement_intersections and all(not x['failure'] for x in checks) and all(x['ok'] for x in te) and all(x['pass'] for x in door_checks+slot_checks+support+donor_checks) and not overlap_checks and not channel_fail
out=P/'PRE_EXPORT_R4_SUPPORTED_CRATE_ACTUAL.json';assert not out.exists()
res={'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'preflight_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'pass':bool(passed),'mesh_objects':len(objects),'source_evaluated_triangles':total,'max_object_triangles':big,'bounds_m':bounds,'budget_ok':budget_ok,'raw_geometry_degenerate':rawgeom,'raw_uv_degenerate':uvbad,'checks':checks,'treads':te,'doors':door_checks,'slots':slot_checks,'physical_supports':support,'donor_supports':donor_checks,'rack_overlap':overlap_checks,'source_channel_roles':channels,'channel_failures':channel_fail,'actual_role_triangles_before_bevel_LOD':lod_before,'actual_role_triangles_after_bevel_LOD':lod_after,'actual_LOD_records':lod_records,'actual_source_channel_semantics':channel_semantics,'previous_raw_preflight_sha256':'60fa7fe5cbb549cdb2de839d2e32111495bdb9068ad65beeab88cae6b9452fda','previous_corrected_preflight_sha256':'19b01859ffb429dc076a6f31233d9ffc5604312428124404534581D8C3960CC3'.lower(),'replacement_template_records':cheap_template_records,'replacement_group_checks':replaced_group_checks,'individual_replacement_crate_supports':replacement_checks,'replacement_intersections':replacement_intersections,'frozen_r3_raw_fail_sha256':'417522db15911db6f0c4d89e335aa05fdfaab898f121e4c7c8b54ea06f9a103a','moved_crate_source_receipt':crate_move_receipt,'moved_crate_actual_geometry_check':moved_crate_check}
with out.open('x',encoding='utf-8') as f:json.dump(res,f,indent=2)
print('PREFLIGHT',passed,len(objects),total,big,'routes',len(checks),[(x['name'],len(x['failure']),x['failure'][:1]) for x in checks if x['failure']],'treads',len(te),'supports',len(support),'support_fail',[x for x in support if not x['pass']][:50],'donor_fail',[x for x in donor_checks if not x['pass']],'rack_overlap',overlap_checks[:40],'channels',channel_fail,flush=True)
