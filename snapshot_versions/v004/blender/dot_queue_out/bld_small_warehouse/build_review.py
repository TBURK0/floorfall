import bpy, math, json, shutil, random
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
B=P.parent/'candidate_world_art'/'build_warehouse.py'
S=B.read_text()
# Explicitly omit the optional foreign bundled FBX import; fixture geometry built here.
a,b=S.index("D=R/'prop_ceiling"),S.index('for x,y in ((16.93')
G={'__file__':str(B)};exec(compile(S[:a]+S[b:],str(B),'exec'),G)
block,rod,marker,material=[G[k] for k in ('block','rod','marker','material')]
con,met,pan,dark,pale=[G[k] for k in ('con','met','pan','dark','pale')]
sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1
rng=random.Random(677)
moss=material('Desaturated rooted sleeve and foliage',(.075,.102,.045))
rem=material('Localized bare concrete scab',(.18,.19,.151))
for o in bpy.data.objects:
 if o.name.startswith('CagedFixture_PaleYellowEmitter'):o.name=o.name.replace('CagedFixture_PaleYellowEmitter','Lantern_ServiceBulb')
# Build one lower irregular dock portal / crane frame, tied into facade supports.
for x in (10.6,21.0):
 block('Shell_CantileverRelease_PierSeat',(x,2.20,3.30),(.42,.61,.39),con)
 rod('Shell_ServiceCanopy_Knee',(x,1.98,3.36),(x,.92,4.14),.069,met)
block('Shell_ServiceCanopy_Header',(15.8,.86,4.18),(10.8,.21,.25),met)
for i in range(15):
 x=10.7+i*.73
 length=1.25 if i not in (2,3,11) else .82
 block('Shell_SalvagedCanopyOverlappingFold',(x,2.18-length*.5,4.29),(.76,length,.071),pan if i%4 else met,.012).rotation_euler.x=.049
for x,z in ((10.78,4.87),(20.6,4.87)):
 block('Shell_CanopyBeamPocket',(x,2.10,z),(.42,.57,.63),con)
 rod('Shell_CanopyUpperTie',(x,2.04,z),(x,.89,4.18),.035,met)
# A backed vertical loading band and recovered cable routes. No reference letters/raw maps.
for x in (4.1,6.1,39.5):
 for i in range(6):block('Shell_PatchShutterBackingFin',(x,2.06,5.26+i*.17),(.94,.19,.065),met,.008)
for x in (8.6,18.42,35.13,45.45):
 for i in range(3):
  xx=x+i*.103; p0=(xx,1.92,6.19);p1=(xx,1.92,3.87);p2=(xx+.44,1.92,3.38)
  rod('Shell_ConduitVertical',p0,p1,.023,met)
  rod('Shell_ConduitReturn',p1,p2,.023,met)
  for z in (4.32,5.56):block('Shell_ConduitSaddle',(xx,2.008,z),(.085,.183,.056),met,.008)
for x in (7.2,21.5,42.9):
 for j in range(3):
  pts=[(x+j*.16,1.99,7.18)]
  for i in range(8):pts.append((pts[-1][0]+rng.uniform(-.12,.10),1.91-rng.uniform(0,.090),pts[-1][2]-rng.uniform(.2,.43)))
  for a,b in zip(pts,pts[1:]):rod('Shell_RootedDrainVine',a,b,.015,moss)
  for k,(px,py,pz) in enumerate(pts[1:]):
   leaf=block('Shell_VineLeafExploded',(px+rng.uniform(-.09,.09),py-.045,pz),(.12,.017,.067),moss,.009)
   leaf.rotation_euler.y=(-1 if k%2 else 1)*.63
