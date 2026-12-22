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

import numpy as np
inp=D/'official_inputs'
IDS=('gothic_statue','horse_statue_01')
for aid in IDS:
 matspec[aid]=('', '', 1.7,0.0)
 tex[aid]={}
 for ch,needle in (('albedo','_diff_'),('normal_gl','_nor_gl_'),('roughness','_rough_')):
  fs=list((inp/aid/'textures').glob(aid+needle+'*'));assert len(fs)==1,(aid,ch,fs)
  p=out/(aid+'_'+ch+fs[0].suffix)
  if ch=='normal_gl':
   if not p.exists():shutil.copyfile(fs[0],p)
  else:
   p=p.with_suffix('.png')
   if not p.exists():
    im=bpy.data.images.load(str(fs[0]));im.colorspace_settings.name='sRGB' if ch=='albedo' else 'Non-Color'
    arr=np.empty(len(im.pixels),dtype=np.float32);im.pixels.foreach_get(arr)
    rgb=arr.reshape(-1,4)[:,:3];L=rgb@np.array((.2126,.7152,.0722),dtype=np.float32)
    if ch=='albedo':
     if aid=='gothic_statue':rgb[:]=(.30*rgb+.70*L[:,None])*np.array((.85,.88,.80),dtype=np.float32)
     else:
      uv=np.indices((2048,2048),dtype=np.float32)/2048
      q=np.clip(.12+.10*np.sin(uv[0]*28+np.sin(uv[1]*15))+.07*np.cos(uv[1]*96+2*np.sin(uv[0]*5)),.015,.27).ravel()
      rgb[:]=(L*.36+q)[:,None]*np.array((.76,.81,.67),dtype=np.float32)
    else:
     rgb[:]=((.48+.44*L) if aid=='gothic_statue' else (.49+.39*L))[:,None]
    im.pixels.foreach_set(arr);im.filepath_raw=str(p);im.file_format='PNG';im.save();bpy.data.images.remove(im)
  tex[aid][ch]=p
def bound(o):
 ws=[o.matrix_world@v.co for v in o.data.vertices]
 return Vector(tuple(min(v[i] for v in ws) for i in range(3))),Vector(tuple(max(v[i] for v in ws) for i in range(3)))
def group(o):
 bpy.ops.object.select_all(action='DESELECT')
 for a in o:a.select_set(True)
 bpy.context.view_layer.objects.active=o[0]
def sculpt(aid,mt,scale,rot,seat):
 bpy.ops.import_scene.fbx(filepath=str(inp/aid/(aid+'_2k.fbx')))
 obs=[o for o in bpy.context.selected_objects if o.type=='MESH'];assert obs
 for ob in obs:
  transformed(ob,lambda v:v);ob.data.materials.clear();ob.data.materials.append(mt)
 group(obs);bpy.ops.object.join()
 o=bpy.context.object;o.name='Carved remnant from '+aid
 a,b=bound(o)
 center=(a+b)*.5;mathrot=Matrix.Rotation(rot,3,'Y')
 for v in o.data.vertices:v.co=mathrot@((v.co-center)*scale)
 a,b=bound(o)
 for v in o.data.vertices:v.co+=Vector((seat[0],seat[1],seat[2]-a.z))
 o.data.update()
 dec=o.modifiers.new('Silhouette conserving render budget','DECIMATE');dec.ratio=.64 if 'gothic' in aid else .77
 bpy.ops.object.convert(target='MESH');uv_stable(o);clean(o)
 bpy.context.view_layer.update()
 mn,mx=bound(o)
 if aid=='horse_statue_01':
  w=o.matrix_world.copy()
  inv=w.inverted()
  center=(mn+mx)*.5
  factor=1.56/max(mx-mn)
  for v in o.data.vertices:v.co=inv@(center+Matrix.Rotation(math.radians(60),3,'X')@(w@v.co-center)*factor)
  o.data.update();bpy.context.view_layer.update()
  mn,mx=bound(o)
 dif=Vector((seat[0]-(mn.x+mx.x)/2,seat[1]-(mn.y+mx.y)/2,seat[2]-mn.z))
 o.location+=dif
 bpy.context.view_layer.update()
 return o
