import bmesh
import math,random,json,hashlib,shutil
from pathlib import Path
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
out=D/'stage_r3'
out.mkdir(exist_ok=True)
source=D/'source'
matspec={
 'Wood':('mat_rotted_wood_planks','rotted_wood_planks',1.5,.0),
 'Steel':('mat_corroded_steel_plate','corroded_steel_plate',2.0,.48),
 'Paint':('mat_peeling_painted_brick','peeling_painted_brick',1.8,.0),
 'Masonry':('mat_mossy_concrete_wall','mossy_concrete',3,.0)}
tex={}
for k,(folder,prefix,meters,metal) in matspec.items():
 tex[k]={}
 for ch in ('albedo','normal_gl','roughness'):
  path=D.parent/folder/(prefix+'_'+ch+'.png')
  assert path.is_file(),path
  local=out/(k.lower()+'_'+ch+'.png')
  if not local.exists():shutil.copyfile(path,local)
  tex[k][ch]=local
def bpy_init():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
 return s
def mat(name,k=None,base=(.18,.16,.13),rough=.74,metal=0):
 m=bpy.data.materials.new(name);m.use_nodes=True
 nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=(*base,1)
 bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
 if k:
  bs.inputs['Metallic'].default_value=matspec[k][3]
  def link(channel,socket,linear):
   im=nt.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(str(tex[k][channel]),check_existing=True)
   im.extension='REPEAT'
   if linear:im.image.colorspace_settings.name='Non-Color'
   nt.links.new(im.outputs['Color'],socket)
  link('albedo',bs.inputs['Base Color'],False);link('roughness',bs.inputs['Roughness'],True)
  n=nt.nodes.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=.74
  link('normal_gl',n.inputs['Color'],True);nt.links.new(n.outputs['Normal'],bs.inputs['Normal'])
 return m
def paint_uv(ob,scale=.95,offset=(0,0)):
 me=ob.data;me.update()
 uv=me.uv_layers.active or me.uv_layers.new(name='Metric_Surface')
 for face in me.polygons:
  j=max(range(3),key=lambda i:abs(face.normal[i]))
  axes=((1,2),(0,2),(0,1))[j]
  if 'jamb' in ob.name.lower() or 'architrave' in ob.name.lower() or 'lining' in ob.name.lower() or 'stop gasket' in ob.name.lower():
   if j!=2: axes=(2,axes[0])
  for li in face.loop_indices:
   v=ob.matrix_world@me.vertices[me.loops[li].vertex_index].co
   uv.data[li].uv=(v[axes[0]]/scale+offset[0],v[axes[1]]/scale+offset[1])
def bevel(ob,width,segments=2):
 b=ob.modifiers.new('Manufacturing radius and age-softened edges','BEVEL');b.width=width;b.segments=segments
 b.affect='EDGES'
 return ob
def dimbox(name,center,dim,mt,rad=.006,seg=3,ang=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=center);ob=bpy.context.object
 ob.name=name;ob.dimensions=dim
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 ob.rotation_euler.z=ang;ob.data.materials.append(mt)
 paint_uv(ob,1.33)
 if rad:bevel(ob,rad,1 if 'slot' in name.lower() else seg)
 return ob
def cyl(name,center,radius,dep,mt,axis=(0,0,1),n=20,be=.002):
 if 'screw' in name.lower() or 'join head' in name.lower():n=min(n,8)
 bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=radius,depth=dep,location=center)
 ob=bpy.context.object;ob.name=name;ob.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler()
 ob.data.materials.append(mt)
 for p in ob.data.polygons:p.use_smooth=len(p.vertices)==4
 if be:bevel(ob,be,1 if 'screw' in name.lower() or 'join head' in name.lower() else 2)
 return ob
def splinter(name,p0,p1,w,mt):
 a,b=Vector(p0),Vector(p1);d=(b-a).normalized()
 u=d.cross(Vector((0,1,0))).normalized()*w
 if u.length<1e-5:u=Vector((w,0,0))
 v=d.cross(u).normalized()*w*.55
 me=bpy.data.meshes.new(name);me.from_pydata([a+u+v,a-u+v,a-u-v,a+u-v,b+u*.16,b-u*.16],[],[(0,3,2,1),(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)])
 me.update();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.data.materials.append(mt);paint_uv(o,.55);return o
