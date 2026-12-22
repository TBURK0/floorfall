from pathlib import Path
import json,random,math
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
prior=D.parent/'prop_door_frame_and_broken_door'/'author_door_variants_r5.py'
lib=prior.read_text(encoding='utf-8').split('\nvariants=[',1)[0].replace("out=D/'candidate_r5'","out=D/'stage_r3'").replace(" 'Paint':('mat_peeling_painted_brick','peeling_painted_brick',1.8,.0),\n","")
exec(compile(lib,str(prior),'exec'),globals())
def load_source(typ):
 old=set(bpy.context.scene.objects);bpy.ops.import_scene.gltf(filepath=str(D/f'donor_{typ}.glb'))
 objects=[o for o in bpy.context.scene.objects if o not in old]
 ret=[]
 for o in objects:
  if o.type=='MESH':ret.append((o.name,[o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],o.data.materials[0].name))
 for o in objects:bpy.data.objects.remove(o,do_unlink=True)
 return ret
def tree(obs):
 vv=[];ff=[]
 for o in obs:
  m=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;n=len(vv)
  vv.extend(o.matrix_world@v.co for v in m.vertices)
  ff.extend(tuple(n+i for i in p.vertices) for p in m.polygons)
 return BVHTree.FromPolygons(vv,ff)
def clean(o):
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='FIXED',ngon_method='EAR_CLIP')
 bad=[f for f in bm.faces if f.calc_area()<=1e-12]
 if bad:bmesh.ops.delete(bm,geom=bad,context='FACES_ONLY')
 bm.to_mesh(o.data);bm.free();o.data.update()
def beam(n,a,b,r,mt):
 a,b=Vector(a),Vector(b);return cyl(n,(a+b)/2,r,(b-a).length,mt,b-a,10,.001)
def signtext(content,x,y,z,scale,m):
 data=bpy.data.curves.new('Painted raised individual letters','FONT');data.body=content
 data.size=scale;data.align_x='CENTER';data.extrude=.0007;data.resolution_u=3
 o=bpy.data.objects.new('Nonemissive desk lettering '+content,data);bpy.context.scene.collection.objects.link(o)
 o.location=(x,y,z);o.rotation_euler.x=math.pi/2
 o.data.materials.append(m)
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
 bpy.ops.object.convert(target='MESH');paint_uv(o,1.0)
 return o
def repair_projected_triangles(o):
 me=o.data; uv=me.uv_layers.active
 for f in me.polygons:
  if len(f.loop_indices)!=3:continue
  ls=list(f.loop_indices)
  a,b,c=[uv.data[i].uv for i in ls]
  if abs((b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x))>1e-12:continue
  vs=[me.vertices[me.loops[i].vertex_index].co for i in ls]
  p,q,r=vs
  u=(q-p).normalized(); w=(q-p).cross(r-p).normalized().cross(u)
  start=a.copy()
  for l,v in zip(ls,vs):
   dd=v-p
   uv.data[l].uv=start+Vector((dd.dot(u)*.7,dd.dot(w)*.7))

