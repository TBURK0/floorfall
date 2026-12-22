import bmesh
import math,random,json,hashlib,shutil
from pathlib import Path
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
out=D/'candidate_r5_art'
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
















# Siltgate Fuel Depot, enclosed dead equipment and guarded upper service.
rng=random.Random(6810);s=bpy_init();m={k:mat(k,k) for k in matspec}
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
 x,y,z=p;name=f'Lantern_{i:02d}_Depot'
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



# Drainstack Flats, three inhabited levels on narrow twin party walls.
F('s_base','Plot slab',-11.8,11.8,-11.9,11.8,0,.23,'Road')
F('i_floor','Ground interior slab',-9.8,9.8,-7.7,8.8,.01,.16)
portal('s_front','Returned concrete storefront','X',-7.7,-9.8,9.8,0,3.67,[('CourtEntry',-1.65,1.65,2.51),('LeftFlat',-8.8,-6.45,2.4)],'Concrete')
for x in (-9.8,9.8):W('s_party','Thick enclosed party wall','Y',x,-7.68,8.7,0,11.21,'Ribbed',.38)
for z in (0,3.84,7.68):W('s_rear','Retained rear frame','X',8.68,-9.8,9.8,z,3.58,'Concrete')
for z,cut in [(3.84,-5.1),(7.68,5.15)]:
 for x0,x1,y0,y1 in [(-9.61,-2.12,-7.66,8.67),(2.11,9.61,-7.66,8.67),(-2.13,2.12,2.07,8.67)]:
  if x0<cut<x1:
   for a,b,c,d in [(x0,cut-1.37,y0,y1),(cut+1.37,x1,y0,y1),(cut-1.37,cut+1.37,y0,-2.40),(cut-1.37,cut+1.37,4.773,y1)]:
    F('i_upper','Structural deck with actual stair slot',a,b,c,d,z,.23)
  else:F('i_upper','Separate side deck width leaves open lightwell',x0,x1,y0,y1,z,.23)
 for x in (-2.14,2.14):
  H('i_guard','Walkway rail through actual courtyard void',(x,-7.62,z+.96),(x,2.03,z+.96),.066)
  for y in (-7.55,-4,-1,1.96):H('i_guard','Floor-anchored post',(x,y,z),(x,y,z+.96),.052)
 H('i_guard','Rail along U return',(-2.14,2.11,z+.96),(2.14,2.11,z+.96),.064)
 for x in (-8.7,-2.6,2.6,8.7):
  H('s_bear','Pier supports layered slab edge',(x,2.36,z-3.84),(x,2.36,z-.10),.286)
  H('s_bear','Bracket ties slab underside to pier',(x,2.36,z-.79),(x,3.0,z-.11),.145)
stairs(-5.1,-2.40,0,'West_A')
stairs(5.15,-2.40,3.84,'East_B')
for z in (0,3.84,7.68):
 portal('i_rooms','Service flat partition under salvaged steel lintel','X',6.15,-9.57,9.57,z+.01 if not z else z,3.40,[('WestDoor'+str(z),-6.6,-3.45,2.36),('EastDoor'+str(z),3.55,6.75,2.36)],'Plaster')
 for x in (-8.21,8.11):
  B('i_flatprops','Recovered kitchen box with real toe clearance',(x,7.80,z+.48),(1.50,.64,.94),'Panel')
  B('i_flatprops','Worn returned service worktop',(x,7.80,z+.99),(1.58,.69,.12),'Worn')
for level,z in enumerate((3.84,7.68)):
 for a,b in [(-9.60,-7.22),(-7.07,-4.28),(-4.13,-2.13),(2.12,4.77),(4.93,7.21),(7.37,9.63)]:
  y=-7.62+(int(abs(a)*10)%4)*.10
  W('s_cassettes','Panel spandrel grounded from slab','X',y,a,b,z,1.03,'Concrete',.40)
  W('s_cassettes','Dark backed window recess','X',y+.14,a+.21,b-.18,z+1.03,1.39,'Dark',.22)
  W('s_cassettes','Returned top pair beam','X',y,a,b,z+2.42,1.11,'Panel',.40)
  for xx in (a+.12,b-.12):
   B('s_cassettes','Cast jamb full thickness', (xx,y,z+1.72),(.24,.61,1.48),'Ribbed')
   H('s_cassettes','Angle holds real projecting sill',(xx,y,z+.81),(xx,y-.56,z+1.04),.083)
  B('s_cassettes','Projecting sill',((a+b)/2,y-.30,z+1.05),(b-a,.68,.11),'Steel')
  for i in range(3 if not (level==0 and a==4.93) else 1):
   B('s_cassettes','Salvaged shutter follows actual window depth',((a+b)/2,y-.23,z+1.30+i*.29),(b-a-.43,.094,.059),'Worn')
