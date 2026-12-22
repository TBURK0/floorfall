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

inp=D/'official_inputs'
for name,files in {'Hoist':('overhead_crane_diff_2k.jpg','overhead_crane_nor_gl_2k.exr','overhead_crane_rough_2k.exr'),'Trim':('overhead_crane_trim_diff_2k.png','overhead_crane_trim_nor_gl_2k.png','overhead_crane_trim_rough_2k.png'),'Cargo':('container_albedo.png','container_normal_gl.png','container_roughness.png')}.items():
 matspec[name]=('', '', 1.9,.42)
 tex[name]={}
 for ch,f in zip(('albedo','normal_gl','roughness'),files):
  src=(inp if name=='Cargo' else inp/'textures')/f
  dest=out/(name.lower()+'_'+ch+src.suffix)
  if src!=dest and not dest.exists():shutil.copyfile(src,dest)
  tex[name][ch]=dest
def desaturate_cargo():
 import numpy as np
 ch='albedo';p=tex['Cargo'][ch]
 im=bpy.data.images.load(str(p),check_existing=False)
 raw=np.empty(len(im.pixels),dtype=np.float32);im.pixels.foreach_get(raw)
 rgba=raw.reshape(-1,4);rgb=rgba[:,:3]
 l=rgb@np.array((.2126,.7152,.0722),dtype=np.float32)
 rgb[:]=(.32*rgb+.68*l[:,None])*np.array((.71,.74,.70),dtype=np.float32)
 im.pixels.foreach_set(raw);im.filepath_raw=str(p);im.file_format='PNG';im.save()
 bpy.data.images.remove(im)
desaturate_cargo()

def create_mats():
 m={k:pbr(k,k,{'Wood':0,'Masonry':0}.get(k,.42),.66) for k in ('Wood','Steel','Masonry','Hoist','Trim','Cargo')}
 m['Dark']=darkmat('Dry contact black',(.036,.039,.034),.85)
 m['Glyph']=darkmat('Unlit dingy bone paint',(.28,.26,.18),.91)
 return m
def scene_base():
 s=bpy_init(); return s,create_mats()
