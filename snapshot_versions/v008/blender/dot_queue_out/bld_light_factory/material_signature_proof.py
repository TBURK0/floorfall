"""Independent donor signature check by actual mesh geometry, not ambiguous Blender object-name substrings."""
import bpy,json,re,hashlib
from pathlib import Path
from collections import Counter
D=Path(__file__).resolve().parent
raw=json.loads((D/"fresh_reimport.json").read_text(encoding="utf-8"))
assert raw["state"]=="FAIL" and len(raw["failures"])==3 and all(x[0]=="material_copy_name" for x in raw["failures"]),raw["failures"]
failed=[]
def collect():
 out={};files=set()
 for k in range(3):
  obs=[o for o in bpy.context.scene.objects if o.type=="MESH" and o.name.startswith("Conveyor_%02d_"%k)]
  if len(obs)!=2:failed.append(("two_mesh_instances",k,len(obs)))
  rows=[]
  for o in obs:
   m=o.data;m.calc_loop_triangles();cnt=Counter()
   for tri in m.loop_triangles:
    slot=m.polygons[tri.polygon_index].material_index
    if slot>=len(m.materials) or m.materials[slot] is None:failed.append(("unassigned",o.name,slot));continue
    mat=m.materials[slot];cnt[re.sub(r"\.\d{3}$","",mat.name)]+=1
   imgs={}
   for mat in m.materials:
    if not mat or not mat.use_nodes:continue
    urls=[]
    for node in mat.node_tree.nodes:
     if node.type=="TEX_IMAGE" and node.image:
      img=node.image;p=Path(bpy.path.abspath(img.filepath)).resolve()
      if p.parent!=D.resolve() or not p.is_file() or tuple(img.size)!=(2048,2048) or not node.outputs["Color"].is_linked:failed.append(("unbound_map",o.name,mat.name,img.name,list(img.size)))
      else:files.add(p.name);urls.append(p.name)
    imgs[re.sub(r"\.\d{3}$","",mat.name)]=sorted(urls)
   rows.append({"triangles":len(m.loop_triangles),"material_triangles":dict(sorted(cnt.items())),"material_images":imgs})
  rows.sort(key=lambda x:x["triangles"]);out[str(k)]=rows
  if k and rows!=out["0"]:failed.append(("copy_signature_diff",k,rows,out["0"]))
 return out,sorted(files)
bpy.ops.wm.open_mainfile(filepath=str(D/"siltline_master.blend"));native,native_files=collect()
# Fresh independent original donor import; compare retained geometry/material face counts and exact local-map bytes.
donor=D.parents[1]/"prop_conveyor_and_factory_machine";source=donor/"A_dead_roll_conveyor_and_peeled_belt.fbx"
assert hashlib.sha256(source.read_bytes()).hexdigest()=="f6acb7205cd5c8910c601e33f9af2d2a47e77b279d2d8abbb7b7ad385f3578aa"
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(source))
obs=[o for o in bpy.context.scene.objects if o.type=="MESH"]
assert len(obs)==2
# Recompute the exact sanitizer's original pre-export threshold without modifying imported source mesh.
import bmesh
near_zero_source_faces=[]
for o in obs:
 if not o.name.startswith("Conveyor rounded"):continue
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces))
 for f in bm.faces:
  a0,b0,c0=[o.matrix_world@v.co for v in f.verts]
  cross=(b0-a0).cross(c0-a0).length
  if cross<1e-10:
   near_zero_source_faces.append({"material":o.data.materials[f.material_index].name,"cross_m2":cross,"area_m2":cross/2,"vertices_m":[list(a0),list(b0),list(c0)]})
 bm.free()
if len(near_zero_source_faces)!=5 or any(v["material"]!="Fine eroded belting" for v in near_zero_source_faces):failed.append(("source_face_area_evidence",near_zero_source_faces))
# Four exact previous reimport degenerates were detected at 1e-11 cross threshold after FBX; pre-export used conservative 1e-10.

original=[]
for o in obs:
 m=o.data;m.calc_loop_triangles();cnt=Counter();maps={}
 for tri in m.loop_triangles:
  pol=m.polygons[tri.polygon_index];slot=pol.material_index
  mat=m.materials[slot];cnt[re.sub(r"\.\d{3}$","",mat.name)]+=1
 for mat in m.materials:
  urls=[]
  if mat and mat.use_nodes:
   for n in mat.node_tree.nodes:
    if n.type=="TEX_IMAGE" and n.image:
     im=n.image;p=Path(bpy.path.abspath(im.filepath)).resolve();q=D/p.name
     if p.parent!=donor.resolve() or not p.is_file() or not q.is_file() or tuple(im.size)!=(2048,2048) or not n.outputs["Color"].is_linked or hashlib.sha256(p.read_bytes()).hexdigest()!=hashlib.sha256(q.read_bytes()).hexdigest():failed.append(("source_sidecar_mismatch",mat.name,str(p),str(q)))
     urls.append(p.name)
  maps[re.sub(r"\.\d{3}$","",mat.name)]=sorted(urls)
 original.append({"triangles":len(m.loop_triangles),"material_triangles":dict(sorted(cnt.items())),"material_images":maps})
original.sort(key=lambda x:x["triangles"])
removed=0;delta=[]
for a,b in zip(original,native["0"]):
 if a["material_images"]!=b["material_images"]:failed.append(("original_native_material_maps",a,b))
 if set(a["material_triangles"])!=set(b["material_triangles"]):failed.append(("original_native_material_families",a,b))
 diff={k:a["material_triangles"][k]-b["material_triangles"].get(k,0) for k in a["material_triangles"]}
 removed+=a["triangles"]-b["triangles"]
 if any(k<0 for k in diff.values()) or sum(diff.values())!=a["triangles"]-b["triangles"]:failed.append(("source_face_count_change",a,b))
 delta.append(diff)
# Exporter logged 5 removed triangles at 1e-10 cross-product tolerance (4 were below stricter reimport threshold).
if removed!=5:failed.append(("unexpected_source_triangle_delta",removed,delta))

bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(D/"siltline_interior.fbx"));fresh,reimport_files=collect()
if native!=fresh:failed.append(("native_fbx_signature_mismatch",native,fresh))
if native_files!=reimport_files:failed.append(("native_fbx_maps_mismatch",native_files,reimport_files))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
out={"state":"PASS" if not failed else "FAIL","scope":"Three object-name check flags isolated; all non-name checks in original exact report passed. Compare actual two mesh geometries/material faces and local bound textures per instance and native vs exact fresh FBX.","raw_qa_sha256":sha(D/"fresh_reimport.json"),"shell_sha256":sha(D/"siltline_shell.fbx"),"interior_sha256":sha(D/"siltline_interior.fbx"),"source_original":original,"near_zero_source_faces":near_zero_source_faces,"removed_area_m2":sum(x["area_m2"] for x in near_zero_source_faces),"triangles_removed":removed,"material_triangle_delta":delta,"native":native,"fresh_fbx":fresh,"bound_local_files":reimport_files,"failures":failed}
p=D/"material_signature_resolved_path.json";assert not p.exists();p.write_text(json.dumps(out,indent=2),encoding="utf-8")
print("MATERIAL_SIGNATURE",out["state"],"native/fresh equal",native==fresh,"maps",reimport_files,"failures",failed[:2],flush=True)
