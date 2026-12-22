"""Fresh independent Ashgate outdoor FBX geometry, local bindings, actual support/clearance and structure-contact probes."""
import bpy,math,json,hashlib
from pathlib import Path
from collections import defaultdict
from functools import lru_cache
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;M=json.loads((D/"manifest_repair.json").read_text(encoding="utf-8"))
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
p=D/"ashgate_scrap_repair_site.fbx";bpy.ops.import_scene.fbx(filepath=str(p));bpy.context.view_layer.update()
obs=[o for o in S.objects if o.type=="MESH"];assert obs
failed=[];rows={};bindings={};maxtri=0;total=0;support=[];route_results={};donors=[]
def fail(*x):failed.append(x)
@lru_cache(None)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for o in obs:
 m=o.data;m.calc_loop_triangles();n=len(m.loop_triangles);total+=n;maxtri=max(maxtri,n);uv=m.uv_layers.active;badg=badu=0
 if not uv:fail("no_uv",o.name);continue
 for t in m.loop_triangles:
  a,b,c=[o.matrix_world@m.vertices[i].co for i in t.vertices]
  if (b-a).cross(c-a).length<1e-11:badg+=1
  a,b,c=[uv.data[i].uv for i in t.loops];u=b-a;v=c-a
  if not all(math.isfinite(float(k)) for z in (a,b,c) for k in z) or abs(u.x*v.y-u.y*v.x)<1e-12:badu+=1
 rows[o.name]={"triangles":n,"bad_geometry":badg,"bad_uv":badu}
 if not 0<n<17000 or badg or badu:fail("geometry",o.name,n,badg,badu)
 for v in m.vertices:
  w=o.matrix_world@v.co
  if not all(math.isfinite(k) for k in w) or abs(w.x)>24.025 or abs(w.y)>12.025 or w.z<-.45:fail("plot_bounds",o.name,list(w));break
 for mat in m.materials:
  if not mat or not mat.use_nodes:continue
  rr=bindings.setdefault(mat.name,[])
  for node in mat.node_tree.nodes:
   if node.type!="TEX_IMAGE" or not node.image:continue
   im=node.image;pp=Path(bpy.path.abspath(im.filepath)).resolve()
   if pp.parent!=D.resolve() or not pp.is_file() or tuple(im.size)!=(2048,2048):fail("map_path_size",o.name,mat.name,str(pp),list(im.size));continue
   links=[[l.to_node.type,l.to_socket.name] for l in node.outputs["Color"].links]
   # alpha linking can come from the Alpha output itself; actual image must participate in a material graph.
   al=[[l.to_node.type,l.to_socket.name] for l in node.outputs["Alpha"].links]
   if not links and not al:fail("map_unlinked",o.name,mat.name,pp.name)
   if M["source_sha256"].get(pp.name)!=sha(pp):fail("bound_map_manifest_hash",mat.name,pp.name,sha(pp),M["source_sha256"].get(pp.name))
   row={"file":pp.name,"hash":sha(pp),"size":list(im.size),"colorspace":im.colorspace_settings.name,"color_targets":links,"alpha_targets":al}
   if row not in rr:rr.append(row)
if len(obs)!=len(M["mesh_audit"]) or total!=sum(x["triangles"] for x in M["mesh_audit"].values()):fail("author_totals",len(obs),total,len(M["mesh_audit"]),sum(x["triangles"] for x in M["mesh_audit"].values()))
if S.unit_settings.system!="METRIC" or abs(S.unit_settings.scale_length-1)>.001:fail("metric_units",S.unit_settings.system,S.unit_settings.scale_length)
for prefix in ("Ashgate dark Asphalt02","Damp precast","Corroded steel","Composite cladding","Cement ribs","Old olive steel","Compacted dirty aggregate"):
 mm=[(k,v) for k,v in bindings.items() if k.startswith(prefix)]
 if not mm:fail("missing_pbr",prefix);continue
 for k,v in mm:
  targets={x[1] for z in v for x in z["color_targets"]}
  if not {"Base Color","Roughness","Color"}.issubset(targets):fail("pbr_map_links",k,list(targets))
print("IMPORT",len(obs),total,maxtri,"map_files",len({z["file"] for x in bindings.values() for z in x}),flush=True)
# BVH of real world mesh geometry used by all probes.
def tree_objs(objects):
 verts=[];faces=[]
 for o in objects:
  m=o.data;m.calc_loop_triangles();off=len(verts)
  verts +=[o.matrix_world@v.co for v in m.vertices];faces +=[tuple(off+i for i in t.vertices) for t in m.loop_triangles]
 return BVHTree.FromPolygons(verts,faces,all_triangles=True)