# Dispatch room enclosed under existing upper service deck; real narrow door at front.
for x in (31.58,36.35):block('Dispatch_Partition',(x,17.00,1.74),(.22,4.10,3.48),pan)
block('Dispatch_Back',(33.96,19.05,1.74),(4.78,.19,3.48),con)
for lo,hi in ((31.55,33.02),(34.26,36.39)):block('Dispatch_Front',( (lo+hi)*.5,15.0,1.74),(hi-lo,.21,3.48),pan)
block('Dispatch_Lintel',(33.64,15.00,2.865),(1.24,.21,1.23),con)
for x in (33.05,34.23):block('Dispatch_Jamb',(x,14.98,1.12),(.07,.245,2.24),met)
marker('Dispatch_Door',(33.64,15,0),'door')
block('Dispatch_WorkSurface',(34.99,18.30,.94),(1.93,.74,.113),met)
for x in (34.12,35.81):block('Dispatch_WorkLeg',(x,18.3,.45),(.096,.62,.90),met)
block('Dispatch_DeadTerminal',(35.43,18.42,1.21),(.46,.31,.39),dark,.035)
block('Dispatch_RepairBackplate',(32.01,17.78,1.23),(.18,1.12,.96),met)
marker('Dispatch_Slot',(34.21,18.29,1.08),'chest-slot')
# Usable mixed loading / sorting functions, rack bases and an unmistakable pallet aperture.
for x in (7.1,11.94,22.9,29.56,37.4,41.3):
 for y,z in ((7.32,1.34),(11.28,2.22)):
  for k in range(4):
   xx=x+(k-1.5)*.49
   block('Rack_PalletDeckStrip',(xx,y+.44,z),(.39,.91,.075),pan if k%3 else met)
 for side in (-1,1):
  for y in (7.32,11.28):block('Rack_FootPlate',(x+side*.94,y,.022),(.27,.28,.043),met)
for x,y in ((9.87,4.13),(22.61,5.52),(25.74,8.74)):
 for t in (-.40,0,.40):block('FreightPallet_Bearer',(x+t,y,.07),(.11,.96,.14),met)
 for t in range(6):block('FreightPallet_Deck',(x,y+(t-2.5)*.158,.171),(1.04,.130,.061),pan)
# Actual roof deck route floor and roof safety side; stair came from original geometry.
for x in (19.7,24.9,28.1,41.2):
 block('ServiceDeck_SalvageRibbedCabinet',(x,21.31,4.58),(1.55,.65,1.36),pan)
 for jj in range(5):block('ServiceDeck_CabinetSlot',(x,20.968,4.23+jj*.12),(1.24,.06,.028),met,.006)
# Use honest structural clerestory and supported underdeck practical pools.
for o in list(sc.objects):
 if o.name.startswith(('CagedFixture_MutedHousing','Lantern_ServiceBulb','Fixture_Marker_PaleYellow')):
  if 8.0<o.location.y<11.0:
   o.location.x=15.94; o.location.y=13.84;o.location.z+=.045
for x in (15.67,16.20):
 block('UnderDeck_PracticalDualAnchor',(x,13.84,3.607),(.085,.14,.070),met,.009)
 block('UnderDeck_PracticalHanger',(x,13.84,3.55),(.055,.063,.121),met,.008)
for x in (16.67,17.20):
 block('UnderDeck_PracticalDualAnchor',(x,20.17,3.604),(.090,.15,.076),met,.009)
 block('UnderDeck_PracticalHanger',(x,20.17,3.54),(.055,.064,.137),met,.008)
for o in list(sc.objects):
 if o.name.startswith('NorthWall_OffsetReturn'):
  o.location.z=2.62
  o.scale.z=5.24/7.14
# Retained north structural wall heads, joined vertical strips and actual window intervals.
block('Shell_ClerestoryBackingLintel',(24,21.94,6.99),(44.3,.35,.32),con)
for lo,hi in ((1.8,10.2),(12.95,15.9),(18.1,22.15),(24.4,26.15),(28.65,33.3),(36.3,46)):
 block('Shell_ClerestorySolidPier',((lo+hi)*.5,21.94,6.02),(hi-lo,.30,1.60),con)
# Actual standalone tall jamb continuing the rear exit up to roof, no plugged ground portal.
block('Shell_EgressUpperSeatedPanel',(17,21.94,5.95),(2.20,.30,1.71),con)
for lo,hi in ((10.20,12.95),(22.15,24.40),(26.15,28.65),(33.30,36.30)):
 block('Shell_ClerestoryWindowSill',((lo+hi)*.5,21.94,5.44),(hi-lo,.335,.39),con)
 for x in (lo+.068,(lo+hi)*.5,hi-.068):block('Shell_ClerestoryMullion',(x,21.89,6.25),(.053,.11,1.20),met,.006)
