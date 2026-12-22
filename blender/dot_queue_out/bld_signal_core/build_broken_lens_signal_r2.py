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












# Broken Lens Signal Core. Original ruin architecture; receiver geometry inert.
rng=random.Random(6377); s=bpy_init(); m={k:mat(k,k) for k in matspec}
m['Dark']=darkmat('Dead recessed glass',(.025,.035,.030),.65)
m['Leaf']=darkmat('Moss damp olive',(.052,.074,.031),.86)
m['Pale']=darkmat('glow_a',(.68,.60,.36),.43)
p=m['Pale'].node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color'].default_value=(.90,.81,.47,1);p.inputs['Emission Strength'].default_value=1.85
G={}; DRS=[]; L=[]; T=[]; R={}; C=[]
def B(g,n,p,d,k='Concrete',a=0):
 o=dimbox(n,p,d,m[k],.017,ang=a);paint_uv(o,matspec[k][2] if k in matspec else 1.4,(rng.random()*.6,rng.random()*.6));G.setdefault(g,[]).append(o);return o
def W(g,n,ax,x,a,b,z,h,k='Concrete',d=.4):
 return B(g,n,((a+b)/2,x,z+h/2) if ax=='X' else (x,(a+b)/2,z+h/2),(b-a,d,h) if ax=='X' else (d,b-a,h),k)
def F(g,n,a,b,c,d,z,t=.24,k='Concrete'):
 return B(g,n,((a+b)/2,(c+d)/2,z-t/2),(b-a,d-c,t),k)
def H(g,n,a,b,d=.12,k='Steel'):
 o=beam(n,a,b,d,d,m[k],.008);G.setdefault(g,[]).append(o);return o
def lamp(i,p):
 x,y,z=p; name='Lantern_%02d_Crown'%i
 B('inside_details','Flush mounted rail lamp housing',(x,y,z+.107),(.61,.24,.15),'Steel')
 B(name,'Independently placed pale lens',p,(.43,.12,.07),'Pale')
 L.append({'mesh':name,'xyz':p,'material':'glow_a','rgb_linear':[.90,.81,.47]})
def portals(g,ax,pos,a,b,z,h,openings,mat='Concrete'):
 q=a
 for nm,l,r,ht in openings:
  W(g,'Structural wall return',ax,pos,q,l,z,h,mat); W(g,'Continuous depth head',ax,pos,l,r,z+ht,h-ht,'Ribbed')
  DRS.append({'name':nm,'xyz':[(l+r)*.5,pos,z] if ax=='X' else [pos,(l+r)*.5,z],'width':r-l,'height':ht});q=r
 W(g,'Structural wall return',ax,pos,q,b,z,h,mat)
