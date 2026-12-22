from pathlib import Path
import json,math,random
import bpy,bmesh
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
prior=D.parent/'prop_door_frame_and_broken_door'/'author_door_variants_r5.py'
lib=prior.read_text(encoding='utf-8').split('\nvariants=[',1)[0].replace("out=D/'candidate_r5'","out=D/'stage_r2'").replace(" 'Paint':('mat_peeling_painted_brick','peeling_painted_brick',1.8,.0),\n","").replace(" 'Wood':('mat_rotted_wood_planks','rotted_wood_planks',1.5,.0),\n","")
exec(compile(lib,str(prior),'exec'),globals())
def imported(file):
 old=set(bpy.context.scene.objects)
 if file.suffix=='.fbx':bpy.ops.import_scene.fbx(filepath=str(file),use_manual_orientation=False,global_scale=1)
 else:bpy.ops.import_scene.gltf(filepath=str(file))
 return [o for o in bpy.context.scene.objects if o not in old and o.type=='MESH']
def pbr(name,tag,from_dir):
 m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
 for channel,socket in (('albedo','Base Color'),('normal_gl','Normal'),('roughness','Roughness')):
  if tag=='office':
   p=from_dir/f'desk_{channel}.png'; side=out/p.name
  else:
   p=from_dir/('linen_mattress_albedo.png' if channel=='albedo' else f'cloth_sq_{channel}.png')
   side=out/p.name
  if not side.exists():shutil.copyfile(p,side)
  im=bpy.data.images.load(str(side),check_existing=True)
  im.colorspace_settings.name='sRGB' if channel=='albedo' else 'Non-Color'
  w,h=im.size
  if (w,h)!=(2048,2048):
   im.scale(2048,2048); im.filepath_raw=str(out/f'office_squared_{channel}.png');im.file_format='PNG';im.save()
   im=bpy.data.images.load(im.filepath_raw,check_existing=False); im.colorspace_settings.name='sRGB' if channel=='albedo' else 'Non-Color'
  assert tuple(im.size)==(2048,2048)
  node=nt.nodes.new('ShaderNodeTexImage');node.image=im
  if channel=='normal_gl':
   nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.79
   nt.links.new(node.outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],bs.inputs[socket])
  else: nt.links.new(node.outputs[0],bs.inputs[socket])
 return m
def placed_proxy(o,m,xf,uv=True):
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
 bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
 o.data.transform(xf)
 o.data.materials.clear();o.data.materials.append(m)
 if not uv:paint_uv(o,.6)
 return o
def tree(obs):
 vv=[];ff=[]
 for o in obs:
  m=o.data;n=len(vv);vv.extend(o.matrix_world@v.co for v in m.vertices)
  ff.extend(tuple(n+i for i in p.vertices) for p in m.polygons)
 return BVHTree.FromPolygons(vv,ff)
def clean(o):
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='FIXED',ngon_method='EAR_CLIP')
 junk=[f for f in bm.faces if f.calc_area()<=1e-9]
 if junk:bmesh.ops.delete(bm,geom=junk,context='FACES_ONLY')
 bm.to_mesh(o.data);bm.free();o.data.update()
 me=o.data;uv=me.uv_layers.active
 for f in me.polygons:
  if len(f.loop_indices)!=3:continue
  ls=list(f.loop_indices);a,b,c=[uv.data[i].uv for i in ls]
  if abs((b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x))>1e-11:continue
  vs=[me.vertices[me.loops[i].vertex_index].co for i in ls]
  p,q,r=vs; u=(q-p).normalized();w=(q-p).cross(r-p).normalized().cross(u)
  start=a.copy()
  for li,v in zip(ls,vs):
   k=v-p
   uv.data[li].uv=start+Vector((k.dot(u)*.9,k.dot(w)*.9))
def bar(name,a,b,r,mt):
 a,b=Vector(a),Vector(b);return cyl(name,(a+b)*.5,r,(b-a).length,mt,b-a,12,.001)
