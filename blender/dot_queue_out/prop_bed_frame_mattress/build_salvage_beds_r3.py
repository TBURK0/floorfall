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
base=D.parent/'prop_hospital_bed_and_curtain_rail'
tex['Linen']={}
matspec['Linen']=('', '', .5, 0)
for c,s in {'albedo':'linen_mattress_albedo','normal_gl':'cloth_sq_normal_gl','roughness':'cloth_sq_roughness'}.items():
 p=out/('linen_'+c+'.png');shutil.copyfile(base/(s+'.png'),p);tex['Linen'][c]=p
def imported(name):
 old=set(bpy.data.objects)
 p=D/name
 if p.suffix=='.fbx':bpy.ops.import_scene.fbx(filepath=str(p))
 else:bpy.ops.import_scene.gltf(filepath=str(p))
 obs=sorted((o for o in set(bpy.data.objects)-old if o.type=='MESH'),key=lambda o:o.name)
 for o in obs:
  o.data.transform(o.matrix_world);o.matrix_world=Matrix.Identity(4)
 return obs
def setmat(o,mt,project=False):
 o.data.materials.clear();o.data.materials.append(mt)
 if project or not o.data.uv_layers:paint_uv(o,.53)
def table(obs):
 v=[];f=[]
 for o in obs:
  offset=len(v); me=o.data;me.calc_loop_triangles()
  v.extend(o.matrix_world@p.co for p in me.vertices)
  f.extend(tuple(offset+j for j in p.vertices) for p in me.loop_triangles)
 return BVHTree.FromPolygons(v,f,all_triangles=True)
def reground(o):
 m=min(v.co.z for v in o.data.vertices)
 for v in o.data.vertices:v.co.z-=m
def stroke(name,a,b,r,mt):
 a,b=Vector(a),Vector(b);o=cyl(name,(a+b)*.5,r,(b-a).length,mt,b-a,n=7,be=0);paint_uv(o,.25);return o