def rock(name,p,s,m,rng):
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=p)
 o=bpy.context.object;o.name=name
 for v in o.data.vertices:
  v.co.x*=s[0]*rng.uniform(.66,1.18);v.co.y*=s[1]*rng.uniform(.72,1.23);v.co.z*=s[2]*rng.uniform(.70,1.26)
 o.rotation_euler=(rng.uniform(-.26,.26),rng.uniform(-.25,.25),rng.random()*6.28)
 o.data.materials.append(m);paint_uv(o,.74,(rng.random(),rng.random()));bevel(o,.012,1);return o
def rootline(points,r,start,mt):
 obs=[]
 for k in range(len(points)-1):
  a,b=Vector(points[k]),Vector(points[k+1])
  obs.append(cyl('Aerial root branch',(.5*(a+b)),r*(1-k/(len(points)+2)),(a-b).length+.028,mt,(a-b),12,.002))
 return obs
def leaf(p,d,rng,m):
 p=Vector(p);d=Vector(d).normalized();q=d.cross(Vector((0,0,1))).normalized()
 w=rng.uniform(.042,.077);L=rng.uniform(.11,.19)
 verts=(p,p+d*(L*.48)+q*w+Vector((0,0,.018)),p+d*L+Vector((0,0,-.04)),p+d*(L*.51)-q*w,p+d*(L*.48)+Vector((0,0,.025)))
 o=part('Matte pointed climbing leaf blade',verts,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],m,width=0)
 return o
def studio_mon(s,m):
 view=set_camera(s)
 s.cycles.samples=18;s.render.resolution_x=790;s.render.resolution_y=653
 dimbox('Preview courtyard grade',(0,0,-.12),(300,300,.21),m,0)
 for o in list(s.objects):
  if o.type=='LIGHT':o.location*=1.65;o.data.energy*=2.72;o.data.size*=1.65
 return view
def broken_courses(g,stone):
 for k,(z,w,h) in enumerate(((.11,1.51,1.20),(.267,1.34,1.06),(.42,1.17,.93))):
  ring=[(-w,-h+.14),(-w+.12,-h),(-.48,-h),(-.43,-h+.039),(-.37,-h-.008),(.64,-h),(.69,-h+.12+k*.045),(.86,-h+.18+k*.045),(w,-h+.13),(w,h-.09),(w-.08,h),(-w+.15,h),(-w,h-.10)]
  n=len(ring);bot=z-.106;top=z+.105
  coords=[(x,y,bot) for x,y in ring]+[(x,y,top-(.042 if idx in (5,7) else 0)) for idx,(x,y) in enumerate(ring)]
  side=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
  g.append(part('Asymmetrically chipped real stone course',coords,[tuple(reversed(range(n))),tuple(range(n,2*n))]+side,stone,width=.018))

