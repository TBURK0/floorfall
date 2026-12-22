import bmesh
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
 'Diamond':('mat_perforated_and_plate_metal_panels','diamond',.50,.43),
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


def jacket(scene_num):
 import numpy as np
 key='UprightJacket' if scene_num==0 else 'HorizontalJacket'
 dest=out/('upright_jacket_albedo.png' if scene_num==0 else 'horizontal_jacket_albedo.png')
 if not dest.exists():
  src=bpy.data.images.load(str(tex['Steel']['albedo']),check_existing=False)
  rgba=np.empty(len(src.pixels),dtype=np.float32);src.pixels.foreach_get(rgba)
  rgb=rgba.reshape(-1,4)[:,:3]
  tint=np.array((.40,.54,.46) if scene_num==0 else (.64,.49,.40),dtype=np.float32)
  rgb[:]=rgb*tint
  src.pixels.foreach_set(rgba);src.filepath_raw=str(dest);src.file_format='PNG';src.save();bpy.data.images.remove(src)
 tex[key]=dict(tex['Steel']);tex[key]['albedo']=dest
 matspec[key]=('','',1,.34)
 return pbr(key,key,.25,.65)

def init_scene():
 s=bpy_init()
 m={k:pbr(k,k,.35 if k in ('Steel','Worn','Diamond') else 0,.69) for k in ('Steel','Worn','Masonry','Diamond')}
 for key,val in {'Dark':(.029,.032,.028),'Seal':(.048,.045,.035),'Gauge':(.11,.115,.079),'Enamel':(.08,.104,.076),'PaintMark':(.29,.24,.15)}.items():m[key]=darkmat(key,val,.84)
 return s,m
def bx(g,n,p,d,key='Steel',radius=.009):
 o=dimbox(n,p,d,m[key],radius,1);g.append(o);return o
def cl(g,n,a,b,r,key='Steel',N=24,bev=.003):
 a,b=Vector(a),Vector(b)
 o=cyl(n,(a+b)*.5,r,(a-b).length,m[key],b-a,N,bev)
 g.append(o);return o
def fitting(pin,loc,scale,angle):
 before=set(bpy.context.scene.objects)
 sdir=D/'official_inputs'
 bpy.ops.import_scene.fbx(filepath=str(sdir/'modular_pipes.fbx'))
 loaded=[o for o in bpy.context.scene.objects if o not in before]
 obj=next(o for o in loaded if o.type=='MESH' and o.name.split('.')[0]==pin)
 pts=[obj.matrix_world@v.co for v in obj.data.vertices];a=Vector(tuple(min(q[i] for q in pts) for i in range(3))); b=Vector(tuple(max(q[i] for q in pts) for i in range(3)))
 center=(a+b)*.5
 rot=Matrix.Rotation(angle,3,'Z')
 obj.parent=None;obj.matrix_world=Matrix.Identity(4)
 for q,p in zip(obj.data.vertices,pts):q.co=rot@((p-center)*scale)+Vector(loc)
 obj.data.materials.clear();obj.data.materials.append(m['Steel']);obj.data.update();bpy.context.view_layer.update()
 for o in loaded:
  if o!=obj:bpy.data.objects.remove(o,do_unlink=True)
 paint_uv(obj,.60);obj.name='Retextured CC0 utility shape '+pin
 return obj
def contoured(g,name,rings,axis,loc,key,N=56,wave=.0):
 r=Matrix.Rotation(math.pi*.5,3,'Y') if axis=='X' else Matrix.Identity(3)
 verts=[];faces=[]
 for k,(z,q) in enumerate(rings):
  for j in range(N):
   t=math.tau*j/N
   d=q*(1+wave*.58*math.sin(3*t+.9*k)+wave*.39*math.cos(5*t-1.2*k))
   verts.append(r@Vector((math.cos(t)*d,math.sin(t)*d,z))+Vector(loc))
 for k in range(len(rings)-1):
  for j in range(N):
   a=k*N+j;b=k*N+(j+1)%N
   faces.append((a,b,b+N,a+N))
 o=part(name,verts,faces,m[key],width=0)
 for face in o.data.polygons:face.use_smooth=True
 if len(rings)>2:
  o.data.uv_layers.active.name='FloorfallUV'
  for f in o.data.polygons:
   q=f.index%N;k=f.index//N
   zz=[rings[k][0],rings[k][0],rings[k+1][0],rings[k+1][0]]
   uu=[q/N,(q+1)/N,(q+1)/N,q/N]
   for l,x,z in zip(f.loop_indices,uu,zz):o.data.uv_layers.active.data[l].uv=(x*2.0,z*1.2)
 g.append(o);return o
