import math,random,json,hashlib,shutil
from pathlib import Path
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
out=D/'stage_r5'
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
for key,id,tint in [('Shelf','wooden_display_shelves_01',(.48,.43,.31)),('Till','CashRegister_01',(.59,.55,.48))]:
 matspec[key]=('','',1,.035 if key=='Shelf' else .32);tex[key]={}
 for ch in ('albedo','normal_gl','roughness'):
  p=D/(id+'_'+ch+'.png')
  dst=out/(key.lower()+'_weathered_'+ch+'.png')
  if ch!='albedo':shutil.copyfile(p,dst)
  else:
   im=bpy.data.images.load(str(p),check_existing=False);w,h=im.size
   raw=np.empty(w*h*4,dtype=np.float32);im.pixels.foreach_get(raw);a=raw.reshape(h,w,4);c=a[:,:,:3]
   lm=c.mean(axis=2);ys,xs=np.mgrid[0:h,0:w];u=xs/w;v=ys/h
   damp=np.clip(.275*(.71-v)*(.73+.25*np.sin(u*65+v*.62)**2)+.085*np.sin(u*32+v*21)**2,0,.35)
   c[:]=(.88*c+.12*lm[:,:,None])*np.asarray(tint,dtype=np.float32)[None,None,:]*(1-damp[:,:,None])
   im.pixels.foreach_set(raw);im.filepath_raw=str(dst);im.file_format='PNG';im.save();bpy.data.images.remove(im)
  tex[key][ch]=dst
for key,tone in [('Cabinet',(.62,.67,.47)),('Belt',(.35,.36,.32)),('Box',(.72,.63,.41))]:
 q=out/(key.lower()+'_retail_albedo.png')
 src=tex['Steel']['albedo'] if key!='Box' else tex['Shelf']['albedo']
 im=bpy.data.images.load(str(src),check_existing=False);w,h=im.size
 v=np.empty(w*h*4,dtype=np.float32);im.pixels.foreach_get(v);a=v.reshape(h,w,4);c=a[:,:,:3];l=c.mean(axis=2)
 Y,X=np.mgrid[0:h,0:w];X=X/w;Y=Y/h
 stage=(.9-.21*np.clip((.34-Y)*1.6,0,1))*(.95+.08*np.sin(X*22+Y*.5)*np.sin(X*40+Y*32))
 c[:]=stage[:,:,None]*(.89*l[:,:,None]+.11*c)*np.asarray(tone,dtype=np.float32)[None,None,:]
 im.pixels.foreach_set(v.reshape(-1));im.filepath_raw=str(q);im.file_format='PNG';im.save();bpy.data.images.remove(im)
 tex[key]=dict(tex['Steel'] if key!='Box' else tex['Shelf']);tex[key]['albedo']=q;matspec[key]=('','',1,.08)
def damp_coat(n,key,ns):
 m=mat(n,key)
 for node in m.node_tree.nodes:
  if node.type=='NORMAL_MAP':node.inputs['Strength'].default_value=ns
 return m
def bx(n,p,d,m,e=.009,s=2,ang=0):return dimbox(n,p,d,m,e,1 if e<=.004 else s,ang)
def imp(fn):
 old=set(bpy.data.objects);path=str(D/fn)
 if fn.endswith('.fbx'):bpy.ops.import_scene.fbx(filepath=path,use_anim=False)
 else:bpy.ops.import_scene.gltf(filepath=path)
 obs=sorted((o for o in set(bpy.data.objects)-old if o.type=='MESH'),key=lambda o:o.name)
 for o in obs:
  m=o.matrix_world.copy();o.parent=None;o.data=o.data.copy();o.data.transform(m);o.matrix_world=Matrix.Identity(4)
 return obs
def setmt(o,m,p=True):
 for a in o.material_slots:a.material=m
 if p or not o.data.uv_layers:paint_uv(o,.90)
def drill(n,p,r,h,m,axis=(0,0,1),s=12):
 o=cyl(n,p,r,h,m,axis=axis,n=s,be=.0013);paint_uv(o,.63);return o
