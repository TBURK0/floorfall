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
 'Worn':('mat_painted_metal_panel_worn','worn_painted',1.0,.34),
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
  if abs((b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x))>1e-8:continue
  p,q,r=[me.vertices[me.loops[i].vertex_index].co for i in ls]
  n=(q-p).normalized();m=(q-p).cross(r-p).normalized().cross(n);start=a.copy()
  uv.data[ls[0]].uv=start;uv.data[ls[1]].uv=start+Vector((.0018,0));uv.data[ls[2]].uv=start+Vector((0,.0018))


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

def donor(name,p,dims,mt,turn=False):
 bpy.ops.import_scene.fbx(filepath=str(D/'official_inputs'/name))
 cand=[o for o in bpy.context.selected_objects if o.type=='MESH'];assert len(cand)==1
 o=cand[0]
 v=[o.matrix_world@x.co for x in o.data.vertices]
 if turn and len({round(p.x,4) for p in v})<len({round(p.y,4) for p in v}):
  v=[Vector((q.y,-q.x,q.z)) for q in v]
 a=Vector(tuple(min(q[i] for q in v) for i in range(3))); b=Vector(tuple(max(q[i] for q in v) for i in range(3)))
 assert all((b-a)[k]>.06 for k in range(3))
 o.parent=None;o.matrix_world=Matrix.Identity(4)
 o.data.materials.clear();o.data.materials.append(mt)
 c=(a+b)*.5;c.z=a.z
 for i,q in enumerate(v):o.data.vertices[i].co=Vector(tuple(p[j]+(q[j]-c[j])*dims[j]/(b[j]-a[j]) for j in range(3)))
 o.data.update();bpy.context.view_layer.update()
 paint_uv(o,.56);o.name='Retextured exact Kenney subcomponent '+name
 return o
def weather_mat(base,tint,normal_strength):
 import numpy as np
 key='RubberDerived' if normal_strength<.3 else 'CastDerived'
 p=out/('beltcloth_albedo.png' if key=='RubberDerived' else 'castframe_albedo.png')
 if not p.exists():
  im=bpy.data.images.load(str(tex['Steel']['albedo']),check_existing=False)
  raw=np.empty(len(im.pixels),dtype=np.float32);im.pixels.foreach_get(raw)
  rgb=raw.reshape(-1,4)[:,:3];rgb[:]*=np.array(tint,dtype=np.float32)
  im.pixels.foreach_set(raw);im.filepath_raw=str(p);im.file_format='PNG';im.save()
  bpy.data.images.remove(im)
 matspec[key]=('','',1.0,.075)
 tex[key]=dict(tex['Steel'])
 tex[key]['albedo']=p
 return pbr(base,key,.075,normal_strength)

def setup():
 s=bpy_init()
 m={k:pbr(k,k,.42 if k=='Steel' else 0,.81) for k in ('Wood','Steel','Masonry','Worn')}
 for k,base in {'Dark':(.032,.034,.031),'Rubber':(.033,.036,.032),'Wire':(.103,.075,.049),'OldOchre':(.30,.246,.158),'Cast':(.078,.101,.080),'Green':(.050,.087,.057),'MetalEdge':(.25,.25,.216)}.items():
  m[k]=darkmat(k,base,.76)
 m['Rubber']=weather_mat('Fine eroded belting',(.19,.18,.155),.19)
 m['Cast']=weather_mat('Low contrast oxide green machinery',(.51,.59,.49),.47)
 return s,m
def box(g,name,c,xyz,k='Steel',r=.008,sg=1,angle=0):
 ob=dimbox(name,c,xyz,m[k],r,sg,angle);g.append(ob);return ob
def pin(g,name,p,rad=.018,axis=(0,1,0),k='Steel'):
 g.append(cyl(name,p,rad,.021,m[k],axis,10,.001))
def pipe(g,name,a,b,rd,k='Steel',n=20):
 a,b=Vector(a),Vector(b);g.append(cyl(name,(a+b)*.5,rd,(b-a).length,m[k],b-a,n,.002));return g[-1]