# Stepped foundation, compressed public entrance, asymmetric higher hung studios.
F('shell_ground','Wet weather apron',-22.5,22.5,-22.9,-17,0,.24,'Road')
F('inside_grade','Ground threshold steel repair',-2.35,2.35,-17.34,-16.66,.01,.07,'Steel')
F('shell_ground','Left drainage apron',-22.5,-18.64,-17,22.6,0,.26,'Road')
F('shell_ground','Right drainage apron',17.35,22.5,-17,22.6,0,.26,'Road')
zones={-1:(-16,16,-14.6,20.9),0:(-18.7,17.4,-17,21.0),1:(-18.7,15.7,-15.0,20.3),2:(-13.1,12.5,-11.6,20.0)}
for i in range(-1,3):
 x0,x1,y0,y1=zones[i];z=3.84*i;g='inside_floor'+str(i+1)
 if i==-1:F(g,'Basement dry grade',x0,x1,y0,y1,z)
 else:
  for a,b,c,d in [(x0,-2.61,y0,y1),(3.24,x1,y0,y1),(-2.61,3.24,y0,5.15),(-2.61,3.24,9.56,y1)]:
   F(g,'Split slab with true stair well',a,b,c,d,z)
 if i==0:portals('shell_mass','X',y0,x0,x1,z,3.84,[('Porch',-2.45,2.45,2.72)],'Ribbed')
 else:W('shell_mass','Structural curtain back wall','X',y0,x0,x1,z,3.84,'Ribbed' if i>=0 else 'Concrete')
 for x in (x0,x1):W('shell_mass','Precast shear fin support','Y',x,y0,y1,z,3.84,'Concrete')
 W('shell_mass','Rear bay side support','X',y1,x0,x1,z,3.84,'Concrete')
 for t in (-1,1):
  for j,y in enumerate((-10.51,-6.83,-1.53,4.07,11.83,16.4)):
   x=(x0-.29 if t<0 else x1+.29)
   if (j+i)%4==0:continue
   B('shell_side','Clipped suspended cast split-pillar strip',(x,y,z+1.88),(.63,1.17,3.72),'Ribbed')
   if (j+i)%3==0 and i>=0:
    B('shell_side','Attached shallow steel wash housing',(x+t*.25,y+.18,z+1.69),(.74,2.21,1.2),'Metal')
    H('shell_side','Diagonal wash box support',(x,y-.47,z+.92),(x+t*.51,y-.34,z+1.31),.11)
 if i>=0:lamp(i+1,(0.1,-3.8,z+3.42) if i<2 else (6.96,14.92,z+3.42))
 portals('inside_wall','Y',-10.5,max(y0,-10.5),min(y1,19),z,3.61,[('West_%s'%i,-3.51,.15,2.56)],'Plaster')
 portals('inside_wall','Y',9.5,max(y0,-17),min(y1,19),z,3.61,[('East_%s'%i,-2.96,1,2.59)],'Plaster')
 portals('inside_wall','X',13.9,x0+.3,x1-.3,z,3.61,[('Relay_%s'%i,-2.2,2.26,2.53)],'Ribbed')
 R['gallery_'+str(i)]=[[-4.45,3.26,z],[0,2.38,z],[0,-1.52,z],[-12.15,-1.52,z],[0,-1.52,z],[11.25,-1.52,z],[0,-1.52,z],[-4.45,3.26,z],[-4.45,12.27,z],[0,12.27,z],[0,16.57,z]]
 C.append({'name':'relay_cache_'+str(i),'xyz':[.2,17.31,z],'clear':[1.2,1.19]})

# Shielded lower relay with channel vents and asymmetrical dock.
for floor in (0,1,2):
 x0,x1,y0,y1=zones[floor];z=floor*3.84
 for y in (-8.3,-3.55,3.12,8.84):
  xx=x0-.14
  B('shell_service','Offset heavy exterior duct-shaped fairing',(xx,y,z+1.78),(.98,2.66,2.83),'Metal')
  H('shell_service','Diagonal gusset returns to primary cast wall',(xx-.48,y-.61,z+.55),(xx+.14,y-.65,z+1.45),.17)
 for x,w in [(-10.4,2.75),(-5.51,3.41),(5.68,2.65),(10.82,3.04)]:
  if not x0+.4<x<x1-.4:continue
  B('shell_service','Recessed formed heavy vent box',(x,y0-.33,z+2.02),(w,.76,1.94),'Dark')
  for j in range(7):
   B('shell_service','Actual split aperture louver',(x,y0-.71,z+1.26+j*.21),(w-.18,.18,.088),'Steel' if (j+floor)%3 else 'Worn')
  for t in (-1,1):
   B('shell_service','Recovered foreframe and folded flange',(x+t*w*.49,y0-.69,z+2.00),(.19,.40,2.20),'Ribbed')
  B('shell_service','Overhanging cast rain gate header',(x,y0-.84,z+3.1),(w+.27,.78,.15),'Panel')
# The roofline is a backed tilted inert dish made of broken sheet wedges, not electronic hardware.
roofZ=11.52
F('shell_roof','Upper chamber thick roof slab',-13.15,12.55,-11.64,20.13,roofZ,.24)
for i in (1,2):
 a,b,c,d=zones[i-1];q,w,y,v=zones[i];z=i*3.84
 if q>a:F('shell_roof','Side intercept bowed panel roof',a,q,c,d,z)
 if b>w:F('shell_roof','Side intercept bowed panel roof',w,b,c,d,z)
 if y>c:F('shell_roof','Overlapping cascade lower roof cap',q,w,c,y,z)
 if d>v:F('shell_roof','End course lower roof cap',q,w,v,d,z)
for x,y in [(-9.72,-.84),(-2.89,.5),(-7.2,6.35),(-2.31,5.71)]:
 B('shell_dish','Anchored concrete dish cradle feet',(x,y,roofZ+.21),(.89,.84,.441),'Ribbed')
 H('shell_dish','Heavy attached tripod from old slab',(x,y,roofZ+.35),(-5.61,2.70,15.71),.22)
 H('shell_dish','Welded elevated fixed diagonal support',(x,y,roofZ+.51),(x+(6.2-x)*.04,y+(3-y)*.46,14.1),.135)
