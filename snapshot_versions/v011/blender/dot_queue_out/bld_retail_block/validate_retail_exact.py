
import bpy as b,json,math,hashlib,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent;m=json.loads((p/'manifest.json').read_text())
b.ops.wm.read_factory_settings(use_empty=True)
obs={};results={};bad_geometry=[];bad_uv=[];bound={}
for role in ('shell','interior'):
 f=p/('retail_block_'+role+'.fbx');old=set(b.context.scene.objects)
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
      entries[fn]={'exists':target.is_file(),'dimensions':list(no.image.size),'colorspace':no.image.colorspace_settings.name,'sha256':hashlib.sha256(target.read_bytes()).hexdigest() if target.is_file() else None}
   bound[mat.name]=entries
 results[role]={'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'meshes':len(oo),'max_triangles':max(len(o.data.loop_triangles) for o in oo),'total_triangles':sum(len(o.data.loop_triangles) for o in oo),'bounds':[[round(fn(v[i] for v in ps),5) for i in range(3)] for fn in [min,max]],'brick_materials':sorted({ma.name for o in oo for ma in o.data.materials if ma and 'brick' in ma.name.lower()})}
allobs=obs['shell']+obs['interior'];objects={o.name:o for o in allobs}
def tree(oo):
 vs=[];fs=[];ns=[]
 for o in oo:
  j=len(vs);vs.extend(o.matrix_world@v.co for v in o.data.vertices)
  for f in o.data.polygons:fs.append([j+x for x in f.vertices]);ns.append(o.name)
 return BVHTree.FromPolygons(vs,fs),ns
bt=tree(allobs);supportbt=tree([o for o in allobs if not o.name.startswith('CC0_')])
def hit(p,q,dist,bvh=bt):
 t,ns=bvh;a,n,i,d=t.ray_cast(Vector(p),Vector(q),dist);return (a,ns[i],d) if a is not None else None
def floor(p,slop=.08,bvh=bt):
 x,y,z=p;h=hit((x,y,z+slop),(0,0,-1),slop*2,bvh)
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
    hd=head((pos.x,pos.y,fl[0].z))
    if hd:blocks.append([[round(v,3) for v in pos],hd])
  for off in [-.17,0,.17]:
   for height in [.28,1.05,2.1]:
    start=a+perp*off+Vector((0,0,height));rh=hit(start,d.normalized(),max(0,dist-.01))
    if rh:blocks.append(['sweep',round(height,3),rh[1],round(rh[2],3)])
 records[name]={'probes':probes,'missing_floor':missing,'head_or_sweep':blocks}
 if missing or blocks:fails.append(name)
H=3.60;routes={}
# External threshold probe begins physically beyond door plane. No review asphalt counted as support.
for e in m['doors']:
 if e['name']=='Street retail portal':
  x,y,z=e['center_m'];routes['street_entry_'+str(x)]=[(x,y-.38,z),(x,y+.42,z),(x,-6.35,z)]
for k in range(3):
 z=k*H;left=-17.45 if k<2 else -10.45
 routes[f'crosshall_{k}']=[(left,-6.35,z),(0,-6.35,z),(13.39,-6.35,z),(15.16,-6.35,z)]
 centers=[-13.4,-5.2,3.5,10.15] if k<2 else [-7.6,-.2,6.8,11.5]
 for j,c in enumerate(centers):
  routes[f'sales_{k}_{j}']=[(c,-6.35,z),(c,-3.2,z),(c,.8,z),(c,2.75,z)]
  if j<3:routes[f'stock_{k}_{j}']=[(c,2.75,z),(c,4.25,z),(c,6.1,z),(c,7.6,z)]
 if k<2:
  routes[f'stair_link_lower_{k}']=[(13.39,-6.35,z),(13.39,-6.05,z)]
  zz=z+H*.5;routes[f'switchback_{k}']=[(13.39,-2.18,zz),(15.16,-2.18,zz)]
 if k>0:routes[f'stair_link_upper_{k}']=[(15.16,-6.05,z),(15.16,-6.35,z),(13.39,-6.35,z)]
for name,path in routes.items():route(name+'_out',path);route(name+'_back',path[::-1])
steps=[]
for k in range(2):
 z=k*H
 for j in range(10):
  for sign,x,y,zz in [('A',13.39,-5.54+j*.34,z+(j+1)*H/20),('B',15.16,-2.62-j*.34,z+H*.5+(j+1)*H/20)]:
   for ox in [-.28,0,.28]:
    for oy in [-.11,0,.11]:
     pp=(x+ox,y+oy,zz);fl=floor(pp,.04);hd=head((pp[0],pp[1],fl[0].z)) if fl else None
     if not fl or hd:steps.append([k,j,sign,pp,'floor' if not fl else hd])
# Verify physical door clear openings in all elevations at stated heights, not just nominal manifest.
doors=[]
for e in m['doors']:
 x,y,z=e['center_m'];wid,ht=e['clear_m']
 for ox in [-min(.40,wid*.25),0,min(.40,wid*.25)]:
  for zz in [.30,1.1,2.1]:
   q=hit((x+ox,y-.43,z+zz),(0,1,0),.86)
   if q:doors.append([e['name'],[x+ox,y,z],zz,q[1]])
 if ht<2.1:doors.append(['short',e])
chests=[]
for e in m['chest_slots']:
 x,y,z=e['position_m'];fl=floor((x,y,z),.06)
 if not fl:chests.append(e)
lights=[]
for e in m['lights']:
 n=e['name'];o=objects.get(n)
 if not o:lights.append([n,'missing']);continue
 ps=[o.matrix_world@v.co for v in o.data.vertices];mid=[(min(v[i] for v in ps)+max(v[i] for v in ps))/2 for i in range(3)]
 if (Vector(mid)-Vector(e['position_m'])).length>.065:lights.append([n,'position',mid])
# Actual donor group dimensions and multiple external-support rays, excluding ALL donor self hits.
donor_fail=[];donor_rows=[]
for d in m['donor_instances']:
 oo=[objects.get(n) for n in d['names']]
 if any(o is None for o in oo):donor_fail.append([d['asset'],'missing imported name',d['names']]);continue
 ps=[o.matrix_world@v.co for o in oo for v in o.data.vertices]
 lo=[min(v[i] for v in ps) for i in range(3)];hi=[max(v[i] for v in ps) for i in range(3)];dim=[hi[i]-lo[i] for i in range(3)]
 if any(abs(dim[i]-d['actual_bbox_m'][i])>.015 for i in range(3)) or abs(lo[2]-d['origin_m'][2])>.015:donor_fail.append([d['asset'],'world bbox',dim,lo[2],d['actual_bbox_m'],d['origin_m']])
 support=[]
 for a,c in [(0,0),(-.22,-.22),(-.22,.22),(.22,-.22),(.22,.22)]:
  x=(lo[0]+hi[0])/2+a*dim[0];y=(lo[1]+hi[1])/2+c*dim[1]
  f=floor((x,y,lo[2]),.045,supportbt);support.append(f[1] if f else None)
 if not all(support):donor_fail.append([d['asset'],'external support',support,d['origin_m']])
 donor_rows.append({'asset':d['asset'],'names':d['names'],'bounds_m':[lo,hi],'support':support})
missing_maps=[];unique={n:v for row in bound.values() for n,v in row.items()}
for stem,albedo,metal in [('mossy_concrete',None,False),('corroded_steel_plate',None,True),('futuristic_composite',None,True),('ribbed_precast',None,False),('water_stained_plaster',None,False),('worn_painted','unmarked_painted_albedo.png',True),('broken_terrazzo_floor',None,False)]:
 for ch in ['albedo','normal_gl','roughness']+(['metalness'] if metal else []):
  fn=albedo if ch=='albedo' and albedo else stem+'_'+ch+'.png';v=unique.get(fn)
  if not v or not v['exists'] or min(v['dimensions'])<2048:missing_maps.append(fn)
for asset in ['steel_frame_shelves_01','wooden_display_shelves_01','wooden_crate_01','trashbag']:
 for ch in ['diff','nor_gl','roughness','metalness']:
  v=next((v for n,v in unique.items() if asset in n and ch in n),None)
  if not v or not v['exists'] or min(v['dimensions'])<1024:missing_maps.append(asset+' '+ch)
for role,v in results.items():
 if v['max_triangles']>17000 or v['brick_materials'] or v['bounds'][0][0]<-24.01 or v['bounds'][1][0]>24.01 or v['bounds'][0][1]<-12.01 or v['bounds'][1][1]>12.01:fails.append(role+' bounds/material/budget')
r={'mesh':results,'geometry_degenerate_count':len(bad_geometry),'geometry_first':bad_geometry[:100],'uv_degenerate_count':len(bad_uv),'uv_first':bad_uv[:100],'routes':records,'route_fails':fails,'tread_probes':360,'tread_fail':steps,'door_count':len(m['doors']),'door_fail':doors,'cache_count':len(m['chest_slots']),'cache_fail':chests,'light_count':len(m['lights']),'light_fail':lights,'donor_count':len(donor_rows),'donor_support_and_bounds':donor_rows,'donor_fail':donor_fail,'bindings':bound,'missing_maps':missing_maps,'grade':'PASS' if not (bad_geometry or bad_uv or fails or steps or doors or chests or lights or donor_fail or missing_maps) else 'FAIL'}
(p/'QA_INDEPENDENT.json').write_text(json.dumps(r,indent=2))
print('RETAIL INDEPENDENT',r['grade'],'meshes',results,'geo',len(bad_geometry),'uv',len(bad_uv),'route_fails',fails,'treads',len(steps),'doors',len(doors),'cache',len(chests),'light',len(lights),'donors',len(donor_fail),'maps',missing_maps)
if r['grade']!='PASS':sys.exit(2)
