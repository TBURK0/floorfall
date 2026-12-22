"""Fresh two-file FBX verification: actual imported mesh, UV, image and route probes."""
import bpy,math,json,hashlib,re
from collections import Counter
from functools import lru_cache
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;M=json.loads((D/"manifest.json").read_text(encoding="utf-8"))
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
roles={}; meshes=[]; failures=[]; binding={}; stats={}
def fail(*a):failures.append(a)
@lru_cache(None)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for role in ("shell","interior"):
 p=D/("siltline_"+role+".fbx")
 pre=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=str(p))
 obs=[o for o in bpy.data.objects if o not in pre and o.type=="MESH"]
 roles[role]=obs;meshes+=obs;stats[role]={"sha256":sha(p),"mesh_count":len(obs),"triangles":0}
 bpy.context.view_layer.update()
 assert obs,role
 for o in obs:
  m=o.data;m.calc_loop_triangles();n=len(m.loop_triangles);stats[role]["triangles"]+=n
  if n>=17000 or not n:fail("tri_limit",o.name,n)
  uv=m.uv_layers.active;badg=0;badu=0
  if uv is None:fail("no_uv",o.name);continue
  for t in m.loop_triangles:
   a,b,c=[o.matrix_world@m.vertices[i].co for i in t.vertices]
   if (b-a).cross(c-a).length<1e-11:badg+=1
   a,b,c=[uv.data[i].uv for i in t.loops];u=b-a;v=c-a
   if not all(math.isfinite(k) for z in (a,b,c) for k in z) or abs(u.x*v.y-u.y*v.x)<1e-12:badu+=1
  if badg or badu:fail("degenerate",o.name,badg,badu)
  for mat in m.materials:
   if not mat or not mat.use_nodes:continue
   row=binding.setdefault(mat.name,[])
   for node in mat.node_tree.nodes:
    if node.type=="TEX_IMAGE" and node.image:
     im=node.image;fp=D/Path(im.filepath).name
     if not fp.is_file() or tuple(im.size)!=(2048,2048):fail("image_binding",mat.name,im.name,str(fp),list(im.size))
     else:
      entry={"file":fp.name,"size":list(im.size),"color_space":im.colorspace_settings.name,"outputs":[[link.to_node.type,link.to_socket.name] for link in node.outputs["Color"].links],"sha256":sha(fp)}
      if entry not in row:row.append(entry)
  pts=[o.matrix_world@v.co for v in m.vertices]
  if any(not all(math.isfinite(x) for x in p) for p in pts):fail("nan_vertex",o.name)
  if any(abs(p[0])>24.03 or abs(p[1])>24.03 or p[2]<-.6 for p in pts):fail("plot_bound",o.name)
 exp=[x for x in M["triangle_audit"].values() if x["role"]==role]
 if stats[role]["triangles"]!=sum(x["triangles"] for x in exp) or len(obs)!=len(exp):fail("author_count_mismatch",role,stats[role],len(exp),sum(x["triangles"] for x in exp))
print("REIMPORT",stats,flush=True)
# actual triangle BVH permits surface, head and obstacle checks in occupied roles.
def tree(obs):
 v=[];f=[]
 for o in obs:
  m=o.data;m.calc_loop_triangles();offset=len(v);v +=[o.matrix_world@z.co for z in m.vertices];f +=[tuple(i+offset for i in t.vertices) for t in m.loop_triangles]
 return BVHTree.FromPolygons(v,f,all_triangles=True)
T=tree(meshes)
walk_results={};tread_results=[];door_results=[];fixtures=[];equipment=[]
def check_point(p,which,allow_support=.045):
 p=Vector(p);origin=p+Vector((0,0,.13))
 hit,n,index,dist=T.ray_cast(origin,Vector((0,0,-1)),.25)
 ground=hit is not None and abs(hit.z-p.z)<allow_support
 head,n,index,dist=T.ray_cast(p+Vector((0,0,.17)),Vector((0,0,1)),1.98)
 clear=head is None
 if not ground or not clear:fail("walk_probe",which,list(p),None if hit is None else list(hit),None if head is None else list(head))
 return (ground,clear)
def sample_segment(a,b,step=.22):
 a,b=Vector(a),Vector(b);dist=(b-a).length;N=max(1,math.ceil(dist/step))
 return [a+(b-a)*i/N for i in range(N+1)]
