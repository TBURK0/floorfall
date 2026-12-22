import bpy, json, hashlib, math
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parent
NAMES=("Tenement_CinderCourt","CorpTower_Heliostat","FabPlant_Condensate","MarketArcade_MothAlley")
def hashfile(p):
 return hashlib.sha256(p.read_bytes()).hexdigest()
def inspect(name):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 f=ROOT/(name+".fbx")
 assert f.exists(),f
 result=bpy.ops.import_scene.fbx(filepath=str(f),use_custom_normals=True)
 assert "FINISHED" in result
 bpy.context.view_layer.update()
 meshes=[o for o in bpy.context.scene.objects if o.type=="MESH"]
 assert meshes and all(o.type in {"MESH","EMPTY"} for o in bpy.context.scene.objects)
 limits=[[math.inf]*3,[-math.inf]*3]; chunks=[]; mats=set(); roles=Counter()
 for o in meshes:
  me=o.data; me.calc_loop_triangles()
  t=len(me.loop_triangles)
  assert 0<t<17000,(name,o.name,t)
  count=len(me.uv_layers)
  is_glyph="_Glyph_" in o.name
  assert count or is_glyph,(name,o.name,"no UVs on architectural chunk")
  mode="primary proxy candidate" if "PrimaryMassing" in o.name or "Foundation" in o.name or "Bridge_iron" in o.name else "decorative / no collision"
  roles[mode]+=1
  used=[x.name for x in me.materials if x]
  mats.update(used)
  chunks.append({"name":o.name,"triangles":t,"uv_layers":count,"materials":used,"collision_guidance":mode})
  for v in me.vertices:
   p=o.matrix_world@v.co
   for i in range(3):
    assert math.isfinite(p[i])
    limits[0][i]=min(limits[0][i],p[i]); limits[1][i]=max(limits[1][i],p[i])
 xyz=[round(b-a,4) for a,b in zip(*limits)]
 assert max(abs(limits[k][i]) for k in range(2) for i in (0,1))<=15.001,(name,limits)
 assert abs(limits[0][2])<.002,(name,limits)
 assert xyz[2]>16,(name,xyz)
 texture_refs=[]
 for stem in ("concrete","brick","zinc","paint","ivory"):
  if stem in mats:
   for suffix in ("color","roughness","normal"):
    p=ROOT/"textures"/(stem+"_"+suffix+".png")
    assert p.is_file() and p.read_bytes()[:8]==b"\x89PNG\r\n\x1a\n"
    texture_refs.append(str(p.relative_to(ROOT)).replace("\\","/"))
 images=[]
 for im in bpy.data.images:
  if im.source=="FILE":
   path=Path(bpy.path.abspath(im.filepath,library=im.library))
   if not path.is_file() and im.filepath:
    fallback=f.parent/"textures"/Path(im.filepath.replace("\\","/")).name
    path=fallback if fallback.is_file() else path
   images.append({"fbx_path":im.filepath,"file_exists":path.is_file(),"packed":bool(im.packed_file)})
 assert all(p["file_exists"] or p["packed"] for p in images),images
 previews=[]
 for suffix in ("overview","street"):
  p=ROOT/(name+"_"+suffix+".png")
  assert p.is_file(),p
  im=bpy.data.images.load(str(p),check_existing=False)
  assert tuple(im.size)==(840,690),(name,im.size)
  pixels=list(im.pixels[:])  # Sample lit pixels, not just valid header.
  assert max(pixels[::4])-min(pixels[::4])>.12,(name,"blank image")
  previews.append({"file":p.name,"size":[840,690],"sha256":hashfile(p)})
  bpy.data.images.remove(im)
 return {"fbx":f.name,"sha256":hashfile(f),"bytes":f.stat().st_size,
         "bounds_min":[round(v,4) for v in limits[0]],"bounds_max":[round(v,4) for v in limits[1]],
         "dimensions_xyz":xyz,"plot_center_floor_origin":[0,0,0],
         "max_chunk_triangles":max(c["triangles"] for c in chunks),
         "triangles":sum(c["triangles"] for c in chunks),"mesh_chunks":len(chunks),
         "collision_roles":roles,"materials":sorted(mats),"intended_pbr_paths":texture_refs,
         "fbx_images":images,"previews":previews,"chunks":chunks}
out=[]
for n in NAMES:
 r=inspect(n); out.append(r)
 print("PASS",n,r["dimensions_xyz"],r["triangles"],r["max_chunk_triangles"],r["mesh_chunks"],flush=True)
(ROOT/"VALIDATION.json").write_text(json.dumps({"blender":bpy.app.version_string,
 "coordinate_note":"One coordinate unit per intended Roblox stud; Roblox scale and collision not verified.",
 "models":out},indent=2)+"\n",encoding="utf-8")

