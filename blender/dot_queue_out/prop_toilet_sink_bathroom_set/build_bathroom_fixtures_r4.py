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
def porcelain_maps():
 import numpy as np
 source=bpy.data.images.load(str(tex['Masonry']['albedo']),check_existing=False)
 w,h=source.size;v=np.empty(w*h*4,dtype=np.float32);source.pixels.foreach_get(v)
 L=v.reshape(h,w,4)[:,:,:3].mean(axis=2);L=(L-np.percentile(L,12))/(max(.001,np.percentile(L,93)-np.percentile(L,12)));L=np.clip(L,0,1);bpy.data.images.remove(source)
 yy,xx=np.mgrid[0:h,0:w]; X=xx/w;Y=yy/h
 streak=.5+.31*np.sin(X*79+np.sin(X*128)*.5+Y*.28)+.13*np.sin(X*283+Y*3.9)
 a=np.clip((1-L)*streak*.36 + .04*np.sin(18*X+9*Y)*np.sin(29*X-3*Y),0,.42)
 dirt=np.clip((.67-Y)*1.68,0,.8) * (.55+.26*np.sin(29*X+Y*3)) * (.35+.6*(1-L))
 g=np.clip(a*.76+dirt*.28,0,.38)
 # Local 2k material for continuous glazed ware: softly worn, without unrealistic tiled grout.
 outputs={'albedo':np.stack((.66-.78*g,.64-.88*g,.534-.76*g),axis=2),'roughness':np.stack([.26+.52*g]*3,axis=2)}
 f=.25*g+.14*(L-.5); fx=np.roll(f,1,axis=1)-np.roll(f,-1,axis=1);fy=np.roll(f,1,axis=0)-np.roll(f,-1,axis=0)
 xn=.34*fx;yn=.34*fy
 outputs['normal_gl']=np.stack((.5+xn,.5+yn,.5+.5*np.sqrt(np.clip(1-4*xn*xn-4*yn*yn,.88,1))),axis=2)
 tex['Glaze']={};matspec['Glaze']=('','',.42,.0)
 for k,p in outputs.items():
  filename=out/('porcelain_'+k+'.png')
  if not filename.exists():
   im=bpy.data.images.new('Glaze authored light pitting',width=w,height=h,alpha=False)
   im.colorspace_settings.name='Non-Color' if k!='albedo' else 'sRGB'
   rgba=np.ones((h,w,4),dtype=np.float32); rgba[:,:,:3]=p; im.pixels.foreach_set(rgba.ravel())
   im.filepath_raw=str(filename);im.file_format='PNG';im.save();bpy.data.images.remove(im)
  tex['Glaze'][k]=filename
porcelain_maps()
def box(n,p,d,m,e=.008,s=2,ang=0):return dimbox(n,p,d,m,e,s,ang)
def imp(fn):
 old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(D/fn))
 obs=sorted([o for o in set(bpy.data.objects)-old if o.type=='MESH'],key=lambda o:o.name)
 for o in obs:
  f=o.matrix_world.copy();o.parent=None;o.data=o.data.copy();o.data.transform(f);o.matrix_world=Matrix.Identity(4)
 return obs
def mt(o,m):
 for s in o.material_slots:s.material=m
 if not o.data.materials:o.data.materials.append(m)
 paint_uv(o,.37)
 for p in o.data.polygons:
  if abs(p.normal.z)<.98:p.use_smooth=True
def pipe(n,pts,r,m,N=16):
 v=[];f=[]
 for i,c in enumerate(pts):
  c=Vector(c);t=(Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(0,i-1)])).normalized()
  u=t.cross(Vector((1,0,0))).normalized()
  if u.length<.4:u=t.cross(Vector((0,1,0))).normalized()
  b=t.cross(u)
  v.extend(c+r*(u*math.cos(j*math.tau/N)+b*math.sin(j*math.tau/N)) for j in range(N))
 for i in range(len(pts)-1):
  for j in range(N):
   z=i*N;q=(j+1)%N
   f.append((z+j,z+q,z+N+q,z+N+j))
 f.append(tuple(range(N-1,-1,-1)));f.append(tuple((len(pts)-1)*N+j for j in range(N)))
 o=part(n,v,f,m,width=0)
 for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
 return o
def cy(n,p,r,z,m,axis=(0,0,1),sides=18):
 o=cyl(n,p,r,z,m,axis=axis,n=sides,be=.002);paint_uv(o,.35);return o
