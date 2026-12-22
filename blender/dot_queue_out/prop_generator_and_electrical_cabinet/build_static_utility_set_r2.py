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
import numpy as np
for k in ('Cab','Painted'):
 matspec[k]=('','',1.0,.3);tex[k]={}
for ch in ('albedo','normal_gl','roughness'):
 for k,src in [('Cab',D/('cabinet_'+ch+'.png')),('Painted',tex['Steel'][ch])]:
  name=('cabinet_'+ch if k=='Cab' else 'generator_'+ch)+'.png'
  dst=out/name
  if not dst.exists():shutil.copyfile(src,dst)
  tex[k][ch]=dst
im=bpy.data.images.load(str(tex['Steel']['albedo']),check_existing=False)
w,h=im.size;t=np.empty(w*h*4,dtype=np.float32);im.pixels.foreach_get(t);a=t.reshape(h,w,4);c=a[:,:,:3]
lum=.2*c[:,:,0]+.7*c[:,:,1]+.1*c[:,:,2]
dirt=np.clip((c[:,:,0]-c[:,:,2])*4.2,0,.86)**1.62
paint=np.array([.29,.248,.139],dtype=np.float32)
c[:]=paint[None,None,:]*(.73+.39*lum[:,:,None])*(1-dirt[:,:,None])+c*.57*dirt[:,:,None]
im.pixels.foreach_set(t);im.filepath_raw=str(tex['Painted']['albedo']);im.file_format='PNG';im.save()
bpy.data.images.remove(im)
def bx(n,p,d,m,e=.009,s=2,ang=0):return dimbox(n,p,d,m,e,1 if e<.005 else s,ang)
def imp(fname):
 prev=set(bpy.data.objects);p=str(D/fname)
 if fname.endswith('.fbx'):bpy.ops.import_scene.fbx(filepath=p)
 else:bpy.ops.import_scene.gltf(filepath=p)
 oo=sorted((o for o in set(bpy.data.objects)-prev if o.type=='MESH'),key=lambda o:o.name)
 for o in oo:
  w=o.matrix_world.copy();o.parent=None;o.data=o.data.copy();o.data.transform(w);o.matrix_world=Matrix.Identity(4)
 return oo
def setmt(o,m,project=True):
 o.data.materials.clear();o.data.materials.append(m)
 if project or not o.data.uv_layers:paint_uv(o,.85)
def cy(n,p,r,h,m,axis=(0,0,1),sides=18,bevel=.0025):
 o=cyl(n,p,r,h,m,axis=axis,n=sides,be=bevel);paint_uv(o,.42);return o
def pipe(n,ps,r,m,N=16):
 vs=[];fs=[]
 for i,x in enumerate(ps):
  center=Vector(x);a=Vector(ps[max(0,i-1)]);b=Vector(ps[min(len(ps)-1,i+1)])
  t=(b-a).normalized();u=t.cross(Vector((1,0,0))).normalized()
  if u.length<.4:u=t.cross(Vector((0,0,1))).normalized()
  q=t.cross(u)
  for j in range(N):
   z=j*math.tau/N;vs.append(center+r*(u*math.cos(z)+q*math.sin(z)))
 for i in range(len(ps)-1):
  for j in range(N):
   z=(j+1)%N;p=i*N
   fs.append((p+j,p+z,p+N+z,p+N+j))
 fs.extend((tuple(range(N-1,-1,-1)),tuple((len(ps)-1)*N+j for j in range(N))))
 o=part(n,vs,fs,m,width=0)
 for f in o.data.polygons:f.use_smooth=len(f.vertices)==4
 return o
def label(s,x,y,z,size,m):
 f=bpy.data.curves.new('Original service marking','FONT');f.body=s;f.size=size
 o=bpy.data.objects.new('Matte original label '+s,f);bpy.context.collection.objects.link(o)
 o.location=(x,y,z);o.rotation_euler=(math.pi/2,0,0)
 o.data.materials.append(m);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
 bpy.ops.object.convert(target='MESH');o=bpy.context.object;paint_uv(o,.28);return o
def cs(ob):
 for o in ob:o.data.calc_loop_triangles()
 return sum(len(o.data.loop_triangles) for o in ob)
