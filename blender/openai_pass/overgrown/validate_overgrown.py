import bpy, json, math, hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
EXPECTED={
 "Tenement":("SiltCourt","ShearedWing","HollowCourt"),
 "CorpTower":("GreyLedger","RivenCrown","FallenConcourse"),
 "FabPlant":("SiltWorks","RailWreck","FurnaceRuin"),
 "MarketArcade":("RootArcade","BrokenWalk","CanopyYard"),
}
PBR=("concrete","brick","zinc","ivory","rust","board")
ALLOWED={"dark","iron","fence","soot","darkglass","water","stem","leaf_a","leaf_b","leaf_c","oldpaint","glow_a",*PBR}
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def components(mesh):
 parents=list(range(len(mesh.vertices)))
 def root(i):
  while parents[i]!=i:
   parents[i]=parents[parents[i]];i=parents[i]
  return i
 for e in mesh.edges:
  a,b=e.vertices; parents[root(a)]=root(b)
 c={}
 for v in mesh.vertices:c.setdefault(root(v.index),[]).append(v.co)
 return list(c.values())
def inspect(kind,v):
 stem=f"{kind}_{v}"; f=ROOT/f"{stem}.fbx"
 bpy.ops.wm.read_factory_settings(use_empty=True)
 assert "FINISHED" in bpy.ops.import_scene.fbx(filepath=str(f),use_custom_normals=True)
 bpy.context.view_layer.update()
 assert all(o.type in {"MESH","EMPTY"} for o in bpy.context.scene.objects)
 low=[math.inf]*3; high=[-math.inf]*3; chunk=[]; mats=set()
 glow=[]; foliage=0; ruins=0; origin_ok=False
 visual_roles=("FracturedMasonry","SlabRemnant","LeaningSlab","PartialFrame","FallenCanopy","FallenStack","ExposedRebar","Rubble")
 for o in bpy.context.scene.objects:
  if o.type!="MESH":continue
  o.data.calc_loop_triangles(); t=len(o.data.loop_triangles)
  assert 0<t<17000,(stem,o.name,t)
  used={m.name for m in o.data.materials if m}; mats.update(used)
  assert used and used<=ALLOWED,(stem,o.name,used)
  if "_Foundation_" in o.name: origin_ok=o.matrix_world.translation.length<.002
  if "_Foliage_" in o.name:
   foliage+=1; assert used<={"stem","leaf_a","leaf_b","leaf_c"}
  if any(role in o.name for role in visual_roles):ruins+=1
  if "glow_a" in used:
   assert used=={"glow_a"} and "SurvivingLamp" in o.name,(stem,o.name,used)
   for c in components(o.data):
    assert len(c)==8,(stem,o.name,"non-box glow component",len(c))
    pts=[o.matrix_world@p for p in c]
    dim=[max(p[k] for p in pts)-min(p[k] for p in pts) for k in range(3)]
    assert max(dim)<1.1 and min(dim)<.15,(stem,dim)
    glow.append([round(x,4) for x in dim])
  for m in o.data.materials:
   if not m or not m.use_nodes:continue
   for n in m.node_tree.nodes:
    if n.type!="BSDF_PRINCIPLED":continue
    e=n.inputs.get("Emission Strength")
    if m.name!="glow_a": assert not e or (not e.is_linked and e.default_value<.0001),(stem,m.name,"unexpected emission")
  for vert in o.data.vertices:
   x=o.matrix_world@vert.co
   for j in range(3):
    assert math.isfinite(x[j])
    low[j]=min(low[j],x[j]); high[j]=max(high[j],x[j])
  uv=len(o.data.uv_layers)
  assert uv>0 or "_Glyph_" in o.name
  chunk.append({"name":o.name,"triangles":t,"materials":sorted(used),"uv_layers":uv})
 assert 1<=len(glow)<=3 and origin_ok and foliage>=3 and ruins>=4,(stem,glow,origin_ok,foliage,ruins)
 assert abs(low[2])<.002 and max(abs(low[0]),abs(low[1]),abs(high[0]),abs(high[1]))<=15.001,(stem,low,high)
 dims=[round(high[j]-low[j],4) for j in range(3)]
 atlas=[f"textures/{k}_{sfx}.png" for k in PBR if k in mats for sfx in ("albedo","normal","roughness")]
 assert all((ROOT/n).read_bytes()[:8]==b"\x89PNG\r\n\x1a\n" for n in atlas)
 fbx_maps=sorted(set(Path(im.filepath.replace("\\","/")).name for im in bpy.data.images if im.source=="FILE"))
 assert all((ROOT/"textures"/m).is_file() for m in fbx_maps),fbx_maps
 previews=[]
 for angle in ("overview","street"):
  path=ROOT/f"{stem}_{angle}.png"
  im=bpy.data.images.load(str(path),check_existing=False)
  assert tuple(im.size)==(780,630)
  arr=list(im.pixels[:])
  assert max(arr[::4])-min(arr[::4])>.11,(stem,"blank")
  bpy.data.images.remove(im)
  previews.append({"file":path.name,"sha256":digest(path)})
 return dict(file=f.name,bytes=f.stat().st_size,sha256=digest(f),
    bounds_min=low,bounds_max=high,dimensions=dims,anchor_at_ground_plot_center=origin_ok,
    max_chunk_tris=max(x["triangles"] for x in chunk),triangles=sum(x["triangles"] for x in chunk),
    mesh_chunks=len(chunk),glow_a_connected_components=len(glow),glow_dimensions=glow,
    separate_foliage_chunks=foliage,ruin_geometry_chunks=ruins,fbx_image_names=fbx_maps,
    intended_maps=atlas,previews=previews,chunks=chunk,physics="Not tested; import anchored and use simple proxy collision.")
items=[]
for kind,variants in EXPECTED.items():
 results=[inspect(kind,v) for v in variants]
 assert len({(tuple(r["dimensions"]),r["triangles"]) for r in results})==3,kind
 for r in results:
  print("PASS",r["file"],r["dimensions"],"tris",r["triangles"],"max",r["max_chunk_tris"],"glow",r["glow_a_connected_components"],flush=True)
 items+=results
assert len(items)==12
(ROOT/"VALIDATION.json").write_text(json.dumps(dict(blender=bpy.app.version_string,models=items,
 emission_source=dict(name="glow_a",linear_rgb=[.94,.84,.59],strength=.44,max_physical_pieces=3,
 warning="FBX may not retain configured emission/roughness; source intent and physical mesh count checked."),
 studio_tested=False,coordinates="One modeling unit per intended stud. Exact Studio scale must be calibrated using 30-stud reference."),indent=2)+"\n",encoding="utf-8")

