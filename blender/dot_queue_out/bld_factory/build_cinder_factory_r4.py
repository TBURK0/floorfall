import bmesh
import math,random,json,hashlib,shutil
from pathlib import Path
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
out=D/'candidate_r4'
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
















# Ironleaf Factory, high bay with supported multi-entry mezzanine, dead freight gear and roots.
rng=random.Random(6710);s=bpy_init();m={k:mat(k,k) for k in matspec}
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
 x,y,z=p;name=f'Lantern_{i:02d}_Factory'
 B('i_fixture','Bolted practical steel back', (x,y,z+.101),(.49,.23,.16),'Steel')
 B(name,'Pale low output separate editable lens',p,(.37,.114,.060),'Pale')
 L.append({'mesh':name,'xyz':p,'material':'glow_a','rgb_linear':[.90,.81,.47]})
# Main hall grade and split basement shaft. Side dock level slopes to street.
F('s_grade','Narrow wet approach forecourt',-35.35,35.35,-23.4,-16.99,0,.25,'Road')
F('s_grade','Factory side runoff apron',-35.35,35.35,18.0,21.95,0,.25,'Road')
for a,b,c,d in [(3.24,32.8,-17.02,18.2),(-2.61,3.24,-17.02,5.15),(-2.61,3.24,9.56,18.2)]:
 F('i_grade','Continuous ground hall with actual basement stair opening',a,b,c,d,0)
F('i_basement','Dry route concrete under high bay',-23.2,22.1,-14.61,17.35,-3.84,.23)
F('i_grade','Dock threshold covers both slab bevels',-2.99,2.99,-17.28,-16.75,.008,.085,'Steel')
# Exterior freight ramp is physical but dead, along separate one-way bay.
for j in range(3):
 xx=16.85+j*1.78
 o=B('s_dock','Shallow support-fitted weathered freight leveller plate',(xx,-20.34,-.02),(1.79,5.48,.175),'Steel');o.rotation_euler.x=.047
 for y in [-22.65,-19.98,-17.98]:B('s_dock','Mounted bolster underneath old fixed leveller',(xx,y,-.14),(1.65,.26,.23),'Steel')
# Internal mezzanine is a slab ribbon, not a full flat ceiling over high bay.
for a,b,y0,y1 in [(-30.6,30.6,-4.10,2.97),(-30.6,-24.3,-9.4,-4.05),(24.3,30.6,-9.4,-4.05)]:
 F('i_mezz','Retained mezzanine administrative walkway',a,b,y0,y1,3.84,.26)
for x in [-26.4,-13.7,12.8,26.4]:
 for y in [1.42,-3.45]:
  B('s_support','True bearing pier below mezzanine',(x,y,1.85),(.55,.66,3.70),'Ribbed')
  H('s_support','Mounted triangular cantilever knee brace',(x,y,2.98),(x,y+.81,3.71),.17)
for x in [-32.8,32.8]:
 W('s_shell','Lateral wall steel panel skin on primary building edge','Y',x,-17.1,18.2,0,7.41,'Metal')
 W('s_shell','Perimeter crumbling concrete plinth','Y',x,-17.1,18.2,0,1.38,'Ribbed',.57)
W('s_shell','Rear robust high concrete wall','X',18.12,-32.8,32.8,0,7.7,'Concrete')
portal('s_shell','Returned freight-grade street wall','X',-17,-32.8,32.8,0,4.35,[('Main_Dock',-3,3,3.04),('Loading_Right',16.0,22.2,3.20),('Salvage_West',-21.7,-17.5,2.93)],'Concrete')
W('s_shell','Upper long weathered metal skin on apron','X',-17,-32.8,32.8,4.35,3.46,'Metal')
for x in [-22.9,21.91]:W('s_shell','Basement dry service retaining wall','Y',x,-14.62,17.31,-3.84,3.84,'Ribbed')
for y in [-14.59,17.32]:
 W('s_shell','Basement runoff retaining slab','X',y,-23.15,22.12,-3.84,3.84,'Concrete')
