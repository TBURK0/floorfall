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
 'Concrete':('mat_mossy_concrete_wall','mossy_concrete',3.0,.0),
 'Worn':('mat_painted_metal_panel_worn','worn_painted',1.0,.34),
 'Steel':('mat_corroded_steel_plate','corroded_steel_plate',2.0,.48),
 'Ribbed':('mat_ribbed_precast_cement_cladding','ribbed_precast',3.0,.0),
 'Panel':('mat_futuristic_composite_wall_panels','futuristic_composite',3.0,.20),
 'Metal':('mat_perforated_and_plate_metal_panels','corrugated',3.0,.32),
 'Road':('mat_wet_cracked_asphalt','wet_cracked_asphalt',3.0,.02)}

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





# One lit landmark hall, one occupied floor, an off-axis open rain court.
rng=random.Random(505906)
s=bpy_init()
M={k:mat(k,k) for k in matspec}
M['Dark']=darkmat('Unlit deep void behind louvers',(.026,.039,.035),.85)
M['Leaf']=darkmat('Living shadow olive leaves',(.052,.080,.032),.78)
M['Fiber']=darkmat('Clotted old vine stems',(.039,.051,.025),.91)
M['Pale']=darkmat('glow_a',(.60,.56,.29),.38)
b=M['Pale'].node_tree.nodes.get('Principled BSDF')
b.inputs['Emission Color'].default_value=(.86,.78,.44,1);b.inputs['Emission Strength'].default_value=1.9
groups={}; serial=0; solids=[]
def put(g,name,o,blocking=False):
 groups.setdefault(g,[]).append(o)
 if blocking:solids.append(o)
 return o
def B(g,n,p,d,m='Concrete',r=.015,block=False):
 return put(g,n,dimbox(n,p,d,M[m],r),block)
def H(g,n,p,q,w,d,m='Steel'):
 return put(g,n,beam(n,p,q,w,d,M[m],.007))
def C(g,n,p,r,d,m='Steel',axis=(0,0,1)):
 o=cyl(n,p,r,d,M[m],axis,n=16,be=.006); paint_uv(o,.75); return put(g,n,o)
def wall(g,n,axis,pos,a,b,z0,z1,m='Concrete',th=.36,block=True):
 z=(z0+z1)/2; mid=(a+b)/2
 return B(g,n,(mid,pos,z) if axis=='X' else (pos,mid,z),(b-a,th,z1-z0) if axis=='X' else (th,b-a,z1-z0),m,.024,block)
def floor(g,n,x0,x1,y0,y1,z,t,m='Concrete',block=True):
 return B(g,n,((x0+x1)/2,(y0+y1)/2,z-t/2),(x1-x0,y1-y0,t),m,.016,block)
# Physical wall envelope, thresholds present; dark surfaces don't fake type.
floor('shell_slab','Bottom and approach apron',-11.65,11.65,-11.65,10.6,0,.23,'Road')
floor('inside_grade','Continuous floor plate',-10.50,10.50,-9.55,10.35,.025,.15,'Concrete')
for a,b in [(-10.7,-1.38),(1.38,10.7)]:wall('shell_wall','Front split thick precast shell','X',-9.55,a,b,0,3.55)
wall('shell_wall','Front bearing header','X',-9.55,-1.38,1.38,2.59,3.55)
for x in [-10.60,10.60]:wall('shell_wall','Side thick construction envelope','Y',x,-9.55,10.35,0,3.64,'Concrete',.38)
wall('shell_wall','Rear exposed construction wall','X',10.35,-10.8,10.8,0,3.65)
for a,b,c,d in [(-10.8,10.8,-9.76,-4.92),(-10.8,-8.55,-4.92,-4.02),(-5.55,-.93,-4.92,-4.02),(.93,10.8,-4.92,-4.02),(-10.8,10.8,-4.02,1.3),(-10.8,-2.87,1.3,5.66),(2.65,10.8,1.3,5.66),(-10.8,10.8,5.66,10.58)]:
 floor('shell_roof','Cast roof plate with actual open rain court',a,b,c,d,3.89,.23,'Ribbed')
