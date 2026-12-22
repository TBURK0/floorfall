import bmesh
import math,random,json,hashlib,shutil
from pathlib import Path
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
out=D/'stage_r2'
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
spec=[('A_looted_box_truck','truck'),('B_mast_down_forklift','forklift')];records=[]
for ix,(tag,src) in enumerate(spec):
 random.seed(7741+ix);s=bpy_init()
 bpy.ops.import_scene.gltf(filepath=str(D/(src+'.glb')));s.frame_set(1)
 donor=[o for o in s.objects if o.type=='MESH'];base=[]; gear=[]
 oxid=pbr('Oxidized metal and grime','Steel',.31,.30)
 paint=pbr('Dead wet grey fleet enamel','Steel',.09,.12)
 workshop=pbr('Layered faded quarry olive paint','Masonry',.02,.33)
 wood=pbr('Old stripped cargo timber','Wood',.0,.41)
 black=darkmat('Unpowered industrial rubber',(.026,.030,.023),.83)
 blackpaint=darkmat('Unpowered resin housings',(.031,.037,.028),.69)
 glass=darkmat('Dark dead glazing',(.083,.099,.086),.29)
 seat=darkmat('Mottled dark seat vinyl',(.075,.078,.058),.87)
 pale=darkmat('Nonemissive old ivory blanked permit',(.22,.205,.145),.83)
 for o in donor:
  key=o.data.materials[0].name;name=o.name;wheel=name.startswith('wheel-')
  if ix==0 and ('inner/alloy' in name or name.startswith(('shutter','box-truck_8'))):
   bpy.data.objects.remove(o,do_unlink=True);continue
  if ix==1 and wheel: bpy.data.objects.remove(o,do_unlink=True);continue
  def f(v):
   x,y,z=v
   if not wheel and ix==0 and y>2.0 and x>.33 and z>1.4:
    a=min(1,((y-2.0)/1.76))*min(1,(x-.33)/.85);x-=.19*a;y-=a*.12;z-=a*.22
   if ix==0 and wheel and x<-.7 and y>0:
    z=max(.001,z*.85);y+=(z-.25)*.10
   if ix==1 and not wheel and y<-.70 and abs(x)>.25 and z<.40:
    x+=.19*abs(y+.70);z+=.16*max(0,abs(y)-1)**1.2
   return x,y,max(.002,z)
  transformed(o,f)
  if ix==0 and name in ('box-truck_3','box-truck_10'):
   bm=bmesh.new();bm.from_mesh(o.data)
   remove=[f for f in bm.faces if f.calc_center_median().y>3.45 and 1.14<f.calc_center_median().z<3.28 and abs(f.calc_center_median().x)<.97 and abs(f.normal.y)>.83]
   bmesh.ops.delete(bm,geom=remove,context='FACES')
   bm.to_mesh(o.data);bm.free()

  m=(black if wheel and key in {'dark','trim'} else glass if key=='glass' else seat if key=='interior' else blackpaint if key in {'trim','dark','lightAmber','lightWhite','lightRed'} else workshop if ix and key=='yellow' else paint if key=='paintD' else oxid)
  o.data.materials.clear();o.data.materials.append(m);paint_uv(o)
  (gear if wheel else base).append(o)
 if ix==0:
  # The shutter is peeled to one side and explicitly backed by a dark load floor and stripped planks.
  for k in range(12):
   z=3.18-k*.052; x=-.04+k*.021
   base.append(dimbox('Dented raised shutter slat',(x,3.67-k*.013,z),(1.93-k*.043,.075,.052),oxid,rad=.011,seg=1,ang=-.035-k*.003))
  base.extend([dimbox('Exposed rear left guide',(-1.09,3.66,2.19),(.085,.095,2.12),oxid),dimbox('Collapsed rear right guide',(.96,3.60,2.13),(.096,.092,1.99),oxid),dimbox('Threshold folded edge',(0,3.67,1.1),(2.13,.18,.12),oxid,rad=.016)])
  base.append(dimbox('Stripped backed cargo deck',(0,1.77,1.105),(1.95,3.74,.115),wood,rad=.015))
  for k in range(5):
   z=1.28+k*.38
   base.append(dimbox('Old interior timber buffer',(-1.06,1.63,z),(.075,3.49,.086),wood,rad=.009))
  for side in [-1,1]:
   for y in [.33,1.07,1.82,2.56]:
    x=side*(1.156 if side<0 else 1.138-max(0,y-2)*.15)
    base.append(dimbox('Worn box side seam',(x,y,2.24),(.064,.043,1.91),oxid,rad=.007,seg=1))
  base.extend([dimbox('Bent rear footplate',(0,3.55,.73),(1.7,.33,.11),oxid,rad=.019), dimbox('Closed worn inspection plate',(-1.191,1.75,1.68),(.025,.34,.21),pale,rad=.007)])
  base.extend(bolts([(-1.207,y,z) for y in (1.62,1.89) for z in (1.61,1.75)],oxid,'Old permit rivet',(1,0,0)))
  for h in range(11):
   y=2.53+h*.044;z=1.52+math.sin(h*.51)*.23
   base.append(beam('Old tie-wire kink',(-1.18,y,z),(-1.195,y+.05,z+.038*math.sin(h)),.012,.014,oxid,.002))
 else:
  for x,y in [(s*.515,t) for s in [-1,1] for t in [-.415,1.0]]:
   rr=.30 if y<0 else .28
   gear += [cyl('Torn tyre',(x,y,rr+.002),rr,.225,black,axis=(1,0,0),n=28,be=.026),cyl('Inset steel hub',(x+math.copysign(.093,x),y,rr+.002),rr*.53,.07,oxid,axis=(1,0,0),n=20,be=.009)]
   for k in range(6):
    t=k*math.pi/3
    gear+=bolts([(x+math.copysign(.132,x),y+.084*math.cos(t),rr+.084*math.sin(t))],blackpaint,'Hub nut',(1,0,0))
   for k in range(20):
    t=2*math.pi*k/20;a=math.cos(t);b=math.sin(t)
    g=dimbox('Shallow aged tread lug',(x,y+a*(rr-.009),rr+b*(rr-.009)),(.174,.071,.029),black,rad=.009,seg=1);g.rotation_euler.x=t-math.pi/2;gear.append(g)
  for x in [-.29,.29]:
   base+= [beam('Outer mast channel',(x,-.781,.30),(x,-.765,2.28),.081,.105,oxid),beam('Mast shadow liner',(x*.73,-.837,.33),(x*.73,-.794,2.17),.058,.055,blackpaint),cyl('Exposed actuator shaft',(x*.63,-.71,1.16),.037,1.41,oxid,n=14),beam('Attached bent safety frame strut',(x*1.63,.09,.47),(x*1.72,.10,2.30),.086,.08,workshop)]
  for z in (.6,1.02,2.06):
   base.append(beam('Recessed mast tie',(-.32,-.823,z),(.32,-.819,z+.015),.06,.06,oxid))
  for k in range(19):
   z=.69+k*.062;dx=.013 if k%2 else -.013
   base.append(beam('Settled lift-chain link',(dx,-.896,z),(dx+.018,-.896,z+.039),.025,.035,oxid,.005))
  base.extend([dimbox('Flaked counterweight repair',(.609,.85,.68),(.035,.39,.34),oxid,rad=.025),dimbox('Taped off control panel',(.4,-.41,1.02),(.19,.15,.09),blackpaint,rad=.012), dimbox('Replacement torn vinyl flat seat',(.018,.41,.88),(.53,.43,.12),seat,rad=.042),dimbox('Collapsed dry vinyl seat back',(.023,.627,1.11),(.48,.13,.43),seat,rad=.038)])
  base.extend(bolts([(.634,y,z) for y in (.70,1.00) for z in (.55,.80)],oxid,'Patching plate nut',(1,0,0)))
 for o in base+gear:
  clean(o)
 ma=merge_role(base,'Static machine body and fitted salvage');mb=merge_role(gear,'Static tyres wheels and hub groups')
 for o in (ma,mb):geomqa(o)
 for o in bpy.context.selected_objects:o.select_set(False)
 for o in (ma,mb):o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(tag+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_up='Z',axis_forward='-Y',path_mode='RELATIVE',bake_anim=False)
 tri=[triangle_count([o]) for o in (ma,mb)];b=surface_stats([ma,mb]); records.append(dict(tag=tag,triangles=tri,bounds=b));print('WRECK39',records[-1],flush=True)
 dimbox('Preview only industrial drying floor',(0,0,-.102),(4000,4000,.20),pbr('Backdrop weathered conc','Masonry',0,.34),rad=0)
 view=set_camera(s)
 if not ix:
  s.objects['Opposite graded fill'].location=(.05,5.4,3.70)
  light=s.objects['Opposite graded fill'];light.rotation_euler=(Vector((0,2.50,1.6))-light.location).to_track_quat('-Z','Y').to_euler();light.data.energy=235
 if not ix:
  view('preview_A_rear_loading',(5.85,8.22,4.15),(0,.42,1.61),44)
  view('preview_A_cab_and_rear_wheel',(-7.2,-6.8,3.81),(0,-.19,1.57),48)
 else:
  view('preview_B_mast_and_cab',(3.72,-4.65,3.07),(0,0,1.20),47)
  view('preview_B_drive_hub_close',(2.32,1.74,1.133),(.27,.67,.63),59)
 (out/'manifest.json').write_text(json.dumps(records,indent=2))
