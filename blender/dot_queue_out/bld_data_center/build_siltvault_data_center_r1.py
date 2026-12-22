import bmesh
import math,random,json,hashlib,shutil
from pathlib import Path
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
out=D/'stage_r1'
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









# Siltvault: redundant dead data hall, nested concrete shell and leaking coolant stack.
rng=random.Random(62034); roll=random.Random(62).random()
s=bpy_init();M={k:mat(k,k) for k in matspec}
for n,c,r in [('Dark',(.020,.027,.022),.84),('Leaf',(.053,.075,.034),.88),('Cable',(.036,.050,.040),.83),('Paint',(.169,.172,.100),.86),('Water',(.033,.057,.048),.23),('Pale',(.63,.57,.31),.42)]:M[n]=darkmat('glow_a' if n=='Pale' else n,c,r)
bs=M['Pale'].node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=(.90,.81,.48,1);bs.inputs['Emission Strength'].default_value=1.86
g={};doors=[];lights=[];treads=[]
def add(n,o):g.setdefault(n,[]).append(o);return o
def B(n,a,p,d,k='Concrete',r=.014):
 assert min(d)>0,(a,d)
 o=dimbox(a,p,d,M[k],r)
 if k in matspec:paint_uv(o,matspec[k][2],(rng.random()*.45,rng.random()*.43))
 return add(n,o)
def F(n,a,x0,x1,y0,y1,z,t=.24,k='Concrete'):return B(n,a,((x0+x1)/2,(y0+y1)/2,z-t/2),(x1-x0,y1-y0,t),k)
def W(n,a,axis,pos,lo,hi,z0,z1,k='Concrete',t=.33):
 return B(n,a,((lo+hi)/2,pos,(z0+z1)/2) if axis=='X' else (pos,(lo+hi)/2,(z0+z1)/2),(hi-lo,t,z1-z0) if axis=='X' else (t,hi-lo,z1-z0),k)
def H(n,a,p,q,d=.09,t=.09,k='Steel'):return add(n,beam(a,p,q,d,t,M[k],.008))
def C(n,a,p,r,d,k='Steel',axis=(0,0,1)):
 o=cyl(a,p,r,d,M[k],axis,n=18,be=.006);paint_uv(o,1.51);return add(n,o)
def openwall(n,a,axis,pos,lo,hi,z,hh,portals,k='Concrete',t=.33):
 last=lo
 for nm,l,r,h in sorted(portals,key=lambda it:it[1]):
  assert last<=l<r<hi
  if l>last:W(n,a,axis,pos,last,l,z,z+hh,k,t)
  W(n,a+' supported head',axis,pos,l,r,z+h,z+hh,'Ribbed',t)
  xy=[(l+r)/2,pos,z] if axis=='X' else [pos,(l+r)/2,z]
  doors.append({'name':nm,'xyz':xy,'width':r-l,'height':h})
  for v in [l,r]:W(n,'Worn returned portal jamb',axis,pos,v-.047,v+.047,z,z+h,'Steel',t+.10)
  last=r
 if last<hi:W(n,a,axis,pos,last,hi,z,z+hh,k,t)
def lamp(i,tag,p,where='i_prop'):
 B(where,'Mounted physical deeply browned lamp enclosure',(p[0],p[1],p[2]+.11),(.52,.24,.16),'Steel')
 role='Lantern_%02d_%s'%(i,tag)
 B(role,'Small warm pale retaining separate geometry',p,(.29,.105,.065),'Pale',.008)
 lights.append({'mesh':role,'xyz':p,'material':'glow_a','rgb_linear':[.90,.81,.48]})
def cable(n,name,pts,r,k):
 cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=5;cu.bevel_depth=r;cu.bevel_resolution=1
 sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(pts)-1)
 for p,c in zip(sp.bezier_points,pts):p.co=c;p.handle_left_type=p.handle_right_type='AUTO'
 o=bpy.data.objects.new(name,cu);s.collection.objects.link(o);o.data.materials.append(M[k]);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
 bpy.ops.object.convert(target='MESH');paint_uv(o,1.12);add(n,o)
