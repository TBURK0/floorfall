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
matspec['Stove']=('','',1,.16)
tex['Stove']={}
for ch in ('albedo','normal_gl','roughness'):
 p=out/('stove_'+ch+'.png');shutil.copyfile(D/p.name,p);tex['Stove'][ch]=p
def graded_stove():
 import numpy as np
 path=out/'weathered_stove_albedo.png'
 im=bpy.data.images.load(str(D/'stove_albedo.png'),check_existing=False)
 w,h=im.size
 assert (w,h)==(2048,2048),(w,h)
 p=np.zeros(w*h*4,dtype=np.float32);im.pixels.foreach_get(p)
 p=p.reshape((h,w,4));rgb=p[:,:,:3]; lum=rgb.mean(axis=2)
 yy,xx=np.mgrid[0:h,0:w];xx=xx/w;yy=yy/h
 cloud=(.5+.25*np.sin(15*xx+3*np.sin(7*yy))*np.cos(21*yy-2*np.sin(11*xx))+.15*np.sin(47*xx+9*yy))
 t=np.clip((lum-.22)*1.7,0,1)*(.26+.32*cloud)
 weights=np.asarray([.65,.64,.55],dtype=np.float32)
 rgb[:]=rgb*(1-t[:,:,None])+((rgb*.54+lum[:,:,None]*weights*.46)*t[:,:,None])
 im.pixels.foreach_set(p.ravel())
 im.filepath_raw=str(path);im.file_format='PNG';im.save()
 bpy.data.images.remove(im)
 tex['Stove']['albedo']=path
graded_stove()
def box(n,p,d,m,e=.008,s=2,ang=0):return dimbox(n,p,d,m,e,s,ang)
def imported(name):
 old=set(bpy.data.objects);p=D/name
 if p.suffix=='.fbx':bpy.ops.import_scene.fbx(filepath=str(p))
 else:bpy.ops.import_scene.gltf(filepath=str(p))
 obs=sorted((o for o in set(bpy.data.objects)-old if o.type=='MESH'),key=lambda o:o.name)
 for o in obs:
  world=o.matrix_world.copy();o.parent=None;o.data=o.data.copy()
  o.data.transform(world);o.matrix_world=Matrix.Identity(4)
 return obs
def replace_mat(o,m,paint=False):
 for s in o.material_slots:s.material=m
 if not o.data.materials:o.data.materials.append(m)
 if paint or not o.data.uv_layers:paint_uv(o,.56)
def tube(n,points,r,mt,steps=12):
 v=[];faces=[]
 for i,x in enumerate(points):
  x=Vector(x);p=Vector(points[max(0,i-1)]);q=Vector(points[min(len(points)-1,i+1)])
  t=(q-p).normalized();u=t.cross(Vector((1,0,0))).normalized();u=u if u.length>.5 else t.cross(Vector((0,1,0))).normalized()
  h=t.cross(u)
  v.extend(x+r*(u*math.cos(j*math.tau/steps)+h*math.sin(j*math.tau/steps)) for j in range(steps))
 for i in range(len(points)-1):
  for j in range(steps):
   z=i*steps;jj=(j+1)%steps;faces.append((z+j,z+jj,z+steps+jj,z+steps+j))
 faces.extend([tuple(range(steps-1,-1,-1)),tuple((len(points)-1)*steps+j for j in range(steps))])
 ob=part(n,v,faces,mt,width=0)
 for p in ob.data.polygons:p.use_smooth=len(p.vertices)==4
 return ob
def ring_top_and_bowl(x,y,z,outer_x,outer_y,rx,ry,surface,metal,bowl_revision):
 steps=64; v=[]; fs=[]
 for xf,yf,zz,typ in [(outer_x,outer_y,z-.048,0),(outer_x,outer_y,z-.006,0),(outer_x-.008,outer_y-.008,z,0),(rx+.026,ry+.026,z,1),(rx+.019,ry+.019,z+.006,1),(rx,ry,z+.004,1),(rx*.94,ry*.92,z-.039,1),(rx*.78,ry*.73,z-.123,1),(rx*.63,ry*.54,z-.174,1),(.032,.032,z-.182,1),(.027,.027,z-.183,1)]:
  for j in range(steps):
   a=j*math.tau/steps;c=math.cos(a);s=math.sin(a)
   if typ==0:
    # Cast radial rays to continuous worktop rectangle, all exact square corners included.
    along=1/max(abs(c/xf),abs(s/yf));xx=c*along;yy=s*along
   else:
    p=2/(3.5 if bowl_revision else 2.65) if xf>.06 else 1
    xx=xf*math.copysign(abs(c)**p,c); yy=yf*math.copysign(abs(s)**p,s)
   v.append((x+xx,y+yy,zz))
 for i in range(10):
  for j in range(steps):
   j2=(j+1)%steps;b=i*steps
   fs.append((b+j,b+j2,b+steps+j2,b+steps+j))
 fs.append(tuple(10*steps+j for j in range(steps)))
 o=part('Inset spun sink inside continuous rounded worktop',v,fs,surface,width=0)
 o.data.materials.append(metal)
 for i,p in enumerate(o.data.polygons):
  if i>=3*steps:p.material_index=1;p.use_smooth=True
 return o
