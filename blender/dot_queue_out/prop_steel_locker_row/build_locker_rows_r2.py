from pathlib import Path
import json,math,random
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
prior=D.parent/'prop_door_frame_and_broken_door'/'author_door_variants_r5.py'
lib=prior.read_text(encoding='utf-8').split('\nvariants=[',1)[0].replace("out=D/'candidate_r5'","out=D/'stage_r2'").replace(" 'Wood':('mat_rotted_wood_planks','rotted_wood_planks',1.5,.0),\n","").replace(" 'Paint':('mat_peeling_painted_brick','peeling_painted_brick',1.8,.0),\n","")
exec(compile(lib,str(prior),'exec'),globals())
def capture(name):
 bpy.ops.import_scene.gltf(filepath=str(D/f'donor_{name}.glb'))
 data=[]
 for o in list(bpy.context.selected_objects):
  if o.type!='MESH':continue
  data.append((o.name,[o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],o.data.materials[0].name))
 for o in list(bpy.context.selected_objects):bpy.data.objects.remove(o,do_unlink=True)
 assert len(data)>=4
 return data
def add(msg,v,faces,mt,dx=0,bend=False):
 pts=[]
 for x in v:
  y=x.y
  if bend:y+=.018*math.exp(-((x.x+.11)*7)**2-((x.z-1.11)*4.5)**2)
  pts.append(Vector((x.x+dx,y,x.z)))
 return part(msg,pts,faces,mt,offset=(.11+.33*dx,.24),width=0)
def clean(o):
 bm=bmesh.new();bm.from_mesh(o.data)
 bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='FIXED',ngon_method='EAR_CLIP')
 bad=[f for f in bm.faces if f.calc_area()<=1e-12]
 if bad:bmesh.ops.delete(bm,geom=bad,context='FACES_ONLY')
 bm.to_mesh(o.data);bm.free();o.data.update()
def tree(obs):
 vs=[];fs=[]
 for o in obs:
  m=o.data;n=len(vs)
  vs.extend(o.matrix_world@v.co for v in m.vertices)
  fs.extend(tuple(n+i for i in f.vertices) for f in m.polygons)
 return BVHTree.FromPolygons(vs,fs)
def light_gauge(name,a,b,r,mt):
 a,b=Vector(a),Vector(b);return cyl(name,(a+b)/2,r,(b-a).length,mt,b-a,10,.001)
def coated_steel(name,target,code):
 import numpy as np
 m=mat(name,'Steel')
 nt=m.node_tree; bs=nt.nodes.get('Principled BSDF')
 link=bs.inputs['Base Color'].links[0]
 n=link.from_node
 pixels=np.empty(2048*2048*4,dtype=np.float32);n.image.pixels.foreach_get(pixels)
 pixels=pixels.reshape(2048,2048,4)
 ov=pixels[:,:,:3].copy()
 g=np.sum(ov*np.array([.2126,.7152,.0722],dtype=np.float32),axis=2)
 rustmask=np.clip((ov[:,:,0]-ov[:,:,2]+.013)*1.72,0,1)
 x=np.arange(2048,dtype=np.float32)[None,:]/2048;y=np.arange(2048,dtype=np.float32)[:,None]/2048
 running=(.66+.15*np.sin(x*137+y*4.9)+.12*np.cos(x*50+y*26)) * (.6+.4*np.sin(np.pi*y)**4)
 rough=np.clip((rustmask*.69+np.maximum(0,.16-g)*1.2)*running,0,.79)
 flooded=np.clip(g*.49+.76,.80,1.05)
 novel=np.empty_like(ov)
 target=np.array(target,dtype=np.float32)
 for i in range(3):novel[:,:,i]=np.clip(target[i]*flooded*(1-rough)+(.39*ov[:,:,i]+.19*g)*rough,0,1)
 pixels[:,:,:3]=novel
 temp=bpy.data.images.new('Grade '+code,width=2048,height=2048,float_buffer=False,alpha=False)
 temp.colorspace_settings.name='sRGB';temp.pixels.foreach_set(np.ascontiguousarray(pixels).ravel());temp.update()
 temp.filepath_raw=str(out/f'locker_{code}_albedo.png');temp.file_format='PNG';temp.save()
 n.image=bpy.data.images.load(temp.filepath_raw,check_existing=False)
 for f in nt.nodes:
  if f.type=='NORMAL_MAP':f.inputs['Strength'].default_value=.31
 return m

