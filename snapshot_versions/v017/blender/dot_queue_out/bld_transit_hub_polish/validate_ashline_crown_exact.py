
import bpy,math,json,hashlib,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;ROOT=P.parents[1];REPO=ROOT.parents[1];meta=json.loads((P/'manifest.json').read_text())
F=[P/'ashline_crown_shell.fbx',P/'ashline_crown_interior.fbx'];N=P/'ashline_crown.blend';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
bpy.ops.wm.read_factory_settings(use_empty=True)
for f in F:bpy.ops.import_scene.fbx(filepath=str(f),global_scale=1)
sc=bpy.context.scene;obs=[o for o in sc.objects if o.type=='MESH'];assert obs
vs=[];ff=[];names=[];counts={};world={};badgeo=[];baduv=[];no_uv=[]
for o in obs:
 d=o.data;d.calc_loop_triangles();counts[o.name]=len(d.loop_triangles);u=d.uv_layers.active
 v=[o.matrix_world@q.co for q in d.vertices];world[o.name]=v
 if u is None:no_uv.append(o.name)
 for t in d.loop_triangles:
  a,b,c=[v[i] for i in t.vertices]
  if (b-a).cross(c-a).length<=1e-10:badgeo.append([o.name,t.index])
  if u:
   a,b,c=[u.data[i].uv for i in t.loops];a1=b-a;b1=c-a
   if not all(math.isfinite(x) for x in (*a,*b,*c)) or abs(a1.x*b1.y-a1.y*b1.x)<=1e-11:baduv.append([o.name,t.index])
 k=len(vs);vs.extend(v)
 for f in d.polygons:ff.append(tuple(k+i for i in f.vertices));names.append(o.name)
T=BVHTree.FromPolygons(vs,ff);bounds=[[round(fn(v[i] for v in vs),6) for i in range(3)] for fn in (min,max)]
def hit(p,di,dist):
 a,n,i,s=T.ray_cast(Vector(p),Vector(di),dist);return (a,names[i],s) if a is not None else None
def subtree(prefix):
 if isinstance(prefix,str):prefix=(prefix,)
 vv=[];qq=[]
 for o in obs:
  if not o.name.startswith(prefix):continue
  k=len(vv);vv.extend(world[o.name]);qq.extend(tuple(k+j for j in f.vertices) for f in o.data.polygons)
 return BVHTree.FromPolygons(vv,qq) if vv and qq else None
results=[]
for name,points in meta['walking_paths'].items():
 for direction in (1,-1):
  points0=points if direction==1 else list(reversed(points));errors=[];samples=0;sweeps=0;low=99;last_center=None
  for a0,b0 in zip(points0,points0[1:]):
   a,b=Vector(a0),Vector(b0);f=b-a;H=math.hypot(f.x,f.y);assert H>.05;t=Vector((-f.y/H,f.x/H,0));previous={};J=math.ceil(H/.13)
   for j in range(J+1):
    c=a.lerp(b,j/J)
    for off in (-.39,-.195,0,.195,.39):
     x,y,z=c+t*off;r=hit((x,y,z+.30),(0,0,-1),.61);samples+=1
     if not r:errors.append(['missing floor',x,y,z,off]);continue
     floor=r[0]
     if abs(floor.z-z)>=.265:errors.append(['wrong floor',x,y,z,floor.z,r[1],off])
     top=hit((x,y,floor.z+.034),(0,0,1),4.1);Hc=top[0].z-floor.z if top else 10;low=min(low,Hc)
     if Hc<2.1:errors.append(['headroom',x,y,z,Hc,top[1],off])
     for h in (.43,1.02,1.71):
      pt=Vector((x,y,floor.z+h));key=(off,h)
      if key in previous:
       old=previous[key];dv=pt-old
       if dv.length>.003:
        sweeps+=1;bl=hit(old,dv.normalized(),dv.length-.002)
        if bl:errors.append(['sweep',x,y,z,off,h,bl[1]])
      previous[key]=pt
     if off==0:
      if last_center and math.hypot(last_center.x-x,last_center.y-y)<.16 and abs(last_center.z-floor.z)>=.195:errors.append(['riser discontinuity',x,y,z,floor.z,last_center.z])
      last_center=floor
  results.append({'name':name,'direction':direction,'floor_head_samples':samples,'sweep_samples':sweeps,'minimum_headroom_m':low,'failure':errors})