# Actual upper office rooms, only in the west third above freight storage.
portal('i_room','Salvaged mezzanine office divider','X',-.44,-30.6,-14.72,3.84,3.67,[('Office_Door',-23.2,-19.2,2.62)],'Plaster')
W('i_room','Upper office short back screen','X',2.81,-30.6,-14.72,3.84,3.61,'Concrete')
W('i_room','Upper office service room edge','Y',-30.58,-.38,2.78,3.84,3.62,'Concrete')
for x,y in [(-27.4,1.76),(-16.84,1.76)]:
 B('i_props','Grounded sealed drawers and dead scanners',(x,y,4.38),(2.66,.69,1.08),'Panel')
 B('i_props','Boarded office counter staying at the edge',(x,y,4.98),(2.80,.77,.18),'Worn')
for x in range(-24,25,4):
 H('i_guard','Guard fixed into upper mezzanine edge',(x,2.95,3.85),(x,2.95,4.82),.074)
H('i_guard','Long bolted upper gallery rail height',(-26,2.95,4.80),(26,2.95,4.8),.087)
# Distinct dented high bay frontage and genuine rooted repairs.
for j,(x,w,z) in enumerate([(-28.4,4.66,2.56),(-13.27,5.71,2.53),(-7.3,4.11,2.48),(7.91,5.19,2.69),(26.16,3.89,2.83)]):
 B('s_dock','Deep backed damaged inactive shutter',(x,-17.36,z-.50),(w,.37,2.47),'Dark')
 for i in range(8):
  o=B('s_dock','Uneven reclaimed horizontal sill shutter straps',(x,-17.67,1.08+i*.215),(w,.21,.08),'Worn' if i%4 else 'Metal')
  if j==1 and i in (2,3,4):o.rotation_euler.y=.09
 for xx in (x-w*.47,x+w*.47):
  B('s_dock','Actual port buttress below overhanging return',(xx,-17.66,z-.54),(.31,.83,2.82),'Ribbed')
  H('s_dock','Fixed projecting dock shade holder',(xx,-17.60,2.60),(xx,-18.36,3.24),.10)
 B('s_dock','Bare transverse plate folded rain cap',(x,-17.94,3.33),(w+.20,1.15,.17),'Steel')
B('s_dock','Reused hanging nonemissive wayfinding panel',(-4.65,-18.05,5.28),(.20,1.83,2.88),'Worn')
H('s_dock','Fixed projecting route plate support',(-4.65,-16.88,6.37),(-4.65,-19.08,6.37),.15)
for i in range(5):H('s_dock','Invented seal/rune relief on old plate',(-4.76,-18.56,6.30-.43*i),(-4.76,-17.53,5.98-.47*i),.061)
# Two long separate stairs. Openings remain supported at overlap and guards are part of actual meshes.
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
stairs(-19.93,-11.21,0,'West_Office')
stairs(19.93,-11.21,0,'East_Office')
# Lower switchback: 1.92 m midpoint and attic-free, physically dry above spill.
z=-3.84
for lane,y0,y1 in [(0,5.23,7.15),(1,7.45,9.40)]:
 for j in range(11):
  if lane==0:a=-2.61+j*.326;b=a+.329
  else:b=.976-j*.326;a=b-.329
  d=z+lane*1.92+(j+1)*3.84/22
  F('i_stairs','Lower walkable supported cast step',a,b,y0,y1,d,.177)
  if not(lane==1 and j==10):T.append({'name':f'lower_{lane}_{j}','p':[(a+b)/2,(y0+y1)/2,d]})
 for y in (y0+.04,y1-.04):
  a=Vector((-2.59,y,z+.04 if lane==0 else z+3.82));b=Vector((.98,y,z+1.92 if lane==0 else z+1.96))
  H('i_stairs','Real basement steel stringer',a,b,.10);H('i_stairs','Connected low handrail',a+Vector((0,0,.96)),b+Vector((0,0,.96)),.061)
  for u in (.06,.39,.75,.95):
   p=a.lerp(b,u);H('i_stairs','Embedded real stringer post',p,p+Vector((0,0,.96)),.048)
F('i_stairs','Wide dry lower turn',.972,3.23,5.23,9.40,-1.92,.24)
for y in (5.10,9.60):
 for x in (-2.5,-.7,1.13,3.12):H('i_guard','Anchored stairwell edge post',(x,y,.02),(x,y,.98),.066)
 H('i_guard','Real physical guard across hazard edge',(-2.52,y,.96),(3.15,y,.96),.077)
# Approved Poly Haven glTF scenery deliberately rewrapped in exact queue-approved 2K maps.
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



