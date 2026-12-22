import bmesh
import math,random,json,hashlib,shutil
from pathlib import Path
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
out=D/'stage_r1'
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

for ch in ('albedo','normal_gl','roughness'):
 shutil.copyfile(D/f'donor_lamp_{ch}.png',out/f'lamp_{ch}.png')
matspec['Lamp']=('','',1.0,.45)
tex['Lamp']={k:out/('lamp_'+k+'.png') for k in ('albedo','normal_gl','roughness')}
def mounted_box(gr,name,p,d,m,be=.008,seg=2):
 ob=dimbox(name,p,d,m,rad=be,seg=seg);gr.append(ob);return ob
def static_mesh(name,v,f,material):
 m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update()
 o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o)
 o.data.materials.append(material);paint_uv(o,.63)
 return o
def visor(x,y,z,r,span,width,mt,damaged=False):
 vv=[];fs=[];N=19
 for j in range(N):
  a=(-1.35+2.70*j/(N-1));c=math.cos(a);ss=math.sin(a)
  dep=span*(1-.21*abs(ss)**1.9)
  if damaged:dep*=1-.49*max(0,ss)*(.89+.11*math.sin(j*3))
  for zz,face in ((r,.0),(r+.013,.0),(r+.012,dep),(r,dep)):
   vv.append((x+ss*zz,y-face,z+c*zz+.005*face))
 for j in range(N-1):
  for u in range(4):
   a=4*j+u;b=4*j+(u+1)%4;fs.append((a,b,b+4,a+4))
 fs.extend(((0,3,2,1),(4*(N-1),4*(N-1)+1,4*(N-1)+2,4*(N-1)+3)))
 return static_mesh('Bent protective shades over dead optics',vv,fs,mt)
def ring(name,x,y,z,outer,inner,deep,mt):
 n=32;vs=[];fs=[]
 for j in range(n):
  a=j*2*math.pi/n;C=math.cos(a);S=math.sin(a)
  for r,dep in ((outer,0),(outer,deep),(inner,deep),(inner,0)):
   vs.append((x+r*C,y-dep,z+r*S))
 for i in range(n):
  for k in range(4):
   a=i*4+k;b=i*4+(k+1)%4;c=((i+1)%n)*4+(k+1)%4;d=((i+1)%n)*4+k
   fs.append((a,b,c,d))
 return static_mesh(name,vs,fs,mt)
def cable(g,a,b,c,d,r,mt):
 vs=[];faces=[]
 for i in range(20):
  t=i/19;s=1-t;p=Vector(a)*s**3+Vector(b)*3*t*s*s+Vector(c)*3*t*t*s+Vector(d)*t**3
  for j in range(6):ang=j*math.pi/3;vs.append(p+Vector((r*math.cos(ang),r*math.sin(ang),0)))
 for i in range(19):
  for j in range(6):
   a=i*6+j;b=i*6+(j+1)%6;faces.append((a,b,b+6,a+6))
 g.append(static_mesh('Slack sheathed abandoned cable with no connection diagram',vs,faces,mt))
