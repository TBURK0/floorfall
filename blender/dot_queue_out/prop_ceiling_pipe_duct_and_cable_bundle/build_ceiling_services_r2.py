import math,random,json,hashlib,shutil
from pathlib import Path
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
out=D/'stage_r2'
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
 return [obj]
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

import bmesh
for index in ('parts01','parts02'):
 matspec[index]=('','',1,.54); tex[index]={}
 for ch,orig in [('albedo','diff'),('normal_gl','nor_gl'),('roughness','rough')]:
  q=D/('duct_'+index+'_'+orig+'.png');p=out/('duct_'+index+'_'+ch+'.png')
  shutil.copyfile(q,p);tex[index][ch]=p
def box(n,p,d,m,e=.008,s=2,ang=0):
 return dimbox(n,p,d,m,e,1 if e<=.004 else s,ang)
def fixed_cyl(n,p,r,h,m,axis=(0,0,1),N=16):
 o=cyl(n,p,r,h,m,axis=axis,n=N,be=.0013);paint_uv(o,.42);return o
def load_meshes(stem):
 previous=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=str(D/(stem+'.fbx')),use_anim=False)
 result={}
 for o in set(bpy.data.objects)-previous:
  if o.type=='MESH':
   w=o.matrix_world.copy();me=o.data.copy();me.transform(w);result[o.name]=me;bpy.data.objects.remove(o,do_unlink=True)
 return result
def select(meid,source,name,pos,maxis,role,material,center_axis=True):
 n=source[meid].copy(); o=bpy.data.objects.new(name,n);bpy.context.collection.objects.link(o)
 xf=Matrix.Rotation(maxis,4,'Z') if role!='pipe' else (Matrix.Rotation(math.pi/2,4,'Y') if role=='pipe' else Matrix.Identity(4))
 n.transform(xf)
 co=Vector(tuple((min(v.co[i] for v in n.vertices)+max(v.co[i] for v in n.vertices))*.5 for i in range(3)))
 o.data.transform(Matrix.Translation(Vector(pos)-co))
 if isinstance(material,list):
  for i,s in enumerate(o.material_slots):s.material=material[1] if 'parts02' in s.name else material[0]
 else:
  o.data.materials.clear();o.data.materials.append(material);paint_uv(o,.65)
 return o
def tube(n,pts,r,m,sides=18,scale=1):
 v=[];f=[]
 for i,p in enumerate(pts):
  p=Vector(p);t=(Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(i-1,0)])).normalized()
  u=t.cross(Vector((1,0,0))).normalized()
  if u.length<.4:u=t.cross(Vector((0,1,0))).normalized()
  q=t.cross(u)
  for j in range(sides):
   a=j*math.tau/sides
   v.append(p+r*(math.cos(a)*u+scale*math.sin(a)*q))
 for i in range(len(pts)-1):
  for j in range(sides):
   k=(j+1)%sides;f.append((i*sides+j,i*sides+k,(i+1)*sides+k,(i+1)*sides+j))
 f.append(tuple(range(sides-1,-1,-1)));f.append(tuple((len(pts)-1)*sides+j for j in range(sides)))
 ob=part(n,v,f,m,width=0)
 for p in ob.data.polygons:p.use_smooth=len(p.vertices)==4
 return ob
def collar(n,p,r,axis,m):
 x,y,z=p;ob=fixed_cyl(n,p,r,.038,m,axis,N=22)
 return ob
def capacity(oo):
 for o in oo:o.data.calc_loop_triangles()
 return sum(len(o.data.loop_triangles) for o in oo)
