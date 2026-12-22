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

def randrock(name,center,dims,mt,seed,lean):
 rng=random.Random(seed);n=rng.randrange(5,8)
 ds=Vector(dims);vs=[];fx=[]
 for k,level in enumerate((-.48,-.22,.19,.49)):
  for i in range(n):
   t=2*math.pi*(i+.12*(k%2))/n;sl=(.74,.94,1,.64)[k]*rng.uniform(.77,1.23)
   vs.append((ds.x*.53*sl*math.cos(t)+level*.28*ds.x,ds.y*.53*sl*math.sin(t),ds.z*(level+rng.uniform(-.055,.055))))
 fx.extend([(0,i+1,i) for i in range(1,n-1)])
 for k in range(3):
  for i in range(n):
   a=k*n+i;b=k*n+(i+1)%n;c=b+n;d=a+n
   fx.extend(((a,b,c),(a,c,d)) if (i+k)%2 else ((a,b,d),(b,c,d)))
 fx.extend([(3*n,3*n+i,3*n+i+1) for i in range(1,n-1)])
 p=part(name,vs,fx,mt,width=.004)
 p.location=Vector(center);p.rotation_euler.z=lean
 return p
def insert_variant(kind,mats,lean=0):
 oxid,rubber,faded,con,brick,adh,wood=mats
 bpy.ops.import_scene.gltf(filepath=str(D/(kind+'.glb')))
 mesh=[o for o in bpy.context.selected_objects if o.type=='MESH'];outp=[]
 if not mesh: mesh=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(('shopping-trolley','wheel-','demolition-')) and not o.get('retouched')]
 for o in mesh:
  if o.get('retouched'):continue
  k=o.data.materials[0].name;name=o.name
  if kind=='rubble' and k=='paint':
   bpy.data.objects.remove(o,do_unlink=True);continue
  def f(v):
   x,y,z=v
   if kind=='cart':
    v=((x-.13*max(0,z-.47)*max(0,-y+.31)),y+.23*max(0,x-.08)*z,z+.016*y-.04*max(0,z-.49)*max(0,x))
    return v
   return (x,y,z)
  transformed(o,f)
  o['retouched']=True
  mt=((oxid if k=='metal' else faded if k=='accent' else rubber) if kind=='cart' else (brick if k=='brick' else adh if k=='paint' else con))
  o.data.materials.clear();o.data.materials.append(mt);paint_uv(o,.81)
  outp.append(o)
 return outp