records=[]
for variant in (0,1):
 s=bpy_init();body=[];cap=[];fixed=[]
 metal=pbr('Rust in old cast flaking surfaces','Steel',.34,.29)
 pale=pbr('Primer and oxidized box enamel','Masonry',.02,.14)
 steel=pbr('Atlas preserved localized lamp glass frame','Lamp',.40,.86)
 deadpane=darkmat('Dead hazed window glass no output',(.058,.069,.059),.34)
 rubber=darkmat('Wet old nonconductive cable finish',(.038,.042,.030),.75)
 deep=darkmat('Unlit very dark internal case',(.018,.024,.015),.92)
 if not variant:
  bpy.ops.import_scene.fbx(filepath=str(D/'donor_street_lamp.fbx'))
  o=next(ob for ob in s.objects if ob.type=='MESH');transformed(o,lambda v:(v.x+.037*v.z**1.18,v.y-.012*v.z*v.z,max(0,v.z)))
  bm=bmesh.new();bm.from_mesh(o.data)
  for f in bm.faces:
   q=f.calc_center_median()
   if f.material_index==1 and q.y<-.15 and q.z>2.98:f.tag=True
  bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.tag],context='FACES')
  bm.to_mesh(o.data);bm.free()
  o.data.materials.clear()
  for mt in (steel,deadpane,deep):o.data.materials.append(mt)
  mod=o.modifiers.new('Lattice curvature preserving decimation','DECIMATE');mod.ratio=.74
  bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.modifier_apply(modifier=mod.name)
  body.append(o)
  for z in (.68,.79):
   fixed.append(cyl('Old short sleeved pole repair',(0.021,-.008,z),.073,.036,metal,n=24,be=.004))
  mounted_box(fixed,'Seated old bent external mount',(.11,-.069,.61),(.083,.061,.29),metal,.012)
  for z in (.50,.705):fixed+=bolts([(.146,-.11,z)],deep,'Repair housing screws',(0,1,0))
  cable(fixed,(.09,-.08,.50),(.16,-.15,.33),(.03,-.103,.30),(.047,-.07,.25),.012,rubber)
  fixed.append(static_mesh('Remaining dark shard on front frame',[(.235,-.228,3.33),(.268,-.222,3.41),(.297,-.219,3.39),(.305,-.218,3.26),(.248,-.229,3.25)],[(0,1,2,3,4)],deadpane))
  mounted_box(fixed,'Foot of split mount patch',(.018,0,.042),(.17,.16,.074),pale,.013)
  for o in body+fixed:clean(o)
  a=merge_role(body,'Dead cast iron street lantern retained original atlas');b=merge_role(fixed,'Historic field repair and glass remnant')
  geomqa(b)
 else:
  mounted_box(body,'Embedded old road foot plate',(0,.10,.047),(.49,.42,.093),metal,.022,3)
  body.append(cyl('Bent old signal mast lowest recovery sleeve',(0,.10,.29),.102,.48,metal,n=26,be=.009))
  body.append(beam('Squared lower housing support',(0,.12,.48),(.014,.12,2.42),.142,.127,metal,.018))
  body.append(beam('Paint-peeled upper mast',(.014,.12,2.42),(.138,.10,3.31),.133,.120,metal,.017))
  for x in (-.177,.18):
   for y in (-.046,.246):body+=bolts([(x,y,.108)],metal,'Base plate saved mounting nut',(0,0,1))
  for z in (.60,.71,.82):
   mounted_box(body,'Old sleeve bolts front',(.038,-.011,z),(.068,.018,.061),deep,.006)
  mounted_box(body,'Weathered empty support side junction',(0,.026,.92),(.167,.077,.294),pale,.015)
  cable(body,(-.045,.012,2.81),(-.43,-.003,2.28),(.151,.11,2.15),(.103,.11,2.61),.0125,rubber)
  cx=.19
  mounted_box(cap,'Tall dead three-module signal backing case',(cx,-.068,2.76),(.382,.241,1.00),pale,.051,4)
  mounted_box(cap,'Old asymmetric bent mounting plate',(.10,.028,3.08),(.313,.128,.180),metal,.014)
  mounted_box(cap,'Lower actual post clamp',(.056,.031,2.42),(.325,.139,.148),metal,.012)
  for j,z in enumerate((2.45,2.76,3.07)):
   mounted_box(cap,'Inset dark dead module panel',(cx,-.205,z),(.302,.041,.292),deep,.022,3)
   cap.append(ring('Dull sealed lens trim around dark well',cx,-.232,z,.121,.096,.047,metal))
   cap.append(visor(cx,-.250,z,.118,.168-j*.013,.15,metal,j==1))
   if j!=1:
    cap.append(cyl('Dead dark glass disk',(cx,-.248,z),.091,.028,deadpane,axis=(0,1,0),n=32,be=.006))
    for k in range(11):
     off=(k-5)*.012
     span=math.sqrt(max(.001,.079**2-off*off))*2
     cap.append(dimbox('Dead optic refractor ribs',(cx+off,-.264,z),(.004,.004,span),deadpane,rad=.001,seg=1))
   else: 
    cap.append(static_mesh('Cracked inset dark glass edge',[(cx-.09,-.267,z-.017),(cx-.073,-.269,z-.065),(cx-.029,-.269,z-.09),(cx+.064,-.265,z-.061),(cx+.077,-.262,z-.045),(cx+.022,-.265,z-.059),(cx-.045,-.267,z-.042)],[(0,1,2,3,4,5,6)],deadpane))
   for x in (cx-.129,cx+.129):
    cap+=bolts([(x,-.234,z+.105)],metal,'Old module screws',(0,1,0))
  for z in (2.40,3.17):
   for x in (.075,.21):cap+=bolts([(x,-.19,z)],metal,'Housing bracket bolts',(0,1,0))
  for o in body+cap:clean(o)
  a=merge_role(body,'Static bent mast and ruined mounting foot');b=merge_role(cap,'Three unpowered solid optic modules and broken hoods')
  for o in (a,b):geomqa(o)
 models=[a,b];tag=('A_dead_archival_iron_street_lamp','B_dead_patchwork_three_stack_traffic_signal')[variant]
 for o in bpy.context.selected_objects:o.select_set(False)
 for o in models:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(tag+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_up='Z',axis_forward='-Y',path_mode='RELATIVE',bake_anim=False)
 vs=[o.matrix_world@v.co for o in models for v in o.data.vertices];limits=[[round(min(v[j] for v in vs),4) for j in range(3)],[round(max(v[j] for v in vs),4) for j in range(3)]]
 inf=dict(tag=tag,triangles=[triangle_count([o]) for o in models],bounds=limits,emissive=[],state='permanently unlit');records.append(inf);print('STREETLIGHT44',inf,flush=True)
 dimbox('Preview only old street hardstand',(0,0,-.102),(4000,4000,.2),pbr('Damp preview slate','Masonry',0,.26),rad=0)
 view=set_camera(s);s.render.resolution_percentage=76
 for oo in s.objects:
  if oo.type=='LIGHT':
   ll=oo.location;ll.z+=.43;oo.rotation_euler=(Vector((.11,0,2.55))-ll).to_track_quat('-Z','Y').to_euler()
 if not variant:
  view('preview_A_street_lantern',(3.62,-5.75,3.38),(0,0,1.92),53)
  view('preview_A_dead_glass_and_anchor',(1.43,-1.77,3.67),(.11,-.075,3.47),61)
 else:
  view('preview_B_dead_signal_assembly',(3.07,-5.24,3.24),(.08,0,1.68),51)
  view('preview_B_dark_lens_close',(1.06,-1.44,3.18),(.19,-.22,2.76),61)
 (out/'manifest.json').write_text(json.dumps(records,indent=2))
