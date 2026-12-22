import bmesh
import math,random,json,hashlib,shutil
from pathlib import Path
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
out=D/'candidate_r3'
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
















# Lantern Court Civic Landmark.
rng=random.Random(7010);s=bpy_init();m={k:mat(k,k) for k in matspec}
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
 x,y,z=p;name=f'Lantern_{i:02d}_Court'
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



# Lantern Court: three inhabited levels around one open dark lightwell, no suburban form.
F('s_ground','Street apron and common base',-23.6,23.6,-23.45,23.46,0,.30,'Road')
F('i_floor','Courtyard and arcade grade slab',-18,18,-13,17.9,.014,.18)
for x in (-18,18):
 W('s_shell','Perimeter panel return grounded into wet courtyard datum','Y',x,-12.95,17.85,0,3.66,'Ribbed',.44)
W('s_shell','Exterior rear wall of stacked bays','X',17.72,-18,18,0,3.7,'Concrete')
portal('s_shell','Wide arcade portal set into masonry-free concrete frame','X',-12.94,-18,18,0,3.71,[('Court_Entry',-4.06,4.14,2.96),('Service_Street',-14.03,-10.51,2.61),('Shutter_Street',11.74,15.58,2.61)],'Concrete')
for d in [(-17.7,-7.45,-1.646,16.92),(7.77,17.32,-4.65,16.92),(-7.46,7.78,7.87,16.92)]:
 F('i_deck','Horseshoe upper gallery retains open courtyard relief',*d,3.84,.27,'Concrete')
for d in [(-17.15,-8.31,.42,14.93),(9.22,16.74,7.972,15.34),(-8.33,9.23,8.70,15.31)]:
 F('i_upperdeck','Third storey slum scaffolding lands on lower bearing',d[0],d[1],d[2],d[3],7.68,.25,'Concrete')
for z,legs in [(3.84,[(-7.53,-1.62,7.75),(7.92,-4.61,7.76)]),(7.68,[(-8.41,.45,8.57),(9.31,8.02,8.66)])]:
 for x,a,b in legs:
  H('i_guard','Courtyard inner rail continuous and physically modeled',(x,a,z+.96),(x,b,z+.96),.072)
  for i in range(5):
   q=a+(b-a)*i/4;H('i_guard','Rooted true gallery stanchion',(x,q,z),(x,q,z+.97),.055)
 yz=7.93 if z<5 else 8.79
 H('i_guard','Transverse guard no hidden walls',( -7.5 if z<5 else -8.42,yz,z+.96),(7.89 if z<5 else 9.36,yz,z+.96),.075)
 for x in (-6,-3,0,3,6):H('i_guard','Embedded guard post',(x,yz,z),(x,yz,z+.97),.055)
for x,y in [(-17.36,-1.42),(-7.72,-1.42),(-17.5,5.75),(-7.69,6.19),(7.97,-4.49),(17.0,-4.48),(7.97,6.14),(17.0,6.15),(8.23,14.61),(17.15,14.69),(-7.67,14.51),(-17.12,14.52)]:
 B('s_bearing','Grounded interlocked two-storey courtyard pier',(x,y,1.81),(.46,.63,3.60),'Ribbed')
 H('s_bearing','Oblique external riser shoes below balcony',(x,y,2.73),(x-.46,y+.54,3.66),.173)
for x,y in [(-16.07,.63),(-9.2,.91),(-16.10,8.67),(-8.79,8.42),(10.18,8.18),(16.11,8.12),(-7.9,14.46),(9.82,14.32)]:
 B('s_upperbear','Spliced visible upper room bearing posts',(x,y,5.64),(.46,.48,3.56),'Ribbed')
 H('s_upperbear','Weld-on load seat against reclaimed concrete panel',(x,y,6.82),(x+.42,y+.38,7.53),.13)
