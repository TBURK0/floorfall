"""One bounded physical support repair from exact pinned native; no map copying or changes to previous files."""
import bpy,json,hashlib,math
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(D/"ashgate_scrap_master.blend")=="b9611f0ec3f5b903cca4567658f649acaea65b7ebbd09f3e491bf58bfba5e7ac"
assert sha(D/"ashgate_scrap_site.fbx")=="72185018f06056cc5b9079719f8e18623dfcd041fefe026abe5cc88ea10fa1c4"
assert sha(D/"fresh_reimport_ashgate.json")=="230c58a2e29dd35d630a50182f9ce1b2ba0785e94c4dd8544ef4a3f27bd9cd4d"
M=json.loads((D/"manifest.json").read_text(encoding="utf-8"))
bpy.ops.wm.open_mainfile(filepath=str(D/"ashgate_scrap_master.blend"));S=bpy.context.scene
old=[o for o in S.objects if o.type=="MESH" and o.name.startswith("Beam_end_exposed_rebar")]
assert len(old)==1,[(o.name) for o in old]
# Remove only the old in-memory mesh from the new repair copy; saved original never modified.
name=old[0].name;mat=old[0].data.materials[0];bpy.data.objects.remove(old[0],do_unlink=True)
def rod_data(a,b,r,N=12):
 a,b=Vector(a),Vector(b);d=(b-a).normalized();u=d.cross(Vector((0,0,1)))
 if u.length<.001:u=d.cross(Vector((0,1,0)))
 u.normalize();w=d.cross(u)
 v=[tuple(p+r*(u*math.cos(k*math.tau/N)+w*math.sin(k*math.tau/N))) for p in (a,b) for k in range(N)]
 f=[tuple(range(N-1,-1,-1)),tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
 return v,f
def create(n,rods):
 verts=[];faces=[]
 for a,b,r,N in rods:
  v,f=rod_data(a,b,r,N);k=len(verts);verts+=v;faces +=[tuple(i+k for i in q) for q in f]
 m=bpy.data.meshes.new(n);m.from_pydata(verts,[],faces);m.update();o=bpy.data.objects.new(n,m);S.collection.objects.link(o);m.materials.append(mat)
 UV=m.uv_layers.new(name="MetricUV");rep=mat.get("repeat_m",2.)
 for face in m.polygons:
  ax=max(range(3),key=lambda i:abs(face.normal[i]));a,b=[i for i in range(3) if i!=ax]
  for li in face.loop_indices:
   p=m.vertices[m.loops[li].vertex_index].co;UV.data[li].uv=(p[a]/rep+.19,p[b]/rep+.37)
 return o
# Identical visible rod ends; physically embed their starts into the true existing beam.
rr=[]
for a,b in [(-3.8,.1),(.1,3.8),(16.4,20.5)]:
 for x in (a+.12,b-.12):
  for j in range(3):rr.append(((x,-9.72+j*.04,3.77),(x+.25,-9.22+j*.075,3.68+.03*j),.017,9))
create(name,rr)
# Actual side bearing beams run between the canopy columns, transferring overhead lamp load.
create("North_canopy_side_bearings",[((x,7.65,3.37),(x,10.45,3.37),.095,14) for x in (-2.5,3.3)])
create("North_canopy_cross_bearings",[((-2.5,y,3.37),(3.3,y,3.37),.09,14) for y in (7.65,10.45)])
# Ledge braces overlap wall at rear and actual concrete ivy ledge at forward endpoint.
create("Ivy_ledge_true_wall_braces",[((x,10.79,3.18),(x,10.59,3.54),.056,14) for x in (-20.68,-19.52)])
bpy.context.view_layer.update()
obs=[o for o in S.objects if o.type=="MESH" and not o.hide_render and not o.hide_viewport];assert len(obs)==180,len(obs)
audit={}
for o in obs:
 me=o.data;me.calc_loop_triangles();n=len(me.loop_triangles);assert 0<n<17000
 uv=me.uv_layers.active;assert uv
 badg=badu=0
 for t in me.loop_triangles:
  u,v,w=[o.matrix_world@me.vertices[i].co for i in t.vertices]
  if (v-u).cross(w-u).length<1e-11:badg+=1
  u,v,w=[uv.data[i].uv for i in t.loops];a=v-u;b=w-u
  if abs(a.x*b.y-a.y*b.x)<1e-12:badu+=1
 assert not (badg or badu),(o.name,badg,badu)
 audit[o.name]={"triangles":n,"degenerate_geometry":badg,"degenerate_uv":badu}
# All decoded live native maps must point to already-held exact local bytes. No new texture creation or copying.
maps={}
for o in obs:
 for m in o.data.materials:
  if not m or not m.use_nodes:continue
  for nd in m.node_tree.nodes:
   if nd.type=="TEX_IMAGE" and nd.image:
    im=nd.image;p=Path(bpy.path.abspath(im.filepath)).resolve()
    assert p.parent==D.resolve() and p.is_file() and tuple(im.size)==(2048,2048),(im.name,p)
    assert M["source_sha256"].get(p.name)==sha(p),(p,M["source_sha256"].get(p.name),sha(p))
    maps[p.name]=sha(p);im.filepath=str(p)
assert len(maps)==67,len(maps)
bpy.ops.object.select_all(action="DESELECT")
for o in obs:o.select_set(True)
bpy.context.view_layer.objects.active=obs[0]
p=D/"ashgate_scrap_repair_site.fbx";assert not p.exists()
bpy.ops.export_scene.fbx(filepath=str(p),use_selection=True,object_types={"MESH"},axis_forward="-Y",axis_up="Z",apply_unit_scale=True,path_mode="RELATIVE",embed_textures=False)
for im in bpy.data.images:
 if im.source=="FILE":
  path=Path(bpy.path.abspath(im.filepath)).resolve()
  if path.parent==D.resolve() and path.is_file():im.filepath="//"+path.name
p=D/"ashgate_scrap_repair_master.blend";assert not p.exists();bpy.ops.wm.save_as_mainfile(filepath=str(p))
M["mesh_audit"]=audit;M["state"]="one targeted physical support repair; fresh reimport pending";M["prior_failed_fbx_sha256"]="72185018f06056cc5b9079719f8e18623dfcd041fefe026abe5cc88ea10fa1c4";M["prior_failed_qa_sha256"]="230c58a2e29dd35d630a50182f9ce1b2ba0785e94c4dd8544ef4a3f27bd9cd4d"
M["technical_repair_changes"]=["rebar starts extended into existing beam, visible terminal ends preserved","canopy side and cross bearing beams connect all roof/lamp endpoints to real standing columns","two true ivy ledge wall braces","all 67 already-existing texture sidecars unchanged"]
p=D/"manifest_repair.json";assert not p.exists();p.write_text(json.dumps(M,indent=2),encoding="utf-8")
print("REPAIR_AUTHOR",len(obs),sum(x["triangles"] for x in audit.values()),"max",max(x["triangles"] for x in audit.values()),"maps_reused",len(maps),flush=True)
