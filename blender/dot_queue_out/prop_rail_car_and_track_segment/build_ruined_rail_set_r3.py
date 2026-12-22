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

import numpy as np
def panel(g,name,center,d,mt,r=.014,sg=2,ang=0):
 o=dimbox(name,center,d,mt,rad=r,seg=sg,ang=ang);g.append(o);return o
def worn_enamel():
 matspec['Enamel']=('','',1.7,.18);tex['Enamel']={}
 for c in ('albedo','normal_gl','roughness'):
  src=tex['Steel'][c];p=out/('rolling_enamel_'+c+'.png');shutil.copyfile(src,p);tex['Enamel'][c]=p
 p=tex['Enamel']['albedo'];im=bpy.data.images.load(str(p),check_existing=False)
 raw=np.empty(len(im.pixels),dtype=np.float32);im.pixels.foreach_get(raw);a=raw.reshape(-1,4)
 L=a[:,:3]@np.asarray((.23,.68,.09),np.float32)
 a[:,:3]=(.42*a[:,:3]+.58*L[:,None])*np.asarray((.53,.69,.57),dtype=np.float32)
 im.pixels.foreach_set(raw);im.filepath_raw=str(p);im.file_format='PNG';im.save();bpy.data.images.remove(im)
worn_enamel()
def railprofile(g,x,c,half,z,mt):
 ds=[(-.068,0),(.068,0),(.068,.023),(.019,.023),(.019,.098),(.041,.098),(.041,.134),(-.041,.134),(-.041,.098),(-.019,.098),(-.019,.023),(-.068,.023)]
 vs=[(x+a,c+s*half,z+b) for s in (-1,1) for a,b in ds]
 n=len(ds);f=[tuple(reversed(range(n))),tuple(range(n,2*n))]
 for j in range(n):
  k=(j+1)%n;f.append((j,k,k+n,j+n))
 g.append(part('Solid weathered rail with head, web and foot',vs,f,mt,width=.004))
def track_form(g,elev,mt,wood,ballast,geom):
 l=5.75 if not elev else 5.1; base=.045+elev
 for side in (-1,1):railprofile(g,side*.715,0,l,base+.13,mt)
 for i in range(18 if not elev else 16):
  y=-l+.34+i*.63
  panel(g,'Old physical anchored sleeper',(0,y,base+.069),(2.10,.214,.139),wood,.011,1,ang=.016*(-1)**i)
  for x in (-.715,.715):
   panel(g,'Oxidized chair plate seated on timber',(x,y,base+.144),(.188,.145,.027),mt,.005,1)
   g.append(cyl('Short visible old spike head',(x+.067*(-1)**i,y-.033,base+.159),.022,.022,geom,n=7,be=0))
 if elev:
  panel(g,'Deep beam under raised railway deck',(0,0,elev-.106),(2.42,2*l,.234),ballast,.027,1)
  for side in (-1,1):
   panel(g,'Side lip prevents ballast wash over old road',(side*1.145,0,elev+.025),(.172,2*l,.224),ballast,.016,1)
  for yy in (-3.78,3.78):
   panel(g,'Grounded pier for denser inner district',(0,yy,elev*.38),(1.13,.58,elev*.78),ballast,.043,2)
   panel(g,'Actual wide bearing plate under old deck',(0,yy,elev*.80),(1.44,.70,elev*.27),mt,.020,2)
   panel(g,'Cracked grade grade-level pier outset',(0,yy,.047),(1.34,.79,.099),ballast,.026,1)
 else:
  for i in range(23):
   y=-l+.45+(i*.485);x=(-1 if i%2 else 1)*1.015
   panel(g,'Broken low trackside footing not obstruction',(x,y,.026),(.184,.27+(.06*(i%3)),.053),ballast,.017,1,ang=.08*(i%3))