for x in (23.72,28.35):
 for y in (4.9,8.9):
  block('Shell_BreachCricketPost',(x,y,8.34),(.13,.14,.90),met)
  # posts bear against added edge purlins, not roof weather skin.
  rod('Shell_BreachSeatDiagonal',(x,y,8.04),(x+(.85 if x<25 else -.85),y,7.16),.042,met)
 rod('Shell_BreachEdgePurlin',(x,4.7,7.90),(x,9.2,7.90),.091,met)
 rod('Shell_BreachSupportedRaisedEdge',(x,4.7,8.75),(x,9.2,8.75),.079,met)
block('Shell_BreachResheetedWeatherHood',(26.04,6.31,8.77),(4.88,2.98,.105),pan,.012).rotation_euler.x=.061
# Nonemissive salvage bay identifier; separate supported blade, invented riveted glyph.
block('Shell_BladeBracketArm',(18.42,1.32,4.84),(.11,1.21,.11),met)
block('Shell_BladePanel',(18.42,.89,4.75),(.095,.77,.60),pan)
for y,z,sz in ((.79,4.86,.27),(1.02,4.71,.24)):
 block('Shell_BladeMarkStem',(18.364,y,z),(.016,.026,sz),rem,.003)
 block('Shell_BladeMarkBend',(18.364,y+.052,z+.017),(.016,.128,.027),rem,.003).rotation_euler.x=.32

# Package local actual 2K material images without outside deps.
images=[]
for im in bpy.data.images:
 if im.source!='FILE':continue
 src=Path(bpy.path.abspath(im.filepath)); assert list(im.size)==[2048,2048],(str(src),list(im.size))
 if src!=P/src.name:shutil.copyfile(src,P/src.name)
 im.filepath=str(P/src.name)
 images.append({'name':src.name,'size':list(im.size),'colorspace':im.colorspace_settings.name})
shell=('Shell_','WetFactory','PrecastColumn','TallParty','Dock_','DockRecess','DeadRoller','Upper_','ConcreteUpper','NorthWall','Service_Door','LongSpan','Truss_','TornRoof','PatchedStanding','StackedRoof','ServiceVent','DeadRoofVent')
owners={};markers=[]
meshes=[o for o in sc.objects if o.type=='MESH']
for o in list(sc.objects):
 if o.type=='EMPTY':markers.append({'name':o.name,'kind':o.get('kind'),'xyz':list(o.location)})
for i,o in enumerate(meshes):
 o['asset_role']='exterior' if o.name.startswith(shell) else 'interior'
 if o.name.startswith('Lantern_'):
  hit=min((m for m in markers if m['kind']=='practical emitter'),key=lambda m:(Vector(m['xyz'])-o.location).length);hit['emitter_mesh']=o.name
 if not o.name.startswith('Lantern_'):
  owners.setdefault((o['asset_role'],o.name.split('.')[0]),[]).append(o)
dg=bpy.context.evaluated_depsgraph_get()
rows=[]
for (role,label),obs in owners.items():
 # bounded geometry chunks by actual evaluated triangles.
 batch=[];tri=0;chunks=[]
 def combine(items,index):
  work=[]
  for src in items:
   d=bpy.data.meshes.new_from_object(src.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);d.transform(src.matrix_world)
   if not d.uv_layers:d.uv_layers.new(name='UVMap')
   for layer in list(d.uv_layers)[1:]:d.uv_layers.remove(layer)
   d.uv_layers[0].name='UVMap'
   ob=bpy.data.objects.new('temp',d);sc.collection.objects.link(ob);work.append(ob)
  bpy.ops.object.select_all(action='DESELECT')
  for ob in work:ob.select_set(True)
  bpy.context.view_layer.objects.active=work[0];bpy.ops.object.join();o=bpy.context.object
  o.name=label+'_Batch%02d'%index;o['asset_role']=role;o.data.calc_loop_triangles()
  rows.append({'name':o.name,'role':role,'triangles':len(o.data.loop_triangles),'materials':[m.name for m in o.data.materials if m]})
  return o
 for o in obs:
  eo=o.evaluated_get(dg);eo.data.calc_loop_triangles();n=len(eo.data.loop_triangles)
  if tri+n>=14000 and batch:chunks.append(combine(batch,len(chunks)));batch=[];tri=0
  batch.append(o);tri+=n
 if batch:chunks.append(combine(batch,len(chunks)))
 for o in obs:bpy.data.objects.remove(o,do_unlink=True)
