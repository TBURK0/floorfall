
import bpy as b,json,math,hashlib,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent;m=json.loads((p/'manifest.json').read_text())
b.ops.wm.read_factory_settings(use_empty=True)
obs={};results={};bad_geometry=[];bad_uv=[];bound={}
for role in ('shell',):
 f=p/'civic_plaza.fbx';old=set(b.context.scene.objects)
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
allobs=obs['shell'];objects={o.name:o for o in allobs}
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
def head(p,clearance=2.1):
 x,y,z=p;h=hit((x,y,z+.045),(0,0,1),clearance-.045)
 return (h[1],round(h[2]+.045,4)) if h else None
records={};fails=[]
def route(name,path,offsets=(-.17,0,.17),clearance=2.1):
 missing=[];blocks=[];probes=0
 for a,c in zip(path,path[1:]):
  a,c=Vector(a),Vector(c);d=c-a;dist=d.length
  if dist<1e-6:continue
  perp=Vector((-d.y,d.x,0)).normalized();N=max(1,math.ceil(dist/.16))
  for k in range(N+1):
   pp=a.lerp(c,k/N)
   for off in offsets:
    pos=pp+perp*off;probes+=1;fl=floor(pos,.09)
    if not fl:missing.append([round(v,3) for v in pos]);continue
    hd=head((pos.x,pos.y,fl[0].z),clearance)
    if hd:blocks.append([[round(v,3) for v in pos],hd])
  for off in offsets:
   for height in [.28,1.05,clearance]:
    start=a+perp*off+Vector((0,0,height));rh=hit(start,d.normalized(),max(0,dist-.01))
    if rh:blocks.append(['sweep',round(height,3),rh[1],round(rh[2],3)])
 records[name]={'probes':probes,'missing_floor':missing,'head_or_sweep':blocks}
 if missing or blocks:fails.append(name)


H=4.2
routes={'front_to_rear':[(0,-23.5,0),(0,-19,0),(0,9,0),(0,23.7,0)],'south_cross':[(-21,-19,0),(21,-19,0)],
'west_stair_access':[(0,-5.3,0),(-16.5,-5.3,0),(-16.5,-4.28,0)],
'east_stair_access':[(0,-5.3,0),(16.5,-5.3,0),(16.5,-4.28,0)],
'west_exchange':[(-13.8,-19,0),(-13.8,-16.7,0),(-13.8,-13.8,0)],
'east_exchange':[(13.6,-19,0),(13.6,-16.6,0),(13.6,-13.8,0)],
'west_basin_outer':[(0,9,0),(-16,9,0),(-16,20.7,0),(0,20.7,0)],
'east_basin_outer':[(0,9,0),(19.4,9,0),(19.4,20.7,0),(0,20.7,0)],
'upper_cross':[(-19.0,6.15,H),(19.0,6.15,H)],
'west_upper_link':[(-16.5,3.83,H),(-16.5,4.25,H),(-16.5,6.15,H)],
'east_upper_link':[(16.5,3.83,H),(16.5,4.25,H),(16.5,6.15,H)]}
for n,path in routes.items():
 off=(-.34,0,.34) if n=='front_to_rear' or n=='upper_cross' else (-.17,0,.17)
 route(n+'_out',path,off,2.1);route(n+'_back',path[::-1],off,2.1)
steps=[];rise=H/22
for x in [-16.5,16.5]:
 for j in range(22):
  y=-4+j*.36;z=(j+1)*rise
  for ox in [-.28,0,.28]:
   for oy in [-.11,0,.11]:
    pp=(x+ox,y+oy,z);fl=floor(pp,.045);hd=head((pp[0],pp[1],fl[0].z)) if fl else None
    if not fl or hd:steps.append([x,j,pp,'floor' if not fl else hd])
# Actual single sheltered bridge clearance and complete path supported, no stage meshes.
# Verify physical stair landing gap cannot exceed .015m by close direct support samples.
links=[]
for x in [-16.5,16.5]:
 for y in [3.70,3.74,3.76,3.90,4.01,4.10]:
  for off in [-.28,0,.28]:
   pp=(x+off,y,H);fl=floor(pp,.04)
   if not fl:links.append(pp)
def bounds(o):
 vs=[o.matrix_world@v.co for v in o.data.vertices];return [min(v[i] for v in vs) for i in range(3)],[max(v[i] for v in vs) for i in range(3)]