def wheelset(g,length,elev,mt,rum):
 z=elev+.309+.329
 for bogie in (-1,1):
  center=bogie*length*.333
  panel(g,'Distinct rolling-stock bogie static cradle',(0,center,z+.203),(1.32,1.54,.22),mt,.038,2)
  for k in (-1,1):
   y=center+k*.476
   g.append(cyl('Fixed horizontal axle silhouette',(0,y,z),.063,1.73,mt,axis=(1,0,0),n=20,be=.008))
   for side in (-1,1):
    x=side*.715
    g.append(cyl('Stationary rail wheel with recessed profile',(x,y,z),.329,.154,rum,axis=(1,0,0),n=32,be=.017))
    g.append(cyl('Rusty external hub face',(x+side*.087,y,z),.129,.035,mt,axis=(1,0,0),n=20,be=.007))
    g.append(cyl('Fixed oversized decorative shaft cap',(x+side*.110,y,z),.060,.042,mt,axis=(1,0,0),n=13,be=.006))
  for s in (-1,1):
   panel(g,'Aged separate outside bogie shell',(s*.811,center,z+.098),(.126,1.23,.22),mt,.025,2)
   for dy in (-.29,.29):
    g.append(cyl('Round spring casing visual only',(s*.83,center+dy,z+.21),.066,.213,mt,axis=(0,0,1),n=18,be=.004))
 return z
def sill(g,x,y,z,L,mt):
 panel(g,'Raised trim return presents anchored window recess',(x,y,z),(.116,L,.078),mt,.009,1)
def roofbow(g,width,length,z,mt):
 vs=[];n=12
 for y in (-length/2,length/2):
  for a in range(n):
   x=-width/2+width*a/(n-1);dz=.222*(math.sin(a*math.pi/(n-1))**.77)
   vs.append((x,y,z+dz))
 for y in (-length/2,length/2):
  for a in range(n):
   x=-width/2+width*a/(n-1);dz=.222*(math.sin(a*math.pi/(n-1))**.77)
   vs.append((x,y,z+dz-.063))
 f=[]
 for k in range(n-1):
  f.extend(((k,k+1,k+1+n,k+n),(k+2*n,k+3*n,k+3*n+1,k+2*n+1),(k,k+2*n,k+2*n+1,k+1),(k+n,k+n+1,k+n*3+1,k+n*3)))
 f.extend(((0,n,n*3,n*2),(n-1,n*3-1,n*4-1,n*2-1)))
 g.append(part('True curved old thin roof out of sight from streets',vs,f,mt,width=.006))