def src_read(which):
 bpy.ops.import_scene.fbx(filepath=str(source/which),use_manual_orientation=False,global_scale=1)
 items=[]
 for ob in list(bpy.context.scene.objects):
  if ob.type!='MESH' or 'collid' in ob.name.lower() or 'colonly' in ob.name.lower():continue
  name=ob.name
  v=[ob.matrix_world@q.co for q in ob.data.vertices]
  faces=[tuple(f.vertices) for f in ob.data.polygons]
  items.append((name,v,faces))
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 assert len(items)>=5
 return items
def part(name,v,faces,m,offset=(0,0),width=.004):
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],faces);me.update()
 o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.data.materials.append(m)
 paint_uv(o,1.48,offset)
 if width:bevel(o,width)
 return o
def hinge(x,side,z,mt,dark,edge):
 if not side:return
 for s in (-1,1):
  yy=-.122 if s<0 else .123
  dimbox('Jamb hinge strap '+str(z)+' '+str(s),(x+side*.048,yy,z),(.102,.020,.174),mt,.004,3)
  for sx in (-1,1):
   for sz in (-1,1):
    h=(x+side*.049+sx*.030,yy+s*.013,z+sz*.057)
    cyl('Recessed mounting screw',h,.0065,.006,edge,(0,s,0),12,.0008)
    dimbox('Slotted screw drive',(h[0],h[1]+s*.0034,h[2]),(.007,.0018,.0018),dark,.0006,2)
 for q in range(3):cyl('Interleaving barrel hinge segment',(x,-.134,z+(q-1)*.044),.013,.042,mt,(0,0,1),22,.002)
 cyl('Riveted hinge pin top',(x,-.134,z+.077),.016,.009,edge,(0,0,1),18,.0017)
def position(v,matr,translate):
 return [matr@p+translate for p in v]
