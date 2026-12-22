import bmesh
import math,random,json,hashlib,shutil
from pathlib import Path
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
out=D/'candidate_r5'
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



# Last caretaker stash, exact local CC0 models plus original assembled salvage fixtures.
for id,g,p,dim in [
 ('vintage_day_bed','Bedroll_Bunk',(-3.0,1.7,.33),(2.05,.89,.66)),

 ('television_02','CRT_Salvage',(2.72,1.94,1.28),(.58,.52,.49)),
 ('modular_electric_cables','Cable_Junk',(2.38,2.56,.48),(.64,.42,.96)),
 ('wooden_crate_01','Supply_Crates',(1.90,-1.66,.24),(.68,.47,.48)),
 ('old_military_crate','Supply_Crates',(2.86,-1.64,.25),(.73,.53,.50)),
 ('compost_bags','Junk_Bags',(3.24,-2.41,.32),(.77,.63,.64)),
 ('metal_office_desk','CRT_Salvage',(2.80,2.06,.51),(1.65,.70,1.02))]:
 donor(id,g,p,dim)
# Cold salvage stove art: modeled opening, no operational hardware.
for x in (-3.68,-3.04):
 B('Stove_Cold','Steel side of cold chamber',(x,.12,.46),(.105,.54,.83),'Worn')
for z in (.12,.79):
 B('Stove_Cold','Plate above/below opening',(-3.36,.12,z),(.65,.54,.14),'Steel')
B('Stove_Cold','Soot inside rear of cavity',(-3.36,.365,.45),(.61,.086,.64),'Dark')
for x in (-3.62,-3.1):
 B('Stove_Cold','Seated plinth on floor',(x,.17,.066),(.15,.44,.132),'Concrete')
B('Stove_Cold','Warped access plate swung aside',(-3.76,-.205,.43),(.31,.07,.57),'Worn',a=.56)
for i in range(18):
 p=(-3.51+rng.random()*.47,-.26+rng.random()*.20,.006+rng.random()*.03)
 H('Stove_Cold','Irregular ash and spent coal chips',p,(p[0]+.024+rng.random()*.07,p[1]-.03,p[2]+.012),.013+rng.random()*.037,'Dark')
for i in range(12):
 x=-3.65+i*.051
 B('Stove_Cold','Flush char marks on the inner edge',(x,-.153,.709),(.038,.004,.043+rng.random()*.042),'Dark',a=.014*math.sin(i))
# Draped sewn panel: dense continuous geometry, not a stack of strips.
verts=[];faces=[]
for j in range(15):
 u=j/14
 for i in range(23):
  t=i/22;x=-3.59+.98*t+.018*math.sin(u*5+t*4)
  y=1.88-.71*u+(u**7)*.056*math.sin(t*20)
  z=.375+.029*math.sin(t*24+u*4)*math.sin(u*math.pi)-.12*max(0,(u-.65)/.35)**2
  verts.append((x,y,z))
for j in range(14):
 for i in range(22):
  k=j*23+i;faces.append((k,k+1,k+24,k+23))
o=part('Continuous sewn cloth with lengthwise folds and turned hem',verts,faces,m['WoodFlat'],width=0)
o.data.materials.append(m['Plaster'])
for f in o.data.polygons:
 x,y=f.center.x,f.center.y
 if -3.3<x<-3.12 and 1.50<y<1.69:f.material_index=1
G.setdefault('Bedroll_Bunk',[]).append(o)
# Routed loose lead visibly ends at the desk edge, deliberately unplugged.
B('CRT_Salvage','Seated rear lead strain relief',(2.72,2.199,1.285),(.10,.12,.073),'Worn')
pp=[(2.72,2.24,1.285),(2.74,2.28,1.25),(2.83,2.31,1.15),(2.96,2.31,1.06),(3.26,2.31,1.04),(3.42,2.30,1.03),(3.52,2.28,.995),(3.57,2.25,.92),(3.61,2.21,.77),(3.62,2.15,.53),(3.60,2.08,.28),(3.53,1.98,.095),(3.44,1.87,.034),(3.32,1.77,.03),(3.24,1.76,.03)]
for p,q in zip(pp,pp[1:]):H('CRT_Salvage','Visible loose unpowered supply lead',p,q,.027,'Dark')
B('CRT_Salvage','Unplugged plug on floor near desk',(3.21,1.75,.035),(.105,.069,.052),'Worn')
B('CRT_Salvage','Hand-marked service card left by screen',(2.28,1.87,1.031),(.25,.31,.012),'Plaster',a=.14)
for i in range(3):
 y=1.80+i*.055;H('CRT_Salvage','Worn handwritten route strokes',(2.20,y,1.039),(2.33,y+.02,1.039),.011,'Dark')