# Shared kitchen opens at grade from the central shaft. Quiet communal office on second.
portal('i_kitchen','Room-width kitchen masonry-free wall','X',10.14,-17.94,17.87,.014,3.59,[('Kitchen_Arch',-2.87,2.93,2.52)],'Plaster')
portal('i_office','Weathered office threshold in the back upper walk','X',12.48,-17.57,17.24,3.84,3.56,[('Office_Gallery_Door',-2.76,2.68,2.39)],'Concrete')
portal('i_third','Top level community listening room threshold','X',12.39,-16.95,16.67,7.68,3.29,[('Roof_Watch',-3.18,3.21,2.33)],'Panel')
stairs(-12.27,-8.818,0,'Arcade_To_Gallery')
stairs(12.71,.8,3.84,'Gallery_To_Top')
# Structural enclosing skins varied by age and recession across the upper wings.
for x,y0,y1,k in [(-17.91,-1.62,16.97,'Ribbed'),(17.60,-4.66,16.98,'Panel')]:
 W('s_second','Old courtyard flank outer walls preserve usable roof', 'Y',x,y0,y1,3.84,3.62,k,.43)
for x,y0,y1,k in [(-17.23,.44,15.07,'Metal'),(16.98,7.96,15.33,'Ribbed')]:
 W('s_third','Nonuniform highest walls stair-step in plan','Y',x,y0,y1,7.68,3.58,k,.42)
W('s_second','Rear top-level screen end', 'X',16.97,-17.90,17.58,3.84,3.58,'Concrete')
W('s_third','Retained third parapet around enclosed room','X',15.32,-17.14,16.95,7.68,3.48,'Panel')
for x,y,z,w,h in [(-15.5,-1.23,5.55,4.8,2.91),(-8.9,-1.11,5.62,2.78,2.68),(11.28,-4.80,5.52,5.48,2.63),(16.04,-4.8,5.51,2.89,2.34),(-14.7,.62,9.14,4.78,2.59),(-9.76,.64,9.18,3.38,2.49),(10.24,8.12,9.23,1.82,2.87),(15.60,8.04,9.37,2.52,2.56)]:
 B('s_frontrooms','Deeply set former flats and new panel fascia top before shaft',(x,y,z),(w,.49,h),'Panel' if x>0 else 'Metal')
 for j in range(2):
  xx=x+(-.23 if j==0 else .24)*w
  B('s_frontrooms','Shadowed attached upper window reveal',(xx,y-.29,z+.14),(w*.37,.23,.86),'Dark')
  B('s_frontrooms','Individual worn returned concrete sill',(xx,y-.45,z-.32),(w*.39,.63,.094),'Steel')
  for i in range(4):
   B('s_frontrooms','Rail-fixed patch shutter bar',(xx-w*.12+i*w*.08,y-.5,z+.12),(.042,.064,.77),'Worn')
  if (j+int(x))%4==1:B('s_frontrooms','Boarded rare pane with worn panel and steel screws',(xx,y-.52,z+.11),(w*.32,.103,.71),'Worn')
# Roof patch geometry covers volumes where support exists, never spans across open court.
for j,(a,b,c,d,z) in enumerate([(-17.62,-8.05,.24,8.63,11.33),(-17.52,-8.05,8.56,15.21,11.62),(-8.10,2.81,9.03,15.32,11.55),(2.80,16.98,9.02,15.59,11.38),(9.18,16.99,7.53,9.02,11.52)]):
 for ii in range(4):
  x=a+(b-a)*(ii+.5)/4
  if j in (1,3) and ii==2:continue
  o=B('s_roof','Loft patched roof remnants held via actual transverse members',(x,(c+d)/2,z+(ii%2)*.085),((b-a)/4-.02,d-c,.20),'Metal');o.rotation_euler.x=.055*(j%3-1)
  H('s_roof','Load path visible below failed bolt-down plate',(x,c,z-.19),(x,d,z-.19),.13)
for x,y,z in [(-14.07,3.9,11.53),(12.01,12.04,11.52)]:
 B('s_util','Reclaimed tank platform balanced on joined girders',(x,y,z), (2.54,2.25,.18),'Steel')
 for xx in (x-.83,x+.83):
  H('s_util','Bolted roof post attached into raked crown',(xx,y,z+.09),(xx,y,z+.57),.139)
 o=cyl('Old sealed rain barrel',(x,y,z+1.37),.79,1.61,m['Worn'],n=32);G.setdefault('s_util',[]).append(o)
 for zz in (z+.62,z+2.15):
  o=cyl('Raised vessel cap flange',(x,y,zz),.84,.113,m['Steel'],n=32);G['s_util'].append(o)