ALL=tree_objs(obs)
grade_prefix=("Lot_continuous_grade","Contaminated_edge_apron","Repair_bench_bearing_apron")
ground_obs=[o for o in obs if o.name.startswith(grade_prefix)]
assert ground_obs;GROUND=tree_objs(ground_obs)
def ground(x,y):
 a,n,i,d=GROUND.ray_cast(Vector((x,y,.24)),Vector((0,0,-1)),.65)
 return None if a is None else a.z
def probe(x,y,z,name,offset):
 q=Vector((x,y,z+.17));g,n,i,d=ALL.ray_cast(q,Vector((0,0,-1)),.35)
 if g is None:fail("route_unsupported",name,x,y,z,offset);return None
 if abs(g.z-z)>.07:fail("route_grade_step",name,x,y,z,g.z,offset)
 head,n,i,d=ALL.ray_cast(Vector((x,y,g.z+.12)),Vector((0,0,1)),2.05)
 if head is not None:fail("route_headroom",name,x,y,g.z,list(head),offset)
 return g.z
# Both directions, five paths across 2.5m width, max sample spacing .18m.
for name,points in M["declared_routes"].items():
 count=0;step_count=0;sweeps=0;before=len(failed);maxstep=0
 for reverse in (False,True):
  path=points[::-1] if reverse else points
  for a,b in zip(path,path[1:]):
   A=Vector(a);B=Vector(b);d=B-A;d.z=0
   if d.length<1e-6:continue
   v=Vector((-d.y,d.x,0)).normalized();N=max(1,math.ceil(d.length/.18))
   for offset in (-1.25,-.625,0,.625,1.25):
    zs=[];pts=[]
    for j in range(N+1):
     p=A.lerp(B,j/N)+v*offset;z=probe(p.x,p.y,p.z,name,offset);count+=1
     if z is not None:zs.append(z);pts.append(Vector((p.x,p.y,z)))
     else:zs.append(None);pts.append(None)
    for zz0,zz1,q0,q1 in zip(zs,zs[1:],pts,pts[1:]):
     if q0 is None or q1 is None:continue
     step_count+=1;dz=abs(zz1-zz0);maxstep=max(maxstep,dz)
     if dz>.075:fail("route_step_height",name,dz,list(q0),list(q1))
     for h in (.18,.58,1.15,1.95):
      u=Vector((q0.x,q0.y,max(zz0,zz1)+h));v2=Vector((q1.x,q1.y,max(zz0,zz1)+h));ray=v2-u
      if ray.length<1e-7:continue
      hit,n,i,dist=ALL.ray_cast(u,ray.normalized(),ray.length);sweeps+=1
      if hit is not None:fail("route_sweep",name,offset,h,list(u),list(v2),list(hit))
 route_results[name]={"width_m":2.5,"both_directions":True,"point_probes":count,"steps":step_count,"max_step_m":maxstep,"body_sweeps":sweeps,"failures":len(failed)-before}
# Connected triangle components for actual support/beam/fragment checks.
def components(o):
 me=o.data;me.calc_loop_triangles();parents=list(range(len(me.vertices)))
 def find(i):
  while parents[i]!=i:parents[i]=parents[parents[i]];i=parents[i]
  return i
 def union(i,j):
  a,b=find(i),find(j)
  if a!=b:parents[a]=b
 for e in me.edges:union(e.vertices[0],e.vertices[1])
 groups=defaultdict(list)
 for t in me.loop_triangles:groups[find(t.vertices[0])].append(tuple(t.vertices))
 out=[]
 for fs in groups.values():
  old={};v=[];f=[]
  for tri in fs:
   idx=[]
   for i in tri:
    if i not in old:old[i]=len(v);v.append(o.matrix_world@me.vertices[i].co)
    idx.append(old[i])
   f.append(tuple(idx))
  out.append((v,f))
 return out
def comps(prefix):
 return [(o.name,V,F) for o in obs if o.name.startswith(prefix) for V,F in components(o)]
def contact(V,F,T,tolerance=.045):
 tt=BVHTree.FromPolygons(V,F,all_triangles=True)
 if tt.overlap(T):return True,0.
 best=1000.
 for p in V:
  q,n,i,d=T.find_nearest(p)
  if q is not None:best=min(best,d)
 return best<=tolerance,best