# Seamed technical landscape: long front loading throat, intentional lit point, side damp trough.
F('s_grade','Shattered asphalt apron and porch shoulder',-22.92,22.82,-34.7,-24.0,0,.23,'Road')
F('s_grade','West returned ground service passage',-22.84,-18.44,-24.0,28.4,0,.23,'Road')
F('s_grade','East protected maintenance alley',18.44,22.74,-24.0,28.4,0,.23,'Road')
F('s_grade','Rear open low grass concrete yard',-22.84,22.74,27.7,30.2,0,.23,'Road')
for z, x0,x1,y0,y1,id in [(0,-18.5,18.5,-24,27.75,0),(3.84,-18.5,18.5,-21.6,26.60,1),(7.68,-14.85,15.80,-19.20,24.7,2)]:
 if id==0:F('i_slab','Continuous structural grade plate',x0,x1,y0,y1,z)
 else:
  hx0,hx1,a,b=(5.26,8.58,-12.09,-4.901) if id==1 else (-9.66,-6.48,5.71,12.906)
  for lx,rx,yy0,yy1 in [(x0,hx0,y0,y1),(hx1,x1,y0,y1),(hx0,hx1,y0,a),(hx0,hx1,b,y1)]:
   F('i_slab','Actual stair-hole slab with dry sides',lx,rx,yy0,yy1,z,.24,'Concrete')
 W('s_rc','Resilient west precast primary wall','Y',x0,y0,y1,z,z+3.84,'Ribbed')
 W('s_rc','Resilient east precast primary wall','Y',x1,y0,y1,z,z+3.84,'Ribbed')
 W('s_rc','Rear heat-baffled concrete panels','X',y1,x0,x1,z,z+3.84,'Concrete')
 if id==0:openwall('s_rc','Grade deep recessed loading envelope','X',y0,x0,x1,z,3.84,[('Wiring_Entry',-1.88,1.88,2.73),('Loading_Side_Access',10.61,14.1,2.55)],'Ribbed',.54)
 else:
  for a,b in [(x0,-8.44),(-8.44,2.70),(2.70,x1)]:W('s_rc','Upper organic cast plane layered edge','X',y0,a,b,z,z+3.84,'Ribbed' if a<0 else 'Panel',.42)
 if id==0:
  for x in (-1.45,12.30):F('i_slab','Door raft true edges over matching apron seam',x-1.62,x+2.3,-24.31,-23.73,.010,.085,'Steel')
# Above-grade roof offsets + west planted and flooded sidewall channels.
for a,b0,c0,d,z in [(-18.5,18.5,-24,-21.6,3.84),(-18.5,18.5,26.6,27.75,3.84),(-18.5,-14.85,-21.6,26.6,7.68),(15.8,18.5,-21.6,26.6,7.68),(-14.85,15.8,-21.6,-19.2,7.68),(-14.85,15.8,24.7,26.6,7.68),(-14.85,-4.8,-19.2,24.7,11.52),(-2.96,15.8,-19.2,24.7,11.52),(-4.8,-2.96,-19.2,10.0,11.52),(-4.8,-2.96,14.5,24.7,11.52)]:
 F('s_roof','Overlapping pressure roof tiers cut one actual day opening',a,b0,c0,d,z,.24,'Concrete')
for j,(x,y,w,h,z) in enumerate([(-11.15,-.86,6.64,3.77,13.63),(-11.38,9.2,5.42,2.76,12.95),(5.65,12.63,7.82,2.37,12.78),(10.42,-10.09,5.22,1.95,12.51),(-16.79,-10.67,2.58,2.47,8.94)]):
 B('s_stack','Roof fluid exchanger anchored to existing beam', (x,y,z),(w,5.1,h),'Metal',.043)
 F('s_stack','Stepped upper pressure housing cap',x-w*.53,x+w*.51,y-2.72,y+2.67,z+h*.50+.13,.22,'Worn')
 for tx in [-.31,0,.31]:
  xx=x+w*tx; yy=y-2.59
  B('s_stack','Deep dark mechanical chiller mouth blocked screen',(xx,yy,z),(w*.225,.12,h*.50),'Dark',.023)
  for row in range(6):B('s_stack','Steel fin screen protection in housing return',(xx,yy-.13,z-h*.18+row*h*.067),(w*.215,.16,.052),'Steel')
 for xh in (-.35,.35):
  H('s_stack','External thermal process conduit attached at roof',(x+w*xh,y-2.58,z-h*.38),(x+w*xh,y-3.17,z-h*.50),.12,.13)