origin=Vector((-5.61,2.40,16.37))
normal=Vector((.24,-.81,.54)).normalized();xax=normal.cross(Vector((0,0,1))).normalized();yax=normal.cross(xax)
def bowl(r,t):
 return origin+xax*(r*math.cos(t))+yax*(r*math.sin(t))+normal*(r*r*.081)
for i in range(22):
 if i in (2,3,16):continue
 a=i*2*math.pi/22; b=(i+1)*2*math.pi/22
 for j,(r0,r1) in enumerate([(.06,1.66),(1.65,3.04),(3.03,4.53)]):
  if j==2 and i in (4,15):continue
  points=[bowl(r0,a),bowl(r1,a),bowl(r1,b),bowl(r0,b)]
  original=part('Ruined curved steel plate separated by actual joints',points,[(0,1,2),(0,2,3)],m['Worn' if (i+j)%5==0 else 'Metal'],width=0)
  thick=original.modifiers.new('Actual sheet thickness','SOLIDIFY');thick.thickness=.074
  G.setdefault('shell_dish',[]).append(original)
 H('shell_dish','Animated-looking but inert connected dish rim brace',bowl(.14,a),bowl(4.56,a),.094)
 H('shell_dish','Irregular welded rim edge sections',bowl(4.56,a),bowl(4.56,b),.083)
for theta in (0,2.11,4.20):
 H('shell_dish','Disconnected inert broken horn strut',bowl(3.10,theta),origin+normal*2.1,.15)
B('shell_dish','Dead scenic receiver cover',origin+normal*2.1,(.73,.65,.67),'Panel')
for x,y in [(6.77,-6.74),(8.63,-3.10),(7.92,9.62)]:
 B('shell_roof','Canted plant housing on actual roof pads',(x,y,12.19),(3.17,2.44,1.32),'Metal')
 F('shell_roof','Steel cover tight seam over housing',x-1.68,x+1.68,y-1.29,y+1.29,12.94,.16,'Worn')
# Different heights at the entrance, prominent glued-in old shelters with visible grounded supports.
for x,h,w in [(-12.44,3.08,5.2),(-6.62,2.98,4.91),(8.64,3.51,5.4)]:
 F('shell_porch','Attached original slanted salvaged entrance canopy',x-w/2,x+w/2,-19.15,-16.5,h,.17,'Metal')
 for side in (-1,1):
  B('shell_porch','Fixed canopy foot with ground plate',(x+side*w*.42,-18.85,h/2),(.33,.41,h),'Steel')
  H('shell_porch','Splayed plate knee to old loading face',(x+side*w*.42,-18.56,h-.66),(x+side*w*.39,-16.91,h+.04),.15)
B('shell_porch','Unequal projecting dead glyph shield',(3.81,-18.37,4.46),(.22,1.51,2.40),'Worn')
H('shell_porch','Supported glyph carrier', (3.81,-16.43,5.35),(3.81,-19.12,5.35),.16)
for i in range(4):
 H('shell_porch','Original unreadable raised glyph plate segment',(3.68,-18.85,5.33-i*.42),(3.68,-17.91,5.08-i*.38),.062)
# Disconnected inert enclosures inside the reachable ring with grounded wall-side positions.
for i in range(-1,3):
 z=i*3.84
 for j in range(4):
  x=-14 if i<2 else -11.93;y=4.45+j*1.36
  B('inside_contents','Retired mock modulation module, inactive',(x,y,z+.88),(1.17,1.01,1.71),'Worn' if (i+j)%3 else 'Panel')
  for yy in [-.29,.30]:
   B('inside_contents','Dark nonfunctional chassis recess', (x+.61,y+yy,z+.95),(.11,.29,1.41),'Dark')

# Reachable operator chamber, darker void around a legible physical focal.
for i in (0,1,2):
 z=i*3.84
 for x,y,w in [(-5.82,-9.28,3.12),(6.67,15.96,4.8)]:
  B('inside_console','Grounded captive wire test bench', (x,y,z+.52),(w,.99,1.04),'Panel')
  h=B('inside_console','Aged slanted display brow instrument', (x,y+.17,z+1.18),(w+.11,.78,.28),'Worn')
  h.rotation_euler.x=.09
  for v in range(5):
   B('inside_console','Separate unlit scorched relay insert',(x-w*.38+v*w*.185,y-.42,z+1.22),(.38,.17,.15),'Dark')
  for side in (-1,1):
   H('inside_console','Bench tray connected blocked conduit arm',(x+w*side*.43,y+.37,z+.31),(x+w*side*.43,y+.71,z+3.57),.074)
