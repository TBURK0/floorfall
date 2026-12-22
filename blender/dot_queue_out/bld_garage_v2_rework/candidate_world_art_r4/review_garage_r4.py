import bpy,shutil,json,math
from pathlib import Path
from mathutils import Vector
src=Path(bpy.data.filepath); dst=src.parent/'review_outputs'
assert src.name=='garage_body_r4.blend' and not dst.exists()
scene=bpy.context.scene; dg=bpy.context.evaluated_depsgraph_get()
objs=[o for o in scene.objects if o.type=='MESH']
tri=0; components={}
for o in objs:
 ob=o.evaluated_get(dg); me=ob.to_mesh();me.calc_loop_triangles();tri+=len(me.loop_triangles);ob.to_mesh_clear()
assert tri<150000,tri
maps={}
for img in bpy.data.images:
 if img.source!='FILE':continue
 p=Path(bpy.path.abspath(img.filepath)); assert p.is_file() and tuple(img.size)==(2048,2048),(p,tuple(img.size))
 maps[img.name]=p
assert len(maps)==9,maps
def hit(x,y,z,dir):
 r=scene.ray_cast(dg,Vector((x,y,z)),Vector((0,0,dir)),distance=12)
 return {'z':round(r[1].z,4),'name':r[4].name} if r[0] else None
pit=[hit(x,y,.18,-1) for x in (13.18,13.55,13.90) for y in (13.5,14.75,15.85,16.56)]
grade=[hit(x,y,.18,-1) for x in (14.58,15.11,22.75) for y in (13.5,14.75,15.85,16.56)]
head=[]
for i in range(22):
 y=13.66+.265*i; z=(i+1)*3.8/22
 for x in (16.22,16.55,16.88):
  h=hit(x,y,z+.04,1)
  head.append({'x':x,'y':y,'rise':z,'upper':h,'gap':round(h['z']-z,3) if h else None})
ramps=[hit(20.45,y,4.09,-1) for y in (1.9,3,8,13,16.92,17.05)]
minimum=min((p['gap'] for p in head if p['gap'] is not None),default=None)
qa={'triangles_evaluated':tri,'pit_down':pit,'grade_down':grade,'stair_up':head,'min_sample_stair_headroom_m':minimum,'ramp_down':ramps,'runtime_collision_verified':False}
dst.mkdir();(dst/'textures').mkdir()
for name,p in maps.items():
 q=dst/'textures'/p.name;shutil.copy2(p,q);bpy.data.images[name].filepath=str(q)
markers=[{'name':o.name,'xyz':list(o.location),'kind':o['kind']} for o in scene.objects if 'kind' in o]
bpy.ops.export_scene.fbx(filepath=str(dst/'garage_body_r4.fbx'),use_selection=False,object_types={'MESH','EMPTY'},path_mode='RELATIVE',axis_forward='-Y',axis_up='Z',add_leaf_bones=False,bake_anim=False)
# Separate review layers; their common origin is preserved.
inside=('Interior','Pit','Office','Lift_','Bench_','Wall_WorkBay','WorkBay_','InspectionPit','Stairwell')
layers={}
for scope in ('shell','interior'):
 bpy.ops.object.select_all(action='DESELECT')
 for o in scene.objects:
  if o.type=='MESH':
   is_inside=o.name.startswith(inside)
   if (scope=='interior' and is_inside) or (scope=='shell' and not is_inside):o.select_set(True)
  elif o.type=='EMPTY' and scope=='interior' and 'kind' in o:o.select_set(True)
 layers[scope]=f'garage_{scope}_r4.fbx'
 bpy.ops.export_scene.fbx(filepath=str(dst/layers[scope]),use_selection=True,object_types={'MESH','EMPTY'},path_mode='RELATIVE',axis_forward='-Y',axis_up='Z',add_leaf_bones=False,bake_anim=False)
(dst/'manifest.json').write_text(json.dumps({'id':'bld_garage_v2_rework','status':'R4 review candidate only','units':'meter','z_up':True,'mesh_count':len(objs),'materials':[str(Path('textures')/p.name) for p in maps.values()],'markers':markers,'qa_asset':'route_probes.json','layers':layers,'source_native':src.name,'triangles_evaluated':tri},indent=2))
(dst/'route_probes.json').write_text(json.dumps(qa,indent=2))
# Artwork-review rig is in memory only and occurs after export.
world=bpy.data.worlds.new('Review world');scene.world=world;world.use_nodes=True
bg=world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.20,.235,.22,1);bg.inputs['Strength'].default_value=.31
def area(n,xyz,target,power,size,col):
 data=bpy.data.lights.new(n,'AREA');data.energy=power;data.shape='DISK';data.size=size;data.color=col
 o=bpy.data.objects.new(n,data);scene.collection.objects.link(o);o.location=xyz;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
area('Review cool exterior',(7,-10,16),(11,6,1),9500,16,(.78,.91,.86))
area('Review high soft',(24,15,18),(5,13,2),11000,19,(.85,.94,.89))
area('Visible bay practical',(7.7,1.2,2.98),(8,3,.1),120,.38,(1,.84,.63))
scene.render.engine='CYCLES';scene.cycles.samples=16;scene.cycles.use_denoising=True
scene.render.resolution_x=960;scene.render.resolution_y=660;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX'
cam=bpy.data.objects.new('ReviewCam',bpy.data.cameras.new('ReviewCam'));scene.collection.objects.link(cam);scene.camera=cam
for n,at,target,lens in [('street',(4.1,-9.3,1.65),(12.1,7,4.20),29),('silhouette',(-10,-19,8),(11,8,5.4),29),('pit_stair',(15.0,11.55,1.67),(15.90,17.65,1.26),22)]:
 cam.location=at;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 scene.render.filepath=str(dst/f'preview_{n}.png');bpy.ops.render.render(write_still=True)
print('QA summary:',tri,'triangles', 'min headroom', minimum,'maps',len(maps))

