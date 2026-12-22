import bmesh
import math,random,json,hashlib,shutil
from pathlib import Path
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
out=D/'stage_r4'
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
 b=ob.modifiers.new('Manufacturing radius and age-softened edges','BEVEL');b.width=width;b.segments=1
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

import numpy as np
inp=D/'official_inputs'
matspec['Tank']=('', '',1.8,.38)
tex['Tank']={}
for ch,suffix in (('albedo','diff_2k.jpg'),('normal_gl','nor_gl_2k.exr'),('roughness','rough_2k.exr')):
 src=inp/'textures'/('propane_tank_'+suffix)
 dest=out/('tank_'+ch+'.'+suffix.split('.')[-1])
 if ch=='albedo':
  dest=dest.with_suffix('.png')
  if not dest.exists():
   im=bpy.data.images.load(str(src))
   a=np.empty(len(im.pixels),dtype=np.float32);im.pixels.foreach_get(a)
   v=a.reshape(-1,4)[:,:3];l=v@np.array((.2126,.7152,.0722),dtype=np.float32)
   v[:]=(.35*v+.65*l[:,None])*np.array((.79,.80,.73),dtype=np.float32)
   im.pixels.foreach_set(a);im.filepath_raw=str(dest);im.file_format='PNG';im.save();bpy.data.images.remove(im)
 elif not dest.exists():shutil.copyfile(src,dest)
 tex['Tank'][ch]=dest
shellsrc=tex['Steel']['albedo']
im=bpy.data.images.load(str(shellsrc),check_existing=False)
a=np.empty(len(im.pixels),dtype=np.float32);im.pixels.foreach_get(a)
v=a.reshape(-1,4)[:,:3];L=v@np.array((.2126,.7152,.0722),dtype=np.float32)
grid=np.indices((2048,2048),dtype=np.float32)/2048
f=np.sin(grid[1]*15+1.7*np.sin(grid[0]*13+grid[1]*3.7)+.46*np.cos(grid[1]*95+grid[0]*14)).ravel()
d=np.clip((f-.47)*.092,0,.065)
v[:]=(.51*L[:,None]+d[:,None])*np.array((.65,.62,.45),dtype=np.float32)+np.array((.024,.031,.022),dtype=np.float32)
tex['Shell']=dict(tex['Steel'])
p=out/'yard_shell_albedo.png';im.pixels.foreach_set(a);im.filepath_raw=str(p);im.file_format='PNG';im.save();bpy.data.images.remove(im)
tex['Shell']['albedo']=p;matspec['Shell']=('', '',1.5,.18)
def tube(name,coords,r,mt,res=3):
 cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=6;cu.bevel_depth=r;cu.bevel_resolution=res;cu.use_fill_caps=True
 sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(coords)-1)
 for bp,co in zip(sp.bezier_points,coords):bp.co=co;bp.handle_left_type='AUTO';bp.handle_right_type='AUTO'
 o=bpy.data.objects.new(name,cu);bpy.context.collection.objects.link(o);o.data.materials.append(mt);return o
def setup():
 s=bpy_init()
 m={k:pbr(k,k,.34 if k in ('Steel','Tank') else 0,.65) for k in ('Wood','Steel','Masonry','Tank','Shell')}
 color={'Paint':(.11,.123,.080),'Dark':(.028,.031,.027),'Glyph':(.31,.275,.18),'Glass':(.038,.055,.048),'Rubber':(.036,.040,.034),'Wire':(.11,.075,.042)}
 for k,c in color.items():
  m[k]=darkmat(k,c, .31 if k=='Glass' else .78)
 return s,m