# Bearing stair/court perimeter is genuine sectional mass, not a billboard sitting on a box.
for a,b,h in [(-10.15,-6.35,4.31),(-6.35,-2.55,4.92),(-2.55,1.50,5.71),(1.50,4.80,4.75),(4.80,10.12,4.26)]:
 wall('shell_roof','Alternating real precast roof parapet thickness','X',-8.91,a,b,3.77,h,'Ribbed',.47)
for x,y,f in [(-9.8,-7,4.65),(-9.8,-.5,4.52),(9.84,-2.8,4.43),(9.84,4.3,4.02)]:
 B('shell_roof','Anchored stacked maintenance enclosure',(x,y,f-.46),(1.50,2.17,.92),'Metal')
 wall('shell_roof','Enclosure cap and weather return','X',y-.9,x-.75,x+.75,f-.07,f+.13,'Panel',.27)
# Loading service faces change in depth; canopy is carried on visible piers.
for side in (-1,1):
 for x in [side*n for n in (2.14,5.38,8.59,10.17)]:
  B('shell_front','External applied precast buttress with concrete heel',(x,-9.87,1.73),(.61,.87,3.45),'Ribbed',.030)
  B('shell_front','Patch plinth tie with real welded edge',(x,-10.28,.16),(.71,.44,.32),'Steel')
 for x,z,width in [(side*3.75,1.89,2.44),(side*6.91,2.22,2.27),(side*9.48,1.76,1.43)]:
  B('shell_front','Unlit shutter or vent grime recess plate',(x,-9.784,z),(width,.11,1.00),'Dark',0)
  for i in range(8):
   B('shell_front','Sectional louver with no nighttime emission',(x,-9.88,z-.43+i*.118),(width+.028,.13,.066),'Steel' if i!=2 else 'Worn',.005)
  for xe in [x-width*.52,x+width*.52]:
   B('shell_front','Returned louver jamb',(xe,-9.905,z),(.092,.155,1.11),'Panel')
  for ze in [z-.57,z+.58]:
   B('shell_front','Panned sill and flashing drip edge',(x,-9.97,ze),(width+.25,.29,.076),'Panel')
 for y in [-7.5,-4.7,-1.15,3.1,7.1]:
  B('shell_side','Alternate shallow stacked precast riser',(side*10.90,y,1.92),(.65,1.2,3.72),'Ribbed')
  H('shell_side','Head-height tied drain return',(side*11.21,y-.55,.11),(side*11.21,y-.55,3.77),.075,.073)
for x,z,h in [(-2.38,1.56,3.12),(2.52,1.55,3.1)]:
 B('shell_front','Canopy legs exterior to central entrance clear lane',(x,-10.77,z),(.34,.48,h),'Steel',.027)
 H('shell_front','Canopy angle knee to weathered leaf',(x,-10.76,2.39),(x*1.13,-9.78,3.10),.092,.10)
for i,(x,w) in enumerate([(-2.67,1.02),(-1.68,.96),(-.70,.96),(.28,.96),(1.23,.94),(2.19,.94),(3.10,.84)]):
 o=B('shell_front','Slowly settling overdoor mixed metal roof skin',(x,-10.59,3.02+abs(x)*.023),(w,1.73,.124),'Metal' if i in [0,2,5] else 'Worn')
 o.rotation_euler.x=.085
 B('shell_front','Folded canopy lip',(x,-11.40,3.03+abs(x)*.023),(w,.10,.19),'Steel')
B('shell_front','Deep known entrance jamb LF',(-1.37,-9.9,1.285),(.155,.5,2.55),'Panel')
B('shell_front','Deep known entrance jamb RF',(1.37,-9.9,1.285),(.155,.5,2.55),'Panel')
B('shell_front','Deep known entrance lintel',(0,-9.90,2.59),(2.75,.55,.20),'Steel')
# Vertical beacon shaped as a bent steel A and weather-faced rotating housing, dark except one marker.
for x,y,xx,yy in [(-2.25,-5.68,-.70,-3.71),(1.66,-5.54,.51,-3.28),(-1.78,-1.92,-.66,-3.65),(1.55,-2.00,.49,-3.26)]:
 B('shell_beacon','Concrete shoe cast over structural columns',(x,y,4.01),(.53,.55,.28),'Ribbed')
 H('shell_beacon','Trussed emergency dispatch antenna leg',(x,y,4.18),(xx,yy,9.55),.27,.27)
