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
def box(n,p,d,m,e=.008,s=2,ang=0):return dimbox(n,p,d,m,e,1 if e<=.006 and not high else s,ang)
def imported(fn):
 old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(D/fn))
 out=sorted([o for o in set(bpy.data.objects)-old if o.type=='MESH'],key=lambda o:o.name)
 for o in out:
  w=o.matrix_world.copy();o.parent=None;o.data=o.data.copy();o.data.transform(w);o.matrix_world=Matrix.Identity(4)
 return out
def setmt(o,m):
 for s in o.material_slots:s.material=m
 if not o.data.materials:o.data.materials.append(m)
 paint_uv(o,.62)
def bead(n,p,q,r,m):
 p=Vector(p);q=Vector(q);o=cyl(n,(p+q)/2,r,(q-p).length,m,q-p,n=8,be=0);paint_uv(o,.31);return o
def mesh_tri(obs):
 a=0
 for o in obs:o.data.calc_loop_triangles();a+=len(o.data.loop_triangles)
 return a
def castmodel(o):
 me=o.data;me.calc_loop_triangles()
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in me.vertices],[tuple(t.vertices) for t in me.loop_triangles],all_triangles=True)
def shift(o,x):
 o.data.transform(Matrix.Translation((x,0,0)))
def make_coating(key,base):
 import numpy as np
 src=tex['Steel']['albedo'];p=out/(key.lower()+'_albedo.png')
 if not p.exists():
  im=bpy.data.images.load(str(src),check_existing=False);w,h=im.size
  v=np.empty(w*h*4,dtype=np.float32);im.pixels.foreach_get(v);a=v.reshape(h,w,4);c=a[:,:,:3]
  yy,xx=np.mgrid[0:h,0:w];xx=xx/w;yy=yy/h
  raw=np.clip((c[:,:,0]-c[:,:,2]-.025)*4.5,0,1)
  mott=(.8+.18*np.sin(20*xx+5*np.cos(13*yy))*np.cos(13*yy+8*xx))
  wgt=np.clip((raw*raw)*mott,.03,.81)
  lum=.2126*c[:,:,0]+.7152*c[:,:,1]+.0722*c[:,:,2]
  coat=np.asarray(base,dtype=np.float32)[None,None,:]*(.81+.23*lum[:,:,None])
  rd=np.stack((.068+.25*c[:,:,0],.036+.22*c[:,:,1],.023+.14*c[:,:,2]),axis=2)
  c[:]=coat*(1-wgt[:,:,None])+rd*wgt[:,:,None]
  im.pixels.foreach_set(v);im.filepath_raw=str(p);im.file_format='PNG';im.save();bpy.data.images.remove(im)
 matspec[key]=('','',1.0,.17);tex[key]=dict(tex['Steel']);tex[key]['albedo']=p
make_coating('Ivory',(.51,.47,.36))
make_coating('Juniper',(.178,.245,.203))
letters={'C':['011','100','100','100','011'],'O':['010','101','101','101','010'],'L':['100','100','100','100','111'],'D':['110','101','101','101','110'],'S':['011','100','010','001','110'],'T':['111','010','010','010','010'],'K':['101','101','110','101','101'],' ':['000']*5}
def wordmark(word,x,yy,z,m):
 scale=.013; v=[];f=[]
 for a,ch in enumerate(word):
  for iy,row in enumerate(letters[ch]):
   for ix,b in enumerate(row):
    if b=='0':continue
    x1=x+(4*a+ix)*scale;y1=yy;z1=z-iy*scale
    p=len(v);v.extend([(x1,y1,z1),(x1+scale*.93,y1,z1),(x1+scale*.93,y1,z1-scale*.91),(x1,y1,z1-scale*.91)]);f.append((p,p+3,p+2,p+1))
 return part('Original matte cold stock lettering',v,f,m,width=0)