# Huge asymmetric distinctive wet coolant towers and brackets anchored to east service wall.
for j,(x,y,z,rr,dep) in enumerate([(18.62,-8.73,8.37,1.83,9.12),(19.33,-3.75,8.69,1.67,8.91),(18.62,1.01,7.25,1.55,7.88)]):
 C('s_coolant','Static damp coolant return reservoir vertical steel tin',(x,y,z),rr,dep,'Worn')
 for sgn in [-1,1]:
  C('s_coolant','Rusted band cuff seats at shell tip',(x,y,z+sgn*(dep*.5-.14)),rr*1.041,.18,'Steel')
 for i in range(3):
  zz=z-dep*.35+i*dep*.28
  C('s_coolant','Wrung welded reinforcing band around concrete side wall',(x,y,zz),rr*1.033,.15,'Steel')
  for yy in (y-rr*.49,y+rr*.49):
   H('s_coolant','Heavy welded truss arm holding mass to primary wall',(17.97,yy,zz-.24),(x+rr*.80,yy,zz-.13),.22,.23)
   H('s_coolant','Tension return to original ladder channel',(17.88,yy,zz-.82),(x+rr*.66,yy,zz-.15),.14,.16)
 for i in [0,1]:
  yy=y+(-.42 if i==0 else .40)*rr; zz=z-dep*.5+.45+i*.71
  C('s_coolant','Flanged unsupported end collar retained in wreck steel',(x+rr*.91,yy,zz),.25,.31,'Steel',(1,0,0))
  H('s_coolant','Cut return at visible mounting weld',(x+rr*.99,yy,zz),(x+rr+.55,yy,zz-.45),.157,.15)
# Visible flange grouped street composition: security service roof graft and legs, no gated real functionality.
for x in [-5.62,4.87]:
 B('s_front','Pier carriage grounds expanded entry and service cover',(x,-25.78,1.65),(.50,.76,3.30),'Ribbed',.045)
 H('s_front','Triangulated bracket set from old pier to patched roof',(x,-25.85,2.38),(x,-23.94,3.36),.22,.19)
for j in range(8):
 x=-5.52+j*1.52
 o=B('s_front','Patched protective lopsided loading lip planted outer beam',(x,-25.01,3.46+math.sin(j*.83)*.099),(1.57,2.68,.15),'Worn' if j in (1,2,6) else 'Metal')
 o.rotation_euler.x=.09+.012*j
for j,(x,w,h) in enumerate([(-14.42,5.72,2.41),(-8.17,4.15,2.56),(7.88,4.11,2.46),(16.5,3.31,2.48)]):
 B('s_front','Non-operating facade vent recess returned into real installed frame',(x,-24.225,1.69),(w,.154,h),'Dark')
 for a in (-.48,.48):B('s_front','Vent stack edge panel side reveal',(x+a*w,-24.41,1.64),(.14,.495,h+.04),'Steel')
 for a in range(8):
  B('s_front','Louver built in gap behind depth plane',(x,-24.429,1.16+a*.145),(w-.22,.26,.061),'Steel' if (a+j)%4 else 'Worn')
 B('s_front','Wash runner with raised lintel',(x,-24.459,2.63),(w+.22,.66,.16),'Ribbed')
 for k in (-1,1):H('s_front','Shield lost panel bracket angles to face',(x+k*w*.40,-24.76,2.6),(x+k*w*.42,-24.15,2.12),.069,.074)
# Tall attached recovered glyph bladelight survives until first door, no literal text.
B('s_front','Perpendicular steel held sign carcass',(-3.93,-24.92,4.25),(.24,1.33,2.20),'Worn')
H('s_front','Blade bracket aligns with upper ring beam',(-3.93,-23.52,4.97),(-3.93,-25.49,4.97),.20,.16)
for i in range(4):
 z=5.05-i*.405;y=-24.92
 H('s_front','Invented vector broken sign shape',(-4.072,y-.31,z),(-4.072,y+.23,z-.195),.081,.038,'Paint')
 H('s_front','Invented vector terminal curve',(-4.071,y+.08,z+.021),(-4.071,y-.12,z-.25),.061,.033,'Paint')