def tree(o):
 m=o.data;m.calc_loop_triangles()
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in m.vertices],[tuple(t.vertices) for t in m.loop_triangles],all_triangles=True)
data=[]
for k in (0,1):
 scene=bpy_init();random.seed(812+k)
 metal=mat('Pitted original service aluminum','Steel');canopy=mat('Faded olive industrial paint','Painted')
 legacy=mat('As-found office panel faded original labels','Cab')
 soot=mat('Dead rubber, charcoal interior no emissive',base=(.049,.047,.041),rough=.84)
 cream=mat('Faded off-white non-emissive utility legends',base=(.421,.365,.234),rough=.82)
 burnt=mat('Sooted oxide seam accents',base=(.141,.083,.05),rough=.92)
 darkglass=mat('Blank manual power display, no operation',base=(.090,.106,.088),rough=.45,metal=.16)
 back=mat('Preview-only aged concrete','Masonry')
 gen=[];cab=[]
 if not k:
  donor=imp('gen_enclosed.glb')
  for o in donor:
   if o.name.startswith(('fan-genset','genset-door','generator-set_5')):
    for v in o.data.vertices:v.co*=.70
    setmt(o,metal if not o.name.startswith('genset') else canopy)
    if o.name.startswith('fan-'):o.data.transform(Matrix.Translation((.21,.0,.0)))
    if o.name.startswith('genset-door'):
     p=Vector((-.628,-.777,0));o.data.transform(Matrix.Translation(p)@Matrix.Rotation(-.43,4,'Z')@Matrix.Translation(-p))
    gen.append(o)
   else:bpy.data.objects.remove(o,do_unlink=True)
  for y in (-.725,.725):
   gen.append(bx('Grounded forklift structural channel under enclosure',(0,y,.126),(3.64,.141,.252),metal,.016,3))
   for x in (-1.49,-.55,.64,1.47):
    gen.append(bx('Ribbed skid cross-transfer member',(x,0,.126),(.117,1.48,.244),metal,.013,3))
  gen.append(bx('Canopy folded continuous roof plate',(0,0,1.99),(3.59,1.61,.114),canopy,.026,4))
  gen.append(bx('Enclosure original painted back panel',(0,.739,1.084),(3.47,.107,1.78),canopy,.012,3))
  gen.append(bx('Closed right canopy carcass end',(1.748,0,1.08),(.115,1.47,1.737),canopy,.016,3))
  # The radiator end remains a physically bounded opening: guard rails and louvers, not a solid fake front.
  for y in (-.729,.729):gen.append(bx('Radiator portal clearance bearing posts',(-1.766,y,1.08),(.092,.092,1.769),metal,.013,3))
  for z in (.299,1.855):gen.append(bx('Visible end portal boundary plate',(-1.759,0,z),(.109,1.49,.124),canopy,.014,3))
  for n in range(15):
   z=.499+.086*n
   ob=bx('End ventilation slat folded with access behind',(-1.797,0,z),(.048,1.275,.032),metal,.004,2)
   ob.rotation_euler.y=-.18;gen.append(ob)
  for lo,hi in [(-1.735,-.654),(.043,1.735)]:
   gen.append(bx('Canopy attached front facade panel',((lo+hi)/2,-.755,1.063),(hi-lo,.075,1.645),canopy,.014,3))
  for x in (-.650,.034):
   gen.append(bx('Real service opening left and right jambs',(x,-.768,1.040),(.058,.074,1.528),metal,.012,3))
  gen.append(bx('Control access backed demonstration shroud',(-.308,.61,1.00),(.625,.046,1.49),soot,.007,3))
  gen.append(bx('Enclosure transverse grated interior footing',(-.321,-.07,.286),(.54,1.33,.068),metal,.010,3))
  for zz in (.63,1.35):
   gen.append(cy('Fixed corroded service door hinge jacket',(-.643,-.841,zz),.022,.15,metal,sides=14))
  for q in range(8):
   x=-1.52+q*.11;z=1.209
   gen.append(bx('Worn ventilation detail below generator face', (x,-.804,z),(.050,.023,.378),soot,.006,2))
  gen.append(bx('Unpowered master indicator fascia',(1.06,-.809,1.304),(.634,.046,.464),metal,.021,3))
  gen.append(bx('Dead recessed practice LCD',(1.07,-.843,1.385),(.450,.022,.163),darkglass,.009,3))
  for i in range(5):
   gen.append(cy('Flush unlit tactile control cap',(.86+.097*i,-.847,1.180),.021,.014,soot,(0,-1,0),sides=11,bevel=.001))
  gen.append(bx('Enclosure retained warm worn hood over service door',(-.317,-.751,1.722),(.639,.109,.257),canopy,.019,3))
  gen.append(bx('Recessed removable hood vent escutcheon',(-.315,-.812,1.716),(.515,.025,.108),metal,.012,3))
  for q in range(5):
   gen.append(bx('Restored but inactive roof service baffle',(-.510+q*.096,-.828,1.721),(.059,.009,.027),soot,.003,2))
  gen.append(label('STANDBY',.725,-.848,1.592,.082,cream))
 else:
  donor=imp('gen_skid.glb')
  for o in donor:
   if o.name.endswith(('_5','_6')):setmt(o,darkglass if o.name.endswith('_5') else soot)
   else:setmt(o,canopy if o.name.endswith('_1') else metal)
   gen.append(o)
  for y in (-.77,.77):
   gen.append(bx('Main extended skid and tie rail and support',(0,y,.095),(4.50,.171,.19),metal,.019,3))
   for x in (-1.62,-.61,.51,1.63):
    gen.append(bx('True formed skid foot plate',(x,y,.032),(.260,.275,.064),metal,.008,3))
    gen.append(cy('Integrated skid ground bolted head',(x,y,.079),.025,.039,metal,sides=11))
  for p in range(2):
   y=-.56+.88*p
   gen.append(pipe('Oxidized primary manifold conduit',[(-1.11,y,.509),(-1.09,y,.692),(-1.03,y,.812),(-.90,y,.927),(-.62,y,1.105),(-.425,y,1.176),(.087,y,1.176),(.231,y,1.279),(.249,y,1.550)],.019,metal,N=20))
   for x in (-.595,-.390,-.18,.025):
    gen.append(cy('Manifold connector collar visible in closeup',(x,y,1.175),.029,.047,metal,(1,0,0),sides=16))
  for x in (-1.74,1.70):
   for yy in (-.788,.78):
    gen.append(pipe('Rack transport rail attached continuously to skid and cover',[(x,yy,.128),(x,yy,.280),(x,yy,1.18),(x+(.097 if x<0 else -.097),yy,1.426),(x+(.208 if x<0 else -.208),yy,1.43)],.028,metal,N=16))
  gen.append(bx('Bolt-on charcoal terminal panel with no readable controls',(1.215,-1.079,1.451),(.546,.053,.230),soot,.013,3))
  for q in range(8):
   x=-1.65+.296*q
   gen.append(bx('Rounded rocker-cover edge joining original scan heads',(x,-.366,1.578),(.21,.506,.121),canopy,.025,4))
   for p in (-1,1):
    gen.append(cy('Quenched hold-down bolt used as surface rhythm',(x+p*.072,-.518,1.647),.015,.019,metal,sides=11))
  for hh in (.475,.958):
   gen.append(bx('Sheltered maintenance stiffener flush with donor body',(-.802,-.863,hh),(2.155,.107,.091),metal,.012,3))
  gen.append(label('OUT OF SERVICE',.950,-1.109,1.418,.063,cream))
 # Reuse the scanned real breaker box, mount it to an independent grounded switchgear assembly.
 panel_x=(-2.37 if not k else 3.23); en=imp('power_box_01.fbx')
 for o in en:
  if 'door' in o.name:
   bpy.data.objects.remove(o,do_unlink=True);continue
  setmt(o,legacy,False)
  o.data.transform(Matrix.Translation((0,-.325,1.22)))
  cab.append(o)
 # Explicit hinge world frame relative to the grounded scanned enclosure, no floaters.
 hx=-.174;hy=-.379
 yaw=-1.08 if k else 0
 pivot=Vector((hx,hy,1.219))
 trans=Matrix.Translation(pivot)@Matrix.Rotation(yaw,4,'Z')
 for n,lz,d,mtx in [('New welded thin breaker door panel',0,(.339,.034,.487),canopy),('Inner dark frame return',-.004,(.302,.013,.454),metal)]:
  u=trans@Vector((.162,(-.019 if 'Inner' in n else 0),lz))
  cab.append(bx(n,u,d,mtx,.009,3,ang=yaw))
 for zz in (1.033,1.408):
  cab.append(cy('Physically positioned hinge pin on the enclosure seam',(hx,hy,zz),.013,.062,metal,sides=14))
 grip=trans@Vector((.280,-.028,-.005))
 cab.append(bx('Fail-fixed throw latch suspended from real face',grip,(.032,.019,.083),metal,.008,3,ang=yaw))
 cab.append(bx('Backed utility legend fascia',(0,-.286,1.653),(.498,.045,.149),canopy,.013,3))
 for x in (-.271,.271):
  cab.append(bx('Main cabinet vertical folded enclosure side',(x,.035,.926),(.054,.626,1.72),canopy,.012,3))
 for z in (.09,1.775):
  cab.append(bx('Main enclosure mount folded perimeter closure',(0,.034,z),(.578,.636,.178),canopy,.018,3))
 cab.append(bx('Main cabinet fresh rendered rear grounding enclosure',(0,.340,.933),(.558,.033,1.653),metal,.015,3))
 cab.append(bx('Dead low electrical floor switching panel',(0,-.278,.468),(.513,.047,.594),canopy,.018,3))
 cab.append(bx('Recessed upper steel mounting area seats scanned actual breaker box',(0,-.261,1.218),(.548,.039,.656),metal,.011,3))
 for x in (-.215,.215):
  for y in (-.191,.239):
   cab.append(bx('Utility service base anchors ground',(x,y,.042),(.129,.156,.084),metal,.009,3))
 for i in range(12):
  zz=.29+i*.032
  cab.append(bx('Lower fastened slot louver in detail fascia',(0,-.305,zz),(.306,.011,.021),soot,.004,2))
 cab.append(label('SERVICE',-.182,-.309,1.672,.067,cream))
 cab.append(pipe('Grounded installation mechanical conduit, inactive static',[(.193,.161,.082),(.193,.162,.290),(.207,.167,.539),(.261,.184,.790),(.302,.203,1.053),(.302,.242,1.322),(.302,.253,1.488)],.017,metal))
 if k:
  cab.append(pipe('Short defunct disconnected lead tied to cabinet frame',[(.181,-.36,1.09),(.190,-.393,1.06),(.235,-.434,.964),(.280,-.425,.862),(.252,-.393,.826)],.008,burnt))
 for x in (-.238,.234):
  for zz in (.209,.775,1.626):
   cab.append(cy('Mounted cabinet exterior rivet head',(x,-.304,zz),.009,.005,metal,(0,-1,0),sides=8,bevel=.001))
 cg=merge_role(cab,'ELECTRICAL_CABINET_door_eased_open' if k else 'ELECTRICAL_CABINET_closed_scanned_module')
 gg=merge_role(gen,'GENERATOR_open_skid' if k else 'GENERATOR_silent_canopy')
 cg[0].data.transform(Matrix.Translation((panel_x,-.19,0)))
 for o in cg+gg:uv_stable(o);clean(o)
 sizes=[cs(gg),cs(cg)]
 assert all(5000<=n<=30000 for n in sizes),sizes
 bounds=[]
 for o in gg+cg:
  allp=[o.matrix_world@v.co for v in o.data.vertices]
  bounds.append([(round(min(p[i] for p in allp),5),round(max(p[i] for p in allp),5)) for i in range(3)])
  assert abs(bounds[-1][2][0])<.008
 c=tree(cg[0]);doors=[]
 for x in (-.103,-.052,.061,.107):
  for z in (1.063,1.238,1.385):
   p=c.ray_cast(Vector((panel_x+x,-1.2,z)),Vector((0,1,0)),1.1)[0]
   assert p, (k,x,z)
   doors.append([round(panel_x+x,5),z,round(p.y,6)])
 ident='B_open_skid_and_breaker_cabinet' if k else 'A_canopy_generator_and_power_cabinet'
 data.append(dict(id=ident,triangles=sizes,bounds=bounds,cabinet_rays=doors));print('UTILITY',data[-1],flush=True)
 bpy.ops.object.select_all(action='DESELECT')
 for o in gg+cg:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(ident+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',use_mesh_modifiers=True,path_mode='RELATIVE',embed_textures=False,bake_anim=False)
 bx('Preview damp ground only',(0,0,-.12),(18,15,.24),back)
 bx('Preview wall only',(0,2.0,3.60),(19,.27,7.2),back)
 v=set_camera(scene)
 v('preview_'+('B_open_skid' if k else 'A_canopy_and_cabinet')+'.png',(-3.34 if not k else 3.68,-7.27,3.11),(0,0,1.28),36)
 if k:v('preview_B_eased_cabinet_detail.png',(panel_x+.773,-1.74,1.57),(panel_x,-.42,1.18),53)
(out/'manifest.json').write_text(json.dumps(data,indent=2))