records=[]
for ix,tag in enumerate(('A_scavenger_trolley','B_corner_collapse_and_downed_trolley')):
 s=bpy_init();random.seed(51+ix)
 oxid=pbr('Pitted zinc and brown oxide','Steel',.28,.33)
 con=pbr('Fractured concrete','Masonry',.0,.49)
 brick=pbr('Worn brick gypsum chips','Paint',.0,.54)
 wood=pbr('Wet ripped plywood','Wood',.0,.43)
 faded=darkmat('Faded polymer handle',(.113,.119,.078),.68)
 rubber=darkmat('Grey-black aged tyre',(.037,.041,.030),.82)
 adh=darkmat('Chronically wet dirty grout',(.093,.090,.061),.90)
 old=insert_variant('cart',(oxid,rubber,faded,con,brick,adh,wood))
 # Keep the wire basket as actual open geometry. Add patch welded rods, handle, reused strap, and repaired corner.
 for side in (-1,1):
  for i in range(8):
   y=-.294+i*.075; top=.755+.013*math.sin(i*1.5+.7*side)
   x=side*(.26+.009*side)
   old.append(beam('Sistered basket wire',(side*.204,y,.454),(x,y+.012*side,top),.011,.010,oxid,.0015))
  for j in range(2):
   z=.49+j*.202
   old.append(beam('Scavenged edge stay',(side*(.22+j*.034),-.35,z),(side*(.245+j*.026),.335,z+.025),.014,.013,oxid,.002))
  for y in (-.335,.335):
   old.append(dimbox('Caster saddle welded to axle',(side*.235,y,.103),(.081,.088,.053),oxid,rad=.011,seg=2))
   old.append(cyl('Dark wheel lateral retainer',(side*.265,y,.052),.023,.015,oxid,axis=(1,0,0),n=12,be=.003))

 for x in (-.235,.235):
  old.append(beam('Bolted rear chassis upright',(x,.329,.107),(x,.285,.473),.026,.026,oxid,.006))
  old.append(beam('Underbasket stamped reinforcing diagonal',(x,-.166,.028),(x,.28,.446),.026,.018,oxid,.004))
  old.append(beam('Visible bent push handle collar',(x,.317,.802),(x,.349,.893),.028,.025,oxid,.004))
  old.append(cyl('Handle-weld cap',(x,.348,.888),.022,.025,oxid,axis=(1,0,0),n=12,be=.003))
 old.append(beam('Bottom chassis lateral support',(-.234,.32,.12),(.234,.32,.12),.022,.024,oxid,.004))

 old.extend([beam('Mixed-metal push tube brace',(-.245,.335,.812),(.237,.347,.833),.024,.024,oxid,.004),dimbox('Re-used thin ply tray',(0,.036,.479),(.31,.445,.028),wood,rad=.009,seg=2,ang=.021)])
 for n in range(4):
  y=-.162+n*.114
  old.append(dimbox('Ragged salvage tray splinter',(0,y,.492),(.29-.024*n,.008,.019),wood,rad=.0025,seg=1,ang=.05*(n%2)))
 if ix:
  # Freeze an overturned silhouette as static mesh, globally then seat against masonry/hard ground.
  M=Matrix.Translation(Vector((-.73,-.44,.0)))@Matrix.Rotation(-.32,4,'Z')@Matrix.Rotation(math.radians(78),4,'Y')
  bpy.context.view_layer.update()
  allp=[M@o.matrix_world@v.co for o in old for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices]
  lift=-min(v.z for v in allp)+.008
  for o in old: o.matrix_world=Matrix.Translation(Vector((0,0,lift)))@M@o.matrix_world
  matset=(oxid,rubber,faded,con,brick,adh,wood)
  rocks=insert_variant('rubble',matset)
  for o in rocks:o.location.x+=.35;o.location.y+=.26;o.scale=(.83,.74,.76)
  greens=pbr('Damp olive granular aggregate','Masonry',0,.69)
  for n in range(43):
   ang=n*2.39996;d=random.uniform(.35,1.26); x=.46+math.cos(ang)*d;y=.18+math.sin(ang)*d*.74
   if x<-.24 and y<.0: continue
   w=random.uniform(.11,.31);h=random.uniform(.08,.21)
   rocks.append(randrock('Slivered aggregate scab',(x,y,h*.38),(w,.87*w,h),(brick,con,con,greens)[n%4],8944+n,ang))
  rocks.extend([dimbox('Layered delaminated slab',(.50,.21,.153),(.72,.36,.208),con,rad=.039,seg=2,ang=.28),
                dimbox('Retained corner form timber',(.56,-.18,.146),(.56,.090,.095),wood,rad=.009,ang=.46)])
  for n in range(6):
   x=.24+(n%3)*.127;y=-.077+(n//3)*.17;z=.193
   q=(x-.116,y-.22,z-.042-.026*(n%3));l=(x-.201,y-.28,z-.051)
   rocks.append(beam('Blunt exposed bent reinforcement',(x,y,z),q,.017,.020,oxid,.002))
   rocks.append(beam('Oxidized remainder from broken web',q,l,.017,.020,oxid,.002))
  for o in rocks:clean(o)
  rock=merge_role(rocks,'Static independent broken concrete and brick pile')
 else:rock=None
 for o in old:clean(o)
 cart=merge_role(old,'Static wire basket trolley and caster shell')
 models=[cart]+([rock] if rock else [])
 for o in models:geomqa(o)
 for o in bpy.context.selected_objects:o.select_set(False)
 for o in models:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(tag+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_up='Z',axis_forward='-Y',path_mode='RELATIVE',bake_anim=False)
 inf=dict(tag=tag,triangles=[triangle_count([o]) for o in models],bounds=surface_stats(models));records.append(inf);print('CART40',inf,flush=True)
 dimbox('Preview only floor slab',(0,0,-.10),(4000,4000,.20),con,rad=0)
 view=set_camera(s)
 if not ix:
  view('preview_A_cart',(1.78,-2.07,1.37),(0,0,.45),49)
  view('preview_A_basket_hardware',(1.12,.97,1.13),(.17,.17,.58),67)
 else:
  view('preview_B_tipped_and_pile',(2.88,-3.44,2.04),(.26,.1,.33),42)
  view('preview_B_rubble_edge',(2.08,-1.76,.90),(.23,.12,.21),63)
 (out/'manifest.json').write_text(json.dumps(records,indent=2))
