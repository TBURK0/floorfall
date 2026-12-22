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
 return [obj]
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

import bmesh
import numpy as np
def load_ground():
 return mat('Preview mossed concrete','Masonry')
def graded(id, tint):
 source=D/(id+'_albedo.png');al=out/(id+'_weathered_albedo.png');nt={}
 if not al.exists():
  i=bpy.data.images.load(str(source),check_existing=False);w,h=i.size;assert (w,h)==(2048,2048)
  raw=np.empty(w*h*4,dtype=np.float32);i.pixels.foreach_get(raw);a=raw.reshape(h,w,4)
  rgb=a[:,:,:3]; lumin=.2126*rgb[:,:,0]+.7152*rgb[:,:,1]+.0722*rgb[:,:,2]
  palette=np.asarray(tint,dtype=np.float32)
  yy,xx=np.mgrid[0:h,0:w];X=xx/w;Y=yy/h; noise=np.sin(29*X+7*Y)*np.sin(13*Y-3*X)*.09
  soil=np.clip((.40-Y)*.5+.12+noise,0,.36)
  result=(lumin[:,:,None]*.82 + rgb*.18)*(.55+.45*palette[None,None,:])*(1-soil[:,:,None])
  rgb[:]=result
  i.pixels.foreach_set(raw);i.filepath_raw=str(al);i.file_format='PNG';i.save();bpy.data.images.remove(i)
 nt['albedo']=al
 for ch in ('normal_gl','roughness'):
  file=D/(id+'_'+ch+'.png');local=out/file.name
  if not local.exists():shutil.copyfile(file,local)
  nt[ch]=local
 tex[id]=nt;matspec[id]=('','',1.0,(.67 if id=='barrel_03' else .03))
graded('barrel_03',(.43,.60,.43));graded('Barrel_02',(.49,.62,.47))
def donor(id,m):
 prev=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=str(D/(id+'.fbx')))
 ob=next(o for o in set(bpy.data.objects)-prev if o.type=='MESH')
 p=ob.matrix_world.copy();ob.parent=None;ob.data.transform(p);ob.matrix_world=Matrix.Identity(4)
 ob.data.materials.clear();ob.data.materials.append(m)
 zmin=min(v.co.z for v in ob.data.vertices)
 ob.data.transform(Matrix.Translation((0,0,-zmin)))
 return ob
def cylinder(n,center,r,d,m,axis=(0,0,1),sides=22,edge=.002):
 o=cyl(n,center,r,d,m,axis=axis,n=sides,be=edge);paint_uv(o,.35);return o
def deform(p,threshold=0):
 a=math.atan2(p[1],p[0]);z=p[2]
 da=(a+.96+math.pi)%(2*math.pi)-math.pi
 db=(a+2.23+math.pi)%(2*math.pi)-math.pi
 r1=.119*math.exp(-((da/.43)**2+((z-.54)/.17)**2))
 r2=.036*math.exp(-((db/.42)**2+((z-.21)/.16)**2))
 rangefix=min(1,math.hypot(p[0],p[1])/.246)
 return (p[0]*(1-(r1+r2)*rangefix*threshold),p[1]*(1-(r1+r2)*rangefix*threshold),z)