for x in (6.34,7.18,8.03):
 B('inside_console','High retained modular vent pass-through plate',(x,16.42,9.61),(.65,.39,1.04),'Metal')
# Confirmed stair loop pattern adapted to each tier; underground wet plinths remain off-route.
for i in range(-1,2):
 z=i*3.84;g='inside_steps_'+str(i+1)
 for lane,y0,y1 in [(0,5.23,7.15),(1,7.45,9.40)]:
  for j in range(11):
   if lane==0:a=-2.61+j*.326;b=a+.329
   else:b=.976-j*.326;a=b-.329
   d=z+lane*1.92+(j+1)*3.84/22
   F(g,'Cast solid continuous tread with a low bevel',a,b,y0,y1,d,.177,'Concrete')
   if not (lane==1 and j==10):T.append({'name':f'{i}_{lane}_{j}','p':[(a+b)/2,(y0+y1)/2,d]})
  for y in (y0+.04,y1-.04):
   a=Vector((-2.59,y,z+.04 if lane==0 else z+3.82));b=Vector((.98,y,z+1.92 if lane==0 else z+1.96))
   H(g,'Real steel stringer beside walking strip',a,b,.10)
   H(g,'Exact connected low handrail',a+Vector((0,0,.96)),b+Vector((0,0,.96)),.061)
   for u in (.06,.39,.75,.95):
    p=a.lerp(b,u);H(g,'Post fixed to stringer',p,p+Vector((0,0,.96)),.048)
 F(g,'Wide half-landing with cast return',.972,3.23,5.23,9.40,z+1.92,.24)
 R['stair_'+str(i)]=[[-4.45,3.26,z],[-4.45,6.20,z],[-2.63,6.20,z],[1.20,6.20,z+1.92],[2.04,6.20,z+1.92],[2.04,8.41,z+1.92],[.965,8.41,z+1.92],[-2.66,8.41,z+3.84],[-4.45,8.41,z+3.84],[-4.45,3.26,z+3.84]]
for i in range(0,3):
 z=3.84*i
 for y in (5.10,9.60):
  for x in (-2.5,-.7,1.13,3.12):H('inside_guard','Anchored clear edge post',(x,y,z+.02),(x,y,z+.98),.066)
  H('inside_guard','Visible rim edge protective barrier',(-2.52,y,z+.96),(3.15,y,z+.96),.077)
R['street']=[[0,-22.45,0],[0,-17.12,0],[0,-12.77,0],[0,-3.5,0],[-4.45,-1.9,0],[-4.45,3.26,0]]
F('inside_water','Damp off-route basement utility corner',7,14,15.1,18.4,-3.80,.04,'Dark')
lamp(7,(.01,15.44,-.35))
lamp(8,(.04,-16.87,2.54))
# Prior provenance-verified ceiling kit, rewrapped and attached above the loading lobby.
p=Path(D.parent/'prop_ceiling_pipe_duct_and_cable_bundle'/'A_straight_ceiling_service.fbx')
old=set(s.objects);bpy.ops.import_scene.fbx(filepath=str(p));nn=[o for o in s.objects if o not in old];oo=[o for o in nn if o.type=='MESH' and 'DUCT' in o.name]
assert len(oo)==1
for o in oo:
 v=[o.matrix_world@q.co for q in o.data.vertices];lo=[min(q[j] for q in v) for j in range(3)];hi=[max(q[j] for q in v) for j in range(3)]
 transformed(o,lambda v:Vector([(-6.31,-12.31,3.37)[j]+(v[j]-(hi[j]+lo[j])/2)*(4.4,1.2,.56)[j]/(hi[j]-lo[j]) for j in range(3)]))
 o.data.materials.clear();o.data.materials.append(m['Steel'])
 for f in o.data.polygons:f.material_index=0
 mo=o.modifiers.new('Offline triangle budget','DECIMATE');mo.ratio=.89
 paint_uv(o,1.8);G.setdefault('inside_ceiling_kit',[]).append(o)
for o in nn:
 if o not in oo:bpy.data.objects.remove(o,do_unlink=True)
