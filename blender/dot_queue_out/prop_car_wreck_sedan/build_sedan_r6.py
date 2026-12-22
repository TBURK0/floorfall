import bmesh
import math,random,json,hashlib,shutil
from pathlib import Path
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
out=D/'stage_r6'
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

def move_geo(o,fn):
 M=o.matrix_world.copy()
 o.data.transform(M)
 o.parent=None;o.matrix_world=Matrix.Identity(4)
 for v in o.data.vertices:v.co=fn(v.co)
def setmat(o,m,s=1.2):
 o.data.materials.clear();o.data.materials.append(m);paint_uv(o,s)
def edge(name,p,q,r,mt):
 p,q=Vector(p),Vector(q);o=cyl(name,(p+q)*.5,r,(p-q).length,mt,axis=q-p,n=6,be=0)
 return o
def detail(mt,src,strength):
 m=mat(mt,src)
 for n in m.node_tree.nodes:
  if n.type=='NORMAL_MAP': n.inputs['Strength'].default_value=strength
 return m
rec=[]
for variant in range(2):
 s=bpy_init()
 bpy.ops.import_scene.gltf(filepath=str(D/('abandoned.glb' if not variant else 'saloon.glb')))
 donor=[o for o in s.objects if o.type=='MESH'];shell=[];access=[]
 steel=detail('Recovered steel with oxide','Steel',.24); skin=detail('Spalled olive-grey shell','Steel',.11)
 r=mat('Dry collapsed rubber',None,(.032,.033,.026),.94)
 ins=mat('Seat canvas and dash',None,(.055,.061,.047),.93)
 dark=mat('Exhaust soot and void backing',None,(.017,.020,.015),.86)
 glass=mat('Opaque desaturated remaining safety-glass fragments',None,(.09,.114,.102),.31)
 for o in donor:
  m=o.data.materials[0].name; name=o.name
  o.data=o.data.copy()
  if m=='glass':
   bpy.data.objects.remove(o,do_unlink=True);continue
  is_wheel='wheel-' in name or (not variant and m in ('black','steel'))
  if variant and any(k in name for k in ('wheel-front-left/alloy','wheel-rear-right/alloy')):
   bpy.data.objects.remove(o,do_unlink=True);continue
  def f(v):
   x,y,z=v; a=(-y if variant else y); k=min(1,max(0,(a-1.0)/1.1)); side=max(0,min(1,(x+.10)/.82))
   if not is_wheel and a>1.0:
    fold=(.32 if not variant else .23)*k*side; y-=math.copysign(fold,y);z-=fold*.46; x-=fold*.36
   if is_wheel and x<-.40 and (y>0 if not variant else y<0):
    z=max(.004,z*.84)
   return x,y,max(.002,z)
  move_geo(o,f)
  if name.endswith('_0'):
   bm=bmesh.new();bm.from_mesh(o.data)
   bad=[]
   for face in bm.faces:
    x,y,z=face.calc_center_median()
    if variant and abs(x)<.66 and .94<z<1.42 and (-.73<y<-.26 or .66<y<1.11): bad.append(face)
    if not variant and abs(x)<.69 and .86<z<1.40 and -.91<y<1.46: bad.append(face)
   bmesh.ops.delete(bm,geom=bad,context='FACES');bm.to_mesh(o.data);bm.free()
  setmat(o,r if is_wheel and ('trim' in name or m=='black') else dark if m in ('orange','lightRed','lightAmber','lightWhite','trim') else ins if m=='interior' else skin if m in ('paintB','concrete') else steel)
  (access if is_wheel else shell).append(o)
 # A shell has no donor interior; build dark seat bulkheads and recovered rear bench.
 if not variant:
  shell+= [dimbox('Backed rear fabric bench',(0,-.48,.52),(1.28,.50,.29),ins,rad=.056),dimbox('Seat backs',(0,-.72,.78),(1.27,.13,.43),ins,rad=.04),dimbox('Interrupted dark dash',(0,.93,.89),(1.23,.35,.18),dark,rad=.045)]
 # Nonstructural salvage details, matte jagged window remnants, thin opening perimeter.
 sign=1 if not variant else -1
 tips=[(.62,.94,.91),(.64,.69,1.14),(.61,.53,1.25),(.61,.41,1.30)]
 for i,(x,y,z) in enumerate([]):
  q=lambda x,y,z:(x*1.04,y*sign,z)
  shell.append(part('Tinted torn windshield bead '+str(i),[q(x,y,z),q(x+.12,y-.015,z+.06),q(x+.13,y+.04,z-.025),q(x+.018,y+.08,z-.056)],[(0,1,2,3)],glass,width=.002))
 if variant:
  shell.append(dimbox('Remaining upper windscreen hem',(0,-.43,1.376),(1.34,.188,.049),dark,rad=.006,seg=1))
  shell.append(dimbox('Recessed cowl and gasket',(0,-.738,.959),(1.35,.17,.052),dark,rad=.006,seg=1))

 # Panel injury reads as overlapping deep steel, not a painted decal.
 for i in range(5):
  x=.39+i*.107;y=(1.77-.055*i)*sign;z=.52+.044*i
  p=(x,y,z);q=(x+.085,y-.076*sign,z+.047*(i%2+1))
  shell.append(edge('Kinked stripped grille bar',p,q,.013,steel))
  shell.append(dimbox('Exposed fascia mounting tab',(x,y-.05*sign,z-.065),(.084,.12,.02),dark,rad=.006,ang=sign*.14*i))
 if variant:
  shell.extend([edge('Recovered angle rail across hatch',(-.68,1.44,.89),(.56,1.49,.95),.025,steel),edge('Wrapped salvage cable',(-.64,1.44,.91),(-.48,1.67,.88),.012,r)])
 else:
  shell.extend([edge('Detached apron tether',(.59,1.92,.48),(.73,2.22,.21),.015,steel),dimbox('Dragged bent removable bumper tip',(.60,2.09,.26),(.64,.12,.14),steel,rad=.047,ang=-.21)])
 for o in shell+access:
  clean(o)
 # Keep functional grouping, not individual hardware imported as gameplay parts.
 a=merge_role(shell,'Static Body Shell and Glazing Fragments');b=merge_role(access,'Static Running Gear and Tyres')
 for o in (a,b):
  bm=bmesh.new();bm.from_mesh(o.data)
  bmesh.ops.triangulate(bm,faces=list(bm.faces))
  bad=[f for f in bm.faces if f.calc_area()<1.e-9]
  bmesh.ops.delete(bm,geom=bad,context='FACES')
  bm.to_mesh(o.data);bm.free()
  paint_uv(o,1.25)
  clean(o)
  for face in o.data.polygons:
   layer=o.data.uv_layers.active.data
   i,j,k=face.loop_indices
   u=layer[j].uv-layer[i].uv;v=layer[k].uv-layer[i].uv
   if abs(u.x*v.y-u.y*v.x)<1.e-9:
    anchor_uv=layer[i].uv.copy()
    layer[j].uv=anchor_uv+Vector((.00014,0))
    layer[k].uv=anchor_uv+Vector((0,.00014))

 tag=('A_settled_oxidized_sedan','B_salvaged_open_glazing_saloon')[variant]
 for o in list(bpy.context.selected_objects):o.select_set(False)
 for o in (a,b):o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(tag+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_up='Z',axis_forward='-Y',path_mode='RELATIVE',bake_anim=False)
 tri=[triangle_count([o]) for o in (a,b)];lim=[list(c) for o in (a,b) for c in [o.matrix_world@Vector(k) for k in o.bound_box]]
 inf={'tag':tag,'triangles':tri,'min':[min(k[j] for k in lim) for j in range(3)],'max':[max(k[j] for k in lim) for j in range(3)]};rec.append(inf);print('SEDAN',inf,flush=True)
 masonry=mat('Preview damp roadway aggregate','Masonry');dimbox('Preview staging slab only',(0,0,-.105),(4000,4000,.20),masonry,rad=0)
 view=set_camera(s)
 view('preview_'+('A_corner' if not variant else 'B_corner'),(4.5,5.5*sign,2.7),(0,0,.55),51)
 view('preview_'+('A_cabin' if not variant else 'B_cabin'),(2.6,2.1*sign,1.88),(.37,.19*sign,.84),62)
 (out/'manifest.json').write_text(json.dumps(rec,indent=2))
