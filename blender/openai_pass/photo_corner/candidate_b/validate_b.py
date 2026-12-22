import bpy, sys, json
from mathutils import Vector
p=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
(bpy.ops.import_scene.gltf if p.endswith(".glb") else bpy.ops.import_scene.fbx)(filepath=p)
objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
coords=[o.matrix_world @ v.co for o in objects for v in o.data.vertices]
mn=[min(v[i] for v in coords) for i in range(3)]
mx=[max(v[i] for v in coords) for i in range(3)]
sizes=[mx[i]-mn[i] for i in range(3)]
tri={}
for o in objects:
 o.data.calc_loop_triangles()
 tri[o.name]=len(o.data.loop_triangles)
assert objects and max(tri.values()) <17000 and max(sizes[:2]) <=30.01 and abs(mn[2]) <0.01
assert all(o.location.length<0.01 for o in objects)
print('VALIDATED',json.dumps(dict(count=len(objects),mins=mn,maxes=mx,sizes=sizes,tris_total=sum(tri.values()),tris_max=max(tri.values()),images=[i.name for i in bpy.data.images])))
