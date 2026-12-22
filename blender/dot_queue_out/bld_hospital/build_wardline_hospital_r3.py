import bmesh
import math,random,json,hashlib,shutil
from pathlib import Path
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
out=D/'stage_r3'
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





# Wardline Hospital, deterministic three-storey retaining structure + basement.
rng=random.Random(60094); basement_rng=random.Random(60); roll=basement_rng.random(); assert roll<.9
s=bpy_init(); M={k:mat(k,k) for k in matspec}
M['Dark']=darkmat('Dead glass and deep well',(.020,.027,.022),.77)
M['Railing']=darkmat('Dull split enamel rail',(.135,.147,.101),.73)
M['Canvas']=darkmat('Salvaged smoke stained canvas',(.145,.151,.105),.91)
M['Leaf']=darkmat('Stressed shaded leaf',(.042,.064,.028),.85)
M['Flood']=darkmat('Sub-basement contaminated still water',(.025,.040,.034),.25)
M['Pale']=darkmat('glow_a',(.64,.61,.33),.42)
bs=M['Pale'].node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=(.89,.80,.48,1);bs.inputs['Emission Strength'].default_value=2.1
G={}; markers=[]; doors=[]; stair_checks=[]; routes={}; chest=[]
Z={-1:-3.84,0:0,1:3.84,2:7.68}
def add(g,o):G.setdefault(g,[]).append(o);return o
def B(g,n,p,d,key='Concrete',r=.022):
 o=dimbox(n,p,d,M[key],r)
 if key in matspec:paint_uv(o,matspec[key][2],(rng.random()*.7,rng.random()*.7))
 return add(g,o)
def F(g,n,x0,x1,y0,y1,z,t=.2,m='Concrete'):
 assert x1>x0 and y1>y0
 return B(g,n,((x0+x1)/2,(y0+y1)/2,z-t/2),(x1-x0,y1-y0,t),m,.012)
def W(g,n,axis,pos,a,b,z0,z1,mt='Concrete',t=.30):
 return B(g,n,((a+b)/2,pos,(z0+z1)/2) if axis=='X' else (pos,(a+b)/2,(z0+z1)/2),(b-a,t,z1-z0) if axis=='X' else (t,b-a,z1-z0),mt,.022)
def H(g,n,p,q,w,t,mt='Steel'):
 return add(g,beam(n,p,q,w,t,M[mt],.009))
def C(g,n,p,r,d,mt='Steel',axis=(0,0,1)):
 o=cyl(n,p,r,d,M[mt],axis,n=18,be=.005);paint_uv(o,1.6);return add(g,o)
def wall_open(g,n,axis,pos,lo,hi,z,h,holes,mt,t):
 p=lo
 for name,a,b,ht in holes:
  if a>p:W(g,n+' retained wall',axis,pos,p,a,z,z+h,mt,t)
  W(g,n+' continuous head',axis,pos,a,b,z+ht,z+h,'Ribbed',t)
  dp=[(a+b)/2,pos,z] if axis=='X' else [pos,(a+b)/2,z]
  doors.append({'name':name,'xyz':dp,'width':round(b-a,3),'height':ht})
  for edge in (a,b):
   d=(.07,t+.065,ht) if axis=='X' else (t+.065,.07,ht)
   q=(edge,pos,z+ht/2) if axis=='X' else (pos,edge,z+ht/2)
   B(g,'Returned door jamb',q,d,'Steel',.008)
  p=b
 if p<hi:W(g,n+' retained wall',axis,pos,p,hi,z,z+h,mt,t)
def lantern(i,p,tag,g='inside_fixture'):
 B(g,'Retained caged fixture frame',(p[0],p[1],p[2]+.115),(.48,.19,.115),'Steel')
 B('Lantern_%02d_%s'%(i,tag),'Dim yellow caged light lens',p,(.32,.105,.055),'Pale',.007)
 markers.append({'mesh':'Lantern_%02d_%s'%(i,tag),'material':'glow_a','xyz':p,'rgb_linear':[.89,.80,.48]})