def triangles(obs):
 for o in obs:o.data.calc_loop_triangles()
 return sum(len(o.data.loop_triangles) for o in obs)
def tbl(ob):
 v=[];f=[]
 for o in ob:
  off=len(v);o.data.calc_loop_triangles();v.extend(o.matrix_world@p.co for p in o.data.vertices)
  f.extend(tuple(off+j for j in t.vertices) for t in o.data.loop_triangles)
 return BVHTree.FromPolygons(v,f,all_triangles=True)
qa=[]
for k in (0,1):
 scene=bpy_init();random.seed(6636+k)
 wood=mat('Water-softened cabinet timber','Wood')
 metal=mat('Scoured aged stainless fittings and bowl','Steel')
 dark=mat('Carbon dark grout and shadow interiors',base=(.037,.033,.025),rough=.93)
 concrete=mat('Late worn composite countertop','Masonry')
 enamel=mat('Mapped source oven enamel with grease', 'Stove')
 glass=mat('Dead oven glass, without emission',base=(.033,.029,.022),rough=.34,metal=.30)
 rust=mat('Burnt low contrast edge oxidation',base=(.15,.082,.042),rough=.91)
 ground=mat('Preview damp masonry','Masonry')
 stove=imported('donor_stove.fbx')
 for o in stove:
  for s in o.material_slots:s.material=glass if 'glass' in s.name.lower() else enamel
  if k and o.name=='dial_2':
   continue
  o.location.x=(-1.025 if not k else 1.21)
  if k and o.name.startswith('door_top'):
   pivot=Vector((0,-.282,.390))
   o.data.transform(Matrix.Translation(pivot) @ Matrix.Rotation(.25,4,'X') @ Matrix.Translation(-pivot))
 if k:
  omit=[o for o in stove if o.name=='dial_2']
  stove=[o for o in stove if o not in omit]
  for o in omit:bpy.data.objects.remove(o,do_unlink=True)
 sx=.26 if not k else -.18; ox=sx
 sink=[];cx=sx-.14;kz=.895
 assets=imported('sink_a.glb' if not k else 'sink_b.glb')
 if not k:
  for o in assets:
   # The low-detail donor provides practical original carcass panels but its shallow top is not a basin.
   for v in o.data.vertices:v.co.z=min(v.co.z,.635)*.98
   o.location.x=sx
   replace_mat(o,wood,True);sink.append(o)
 else:
  for o in assets:
   paint='carcass' in [s.name for s in o.material_slots]
   isHandle=('/metal' in o.name and o.name.startswith(('door-','drawer-')))
   if (not paint and not isHandle) or 'kitchenette-run_0' in o.name:
    bpy.data.objects.remove(o,do_unlink=True);continue
   replace_mat(o,wood if paint else metal,True)
   o.location.x=sx
   if 'door-left' in o.name:
    pivot=Vector((-.871,-.286,0))
    xf=Matrix.Translation(pivot)@Matrix.Rotation(-.36,4,'Z')@Matrix.Translation(-pivot)
    o.data.transform(xf)
   sink.append(o)
 if k:
  xw=.90
 else:
  xw=.71
 for x in (sx-xw+.022,sx+xw-.022):
  sink.append(box('Wall carried closed side carcass',(x,0,.44),(.040,.595,.83),wood))
 sink.append(box('Recessed service plinth',(sx,.050,.063),(2*xw-.055,.46,.126),wood))
 sink.append(box('Continuous black backing for plumbing cabinet',(sx,.279,.463),(2*xw-.042,.027,.78),dark))
 sink.append(box('Cabinet internal shelf',(sx,.039,.20),(2*xw-.090,.45,.026),wood))
 sink.append(box('Structural worktop beam',(sx,-.263,.806),(2*xw-.034,.042,.073),wood))
 if not k:
  for i,dx in enumerate((-.46,0,.46)):
   x=sx+dx
   size=.408
   sink.append(box('Individually mounted water-stained pantry door',(x,-.300,.44),(size,.043,.63),wood,.012,3))
   sink.append(box('Routed door inset aged face',(x,-.326,.452),(.74*size,.010,.465),wood,.016,3))
   sink.append(tube('Attached handle and two fastener feet',[(x-.072,-.327,.677),(x-.072,-.357,.677),(x+.072,-.357,.677),(x+.072,-.327,.677)],.008,metal))
 # Worktop includes two straight extension strips against a continuous ledge; main counter is genuinely cut down into its cavity.
 if k:cx=sx-.29
 else:cx=sx-.09
 sink.append(ring_top_and_bowl(cx,.02,kz,.34,.285,.206,.181,concrete,metal,k))
 for left,a,b in [(True,sx-xw,cx-.34),(False,cx+.34,sx+xw)]:
  if b-a>.04:
   sink.append(box('Fitted flush counter extension',((a+b)/2,.02,kz-.024),(b-a,.574,.048),concrete,.006,3))
 sink.append(box('Attached backsplash and rear upstand',(sx,.290,.955),(2*xw,.037,.132),concrete,.008,3))
 sink.append(tube('Worn swan neck mixer with real metal shape',[(cx,.215,kz),(cx,.215,1.007),(cx,.214,1.057),(cx,.196,1.116),(cx,.153,1.133),(cx,.108,1.123),(cx,.073,1.101),(cx,.066,1.072)],.016,metal,20))
 sink.append(box('Mixer valve base',(cx,.212,.904),(.095,.064,.036),metal,.014,3))
 sink.append(tube('Water mixer lever',[(cx+.015,.204,.949),(cx+.047,.204,.945),(cx+.074,.194,.945)],.011,metal))
 sink.append(tube('Visible bronze waste and return trap',[(cx,.02,.707),(cx,.02,.570),(cx,.027,.520),(cx,.063,.498),(cx,.129,.501),(cx,.163,.534),(cx,.166,.590),(cx,.230,.591),(cx,.277,.591)],.019,metal,16))
 for a in range(8):
  t=a*math.tau/8
  disk=cyl('Black perforation interior in drain strainer',(cx+.016*math.cos(t),.02+.016*math.sin(t),kz-.181),.0022,.002,dark,n=8,be=0);paint_uv(disk);sink.append(disk)
 sink.append(box('Under-counter fixed valve access plate',(sx-.3,.252,.459),(.16,.025,.11),metal,.009,3))
 if k:
  for q in range(7):
   x=sx+.18+q*.029
   sink.append(box('Short chipped exposed plywood strata',(x,-.275,.858-q%3*.006),(.020,.015,.006),rust,.0015,2,ang=random.uniform(-.12,.12)))
 else:
  for q in range(7):
   x=sx+.18+q*.038
   sink.append(box('Broken lower kick wetwood seams',(x,-.190,.064-q%3*.006),(.020,.013,.009),rust,.002,2,ang=random.uniform(-.35,.18)))
 stove=merge_role(stove,'STOVE_archive_electric_appliance')
 sink=merge_role(sink,'SINK_and_COUNTER_recessed_aperture')
 obs=sink+stove
 for o in obs:uv_stable(o);clean(o)
 count=triangles(obs);assert 5000<=count<=30000,count
 rays=[];b=tbl(sink)
 for dx in (-.13,-.055,.06,.13):
  for dy in (-.105,0,.105):
   p=b.ray_cast(Vector((cx+dx,.02+dy,1.23)),Vector((0,0,-1)),.58)[0]
   assert p is not None and .045<kz-p.z<.195,(k,dx,dy,p)
   rays.append([round(cx+dx,6),round(.02+dy,6),round(p.z,6)])
 for x in (cx-.27,cx+.27):
  p=b.ray_cast(Vector((x,.02,1.23)),Vector((0,0,-1)),.58)[0];assert p is not None and abs(p.z-kz)<.016
 ident='B_repair_room_kitchen' if k else 'A_abandoned_flat_kitchen'
 qa.append(dict(id=ident,triangles=count,bowl=rays))
 print('KITCHEN',qa[-1],flush=True)
 bpy.ops.object.select_all(action='DESELECT')
 for o in obs:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(ident+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',use_mesh_modifiers=True,path_mode='RELATIVE',embed_textures=False,bake_anim=False)
 box('Preview stage floor only',(0,0,-.12),(5,4,.24),ground)
 box('Preview stage wall only',(0,.60,1.36),(5,.25,2.72),ground)
 v=set_camera(scene)
 v('preview_'+('B_repair_room' if k else 'A_flat_kitchen')+'.png',(2.03 if not k else -2.02,-2.68,1.875),(0,0,.625),37)
 if k:v('preview_B_bowl_and_fittings.png',(cx+.54,-.715,1.56),(cx,.027,.886),48)
(out/'manifest.json').write_text(json.dumps(qa,indent=2))