def bez(g,name,pts,r,k='Rubber',reso=2):
 c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.resolution_u=6;c.bevel_depth=r;c.bevel_resolution=reso;c.use_fill_caps=True
 sp=c.splines.new('BEZIER');sp.bezier_points.add(len(pts)-1)
 for bp,p in zip(sp.bezier_points,pts):bp.co=p;bp.handle_left_type='AUTO';bp.handle_right_type='AUTO'
 o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);o.data.materials.append(m[k]);g.append(o)
def belt(g,name,coords,width,k):
 samples=[]
 for i in range(len(coords)-1):
  x0,z0=coords[i];x1,z1=coords[i+1]
  xp,zp=coords[max(0,i-1)];xn,zn=coords[min(len(coords)-1,i+2)]
  for j in range(7):
   t=j/7
   x=(1-t)*x0+t*x1
   z=.5*((2*z0)+(-zp+z1)*t+(2*zp-5*z0+4*z1-zn)*t*t+(-zp+3*z0-3*z1+zn)*t*t*t)
   samples.append((x,z))
 samples.append(coords[-1])
 verts=[]
 for i,(x,z) in enumerate(samples):
  prog=i/(len(samples)-1)
  rag=.010*math.sin(i*2.3)+.004*math.sin(i*4.8)
  edge=rag*(max(0,(prog-.65)/.35)**1.2+.20)
  for side,dz in ((-1,0),(1,0),(-1,-.011),(1,-.011)):
   verts.append((x,side*(width/2+edge),z+side*.004*math.sin(prog*15)+dz))
 face=[(0,2,3,1)]
 for i in range(len(samples)-1):
  a=i*4;b=a+4
  face.extend([(a,b,b+1,a+1),(a+3,b+3,b+2,a+2),(a+2,b+2,b,a),(a+1,b+1,b+3,a+3)])
 t=(len(samples)-1)*4;face.append((t,t+1,t+3,t+2))
 ob=part(name,verts,face,m[k],width=.0018);paint_uv(ob,.22)
 for p in ob.data.polygons:
  if len(p.vertices)==4:p.use_smooth=True
 g.append(ob)

def foot(g,x,y,z=.04):
 box(g,'Isolated ground foot with bevel',(x,y,z),(.38,.24,.078),'Masonry',.011)
 box(g,'Corroded bolted bearing plate',(x,y,z+.048),(.282,.166,.029),'Steel',.007)
 for dx in (-.101,.101):pin(g,'Anchor head',(x+dx,y,z+.069),.018,(0,0,1),'MetalEdge')
def merge_all(gr,name):return merge_role(gr,name)
def weld(g,a,b,w):
 g.append(beam('Short welded reinforcement',a,b,w,w,m['Steel']))
def preview(s,m,views):
 v=set_camera(s);s.render.resolution_x=790;s.render.resolution_y=653;s.cycles.samples=18
 s.world.node_tree.nodes['Background'].inputs[1].default_value=.43
 dimbox('Preview submerged hall floor',(0,0,-.11),(140,140,.215),m['Masonry'],0)
 for o in s.objects:
  if o.type=='LIGHT':o.location*=1.25;o.data.energy*=1.56;o.data.size*=1.25
 for args in views:v(*args)