for x,y,z in [(-7.31,-7.70,5.62),(8.27,-7.59,9.76)]:
 donor('exterior_aircon_unit','s_donor_ac',(x,y-.35,z),(1.06,.57,.53))
 for xx in (x-.34,x+.34):H('s_cassettes','AC bearing beneath real recess',(xx,y+.14,z-.48),(xx,y-.53,z-.25),.118)
donor('electric_stove','i_donor_stove',(-7.73,7.55,.48),(.65,.70,.94))
for i,(a,b) in enumerate([(-9.91,-6.00),(-6.00,-2.10),(2.10,5.63),(5.67,9.90)]):
 o=B('s_roof','Asymmetric patched lean roofs leave middle open',((a+b)/2,.50,11.38+.14*(i%3)),(b-a,16.72,.18),'Metal')
 o.rotation_euler.x=.037*(-1 if i%2 else 1)
 for x in (a+.14,b-.14):H('s_roof','Channel fastened into party walls',(x,-7.72,11.26),(x,8.6,11.28),.13)
for x in (-8.9,8.5):
 for y in (-5.9,-3.15,5.2):
  H('s_service','Clamped trunk pipe stepped along adjacent facade',(x,y,1.21),(x+.24,y,7.6),.093,'Worn')
for i,(a,b,z) in enumerate([(-9.84,-3.8,3.73),(-3.80,2.80,3.68),(2.89,9.20,3.46)]):
 B('s_awning','Broken shadow band under occupied wall',((a+b)/2,-8.58,z),(b-a,1.81,.145),'Worn')
 for x in (a+.24,b-.25):H('s_awning','Real shade support buried in concrete',(x,-7.65,z-.72),(x,-9.18,z-.065),.13)
B('s_blade','Faded nonemissive sign',(-2.03,-8.42,2.66),(.13,1.46,1.77),'Worn')
H('s_blade','Bracket to concrete lintel',(-2.03,-7.67,3.26),(-2.03,-9.11,3.26),.091)
for i in range(3):
 z=3.22-i*.39
 H('s_blade','Original cut strokes',(-2.105,-8.86,z),(-2.105,-8.02,z-.105),.042,'Plaster')
 H('s_blade','Glyph splice',(-2.105,-8.50,z+.09),(-2.105,-8.56,z-.26),.034,'Plaster')
for i,(x,y,z) in enumerate([(-8.8,-8.94,3.71),(-3.95,-9.21,3.71),(2.96,-9.28,3.45), (7.6,-8.96,3.47),(-2.22,1.98,7.67),(2.18,1.78,7.63)]):
 p=(x,y,z)
 for j in range(1,9):
  q=Vector((x+.12*math.sin(i+j*.78),y-.055,z-.185*j));H('s_growth','Wet trailing vine holding to concrete',p,q,.022,'Leaf')
  for k in (-1,1):
   b=q+Vector((k*.15,-.052,-.12));c=(q+b)*.5
   G.setdefault('s_growth',[]).append(part('Nonfloating individual leaf',[q,c+Vector((0,-.045,.043)),b,c-Vector((0,-.05,.037))],[(0,1,2),(0,2,3)],m['Leaf'],width=0))
  p=q
for i,p in enumerate([(0,-7.67,2.40),(-5.0,6.11,2.25),(-5.07,6.015,5.97),(-5.14,6.13,9.90)],1):
 lamp(i,p);H('i_fixture','Fixture ties into lintel',p,(p[0],p[1],p[2]+.25),.045)