rec=[]
for k in (0,1):
 random.seed(22+k);scene=bpy_init()
 steel=mat('Corroded steel localized locker on exposed metal','Steel')
 dead=coated_steel('Aged moss-green powdercoat',(.233,.273,.197),'green')
 cold=coated_steel('Washed grey-green replacement powdercoat',(.198,.238,.224),'gray')
 dark=mat('Olive black recess and plinth',base=(.043,.054,.041),rough=.89,metal=.09)
 beige=mat('Muddy beige matte identification tab',base=(.295,.270,.165),rough=.84)
 con=mat('Mossy concrete backdrop', 'Masonry')
 c=[];d=[];h=[]
 if not k:
  donor=capture('tall')
  offsets=(-.654,0,.654)
  for i,xx in enumerate(offsets):
   for name,v,faces,m in donor:
    if m in ('blue','steel'):
     d.append(add('Original tall vented door and formed handles',v,faces,steel if m=='steel' else (cold if i==1 else dead),xx,bend=i==1 and m=='blue'))
    else:c.append(add('Original tall sheet carcass and captured plate',v,faces,dark if m=='black' else dead,xx))
   d.append(dimbox('Sized quiet locker badge strip',(xx-.025,-.274,1.432),(.113,.012,.047),dark,.006,3))
   d.append(dimbox('Dusty slip fitted on badge',(xx-.023,-.282,1.433),(.085,.011,.027),beige,.004,3))
   for j in range(i+1):
    d.append(dimbox('Small stamped badge identifier',(xx-.055+j*.021,-.290,1.434),(.006,.003,.015),dark,.001,2))
   for z in (.25,1.42):
    h.append(cyl('Oxidized barrel at actual tall door jamb',(xx+.294,-.260,z),.010,.075,steel,(0,0,1),14,.002))
   h.append(dimbox('Localized water pitting below shortest seam',(xx-.13,-.276,.179),(.198,.014,.045),steel,.005,3))
  c.append(dimbox('Continuous back-mounted steel locker safety rail',(0,.288,1.246),(1.97,.067,.110),steel,.008,3))
  c.append(dimbox('Continuous kick plinth ties all modules',(0,.029,.041),(1.958,.509,.079),dark,.009,3))
  c.append(dimbox('Pale upper field mechanical return',(0,.154,1.755),(1.962,.156,.041),steel,.007,2))
 else:
  donor=capture('open')
  for name,v,faces,m in donor:
   if name.startswith('locker-door-'):
    dm=(cold if ('2' in name or '6' in name) else dead)
    d.append(add('Original alternate locker leaf '+name,v,faces,dm))
   else:continue
  # The donor's front carcass was solid where its door stood open. Retain the actual donor doors and rebuild a validated cavity using formed shell plates.
  c.append(dimbox('Press-fold locker slab top',(0,.006,1.866),(1.221,.463,.108),dead,.010,3))
  c.append(dimbox('Bottom raised locker catch plinth',(0,.007,.062),(1.180,.407,.124),dark,.011,3))
  c.append(dimbox('Continuous full bank rear steel lip',(0,.218,.977),(1.190,.033,1.735),dead,.008,3))
  for sx in (-1,1):
   c.append(dimbox('Folded roll formed sidewall',(sx*.603,.010,.970),(.026,.447,1.734),dead,.008,3))
  for xx in (-.200,.200):
   c.append(dimbox('Shared inner divider behind visible door edge',(xx,.012,.981),(.034,.436,1.72),cold,.007,3))
  for z in (.122,.961,1.807):
   c.append(dimbox('Full bank pressed divider at actual door boundaries',(0,.013,z),(1.18,.425,.031),steel,.007,3))
  # Repair original hollow locker with thin formed lining surfaces and shelf, clear after the existing open door.
  c.append(dimbox('Actual open locker back return',(0,.186,.528),(.371,.033,.754),cold,.006,3))
  for sx in (-1,1):
   c.append(dimbox('Formed open bay interior side',(sx*.183,-.020,.529),(.024,.413,.753),steel,.006,3))
  c.append(dimbox('Open compartment inner floor',(0,-.017,.150),(.367,.393,.038),steel,.006,3))
  c.append(dimbox('Fixed hook strip in upper third',(0,.162,.767),(.286,.029,.055),steel,.006,3))
  for x in (-.087,.066):
   c.append(light_gauge('Canted locker hook attached on backing',(x,.154,.775),(x,.096,.746),.012,steel))
   c.append(light_gauge('Raised tip on attached locker hook',(x,.096,.746),(x,.082,.773),.012,steel))
  for j,xx in enumerate((-.4,0,.4)):
   for z in (1.55,.748):
    if xx==0 and z<1:continue
    d.append(dimbox('Hand tinted old badge decal plate',(xx+.036,-.248,z),(.081,.013,.033),dark,.005,2))
    d.append(dimbox('Pale inner badge',(xx+.037,-.257,z),(.055,.009,.018),beige,.004,2))
   for bottom in (.249,1.09):
    h.append(dimbox('Narrow pitted strike guard seam',(xx+.171,-.260,bottom),(.053,.025,.102),steel,.009,3))
  # A single strip of dents on the retaining jamb, not a cut through the main carcass.
  for j in range(9):
   xx=.481+random.uniform(-.071,.061); z=.20+j*.012
   h.append(dimbox('Small rust chip localized to boot corner',(xx,-.267,z),(random.uniform(.010,.024),.009,.014),steel,.003,2))
 # Area-specific tint chips stay away from accessible doors. Low profile supports permit wall alignment.
 countModules=3
 for i in range(countModules):
  x=(-.654+i*.654) if k==0 else (-.40+.40*i)
  yy=-.239 if k==0 else -.197
  for side in (-1,1):
   h.append(dimbox('Support foot steel base below kick seam',(x+side*.142,yy+.023,.018),(.082,.080,.036),steel,.005,3))
   h.append(cyl('Recessed shoe upright fastener',(x+side*.142,yy-.02,.041),.010,.012,steel,(0,-1,0),12,.001))
  for v in range(4):
   h.append(dimbox('Sparse pitting fleck in damp boot-line',(x+random.uniform(-.18,.23),yy-.036,.067+v*.021),
     (random.uniform(.014,.049),.009,.010),steel,.003,2,random.uniform(-.09,.09)))
 groups=[merge_role(c,'CASE_carcass_lining_and_plinth'),merge_role(d,'DOOR_closed_or_open_static_leaves'),merge_role(h,'DETAIL_hinges_oxide_and_hardware')]
 obs=sum(groups,[])
 for o in obs:uv_stable(o);clean(o)
 bpy.context.view_layer.update()
 cols=[(-.654,0,.654),(-.4,0,.4)][k]
 vox=tree(obs)
 z=.52; xs=[.055,.105,.143] if k else list(cols)
 depth=[]
 for x in xs:
  hIt=vox.ray_cast(Vector((x,-.85,z)),Vector((0,1,0)),1.3)[0]
  depth.append(round(hIt.y,4) if hIt is not None else None)
 assert all(hh is not None for hh in depth),depth
 if k:assert min(depth)>.04,('Open cavity behind leaf',depth)
 else:assert max(depth)<-.20,('Closed locker door',depth)
 nums=triangle_count(obs);assert 5000<=nums<=30000,nums
 tag=['A_linked_steel_tall_lockers','B_damp_staff_lockers_open_locker'][k]
 info=dict(variant=tag,triangles=nums,case_front_probe_y_m=depth,bounds_m=[[round(f((o.matrix_world@v.co)[j] for o in obs for v in o.data.vertices),4) for j in range(3)] for f in (min,max)])
 rec.append(info);print('LOCKER_QA',json.dumps(info),flush=True)
 bpy.ops.object.select_all(action='DESELECT')
 for o in obs:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(tag+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',use_mesh_modifiers=True,path_mode='RELATIVE',embed_textures=False,bake_anim=False)
 dimbox('Backdrop wall not included',(0,.58,1.35),(4.60,.27,2.70),con,.014,3)
 dimbox('Backdrop floor not included',(0,.07,-.145),(5.0,4.02,.286),con,.015,3)
 view=set_camera(scene)
 view('preview_'+('A_tall_row' if k==0 else 'B_open_bank')+'.png',(1.91 if k==0 else -1.61,-3.28,1.61),(0,-.02,.951),40)
 if k:view('preview_B_open_detail.png',(.64,-1.18,1.18),(.025,-.02,.55),48)
with (out/'manifest.json').open('w',encoding='utf-8') as f:json.dump(rec,f,indent=2)