# Actual support under every guard shoe, overpass pillar, stair load leg, ground shelter post,
# upper shelter pier, signal monument pier and basin concrete lamp plinth. No self-hit for support groups.
prefixes=('Flood hazard physically bolted guard anchored guard shoe','Continuous north overpass parapet anchored guard shoe','Split southern transit screen anchored guard shoe','Upper end edge guard anchored guard shoe','Genuine overpass grounded concrete pier','Actual stair load leg grounded to deck','Rain collection shelter anchored concrete pier','Salvage supply shelter anchored concrete pier','Reclaimed switching shelter anchored concrete pier','Upper transit shade post with physical base','Monument structural vertical pier','Basin practical grounded concrete plinth')
support_objects=[o for o in allobs if o.name.startswith(prefixes)]
host=tree([o for o in allobs if o not in support_objects and not o.name.startswith('CC0_')])
struct_rows=[];struct_fail=[]
for o in support_objects:
 lo,hi=bounds(o);x=(lo[0]+hi[0])/2;y=(lo[1]+hi[1])/2;z=lo[2]
 f=floor((x,y,z),.035,host)
 struct_rows.append({'name':o.name,'bounds_m':[lo,hi],'support':f[1] if f else None})
 if not f:struct_fail.append([o.name,[x,y,z]])
# Exact basin depression geometry, physical guard shoe count and water top outside clear paths.
basin_rows=[];basin_fail=[]
waters=[o for o in allobs if o.name.startswith('Static standing flood surface')]
beds=[o for o in allobs if o.name.startswith('Actual depressed drainage basin bed')]
guard_posts=[o for o in allobs if o.name.startswith('Flood hazard physically bolted guard anchored guard shoe')]
for rec in m['basins']:
 x0,x1,y0,y1=rec['bounds_m'];cx=(x0+x1)/2;cy=(y0+y1)/2
 w=[o for o in waters if abs((bounds(o)[0][0]+bounds(o)[1][0])/2-cx)<.02]
 d=[o for o in beds if abs((bounds(o)[0][0]+bounds(o)[1][0])/2-cx)<.02]
 if len(w)!=1 or len(d)!=1:basin_fail.append(['water/bed selector',rec]);continue
 wl,wh=bounds(w[0]);dl,dh=bounds(d[0])
 inside=wl[0]>x0 and wh[0]<x1 and wl[1]>y0 and wh[1]<y1
 if not inside or abs(wh[2]+.22)>.008 or abs(dh[2]+.70)>.008:basin_fail.append(['actual basin bounds',wl,wh,dl,dh])
 # No level surface across entire flood basin other than explicitly supported isolated islands or shallow edge ledges.
 center=hit((cx,cy,.12),(0,0,-1),.9)
 if not center or not center[1].startswith('Static standing flood surface') or abs(center[0].z+.22)>.015:basin_fail.append(['center unexpectedly obstructed',rec,str(center)])
 sides={'west':[],'east':[],'south':[],'north':[]}
 for o in guard_posts:
  lo,hi=bounds(o);x=(lo[0]+hi[0])/2;y=(lo[1]+hi[1])/2
  if y0-.2<=y<=y1+.2:
   if abs(x-(x0-.17))<.028:sides['west'].append(o.name)
   if abs(x-(x1+.17))<.028:sides['east'].append(o.name)
  if x0-.2<=x<=x1+.2:
   if abs(y-(y0-.17))<.028:sides['south'].append(o.name)
   if abs(y-(y1+.17))<.028:sides['north'].append(o.name)
 if any(len(v)<3 for v in sides.values()):basin_fail.append(['insufficient physical edge guarding',rec,sides])
 basin_rows.append({'water_bounds_m':[wl,wh],'bed_bounds_m':[dl,dh],'guard_post_names':sides,'center_surface':center[1] if center else None})
# Actual donor support and grounded worktop props. Counter supports own core surface; desk props select actual donor.
donor_fail=[];donor_rows=[]
for d in m['donor_instances']:
 oo=[objects.get(n) for n in d['names']]
 if any(o is None for o in oo):donor_fail.append([d['asset'],'missing imported name',d['names']]);continue
 ps=[o.matrix_world@v.co for o in oo for v in o.data.vertices]
 lo=[min(v[i] for v in ps) for i in range(3)];hi=[max(v[i] for v in ps) for i in range(3)];dim=[hi[i]-lo[i] for i in range(3)]
 if any(abs(dim[i]-d['actual_bbox_m'][i])>.015 for i in range(3)) or abs(lo[2]-d['origin_m'][2])>.015:donor_fail.append([d['asset'],'world bbox',dim,lo[2],d['actual_bbox_m'],d['origin_m']])
 support=[];st=supportbt
 if abs(d['origin_m'][2]-.7875)<.005:
  st=tree([o for o in allobs if 'metal_office_desk' in o.name])
 for a,c in [(0,0),(-.22,-.22),(-.22,.22),(.22,-.22),(.22,.22)]:
  x=(lo[0]+hi[0])/2+a*dim[0];y=(lo[1]+hi[1])/2+c*dim[1]
  f=floor((x,y,lo[2]),.045,st);support.append(f[1] if f else None)
 if not all(support):donor_fail.append([d['asset'],'external support',support,d['origin_m']])
 donor_rows.append({'asset':d['asset'],'names':d['names'],'bounds_m':[lo,hi],'support':support})