def throw(n,profile,m,pow=1.0,chip=False):
 # The closed profile enters past the lip, following a real bowl into a low drain well.
 N=84;vertices=[];faces=[]
 for i,(xrad,yrad,cx,cy,zz) in enumerate(profile):
  for j in range(N):
   th=j*math.tau/N;dy=0
   if chip:
    ang=(th+math.pi*.55+math.pi)%(2*math.pi)-math.pi
    v=max(0,1-abs(ang)/.285)
    dy= -.025*v*(.55+.45*abs(math.sin(91*th)))*math.exp(-((zz-.884)/.037)**2)
   c=math.cos(th);s=math.sin(th)
   vertices.append((cx+xrad*math.copysign(abs(c)**pow,c),cy+yrad*math.copysign(abs(s)**pow,s),zz+dy))
 for i in range(len(profile)-1):
  o=i*N
  for j in range(N):
   k=(j+1)%N;faces.append((o+j,o+k,o+N+k,o+N+j))
 faces.append(tuple(range(N-1,-1,-1)));last=N*(len(profile)-1);faces.append(tuple(last+j for j in range(N)))
 o=part(n,vertices,faces,m,width=0)
 distance=[.028]
 for a,b in zip(profile,profile[1:]):
  d=math.sqrt(((b[0]-a[0])+b[2]-a[2])**2+((b[1]-a[1])+b[3]-a[3])**2+(b[4]-a[4])**2)
  distance.append(distance[-1]+max(.008,d)*.98)
 uv=o.data.uv_layers.active
 for p in o.data.polygons:
  if len(p.vertices)==4:
   p.use_smooth=True
   jj=p.index%N
   for li,i in zip(p.loop_indices,p.vertices):
    edge=i%N
    if jj==N-1 and edge==0:edge=N
    uv.data[li].uv=(edge/N, distance[i//N])
 return o
def seat_ring(m,cy,k):
 N=76;pr=[(.189,.246,.410),(.192,.248,.416),(.187,.244,.429),(.173,.228,.432),(.146,.202,.431),(.141,.198,.422),(.142,.199,.412)]
 vs=[];fs=[]
 for x,y,z in pr:
  for j in range(N):
   a=j*math.tau/N
   vs.append((x*math.cos(a),cy+y*math.sin(a),z))
 for i in range(len(pr)):
  b=i*N;c=(i+1)%len(pr)*N
  for j in range(N):
   z=(j+1)%N;fs.append((b+j,b+z,c+z,c+j))
 o=part('Moulded thick seat ring with true aperture',vs,fs,m,width=0)
 for p in o.data.polygons:p.use_smooth=True
 return o
def qc_build(ob):
 v=[];f=[]
 for o in ob:
  s=len(v);me=o.data;me.calc_loop_triangles();v.extend(o.matrix_world@u.co for u in me.vertices)
  f.extend(tuple(s+j for j in e.vertices) for e in me.loop_triangles)
 return BVHTree.FromPolygons(v,f,all_triangles=True)
def radius_lint(obs):
 n=0
 for o in obs:o.data.calc_loop_triangles();n+=len(o.data.loop_triangles)
 return n
manifest=[]
for k in (0,1):
 scene=bpy_init();random.seed(7720+k)
 glaze=mat('Aged weathered continuous porcelain','Glaze')
 mount=mat('Mineral stained sanitary bracket steel','Steel')
 matp=mat('Eroded porcelain in chips',base=(.29,.246,.178),rough=.86)
 seat_m=mat('Old rim polymer',base=(.372,.360,.277),rough=.56)
 glass=mat('Mottled mirror backing, no live reflection',base=(.106,.132,.124),rough=.35,metal=.44)
 plinth=mat('Damp cabinet side and plywood edge','Wood')
 dark=mat('Pipe recess and drain stop occlusion',base=(.045,.039,.029),rough=.92)
 backdrop=mat('Preview masonry','Masonry')
 wc=[];sink=[]
 toilet=imp('donor_wc_b.glb' if k else 'donor_wc_a.glb')
 for o in toilet:
  n=o.name
  if (k and n.startswith(('lid','wc-back-to-wall_3'))) or (not k and n.endswith('_1')):
   mt(o,mount if 'lid' not in n else seat_m)
   if k and n.startswith('lid'):
    p=Vector((0,.181,.431));o.data.transform(Matrix.Translation(p)@Matrix.Rotation(math.radians(-91),4,'X')@Matrix.Translation(-p))
   wc.append(o)
  else:bpy.data.objects.remove(o,do_unlink=True)
 cy=-.105 if not k else -.018
 wc.append(throw('Robust WC bowl, thick blended outer shell and real drain pocket',[(.121,.162,0,cy+.051,.0),(.125,.168,0,cy+.051,.014),(.122,.155,0,cy+.055,.108),(.115,.135,0,cy+.050,.192),(.142,.174,0,cy+.030,.270),(.180,.230,0,cy,.349),(.185,.245,0,cy,.385),(.181,.246,0,cy,.410),(.168,.233,0,cy,.416),(.146,.202,0,cy,.406),(.134,.186,0,cy,.376),(.116,.157,0,cy,.314),(.096,.120,0,cy+.012,.256),(.061,.083,0,cy+.025,.217),(.036,.053,0,cy+.033,.203),(.030,.041,0,cy+.037,.196)],glaze,.86))
 wc.append(seat_ring(seat_m,cy,k))
 if not k:
  wc.append(box('Exposed cracked ceramic cistern retained against back',(0,.276,.613),(.372,.178,.288),glaze,.038,5))
  for x in (-.132,.132):wc.append(box('Grounded cistern support anchored into backing',(x,.396,.540),(.052,.122,.086),mount,.009,3))
  wc.append(box('Accessible cistern ceramic cap',(0,.276,.751),(.391,.192,.038),glaze,.014,3))
  wc.append(pipe('Exposed flush transfer neck fixed into pan',[(0,.274,.505),(0,.276,.395),(0,.227,.344),(0,.16,.332)],.038,mount))
 else:
  wc.append(box('Concealed cistern stub flush panel non-operating',(0,.379,.942),(.252,.021,.147),mount,.018,4))
  wc.append(box('WC wall-tail mounting cover ground and pan',(.0,.259,.239),(.302,.192,.442),glaze,.030,4))
  wc.append(box('Narrow attached in-wall service spine',(.0,.363,.518),(.344,.076,1.025),backdrop,.018,3))
 for x in (-.13,.13):
  y=cy+.108
  wc.append(box('Access cap attachment sleeve',(x,y,.095),(.039,.075,.061),glaze,.014,3))
  wc.append(pipe('Actual toilet floor bolt seal',[(x,y,.029),(x,y,.046),(x,y,.059)],.015,mount,N=14))
 wc.append(pipe('Wall shutoff and WC mineral stained small supply',[(-.115,.277,.51),(-.170,.277,.464),(-.211,.280,.451),(-.242,.314,.387),(-.251,.358,.235),(-.252,.358,.109)],.011,mount,N=14))
 sb=imp('donor_sink_b.glb' if k else 'donor_sink_a.glb')
 for o in sb:
  if o.name.endswith('_2'):
   if not k:o.location.z=.775;o.location.x=-.18
   mt(o,mount);sink.append(o)
  else:bpy.data.objects.remove(o,do_unlink=True)
 bY=.008
 sx=.285 if not k else .291
 sy=.228 if not k else .235
 sink.append(throw('Glazed basin with exposed thickness and worn original drain interior',[(.13,.115,0,bY,.714),(.135,.117,0,bY,.727),(.171,.142,0,bY,.748),(.235,.185,0,bY,.784),(sx-.013,sy-.012,0,bY,.824),(sx,sy,0,bY,.855),(sx-.004,sy-.003,0,bY,.876),(sx-.019,sy-.019,0,bY,.888),(.237,.176,0,bY,.891),(.219,.161,0,bY-.012,.887),(.207,.152,0,bY-.014,.873),(.192,.138,0,bY-.012,.835),(.158,.116,0,bY-.014,.792),(.092,.073,0,bY-.003,.759),(.037,.037,0,bY-.002,.745),(.026,.026,0,bY,.740)],glaze,.72 if k else .83,k))
 for vv in range(10):
  a=vv*math.tau/10
  sink.append(pipe('Dark free drain cup perforations',[(.016*math.cos(a),bY+.016*math.sin(a),.740),(.016*math.cos(a),bY+.016*math.sin(a),.742)],.0021,dark,N=8))
 # Fit different assembly types to grade: A worn vanity, B exposed mounted bracket/supply pipe.
 if not k:
  for xx in (-.235,.235):
   sink.append(box('Water-softened vanity end panel and foot',(xx,.023,.385),(.038,.410,.770),plinth,.012,3))
  sink.append(box('Vanity back physically closes cabinet',(0,.215,.411),(.444,.030,.690),plinth,.009,3))
  sink.append(box('Recessed lower vanity shelf over toe kick',(0,.022,.169),(.438,.365,.033),plinth,.010,3))
  sink.append(box('Side-to-side actual countertop load beam',(0,-.145,.701),(.438,.048,.091),plinth,.011,3))
  sink.append(box('Recessed wall-mounted adjustable vanity ledge',(0,.144,.403),(.424,.120,.025),plinth,.011,3))
  sink.append(pipe('Copper trap behind partially open bathroom vanity',[(0,-.004,.723),(0,-.002,.575),(0,.04,.500),(0,.105,.495),(0,.135,.526),(0,.141,.582),(0,.209,.582)],.017,mount,22))
  sink.append(box('Recessed slightly ajar plywood door',(-.061,-.178,.398),(.388,.042,.657),plinth,.013,3,ang=-.10))
  sink.append(pipe('Pinned vanity grip',[(-.154,-.207,.613),(-.154,-.237,.613),(-.034,-.237,.613),(-.034,-.207,.613)],.009,mount))
 else:
  sink.append(box('Low waterproof support to wall within basin axis',(0,.233,.415),(.244,.087,.83),backdrop,.013,3))
  for x in (-.155,.155):
   sink.append(box('Forged basin wall mount bracket foot',(x,.218,.701),(.057,.051,.198),mount,.012,3))
   sink.append(pipe('Actual bowl support gusset',[(x,.197,.622),(x,.109,.744),(x,.036,.76)],.015,mount))
  sink.append(pipe('Exposed P trap supports actual fitting',[(0,0,.739),(0,0,.594),(0,.018,.552),(0,.067,.537),(0,.120,.558),(0,.123,.610),(0,.205,.610)],.020,mount,N=22))
  for side in (-1,1):
   x=side*.107
   sink.append(pipe('Bracketed basin supply riser lead',[(x,.202,.762),(x,.202,.655),(x,.168,.626),(x,.168,.430),(x,.225,.430)],.011,mount))
   for ht in (.550,.660):
    sink.append(box('Bracket clip on exposed connection pad',(x,.185,ht),(.033,.035,.023),mount,.007,2))
 for j in range(7 if k else 4):
  s=2/(7 if k else 4)
  th=-1.55+(j-3)*.072
  x=(sx-.025)*math.cos(th); y=bY+(sy-.019)*math.sin(th)
  sink.append(box('Subtle exposed ceramic spall just below lip',(x,y,.863-.005*random.random()),(.008,.004,.007),matp,.001,2,ang=th))
 xw=-.61 if not k else .69
 xs=.53 if not k else -.41
 ow=merge_role(wc,'WC_ceramic_hollow_trap_and_supply')
 ob=merge_role(sink,'BASIN_hollow_bowl_and_mounted_fittings')
 for o,x in [(ow[0],xw),(ob[0],xs)]:
  o.data.transform(Matrix.Translation((x,0,0)));uv_stable(o);clean(o)
 counts=[radius_lint(ob),radius_lint(ow)]
 assert all(5000<=t<=30000 for t in counts),counts
 tests={}
 for parts,name,x,y,top,cut in [(ow,'WC',xw,cy,.409,.068),(ob,'BASIN',xs,bY,.884,.038)]:
  table=qc_build(parts);hits=[]
  for xx in (-.075,0,.075):
   for yy in (-.060,0,.061):
    pp=table.ray_cast(Vector((x+xx,y+yy,.922 if name=="BASIN" else .49)),Vector((0,0,-1)),1.17)[0]
    assert pp is not None and top-pp.z>cut,(k,name,xx,yy,pp)
    hits.append([round(x+xx,6),round(y+yy,6),round(pp.z,6)])
  tests[name]=hits
 tag='A_flat_ablutions' if not k else 'B_station_ablutions'
 manifest.append(dict(id=tag,counts=counts,recess_checks=tests));print('BATHROOM',manifest[-1],flush=True)
 bpy.ops.object.select_all(action='DESELECT')
 for o in ob+ow:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(tag+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',use_mesh_modifiers=True,path_mode='RELATIVE',embed_textures=False,bake_anim=False)
 box('Stage floor only',(0,-.1,-.12),(5.3,4,.24),backdrop)
 box('Stage wall only',(0,.59,1.30),(4.6,.29,2.6),backdrop)
 v=set_camera(scene)
 v('preview_'+('A_closed_flat' if not k else 'B_station_utility')+'.png',(1.85 if not k else -1.88,-2.50,1.42),(0,.012,.55),40)
 if k:v('preview_B_chip_and_hollow_basin.png',(xs+.36,-.77,1.41),(xs,.008,.85),51)
(out/'manifest.json').write_text(json.dumps(manifest,indent=2))