qa=[]
for k in range(2):
 scene=bpy_init()
 wood=mat('Damp ruptured timber, darkened grain','Wood')
 linen=mat('Old oatmeal mattress with moisture staining','Linen')
 steel=mat('Worn bed supports and fasteners','Steel')
 piping=mat('Double fabric edge piping',base=(.131,.115,.071),rough=.94)
 dark=mat('Bare damp cloth edges',base=(.184,.161,.105),rough=.93)
 backdrop=mat('Preview weathered backdrop ONLY','Masonry')
 frame=[]; soft=[]
 if not k:
  frame=imported('donor_old_bed_frame.fbx');o=frame[0];reground(o);setmat(o,steel,True)
  bpy.context.view_layer.objects.active=o
  d=o.modifiers.new('Preserve scanned silhouette within hero envelope','DECIMATE');d.ratio=.35;bpy.ops.object.modifier_apply(modifier=d.name)
  bed=imported('donor_bunk_linen.glb')
  soft=[bed[0],bed[1],bed[2]]
  bpy.data.objects.remove(bed[3],do_unlink=True)
  x0=.00; y0=.008; xw=.38; ymin=-.91; ymax=.90
  for o in soft:
   for v in o.data.vertices:v.co.x*=.96;v.co.y*=.96
 else:
  bed=imported('donor_single.glb')
  frame=bed[:2];soft=bed[2:]
  for i,o in enumerate(frame):setmat(o,wood,True)
  x0=.00;y0=.110;xw=.415;ymin=-.58;ymax=.85
  for i,o in enumerate(soft):
   for v in o.data.vertices:
    v.co.x*=.977;v.co.y=v.co.y*.79+y0
  panel=frame[0]
  bm=bmesh.new();bm.from_mesh(panel.data)
  kill=[v for v in bm.verts if .4745<v.co.z<.5153 and abs(v.co.y)<.922 and abs(v.co.x)<.441]
  bmesh.ops.delete(bm,geom=kill,context='VERTS')
  bm.to_mesh(panel.data);bm.free()
  bpy.data.objects.remove(frame.pop(1),do_unlink=True)
  for x in (-.414,.414):
   frame.append(dimbox('Fastened timber ledger under the slat ends',(x,0,.460),(.045,1.80,.045),wood,.006,3))
   for y in (-.79,-.56,-.26,.04,.36,.65,.83):
    o=cyl('Oxidized ledger fixing screw head',(x+(.021 if x>0 else -.021),y,.456),.0045,.004,steel,(1,0,0),n=8,be=.0003)
    paint_uv(o,.31);frame.append(o)
 # Seat the mattress on the donor's measured center support or visibly add seats tied across its rails.
 tab=table(frame)
 hits=[tab.ray_cast(Vector((x,y,.95)),Vector((0,0,-1)),.75)[0] for x in ((-.38,.40) if not k else (-.21,0,.21)) for y in (-.4,0,.4)]
 present=sorted(p.z for p in hits if p is not None and .22<p.z<.71)
 assert present or k,(k,hits)
 top=(present[len(present)//2]+.031) if not k else .51799
 zmin=min(v.co.z for v in soft[0].data.vertices)
 for i,o in enumerate(soft):
  for v in o.data.vertices:v.co.z+=top-zmin
  if k and i==1:
   for v in o.data.vertices:v.co.z-=.038;v.co.y-=.045
  setmat(o,linen,True)
 if k:
  for n,y in enumerate((-.76,-.685,-.60,-.40,-.18,.04,.26,.48,.70)):
   if n==0:
    frame.append(dimbox('Failed original bed slat, left timber piece',(-.225,y,top-.013),(.38,.045,.022),wood,.005,2,ang=.055))
    frame.append(dimbox('Failed original bed slat, hanging right fragment',(.268,y-.024,top-.016),(.28,.044,.022),wood,.005,2,ang=-.12))
    for j in range(13):
     frame.append(splinter('Wood longitudinal fracture at lowered exposed slat',(-.044,y+((j-6)*.003),top-.008),(.005+random.random()*.075,y+((j-6)*.003),top-.009-random.random()*.013),.0014,wood))
   else:frame.append(dimbox('Damp visible replacement slat bridging side seats',(0,y,top-.018),(.874,.045,.038),wood,.005,2))
 else:
  for y in (-.74,-.38,-.22,.04,.30,.56,.80):
   frame.append(dimbox('Settled replacement cross support within salvaged iron frame',(0,y,top-.018),(.814,.048,.034),wood,.005,2))
 # Rounded edge seam and sparse salvage re-stitching hug measured geometry instead of floating on the mattress.
 m=soft[0];mi=min(v.co.x for v in m.data.vertices); ma=max(v.co.x for v in m.data.vertices);lo=min(v.co.y for v in m.data.vertices);hi=max(v.co.y for v in m.data.vertices)
 cs=[(mi+.025,lo+.004),(ma-.025,lo+.004),(ma-.005,lo+.024),(ma-.005,hi-.024),(ma-.025,hi-.005),(mi+.025,hi-.005),(mi+.005,hi-.024),(mi+.005,lo+.024)]
 h=top+(.067 if not k else .11)
 for i,(a,b) in enumerate(zip(cs,cs[1:]+cs[:1])):
  soft.append(stroke('Muted physical side piping',(*a,h),(*b,h),.0032,piping))
 surf=table([m]);random.seed(782+k)
 for side in (-1,1):
  for j in range(34):
   y=lo+.10+j*(hi-lo-.2)/34;x=side*(max(abs(mi),ma)-.029)
   p=surf.ray_cast(Vector((x,y,top+.55)),Vector((0,0,-1)),.68)[0]
   if p is None:continue
   length=.006+random.random()*.005
   soft.append(stroke('Scattered fabric repair stitches sewn into cover',(x,y,p.z-.0005),(x+side*.006,y+length,p.z+.001),.00062,piping))
 # Periodic dark inset mattress tabs tether the cover to the edge.
 for j in range(8):
  y=lo+.16+j*(hi-lo-.30)/8
  x=(mi-.001 if j%2 else ma+.001)
  soft.append(dimbox('Sun-worn mattress edge fastening tab',(x,y,h-.018),(.011,.038,.025),dark,.003,2))
 obs=merge_role(frame,'BED_FRAME_salvaged_wood' if k else 'BED_FRAME_corroded_salvage_iron')+merge_role(soft,'MATTRESS_and_LINEN_connected_cover')
 for o in obs:uv_stable(o);clean(o)
 cnt=[triangle_count([o]) for o in obs]
 assert 5000<=sum(cnt)<=30000,cnt
 tag='B_room_timber_bed_failed_slat' if k else 'A_salvage_iron_bed_mattress'
 # Record actual support intersections at selected points for separate fresh reimport.
 scan=table(obs[:1]);mdl=table(obs[1:])
 probes=[]
 for x in (-.15,0,.15):
  for y in ((-.38,.04,.56) if not k else (-.40,.04,.48)):
   fc=scan.ray_cast(Vector((x,y,top+.50)),Vector((0,0,-1)),.8)[0]
   mc=mdl.ray_cast(Vector((x,y,top-.16)),Vector((0,0,1)),.5)[0]
   if fc is not None and mc is not None:probes.append([x,y,round(mc.z-fc.z,4)])
 assert len(probes)>=6,probes
 qa.append(dict(file=tag, triangles=cnt, mattress_bottom=round(top,5), seat_rays=probes))
 print('BED',qa[-1],flush=True)
 bpy.ops.object.select_all(action='DESELECT')
 for o in obs:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(tag+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',use_mesh_modifiers=True,path_mode='RELATIVE',embed_textures=False,bake_anim=False)
 dimbox('Backdrop floor only',(0,0,-.13),(6,5,.26),backdrop,.01,2)
 dimbox('Backdrop wall only',(0,1.5,1.38),(5,.24,2.76),backdrop,.01,2)
 v=set_camera(scene)
 v('preview_'+('B_timber_room' if k else 'A_iron_room')+'.png',(1.98 if not k else -1.98,-2.37,1.72),(0,0,.56),38)
 if k:v('preview_B_slat_and_mattress_detail.png',(-.87,-1.37,1.02),(0,-.63,.49),48)
(out/'manifest.json').write_text(json.dumps(qa,indent=2))
