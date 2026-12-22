"""Rowhouse R7 independent fresh FBX QA; no author scripts, no native reuse."""
import bpy as b, json, math, hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
m=json.loads((D/'manifest.json').read_text(encoding='utf8'))
b.ops.wm.read_factory_settings(use_empty=True)
obs={}; report={'mesh':{},'routes':{},'treads':[],'doors':[],'stash':[],'lights':[],'mounted_checks':[],'texture_bindings':[]}
verts=[];faces=[];owners=[];bad_geo=[];bad_uv=[];bad_missing_uv=[];bad_tex=[];closure=[]
for role in ['shell','interior']:
 f=D/('rowhouse_'+role+'.fbx');prev=set(b.context.scene.objects)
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
  if any(k in o.name.lower() for k in ['supported floor plate','recessed street-facing enclosure','balcony structural knee','blind neighboring party wall','rear tenement retaining wall','private room partition','structural roof slab','real tread','two load-bearing stringers','roof annex structural post']):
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
    a=hit((x+off,y-.49*sgn,z+zz),(0,sgn,0),.98)
    if a:fails.append([off,zz,sgn,a[1]])
  if not ground((x+off,y,z),.1):fails.append(['no support',off])
 report['doors'].append({'name':d['name'],'clear_m':d['clear_m'],'failures':fails,'pass':not fails and h>=2.1})
for v in m['chest_slots']:
 p=v['position_m'];g=ground(p,.12);h,name=height((p[0],p[1],g[0].z)) if g else (0,None)
 report['stash'].append({'room':v['room'],'p':p,'support':g[1] if g else None,'head_m':h,'pass':bool(g and h>=2.1)})
lights=[o for o in obs['shell']+obs['interior'] if 'diffuser' in o.name.lower() or 'glow' in o.name.lower() or 'diffuse lens' in o.name.lower()]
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
 report['lights'].append({'marker':list(p),'nearest':nearest.name,'delta_m':round(dist,6),'materials':[sl.material.name for sl in nearest.material_slots if sl.material],'actual_dimensions_m':list(nearest.dimensions),'actual_emission':emission,'pass':dist<.075 and actual_emit and min(nearest.dimensions)>0.001})
for n,x,y,z in [('grounded east pole',3.76,-9.62,0),('grounded west pole',-3.76,-9.62,0),('roof annex east post',2.84,-4.70,7.24),('roof annex west post',.64,-1.96,7.24)]:
 # Ray from directly underneath support interface, not inside the overlaid post.
 a=hit((x,y,z+.025),(0,0,-1),.15)
 report['mounted_checks'].append({'name':n,'p':[x,y,z],'support':a[1] if a else None,'pass':bool(a)})
report['structural_closed_solids']=closure;report['structural_boundary_failures']=[v for v in closure if v['open_edges'] or v['nonmanifold_edges']];report['geo_zero_count']=len(bad_geo);report['uv_zero_count']=len(bad_uv);report['missing_uv_meshes']=bad_missing_uv
report['geo_zero_examples']=bad_geo[:35];report['uv_zero_examples']=bad_uv[:35];report['bad_textures']=bad_tex
report['distinct_bound_maps']=sorted({r['image'] for r in report['texture_bindings']})
bounds_ok=all(all(-12.001<=v<=12.001 for v in [r['world_bounds'][0][0],r['world_bounds'][0][1],r['world_bounds'][1][0],r['world_bounds'][1][1]]) and 0<r['max_triangles']<17000 for r in report['mesh'].values())
report['pass']=bool(bounds_ok and not report['structural_boundary_failures'] and not bad_geo and not bad_uv and not bad_missing_uv and not bad_tex and report['distinct_bound_maps'] and all(not r['failures'] for r in report['routes'].values()) and all(t['pass'] for k in ['treads','doors','stash','lights','mounted_checks'] for t in report[k]))
(D/'QA_INDEPENDENT.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print('ROW R7',json.dumps({'mesh':report['mesh'],'route_failures':{k:len(v['failures']) for k,v in report['routes'].items()},'tread_probes':len(report['treads']),'tread_failures':sum(not t['pass'] for t in report['treads']),'doors':report['doors'],'stash':report['stash'],'lights':report['lights'],'mounted':report['mounted_checks'],'structural_solids_checked':len(closure),'structural_boundary_failures':report['structural_boundary_failures'],'geo0':len(bad_geo),'uv0':len(bad_uv),'missing_uv':bad_missing_uv[:12],'bad_tex':len(bad_tex),'bound_maps':len(report['distinct_bound_maps']),'complete_pass':report['pass']}),flush=True)
if not report['pass']:raise RuntimeError('Independent exact R7 gate failed; preserve raw QA receipt')
