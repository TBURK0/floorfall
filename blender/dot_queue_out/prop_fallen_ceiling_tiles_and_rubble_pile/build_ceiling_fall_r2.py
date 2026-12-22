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

import numpy as np
matspec['Rubble']=('','',2.0,0)
matspec['Plaster']=('','',1.3,0)
for alias,prefix,src in [('Rubble','rubble',D/'donor_rubble'),('Plaster','ceiling_plaster',D.parent/'mat_water_stained_plaster'/'water_stained_plaster')]:
 tex[alias]={}
 for ch in ('albedo','normal_gl','roughness'):
  local=out/(prefix+'_'+ch+'.png');shutil.copyfile(Path(str(src)+'_'+ch+'.png'),local);tex[alias][ch]=local
if True:
 # Pull debris tones into the host corridor without repainting the aggregate topology.
 alb=tex['Rubble']['albedo']; mi=bpy.data.images.load(str(alb),check_existing=False)
 aa=np.empty(len(mi.pixels),dtype=np.float32);mi.pixels.foreach_get(aa)
 rgb=aa.reshape(-1,4); gray=rgb[:,:3]@np.asarray((.23,.69,.08),dtype=np.float32)
 rgb[:,:3]=(rgb[:,:3]*.48+gray[:,None]*.26)*np.asarray((.89,.95,.86),dtype=np.float32)
 mi.pixels.foreach_set(aa);mi.filepath_raw=str(alb);mi.file_format='PNG';mi.save();bpy.data.images.remove(mi)

def driftfield(seed,rx,ry,relief,mt,values):
 rng=random.Random(seed);n=99;vs=[];texcoords=[];faces=[]
 for j in range(n):
  y=2*j/(n-1)-1
  for i in range(n):
   x=2*i/(n-1)-1
   f=x*x+y*y
   sh=max(0,1-f*.927); l=values[int((.45+.43*y)*2047),int((.52+.44*x)*2047)]
   zh=.075*max(0,sh)**1.28+relief*(.23+l*.9)*sh**1.48
   zz=zh-.012
   dx=x*rx*(1-.18*abs(y))*(.98+.032*math.sin(y*10+x*8))
   dy=y*ry*(1-.19*abs(x))*(.96+.039*math.sin(x*12+y*2))
   vs.append((dx,dy,zz));texcoords.append((.54+dx*.48,.51+dy*.48))
 for j in range(n-1):
  for i in range(n-1):
   a=j*n+i;b=a+1;c=a+n+1;d=a+n
   net=(vs[a][2]+vs[b][2]+vs[c][2]+vs[d][2])*.25
    if net<(-.009+.005*math.sin(i*.487+j*.871)+.002*math.cos(j*.661-i*.301)):continue
   faces.extend(((a,b,c),(a,c,d)) if (i+j)%2 else ((a,b,d),(b,c,d)))
 me=bpy.data.meshes.new('Actual field of photographic floor micro relief');me.from_pydata(vs,[],faces);me.update()
 uv=me.uv_layers.new(name='UVMap')
 for p in me.polygons:
  for li in p.loop_indices:uv.data[li].uv=texcoords[me.loops[li].vertex_index]
  p.use_smooth=True
 o=bpy.data.objects.new('Tapered dusty ballast field',me);bpy.context.collection.objects.link(o);o.data.materials.append(mt)
 return o
def umesh(name,vs,faces,mt,uvscale):
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],faces);me.update()
 o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.data.materials.append(mt)
 paint_uv(o,uvscale)
 return o