records={}
for i,aid in enumerate(IDS):
 s=bpy_init()
 stone=pbr('Aggregate chipped mineral', 'Masonry',0,.84)
 iron=pbr('Old exposed iron', 'Steel',.43,.68)
 roots=pbr('Damp root cortex','Wood',0,.7)
 moss=darkmat('Subdued moss',(.055,.088,.045),.88)
 foliage=[darkmat('Leaf tone '+str(k),(.044+k*.012,.075+k*.013,.026+k*.006),.77+k*.045) for k in range(3)]
 glyph=darkmat('Worn mineral lettering infill',(.29,.275,.212),.86)
 cast=pbr('Adjusted stone carving',aid,0,.76)
 rng=random.Random(895+i)
 g=[];fg=[]
 if i==0:
  broken_courses(g,stone)
  g.append(dimbox('Plinth load mass',(0,.08,.70),(1.61,1.31,.43),stone,.033,2,.065))
  g.append(dimbox('Missing cap salvaged on west seam',(-.24,.07,.935),(1.22,1.21,.155),stone,.027,1,.046))
  g.append(dimbox('Re-seated eastern shelf of cap',(.68,-.13,.85),(.62,1.1,.17),stone,.033,1,.15))
  statue=sculpt(aid,cast,1.14,math.radians(-13),(-.22,.13,1.002))
  g.append(rock('Spalled retained shale shim under raised corner',(.20,.16,1.012),(.30,.28,.143),stone,rng))
  plate=dimbox('Retained dark civic relief plate',(.02,-.582,.70),(.58,.043,.195),iron,.019,2,.065);g.append(plate)
  for u,z in [(-.16,.74),(.06,.73),(.20,.69)]:
   g.append(beam('Worn invented carved badge hook',(u,-.617,z-.036),(u+.038,-.617,z+.065),.013,.015,glyph,.003))
   g.append(beam('Worn invented badge bar',(u-.057,-.617,z),(u+.079,-.617,z+.016),.013,.015,glyph,.003))
  paths=[[(-1.34,.53,.13),(-1.02,.44,.56),(-.84,.30,.89),(-.83,.22,1.20),(-.74,.04,1.67),(-.52,-.10,2.0)],[(.58,-1.06,.16),(.45,-.91,.38),(.34,-.71,.50),(.68,-.51,.82),(.55,-.42,1.07)]]
 else:
  for z,sz in ((.105,2.94),(.245,2.52),(.40,2.04)):
   g.append(dimbox('Settled stepped footing memory',(0,.26,z),(sz,sz*.75,.20),stone,.04,1,.08))
  ob=dimbox('Part of fallen cap',(0,.21,.55),(1.76,1.18,.20),stone,.037,2,.12);ob.rotation_euler.y=.16;g.append(ob)
  statue=sculpt(aid,cast,6.82,math.radians(65),(-.58,-1.67,.150))
  a,b=bound(statue)
  g.append(rock('Physical fracture seating under toppled carving',(-.58,-1.66,.127),(.54,.42,.16),stone,rng))
  paths=[[(.94,.48,.18),(.76,.61,.44),(.19,.66,.68),(-.36,.41,.72),(-.69,.24,.67)],[(-1.23,-.62,.12),(-.97,-.41,.26),(-.73,-.38,.53),(-.39,-.18,.72)]]
 for k in range(17):
  ang=rng.uniform(-2.88,3.14);rad=rng.uniform(1.18,1.80)
  p=(math.cos(ang)*rad,math.sin(ang)*rad,.063)
  g.append(rock('Settled broken terrazzo and cast plinth chip',p,(rng.uniform(.11,.29),rng.uniform(.10,.30),rng.uniform(.07,.16)),stone,rng))
 for points in paths:
  fg+=rootline(points,.027,0,roots)
  for k in range(len(points)-1):
   a,b=Vector(points[k]),Vector(points[k+1]);mid=(a+b)*.5
   for t in range(5+i):
    p=a.lerp(b,.12+t*.13);v=Vector((rng.uniform(-.82,.82),rng.uniform(-.88,.88),rng.uniform(-.26,.46)))
    fg.append(leaf(p+v*.023,v,rng,foliage[rng.randrange(3)]))
 stoneObj=merge_role(g,'Root_Bearing_Fractured_Civic_Footing');clean(stoneObj)
 rootobj=merge_role(fg,'Separate_Climbing_Roots_and_Physical_Leaves');clean(rootobj)
 obs=[statue,stoneObj,rootobj];count=triangle_count(obs);assert 5000<=count<30000,(count,aid)
 tag=('A_tilted_service_court_stone_memorial','B_toppled_statuary_and_fractured_plaza_base')[i]
 group(obs);bpy.ops.export_scene.fbx(filepath=str(out/(tag+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',apply_unit_scale=True,path_mode='RELATIVE')
 records[tag]={'triangles':count,'bounds':surface_stats(obs),'statue_source':aid,'emission':[]}
 view=studio_mon(s,stone)
 if i==0:
  view('preview_A_ruined_shrine_full.png',(4.7,-6.9,3.65),(0,0,1.34),46)
  view('preview_A_roots_seams_and_worn_relief.png',(-2.70,-4.65,2.48),(-.51,-.22,1.4),52)
 else:
  view('preview_B_toppled_memorial_full.png',(3.35,-6.6,3.05),(-.28,-.65,.69),44)
  view('preview_B_fracture_seat_and_ground_root.png',(-2.85,-3.7,1.52),(-.33,-1.18,.47),50)
(out/'manifest.json').write_text(json.dumps({'metric':True,'Z up':True,'assets':records},indent=2))
print('MONUMENT50',records,flush=True)