# Dark row rings and continuous meandering physical building routes.
openwall('i_walls','Interior pressure bay first story','X',-15.20,-18.28,18.27,0,3.60,[('Main_Line',-2.34,2.34,2.63),('Field_Stores',12.13,15.07,2.60)],'Plaster',.34)
openwall('i_walls','Interior pressure bay partitions connected','X',4.67,-18.25,18.25,0,3.60,[('Main_Service_Forward',-2.28,2.28,2.61),('Side_Water_Dry',-12.85,-9.18,2.59),('East_Utility',11.2,14.14,2.55)],'Plaster',.35)
openwall('i_walls','Second story rack deck corridor transition','X',1.47,-18.26,18.26,3.84,3.61,[('Glass_Scrap_Racks',-3.3,3.3,2.58),('East_Room',10.71,14.42,2.55),('West_Redundant_Stair',-11.18,-6.62,2.57)],'Plaster',.33)
openwall('i_walls','Third story valve lab branching fire door','X',17.1,-14.60,15.56,7.68,3.56,[('Control_Room',-10.15,-5.72,2.55),('Roof_Emergency_Transfer',4.63,8.36,2.51)],'Plaster',.26)
# Disconnected mock cabinets model true empty voids and jumpered night cables, not offensive or operating circuitry.
def rack(row,x,y,z,mode=0):
 B('i_racks','Physical steel feet under dark rack', (x,y,z+.074),(1.32,1.11,.142),'Steel')
 for ex in (-.55,.55):
  for ey in (-.47,.47):B('i_racks','Painted old rectifier perimeter uprights',(x+ex,y+ey,z+1.09),(.089,.093,2.07),'Steel')
 B('i_racks','Long top cap panel under a cable entry knockout',(x,y,z+2.127),(1.26,1.05,.16),'Worn')
 B('i_racks','Discolored sealed back actual mesh',(x,y+.465,z+1.10),(1.15,.12,1.92),'Panel')
 for k in range(5):
  zz=z+.32+k*.349
  if (k+mode)%5==0: continue
  B('i_racks','Withdrawn server chassis projecting at each rail',(x,y-.012,zz),(.99,.858,.218),'Dark')
  for xx in [-.34,0,.34]:B('i_racks','Nonemissive slot display and dusty label plate',(x+xx,y-.486,zz),(.27,.113,.094),'Panel')
  for side in (-1,1):B('i_racks','Rack stopper face and dry loop ears',(x+side*.47,y-.44,zz),(.060,.19,.10),'Steel')
 if mode==2:
  B('i_racks','Bent over-rated incomplete sheath plate against end',(x-.685,y,z+1.12),(.095,1.02,1.54),'Metal')
for j,(x,z) in enumerate([(-12.89,0),(-8.49,0),(8.43,0),(12.91,0),(-13.10,3.84),(-5.14,3.84),(5.17,3.84),(13.09,3.84),(-11.96,7.68),(2.02,7.68),(10.7,7.68)]):
 ystart=-9.70 if z<7 else -8.30
 for i in range(4):rack(j,x,ystart+i*2.12,z,(j+i)%3)
 for side in (-.56,.56):
  H('i_trays','Real dead ladder tray side rail running above disconnected servers',(x+side,ystart-.29,z+3.05),(x+side,ystart+6.74,z+3.05),.073,.070)
 for k in range(13):
  yy=ystart-.26+k*.547
  H('i_trays','Discrete physical crossbar supports abandoned lines',(x-.58,yy,z+3.04),(x+.58,yy,z+3.04),.045,.068)
  if k%4==0:H('i_trays','Downrod anchors into actual concrete soffit',(x+.44,yy,z+3.05),(x+.44,yy,z+3.61),.043,.048)
 for i in range(3):
  yy=ystart+i*2.12
  cable('i_trays','Dead slack cables dangling into dark cabinet',[ (x-.33,yy+.03,z+3.01),(x-.45,yy+.15,z+2.68),(x-.26,yy+.39,z+2.35),(x-.13,yy+.43,z+2.08)],.025,'Cable')
