import bmesh
import math,random,json,hashlib,shutil
from pathlib import Path
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
out=D/'candidate_r2'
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
















# Nailbank Substation: dead relay block and yard.
rng=random.Random(6910);s=bpy_init();m={k:mat(k,k) for k in matspec}
for n,k,r in [('Dark',(.031,.042,.034),.72),('Leaf',(.049,.081,.037),.79),('Water',(.032,.049,.036),.24),('Pale',(.67,.61,.36),.44),('WoodFlat',(.16,.143,.099),.88)]:
 m[n]=darkmat('glow_a' if n=='Pale' else n,k,r)
p=m['Pale'].node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color'].default_value=(.90,.81,.47,1);p.inputs['Emission Strength'].default_value=1.82
G={}; R={}; C=[]; L=[]; PP=[]; T=[]
def B(g,n,p,d,k='Concrete',a=0):
 o=dimbox(n,p,d,m[k],.017,ang=a);paint_uv(o,matspec[k][2] if k in matspec else 1.4,(rng.random()*.6,rng.random()*.6));G.setdefault(g,[]).append(o);return o
def H(g,n,a,b,d=.12,k='Steel'):
 o=beam(n,a,b,d,d,m[k],.008);G.setdefault(g,[]).append(o);return o
def F(g,n,a,b,c,d,z,t=.23,k='Concrete'):return B(g,n,((a+b)/2,(c+d)/2,z-t*.5),(b-a,d-c,t),k)
def W(g,n,ax,x,a,b,z,h,k='Concrete',d=.4):
 return B(g,n,((a+b)/2,x,z+h/2) if ax=='X' else (x,(a+b)/2,z+h/2),(b-a,d,h) if ax=='X' else (d,b-a,h),k)
def portal(g,n,ax,pos,a,b,z,h,ports,k='Concrete'):
 q=a
 for nm,l,r,ht in sorted(ports,key=lambda k:k[1]):
  W(g,n,ax,pos,q,l,z,h,k);W(g,'Deep retained folded head',ax,pos,l,r,z+ht,h-ht,'Steel')
  PP.append({'name':nm,'xyz':[(l+r)/2,pos,z] if ax=='X' else [pos,(l+r)/2,z],'width':r-l,'height':ht});q=r
 W(g,n,ax,pos,q,b,z,h,k)
def lamp(i,p):
 x,y,z=p;name=f'Lantern_{i:02d}_Substation'
 B('i_fixture','Bolted practical steel back', (x,y,z+.101),(.49,.23,.16),'Steel')
 B(name,'Pale low output separate editable lens',p,(.37,.114,.060),'Pale')
 L.append({'mesh':name,'xyz':p,'material':'glow_a','rgb_linear':[.90,.81,.47]})
def stairs(x,y,z,name):
 for j in range(22):
  yy=y+(j+.5)*.326;zz=z+(j+1)*3.84/22
  F('i_stairs','Solid worn cast step and rail notch',x-1.30,x+1.30,yy-.164,yy+.164,zz,.179)
  F('i_stairs','Attached angle-steel low threshold nosing',x-1.28,x+1.28,yy-.158,yy-.104,zz+.007,.024,'Steel')
  T.append({'name':name+'_'+str(j),'p':[x,yy,zz]})
 for xx in (x-1.22,x+1.22):
  a=Vector((xx,y,z+.028));b=Vector((xx,y+7.172,z+3.84))
  H('i_stairs','Continuous stair stringer ties to upper deck',a,b,.137)
  H('i_stairs','Rail along only the safe stair edge',a+Vector((0,0,.95)),b+Vector((0,0,.95)),.068)
  for f in (.08,.28,.47,.67,.88,.98):
   q=a.lerp(b,f);H('i_stairs','Stanchion at stringer post',q,q+Vector((0,0,.95)),.052)