for z,r in [(5.46,1.36),(6.48,1.13),(7.26,.99),(8.27,.77)]:
 for a,b in [((-r,-3.76-r,z),(r,-3.76-r,z)),((-r,-3.76+r,z),(r,-3.76+r,z)),((-r,-3.76-r,z),(-r,-3.76+r,z)),((r,-3.76-r,z),(r,-3.76+r,z))]:
  H('shell_beacon','Cross braced roof silhouette',a,b,.083,.110)
for off in [-.52,.27]:
 H('shell_beacon','Quiet asymmetric emergency beacon bent support',(-1.2,-3.62+off,8.15),(.94,-3.72+off,9.90),.16,.13)
B('shell_beacon','Beacon weather cowling collar',(-.28,-3.47,9.56),(1.45,1.04,.58),'Panel',.075)
lightPos=(-.27,-4.013,9.62)
B('Lantern_01_RouterFace','Independent grimed pale-yellow location lens',lightPos,(.70,.03,.20),'Pale',.016)
H('shell_beacon','Bent remains of antenna head fin',(-.46,-3.39,9.76),(-1.02,-3.36,10.81),.07,.09)
# Nearby smaller silhouette group, separate rain drainage and tank real mounts.
for x,y,z,r in [(7.13,5.93,4.51,.69),(8.75,5.46,4.56,.60),(-7.74,3.64,4.25,.43)]:
 for i in (-.61,.61):B('shell_util','Tank strut carrying vessel weight',(x+i*r,y,4.01),(.14,.64,.32),'Steel')
 C('shell_util','Closed abandoned roof water tank',(x,y,z),r,1.10 if r>.5 else .65)
 C('shell_util','Rim supports and oxidised lid',(x,y,z+(.57 if r>.5 else .33)),r*1.07,.11,'Worn')
 H('shell_util','Feed return fixed along tank collar',(x,y-r,z+.12),(x+.13,y-r-.32,3.93),.083,.083)
# Attached blade with invented disconnected relief.
B('shell_front','Blade sign nonemissive bracket',(3.70,-9.94,2.73),(.115,.96,.095),'Steel')
B('shell_front','Blade sign nonemissive old frame',(3.7,-10.45,2.52),(.16,.80,.59),'Steel')
B('shell_front','Weathered dead blade board skin',(3.61,-10.45,2.52),(.038,.75,.52),'Panel')
for sy,sz,t in [(-10.35,2.67,.18),(-10.45,2.47,.14),(-10.61,2.56,.15)]:
 H('shell_front','Non-readable emblem applied to sign',(3.583,sy,sz),(3.583,sy+.085,sz-t),.043,.034,'Worn')
 H('shell_front','Invented broken return of emblem',(3.58,sy+.09,sz-t),(3.58,sy-.045,sz-t-.014),.037,.033,'Worn')
# Grounded rooms and connected circulation.
for x in [-3.36,3.36]:
 for a,b_ in [(-9.36,-5.18),(-2.75,1.30)]:
  wall('inside_partitions','Full-height retained room partition','Y',x,a,b_,0,3.66,'Ribbed',.23)
 wall('inside_partitions','Wide branch doorway header','Y',x,-5.18,-2.75,2.45,3.66,'Panel',.25)
for a,b_ in [(-10.42,-7.32),(-5.64,-1.42),(1.42,5.64),(7.32,10.42)]:
 wall('inside_partitions','Rear acoustic divider and court crossing','X',1.24,a,b_,0,3.66,'Concrete',.25)
