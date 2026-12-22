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
matspec['Glass']=('','',1,0)
tex['Glass']={}
for ch in ('albedo','normal_gl','roughness'):
 q=D.parent/'mat_dirty_glass_cracked'/('dirty_glass_cracked_'+ch+'.png');p=out/('glass_'+ch+'.png')
 shutil.copyfile(q,p);tex['Glass'][ch]=p
import numpy as np
file=tex['Glass']['roughness'];mp=bpy.data.images.load(str(file),check_existing=False);mp.colorspace_settings.name='Non-Color'
w,h=mp.size;f=np.empty(w*h*4,dtype=np.float32);mp.pixels.foreach_get(f);px=f.reshape(h,w,4)
px[:,:,:3]=.055+.26*px[:,:,:3]**1.5
mp.pixels.foreach_set(f);mp.filepath_raw=str(file);mp.file_format='PNG';mp.save();bpy.data.images.remove(mp)
def box(n,p,d,m,e=.009,s=2):return dimbox(n,p,d,m,e,1 if e<.0045 else s)
def put(n,axis,loc,r,h,m,s=12):
 o=cyl(n,loc,r,h,m,axis,n=s,be=.0015);paint_uv(o,.28);return o
def load(name,fn):
 old=set(bpy.data.objects);p=str(D/fn)
 if fn.endswith('.fbx'):bpy.ops.import_scene.fbx(filepath=p,use_anim=False)
 else:bpy.ops.import_scene.gltf(filepath=p)
 selected=[o for o in set(bpy.data.objects)-old if o.type=='MESH']
 o=next(q for q in selected if q.name==name)
 w=o.matrix_world.copy();o.parent=None;o.data.transform(w);o.matrix_world=Matrix.Identity(4)
 for q in selected:
  if q!=o:bpy.data.objects.remove(q,do_unlink=True)
 return o
def convert_frame(o,wantedx,wantedz,steel,drop_glass):
 n=o.data
 if drop_glass:
  ids=[i for i,s in enumerate(o.material_slots) if 'glass' in s.name.lower()]
  me=bmesh.new();me.from_mesh(n)
  bmesh.ops.delete(me,geom=[f for f in me.faces if f.material_index in ids],context='FACES')
  me.to_mesh(n);me.free()
 v=n.vertices
 dx=(max(a.co.x for a in v)+min(a.co.x for a in v))*.5
 dy=(max(a.co.y for a in v)+min(a.co.y for a in v))*.5
 dz=min(a.co.z for a in v)
 sx=wantedx/(max(a.co.x for a in v)-min(a.co.x for a in v));sz=wantedz/(max(a.co.z for a in v)-dz)
 for a in v:a.co.x=(a.co.x-dx)*sx;a.co.y=(a.co.y-dy)*.72;a.co.z=(a.co.z-dz)*sz+.059
 n.materials.clear();n.materials.append(steel);paint_uv(o,.49)
def thick_piece(n,poly,y,th,m,rad=0):
 v=[(x,y,z) for x,z in poly]+[(x,y+th,z) for x,z in poly];l=len(poly)
 fs=[tuple(range(l-1,-1,-1)),tuple(range(l,2*l))]
 for i in range(l):
  j=(i+1)%l;fs.append((i,j,l+j,l+i))
 o=part(n,v,fs,m,width=rad)
 return o
def slat(poly,y,depth,theta,xoff,zoff,ww):
 c=math.cos(theta);s=math.sin(theta)
 return [(x*c-z*s+xoff,x*s+z*c+zoff) for x,z in poly]
def probe(o):
 m=o.data;m.calc_loop_triangles()
 return BVHTree.FromPolygons([o.matrix_world@a.co for a in m.vertices],[tuple(t.vertices) for t in m.loop_triangles],all_triangles=True)
def tris(os):
 for o in os:o.data.calc_loop_triangles()
 return sum(len(o.data.loop_triangles) for o in os)
