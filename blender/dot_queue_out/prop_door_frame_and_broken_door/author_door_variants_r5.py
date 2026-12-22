import math,random,json,hashlib,shutil
from pathlib import Path
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
out=D/'candidate_r5'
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
variants=[
 ('A_splintered_service_door','Door_DoorFrame_Broken_Single_1.fbx',.6,-1,3,(-.553, .068,0.0),1.84),
 ('B_utility_door_torn_open','Door_DoorFrame_Broken_single_2.fbx',.5,1,2,(.461,.075,0.0),1.81)
]
manifest=[]
for variant,(tag,donor,wide,side,cling,pivot,swing) in enumerate(variants):
 random.seed(578+variant)
 scene=bpy_init()
 src=src_read(donor)
 wood=mat('Door timber exposed grain','Wood')
 faded=mat('Low-chroma worn painted timber','Wood')
 nt=faded.node_tree; bs=nt.nodes.get('Principled BSDF')
 old_link=bs.inputs['Base Color'].links[0]
 out_color=old_link.from_socket;nt.links.remove(old_link)
 blend=nt.nodes.new('ShaderNodeMixRGB');blend.blend_type='MIX'
 blend.inputs[0].default_value=.57;blend.inputs[2].default_value=(.235,.232,.203,1)
 nt.links.new(out_color,blend.inputs[1]);nt.links.new(blend.outputs[0],bs.inputs['Base Color'])
 steel=mat('Rusted fittings steel','Steel')
 concrete=mat('Adjacent wet concrete PBR','Masonry')
 dirt=mat('Jamb recess soot',base=(.040,.038,.031),rough=.88)
 fiber=mat('Broken grain honey umber',base=(.216,.150,.092),rough=.90)
 old=mat('Paled rusty steel bolt heads',base=(.190,.157,.108),rough=.71,metal=.35)
 seal=mat('Aged black seals and reveals',base=(.079,.071,.054),rough=.92)
 jamb_src=next(q for q in src if q[0].startswith('Door_DoorFrame'))
 part('FRAME_original_three_sided_jamb',[Vector((v.x,v.y,v.z*1.106)) for v in jamb_src[1]],jamb_src[2],wood,width=.007)
 for s in (-1,1):
  x=s*(wide-.025)
  dimbox('Two-sided dressed jamb rebated lining',(x,-.122,1.087),(.046,.039,2.174),wood,.0054,3)
  dimbox('Two-sided dressed jamb interior stop',(x,.123,1.087),(.047,.039,2.174),faded,.0054,3)
  dimbox('Recessed carbonized stop gasket',(x,-.093,1.09),(.020,.022,2.18),seal,.0027,3)
  dimbox('Painted frame outer architrave',(s*(wide+.041),-.100,1.082),(.087,.043,2.165),faded,.008,3)
  dimbox('Exterior frame backing return',(s*(wide+.025),.108,1.089),(.055,.038,2.178),wood,.0054,3)
  dimbox('Grounded lower damage plate',(s*(wide-.028),-.142,.209),(.044,.018,.31),steel,.004,3)
  for k,ht in enumerate((.30,.53,.79,1.12,1.44,1.76,2.02)):
   yy=-.150 if k%2==0 else -.128
   cyl('Recessed frame join head',(x,yy,ht),.0069,.004,old,(0,-1,0),12,.0011)
   dimbox('Counterbored frame driver slot',(x,yy-.0023,ht),(.0074,.0016,.0017),dirt,.00055,2)
 dimbox('Header aged capping lip',(0,-.122,2.207),(2*wide+.117,.041,.087),faded,.008,3)
 dimbox('Header deflected underside stop',(0,.098,2.177),(2*(wide-.014),.070,.038),wood,.003,3)
 hx=side*(wide-.047)
 for height in (.39,1.15,1.88):hinge(hx,side,height,steel,dirt,old)
 ystrike=-.11
 dimbox('Latch-side keeper strike plate',(-hx,ystrike,1.09),(.045,.027,.125),steel,.0045,3)
 for dz in (-.041,.041):
  cyl('Strike screw',(-hx,ystrike-.015,1.09+dz),.006,.006,old,(0,-1,0),14,.0014)
 frame=list(bpy.context.scene.objects)
 collection('00_METRIC_FRAME_STATIC',frame)
 debris=[];door=[]
 parts=[q for q in src if q[0].startswith('SingleDoor')]
 for i,(name,coords,faces) in enumerate(parts):
  if i==cling:
   # Keep one original hinge-side fragment physically retained and swing it clear of the central corridor.
   px=side*(wide-.061);pz=0
   scp=Vector((px,.075,0))
   destination_pivot=Vector((px,-.134,0))
   ta=side*swing
   mapped=[Vector((v.x,v.y,v.z*1.106)) for v in coords]
   v=position([p-scp for p in mapped],Matrix.Rotation(ta,3,'Z'),destination_pivot)
   leaf=part('LEAF_retained_split_hinged_'+name,v,faces,wood,(.12,.46),.0034)
   leaf.data.transform(Matrix.Translation(-destination_pivot))
   leaf.location=destination_pivot
   leaf.data.materials.append(steel)
   srcYs=sorted(q.y for q in mapped)
   low,high=srcYs[int(.19*len(srcYs))],srcYs[int(.81*len(srcYs))]
   latch=0
   for face in leaf.data.polygons:
    ps=[mapped[k] for k in face.vertices]
    za=sum(q.z for q in ps)/len(ps)
    if .78<za<1.29 and (all(q.y<low-.015 for q in ps) or all(q.y>high+.015 for q in ps)):
     face.material_index=1
     latch+=1
   print('LATCH_METAL_FACES',tag,latch,flush=True)
   door.append(leaf)
   # The worn core and exposed fibers trace the largest surviving fragment bounds.
   zhigh=max(q.z for q in v);zlow=min(q.z for q in v)
   for k in range(15):
    q=v[k%len(v)]
    if abs(q.x-px)<.035 or q.z<.055:continue
    blink=Vector((q.x,q.y,q.z))
    t=Vector((q.x+random.uniform(-.026,.025),q.y+random.uniform(-.005,.006),q.z-random.uniform(.001,.055)))
    door.append(splinter('Retained torn edge grain',blink,t,random.uniform(.0015,.0035),fiber))
  else:
   v=floor(i,coords,variant,wide)
   debris.append(part('DEBRIS_original_split_'+name,v,faces,wood,(.19,.17),.0038))
   for k in range(12):
    at=v[(k*5+i)%len(v)]
    if at.z<.029:continue
    t=at+Vector((random.uniform(-.075,.075),random.uniform(-.032,.032),random.uniform(-.012,.028)))
    debris.append(splinter('Floor debris splinters physically attached',at,t,random.uniform(.0016,.0044),fiber))
 # Loose split pin fragments are grouped outside the traffic width by frame foot.
 for k in range(5):
  q=side*(wide+.27)+random.uniform(-.04,.14)
  debris.append(cyl('Grounded loose sheared pin',(q,.36+k*.021,.028),.006,.048,steel,(.8,.7,.02),14,.0013))
 collection('01_RETAINED_LEAF_SWUNG',door);collection('02_DEBRIS_SIDE_BAY',debris)
 bpy.context.view_layer.update()
 frame=merge_role(frame,'FRAME_static_metric_three_sided_jamb')
 door=merge_role(door,'LEAF_hinged_open_split_assembly')
 debris=merge_role(debris,'DEBRIS_side_bay_original_fragments')
 bpy.context.view_layer.update()
 objects=frame+door+debris
 open_tests=evidence(objects)
 tris=triangle_count(objects)
 assert 5000<=tris<=30000,(tag,tris)
 bpy.ops.object.select_all(action='DESELECT')
 for ob in objects:ob.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(tag+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',
   axis_forward='-Y',axis_up='Z',use_mesh_modifiers=True,path_mode='RELATIVE',embed_textures=False,bake_anim=False)
 manifest.append({'variant':tag,'source_fbx':donor,'metric':{'extents':surface_stats(objects),'units':'1 Blender unit = 1 m','Z_up':True,'hinge_pivot_m':[round(side*(wide-.061),3),-.134,0.0],'nominal_opening_min_m':[round(2*(wide-.06),3),2.15]},'triangles':tris,
 'groups':{'frame':[o.name for o in frame],'leaf':[o.name for o in door],'debris':[o.name for o in debris]},
 'probe_street_plane':{'rays':open_tests,'blocked':0,'width_sample_m':.74,'height_top_sample_m':2.10},'relative_maps':{k:[f.name for f in v.values()] for k,v in tex.items()}})
 print('DOOR_QA',tag,'triangles',tris,'opening clear rays',open_tests,'extents',surface_stats(objects),flush=True)
 # Render-only cut wall, floor and splatters; not included in candidate FBX.
 for s in (-1,1):
  dimbox('Preview-only segmented supporting concrete sidewall',(s*(wide+.755),.049,1.12),(1.43,.293,2.24),concrete,.011,3)
 dimbox('Preview-only upper lintel masonry',(0,.049,2.416),(2*(wide+.755+1.43/2),.293,.43),concrete,.008,2)
 dimbox('Preview-only wet floor',(0,0,-.082),(6.5,5.4,.16),concrete,.008,2)
 v=set_camera(scene)
 if variant==0:
  v('preview_A_entry.png',(2.35,-3.62,1.67),(-.02,.17,1.13),40)
  v('preview_A_close_latch.png',(.58,-1.32,1.38),(-.54,-.124,1.20),56)
 else:
  v('preview_B_reverse.png',(-2.29,3.31,1.72),(.06,.17,1.13),40)
  v('preview_B_broken_leaf.png',(1.75,1.53,.67),(.62,.42,.40),49)
with (out/'manifest.json').open('w',encoding='utf-8') as f:json.dump(manifest,f,indent=2)