R={'ground':[ [0,-11.0,0],[0,-6.50,.01],[0,4.9,.01],[-5.10,5.4,.01],[-5.10,7.92,.01]],
 'west_stair':[[0,-5.91,.01],[-5.10,-4.91,.01],[-5.1,-2.40,.01],[-5.1,4.773,3.84],[-5.1,5.38,3.84],[-5.1,7.92,3.84]],
 'east_stair':[[-5.1,5.13,3.84],[7.52,5.18,3.84],[7.52,-3.02,3.84],[5.15,-3.02,3.84],[5.15,-2.4,3.84],[5.15,4.773,7.68],[5.15,5.24,7.68],[5.15,7.92,7.68]]}
C=[{'name':'West grade','xyz':[-5.1,7.9,.01]},{'name':'Middle archive','xyz':[-5.1,7.9,3.84]},{'name':'Upper porch','xyz':[5.15,7.9,7.68]}]
assert all('brick' not in str(v).lower() for v in matspec.values())

for x,z in [(-5.1,3.84),(5.15,7.68)]:
 for xx in (x-1.40,x+1.40):
  H('i_slotguard','Top-deck guard beside cut stairwell',(xx,-2.42,z+.94),(xx,4.69,z+.94),.063)
  for y in (-2.42,-.12,2.26,4.69):H('i_slotguard','Slot guard post ties to deck',(xx,y,z),(xx,y,z+.94),.049)
 H('i_slotguard','Guard closes nonarrival edge only',(x-1.41,-2.43,z+.94),(x+1.41,-2.43,z+.94),.064)
for x in (-8.52,-5.98):
 B('s_retrofit','Recovered skirt assembly anchored into front start',(x,-7.78,7.96),(.23,.50,.81),'Concrete')
 H('s_retrofit','Angular shelf support at attached cassette',(x,-7.60,7.88),(x,-8.71,8.70),.14)
B('s_retrofit','Offset edged rain tray casts proper recess shadow',(-7.25,-8.28,8.72),(3.31,1.46,.19),'Worn')
for i in range(5):B('s_retrofit','Desaturated repair flashing gives unique profile',(-8.47+i*.51,-8.96,8.70),(.43,.16,.177),'Steel')
for x in (5.91,7.7):
 B('s_roofroom','Lifted base connects metal roof plant into beam',(x,-.96,11.76),(.35,1.72,.31),'Steel')
B('s_roofroom','Set-back salvaged condenser gives opposing crown',(6.80,-.96,12.46),(2.61,1.56,1.28),'Panel')
for j in range(6):B('s_roofroom','Deep dark louver edges on condenser',(6.80,-1.78,12.03+j*.156),(2.25,.17,.050),'Steel')

# West upper household threshold: preserve main entry at x=-5.1.
for x in (-6.46,-3.59):
 B('i_house','Returned irregular salvage door jamb', (x,6.06,4.89),(.16,.58,2.10),'Worn')
 H('i_house','Mechanical casing shoe to lintel',(x,5.97,5.79),(x,6.30,6.13),.079)
B('i_house','Shared shallow lintel at salvaged flat entrance',(-5.07,6.04,6.105),(2.96,.57,.114),'Panel')
H('i_house','Curtain rod anchored inside right jamb',(-4.46,6.29,5.88),(-3.56,6.29,5.88),.048,'Steel')
vs=[];fs=[]
for j in range(10):
 x=-4.43+j*.090; y=6.272+.035*math.sin(j*2.03)
 vs.extend([(x,y,5.876),(x+.023,y+.022,4.13+.12*math.sin(j*.44))])
for j in range(9):
 i=j*2;fs.append((i,i+2,i+3,i+1))
G.setdefault('i_house',[]).append(part('Sagging partial entry curtain clear of main route',vs,fs,m['WoodFlat'],width=0))
B('i_house','Patched apartment course adjacent to door',(-6.89,6.10,4.96),(.68,.25,1.64),'Plaster')
for j in range(3):
 z=5.46-.17*j;H('i_house','Original domestic hand mark',(-7.02,5.966,z),(-6.73,5.966,z-.03),.031,'Dark')

