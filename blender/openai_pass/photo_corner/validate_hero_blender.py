"""Read-only Blender review validator. Run --background --factory-startup --python ... -- hero.fbx."""
import bpy, sys, math, json
from pathlib import Path
file=Path(sys.argv[-1])
if file.suffix.lower()==".fbx":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(file))
elif file.suffix.lower() in (".glb",".gltf"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(file))
elif file.suffix.lower()==".blend":
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
else:
    raise ValueError("Expected Blender, FBX or GLB artifact")
dg=bpy.context.evaluated_depsgraph_get()
meshes=[]; world_points=[]
for ob in bpy.context.scene.objects:
    if ob.type!="MESH":continue
    eo=ob.evaluated_get(dg); mesh=eo.to_mesh()
    try:
        mesh.calc_loop_triangles()
        if not mesh.vertices: continue
        points=[eo.matrix_world@v.co for v in mesh.vertices]
        if not all(math.isfinite(x) for p in points for x in p): raise ValueError("nonfinite mesh")
        world_points.extend(points)
        meshes.append({"name":ob.name,"triangles":len(mesh.loop_triangles),"materials":[m.name for m in mesh.materials if m]})
    finally:
        eo.to_mesh_clear()
if not world_points: raise ValueError("no mesh vertices")
low=[min(p[i] for p in world_points) for i in range(3)]
high=[max(p[i] for p in world_points) for i in range(3)]
extent=[b-a for a,b in zip(low,high)]
assert all(math.isfinite(x) for x in extent)
textures=[{"name":im.name,"dependency":Path(im.filepath).name,"embedded":bool(im.packed_file)} for im in bpy.data.images if im.source=="FILE"]
ref=["city-","stray-","readyornot-","ghostrunner-","insurgency-","cyberpunk-","ttk-"]
forbidden=[t["name"] for t in textures if any(Path(t["name"].lower()).name.startswith(s) or t["dependency"].lower().startswith(s) for s in ref)]
over=[m for m in meshes if m["triangles"]>=17000]
bad_center=abs((low[0]+high[0])/2)>.75 or abs((low[1]+high[1])/2)>.75 or abs(low[2])>.3
receipt={"asset":file.name,"bounds_min":low,"bounds_max":high,"dimensions":extent,"mesh_count":len(meshes),"triangles":sum(m["triangles"] for m in meshes),"per_chunk":meshes,"forbidden_reference_images":forbidden,"texture_dependencies":textures,"plot_size_pass":max(extent[:2])<=30.00001,"ground_center_pass":not bad_center,"chunk_strictly_under_17k_pass":not over,"valid":not over and not forbidden and max(extent[:2])<=30.00001 and not bad_center}
print("PHOTO_CORNER_VALIDATION "+json.dumps(receipt))
if not receipt["valid"]: raise ValueError("photo corner hero-only asset failed plot policy")