def lathe(n,profile,mat,N=76,k=0,closed=False,cap=True):
 v=[];f=[]
 for r,z in profile:
  for j in range(N):
   angle=j*math.tau/N
   x=r*math.cos(angle);y=r*math.sin(angle)
   # Original meshed rim is slightly twisted where the old dent reaches its rough edge.
   zz=z
   if z>.77 and k:
    aa=(angle+.96+math.pi)%(2*math.pi)-math.pi;zz-=.038*math.exp(-((aa/.20)**2+((z-.878)/.115)**2))
   v.append(deform((x,y,zz),k))
 ix=(len(profile) if closed else len(profile)-1)
 for i in range(ix):
  ii=i*N;nn=((i+1)%len(profile))*N
  for j in range(N):
   jj=(j+1)%N;f.append((ii+j,ii+jj,nn+jj,nn+j))
 if cap and not closed:
  f.append(tuple(range(N-1,-1,-1)));f.append(tuple((len(profile)-1)*N+j for j in range(N)))
 o=part(n,v,f,mat,width=0); uv=o.data.uv_layers.active
 dd=[0.015]
 for a,b in zip(profile,profile[1:]):dd.append(dd[-1]+math.hypot(b[0]-a[0],b[1]-a[1])*.87)
 for p in o.data.polygons:
  if len(p.vertices)==4:
   p.use_smooth=True
   for li,q in zip(p.loop_indices,p.vertices):
    jj=q%N
    if p.index%N==N-1 and jj==0:jj=N
    uv.data[li].uv=(jj/N,dd[q//N]+(.037 if closed and p.index>=(len(profile)-1)*N and q<N else 0))
 return o
def ring(n,r,z,size,m,N=76,k=0):
 profile=[(r+size*math.cos(s*math.tau/7),z+size*math.sin(s*math.tau/7)) for s in range(7)]
 return lathe(n,profile,m,N,k,True,False)
def labels(name,body,p,size,material,yaw=0):
 f=bpy.data.curves.new(name,'FONT');f.body=body;f.size=size;f.extrude=.00016
 o=bpy.data.objects.new(name,f);bpy.context.collection.objects.link(o)
 o.location=p;o.rotation_euler=(math.pi/2,0,yaw);o.data.materials.append(material)
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
 bpy.ops.object.convert(target='MESH');o=bpy.context.object
 uv=o.data.uv_layers.active
 if not uv:paint_uv(o,.35)
 return o
def counts(obs):
 for o in obs:o.data.calc_loop_triangles()
 return sum(len(o.data.loop_triangles) for o in obs)
def bv(o):
 m=o.data;m.calc_loop_triangles()
 return BVHTree.FromPolygons([o.matrix_world@p.co for p in m.vertices],[tuple(f.vertices) for f in m.loop_triangles],all_triangles=True)
profile=[(.252,0),(.278,.009),(.290,.018),(.291,.038),(.280,.058),(.286,.073),(.292,.115),(.296,.198),(.299,.244),(.310,.251),(.312,.264),(.303,.270),(.303,.373),(.308,.469),(.312,.504),(.318,.518),(.316,.534),(.305,.542),(.302,.624),(.300,.682),(.297,.752),(.293,.823),(.291,.851),(.299,.860),(.302,.874),(.296,.884),(.283,.876),(.281,.859),(.283,.824),(.286,.683),(.289,.529),(.288,.433),(.286,.270),(.281,.138),(.275,.084),(.269,.058),(.229,.049),(.110,.047),(.052,.046)]
receipt=[]
for k in (0,1):
 scene=bpy_init();random.seed(9074+k)
 originalSteel=mat('Source metal drum brown-green weathered coat','barrel_03')
 polymer=mat('Coarse molded polymer donor muted bluegreen','Barrel_02')
 rust=mat('Original rust darker rolled lip and attachments','Steel')
 dark=mat('Unpowered charcoal plastic pressure closures',base=(.062,.075,.067),rough=.87)
 paper=mat('Dead subdued safety trace paint',base=(.298,.266,.179),rough=.95)
 concrete=load_ground()
 steel=[];poly=[]
 if not k:
  s=donor('barrel_03',originalSteel);steel.append(s)
  # Tight protective rim, additional separate folded original clamp channel, physically present bung vent cap.
  steel.append(ring('A raised metal sheet lid roll seam',.300,.910,.008,rust,N=74))
  steel.append(ring('A dented rim backing crease support',.298,.024,.008,rust,N=74))
  sb=bv(s)
  for z in (.302,.614):
   p=sb.ray_cast(Vector((.49,0,z)),Vector((-1,0,0)),.45)[0]
   if p is not None:
    steel.append(ring('Tight contact formed body belt seam',p.x-.001,z,.0045,rust,N=76))
  for x,y,r in [(.116,.049,.025),(-.086,-.055,.017)]:
   steel.append(cylinder('Old brass-capped painted shipping bung',(x,y,.927),r,.017,rust,sides=16))
   steel.append(cylinder('Thread closure gasket',(x,y,.921),r*1.22,.006,dark,sides=18))
 else:
  steel.append(lathe('Opened drum, full shell thickness and real internal floor',profile,rust,N=72,k=1))
  steel.append(ring('Reinforced asymmetric bent shoulder band',.315,.520,.011,rust,N=69,k=1))
  # Detached non-sharp cover kept as grounded part nearby without clipping the tub cavity.
  lid=cylinder('Removed shallow oxidized drum lid',(-.208,-.595,.073),.285,.033,rust,sides=52,edge=.008)
  lid.rotation_euler.x=.20; lid.location.z=.073;steel.append(lid)
  steel.append(cylinder('Detached lid closure housing',(-.273,-.549,.102),.022,.022,dark,sides=18))
 p=donor('Barrel_02',polymer);poly.append(p)
 if k:
  for v in p.data.vertices:
   x,y,z=v.co
   a=math.atan2(y,x)
   pinch=.11*math.exp(-(((a+math.pi*.56+math.pi)%(2*math.pi)-math.pi)/.58)**2-((z-.60)/.21)**2)
   v.co.x*=1-pinch;v.co.y*=1-pinch
 pb=bv(p)
 for z,matx,rr in [(.064,polymer,.0060),(.804,polymer,.0054),(.865,dark,.0028)]:
  # The formed seal follows the *actual* donor circumference rather than floating outside the neck.
  pol_profile=[(.23+rr*math.cos(s*math.tau/7),z+rr*math.sin(s*math.tau/7)) for s in range(7)]
  o=lathe('Contour-seated polymer mouth gasket or production band',pol_profile,matx,N=66,closed=True,cap=False)
  for u in o.data.vertices:
   va=u.co.copy();q=math.atan2(va.y,va.x);v=Vector((math.cos(q),math.sin(q),0))
   pos=pb.ray_cast(Vector((.39*v.x,.39*v.y,z)), -v,.34)[0]
   if pos is not None:
    rad=math.hypot(pos.x,pos.y)+(math.hypot(va.x,va.y)-.23)-.002
    u.co.x=v.x*rad;u.co.y=v.y*rad
  poly.append(o)
 poly.append(cylinder('Sealed bung with separate ribbed handle insert',(0,.011,.883),.046,.029,dark,sides=20,edge=.004))
 for a in range(10):
  t=a*math.tau/10
  poly.append(dimbox('Functional orientation grip tab',(.039*math.cos(t),.011+.039*math.sin(t),.901),(.014,.007,.005),polymer,.002,1,t))
 st=merge_role(steel,'STEEL_DRUM_open_hollow' if k else 'STEEL_DRUM_closed')
 pl=merge_role(poly,'POLYMER_BARREL_squash_and_mold_ribs' if k else 'POLYMER_BARREL_closed_weathered')
 sx=(-.44 if not k else .36);px=(.40 if not k else -.51)
 for o,x in zip(st+pl,[sx,px]):
  o.data.transform(Matrix.Translation((x,0,0)));uv_stable(o);clean(o)
 role_counts=[counts(st),counts(pl)]
 assert all(5000<=x<=30000 for x in role_counts),role_counts
 scan=bv(st[0]); rays=[]
 for x in (-.14,-.05,.078,.143):
  for y in (-.14,-.07,.101):
   p=scan.ray_cast(Vector((sx+x,y,1.16)),Vector((0,0,-1)),1.16)[0]
   assert p and ((p.z>.84) if not k else p.z<.15),(k,x,y,p)
   rays.append([round(sx+x,6),y,round(p.z,6)])
 name='A_closed_drums_service_pair' if not k else 'B_dented_open_drum_and_poly'
 receipt.append(dict(id=name,counts=role_counts,vertical_cavity=rays))
 print('BARREL',receipt[-1],flush=True)
 bpy.ops.object.select_all(action='DESELECT')
 for o in st+pl:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',use_mesh_modifiers=True,path_mode='RELATIVE',embed_textures=False,bake_anim=False)
 dimbox('Review backdrop grounded slab only',(0,0,-.11),(4.8,4,.22),concrete,.011,3)
 dimbox('Review wall only',(0,1.10,1.22),(4.7,.22,2.44),concrete,.012,3)
 v=set_camera(scene)
 v('preview_'+('A_closed_service' if not k else 'B_dented_open')+'.png',(1.68 if not k else -1.74,-2.94,1.47),(0,0,.46),39)
 if k:v('preview_B_deep_open_and_rim.png',(sx+.68,-.92,1.49),(sx,.015,.602),45)
(out/'manifest.json').write_text(json.dumps(receipt,indent=2))