# Staggered two wings with a lower raised trauma bridge and tiered front setbacks.
zones={-1:[(-22,19,-11,14)],0:[(-33,-10,-15,15),(-10,10,-15,15),(10,31,-10.8,15)],1:[(-33,-10,-13.4,15),(-10,10,-14.1,15),(10,31,-10.8,15)],2:[(-31,-10,-10.5,15),(-10,10,-12.1,15),(10,23,-8.1,15)]}
levels=[-1,0,1,2]
# No ground slab crosses lower stair void; east/west forecourts are separately bounded.
F('shell_grade','Front covered ambulance ramp approach',-34.1,32,-21.9,-15.0,0,.23,'Road')
F('shell_grade','East paved setback apron',10,33,-15,-10.8,0,.23,'Road')
F('shell_grade','West service apron',-35.6,-33,-18,16,0,.23,'Road')
F('shell_grade','Eastern perimeter service skirt',31,34.9,-11,16,0,.23,'Road')
F('shell_grade','Rear paved receiving apron',-34,33,15,17.8,0,.22,'Road')
for ix in levels:
 z=Z[ix];fgroup='inside_grade_'+str(ix+1)
 for x0,x1,y0,y1 in zones[ix]:
  if x0<=-3<x1:
   # Lower base supports groundwater rooms without a pit under own stair;
   # occupied floor split rectangular opening supports the exact switchback.
   if ix==-1:F(fgroup,'Continuous pump room slab',x0,x1,y0,y1,z)
   else:
    for lo,hi,a,b in [(x0,-2.61,y0,y1),(3.24,x1,y0,y1),(-2.61,3.24,y0,5.15),(-2.61,3.24,9.56,y1)]:
     F(fgroup,'Floor plate with exact connected stair aperture',lo,hi,a,b,z)
  else:F(fgroup,'Occupied nested wing slab',x0,x1,y0,y1,z)
  if x0==-33 or x0==-31 or ix==-1:W('shell_wall','Retaining or outer substantial end wall','Y',x0,y0,y1,z,z+3.84,'Ribbed',.35)
  if x1>=23 or ix==-1:W('shell_wall','Retaining or outer substantial end wall','Y',x1,y0,y1,z,z+3.84,'Concrete',.35)
  W('shell_wall','North backing and fire-rated separation','X',y1,x0,x1,z,z+3.84,'Concrete',.29)
  if ix==0 and x0==-10:
   wall_open('shell_wall','Entry through buried trauma bridge','X',y0,x0,x1,z,3.84,[('Ambulance_Entry',-1.75,1.75,2.66)],'Ribbed',.44)
  elif ix==-1:
   W('shell_wall','Unbroken basement retaining face','X',y0,x0,x1,z,z+3.84,'Ribbed',.45)
  else:
   # Two one-third-height concrete spandrels, then actual narrow shortened bays with real interior depth.
   W('shell_wall','Front structural spandrel','X',y0,x0,x1,z,z+1.04,'Concrete',.34)
   W('shell_wall','Deep tier beam over fenestration','X',y0,x0,x1,z+2.79,z+3.84,'Ribbed',.37)
   count=max(3,round((x1-x0)/3.72)); pitch=(x1-x0)/count
   for b in range(count):
    a=x0+pitch*b; cx=a+.51*pitch
    for j in ([0,1] if b==count-1 else [0]):
     ex=(a+.31 if j==0 else x1-.26)
     B('shell_front','Original in-situ piers between actual recessed bays',(ex,y0-.13,z+1.90),(.53,.53,1.74),'Concrete')
    width=pitch-.61
    if (ix,b,round(x0)) in [(1,2,-33),(2,0,10),(1,1,-10),(2,4,-31)]:
     for fy in [z+1.16,z+2.60]:
      B('shell_front','Saved sash retaining one original dry side',(cx,y0+.07,fy),(width,.22,.073),'Steel')
     B('shell_front','Old broken sill of unfilled louvre',(cx,y0-.04,z+1.07),(width,.5,.12),'Steel')
     for rx in [cx-width*.29,cx+width*.37]:
      H('shell_front','Bar retained against broken shutter jamb',(rx,y0+.12,z+1.12),(rx+.10,y0+.06,z+2.77),.06,.06)
    else:
     B('shell_front','Recessed mostly dead glass or patched inlet',(cx,y0+.20,z+1.92),(width,.13,1.62),'Worn' if (b+ix)%5==0 else 'Dark')
     B('shell_front','Reclaimed mullion with physical near edge and gaskets',(cx,y0-.01,z+1.92),(.076,.22,1.78),'Steel')
     for zz in [z+1.03,z+2.77]:B('shell_front','Sill and dropped run around opening',(cx,y0-.156,zz),(width,.43,.13),'Steel')
# Seal incomplete wing step returns (each y mismatch has real weather face).
for j in (0,1,2):
 z=Z[j];ww,wc,we=zones[j]
 for x,p,q in [(-10,ww[2],wc[2]),(10,wc[2],we[2])]:
  if abs(p-q)>.1:W('shell_wall','Between tier exposed stepped return','Y',x,min(p,q),max(p,q),z,z+3.84,'Ribbed',.33)
