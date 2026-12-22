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

for name,prefix in [('Bin','bin'),('RustBin','bin_rust')]:
 matspec[name]=('','',.8,.28);tex[name]={}
 for ch in ('albedo','normal_gl','roughness'):
  p=out/(prefix+'_'+ch+'.png');shutil.copyfile(D/('donor_'+prefix+'_'+ch+'.png'),p);tex[name][ch]=p
def addbox(obs,name,p,d,mt,r=.010,sg=2,ang=0):
 o=dimbox(name,p,d,mt,rad=r,seg=sg,ang=ang);obs.append(o);return o
def bag(name,p,sv,phase,m, tie):
 rng=random.Random(phase);n=38;vv=[];faces=[]
 for ring,(f,z) in enumerate(((.59,0),(.9,.11),(.98,.32),(.89,.57),(.67,.73),(.33,.83),(.15,.91),(.07,1.0))):
  for k in range(n):
   t=k*2*math.pi/n+ring*.077
   r=f*(1+.105*math.sin(t*7+phase+2*z)+.056*math.cos(t*13-z*6)+.108*(1-f)*math.sin(t*15-2*z))
   vv.append((sv[0]*math.cos(t)*r*.50+.062*z+.027*z*math.sin(4.7*z+phase),sv[1]*math.sin(t)*r*.5-.025*z*z,sv[2]*(z+rng.uniform(-.018,.022))))
 faces.append(tuple(reversed(range(n))))
 for j in range(7):
  for i in range(n):
   a=j*n+i;b=j*n+(i+1)%n;faces.append((a,b,b+n,a+n))
 faces.append(tuple(range(7*n,8*n)))
 me=bpy.data.meshes.new(name);me.from_pydata(vv,[],faces);me.update()
 o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.location=p; o.data.materials.append(m)
 for f in me.polygons:f.use_smooth=True
 paint_uv(o,.4)
 t=dimbox('Worn subdued bag closure',(p[0]+.062+.027*math.sin(4.7+phase),p[1]-.025,p[2]+sv[2]*.961),(.044,.038,.028),tie,rad=.005,seg=2,ang=.08*phase)
 return [o,t]
def wallplate(obs,name,vs,fs,mt,rad=.009):
 o=part(name,vs,fs,mt,width=rad);obs.append(o);return o
def roll_wheel(g,x,y,z,mt,tire):
 g.extend([cyl('Weathered cast rubber wheel',(x,y,z),.107,.078,tire,axis=(1,0,0),n=24,be=.010),
           cyl('Wheel hub ring',(x+math.copysign(.05,x),y,z),.051,.035,mt,axis=(1,0,0),n=17,be=.005)])
 addbox(g,'Secured load-bearing caster bracket',(x,y,z+.092),(.110,.154,.118),mt,.012,2)
 addbox(g,'Torn shim and axle plate',(x,y,z+.148),(.175,.184,.029),mt,.008,2)