def contact_groups(label,subject,targets,required=1,tolerance=.045):
 SS=comps(subject);Ts=[]
 for t in targets:
  for n,V,F in comps(t):Ts.append((n,BVHTree.FromPolygons(V,F,all_triangles=True)))
 if not SS or not Ts:fail("contact_group_missing",label,len(SS),len(Ts));return
 result=[]
 for oid,V,F in SS:
  hits=[];nearest=1000
  for n,T in Ts:
   yes,d=contact(V,F,T,tolerance);nearest=min(nearest,d)
   if yes:hits.append(n)
  if len(hits)<required:fail("contact_count",label,oid,len(hits),required,nearest)
  result.append({"subject":oid,"contacts":len(hits),"nearest_m":nearest})
 support.append({"group":label,"components":len(SS),"required_contacts_each":required,"result":result})
# Each rebar/fragment/leaning slab and bearing member is independently checked through actual mesh surface contact.
contact_groups("lean_panels_shoe","Collapsed_precast_panel",["Panel_ground_bearing_shoe"],1,.03)
contact_groups("lean_panels_wall","Collapsed_precast_panel",["Broken_south_party_wall"],1,.045)
contact_groups("panel_rebar","Embedded_panel_rebar",["Collapsed_precast_panel"],1,.035)
contact_groups("fragment_rebar","Embedded_fragment_rebar",["Visible_broken_panel_aggregate"],1,.035)
contact_groups("aggregate_on_panel","Exposed_surface_aggregate",["Collapsed_precast_panel"],1,.035)
contact_groups("cantilever_pieces","Broken_cantilever_floor_remnant",["Remaining_frame_beam"],1,.035)
contact_groups("cantilever_exposed_steel","Cantilever_snapped_steel",["Broken_cantilever_floor_remnant"],1,.04)
contact_groups("frame_beam","Remaining_frame_beam",["Remaining_structural_column"],2,.035)
contact_groups("frame_rebar","Beam_end_exposed_rebar",["Remaining_frame_beam"],1,.035)
contact_groups("gate_header","Gate_supported_header",["Salvage_gate_pier"],2,.035)
contact_groups("foreground_roof_support","Foreground_repair_beam",["Foreground_repair_portal"],2,.045)
contact_groups("foreground_roof_panels","Foreground_patch_awning",["Foreground_repair_beam"],1,.035)
contact_groups("north_roof_panels","North_awning_repaired_panels",["Repair_lamp_overhead_beam"],1,.04)
contact_groups("north_new_side_bearing","North_canopy_side_bearings",["North_repair_column"],2,.035)
contact_groups("north_new_cross_bearing","North_canopy_cross_bearings",["North_repair_column"],2,.035)
contact_groups("north_light_bearing_beam","Repair_lamp_overhead_beam",["North_canopy_side_bearings"],2,.035)
contact_groups("ivy_braces_wall","Ivy_ledge_true_wall_braces",["North_battered_service_wall"],1,.045)
contact_groups("ivy_braces_ledge","Ivy_ledge_true_wall_braces",["North_service_ivy_Old moss cement"],1,.045)
contact_groups("utility_crossarm","Utility_crossarm",["Utility_mast"],1,.04)
# Grounded actual rubble pieces: test each low vertex band's proximity to real grade instead of visual guesses.
for prefix in ("True_angular_concrete_spalls","Ragged_aggregate_cluster","Visible_broken_panel_aggregate"):
 rr=[]
 for name,V,F in comps(prefix):
  low=min(v.z for v in V);points=[v for v in V if v.z<=low+.035];gaps=[]
  for p in points:
   z=ground(p.x,p.y)
   if z is not None:gaps.append(p.z-z)
  ok=bool(gaps) and min(abs(z) for z in gaps)<=.065
  if not ok:fail("ground_fragment_contact",prefix,name,low,gaps)
  rr.append({"name":name,"closest_grade_gap":None if not gaps else min(abs(z) for z in gaps),"pass":ok})
 support.append({"group":prefix,"components":len(rr),"result":rr})