# Top roof with two actual skylights admitting daylight to upper ward and stair service interior.
for x0,x1,y0,y1 in [(-31,-21,-10.5,15),(-19,-10,-10.5,15),(-21,-19,-10.5,-2),(-21,-19,4.7,15),(-10,10,-12.1,15),(10,23,-8.1,15)]:
 F('shell_roof','Upper roof over overlapping ward bars',x0,x1,y0,y1,11.52,.19,'Concrete')
for x0,x1,p,q,z in [(-33,-31,-13.4,15,7.68),(-31,-10,-13.4,-10.5,7.68),(-10,10,-14.1,-12.1,7.68),(23,31,-10.8,15,7.68),(10,23,-10.8,-8.1,7.68),(-33,-10,-15,-13.4,3.84),(-10,10,-15,-14.1,3.84)]:
 F('shell_roof','Reused setback gallery platform',x0,x1,p,q,z,.22,'Ribbed')
 B('shell_roof','Structural ledge edge and rain trough',((x0+x1)/2,p+.08,z+.29),(x1-x0,.24,.59),'Steel')
# Entrance canopy projects below real two-tier trauma bridge.
for i,x in enumerate([-7.72,-4.62,3.31,6.94]):
 B('shell_bridge','Heavy diagonal skirt-cast bridge pier',(x,-17.73,1.65),(.57,.82,3.30),'Ribbed',.055)
 H('shell_bridge','Knee carries old canopy over exposed loading lane',(x,-17.81,2.31),(x,-15.24,3.34),.23,.27)
for j in range(15):
 x=-8.36+j*1.16
 ob=B('shell_bridge','Undulating ambulance canopy skin course',(x,-16.58,3.37+(j%3)*.015),(1.18,4.05,.16),'Metal' if j in (0,1,2,7,10,13) else 'Worn')
 ob.rotation_euler.x=.037+(j%4)*.019
B('shell_bridge','Original horizontal utility connection behind burn patch',(0,-14.65,4.35),(18.05,.53,.92),'Panel')
lantern(1,(0,-16.31,3.21),'TriageCanopy','shell_bridge')
# Nest large necessary architecture on three levels of west roof and east service return.
for x,y,d,zz in [(-26.2,5.7,(5.82,6.22,2.39),12.72),(-4.6,8.1,(4.22,4.29,1.83),12.43),(26.55,8.17,(4.46,3.66,2.16),8.77)]:
 B('shell_plant','Sunk roof mechanical enclosure independent formed plinth',(x,y,zz-d[2]/2+.09),(d[0]+.5,d[1]+.35,.18),'Ribbed')
 B('shell_plant','Stepped filters building-scale upper mass',(x,y,zz),d,'Metal')
 F('shell_plant','Supported unequal equipment weather cap',x-d[0]*.50,x+d[0]*.53,y-d[1]*.56,y+d[1]*.55,zz+d[2]/2+.12,.19,'Worn')
 for j in [-1,0,1]:
  for i in range(5):B('shell_plant','Actual anchored roof exchanger narrow louver',(x+j*d[0]*.29,y-d[1]*.51,zz-.38+i*.14),(d[0]*.23,.17,.061),'Steel')
for x,y,z,r in [(-25.7,-4.94,12.41,1.07),(-27.32,-2.52,12.19,.83),(19.92,4.0,12.11,.66),(25.48,3.70,8.47,.76)]:
 for w in (-.58,.58):B('shell_plant','Lateral strapped mounted roof tank supports',(x+r*w,y,z-.73),(.18,1.4,.39),'Steel')
 C('shell_plant','Capped heavy salvage humidifier tank',(x,y,z),r,1.24,'Worn')
 C('shell_plant','Tanked rim with rust seam',(x,y,z+.65),r*1.035,.082)
 H('shell_plant','Housing strike protection and visible riser',(x+r*.91,y,z-.42),(x+r+1.02,y,z-.79),.12,.131)
# Real exterior balcony fragments and visible cross-braced services placed outside playable facade lanes.
for ix,xs,y in [(0,[-27,-22],-15.14),(0,[19,23],-10.98),(1,[-28,-24,-20],-13.65),(2,[-25,-18],-10.55),(1,[14,19,24,29],-10.96)]:
 z=Z[ix]
 for j,x in enumerate(xs):
  B('shell_depth','Unequal inset utility unit with structural return',(x,y-.245,z+1.09),(1.25,.62,.67),'Worn')
  for i in range(4):B('shell_depth','Cowl slat', (x,y-.601,z+.90+i*.118),(1.01,.16,.043),'Steel')
  for sgn in (-1,1):
   H('shell_depth','Supporting angle that ties back to concrete',(x+sgn*.42,y-.61,z+.79),(x+sgn*.51,y+.10,z+.47),.065,.071)