# Finite layered overgrowth pockets with nonlinear lengths, actual visible leaf geometry.
for u,(x,y,z) in enumerate([(-16,-17.78,3.62),(-11,-17.55,3.72),(-10.39,-15.69,7.40),(-9.90,-15.6,7.43),(10.64,-15.1,6.98),(9.8,-12.17,11.38),(-11.15,-12.31,11.48)]):
 prev=(x,y,z)
 for j in range(10):
  p=(x+math.sin(j*.85+u)*.13,y-.048,z-j*.30)
  if j:H('shell_growth','Subdued chained rooted vine segment',prev,p,.027,'Leaf')
  prev=p
  for t in (-1,1):
   q=Vector(p);v=q+Vector((t*(.08+rng.random()*.13),-.08,-.16));j0=(q+v)*.5
   G.setdefault('shell_growth',[]).append(part('Narrow drooping small canopy leaf',[q,j0+Vector((0,-.05,.04)),v,j0-Vector((0,-.04,.054))],[(0,1,2),(0,2,3)],m['Leaf'],width=0))
# Exact independent group export.
outm={}
for n,v in G.items():
 groups=[];r=[];sz=0
 for o in v:
  t=triangle_count([o])
  if r and t+sz>13300:groups.append(r);r=[];sz=0
  r.append(o);sz+=t
 if r:groups.append(r)
 for i,q in enumerate(groups):
  o=merge_role(q,n if len(groups)==1 else n+'_'+str(i+1));clean(o);outm[o.name]=o
tris={n:triangle_count([o]) for n,o in outm.items()};assert all(0<t<17000 for t in tris.values())
for key in ('shell','interior'):
 # Boolean expression parentheses are explicit to avoid chained-comparison ambiguity.
 subset=[o for n,o in outm.items() if (n.startswith('shell'))==(key=='shell')]
 bpy.ops.object.select_all(action='DESELECT')
 for o in subset:o.select_set(True)
 bpy.context.view_layer.objects.active=subset[0]
 bpy.ops.export_scene.fbx(filepath=str(out/('broken_lens_signal_'+key+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',path_mode='RELATIVE',embed_textures=False,add_leaf_bones=False)
roll=random.Random(64).random()
manifest={'units':'meters','unit_scale':1,'axis_up':'Z','plot_m':[48,48],'floor_count':3,'basement':{'chance':.50,'seed':64,'roll':roll,'included':roll<.50},'origin':[0,0,0],'triangles_by_object':tris,'doors':DRS,'lights':L,'tread_samples':T,'walking_paths':R,'chest_slots':C}
(out/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=14;s.cycles.use_denoising=True;s.render.resolution_x=1000;s.render.resolution_y=680;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX'
world=bpy.data.worlds.new('Default overcast');s.world=world;world.use_nodes=True;bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.28,.37,.32,1);bg.inputs[1].default_value=.42
def area(n,p,q,e,w,col):
 d=bpy.data.lights.new(n,'AREA');d.energy=e;d.size=w;d.color=col;o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(q)-o.location).to_track_quat('-Z','Y').to_euler()
area('Cool architectural daylight',(-14,-28,39),(2,-4,8),30600,30,(.86,.95,.90))
for la in L:
 x,y,z=la['xyz'];area('Visible anchored pale lamp rendering contribution',(x,y,z-.076),(x-.4,y+.9,z-2.58),215,.51,(1,.9,.66))
B('review','Surrounding pavement not exported',(0,0,-.28),(140,140,.07),'Road')
cam=bpy.data.cameras.new('Cam');co=bpy.data.objects.new('Cam',cam);s.collection.objects.link(co);s.camera=co
def view(n,p,q,l):
 co.location=p;co.rotation_euler=(Vector(q)-co.location).to_track_quat('-Z','Y').to_euler();cam.lens=l;s.render.filepath=str(out/n);bpy.ops.render.render(write_still=True)
view('preview_01_crown_from_street.png',(-19,-42,1.69),(0,-6,8.21),34)
view('preview_02_sectional_crown_and_steps.png',(35,-44,29),(0,0,9.1),34)
view('preview_03_entry_corridor.png',(0,-18.00,1.71),(0,-6.61,1.55),22)
view('preview_04_upper_relay_room.png',(0.79,14.81,9.32),(6.96,16.10,8.84),24)
print('LENS64',len(tris),sum(tris.values()),max(tris.values()),flush=True)