# Affordances with real slope and enough vertical head clearance at the first floor.
def stair(gp,ident,x,y,z):
 for j in range(22):
  yy=y+(j+.5)*.326;zz=z+(j+1)*3.84/22
  F(gp,'Optically legible cast solid utility tread',x-1.33,x+1.33,yy-.164,yy+.164,zz,.181,'Concrete')
  F(gp,'Visible anti-slip front nosing strip',x-1.31,x+1.31,yy-.160,yy-.108,zz+.006,.019,'Steel')
  treads.append({'p':[x,yy,zz],'name':ident+'_'+str(j+1)})
 for ex in [-1.278,1.278]:
  a=Vector((x+ex,y,z+.02));b=Vector((x+ex,y+22*.326,z+3.84))
  H(gp,'Steel stringer rail fits each repeated geometry',a,b,.13,.15)
  H(gp,'Hand grip along full verified route',a+Vector((0,0,.94)),b+Vector((0,0,.94)),.061,.067)
  for f in (.06,.22,.48,.66,.85,.97):
   p=a.lerp(b,f);H(gp,'Post fixed into slab edge',p,p+Vector((0,0,.95)),.055,.052)
stair('i_stairs','Ground_to_Data',6.92,-12.04,0)
stair('i_stairs','Data_to_Control',-8.06,5.76,3.84)
for xx,y0,y1,z in [(5.16,-12.06,-4.89,3.84),(8.68,-12.06,-4.89,3.84),(-9.75,5.76,12.95,7.68),(-6.40,5.76,12.95,7.68)]:
 for y in (y0,y0+(y1-y0)/2,y1):H('i_guard','Bolted open stair edge guard stand',(xx,y,z+.02),(xx,y,z+.96),.081,.083)
 H('i_guard','Real continuous top guardrail along slab edge',(xx,y0,z+.95),(xx,y1,z+.95),.086,.081)
# Frosty stained cistern retaining / local weather; keep west departure paths dry and free.
for x,y,z,k in [(-14,14,0,'Worn'),(-8.84,19.1,0,'Panel'),(10.53,19.20,0,'Worn'),(13.19,21.26,3.84,'Worn')]:
 B('i_util','Old ground cabinet cast cage at safe offset',(x,y,z+.92),(2.41,1.43,1.82),k,.036)
 for u in range(6):
  B('i_util','Vent plates outside accurate real housing depth',(x,y-.764,z+.52+u*.168),(2.24,.18,.059),'Steel')
 for ex in (-.75,.75):H('i_util','Disconnected conduit rises alongside cabinet',(x+ex,y+.67,z+.24),(x+ex,y+.72,z+2.76),.10,.11)
for x in [11.31,13.82,16.02]:
 F('i_water','Shallow dampness patch off the dry clearance strip',x-1.20,x+1.1,20.7,25.12,.027,.028,'Water')
# Poly Haven scanned Power Box 01 raw only, never the third-party generator pack.
def fitted(path,role,p,d,subset=None):
 old=set(s.objects);bpy.ops.import_scene.fbx(filepath=str(path));new=[o for o in s.objects if o not in old];objs=[o for o in new if o.type=='MESH' and (subset is None or subset in o.name)]
 assert objs,(path,subset,[o.name for o in new])
 V=[o.matrix_world@v.co for o in objs for v in o.data.vertices]
 a=Vector([min(v[i] for v in V) for i in range(3)]);b=Vector([max(v[i] for v in V) for i in range(3)]);mid=(a+b)*.5
 for o in objs:
  transformed(o,lambda v:Vector([p[i]+(v[i]-mid[i])*d[i]/(b[i]-a[i]) for i in range(3)]))
  o.data.materials.clear();o.data.materials.append(M['Worn'])
  for face in o.data.polygons:face.material_index=0
  paint_uv(o,1.03)
  nt=triangle_count([o])
  if nt>13100:
   mod=o.modifiers.new('Static retopology with provisional ratio','DECIMATE');mod.ratio=12800/nt
  add(role,o)
 for o in new:
  if o not in objs:bpy.data.objects.remove(o,do_unlink=True)
