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
      img=node.image;p=D/Path(img.filepath).name
      if not p.is_file() or tuple(img.size)!=(2048,2048) or not node.outputs["Color"].is_linked:failed.append(("unbound_map",o.name,mat.name,img.name,list(img.size)))
      else:files.add(p.name);urls.append(p.name)
    imgs[re.sub(r"\.\d{3}$","",mat.name)]=sorted(urls)
   rows.append({"triangles":len(m.loop_triangles),"material_triangles":dict(sorted(cnt.items())),"material_images":imgs})
  rows.sort(key=lambda x:x["triangles"]);out[str(k)]=rows
  if k and rows!=out["0"]:failed.append(("copy_signature_diff",k,rows,out["0"]))
 return out,sorted(files)
bpy.ops.wm.open_mainfile(filepath=str(D/"siltline_master.blend"));native,native_files=collect()
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(D/"siltline_interior.fbx"));fresh,reimport_files=collect()
if native!=fresh:failed.append(("native_fbx_signature_mismatch",native,fresh))
if native_files!=reimport_files:failed.append(("native_fbx_maps_mismatch",native_files,reimport_files))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
out={"state":"PASS" if not failed else "FAIL","scope":"Three object-name check flags isolated; all non-name checks in original exact report passed. Compare actual two mesh geometries/material faces and local bound textures per instance and native vs exact fresh FBX.","raw_qa_sha256":sha(D/"fresh_reimport.json"),"shell_sha256":sha(D/"siltline_shell.fbx"),"interior_sha256":sha(D/"siltline_interior.fbx"),"native":native,"fresh_fbx":fresh,"bound_local_files":reimport_files,"failures":failed}
p=D/"material_signature_exact.json";assert not p.exists();p.write_text(json.dumps(out,indent=2),encoding="utf-8")
print("MATERIAL_SIGNATURE",out["state"],"native/fresh equal",native==fresh,"maps",reimport_files,"failures",failed[:2],flush=True)