def save(tag,roles):
 for o in roles:clean(o)
 n=triangle_count(roles);assert 5000<=n<30000,(tag,n,[(o.name,triangle_count([o])) for o in roles])
 bpy.ops.object.select_all(action='DESELECT')
 for o in roles:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(tag+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',apply_unit_scale=True,path_mode='RELATIVE')
 return {'triangles':n,'bounds':surface_stats(roles),'emission':[]}
notes={}
s,m=setup();g=[];top=[]
L=4.4
for x in (-1.81,-.61,.64,1.8):
 for y in (-.43,.43):
  foot(g,x,y)
  box(g,'Weathered ornamental support leg',(x,y,.49),(.114,.103,.8),'Steel',.012)
  if x in (-1.81,.64):weld(g,(x,y,.30),(x+.48,y,.82),.08)
for y in (-.465,.465):
 box(g,'Long rolled trough channel web',(0,y,.892),(L,.057,.223),'Steel',.008)
 for z in (.799,.986):box(g,'Squared edge bead on rolled trough',(0,y,z),(L,.103,.036),'Cast',.007)
 for j in range(7):
  x=-1.88+j*.62
  box(g,'Dull repurposed splice strap',(x,y*1.083,.883),(.314,.033,.104),'Steel',.006)
  for dx in (-.117,.117):
   for dz in (-.026,.026):pin(g,'Visible channel face bolt',(x+dx,y*1.12,.889+dz),.014,(0,1,0),'MetalEdge')
for k in range(20):
 x=-2.105+k*.219
 if k in range(11,15):continue
 pipe(top,'Weathered retained roller',(x,-.437,.930),(x,.437,.930),.081 if k in (0,19) else .047,'Steel',20)
 for y in (-.45,.45):pin(g,'Roller through axle retaining head',(x,y*1.10,.934),.017)
top.append(donor('conveyor-bars.fbx',(.628,0,.862),(.876,.876,.131),m['Steel'],True))
belt(top,'Main stale belt separating from tabletop',[(-2.16,1.026),(-1.96,1.011),(-1.31,1.003),(-.79,1.0),(-.29,1.004),(.01,1.067),(.29,1.031),(.42,.992)],.817,'Rubber')
belt(top,'Limp folded belt at disabled end',[(1.16,.994),(1.35,1.037),(1.63,1.023),(2.04,1.056),(2.16,.984),(2.16,.928),(2.04,.849),(1.71,.833)],.807,'Rubber')
for x,z in [(-1.31,1.005),(-.77,1.005),(-.33,1.008)]:
 box(top,'Subtle recessed belt repair seam',(x,0,z+.007),(.018,.817,.008),'Cast',.003)
for j in range(3):
 pp=[(-1.70,-.52,.82),(-1.58,-.69,.60),(-1.25+j*.057,-.62,.18),(-1.10+j*.084,-.54,.09)]
 bez(g,'Abandoned drive harness',pp,.013,'Wire')
for x in (-1.69,-1.46):
 pipe(g,'Dead drive housing band',(x,-.79,.78),(x+.19,-.79,.78),.101,'Steel',19)
box(g,'Unpowered drive rest',( -1.56,-.74,.63),(.47,.35,.082),'Steel',.012)
obA=merge_all(g,'Conveyor steelwork and grounded legs')
obT=merge_all(top,'Conveyor rounded rollers and worn failed belt')
tag='A_dead_roll_conveyor_and_peeled_belt'
notes[tag]=save(tag,[obA,obT])
preview(s,m,[('preview_A_abandoned_conveyor_full.png',(4.7,-5.15,2.66),(0,0,.52),44),('preview_A_belt_break_and_roller_mount.png',(.10,-2.75,1.82),(.21,0,.86),50)])
s,m=setup();g=[];ins=[]
for x in (-.78,.78):
 for y in (-.53,.53):foot(g,x,y)
for y in (-.51,.51):box(g,'Structural paired machinery skids',(0,y,.166),(1.84,.152,.190),'Steel',.023)
box(g,'Wide rusted bearing base',(0,0,.303),(1.849,1.22,.165),'Steel',.021)
box(g,'Cold line shutoff housing back',(.0,.54,1.165),(1.72,.118,1.52),'Cast',.025)
for x in (-.81,.81):
 box(g,'Folded mill body stiff panel side',(x,0,1.122),(.165,1.03,1.489),'Steel',.041)
 box(g,'Oxidized front vertical flange',(x,-.57,1.16),(.169,.101,1.408),'Cast',.021)
 for z in (.53,.80,1.19,1.49,1.81):pin(g,'Broken cover retention boss',(x,-.635,z),.019,(0,1,0),'MetalEdge')
box(g,'Rounded hood roof seam',(0,-.03,1.945),(1.73,1.14,.207),'Steel',.040)
box(g,'Roof sheet service patch',(-.36,.07,2.057),(.59,.62,.026),'Cast',.014,1,.10)
box(g,'Feed bed underside',(0,-.374,.488),(1.44,.772,.165),'Steel',.017)
box(g,'Decommissioned throat interior shadow deck',(0,.001,.749),(1.38,.96,.11),'Dark',.009)
for j in range(8):
 x=-.55+j*.157
 box(ins,'Recessed diagonal chute fin',(x,-.30,.735),(.022,.354,.071),'Steel',.005,1).rotation_euler.x=math.radians(8)
for k in range(4):
 for side in (-1,1):
  p=(side*.354,-.22+.135*k,.93)
  pipe(ins,'Hollow-looking seized belt pulley rim',(p[0]-.263,p[1],p[2]),(p[0]+.263,p[1],p[2]),.046,'Steel',18)
box(g,'Corroded blind upper cabinet face',(0,-.565,1.514),(1.456,.14,.615),'Cast',.019)
box(g,'Bolted service-side cover patched with worn sheet',(-.906,.045,1.17),(.041,.54,.58),'Worn',.016)
box(g,'Damaged upper black readout pocket',(-.38,-.658,1.596),(.61,.059,.233),'Dark',.012)
for j in range(5):
 x=-.63+.116*j
 box(g,'Uneven unlit salvage glyph mark',(x,-.690,1.54+(.035 if j%2 else 0)),(.045,.004,.019),'OldOchre',.002)
for j in range(4):
 x=.20+.112*j
 pin(g,'Seized button cap',(x,-.65,1.59),.031,(0,1,0),'Steel')
 for zz in (1.37,1.82):pin(g,'Thin fastener sunk into fascia',(x,-.652,zz),.012,(0,1,0),'MetalEdge')
g.append(donor('machine-connection-pipe.fbx',(.93,.32,.91),(.26,.29,.40),m['Steel']))
for y in (-.30,.04):
 for r,z in ((.102,1.07),(.118,1.24)):
  pipe(g,'Side impeller blister form',(.86,y,z),(1.064,y,z),r,'Steel',24)
  for deg in range(0,360,72):
   u=math.radians(deg);pin(g,'Side casing lock bolt',(1.073,y+math.sin(u)*r*.75,z+math.cos(u)*r*.75),.011,(1,0,0),'MetalEdge')
for j in range(6):
 box(g,'Bent louver in failed machine side',(.903,.17,1.36+.042*j),(.038,.316,.019),'Dark',.004)
for j in range(2):
 bez(g,'Broken cable routed beside the fixed backed machine',[(.61,-.612,.63+j*.041),(.77,-.87,.497),(.81,-.90,.18),(.65+j*.12,-.94,.037),(.39+j*.21,-1.0,.021)],.014,'Wire')
box(ins,'Abandoned low machine feed tray',(0,-.665,.371),(1.297,.61,.067),'Steel',.012)
for x in (-.59,.59):box(ins,'Feed tray outer lip',(x,-.647,.439),(.06,.65,.072),'Cast',.011,1)
for i in range(13):
 x=-.52+i*.087
 pin(g,'Tray hem bolt',(x,-.961,.349),.010)
def rock(g,x,y,v): 
 ob=dimbox('Crumbled sealing and old floor fragment',(x,y,.035),v,m['Masonry'],.016,1,math.sin(x*10)*.6)
 ob.rotation_euler.x=.26*math.sin(y*8.0)
 g.append(ob)
for j in range(10):rock(g,-1.11+.243*j,-.71-.111*math.sin(j*5.9),(.12+(j%5)*.036,.13+(j%3)*.023,.05))
ob1=merge_all(g,'Sorting cabinet power disconnected and grounded base')
ob2=merge_all(ins,'Recessed chassis and wide abraded feed tray')
tag='B_dead_sorting_machine_with_exposed_throat'
notes[tag]=save(tag,[ob1,ob2])
preview(s,m,[('preview_B_dead_sorter_overview.png',(3.25,-4.22,2.42),(0,0,1.0),49),('preview_B_exposed_feed_throat_and_paused_cabinet.png',(-1.56,-2.64,1.49),(0,-.2,1.10),47)])
(out/'manifest.json').write_text(json.dumps({'units':'meter','up':'Z','static scenery':True,'assets':notes},indent=2))
print('CONVEYOR52_GEOMETRY',notes)