def loop_band(g,name,z,r,loc,key,axis='Z',wide=.018):
 x,y,z0=loc
 rings=[(z-wide*.5,r-.007),(z-wide*.5,r+.002),(z-wide*.15,r+.015),(z+wide*.2,r+.015),(z+wide*.5,r+.002),(z+wide*.5,r-.007),(z-wide*.5,r-.007)]
 return contoured(g,name,rings,axis,loc,key,44,.0)
def brace(g,p,q,w):
 g.append(beam('Welded damp scenic knee brace',p,q,w,w,m['Steel'],.008))
def rustjoint(g,p,ax):
 p=Vector(p); q=Vector(ax).normalized()
 return cl(g,'Old joint closure',p-q*.012,p+q*.012,.026,'Steel',12,.002)
def pipe(g,n,coords,r,key='Steel'):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.resolution_u=7;cu.bevel_depth=r;cu.bevel_resolution=3;cu.use_fill_caps=True
 bz=cu.splines.new('BEZIER');bz.bezier_points.add(len(coords)-1)
 for b,q in zip(bz.bezier_points,coords):b.co=q;b.handle_left_type='AUTO';b.handle_right_type='AUTO'
 o=bpy.data.objects.new(n,cu);bpy.context.collection.objects.link(o);o.data.materials.append(m[key]);g.append(o)
def seat(g,x,y,w=.52):
 bx(g,'Spalled aggregate foot at grade',(x,y,.069),(w,.40,.142),'Masonry',.024)
 bx(g,'Rusted seat shoe plated at foot',(x,y,.158),(w*.81,.32,.043),'Steel',.010)
 for dx in (-w*.34,w*.34):rustjoint(g,(x+dx,y,.184),(0,0,1))