data=[]
for k in (0,1):
 scene=bpy_init();random.seed(820+k)
 steel=mat('Oxidized galvanized appliance assemblies','Steel')
 counter=mat('Dull buff stone cubby for preview staging','Masonry')
 wood=mat('Utility shelf damp trim underside','Wood')
 dark=mat('Nonemissive unpowered inner cabinet',base=(.038,.046,.044),rough=.82,metal=.18)
 off=mat('Clouded foam gaskets and drip trays',base=(.160,.164,.133),rough=.85)
 dead=mat('Oxidized label screen green-gray, no emission',base=(.131,.170,.135),rough=.53,metal=.12)
 patina=mat('Water abrasion and chipped baked enamel',base=(.170,.105,.059),rough=.89)
 prep=mat('Washed muted pale yellow sugar drink carton',base=(.328,.272,.137),rough=.82)
 paper=mat('Faded packaging in taupe',base=(.215,.193,.141),rough=.89)
 tab=mat('Button cap plastic desaturated warm gray',base=(.199,.200,.172),rough=.86)
 fridgecoat=mat('Old chalk-ivory enamel with oxidized mottling','Ivory')
 vendcoat=mat('Mineral juniper enamel, all nonemissive','Juniper')
 high=True
 r=[]
 fa=imported('donor_fridge_b.glb' if k else 'donor_fridge_a.glb')
 for o in fa:
  n=o.name
  if not k:
   # Closed original profile preserved with practical seals added in front of the seam.
   setmt(o,fridgecoat if not n.endswith('_2') else dark);r.append(o)
  elif n.startswith(('door-left','door-right','drawer-freezer')):
   setmt(o,dark if '/dark' in n else fridgecoat)
   if n.startswith('door-left'):
    p=Vector((-.420,-.292,0));o.data.transform(Matrix.Translation(p)@Matrix.Rotation(-1.16,4,'Z')@Matrix.Translation(-p))
   r.append(o)
  else:bpy.data.objects.remove(o,do_unlink=True)
 if k:
  for x in (-.435,.435):r.append(box('Seated refrigerator structural wall',(x,.042,.925),(.042,.76,1.75),fridgecoat,.013,3))
  for z in (.075,1.775):r.append(box('Fridge pressed structural cover',(0,.042,z),(.86,.76,.065),fridgecoat,.011,3))
  r.append(box('Rear cooling chamber physical back',(0,.390,.925),(.835,.066,1.66),dark,.011,3))
  r.append(box('Front plinth ground cabinet crosspiece',(0,-.285,.051),(.864,.102,.102),steel,.012,3))
  r.append(box('Seated freezer-to-fridge transfer member',(0,.021,.626),(.819,.665,.042),off,.010,3))
  # Left and right internal shelf supports. The interior stays empty and visibly physically deep.
  for row,z in enumerate((.795,1.055,1.332,1.571)):
   for x in (-.392,.392):r.append(box('Moulded fridge shelf rail',(x,.027,z-.011),(.039,.658,.018),off,.006,2))
   r.append(box('Wire shelf dark rear connector',(0,.342,z),(.79,.030,.026),dark,.006,3))
   r.append(box('Wire shelf aged front lip',(0,-.217,z),(.794,.026,.032),steel,.005,3))
   for i in range(13):
    xx=-.365+.060*i
    r.append(bead('Loaded steel shelf longitudinal wire',(xx,-.211,z+.002),(xx,.340,z+.002),.005,steel))
  for q in range(12):
   r.append(box('Interior bottom evaporator grille slot',(-.286+q*.046,.353,.716),(.019,.021,.058),dark,.005,2))
 else:
  for z in (.087,.602,1.642):r.append(box('Aged external refrigerator body seal',(0,-.379,z),(.626,.019,.015),dark,.003,3))
  for x in (-.312,.312):r.append(box('Cabinet door vertical seal',(x,-.375,.875),(.014,.010,1.558),dark,.004,3))
  r.append(box('Lower projecting freezer handle',(0,-.412,.560),(.25,.059,.030),steel,.009,3))
  r.append(box('Black refrigerator toe plate enclosure',(0,-.349,.095),(.668,.036,.131),dark,.009,3))
  for q in range(14):r.append(box('Stamped toe kick air-channel slats',(-.264+.041*q,-.372,.088),(.022,.016,.071),steel,.006,3))
  for q in range(20):
   y=-.294+.029*q
   r.append(box('Offset upper heat exchange shell seam',(0.353,y,1.578),(.011,.015,.071),dark,.004,2))
 for side in (-1,1):
  x=side*(.429 if k else .325)
  for y in (-.229,.272):r.append(box('Pads supporting cabinet at grade',(x,y,.035),(.047,.054,.068),dark,.006,2))
  for zz in (.16,.46,.78,1.09,1.42,1.64):
   x2=side*(.453 if k else .353)
   sc=cyl('Small mounted appliance casing screws',(x2,.280,zz),.006,.0018,patina,(side,0,0),n=8,be=.001);paint_uv(sc,.25);r.append(sc)
 # Vending donor control fascia/chassis fragments only; actual shelves and backing replace flat pretend window.
 high=False
 vm=imported('donor_vending_b.glb' if k else 'donor_vending_a.glb')
 vend=[]
 for o in vm:
  n=o.name
  if (k and (n.startswith('flap.') or n.endswith('-asphalt'))) or (not k and n.endswith('_2')):
   setmt(o,dark if 'asphalt' in n else steel);vend.append(o)
  else:bpy.data.objects.remove(o,do_unlink=True)
 w=.91 if k else .97;h=1.99 if k else 2.06
 for x in (-w/2,w/2):
  vend.append(box('Vending side wall with transport radius',(x,.033,h*.50),(.073,.763,h),vendcoat,.018,3))
 vend.extend([box('Vending base under kick',(0,.052,.079),(w,.684,.158),dark,.014,3),
   box('Vending crown with dead backlit board removed',(0,.030,h-.077),(w,.738,.154),vendcoat,.015,3),
   box('Vending back stops both sight and shelf backing',(0,.390,h*.51),(w,.061,h-.10),dark,.012,3),
   box('Vending rust-stained toe kick fascia',(0,-.347,.135),(w,.104,.242),vendcoat,.018,3)])
 left=-.404 if not k else -.38;right=.158 if not k else .129
 vend.append(box('Left window architrave gasket',(left,-.345,1.218),(.032,.046,1.175),off,.006,3))
 vend.append(box('Vending shelf and cash lane shared profile',(right,-.354,1.218),(.044,.062,1.175),steel,.005,3))
 vend.append(box('Front mechanical panel behind keypad assembly',((right+w*.5)/2,-.272,1.196),(w*.5-right,.30,1.18),vendcoat,.014,3))
 vend.append(box('Product chute no fake access into rear panel',((left+right)/2,-.304,.472),(right-left,.18,.22),dark,.018,3))
 for x in (left,right):
  vend.append(box('Chute trim side fastened',(x,-.415,.472),(.036,.034,.22),steel,.004,3))
 vend.extend([box('Chute cap intrusion shield',((left+right)/2,-.415,.577),(right-left,.035,.041),steel,.005,3),box('Chute lower return lip',((left+right)/2,-.417,.369),(right-left,.042,.041),steel,.008,3)])
 vend.append(box('Header shallow attached label sign',(0,-.351,h-.085),(.702,.081,.101),dark,.009,2))
 vend.append(wordmark('COLD STOCK',-.248,-.394,h-.045,off))
 vend.append(box('Restored lower fascia next to chute',((right+w*.5)/2,-.366,.408),(w*.5-right,.04,.264),vendcoat,.009,2))
 for q in range(4):
  z=.69+.273*q;x=(left+right)*.5
  vend.append(box('Aged recessed dispensing shelf',(x,.059,z),(right-left-.026,.46,.033),steel,.007,3))
  vend.append(box('Front shelf retaining lip',(x,-.172,z+.024),(right-left-.019,.027,.055),steel,.006,3))
  for i in range(5):
   xx=left+.06+(right-left-.12)*i/4
   vend.append(box('Price label retained without original marks',(xx,-.191,z+.024),(.063,.008,.028),off,.003,2))
   if (i+q+k)%3!=0:
    cy=.002+(i%3)*.039;s=.042+random.random()*.014;ch=.09+random.random()*.053
    if (i+2*q)%2==0:
     o=cyl('Faded dinted beverage can still on shelf',(xx,cy,z+.016+ch/2),s*.47,ch,paper if q%2 else prep,n=12,be=.002);paint_uv(o,.21);vend.append(o)
     o=cyl('Oxidized exposed can top ring',(xx,cy,z+.019+ch),s*.42,.005,steel,n=10,be=.0005);paint_uv(o,.15);vend.append(o)
    else:
     vend.append(box('Printed graphics removed crumpled carton',(xx,cy,z+.016+ch/2),(s,s*.87,ch),paper if i>2 else prep,.006,3,ang=random.uniform(-.18,.18)))
 for row in range(4):
  for col in range(3):
   xx=right+.058+col*.046
   vend.append(box('Raised travel-limited vending input cap',(xx,-.433,1.165-row*.049),(.032,.018,.034),tab,.005,3))
 vend.append(box('Unlit vending display glass',(right+.118,-.432,1.353),(.197,.014,.088),dead,.011,3))
 vend.append(box('Milled coin tray and dark insertion relief',(right+.125,-.432,.881),(.105,.012,.039),dark,.006,3))
 for q in range(15):
  xx=-w*.375+q*w*.75/14
  vend.append(box('Lower case evaporator louver cutback ridge',(xx,-.405,.250),(.027,.017,.046),dark,.003,2))
 for side in (-1,1):
  for row in range(5):
   x=side*(w*.5+.0365)
   y=.169
   z=.27+row*.267
   o=cyl('Vending side mounting head from retained cage',(x,y,z),.007,.003,patina,(side,0,0),n=8,be=.001);paint_uv(o,.22);vend.append(o)
 # One panel retains safety-glass witness shards, while the real cavity stays visible through a missing pane.
 for i in range(4 if k else 6):
  x=left+.024+i*(.145 if k else .28)/(7 if k else 10)
  y=-.367;z=.619
  ww=.024+random.random()*.025;hh=.009+random.random()*.050
  xyz=[(x,y,z),(x+ww,y,z),(x+ww*.4,y,z+hh),(x,y+.008,z),(x+ww,y+.008,z),(x+ww*.4,y+.008,z+hh)]
  vend.append(part('Retained dulled green-gray triangular safety glass bottom remnant',xyz,[(0,1,2),(3,5,4),(0,3,4,1),(1,4,5,2),(2,5,3,0)],dead,width=.0012))
 # Apply local semantic positions only after meshes are merged/baked in place; export reusable roles.
 rg=merge_role(r,'REFRIGERATOR_open_French_carcass' if k else 'REFRIGERATOR_enclosed_service_fridge')
 vg=merge_role(vend,'VENDING_salvage_real_display_recess')
 a=-.78 if not k else .77; b=.57 if not k else -.68
 for o,x in zip(rg+vg,(a,b)):shift(o,x);uv_stable(o);clean(o)
 counts=[mesh_tri([o]) for o in rg+vg];assert all(n>=5000 for n in counts) and sum(counts)<=30000,counts
 glassb=castmodel(vg[0]);checks=[]
 for xx in (-.28,-.12,.025):
  for zz in (.84,1.12,1.37,1.65):
   ray=glassb.ray_cast(Vector((b+xx,-.8,zz)),Vector((0,1,0)),1.25)[0]
   if ray and -.15<ray.y<.39:checks.append([b+xx,zz,round(ray.y,5)])
 assert len(checks)>=6,checks
 tag='B_repair_appliances_open_fridge' if k else 'A_abandoned_appliances_closed_fridge'
 data.append(dict(id=tag,counts=counts,vending_pass=checks))
 print('APPLIANCES',data[-1],flush=True)
 bpy.ops.object.select_all(action='DESELECT')
 for o in rg+vg:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(tag+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',use_mesh_modifiers=True,path_mode='RELATIVE',embed_textures=False,bake_anim=False)
 box('Preview floor only',(0,0,-.13),(6,4.6,.26),counter)
 box('Preview wall only',(0,.70,1.39),(5,.24,2.78),counter)
 v=set_camera(scene)
 v('preview_'+('B_open_repair' if k else 'A_abandoned_utility')+'.png',(2.31 if not k else -2.17,-3.56,1.74),(0,-.02,1.02),38)
 if k:v('preview_B_display_and_cooling.png',(b-.46,-1.60,1.46),(b,-.06,1.13),46)
(out/'manifest.json').write_text(json.dumps(data,indent=2))