for o in sc.objects:
 if o.type=='MESH' and o.name.startswith('Lantern_'):
  om=o.evaluated_get(dg);om.data.calc_loop_triangles();rows.append({'name':o.name,'role':'interior','triangles':len(om.data.loop_triangles),'materials':[m.name for m in o.data.materials if m]})
assert len(rows)>30 and all(0<r['triangles']<17000 for r in rows)
for role in ('exterior','interior'):
 bpy.ops.object.select_all(action='DESELECT')
 for o in sc.objects:
  if o.type=='MESH' and o.get('asset_role')==role:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(P/('small_warehouse_'+role+'.fbx')),use_selection=True,axis_forward='-Z',axis_up='Y',path_mode='RELATIVE',embed_textures=False,object_types={'MESH'},add_leaf_bones=False)
Ramps=[]
path={'south_to_rear_ground':[(15.45,2.15,0),(15.45,4.0,0),(17.04,5.3,0),(17.04,21.96,0)],'dispatch':[(17.04,12.13,0),(33.64,12.13,0),(33.64,16.1,0),(33.64,17.3,0)],'stairs_ground_approach':[(17.04,10.75,0),(14.71,11.9,0),(14.71,13.0,0)],'stairs_tread_centers':[[14.71,13.16+i*.289,(i+1)*3.90/22] for i in range(22)],'stairs_upper_to_stash':[(14.71,19.14,3.90),(14.71,19.84,3.9),(24.8,19.84,3.9)]}
(P/'manifest.json').write_text(json.dumps({'units':'meters, Z up','lot_m':[48,24],'floor_count':2,'partial_upper':True,'basement':False,'placement_origin':[0,0,0],'ext_and_int_common_control_points':[[15.45,2.24,0],[17,21.93,0],[14.71,19.65,3.9]],'fixtures':'pale visual emitter meshes only (no exported light objects); markers separate','markers':markers,'nominal_route_candidates':path,'clearance':'see reimport receipt when available; no custom collision or engine tests','pbr_maps':images,'meshes':rows},indent=2))
for im in bpy.data.images:
 if im.source=='FILE' and Path(im.filepath).parent==P:im.filepath='//'+Path(im.filepath).name
bpy.ops.wm.save_as_mainfile(filepath=str(P/'small_warehouse.blend'),relative_remap=False)
# Review-only materials, grade and light; FBX and Blend already saved clean.
f=material('Review wet desaturated asphalt',(.072,.083,.073))
f.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.43
block('Review terrain',(24,11,-.365),(71,60,.10),f)
block('Review front apron',(24,-.33,-.15),(45.0,4.65,.30),f)
def light(name,p,t,power,size,c):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=c
 o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
light('Review pale overcast',(5,-13,23),(20,7,1),9000,14,(.87,.94,.92));light('Review roof breach', (27,9,10),(25,8,1),1900,3.8,(.90,.95,.91));light('Review practical pool 1',(15.94,13.84,3.36),(14.71,15.1,0),115,.64,(1,.88,.61));light('Review practical pool 2',(16.93,20.17,3.29),(16.93,20.17,0),85,.64,(1,.88,.61))
light('Review daylight entering new high windows',(29,25,8.5),(18,13,4.7),2750,7,(.84,.92,.88))
sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.24,.26,.22,1);sc.world.node_tree.nodes['Background'].inputs[1].default_value=.36
d=bpy.data.cameras.new('Warehouse review');o=bpy.data.objects.new('Warehouse review',d);sc.collection.objects.link(o);sc.camera=o
sc.render.engine='CYCLES';sc.cycles.samples=20;sc.cycles.use_denoising=True
sc.render.resolution_x=1280;sc.render.resolution_y=800;sc.render.resolution_percentage=100
for name,p,t,lens in [('01_service_approach',(6,-12,3.0),(21,4,3.15),34),('02_shipping_interior',(15.5,3,1.65),(20,15,2.6),28),('03_up_service_stair',(13.8,10.87,1.63),(15,18.5,3.25),30),('04_upper_return',(18.61,20.2,5.52),(14.2,12.9,3.94),30)]:
 o.location=p;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;sc.render.filepath=str(P/('preview_'+name+'.png'));bpy.ops.render.render(write_still=True)