lamp(1,(0,-16.92,2.86));lamp(2,(1.2,-5.4,7.1));lamp(3,(-20.8,1.84,7.37));lamp(4,(19.6,10.63,6.99));lamp(5,(4.42,-2.43,-.35))
for x,y,z in [(1.2,-5.4,7.1),(19.6,10.63,6.99),(-20.8,1.84,7.37)]:
 H('i_fixture','Visible lamp mounting rod to roof truss',(x,y,z+.09),(x,y,z+1.73),.056)
# All scene paths start on supported positions and are validated on both imports.
R={
 'hall_dry':[[0,-22.7,0],[0,-15.73,0],[0,-3.2,0],[4.91,1.3,0],[4.91,11.9,0],[4.91,15.9,0],[-4.91,15.9,0]],
 'east_freight':[[0,-14.7,0],[7.13,-14.7,0],[13.1,-13.4,0],[20.4,-13.4,0],[20.4,-16.62,0]],
 'west_stair':[[0,-13.10,0],[-13.2,-13.1,0],[-19.93,-12.03,0],[-19.93,-11.21,0],[-19.93,-3.96,3.84],[-19.93,-2.20,3.84],[-21.2,-1.55,3.84],[-21.2,1.52,3.84]],
 'east_stair':[[0,-13.1,0],[13.2,-13.1,0],[19.93,-12.03,0],[19.93,-11.21,0],[19.93,-3.96,3.84],[19.93,-2.20,3.84],[5.3,-2.2,3.84],[-16.3,-2.2,3.84]],
 'basement_transfer':[[-4.45,3.26,-3.84],[-4.45,6.20,-3.84],[-2.63,6.20,-3.84],[1.2,6.20,-1.92],[2.04,6.20,-1.92],[2.04,8.41,-1.92],[.965,8.41,-1.92],[-2.66,8.41,0],[-4.45,8.41,0],[-4.45,3.26,0]],
 'basement_dry':[[-4.45,3.26,-3.84],[-4.45,-7.35,-3.84],[5.11,-7.35,-3.84],[5.11,8.15,-3.84],[10.56,8.15,-3.84]]
}
C=[{'name':'office_cache','xyz':[-21.2,1.64,3.84],'clear':[1.12,1.04]},{'name':'rack aisle cache','xyz':[4.95,16.0,0],'clear':[1.20,1.19]},{'name':'basement dry lockbox','xyz':[10.5,8.17,-3.84],'clear':[1.2,1.15]}]
# Local leaf geometry. Growth starts at contact with panel/canopy rather than arbitrary floating patches.
for idx,(x,y,z) in enumerate([(-25.1,-17.12,4.8),(-18.9,-17.24,3.11),(-18.8,-17.19,3.08),(-6.6,-17.31,3.45),(2.71,-17.21,3.38),(17.36,-17.27,3.22),(21.71,-17.23,3.19),(27.1,-17.19,6.55)]):
 prev=(x,y,z)
 for j in range(1,10):
  p=(x+.12*math.sin(j*.87+idx),y-.09,z-j*.265)
  H('s_growth','Attached trailing live leaf stem',prev,p,.024,'Leaf');prev=p
  for side in (-1,1):
   q=Vector(p);v=q+Vector((side*(.09+rng.random()*.11),-.08,-.15));cc=(q+v)*.5
   G.setdefault('s_growth',[]).append(part('Individual uneven palmate growth leaf',[q,cc+Vector((0,-.049,.05)),v,cc-Vector((0,-.06,.047))],[(0,1,2),(0,2,3)],m['Leaf'],width=0))
# Stepped sawtooth working envelope and plate press, with very different section to Ironleaf.
for j,(a,b,h0,h1) in enumerate([(-17,-7,8.58,10.38),(-7,4,8.52,10.74),(4,17.85,8.56,11.35)]):
 for x in range(-32,33,4):
  H('s_roof','Primary seated sawtooth truss',(x,a,h0),(x,b,h1),.22)
  H('s_roof','Seat to concrete bearing',(x,a,7.66),(x,a,h0),.22)
  H('s_roof','Structural tension chord',(x,a,h0-.69),(x,b,h1-.69),.14)
  H('s_roof','Structural diagonal',(x,a,h0-.68),(x,(a+b)/2,(h0+h1)/2),.13)
 for i in range(22):
  x=-31.7+i*2.96
  if (j==1 and 7<=i<=12) or (j==2 and i in (15,16)):continue
  o=B('s_roofskin','Reused ribbed sheet alternating seam alignment',(x,(a+b)/2,(h0+h1)/2),(2.94,math.hypot(b-a,h1-h0)+.08,.16),'Metal' if i%4 else 'Worn');o.rotation_euler.x=math.atan2(h1-h0,b-a)
  if i%3:
   B('s_roofskin','Dark sealed clerestory and concrete sill',(x,b-.12,h1-.91),(2.76,.23,1.60),'Dark')
 for x in (-32.48,32.48):
  B('s_roof','Raised end return beneath sawtooth',(x,(a+b)/2,8.06),(.32,b-a,1.08),'Panel')