# Every placed donor package ground or wall bearing via exact transformed vertex coordinates.
wall=tree_objs([o for o in obs if o.name.startswith("North_battered_service_wall")])
for q in M["donor_receipts"]:
 name=q["label"];oo=[o for o in obs if o.name.startswith(name+"_")]
 if not oo:fail("donor_missing",name);continue
 vv=[o.matrix_world@v.co for o in oo for v in o.data.vertices];lo=min(v.z for v in vv)
 if name=="North_service_ivy":
  ledge=[o for o in oo if o.name.startswith("North_service_ivy_Old moss cement")]
  braces=[o for o in obs if o.name.startswith("Ivy_ledge_true_wall_braces")]
  assert len(ledge)==1 and braces,(name,len(ledge),len(braces))
  tree_ledge=tree_objs(ledge);tree_brace=tree_objs(braces)
  # Actual intersecting surfaces and brace-wall contact, never an outermost-point-inside-wall heuristic.
  wall_pairs=len(tree_ledge.overlap(wall));brace_pairs=len(tree_ledge.overlap(tree_brace));anchor_pairs=len(tree_brace.overlap(wall))
  checks=[0.] if (wall_pairs>0 or (brace_pairs>0 and anchor_pairs>0)) else []
  ok=bool(checks);min_gap=0. if ok else None
  support.append({"group":"actual_ivy_ledge_wall_brace_overlap","ledge_wall_pairs":wall_pairs,"ledge_brace_pairs":brace_pairs,"brace_wall_pairs":anchor_pairs,"pass":ok})

 else:
  checks=[]
  for v in vv:
   if v.z<=lo+.05:
    z=ground(v.x,v.y)
    if z is not None:checks.append(v.z-z)
  ok=bool(checks) and min(abs(x) for x in checks)<=.055 and min(checks)>=-.085
  min_gap=None if not checks else min(abs(x) for x in checks)
 if not ok:fail("donor_actual_contact",name,lo,min_gap,checks[:10])
 if sum(len(o.data.loop_triangles) for o in oo)!=q["kept_triangles"]:fail("donor_triangle_total",name,q["kept_triangles"],sum(len(o.data.loop_triangles) for o in oo))
 donors.append({"label":name,"mesh_count":len(oo),"triangles":sum(len(o.data.loop_triangles) for o in oo),"near_grade_or_wall_gap":min_gap,"tested_low_vertices":len(checks),"contact":ok})
# Actual marker position, emitter graph and support attachment (mounting pole/beam/arm).
for q in M["markers"]:
 if q["kind"]!="pale-yellow practical":continue
 name=q["name"];stem=name.removesuffix("_glow");oo=[o for o in obs if o.name==name];hh=[o for o in obs if o.name.startswith(stem+"_housing")]
 if len(oo)!=1 or not hh:fail("missing_glow_housing",name,len(oo),len(hh));continue
 o=oo[0];v=[o.matrix_world@z.co for z in o.data.vertices];p0=Vector(q["position_m"])
 if any(not min(x[k] for x in v)-.012<=p0[k]<=max(x[k] for x in v)+.012 for k in range(3)):fail("glow_marker_pos",name)
 em=any(m.use_nodes and m.node_tree.nodes.get("Principled BSDF") and m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value>0 for m in o.data.materials if m)
 if not em:fail("glow_material",name)
 target={"Lantern_west_gate":["Gate_lamp_attached_arm"],"Lantern_salvage_nook":["Repair_lamp_drop"],"Lantern_collapse":["Collapse_lamp_arm"]}.get(stem,[])
 contact_groups("lamp_mount_"+stem,stem+"_housing",target,1,.04)
 contact_groups("lamp_lens_"+stem,stem+"_glow",[stem+"_housing"],1,.04)
out={"state":"PASS" if not failed else "FAIL","file_sha256":sha(D/"ashgate_scrap_repair_site.fbx"),"metric":S.unit_settings.system,"scale_length":S.unit_settings.scale_length,"meshes":len(obs),"triangle_total":total,"max_triangles":maxtri,"geometry_uv":rows,"bound_materials":bindings,"routes":route_results,"structural_contacts":support,"donor_contacts":donors,"failures":failed}
q=D/"fresh_reimport_ashgate_repair.json";assert not q.exists();q.write_text(json.dumps(out,indent=2),encoding="utf-8")
print("QA_SUMMARY",out["state"],"routes",route_results,"donor_contacts",[(x["label"],x["contact"],x["near_grade_or_wall_gap"]) for x in donors],"failures",len(failed),flush=True)
print("FIRST_FAILURES",failed[:20],flush=True)
