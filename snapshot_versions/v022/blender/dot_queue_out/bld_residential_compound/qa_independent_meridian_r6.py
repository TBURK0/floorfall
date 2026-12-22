"""Original Residential Compound R6 independent fresh FBX QA; no author scripts, no native reuse."""
import bpy as b, json, math, hashlib, sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
assert '--execute-r6-qa' in sys.argv, 'Source-only candidate: explicit later execution required'
pins=json.loads((D/'PREDECESSOR_PINS.json').read_text())
for predecessor,files in pins.items():
 for fn,digest in files.items():
  assert hashlib.sha256((D.parent/predecessor/fn).read_bytes()).hexdigest()==digest
m=json.loads((D/'manifest.json').read_text(encoding='utf8'))
b.ops.wm.read_factory_settings(use_empty=True)
obs={}; report={'mesh':{},'routes':{},'treads':[],'doors':[],'stash':[],'lights':[],'mounted_checks':[],'texture_bindings':[]}
verts=[];faces=[];owners=[];bad_geo=[];bad_uv=[];bad_missing_uv=[];bad_tex=[];closure=[]
for role in ['shell','interior']:
 f=D/('meridian_'+role+'.fbx');prev=set(b.context.scene.objects)
 b.ops.import_scene.fbx(filepath=str(f),use_image_search=True)
 oo=[o for o in b.context.scene.objects if o not in prev and o.type=='MESH'];obs[role]=oo
 b.context.view_layer.update()
 world=[];tot=0;mx=0
 for o in oo:
  me=o.data;me.calc_loop_triangles();nt=len(me.loop_triangles);tot+=nt;mx=max(mx,nt)
  ps=[o.matrix_world@v.co for v in me.vertices];world.extend(ps)
  off=len(verts);verts.extend(ps)
  for p in me.polygons:faces.append([off+i for i in p.vertices]);owners.append(o.name)
  # Structural solids must remain closed after precision normalization. Compare
  # quantized world positions, not FBX split vertices or loop normals.
  if any(k in o.name.lower() for k in ['true bearing deck','outer continuous side shear wall','street cast lintel','rear cast shear wall','room partition','dwelling transverse partition','top load-bearing roof plate','actual traversable stair tread','stair stringer','lightwell continuous low concrete parapet','cross bridge safety parapet','roof lightwell parapet','end stair physical bridge','actual bolted compression bracket','roof shack grounded post','entry structural apron']):
   edges={}
   for t in me.loop_triangles:
    pts=[tuple(round(c*100000) for c in ps[i]) for i in t.vertices]
    for a,c in zip(pts,pts[1:]+pts[:1]):
     if a==c:continue
     key=tuple(sorted((a,c)));edges[key]=edges.get(key,0)+1
   closure.append({'name':o.name,'open_edges':sum(v==1 for v in edges.values()),'nonmanifold_edges':sum(v>2 for v in edges.values())})
  uv=me.uv_layers.active
  if not uv:bad_missing_uv.append(o.name)
  for t in me.loop_triangles:
   a,c,d=[ps[i] for i in t.vertices]
   if (c-a).cross(d-a).length<=1e-12:bad_geo.append([o.name,t.index])
   if uv:
    uv1,uv2,uv3=[uv.data[i].uv for i in t.loops]
    if abs((uv2-uv1).cross(uv3-uv1))<=1e-12:bad_uv.append([o.name,t.index])
 mats={slot.material for o in oo for slot in o.material_slots if slot.material}
 for ma in sorted(mats,key=lambda x:x.name):
  if 'brick' in ma.name.lower() or 'neon' in ma.name.lower():bad_tex.append(['forbidden material',ma.name])
  for nd in ma.node_tree.nodes if ma.node_tree else []:
   if nd.type!='TEX_IMAGE' or not nd.image:continue
   im=nd.image;fn=Path(im.filepath.replace('\\','/')).name;path=D/fn
   dims=list(im.size);srgb=im.colorspace_settings.name
   expected='sRGB' if 'albedo' in fn.lower() else 'Non-Color' if any(x in fn.lower() for x in ['normal','roughness','metalness']) else None
   row={'role':role,'material':ma.name,'image':fn,'size':dims,'color_space':srgb,'local_exists':path.is_file()}
   report['texture_bindings'].append(row)
   if not path.is_file() or dims!=[2048,2048] or (expected and srgb!=expected):bad_tex.append(row)
   # Actual shader graph channel, not merely existing images/dimensions.
   want='Base Color' if 'albedo' in fn.lower() else 'Normal' if 'normal' in fn.lower() else 'Roughness' if 'roughness' in fn.lower() else 'Metallic' if 'metalness' in fn.lower() else None
   linked=False
   for li in nd.outputs['Color'].links:
    if want=='Normal' and li.to_node.type=='NORMAL_MAP' and li.to_socket.name=='Color':
     linked |= any(nl.to_node.type=='BSDF_PRINCIPLED' and nl.to_socket.name=='Normal' for nl in li.to_node.outputs['Normal'].links)
    elif li.to_node.type=='BSDF_PRINCIPLED' and li.to_socket.name==want:linked=True
   row['expected_channel']=want;row['actual_channel_connected']=bool(linked)
   if want is None or not linked:bad_tex.append(['incorrect actual shader channel',row])
 report['mesh'][role]={'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'objects':len(oo),'triangles':tot,'max_triangles':mx,'world_bounds':[[round(fn(v[i] for v in world),6) for i in range(3)] for fn in (min,max)]}
tree=BVHTree.FromPolygons(verts,faces)
def hit(p,di,dist):
 h,n,i,d=tree.ray_cast(Vector(p),Vector(di),dist)
 return (h,owners[i],d) if h is not None else None
def ground(p,tol=.115):
 x,y,z=p;a=hit((x,y,z+tol),(0,0,-1),tol*2)
 return a if a and abs(a[0].z-z)<=tol else None
def height(p,limit=4.5):
 x,y,z=p;a=hit((x,y,z+.035),(0,0,1),limit)
 return (a[0].z-z,a[1]) if a else (limit,None)
def sweep(a,c,h,offset=(0,0)):
 p=Vector((a[0]+offset[0],a[1]+offset[1],a[2]+h));q=Vector((c[0]+offset[0],c[1]+offset[1],c[2]+h));d=q-p
 h=hit(p,d.normalized(),max(0,d.length-1e-4)) if d.length>1e-5 else None
 return h[1] if h else None
def route(n,points,stair=False):
 for direction,p in [('out',points),('back',list(reversed(points)))]:
  fail=[];samples=0;minimum=4.5;sweeps=0
  for a,c in zip(p,p[1:]):
   dx,dy,dz=[c[i]-a[i] for i in range(3)];xy=math.hypot(dx,dy)
   if xy<1e-6:continue
   perp=(-dy/xy,dx/xy)
   N=max(1,math.ceil(xy/.18))
   for i in range(N+1):
    t=i/N;q=[a[k]+(c[k]-a[k])*t for k in range(3)]
    for off in [-.30,0,.30]:
     pt=[q[0]+perp[0]*off,q[1]+perp[1]*off,q[2]]
     h=ground(pt,.20 if stair else .11);samples+=1
     if not h:fail.append(['no_support',pt]);continue
     head,name=height((pt[0],pt[1],h[0].z));minimum=min(minimum,head)
     if head<2.1-1e-4:fail.append(['low_head',pt,head,name])
   for off in [-.26,0,.26]:
    for z in [.24,1.05,2.0]:
     sweeps+=1;h=sweep(a,c,z,(perp[0]*off,perp[1]*off))
     if h:fail.append(['blocked_sweep',a,c,off,z,h])
  report['routes'][n+' '+direction]={'samples':samples,'sweeps':sweeps,'minimum_head_m':round(minimum,4),'failures':fail}
for n,p in m['routes_for_offline_probe'].items():route(n,p)
for stair in m['stairs']:
 n=stair['name'];pts=stair['tread_centers_m'];route(n,[stair['landings_m'][0],*pts,stair['landings_m'][1]],True)
 for i,p in enumerate(pts):
  for dx in [-.52,0,.52]:
   for dy in [-.07,.07]:
    q=[p[0]+dx,p[1]+dy,p[2]];g=ground(q,.045);h,name=height((q[0],q[1],g[0].z)) if g else (0,None)
    report['treads'].append({'stair':n,'index':i+1,'p':q,'support':g[1] if g else None,'head_m':round(h,5),'head_object':name,'pass':bool(g and h>=2.1-1e-4)})
for d in m['doors']:
 x,y,z=d['center_m'];w,h=d['clear_m'];fails=[]
 for off in [-min(.44,w*.26),0,min(.44,w*.26)]:
  for zz in [.20,1.10,2.1]:
   for sgn in [-1,1]:
    if d['normal_axis']=='X':a=hit((x-.49*sgn,y+off,z+zz),(sgn,0,0),.98)
    else:a=hit((x+off,y-.49*sgn,z+zz),(0,sgn,0),.98)
    if a:fails.append([off,zz,sgn,a[1]])
  p=(x,y+off,z) if d['normal_axis']=='X' else (x+off,y,z)
  if not ground(p,.1):fails.append(['no support',off])
 report['doors'].append({'name':d['name'],'clear_m':d['clear_m'],'failures':fails,'pass':not fails and h>=2.1})
for v in m['chest_slots']:
 p=v['position_m'];g=ground(p,.12);h,name=height((p[0],p[1],g[0].z)) if g else (0,None)
 report['stash'].append({'room':v['room'],'p':p,'support':g[1] if g else None,'head_m':h,'pass':bool(g and h>=2.1)})
lights=[o for o in obs['shell']+obs['interior'] if 'lantern_' in o.name.lower() and 'lens' in o.name.lower()]
for v in m['lights']:
 p=Vector(v['position_m']);nearest=min(lights,key=lambda o:(o.matrix_world.translation-p).length)
 dist=(nearest.matrix_world.translation-p).length
 emission=[]
 for sl in nearest.material_slots:
  ma=sl.material
  if not ma or not ma.node_tree:continue
  for nd in ma.node_tree.nodes:
   if nd.type=='BSDF_PRINCIPLED':
    ec=nd.inputs.get('Emission Color');es=nd.inputs.get('Emission Strength')
    if ec and es:emission.append({'material':ma.name,'color':list(ec.default_value),'strength':es.default_value,'linked':ec.is_linked or es.is_linked})
 actual_emit=any(e['strength']>0 and max(e['color'][:3])>1e-5 or e['linked'] for e in emission)
 # The former upward rays originated *inside* housings. Measure actual
 # centerline surfaces from outside each unique object; demand mutual overlap,
 # clearance from host, and actual anchor penetration into structural substrate.
 exact=lambda name:[o for o in obs['shell']+obs['interior'] if o.name==name]
 def obj_tree(o):
  vs=[o.matrix_world@x.co for x in o.data.vertices]
  return BVHTree.FromPolygons(vs,[list(pl.vertices) for pl in o.data.polygons])
 def zrange(o):
  tt=obj_tree(o)
  bot=tt.ray_cast(Vector((p.x,p.y,p.z-1)),Vector((0,0,1)),3)[0]
  top=tt.ray_cast(Vector((p.x,p.y,p.z+2)),Vector((0,0,-1)),3)[0]
  return (bot.z,top.z) if bot is not None and top is not None else None
 housing=exact(v['name'].replace(' lens',' housing'));stem=exact(v['name'].replace(' lens',' hard mount'));lens=exact(v['name'])
 zr=[zrange(os[0]) if len(os)==1 else None for os in [lens,housing,stem]]
 host_names=['bearing deck','roof plate','supported hood']
 hostface=[f for f,n in zip(faces,owners) if any(w in n.lower() for w in host_names)]
 hostown=[n for n in owners if any(w in n.lower() for w in host_names)]
 hosttree=BVHTree.FromPolygons(verts,hostface)
 hp,_,hi,_=hosttree.ray_cast(Vector((p.x,p.y,p.z+.065)),Vector((0,0,1)),1.0)
 margins=None
 if all(zr) and hp is not None:
  l,hh,st=zr
  margins={'lens_housing_overlap':min(l[1],hh[1])-max(l[0],hh[0]),'housing_stem_overlap':min(hh[1],st[1])-max(hh[0],st[0]),'housing_host_gap':hp.z-hh[1],'stem_host_penetration':st[1]-hp.z}
 good=bool(margins and .008<=margins['lens_housing_overlap']<=.065 and .008<=margins['housing_stem_overlap']<=.075 and margins['housing_host_gap']>=.01 and .005<=margins['stem_host_penetration']<=.07)
 report['lights'].append({'marker':list(p),'nearest':nearest.name,'delta_m':round(dist,6),'actual_emission':emission,'actual_dimensions_m':list(nearest.dimensions),'centerline_surfaces':zr,'mount_structure':hostown[hi] if hp is not None else None,'contact_margins':margins,'pass':dist<.075 and actual_emit and min(nearest.dimensions)>0.001 and good})
# Separate actual supporting-structural BVH: exclude furnishings and upper shell from floor contact proof.
support_names=('true bearing deck','top load-bearing roof plate','tank bearing platform','entry structural apron')
sf=[f for f,n in zip(faces,owners) if any(k in n.lower() for k in support_names)]
sn=[n for n in owners if any(k in n.lower() for k in support_names)]
support_tree=BVHTree.FromPolygons(verts,sf)
def bearing(x,y,z):
 a,n,i,d=support_tree.ray_cast(Vector((x,y,z+.085)),Vector((0,0,-1)),.17)
 return (a,sn[i]) if a is not None and abs(a.z-z)<.075 else None
for n,x,y,z in [('roof tank west',-8.3,5.5,10.69),('roof tank east',8.4,-4.7,10.69),('roof shack west post',-9.95,-7.8,10.50),('roof shack east post',10.05,4.0,10.50)]:
 a=bearing(x,y,z);report['mounted_checks'].append({'name':n,'p':[x,y,z],'support':a[1] if a else None,'pass':bool(a)})
# Actual guard barrier rays between accessible lightwell ledges and void, at waist heights.
report['guard_checks']=[]
for k in (1,2,3):
 for x in (-3.2,3.2):
  for y in (-4.5,0.0,4.5):
   z=k*3.42+.48;sgn=-1 if x>0 else 1
   a=hit((x-sgn*.6,y,z),(sgn,0,0),1.2)
   report['guard_checks'].append({'p':[x,y,z],'guard':a[1] if a else None,'pass':bool(a and 'parapet' in a[1].lower())})
 for y in (-5.8,6.1):
  for x in (-2,0,2):
   z=k*3.42+.48;sgn=-1 if y>0 else 1;a=hit((x,y-sgn*.6,z),(0,sgn,0),1.2)
   report['guard_checks'].append({'p':[x,y,z],'guard':a[1] if a else None,'pass':bool(a and 'parapet' in a[1].lower())})
# Individual real kit placement support, not aggregate groups across floors.
allobs=obs['shell']+obs['interior']
report['donor_support']=[]
for key,pspec in m['kit_placements'].items():
 for j,(_,_,z,_) in enumerate(pspec):
  oo=[o for o in allobs if o.name.startswith('Actual '+key+' unit '+str(j)+' ')]
  ps=[o.matrix_world@v.co for o in oo for v in o.data.vertices]
  if not ps:report['donor_support'].append({'group':key,'unit':j,'pass':False,'error':'missing'});continue
  lo=[min(p[k] for p in ps) for k in range(3)];hi=[max(p[k] for p in ps) for k in range(3)]
  probes=[]
  for fx,fy in [(.5,.5),(.2,.2),(.2,.8),(.8,.2),(.8,.8)]:
   x=lo[0]+(hi[0]-lo[0])*fx;y=lo[1]+(hi[1]-lo[1])*fy;a=bearing(x,y,z)
   probes.append({'p':[round(x,4),round(y,4),z],'support':a[1] if a else None})
  report['donor_support'].append({'group':key,'unit':j,'bounds':[lo,hi],'base_delta_m':lo[2]-z,'probes':probes,'pass':abs(lo[2]-z)<.04 and all(t['support'] for t in probes)})
report['stair_guard_checks']=[]
for st in m['stairs']:
 for j in (1,7,13,17):
  x,y,z=st['tread_centers_m'][j]
  for sign in (-1,1):
   a=hit((x,y,z+1.04),(sign,0,0),1.23)
   report['stair_guard_checks'].append({'stair':st['name'],'tread':j+1,'side':sign,'support':a[1] if a else None,'pass':bool(a and 'handrail' in a[1].lower())})
# Additional independent physical transfer corridor: sample true support,
# both safety boundaries and every waist/top guard span; check actual socket anchoring.
report['transfer_protection']=[]
z=3.42
for i in range(24):
 y=-4.88+i*5.43/23
 for yy in (.48,1.04):
  a=hit((3.80,y,z+yy),(1,0,0),.75)
  report['transfer_protection'].append({'p':[3.8,y,z+yy],'side':'east','hit':a[1] if a else None,'pass':bool(a and 'Transfer protection continuous guard' in a[1])})
 a=hit((3.80,y,z+.48),(-1,0,0),.75)
 report['transfer_protection'].append({'p':[3.8,y,z+.48],'side':'west','hit':a[1] if a else None,'pass':bool(a and 'parapet' in a[1].lower())})
 for x in (3.45,3.80,4.15):
  g=bearing(x,y,z);h,name=height((x,y,z))
  report['transfer_protection'].append({'p':[x,y,z],'support':g[1] if g else None,'head':h,'pass':bool(g and h>=2.1)})
for yy in (-4.95,-3.55,-2.14,-.74,.67):
 a=bearing(4.36,yy,z)
 report['transfer_protection'].append({'p':[4.36,yy,z],'anchor_support':a[1] if a else None,'pass':bool(a)})
# Conservative continuous protected volume. Exact polygon clipping against
# solid swept rectangular envelope over the full transfer path, not just
# sampled rays. Rectangular corners conservatively contain the swept capsule.
# Longitudinal corridor envelope expands to x3.44..4.16 to include auxiliary
# protected head probe extremes. Intended deck below avatar is excluded.
H=3.42;pv=m['routes_for_offline_probe']['flight transfer level1']
volumes=[]
for i,(aa,bb) in enumerate(zip(pv,pv[1:])):
 radius=.30
 low=[min(aa[0],bb[0])-radius,min(aa[1],bb[1])-radius,H+.12]
 high=[max(aa[0],bb[0])+radius,max(aa[1],bb[1])+radius,H+2.1]
 volumes.append({'name':'continuous transfer segment '+str(i),'low':low,'high':high})
# The wider protected auxiliary strip is physically between the two guards;
# do not invent a widened turning capsule beyond the guarded straight section.
volumes.append({'name':'continuous full protected straight gallery','low':[3.44,-4.95,H+.12],'high':[4.16,.67,H+2.1]})
def clip_poly(poly,axis,lim,ge):
 if not poly:return []
 out=[];prev=poly[-1];pin=(prev[axis]>=lim) if ge else (prev[axis]<=lim)
 for cur in poly:
  cin=(cur[axis]>=lim) if ge else (cur[axis]<=lim)
  if cin!=pin:
   d=cur[axis]-prev[axis]
   if abs(d)>1e-14:out.append(prev.lerp(cur,(lim-prev[axis])/d))
  if cin:out.append(cur)
  prev=cur;pin=cin
 return out
def overlap_poly(poly,lo,hi):
 for j in range(3):
  if max(x[j] for x in poly)<lo[j] or min(x[j] for x in poly)>hi[j]:return False
 for j in range(3):
  poly=clip_poly(poly,j,lo[j],True);poly=clip_poly(poly,j,hi[j],False)
  if not poly:return False
 return bool(poly)
blockers=[]
for box in volumes:
 hitobjects={}
 for face,name in zip(faces,owners):
  poly=[verts[i] for i in face]
  if overlap_poly(poly,box['low'],box['high']):hitobjects[name]=hitobjects.get(name,0)+1
 blockers.append({'volume':box,'actual_intersecting_faces_by_object':hitobjects,'pass':not hitobjects})
# Additional measured whole vine/root and connectivity: lower leaf or stem cannot
# graze any protected segment; all original 15 stem joints remain physically joined.
spec=m['vine_clearance_r5'];allnames={o.name:o for o in allobs}
ret=[allnames.get(k) for k in spec['retained_stems']+spec['retained_leaves']]
assert all(ret) and len(ret)==44
vine_hits=[]
for o in ret:
 ps=[o.matrix_world@v.co for v in o.data.vertices]
 for box in volumes:
  if any(overlap_poly([ps[i] for i in p.vertices],box['low'],box['high']) for p in o.data.polygons):vine_hits.append([o.name,box['name']])
# Original root point lies on/top of same structural roof bearing at unchanged x/y.
root=spec['root_m'];ra=bearing(root[0],root[1],3*H+.24)
# Source stem segments share endpoints; actual world bounds must contain their actual
# intended connection to within 0.025 m after beveled corners.
stem_rows=[]
for j,n in enumerate(spec['retained_stems']):
 o=allnames[n];vs=[o.matrix_world@v.co for v in o.data.vertices];lo=[min(v[k] for v in vs) for k in range(3)];hi=[max(v[k] for v in vs) for k in range(3)]
 seg=spec['centerline_segments'][j]
 ok=all(lo[k]-.025<=p[k]<=hi[k]+.025 for p in seg for k in range(3))
 stem_rows.append({'object':n,'endpoint_bounds_pass':ok})
report['continuous_transfer_volume']=blockers
report['vine_full_volume']={'root':root,'root_bearing':ra[1] if ra else None,'actual_retained_count':len(ret),'pruned_count':spec['pruned_count'],'vine_volume_hits':vine_hits,'stem_rows':stem_rows,'pass':bool(ra and not vine_hits and all(x['endpoint_bounds_pass'] for x in stem_rows))}
# Fresh exact physical clothesline terminal seating and actual cloth connection.
def actual_named(n):
 oo=[o for o in allobs if o.name==n]
 assert len(oo)==1,(n,len(oo))
 return oo[0]
def single_tree(o):
 vs=[o.matrix_world@v.co for v in o.data.vertices]
 return BVHTree.FromPolygons(vs,[list(p.vertices) for p in o.data.polygons]),vs
parapets=[o for o in allobs if o.name.startswith('Lightwell continuous low concrete parapet')]
pf=[];pv=[]
for ob in parapets:
 off=len(pv);pv.extend(ob.matrix_world@v.co for v in ob.data.vertices);pf.extend(tuple(off+i for i in p.vertices) for p in ob.data.polygons)
p_tree=BVHTree.FromPolygons(pv,pf)
def interval(tree,p,axis):
 vec=Vector((1,0,0)) if axis==0 else Vector((0,0,1))
 lo=tree.ray_cast(p-vec*.15,vec,.30)[0];hi=tree.ray_cast(p+vec*.15,-vec,.30)[0]
 return [lo[axis],hi[axis]] if lo is not None and hi is not None else None
def shared(tree1,tree2,point,axis):
 aa=interval(tree1,point,axis);bb=interval(tree2,point,axis)
 overlap=min(aa[1],bb[1])-max(aa[0],bb[0]) if aa and bb else None
 return {'interval_a':aa,'interval_b':bb,'overlap_m':overlap,'pass':bool(overlap is not None and overlap>.004)}
line_checks=[]
for spec in m['seated_clotheslines_r6']:
 line=actual_named(spec['line']);lt,lvs=single_tree(line);rows=[];clothrows=[]
 for i,anchor in enumerate(spec['endpoints']):
  po=actual_named(anchor['post']);term=actual_named(anchor['terminal']);pt,ppts=single_tree(po);tt,tpts=single_tree(term)
  pc=Vector(anchor['parapet_contact_m']);ep=Vector(anchor['endpoint'])
  # Sample 8mm along the real first/last cable segment, inside terminal and post.
  neighbor=Vector(spec['centerline'][1 if i==0 else -2]);cp=ep+(neighbor-ep).normalized()*.008
  root=shared(p_tree,pt,pc,0);terminal=shared(pt,tt,ep,0);line_terminal=shared(lt,tt,cp,2)
  rows.append({'side':anchor['side'],'parapet_post':root,'post_terminal':terminal,'actual_cable_terminal':line_terminal,'pass':all(x['pass'] for x in (root,terminal,line_terminal))})
 for cs in spec['cloths']:
  cloth=actual_named(cs['cloth']);ct,verts0=single_tree(cloth);cr=[]
  for p0 in cs['top_points']:
   p0=Vector(p0);a,n,i,dist=lt.find_nearest(p0);cr.append({'p':list(p0),'actual_cable_surface_distance':dist,'pass':bool(a is not None and dist<=.018)})
  for clip in cs['clips']:
   co=actual_named(clip['name']);clt,_=single_tree(co);cp=Vector(clip['point_m']);cable_clip=shared(lt,clt,cp,2)
   # actual cloth surface point in reach of clip, independently from source top points.
   v,n,i,dist=ct.find_nearest(cp);cloth_clip=bool(v is not None and dist<=.035 and clt.find_nearest(v)[3]<=.028)
   cr.append({'clip':co.name,'actual_cable_clip':cable_clip,'actual_cloth_distance':dist,'actual_cloth_clip':cloth_clip,'pass':bool(cable_clip['pass'] and cloth_clip)})
  clothrows.append({'cloth':cloth.name,'checks':cr,'pass':all(x['pass'] for x in cr)})
 line_checks.append({'line':line.name,'actual_cable_max_x':max(v.x for v in lvs),'seated_endpoints':rows,'cloths':clothrows,'pass':bool(max(v.x for v in lvs)<=3.20 and all(x['pass'] for x in rows+clothrows))})
report['physical_clothesline_contacts']=line_checks
source_receipt=json.loads((D/'BOUND_TEXTURES.json').read_text())
receipt_files={r['file']:r for r in source_receipt['map_references']}
for row in report['texture_bindings']:
 rec=receipt_files.get(row['image'])
 if not rec or hashlib.sha256((D/row['image']).read_bytes()).hexdigest()!=rec['sha256']:bad_tex.append(['missing or mismatched independently copied provenance',row])
report['texture_source_receipt_verified']=not bad_tex
report['structural_closed_solids']=closure;report['structural_boundary_failures']=[v for v in closure if v['open_edges'] or v['nonmanifold_edges']];report['geo_zero_count']=len(bad_geo);report['uv_zero_count']=len(bad_uv);report['missing_uv_meshes']=bad_missing_uv
report['geo_zero_examples']=bad_geo[:35];report['uv_zero_examples']=bad_uv[:35];report['bad_textures']=bad_tex
report['distinct_bound_maps']=sorted({r['image'] for r in report['texture_bindings']})
bounds_ok=all(all(-24.001<=v<=24.001 for v in [r['world_bounds'][0][0],r['world_bounds'][1][0]]) and all(-36.001<=v<=36.001 for v in [r['world_bounds'][0][1],r['world_bounds'][1][1]]) and r['world_bounds'][0][2]>=-.301 and r['world_bounds'][1][2]<=15.0 and 0<r['max_triangles']<17000 for r in report['mesh'].values()) and m['occupied_floors']==3 and not m['basement_draw']['authored']
report['pass']=bool(bounds_ok and not report['structural_boundary_failures'] and not bad_geo and not bad_uv and not bad_missing_uv and not bad_tex and len(report['distinct_bound_maps'])==24 and sum(r['triangles'] for r in report['mesh'].values())<=500000 and all(t['pass'] for t in report['transfer_protection']) and all(t['pass'] for t in report['continuous_transfer_volume']) and report['vine_full_volume']['pass'] and all(t['pass'] for t in report['physical_clothesline_contacts']) and all(not r['failures'] for r in report['routes'].values()) and all(t['pass'] for k in ['treads','doors','stash','lights','mounted_checks','donor_support','guard_checks','stair_guard_checks'] for t in report[k]))
(D/'QA_INDEPENDENT.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print('MERIDIAN R6',json.dumps({'mesh':report['mesh'],'route_failures':{k:len(v['failures']) for k,v in report['routes'].items()},'tread_probes':len(report['treads']),'tread_failures':sum(not t['pass'] for t in report['treads']),'doors':report['doors'],'stash':report['stash'],'lights':report['lights'],'mounted':report['mounted_checks'],'donor_support':[(v['group'],v['pass']) for v in report['donor_support']],'structural_solids_checked':len(closure),'structural_boundary_failures':report['structural_boundary_failures'],'geo0':len(bad_geo),'uv0':len(bad_uv),'missing_uv':bad_missing_uv[:12],'bad_tex':len(bad_tex),'bound_maps':len(report['distinct_bound_maps']),'complete_pass':report['pass']}),flush=True)
if not report['pass']:raise RuntimeError('Independent exact Meridian R6 gate failed; preserve raw QA receipt')