for name,points in M["declared_routes"].items():
 if name=="stair":continue
 results=[]
 for reverse in (False,True):
  pp=points[::-1] if reverse else points
  for a,b in zip(pp,pp[1:]):
   d=Vector(b)-Vector(a);d.z=0
   if d.length<.0001:continue
   v=Vector((-d.y,d.x,0)).normalized()
   for p in sample_segment(a,b):
    for off in (0,-.26,.26):
     results.append(check_point(p+v*off,name+("_reverse" if reverse else "")))
  # body sweep at z=.5,1.05,1.85, along each sampled step through path width
  for a,b in zip(pp,pp[1:]):
   d=Vector(b)-Vector(a);d.z=0
   if d.length<.0001:continue
   v=Vector((-d.y,d.x,0)).normalized()
   for off in (-.26,0,.26):
    for z in (.50,1.05,1.85):
     a0=Vector(a)+v*off+Vector((0,0,z));b0=Vector(b)+v*off+Vector((0,0,z));dv=b0-a0
     hit,n,i,dis=T.ray_cast(a0,dv.normalized(),dv.length)
     if hit is not None:fail("body_sweep",name,list(a0),list(b0),list(hit))
 walk_results[name]={"samples":len(results),"support_ok":sum(q[0] for q in results),"head_ok":sum(q[1] for q in results)}
# Actual treads across center + near edge footprints, all heights, clear head. Step riser swept locally at lifted z.
sx=-1.52;fy=10.85
for i in range(20):
 y=fy+i*.30;z=(i+1)*.18
 for x in (sx-.34,sx,sx+.34):
  for dy in (-.06,0,.06):
   result=check_point((x,y+dy,z),f"tread_{i+1}");tread_results.append(result)
# First riser, intermediate riser envelope and upper bridge: movement lifted .18 m before each traverse, positive and reverse.
stairs=[(sx,10.35,0)]+[(sx,fy+i*.30,(i+1)*.18) for i in range(20)]+[(sx,16.91,3.60),(sx,17.45,3.60)]
for i,(a,b) in enumerate(zip(stairs,stairs[1:])):
 for x in (sx-.26,sx,sx+.26):
  for h in (.15,.95,1.85):
   high=max(a[2],b[2]);p=Vector((x,a[1],high+h));q=Vector((x,b[1],high+h));dv=q-p
   for u,v in ((p,q),(q,p)):
    d=v-u;hit,n,ix,dist=T.ray_cast(u,d.normalized(),d.length)
    if hit is not None:fail("stair_transition",i,list(u),list(v),list(hit))
for y,z in [(10.35,0),(10.55,0),(16.91,3.60),(17.15,3.60),(17.45,3.60)]:
 for x in (sx-.30,sx,sx+.30):tread_results.append(check_point((x,y,z),"stair_entry_or_landing"))
# Verify portal clearance across actual points, minimum 2.1m.
for marker in [x for x in M["markers"] if x["kind"]=="door"]:
 x,y,z=marker["position_m"];row=[]
 for dx in (-.32,0,.32):
  for zz in (.22,1.,2.1):
   o=Vector((x+dx,y-.44,z+zz));hit,n,i,dis=T.ray_cast(o,Vector((0,1,0)),.88);row.append(hit is None)
 for dx in (-.32,0,.32):
  p=(x+dx,y,z);row.extend(check_point(p,marker["name"]))
 if not all(row):fail("door_portal",marker["name"],row)
 door_results.append({"name":marker["name"],"samples":len(row),"clear":sum(row)})
# Actual grounded donor bounds, selected donor foot probe positions (prop QA local transformed).
def check_support(obs,name,p,d=.18):
 q=tree(obs);hit,n,ix,dis=q.ray_cast(Vector((p[0],p[1],p[2]+.14)),Vector((0,0,-1)),d)
 if hit is None:fail("equipment_support",name,p)
 return hit is not None
floor=tree([o for o in roles["interior"] if o.name.startswith(("Process_floor","Annex_floor"))])
def floor_z(p):
 h,n,i,d=floor.ray_cast(Vector((p[0],p[1],.15)),Vector((0,0,-1)),.3)
 return None if h is None else h.z
for k,y in enumerate((-9.3,-4.8,-.3)):
 obs=[o for o in roles["interior"] if o.name.startswith("Conveyor_%02d_"%k)]
 if len(obs)!=2:fail("conveyor_parts",k,len(obs));continue
 b0=min((o.matrix_world@v.co).z for o in obs for v in o.data.vertices)
 if not -.015<b0<.04:fail("conveyor_grade",k,b0)
 ok=[]
 for dx in (-1.81,-.61,.64,1.8):
  for dy in (-.43,.43):
   p=(-6.2-dy,y+dx,0);ok.append(check_support(obs,f"conveyor{k}",p))
   if floor_z(p) is None:fail("conveyor_floor",k,p)
 equipment.append({"name":"Conveyor_"+str(k),"foot_checks":len(ok),"passed":sum(ok),"min_z":b0})
obs=[o for o in roles["interior"] if o.name.startswith("Sorter_00_")]
if len(obs)!=2:fail("sorter_parts",len(obs))
else:
 b0=min((o.matrix_world@v.co).z for o in obs for v in o.data.vertices);ok=[]
 for x in (-.78,.78):
  for y in (-.53,.53):
   p=(-6.2+x,3+y,.01);ok.append(check_support(obs,"sorter",p))
   if floor_z(p) is None:fail("sorter_floor",p)
 equipment.append({"name":"Sorter","foot_checks":len(ok),"passed":sum(ok),"min_z":b0})
