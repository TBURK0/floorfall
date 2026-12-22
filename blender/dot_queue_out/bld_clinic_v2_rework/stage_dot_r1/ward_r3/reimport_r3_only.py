import bpy,json,hashlib
from pathlib import Path
from mathutils import Vector
p=Path(__file__).resolve().parent
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
m=json.loads((p/'manifest.json').read_text()); q=json.loads((p/'route_authoring.json').read_text())
src=bpy.context.scene
original={o.name:(list(o.location),[list(o.matrix_world@Vector(c)) for c in o.bound_box]) for o in src.objects if o.type=='MESH'}
def probe(scene,dep,a,d,limit):
 r=scene.ray_cast(dep,Vector(a),Vector(d),distance=limit)
 return r[0],r[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
imported={}
for role in ('shell','interior'):
 info=m['outputs'][role];f=p/info['file'];assert sha(f)==info['sha256']
 before=set(bpy.data.objects)
 bpy.ops.import_scene.fbx(filepath=str(f))
 parts={o.name:o for o in set(bpy.data.objects)-before if o.type=='MESH'}
 assert set(parts)==set(q['files'][role]['members']),(role,set(parts)^set(q['files'][role]['members']))
 imported.update(parts)
d=bpy.context.evaluated_depsgraph_get()
s=bpy.context.scene
bounds=[]
tris={}
for n,o in imported.items():
 e=o.evaluated_get(d); me=e.to_mesh();me.calc_loop_triangles();tris[n]=len(me.loop_triangles);e.to_mesh_clear()
 a=original[n][1];b=[list(o.matrix_world@Vector(c)) for c in o.bound_box]
 bounds.append(max(abs(f(a)[i]-f(b)[i]) for i in range(3) for f in (lambda seq:[min(j[i] for j in seq) for i in range(3)],lambda seq:[max(j[i] for j in seq) for i in range(3)])))
results={}
for r in q['route']:
 a,b=r['start'] if 'start' in r else r['floor'][0][1][:2],r['end'] if 'end' in r else r['floor'][-1][1][:2]
 z=round(r['floor'][0][1][2],2)
 delta=Vector((b[0]-a[0],b[1]-a[1],0))
 checks=[not probe(s,d,(*a,z+h),delta.normalized(),delta.length)[0] for h in (.2,.95,1.65,2.05)]
 floors=[probe(s,d,(u[1][0],u[1][1],z+.16),(0,0,-1),.29)[0] for u in r['floor']]
 results[r['route']]=dict(clear=sum(checks),ground=sum(floors))
treads=head=0
for w in q['stair']:
 x,y,z=w['xyz'];treads+=probe(s,d,(x,y,z+.08),(0,0,-1),.16)[0];head+=not probe(s,d,(x,y,z+.13),(0,0,1),1.98)[0]
images=[dict(name=i.name,link=str(i.filepath),size=list(i.size),exists=Path(bpy.path.abspath(i.filepath)).is_file()) for i in bpy.data.images if i.source=='FILE']
channels={n:[s.name for s in mat.node_tree.nodes if s.type=='TEX_IMAGE' and s.image] for n,mat in [(mat.name,mat) for mat in bpy.data.materials] if mat.use_nodes and mat.node_tree}
sidecars=[dict(file=rel,present=(p/rel).is_file(),resolution=list(__import__('struct').unpack('>II',(p/rel).read_bytes()[16:24]))) for v in m['materials'].values() for rel in v.values()]
out=dict(parts=len(imported),maximum_chunk_triangles=max(tris.values()),max_world_bbox_delta_m=max(bounds),bindings=channels,images=images,source_map_sidecars=sidecars,route=results,tread_support=treads,head_clear=head)
(p/'r3_clean_fbx_receipt.json').write_text(json.dumps(out,indent=2))
print('R3 CLEAN REIMPORT',out)