for x in (-3.51,-2.88):
 H('Stove_Cold','Loose recovered shelf pieces beside cold stove',(x,-2.05,.03),(x+.34,-2.29,.052),.067,'Worn')
for i in range(4):
 x=-1.86+i*.27
 B('Barricade','Chipped grounded salvaged concrete and plate base',(x,3.33,.29),(.24,.34,.58),'Concrete',a=(i-1)*.08)
 H('Barricade','Bolted old barricade rail from foot to plate',(x,3.37,.42),(x+.18,3.38,1.29),.067)
B('Barricade','Scavenger barricade plate with uneven footing',(-1.49,3.35,1.03),(1.21,.142,.49),'Worn',a=.035)
for x in (-3.58,-2.22):H('Shrine','Shrine booth reclaimed uprights',(x,3.02,.03),(x,3.02,1.69),.11,'Worn')
B('Shrine','Inverted salvaged concrete plinth',( -2.92,3.15,.19),(1.36,.66,.38),'Ribbed')
B('Shrine','Silent glyph backing panel',(-2.90,3.20,.99),(1.15,.16,1.31),'Panel')
for i in range(4):
 x=-3.26+.24*i
 H('Shrine','Carved non-readable caretaker glyph',(x,3.093,1.21),(x+.16,3.093,1.07),.038,'Plaster')
 H('Shrine','Weathered glyph stop',(x+.078,3.092,1.34),(x+.078,3.092,.87),.043,'Plaster')
for j in range(16):
 x=-3.88+j*.176
 vv=[(x,-.29,2.39-.12*math.sin(j*.196)),(x+.176,-.29,2.39-.12*math.sin((j+1)*.196)),(x+.176,.54,2.22-.22*math.sin((j+1)*.196)),(x,.54,2.22-.22*math.sin(j*.196))]
 G.setdefault('Tarp_Canopy',[]).append(part('Sagging folded cover strip panel',vv,[(0,1,2),(0,2,3)],m['WoodFlat'],width=0))
for x in (-3.89,-1.06):
 H('Tarp_Canopy','Anchored metal stand beside sleeping route',(x,-.31,0),(x,-.31,2.42),.076)
 H('Tarp_Canopy','Clamped snapped support arm under cover',(x,-.31,2.39),(x,.55,2.27),.079)
for j in range(17):
 x=-3.89+j*.17;f=lambda t:2.57-.17*math.sin(math.pi*t)
 H('Laundry','Continuous catenary attached to matching bracket',(x,3.63,f(j/17)),(x+.17,3.63,f((j+1)/17)),.017,'Dark')
for x in (-3.89,-1.0):H('Laundry','Laundry kit end hook has physical wall peg',(x,3.63,2.57),(x,3.91,2.57),.048)
for i in range(4):
 x=-3.71+i*.64;h=2.49-.1*math.sin(i*.80)
 v=[(x,3.62,h),(x+.44,3.64,h-.019),(x+.44,3.57,h-.52+(i%2)*.10),(x,3.57,h-.60)]
 G.setdefault('Laundry',[]).append(part('Hanging dirty cloth no nylon sheen',v,[(0,1,2),(0,2,3)],m['WoodFlat'],width=0))
for x in (2.16,3.22):
 B('Rack_Dead','Original side-rack steel post and foot',(x,3.34,.86),(.091,.108,1.72),'Worn')
 for z in (.28,.71,1.15,1.56):B('Rack_Dead','Thin original bracket boss',(x,3.28,z),(.14,.21,.17),'Steel')
for z in (.24,.68,1.12,1.54):
 B('Rack_Dead','Steel shelf leans and retains real edge',(2.69,3.42,z),(1.10,.64,.09),'Worn')
 for j in range(3):
  if rng.random()<.17:continue
  B('Rack_Dead','Few inert service electronics on floor/shelf',(2.37+.294*j,3.35,z+.135),(.24,.40,.18),'Panel')

