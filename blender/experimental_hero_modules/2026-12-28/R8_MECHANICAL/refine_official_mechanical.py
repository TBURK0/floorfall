"""Actual selective CC0 rusted AC and two straight service pipes on exact R8 structural core.
Original structural core remains separate. No full kit import, no source UV or normals edits.
"""
import bpy,math,json,hashlib,sys
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
H=Path(__file__).resolve().parent;OUT=H.parent
CORE=OUT/'Floorfall_R8_Service_Architecture_Experimental.blend'
assert hashlib.sha256(CORE.read_bytes()).hexdigest()=='730d0a9751a236a33dd55b1ed8deb24c445c29132c4a235bf8c9272a3c6e98b6'
r=json.load(open(H/'selection_receipt.json'));old=json.load(open(OUT/'manifest_r8_service.json'))
for role in ('ac','pipes'):assert hashlib.sha256((H/(role+'_selected.gltf')).read_bytes()).hexdigest()==r[role]['wrapper_sha256']
sys.path.insert(0,str(OUT));from receiver_fit_helper import worldbox,closebox,aabb_overlap
bpy.ops.wm.open_mainfile(filepath=str(CORE));S=bpy.context.scene
C=bpy.data.collections.new('R8 official CC0 | rusted aircon and paired industrial service pipe');S.collection.children.link(C)
corecoll=next(c for c in bpy.data.collections if c.name.startswith('R8 | supported mechanical bay'))
bag=bpy.data.objects['CC0 R2 trashbag placement 1'];bagbefore=worldbox(bag)
assert closebox(bagbefore,old['bag_bbox_unchanged'],1e-7)
def import_selected(role):
 before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(H/(role+'_selected.gltf')));bpy.context.view_layer.update()
 got={o.name:o for o in bpy.data.objects if o not in before and o.type=='MESH'}
 assert set(got)==set(r[role]['selected_nodes']),(role,got.keys())
 total=0
 for n,o in got.items():
  o.data.calc_loop_triangles();total+=len(o.data.loop_triangles)
  assert o.data.has_custom_normals and len(o.data.uv_layers)>0
  for col in list(o.users_collection):col.objects.unlink(o)
  C.objects.link(o)
  o['actual_source_license']='CC0 1.0 Poly Haven';o['actual_source_page']=r[role]['official_source']
 assert total==r[role]['source_tris'],(role,total)
 bpy.context.view_layer.update();return got
def mesh_obj(n,v,f,m):
 me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new(n,me);C.objects.link(o);me.materials.append(m);return o