def pack(tag,rol,s,m,views):
 for o in rol:clean(o)
 data={'triangles':triangle_count(rol),'bounds':surface_stats(rol),'emitters':[]};assert 5000<=data['triangles']<30000,data
 bpy.ops.object.select_all(action='DESELECT')
 for o in rol:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(tag+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',apply_unit_scale=True,path_mode='RELATIVE')
 v=set_camera(s);s.cycles.samples=17;s.render.resolution_x=790;s.render.resolution_y=653
 s.world.node_tree.nodes['Background'].inputs[1].default_value=.43
 dimbox('Preview courtyard ground',(0,0,-.11),(150,150,.215),m['Masonry'],0)
 for k in views:v(*k)
 return data
def old_panel(g,name,coords,m):
 a,b,c=coords
 low=[(a[0],a[1],a[2]),(b[0],b[1],b[2]),(c[0],c[1],c[2])]
 return part(name,low,[(0,1,2)],m,width=0)
data={}
s,m=setup();g=[];dr=[]
def box(g,name,c,xyz,k='Steel',r=.008,sg=2,angle=0):
 ob=dimbox(name,c,xyz,m[k],r,sg,angle);g.append(ob);return ob
def bolt(g,name,p,rad=.015,axis=(0,1,0),k='Steel'):
 g.append(cyl(name,p,rad,.014,m[k],axis,10,.001))
box(g,'Cracked broad concrete island',(-.092,.042,.055),(1.65,.96,.112),'Masonry',.018)
box(g,'Heavy rusted main skid',(0,0,.14),(1.03,.57,.072))
box(g,'Left folded cabinet wall',(-.43,0,.637),(.081,.45,.92))
box(g,'Right folded cabinet wall',(.43,0,.657),(.105,.45,.96))
box(g,'Stained rear skin',(0,.216,.665),(.815,.06,.94),'Paint')
box(g,'Interior drum case inside open cabinet',(.07,.11,.661),(.55,.17,.44),'Dark',.014)
box(g,'Raised shelf under missing front',(0,-.003,.347),(.796,.393,.057))
box(g,'Raised cap separating shell from dead readout',(0,0,1.145),(.973,.55,.069),'Shell')
box(g,'Old pump side casing bent lower patch',(.421,-.07,.403),(.102,.41,.31),'Shell',.014)
box(g,'Readout hanging head cast back',(0,.157,1.43),(.82,.142,.44),'Steel',.021)
box(g,'Readout shaped lintel',(0,-.007,1.666),(.89,.43,.081),'Shell',.019)
box(g,'Lower old front bezel',(0,-.015,1.238),(.86,.387,.073),'Steel')
for x in (-.392,.392):
 box(g,'Face vertical return rolled steel face',(x,-.055,1.45),(.071,.32,.372),'Shell',.011)
 box(g,'Mounting leg under dead machine',(x,.006,1.194),(.09,.34,.094),'Steel')
box(g,'Recessed defunct display',(0,-.150,1.483),(.677,.057,.233),'Glass',.012)
box(g,'Dead display masking frame top',(0,-.182,1.598),(.698,.032,.037))
box(g,'Dead display masking frame bottom',(0,-.18,1.365),(.708,.034,.036))
box(g,'Scavenged coin mechanism dead recess',(.208,-.164,1.300),(.213,.051,.087),'Dark')
for x in (-.20,0,.20):
 box(g,'Faded nonemissive printed readout mark',(x,-.183,1.46),(.092,.003,.009),'Glyph',.001)
 for dx,dz in ((-.033,.051),(.026,-.026)):box(g,'Interrupted painted run',(x+dx,-.183,1.46+dz),(.008,.003,.028),'Glyph',.001)
for x,z in ((-.361,1.57),(.360,1.57),(-.369,1.268),(.37,1.271)):
 bolt(g,'Crusted meter cap retaining head',(x,-.226,z),.012)
for sgn in (-1,1):
 x=sgn*.489
 box(g,'Old hose sheath cradle',(x,-.033,1.035),(.071,.117,.29),'Steel')
 if sgn<0:
  p=[(x,.108,.975),(x-.074,.097,.78),(x-.167,.026,.213),(x-.24,-.13,.185),(x-.22,-.214,.465),(x-.127,-.112,.780)]
  g.append(tube('Sagged and disconnected grey hose',p,.027,m['Rubber']))
  box(g,'Dead nozzle handle kept in holster',(x-.085,-.087,.846),(.083,.163,.181),'Steel',.016)
  box(g,'Opaque handle grip insert',(x-.11,-.15,.812),(.053,.107,.091),'Dark',.014)
 else:
  g.append(tube('Loose short clipped hose stub',[(x,.13,.93),(x+.10,.091,.772),(x+.135,.045,.681)],.027,m['Rubber']))
for i in range(4):
 y=.08-(i%2)*.068
 g.append(tube('Stranded dead harness routed inside recess',[(.28,y,.88),(.19,y-.06,.762),(.045+i*.024,-.12,.606),(-.13+i*.077,-.115,.54)],.008,m['Wire'],1))
for j in range(2):
 x=-.41+j*.82
 for k in range(4):bolt(g,'Oxidized rim bolts',(x,-.224,.462+k*.16),.012)
box(dr,'Removed inset cabinet access leaf slumped against side',(-.321,-.52,.455),(.46,.057,.762),'Shell',.014,2,.196).rotation_euler.x=math.radians(-21)
box(dr,'Fastened overlapping matte scrounged repair panel',(-.263,-.567,.54),(.254,.024,.294),'Steel',.011,2,.196).rotation_euler.x=math.radians(-21)
for x in (-.35,-.172):
 for z in (.438,.64):bolt(dr,'Scrap repair bolt',(x,-.567+(z-.54)*.37,z),.014)
main=merge_role(g,'Dead pump cabinet and stranded hoses');panel=merge_role(dr,'Parked detached lower cabinet access panel')
tag='A_scavenged_dead_utility_dispenser'
data[tag]=pack(tag,[main,panel],s,m,[('preview_A_dead_fuel_kiosk.png',(2.8,-3.4,2.18),(-.02,-.09,.86),48),('preview_A_readout_harness_and_repairs.png',(-1.16,-2.30,1.49),(-.025,-.135,.99),52)])
s,m=setup();g=[]
bpy.ops.import_scene.fbx(filepath=str(inp/'propane_tank_2k.fbx'))
obs=[o for o in bpy.context.selected_objects if o.type=='MESH']; assert obs
for o in obs:
 transformed(o,lambda v:v);o.data.materials.clear();o.data.materials.append(m['Shell'])
bpy.ops.object.select_all(action='DESELECT')
for o in obs:o.select_set(True)
bpy.context.view_layer.objects.active=obs[0]
if len(obs)>1:bpy.ops.object.join()
tank=bpy.context.object;tank.name='CC0 retired tank vessel';bpy.context.view_layer.update()
w=tank.matrix_world.copy();pts=[w@v.co for v in tank.data.vertices]
dims=[max(v[i] for v in pts)-min(v[i] for v in pts) for i in range(3)];long=max(range(3),key=lambda i:dims[i])
rot=Matrix.Rotation(math.pi/2,3,'Z') if long==1 else (Matrix.Rotation(math.pi/2,3,'Y') if long==2 else Matrix.Identity(3))
center=Vector([(min(p[i] for p in pts)+max(p[i] for p in pts))*.5 for i in range(3)])
tweaked=[rot@(p-center)*(1.96/dims[long]) for p in pts]
minz=min(p.z for p in tweaked)
for v,p in zip(tank.data.vertices,tweaked):v.co=w.inverted()@(p+Vector((0,.085,.31-minz)))
tank.data.update();bpy.context.view_layer.update();paint_uv(tank,1.31);uv_stable(tank);vessel=bvh(tank)
for x in (-.52,.52):
 box(g,'Set of cracked vault curbs under vessel',(x,.075,.113),(.39,1.09,.236),'Masonry',.032)
 box(g,'Old fabricated ballast steel foot',(x,.08,.27),(.29,.91,.10),'Steel',.016)
 for j in (-1,1):
  yy=.31*j+.085
  loc=vessel.ray_cast(Vector((x,yy,.10)),Vector((0,0,1)),1.9)[0]
  assert loc is not None,(x,yy)
  cap=loc.z+.026
  box(g,'Grounded visual support matching curved tank underside',(x,yy,(cap+.285)*.5),(.21,.24,cap-.285),'Steel',.019)
  bolt(g,'Salvaged base pin',(x,.62*j,.339),.025,(0,0,1))
for c in (-.88,.98):
 g.append(tube('Stranded dead surface cable, no connected plumbing',[(c,.61,.26),(c-.13,.76,.18),(c-.22,.73,.139),(c-.36,.78,.124)],.016,m['Rubber'],2))
ob=box(g,'Loose notched identification blade cast on curb',(-.66,-.70,.051),(.49,.147,.073),'Steel',.008,2,-.22)
for x in (-.76,-.64,-.51):box(g,'Scraped unlit glyph stripe',(x,-.728,.089),(.047,.015,.004),'Glyph',.001)
for i in range(9):
 x=-1.52+.329*i+.13*math.sin(i*7.8);y=-.73+.20*math.sin(i*4.1)
 ob=box(g,'Chipped residue and plinth mortar wash',(x,y,.039),(.067+.049*(i%3),.071+.036*((i+2)%4),.056+(i%3)*.018),'Masonry',.015,2,.14*i)
plinth=merge_role(g,'Detached tank supports and discarded utility detail')
tag='B_retired_forecourt_tank_on_cracked_saddles'
data[tag]=pack(tag,[tank,plinth],s,m,[('preview_B_tank_and_saddles.png',(3.45,-4.07,2.0),(0,0,.75),44),('preview_B_bearing_curb_and_retired_vessel.png',(-1.72,-2.03,1.14),(-.51,-.08,.43),51)])
(out/'manifest.json').write_text(json.dumps({'static scenery':True,'meter scale':1,'up':'Z','assets':data},indent=2))
print('FUEL51_GEOMETRY',data,flush=True)