# Narrow domestic repair pass, outside measured walking lanes.
for xx in (-1.62,1.62):
 B('s_domestic','Repaired solid entry jamb casing',(xx,-7.96,1.27),(.13,.31,2.54),'Ribbed')
B('s_domestic','Recessed entry lintel fascia',(0,-7.96,2.59),(3.36,.31,.19),'Worn')
B('s_domestic','Oxidized stacked mailboxes',(2.39,-7.99,1.40),(.84,.23,.72),'Panel')
for i in range(4):
 B('s_domestic','Recessed mailbox slit',(2.39,-8.113,1.15+i*.15),(.56,.03,.036),'Dark')
# Props terminate well behind the wall and west of x=-6.45, the walking envelope.
B('i_domestic','Low salvaged bed platform',(-7.34,7.32,4.04),(1.27,1.93,.32),'Worn')
B('i_domestic','Uneven folded bedding',(-7.30,7.28,4.25),(1.18,1.77,.20),'WoodFlat')
m['Fabric']=darkmat('Original muted raw cotton',(.25,.225,.175),.97)
vs=[];fs=[]
for ix in range(19):
 for iy in range(21):
  u=ix/18; v=iy/20; x=-7.89+1.15*u; y=6.46+1.14*v
  drop=max(0,(.14-u)/.14,(.12-v)/.12)
  vs.append((x+.013*math.sin(v*21),y+.017*math.sin(u*18),4.365-.39*drop+.022*math.sin(v*25+u*13)+.01*math.sin(u*48)))
for ix in range(18):
 for iy in range(20):
  i=ix*21+iy;fs.append((i,i+21,i+22,i+1))
G['i_domestic'].append(part('Soft blanket falls over bed corner',vs,fs,m['Fabric'],width=0))

B('i_domestic','Folded pillow roll',(-7.28,7.93,4.41),(.88,.31,.15),'Plaster',.08)
for z in (4.09,4.44,4.77):
 B('i_domestic','Bedside low open shelf',(-6.85,8.33,z),(.63,.37,.069),'Worn')
for x in (-7.15,-6.55):
 B('i_domestic','Shelf stile fastened to rear', (x,8.33,4.41),(.052,.37,.77),'Panel')
B('i_domestic','Storage bundle on shelf',(-6.91,8.33,4.55),(.22,.28,.16),'WoodFlat')
# Tank bearers land on the existing sloped roof frame, not the lightwell.
for xx in (-8.73,-7.16):
 B('s_roof_tank','Tank spread footing over roof frame',(xx,-3.88,11.50),(.31,2.01,.35),'Steel')
 H('s_roof_tank','Angled tank saddle',(xx,-4.62,11.63),(xx,-4.35,12.06),.14,'Steel')
 H('s_roof_tank','Angled tank saddle',(xx,-3.14,11.63),(xx,-3.41,12.06),.14,'Steel')
G.setdefault('s_roof_tank',[]).append(cyl('Oxidized horizontal roof storage tank',(-7.94,-3.88,12.32),.69,2.28,m['Worn'],axis=(1,0,0),n=28))
for xx in (-8.77,-7.11):
 G['s_roof_tank'].append(cyl('Raised tank retaining strap',(xx,-3.88,12.32),.707,.066,m['Steel'],axis=(1,0,0),n=28))
for a,b in [((-6.80,-3.88,12.14),(-6.43,-3.88,12.14)),((-6.43,-3.88,12.14),(-6.43,-3.88,11.62)),((-6.43,-3.88,11.62),(-6.43,-7.80,11.58)),((-6.43,-7.80,11.58),(-6.43,-7.80,7.96))]:
 H('s_roof_tank','Connected tank feed and drain return',a,b,.12,'Steel')
for z in (10.78,9.65,8.40):
 H('s_roof_tank','Independent drain clamp into facade',(-6.43,-7.80,z),(-6.43,-7.56,z),.16,'Worn')
B('s_roof_tank','Patched gutter collector at casing',(-6.43,-7.83,8.75),(.37,.39,.22),'Worn')

# Extend tank saddles above the roof silhouette, retaining footings.
for o in G['s_roof_tank']:
 if any(t in o.name for t in ('horizontal roof storage','retaining strap','Angled tank saddle')):
  o.location.z+=.64