for z,x,y,w in [(4.03,-25.1,-13.64,7.65),(7.9,-23.7,-10.61,6.18),(4.07,26.38,-11,6.9)]:
 B('shell_depth','Inactive external maintenance catwalk lip',(x,y-.77,z),(w,1.76,.21),'Steel')
 for j in [-.45,-.16,.17,.45]:
  H('shell_depth','Welded suspended cross-brace to previous structure',(x+j*w,y-.13,z-.89),(x+j*w,y-1.55,z-.05),.10,.13)
  H('shell_depth','Attached rails office service walk',(x+j*w,y-1.58,z),(x+j*w,y-1.58,z+.95),.062,.067)
 H('shell_depth','Narrow protected top rail',(x-w*.46,y-1.58,z+.93),(x+w*.46,y-1.58,z+.93),.074,.071)
# Bent blade ward identifier, nonemissive invented glyphs.
B('shell_depth','Ward blade twin gusset projecting perpendicular',(-6.95,-15.74,6.2),(.20,2.02,.21),'Steel')
B('shell_depth','Tall dead blade with backing and crack seam',(-6.95,-16.27,5.36),(.19,1.41,2.30),'Worn')
for j in range(4):
 y=-16.21+.17*math.sin(j*3);z=6.08-j*.49
 H('shell_depth','Invented letter panel raised incident stripe',(-7.054,y-.27,z),(-7.054,y+.26,z-.23),.067,.045,'Railing')
 H('shell_depth','Invented deep scoring second branch',(-7.057,y+.01,z-.21),(-7.057,y-.15,z-.34),.046,.039,'Railing')
# Clinical corridor/cross-rooms. Gate low open space only via actual framed holes.
for ix in levels:
 z=Z[ix];lab={-1:'Pumps',0:'Triage',1:'Inpatient',2:'Isolation'}[ix]
 left=-22 if ix==-1 else (-31 if ix==2 else -33)
 right=19 if ix==-1 else (23 if ix==2 else 31)
 fy=zones[ix][0][2]; iy=zones[ix][-1][2]
 wall_open('inside_rooms_'+str(ix+1),lab+' left medical threshold','Y',-10,fy,14.75,z,3.63,[(lab+'_West',-2.40,.18,2.62),(lab+'_Stores',10.8,12.93,2.49)],'Plaster',.27)
 wall_open('inside_rooms_'+str(ix+1),lab+' east medical threshold','Y',10,iy,14.75,z,3.63,[(lab+'_East',-2.40,.18,2.62),(lab+'_Transfer',10.8,12.93,2.49)],'Plaster',.27)
 for a,b,x in [(left+.27,-10.13,-19),(10.13,right-.20,16.6)]:
  off=.24 if ix==2 else 0
  wall_open('inside_rooms_'+str(ix+1),lab+' north partition','X',2.65+off,a,b,z,3.63,[(lab+('_WardW' if x<0 else '_WardE'),x-1.17,x+1.17,2.49)],'Ribbed',.240)
 # physical stairwell guards along the north open hatch (not in path), look through layers.
 for x in [-2.45,-1.35,-.26,.83,1.92,3.04]:
  H('inside_guard_'+str(ix+1),'Metre-high rail anchored to stair opening', (x,9.60,z+.02),(x,9.60,z+1.08),.072,.071)
 H('inside_guard_'+str(ix+1),'Top hand safety rail at real stairwell hatch',(-2.48,9.60,z+1.04),(3.23,9.60,z+1.04),.088,.084)
 if ix>-1:
  H('inside_guard_'+str(ix+1),'Concrete wall tie stair opening south edge',(-2.52,5.10,z+.97),(3.15,5.10,z+.97),.081,.073)
  for x in [-2.52,-.69,1.16,3.12]:H('inside_guard_'+str(ix+1),'South lip footing',(x,5.10,z+.02),(x,5.10,z+.98),.072,.071)
 # Trajectory routes visit actual rooms then shelves near walls, maintaining clinical core open.
 routes[lab+'_Run']=[[-4.45,3.26,z],[-5.20,-1.10,z],[-12.6,-1.10,z],[-19,-1.10,z],[-19,6.2,z],[-19,4.25,z],[-19,-1.1,z],[-4,-1.1,z],[11.7,-1.1,z],[16.6,-1.1,z],[16.6,6.4,z]]
 chest.append({'name':lab+'_dry_kit','xyz':[16.6,7.52,z],'clear':[1.18,1.28]})
 if ix==0:lantern(2,(-5.75,-4.7,3.52),lab)
 if ix==1:lantern(3,(3.69,7.1,7.37),lab)
 if ix==2:lantern(4,(-25.55,11.06,11.25),lab)
 # differing bed/service histories left wards, fixtures stay adjacent to side walls.
 if ix==-1:
  floor='inside_water'
  F(floor,'Shallow nonplayable flooded equipment strip',11.84,18.77,9.5,13.6,z+.055,.028,'Flood')
  for q in [12.31,13.78,15.33,17.05,18.01]:
   B('inside_contents','Grounded pumps and valves below ward',(q,12.23,z+.55),(1.05,1.01,1.10),'Worn')
   C('inside_contents','Inert pump disk and attached valve riser',(q,12.23,z+1.35),.23,.49)
 elif ix==0:
  for j in range(4):
   x=-28.8+j*2.02
   B('inside_contents','Flat folded triage table sheet',(x,11.86,z+.82),(1.47,.65,.11),'Worn')
   for x0 in [-.62,.62]:H('inside_contents','Attached table stanchion',(x+x0,11.96,z+.03),(x+x0,11.96,z+.79),.091,.11)
 else:
  for j in range(3):
   x=-28.85+j*2.71; yy=12.90
   B('inside_contents','Bed frame chassis recovered from old ward steel',(x,yy,z+.50),(1.22,2.12,.15),'Steel')
   B('inside_contents','Clouded creased old bunk mattress',(x,yy,z+.654),(1.13,1.99,.16),'Canvas',.048)
   B('inside_contents','Torn tucked pillow seam',(x,yy+.69,z+.775),(.80,.39,.09),'Canvas',.037)
   for side in [-1,1]:
    H('inside_contents','Attached headboard upright',(x+side*.51,yy+.98,z+.06),(x+side*.51,yy+.98,z+1.15),.058,.066)
    H('inside_contents','Front frame caster height',(x+side*.51,yy-.98,z+.07),(x+side*.51,yy-.98,z+.59),.059,.067)
    C('inside_contents','Seated stretcher rubber tyre',(x+side*.51,yy-.98,z+.077),.075,.056,'Dark',(1,0,0))
   H('inside_contents','Bed head rail joins uprights',(x-.51,yy+.98,z+1.10),(x+.51,yy+.98,z+1.10),.062,.064)
   if j<2:
    H('inside_contents','Bolted suspended bank of curtain track',(x-.8,yy+.51,z+2.91),(x-.78,yy-1.35,z+2.91),.052,.059)
    H('inside_contents','Hanger runs into actual ceiling soffit',(x-.8,yy+.16,z+2.91),(x-.8,yy+.16,z+3.67),.045,.048)
    vr=[]
    for k in range(17):
     Y=yy+0.72-.107*k; X=x-.78+math.sin(k*1.39)*(.062+.013*k); h=1.24+.11*math.cos(k*.54)
     vr.extend([(X,Y,z+2.89),(X+.02*math.cos(k*.51),Y,z+h)])
    faces=[(i,i+1,i+3,i+2) for i in range(0,30,2)]
    add('inside_contents',part('Staggered sterile curtain now torn along actual lower edge',vr,faces,M['Canvas'],width=0))