for a,b_ in [(-7.32,-5.64),(-1.42,1.42),(5.64,7.32)]:
 wall('inside_partitions','Split retained head above rear passage','X',1.24,a,b_,2.48,3.66,'Ribbed',.26)
# Raised back service dais (same occupied story) and two real opposing stairs.
floor('inside_stairs','Raised dispatch dais floor',-2.9,2.9,7.31,9.83,.665,.64,'Concrete')
for i in range(4):
 z=.185+i*.16
 floor('inside_stairs','Tread supported by grade solid block',-.86,.86,6.17+i*.29,6.47+i*.29,z,z-.025,'Concrete')
 for t in [-1,1]:
  a,b_=(7.65,9.42)
  if t==1: xr=(2.9+(3-i)*.29,3.192+(3-i)*.29)
  else: xr=(-3.192-(3-i)*.29,-2.9-(3-i)*.29)
  floor('inside_stairs','Side return stair bypass actual tread',*xr,a,b_,z,z-.025,'Concrete')
for x in [-1.0,1.0]:
 H('inside_fittings','Handrail attached to stair curb',(x,6.20,1.04),(x,7.46,1.58),.053,.061)
 for y,z in [(6.27,.20),(7.44,.63)]:H('inside_fittings','Rail post to side landing lip',(x,y,z),(x,y,1.04+(y-6.20)*.54/1.26),.048,.048)
B('inside_fittings','Sirens and retired directive cabinet on back wall',(0,9.75,1.68),(2.85,.45,1.75),'Panel')
for feet in [-.96,.96]: B('inside_fittings','Lower plate mounts and seat feet',(feet,9.67,.779),(.195,.32,.23),'Steel')
B('inside_fittings','Recessed dead dark operator screen',(0,9.49,1.93),(1.75,.13,.44),'Dark')
for x in [-.93,-.74,-.54,.53,.72,.91]:C('inside_fittings','Retired enclosure controls',(x,9.464,1.48),.063,.058,'Steel',(0,-1,0))
light2=(0,9.42,2.57)
B('inside_fittings','Bolted visible locomotive style practice light backing',(0,9.59,2.57),(.78,.34,.20),'Steel')
B('Lantern_02_DispatchDais','Independent pale-yellow location lens',light2,(.50,.055,.095),'Pale',.010)
# Quiet rooms use furniture at wall only, keep both circulation loops open.
for x in [-9.08,8.72]:
 for y in [-6.8,-5.30,-3.76]:
  B('inside_contents','Patched low bin shell against wall',(x,y,.48),(1.1,1.20,.89),'Worn')
  B('inside_contents','Sagging bin lid and edge return',(x,y,.945),(1.18,1.27,.085),'Panel')
  B('inside_contents','Grimy high-friction door repair plate',(x+(.56 if x<0 else -.56),y,.54),(.12,.39,.38),'Steel')
for x in [-8.73,8.74]:
 B('inside_contents','Saved kit worktable low unit along blank service wall',(x,8.85,.84),(2.02,.66,.14),'Panel')
 for ex in (-.78,.78):
  for ey in (-.21,.21):B('inside_contents','Bolted service desk support',(x+ex,8.85+ey,.395),(.14,.12,.78),'Steel')
# Prior authorized Poly Haven-derived kit: reimport actual three existing named meshes, keep geometry & replace shading by already licensed project metal.
from mathutils import Matrix as Xform
def fitted_fixture(filepath, group, p, dim):
 before=set(s.objects)
 bpy.ops.import_scene.fbx(filepath=str(filepath))
 loaded=[o for o in s.objects if o not in before]
 obs=[o for o in loaded if o.type=='MESH']
 assert obs,filepath
 verts=[o.matrix_world @ v.co for o in obs for v in o.data.vertices]
 lows=Vector([min(v[i] for v in verts) for i in range(3)]); highs=Vector([max(v[i] for v in verts) for i in range(3)])
 mid=(lows+highs)/2
 for o in obs:
  transformed(o,lambda v:Vector([p[i]+(v[i]-mid[i])*dim[i]/(highs[i]-lows[i]) for i in range(3)]))
  o.data.materials.clear();o.data.materials.append(M['Steel'])
  for face in o.data.polygons:face.material_index=0
  paint_uv(o,1.45)
  put(group,o.name,o)
 for o in loaded:
  if o not in obs: bpy.data.objects.remove(o,do_unlink=True)