for xx in (-8.73,-7.16):
 for yy in (-4.62,-3.14):
  H('s_roof_tank','Riser bolted through existing spread footing',(xx,yy,11.60),(xx,yy,12.31),.20,'Steel')
H('s_roof_tank','Tank extended outlet drop',(-6.80,-3.88,12.78),(-6.80,-3.88,12.14),.12,'Steel')
B('s_domestic','Warm gray domestic curtain inside distinct recess',(6.71,-7.57,5.48),(.30,.05,.95),'Fabric')
for i in range(4): B('s_domestic','Vertical curtain folds',(6.59+i*.075,-7.60,5.48),(.032,.065,.93),'Fabric')
B('s_domestic','Low household salvage window box',(5.37,-7.94,4.99),(.60,.20,.16),'WoodFlat')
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
 bpy.ops.export_scene.fbx(filepath=str(out/('drainstack_'+kind+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',path_mode='RELATIVE',embed_textures=False,add_leaf_bones=False)
roll=random.Random(77).random();mf={'units':'meters','unit_scale':1,'axis_up':'Z','plot_m':[24,24],'floor_count':3,'basement':{'chance':.65,'seed':77,'roll':roll,'included':roll<.65},'origin':[0,0,0],'triangles_by_object':tris,'doors':PP,'lights':L,'tread_samples':T,'walking_paths':R,'chest_slots':C}
(out/'manifest.json').write_text(json.dumps(mf,indent=2),encoding='utf8')
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=12;s.cycles.use_denoising=True;s.render.resolution_x=1050;s.render.resolution_y=730;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX'
world=bpy.data.worlds.new('Cool smog');s.world=world;world.use_nodes=True;bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.28,.37,.32,1);bg.inputs[1].default_value=.48
def area(n,p,q,e,w,col):
 d=bpy.data.lights.new(n,'AREA');d.energy=e;d.size=w;d.color=col;o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(q)-o.location).to_track_quat('-Z','Y').to_euler()
area('Cool overcast outside high bay',(10,-27,32),(2,-4,4),29200,30,(.86,.96,.90))

for la in L:
 x,y,z=la['xyz'];area('Attached practical local throw',(x,y,z-.075),((-7.1 if abs(z-5.97)<.02 else x-.15),(7.05 if abs(z-5.97)<.02 else y+.92), (4.35 if abs(z-5.97)<.02 else z-2.62)),168,.55,(1,.91,.69))
B('review','Outer wet pavement scene only',(0,0,-.275),(160,160,.057),'Road')
cam=bpy.data.cameras.new('Review');co=bpy.data.objects.new('Review',cam);s.collection.objects.link(co);s.camera=co
def view(fn,p,q,l,ortho=0):
 co.location=p;co.rotation_euler=(Vector(q)-co.location).to_track_quat('-Z','Y').to_euler();cam.type='ORTHO' if ortho else 'PERSP'
 if ortho:cam.ortho_scale=ortho
 else:cam.lens=l
 s.render.filepath=str(out/fn);bpy.ops.render.render(write_still=True)
view('preview_01_street.png',(-12,-24,1.70),(0,-4,5.94),28)
view('preview_02_lightwell.png',(0,-5.6,1.68),(0,5.5,5.81),21)
view('preview_03_west_stair.png',(-5.1,-5.01,1.67),(-5.13,4.78,4.40),26)
view('preview_06_west_landing.png',(-5.13,3.43,5.21),(-5.09,6.10,4.77),24)
view('preview_07_domestic.png',(-5.28,6.69,5.30),(-7.21,7.57,4.42),22)
view('preview_08_roof_tank.png',(-15,-16,16),(-7.7,-4.2,11.7),41)
view('preview_04_rear_cut.png',(15,18,17),(0,1,5.2),32)
for n,o in meshes.items():
 if n.startswith(('s_roof',)):o.hide_render=True
view('preview_05_plan.png',(0,0,31),(0,0,0),32,24)
print('DRAINSTACK77',len(tris),sum(tris.values()),max(tris.values()),flush=True)