for (a,b,z) in [(-16.93,-12.12,4.1),(-11.8,-7.79,3.83),(-5.5,4.96,4.47),(5.18,10.74,4.23),(10.78,17.91,3.88)]:
 B('s_arcade','Overhanging sheltered civic arcade fascia',((a+b)/2,-13.89,z),(b-a,2.42,.24),'Metal' if a<0 else 'Worn')
 for x in (a+.28,b-.29):H('s_arcade','Arcade support bracket tucked to wall',(x,-13.05,z-.71),(x,-14.91,z-.08),.15)
B('s_blade','Original communal sign carcass',(-4.72,-14.04,3.37),(.16,1.60,2.57),'Worn')
H('s_blade','Blade bolted into covered approach jamb',(-4.72,-12.83,4.29),(-4.72,-14.88,4.29),.15)
for j in range(5):
 z=4.27-.41*j
 H('s_blade','Invented community strokes carved off plate',(-4.817,-14.50,z),(-4.817,-13.41,z-.16),.069,'Plaster')
 H('s_blade','Rotated small inlaid character joint',(-4.817,-14.1,z+.13),(-4.817,-14.20,z-.28),.052,'Plaster')
# Shared kitchen and common space: light clear through-center, activity at the sides.
for x,y in [(-8.0,13.88),(-4.47,15.83),(7.38,14.99),(10.98,14.97)]:
 B('i_kitchen_props','Fixed salvaged counter modules against communal wall',(x,y,.48),(2.63,.73,.94),'Panel')
 B('i_kitchen_props','Returned oxidized steel kitchen slab edge',(x,y,.94),(2.70,.83,.133),'Steel')
donor('metal_office_desk','i_donor_desk',(-8.7,14.30,4.34),(1.82,.91,1.0))
donor('painted_wooden_chair_01','i_donor_seat',(-6.12,14.37,4.33),(.53,.61,.98))
# Water and tree clustered on east of the open courtyard, with physical root flex.
F('i_water','Off-route cracked planters retain dark standing water',3.83,6.48,-1.41,4.94,.036,.035,'Water')
for x in (3.80,6.51):W('i_planter','Raised irregular planter side with strip plate','Y',x,-1.43,5.01,.014,.40,'Concrete',.18)
for y in (-1.43,5.01):W('i_planter','Inner root bed cap','X',y,3.74,6.52,.014,.38,'Concrete',.18)
prev=(5.44,1.96,.44)
for p,r in [((5.13,1.93,1.37),.30),((5.56,2.07,2.78),.26),((5.27,1.98,4.82),.19),((4.87,2.14,6.2),.12)]:
 H('i_tree','Old tree avoids dry courtyard walking strip',prev,p,r,'WoodFlat');prev=p
for j in range(13):
 ang=j*.78;p=Vector((5.3,2.01,3.55+(j%6)*.412));q=p+Vector((math.cos(ang)*.77,math.sin(ang)*.63,1.10))
 H('i_tree','Branch length shifts outline and actual attachment',p,q,.062,'WoodFlat')
 for k in range(5):
  b=q+Vector((.12*k*math.cos(ang+.2),.14*math.sin(ang),.04*k)); c=b+Vector((.24*math.cos(k),.22*math.sin(k),.075))
  G.setdefault('i_tree',[]).append(part('Separate root canopy leaves',[b,(b+c)*.5+Vector((0,.071,.063)),c,(b+c)*.5-Vector((0,.071,.04))],[(0,1,2),(0,2,3)],m['Leaf'],width=0))