# Four deliberate switchback stair levels linked by true landings.
for ix in [-1,0,1]:
 z=Z[ix];G1='inside_stair_'+str(ix+1)
 for lane,y0,y1 in [('Lower',5.23,7.15),('Upper',7.45,9.4)]:
  for j in range(11):
   if lane=='Lower':a=-2.61+j*.326;b=a+.329; zz=z+(j+1)*3.84/22
   else:b=.976-j*.326;a=b-.329;zz=z+1.92+(j+1)*3.84/22
   F(G1,'Solid attached flight tread and web',a,b,y0,y1,zz,.17,'Ribbed')
   if lane=='Lower' or j<10: stair_checks.append({'p':[(a+b)/2,(y0+y1)/2,zz],'name':f'{ix}_{lane}_{j}'})
  # Attach narrow stringers to landing plates; omit center rail projecting across link.
  es=(-2.59,.98)
  for edge in (y0+.04,y1-.04):
   p=(es[0],edge,z+.045 if lane=='Lower' else z+3.82);q=(es[1],edge,z+1.92 if lane=='Lower' else z+1.96)
   H(G1,'Steel stair stringer continuing to landing',p,q,.10,.14)
   H(G1,'Continuous gripped edge handrail',(p[0],edge,p[2]+.97),(q[0],edge,q[2]+.97),.059,.055)
   for fs in (0.06,.39,.75,.94):
    r=Vector(p).lerp(Vector(q),fs)
    H(G1,'Set bar clear of real stair edges',tuple(r),tuple(r+Vector((0,0,.97))),.051,.052)
 F(G1,'Half-height concrete turning landing with real bay support',.972,3.23,5.23,9.40,z+1.92,.24,'Concrete')
 routes[f'Switchback_{ix}_to_{ix+1}']=[[-4.45,3.26,z],[-4.45,6.20,z],[-2.63,6.20,z],[1.20,6.20,z+1.92],[2.04,6.20,z+1.92],[2.04,8.41,z+1.92],[.965,8.41,z+1.92],[-2.66,8.41,z+3.84],[-4.45,8.41,z+3.84],[-4.45,3.26,z+3.84]]