log=[]
for k in (0,1):
 s=bpy_init();random.seed(333+k)
 steel=mat('Paint scrapes on iron frame and fixing elements','Steel')
 wood=mat('Water-worn CC0 grain on old horizontal boards','Wood')
 spl=mat('Newly exposed light grain splits and damp fibre',base=(.229,.171,.101),rough=.94)
 grout=mat('Wall shadow recess and rubber glazing seal',base=(.069,.068,.053),rough=.90)
 trim=mat('Trowelled dark plaster perimeter return','Masonry')
 actual=mat('Dirty transparent safety remnants, muted and nonemissive','Glass')
 bs=actual.node_tree.nodes['Principled BSDF']
 bs.inputs['Transmission Weight'].default_value=.97;bs.inputs['IOR'].default_value=1.455;bs.inputs['Roughness'].default_value=.25
 # Suppress bright drawn cracks on individual physical glass shards.
 nt=actual.node_tree
 for link in list(nt.links):
  if link.to_socket == bs.inputs['Base Color']:nt.links.remove(link)
 bs.inputs['Base Color'].default_value=(.714,.758,.684,1)
 for n in nt.nodes:
  if n.type=='NORMAL_MAP':n.inputs['Strength'].default_value=.105
 direct=mat('Preview masonry only','Masonry')
 deep=mat('Preview shadier material for out-through reading',base=(.262,.298,.250),rough=.92)
 win=load('window_centered_medium_03','donor_factory.fbx') if k else load('metal','donor_warehouse.glb')
 convert_frame(win,1.52 if k else 1.407,1.40 if k else 1.21,steel,k)
 # Stepped original frame widths let the window be set into a real wall opening, not attached texture.
 xlim=.760 if k else .7035;ztop=1.463 if k else 1.269
 frame=[win]
 for side in (-1,1):
  x=side*(xlim+.013)
  frame.append(box('Steel frame angle integrated into thick window jamb',(x,.017,(ztop+.058)/2),(.050,.158,ztop-.052),steel,.010,3))
  frame.append(box('Thin inward window stop gasket',(x-side*.030,-.016,(ztop+.058)/2),(.014,.079,ztop-.077),grout,.003,2))
  frame.append(box('Old top-and-bottom frame alignment screw track',(x,-.064,(ztop+.058)/2),(.019,.028,ztop-.078),steel,.004,2))
  for j in range(9):
   frame.append(put('Countersunk attached jamb fastener',(0,-1,0),(x,-.081,.149+j*(ztop-.27)/8),.0071,.006,steel,s=9))
 for z in (.059,ztop):
  frame.append(box('Horizontal window frame with real depth',(0,.015,z),(2*xlim+.057,.159,.055),steel,.010,3))
 frame.append(box('Sloped masonry sill thickness shaping outer reveal',(0,-.030,.022),(2*xlim+.155,.243,.044),trim,.011,3))
 frame.append(box('Secondary head reveal sealed against future wall',(0,.023,ztop+.044),(2*xlim+.107,.185,.049),trim,.009,3))
 attach=[]
 if not k:
  for j,(z,theta,ll,hh) in enumerate([(.268,.048,.75,.087),(.579,-.055,.768,.099),(.953,.107,.733,.108)]):
   pts=[(-ll,-hh*.77),(-ll+.018,-hh),(ll-.025,-hh),(ll,-hh*.69),(ll-.016,hh*.72),(ll-.064,hh),(-ll+.061,hh),(-ll+.031,hh*.64)]
   proj=slat(pts,-.119,.038,theta,.016*(j-1),z,None)
   attach.append(thick_piece('Authentic cut grain under split recovered board',proj,-.125,.047,wood,.006))
   for ss in (-1,1):
    x=ss*.631;pz=z+math.sin(theta)*x
    for gap in (-.031,.035):attach.append(put('Physically countersunk reclaimed board fixing',(0,-1,0),(x,-.130,pz+gap),.0075,.010,steel,s=8))
    for r in range(6):
     yy=z+ss*.045+(.008*r)
     x0=ss*(ll-.015); x1=x0-ss*(.012+random.random()*.030)
     o=splinter('Irregular thin timber grain tracing at a chipped board end',(x0,-.125,yy),(x1,-.128,yy+.002),.0015,spl);attach.append(o)
   attach.append(box('Board fastening backed by an interior cross cleat',(0,.024,z),(.279,.062,.068),steel,.008,2))
  for x in (-.639,.639):
   attach.append(box('Screwed vertical repair backing cleat',(x,-.055,.637),(.073,.085,1.06),wood,.009,3))
 else:
  # Different irregular remnants anchor to an edge of distinct window lights; large quiet apertures stay mathematically open.
  shards=[([(-.707,.104),(-.393,.104),(-.411,.191),(-.467,.177),(-.495,.294),(-.581,.239),(-.615,.311),(-.710,.339)],-.039),
     ([(-.706,.337),(-.706,.584),(-.609,.582),(-.621,.540),(-.570,.496),(-.656,.458),(-.608,.381)],-.031),
     ([(-.316,.107),(-.052,.107),(-.052,.221),(-.139,.192),(-.217,.343),(-.245,.208),(-.304,.159)],-.046),
     ([(.063,.105),(.352,.106),(.354,.323),(.266,.280),(.232,.202),(.177,.256),(.129,.146)],-.025),
     ([(.423,.111),(.717,.111),(.716,.201),(.635,.253),(.646,.337),(.543,.295),(.508,.207)],-.028),
     ([(-.710,1.399),(-.376,1.399),(-.390,1.216),(-.476,1.271),(-.531,1.208),(-.579,1.295),(-.671,1.250),(-.711,1.271)],-.040),
     ([(.374,1.399),(.705,1.399),(.708,1.190),(.670,1.220),(.591,1.167),(.574,1.289),(.488,1.250),(.440,1.329)],-.026),
     ([(-.21,1.407),(.10,1.406),(.106,1.294),(-.013,1.338),(-.037,1.233),(-.159,1.306),(-.222,1.259)],-.035)]
  for xyz,yy in shards:attach.append(thick_piece('Frosted restrained physical glass remnant with true cut edge',xyz,yy,.006,actual,.0003))
  for xx in (-.001,):
   frame.append(box('Window glazing support bar side bed',(xx,-.009,.762),(.021,.069,1.389),steel,.004,2))
  for zz in (.78,):
   frame.append(box('Window glazing support horizontal bed and frame depth',(0,-.009,zz),(1.467,.069,.023),steel,.005,2))
  for j in range(5):
   xx=-.604+.226*j+random.uniform(-.06,.06);z=.054
   poly=[(xx,z),(xx+.020+random.random()*.025,z+.002),(xx+.005+random.random()*.018,z+.009+random.random()*.026)]
   attach.append(thick_piece('Small grounded fragments gathered at lower sill',poly,-.100+(j%3)*.014,.008,actual,.0005))
 frame.extend(attach)
 ob=merge_role(frame,'WINDOW_industrial_repair_boarded' if not k else 'WINDOW_industrial_safety_glass_shattered')[0]
 uv_stable(ob);clean(ob)
 n=tris([ob]);assert 5000<=n<=30000,n
 tt=probe(ob);qa=[]
 for x in (-.596,-.311,-.145,.115,.319,.586):
  for z in (.207,.274,.393,.558,.660,.814,1.015,1.184):
   p=tt.ray_cast(Vector((x,-.46,z)),Vector((0,1,0)),.95)[0]
   qa.append([x,z,None if not p else round(p.y,6)])
 opens=sum(a[2] is None for a in qa);blocked=len(qa)-opens
 assert opens>=6 and blocked>=6,(k,opens,blocked)
 name='B_shattered_warehouse_window' if k else 'A_boarded_repair_window'
 log.append(dict(id=name,tris=n,open_rays=opens,blocking_rays=blocked,witness=qa));print('WINDOW',name,n,opens,blocked,flush=True)
 bpy.ops.object.select_all(action='DESELECT');ob.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',use_mesh_modifiers=True,path_mode='RELATIVE',embed_textures=False,bake_anim=False)
 # Rendering fixture only: actual thickness and opening remain, behind-window color shows daylight through empty paths.
 for side in (-1,1):box('Preview cut structural jamb only',(side*(xlim+.553),.145,1.258),(1.064,.310,2.520),direct,.014,3)
 box('Preview lintel cut structural frame only',(0,.145,ztop+.513),(2*xlim+.041,.31,.890),direct,.014,3)
 box('Preview under sill and grade only',(0,.150,-.353),(3.6,.30,.710),direct,.012,3)
 box('Preview rear offset wall and no pane fill',(0,1.225,.734),(4.1,.24,2.5),deep,.017,3)
 v=set_camera(s)
 v('preview_'+('B_open_shattered' if k else 'A_boarded_frame')+'.png',(.97 if k else -.93,-2.83,1.02),(0,-.02,.71),45)
 if k:v('preview_B_pane_edge_detail.png',(1.08,-1.48,.825),(.193,-.005,.533),44)
(out/'manifest.json').write_text(json.dumps(log,indent=2))