
import bpy as b,json,math,hashlib,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent;m=json.loads((p/'manifest.json').read_text())
b.ops.wm.read_factory_settings(use_empty=True)
obs={};results={};bad_geometry=[];bad_uv=[];bound={};required_maps=set()
for role in ('shell','interior'):
 f=p/('apartment_tower_'+role+'.fbx');old=set(b.context.scene.objects)
 b.ops.import_scene.fbx(filepath=str(f));b.context.view_layer.update()
 oo=[o for o in set(b.context.scene.objects)-old if o.type=='MESH'];assert oo
 obs[role]=oo
 ps=[o.matrix_world@v.co for o in oo for v in o.data.vertices]
 for o in oo:
  me=o.data;me.calc_loop_triangles();uv=me.uv_layers.active
  for tr in me.loop_triangles:
   if tr.area<=1e-10:bad_geometry.append([o.name,tr.index])
   if uv is None:bad_uv.append([o.name,tr.index,'NO UV']);continue
   x,y,z=[uv.data[n].uv for n in tr.loops]
   if abs((y-x).cross(z-x))<=1e-11:bad_uv.append([o.name,tr.index])
  for mat in o.data.materials:
   if not mat or mat.name in bound:continue
   entries={}
   if mat.node_tree:
    for no in mat.node_tree.nodes:
     if no.type=='TEX_IMAGE' and no.image:
      fn=Path(no.image.filepath.replace(chr(92),'/')).name;target=p/fn
      entries[fn]={'exists':target.is_file(),'dimensions':list(no.image.size),'colorspace':no.image.colorspace_settings.name}
   bound[mat.name]=entries
 results[role]={'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'meshes':len(oo),'max_triangles':max(len(o.data.loop_triangles) for o in oo),'total_triangles':sum(len(o.data.loop_triangles) for o in oo),'bounds':[[round(fn(v[i] for v in ps),5) for i in range(3)] for fn in [min,max]],'brick_materials':sorted({ma.name for o in oo for ma in o.data.materials if ma and 'brick' in ma.name.lower()})}
vs=[];fs=[];ns=[]
for o in obs['shell']+obs['interior']:
 j=len(vs);vs.extend(o.matrix_world@v.co for v in o.data.vertices)
 for f in o.data.polygons:fs.append([j+x for x in f.vertices]);ns.append(o.name)
t=BVHTree.FromPolygons(vs,fs)
def hit(p,q,dist):
 a,n,i,d=t.ray_cast(Vector(p),Vector(q),dist);return (a,ns[i],d) if a is not None else None
def floor(p,slop=.08):
 x,y,z=p;h=hit((x,y,z+slop),(0,0,-1),slop*2)
 return h if h and abs(h[0].z-z)<=slop else None
def head(p):
 x,y,z=p;h=hit((x,y,z+.045),(0,0,1),2.055)
 return (h[1],round(h[2]+.045,4)) if h else None
records={};fails=[]
def route(name,path):
 missing=[];blocks=[];probes=0
 for a,c in zip(path,path[1:]):
  a,c=Vector(a),Vector(c);d=c-a;dist=d.length
  if dist<1e-6:continue
  perp=Vector((-d.y,d.x,0)).normalized();N=max(1,math.ceil(dist/.16))
  for k in range(N+1):
   pp=a.lerp(c,k/N)
   for off in [-.17,0,.17]:
    pos=pp+perp*off;probes+=1;fl=floor(pos,.09)
    if not fl:missing.append([round(v,3) for v in pos]);continue
    h=head((pos.x,pos.y,fl[0].z))
    if h:blocks.append([[round(v,3) for v in pos],h])
  for off in [-.17,0,.17]:
   for height in [.28,1.05,2.10]:
    start=a+perp*off+Vector((0,0,height));rh=hit(start,d.normalized(),max(0,dist-.01))
    if rh:blocks.append(['sweep',round(height,3),rh[1],round(rh[2],3)])
 records[name]={'probes':probes,'missing_floor':missing,'head_or_sweep':blocks}
 if missing or blocks:fails.append(name)
H=3.54
routes={'arrival':[(-.5,-15.76,0),(-.5,-14.55,0),(0,-14.05,0),(0,-12.305,0)]}
for k in range(6):
 z=k*H
 routes[f'corridor_{k}']=[(0,-14.05,z),(0,-12.305,z),(0,-4.1,z),(0,7.04,z),(0,12.0,z)]
 for sign in [-1,1]:
  for ii,y in enumerate([-4.1,7.04]):
   routes[f'flat_{k}_{sign}_{ii}']=[(0,y,z),(sign*2.1,y,z),(sign*4.5,y,z)]
 routes[f'stair_link_{k}_lower']=[(0,-12.305,z),(2.59,-12.305,z),(2.59,-11.21,z)]
 if k>0:routes[f'stair_link_{k}_upper']=[(4.36,-11.21,z),(4.36,-12.305,z),(0,-12.305,z)]
 zz=z+H*.5;routes[f'switchback_{k}']=[(2.59,-7.39,zz),(4.36,-7.39,zz)]
routes['roof_egress']=[(4.36,-11.21,6*H),(4.36,-12.30,6*H),(4.36,-13.3,6*H),(1.0,-13.3,6*H)]
for name,path in routes.items():route(name+'_out',path);route(name+'_back',path[::-1])
steps=[]
for k in range(6):
 z=k*H
 for j in range(10):
  for sign,x,y,zz in [('A',2.59,-10.86+j*.34,z+(j+1)*H/20),('B',4.36,-7.80-j*.34,z+H*.5+(j+1)*H/20)]:
   for ox in [-.31,0,.31]:
    for oy in [-.11,0,.11]:
     pp=(x+ox,y+oy,zz);fl=floor(pp,.04);hd=head((pp[0],pp[1],fl[0].z)) if fl else None
     if not fl or hd:steps.append([k,j,sign,pp,'floor' if not fl else hd])
doors=[]
for e in m['doors']:
 x,y,z=e['center_m'];dx,dy=(0,1) if 'Street' in e['name'] else (1,0)
 for h in [.3,1.,2.1]:
  qq=hit((x-.45*dx,y-.45*dy,z+h),(dx,dy,0),.9)
  if qq:doors.append([e['name'],[x,y,z],h,qq[1]])
 if e['clear_m'][1]<2.1:doors.append(['short',e])
chests=[]
for e in m['chest_slots']:
 x,y,z=e['position_m'];h=floor((x,y,z),.06)
 if not h:chests.append(e)
lights=[]
for e in m['lights']:
 n=e['name'];o=next((o for o in obs['shell']+obs['interior'] if o.name==n),None)
 if not o:lights.append([n,'missing']);continue
 ps=[o.matrix_world@v.co for v in o.data.vertices];mid=[(min(v[i] for v in ps)+max(v[i] for v in ps))/2 for i in range(3)]
 if (Vector(mid)-Vector(e['position_m'])).length>.065:lights.append([n,'position',mid])
missing_maps=[]
for stem in ['mossy_concrete','corroded_steel_plate','futuristic_composite','ribbed_precast','water_stained_plaster']:
 for channel in ['albedo','normal_gl','roughness']:
  fn=stem+'_'+channel+'.png';row=next((e[fn] for e in bound.values() if fn in e),None)
  if not row or not row['exists'] or min(row['dimensions'])<2048:missing_maps.append(fn)
for asset in ['sofa_02','trashbag','dining_table','wooden_bookshelf_worn','electric_stove']:
 for channel in ['diff','nor_gl','roughness','metalness']:
  row=next((v for e in bound.values() for fn,v in e.items() if asset in fn and channel in fn),None)
  if not row or not row['exists'] or min(row['dimensions'])<1024:missing_maps.append(asset+' donor '+channel)
for stem in ['corroded_steel_plate','futuristic_composite']:
 fn=stem+'_metalness.png';row=next((e[fn] for e in bound.values() if fn in e),None)
 if not row or not row['exists'] or min(row['dimensions'])<2048:missing_maps.append(fn)
for role,v in results.items():
 if v['max_triangles']>17000 or v['brick_materials'] or v['bounds'][0][0]<-12.01 or v['bounds'][1][0]>12.01 or v['bounds'][0][1]<-24.01 or v['bounds'][1][1]>24.01:fails.append(role+' bounds/material/budget')
r={'mesh':results,'uv_degenerate_count':len(bad_uv),'uv_first':bad_uv[:75],'geometry_degenerate_count':len(bad_geometry),'geometry_first':bad_geometry[:75],'routes':records,'route_fails':fails,'tread_probes':1080,'tread_fail':steps,'door_count':len(m['doors']),'door_fail':doors,'cache_count':len(m['chest_slots']),'cache_fail':chests,'light_count':len(m['lights']),'light_fail':lights,'bindings':bound,'missing_core_or_donor_maps':missing_maps,'grade':'PASS' if not (bad_geometry or bad_uv or fails or steps or doors or chests or lights or missing_maps) else 'FAIL'}
(p/'QA_INDEPENDENT.json').write_text(json.dumps(r,indent=2))
print('INDEPENDENT',r['grade'],'mesh',results,'geometry_bad',len(bad_geometry),'uv_bad',len(bad_uv),'route_fails',fails,'tread_fail',len(steps),'door_fail',len(doors),'cache_fail',len(chests),'light_fail',len(lights),'missing_maps',missing_maps)
if r['grade']!='PASS':sys.exit(2)