routes['Front_arrival']=[[0,-19.65,0],[0,-15.35,0],[0,-13.3,0],[0,-5.25,0],[-4.45,-2.0,0],[-4.45,3.26,0]]
# Fit parts of known allowed kit only; one known CC0 donor, no disallowed cached props.
def fit(path,g,p,dim,short=None):
 old=set(s.objects);bpy.ops.import_scene.fbx(filepath=str(path));loaded=[x for x in s.objects if x not in old];obs=[o for o in loaded if o.type=='MESH' and (short is None or short in o.name)]
 assert obs, (path,short,[o.name for o in loaded])
 vv=[o.matrix_world@v.co for o in obs for v in o.data.vertices]
 a=Vector([min(v[i] for v in vv) for i in range(3)]);b=Vector([max(v[i] for v in vv) for i in range(3)]);m=(a+b)*.5
 for o in obs:
  transformed(o,lambda v:Vector([p[i]+(v[i]-m[i])*dim[i]/(b[i]-a[i]) for i in range(3)]))
  o.data.materials.clear();o.data.materials.append(M['Steel'])
  for f in o.data.polygons:f.material_index=0
  paint_uv(o,1.7)
  nt=triangle_count([o])
  if nt>14000:
   mod=o.modifiers.new('UV-safe offline cap for no dense single chunk','DECIMATE');mod.ratio=13900/nt
  add(g,o)
 for o in loaded:
  if o not in obs:bpy.data.objects.remove(o,do_unlink=True)
fit(D.parent/'prop_ceiling_pipe_duct_and_cable_bundle'/'A_straight_ceiling_service.fbx','inside_ceiling',(-6.05,-9.03,3.39),(4.62,1.16,.55),'DUCT')
# Can be inspected separate from active ward; uses exact raw allowed Poly Haven frame (not bedding donor).
fit(D.parent/'prop_bed_frame_mattress'/'donor_old_bed_frame.fbx','inside_donor_bed',(-26.2,9.72,8.18),(1.12,2.07,.94))
B('inside_contents','Recovered thin ward bed mattress on approved original frame',(-26.2,9.72,8.32),(1.06,1.95,.15),'Canvas',.042)
# Laced salvage cable and isolated real growth concentrate in rainy joints.
def cable(g,n,pts,w,k):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.resolution_u=5;cu.bevel_depth=w;cu.bevel_resolution=1
 sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(pts)-1)
 for p,q in zip(sp.bezier_points,pts):p.co=q;p.handle_left_type=p.handle_right_type='AUTO'
 o=bpy.data.objects.new(n,cu);s.collection.objects.link(o);o.data.materials.append(M[k]);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
 bpy.ops.object.convert(target='MESH');paint_uv(o,.79);add(g,o)
for j in range(5):
 cable('shell_depth','Utility drop line bolted at older canopy', [(-25,-15.49,4.08+j*.067),(-16,-15.63,3.55+j*.078),(-8.42,-15.31,3.98+j*.049),(-2.07,-15.24,4.38+j*.052),(6.6,-15.24,4.21+j*.058),(11.3,-11.18,6.01+j*.051)],.017,'Steel')
for i,(x,y,z) in enumerate([(-30.3,-13.71,7.75),(-29.7,-13.72,7.72),(-22.32,-10.83,11.54),(-21.77,-10.85,11.58),(-19.09,-10.83,10.92),(-9.43,-14.72,7.75),(12.59,-11.28,7.58),(23.97,-11.28,7.69),(24.58,-11.28,7.65),(28.77,-11.24,6.84)]):
 pts=[(x+math.sin(k*.96+i)*.13,y-rng.random()*.13,z-k*.357) for k in range(12)]
 cable('shell_vegetation','Clumped actual secondary root run',pts,.017,'Leaf')
 for j in range(2,len(pts)):
  p=Vector(pts[j])
  for t in [-1,1]:
   q=p+Vector((t*(.10+rng.random()*.15),-.083,-.12)); mid=(p+q)/2
   add('shell_vegetation',part('Tapered live leaves at wet run', [p,mid+Vector((0,-.045,.049)),q,mid-Vector((0,-.05,.041))],[(0,1,2),(0,2,3)],M['Leaf'],width=0))