def donor(id,g,p,dim):
 old=set(s.objects)
 path=D.parent.parent/'interiors'/'raw'/id/(id+'_1k.gltf')
 assert path.is_file(),path
 bpy.ops.import_scene.gltf(filepath=str(path))
 nn=[o for o in s.objects if o not in old];obs=[o for o in nn if o.type=='MESH'];assert obs,path
 vv=[o.matrix_world@v.co for o in obs for v in o.data.vertices];lo=[min(v[j] for v in vv) for j in range(3)];hi=[max(v[j] for v in vv) for j in range(3)]
 for o in obs:
  transformed(o,lambda v:Vector([p[j]+(v[j]-(hi[j]+lo[j])*.5)*dim[j]/(hi[j]-lo[j]) for j in range(3)]))
  o.data.materials.clear();o.data.materials.append(m['Worn'])
  for f in o.data.polygons:f.material_index=0
  paint_uv(o,1.7)
  t=triangle_count([o])
  if t>13050:mo=o.modifiers.new('Limit static game asset density','DECIMATE');mo.ratio=12300/t
  G.setdefault(g,[]).append(o)
 for o in nn:
  if o not in obs:bpy.data.objects.remove(o,do_unlink=True)



# Nailbank Substation: retired plate yard with a sheltered split-depth relay floor.
F('s_base','Wet retained dock at yard datum',-23.4,23.4,-23.45,23.4,0,.29,'Road')
F('i_grade','No step dry interior floor',-18,14.9,-12.0,16.2,.012,.21)
# Staggered building mass with a layered slum service wall on the east.
for x,y0,y1,h,k in [(-18.0,-12,16.0,4.56,'Ribbed'),(14.75,-12,16.0,4.42,'Panel')]:
 W('s_wall','Retained cable-yard side slab','Y',x,y0,y1,0,h,k,.47)
W('s_wall','Rear industrial return behind switches','X',16.02,-18.0,14.8,0,4.50,'Ribbed')
portal('s_wall','True widened industrial entrance wall','X',-12,-18,14.80,0,4.36,[('Street_Shutter',-9.71,-5.25,2.75),('Yard_Exit',3.1,6.13,2.54)],'Concrete')
portal('i_rooms','Control room dry-return backing','X',6.03,-18.0,14.74,.012,3.71,[('Relay_Room',-8.98,-5.91,2.40)],'Plaster')
F('i_deck','Split upper control floor with seated slab edge',-16.5,10.81,1.24,15.36,3.84,.27)
for x,y in [(-16.33,1.46),(10.57,1.54),(-15.90,7.11),(9.9,7.37),(-14.99,13.91),(10.14,13.84)]:
 B('s_bearing','Real bearing below elevated relay volume',(x,y,1.78),(.51,.58,3.56),'Ribbed')
 H('s_bearing','Anchored bearing plate to upper slab',(x,y,3.03),(x-.59,y-.83,3.68),.17)
portal('s_upper','Deep stair entrance in upper volume','X',1.37,-16.53,10.8,3.84,3.51,[('Upper_Stair',-10.05,-5.13,2.45)],'Panel')
for x,y0,y1,h,k in [(-16.51,1.31,15.31,3.74,'Concrete'),(10.81,1.37,15.32,3.59,'Metal')]:
 W('s_upper','Alternate upper side material breaks lower grid','Y',x,y0,y1,3.84,h,k,.44)
W('s_upper','High vault machine room retained rear','X',15.31,-16.51,10.79,3.84,3.55,'Ribbed')
portal('i_upper','Watch room backed shutter walls on upper level','X',9.17,-16.53,10.81,3.84,3.48,[('Watch_Threshold',-9.91,-6.1,2.38)],'Plaster')
stairs(-7.53,-5.93,.0,'West_Relay_Stair')
# Tall raked roof is punctured at a plausible corner, with a raised east maintenance hat.
for j in range(9):
 x=-16.17+j*3.04
 for k,(a,b,z0,z1) in enumerate([(1.27,7.38,7.48,8.78),(7.38,15.53,8.78,8.01)]):
  H('s_roof','True raked frame bears at wall line',(x,a,z0-.18),(x,b,z1-.17),.22)
  if j in (0,1) and k==0:continue
  o=B('s_roofskin','Old strap-fastened wide abused roof panel',(x,(a+b)/2,(z0+z1)*.5),(3.035,math.hypot(b-a,z1-z0),.17),'Metal' if j%4 else 'Worn');o.rotation_euler.x=math.atan2(z1-z0,b-a)