def box(n,loc,dim,m,b=.012):
 x,y,z=loc;dx,dy,dz=(q*.5 for q in dim);v=[(x+i*dx,y+j*dy,z+k*dz) for i,j,k in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
 o=mesh_obj(n,v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
 if b:
  md=o.modifiers.new('Mount edge break','BEVEL');md.width=min(b,min(dim)*.22);md.segments=1
 return o
def rod(n,a,b,rad,m,ns=12):
 a,b=Vector(a),Vector(b);e=(b-a).normalized();u=e.cross(Vector((0,0,1)))
 if u.length<.01:u=e.cross(Vector((0,1,0)))
 u.normalize();w=e.cross(u);v=[p+rad*(u*math.cos(j*2*math.pi/ns)+w*math.sin(j*2*math.pi/ns)) for p in (a,b) for j in range(ns)]
 return mesh_obj(n,v,[tuple(reversed(range(ns))),tuple(range(ns,2*ns))]+[(j,(j+1)%ns,(j+1)%ns+ns,j+ns) for j in range(ns)],m)
def cable(n,pts,rad,m):
 d=bpy.data.curves.new(n,'CURVE');d.dimensions='3D';d.bevel_depth=rad;d.bevel_resolution=2;d.resolution_u=8;s=d.splines.new('BEZIER');s.bezier_points.add(len(pts)-1)
 for p,v in zip(s.bezier_points,pts):p.co=v;p.handle_left_type=p.handle_right_type='AUTO'
 o=bpy.data.objects.new(n,d);C.objects.link(o);d.materials.append(m);return o
xface=8.8866667
steel=bpy.data.materials['Weathered folded galvanized gray'];rubber=bpy.data.materials['Alley cable jacket'];rust=bpy.data.materials['R8 brown rust/red oxide seam'];galv=bpy.data.materials['R8 salvaged zinc duct and perforated plate']
# exact receiver native support rays using actual R8 structural meshes only, ignoring reusable temporary original AC and donor approach.
wallnames=['R8 retained drill-side solid wall','R8 industrial bay vent lower wall','R8 industrial bay vent upper wall','R8 narrow mechanical partition']
D=bpy.context.evaluated_depsgraph_get()
trees={}
for n in wallnames:
 o=bpy.data.objects[n];trees[n]=(BVHTree.FromObject(o,D),o.matrix_world.copy())
def support(y,z):
 best=None
 origin=Vector((xface+.40,y,z));direct=Vector((-1,0,0))
 for n,(tree,M) in trees.items():
  inv=M.inverted();local_origin=inv@origin;local_dir=(inv.to_3x3()@direct).normalized()
  q=tree.ray_cast(local_origin,local_dir,.75)
  if q[0] is None:continue
  p=M@q[0];no=(M.to_3x3()@q[1]).normalized();dist=(p-origin).length
  if best is None or dist<best[0]:best=(dist,n,p,no)
 assert best and abs(best[2].x-xface)<.035 and best[3].x>.9,('ACTUAL_SUPPORT_FAIL',y,z,best)
 return {'support':best[1],'point':list(best[2]),'normal':list(best[3])}
ac=import_selected('ac')['exterior_aircon_unit_rusted']
# Actual glTF texture role mask JPEG is L grayscale, no alpha channel. Correct native shader explicitly.
m=next(m for m in ac.data.materials if m.name.startswith('exterior_aircon_unit_rusted_02'))
nn=m.node_tree.nodes;ll=m.node_tree.links;bs=next(n for n in nn if n.bl_idname=='ShaderNodeBsdfPrincipled')
tex=next(n for n in nn if n.bl_idname=='ShaderNodeTexImage' and n.image and 'rusted_02_opacity' in n.image.filepath)
assert hashlib.sha256(Path(bpy.path.abspath(tex.image.filepath)).read_bytes()).hexdigest()==r['ac']['opacity_mask']['sha256']
tex.image.colorspace_settings.name='Non-Color'
for link in list(bs.inputs['Alpha'].links):ll.remove(link)
for link in list(bs.inputs['Base Color'].links):ll.remove(link)
gray=nn.new('ShaderNodeRGBToBW');gray.label='Verified grayscale wire-lattice opacity, not JPEG alpha';ll.new(tex.outputs['Color'],gray.inputs['Color']);ll.new(gray.outputs['Val'],bs.inputs['Alpha'])
bs.inputs['Base Color'].default_value=(.055,.065,.060,1)
if hasattr(m,'surface_render_method'):m.surface_render_method='DITHERED'
assert bs.inputs['Alpha'].links[0].from_node==gray and not bs.inputs['Base Color'].is_linked
# Native donor local bbox and actual rear rail vertices. Source front -Y, map to outward +X by +90°.
verts=[ac.matrix_world@v.co for v in ac.data.vertices]
lo=[min(v[i] for v in verts) for i in range(3)];hi=[max(v[i] for v in verts) for i in range(3)]
assert abs(hi[0]-lo[0]-.800)<.006 and abs(hi[2]-lo[2]-.9279)<.006 and abs(hi[1]-lo[1]-.3742)<.006,(lo,hi)
target_y=-1.45;mount_z=4.18
T=Matrix.Translation((xface+hi[1]+.002,target_y,mount_z))@Matrix.Rotation(math.pi/2,4,'Z')
# Measure two real horizontal mounting rails at local x≈±.24..2748, z0..0975, rear positive Y.
rails=[]
for s in [-1,1]:
 q=[v for v in verts if .232<abs(v.x)<.282 and v.x*s>0 and -.006<v.z<.107 and v.y>.177]
 assert len(q)>=5,('AC exact rail source sample',s,len(q))
 maxrear=max(v.y for v in q);rear=[v for v in q if v.y>maxrear-.012]
 local=Vector((sum(v.x for v in rear)/len(rear),maxrear,sum(v.z for v in rear)/len(rear)))
 point=T@local;witness=support(point.y,point.z)
 gap=point.x-witness['point'][0];assert -.001<gap<.042,('AC physical mount gap',gap)
 rails.append({'side':s,'source_vertices':len(q),'local_rear_sample':list(local),'world_rear_sample':list(point),'wall_support':witness,'seat_gap':gap})
ac.matrix_world=T@ac.matrix_world;bpy.context.view_layer.update();acbb=worldbox(ac)
assert acbb[0][1]>-1.87 and acbb[1][1]<-1.03 and acbb[0][2]>3.80 and acbb[1][0]<9.38,acbb
# Remove only exact prior original A temporary AC assembly and old routed condensate pieces AFTER native donor proof.
prior=[o for o in list(corecoll.objects) if o.name.startswith('R8 reused original A01 AC | ') or o.name in ['R8 AC condensate line to retained drain','R8 condensate line junction sleeve']]
assert len(prior)==23,[(o.name)for o in prior]
removed=[o.name for o in prior]
for o in prior:bpy.data.objects.remove(o,do_unlink=True)
# Actual thin galvanized seats fill measured positive rear rail gap—not a duplicate bulky bracket.
for w in rails:
 p=Vector(w['world_rear_sample']);xx=w['wall_support']['point'][0];gap=w['seat_gap'];th=max(.008,gap+.002)
 box('Official AC measured mounting rail seat',((xx+p.x)/2,p.y,p.z),(th,.14,.14),galv,b=.004)
 for s in [-1,1]:
  yy=p.y+s*.04
  rod('Official AC observed rail seat bolt',(xx-.001,yy,p.z),(p.x+.006,yy,p.z),.011,steel,ns=8)
# Original source electrical/service tail preserved. Connect only its measured lowest endpoint to actual small wall junction.
tail=[v for v in verts if v.z<lo[2]+.012];assert tail
p=T@Vector((sum(v.x for v in tail)/len(tail),sum(v.y for v in tail)/len(tail),sum(v.z for v in tail)/len(tail)))
junction_y=-1.86;junction_z=3.94;sup=support(junction_y,junction_z)
box('Official AC actual service tail wall junction',(xface+.045,junction_y,junction_z),(.12,.16,.14),steel,b=.012)
cable('Official AC routed actual tail extension',[list(p),(p.x+.015,p.y,p.z+.018),(xface+.09,junction_y,junction_z-.03),(xface+.09,junction_y,junction_z)],.017,rubber)
# Two authentic straight pipe modules; physical source ends meet exactly at z joint and supports verified native.
pipes=import_selected('pipes');long=pipes['modular_industrial_pipes_01_pipe02'];short=pipes['modular_industrial_pipes_01_pipe01']
pb=[]
for o in [long,short]:pb.append(worldbox(o))
pipex=xface+.135;pipey=-2.56;bottom=3.94;zcur=bottom;pipe_receipts=[]
for o,bb in zip([long,short],pb):
 ht=bb[1][2]-bb[0][2];cx=(bb[0][0]+bb[1][0])*.5;cy=(bb[0][1]+bb[1][1])*.5
 Tpipe=Matrix.Translation((pipex-cx,pipey-cy,zcur-bb[0][2]));o.matrix_world=Tpipe@o.matrix_world;bpy.context.view_layer.update()
 q=worldbox(o);assert abs(q[0][2]-zcur)<.002;pipe_receipts.append({'source':o.name,'height':ht,'world_bbox':q});zcur=q[1][2]
assert abs(pipe_receipts[0]['world_bbox'][1][2]-pipe_receipts[1]['world_bbox'][0][2])<.001
pipe_support=[support(pipey,z)for z in [4.25,5.55,6.52]]
for w in pipe_support:
 xx,y,z=w['point']
 box('Official pipe real wall mounting saddle',(xx+.075,y,z),(.19,.23,.105),rust,b=.009)
 # physically attached wrap clamp around exterior pipe diameter
 rod('Official pipe saddle horizontal retaining strap',(pipex+.105,y-.105,z),(pipex+.105,y+.105,z),.024,steel)
# Terminate visible pipe ends into actual retained masonry sleeves, no unsupported dangling ends.
for z in [bottom,zcur]:
 support(pipey,z)
 cable('Official service pipe fitted wall terminal',[(pipex,pipey,z),(pipex+.012,pipey,z+(.095 if z==zcur else -.095)),(xface+.035,pipey,z+(.095 if z==zcur else -.095)),(xface-.017,pipey,z+(.095 if z==zcur else -.095))],.076,galv)
 box('Official pipe wall sleeve plate',(xface+.028,pipey,z+(.095 if z==zcur else -.095)),(.08,.25,.25),rust,b=.015)
# All actual added donors above head route, no ground junk, actual bag untouched.
route=[[9.5066666667,-4.63,.20],[12.4233333333,15.2,2.60]]
bpy.context.view_layer.update()
for o in C.objects:
 if o.type in ('MESH','CURVE'):assert not aabb_overlap(worldbox(o),route),o.name
assert closebox(worldbox(bag),bagbefore,1e-7)
# All source imported exact image bytes packed with corrected roles; no re-encoding.
for img in bpy.data.images:
 if img.source=='FILE' and img.filepath and not img.packed_file:img.pack()
# Receipt actual donor geometry and materials/UV.
inv=[];D=bpy.context.evaluated_depsgraph_get()
for o in C.objects:
 if o.type not in ('MESH','CURVE'):continue
 e=o.evaluated_get(D);mesh=e.to_mesh();mesh.calc_loop_triangles();inv.append({'name':o.name,'triangles':len(mesh.loop_triangles),'bbox':worldbox(o),'UV_layers':[u.name for u in o.data.uv_layers] if o.type=='MESH' else [],'custom_normals':o.data.has_custom_normals if o.type=='MESH' else None});e.to_mesh_clear()
assert max(v['triangles']for v in inv)<17000
json.dump({'status':'R8 exact official AC/pipe refinement actual source geometry, not AAA','input_core_sha256':hashlib.sha256(CORE.read_bytes()).hexdigest(),'selected_source':r,'original_project_reused_AC_and_line_only_removed':removed,'official_AC_native_bbox':acbb,'actual_two_rail_supports':rails,'verified_grille_alpha_node':'NonColor exact L JPEG -> RGBToBW -> Principled Alpha; neutral dark-metal base; original UV/normals/ARM unchanged','official_tail_endpoint':list(p),'official_service_tail_wall_support':sup,'actual_pipe_fits':pipe_receipts,'actual_pipe_supports':pipe_support,'new_device_inventory':inv,'route_AABB_clear':True,'grounded_bag_bbox_unchanged':bagbefore,'original_R7_road_geometry_and_market_untouched':True},open(OUT/'manifest_r8_official_mechanical.json','w'),indent=2)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Floorfall_R8_Official_Mechanical_Experimental.blend'),compress=True)
print('R8_OFFICIAL_SAVED',len(removed),len(rails),len(pipe_receipts),len(pipe_support),len(inv),max(v['triangles'] for v in inv),flush=True)
