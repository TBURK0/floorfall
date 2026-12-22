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



donor_ids=('bench_vice_01','wooden_hammer_01','flathead_screwdriver')
inp=D/'official_inputs'
for aid in donor_ids:
 maps={}
 for ch,k in (('albedo','_diff_'),('normal_gl','_nor_gl_'),('roughness','_rough_')):
  fs=list((inp/aid/'textures').glob('*'+k+'*'));assert len(fs)==1,(aid,k,fs)
  local=out/(aid+'_'+ch+fs[0].suffix)
  if not local.exists():shutil.copyfile(fs[0],local)
  maps[ch]=local
 tex[aid]=maps;matspec[aid]=('', '',1.0,.13)
def scene_preset():
 s=bpy_init()
 mats={k:pbr(k,k,.45 if k in ('Steel','Worn','Diamond') else 0,.71) for k in ('Steel','Worn','Wood','Masonry','Diamond')}
 for k in donor_ids:mats[k]=pbr(k,k,.18,.63)
 for k,v in {'Seal':(.036,.040,.034),'Cloth':(.082,.085,.061),'Soot':(.055,.054,.041),'Oxide':(.092,.054,.031)}.items():mats[k]=darkmat(k,v,.88)
 return s,mats
def add(g,name,p,d,k='Steel',rad=.007,ang=0):
 g.append(dimbox(name,p,d,m[k],rad,1,ang));return g[-1]
def bolt(g,name,p,axis=(0,0,1),r=.014,k='Steel'):
 o=cyl(name,p,r,.016,m[k],axis,10,.001);g.append(o);return o
def make_stock(g,p,q,w,key='Steel'):
 o=beam('Scavenged angle brace visibly anchored',p,q,w,w,m[key],.008);g.append(o)
def measure(obs):
 vs=[o.matrix_world@q.co for o in obs for q in o.data.vertices]
 return Vector(tuple(min(q[i] for q in vs) for i in range(3))),Vector(tuple(max(q[i] for q in vs) for i in range(3)))
