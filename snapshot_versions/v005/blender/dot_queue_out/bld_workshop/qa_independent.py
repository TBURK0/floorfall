import bpy as b, os, json, math, glob, hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
d=os.path.dirname(__file__); m=json.load(open(os.path.join(d,'manifest.json')))
b.ops.wm.read_factory_settings(use_empty=True)
obs={}; results={}
for role in ['shell','interior']:
 f=os.path.join(d,'keel_workshop_'+role+'.fbx'); old=set(b.context.scene.objects)
 b.ops.import_scene.fbx(filepath=f);oo=[o for o in set(b.context.scene.objects)-old if o.type=='MESH']; obs[role]=oo
 ps=[o.matrix_world@v.co for o in oo for v in o.data.vertices]
 for o in oo:o.data.calc_loop_triangles()
 results[role]={'sha256':hashlib.sha256(open(f,'rb').read()).hexdigest(),'world_bounds':[[round(fn(v[i] for v in ps),5) for i in range(3)] for fn in [min,max]],'mesh_count':len(oo),'max_tris':max(len(o.data.loop_triangles) for o in oo),'total_tris':sum(len(o.data.loop_triangles) for o in oo),'brick_materials':sorted({s.material.name for o in oo for s in o.material_slots if s.material and 'brick' in s.material.name.lower()})}
b.context.view_layer.update()
vs=[]; fs=[]; ns=[]
for o in obs['shell']+obs['interior']:
 j=len(vs);vs.extend(o.matrix_world@v.co for v in o.data.vertices)
 for p in o.data.polygons:fs.append([j+x for x in p.vertices]);ns.append(o.name)
t=BVHTree.FromPolygons(vs,fs)
def hit(p,q,dist):
 a,n,i,s=t.ray_cast(Vector(p),Vector(q),dist)
 return (a,ns[i],s) if a is not None else None
def floor(p,slop=.26):
 x,y,z=p; h=hit((x,y,z+slop),(0,0,-1),slop*2)
 return [round(h[0].z,4),h[1]] if h else None
def head(p,height=2.1):
 x,y,z=p;h=hit((x,y,z+.04),(0,0,1),height-.04)
 return [round(h[0].z,4),h[1]] if h else None
rr={}
for n,path in dict(m['walking_paths'],stair_approach=[[-3,-3.3,0],[7.65,-3.3,0],[7.65,-.33,0]]).items():
 fails=[];blocks=[];total=0
 for a,c in zip(path,path[1:]):
  dx,dy,dz=[c[i]-a[i] for i in range(3)]
  N=max(1,math.ceil(math.hypot(dx,dy)/.24))
  for k in range(N+1):
   p=[a[i]+(c[i]-a[i])*k/N for i in range(3)];p0=[round(v,4) for v in p];total+=1
   f=floor(p)
   if not f:fails.append(p0)
   # Avoid mistaking a stair above its interpolated nominal height for overhead roof.
   if f:
    h=head((p[0],p[1],f[0]))
    if h:blocks.append([p0,h])
 rr[n]={'probes':total,'missing_floor':fails,'sub_2p1_overhead':blocks}
steps=[]
for e in m['tread_samples']:
 p=e['p'];f=floor(p,.05);steps.append([e.get('name','Tread '+str(len(steps)+1)),[round(v,4) for v in p],f,head((p[0],p[1],f[0])) if f else None])
doors=[]
for e in m['doors']:
 x,y,z=e['xyz'];q=[hit((x,y-.55,z+zz),(0,1,0),1.1) for zz in [.2,1.2,2.1]]
 doors.append([e.get('name',e.get('mesh','door')),[h[1] if h else None for h in q],e['height_m']])
l=[]
for e in m['lights']:
 n=e.get('mesh',e.get('name'));o=b.data.objects.get(n);l.append([n,bool(o),list(e['xyz']),[round(v,4) for v in o.location] if o else None,[s.material.name for s in o.material_slots if s.material] if o else [],e.get('material')])
tex={os.path.basename(f):list(b.data.images.load(f,check_existing=False).size) for f in sum([glob.glob(os.path.join(d,'*.'+ext)) for ext in ['png','jpg','exr']],[]) if not os.path.basename(f).startswith('preview_')}
bindings={}
for role,oo in obs.items():
 mats={ss.material for o in oo for ss in o.material_slots if ss.material}
 rows=[]
 for ma in sorted(mats,key=lambda ob:ob.name):
  ims=[n.image for n in ma.node_tree.nodes if n.type=='TEX_IMAGE' and n.image] if ma.node_tree else []
  rows.append({'material':ma.name,'images':[{'name':os.path.basename(im.filepath.replace(chr(92),'/')),'sidecar':os.path.isfile(os.path.join(d,os.path.basename(im.filepath.replace(chr(92),'/')))),'decode':list(im.size)} for im in ims]})
 bindings[role]=rows
r={'bindings':bindings,'mesh':results,'walking_centerline':rr,'treads':steps,'door_y_axis_probes':doors,'light_names':l,'decoded_images':tex}
with open(os.path.join(d,'QA_INDEPENDENT.json'),'w',encoding='utf-8') as o:json.dump(r,o,indent=2)
print('Workshop independently reimported both roles; QA_INDEPENDENT.json saved.')