fitted_fixture(D.parent/'prop_ceiling_pipe_duct_and_cable_bundle'/'A_straight_ceiling_service.fbx','inside_kitservice',(-7.05,-1.4,3.39),(4.72,1.10,.56))
# Deterministic laced route-exterior vines and service cable swoops, not blockers.
def cable(g,name,pts,r,key):
 cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=5;cu.bevel_depth=r;cu.bevel_resolution=1
 spl=cu.splines.new('BEZIER');spl.bezier_points.add(len(pts)-1)
 for p,q in zip(spl.bezier_points,pts):p.co=q;p.handle_left_type=p.handle_right_type='AUTO'
 ob=bpy.data.objects.new(name,cu);s.collection.objects.link(ob);ob.data.materials.append(M[key])
 bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
 bpy.ops.object.convert(target='MESH');paint_uv(ob,.7)
 return put(g,name,ob)
for i,(x,y,z) in enumerate([(-9.27,-9.96,4.30),(-7.42,-9.99,4.14),(-4.90,-9.89,4.48),(6.34,-9.94,4.2),(8.95,-9.93,3.77),(-2.74,2.11,3.80),(2.51,4.68,3.82),(-10.82,4.55,4.39)]):
 g='shell_growth' if i<5 or i==7 else 'inside_growth'
 pts=[]
 for j in range(8):
  off=math.sin(j*.75+i)*.12
  pts.append((x+off,y-rng.random()*.07,z-j*(.36 if i<5 else .26)))
 cable(g,'Long wet runoff-root with routed stem',pts,.016,'Fiber')
 for j in range(2,8):
  for k in [-1,1]:
   p=Vector(pts[j]); end=p+Vector((k*(.13+rng.random()*.13),-.10,-.18))
   q=(p+end)/2;v=Vector((.025,-.067,.016)); leaf=part('Leaf groups attach to branching runner',[p,q+v,end,q-v,q+Vector((.01,-.075,-.034))],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],M['Leaf'],width=0)
   put(g,'leaf',leaf)
for i in range(5):
 m=i*.077
 cable('shell_util','Tied cable sag to near side riser',[(-7.29,-10.18,3.24+m),(-4.28,-10.27,2.94+m),(-2.22,-10.16,3.21+m),(1.97,-10.08,3.09+m),(4.23,-10.16,3.42+m)],.012,'Dark')
# Set nearby attached ring and rope above eye in open court to reinforce cross-section.
for x in [-2.62,2.38]:
 for y in (1.72,5.34): B('inside_fittings','Weather-taken lining column at rain-well shoulder',(x,y,1.79),(.38,.37,3.58),'Ribbed')
for x in [-2.70,2.61]:
 B('inside_fittings','Court side curb descends below wet texture',(x,3.74,.113),(.29,3.1,.18),'Panel')
 for i in range(4):
  y=2.20+.68*i
  B('inside_contents','Low paving repair leaves center walk clear',(x,y,.055),(.79,.23,.09),'Concrete')

# Second art pass: daylight enters real clamped slit, rooftop salvage mass and a worked side bay.
for x,y,z in [(-7.27,-4.48,3.9),(-6.51,-4.48,3.9),(-5.76,-4.48,3.9)]:
 for k in [-1,1]:B('shell_roof','Real turned skylight shoulder curb',(x+k*.12,y,z+.115),(.10,.72,.22),'Steel')
for u in [-8.66,-7.60,-6.54,-5.48]:
 H('shell_roof','Anchored lank roof equipment catwalk retainer',(u,-1.92,3.90),(u,-1.92,4.64),.08,.13)