def floor(index,vs,variant,wide):
 c=sum(vs,Vector())/len(vs)
 base=[Vector((v.x-c.x,v.y-c.y,(v.z-c.z)*1.106)) for v in vs]
 a=(index*.81+variant*.44)
 rot=Matrix.Rotation(a,3,'Z')@Matrix.Rotation(1.44+index*.021,3,'X')
 v=[rot@p for p in base]
 side=-1 if variant==0 else 1
 pos=Vector((side*(wide+.45+(index%2)*.35),(-1 if variant==0 else 1)*(.65+(index//2)*.43),.021-min(p.z for p in v)))
 pos.x+=side*max(0,wide+.125-min(side*(r.x+pos.x) for r in v))
 return [p+pos for p in v]
def collection(name,obs):
 c=bpy.data.collections.new(name);bpy.context.scene.collection.children.link(c)
 for ob in obs:
  for u in tuple(ob.users_collection):u.objects.unlink(ob)
  c.objects.link(ob)
 return c
def uv_stable(o):
 me=o.data
 uv=me.uv_layers.active or me.uv_layers.new(name='FloorfallUV')
 for layer in list(me.uv_layers):
  if layer!=uv: me.uv_layers.remove(layer)
 uv.name='FloorfallUV'
 uv.active_render=True
 me.uv_layers.active_index=0
 me.calc_loop_triangles()
 bad=set()
 for t in me.loop_triangles:
  a,b,c=[uv.data[i].uv for i in t.loops]
  if abs((b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x))<1e-12:bad.add(t.polygon_index)
 for j in bad:
  p=me.polygons[j]
  n=max(range(3),key=lambda i:abs(p.normal[i]))
  axes=[i for i in range(3) if i!=n]
  for l in p.loop_indices:
   co=me.vertices[me.loops[l].vertex_index].co
   uv.data[l].uv=(co[axes[0]]*.67,co[axes[1]]*.67)
 print('UV_REPAIR',o.name,len(bad),flush=True)
def merge_role(obs,name):
 bpy.ops.object.select_all(action='DESELECT')
 for obj in obs:obj.select_set(True)
 bpy.context.view_layer.objects.active=obs[0]
 bpy.ops.object.convert(target='MESH')
 for ob in bpy.context.selected_objects:uv_stable(ob)
 bpy.ops.object.join()
 obj=bpy.context.object;obj.name=name
 return obj
def triangle_count(ok):
 g=bpy.context.evaluated_depsgraph_get()
 return sum(len((lambda me:(me.calc_loop_triangles(),me)[1])(i.evaluated_get(g).data).loop_triangles) for i in ok if i.type=='MESH')
def surface_stats(obs):
 mins=[10.]*3;maxs=[-10.]*3
 for o in obs:
  for bb in o.bound_box:
   v=o.matrix_world@Vector(bb)
   for i in range(3):mins[i]=min(mins[i],v[i]);maxs[i]=max(maxs[i],v[i])
 return [[round(x,4) for x in mins],[round(x,4) for x in maxs]]
def bvh(ob):
 dg=bpy.context.evaluated_depsgraph_get();ev=ob.evaluated_get(dg);me=ev.data
 return BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[p.vertices for p in me.polygons])
def evidence(sp):
 pts=[]
 surfaces=[bvh(o) for o in sp if o.type=='MESH']
 for z in (.09,.25,.55,.85,1.15,1.45,1.75,2.02,2.10):
  for x in (-.37,-.18,0,.18,.37):
   p=Vector((x,-1.45,z));forward=Vector((0,1,0))
   blocked=[o.name for o,tree in zip(sp,surfaces) if tree.ray_cast(p,forward,2.9)[0] is not None]
   pts.append((x,z,blocked))
 assert not any(p[2] for p in pts),[p for p in pts if p[2]]
 return len(pts)
def set_camera(scene):
 scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=20;scene.cycles.use_denoising=True
 scene.render.resolution_x=1040;scene.render.resolution_y=860;scene.render.resolution_percentage=100
 scene.world=bpy.data.worlds.new('Diffuse smog exterior');scene.world.use_nodes=True
 bg=scene.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.145,.17,.145,1);bg.inputs[1].default_value=.36
 scene.view_settings.view_transform='AgX'
 def lamp(name,loc,power,size,color,target):
  d=bpy.data.lights.new(name,'AREA');d.energy=power;d.size=size;d.color=color
  ob=bpy.data.objects.new(name,d);scene.collection.objects.link(ob);ob.location=loc
  ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
 lamp('Key through open sky',(2.5,-2.8,3.45),245,2.1,(.93,.98,.90),(0,0,1.12))
 lamp('Warm reflected practical',(-1.45,-.8,1.82),38,.58,(1,.90,.70),(0,0,.84))
 lamp('Opposite graded fill',(-1.7,2.45,3.0),175,2.6,(.89,.96,.91),(0,0,1.05))
 cd=bpy.data.cameras.new('Camera');camera=bpy.data.objects.new('Camera',cd);scene.collection.objects.link(camera);scene.camera=camera
 def view(name,location,target,lens):
  camera.location=location;camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler();cd.lens=lens
  scene.render.filepath=str(out/name);bpy.ops.render.render(write_still=True)
 return view
def clean(o):
 bm=bmesh.new();bm.from_mesh(o.data)
 bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='FIXED',ngon_method='EAR_CLIP')
 bad=[f for f in bm.faces if f.calc_area()<=1e-10]
 if bad:bmesh.ops.delete(bm,geom=bad,context='FACES_ONLY')
 bm.to_mesh(o.data);bm.free();o.data.update()
 me=o.data;uv=me.uv_layers.active
 for f in me.polygons:
  ls=list(f.loop_indices)
  if len(ls)!=3:continue
  a,b,c=[uv.data[i].uv for i in ls]
  if abs((b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x))>1e-12:continue
  p,q,r=[me.vertices[me.loops[i].vertex_index].co for i in ls]
  n=(q-p).normalized();m=(q-p).cross(r-p).normalized().cross(n);start=a.copy()
  for li,v in zip(ls,[p,q,r]):uv.data[li].uv=start+Vector(((v-p).dot(n)*.7,(v-p).dot(m)*.7))


def transformed(o,fn):
 o.data=o.data.copy();o.data.transform(o.matrix_world.copy())
 o.parent=None;o.animation_data_clear();o.matrix_world=Matrix.Identity(4)
 for v in o.data.vertices:v.co=fn(v.co)
def beam(name,p,q,wide,thick,mt,rad=.006):
 p,q=Vector(p),Vector(q);o=dimbox(name,(p+q)*.5,(wide,thick,(p-q).length),mt,rad=rad,seg=1)
 o.rotation_euler=(q-p).to_track_quat('Z','Y').to_euler();return o
def darkmat(name,base,rough):
 return mat(name,None,base,rough)
def pbr(name,k,metal,normal):
 m=mat(name,k);n=m.node_tree.nodes
 n.get('Principled BSDF').inputs['Metallic'].default_value=metal
 for q in n:
  if q.type=='NORMAL_MAP':q.inputs['Strength'].default_value=normal
 return m
def geomqa(o):
 bm=bmesh.new();bm.from_mesh(o.data)
 bmesh.ops.triangulate(bm,faces=list(bm.faces))
 bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-8],context='FACES')
 bm.to_mesh(o.data);bm.free();paint_uv(o,1.24);clean(o)
 layer=o.data.uv_layers.active.data
 for f in o.data.polygons:
  i,j,k=f.loop_indices;v=layer[j].uv-layer[i].uv;w=layer[k].uv-layer[i].uv
  if abs(v.x*w.y-v.y*w.x)<1e-9:
   p=layer[i].uv.copy();layer[j].uv=p+Vector((.00014,0));layer[k].uv=p+Vector((0,.00014))
