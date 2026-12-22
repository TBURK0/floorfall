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
 'Plaster':('mat_water_stained_plaster','water_stained_plaster',3.0,.0),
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
 x,y,z=[d*.5 for d in dim]
 verts=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
 faces=[(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
 ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
 ob.location=center;ob.rotation_euler.z=ang;ob.data.materials.append(mt)
 # Extra UV layout can use local vertices immediately; explicitly rotate/translate if needed.
 paint_uv(ob,1.33)
 if rad:bevel(ob,rad,1)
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








# Ashline Interchange. Two occupied stories linked by a visible long transfer flight and a dry culvert.
import math
rng=random.Random(610177); roll=random.Random(61).random();assert roll<.65
s=bpy_init();M={k:mat(k,k) for k in matspec}
for n,c,r in [('Dark',(.021,.030,.027),.78),('Soot',(.061,.067,.043),.91),('Leaf',(.052,.079,.032),.82),('Paint',(.159,.161,.097),.87),('Flood',(.041,.054,.049),.22),('Pale',(.61,.56,.32),.40)]:
 M[n]=darkmat('glow_a' if n=='Pale' else n,c,r)
bs=M['Pale'].node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=(.92,.83,.48,1);bs.inputs['Emission Strength'].default_value=1.85
ob={};lights=[];doors=[];routes={};steps=[];caps=[]
def store(role,o):ob.setdefault(role,[]).append(o);return o
def B(g,n,p,d,k='Concrete',r=.012):
 assert min(d)>0,(n,d)
 x=dimbox(n,p,d,M[k],r)
 if k in matspec:paint_uv(x,matspec[k][2],(rng.random()*.63,rng.random()*.63))
 return store(g,x)
def F(g,n,x0,x1,y0,y1,z,t=.22,k='Concrete'):
 return B(g,n,((x0+x1)/2,(y0+y1)/2,z-t/2),(x1-x0,y1-y0,t),k)
def W(g,n,axis,pos,a,b,z0,z1,k='Concrete',t=.34):
 return B(g,n,((a+b)/2,pos,(z1+z0)/2) if axis=='X' else (pos,(a+b)/2,(z1+z0)/2), (b-a,t,z1-z0) if axis=='X' else (t,b-a,z1-z0),k)
def H(g,n,p,q,d=.09,t=.09,k='Steel'):
 return store(g,beam(n,p,q,d,t,M[k],.008))
def C(g,n,p,r,d,k='Steel',axis=(0,0,1)):
 o=cyl(n,p,r,d,M[k],axis,n=20,be=.006);paint_uv(o,1.3); return store(g,o)
def opening(g,name,axis,pos,a,b,z,top,opens,k='Concrete',t=.34):
 last=a
 for nm,x0,x1,h in sorted(opens,key=lambda item:item[1]):
  if x0>last:W(g,name,axis,pos,last,x0,z,z+top,k,t)
  W(g,name+' carried lintel',axis,pos,x0,x1,z+h,z+top,'Ribbed',t+.04)
  center=(x0+x1)/2; p=[center,pos,z] if axis=='X' else [pos,center,z];doors.append({'name':nm,'xyz':p,'width':x1-x0,'height':h})
  for e in (x0,x1):
   W(g,'Applied plated jamb return',axis,pos,e-.045,e+.045,z,z+h,'Steel',t+.09)
  last=x1
 if last<b:W(g,name,axis,pos,last,b,z,z+top,k,t)
def lamp(idx,label,p,host='i_props'):
 B(host,'Real attached fixture steel housing',(p[0],p[1],p[2]+.105),(.48,.24,.125),'Steel')
 role='Lantern_%02d_%s'%(idx,label)
 B(role,'Warm pale lens separated for palette changes',p,(.31,.13,.066),'Pale',.006)
 lights.append({'mesh':role,'name':label,'material':'glow_a','xyz':p,'rgb_linear':[.92,.83,.48]})
def cable(g,n,pts,w,k):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.resolution_u=5;cu.bevel_depth=w;cu.bevel_resolution=1
 sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(pts)-1)
 for a,p in zip(sp.bezier_points,pts):a.co=p;a.handle_left_type=a.handle_right_type='AUTO'
 o=bpy.data.objects.new(n,cu);s.collection.objects.link(o);o.data.materials.append(M[k])
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');paint_uv(o,1.23)
 return store(g,o)
# Tight grit apron, a broken roof line, and raised flyover held on actual piers.
F('s_grade','Exterior cast street verge',-35.5,34.9,-22.6,-16,0,.22,'Road')
F('s_grade','West cramped service access apron',-35.5,-30.9,-16,17.1,0,.21,'Road')
F('s_grade','East perimeter feet beside service wrapper',31.0,34.9,-16,17.1,0,.21,'Road')
F('s_grade','Back dirty tram return courtyard',-35.5,34.9,15.9,17.1,0,.21,'Road')
for a,b,c,d in [(-31.30,-10.22,-16,16.05),(-7.12,31.28,-16,16.05),(-10.22,-7.12,-16,4.34),(-10.22,-7.12,11.60,16.05)]:
 F('i_floor_ground','Ground hall apertured around lower service stairs',a,b,c,d,0,.23)
for a,b,c,d in [(-31,-17.2,-13.3,.95),(-17.2,5.0,-13.3,1.64),(8.08,31.2,-13.3,1.64),(5.0,8.08,-13.3,-10.61),(5.0,8.08,-3.455,1.64),(23.33,31.2,1.64,15.85),(-31,23.33,7.71,15.85)]:
 F('i_floor_upper','Upper platforms and accessible transfer over rail end',a,b,c,d,3.84,.24,'Ribbed')
F('i_floor_below','Basement dry slab with side puddle',-28,23,-10.42,14.45,-3.84,.23)
F('i_floor_ground','Continuous measured curb-to-ticket sill',-3.0,3.0,-16.32,-15.63,.010,.080,'Steel')
F('s_track','Rail ballast plinth spans across sheltered station',-35.6,23.30,1.71,7.69,2.862,.38,'Concrete')
for wx in [-30.75,-24,-16,-8.2,.6,9.8,17.5,22.71]:
 for y in (2.52,6.96):
  x=-11.03 if wx==-8.2 and y>5 else wx
  B('s_flyover','Physical metro bridge bearing piers',(x,y,1.27),(.78,1.01,2.54),'Ribbed',.050)
  B('s_flyover','Pilecap spreads across substrate at grade',(x,y,.17),(1.31,1.52,.34),'Concrete',.030)
  H('s_flyover','Salvaged gusset clips beneath section crown',(x,y,1.44),(x+.77,y,2.56),.24,.19)
for x in range(-34,23):
 B('s_track','Metric concrete sleepers along actual restrained rails',(x,4.43,2.959),(.21,2.42,.17),'Ribbed')
for y in (3.715,5.145):
 for z,w in [(3.10,.148),(3.168,.064)]:H('s_track','Weathered continuous track profile and head',(-35.1,y,z),(23.0,y,z),w,.055)
# Flat freight mechanics geometry reuses intact approved kit but no live signal/wagon physics.
def import_car(path,x,y,z):
 old=set(s.objects);bpy.ops.import_scene.fbx(filepath=str(path))
 groups=[o for o in s.objects if o not in old];obs=[o for o in groups if o.type=='MESH'];assert len(obs)==3
 R=Matrix.Rotation(math.pi/2,3,'Z');pos=Vector((x,y,z))
 for o in obs:
  transformed(o,lambda v:R@v+pos)
  o.data.materials.clear();o.data.materials.append(M['Worn'] if 'shell' in o.name.lower() or 'body' in o.name.lower() else M['Steel'])
  for f in o.data.polygons:f.material_index=0
  paint_uv(o,1.7);store('s_coaches',o)
 for o in groups:
  if o not in obs:bpy.data.objects.remove(o,do_unlink=True)
import_car(D.parent/'prop_rail_car_and_track_segment'/'A_dead_switchyard_passenger_car.fbx',-20.8,4.43,2.862)
import_car(D.parent/'prop_rail_car_and_track_segment'/'A_dead_switchyard_passenger_car.fbx',-8.55,4.43,2.862)
# Surround exposed slab with credible industrial terraces and sky light through a torn gable.
opening('s_wall','Faceted concrete street wall at step','X',-16,-31.1,31.16,0,3.69,[('Ticket_hall',-2.91,2.91,2.80),('Lightwell_side_stores',12.44,15.18,2.5)],'Ribbed',.48)
for x in [-31.1,31.17]:
 W('s_wall','Short chunky ground end wall and support','Y',x,-16,16,0,3.84,'Ribbed',.44)
W('s_wall','Older truss shed boundary wall','X',15.9,-31.05,31.3,0,6.98,'Concrete',.38)
W('s_wall','Pumped-out service culvert west retaining wall','Y',-28,-10.4,14.46,-3.84,0,'Ribbed',.43)
W('s_wall','Pumped-out service culvert east retaining wall','Y',23,-10.4,14.46,-3.84,0,'Ribbed',.43)
for y in [-10.41,14.44]:W('s_wall','Lower retaining wall gore edge','X',y,-28.05,23,-3.84,0,'Concrete',.43)
opening('i_rooms','Retained ticket booth divider','X',-12.94,-30.9,31.0,0,3.58,[('Main_Fare_Link',-2.1,2.1,2.65),('Repair_Desk',-17.7,-14.5,2.59),('Covered_Arrival_Bypass',13.6,16.8,2.52)],'Plaster',.26)
opening('i_rooms','Service area and cistern entrance wall','X',-1.6,-27.7,22.7,-3.84,3.62,[('Dry_Electrical_Walk',-8.2,-5.2,2.54),('Lower_Pump_Access',3.3,5.6,2.49)],'Plaster',.29)
opening('i_rooms','Platform annex captured room closest curb','Y',17.0,-12.8,-4.53,3.84,3.46,[('East_Signals_Control',-9.8,-7.1,2.54)],'Plaster',.24)
# Ticket hall ceiling and structural sky plate above local rooms, literal roof mesh.
F('s_ceiling','Opaque canopy ceiling over ticket hall',-31.02,31.12,-13.36,-10.95,7.63,.25,'Ribbed')
F('s_ceiling','Side signal control ceiling',17.01,31.04,-12.80,-4.54,7.45,.25,'Ribbed')
# Fairly irregular spatial rib line: taller hall over wide west rail, low south deck tacked later.
arc=[(-7.3,7.41),(-4.8,8.92),(-1.0,10.68),(3.2,11.47),(7.24,10.94),(11.0,9.62),(15.94,7.17)]
for i,x in enumerate([-30.72,-25.66,-19.0,-12.18,-4.15,3.25,10.68,17.76,23.70,29.52]):
 for j,((ya,za),(yb,zb)) in enumerate(zip(arc,arc[1:])):
  H('s_canopy','Stepped roof bottom chord',(x,ya,za-.64),(x,yb,zb-.64),.22,.20)
  H('s_canopy','Formed raking crown truss',(x,ya,za),(x,yb,zb),.23,.22)
  H('s_canopy','Triangulated web with true joints',(x,ya,za-.62),(x,yb,zb),.095,.11)
  if j%2==0:H('s_canopy','Paired roof tie web',(x,ya,za),(x,yb,zb-.61),.090,.11)
 for y,z in [(-7.29,7.44),(15.73,7.32)]:
  W('s_canopy','Load under truss bearing local steel mast','Y',x,y-.10,y+.25,3.84,z,'Steel',.32)
for j,((ya,za),(yb,zb)) in enumerate(zip(arc,arc[1:])):
 for i in range(20):
  xx=-30.75+i*3.11
  if (j in (1,2,3) and i in (6,7,8)) or (i==18 and j in (3,4)) or (i==1 and j==4):continue
  dep=math.hypot(yb-ya,zb-za)
  oa=B('s_roof_skin','Missing roof sheeting creates daylight, remaining real roof pans',(xx+.78,(ya+yb)/2,(za+zb)*.5+.135),(3.05,dep+.065,.17),'Metal' if (i+j)%6 else 'Worn')
  oa.rotation_euler.x=math.atan2(zb-za,yb-ya)
 for y,z in [(ya,za+.025),(yb,zb+.026)]:
  H('s_roof_skin','Long tie member linking unequal roof pans',(-31.2,y,z),(30.8,y,z),.075,.085)
for x in [-12.9,-9.2,20.0]:
 B('s_plant','Roof tank foundation during makeshift retrofit',(x,14.35,8.08),(2.50,1.86,.44),'Ribbed')
 C('s_plant','Non-moving tank strapped at shed aft column',(x,14.35,8.49),.84,1.06,'Worn')
 H('s_plant','Tank feeder pipe loop on top',(x+.69,14.37,8.8),(x+1.31,14.82,8.24),.107,.114)
# Tall narrow street-side signal arm and suspended nonemissive blade with genuinely layered canopy.
for x in [-10.61,9.67]:
 B('s_street_front','Tall above-ticket piers provide shelf and canopy seats',(x,-15.56,3.13),(1.14,.98,6.25),'Ribbed',.052)
 H('s_street_front','Upper piecemeal overhang point from pier',(x,-15.44,5.41),(x,-17.63,6.08),.24,.21)
for i in range(12):
 x=-12.1+i*2.0
 el=B('s_street_front','Patched collector canopy two-stage edging',(x,-16.12,6.02+math.sin(i*.41)*.14),(1.92,3.78,.19),'Worn' if i%3==0 else 'Metal')
 el.rotation_euler.x=.071+math.sin(i*.47)*.023
for x in [-25.19,-21.4,-17.4,13.93,18.32,24.87,27.34]:
 B('s_street_front','Stacked old commuter wing against near empty wall',(x,-15.81,4.49),(2.53,.98,1.39),'Panel')
 for k in range(4):B('s_street_front','Returned broken commuter vent slit',(x,-16.37,4.17+k*.228),(2.18,.155,.079),'Steel')
 for xx in (-.72,.72):H('s_street_front','Angled brackets carry facade bay shelves',(x+xx,-15.29,3.77),(x+xx,-16.25,4.19),.12,.13)
B('s_street_front','Large inward angle overhanging blade plate',(4.10,-17.46,5.64),(.28,1.93,2.48),'Worn')
H('s_street_front','Steel T bracket joins sign into load path',(4.10,-15.68,6.55),(4.10,-18.22,6.55),.19,.18)
for i in range(5):
 z=6.53-i*.39;y=-17.36+math.sin(i*.6)*.30
 H('s_street_front','Non-text insignia 1 carved lintel plate',(3.949,y-.37,z),(3.949,y+.31,z-.16),.086,.033,'Paint')
 H('s_street_front','Non-text insignia 2 carved lintel plate',(3.947,y-.11,z-.22),(3.947,y+.12,z+.02),.074,.038,'Paint')
# Ground-to-platform and separate service stair straight flights, with tested treads and supported rails.
def stair(role,n,x,yst,z,dir=1):
 dx=1.35
 for i in range(22):
  y=yst+dir*(i+.5)*.326; zz=z+(i+1)*3.84/22
  F(role,'Actual concrete flight tread with steel edge',x-dx,x+dx,y-.1645,y+.1645,zz,.181,'Concrete')
  F(role,'Attached anti-slip thin nosing on cast continuous tread',x-dx+.02,x+dx-.02,y-dir*.128-.032,y-dir*.128+.032,zz+.006,.018,'Steel')
  steps.append({'name':n+'_'+str(i+1),'p':(x,y,zz)})
 for xh in (x-dx+.065,x+dx-.065):
  a=(xh,yst,z+.02);b=(xh,yst+dir*22*.326,z+3.84)
  H(role,'Grounded stair stringer',a,b,.14,.17)
  H(role,'Welded side handrail with safe offset',(a[0],a[1],a[2]+.98),(b[0],b[1],b[2]+.98),.076,.069)
  for f in (.025,.20,.42,.65,.84,.98):
   p=Vector(a).lerp(Vector(b),f)
   H(role,'Guard post attached through lower treads',p,p+Vector((0,0,.98)),.045,.046)
stair('i_steps','Street_to_platform',6.53,-10.60,0)
stair('i_steps','Pump_to_ticket',-8.67,4.44,-3.84)
# Real route rails on opposing void edges; wide guarded crossing around the track terminal.
for j,(a,b,y,z) in enumerate([(-29.8,22.45,1.54,3.84),(-29.8,22.45,7.80,3.84),(-10.17,-7.18,4.27,0),(-31,-18,14.8,3.84)]):
 span=b-a; n=max(4,math.ceil(span/2))
 for i in range(n):
  x=a+i*span/(n-1);H('i_guard','Guardrail patch post anchored onto slab',(x,y,z+.03),(x,y,z+.94),.075,.073)
 for h in (.47,.95):H('i_guard','Dry route physical barrier',(a,y,z+h),(b,y,z+h),.07,.079)
for x in (4.96,8.15):H('i_guard','Correct upper flight opening side barrier',(x,-10.53,4.78),(x,-3.51,4.78),.071,.075)
for x in (-10.27,-7.05):H('i_guard','Basement hole longitudinal grade-side guard',(x,4.33,.95),(x,11.50,.95),.079,.081)
# Trim, salvaged interior equipment and overgrown service story at useful edges.
for x,y,z,w in [(-12,-12.72,0,4.4),(8,-12.82,0,2.48),(-16,-4.97,0,4.8),(18,-12.11,3.84,4.23),(8.68,10.65,3.84,3.81)]:
 B('i_props','Service desk counter body along wall lane',(x,y,z+.56),(w,.89,1.11),'Panel')
 B('i_props','Retrofitted ticket counter edge clad with rhino trim',(x,y,z+1.15),(w+.11,1.02,.14),'Worn')
 for p in (-.31,.08,.36):
  B('i_props','Ticket post dark angled pedestal',(x+w*p,y+.07,z+1.34),(.21,.21,.22),'Steel')
  B('i_props','Retired wayfinding head',(x+w*p,y+.08,z+1.55),(.28,.16,.30),'Dark',.034)
for i,x in enumerate([-24,-20.8,-16.3,-11.7,-4.6,3.1,13.8]):
 y=-11.88 if i%2 else -8.62
 for ex in (-.67,.67):B('i_props','Actual platform seating supports at wall-side bay',(x+ex,y,4.04),(.14,.39,.4),'Steel')
 B('i_props','Segmented bench seat in mixed condition',(x,y,4.295),(1.71,.49,.12),'Worn')
 if i%3!=1:B('i_props','Shutter-panel bench back steel fixture',(x,y+.27,4.59),(1.71,.10,.43),'Panel')
for i,x in enumerate([-22.8,-18.93,11.53,15.86,19.91]):
 y=11.68 if x>0 else 6.13
 C('i_util','Rust-cased defunct pump cylinders',(x,y,-2.63),.69,1.89,'Worn')
 base=-3.81
 B('i_util','Skid grounded from pump body to floor', (x,y,base+.103),(1.69,1.41,.20),'Ribbed')
 for a in [-.41,.42]:
  C('i_util','Aged pump plate with short flanges',(x+a,y-.47,-2.57),.19,.71,'Steel',(0,-1,0))
  H('i_util','Pipe rail hydraulics decorative only',(x+a,y-.77,-2.55),(x+a,y-1.12,-3.13),.105,.11)
 F('i_water','Odd patch shallow in basement and outside the dry core',x-1.70,x+1.30,y-1.16,y+1.31,-3.797,.031,'Flood')
lamp(1,'OldEntrypoint',(0,-15.96,2.62),'s_street_front')
lamp(2,'TicketBooths',(-5.33,-10.19,3.43))
lamp(3,'FlightStart',(6.54,-11.15,3.52))
H('i_props','Long supported drop rod to roof truss from control fixture',(23.90,7.16,7.03),(23.70,7.17,10.88),.083,.096)
lamp(4,'EndTransferControl',(23.9,7.16,6.96))
lamp(5,'DryPumps',(-5.98,-.7,-.26))
lamp(6,'DampPumps',(10.66,8.02,-.37))
# Exposed conduit and roots on the appropriate water side, keep all torso routes free.
for j in range(5):
 delta=j*.061
 cable('s_conduit','Night-dead junction cable hung through repaired western canopy',[(-30.21,-16.08,5.14+delta),(-20.6,-16.15,4.54+delta),(-10.12,-16.14,5.23+delta),(-2.83,-16.21,5.02+delta),(4.7,-16.1,5.86+delta),(11.29,-16.08,5.51+delta)],.018,'Steel')
for i,(x,y,z) in enumerate([(-30.11,-15.15,7.31),(-29.56,-15.33,7.25),(-24.82,-16.29,5.54),(-23.97,-16.15,5.37),(-17.75,-16.31,5.28),(7.8,-15.14,7.04),(22.8,-16.29,5.19),(26,-16.12,6.25),(26.51,-16.08,6.23),(-12.19,3.24,11.32),(-12.18,-.93,10.69),(-12.20,7.20,10.93)]):
 pts=[(x+math.sin(j*.87+i)*.19,y+math.cos(j+i)*.064,z-j*.32) for j in range(10)]
 cable('s_plants','Wet root and vine curved spill with physical stem',pts,.019,'Leaf')
 for n,p0 in enumerate(pts[2:]):
  p=Vector(p0)
  for side in [-1,1]:
   v=p+Vector((side*(.11+rng.random()*.10),-.082,-.13));mid=(p+v)*.5
   store('s_plants',part('Tapered angled foliage cluster',[p,mid+Vector((0,-.075,.052)),v,mid+Vector((0,-.09,-.041))],[(0,1,2),(0,2,3)],M['Leaf'],width=0))

# Street repair after player-eye image: loading modules step out in front of the uninterrupted bay.
for x,y,w,h in [(-25.11,-16.52,4.92,2.32),(-17.76,-16.77,5.46,2.46),(20.13,-16.54,5.55,2.29)]:
 B('s_lower_graft','Supported reclaimed lower window bay with real recessed face',(x,y+.11,1.08),(w,.65,2.08),'Dark')
 B('s_lower_graft','Continuous deep base under welded new frame',(x,y+.03,.11),(w+.22,.84,.22),'Ribbed')
 for side in [-1,1]:
  B('s_lower_graft','Locally attached repair bay end pier',(x+side*w*.48,y-.10,1.31),(.24,.95,2.61),'Metal')
  H('s_lower_graft','Canopy load knee seats on old pier',(x+side*w*.48,y-.12,1.99),(x+side*w*.48,y-.78,2.59),.102,.144)
 for j in range(10):
  xx=x+(j-4.5)*w*.088; z=1.62+math.sin(j*.72)*.08
  if j in (2,7) and x<0:continue
  B('s_lower_graft','Loose overlapping steel salvaged shutter panel',(xx,y-.27,z-.346),(w*.091,.155,1.34),'Worn' if j%4 else 'Panel')
 base=B('s_lower_graft','Localized slanted old lopsided canopy header',(x,y-.55,2.68),(w+.22,1.28,.135),'Metal')
 base.rotation_euler.x=.112
# End wall is anchored to real raised platform, leaves disconnected old rail mouth with barrier.
for y0,y1 in [(-7.22,2.76),(6.25,15.63)]:
 W('s_west_end','Perimeter real opaque transfer wall with exposed backing','Y',-30.89,y0,y1,3.84,7.38,'Ribbed',.44)
 for j in range(4):
  yy=y0+(y1-y0)*(.16+j*.23)
  B('s_west_end','End wall hanging reclaimed slate in layered vent detail',(-30.64,yy,5.37),(.29,(y1-y0)*.17,.96),'Panel')
 W('s_west_end','West transfer gate bottom band','Y',-30.61,y0,y1,3.88,4.18,'Steel',.26)
W('s_west_end','High bulkhead across a naturally narrow rail throat','Y',-30.82,2.76,6.25,7.38,8.72,'Ribbed',.66)
W('s_west_end','Dark rail mouth former blocked end on rearward step','Y',-33.19,2.76,6.25,2.86,7.64,'Dark',.21)
for z in [3.15,3.54,3.95]:
 H('s_west_end','Dead track terminus cross guard bridging pit',(-32.10,2.77,z),(-32.10,6.18,z),.19,.19)
for y in (-3.92,7.49,13.46):
 H('s_west_end','Standing channel ties end screen onto sectional truss',(-30.88,y,7.18),(-30.71,y,8.8 if 5<y<10 else 8.20),.18,.19)
for j in range(3):
 x=-12.19-.13*j
 cable('s_plant_joints','Vines now attached to truss runoff, not free-floating mid arch',[(x,3.24,11.30),(x-.14,3.19,10.87),(x-.24,2.97,10.47),(x-.22,2.83,10.08)],.025,'Leaf')

# Export route manifest. Geometry uses capsule sweeps only offline, not a runtime collision proxy.
routes={
 'Ticket_concourse':[[0,-21.9,0],[0,-15.50,0],[0,-8.98,0],[0,-6.01,0],[-13.58,-6.01,0],[-16.10,-6.05,0],[-16.1,-11.43,0]],
 'Street_to_platform':[[0,-12.29,0],[4.63,-12.02,0],[6.53,-11.03,0],[6.53,-10.60,0],[6.53,-3.29,3.84],[6.53,-1.34,3.84],[.72,-1.34,3.84],[-20.15,-1.34,3.84]],
 'East_transfer_and_annex':[[6.53,-2.11,3.84],[14.35,-4.45,3.84],[15.45,-7.36,3.84],[18.16,-8.44,3.84],[22.18,-8.44,3.84],[27.12,-8.45,3.84],[27.12,-3.10,3.84],[27.12,5.33,3.84],[27.12,10.45,3.84],[22.0,11.76,3.84],[-12.8,11.76,3.84]],
 'Dry_culvert_and_pumps':[[-6.02,-6.92,0],[-6.02,4.14,0],[-6.02,12.23,0],[-8.67,12.23,0],[-8.67,11.51,0],[-8.67,4.36,-3.84],[-8.67,3.6,-3.84],[-6.77,2.79,-3.84],[-6.77,-3.93,-3.84],[-6.77,-4.56,-3.84],[4.43,-4.56,-3.84],[4.43,5.23,-3.84]]}
caps=[{'name':'ticket drawers','xyz':[-15.13,-11.58,0],'clear':[1.08,1.08]},{'name':'north platform service kit','xyz':[19.57,11.65,3.84],'clear':[1.06,1.06]},{'name':'upper east conduit','xyz':[24.23,-7.25,3.84],'clear':[.96,1.18]},{'name':'dry lower electrical','xyz':[4.32,6.17,-3.84],'clear':[1.00,1.09]}]
res={}
for n,oo in ob.items():
 cc=[];active=[];c=0
 for o in oo:
  no=triangle_count([o])
  if c+no>13800 and active:cc.append(active);active=[];c=0
  active.append(o);c+=no
 if active:cc.append(active)
 for j,gg in enumerate(cc):
  item=merge_role(gg,n if len(cc)==1 else n+'_'+str(j+1));clean(item);res[item.name]=item
def exterior(n):return n.startswith('s_') or n=='Lantern_01_OldEntrypoint'
for k in ('shell','interior'):
 things=[o for n,o in res.items() if exterior(n)==(k=='shell')]
 bpy.ops.object.select_all(action='DESELECT')
 for o in things:o.select_set(True)
 bpy.context.view_layer.objects.active=things[0]
 bpy.ops.export_scene.fbx(filepath=str(out/('ashline_interchange_'+k+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',path_mode='RELATIVE',embed_textures=False,add_leaf_bones=False)
tri={n:triangle_count([o]) for n,o in res.items()};assert all(0<t<17000 for t in tri.values()),tri
mf={'units':'meters','unit_scale':1,'axis_up':'Z','plot_m':[72,48],'floor_count':2,'floor_elevations_m':[-3.84,0,3.84],'basement':{'chance':.65,'seed':61,'roll':roll,'included':True},'origin':[0,0,0],'triangles_by_object':tri,'doors':doors,'tread_samples':steps,'chest_slots':caps,'lights':lights,'walking_paths':routes,'rail_lane':'static inaccessible car lane; route around east end; no physics'}
(out/'manifest.json').write_text(json.dumps(mf,indent=2),encoding='utf8')
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=18;s.cycles.use_denoising=True;s.render.resolution_x=1100;s.render.resolution_y=730;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX'
world=bpy.data.worlds.new('Cool overcast alley light');s.world=world;world.use_nodes=True
bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.29,.37,.33,1);bg.inputs[1].default_value=.45
def area(n,p,q,e,sz,col):
 ld=bpy.data.lights.new(n,'AREA');ld.energy=e;ld.size=sz;ld.color=col
 o=bpy.data.objects.new(n,ld);s.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(q)-o.location).to_track_quat('-Z','Y').to_euler()
area('Upper route wide shrouded sky aperture',(-5.5,2.58,17.42),(-12,2.37,4.85),14030,18.4,(.84,.95,.86))
area('Dull cloudy exterior key',(15.9,-35,36),(0,-15,4.24),29700,32,(.92,.98,.94))
area('Exact warm entry practical proxy',(0,-15.95,2.56),(0,-13.99,.22),112,.54,(1,.90,.68))
area('Exact warm ticket booth practical proxy',(-5.33,-10.19,3.35),(-4,-10,.5),154,.56,(1,.89,.67))
area('Exact warm stair practical proxy',(6.54,-11.15,3.47),(6.54,-8.0,1.15),177,.48,(1,.89,.69))
area('Exact warm platform practical proxy',(23.90,7.16,6.89),(20.7,10.1,4.06),156,.61,(1,.89,.66))
area('Exact damp sump practical proxy',(-5.98,-.7,-.32),(-5.84,1.33,-3.73),121,.48,(1,.89,.66))
area('Exact damp east valve fixture illuminates equipment',(10.66,8.02,-.43),(14.56,10.66,-2.8),185,.60,(1,.89,.66))
B('review','External staging pavement not in the package',(0,0,-.30),(152,152,.09),'Road',0)
for n in M['Road'].node_tree.nodes:
 if n.type=='NORMAL_MAP':n.inputs['Strength'].default_value=.32
cd=bpy.data.cameras.new('Camera');co=bpy.data.objects.new('Camera',cd);s.collection.objects.link(co);s.camera=co
def view(n,p,q,l):
 co.location=p;co.rotation_euler=(Vector(q)-co.location).to_track_quat('-Z','Y').to_euler();cd.lens=l;s.render.filepath=str(out/n);bpy.ops.render.render(write_still=True)
view('preview_01_street_flyover_and_gable.png',(-28,-52,1.68),(-.5,-4,5.0),32)
view('preview_02_sectional_arch_and_parked_lane.png',(45,-57,32),(-2,1,5.0),36)
view('preview_03_ticket_threshold.png',(.21,-17.39,1.67),(-1.67,-7.8,1.71),23)
view('preview_04_near_dry_platform_and_car.png',(6.17,-1.43,5.51),(-17.4,3.48,5.19),23)
view('preview_05_transfer_steps_outback.png',(6.54,-11.5,1.72),(6.7,-5.10,3.74),23)
view('preview_06_lower_pump_dry_route.png',(7.23,5.07,-2.22),(13.78,11.34,-2.92),22)
print('ASHLINE61',len(tri),sum(tri.values()),max(tri.values()),roll,flush=True)