treads=[]
for v in meta['tread_samples']:
 x,y,z=v['p']
 for xx in (x-.39,x,x+.39):
  r=hit((xx,y,z+.192),(0,0,-1),.265);top=hit((xx,y,z+.025),(0,0,1),2.075)
  treads.append({'name':v['name'],'xyz':[xx,y,z],'floor':r[1] if r else None,'head':top[1] if top else None,'ok':bool(r and abs(r[0].z-z)<.018 and not top)})
doors=[]
for d in meta['doors']:
 x,y,z=d['xyz'];w=d['width'];h=d['height'];norm=Vector((1,0,0) if d['name']=='East_Signals_Control' else (0,1,0));right=Vector((0,1,0) if d['name']=='East_Signals_Control' else (1,0,0))
 rr=[]
 for offset in (-w*.34,0,w*.34):
  for dz in (.14,1.04,2.10):
   start=Vector((x,y,z+dz))+right*offset-norm*.58;b=hit(start,norm,1.16);rr.append({'off':offset,'height':dz,'block':b[1] if b else None})
 doors.append({'name':d['name'],'ok':h>=2.1 and w>=1.15 and all(not q['block'] for q in rr),'hits':rr})
slots=[]
for c in meta['chest_slots']:
 x,y,z=c['xyz'];W,L=c['clear'];rr=[]
 for dx in (-W*.45,0,W*.45):
  for dy in (-L*.45,0,L*.45):
   r=hit((x+dx,y+dy,z+.3),(0,0,-1),.61);rr.append(bool(r and abs(r[0].z-z)<.045))
 slots.append({'name':c['name'],'ok':all(rr)})

# Independent supports for original railcar assemblies, actual source track/ballast and original pump fixture skids.
grade=subtree(('Base_s_grade','Base_i_floor_ground','Base_i_floor_upper','Base_i_floor_below'))
track=subtree('Base_s_track');guard=subtree('Base_i_guard')
def ray(tr,p,axis,D):return tr.ray_cast(Vector(p),Vector(axis),D)[0] if tr else None
def nearest(tr,p,D):
 a,n,i,d=tr.find_nearest(Vector(p),D) if tr else (None,None,None,None)
 return d if a is not None else None
