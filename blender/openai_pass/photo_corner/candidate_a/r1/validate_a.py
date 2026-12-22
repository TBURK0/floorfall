import bpy, json, sys
from pathlib import Path
root=Path(sys.argv[-1]); results={}
for ext in ['glb','fbx']:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 path=str(root/('A_Masonry.'+ext))
 if ext=='glb': bpy.ops.import_scene.gltf(filepath=path)
 else: bpy.ops.import_scene.fbx(filepath=path)
 meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']; assert meshes
 pts=[o.matrix_world@v.co for o in meshes for v in o.data.vertices]
 bounds=[(min(v[i] for v in pts),max(v[i] for v in pts)) for i in range(3)]
 tri=[]
 for o in meshes: o.data.calc_loop_triangles();tri.append(len(o.data.loop_triangles))
 assert max(tri)<17000 and all(bounds[i][1]-bounds[i][0]<=30 for i in (0,1)) and abs(bounds[2][0])<.03
 assert all(max(abs(c) for c in (o.matrix_world.translation))<.015 for o in meshes)
 results[ext]={"meshes":len(meshes),"max_tris":max(tri),"sum_tris":sum(tri),"bounds":bounds,"embedded_images":len(bpy.data.images)}
print(json.dumps(results,indent=2)); (root/'reimport.json').write_text(json.dumps(results,indent=2))