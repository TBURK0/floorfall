"""Open exact frozen Parking Structure native, relink 97 canonical texture files by SHA. NO SAVE."""
import hashlib,json,sys
from pathlib import Path
p=Path(__file__).resolve().parent
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
cfg=json.loads((p/'RESTORE_TEXTURE_PATHS.json').read_text())
assert sha(p/'parking_structure_master.blend')==cfg['native_sha256']
assert sha(p/'QA_INDEPENDENT.json')==cfg['qa_sha256']
lookup={r['file']:r for r in cfg['maps']}
assert len(lookup)==97
for fn,r in lookup.items():assert sha(p/fn)==r['sha256'],fn
if '--source-check' in sys.argv:
 print('97 canonical map bytes, exact native and QA pins verified; no Blender')
else:
 import bpy
 bpy.ops.wm.open_mainfile(filepath=str(p/'parking_structure_master.blend'))
 checked={};groups=[bpy.data.collections[x] for x in ('EXPORT_SHELL','EXPORT_INTERIOR','REVIEW_CONTEXT_NOT_EXPORTED')]
 for co in groups:
  for o in co.objects:
   if o.type!='MESH':continue
   for m in o.data.materials:
    if not m or not m.node_tree:continue
    seen=set()
    def visit(node):
     if node in seen:return
     seen.add(node)
     for i in node.inputs:
      for l in i.links:visit(l.from_node)
    for n in m.node_tree.nodes:
     if n.type=='OUTPUT_MATERIAL':visit(n)
    for n in seen:
     if n.type!='TEX_IMAGE' or n.image is None:continue
     im=n.image
     if im.name in checked:continue
     before=im.filepath;fn=Path(before.replace(chr(92),'/')).name;assert fn in lookup,(m.name,before)
     f=p/fn;assert sha(f)==lookup[fn]['sha256']
     im.filepath=str(f);im.reload();assert min(im.size)>0 and Path(bpy.path.abspath(im.filepath)).resolve()==f.resolve()
     checked[im.name]={'original_filepath':before,'restored_file':fn,'sha256':sha(f),'size':list(im.size)}
 assert set(r['restored_file'] for r in checked.values())==set(lookup)
 print('Exact frozen native opened; 97 required canonical textures restored in memory, no save')
 if '--audit-relink' in sys.argv:
  target=p/'QA_CANONICAL_RELINK.json';assert not target.exists()
  target.write_text(json.dumps({'grade':'PASS','native_sha256':sha(p/'parking_structure_master.blend'),'qa_sha256':sha(p/'QA_INDEPENDENT.json'),'actual_relinked_map_count':len(lookup),'actual_image_nodes':checked,'saved':False},indent=2))