# Actual practical lens and physical suspension to real canopy underside (no light object exported).
lights=[];mount_rows=[];hosttree=tree([o for o in allobs if not o.name.startswith('Lantern_') and not o.name.startswith('Physical fixture suspension')])
for e in m['lights']:
 n=e['name'];o=objects.get(n);x,y,z=e['position_m']
 if not o:lights.append([n,'missing']);continue
 lo,hi=bounds(o);mid=[(a+b)/2 for a,b in zip(lo,hi)]
 if (Vector(mid)-Vector(e['position_m'])).length>.065:lights.append([n,'position',mid])
 mounts=[]
 for a in allobs:
  if not a.name.startswith('Physical fixture suspension'):continue
  lo,hi=bounds(a)
  if abs((lo[0]+hi[0])/2-x)<.025 and abs((lo[1]+hi[1])/2-y)<.025 and lo[2]>z and lo[2]-z<.22:mounts.append((a,lo,hi))
 if len(mounts)!=1:lights.append([n,'mount selector',len(mounts)]);continue
 a,lo,hi=mounts[0];h=hit((x,y,hi[2]-.015),(0,0,1),.055,hosttree)
 if not h:lights.append([n,'unsupported mount',hi])
 mount_rows.append([n,a.name,hi,h[1] if h else None])
# Actual direct binding maps, local decoded image dimensions and SHA.
missing_maps=[];unique={n:v for row in bound.values() for n,v in row.items()}
for stem,albedo,metal in [('mossy_concrete',None,False),('corroded_steel_plate',None,True),('ribbed_precast',None,False),('water_stained_plaster',None,False),('worn_painted','unmarked_painted_albedo.png',True)]:
 for ch in ['albedo','normal_gl','roughness']+(['metalness'] if metal else []):
  fn=albedo if ch=='albedo' and albedo else stem+'_'+ch+'.png';v=unique.get(fn)
  if not v or not v['exists'] or min(v['dimensions'])<2048:missing_maps.append(fn)
for fn in ['asphalt02_calibrated_albedo.png','asphalt02_raw_normal_gl.png','asphalt02_raw_roughness.png']:
 v=unique.get(fn)
 if not v or not v['exists'] or min(v['dimensions'])<2048:missing_maps.append(fn)
for asset in sorted({d['asset'] for d in m['donor_instances']}):
 for ch in ['diff','nor_gl','roughness','metalness']:
  a=[v for n,v in unique.items() if asset.lower() in n.lower() and ch in n.lower()]
  if not a or not all(v['exists'] and min(v['dimensions'])>=1024 for v in a):missing_maps.append(asset+' '+ch)
for n,v in unique.items():
 if not v['exists'] or min(v['dimensions'])==0:missing_maps.append(n+' missing/undecoded')
v=results['shell']
if v['max_triangles']>17000 or v['brick_materials'] or min(v['bounds'][0][:2])<-24.01 or max(v['bounds'][1][:2])>24.01:fails.append('bounds/material/budget')
if any(o.type!='MESH' for o in b.context.scene.objects):fails.append('unexpected nonmesh')
if any('bench_vice' in o.name.lower() or 'icosphere' in o.name.lower() or 'REVIEW' in o.name for o in allobs):fails.append('unwanted vice or review')
r={'mesh':results,'geometry_degenerate_count':len(bad_geometry),'geometry_first':bad_geometry[:100],'uv_degenerate_count':len(bad_uv),'uv_first':bad_uv[:100],'routes':records,'route_fails':fails,'tread_probes':396,'tread_fail':steps,'landing_link_fail':links,'structural_support_rows':struct_rows,'structural_support_fail':struct_fail,'basin_rows':basin_rows,'basin_fail':basin_fail,'light_count':len(m['lights']),'light_fail':lights,'light_mounts':mount_rows,'donor_count':len(donor_rows),'donor_support_and_bounds':donor_rows,'donor_fail':donor_fail,'bindings':bound,'missing_maps':missing_maps,'grade':'PASS' if not (bad_geometry or bad_uv or fails or steps or links or struct_fail or basin_fail or lights or donor_fail or missing_maps) else 'FAIL'}
(p/'QA_INDEPENDENT.json').write_text(json.dumps(r,indent=2))
print('CIVIC INDEPENDENT',r['grade'],'mesh',results,'geo',len(bad_geometry),'uv',len(bad_uv),'route_fails',fails,'treads',len(steps),'links',len(links),'structures',len(struct_fail),'basins',len(basin_fail),'lights',len(lights),'donor',len(donor_fail),'maps',missing_maps)
if r['grade']!='PASS':sys.exit(2)