# Matched edition: edge clusters face a measured central aisle.
m['Textile']=darkmat('Matte dirty khaki fabric',(.19,.164,.113),.95)
m['Char']=darkmat('Matte charcoal and rolled-iron soot',(.020,.019,.014),.97)
# Keep the appliance inert: only visible cook surface and cold ash detail.
for ob in G['Stove_Cold']:
 if 'Flush char marks' in ob.name:ob.data.materials[0]=m['Char']
for r,z,dep,k in [(.247,.885,.024,'Char'),(.221,.900,.016,'Steel'),(.197,.909,.012,'Char')]:
 add=cyl('Worn concentric cast cook-surface rings',(-3.36,.121,z),r,dep,m[k],n=48);G['Stove_Cold'].append(add)
for j in range(14):
 x=-3.60+rng.random()*.47;y=-.111+rng.random()*.19
 B('Stove_Cold','Soot deposits on actual recessed floor',(x,y,.198),(.027+rng.random()*.074,.025+rng.random()*.105,.004),'Char',a=rng.random()*.4)
# Hand-painted micro-thin color strokes sit against real painted panel, not proud aluminum hardware.
for o in list(G['Shrine']):
 if 'Carved' in o.name or 'Weathered glyph' in o.name:
  G['Shrine'].remove(o);bpy.data.objects.remove(o,do_unlink=True)
for i in range(4):
 x=-3.27+.233*i
 for j in range(2):
  z=1.18-j*.19+.03*math.sin(i)
  v=[(x,3.119,z),(x+.16,3.119,z-.049),(x+.151,3.119,z-.076),(x+.003,3.119,z-.024)]
  G['Shrine'].append(part('Thin pigment transfer on existing shrine plate',v,[(0,1,2),(0,2,3)],m['Textile'],width=0))
for x,y in [(-3.21,2.94),(-2.82,2.89),(-2.62,2.96)]:
 o=cyl('Cold offering cup set on retained plinth',(x,y,.426),.067,.082,m['Worn'],n=20)
 G['Shrine'].append(o)
# Replace four flat cloth cards with sagging connected sheets resting against the line.
for o in list(G['Laundry']):
 if 'Hanging dirty cloth' in o.name:
  G['Laundry'].remove(o);bpy.data.objects.remove(o,do_unlink=True)
for i in range(4):
 v=[];f=[]
 for j in range(10):
  t=j/9
  for k in range(13):
   u=k/12;x=-3.72+i*.64+.44*u
   y=3.627-.088*t+.036*t*math.sin(13*u+4*t)
   z=2.494-.064*i/3-t*(.56-.09*(i%2))+.043*t*t*math.sin(5*u+i)
   v.append((x,y,z))
 for j in range(9):
  for k in range(12):
   a=j*13+k;f.append((a,a+1,a+14,a+13))
 o=part('Weighted draping laundry, not a card',v,f,m['Textile'],width=0)
 for p in o.data.polygons:p.use_smooth=True
 G['Laundry'].append(o)
for o in G['Bedroll_Bunk']:
 if 'Folded layered' in o.name:o.data.materials[0]=m['Textile']
# Source-stage clearance strip: conservative horizontal mesh AABB test at all heights.
lane=(-.78,.78,-2.85,2.85)
for group,obs in G.items():
 for o in obs:
  v=[o.matrix_world@p.co for p in o.data.vertices]
  if not v:continue
  if min(p.x for p in v)<lane[1] and max(p.x for p in v)>lane[0] and min(p.y for p in v)<lane[3] and max(p.y for p in v)>lane[2]:raise ValueError(('Clear central strip',group,o.name))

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
# R4 ground/host anchors and bounds, measured on generated meshes before FBX export.
pivots={
 'Bedroll_Bunk':(-3,1.7,0),'CRT_Salvage':(2.8,2.06,0),'Cable_Junk':(2.38,2.56,0),
 'Supply_Crates':(1.9,-1.66,0),'Junk_Bags':(3.24,-2.41,0),'Stove_Cold':(-3.36,.12,0),
 'Barricade':(-1.49,3.35,0),'Shrine':(-2.92,3.15,0),'Tarp_Canopy':(-3.89,-.31,0),
 'Laundry':(-3.89,3.91,2.57),'Rack_Dead':(2.69,3.42,0)}