for x in (-27,24):
 B('s_facflow','Stack anchorage tied to outside concrete wall',(x,19.36,.78),(2.82,2.22,1.56),'Ribbed')
 for k in range(5):
  zz=2.37+k*2.12
  o=cyl('Old exterior exhaust stack',(x,19.48,zz),1.03-k*.075,2.14,m['Worn'],n=24);G.setdefault('s_facflow',[]).append(o)
  o=cyl('Stack section flange seam',(x,19.48,zz-.95),1.073-k*.075,.17,m['Steel'],n=24);G['s_facflow'].append(o)
 for zz in (3.29,6.11,8.99):H('s_facflow','Deep stack attachment into panelized wall',(x,18.03,zz),(x,19.10,zz),.31)
for x in (-25,25):
 for y in (4.6,11.5,16.51):
  B('i_craneframe','Load-bearing crane girder pier end',(x,y,3.22),(.57,.72,6.44),'Ribbed')
  for off in (-.29,.29):H('i_craneframe','Bearing gusset',(x,y+off,5.55),(x,y+2.09*off,6.41),.24)
 B('i_craneframe','Long overhead crane rail on piers',(x,10.58,6.49),(.36,13.75,.32),'Steel')
 B('i_craneframe','Return flange of overhead rail',(x,10.58,6.71),(.52,13.75,.11),'Steel')
donor('overhead_crane','i_donor_crane',(0,11.5,7.16),(50.03,1.86,1.05))
donor('drill_press_01','i_donor_drill',(-8.0,12.0,.94),(.79,.80,1.88))
for x in (-8.66,-12.22,-15.78):
 B('i_production','Anchor foot press depends on',(x,12.0,.16),(2.53,2.39,.32),'Ribbed')
 for xx in (x-.96,x+.96):
  B('i_production','Cast crown support fixed to base',(xx,12.1,1.91),(.39,.63,3.31),'Worn')
  for zz in (.51,1.44,2.71):B('i_production','Inspected fastened guide wear',(xx,11.67,zz),(.48,.18,.21),'Steel')
 B('i_production','Fixed die and plate at waist height',(x,12.08,1.19),(2.32,1.78,.22),'Steel')
 B('i_production','Press crown edge rows',(x,12.12,3.37),(2.90,1.44,.63),'Worn')
 o=cyl('Disconnected piston above die',(x,12.14,2.39),.23,1.45,m['Steel'],n=24);G.setdefault('i_production',[]).append(o)
for x in range(-20,-5):
 o=cyl('Corroded dead conveyor roller',(x*.73,10.54,.90),.075,1.36,m['Steel'],axis=(0,1,0),n=12);G.setdefault('i_production',[]).append(o)
for y in (9.86,11.23):
 B('i_production','Load conveyor side channel',(-9.05,y,.77),(11.90,.18,.27),'Worn')
 for x in (-14.4,-10.2,-5.8):B('i_production','Equipment foot avoids walking route',(x,y,.39),(.27,.35,.78),'Steel')
# Secondary upper circulation loop, with real perimeter support, deck and rails.
for a,b,c,d in [(-30.6,-26,2.94,13.90),(26,30.6,2.94,13.90),(-30.6,30.6,13.45,16.5)]:
 F('i_loop','Deck carries over ground hall',a,b,c,d,3.84,.21,'Concrete')
 for xx in (a+.12,b-.12):
  H('i_loopguard','Continuous bolted equipment side handrail',(xx,c,4.77),(xx,d,4.77),.078)
  for yy in (c+.12,(c+d)*.5,d-.12):
   H('i_loopguard','Embedded galley rail post',(xx,yy,3.82),(xx,yy,4.79),.066)
