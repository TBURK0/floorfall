import bpy,json,hashlib
from pathlib import Path
from mathutils import Vector
p=Path(__file__).resolve().parent
a=p.parent/'candidate_r5_art'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
m=json.loads((a/'manifest.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
roles={}
meshes={}
for kind in ('shell','interior'):
 f=a/f'drainstack_{kind}.fbx'
 before=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=str(f))
 group={o.name:o for o in set(bpy.data.objects)-before if o.type=='MESH'}
 assert not set(group)&set(meshes)
 expected={n for n in m['triangles_by_object'] if n.startswith('s_')==(kind=='shell')}
 assert expected==set(group),(kind,expected^set(group))
 roles[kind]=dict(file=f.name,sha256=sha(f),mesh_count=len(group))
 meshes.update(group)
d=bpy.context.evaluated_depsgraph_get();s=bpy.context.scene
def cast(p,vec,length):
 hit,loc,_,_,o,_=s.ray_cast(d,Vector(p),Vector(vec),distance=length)
 return dict(object=o.name,xyz=list(loc)) if hit else None
def point(x,y,z,floor_tol=.15):
 floor=cast((x,y,z+.10),(0,0,-1),.10+floor_tol)
 if not floor:return dict(floor=None,head_checked=False,obstruction=None)
 level=floor['xyz'][2]
 head=cast((x,y,level+.025),(0,0,1),2.075)
 return dict(floor=floor,head_checked=True,obstruction=head)
tris={}; transforms={}
for n,o in meshes.items():
 e=o.evaluated_get(d);me=e.to_mesh();me.calc_loop_triangles();tris[n]=len(me.loop_triangles);e.to_mesh_clear()
 world=[o.matrix_world@Vector(c) for c in o.bound_box]
 transforms[n]=dict(position=list(o.matrix_world.translation),scale=list(o.matrix_world.to_scale()),bottom=[min(c[k] for c in world) for k in range(3)],top=[max(c[k] for c in world) for k in range(3)])
treads=[]
for sample in m['tread_samples']:
 x,y,z=sample['p']
 for dx in (-.65,0,.65):
  treads.append(dict(step=sample['name'],xyz=[x+dx,y,z],**point(x+dx,y,z,.065)))
walk={}
for name,pp in m['walking_paths'].items():
 results=[]
 for A,B in zip(pp,pp[1:]):
  u,v=Vector(A),Vector(B)
  if abs(u.z-v.z)>.30:continue # exact tread centers checked separately
  count=max(2,int((v-u).length/.22))
  for i in range(count+1):
   x,y,z=u.lerp(v,i/count)
   for dx in (-.23,0,.23):
    results.append(dict(xyz=[x+dx,y,z],**point(x+dx,y,z)))
 walk[name]=results
doors={}
for row in m['doors']:
 x,y,z=row['xyz']
 ds=[]
 for dx in (-.50,0,.50):
  for dy in (-.08,0,.08):
   ds.append(dict(xyz=[x+dx,y+dy,z],**point(x+dx,y+dy,z)))
 doors[row['name']]=ds
images=[dict(path=i.filepath,present=Path(bpy.path.abspath(i.filepath)).is_file(),size=list(i.size)) for i in bpy.data.images if i.source=='FILE']
bindings={m.name:[n.image.filepath for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image] for m in bpy.data.materials if m.use_nodes and m.node_tree}
def sums(x):return [len(x),sum(j['floor'] is not None for j in x),sum(j['head_checked'] and j['obstruction'] is None for j in x)]
r=dict(roles=roles,triangle_differences={n:[m['triangles_by_object'][n],t] for n,t in tris.items() if m['triangles_by_object'][n]!=t},max_triangles=max(tris.values()),transforms=transforms,images=images,bindings=bindings,treads=treads,walking_paths=walk,doors=doors,summary=dict(treads=sums(treads),paths={n:sums(v) for n,v in walk.items()},doors={n:sums(v) for n,v in doors.items()}))
(p/'clean_reimport.json').write_text(json.dumps(r,indent=2))
print('DRAINSTACK R5 ART:',r['summary'],'max tris',r['max_triangles'],'image nodes',len(images),flush=True)
