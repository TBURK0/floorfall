import bpy,hashlib,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;Q=json.loads((P/'QA_INDEPENDENT.json').read_text());M=json.loads((P/'manifest.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert not Q['pass']
for f,k in [('civic_registry_shell.fbx','shell_sha256'),('civic_registry_interior.fbx','interior_sha256'),('civic_registry.blend','native_sha256'),('civic_registry_review_only.blend','review_native_sha256')]:assert sha(P/f)==Q[k]
# Discover exact standalone original FBX names independently, no guessing or combining shell/interior.
byrole={}
for role in ('shell','interior'):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(P/f'civic_registry_{role}.fbx'),global_scale=1)
 byrole[role]=set(o.name for o in bpy.context.scene.objects if o.type=='MESH')
print('ROLE_NAMES',[(k,len(v)) for k,v in byrole.items()],flush=True)
bpy.ops.wm.open_mainfile(filepath=str(P/'civic_registry.blend'))
def scene_meshes():return [o for o in bpy.context.scene.objects if o.type=='MESH']
allnames={o.name for o in scene_meshes()}
assert byrole['shell']|byrole['interior']==allnames and not(byrole['shell']&byrole['interior']),(len(allnames),len(byrole['shell']|byrole['interior']))
def host_tree():
 vv=[];ff=[]
 for o in scene_meshes():
  if not o.name.startswith(('ArchiveFoundationSlab','SouthTransferSlab','NorthTransferSlab','WestTransfer','EastTransfer','StructuralRoof','CivicThresholdCanopy')):continue
  k=len(vv);vv.extend(o.matrix_world@v.co for v in o.data.vertices);ff.extend(tuple(k+j for j in f.vertices) for f in o.data.polygons)
 assert vv and ff;return BVHTree.FromPolygons(vv,ff)
T=host_tree();plan=[];light_updates={}
for d in M['lights']:
 nm=d['mesh'];p=Vector(d['xyz']);a=T.ray_cast((p.x-.18,p.y,p.z-.04),(0,0,1),.55)[0]
 assert a is not None,(nm,p)
 delta=0.
 if nm in ('Lantern_Core_2','Lantern_RegistryEntry'):
  delta=a.z-p.z-.235;assert -.16<delta<-.05,(nm,delta,a.z,p.z)
  d['xyz'][2]+=delta;light_updates[nm]=delta;p.z+=delta
 bottom=p.z+.14;top=a.z+.001;assert .035<top-bottom<.19,(nm,bottom,top)
 for dx in (-.18,.18):plan.append({'mesh':nm,'role':'shell' if nm=='Lantern_RegistryEntry' else 'interior','xyz':[p.x+dx,p.y,(bottom+top)/2],'height':top-bottom,'actual_host_z':a.z})
print('ACTUAL_HOST_POST_PLAN',plan,'moved',light_updates,flush=True)
def shorten_partition():
 obj=next(o for o in scene_meshes() if o.name.startswith('EntryCheckinLeftPartition_Chunk00'));d=obj.data;v=[obj.matrix_world@x.co for x in d.vertices]
 adj=[[] for _ in v]
 for e in d.edges:a,b=e.vertices;adj[a].append(b);adj[b].append(a)
 seen=set();components=[]
 for j in range(len(v)):
  if j in seen:continue
  todo=[j];seen.add(j);c=[]
  while todo:
   i=todo.pop();c.append(i)
   for n in adj[i]:
    if n not in seen:seen.add(n);todo.append(n)
  components.append(c)
 chosen=[]
 for c in components:
  lo=min(v[i].y for i in c);hi=max(v[i].y for i in c)
  if lo>-8.78 and hi>-7.04:
   assert hi-lo>.7,(lo,hi)
   target=-7.68;ratio=(target-lo)/(hi-lo);assert .48<ratio<.78,(lo,hi,ratio)
   inv=obj.matrix_world.inverted()
   for i in c:
    q=v[i].copy();q.y=lo+(q.y-lo)*ratio;d.vertices[i].co=inv@q
   chosen.append([lo,hi,target,len(c)])
 assert len(chosen)==1,chosen
 d.update();return chosen
V=[(-1,-1,-1),(-1,-1,1),(-1,1,-1),(-1,1,1),(1,-1,-1),(1,-1,1),(1,1,-1),(1,1,1)]
F=[(1,3,2,0),(6,7,5,4),(4,5,1,0),(3,7,6,2),(2,6,4,0),(5,7,3,1)]
def apply_correction(review=False):
 changed=shorten_partition()
 old=[o for o in scene_meshes() if o.name.startswith('LampMount')]
 assert old
 mat=next(ss.material for o in old for ss in o.material_slots if ss.material)
 old_names=[o.name for o in old]
 for o in old:bpy.data.objects.remove(o,do_unlink=True)
 for nm,dz in light_updates.items():
  lens=next(o for o in scene_meshes() if o.name.startswith(nm))
  housing=next(o for o in scene_meshes() if o.name.startswith('Housing_'+nm))
  lens.matrix_world.translation.z+=dz;housing.matrix_world.translation.z+=dz
  if review:
   light=next(o for o in bpy.context.scene.objects if o.type=='LIGHT' and o.name.startswith('Preview_'+nm))
   light.location.z+=dz
 new_names={}
 for role in ('shell','interior'):
  vs=[];fs=[]
  for r in plan:
   if r['role']!=role:continue
   x,y,z=r['xyz'];h=r['height'];k=len(vs)
   vs.extend((x+a*.017,y+b*.017,z+c*h/2) for a,b,c in V)
   fs.extend(tuple(k+i for i in f) for f in F)
  d=bpy.data.meshes.new('LampMount_Corrected_'+role);d.from_pydata(vs,[],fs);d.update();d.materials.append(mat)
  uv=d.uv_layers.new(name='UVMap')
  for f in d.polygons:
   axes=[i for i in range(3) if i!=max(range(3),key=lambda j:abs(f.normal[j]))]
   for li in f.loop_indices:
    v=d.vertices[d.loops[li].vertex_index].co;uv.data[li].uv=(v[axes[0]]+.31,v[axes[1]]+.17)
  o=bpy.data.objects.new('LampMount_Corrected_'+role,d);bpy.context.scene.collection.objects.link(o);new_names[role]=o.name
 return changed,old_names,new_names
changed,old_names,new_names=apply_correction()
print('ACTUAL_PARTITION_SHORTEN',changed,flush=True)
maps={r['file']:r['sha256'] for r in M['maps']}
for im in bpy.data.images:
 nm=Path(im.filepath).name
 if nm in maps:
  f=P/nm;assert f.is_file() and sha(f)==maps[nm];im.filepath=str(f)
for role in ('shell','interior'):
 role_names=(byrole[role]-set(old_names))|{new_names[role]}
 objs=[o for o in scene_meshes() if o.name in role_names];assert len(objs)==len(role_names)
 bpy.ops.object.select_all(action='DESELECT')
 for o in objs:o.select_set(True)
 bpy.context.view_layer.objects.active=objs[0]
 out=P/f'civic_registry_corrected_{role}.fbx';assert not out.exists()
 bpy.ops.export_scene.fbx(filepath=str(out),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',path_mode='RELATIVE',embed_textures=False,object_types={'MESH'},add_leaf_bones=False)
for im in bpy.data.images:
 n=Path(im.filepath).name
 if n in maps:im.filepath='//'+n
N=P/'civic_registry_corrected.blend';assert not N.exists();bpy.ops.wm.save_as_mainfile(filepath=str(N),relative_remap=False)
M['physical_correction']={'actual_partition_component':changed,'measured_host_posts':plan,'light_position_delta_z':light_updates,'initial_raw_qa_sha256':sha(P/'QA_INDEPENDENT.json')}
# Actual final chunk counts; role objects other than mount same geometry.
counts={}
for o in scene_meshes():o.data.calc_loop_triangles();counts[o.name]=len(o.data.loop_triangles)
M['triangle_chunks']=counts
out=P/'manifest_corrected.json';assert not out.exists();out.write_text(json.dumps(M,indent=2))
bpy.ops.wm.open_mainfile(filepath=str(P/'civic_registry_review_only.blend'));changed2,_,_=apply_correction(review=True);assert changed2==changed
R=P/'civic_registry_corrected_review_only.blend';assert not R.exists();bpy.ops.wm.save_as_mainfile(filepath=str(R),relative_remap=False)
print('CORRECTED_EXACT_HASHES',[sha(P/f'civic_registry_corrected_{r}.fbx') for r in ('shell','interior')],sha(N),sha(R),flush=True)