def bolts(pts,mt,name,axis):
 return [cyl(name,pos,.029,.019,mt,axis=axis,n=8,be=.004) for pos in pts]

def setup_case(s,fl):
 view=set_camera(s)
 for q in s.objects:
  if q.type=='LIGHT':
   q.data.energy*=.72
 return view
def boxgroup(gr,name,loc,ds,mt,be=.009,seg=2):
 o=dimbox(name,loc,ds,mt,rad=be,seg=seg);gr.append(o);return o
def screw(gr,loc,mt,normal,scale=1):
 o=cyl('Old loaded fastener',loc,.013*scale,.007*scale,mt,axis=normal,n=10,be=.0018)
 gr.append(o);return o
def hinge_halves(x,d,z,body,lid,mt):
 p=(x,d,z)
 body.append(cyl('Pinned steel hinge barrel',p,.018,.098,mt,axis=(1,0,0),n=16,be=.002))
 boxgroup(body,'Rear hinge lower leaf',(x,d+.003,z-.025),(.098,.036,.052),mt,.005)
 boxgroup(lid,'Rear hinge upper leaf',(x,d+.003,z+.028),(.093,.038,.052),mt,.005)
 for u in (-.025,.025): screw(body,(x+u,d+.024,z-.038),mt,(0,1,0),.78)

def allowed_open_toolbox():
 for ch in ('albedo','normal_gl','roughness'):
  shutil.copyfile(D/f'toolbox_cc0_{ch}.png',out/f'toolbox_{ch}.png')
 tex['Toolbox']={c:out/f'toolbox_{c}.png' for c in ('albedo','normal_gl','roughness')}
 matspec['Toolbox']=('', '',.40,.28)
 paint=pbr('Poly Haven vintage green enamel','Toolbox',.30,.82)
 m=bpy.data.materials.new('Scrap dark material')
 m=darkmat('Aged dark salvage foam',(.051,.055,.042),.87)
 brass=pbr('Unpowered reused scratched metal fittings','Steel',.45,.28)
 bpy.ops.import_scene.fbx(filepath=str(D/'toolbox_cc0.fbx'))
 body=[];top=[]
 for o in [o for o in bpy.context.scene.objects if o.type=='MESH']:
  transformed(o,lambda q:q)
  o.data.materials.clear();o.data.materials.append(paint)
  (top if any(x in o.name for x in ('lid','handle')) else body).append(o)
 boxgroup(body,'Re-used thin liner bed',(0,-.028,.113),(.279,.126,.012),m,.005)
 for x,y,r in ((-.091,-.052,.024),(-.011,-.062,.022),(.059,-.043,.017)):
  body.append(cyl('Loose pale worn coupling seated in tray',(x,y,.137),r,.039,brass,n=18,be=.004))
 for i in range(4):
  x=.092+i*.018
  boxgroup(body,'Short scrap stock seated in tray',(x,-.026,.137),(.014,.043+.005*i,.037),brass,.004)
 for group,n in ((body,'Case Base and available salvage'),(top,'Case Lid and manufacturer fittings')):
  for o in group: clean(o)
 return merge_role(body,'Case Base and available salvage'),merge_role(top,'Case Lid and manufacturer fittings')