for i in range(7):
 x=-16.3+i*4.42
 for a,b in [(-12.1,-8.6),(-8.6,-3.8)]:
  if a>-10 and i in (1,3,4):continue
  if -10<x<-5 and a>-10:continue
  o=B('s_lowerroof','Cut back canopy relief leaves real light slot',(x,(a+b)/2,4.44+(i%2)*.15),(4.41,b-a,.17),'Worn' if i==1 else 'Metal');o.rotation_euler.x=.047
  H('s_lowerroof','Precast wall seats roof over old corridor',(x,a,4.36),(x,b,4.36),.19)
for x in (4.97,9.1):
 B('s_crown','Recovered structural shoulder above relay roof',(x,10.41,7.85),(.36,4.25,1.81),'Concrete')
 B('s_crown','Independent top rail takes scarfed hat cover',(x,10.41,8.83),(.23,4.55,.23),'Steel')
B('s_crown','Narrow pleated overroof with patch gap',(7.04,10.42,9.04),(4.72,4.57,.21),'Metal')
for i in range(10):
 B('s_crown','Etched actual radiator fins on crown',(7.20,8.22,7.56+i*.104),(3.05,.24,.063),'Worn')
for i in range(12):
 x=-17.20+i*2.63
 if -10.5<x<-5.0 or 2.3<x<6.5:continue
 B('s_front','Wet panel spandrel and staggered shade under repaired face',(x,-12.25,3.14+(i%3)*.20),(1.72,.51,1.21),'Panel')
 H('s_front','Pipe seam trapped along slab root',(x,-12.66,3.98),(x,-12.52,1.11),.070,'Worn')
 for zz in (1.68,3.24):H('s_front','Weathered mount on actual wet concrete face',(x,-12.0,zz),(x,-12.67,zz),.074)
for x in (-17.44,-11.62,-4.40,1.98,6.9,12.85):
 H('s_front','Dry access canopy knee stiffener mounted into slab',(x,-12.14,3.05),(x,-14.14,4.18),.18)
for a,b,z in [(-17.95,-11.6,4.18),(-11.60,-3.98,4.4),(-3.92,4.02,4.2),(4.02,9.08,4.19)]:
 B('s_front','Uneven reclaimed wet canopy sections make legible depth',((a+b)/2,-13.19,z),(b-a,2.45,.19),'Metal')
B('s_blade','Ruined blade frame beside street door',(-4.30,-13.12,3.23),(.16,1.78,1.86),'Worn')
H('s_blade','Bolt projecting graphics to structure',(-4.30,-12.0,3.80),(-4.30,-14.15,3.80),.10)
for i in range(4):
 a=-13.78+(i%2)*.2;z=3.75-i*.34
 H('s_blade','Salvage original perimeter glyph',(-4.391,a,z),(-4.391,a+.72,z-.08),.042,'Plaster')
 H('s_blade','Broken glyph downstroke',(-4.391,a+.32,z+.08),(-4.391,a+.31,z-.22),.048,'Plaster')
# Integrated electrical-yard silhouette as static scenery only, not a real circuit.
for j,(x,y,h) in enumerate([(18.7,3.12,4.5),(19.42,8.3,5.21),(19.11,13.38,4.0)]):
 B('s_yardequipment','Cast anchor footprint behind equipment fence',(x,y,.17),(2.95,3.46,.34),'Concrete')
 B('s_yardequipment','Heavy dead coil casing with real feet',(x,y,1.69),(2.52,2.84,2.73),'Worn')
 for k in range(11):
  o=B('s_yardequipment','Physical vertical cooling plate depth and variation',(x-.77+k*.164,y-1.57,1.69),(.070,.45,2.1-(k%4)*.11),'Steel')
  if (j+k)%8==3:o.rotation_euler.y=.066
 for x2 in (x-.74,x+.77):
  H('s_yardequipment','Mismatched salvaged rod bracing anchored top using one foot',(x2,y,2.98),(x2,y,h),.12,'Steel')
  for k in range(5):
   o=cyl('Corroded concentric weather cap in silhouette',(x2,y,3.09+k*(h-3.08)/5),.246-(k%2)*.06,.067,m['Worn'],n=20);G.setdefault('s_yardequipment',[]).append(o)