for i,(x,y,z) in enumerate([(-16,-15.1,4.02),(-15.7,-15.03,4.04),(-9.3,-14.99,3.74),(-5.8,-15.13,4.42),(5.87,-15.08,4.22),(13.03,-15.07,3.86),(-8.17,6.30,7.62),(8.28,6.30,3.81),(-15.28,.59,11.29),(10.04,7.8,11.33)]):
 p=(x,y,z)
 for j in range(1,9):
  q=Vector((x+.13*math.sin(j*.8+i),y-.074,z-j*(.17+.015*(i%4))))
  H('s_growth','Root-like stems walk down real seams',p,q,.024,'Leaf')
  for k in (-1,1):
   b=q+Vector((.17*k,-.081,-.16));c=(b+q)*.5
   G.setdefault('s_growth',[]).append(part('Separate draped growth leaf',[q,c+Vector((0,-.052,.047)),b,c-Vector((0,-.054,.037))],[(0,1,2),(0,2,3)],m['Leaf'],width=0))
  p=q
lamp(1,(0,-12.89,2.83));lamp(2,(0,10.08,2.40));lamp(3,(0,12.42,6.08));lamp(4,(0,12.31,9.89))
for x,y,z,h in [(0,-12.89,2.83,3.08),(0,10.08,2.40,2.58),(0,12.42,6.08,6.25),(0,12.31,9.89,10.12)]:
 H('i_fixture','Local housing fixed to framed lintel',(x,y,z+.11),(x,y,h),.063)
R={
 'arcade_entry':[[-.1,-21.55,0],[-.1,-11.44,.014],[-.1,-8.03,.014],[-.1,-2.84,.014]],
 'court_kitchen':[[-.1,-8.03,.014],[-.1,2.16,.014],[-.1,9.13,.014],[-.1,11.32,.014],[-.1,15.04,.014]],
 'gallery_west':[[-4.15,-10.04,.014],[-12.27,-10.02,.014],[-12.27,-8.818,.014],[-12.27,-1.646,3.84],[-12.27,9.57,3.84],[-9.92,10.49,3.84],[-.18,10.53,3.84],[-.18,14.91,3.84]],
 'upper_east':[[-.18,10.50,3.84],[12.71,10.5,3.84],[15.01,10.5,3.84],[15.01,7.56,3.84],[15.01,.14,3.84],[12.71,.11,3.84],[12.71,.80,3.84],[12.71,7.972,7.68],[12.71,10.22,7.68],[.09,10.22,7.68],[.09,14.55,7.68]]
}
C=[{'name':'dry shared prep','xyz':[-.14,15.03,.014],'clear':[1.14,1.2]},{'name':'gallery archive','xyz':[-.18,14.91,3.84],'clear':[1.14,1.14]},{'name':'lighthouse lookout','xyz':[.09,14.50,7.68],'clear':[1.15,1.11]}]

# Reclaimed shrine-cistern sheltered beside court, never in centerline.
for x in (-6.73,-3.78):
 B('i_civic','Dry shrine wall post on painted footing',(x,5.06,1.29),(.38,.44,2.58),'Ribbed')
 H('i_civic','Back triangulated shrine mount to footing',(x,5.03,2.43),(x,6.79,1.98),.12)
B('i_civic','Low civic water bench under the improvised shade',(-5.26,5.75,.45),(2.82,1.46,.88),'Concrete')
B('i_civic','Inset backing for dead hand painted civic panel',(-5.24,5.34,1.72),(2.69,.21,1.40),'Panel')
B('i_civic','Cast recycled sill under bent awning',(-5.27,5.62,2.52),(3.18,1.47,.155),'Worn')
for i in range(5):
 x=-6.31+i*.50
 H('i_civic','Hand carved original shrine dash, nonemisive',(x,5.22,2.04),(x+.34,5.22,1.87),.046,'Plaster')
 H('i_civic','Broken original stem in repaired frame',(x+.18,5.22,2.12),(x+.17,5.22,1.63),.038,'Plaster')
for z,a,b,y in [(3.84,-17.56,-13.62,-1.51),(3.84,-10.92,-7.55,-1.51),(3.84,7.89,17.22,-4.52),(7.68,-17.03,-8.40,.52),(7.68,9.32,11.34,8.0),(7.68,14.07,16.62,8.0)]:
 H('i_guard','Rusted protected void edge follows actual slab',(a,y,z+.95),(b,y,z+.95),.072)
 for i in range(4):
  x=a+(b-a)*i/3;H('i_guard','Drilled edge stanchion',(x,y,z),(x,y,z+.96),.056)