obs=[o for o in roles["interior"] if o.name.startswith("Transfer_leg_foot")]
if not obs:fail("transfer_foot_absent")
else:
 ok=[]
 for x in (3.10,4.00):
  for y in (-6.30,-5.39,-4.51,-3.60):
   p=(x,y,0);ok.append(check_support(obs,"transfer",p));g=floor_z(p)
   if g is None or abs(g)>0.04:fail("transfer_floor",p,g)
 equipment.append({"name":"Transfer station","foot_checks":len(ok),"passed":sum(ok)})
# Practical glows have actual matching geometry/material and a housing plus hangers.
for q in M["markers"]:
 if q["kind"]!="pale-yellow practical":continue
 nn=q["name"];obs=[o for o in meshes if o.name==nn];base=nn.removesuffix("_glow");housing=[o for o in meshes if o.name.startswith(base+"_housing")];hangers=[o for o in meshes if o.name.startswith(base+"_hangers")]
 if not(obs and housing and hangers):fail("missing_practical",nn,len(obs),len(housing),len(hangers));continue
 o=obs[0];p=Vector(q["position_m"]);verts=[o.matrix_world@v.co for v in o.data.vertices]
 if any(not min(v[k] for v in verts)-.02<=p[k]<=max(v[k] for v in verts)+.02 for k in range(3)):fail("glow_marker_alignment",nn,list(p))
 emissive=any(mat.use_nodes and (mat.node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"].default_value>0) for mat in o.data.materials if mat and mat.node_tree.nodes.get("Principled BSDF"))
 if not emissive:fail("glow_material",nn)
 # confirmed hanger spans from actual fixture to bearing overhead geometry, proximity at top
 hv=[h.matrix_world@v.co for h in hangers for v in h.data.vertices];top=max(v.z for v in hv)
 near=[v for v in hv if v.z>=top-.02]
 hx=sum(v.x for v in near)/len(near);hy=sum(v.y for v in near)/len(near)
 # use bracket endpoints (hangers split across two x), probe last-contact upward or downward within 0.12m.
 connected=[]
 non_fixture=tree([o for o in meshes if not o.name.startswith(base)])
 for x in (min(v.x for v in near)+.02,max(v.x for v in near)-.02):
  p0=Vector((x,hy,top-.035));h,n,i,d=non_fixture.ray_cast(p0,Vector((0,0,1)),.16);connected.append(h is not None)
 if not all(connected):fail("hanger_overhead_attach",nn,top,connected)
 fixtures.append({"name":nn,"emissive":emissive,"hanger_overhead_attach":connected})
# Must have actual directly-bound basecolor/roughness & tangent normal textures on key PBR surfaces.
for prefix in ("Damp precast","Corroded steel","Composite cladding","Cement ribs","Old olive steel","Wet asphalt"):
 mats=[(k,v) for k,v in binding.items() if k.startswith(prefix)]
 if not mats:fail("missing_pbr_material",prefix);continue
 for k,v in mats:
  targets={pair[1] for a in v for pair in a["outputs"]}
  if not {"Base Color","Roughness","Color"}.issubset(targets):fail("pbr_direct_bindings",k,list(targets))
# All three conveyor instances must retain identical face-material signatures after fresh export/import.
material_signatures={}
for k in range(3):
 row={}
 for kind in ("rounded","steelwork"):
  obs=[o for o in roles["interior"] if o.name.startswith("Conveyor_%02d_"%k) and kind in o.name]
  if len(obs)!=1:fail("material_copy_name",k,kind,len(obs));continue
  o=obs[0];m=o.data
  counts=Counter()
  for pol in m.polygons:
   slot=pol.material_index
   if slot>=len(m.materials) or m.materials[slot] is None:fail("unassigned_donor_material",o.name,slot);continue
   name=re.sub(r"\.\d{3}$","",m.materials[slot].name)
   counts[name]+=len(pol.vertices)-2
  row[kind]=dict(counts)
  if len(counts)<2:fail("donor_material_collapse",o.name,dict(counts))
 material_signatures[str(k)]=row
 if k and row!=material_signatures["0"]:fail("instance_material_signature_mismatch",k,row,material_signatures["0"])
out={"donor_material_signatures":material_signatures,"state":"PASS" if not failures else "FAIL","roles":stats,"max_triangles":max(len(o.data.loop_triangles) for o in meshes),"walk_results":walk_results,"treads":{"probes":len(tread_results),"supported":sum(p[0] for p in tread_results),"clear":sum(p[1] for p in tread_results)},"doors":door_results,"equipment":equipment,"fixtures":fixtures,"bound_images":binding,"failures":failures}
p=D/"fresh_reimport.json";assert not p.exists();p.write_text(json.dumps(out,indent=2),encoding="utf-8")
print("QA_SUMMARY",out["state"],"failure_count",len(failures),"routes",walk_results,"treads",out["treads"],"doors",door_results,"equipment",equipment,"fixtures",fixtures,flush=True)
print("FIRST_FAILURES",failures[:12],flush=True)