for x in (-28.27,28.24):
 for y in (7.21,13.88):B('i_support','Portal steel piers carrying return grate gallery',(x,y,1.78),(.54,.52,3.57),'Ribbed')
for x in (-21.04,-8.4,8.4,21.04):
 B('i_support','Rear deck structural support',(x,14.81,1.79),(.52,.59,3.58),'Ribbed')
for j in range(13):
 y=10.7;z=.2+j*.28
 H('i_ladder','Bolted fixed maintenance ladder rung',(31.08,y-.31,z),(31.08,y+.31,z),.044)
for y in (10.39,11.01):
 H('i_ladder','Mount on lateral column lip',(31.08,y,.12),(31.08,y,4.03),.057)
 for zz in (.5,1.57,2.82,3.55):H('i_ladder','Ladder bracket anchored side wall',(31.08,y,zz),(32.58,y,zz),.065)
# Local disconnected fallen truss in water well; upper catwalk dry.
for a,b in [((-11,2,.4),(-17.9,6,4.25)),((-12.8,0,.24),(-18.8,6,3.94)),((-11,2,.4),(-12.8,0,.24))]:
 H('i_spall','Ruptured dead truss on breaker catch wall',a,b,.24,'Worn')
R['rear_gallery']=[[28.64,2.20,3.84],[28.64,13.82,3.84],[28.64,15.24,3.84],[-28.61,15.24,3.84],[-28.61,13.82,3.84],[-28.61,3.62,3.84]]

# Front treatment breaks an otherwise uniform factory elevation while preserving three portals.
for x in (-31.62,-28.08):
 B('s_exchange','Concrete pilaster follows switchgear box load to pavement',(x,-18.04,3.69),(.62,1.18,7.38),'Concrete')
 H('s_exchange','Old lift support below concrete eave',(x,-18.17,5.29),(x,-19.26,6.39),.22)
B('s_exchange','Deep supported switchgear canopy',(-29.85,-18.99,6.41),(6.21,3.89,.27),'Worn')
for j,(lo,hi,z) in enumerate([(-32.21,-28.13,8.24),(-28.04,-25.24,6.98)]):
 B('s_exchange','Stacked switchgear control room corrugated infill',((lo+hi)/2,-17.89,z),(hi-lo,2.24,2.28),'Metal')
 for xx in (lo+.23,hi-.23):
  H('s_exchange','Bolted angle runs to old roof beam',(xx,-18.44,z-1.05),(xx,-18.44,z+1.09),.14)
 B('s_exchange','Projecting drip cap to break repeated bay depths',((lo+hi)/2,-18.08,z+1.20),(hi-lo+.30,2.72,.18),'Steel')
 for i in range(7):
  B('s_exchange','Dark oil-stained louver plate',((lo+hi)/2,-19.06,z-.58+i*.19),(hi-lo-.73,.16,.085),'Steel')
for z in (.65,2.31,3.75,4.94,7.73):
 H('s_exchange','Old conduit chase supporting wall entry',(-32.01,-17.3,z),(-32.01,-18.82,z),.15)
H('s_exchange','Rain runoff conduit vertical to roof elbow',(-32.01,-18.82,.55),(-32.01,-18.82,9.26),.27,'Worn')
for i in range(8):
 x=-29.9+i*.68;prev=(x,-19.61,6.45)
 for j in range(1,9):
  p=(x+.16*math.sin(i+j*.62),-19.64,6.45-j*(.17+(i%3)*.026))
  H('s_exchange_growth','Root fringe drops from damp cover joint',prev,p,.022,'Leaf')
  for side in (-1,1):
   q=Vector(p);u=q+Vector((side*.14,-.06,-.16))
   G.setdefault('s_exchange_growth',[]).append(part('Fringe leaf, not a floating decal',[q,(q+u)*.5+Vector((0,-.055,.033)),u,(q+u)*.5+Vector((0,-.06,-.056))],[(0,1,2),(0,2,3)],m['Leaf'],width=0))
  prev=p
for points in [[(-10.5,-2.05,9.8),(-6.8,-1.53,9.4),(-6.1,.22,7.96),(-9.7,.78,8.83)], [(-9.7,.78,8.83),(-6.1,.22,7.96),(-7.76,1.80,7.32),(-10.7,1.57,8.24)]]:
 G.setdefault('s_roof_tear',[]).append(part('Sagging folded retained sheet over exposed truss',points,[(0,1,2),(0,2,3)],m['Worn'],width=.004))