B('shell_roof','Low salvage annex sidewall nested into old trussing',(-7.45,-.69,4.62),(4.58,2.59,1.41),'Metal',.034)
for j in range(6):
 x=-9.74+j*.79
 p=B('shell_roof','Offset prefabricated salvage shell cap with water run', (x,-.64,5.38+(x+10)*.063),(.81,2.82,.13),'Worn' if j in (1,2,5) else 'Panel')
 p.rotation_euler.x=.11
 for z,h in [(4.00,.11),(5.44,.10)]:
  B('shell_roof','Corrugated penthouse return trim',(x,-2.02,z),( .80,.14,h),'Steel')
for j in range(4):
 x=-9.02+j*1.07
 B('shell_roof','Grey salvaged crew service grille',(x,-2.006,4.91),(.69,.12,.28),'Dark')
 for z in (4.82,4.91,5.00):
  B('shell_roof','Pend service louver',(x,-2.08,z),(.63,.10,.032),'Worn')
for side,y in [(-1,-6.86),(1,4.98)]:
 x=side*10.80
 B('shell_side','Surface mounted transformer bay plinth',(x,y,.24),(.62,2.76,.48),'Concrete')
 B('shell_side','Asymmetric vented repair cabinet against real wall',(x,y,1.16),(.57,2.42,1.35),'Worn')
 for i in range(4):B('shell_side','Deep side-group grille louver',(x+side*.310,y+.37,1.2+i*.12),(.08,1.17,.060),'Dark')
 for i in range(2):H('shell_side','Real transformer cable pipe travels wall',(x+side*.3,y-.87+i*.155,1.48),(x+side*.19,y-.87+i*.155,3.5),.103,.113)
for x,z,w in [(-8.65,.78,2.36),(-8.91,1.23,1.57),(6.63,.60,1.40)]:
 p=B('shell_front','Localized patched concrete jagged lower wall skin',(x,-9.808,z),(w,.12,.49),'Ribbed',.020)
 for sx in [-1,1]:
  B('shell_front','Replaced folded panel bolt shelf',(x+sx*w*.38,-9.9,z+.13),(.084,.092,.083),'Steel')
for x,z in [(-9.3,4.42),(-6.68,4.51),(7.16,3.94)]:
 for k in (-1,1):H('shell_front','Short unpainted reclaimed galvanized sheet support',(x+k*.36,-9.72,z-0.58),(x+k*.36,-9.54,z),.061,.064)
# Add a third practical but keep roof and dispatch as stronger independent landmarks.
light3=(-.83,-9.65,2.43)
B('shell_front','Canopy caged inspection light mount',(-.83,-9.67,2.524),(.48,.26,.14),'Steel')
B('Lantern_03_EntryCage','Independent dim sheltered curb practical',light3,(.30,.115,.057),'Pale',.007)
for k in (-1,1):
 H('shell_front','Guard edge over pale entry source',(-.83+k*.168,-9.74,2.44),(-.83+k*.168,-9.57,2.44),.021,.027)


# Salvaged lopsided shelter crowds the west service side; active central passage unaffected.
for x in [-9.49,-5.37]:
 B('shell_front','Newer panel graft rests on original slab return',(x,-10.42,1.379),(.24,.43,2.758),'Steel',.029)
 H('shell_front','Work deck diagonal load return to old buttress',(x,-10.43,1.92),(x,-9.85,2.70),.13,.14)
for i in range(5):
 x=-9.43+i*.85
 B('shell_front','Former equipment catwalk concrete plank',(x,-10.15,2.76),(.84,1.27,.18),'Ribbed')
 p=B('shell_front','Welded dark plate reused as deep service awning flap',(x,-10.65,2.65),(.83,.34,.08),'Metal' if i in (0,1,4) else 'Worn')
 p.rotation_euler.x=.050+i*.044
for i in range(7):
 xx=-9.31+i*.60
 if i in (1,4,5):
  p=B('shell_front','Missing-window repair with diagonal overlapping steel plate',(xx,-10.442,2.08),(.54,.26,1.16),'Worn' if i==4 else 'Steel',.022)
  p.rotation_euler.y=.09*(1 if i==4 else -1)
  B('shell_front','Salvage point seams grounded in retrofitted face',(xx,-10.56,1.50),(.67,.17,.087),'Steel')