def contact_set(prefix,host,loTol=-.045,hiTol=.060):
 if isinstance(prefix,str):prefix=(prefix,)
 pts=[v for n,ps in world.items() if n.startswith(prefix) for v in ps]
 if not pts:return {'name':str(prefix),'ok':False,'reason':'no actual geometry'}
 zmin=min(v.z for v in pts);low=[v for v in pts if v.z<zmin+.045];gaps=[]
 for v in low[::max(1,len(low)//160)]:
  a=ray(host,(v.x,v.y,v.z+.10),(0,0,-1),.23)
  if a is not None:gaps.append(v.z-a.z)
 return {'name':str(prefix),'base_z':zmin,'contacts':sum(loTol<=g<=hiTol for g in gaps),'gaps_min_max':[min(gaps),max(gaps)] if gaps else [],'ok':sum(loTol<=g<=hiTol for g in gaps)>=2}
railcar=[contact_set(tuple(f'Base_s_coaches_{j}_' for j in group),track) for group in ((1,2,3),(4,5,6))]
support=[]
def support_site(kind,host,x,y,z,tol=.045):
 tr=subtree(kind);g=ray(host,(x,y,z+.09),(0,0,-1),.25);a=ray(tr,(x,y,z-.05),(0,0,1),.20)
 gap=a.z-g.z if a is not None and g is not None else None
 support.append({'name':kind,'xyz':[x,y,z],'host_z':g.z if g is not None else None,'foot_z':a.z if a is not None else None,'gap':gap,'ok':gap is not None and -.03<=gap<=tol and abs(g.z-z)<=.055})
for x,y in [(-22.8,6.13),(-18.93,6.13),(11.53,11.68),(15.86,11.68),(19.91,11.68)]:support_site('Base_i_util',grade,x,y,-3.84,.06)
for x0,x1,y0,y1 in [(-29.65,-21.25,-21.4,-16.85),(19.1,25.35,-20.95,-16.85)]:
 for x in (x0+.36,x1-.36):
  for y in (y0+.34,y1-.34):
   support_site('SignalTowerGradeFoot',grade,x,y,0);support_site('SignalTowerLoadPier',subtree('SignalTowerGradeFoot'),x,y,.32)
for x in (-20.2,-11.6,9.2,18.1):
 for y in (-21.15+.22,-18.25-.24):
  support_site('ViaductPierFoot',grade,x,y,0)
  support_site('ViaductTaperPier',subtree('ViaductPierFoot'),x,y,.42)
  # Structural capital, girder and slab are intentionally seated with physical geometrical overlap, not zero-gap weak contacts.
  for upper,lower,zlo,zhi in [('ViaductPierCapital','ViaductTaperPier',6.63,7.01),('ViaductContinuousBearingGirder','ViaductPierCapital',6.93,7.19),('ViaductActualDeck','ViaductContinuousBearingGirder',7.21,7.40)]:
   lo=ray(subtree(upper),(x,y,zlo),(0,0,1),.45);hi=ray(subtree(lower),(x,y,zhi),(0,0,-1),.45);overlap=hi.z-lo.z if lo is not None and hi is not None else None
   support.append({'name':upper+' seated '+lower,'xyz':[x,y],'actual_overlap_m':overlap,'ok':overlap is not None and -.018<=overlap<=.40})
# Each imported neutral module is independently position-verified, and actual tower support surfaces are separate BVH.
modulehost=subtree(('SignalTowerFront','SignalTowerTransferBeam','SignalTowerTopPlate','SignalTowerReturn','DeadRecessBack','DeadShutterBack'))
donors=[]
for d in meta['donor_mesh_placements']:
 pts=[v for n,ps in world.items() if n.startswith(d['tag']+'_') for v in ps]
 if not pts:donors.append({'tag':d['tag'],'ok':False,'reason':'missing actual module'});continue
 bb=[[min(v[i] for v in pts) for i in range(3)],[max(v[i] for v in pts) for i in range(3)]]
 err=max(abs(bb[i][j]-d['bbox'][i][j]) for i in range(2) for j in range(3))
 if d['tag'].startswith('PH_'):
  relevant=[v for v in pts if v.y>bb[1][1]-.12 or abs(v.x-bb[0][0])<.05 or abs(v.x-bb[1][0])<.05]
  dist=[nearest(modulehost,v,.22) for v in relevant[::max(1,len(relevant)//180)]]
  contacts=sum(x is not None and x<=.15 for x in dist)
  donors.append({'tag':d['tag'],'bbox_error':err,'host_near_contact_count':contacts,'kind':'cladding mounted','ok':err<.025 and contacts>=2})
 else:
  a=contact_set(d['tag']+'_',grade);a['tag']=d['tag'];a['bbox_error']=err;a['ok']=a['ok'] and err<.025;donors.append(a)
# Original track and basement guard along actual sides and actual added viable scenic viaduct guard.
guards=[]
for ya,za,xa,xb in [(1.54,3.84,-29.8,22.45),(7.80,3.84,-29.8,22.45),(4.27,0,-10.17,-7.18),(-21.15+.20,7.55,-21.25,19.1),(-18.25-.20,7.55,-21.25,19.1)]:
 tr=guard if za!=7.55 else subtree('ViaductGuardRail')
 for a in (.10,.30,.50,.70,.90):
  x=xa+(xb-xa)*a
  for h in ((.47,.95) if za!=7.55 else (.55,1.02)):
   q=ray(tr,(x,ya-.25,za+h),(0,1,0),.50)
   guards.append({'xyz':[x,ya,za+h],'hit':list(q) if q is not None else None,'ok':q is not None})
# Physical supports for each additional genuine furniture/machine, roof equipment, compressor and freestanding lamp.
for x,y,z in [(-8.95,-11.47,0),(-10.08,-11.47,0),(-18.85,-10.08,3.84),(15.95,-10.30,3.84)]:support_site('TicketMachineBase',grade,x,y,z)
for x,y,z,w in [(-6.80,-17.81,0,2.06),(-4.62,-15.37,0,1.65),(-8.25,-4.91,0,1.73)]:
 for xx in (x-w*.37,x+w*.37):
  for yy in (y-.17,y+.17):support_site('WaitBenchLeg',grade,xx,yy,z)
for x,y in [(-17.65,-5.8),(15.75,-3.18)]:support_site('PlatformDirectionBearing',grade,x,y,3.84)
support_site('LandingLightPedestal',grade,9.15,-4.35,3.84)
for xx in (10.98-.62,10.98+.62):
 for yy in (8.20-.26,8.20+.26):support_site('CompressorFoot',grade,xx,yy,-3.84)
for x,y,z in [(-22.9,-6.2,3.84),(-7.6,-7.5,3.84),(20.2,13.52,3.84)]:
 for xx in (x-.44,x+.44):
  for yy in (y-.27,y+.27):support_site('TrolleyWheel',grade,xx,yy,z,.06)
for x,y in [(-30.8,-21.4),(-19.65,-17.85),(26.11,-19.58),(30.2,-21.6)]:support_site('RootedSalvagePlanter',grade,x,y,0)
for x0,x1,y1,z in [(-29.65,-21.25,-16.85,13.0),(19.1,25.35,-16.85,9.75)]:
 for x in (x0+1.1,x1-1.0):support_site('CrownMechanicalFoot',subtree('SignalTowerTopPlate'),x,y1-1.44,z)
for x in (-25.5-1.1,-25.5+1.1):
 for y in (-19.30-.75,-19.30+.75):support_site('SignalMastBearingPad',subtree('SignalTowerTopPlate'),x,y,13.0)
# Active light markers physically coincide with real emitter and housing/attachment, never free scene lamps.
fixtures=[]
houses=subtree(('Base_s_street_front','Base_i_props','Housing_Lantern_','ArrivalPortalLampHousing','TrussLampHousing','LandingLightHousing','TicketMachineUpright'))
for d in meta['lights']:
 name=d['mesh'];p=Vector(d['xyz']);obj=next((ob for ob in obs if ob.name.startswith(name+'_') or ob.name.startswith('Base_'+name+'_')),None)
 center=None;mats=[]
 if obj:
  pts=world[obj.name];center=Vector([(min(v[i] for v in pts)+max(v[i] for v in pts))*.5 for i in range(3)]);mats=[s.material.name for s in obj.material_slots if s.material]
 house=nearest(houses,p,.28)
 connection=None
 if 'TrussPlatform' in name:connection=nearest(subtree('Base_s_canopy'),(p.x,p.y,10.04),.22)
 elif 'Arrival_' in name:connection=nearest(subtree('Base_s_wall'),(p.x,-16.22,p.z+.10),.25)
 elif 'NewViaduct' in name:connection=nearest(subtree('ViaductActualDeck'),(p.x-.18,p.y,7.55-.26),.12)
 elif 'NewTicket' in name:connection=nearest(subtree(('Base_i_floor_upper','Base_s_ceiling')),(p.x-.18,p.y,3.60 if p.z<4 else 7.38),.12)
 elif 'PumpService' in name:connection=nearest(subtree('Base_i_floor_ground'),(p.x-.18,p.y,-.23),.12)
 elif 'UpperTransfer' in name:connection=nearest(subtree('LandingLightPedestal'),(9.15,-4.35,4.14),.06)
 elif 'DyingAmber' in name:connection=nearest(subtree('TicketMachineUpright'),p,.14)
 else:
  # Existing original lamps: housing physically sits at known legacy support or explicitly retained old long truss rod.
  if name.startswith('Lantern_01'):co=(p.x,p.y,2.80);host=subtree('Base_s_wall')
  elif name.startswith('Lantern_02') or name.startswith('Lantern_03'):co=(p.x,p.y,3.60);host=subtree('Base_i_floor_upper')
  elif name.startswith('Lantern_04'):co=(23.70,7.17,10.88);host=subtree('Base_s_canopy')
  else:co=(p.x,p.y,-.23);host=subtree('Base_i_floor_ground')
  connection=nearest(host,co,.28)
 fixtures.append({'name':name,'center':list(center) if center is not None else None,'housing_distance':house,'mount_host_distance':connection,'materials':mats,'ok':bool(center is not None and (center-p).length<.025 and any('glow_a' in m for m in mats) and house is not None and house<.17 and connection is not None and connection<.25)})
# Real shader channel signatures, exact physical file path/hash and actual source channel extraction independently.
mapset={x['file']:x for x in meta['maps']};actual={};badmaps=[];material_signatures=[];actual_sig=set()
def records(ma):
 bs=next((n for n in ma.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None) if ma.node_tree else None
 if bs is None:return []
 rr=[]
 for ch in ('Base Color','Normal','Roughness','Metallic'):
  if not bs.inputs[ch].links:continue
  node=bs.inputs[ch].links[0].from_node
  if ch=='Normal' and node.type=='NORMAL_MAP' and node.inputs['Color'].links:node=node.inputs['Color'].links[0].from_node
  if node.type=='TEX_IMAGE' and node.image:rr.append((ch,node.image))
 return rr
mats={ss.material for o in obs for ss in o.material_slots if ss.material}
for ma in sorted(mats,key=lambda x:x.name):
 rec=[]
 for ch,im in records(ma):
  p=Path(bpy.path.abspath(im.filepath));name=p.name;target=P/name
  ok=name in mapset and target.is_file() and p.is_file() and p.resolve()==target.resolve() and tuple(im.size)==(2048,2048) and sha(target)==mapset[name]['sha256']
  ok=ok and (im.colorspace_settings.name=='sRGB' if ch=='Base Color' else im.colorspace_settings.name=='Non-Color')
  if not ok:badmaps.append([ma.name,ch,name,str(p),im.colorspace_settings.name])
  actual.setdefault(name,set()).add(ch);rec.append({'channel':ch,'file':name,'ok':ok})
 if rec:
  sig=tuple(sorted((r['channel'],r['file']) for r in rec));actual_sig.add(sig);material_signatures.append({'material':ma.name,'bindings':rec})
expected_sig={tuple(sorted((r['channel'],r['file']) for r in rr)) for rr in meta['native_bindings'].values()}
missing_signatures=sorted(expected_sig-actual_sig);extra_signatures=sorted(actual_sig-expected_sig)
deriv=[]
for t in mapset.values():
 if 'packed_channel' not in t:continue
 src=REPO/t['source_relative'];dest=P/t['file'];assert sha(src)==t['source_sha256']
 a=bpy.data.images.load(str(src),check_existing=False);b=bpy.data.images.load(str(dest),check_existing=False);a.colorspace_settings.name=b.colorspace_settings.name='Non-Color'
 av=np.empty(len(a.pixels),dtype=np.float32);a.pixels.foreach_get(av);bv=np.empty(len(b.pixels),dtype=np.float32);b.pixels.foreach_get(bv)
 av=av.reshape(-1,4)[:,t['source_channel_index']];bv=bv.reshape(-1,4)[:,:3];err=float(np.max(np.abs(bv-av[:,None])))
 deriv.append({'file':t['file'],'channel':t['packed_channel'],'max_abs_sample_error':err,'ok':err<=.0041});bpy.data.images.remove(a);bpy.data.images.remove(b)
brick=[ma.name for ma in mats if 'brick' in ma.name.lower() or 'graffiti' in ma.name.lower()]
result={'shell_sha256':sha(F[0]),'interior_sha256':sha(F[1]),'native_sha256':sha(N),'mesh_count':len(obs),'total_triangles':sum(counts.values()),'max_chunk':max(counts.values()),'bounds':bounds,'geo_zero_count':len(badgeo),'uv_zero_count':len(baduv),'no_uv':no_uv,'geo_examples':badgeo[:30],'uv_examples':baduv[:30],'routes':results,'treads':treads,'doors':doors,'slots':slots,'rail_cars':railcar,'guards':guards,'supports':support,'donors':donors,'fixtures':fixtures,'image_bindings':material_signatures,'actual_bound_map_count':len(actual),'missing_bound_maps':sorted(set(mapset)-set(actual)),'bad_maps':badmaps,'missing_material_signatures':missing_signatures,'extra_material_signatures':extra_signatures,'derived_arm_channel_validation':deriv,'forbidden_materials':brick,'nonmesh_lights':sum(o.type=='LIGHT' for o in sc.objects)}
ok=result['max_chunk']<=17000 and result['total_triangles']<=500000 and not badgeo and not baduv and not no_uv and all(not q['failure'] for q in results) and all(q['ok'] for q in treads+doors+slots+railcar+guards+support+donors+fixtures+deriv) and not result['missing_bound_maps'] and not badmaps and not missing_signatures and not extra_signatures and not brick and not result['nonmesh_lights'] and bounds[0][0]>=-36.001 and bounds[1][0]<=36.001 and bounds[0][1]>=-24.001 and bounds[1][1]<=24.001
result['pass']=bool(ok);out=P/'QA_INDEPENDENT.json';assert not out.exists();out.write_text(json.dumps(result,indent=2))
print('FRESH_ASHLINE_QA',json.dumps({k:v for k,v in result.items() if k not in ('routes','treads','doors','slots','rail_cars','guards','supports','donors','fixtures','image_bindings','derived_arm_channel_validation')}),flush=True)
print('ROUTES',len(results),sum(q['floor_head_samples'] for q in results),sum(q['sweep_samples'] for q in results),min(q['minimum_headroom_m'] for q in results),[(q['name'],q['direction'],len(q['failure']),q['failure'][:2]) for q in results if q['failure']],flush=True)
for name,arr in [('treads',treads),('doors',doors),('slots',slots),('rail_cars',railcar),('guards',guards),('supports',support),('donors',donors),('fixtures',fixtures),('arm_channel',deriv)]:print(name,sum(x['ok'] for x in arr),len(arr),[x for x in arr if not x['ok']][:24],flush=True)