def prop(aid,p,spin,tilt=0,ratio=.78):
 before=set(bpy.context.scene.objects)
 bpy.ops.import_scene.fbx(filepath=str(inp/aid/(aid+'_2k.fbx')))
 others=[o for o in bpy.context.scene.objects if o not in before]
 obs=[o for o in others if o.type=='MESH'];assert obs
 for o in obs:
  transformed(o,lambda v:v)
  for i in range(len(o.data.materials)):o.data.materials[i]=m[aid]
  if not o.data.materials:o.data.materials.append(m[aid])
 for o in others:
  if o not in obs:bpy.data.objects.remove(o,do_unlink=True)
 bpy.context.view_layer.update()
 a,b=measure(obs)
 elong=max(range(3),key=lambda i:(b-a)[i])
 rot=Matrix.Rotation(spin,3,'Z')@Matrix.Rotation(tilt,3,'X')
 if aid!='bench_vice_01' and elong==2:rot=rot@Matrix.Rotation(math.pi*.5,3,'Y')
 center=(a+b)*.5
 for o in obs:
  for v in o.data.vertices:v.co=rot@(v.co-center)
  o.data.update()
 bpy.context.view_layer.update();a,b=measure(obs)
 off=Vector((p[0]-(a.x+b.x)*.5,p[1]-(a.y+b.y)*.5,p[2]-a.z))
 for o in obs:
  for v in o.data.vertices:v.co+=off
  o.data.update()
  if ratio<.99:
   mod=o.modifiers.new('Retain donor UV and trim tiny hidden backing faces','DECIMATE');mod.ratio=ratio
 bpy.context.view_layer.update()
 if len(obs)>1:
  o=merge_role(obs,aid+' arranged static')
 else:
  o=obs[0];bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');uv_stable(o)
 o.name=aid+' grounded retained source tool'
 # Recheck world floor after FBX input transforms and decimation
 a,b=measure([o]);o.location+=Vector((p[0]-(a.x+b.x)*.5,p[1]-(a.y+b.y)*.5,p[2]-a.z))
 bpy.context.view_layer.update()
 if aid=='bench_vice_01':
  bpy.context.view_layer.update()
  geom=BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[u.vertices for u in o.data.polygons])
  sample=[geom.ray_cast(Vector((p[0]+dx,p[1]+dy,p[2]-.30)),Vector((0,0,1)),1)[0] for dx in (-.035,0,.035) for dy in (0,.045,.075)]
  seats=sorted(v.z for v in sample if v is not None)
  assert len(seats)>=4,('Vice body seating not found',seats)
  o.location.z += p[2]-seats[len(seats)//3]
  bpy.context.view_layer.update()
 return o
def chipped_top(g,width,depth,z,start_y,rng):
 for j in range(5):
  p=start_y+j*depth/5;dy=depth/5-.008
  L=width*(1.0 if j!=0 else .99)
  path=[(-L/2,p+.012),(-L/2+.042,p),(-.355,p),(-.334,p+.014 if j in (0,4) else p+.003),(-.305,p-.007),(.314,p),(.36,p+.015 if j in (0,4) else p+.001),(L/2-.053,p),(L/2,p+.029),(L/2,p+dy-.037),(.31,p+dy),(-L/2+.05,p+dy),(-L/2,p+dy-.018)]
  n=len(path)
  v=[(x,y,z-.087) for x,y in path]+[(x,y,z-(.012 if i in (3,7) and j==0 else 0)) for i,(x,y) in enumerate(path)]
  faces=[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
  o=part('Salvaged chipped long-grain bench board',v,faces,m['Wood'],offset=(rng.random(),rng.random()),width=.006)
  paint_uv(o,1.21,(rng.random(),rng.random()))
  g.append(o)
def tray(g,x,y,z,w,d):
 add(g,'Shallow chipped utility catch tray floor',(x,y,z),(w,d,.044),'Worn')
 for ys in (-1,1):add(g,'Folded catch tray front/back rim',(x,y+ys*d*.49,z+.033),(w,.019,.087),'Steel')
 for xs in (-1,1):add(g,'Folded catch tray short end',(x+xs*w*.49,y,z+.034),(.019,d,.088),'Steel')
def cloth(g,p,sc):
 x,y,z=p
 pts=[]
 for j in range(8):
  for k in range(9):
   xx=(k-4)*sc/8;yy=(j-3.5)*sc*.85/7
   zz=z+.014*math.sin(k*.9+j*.43)+.008*math.sin(j*1.8+k*.41)
   zz+=.012*math.sin(k*.8)**2
   pts.append((x+xx+.005*math.sin(j*k),y+yy+.008*math.cos(j*k),zz))
 f=[(j*9+k,j*9+k+1,(j+1)*9+k+1,(j+1)*9+k) for j in range(7) for k in range(8)]
 o=part('Oily folded cloth stranded on repair deck',pts,f,m['Cloth'],width=0);mod=o.modifiers.new('Used cloth edge thickness','SOLIDIFY');mod.thickness=.003;g.append(o)
def settle(g,x,y,h=.025):
 add(g,'Damp ground bearing plate on existing slab',(x,y,h),(.220,.218,.056),'Masonry',.017)
 add(g,'Shallow seated foot under bench post',(x,y,.075),(.183,.166,.038),'Steel',.011)
 for d in (-.06,.06):bolt(g,'Worn floor anchor cap',(x+d,y,.101),r=.012)
def save(s,tag,roles,views):
 for o in roles:clean(o)
 count=triangle_count(roles);assert 5000<=count<30000,(tag,count,[(o.name,triangle_count([o])) for o in roles])
 bpy.ops.object.select_all(action='DESELECT')
 for o in roles:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(tag+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',apply_unit_scale=True,path_mode='RELATIVE')
 doc={'triangles':count,'bounds':surface_stats(roles),'emission':[]}
 v=set_camera(s);s.render.resolution_x=790;s.render.resolution_y=653;s.cycles.samples=17;s.cycles.device='CPU'
 dimbox('Preview floor excludes actual assembly',(0,0,-.114),(90,90,.22),m['Masonry'],0)
 for o in s.objects:
  if o.type=='LIGHT':o.location*=.91;o.data.energy*=.83;o.data.size*=.91
 for a in views:v(*a)
 return doc
d={}
s,m=scene_preset();g=[];misc=[]
rng=random.Random(580)
for x in (-.86,.86):
 for y in (-.30,.30):
  settle(g,x,y);add(g,'Heavy square hollow post capped under bench',(x,y,.505),(.111,.105,.86),'Steel',.012)
  if x<0:make_stock(g,(x,y,.42),(x*.59,y,.89),.103)
for y in (-.30,.30):
 add(g,'Longitudinal apron below heavy top',(0,y,.874),(1.94,.086,.136),'Steel')
 add(g,'Lower shelf resting rail',(0,y,.308),(1.788,.065,.093),'Steel')
for x in (-.83,.83):add(g,'End cap and interrupted lower frame',(x,0,.326),(.095,.593,.099),'Steel')
for j in range(4):
 y=-.243+j*.153;add(g,'Old slatted feet-level storage ledge',(0,y,.346),(1.64,.145,.053),'Wood',.008)
chipped_top(g,2.045,.730,.995,-.365,rng)
for x in (-.875,-.307,.406,.887):
 for y in (-.279,.245):bolt(g,'Dented working surface fixing flush with tabletop',(x,y,.994),r=.011)
add(g,'Spliced bent board reinforcement behind front fascia',(-.547,-.366,.844),(.689,.055,.177),'Worn')
for dx in (-.264,.268):
 for dz in (-.049,.049):bolt(g,'Dark spool apron repair plate stud',(-.547+dx,-.402,.85+dz),(0,1,0),.015)
tray(misc,.633,.18,1.015,.557,.294)
tray(misc,-.05,.063,.378,.612,.342)
for j in range(6):
 x=.48+.041*j;y=.15+.068*math.sin(j*3.2)
 bolt(misc,'Random retired washers in contained tray',(x,y,1.044),r=.018+(.006*(j%2)),k='Steel')
cloth(misc,(.02,-.043,1.018),.296)
vice=prop('bench_vice_01',(-.706,-.253,.991),-.115,ratio=.68)
hammer=prop('wooden_hammer_01',(.08,.165,.990),.57,ratio=.88)
driver=prop('flathead_screwdriver',(.451,-.163,.990),1.182,ratio=.86)
roles=[merge_role(g,'A_workbench_frame_slats_and_real_seams'),merge_role(misc,'A_lost_hardware_and_grounded_accessory_trays'),vice,hammer,driver]
tag='A_corner_repair_bench_vice_and_hand_tools'
d[tag]=save(s,tag,roles,[('preview_A_salvaged_workbench_overview.png',(3.22,-3.94,2.23),(0,0,.70),51),('preview_A_grounded_vice_hammer_and_scored_top.png',(-1.46,-1.97,1.77),(-.32,-.06,1.078),55)])
s,m=scene_preset();g=[];misc=[]
rng=random.Random(912)
for x in (-.70,.70):
 for y in (-.283,.283):
  settle(g,x,y);add(g,'Low flat furnace-service desk foot',(x,y,.438),(.097,.102,.713),'Steel',.012)
  if x>0:make_stock(g,(x,y,.27),(x*.44,y,.76),.082)
for y in (-.251,.251):
 add(g,'Bench substitute rail with visible diagonal brace',(0,y,.754),(1.557,.078,.117),'Steel')
 add(g,'Raised lip below low drawer side',(0,y,.317),(1.428,.079,.083),'Steel')
chipped_top(g,1.66,.64,.863,-.32,rng)
add(g,'Recycled perforated-service wall backboard ledge',(0,.249,1.022),(1.53,.107,.295),'Diamond',.014)
for x in (-.63,.63):
 add(g,'Short independent vertical angle behind backboard',(x,.292,1.002),(.078,.092,.332),'Steel')
 for zz in (.9,1.132):bolt(g,'Fastener through reused tool backstop panel',(x,.18,zz),(0,1,0),.016)
tray(misc,.42,-.105,.716,.496,.405)
add(misc,'Ajar lost lower service tray handle',(.42,-.336,.761),(.18,.043,.037),'Steel')
for j in range(9):
 x=.25+j*.035;y=-.125+.062*math.sin(j*3.5)
 bolt(misc,'Unsorted hardware left in ajar tray',(x,y,.75),r=.013+(.003*(j%3)))
cloth(misc,(.25,.012,.886),.31)
add(misc,'Old clamp mounting plate still attached to desktop',(-.492,.093,.883),(.31,.193,.045),'Steel',.006)
hammer=prop('wooden_hammer_01',(-.266,-.132,.857),-.57,ratio=.82)
driver=prop('flathead_screwdriver',(.586,.081,.857),-.88,ratio=.84)
roles=[merge_role(g,'B_low_flat_repair_table_and_plate_backstop'),merge_role(misc,'B_ajar_catch_tray_pile_and_stained_cloth'),hammer,driver]
tag='B_corner_salvage_table_with_ajar_catch_tray'
d[tag]=save(s,tag,roles,[('preview_B_low_hall_workbench_overview.png',(2.68,-3.46,1.87),(.0,0,.67),48),('preview_B_ajar_tray_and_old_hand_tools.png',(-1.38,-2.15,1.34),(.14,-.03,.80),50)])
(out/'manifest.json').write_text(json.dumps({'static scenery only':True,'unit':'m','up':'Z','assets':d},indent=2))
print('WORKBENCH58_GEOMETRY',d,flush=True)