for i in range(3):
 x=-8.85+i*.19
 pts=[(x,-10.83,2.78),(x-.12,-10.80,2.46),(x-.21,-10.74,2.14),(x-.14,-10.69,1.79),(x+.19,-10.50,1.33)]
 cable('shell_growth','West repaired deck concentrated creeping growth',pts,.023,'Fiber')
 for j in range(1,5):
  p=Vector(pts[j]);a=p+Vector((-.08-.045*((j+i)%3),-.082,-.037));b=p+Vector((.08+.03*((j+i+1)%3),-.079,-.083));c=p+Vector((.008,-.125,-.15-.035*((j+i)%3)))
  put('shell_growth','true leaf surface',part('West roof leave frond',[p,a,b,c],[(0,1,3),(0,3,2)],M['Leaf'],width=0))

# Export only the grouped scene; classification by role is stable across files.
res={}
for label,obs in groups.items():
 # Keep detachable geometry in separate meshes and cap each chunk below 17k.
 chunks=[]; now=[]; nt=0
 for ob in obs:
  tt=triangle_count([ob])
  if now and nt+tt>11500: chunks.append(now);now=[];nt=0
  now.append(ob);nt+=tt
 if now:chunks.append(now)
 for i,items in enumerate(chunks):
  o=merge_role(items,label if len(chunks)==1 else label+'_'+str(i+1));clean(o);res[o.name]=o