def broken_plate(center,angle,scale,form,materials,seed):
 face,fray,back=materials;rng=random.Random(seed)
 # Original torn asymmetric polygon: some formerly factory straight edges can still be identified.
 shapes=[
 [(-.30,-.30),(-.30,.303),(.168,.302),(.223,.263),(.196,.211),(.285,.231),(.304,-.30)],
 [(-.29,-.282),(-.299,.17),(-.162,.184),(-.194,.221),(-.033,.302),(.298,.301),(.303,-.299)],
 [(-.298,-.22),(-.21,-.23),(-.19,-.10),(-.08,-.15),(.021,-.02),(.301,.002),(.295,.299),(-.298,.303)],
 [(-.304,-.298),(-.302,.29),(.095,.296),(.050,.252),(.111,.185),(.152,.218),(.296,.159),(.297,-.299)]
 ]
 p=shapes[form%len(shapes)]
 p=[(x*scale,y*scale) for x,y in p];cx,cy,cz=center
 m=len(p);th=.028*scale
 vv=[];rng=random.Random(seed)
 for ring in range(4):
  for i,(x,y) in enumerate(p):
   mul=(.986,1.0,1.004,.988)[ring]
   zz=[-.53,-.39,.36,.51][ring]*th+(.010*math.sin(i*1.2+seed)+x*.028)*scale
   vv.append((mul*x,mul*y,zz))
 faces=[tuple(reversed(range(m)))]
 for j in range(3):
  for i in range(m):
   a=j*m+i;b=j*m+(i+1)%m;faces.append((a,b,b+m,a+m))
 faces.append(tuple(range(3*m,4*m)))
 o=umesh('Bent mold-damaged acoustic ceiling core',vv,faces,fray,.49)
 o.data.materials.append(face);o.data.materials.append(back)
 o.data.polygons[-1].material_index=1;o.data.polygons[0].material_index=2
 o.rotation_euler=(rng.uniform(-.17,.15),rng.uniform(-.13,.16),angle)
 o.location=Vector(center); return o
def shard(pos,dm,seed,mt):
 rng=random.Random(seed);n=6 if seed%2 else 7;vs=[]
 for z in (-.50,-.17,.41,.49):
  for i in range(n):
   a=i*math.pi*2/n; f=rng.uniform(.64,1.20)*(1-abs(z)*.44)
   vs.append((math.cos(a)*f*dm[0]/2,math.sin(a)*f*dm[1]/2,(z+rng.uniform(-.055,.055))*dm[2]))
 faces=[tuple(reversed(range(n)))]
 for j in range(3):
  for i in range(n):
   a=j*n+i;b=j*n+(i+1)%n;faces.append((a,b,b+n,a+n))
 faces.append(tuple(range(n*3,n*4)))
 o=umesh('Tumbled irregular plaster chips',vs,faces,mt,.68)
 o.location=Vector(pos);o.rotation_euler.z=rng.uniform(-math.pi,math.pi)
 return o
def actual_bounds(models):
 v=[ob.matrix_world@q.co for ob in models for q in ob.data.vertices]
 return [[round(min(p[k] for p in v),4) for k in range(3)],[round(max(p[k] for p in v),4) for k in range(3)]]