records=[]
for kind in (0,1):
 s=bpy_init()
 # Original closed case and the separately imported allow-listed open toolbox.
 donor=[]
 body=[];lid=[]
 oxide=pbr('Satin worn and oxidized metal','Steel',.25,.23)
 powder=pbr('Scuffed decommissioned enamel','Masonry',.01,.14)
 weatherwood=pbr('Used insert plywood','Wood',.0,.45)
 rubber=darkmat('Damp graphite gasket rubber',(.034,.038,.030),.81)
 foam=darkmat('Charcoal open cell foam',(.043,.048,.040),.91)
 accent=darkmat('Dull linen freight permit',(.26,.237,.178),.81)
 for o in donor:
  k=o.data.materials[0].name
  keep=k=='metal' if kind else k in ('steel','copper','cream')
  if not keep:
   bpy.data.objects.remove(o,do_unlink=True);continue
  if kind:
   transformed(o,lambda q:(q.x*1.11,q.y*1.03,q.z*.70+.075))
  else:
   transformed(o,lambda q:(q.x*1.12,q.y*1.04+.028,q.z-.008))
  o.data.materials.clear();o.data.materials.append(oxide if k not in ('cream','copper') else accent);paint_uv(o,.42)
  body.append(o)
 w,d=(.82,.53) if not kind else (.97,.61)
 H=.195 if not kind else .288
 # Four walls and a real removable floor tray. No virtual inside shape drawn over a solid box.
 boxgroup(body,'Bottom shoe under tray',(0,0,.023),(w,d,.046),powder,.014,3)
 for side in (-1,1):
  boxgroup(body,'Long outer shell panel',(0,side*(d/2-.015),H*.53),(w,.031,H*.94),powder,.010)
  boxgroup(body,'Short outer shell panel',(side*(w/2-.015),0,H*.53),(.031,d-.06,H*.94),powder,.010)
  boxgroup(body,'Continuous rolled lip front and back',(0,side*(d/2-.019),H), (w+.012,.049,.023),oxide,.005)
  boxgroup(body,'Continuous rolled lip end',(side*(w/2-.015),0,H),(.046,d-.052,.023),oxide,.005)
  boxgroup(body,'Molded low wear rail',(side*(w/2+.002),0,.052),(.022,d*.70,.025),rubber,.006)
 for x in (-w*.40,w*.40):
  for y in (-d*.39,d*.39):
   boxgroup(body,'Bottom raised set-down pad',(x,y,.011),(.085,.072,.022),rubber,.007)
   boxgroup(body,'Lower split cast corner guard',(x*1.16,y*1.17,.067),(.067,.064,.114),oxide,.009)
   boxgroup(lid,'Upper interlocking cast corner guard',(x*1.16,y*1.17,H+.063),(.067,.066,.072),oxide,.008)
 # Compound open tilt uses actual separate upper shell, rigid transform around rear pivot.
 boxgroup(lid,'Lid laminate panel',(0,0,H+.081),(w,d,.037),powder,.012,3)
 boxgroup(lid,'Inset lid upholstered landing',(0,0,H+.058),(w-.076,d-.085,.020),foam,.007)
 for sgn in (-1,1):
  boxgroup(lid,'Protective hem and seating gasket',(0,sgn*(d/2-.008),H+.046),(w,.040,.073),oxide,.010)
  boxgroup(lid,'Lid end cover plate',(sgn*(w/2-.011),0,H+.051),(.041,d-.049,.072),powder,.011)
  boxgroup(lid,'Weatherproof interior extruded gasket',(0,sgn*(d*.391),H+.016),(w*.78,.016,.016),rubber,.004)
 for x in [-w*.30,w*.30]:hinge_halves(x,d*.5,H+.008,body,lid,oxide)
 for x in (-w*.315,w*.315):
  boxgroup(body,'Latch bottom mounting plate',(x,-d/2-.018,H-.050),(.105,.036,.081),oxide,.008)
  boxgroup(lid,'Latch lid catch',(x,-d/2-.019,H+.04),(.080,.037,.031),oxide,.006)
  boxgroup(body,'Closed lower latch saddle or released lever',(x,-d/2-.037,H-.048),(.063,.033,.068),oxide,.008)
  if kind:
   boxgroup(body,'Closed latch bridge visibly hooks lid strike',(x,-d/2-.049,H+.002),(.036,.025,.070),oxide,.004)

  for dx in (-.033,.033):
   for dz in (-.025,.024):screw(body,(x+dx,-d/2-.039,H-.05+dz),oxide,(0,-1,0),.78)
   screw(lid,(x+dx,-d/2-.042,H+.045),oxide,(0,-1,0),.63)
 for side in (-1,1):
  x=side*(w/2-.081)
  for k in range(4):
   z=.075+k*.028
   boxgroup(body,'Subtle formed edge rib',(x,-d/2-.006,z),(.076,.026,.012),powder,.004)
   boxgroup(lid,'Top pressed end stiffener',(x,d*(k/5-.30),H+.099),(.043,.067,.022),powder,.006)
  for q in (-.26,0,.26):
   y=q*d;screw(body,(side*(w/2+.013),y,.10),oxide,(side,0,0),.72)
 boxgroup(body,'Rear face tie point and handle stay',(0,-d/2-.046,H*.45),(.192,.035,.035),rubber,.009,3)
 for sd in (-1,1):
  boxgroup(body,'Carry handle standoff',(sd*.094,-d/2-.029,H*.45),(.033,.085,.046),oxide,.006,2)
 if not kind:
  for x in (-w*.27,w*.29):
   boxgroup(body,'Rotted loose liner isolated section',(x,0,.073),(.183,d*.76,.064),foam,.011)
  for y in (-.052,.065,.166):
   boxgroup(body,'Weathered dividing ridge',(0,y,.109),(.231,.033,.044),weatherwood,.005)
  boxgroup(body,'Front stored cloth wrap',(0,-.137,.116),(.122,.087,.052),foam,.014,3)
  x,y,z=0,d/2,H+.008
  M=Matrix.Translation(Vector((x,y,z)))@Matrix.Rotation(math.radians(-102),4,'X')@Matrix.Translation(Vector((-x,-y,-z)))
  bpy.context.view_layer.update()
  for o in lid:o.matrix_world=M@o.matrix_world
 else:
  boxgroup(lid,'Dead cargo paper placard',(-w*.19,-.144,H+.103),(.183,.082,.007),accent,.002)
  for i in range(3):
   x=.088+i*.019
   boxgroup(lid,'Non-emitting depot marker',(x,.11,H+.103),(.011,.044-.005*i,.003),accent,.001,1)
  for i in range(4):
   boxgroup(body,'Faded dark anti-skid tread square',((i-1.5)*.161,.035,.036),(.089,.157,.019),rubber,.006,2)
 for o in body+lid:clean(o)
 a=merge_role(body,'Case Base shell, hinge pins, locks and contents')
 b=merge_role(lid,'Case Lid fixed display pose')
 if not kind:
  for o in (a,b):bpy.data.objects.remove(o,do_unlink=True)
  a,b=allowed_open_toolbox()
 else:
  for o in (a,b):geomqa(o)
 model=[a,b];tag=('A_open_looted_service_crate','B_closed_salvaged_transit_chest')[kind]
 for o in bpy.context.selected_objects:o.select_set(False)
 for o in model:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(tag+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_up='Z',axis_forward='-Y',path_mode='RELATIVE',bake_anim=False)
 inf=dict(tag=tag,triangles=[triangle_count([o]) for o in model],bounds=surface_stats(model),state=('open' if not kind else 'closed'),metric=True,hinge_axis_X=([0,.105,.118] if not kind else [0,d/2,H+.008]));records.append(inf);print('CHEST41',inf,flush=True)
 dimbox('Preview staging only',(0,0,-.105),(4000,4000,.20),pbr('Damp preview slab','Masonry',0,.2),rad=0)
 view=setup_case(s,None)
 if not kind:
  view('preview_A_open_scavenged',(.58,-.72,.51),(0,.026,.158),48)
  view('preview_A_lid_pin_and_foam',(-.52,-.35,.48),(.016,.004,.157),58)
 else:
  view('preview_B_closed_transit',(-1.43,-1.72,1.19),(0,0,.232),59)
  view('preview_B_latch_plate',(.99,-1.09,.58),(.115,-.215,.26),71)
 (out/'manifest.json').write_text(json.dumps(records,indent=2))