placement={}; used=set()
for n,o in meshes.items():
 g=n.rsplit('_',1)[0] if n.rsplit('_',1)[-1].isdigit() else n
 pivot=Vector(pivots[g])
 world=[o.matrix_world@v.co for v in o.data.vertices]
 old=o.matrix_world.copy()
 o.matrix_world=Matrix.Translation(pivot)
 inv=o.matrix_world.inverted()
 for v,p in zip(o.data.vertices,world):v.co=inv@p
 assert max((o.matrix_world@v.co-p).length for v,p in zip(o.data.vertices,world))<.0001
 bounds=[[round(fn(v.co[i] for v in o.data.vertices),5) for i in range(3)] for fn in (min,max)]
 mats=sorted({o.data.materials[f.material_index].name for f in o.data.polygons})
 used.update(mats)
 placement[n]={'group':g,'anchor_atlas_m':list(pivot),'local_bounds_m':bounds,'materials':mats,'collision_policy':'visual only; do not auto collide' if g in ('Cable_Junk','Junk_Bags','Laundry','Tarp_Canopy') else 'author simple hulls against physical body; do not use whole bounds as collision'}
urls={'Concrete':'https://polyhaven.com/a/concrete_moss','Worn':'https://polyhaven.com/a/green_metal_rust','Steel':'https://polyhaven.com/a/rusty_metal_sheet','Ribbed':'https://polyhaven.com/a/ribbed_concrete_wall','Panel':'https://ambientcg.com/view?id=MetalPlates016A','Metal':'https://polyhaven.com/a/factory_wall','Plaster':'https://polyhaven.com/a/plastered_wall','Road':'https://polyhaven.com/a/asphalt_02'}
roles={}
for k,mm in m.items():
 if k in tex:
  roles[mm.name]={'queue_source':matspec[k][0],'donor':urls[k],'license':'CC0 1.0','maps':{ch:p.name for ch,p in tex[k].items()},'state':'used by authored export polygons' if mm.name in used else 'pack sidecar, not used by authored export polygons'}
 elif mm.name in used:
  roles[mm.name]={'type':'original constant material','maps':{}}
(out/'placement_and_materials.json').write_text(json.dumps({'unit':'meter','axis':'Z up, atlas axes retained','use':'snap grouped numbered chunks together at shared anchor on 0.05m placement grid; retain same group rotation. Laundry anchor aligns to host wall: attach other hook on same wall plane 2.89m along +X; host wall not included. Recommended hulls not supplied or validated. Source mesh, not transferred FBX verification.','objects':placement,'materials':roles},indent=2),encoding='utf8')

for o in meshes.values():o.select_set(True)
bpy.context.view_layer.objects.active=next(iter(meshes.values()))
bpy.ops.export_scene.fbx(filepath=str(out/'caretaker_camp_kit.fbx'),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',path_mode='RELATIVE',embed_textures=False)
(out/'manifest.json').write_text(json.dumps({'units':'meters','axis_up':'Z','layout':'parts named by module; use atlas bounds to choose individual pivots','objects':tris,'lights':[],'authored_clear_strip_xy_m':lane,'collision_note':'Use furnishings as static hulls and leave existing room path open; no gameplay doors, fuels, or electrical function.'},indent=2),encoding='utf8')
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=10;s.cycles.use_denoising=True;s.render.resolution_x=950;s.render.resolution_y=650;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX'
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
B('review','Review floor not exported',(0,0,-.14),(10,10,.28),'Concrete')
B('review','Review wall not exported',(0,3.98,1.66),(9,.18,3.32),'Plaster')
area('Review-only muted corridor window',(-3,-3,4.65),(0,1,.50),410,3,(.85,.94,.86))
area('Review-only light across physical salvage',(3.3,1.75,3.10),(1.25,2.7,.4),77,2,(1,.89,.65))
view('preview_01_camp_entry.png',(-.57,-4.20,1.53),(-1.32,1.93,1.00),23)
view('preview_02_sleeping_cold_stove_detail.png',(-1.37,-2.15,1.14),(-3.23,.83,.43),29)
view('preview_03_caretaker_glyph_and_cables.png',(4.63,-.35,1.55),(2.84,2.04,.76),26)
print('CARETAKER',len(tris),sum(tris.values()),max(tris.values()),flush=True)