def label(txt,loc,mt,s=.062):
 f=bpy.data.curves.new('Original worn letter plate','FONT');f.body=txt;f.size=s
 o=bpy.data.objects.new('Printed marks '+txt,f);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(math.pi/2,0,0)
 o.data.materials.append(mt);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH')
 o=bpy.context.object;paint_uv(o,.42);return o
def count(ob):
 for o in ob:o.data.calc_loop_triangles()
 return sum(len(o.data.loop_triangles) for o in ob)
def witness(o):
 me=o.data;me.calc_loop_triangles();v=[o.matrix_world@q.co for q in me.vertices]
 return BVHTree.FromPolygons(v,[tuple(p.vertices) for p in me.loop_triangles],all_triangles=True)
rec=[]
for k in (0,1):
 scene=bpy_init();random.seed(1034+k)
 wood=mat('Photographic source shelf grain toned through moisture','Shelf')
 matte=mat('Old grocery drawer millwork direct source','Wood')
 oxid=mat('Worn gray steel repair straps','Steel')
 dirty=mat('Dead shop polymer matte and belt black',base=(.052,.053,.045),rough=.89)
 green=damp_coat('Quiet moss-green case with dirt-streak edge','Cabinet',.20)
 brick=mat('Wet dust soft spot below price labels','Masonry')
 faded=mat('Washed tape and matte signage',base=(.346,.286,.174),rough=.92)
 kraft=damp_coat('Noncommercial creased stale carton board','Box',.11)
 regs=mat('Cash stand worn direct donor old alloy','Till')
 glass=mat('Unpowered shaded counter display, black',base=(.044,.054,.045),rough=.47,metal=.12)
 racks=imp('wooden_display_shelves_01.fbx')
 sx=-1.445 if not k else 1.684;sy=.207
 for o in racks:
  local=Matrix.Diagonal((1.06 if not k else 1.23,1.25 if not k else 1.43,1 if not k else .865,1))
  if o.name.endswith('drawer_02'):
   o.data.transform(Matrix.Translation((0,-.067 if not k else -.109,0)))
  if k and not o.name.endswith('drawer_02'):setmt(o,oxid,True)
  else:setmt(o,wood,False)
  o.data.transform(Matrix.Translation((sx,sy,0))@local)
 for q,z in enumerate(x*(.865 if k else 1) for x in (.41389,.79014,1.16508,1.54241)):
  w=1.053 if not k else 1.219
  racks.append(bx('Shelf lip front seated against original display stock',(sx,sy-.220 if not k else sy-.251,z),(w,.067,.055),wood if not k else oxid,.009,2))
  for qx in (-.394,0,.397):
   x=sx+qx
   racks.append(bx('Quiet price rail plate and worn stain shielding',(x,sy-.265 if not k else sy-.293,z+.008),(.113,.013,.028),faded,.003,2))
   if (q+int(qx*100)+k)%3==0 and q<3:
    for j in range(2):
     zc=z+.052+j*.104
     racks.append(bx('Stale inconspicuous product refill carton',(x+(.014 if j else 0),sy+.035-(j*.03),zc),(.155,.157,.103),kraft if q%2 else green,.008,3,ang=.08*(j%2)))
   if q in (0,2):
    for yy in (sy+.124,sy-.133):
     racks.append(drill('Hand-seated shelf-retaining corner screw',(x,yy,z+.033),.007,.008,oxid,s=8))
 for xx in (-.458,.46):
  x=sx+xx
  racks.append(bx('Support base ensures shelf seats on real floor',(x,sy,.088),(.143,.383,.176),oxid if k else matte,.013,3))
  if k:racks.append(bx('Retail industrial replacement vertical channel',(x,sy-.198,.652),(.041,.038,1.198),oxid,.011,3))
 racks.append(bx('Weathered shop shelf identifier standing on existing upper head',(sx,sy-.233,1.335 if k else 1.507),(.381,.046,.098),dirty,.010,3))
 racks.append(label('STOCK 09' if k else 'DRY STOCK',(sx-.154,sy-.258,1.317 if k else 1.489),faded,.044))
 # Functional visual break: one visibly tilted box/crushed carton, but no ground obstruction around retail route.
 racks.append(bx('Relocated crushed packaging shallow split left on shelf',(sx+.355,sy-.073,.3885 if k else .4444),(.266,.126,.061),kraft,.010,3,ang=-.19))
 desk=[];cx=.364 if not k else -.223
 if not k:
  # Input counter donor proportions identified, but broad worktop/front and open staff knee well built with physical panels.
  bases=imp('donor_belt.glb')
  for o in bases:
   if o.name.endswith('_0'):
    o.data.transform(Matrix.Diagonal((.68,1,.86,1)));o.data.transform(Matrix.Translation((cx-.077,.154,0)))
    setmt(o,matte);desk.append(o)
   else:bpy.data.objects.remove(o,do_unlink=True)
  for xx in (-.953,.915):
   desk.append(bx('Grounded outer retail cabinet wall',(cx+xx,.017,.461),(.074,.802,.922),matte,.014,3))
  desk.append(bx('Checkout counter shelf carcass with open rear knee space',(cx,-.382,.461),(1.920,.074,.920),matte,.012,3))
  for z in (.183,.487,.764):
   desk.append(bx('Grounded visual patch panel on retail customer face',(cx,-.430,z),(1.837,.038,.239),matte,.014,3))
  desk.append(bx('Recessed fascia foot rail protection',(cx,-.483,.086),(1.742,.127,.102),oxid,.012,3))
  desk.append(bx('Supported old laminate worktop dark repair edge',(cx,0,.944),(2.045,.883,.085),matte,.023,3))
  desk.append(bx('Dirty gray counter worktop lamination',(cx,0,.986),(2.073,.902,.042),oxid,.014,4))
  desk.append(bx('Open employee knee well accessed from the back',(cx+.718,.04,.466),(.055,.723,.857),oxid,.011,3))
  desk.append(bx('Hinge-side narrow keeper with label seats in counter fascia',(cx,-.458,.714),(.458,.031,.124),dirty,.011,3))
  desk.append(label('COUNTER',(cx-.183,-.477,.698),faded,.067))
  rr=imp('CashRegister_01.fbx')
  for o in rr:
   for slot in o.material_slots:slot.material=glass if 'glass' in slot.name.lower() else regs
   # Three-dimensional original cash drawer remains ajar with its own original internal surfaces.
   o.data.transform(Matrix.Rotation(.70,4,'Z'))
   if 'drawer' in o.name:o.data.transform(Matrix.Translation((.035,-.024,0)))
   o.data.transform(Matrix.Translation((cx+.509,.061,.998)))
   desk.append(o)
  desk.append(bx('Old practical blank loaf guide near register',(cx-.556,.219,1.057),(.288,.188,.087),matte,.012,3))
 else:
  donor=imp('donor_lane.glb')
  for o in donor:
   n=o.name
   setmt(o,glass if n.endswith('_5') else (oxid if n.endswith(('_6','_3')) else green if n.endswith(('_0','_2')) else dirty))
   o.data.transform(Matrix.Translation((cx,0,0)))
   if n.startswith('till-drawer'):o.data.transform(Matrix.Translation((0,-.084,0)))
   desk.append(o)
  # Real belt strip and shallow recessed body; no operating mechanisms or powered indicators.
  for y in (-.257,.257):desk.append(bx('Industrial checkout formed bed belt side wall',(cx-.517,y,.921),(1.337,.067,.034),oxid,.009,3))
  desk.append(bx('Dead belt matte overlay with physical edge returns',(cx-.533,0,.931),(1.398,.465,.027),damp_coat('Tired flexible belt fabric with abrasion','Belt',.12),.012,3))
  for x in (cx-1.178,cx+.098):
   desk.append(drill('End return visible profiled conveyor ridge',(x,0,.927),.031,.463,oxid,(0,1,0),s=22))
  for q in range(9):
   xx=cx-1.215+q*.147
   desk.append(drill('Metal edge original screw attaches belt guard',(xx,-.266,.943),.0055,.006,oxid,s=8))
  desk.append(bx('Supported checkout reach shelf worn edge',(cx+.558,-.400,.900),(.678,.209,.088),oxid,.014,3))
  desk.append(bx('Worn power-off checkout fascia grounded toe trim',(cx-.304,-.367,.145),(1.733,.061,.139),dirty,.012,3))
  desk.append(bx('Blank readable checkout station rail fittings',(cx+.357,-.380,.794),(.473,.048,.090),dirty,.012,3))
  desk.append(label('LANE 02',(cx+.204,-.408,.776),faded,.061))
  desk.append(bx('Side station protective patch not moving from curve',(cx-.701,-.355,.537),(.566,.017,.450),green,.015,3))
  desk.append(bx('One abandoned carton grounded on inactive belt',(cx-.75,-.055,1.056),(.255,.224,.224),kraft,.013,3,ang=-.17))
  for x in (cx-1.063,cx-.613,cx-.128):
   desk.append(bx('Localized belt frame replacement support on customer side',(x,-.313,.879),(.096,.075,.118),oxid,.012,3))
   for z in (.856,.904):
    desk.append(drill('Mounted low counter rail rivet',(x,-.352,z),.008,.010,oxid,(0,-1,0),s=10))
  desk.append(bx('Rear alcove rigid checkstand fin',(cx+.787,.238,.418),(.079,.283,.823),green,.015,3))
  desk.append(bx('Toe kick splice repaired meeting aisle corner',(cx+.642,.242,.079),(.357,.073,.158),oxid,.009,3))
  desk.append(bx('Cardboard top folded tape seam at surface',(cx-.75,-.055,1.166),(.027,.218,.005),faded,.002,2,ang=-.17))
  desk.append(bx('Damaged paper goods label with no markings',(cx-.745,-.170,1.093),(.111,.003,.051),faded,.002,2,ang=-.17))
  desk.append(bx('Local absent scanner plaque fixed to top blank hardware',(cx+.410,-.060,1.006),(.333,.305,.025),glass,.012,3))
 rb=merge_role(racks,'DISPLAY_SHELF_with_retained_drawers')
 db=merge_role(desk,'CHECKOUT_counter_with_inert_till' if not k else 'CHECKOUT_station_with_fixed_belt')
 for o in rb+db:uv_stable(o);clean(o)
 ct=[count(rb),count(db)];assert all(5000<=n<=30000 for n in ct),ct
 bvh=witness(db[0]);witnesses=[]
 for x in ((cx-.63,cx-.39,cx-.19,cx+.055) if not k else (cx-1.08,cx-.79,cx-.44,cx-.16)):
  for y in (-.18,0,.176):
   p=bvh.ray_cast(Vector((x,y,1.65)),Vector((0,0,-1)),.92)[0]
   assert p is not None and .81<p.z<1.22, (k,x,y,p)
   witnesses.append([round(x,5),y,round(p.z,6)])
 name='B_grocery_belt_and_display_shelf' if k else 'A_old_shop_till_and_display_shelf'
 rec.append(dict(id=name,tris=ct,counter_samples=witnesses));print('SHOP',name,ct,'12 actual counter surface samples',flush=True)
 bpy.ops.object.select_all(action='DESELECT')
 for o in rb+db:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',use_mesh_modifiers=True,path_mode='RELATIVE',embed_textures=False,bake_anim=False)
 bx('Review damp masonry only floor',(0,0,-.12),(6,5.9,.238),brick,.009,3)
 bx('Review wall only',(0,1.00,1.40),(6,.290,2.80),brick,.009,3)
 v=set_camera(scene)
 v('preview_'+('B_counterbelt_and_shelves' if k else 'A_till_and_shelves')+'.png',(2.19 if not k else -2.21,-4.33,1.72),(0,0,.786),37)
 if not k:v('preview_A_register_close.png',(cx+.95,-1.67,1.55),(cx+.439,0,1.195),48)
 if k:v('preview_B_belt_detail.png',(cx-1.26,-1.69,1.712),(cx-.354,.01,.955),51)
(out/'manifest.json').write_text(json.dumps(rec,indent=2))