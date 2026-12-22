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
def b(n,p,d,m,e=.007,s=2,ang=0):return dimbox(n,p,d,m,e,1 if e<=.005 else s,ang)
def cylinder(n,p,r,h,m,axis=(0,0,1),s=10):
 o=cyl(n,p,r,h,m,axis=axis,n=s,be=.0013);paint_uv(o,.25);return o
def imp(n):
 old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(D/n))
 oo=sorted((o for o in set(bpy.data.objects)-old if o.type=='MESH'),key=lambda o:o.name)
 for o in oo:
  m=o.matrix_world.copy();o.parent=None;o.data=o.data.copy();o.data.transform(m);o.matrix_world=Matrix.Identity(4)
 return oo
def setmt(o,m):
 o.data.materials.clear();o.data.materials.append(m);paint_uv(o,.72)
def tube(n,pts,r,m,N=10):
 vs=[];fs=[]
 for i,p in enumerate(pts):
  p=Vector(p);a=Vector(pts[max(0,i-1)]);b=Vector(pts[min(len(pts)-1,i+1)])
  w=(b-a).normalized();t=w.cross(Vector((1,0,0))).normalized()
  if t.length<.4:t=w.cross(Vector((0,0,1))).normalized()
  q=w.cross(t)
  vs.extend(p+r*(t*math.cos(j*math.tau/N)+q*math.sin(j*math.tau/N)) for j in range(N))
 for i in range(len(pts)-1):
  for j in range(N):
   k=(j+1)%N;v=i*N;fs.append((v+j,v+k,v+N+k,v+N+j))
 fs.extend([tuple(range(N-1,-1,-1)),tuple((len(pts)-1)*N+j for j in range(N))])
 o=part(n,vs,fs,m,width=0)
 for face in o.data.polygons:face.use_smooth=len(face.vertices)==4
 return o
def cnt(oo):
 for o in oo:o.data.calc_loop_triangles()
 return sum(len(o.data.loop_triangles) for o in oo)
def sc(o):
 m=o.data;m.calc_loop_triangles()
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in m.vertices],[tuple(t.vertices) for t in m.loop_triangles],all_triangles=True)
def rack_finish():
 import numpy as np
 p=out/'powdercoat_albedo.png'
 src=bpy.data.images.load(str(tex['Steel']['albedo']),check_existing=False);w,h=src.size
 v=np.empty(w*h*4,dtype=np.float32);src.pixels.foreach_get(v);a=v.reshape(h,w,4);c=a[:,:,:3]
 lum=c.mean(axis=2);origin=c.copy()
 t=np.clip((1-lum)*.26+(origin[:,:,0]-origin[:,:,2])*.55,0,.9)
 outc=np.asarray([.082,.084,.072],dtype=np.float32)[None,None,:]*(.83+.67*lum[:,:,None])
 c[:]=outc*(1-t[:,:,None])+t[:,:,None]*origin*.29
 src.pixels.foreach_set(v);src.filepath_raw=str(p);src.file_format='PNG';src.save()
 bpy.data.images.remove(src)
 tex['Rack']=dict(tex['Steel']);tex['Rack']['albedo']=p;matspec['Rack']=('','',1,.27)
rack_finish()
def tag(text,x,y,z,m):
 f=bpy.data.curves.new('Original identification tag','FONT');f.body=text;f.size=.035
 o=bpy.data.objects.new('Printed bay mark',f);o.data.materials.append(m)
 bpy.context.collection.objects.link(o);o.location=(x,y,z);o.rotation_euler=(math.pi/2,0,0)
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH')
 o=bpy.context.object;paint_uv(o,.29);return o