records=[]
for variant in (0,1):
 s=bpy_init();rng=random.Random(41+variant)
 con=pbr('Damp gypsum face and mineral bloom','Plaster',0,.79)
 fray=pbr('Crushed exposed acoustic core','Rubble',0,.69)
 stone=pbr('Ground chipped irregular rubble aggregate','Rubble',0,.49)
 oxide=pbr('Localized oxidized suspension track','Steel',.28,.32)
 underside=darkmat('Unpainted dark foil and wet substrate',(.072,.075,.058),.86)
 im=bpy.data.images.load(str(D/'donor_rubble_displacement.png')); im.colorspace_settings.name='Non-Color'
 data=np.empty(len(im.pixels),dtype=np.float32);im.pixels.foreach_get(data)
 v=data.reshape(2048,2048,4)[:,:,0]
 field=driftfield(712+variant,1.16 if not variant else 1.23,.70 if not variant else .81,.055 if not variant else .083,stone,v)
 rubble=[field];sheet=[];grids=[]
 for j in range(37+variant*17):
  a=j*2.39996; r=rng.uniform(.28,1.1);x=math.cos(a)*r;y=math.sin(a)*r*(.62+.045*variant)
  W=rng.uniform(.035,.162);hh=rng.uniform(.023,.095)
  baseline=.074*max(0,1-x*x-y*y/.54)
  rubble.append(shard((x,y,max(.009,baseline)+hh*.20),(W,W*rng.uniform(.61,1.25),hh),4021+j,con if j%5==0 else stone))
 tiles=[
 [(-.57,-.09,.102,-.22,1.0,2),(.06,-.13,.144,.19,1.0,1),(.47,.15,.141,-.31,.88,0),(-.23,.24,.135,.8,.82,3),(.69,-.25,.05,-.62,.64,1),(-.12,-.45,.071,.93,.61,2)],
 [(-.59,.091,.143,.16,.94,0),(-.08,-.32,.16,-.33,.87,1),(.35,.20,.233,.47,1.13,0),(.55,-.088,.204,.22,.85,3),(.11,.36,.171,-.1,.85,2),(.76,-.40,.073,-.5,.52,1),(-.65,-.32,.081,1.1,.58,3)]
 ][variant]
 for i,(x,y,z,a,size,k) in enumerate(tiles):
  sheet.append(broken_plate((x,y,z),a,size,k,(con,fray,underside),377+i+variant*4))
  for j in range(4):
   ang=rng.uniform(-3,3);r=rng.uniform(.11,.27);w=rng.uniform(.053,.129); h=rng.uniform(.034,.082)
   pos=(x+r*math.cos(ang),y+r*math.sin(ang),.057+h*.21 if i%2 else min(.112,z-.073)+h*.18)
   rubble.append(shard(pos,(w,w*.81,h),5071+i*4+j,con if (i+j)%3 else stone))
 for n,(x1,y1,x2,y2,z) in enumerate([(-.81,-.03,.32,.17,.144),(-.27,-.45,.59,.10,.15),(.09,.22,.71,.35,.135)] if not variant else [(-.69,-.24,.41,.21,.166),(-.44,.23,.60,.45,.196),(.06,-.28,.80,-.22,.134)]):
  p=Vector((x1,y1,z-.028));q=Vector((x2,y2,z-.043));r=(p+q)*.5+Vector((.025*(-1)**n,-.035,z*.24))
  for a,b in [(p,r),(r,q)]:
   grids.append(beam('Bent galvanized T-grid web no structural role',a,b,.019,.029,oxide,.003))
   grids.append(beam('Folded thin flange under gypsum cut edge',a-Vector((0,0,.011)),b-Vector((0,0,.011)),.042,.009,oxide,.0022))
  for k in range(3):
   start=p.lerp(q,.23*k+.18);side=start+Vector((.045,.08,-.034))
   grids.append(beam('Broken crimp hanger',start,side,.009,.007,oxide,.0015))
 for o in rubble+sheet+grids:clean(o)
 a=merge_role(rubble,'Grounded aggregate and physical micro-relief')
 b=merge_role(sheet,'Fractured acoustical ceiling panels')
 c=merge_role(grids,'Bent steel suspension tracks')
 mod=a.modifiers.new('Contour-preserving near-field rubble reduction','DECIMATE');mod.ratio=.61
 bpy.context.view_layer.objects.active=a;a.select_set(True);bpy.ops.object.modifier_apply(modifier=mod.name)
 for o in (a,b,c): geomqa(o)
 models=[a,b,c];tag=('A_ceiling_debris_low_spill','B_ceiling_debris_grid_and_stack')[variant]
 for o in bpy.context.selected_objects:o.select_set(False)
 for o in models:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(tag+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_up='Z',axis_forward='-Y',path_mode='RELATIVE',bake_anim=False)
 inf=dict(tag=tag,triangles=[triangle_count([o]) for o in models],bounds=actual_bounds(models),intact_edge_panel_count=len(tiles));records.append(inf);print('DEBRIS43',inf,flush=True)
 dimbox('Preview only dusty underlying floor',(0,0,-.112),(4000,4000,.20),pbr('Neutral floor backing','Masonry',0,.28),rad=0)
 view=set_camera(s);s.render.resolution_percentage=76
 if not variant:
  view('preview_A_fallen_ceiling_section',(2.72,-2.84,1.43),(0,0,.10),52)
  view('preview_A_torn_panel_surface',(1.59,-1.10,.61),(.07,-.075,.085),58)
 else:
  view('preview_B_collapsed_grid',(-2.67,-3.05,1.52),(0,0,.12),50)
  view('preview_B_joint_and_chipped_edge',(1.70,-.96,.57),(.38,.16,.12),63)
 (out/'manifest.json').write_text(json.dumps(records,indent=2))