for i in range(24):
 t=i*(math.tau/24);v=Vector((5.13,2.1,4.32+.7*math.sin(t*3)))
 b=v+Vector((math.cos(t)*(.63+(i%3)*.13),math.sin(t)*(.55+(i%4)*.12),.44))
 H('i_tree','Dense local regrowth on existing main fork',v,b,.025,'Leaf')
 for j in range(4):
  p=b+Vector((.14*math.cos(j+t),-.11*math.sin(j+t),j*.097));q=p+Vector((math.cos(t)*.24,math.sin(t)*.22,-.11))
  g=(p+q)*.5;G.setdefault('i_tree',[]).append(part('Regrowth leaf pinned to actual branch overlap',[p,g+Vector((.05,-.043,.053)),q,g-Vector((.07,-.043,.03))],[(0,1,2),(0,2,3)],m['Leaf'],width=0))
for y in (1.21,7.15,10.01):
 for x in (-17.15,17.51):
  B('s_facutil','Elevated utility housing on lined concrete court walls',(x,y,4.74),(.68,1.72,.61),'Worn')
  H('s_facutil','Fastened drain downward from reworked roof joint',(x,y,5.13),(x,y,3.17),.072,'Steel')

# Every façade cassette has visible brackets at its actual slab edge (initial preview exposed shadow gaps).
for x,y,z,w,h,deck in [(-15.5,-1.23,5.55,4.8,2.91,3.84),(-8.9,-1.11,5.62,2.78,2.68,3.84),(11.28,-4.80,5.52,5.48,2.63,3.84),(16.04,-4.8,5.51,2.89,2.34,3.84),(-14.7,.62,9.14,4.78,2.59,7.68),(-9.76,.64,9.18,3.38,2.49,7.68),(10.24,8.12,9.23,1.82,2.87,7.68),(15.60,8.04,9.37,2.52,2.56,7.68)]:
 for xx in (x-w*.28,x+w*.28):
  B('s_cass_support','Slab seated cassette socket',(xx,y+.27,deck+.032),(.27,.59,.13),'Steel')
  top=max(deck+.22,z-h*.5+.27)
  H('s_cass_support','Preformed post makes old thin skin actually bear',(xx,y+.29,deck),(xx,y+.23,top),.151)
  H('s_cass_support','Plate bent behind louver lower lip',(xx,y+.27,deck+.11),(xx,y-.28,top),.086)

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
 bpy.ops.export_scene.fbx(filepath=str(out/('lantern_court_'+kind+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',path_mode='RELATIVE',embed_textures=False,add_leaf_bones=False)
roll=random.Random(70).random();mf={'units':'meters','unit_scale':1,'axis_up':'Z','plot_m':[48,48],'floor_count':3,'basement':{'chance':.45,'seed':70,'roll':roll,'included':roll<.45},'origin':[0,0,0],'triangles_by_object':tris,'doors':PP,'lights':L,'tread_samples':T,'walking_paths':R,'chest_slots':C}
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
view('preview_01_community_arcade_street.png',(-24.6,-36.0,1.82),(0,-3.3,6.02),31)
view('preview_02_stacked_terrace_court.png',(36.3,-34.9,23.3),(0,2.5,5.80),33)
view('preview_03_courtyard_lookback.png',(1.79,6.11,1.69),(-8.89,-3.65,4.55),24)
view('preview_04_west_stair.png',(-12.27,-10.81,1.71),(-12.27,-1.40,4.42),23)
view('preview_05_shared_upper_gallery.png',(3.5,10.58,5.53),(-9.81,8.4,4.87),23)
view('preview_06_grade_shared_kitchen.png',(.9,11.23,1.60),(6.75,15.04,.89),23)
view('preview_08_shrine_route.png',(-.4,1.74,1.67),(-4.75,5.48,1.30),23)
for n,o in meshes.items():
 if n.startswith(('s_roof','s_util')):o.hide_render=True
view('preview_07_court_plan_cut.png',(0,0,53),(0,0,0),30,48)
print('LANTERN70',len(tris),sum(tris.values()),max(tris.values()),flush=True)