for y in (-2.10,3.5,9.1,14.98,20.10):
 B('s_fence','Base anchored damaged screen support',(16.58,y,1.41),(.39,.49,2.82),'Ribbed')
for y,h in [(-.72,1.67),(1.48,2.11),(4.98,2.21),(7.08,2.31),(10.58,1.99),(12.66,1.77),(16.45,1.79),(18.62,1.43)]:
 B('s_fence','Layered short grounded corrugated windbreak',(16.66,y,h*.5),(.19,1.96,h),'Metal')
for x,y,h in [(13.61,-11.08,6.78),(20.7,-4.1,7.62),(20.45,16.11,7.08)]:
 B('s_spans','Column foot transferred into quay base',(x,y,.28),(.76,.73,.56),'Ribbed')
 H('s_spans','Faded vertical salvage post',(x,y,.51),(x,y,h),.272)
 H('s_spans','Broken projecting cable yoke',(x-.54,y,h-.14),(x+.46,y,h-.14),.14)
for j,(p,q) in enumerate([((13.61,-11.08,6.63),(20.70,-4.1,7.51)),((20.7,-4.1,7.48),(20.45,16.11,6.96))]):
 for k in (-1,0,1):
  for t in range(16):
   a=t/16;b=(t+1)/16
   def pt(u):return (*((1-u)*p[i]+u*q[i]+(k*.17 if i==0 else 0) for i in (0,1)),(1-u)*p[2]+u*q[2]-(.88+.15*j)*math.sin(math.pi*u))
   H('s_spans','Sagging inert cut cable follows real post span',pt(a),pt(b),.026,'Dark')
donor('power_box_01','i_donor_box',(-15.79,12.84,.90),(1.55,1.14,1.8))
donor('modular_electric_cables','i_donor_cable',(-13.18,13.18,1.08),(1.29,.68,1.80))
for x in (-10.69,-7.93,-5.25,-2.74,.06,2.85):
 B('i_racks','Grounded dead relay banks by lower back wall',(x,14.00,1.02),(1.72,.98,2.04),'Panel')
 for j in range(5):
  B('i_racks','Recess of relay service panel in old shell',(x,13.49,.54+j*.26),(1.50,.09,.19),'Worn')
for x,y in [(-13.8,12.78),(-10.64,13.47),(2.25,12.66)]:
 B('i_watch','Second floors equipment occupies adjacent wall only',(x,y,4.71),(1.65,.64,1.74),'Panel')
 B('i_watch','Salvaged hood trimmed to keep passage open',(x,y,5.58),(1.73,.81,.16),'Steel')
for i,(x,y,z) in enumerate([(-17.12,-14.28,4.17),(-16.83,-14.31,4.17),(-11.21,-14.17,4.4),(-4.54,-14.10,4.4),(7.82,-14.09,4.16),(16.71,4.92,2.12),(16.73,9.57,2.33),(16.72,13.34,1.82),(16.70,16.72,1.79)]):
 prev=(x,y,z)
 for j in range(1,8):
  q=Vector((x+.095*math.sin(i+j*.8),y-.075,z-j*(.15+.027*(i%3))))
  H('s_growth','Roots connected into actual ledge and sheet lap',prev,q,.023,'Leaf')
  for k in (-1,1):
   b=q+Vector((.161*k,-.06,-.141));c=(q+b)*.5
   G.setdefault('s_growth',[]).append(part('Individual runoff leaf leaning out of dark wall',[q,c+Vector((0,-.049,.039)),b,c-Vector((0,-.05,.038))],[(0,1,2),(0,2,3)],m['Leaf'],width=0))
  prev=q
lamp(1,(-7.40,-12.17,2.61)); lamp(2,(-7.25,5.97,2.28))
lamp(3,(-7.60,9.12,6.01));lamp(4,(4.53,-12.23,2.42))
for x,y,z,h in [(-7.4,-12.17,2.61,2.80),(-7.25,5.97,2.28,2.43),(-7.6,9.12,6.01,6.27),(4.53,-12.23,2.42,2.61)]:
 H('i_fixture','Bolted fixture hangs from actual header',(x,y,z+.10),(x,y,h),.052)