def cable(name,path,r,mt):
 cd=bpy.data.curves.new(name,'CURVE');cd.dimensions='3D';cd.resolution_u=8
 cd.bevel_depth=r;cd.bevel_resolution=2
 sp=cd.splines.new('BEZIER');sp.bezier_points.add(len(path)-1)
 for p,q in zip(sp.bezier_points,path):
  p.co=q;p.handle_left_type='AUTO';p.handle_right_type='AUTO'
 o=bpy.data.objects.new(name,cd);bpy.context.scene.collection.objects.link(o);cd.materials.append(mt)
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH')
 paint_uv(o,.5);return o
rows=[]
for variant in (0,1):
 random.seed(384+variant);s=bpy_init()
 deskMat=pbr('Original Poly Haven aged metal office desk paint', 'office',D)
 linen=pbr('Retuned worn swivel chair cloth support','linen',D.parent/'prop_hospital_bed_and_curtain_rail')
 steel=mat('Oxidation on chair bracket and desk cable staple','Steel')
 concrete=mat('Damp background floor','Masonry')
 charcoal=mat('Muted warm charcoal metal and resilient plastic',base=(.051,.058,.053),rough=.79,metal=.11)
 rubber=mat('Opaque casters and broken key faces',base=(.082,.086,.072),rough=.91)
 blackGlass=mat('Dead smoked original monitor pane',base=(.021,.029,.027),rough=.39,metal=.10)
 brass=mat('Dull ivory handset marker',base=(.225,.202,.110),rough=.84)
 d=[];ch=[];mon=[]
 for o in imported(D/'donor_metal_desk.fbx'):
  shift=(0,-.174 if variant and o.name.endswith('_drawer_01') else -.078 if variant and o.name.endswith('_tray_02') else 0,0)
  d.append(placed_proxy(o,deskMat,Matrix.Translation(shift),uv=True))
 podium=tree(d)
 pedX=(.06 if not variant else -.263); pedY=.188
 top=podium.ray_cast(Vector((pedX,pedY,1.13)),Vector((0,0,-1)),.65)[0];assert top is not None
 tx=Matrix.Translation((pedX,pedY,top.z))@Matrix.Rotation(math.radians(-3 if variant==0 else 9),4,'Z')
 smap={'dark':charcoal,'glass':blackGlass,'metal':steel,'accent':brass}
 for o in imported(D/'donor_monitor.glb'):
  m=smap[o.data.materials[0].name.split('.')[0]]
  mon.append(placed_proxy(o,m,tx,uv=False))
 # Position the desk worker's chair toward the monitor while clear of pulled drawer and fixture.
 cx=.122 if variant==0 else -.392
 cy=-.885 if variant==0 else -.955
 t=Matrix.Translation((cx,cy,0))@Matrix.Rotation(math.radians(175 if variant==0 else 196),4,'Z')
 matmap={'metal':steel,'dark':charcoal,'soft':linen,'accent':rubber}
 for o in imported(D/('donor_chair_mesh.glb' if not variant else 'donor_chair_pad.glb')):
  ch.append(placed_proxy(o,matmap[o.data.materials[0].name.split('.')[0]],t,uv=False))
 # A lightly weathered terminal keyboard physically touching the tabletop.
 board_x=pedX+.033;board_y=-.151
 kb=dimbox('Disconnected keyboard chassis on actual desk top',(board_x,board_y,top.z+.010),(.444,.154,.019),charcoal,.006,3)
 mon.append(kb)
 for i in range(3):
  count=(13 if i!=2 else 12)
  for j in range(count):
   xx=board_x-.189+j*.030+(i==2)*.009;yy=board_y+(i-1)*.027
   if variant and j==3 and i==1:continue
   mon.append(dimbox('Individual slightly scuffed key cap',(xx,yy,top.z+.022),(.023,.021,.013),rubber,.0029,2))
 mon.append(dimbox('Dusty keyboard space bar',(board_x-.018,board_y-.065,top.z+.023),(.193,.018,.016),rubber,.003,2))
 # Back cable is actually seated behind monitor column and only then slips around a rear radius, away from visitor side.
 endA=tx@Vector((0,.031,.211))
 mon.append(cable('Dead terminal cord with physically supported bend',[endA,(pedX+.03,.307,top.z+.071),(pedX+.068,.426,top.z+.019),(pedX+.047,.485,top.z-.031),(pedX+.141,.497,.48)],.0059,charcoal))
 d.append(dimbox('Anchored rubber rear cable clip',(pedX+.066,.439,top.z+.010),(.044,.072,.020),rubber,.005,3))
 p=pedX+.31
 deskHit=podium.ray_cast(Vector((p,-.12,1.14)),Vector((0,0,-1)),.55)[0]
 assert deskHit is not None
 mon.append(dimbox('Scuffed small recovered terminal note module',(p,-.12,deskHit.z+.009),(.150,.113,.020),charcoal,.007,3,math.radians(21)))
 for y in (-.13,-.106):
  mon.append(dimbox('Aged recessed paper weight label',(p+.014,y,deskHit.z+.022),(.075,.012,.007),brass,.002,2,math.radians(21)))
 if variant:
  # Nonemissive cracked screen region is a relief mark drawn inside the screen, brief and fine.
  aa=tx@Vector((.122,-.01632,.252))
  for ex,ez in ((.182,.287),(.151,.215),(.103,.292)):
   bb=tx@Vector((ex,-.0163,ez))
   mid=(aa+bb)*.5+Vector((-.006,0,.004))
   mon.append(bar('Faint localized etched monitor damage lower corner',aa,mid,.00088,brass))
   mon.append(bar('Faint localized etched monitor damage secondary',mid,bb,.00071,charcoal))
 obs=merge_role(d,'DESK_original_drawers_and_trim')+merge_role(ch,'CHAIR_original_castors_and_back')+merge_role(mon,'MONITOR_terminal_input_and_cable')
 for o in obs:uv_stable(o); clean(o)
 bpy.context.view_layer.update()
 dent=tree([o for o in obs if o.name.startswith('DESK')]); mt=tree([o for o in obs if o.name.startswith('MONITOR')])
 got=[]
 for q in (pedX-.035,pedX,pedX+.035):
  support=dent.ray_cast(Vector((q,pedY,1.2)),Vector((0,0,-1)),.65)[0]
  foot=mt.ray_cast(Vector((q,pedY,.801)),Vector((0,0,-1)),.035)[0]
  assert support is not None and foot is not None,(support,foot)
  got.append(round(foot.z-support.z,4))
 assert max(got)<.018,got
 cf=next(o for o in obs if o.name.startswith('CHAIR'))
 low=min((cf.matrix_world@v.co).z for v in cf.data.vertices)
 assert abs(low)<.016,low
 t=triangle_count(obs); assert 5000<=t<=30000,t
 tag=('A_records_station_mesh_chair','B_abandoned_services_pad_chair')[variant]
 rec=dict(variant=tag,triangles=t,monitor_foot_contact_deltas_m=got,chair_floor_z=round(low,5),front_drawer_out_m=.174 if variant else 0,bounds_m=[[round(f((o.matrix_world@v.co)[j] for o in obs for v in o.data.vertices),4) for j in range(3)] for f in (min,max)])
 rows.append(rec);print('OFFICE_QA',json.dumps(rec),flush=True)
 bpy.ops.object.select_all(action='DESELECT')
 for o in obs:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(tag+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',use_mesh_modifiers=True,path_mode='RELATIVE',embed_textures=False,bake_anim=False)
 dimbox('Preview office floor only',(0,0,-.125),(5.6,5.25,.25),concrete,.014,3)
 dimbox('Preview office wall only',(0,1.20,1.15),(4.93,.25,2.3),concrete,.016,3)
 view=set_camera(s)
 view('preview_'+('A_records_station' if variant==0 else 'B_office_services')+'.png',(2.25 if variant==0 else -2.29,-3.06,1.84),(0,-.255,.64),40)
 if variant:view('preview_B_monitor_detail.png',(.72,-1.19,1.51),(-.18,.048,1.01),42)
with (out/'manifest.json').open('w',encoding='utf-8') as f:json.dump(rows,f,indent=2)