records=[]
for variant in (0,1):
 s=bpy_init()
 oxide=pbr('Dented weathered dark fleet steel','Steel',.26,.29)
 green=pbr('Dark stained unmarked utility enamel','Masonry',.08,.20)
 worn=pbr('Retained original fluted galvanized steel','Bin',.44,.75)
 rust=pbr('Retained original oxidized can','RustBin',.33,.65)
 rubber=darkmat('Dull torn PET and rubber',(.036,.041,.029),.90)
 nylon=darkmat('Wrinkled damp waste plastic',(.027,.031,.022),.49)
 dark=darkmat('Unpowered sooted insert and base backing',(.021,.027,.017),.87)
 tape=darkmat('Wet frayed web strip',(.151,.140,.104),.80)
 body=[];gear=[];extra=[]
 if not variant:
  # 1.62 m wide old road-side bin. Real interior with backed floor and no faux cavity.
  addbox(body,'Decommissioned actual tray floor',(0,0,.235),(1.51,.918,.105),oxide,.015,2)
  for k in (-1,1):
   addbox(body,'Dented long side receiver',(0,k*.470,.589),(1.604,.057,.723),green,.018,3)
   addbox(body,'Tapered reinforced bumper lip',(0,k*.482,.940),(1.623,.104,.086),oxide,.013,3)
  for k in (-1,1):
   addbox(body,'Real separate end wall',(k*.775,0,.596),(.064,.915,.735),green,.015,3)
   addbox(body,'Heavy real curled rim liner',(k*.769,0,.94),(.081,.887,.092),oxide,.012)
   addbox(body,'Damaged load stop corner',(k*.792,0,.346),(.131,.64,.121),oxide,.017)
   for y in (-.281,.281):
    roll_wheel(gear,k*.614,y,.111,oxide,rubber)
    addbox(body,'Full-height thick corner joint and seat',(k*.785,y,.501),(.067,.09,.422),oxide,.012)
  for x in (-.548,-.206,.205,.548):
   y=-.505;z=.58
   addbox(body,'Bent external reinforcement rib',(x,y,z),(.062,.055,.623),green,.013)
   for zz in (.351,.821):
    gear+=bolts([(x,-.539,zz)],oxide,'Worn rib retaining spot',(0,1,0))
  addbox(body,'Kinked old front scrape bar',(0,-.511,.385),(1.452,.072,.058),oxide,.014)
  addbox(body,'Internal dent lower area',(0,-.438,.44),(1.26,.045,.28),green,.016)
  for i in range(9):
   x=-.64+i*.156;y=.11+math.sin(i*.55)*.026
   addbox(body,'Internal dark rib welded to floor',(x,y,.298),(.096,.602,.021),dark,.006,1)
  # Left cover opens onto rear hinge. Right cover torn, mostly removed; no hovering shards.
  lid=[]
  addbox(lid,'Scuffed hollow formed lid left',(-.395,0,.992),(.786,.929,.054),dark,.019,3)
  for n in range(8):
   x=-.727+n*.095
   addbox(lid,'Molded raised lid web', (x,-.078,1.025),(.051,.615,.038),rubber,.013,2)
  for x in (-.72,-.12):
   gear.append(cyl('Mounted hinge barrel',(x,.470,.986),.029,.144,oxide,axis=(1,0,0),n=24,be=.003))
   addbox(body,'Cast fixed bottom hinge mounting plate',(x,.490,.928),(.125,.069,.064),oxide,.010)
   addbox(lid,'Moveable open hinge plate',(x,.438,1.010),(.132,.09,.042),oxide,.009)
  bpy.context.view_layer.update()
  H=Matrix.Translation(Vector((0,.48,.988)))@Matrix.Rotation(math.radians(-58),4,'X')@Matrix.Translation(Vector((0,-.48,-.988)))
  for o in lid:o.matrix_world=H@o.matrix_world
  gear+=lid
  vv=[(.017,.479,.983),(.795,.479,1.00),(.79,.22,.94),(.57,.17,.957),(.50,.22,.964),(.28,.15,.944),(.27,.25,.952),(.02,.23,.958)]
  wallplate(gear,'Broken attached lid fraction',vv,[(0,1,2,3,4,5,6,7)],dark,.006)
  for x in (.114,.692): gear.append(cyl('Remaining broken cover hinge',(x,.477,.989),.026,.113,oxide,axis=(1,0,0),n=22,be=.003))
  extra+=bag('Old bin liner slumped against rear',(.42,.24,.33),(.48,.50,.51),48,nylon,tape)
  extra+=bag('Lesser folded trash bag',(-.64,.29,.31),(.25,.35,.32),49,nylon,tape)
  extra+=bag('Wet tied bag against exterior',(1.034,-.11,.001),(.49,.365,.44),31,nylon,tape)
  addbox(extra,'Nearest folded corrugated debris',(1.08,-.34,.024),(.31,.24,.018),tape,.006,2,ang=.32)
  for o in body+gear+extra:clean(o)
  models=[merge_role(body,'Static grounded open steel dumpster shell'),merge_role(gear,'Retained cover parts and wheels'),merge_role(extra,'Static inert salvage bags and scraps')]
  for o in models:geomqa(o)
 else:
  bpy.ops.import_scene.fbx(filepath=str(D/'donor_trash_can.fbx'))
  for o in [o for o in bpy.context.scene.objects if o.type=='MESH']:
   key='rust' in o.name;lid='lid' in o.name
   tx=-.12 if key else .02;dy=.11 if key else -.10
   def f(v):
    return (v.x+tx+.028*math.sin(v.z*6)*(1 if key else -1),v.y+dy+.018*v.z,v.z)
   transformed(o,f)
   o.data.materials.clear();o.data.materials.append(rust if key else worn)
   (gear if lid else body).append(o)
  extra+=bag('Collapsing food waste bag',(.557,.06,.030),(.30,.35,.40),53,nylon,tape)
  extra+=bag('Deformed tied curb bag',(-.36,-.30,.001),(.31,.33,.44),43,nylon,tape)
  extra+=bag('Smaller concentrated discarded bag',(1.03,.11,0),(.33,.34,.27),61,nylon,tape)
  for i in range(8):
   x=-.204+i*.040;y=-.42+.09*math.cos(i*.58)
   addbox(extra,'Plausible fanned scraps below bins',(x,y,.012),(.065,.079,.018),tape if i%2 else dark,.004,1,ang=i*.34)
  for o in body+gear+extra:clean(o)
  models=[merge_role(body,'Original CC0 weathered two metal bin outlines'),merge_role(gear,'Separated fixed tilted original lids'),merge_role(extra,'Wet scavenged waste and discarded paper')]
  geomqa(models[-1])
 tag=('A_half_open_sector_dumpster','B_fluted_bin_pair') [variant]
 for o in bpy.context.selected_objects:o.select_set(False)
 for o in models:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(tag+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_up='Z',axis_forward='-Y',path_mode='RELATIVE',bake_anim=False)
 vs=[o.matrix_world@v.co for o in models for v in o.data.vertices];limits=[[round(min(v[j] for v in vs),4) for j in range(3)],[round(max(v[j] for v in vs),4) for j in range(3)]]
 inf=dict(tag=tag,triangles=[triangle_count([o]) for o in models],bounds=limits);records.append(inf);print('WASTE45',inf,flush=True)
 dimbox('Preview only old wet service hardstand',(0,0,-.105),(4000,4000,.20),pbr('Damp preview base','Masonry',0,.24),rad=0)
 view=set_camera(s);s.render.resolution_percentage=76
 if not variant:
  view('preview_A_half_open_dumpster',(2.65,-3.04,2.19),(.14,0,.68),49)
  view('preview_A_lid_and_actual_tray',(.78,-1.48,1.96),(.03,.095,.75),61)
 else:
  view('preview_B_pair_and_waste',(2.00,-2.38,1.46),(0,.0,.425),46)
  view('preview_B_worn_bins_and_lids',(-1.50,-1.28,1.01),(-.03,.04,.42),55)
 (out/'manifest.json').write_text(json.dumps(records,indent=2))