# Distinct healthcare use and repaired envelopes after actual player-height wall/threshold review.
F('inside_grade_1','Continuous threshold cap bridges beveled apron and main slab edges',-1.73,1.73,-15.34,-14.65,.008,.068,'Steel')
for x,j in [(-7.41,-1),(6.65,1)]:
 y=-9.11+(j+1)*.83
 F('inside_contents','Real folded reception form stand supports retrofit plinth',x-1.25,x+1.25,y-.42,y+.44,.115,.13,'Ribbed')
 B('inside_contents','Old locking triage catch bench after closure',(x,y,.61),(2.48,.81,1.0),'Worn',.047)
 B('inside_contents','Work surface with loose damaged edge above bench',(x+.045,y-.016,1.10),(2.56,.89,.15),'Panel',.032)
 for a in [-.64,0,.62]:
  B('inside_contents','Localized repair slide-out square visibly attached',(x+a,y-.426,.72),(.51,.070,.24),'Steel',.014)
 B('inside_contents','Casing salvaged clinical stamp plate and bezel',(x-.37,y+.13,1.25),(.60,.41,.25),'Dark',.035)
for ix in (1,2):
 z=Z[ix]
 for j in range(3):
  x=12.6+j*2.02
  B('inside_contents','Bunks supply jump seat plinthed wall-side',(x,-6.9,z+.445),(1.66,.69,.76),'Worn')
  B('inside_contents','Dark discolored medical divider seam',(x+.13,-7.06,z+.914),(1.46,.17,.35),'Canvas')
# Ward-left salvage annex over the stepped transfer mass; exterior layering, not another occupied floor.
for x in [-28.4,-23.6,-18.4]:
 B('shell_annex','Footing on in-situ concrete roof bearing beam',(x,7.67,11.65),(.78,.64,.30),'Ribbed')
 B('shell_annex','Tall structural riser supporting service loft',(x,7.67,12.71),(.28,.29,2.35),'Steel')
 H('shell_annex','Two-tier structural knee from support to platform',(x,7.68,12.12),(x,5.37,13.12),.21,.22)
F('shell_annex','Actual high roof deck receiving dead filtered-air head',-29.05,-17.72,5.17,9.93,13.15,.22,'Ribbed')
for a,b,y in [(-29.08,-25.66,5.36),(-25.66,-22.11,5.61),(-22.11,-18.39,5.69)]:
 W('shell_annex','Unequal salvaged lab exhaust enclosure','X',y,a,b,13.14,15.2,'Metal',.21)
 F('shell_annex','Projecting asym booth weather gutter',a,b,y-.51,9.07,15.34,.18,'Worn')
 B('shell_annex','Dark lateral radiator bank sharply in new mass',(a/2+b/2,y-.144,14.21),(b-a-.50,.19,.68),'Dark')
 for i in range(6):B('shell_annex','Cool ribbed heat bank outside newer enclosure',(a/2+b/2,y-.228,13.95+i*.093),(b-a-.64,.094,.047),'Steel')
# Local opaque patches over a defunct bay, silhouette variations with real framing and attached trash screen.
for i in range(5):
 x=-29.46+i*.91
 if i!=3:
  o=B('shell_annex','Collected non-matching mounting panels blind west stack',(x,-15.34,.79+i*.062),(.89,.14,1.50+(i%3)*.26),'Worn' if i%2 else 'Metal')
  o.rotation_euler.y=(i%3-1)*.043
for x in (-29.66,-25.35):
 H('shell_annex','Mounted full-depth west patched rack frame',(x,-15.64,.07),(x,-15.64,2.37),.10,.10)
B('shell_annex','Angular short top rail over scavenged ground face',(-27.48,-15.62,2.31),(4.74,.20,.15),'Steel')
for x in [-1.5,-.9,-.3,.3,.9,1.5]:
 for i in [-1,1]:
  # original non-text abstract triage glyph spans weather lid, no signage glow
  H('shell_bridge','Original bay glyph in worn pale paint relief',(x,-18.56,3.45),(x+i*.23,-18.55,3.53),.041,.030,'Railing')
lantern(5,(-4.12,4.34,3.50),'DryStair')
lantern(6,(14.12,8.45,-.37),'PumpThreshold')

# Group triangle budgets and write exact two canonical staging FBXs.
res={}
for n,obs in G.items():
 if not obs:continue
 chunks=[];chain=[];t=0
 for o in obs:
  no=triangle_count([o])
  if t+no>12500 and chain:chunks.append(chain);chain=[];t=0
  chain.append(o);t+=no
 if chain:chunks.append(chain)
 for j,gg in enumerate(chunks):
  se=merge_role(gg,n if len(chunks)==1 else n+'_'+str(j+1));clean(se);res[se.name]=se