fitted(D.parent/'prop_generator_and_electrical_cabinet'/'power_box_01.fbx','i_approved_box',(-5.51,-15.36,1.87),(1.38,.38,1.20))
fitted(D.parent/'prop_ceiling_pipe_duct_and_cable_bundle'/'A_straight_ceiling_service.fbx','i_approved_duct',(-9.0,-18.10,3.43),(4.29,1.02,.52),'DUCT')
lamp(1,'GroundPorch',(0,-24.27,2.57),'s_front')
lamp(2,'RackWayfinding',(0,-7.29,3.50))
lamp(3,'UpperAisle',(1.19,3.15,7.34))
lamp(4,'Switchboard',(-7.76,18.88,10.99))
lamp(5,'DryLabReturn',(13.28,13.48,3.49))
lamp(6,'FadedLoadingAnnex',(12.18,-24.26,2.42),'s_front')
for i,(x,y,z) in enumerate([(-16.94,-23.96,4.00),(-16.20,-23.98,4.12),(-11.17,-21.88,8.12),(-10.69,-21.9,8.07),(-7.39,-22.01,6.77),(3.22,-21.94,6.88),(11.73,-21.99,6.88),(12.03,-21.98,7.06),(16.49,-23.88,3.65),(19.33,-8.73,12.91)]):
 pts=[(x+math.sin(j*.81+i)*.157,y+math.cos(j+i)*.132,z-j*.29) for j in range(10)]
 cable('s_growth','Localized overgrown wet stem for physical roof hold',pts,.020,'Leaf')
 for j,p0 in enumerate(pts[2:]):
  p=Vector(p0)
  for side in [-1,1]:
   q=p+Vector((side*(.083+rng.random()*.12),-.08,-.13));mid=(p+q)*.5
   add('s_growth',part('Small real taper in reclaimed wall ivy',[p,mid+Vector((0,-.056,.046)),q,mid-Vector((0,-.062,.043))],[(0,1,2),(0,2,3)],M['Leaf'],width=0))
for j in range(6):
 h=j*.061
 cable('s_conduits','Long wired-dead sag through real wall roughcast ties',[(-17.1,-23.86,3.72+h),(-9.62,-24.06,3.32+h),(-2.87,-24.28,3.57+h),(7.01,-24.05,3.84+h),(13.34,-24.03,3.61+h),(17.69,-23.95,4.22+h)],.020,'Cable')
routes={
 'Field_concourse':[[0,-29.75,0],[0,-22.29,0],[0,-14.5,0],[0,-7.11,0],[0,8.3,0],[0,17.6,0],[2.93,17.6,0]],
 'Wet_east_alley_dry_center':[[0,7.3,0],[4.32,8.1,0],[10.3,10.6,0],[12.57,13.87,0],[12.58,17.22,0],[14.8,18.1,0]],
 'Primary_stair':[[0,-14.13,0],[3.68,-14.43,0],[6.92,-13.22,0],[6.92,-12.04,0],[6.92,-4.78,3.84],[6.92,-3.87,3.84],[3.11,-3.0,3.84],[0,-2.47,3.84],[0,8.59,3.84]],
 'Secondary_stair':[[0,9.14,3.84],[-3.44,6.67,3.84],[-7.22,4.77,3.84],[-8.06,5.44,3.84],[-8.06,5.76,3.84],[-8.06,13.09,7.68],[-8.06,15.61,7.68],[-8.06,18.91,7.68],[-4.86,20.31,7.68],[0.0,21.61,7.68]],
 'Data_Aisle_and_Coolant':[[0,-3.0,3.84],[0,4.0,3.84],[0,11.21,3.84],[1.0,15.43,3.84],[6.22,15.43,3.84],[9.41,15.43,3.84]]}