data=[]
for k in (0,1):
 scene=bpy_init();random.seed(253+k)
 steel=mat('Dull galvanised varied corrosion rails','Steel')
 black=mat('Dustbound anthracite baked rack coating','Rack')
 grommet=mat('Passive blackened nylon and soot',base=(.033,.037,.034),rough=.87)
 neutral=mat('Dull cloth cable jacket and restraint ties',base=(.153,.138,.098),rough=.92)
 cream=mat('Faded cable ties not active indicators',base=(.266,.219,.137),rough=.84)
 cue=mat('Faded dead paint wear at plug card',base=(.170,.185,.138),rough=.81)
 con=mat('Preview damp masonry only','Masonry')
 rack=imp('donor_server_rack.glb');tray=imp('donor_tray_loom.glb' if k else 'donor_tray_ladder.glb')
 xc=.75 if k else -.69;yc=-.48;zt=2.80 if k else 2.37;yt=.28 if k else .35
 for i,o in enumerate(rack):
  setmt(o,[black,steel,cue][i%3]);o.data.transform(Matrix.Translation((xc,yc,0)))
 tt=[]
 for o in tray:
  if k and o.name.endswith('_1'):
   bpy.data.objects.remove(o,do_unlink=True);continue
  if not k:
   # Donor's route rails are moved to authored wall attached mount position, and thin top-hangers are removed beyond source rail top.
   bm=bmesh.new();bm.from_mesh(o.data);drop=[v for v in bm.verts if v.co.z>.19]
   if drop:bmesh.ops.delete(bm,geom=drop,context='VERTS')
   bm.to_mesh(o.data);bm.free()
   o.data.transform(Matrix.Translation((0,yt,zt)))
  else:o.data.transform(Matrix.Translation((0,yt,0)))
  if len(o.data.polygons)>0:
   setmt(o,steel);tt.append(o)
  else:bpy.data.objects.remove(o,do_unlink=True)
 tray=tt
 for xoff in (-.260,.26):
  x=xc+xoff
  rack.append(b('Exposed front profile folded continuous 42U vertical rail',(x,yc-.485,1.039),(.031,.037,1.78),steel,.007,2))
  for j in range(34):
   z=.245+j*.046
   rack.append(b('Punched dark held fastener inset',(x,yc-.506,z),(.012,.008,.015),grommet,.002,2))
 for i,z in enumerate([.388,.54,.707,.838,1.024,1.17,1.363,1.549,1.728]):
  # Distinct occupied bands leave visual quiet space; module screws lock to actual rack positions.
  if k and i in (2,4,7):continue
  y=yc-.435
  rack.append(b('Local safe faceplate supported by side channels',(xc,y,z),(.448,.089,.093),black,.009,3))
  for ds in (-1,1):
   rack.append(cylinder('Inset appliance retention fastener',(xc+ds*.212,y-.047,z),.008,.005,steel,(0,-1,0),s=8))
  if i%2:
   for j in range(5):
    x=xc-.115+j*.047
    rack.append(b('Recessed grille slot about bay datum',(x,y-.048,z),(.032,.008,.012),grommet,.003,2))
  else:
   for j in range(5):
    x=xc-.101+j*.045
    rack.append(b('Disconnected sample plug and muted insert',(x,y-.050,z+.01),(.025,.017,.016),steel if j in(1,2) else cue,.003,2))
 for side in (-1,1):
  x=xc+side*.292
  for zz in (.152,1.841):
   rack.append(b('Rack side support metal chest rail',(x,yc,zz),(.060,.892,.079),black,.007,3))
  for y in (-.40,.40):
   rack.append(b('Corner rack welded mounting end step',(x,yc+y,.065),(.075,.109,.130),black,.008,3))
 # B railed floor area exposes real stripped bays; A includes a narrower partially open lattice guard.
 rack.append(b('Identification plate riveted to top frame',(xc,yc-.486,1.912),(.206,.029,.059),black,.009,3))
 rack.append(tag('PATCH 09' if k else 'PATCH 04',xc-.082,yc-.502,1.897,cream))
 for side in (-1,1):
  x=xc+side*.304
  for zz in (.595,1.577):
   for yy in (yc-.31,yc+.29):
    rack.append(cylinder('Dormant rack case quarter-turn fastener seated to side wall',(x,yy,zz),.008,.006,steel,(side,0,0),s=8))
 if not k:
  hx=xc-.278;hy=yc-.518;rot=-.46
  trans=Matrix.Translation((hx,hy,0))@Matrix.Rotation(rot,4,'Z')
  def placed(p):return trans@Vector(p)
  for u in (0,.405):
   rack.append(b('Attached rack door mesh edge stiffener',placed((u,0,1.004)),(.029,.027,1.78),steel,.005,3,rot))
  for z in (.120,1.89):
   rack.append(b('Door welded mesh top/bottom horizontal angle',placed((.2025,0,z)),(.438,.029,.039),steel,.005,3,rot))
  for i in range(18):
   u=.027+.0201*i
   rack.append(tube('Vertical welded mesh physical steel strand',[placed((u,0,.158)),placed((u,0,1.86))],.0023,steel,N=6))
  for j in range(34):
   z=.171+.050*j
   rack.append(tube('Rack guard physical cross weave',[placed((.019,0,z)),placed((.389,0,z))],.0023,steel,N=6))
  for z in (.32,1.64):rack.append(cylinder('Rack grille pin physically sits on side profile',(hx,hy,z),.014,.106,steel,s=12))
 for j in range(6):
  xp=xc-.195+.074*j;yp=yc+.19+.031*j
  rack.append(cylinder('Grounded rack cable-entry gland at traced endpoint',(xp,yp,2.001),.020,.010,steel,s=16))
  rack.append(cylinder('Rubber strain relief around final roof loom',(xp,yp,2.008),.014,.019,grommet,s=14))
  if j%2==0:
   rack.append(b('Recorded dead cable grommet retention plate',(xp,yp+.027,2.005),(.032,.019,.009),cue,.002,2))
 # Actual continuous cable drops curve down from the tray to the top rear of rack.
 for j in range(6):
  x=xc-.195+.074*j;dest=yc+.19+.031*j;side=(-.75 if j%2 else 1.5)
  pts=[(max(-1.91,min(1.90,x+side)),yt-.095+.020*j,zt+.092),(x+.24*side,yt-.095+.020*j,zt+.091),
   (x,yt-.105+.020*j,zt+.089),(x,.162+.017*j,zt+.076),(x,.098+.014*j,zt+.011),
   (x,.062+.012*j+.009*(j%3),2.126+.023*(j%2)),(x,dest+.038,2.074),(x,dest,2.018),(x,dest,1.998)]
  tray.append(tube('Physical inactive drooping cable terminates at rack roof entry',pts,.009+(.002 if j%2 else .0),grommet if j%3 else neutral,N=10))
 # The rails open between rungs. Mineral clad splice and separate ceiling brackets make it reusable.
 for y in (yt-.195,yt+.195):
  tray.append(b('Channel long hem folded from actual rail flange',(0,y,zt+.065),(4.00,.042,.105),steel,.009,3))
 for j in range(14):
  x=-1.842+.284*j
  tray.append(b('Loadable rail-rung exact span with bedding shoulder',(x,yt,zt+.028),(.060,.366,.042),steel,.006,2))
  if j%2==0:
   for y in (yt-.158,yt+.158):
    tray.append(cylinder('Bolted tray rung lug',(x,y,zt+.057),.013,.012,steel,s=8))
  if j in (2,7,10):
   anchor=(.65 if not k else .61)
   tray.append(b('Tray end wall stand-off bracket fabricated support',(x,(anchor+yt)/2,zt-.047),(.075,anchor-yt+.12,.082),steel,.010,3))
   tray.append(b('Wall anchor plate with positive end support',(x,anchor,zt-.067),(.132,.036,.258),black,.009,3))
   for z in (zt-.171,zt+.016):
    tray.append(cylinder('Wall bracket static fastening head',(x,anchor-.022,z),.013,.012,steel,(0,-1,0),s=10))
   tray.append(tube('Diagonal supporting wall leg triangulates shelf',[(x,anchor-.028,zt-.174),(x,yt+.04,zt-.081),(x,yt-.075,zt-.046)],.018,steel,N=11))
 for j in range(3):
  y=yt-.116+j*.104
  for x in (-1.37,-.89,.42,1.25):
   if (j+int(x*10))%2:continue
   tray.append(b('Muted exposed loom strap on real tray rungs',(x,y,zt+.061),(.027,.101,.030),cream,.005,2))
 rg=merge_role(rack,'SERVER_RACK_42U_open_frame' if k else 'SERVER_RACK_42U_welded_guard')
 tg=merge_role(tray,'CABLE_TRAY_loaded_ladder_with_support')
 for o in rg+tg:uv_stable(o);clean(o)
 ct=[cnt(rg),cnt(tg)]
 assert all(5000<=n<=30000 for n in ct),ct
 m=sc(tg[0]);q=[];blocked=0
 for x in (-1.842,-1.708,-1.558,-1.418,-1.274,1.850):
  for y in (yt-.13,yt+.08):
   p=m.ray_cast(Vector((x,y,3.55)),Vector((0,0,-1)),1.29)[0]
   z=None if p is None else round(p.z,6)
   q.append([x,y,z]);blocked+=p is not None
 assert 3<=blocked<=11,(k,q)
 ident='B_open_server_and_stanchion_tray' if k else 'A_mesh_guard_server_and_wall_tray'
 data.append(dict(id=ident,counts=ct,tray_rung_samples=q));print('RACK',data[-1],flush=True)
 bpy.ops.object.select_all(action='DESELECT')
 for o in rg+tg:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(ident+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',use_mesh_modifiers=True,path_mode='RELATIVE',embed_textures=False,bake_anim=False)
 b('Preview slab only',(0,0,-.132),(12,10,.264),con,.012,3)
 b('Preview wall support backing only',(0,.858,2.05),(10,.4,4.1),con,.009,3)
 v=set_camera(scene)
 v('preview_'+('B_open_server_and_tray' if k else 'A_woven_rack_and_tray')+'.png',(2.74 if k else -2.37,-4.76,2.43),(0,-.10,1.39),34)
 if k:v('preview_B_cable_tray_termination.png',(xc+.90,-1.89,2.87),(xc,.08,2.29),45)
 if k:v('preview_B_open_rungs_from_above.png',(2.30,-1.20,3.85),(.57,.30,2.83),43)
(out/'manifest.json').write_text(json.dumps(data,indent=2))