for key in ('shell','interior'):
 subset=[o for n,o in res.items() if (n.startswith('shell_') or n.startswith(('Lantern_01','Lantern_03')))==(key=='shell')]
 bpy.ops.object.select_all(action='DESELECT')
 for o in subset:o.select_set(True)
 bpy.context.view_layer.objects.active=subset[0]
 bpy.ops.export_scene.fbx(filepath=str(out/('capitol_beacon_'+key+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',path_mode='RELATIVE',embed_textures=False,add_leaf_bones=False)
roles={n:triangle_count([o]) for n,o in res.items()}
assert all(0<t<17000 for t in roles.values()),roles
routes={
 "Main_room":[[0,-11.44,.0],[0,-9.35,.025],[0,-6,.025],[0,-4,.025],[0,1.78,.025],[0,5.84,.025]],
 "Left_bay":[[0,-4,.025],[-4.56,-4,.025],[-6.48,-4,.025],[-6.48,2.4,.025],[-6.48,6.0,.025],[-1.66,6.05,.025],[-1.13,5.72,.025],[0,5.74,.025]],
 "Right_bay":[[0,-4,.025],[4.56,-4,.025],[6.48,-4,.025],[6.48,2.4,.025],[6.48,6.0,.025],[1.66,6.05,.025],[1.13,5.72,.025],[0,5.74,.025]],
 "Dispatch_Dais":[[0,5.86,.025],[0,6.16,.025],[0,7.56,.665],[0,8.47,.665],[2.55,8.47,.665],[4.45,8.47,.025],[5.73,7.05,.025],[5.73,5.99,.025],[1.65,5.99,.025],[1.13,5.73,.025],[0,5.86,.025]]}
manifest={'units':'meters','unit_scale':1,'axis_up':'Z','plot_m':[24,24],'floor_count':1,'origin':[0,0,0],'triangles_by_object':roles,'doors':[{'id':'Canopy_Entry','x':0,'y':-9.55,'z':.025,'clear_width':2.54,'clear_height':2.48},{'id':'Left_Bay','xyz':[-3.36,-4,.025],'clear_height':2.45},{'id':'Right_Bay','xyz':[3.36,-4,.025],'clear_height':2.45},{'id':'Rain_Court','xyz':[0,1.24,.025],'clear_height':2.48},{'id':'West_Rear','xyz':[-6.48,1.24,.025],'clear_height':2.48},{'id':'East_Rear','xyz':[6.48,1.24,.025],'clear_height':2.48}], 'short_stairs':[{'id':'Dispatch_Stair','start':[0,6.17,.025],'finish':[0,7.54,.665],'riser_m':.16,'run_m':.29,'width_m':1.72},{'id':'East_Return','start':[4.06,8.49,.025],'finish':[2.7,8.49,.665],'riser_m':.16,'run_m':.29,'width_m':1.77},{'id':'West_Return','start':[-4.06,8.49,.025],'finish':[-2.7,8.49,.665],'riser_m':.16,'run_m':.29,'width_m':1.77}],'chest_slots':[{'id':'Service_Bay_Salvage','xyz':[-7.54,7.89,.025],'footprint_clear_m':[1.25,1.18]},{'id':'Dispatch_Dais_Kit','xyz':[-1.89,8.94,.665],'footprint_clear_m':[1.22,.91]}],'lights':[{'mesh':'Lantern_01_RouterFace','material':'glow_a','rgb_linear':[.86,.78,.44],'xyz':lightPos},{'mesh':'Lantern_02_DispatchDais','material':'glow_a','rgb_linear':[.86,.78,.44],'xyz':light2},{'mesh':'Lantern_03_EntryCage','material':'glow_a','rgb_linear':[.86,.78,.44],'xyz':light3}],'walking_paths':routes}
(out/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
# Studio renders made from the exact saved export objects plus non-exported scene lights/ground.
cam=bpy.data.cameras.new('Review');co=bpy.data.objects.new('Review',cam);s.collection.objects.link(co);s.camera=co
world=bpy.data.worlds.new('Overcast cool-green physically anchored daylight');s.world=world;world.use_nodes=True
bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.28,.36,.325,1);bg.inputs[1].default_value=.32
s.view_settings.view_transform='AgX';s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=16;s.cycles.use_denoising=True
s.render.resolution_x=1060;s.render.resolution_y=720;s.render.resolution_percentage=100
def area(n,p,q,e,sz,col):
 ld=bpy.data.lights.new(n,'AREA');ld.energy=e;ld.size=sz;ld.color=col
 o=bpy.data.objects.new(n,ld);s.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(q)-o.location).to_track_quat('-Z','Y').to_euler()
area('Overcast exterior soft roof light',(4,-15,18),(0,0,3),7600,18,(.90,.98,.92))
area('Soft sky above genuine roof opening',(0,4.6,6.75),(0,2,0),260,5,(.80,.92,.88))
area('Sky emission entering through genuine paired roof slit above entry',(-.17,-4.49,3.71),(0,-2,.35),368,.83,(.85,.94,.89))
area('Sky through reclaimed service opening',(-6.9,-4.47,3.72),(-7,-2,.2),420,.84,(.87,.94,.90))
area('Sheltered warm entry lens actual throw',(-.83,-9.60,2.40),(0,-8.85,.54),27,.28,(1,.91,.68))
area('Preview actual pale-yellow dispatch lamp throw',(0,9.30,2.56),(0,7.2,.2),53,.51,(1,.88,.64))
ground=B('review_only','External preview asphalt ground outside limits',(0,0,-.251),(160,160,.04),'Road',0);paint_uv(ground,3.15)
for node in M['Road'].node_tree.nodes:
 if node.type=='NORMAL_MAP':node.inputs['Strength'].default_value=.30
def view(n,p,q,l):
 co.location=p;co.rotation_euler=(Vector(q)-co.location).to_track_quat('-Z','Y').to_euler();cam.lens=l;s.render.filepath=str(out/n)
 bpy.ops.render.render(write_still=True)
view('preview_01_from_curb.png',(-12.6,-23.5,1.65),(0,-2,4.2),33)
view('preview_02_sectional_roof_and_beacon.png',(30,-27.5,18),(0,0,3.2),43)
view('preview_03_threshold_to_court.png',(0,-8.9,1.63),(0,4.9,1.59),22)
view('preview_04_dais_ascent_and_return.png',(1.91,4.91,1.67),(.2,8.69,1.39),21)
view('preview_05_west_service_branch.png',(-7.9,-8.49,1.66),(-5.05,-.7,1.94),23)
print('CAPITOL_59',roles,flush=True)
