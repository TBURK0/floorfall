import bpy,math,json,os
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
d=Path(__file__).resolve().parent
m=json.loads((d/'manifest.json').read_text(encoding='utf8'))
bpy.ops.wm.read_factory_settings(use_empty=True)
roles={}
for role in ('shell','interior'):
 old=set(bpy.context.scene.objects)
 bpy.ops.import_scene.fbx(filepath=str(d/('cinder_factory_'+role+'.fbx')))
 roles[role]=[o for o in bpy.context.scene.objects if o.type=='MESH' and o not in old]
 assert roles[role]
b=bpy.context.scene
assert b.unit_settings.system=='METRIC' and abs(b.unit_settings.scale_length-1)<1e-5
obs=roles['shell']+roles['interior']; vv=[]; pp=[]; maps=set(); counts={}
for o in obs:
 src=o.data;src.calc_loop_triangles();nt=len(src.loop_triangles);counts[o.name]=nt
 assert 0<nt<17000 and nt==m['triangles_by_object'][o.name],(o.name,nt)
 active=src.uv_layers.active;assert active
 assert not any(not math.isfinite(px) for v in active.data for px in v.uv),o.name
 for t in src.loop_triangles:
  a,c,e=[active.data[j].uv for j in t.loops]
  assert abs((c.x-a.x)*(e.y-a.y)-(c.y-a.y)*(e.x-a.x))>1e-12,(o.name,t.index)
 for mat in src.materials:
  if mat and mat.use_nodes:
   for node in mat.node_tree.nodes:
    if node.type=='TEX_IMAGE' and node.image:
     im=node.image; assert tuple(im.size)==(2048,2048), (im.name,im.size); maps.add(str(Path(bpy.path.abspath(im.filepath)).resolve()).lower())
 o0=len(vv);vv.extend(o.matrix_world@v.co for v in src.vertices);pp.extend([tuple(o0+i for i in f.vertices) for f in src.polygons])
bounds=[[min(p[i] for p in vv) for i in range(3)],[max(p[i] for p in vv) for i in range(3)]]
assert bounds[0][0]>=-36 and bounds[1][0]<=36 and bounds[0][1]>=-24 and bounds[1][1]<=24,bounds
assert len([o for o in obs if o.name.startswith(('Lantern_','Sign_','Blade_'))])==5
for lamp in m['lights']:
 obj=next(x for x in obs if x.name==lamp['mesh'])
 assert len(obj.data.materials)==1 and obj.data.materials[0].name.split('.')[0]=='glow_a'
 pts=[obj.matrix_world@v.co for v in obj.data.vertices]
 anchor=[(max(v[i] for v in pts)+min(v[i] for v in pts))*.5 for i in range(3)]
 assert (Vector(anchor)-Vector(lamp['xyz'])).length<.01
tree=BVHTree.FromPolygons(vv,pp)
def ray(p,di,dist):return tree.ray_cast(Vector(p),Vector(di),dist)[0]

assert m['basement']['included'] and m['basement']['roll']<m['basement']['chance']
def route(n,points):
 count=0; low=80; last_center=None; zz=[]
 for a0,b0 in zip(points,points[1:]):
  a=Vector(a0);b=Vector(b0);f=b-a;H=math.hypot(f.x,f.y);assert H>.05
  t=Vector((-f.y/H,f.x/H,0));s={};J=math.ceil(H/.13)
  for j in range(J+1):
   c=a.lerp(b,j/J)
   for off in (-.39,-.195,0,.195,.39):
    x,y,z=c+t*off;floor=ray((x,y,z+.30),(0,0,-1),.61)
    assert floor is not None,(n,'no support',x,y,z)
    assert abs(floor.z-z)<.265,(n,'wrong walking surface',x,y,z,floor.z)
    top=ray((x,y,floor.z+.034),(0,0,1),4.1);Hc=top.z-floor.z if top else 10
    assert Hc>=2.1,(n,'headroom',x,y,z,floor.z,Hc)
    for h in (.43,1.02,1.71):
     pt=Vector((x,y,floor.z+h)); k=(off,h)
     if k in s:
      old=s[k];dv=pt-old;bl=ray(old,dv.normalized(),dv.length-.002) if dv.length>.003 else None
      assert bl is None,(n,'lateral 3-height sweep',off,h,pt,bl)
     s[k]=pt
    if off==0:
     if last_center and math.hypot(last_center.x-x,last_center.y-y)<.16:
      assert abs(last_center.z-floor.z)<.195,(n,'discontinuity/too high riser',last_center,floor)
     last_center=floor
    count+=1;zz.append(floor.z);low=min(low,Hc)
 print('CINDER_67_ROUTE',n,count,round(min(zz),4),round(max(zz),4),round(low,4),flush=True)
errors=[]
for n,pts in m['walking_paths'].items():
 for suff,items in [('_out',pts),('_back',list(reversed(pts)))]:
  try:route(n+suff,items)
  except AssertionError as e:errors.append((n+suff,e)); print('BLOCK',n+suff,e,flush=True)
for p in m['tread_samples']:
 x,y,z=p['p'];ft=ray((x,y,z+.192),(0,0,-1),.265)
 if not (ft and abs(ft.z-z)<.018):errors.append((p,ft));print('BLOCK TREAD',p,ft,flush=True)
print('CINDER_67_TREADS',len(m['tread_samples']),flush=True)
for c in m['chest_slots']:
 x,y,z=c['xyz'];W,L=c['clear']
 assert all((f:=ray((x+dx,y+dy,z+.3),(0,0,-1),.61)) and abs(f.z-z)<.045 for dx in (-W*.45,0,W*.45) for dy in (-L*.45,0,L*.45)),c
for door in m['doors']:
 x,y,z=door['xyz'];h=door['height'];assert h>=2.1
 # Actual measured clearance from doorway center; handles both portal directions.
 ft=ray((x,y,z+.41),(0,0,-1),.75);hit=ray((x,y,z+.08),(0,0,1),4.0)
 if not (ft and abs(ft.z-z)<.05 and hit and hit.z-ft.z>=2.10):errors.append((door,ft,hit));print('BLOCK DOOR',door,ft,hit,flush=True)
print('CINDER_67_ROUNDTRIP',len(roles['shell']),len(roles['interior']),sum(counts.values()),max(counts.values()),len(maps),bounds,len(m['doors']),len(m['chest_slots']),flush=True)
wet=ray((-11.3,4.65,.2),(0,0,-1),1.5)
margin=ray((-5.63,4.65,.20),(0,0,-1),1)
edge=ray((-5.63,4.60,.95),(-1,0,0),1.10)
assert wet and abs(wet.z+.57)<.025 and margin and abs(margin.z)<.03 and edge,(wet,margin,edge)
print("CINDER_67_BASIN", wet.z,margin.z,edge,flush=True)
assert not errors, 'diagnostic failures above'