slots=[{'name':'ground casing bay','xyz':[3.32,17.7,0],'clear':[1.12,1.25]},{'name':'data dry landmark','xyz':[9.35,16.01,3.84],'clear':[1.16,1.25]},{'name':'upper archive land','xyz':[1.03,22.71,7.68],'clear':[1.3,1.2]},{'name':'rear east discarded valve','xyz':[15.72,18.62,0],'clear':[1.14,1.19]}]
res={}
for n,obs in g.items():
 chunks=[];chain=[];nt=0
 for o in obs:
  t=triangle_count([o])
  if nt+t>13750 and chain:chunks.append(chain);chain=[];nt=0
  chain.append(o);nt+=t
 if chain:chunks.append(chain)
 for i,ch in enumerate(chunks):
  o=merge_role(ch,n if len(chunks)==1 else n+'_'+str(i+1));clean(o);res[o.name]=o
def ext(n):return n.startswith('s_') or n in ['Lantern_01_GroundPorch','Lantern_06_FadedLoadingAnnex']
for kind in ['shell','interior']:
 obs=[o for n,o in res.items() if ext(n)==(kind=='shell')]
 bpy.ops.object.select_all(action='DESELECT')
 for o in obs:o.select_set(True)
 bpy.context.view_layer.objects.active=obs[0]
 bpy.ops.export_scene.fbx(filepath=str(out/('siltvault_data_center_'+kind+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',path_mode='RELATIVE',embed_textures=False,add_leaf_bones=False)
tri={n:triangle_count([o]) for n,o in res.items()};assert all(0<t<17000 for t in tri.values()),tri
manifest={'units':'meters','unit_scale':1,'axis_up':'Z','plot_m':[48,72],'floor_count':3,'floor_elevations_m':[0,3.84,7.68],'basement':{'chance':.9,'seed':62,'roll':roll,'included':roll<.9},'origin':[0,0,0],'triangles_by_object':tri,'doors':doors,'tread_samples':treads,'walking_paths':routes,'lights':lights,'chest_slots':slots}
(out/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=18;s.cycles.use_denoising=True;s.render.resolution_x=1110;s.render.resolution_y=730;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX'
world=bpy.data.worlds.new('Deep overcast roof stack');s.world=world;world.use_nodes=True;bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.28,.37,.33,1);bg.inputs[1].default_value=.45
def area(n,p,q,e,w,col):
 d=bpy.data.lights.new(n,'AREA');d.energy=e;d.size=w;d.color=col
 o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(q)-o.location).to_track_quat('-Z','Y').to_euler()
area('Actual sky as broad outdoor luminance',(17,-26,32),(-5,-13,5),23750,22,(.90,.98,.93))
area('Light through physical control-room aperture',(-3.8,12.2,11.16),(-2.5,15.8,8.62),210,.79,(.83,.93,.88))
for lamp0 in lights:
 x,y,z=lamp0['xyz'];area('Visible warm fixture correlated review throw',(x,y,z-.075),(x-.2,y+.98,z-2.36),154 if 'Porch' not in lamp0['mesh'] else 121,.52,(1,.91,.68))
B('review','Exterior review asphalt not exported',(0,0,-.30),(150,150,.09),'Road',0)
for n in M['Road'].node_tree.nodes:
 if n.type=='NORMAL_MAP':n.inputs['Strength'].default_value=.33
cam=bpy.data.cameras.new('Fixed review');co=bpy.data.objects.new('Fixed review',cam);s.collection.objects.link(co);s.camera=co
def view(n,p,q,l):
 co.location=p;co.rotation_euler=(Vector(q)-co.location).to_track_quat('-Z','Y').to_euler();cam.lens=l;s.render.filepath=str(out/n);bpy.ops.render.render(write_still=True)
view('preview_01_street_cooling_tower_and_loading.png',(25.5,-43,1.69),(0,-12,5.25),29)
view('preview_02_cooling_stack_and_broken_layers.png',(49,-43,30),(-1,-.23,7.2),34)
view('preview_03_coming_in_from_grit.png',(0,-24.48,1.69),(0,-11.20,1.67),22)
view('preview_04_dark_rust_rack_aisle.png',(2.39,-7.34,1.66),(9.37,-2.31,1.34),23)
view('preview_05_dry_control_turn_and_bulkhead.png',(-8.06,11.38,7.98),(-7.88,18.00,8.71),24)
view('preview_06_leak_room_alcove.png',(10.12,17.9,1.69),(13.22,21.73,1.21),26)
print('SILT62',len(tri),sum(tri.values()),max(tri.values()),roll,flush=True)