rows=[]
for k in (0,1):
 random.seed(543+k);s=bpy_init()
 data=load_source('curved' if k==0 else 'straight')
 wood=mat('Weathering worn timber transaction ledge','Wood')
 steel=mat('Worn body and integral metal fasteners','Steel')
 concrete=mat('Damp mineral carcass and concrete backdrop','Masonry')
 murk=mat('Old matte dark kick field',base=(.067,.079,.065),rough=.88)
 sage=mat('Wiped desaturated slate old trim',base=(.155,.180,.153),rough=.81,metal=.15)
 aged=mat('Wear-treated sage fascia coating', 'Steel')
 for nd in aged.node_tree.nodes:
  if nd.type=='NORMAL_MAP':nd.inputs['Strength'].default_value=.24
 linen=aged.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].links[0].from_node
 new=out/'reception_sage_albedo.png'
 if not new.exists():shutil.copyfile(D.parent/'prop_steel_locker_row'/'locker_green_albedo.png',new)
 linen.image=bpy.data.images.load(str(new),check_existing=True)
 linen.image.colorspace_settings.name='sRGB'
 cream=mat('Matte scuffed pale staff counter',base=(.320,.312,.246),rough=.81,metal=.0)
 pale=mat('Nonemissive low contrast ochre cut type',base=(.276,.237,.117),rough=.86)
 glass=mat('Blank dead smoked door terminal face',base=(.025,.035,.032),rough=.46,metal=.18)
 carcass=[]; hardware=[]
 lookup={'carcass':concrete,'surface':wood,'accent':sage,'dark':murk,'paint':aged,'orange':aged,'charcoal':murk,'cream':cream,'glass':glass}
 for name,verts,faces,mt in data:
  if k and mt=='paint':continue # It was a solid box where staff knee recess belongs.
  carcass.append(part('Preserved original reception counter '+name,verts,faces,lookup[mt],offset=(.27 if k else .05,.17),width=0))
 bpy.context.view_layer.update()
 skin=tree(carcass)
 if not k:
  xx=[-1.12,-.83,-.54,-.27,0,.27,.54,.83,1.12]
  for i,x in enumerate(xx):
   d=skin.ray_cast(Vector((x,-1.33,.377)),Vector((0,1,0)),1.7)[0]
   assert d is not None,x
   hit=d.y
   # Locate the underlying actual curve derivative for the real hardware bearing on the face.
   a=skin.ray_cast(Vector((x-.018,-1.33,.377)),Vector((0,1,0)),1.7)[0]
   b=skin.ray_cast(Vector((x+.018,-1.33,.377)),Vector((0,1,0)),1.7)[0]
   theta=math.atan2(b.y-a.y,.036) if (a is not None and b is not None) else 0.
   if i in (0,1,7,8):
    hardware.append(dimbox('Narrow mineral field repair on curved return',(x,hit+.009,.405),(.066,.048,.528),wood,.007,3,theta))
    for j in (.25,.51):
     hardware.append(cyl('Countersunk bronze replacement pins',(x,hit-.019,j),.010,.008,steel,(0,-1,0),12,.0015))
   else:
    zz=.138 if (i%2) else .156
    d=skin.ray_cast(Vector((x,-1.33,zz)),Vector((0,1,0)),1.7)[0]
    if d:
     hardware.append(dimbox('Worn guard stitched to plinth',(x,d.y+.004,zz),(.119,.038,.063),steel,.012,3,theta))
  q=skin.ray_cast(Vector((0,-1.31,.669)),Vector((0,1,0)),1.7)[0]
  hardware.append(dimbox('Set-in grounded hall badge carrier',(0,q.y-.006,.668),(.534,.041,.169),sage,.015,3))
  hardware.append(dimbox('Soft recessed dark badge face',(0,q.y-.031,.668),(.485,.012,.126),murk,.010,3))
  hardware.append(signtext('RECEPTION',0,q.y-.040,.646,.067,pale))
  for side in (-1,1):
   x=side*.206
   hardware.append(cyl('Badge mounting screw',(x,q.y-.043,.724),.008,.007,steel,(0,-1,0),12,.0018))
  # Counter staff-side rear apron is the original fixture; rail-mounted organized cable holder is beneath work surface.
  for x in (-.55,.55):
   c=skin.ray_cast(Vector((x,.42,.85)),Vector((0,-1,0)),1.4)[0]
   if c:
    hardware.append(dimbox('Supported staff accessory cable guide',(x,c.y+.024,.812),(.112,.127,.051),steel,.007,3))
 else:
  # Retain donor top, face and hardware. Add two rear supporting pedestals rather than sell a solid pretend desk.
  for side in (-1,1):
   x=side*.695
   carcass.append(dimbox('Load-bearing staff pedestal return',(x,.060,.432),(.344,.522,.832),sage,.015,4))
   carcass.append(dimbox('Floor-seated plinth foot under real pedestal',(x,.060,.035),(.399,.538,.071),murk,.011,3))
   for j in (.35,.59):
    carcass.append(dimbox('Closed drawer labeled face',(x,.329,j),(.305,.055,.179),steel,.011,4))
    hardware.append(dimbox('Recessed staff drawer grip box',(x,.361,j),(.125,.014,.048),murk,.007,3))
    hardware.append(beam('Fixed worn staff drawer pull',(x-.046,.376,j),(x+.046,.376,j),.009,steel))
  carcass.append(dimbox('Split-out continuous rear work surface on pedestals',(0,.112,.754),(1.925,.491,.065),wood,.011,3))
  carcass.append(dimbox('Shallow knee-back sound pad',(0,-.210,.487),(1.165,.078,.631),sage,.011,3))
  carcass.append(dimbox('Under-counter supported cable spine',(0,-.053,.686),(1.337,.177,.056),steel,.013,3))
  for i in range(7):
   x=-.64+i*.212
   hardware.append(dimbox('Staff protection rail channel screws',(x,-.012,.669),(.031,.044,.020),murk,.004,2))
   hardware.append(dimbox('Sections of bottom splash rail',(x,-.364,.160),(.152,.022,.042),steel,.005,3))
  for xx in (-.885,.885):
   hardware.append(dimbox('Scuffed corner post repair shoe',(xx,-.373,.290),(.094,.045,.537),steel,.009,4))
   for z in (.12,.33,.51):
    hardware.append(cyl('Front shoe recessed keeper',(xx,-.401,z),.012,.009,steel,(0,-1,0),12,.001))
  hardware.append(dimbox('Set-in office label carrier',(0,-.379,.652),(.530,.026,.220),murk,.011,3))
  hardware.append(signtext('CHECK IN',0,-.395,.636,.074,pale))
  for j,xx in enumerate((-.129,.021,.184)):
   hardware.append(dimbox('Rear clipped flat accessory guard',(xx,.083,.697),(.080,.178,.038),steel,.007,3))
  # Original terminal stays unlit on its measured donor stand.
  for p in range(6):
   xx=random.uniform(-.70,.63); zz=.17+math.sin(p)*.048+random.uniform(-.017,.022)
   hardware.append(dimbox('Pitting kept to lower transaction kick area',(xx,-.372,zz),(.024,.009,.029),steel,.004,2))
 groups=[merge_role(carcass,'DESK_frame_surface_and_plinth'),merge_role(hardware,'DETAIL_badge_repair_and_cables')]
 obs=sum(groups,[])
 for o in obs:uv_stable(o);clean(o);repair_projected_triangles(o)
 bpy.context.view_layer.update()
 ft=tree(obs)
 if k:
  knee=[]
  for x in (-.32,0,.32):
   for z in (.27,.437,.57):
    q=ft.ray_cast(Vector((x,.457,z)),Vector((0,-1,0)),.88)[0];knee.append(round(q.y,4) if q else None)
  assert not any(q is None or q>.05 for q in knee),knee
 else:knee=[]
 plateau=[]
 for x in (-.42,0,.42):
  q=ft.ray_cast(Vector((x,-.32 if k else -.46,1.75)),Vector((0,0,-1)),1.06)[0]
  assert q is not None,(k,x)
  plateau.append(round(q.z,4))
 tris=triangle_count(obs); assert 5000<=tris<=30000,tris
 tag=['A_curved_civic_reception','B_straight_service_check_in'][k]
 res=dict(variant=tag,triangles=tris,top_samples=plateau,staff_knee_depth_hit_y_m=knee,bounds_m=[[round(f((o.matrix_world@v.co)[j] for o in obs for v in o.data.vertices),4) for j in range(3)] for f in (min,max)])
 rows.append(res);print('DESK_QA',json.dumps(res),flush=True)
 bpy.ops.object.select_all(action='DESELECT')
 for o in obs:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(tag+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',use_mesh_modifiers=True,path_mode='RELATIVE',embed_textures=False,bake_anim=False)
 dimbox('Preview concrete floor excludes stage',(0,.0,-.106),(6.1,5.09,.212),concrete,.016,3)
 backdrop=dimbox('Preview old station wall not exported',(0,1.83,1.31),(5.74,.268,2.62),concrete,.013,3)
 view=set_camera(s)
 view('preview_'+('A_civic_front' if k==0 else 'B_service_front')+'.png',(2.06 if k==0 else -1.79,-3.39,1.70),(0,-.055,.647),36)
 backdrop.location.y=-1.83
 view('preview_'+('A_curved_staff' if k==0 else 'B_open_staff_case')+'.png',(1.76 if k==0 else 1.56,2.86,1.61),(0,.11,.619),34)
with (out/'manifest.json').open('w',encoding='utf-8') as f:json.dump(rows,f,indent=2)