R={
 'entrance':[[-7.51,-21.9,0],[-7.51,-11.1,.012],[-7.51,-6.56,.012]],
 'relay_room':[[-5.06,-5.39,.012],[-5.06,4.47,.012],[-7.44,4.81,.012],[-7.44,8.95,.012],[-7.42,12.02,.012]],
 'upper_watch':[[-7.51,-8.75,.012],[-7.53,-5.93,.012],[-7.53,1.242,3.84],[-7.53,7.78,3.84],[-7.53,11.22,3.84],[-7.53,13.90,3.84]],
 'yard_link':[[4.68,-19.08,0],[4.68,-11.14,.012],[4.68,-5.97,.012],[8.17,-4.43,.012],[12.93,-1.49,.012],[12.94,5.1,.012]],
 'equipment_lane':[[13.58,-19.17,0],[15.52,-14.22,0],[15.52,-3.24,0],[15.52,3.12,0],[15.52,11.37,0],[15.52,17.29,0]]
}
C=[{'name':'relay room dry cache','xyz':[-7.42,12.02,.012],'clear':[1.15,1.20]},{'name':'upper slit lookout kit','xyz':[-7.53,13.90,3.84],'clear':[1.14,1.12]},{'name':'yard service cache','xyz':[15.52,17.29,0],'clear':[1.10,1.12]}]

# Supported tie-in tower at east front: a very different urban section from the tank yard.
for x in (11.03,13.95):
 for y in (-11.76,-7.34):
  B('s_tiebearing','Full-height concrete post on new cast shoe',(x,y,2.69),(.64,.69,5.38),'Ribbed')
  B('s_tiebearing','Steel transfer shoe visibly lands on post',(x,y,5.36),(.84,.80,.34),'Steel')
for a,b,c,d,z in [(10.61,14.70,-12.17,-7.05,5.51),(10.94,14.75,-11.89,-7.13,8.87),(11.53,14.54,-11.28,-7.88,10.29)]:
 F('s_tievol','Real face corner cutback on supported plates',a,b,c,d,z,.24,'Concrete')
for x,y0,y1,z,h in [(10.73,-12.09,-7.13,5.50,3.30),(14.60,-12.09,-7.11,5.50,3.31),(11.64,-11.24,-7.92,8.80,1.56),(14.43,-11.24,-7.92,8.80,1.59)]:
 W('s_tievol','Steel-clad high stepping return','Y',x,y0,y1,z,h,'Metal',.23)
for y in (-12.01,-7.22):
 for x,z,h in [(11.38,5.53,3.30),(14.03,5.53,3.30)]:
  B('s_tievol','Deep real casement sides anchored to old steel',(x,y,z+h*.5),(.85,.37,h),'Panel')
 W('s_tievol','Sat weathered steel back of old vent opening','X',y+.22,11.10,14.5,5.5,3.28,'Dark',.20)
 for j in range(10):
  B('s_tiegrill','Dark depth through separated salvaged louver vanes',(12.7,y-.14,6.1+j*.205),(2.74,.29,.072),'Worn')
 B('s_tievol','Warped exterior rain lip sets old surface depth',(12.69,y-.31,8.58),(3.87,.78,.17),'Steel')
for x,zz in [(11.68,10.1),(13.03,10.31),(14.2,10.3)]:
 H('s_tievol','Bent scaffold fin rising from north shoulder',(x,-11.11,9.03),(x+.12,-11.17,zz+.29),.101)
for j in range(5):
 z=3.41+j*.978
 H('s_tiepower','Cable saddle clamps terminate on actual utility shaft',(13.99,-12.16,z),(14.64,-12.46,z),.089,'Worn')
for x in (14.01,14.27,14.52):
 H('s_tiepower','Disconnected visual cable runs held by actual wall clamps',(x,-12.35,2.51),(x,-12.36,8.59),.048,'Dark')