# Protected rear gallery edge exactly between both open return legs.
for y in (13.51,16.40):
 H('i_loopguard','Rear uninterrupted edge handrail with end legs open',(-25.67,y,4.79),(25.67,y,4.79),.078)
 for i in range(14):
  x=-25.66+3.948*i
  H('i_loopguard','Fastened rear deck edge stanchions',(x,y,3.84),(x,y,4.79),.058)
for p0,p1 in [((12.2,14.05),(12.2,18.11)),((20.12,14.05),(20.12,18.11))]:
 W('i_service','Boiler annexe nonmasonry steel framing','Y',p0[0],p0[1],p1[1],0,3.3,'Ribbed')
portal('i_service','Boiler annexe reclaimed slab and door head','X',14.05,12.2,20.12,0,3.31,[('Boiler_Room',15.41,17.65,2.36)],'Concrete')
for x in (13.27,18.43):
 o=cyl('Inert scrapped boiler body beside room route',(x,16.80,1.15),.72,1.8,m['Worn'],n=24)
 G.setdefault('i_boiler',[]).append(o)
 for z in (.34,1.91):
  o=cyl('Pitted welded rolled seam',(x,16.80,z),.745,.12,m['Steel'],n=24);G['i_boiler'].append(o)
 B('i_boiler','Seated weight on old housekeeping slab',(x,16.8,.13),(1.64,1.63,.26),'Ribbed')
 H('i_boiler','Broken pipe stubs stop away from walking lane',(x,16.8,2.0),(x,17.31,2.62),.20,'Worn')
for x in (-30.82,-23.0):
 W('i_lockers','Repurposed heavy composite change room return','Y',x,-6.3,-.35,0,3.40,'Concrete')
W('i_lockers','Back wall of change room under side gallery','X',-.35,-30.82,-23,0,3.40,'Concrete')
portal('i_lockers','Boarded changing-room threshold wall','X',-6.3,-30.82,-23,0,3.40,[('Changing_Room',-28.23,-25.97,2.35)],'Panel')
for i in range(6):
 y=-5.28+i*.81;x=-30.34
 B('i_lockerprops','Steel reclaimed shell with discolored kickplate',(x,y,1.00),(.74,.76,1.99),'Worn')
 B('i_lockerprops','Recessed steel vent grille along locker face',(x+.384,y,1.58),(.032,.48,.23),'Steel')
 for j in range(4):B('i_lockerprops','Individually formed ventilation slot',(x+.405,y,1.50+j*.04),(.027,.42,.013),'Dark')
R['boiler_access']=[[5.0,12.95,0],[16.51,12.95,0],[16.51,15.27,0],[16.51,17.1,0]]
R['changing_access']=[[-14.2,-13.4,0],[-27.07,-13.4,0],[-27.07,-7.55,0],[-27.07,-2.02,0]]

# Actual off-route catch basin: subtract grade plate, leave free dry perimeter.
for a,b,c,d in [(-32.8,-15.82,-17.02,18.2),(-6.62,-2.61,-17.02,18.2),(-15.82,-6.62,-17.02,2.22),(-15.82,-6.62,6.81,18.2)]:
 F('i_grade','Retained ground slab around recessed catch basin',a,b,c,d,0)
F('i_pit','Actual basin concrete floor',-15.84,-6.60,2.20,6.83,-.86,.25,'Concrete')
F('i_pit','Stagnant shallow water within retained concrete outline',-15.80,-6.64,2.25,6.78,-.57,.018,'Water')
for x in (-15.81,-6.63):W('i_pit','Vertical lining lip visible above water','Y',x,2.20,6.84,-.865,.865,'Concrete',.17)
for y in (2.19,6.82):W('i_pit','Sealed sump return','X',y,-15.83,-6.61,-.865,.865,'Concrete',.17)
for a,b in [((-16.04,2.10),(-6.42,2.10)),((-16.04,6.96),(-6.42,6.96)),((-16.04,2.10),(-16.04,6.95)),((-6.40,2.10),(-6.40,6.95))]:
 H('i_pitguard','Welded rail keeps player outside off-route basin',(*a,.95),(*b,.95),.069)
 for j in range(5):
  t=j/4;p=(a[0]*(1-t)+b[0]*t,a[1]*(1-t)+b[1]*t)
  H('i_pitguard','Anchored pit edge post',(*p,.02),(*p,.95),.062)