def isshell(n):return n.startswith('shell_') or n=='Lantern_01_TriageCanopy'
for label in ['shell','interior']:
 obs=[o for n,o in res.items() if isshell(n)==(label=='shell')]
 bpy.ops.object.select_all(action='DESELECT')
 for o in obs:o.select_set(True)
 bpy.context.view_layer.objects.active=obs[0]
 bpy.ops.export_scene.fbx(filepath=str(out/('wardline_hospital_'+label+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',path_mode='RELATIVE',embed_textures=False,add_leaf_bones=False)
tri={n:triangle_count([o]) for n,o in res.items()}; assert all(0<q<17000 for q in tri.values()),tri
m={'units':'meters','unit_scale':1,'axis_up':'Z','plot_m':[72,48],'floor_count':3,'floor_elevations_m':Z,'basement':{'chance':.9,'seed':60,'roll':roll,'included':True},'origin':[0,0,0],'triangles_by_object':tri,'doors':doors,'tread_samples':stair_checks,'walking_paths':routes,'chest_slots':chest,'lights':markers}
(out/'manifest.json').write_text(json.dumps(m,indent=2),encoding='utf8')
# Real rendered geometry lit only by overcast daylight/windows or visible pales. Scene grading not shipped.
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=17;s.cycles.use_denoising=True
s.render.resolution_x=1110;s.render.resolution_y=730;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX'
w=bpy.data.worlds.new('Cool overcast');s.world=w;w.use_nodes=True
bg=w.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.28,.36,.32,1);bg.inputs[1].default_value=.42
def area(n,p,q,e,sz,col):
 ld=bpy.data.lights.new(n,'AREA');ld.energy=e;ld.size=sz;ld.color=col
 o=bpy.data.objects.new(n,ld);s.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(q)-o.location).to_track_quat('-Z','Y').to_euler()
area('Soft sky hangs above broken ward volumes',(8,-32,44),(0,-4,7),36500,35,(.90,.98,.94))
area('Pale practical triage canopy actual support throw',(0,-16.3,3.164),(0,-14.5,1),107,1.05,(1,.91,.68))
area('Sky straight through an actual upper ward oculus',(-20,.9,11.20),(-20,2.35,8),480,2.75,(.86,.94,.86))
area('Ground floor actual pale caged practical throw',(-5.75,-4.7,3.46),(-4.8,-4,.66),155,.49,(1,.91,.69))
area('Existing inpatient pale practical tied to upper stair plate',(3.69,7.1,7.31),(1.22,6.57,5.05),163,.47,(1,.91,.69))
area('Muted upper pale practical tied to roof ward structure',(-25.55,11.06,11.19),(-24.4,11.52,8.67),189,.56,(1,.91,.69))
area('Actual stair practical aimed at lower tread geometry',(-4.12,4.32,3.43),(-2.12,6.39,.34),125,.63,(1,.93,.73))
area('Actual pale threshold practical in damp pump wing',(14.12,8.45,-.43),(16.5,9.15,-3.75),118,.56,(1,.92,.70))
area('Soft overcast rebounds in fully open ambulance entrance',(0,-16.5,2.15),(0,-10,1.45),316,1.8,(.83,.91,.86))
ground=B('review_only','Base surrounding existing plot (review scene)',(0,0,-.283),(160,160,.028),'Road',0);paint_uv(ground,3.2)
for n in M['Road'].node_tree.nodes:
 if n.type=='NORMAL_MAP':n.inputs['Strength'].default_value=.33
cam=bpy.data.cameras.new('Camera');oc=bpy.data.objects.new('Camera',cam);s.collection.objects.link(oc);s.camera=oc
def view(fn,p,q,l):
 oc.location=p;oc.rotation_euler=(Vector(q)-oc.location).to_track_quat('-Z','Y').to_euler();cam.lens=l;s.render.filepath=str(out/fn);bpy.ops.render.render(write_still=True)
view('preview_01_hospital_ambulance_apron.png',(-21,-57,1.65),(1,-3,5.9),38)
view('preview_02_stacked_ward_and_roof_plant.png',(54,-62,33),(0,0,5.3),40)
view('preview_03_main_triage_entry.png',(0,-14.55,1.66),(-.62,2.65,1.80),20)
view('preview_04_open_ward_and_operative_kit.png',(-23,7.56,9.32),(-27,12.64,8.89),22)
view('preview_05_turn_and_double_flight.png',(-3.15,6.16,5.39),(1.21,7.26,5.97),21)
view('preview_06_wet_basement_threshold.png',(15.2,6.88,-2.21),(15.5,11.8,-2.60),23)
print('HOSPITAL_60',len(tri),sum(tri.values()),max(tri.values()),roll,flush=True)