def bvh2(o):
 me=o.data;me.calc_loop_triangles()
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in me.vertices],[tuple(t.vertices) for t in me.loop_triangles],all_triangles=True)
def stamp(n,txt,p,m):
 f=bpy.data.curves.new(n,'FONT');f.body=txt;f.size=.039
 o=bpy.data.objects.new(n,f);bpy.context.collection.objects.link(o);o.location=p;o.rotation_euler=(math.pi/2,0,0);o.data.materials.append(m)
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');o=bpy.context.object;paint_uv(o,.3);return o
outcome=[]
for k in (0,1):
 sh=bpy_init();random.seed(2287+k)
 p01=mat('Physically oxidized original elbow atlas','parts01')
 p02=mat('Original flattened duct steel worn UV atlas','parts02')
 steel=mat('Subdued repaired steel fastening and support detail','Steel')
 hose=mat('Dry oxidized insulating rubber and sleeves',base=(.052,.054,.044),rough=.87)
 taupe=mat('Aged plasterlike sheath subdued beige',base=(.189,.175,.125),rough=.87)
 off=mat('Nonemissive legend paint',base=(.325,.284,.206),rough=.71)
 concrete=mat('Review only service ceiling concrete face','Masonry')
 d=load_meshes('modular_airduct_rectangular_01');p=load_meshes('modular_pipes');c=load_meshes('modular_electric_cables')
 duct=[];pipe=[];loom=[]
 dx=(.0 if not k else -.12);dy=.122;dz=2.82;attach=3.215
 def air(part,n,x,y,z,a=-math.pi/2):
  return select('modular_airduct_rectangular_01_'+part,d,n,(x,y,z),a,'duct',[p01,p02])
 duct.append(air('tripple_01','Donor primary continuous folded rectangular airduct',-.90+dx,dy,dz))
 duct.append(air('tripple_01' if not k else 'double_01','Visible downstream section joined across a common flange',(.90 if not k else .60)+dx,dy,dz))
 if k:
  # Partial turned branch has visible structural connection through the donor elbow, with short terminal cap.
  duct.append(air('bend_02','End return elbow with retained donor seams',1.49+dx,dy+.092,dz))
  duct.append(box('Folded seam lap sits across elbow underrun',(1.181+dx,dy+.018,dz-.239),(.255,.645,.048),steel,.013,3))
  for yy in (dy-.285,dy+.317):
   duct.append(box('Elbow joint formed seam return',(1.172+dx,yy,dz-.197),(.249,.033,.110),steel,.010,3))
  duct.append(box('Inert framed end outlet behind shortest duct branch',(1.64+dx,.528,dz),(.523,.167,.498),steel,.018,3))
 else:
  duct.append(box('Shallow closed terminal cross end cap',(1.817,dy,dz),(.086,.631,.503),steel,.011,3))
 duct.append(box('Fixed reverse-end flange rectangle',(-1.803+dx,dy,dz),(.119,.680,.529),steel,.012,3))
 for xx in ((dx-.960,dx+.225,dx+1.278) if not k else (dx-.83,dx+.16,dx+1.366)):
  duct.append(box('Wide formed saddle spans beneath air duct',(xx,dy,dz-.265),(.097,.786,.063),steel,.012,3))
  for yy in (dy-.376,dy+.376):
   duct.append(fixed_cyl('Duct ceiling insert rod from saddle to ceiling anchor',(xx,yy,(dz-.264+attach)/2),.011,attach-(dz-.264),steel,N=14))
   duct.append(box('Steel ceiling hanger bearing plate',(xx,yy,attach-.012),(.107,.080,.024),steel,.011,3))
   for z in (dz-.290,dz-.240,attach-.030):
    duct.append(fixed_cyl('Rust-softened support rod retained nut',(xx,yy,z),.023,.025,steel,N=10))
 # Side and lower visible scuttle physically attached to the duct skin; no emission or added lights.
 duct.append(box('Duct hinged inspection plate thick enough for bevel',(dx-.343,dy-.337,dz-.039),(.575,.044,.234),steel,.018,3))
 duct.append(box('Backed original route ID plaque',(dx-.35,dy-.362,dz-.024),(.379,.014,.088),hose,.010,3))
 duct.append(stamp('Nonemissive painted duct identification','EXTRACT' if k else 'VENT 04',(dx-.477,dy-.371,dz-.043),off))
 for yy,zz,px in [(dy-.485,2.721,0),(dy+.505,2.656,.024)]:
  for a in (-1,1):
   xx=a*.97+dx
   pipe.append(select('pipe_200cm_metal',p,'Industrial reused meter-segment support rail',(xx,yy,zz),0,'pipe',steel))
  pipe.append(collar('Fixed 90mm taper connector seam',(dx,yy,zz),.067,(1,0,0),steel))
  for xx in (-1.54,-.54,.48,1.48):
   pipe.append(collar('Pipe wall visually unbroken with lipped receive ring',(xx+dx,yy,zz),.058,(1,0,0),steel))
  if k:
   xx=1.966+dx
   pipe.append(tube('Physically connected bent diversion pipe',[(xx-.06,yy,zz),(xx+.022,yy,zz),(xx+.123,yy+.051,zz-.019),(xx+.17,yy+.117,zz-.070),(xx+.17,yy+.147,zz-.172),(xx+.169,yy+.151,zz-.270)],.049,steel))
   pipe.append(collar('Safe sealed endpoint on waste branch art',(xx+.169,yy+.151,zz-.272),.061,(0,0,1),steel))
  for xx in (-1.255,-.13,1.118):
   px=xx+dx;pin=attach-.003
   pipe.append(box('Contained sprung pipe support jaw seat',(px,yy,zz-.063),(.095,.198,.037),steel,.011,3))
   for side in (-1,1):
    ya=yy+.072*side
    pipe.append(fixed_cyl('Fixed overhead pipe hanging rod',(px,ya,(zz+pin)/2),.009,pin-zz,steel,N=12))
   pipe.append(box('Overhead load bearing pipe plate',(px,yy,pin-.012),(.100,.212,.021),steel,.008,3))
 if k:
  vo=select('pipe_valve_small_2_metal',p,'Donor seated visible flow handwheel static',(dx-.518,dy-.507,2.682),0,'pipe',steel)
 else:
  vo=select('pipe_valve_small_1_metal',p,'Donor seated visible flow handwheel static',(dx+.779,dy+.51,2.618),0,'pipe',steel)
 pipe.append(vo)
 # Repaired cable loom runs under thin outer carrier, exits into donor junction box, and reads independently from ducts.
 boom=-.697
 for j in range(5):
  y=boom+.025*j
  pts=[]
  for step in range(11):
   xx=-1.776+step*.338
   z=2.965-.037*math.sin(math.pi*(step%4)/4)-.008*(j%3)
   if k and step>6:z-=.055*(step-6)
   pts.append((xx+dx,y+.006*math.sin(step+j),z))
  if k:pts.extend([(1.70+dx,boom+.12,2.70),(1.72+dx,boom+.154,2.60)])
  loom.append(tube('Static cloth-jacket machine cable continuous sagged span',pts,.008+(j%2)*.002,hose if j!=1 else taupe,sides=10))
 for xx in (-1.49,-.54,.48,1.46):
  zz=2.953-(.14 if k and xx>1 else 0)
  loom.append(box('Cable comb fastens all five jacket paths',(xx+dx,boom+.052,zz),(.070,.161,.037),steel,.007,3))
  loom.append(fixed_cyl('Ceiling comb hanger positively pins load',(xx+dx,boom+.052,(attach+zz)/2),.008,attach-zz,steel,N=12))
  loom.append(box('Cable comb ceiling anchor plate',(xx+dx,boom+.052,attach-.01),(.110,.097,.020),steel,.008,3))
 lid=select('cable_box_4way',c,'Donor passive junction box physically mounted around rope endpoint',((1.64 if k else -1.78)+dx,boom+.070,2.61 if k else 2.954),0,'box',steel)
 loom.append(lid)
 for px in (1.55,1.72) if k else (-1.79,-1.68):
  loom.append(box('Junction wrap edge closed return',(px+dx,boom+.075,2.611 if k else 2.945),(.023,.130,.097),hose,.006,2))
 for jj,step in enumerate((1,3,4,6,8,9)):
  x=-1.776+step*.338
  z=2.965-.037*math.sin(math.pi*(step%4)/4)-.009
  if k and step>6:z-=.055*(step-6)
  loom.append(box('Retaining loop physically spans the cable center rows',(x+dx,boom+.050,z-.005),(.038,.126,.024),taupe,.004,2))
 do=merge_role(duct,'DUCT_connected_sheet_metal')
 po=merge_role(pipe,'PIPE_continuous_joints_and_hangers')
 lo=merge_role(loom,'LOOM_anchored_inactive_junction_wiring')
 allobs=do+po+lo
 for o in allobs:uv_stable(o);clean(o)
 parts=[capacity([x]) for x in allobs]
 assert 5000<=sum(parts)<=50000 and max(parts)<=30000,parts
 detect=[]
 for o in allobs:
  vv=[o.matrix_world@v.co for v in o.data.vertices]
  bounds=[(round(min(v[i] for v in vv),5),round(max(v[i] for v in vv),5)) for i in range(3)]
  assert bounds[2][0]>2.24 and 3.164<bounds[2][1]<3.295,bounds
  detect.append(bounds)
 m=bvh2(do[0]);checks=[]
 for x in (-1.47,-1.015,-.58,.03,.535,.958):
  for y in (dy-.161,dy+.158):
   pos=m.ray_cast(Vector((x+dx,y,1.95)),Vector((0,0,1)),1.24)[0]
   assert pos is not None and pos.z>2.24
   checks.append([round(x+dx,6),y,round(pos.z,5)])
 ident='A_straight_ceiling_service' if not k else 'B_turned_service_ceiling'
 outcome.append(dict(id=ident,parts=parts,bounds=detect,duct_clearance=checks)); print('CEILING',outcome[-1],flush=True)
 bpy.ops.object.select_all(action='DESELECT')
 for o in allobs:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(ident+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',use_mesh_modifiers=True,path_mode='RELATIVE',embed_textures=False,bake_anim=False)
 box('Preview ceiling slab only',(0,0,3.34),(6,2.2,.25),concrete,.012,3)
 box('Preview far wall only',(0,1.23,1.75),(7,.24,3.50),concrete,.012,3)
 box('Preview floor only',(0,0,-.13),(7,5,.26),concrete,.015,3)
 v=set_camera(sh)
 v('preview_'+('B_turned_ceiling' if k else 'A_straight_ceiling')+'.png',(2.81 if k else -2.51,-4.01,1.72),(0,.0,2.78),34)
 if k:v('preview_B_overhead_joints.png',(1.35,-1.79,1.99),(.76,-.125,2.745),42)
(out/'manifest.json').write_text(json.dumps(outcome,indent=2))