F('i_flood','Basement runoff beyond the dry path',5.31,18.74,10.95,15.72,-3.80,.042,'Water')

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
 bpy.ops.export_scene.fbx(filepath=str(out/('cinder_factory_'+kind+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',path_mode='RELATIVE',embed_textures=False,add_leaf_bones=False)
roll=random.Random(67).random();mf={'units':'meters','unit_scale':1,'axis_up':'Z','plot_m':[72,48],'floor_count':2,'basement':{'chance':.60,'seed':67,'roll':roll,'included':roll<.60},'origin':[0,0,0],'triangles_by_object':tris,'doors':PP,'lights':L,'tread_samples':T,'walking_paths':R,'chest_slots':C,'freight_ramp':{'center':[18.63,-20.34,-.02],'slope_radians':.047,'width_m':5.36,'purpose':'fixed art geometry, dry player paths separate'}}
(out/'manifest.json').write_text(json.dumps(mf,indent=2),encoding='utf8')
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=15;s.cycles.use_denoising=True;s.render.resolution_x=1050;s.render.resolution_y=730;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX'
world=bpy.data.worlds.new('Cool smog');s.world=world;world.use_nodes=True;bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.28,.37,.32,1);bg.inputs[1].default_value=.48
def area(n,p,q,e,w,col):
 d=bpy.data.lights.new(n,'AREA');d.energy=e;d.size=w;d.color=col;o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(q)-o.location).to_track_quat('-Z','Y').to_euler()
area('Cool overcast outside high bay',(10,-27,32),(2,-4,4),32600,30,(.86,.96,.90))
area('Actual repaired high roof breach natural illumination',(5,1,12.5),(6,5,.9),2360,8,(.82,.93,.88))
for la in L:
 x,y,z=la['xyz'];area('Attached practical local throw',(x,y,z-.075),(x-.15,y+.92,z-2.62),168,.55,(1,.91,.69))
B('review','Outer wet pavement scene only',(0,0,-.275),(160,160,.057),'Road')
cam=bpy.data.cameras.new('Review');co=bpy.data.objects.new('Review',cam);s.collection.objects.link(co);s.camera=co
def view(fn,p,q,l,ortho=0):
 co.location=p;co.rotation_euler=(Vector(q)-co.location).to_track_quat('-Z','Y').to_euler();cam.type='ORTHO' if ortho else 'PERSP'
 if ortho:cam.ortho_scale=ortho
 else:cam.lens=l
 s.render.filepath=str(out/fn);bpy.ops.render.render(write_still=True)
view('preview_01_long_dock_from_wet_approach.png',(-38,-45,1.72),(-8,-9,5.58),30)
view('preview_02_ripped_high_roof_three_quarter.png',(51,45,35),(0,1,5.0),34)
view('preview_03_press_line_and_crane.png',(-2.7,7.2,2.0),(-11.5,12.0,3.35),24)
view('preview_04_ground_stair_and_mezzanine.png',(20.02,-13.10,1.66),(19.89,-3.84,3.93),22)
view('preview_05_rear_gallery.png',(16.0,15.15,5.57),(-8.2,11.45,4.97),24)
view('preview_08_boiler_access.png',(16.53,13.34,1.63),(16.89,17.84,1.31),21)
view('preview_09_change_room.png',(-27.04,-5.24,1.57),(-28.38,-1.8,1.36),23)
view('preview_10_flooded_basin.png',(-3.5,2.63,1.69),(-10.2,4.5,-.10),25)
# Temporarily hide original roof from the author scene only to inspect exact walkable plan geometry.
for n,o in meshes.items():
 if n.startswith(('s_roof','s_roofskin')):o.hide_render=True
view('preview_06_true_high_bay_plan_cut.png',(0,0,55),(0,0,0),30,73)
for n,o in meshes.items():
 if n.startswith(('i_mezz','i_room','i_fixture','i_grade','s_grade','s_dock_loft')):o.hide_render=True
cam.clip_start=55.45
area('Review-only basement section fill',(0,1,-.62),(0,1,-3.7),1300,12,(.86,.95,.89))
view('preview_07_basement_plan_cut.png',(0,0,55),(0,0,-3.84),32,58)
print('CINDER67',len(tris),sum(tris.values()),max(tris.values()),flush=True)