records=[]
for ix,tag in enumerate(('A_dead_switchyard_passenger_car','B_flat_service_wagon_and_supported_track')):
 s=bpy_init();shell=[];darkf=[];trk=[]
 paint=pbr('Faded damp desaturated rolling-stock liveries','Enamel',.22,.37)
 oxide=pbr('Localized rivets and railway spalling','Steel',.38,.45)
 wood=pbr('Sodden later sleepers and rotted load deck','Wood',0,.56)
 concrete=pbr('No-markings photographed raised grounds','Masonry',0,.49)
 dark=darkmat('Dead charred wheel and booth windows',(.021,.031,.024),.65)
 pane=darkmat('Frosted dirty unpowered windows',(.049,.062,.053),.39)
 rare=darkmat('Dull nonluminous scarred painted glyph',(.25,.229,.164),.75)
 elev=.0 if not ix else .92;length=8.9 if not ix else 6.85
 track_form(trk,elev,oxide,wood,concrete,dark)
 W=wheelset(darkf,length,elev,oxide,dark)
 floor=W+.34;bodyTop=floor+2.52 if not ix else floor+.42
 panel(shell,'Independent thick coach floor slab',(0,0,floor-.090),(2.31,length,.184),oxide,.029,2)
 panel(darkf,'Full-depth frames separated along side',(0,0,floor-.224),(1.53,length*.95,.279),dark,.026,2)
 if not ix:
  for side in (-1,1):
   x=side*1.197
   # Remove complete physical entrance in one side; opposite side still unbroken.
   segments=[(-2.54,3.79),(2.54,3.79)] if side>0 else [(0,length)]
   for p,d in segments:panel(shell,'Lower former passenger body with actual entrance seam',(x,p,floor+.405),(.138,d,.813),paint,.025,2)
   panel(shell,'Upper supported longitudinal carriage rail',(x,0,floor+2.301),(.160,length,.432),paint,.022,2)
   for j,y in enumerate((-4.27,-3.04,-1.84,-.59,.59,1.84,3.04,4.27)):
    panel(shell,'Functional window/entrance mullions',(x,y,floor+1.441),(.160,.15,1.45),oxide,.014,2)
   for j,y in enumerate((-3.66,-2.47,-1.225,1.225,2.47,3.66)):
    if (j+int(side>0))%4==1:
     for k in range(3):
      sill(shell,x,y,floor+.99+k*.255,.865,wood)
    elif j!=4:
     panel(shell,'Set back misted pane, dead fixture absent',(x-side*.062,y,floor+1.444),(.027,1.012,1.12),pane,.012,2)
    else:
     panel(shell,'Uneven broken pane anchored near sill',(x-side*.054,y,floor+1.011),(.031,.414,.270),pane,.008,2)
    sill(shell,x,y,floor+.905,1.141,oxide)
    sill(shell,x,y,floor+2.012,1.143,oxide)
    for k in (-1,1):
     panel(shell,'Actual small seam clamp and formerly painted body detail',(x+side*.075,y+k*.409,floor+.597),(.019,.049,.117),oxide,.006,1)
   for y in (-3.37,-2.13,-1.12,1.32,2.82,3.85):
    panel(darkf,'Rotted empty passenger seats against side wall',(side*.87,y,floor+.477),(.49,.78,.158),wood,.034,2)
    panel(darkf,'Attached dark seat back',(side*1.02,y,floor+.79),(.16,.78,.573),dark,.037,2)
   for y in (-3.73,-2.09,2.40,3.76):
    panel(shell,'Surviving roof lower vent interface',(side*.926,y,floor+2.20),(.062,.187,.18),oxide,.010,2)
  for end in (-1,1):
   y=end*(length/2-.085)
   panel(shell,'End shell lower plate on static car',(0,y,floor+.424),(2.24,.159,.846),paint,.035,2)
   panel(shell,'End roof lintel',(0,y,floor+2.281),(2.24,.179,.44),paint,.029,2)
   for x in (-.91,0,.91):panel(shell,'Non-operating end post of old coach',(x,y,floor+1.422),(.245,.174,1.246),oxide,.024,2)
   for x in (-.48,.48):panel(shell,'Backed dead passenger end glass',(x,y-end*.063,floor+1.465),(.643,.028,1.01),pane,.012,2)
   for x in (-.82,.82):
    panel(darkf,'Fixed blunt end bumper shape',(x,y+end*.188,floor-.159),(.242,.313,.180),oxide,.025,2)
  roofbow(shell,2.38,length,floor+2.480,oxide)
  panel(shell,'Actual withdrawn door leaf original plate patch',(1.207,1.071,floor+1.170),(.136,.748,1.981),paint,.016,2)
  panel(shell,'Ladder-like exposed lower entry step',(1.307,0,floor-.305),(.425,1.13,.094),oxide,.013,2)
  panel(shell,'Upper drained entry abrasion metal',(1.242,0,floor+.022),(.213,1.14,.066),oxide,.009,1)
  for j in (-1,1):
   y=j*.438
   darkf.append(beam('Supported side step riser connected to floor underframe',(1.135,y,floor-.100),(1.183,y,floor-.312),.069,.073,oxide,.008))
   darkf.append(beam('Triangular under-step load path brace',(.906,y,floor-.175),(1.364,y,floor-.324),.057,.056,oxide,.009))

  # Vertically grouped original glyphs without fabricated Latin script.
  for z,y,L in [(floor+1.19,2.55,.17),(floor+1.26,2.61,.24),(floor+1.33,2.47,.15)]:
   panel(shell,'Dead non-emitting stencil stroke on withdrawn fascia',(1.284,y,z),(.014,L,.033),rare,.004,1)
 else:
  for j in range(17):
   y=-3.22+j*.4
   panel(shell,'Stripped goods wagon weathered decking',(0,y,floor+.04),(2.23,.373,.093),wood,.012,1,ang=.011*math.sin(j))
  for side in (-1,1):
   panel(shell,'Extended low scuffed and bent freight side angle',(side*1.16,0,floor+.13),(.127,length,.305),paint,.019,2)
   for y in (-3.25,-2.14,-1.13,.25,1.49,2.88):
    panel(shell,'Fixed stanchion once held stacked salvaged cargo',(side*1.153,y,floor+.398),(.101,.121,.580),oxide,.011,1)
  for y in (-3.07,2.97):
   for x in (-.78,.78):
    panel(darkf,'Solid decommissioned old buffer shield',(x,y,floor-.154),(.313,.316,.192),oxide,.026,2)
  for i in range(5):
   panel(shell,'Recovered tipped mismatched depot steel shelf',(-.32+.094*i,-.60+i*.30,floor+.155+.019*i),(1.18,.28,.055),paint,.011,2,ang=.19+i*.07)
  for y in (-.74,.43):
   shell.append(beam('Permanent old salvage strap seated on placed stock',(-.782,y,floor+.17),(.81,y+.085,floor+.20),.061,.049,oxide,.0065))
  panel(shell,'Side notched housing evidence of lost utility crate',(.81,1.59,floor+.207),(.587,.615,.440),paint,.025,2,ang=.088)
  for i in range(4):
   panel(shell,'Exposed dark equipment connector blind plugs',(.892,1.255,floor+.09+i*.068),(.134,.057,.042),dark,.003,1)
 for o in shell+darkf+trk:clean(o)
 models=[merge_role(shell,'Unpowered original railcar shell and interior floor'),merge_role(darkf,'Static underframe and interior supports'),merge_role(trk,'Solid rail segments and grounded physical support')]
 for o in models:geomqa(o)
 for o in bpy.context.selected_objects:o.select_set(False)
 for o in models:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(tag+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_up='Z',axis_forward='-Y',path_mode='RELATIVE',bake_anim=False)
 P=[o.matrix_world@v.co for o in models for v in o.data.vertices]
 limits=[[round(fn(v[j] for v in P),4) for j in range(3)] for fn in (min,max)]
 inf=dict(tag=tag,triangles=[triangle_count([o]) for o in models],bounds=limits,rail_center_x=(-.715,.715),rail_end_Y=(5.75 if not ix else 5.1),floor_reference=floor,emissive=[]);records.append(inf);print('RAIL48',inf,flush=True)
 dimbox('Preview grade slab only',(0,0,-.109),(4000,4000,.20),pbr('Damp surrounding pavement display only','Masonry',0,.41),rad=0)
 view=set_camera(s);s.render.resolution_percentage=76
 for o in bpy.context.scene.objects:
  if o.type=='LIGHT':
   o.location*=1.65;o.data.energy*=2.2;o.data.size*=1.6
 if not ix:
  view('preview_A_full_dead_coach',(10.5,-11.2,6.37),(.08,.16,1.67),49)
  view('preview_A_open_entry_and_bogie',(4.25,-3.16,2.08),(.90,-.51,1.44),58)
 else:
  view('preview_B_service_wagon_over_structural_deck',(-10.20,10.22,4.08),(0,.15,1.31),48)
  view('preview_B_actual_bearing_and_track',(4.28,-4.46,1.77),(.30,-3.35,.90),47)
 (out/'manifest.json').write_text(json.dumps(records,indent=2))