def export(tag,meshes):
 for o in meshes:clean(o)
 count=triangle_count(meshes); print('PER_ROLE',[(o.name,triangle_count([o])) for o in meshes],flush=True); assert 5000<=count<30000,(tag,count)
 b=surface_stats(meshes)
 bpy.ops.object.select_all(action='DESELECT')
 for o in meshes:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(tag+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',apply_unit_scale=True,path_mode='RELATIVE')
 return dict(triangles=count,bounds=b)
def studio(s,m):
 v=set_camera(s);s.render.resolution_x=790;s.render.resolution_y=653
 s.cycles.samples=16
 dimbox('Preview retained wet floor',(0,0,-.13),(170,170,.22),m['Masonry'],0)
 for o in list(s.objects):
  if o.type=='LIGHT':
   fac=1.6;o.location*=fac;o.data.energy*=fac**2;o.data.size*=fac
 return v
receipts={}
s,m=scene_base()
bpy.ops.import_scene.fbx(filepath=str(inp/'overhead_crane_2k.fbx'))
all_d=[o for o in s.objects if o.type=='MESH']
o=next(a for a in all_d if a.name=='overhead_crane_winch')
for a in all_d:
 if a!=o:bpy.data.objects.remove(a,do_unlink=True)
transformed(o,lambda v: Vector((v.x,v.y,v.z+5.15)))
for i,x in enumerate(o.data.materials):o.data.materials[i]=m['Trim' if 'trim' in x.name else 'Hoist']
bpy.ops.object.select_all(action='DESELECT'); o.select_set(True);bpy.context.view_layer.objects.active=o
dec=o.modifiers.new('Retopology budget preserves donor UV basis','DECIMATE');dec.ratio=.45
bpy.ops.object.convert(target='MESH');uv_stable(o);o.name='A_Original_CC0_Trolley_Winch_and_Hook'
g=[]
for x in (-2.65,2.65):
 for y in (-.9,.9):
  g.append(dimbox('Cast feet with splice shoe',(x,y,.07),(.64,.57,.14),m['Masonry'],.018))
  g.append(dimbox('Box column inside salvage bent',(x,y,2.45),(.26,.24,4.78),m['Steel'],.019))
  for z in (1.15,3.65,4.43):
   g.append(dimbox('Repair plate visible above structure',(x,y-.13,z),(.37,.032,.25),m['Cargo'],.009))
   for dx in (-.126,.126):
    for dz in (-.075,.075):g.append(cyl('Splice bolt',(x+dx,y-.15,z+dz),.019,.021,m['Hoist'],(0,1,0),8,0))
 for y in (-.9,.9):
  g.append(beam('Late service knee brace',(x,y,3.74),(x*.78,y,5.0),.13,.14,m['Steel']))
for y in (-.9,.9):
 g.append(dimbox('Oxidized beam web',(0,y,5.02),(5.7,.12,.41),m['Steel'],.008))
 for z in (4.81,5.23):g.append(dimbox('Rolled beam flange',(0,y,z),(5.7,.34,.068),m['Trim'],.007))
 for i in range(5):
  x=-2.38+i*1.19;g.append(dimbox('Grafted web stiffener',(x,y-.078,5.03),(.077,.068,.35),m['Steel'],.004))
for x in (-2.66,2.66):
 g.append(dimbox('Transverse bearing under donor trolley',(x,0,4.97),(.37,2.12,.23),m['Steel'],.022))
g.append(dimbox('Stationary cradle transverse seat',(0,0,5.0),(.28,1.8,.24),m['Steel'],.012))
massy=merge_role(g,'A_Grounded_Portal_and_Repair_Splices')
tag='A_decommissioned_salvage_winch'
receipts[tag]=export(tag,[o,massy])
v=studio(s,m)
v('preview_A_portal_in_yard.png',(7.8,-8.2,4.1),(0,0,2.65),42)
v('preview_A_trolley_and_hanging_hook.png',(3.9,-6.2,2.3),(0,0,3.25),47)
s,m=scene_base();g=[];doors=[]
X=1.22;Y=3.025;H=2.58
for x in (-X,X):
 for y in (-Y,Y):
  for z in (.12,2.53):
   g.append(dimbox('Cast freight corner shoe',(x,y,z),(.19,.24,.21),m['Steel'],.017))
  g.append(dimbox('Reinforced vertical freight corner',(x,y,1.34),(.12,.15,2.34),m['Cargo'],.018))
 for z in (.18,2.50):g.append(dimbox('Long freight perimeter channel',(x,0,z),(.16,6.11,.15),m['Cargo'],.008))
for x in (-1.06,1.06):
 g.append(dimbox('Lower forklift isolation rail',(x,0,.095),(.19,5.93,.17),m['Steel'],.012))
for y in (-3.03,3.03):
 for z in (.18,2.50):g.append(dimbox('Rear sill and header',(0,y,z),(2.38,.19,.165),m['Cargo'],.008))
for k in range(13):
 y=-2.77+k*.464
 g.append(dimbox('Freight floor plank with worn edge',(0,y,.237),(2.31,.451,.095),m['Wood'],.006,1))
for x in (-X,X):
 for k in range(26):
  y=-2.865+.226*k
  dent=(0.058*math.exp(-((y-1.31)**2)/.23)) if x>0 else -.04*math.exp(-((y+.45)**2)/.13)
  g.append(dimbox('Pressed cargo rib crest',(x+dent*.52,y,1.34),(.052,.098,2.24),m['Cargo'],.012,2))
  g.append(dimbox('Continuous web between corrugations',(x*.974+dent*.50,y+.11,1.34),(.044,.149,2.24),m['Cargo'],.006,1))
for k in range(21):
 y=-2.88+k*.282
 g.append(dimbox('Press-formed roof panel and rain gutter',(0,y,2.55),(2.38,.289,.066+(k%3)*.007),m['Cargo'],.009,1))
for j in range(13):
 x=-1.08+j*.18; g.append(dimbox('Rear stamped panel',(x,2.997,1.33),(.201,.075 if j%2 else .103,2.22),m['Cargo'],.006,1))
for k in range(4):
 d=-1 if k%2 else 1
 g.append(dimbox('Bolted improvised west wall splice',(-X-.032,1.16+d*.15,1.15+(k//2)*.27),(.038,.41,.32),m['Steel'],.008,1))
 for dy in (-.16,.16):
  for dz in (-.115,.115):g.append(cyl('Splice slotted bolt',(-X-.055,1.16+d*.15+dy,1.15+(k//2)*.27+dz),.013,.016,m['Trim'],(1,0,0),8,.002))
for side,angle in [(-1,-.89),(1,.049)]:
 # Hinged off the original rear corners. Left door rotates out leaving a real half opening.
 h=Vector((side*1.17,-3.075,0));heading=Matrix.Rotation(angle,3,'Z')
 # panel local +x uses inward direction on left; right panel uses local -x
 def pos(u,y,z):return h+heading@Vector((-side*u,y,z))
 def db(name,u,y,z,d,mt,be=.008,sg=2):
  doors.append(dimbox(name,pos(u,y,z),d,mt,be,sg,angle))
 for u in (.05,1.10):db('Formed door edge frame',u,0,1.34,(.108,.092,2.24),m['Steel'])
 for z in (.253,2.43):db('Formed door top/bottom',.575,0,z,(1.15,.09,.101),m['Cargo'])
 for j in range(7):db('Press-formed cargo door face',.117+j*.15,0,1.34,(.17,.055+.019*(j%2),2.126),m['Cargo'])
 for u in (.35,.83):
  doors.append(cyl('Dead cargo locking rod',pos(u,-.083,1.35),.021,2.09,m['Steel'],n=16,be=.004))
  for z in (.54,1.29,2.2):db('Rod standoff clamp',u,-.069,z,(.115,.078,.092),m['Trim'])
  db('Battered retaining lever',u+.135,-.119,1.20,(.23,.032,.039),m['Steel'])
 for z in (.47,1.35,2.21):
  doors.append(cyl('Stationary cast hinge knuckle',pos(.018,-.053,z),.033,.148,m['Steel'],n=18))
  db('Heavy cast hinge strap',.14,-.061,z,(.265,.058,.090),m['Steel'])
 for c in range(3):
  u=.72+c*.12
  db('Weathered yard glyph stroke',u,-.048,1.62,(.026,.002,.18),m['Glyph'],0)
  db('Weathered yard glyph cross',u-.031,-.050,1.65+c*.022,(.083,.002,.023),m['Glyph'],0)
b=merge_role(g,'B_Freight_Panel_Shell_and_Original_Interior_Floor')
dr=merge_role(doors,'B_Hinged_Ajar_Leave_and_Locking_Hardware')
tag='B_half_open_damaged_freight_container'
receipts[tag]=export(tag,[b,dr])
v=studio(s,m)
v('preview_B_half_open_freight_box.png',(-5.8,-9.0,3.15),(0,-.56,1.28),43)
v('preview_B_corrugation_and_locks.png',(-2.5,-5.1,1.63),(-.32,-2.25,1.14),42)
(out/'manifest.json').write_text(json.dumps({'unit':'meter','up':'Z','static scenery only':True,'emission':[],'props':receipts},indent=2))
print('EXACT_GEOMETRY',receipts,flush=True)
