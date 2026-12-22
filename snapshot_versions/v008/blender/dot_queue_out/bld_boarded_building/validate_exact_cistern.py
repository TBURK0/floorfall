"""Independent fresh exact FBX verification; no authored object data reused."""
import bpy as b,json,math,hashlib,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;m=json.loads((P/'manifest.json').read_text())
b.ops.wm.read_factory_settings(use_empty=True)
obs={};result={};geo=[];uvbad=[];bindings={};fail=[]
for role in ('shell','interior'):
 f=P/f'cistern_court_{role}.fbx';old=set(b.context.scene.objects);b.ops.import_scene.fbx(filepath=str(f));b.context.view_layer.update()
 oo=[o for o in set(b.context.scene.objects)-old if o.type=='MESH'];obs[role]=oo;assert oo
 vs=[o.matrix_world@v.co for o in oo for v in o.data.vertices]
 for o in oo:
  me=o.data;me.calc_loop_triangles();uv=me.uv_layers.active
  for tr in me.loop_triangles:
   if tr.area<=1e-10:geo.append([o.name,tr.index])
   if uv is None:uvbad.append([o.name,tr.index,'NO UV']);continue
   x,y,z=[uv.data[n].uv for n in tr.loops]
   if abs((y-x).cross(z-x))<=1e-11:uvbad.append([o.name,tr.index])
  for ma in me.materials:
   if not ma or ma.name in bindings:continue
   es={}
   if ma.node_tree:
    for n in ma.node_tree.nodes:
     if n.type=='TEX_IMAGE' and n.image:
      fn=Path(n.image.filepath.replace(chr(92),'/')).name;es[fn]={'exists':(P/fn).is_file(),'dimensions':list(n.image.size),'colorspace':n.image.colorspace_settings.name}
   bindings[ma.name]=es
 result[role]={'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'meshes':len(oo),'triangles':sum(len(o.data.loop_triangles) for o in oo),'max_triangles':max(len(o.data.loop_triangles) for o in oo),'bounds':[[round(fn(v[i] for v in vs),5) for i in range(3)] for fn in (min,max)]}
 r=result[role]
 if r['max_triangles']>=17000 or any(abs(r['bounds'][j][i])>12.01 for j in (0,1) for i in (0,1)):fail.append(role+' budget/plot')
 if any('brick' in ma.name.lower() for o in oo for ma in o.data.materials if ma):fail.append(role+' brick')
allobs=obs['shell']+obs['interior'];vv=[];ff=[];nn=[]
for o in allobs:
 k=len(vv);vv.extend(o.matrix_world@v.co for v in o.data.vertices)
 for f in o.data.polygons:ff.append([k+i for i in f.vertices]);nn.append(o.name)
tree=BVHTree.FromPolygons(vv,ff)
def hit(p,q,di):
 a,n,i,d=tree.ray_cast(Vector(p),Vector(q),di);return (a,nn[i],d) if a is not None else None
def floor(p,slop=.065):
 x,y,z=p;h=hit((x,y,z+slop),(0,0,-1),slop*2)
 return h if h and abs(h[0].z-z)<=slop else None
def head(x,y,z):
 h=hit((x,y,z+.045),(0,0,1),4.7);return (h[2]+.045,h[1]) if h else (4.745,'unbounded')
records={}
def route(n,path,stairs=False):
 bad=[];supported=0;sweeps=0;minhead=9.
 for a,c in zip(path,path[1:]):
  a,c=Vector(a),Vector(c);d=c-a;dist=d.length
  if dist<1e-6:continue
  perp=Vector((-d.y,d.x,0)).normalized()
  N=1 if stairs else max(1,math.ceil(dist/.13))
  for k in range(N+1):
   p=a.lerp(c,k/N)
   for off in (-.21,0,.21):
    v=p+perp*off;f=floor(v,.065)
    if not f:bad.append(['floor',list(v)]);continue
    supported+=1;h,which=head(v.x,v.y,f[0].z);minhead=min(minhead,h)
    if h<2.10:bad.append(['head',list(v),h,which])
  for off in (-.21,0,.21):
   for height in (.30,1.05,2.10):
    sweeps+=1;origin=a+perp*off+Vector((0,0,height));r=hit(origin,d.normalized(),max(0,dist-.012))
    if r:bad.append(['sweep',n,height,r[1],r[2]])
 records[n]={'support_head_probes':supported,'sweep_rays':sweeps,'min_head_m':minhead,'failures':bad}
 if bad:fail.append(n)
for n,p in m['walking_paths'].items():
 route(n+'_out',p,n.startswith('flight_'));route(n+'_back',p[::-1],n.startswith('flight_'))
treads=[];treadfails=[];ptcount=0
for i,p in enumerate(m['tread_samples']):
 x,y,z=p
 for ox in (-.30,0,.30):
  for oy in (-.085,0,.085):
   ptcount+=1;h=floor((x+ox,y+oy,z),.029)
   if not h:treadfails.append([i,ox,oy,'support']);continue
   clearance,who=head(x+ox,y+oy,h[0].z)
   if clearance<2.10:treadfails.append([i,ox,oy,'head',clearance,who])
df=[]
for e in m['doors']:
 x,y,z=e['xyz'];dx,dy=(0,1) if e['name']=='StreetThreshold' else (1,0)
 if e['height']<2.1:df.append([e['name'],'short nominal'])
 for off in (-.28,0,.28):
  for h in (.3,1.05,2.10):
   r=hit((x+dy*off-dx*.52,y-dx*off-dy*.52,z+h),(dx,dy,0),1.04)
   if r:df.append([e['name'],'portal',off,h,r[1]])
cf=[]
for e in m['chest_slots']:
 if not floor(e['xyz'],.045):cf.append(e)
lf=[]
for e in m['lights']:
 n=e['mesh'];o=next((o for o in allobs if o.name==n or o.name.startswith(n+'.')),None)
 if not o:lf.append([n,'missing']);continue
 vs=[o.matrix_world@v.co for v in o.data.vertices];mid=Vector([(min(v[i] for v in vs)+max(v[i] for v in vs))/2 for i in range(3)])
 if (mid-Vector(e['xyz'])).length>.065:lf.append([n,'position',list(mid)])
 emit=False
 for mat in o.data.materials:
  if mat and mat.node_tree:
   pr=next((q for q in mat.node_tree.nodes if q.type=='BSDF_PRINCIPLED'),None)
   if pr and pr.inputs['Emission Strength'].default_value>0:emit=True
 if not emit:lf.append([n,'emitter missing'])
 housings=[o for o in allobs if o.name.startswith('Housing_'+n)]
 if not housings:lf.append([n,'housing missing'])
 else:
  lbs=[]
  for ob in housings:lbs.extend(ob.matrix_world@v.co for v in ob.data.vertices)
  if not (min(v.z for v in lbs)-.065<=e['xyz'][2]<=max(v.z for v in lbs)+.065):lf.append([n,'housing not aligned'])
 # Actual fixed bracket reaches physical ceiling; check hit overhead near housing.
 # Roof-side practical below canopy; inner lamps below slabs.
 q=hit((e['xyz'][0],e['xyz'][1],e['xyz'][2]+.12),(0,0,1),.70)
 if not q:lf.append([n,'no physical support overhead'])
required=[row['file'] for row in m['images'] if not row['file'].startswith('asphalt02_original_')]
missing=[]
for fn in required:
 rows=[v[fn] for v in bindings.values() if fn in v]
 if not rows or not any(r['exists'] and r['dimensions']==[2048,2048] for r in rows):missing.append(fn)
donor_names=sorted(o.name for o in allobs if 'CC0_' in o.name)
if not any('Bedroll_Bunk' in n for n in donor_names) or not any('Supply_Crates' in n for n in donor_names) or not any('Junk_Bags' in n for n in donor_names):fail.append('Missing retained original CC0 donor geometry')
r={'mesh':result,'geo_degenerate_count':len(geo),'geo_first':geo[:100],'uv_degenerate_count':len(uvbad),'uv_first':uvbad[:100],'route_records':records,'route_fails':fail,'tread_count':len(m['tread_samples']),'tread_probes':ptcount,'tread_fails':treadfails,'door_count':len(m['doors']),'door_fails':df,'cache_count':len(m['chest_slots']),'cache_fails':cf,'light_count':len(m['lights']),'light_fails':lf,'bound_maps':bindings,'required_asset_maps':required,'missing_maps':missing,'donor_mesh_names':donor_names,'grade':'PASS' if not (geo or uvbad or fail or treadfails or df or cf or lf or missing) else 'FAIL'}
(P/'QA_INDEPENDENT.json').write_text(json.dumps(r,indent=2))
print('INDEPENDENT EXACT',r['grade'],result,'geo',len(geo),'uv',len(uvbad),'routes',fail,'treads',len(treadfails),'doors',df,'cache',cf,'lights',lf,'missing',missing,'donor',len(donor_names))
if r['grade']!='PASS':sys.exit(2)