def record(tag,roles,views,s):
 for ob in roles:clean(ob)
 cnt=triangle_count(roles);assert 5000<=cnt<30000,(tag,cnt,[(ob.name,triangle_count([ob])) for ob in roles])
 bpy.ops.object.select_all(action='DESELECT')
 for ob in roles:ob.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(tag+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',apply_unit_scale=True,path_mode='RELATIVE')
 doc={'triangles':cnt,'bounds':surface_stats(roles),'emission':[]}
 show=set_camera(s);s.render.resolution_x=790;s.render.resolution_y=653;s.cycles.samples=18;s.cycles.device='CPU'
 dimbox('Preview grade only',(0,0,-.11),(160,160,.214),m['Masonry'],0)
 for o in s.objects:
  if o.type=='LIGHT':o.location*=1.22;o.data.energy*=1.49;o.data.size*=1.22
 for v in views:show(*v)
 return doc
data={}
s,m=init_scene();body=[];g=[]
m['Jacket']=jacket(0)
vessel=(0,.0,0)
contoured(body,'Upright salvaged rain tower body corrugated sheen',[(.269,.016),(.285,.24),(.342,.525),(.484,.705),(.563,.741),(.80,.754),(1.29,.745),(1.77,.748),(2.03,.721),(2.16,.62),(2.24,.46),(2.30,.21),(2.317,.015)],'Z',vessel,'Jacket',60,.015)
for z,r in [(.613,.748),(1.174,.752),(1.76,.746),(2.043,.715)]:loop_band(body,'Rusted rolled tank join trace',z,r,vessel,'Steel',wide=.029)
for x in (-.62,.62):
 for y in (-.482,.482):
  seat(g,x,y,.46)
  bx(g,'Backed diagonal foot through tank ring',(x,y,.353),(.143,.119,.42),'Steel',.014)
  brace(g,(x,y,.30),(x*.69,y*.75,.63),.096)
bx(g,'Seat ring connects the upright tank',(0,0,.399),(1.29,1.06,.185),'Steel',.019)
for x in (-.39,.39):
 bx(g,'Left reinforcing steel patch flange',(x,-.556,1.51),(.30,.092,.34),'Worn',.015)
 for z in (1.402,1.626):
  rustjoint(g,(x-.09,-.615,z),(0,1,0));rustjoint(g,(x+.09,-.615,z),(0,1,0))
cl(g,'Capped top visual blind lid',(0,0,2.28),(0,0,2.44),.162,'Steel',36)
for j in range(9):
 a=j*math.tau/9; rustjoint(g,(.126*math.cos(a),.126*math.sin(a),2.451),(0,0,1))
pipe(g,'Bent isolated accessory pipe with shielded termination',[(-.48,.03,1.91),(-.74,-.09,1.99),(-1.024,-.20,1.85),(-1.034,-.27,1.53),(-.91,-.29,1.42)],.070)
cl(g,'Dead assembly blank side disc',( .545,-.45,1.10),(.669,-.551,1.10),.111,'Steel',30)
cl(g,'Closed dark blank insert on side stop',(.667,-.549,1.10),(.689,-.566,1.10),.075,'Dark',28)
g.append(fitting('pipe_valve_small_2_metal',(-.96,-.305,1.47),1.42,math.radians(-12)))
for z in (.67,1.04):
 bx(g,'Ground repair upright companion plate',( .714,.127,z),(.033,.48,.108),'Diamond',.007)
for x in (-.31,.18):
 pts=[(x,-.666,.610),(x+.042,-.732,.427),(x+.195,-.716,.191),(x+.296,-.588,.088)]
 pipe(g,'Unplugged grounded strand beside original plate',pts,.013,'Seal')
tag='A_upright_abandoned_accumulator'
data[tag]=record(tag,[merge_role(body,'Tank canopy and rolled weathered vessel'),merge_role(g,'Grounded seat and disconnected fittings')],[('preview_A_accumulator_structure.png',(3.14,-4.17,2.58),(0,0,1.27),48),('preview_A_waterline_patch_and_dead_fittings.png',(-1.84,-3.12,1.26),(-.16,0,1.12),55)],s)
s,m=init_scene();body=[];g=[]
m['Jacket']=jacket(1)
axis=(0,0,1.045)
contoured(body,'Jacket profile of abandoned heat machine',[(-1.43,.014),(-1.404,.22),(-1.312,.484),(-1.144,.663),(-.98,.718),(-.81,.747),(-.20,.752),(.41,.754),(.88,.748),(.98,.722),(1.03,.690),(1.03,.590),(1.000,.561),(.82,.55)],'X',axis,'Jacket',67,.025)
for z,r in [(-.927,.727),(-.435,.747),(.509,.752),(.973,.726)]:loop_band(body,'Dark oxidized jacket join band',z,r,axis,'Steel','X',.037)
contoured(body,'Front ring collar with visible dark seal',[(.975,.63),(1.10,.626),(1.11,.596),(1.093,.562),(.92,.559)],'X',axis,'Steel',63)
cl(g,'Set-back shut service compartment back',( .705,0,1.045),(.754,0,1.045),.573,'Dark',46)
for j in range(9):
 a=j*math.tau/9
 cl(g,'Recessed blocked decorative stub',(.807,.374*math.cos(a),1.045+.374*math.sin(a)),(.967,.374*math.cos(a),1.045+.374*math.sin(a)),.059,'Steel',14)
for k in range(10):
 q=k*math.tau/10
 rustjoint(g,(1.112,.604*math.cos(q),1.045+.604*math.sin(q)),(1,0,0))
for x in (-.675,.654):
 for y in (-.49,.49):seat(g,x,y,.50)
 bx(g,'Pair of fallen floor beam ties',(x,0,.204),(.209,1.26,.142),'Steel',.019)
 for y in (-.443,.443):brace(g,(x,y,.224),(x,y*.87,.543),.17)
bx(g,'Long bolted dark rear machine carriage',(0,.515,.324),(1.79,.18,.184),'Steel',.016)
pipe(g,'Disconnected double side elbow',[(.37,.57,1.32),(.34,.764,1.39),(.17,.935,1.52),(-.12,.99,1.49),(-.37,.993,1.22)],.078)
pipe(g,'Closed auxiliary side return',[(-.58,-.60,1.44),(-.55,-.813,1.55),(-.39,-.985,1.38),(-.12,-1.03,1.09),(.16,-1.05,1.015)],.064)
g.append(fitting('pipe_valve_small_1_metal',(-.10,-1.023,1.13),1.54,0))
for y in (-.52,.52):
 bx(g,'Dead clamped jacket maintenance plate',( .32,y,1.415),(.465,.071,.29),'Diamond',.012)
 for x in (.16,.48):rustjoint(g,(x,y+(.048 if y>0 else -.048),1.42),(0,1,0))
for j in range(8):
 p=( -.79+j*.221, -.792+.092*math.sin(j*3.5), .047)
 o=bx(g,'Broken cement plinth scrap off assembly path',p,(.12+.044*(j%4),.11,.09),'Masonry',.016)
 o.rotation_euler.z=.37*math.sin(j*4.1)
tag='B_retired_heat_machine_with_visible_end_ring'
data[tag]=record(tag,[merge_role(body,'Abandoned jacket and exposed near end collar'),merge_role(g,'Unguided disconnected auxiliaries and grounded carriage')],[('preview_B_retired_heat_machine.png',(4.48,-4.23,2.67),(0,0,1.0),49),('preview_B_end_collar_and_dead_line.png',(2.72,-2.29,1.59),(.49,-.14,1.13),50)],s)
(out/'manifest.json').write_text(json.dumps({'static scenery only':True,'unit':'m','up':'Z','assets':data},indent=2))
print('BOILER57_MECHANICAL_ART',data,flush=True)