for j in range(9):
 x=11.65+j*.265;p=(x,-12.31,8.56)
 for i in range(1,7):
  q=Vector((x+.072*math.sin(i+j*.9),-12.37,8.56-i*(.155+.022*(j%3))))
  H('s_tiefoliage','Growth descends from corroded metal seam',p,q,.021,'Leaf')
  for k in (-1,1):
   b=q+Vector((.126*k,-.053,-.15));c=(q+b)*.5
   G.setdefault('s_tiefoliage',[]).append(part('Two-channel uneven runoff leaf',[q,c+Vector((0,-.043,.029)),b,c-Vector((0,-.049,.025))],[(0,1,2),(0,2,3)],m['Leaf'],width=0))
  p=q

meshes={}
for n,v in G.items():
 gs=[];q=[];t=0
 for o in v:
  count=triangle_count([o])
  if t+count>13600 and q:gs.append(q);q=[];t=0
  q.append(o);t+=count
 if q:gs.append(q)
 for i,z in enumerate(gs):
  o=merge_role(z,n if len(gs)==1 else n+'_'+str(i+1));clean(o);meshes[o.name]=o
tris={n:triangle_count([o]) for n,o in meshes.items()};assert all(0<t<17000 for t in tris.values())
for kind in ('shell','interior'):
 obs=[o for n,o in meshes.items() if (n.startswith('s_'))==(kind=='shell')]
 bpy.ops.object.select_all(action='DESELECT')
 for o in obs:o.select_set(True)
 bpy.context.view_layer.objects.active=obs[0]
 bpy.ops.export_scene.fbx(filepath=str(out/('nailbank_substation_'+kind+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',path_mode='RELATIVE',embed_textures=False,add_leaf_bones=False)
roll=random.Random(69).random();mf={'units':'meters','unit_scale':1,'axis_up':'Z','plot_m':[48,48],'floor_count':2,'basement':{'chance':.55,'seed':69,'roll':roll,'included':roll<.55},'origin':[0,0,0],'triangles_by_object':tris,'doors':PP,'lights':L,'tread_samples':T,'walking_paths':R,'chest_slots':C}
(out/'manifest.json').write_text(json.dumps(mf,indent=2),encoding='utf8')
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=12;s.cycles.use_denoising=True;s.render.resolution_x=1050;s.render.resolution_y=730;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX'
world=bpy.data.worlds.new('Cool smog');s.world=world;world.use_nodes=True;bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.28,.37,.32,1);bg.inputs[1].default_value=.48
def area(n,p,q,e,w,col):
 d=bpy.data.lights.new(n,'AREA');d.energy=e;d.size=w;d.color=col;o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(q)-o.location).to_track_quat('-Z','Y').to_euler()
area('Cool overcast outside high bay',(10,-27,32),(2,-4,4),29200,30,(.86,.96,.90))

for la in L:
 x,y,z=la['xyz'];area('Attached practical local throw',(x,y,z-.075),(x-.15,y+.92,z-2.62),168,.55,(1,.91,.69))
B('review','Outer wet pavement scene only',(0,0,-.275),(160,160,.057),'Road')
cam=bpy.data.cameras.new('Review');co=bpy.data.objects.new('Review',cam);s.collection.objects.link(co);s.camera=co
def view(fn,p,q,l,ortho=0):
 co.location=p;co.rotation_euler=(Vector(q)-co.location).to_track_quat('-Z','Y').to_euler();cam.type='ORTHO' if ortho else 'PERSP'
 if ortho:cam.ortho_scale=ortho
 else:cam.lens=l
 s.render.filepath=str(out/fn);bpy.ops.render.render(write_still=True)
view('preview_01_street_bay_and_overhang.png',(20,-31,1.68),(1.4,-1.9,4.49),29)
view('preview_02_physical_cable_silhouette_and_yard.png',(32,-33,15.8),(7.2,4.83,3.43),31)
view('preview_03_ground_relay_room.png',(-7.55,9.77,1.55),(-9.13,14.0,1.02),23)
view('preview_04_stair_wet_entry.png',(-7.51,-9.55,1.67),(-7.53,.95,4.07),24)
view('preview_05_watchroom.png',(-7.53,11.1,5.47),(-12.8,13.38,4.72),24)
for n,o in meshes.items():
 if n.startswith(('s_roof','s_lowerroof','s_crown')):o.hide_render=True
view('preview_06_plan_cut.png',(0,0,53),(0,0,0),30,48)
print('NAILBANK69',len(tris),sum(tris.values()),max(tris.values()),flush=True)