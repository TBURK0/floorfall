"""Light factory original source, meter scale. No file exports or previews."""
import bpy, math
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[2]
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def material(n,c,folder=None,stem=None,rep=1,emit=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;m['repeat_m']=rep
 t=m.node_tree; q=t.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=(*c,1);q.inputs['Emission Color'].default_value=(*c,1);q.inputs['Emission Strength'].default_value=emit;q.inputs['Roughness'].default_value=.63
 if folder:
  for k,d in (('albedo','Base Color'),('normal_gl','Normal'),('roughness','Roughness')):
   a=t.nodes.new('ShaderNodeTexImage');a.image=bpy.data.images.load(str(R/folder/f'{stem}_{k}.png'),check_existing=True);a.image.colorspace_settings.name='sRGB' if k=='albedo' else 'Non-Color'
   if k=='normal_gl':
    b=t.nodes.new('ShaderNodeNormalMap');b.inputs['Strength'].default_value=.64;t.links.new(a.outputs['Color'],b.inputs[1]);t.links.new(b.outputs[0],q.inputs[d])
   else:t.links.new(a.outputs['Color'],q.inputs[d])
 return m
con=material('Moss-wet precast',(.16,.17,.12),'mat_mossy_concrete_wall','mossy_concrete',3)
met=material('Corroded flange steel',(.19,.12,.08),'mat_corroded_steel_plate','corroded_steel_plate',2)
pan=material('Patched composite',(.105,.112,.086),'mat_futuristic_composite_wall_panels','futuristic_composite',2.4)
dark=material('Dead dark panel gaps',(.04,.046,.033));pale=material('Service fixture pale yellow',(.76,.65,.39),emit=.7)
def attach(o,n,m):
 o.name=n;o.data.materials.append(m);s=m['repeat_m'];u=o.data.uv_layers.active or o.data.uv_layers.new(name='MetricUV')
 for p in o.data.polygons:
  a,b=[i for i in range(3) if i!=max(range(3),key=lambda j:abs(p.normal[j]))]
  for j in p.loop_indices:
   q=o.data.vertices[o.data.loops[j].vertex_index].co;u.data[j].uv=(q[a]/s+.31,q[b]/s+.43)
 return o
def block(n,p,d,m,r=.019):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.dimensions=d;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);attach(o,n,m)
 if r: a=o.modifiers.new('Weathered corners','BEVEL');a.width=r;a.segments=2
 return o
def rod(n,a,b,r,m):
 a,b=Vector(a),Vector(b);bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=r,depth=(b-a).length,location=(a+b)/2);o=attach(bpy.context.object,n,m);o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o
def marker(n,p,k):
 o=bpy.data.objects.new(n,None);bpy.context.collection.objects.link(o);o.location=p;o.empty_display_size=.22;o['kind']=k
# 48m x 48m plot. South production wing and enclosed utility/service wing across a narrow roof-open light slot.
def seat(n,x,y,z,w,d,h,m=con): return block(n,(x,y,z),(w,d,h),m)
seat('ProcessFloor_TrueSlab',23.7,14.08,-.135,43.0,23.75,.27)
seat('MaintenanceFloor_TrueSlab',22.9,36.75,-.135,41.4,17.6,.27)
seat('SpineFloor_ThroughLevel',28.0,27.8,-.135,8.6,5.18,.27)
def wall(n,xa,xb,y,top=7.32):
 seat(n,(xa+xb)/2,y,top/2,xb-xa,.32,top)
for x in (2.23,45.23):
 seat('Production_LoadBearingPartyWall',x,14.08,3.61,.37,23.73,7.22)
for x in (2.25,43.54):
 seat('Maintenance_LoadBearingPartyWall',x,36.72,3.58,.35,17.54,7.16)
wall('Back_ServiceWing',2.2,43.62,45.52)
# Street frontage: load doors 2.85m high and centered personnel portals, some closed metal shutters.
for a,b in ((2.23,6.8),(10.6,14.15),(16.15,21.1),(25.26,29.8),(32.65,37.15),(39.1,45.25)):
 wall('South_ContinuousPrecastFrontage',a,b,2.28)
for a,b,z in ((6.8,10.6,2.92),(14.15,16.15,2.29),(21.1,25.26,3.18),(29.8,32.65,2.79),(37.15,39.1,2.29)):
 seat('Street_SteelDoorFrame_Header',(a+b)/2,2.25,z+.065,b-a+.11,.40,.13,met)
 seat('Street_ExteriorDeckSpandrel',(a+b)/2,2.30,(7.32+z+.13)/2,b-a,.36,7.32-z-.13,con)
 for x in (a+.07,b-.07):seat('DoorFrame_Jamb',x,2.25,z/2,.11,.39,z,met)
 if a in (6.8,29.8):
  for j in range(19):seat('StaticFailedShutterSlat',(a+b)/2,2.20,.35+j*.126,b-a-.15,.11,.118,met)
 else:marker('True_StreetDoor_Clear_Y',((a+b)/2,2.11,0),'door')
# Two real doors on each light-slot interface, aligned to connector and minimum 2.22m tall.
for y,xb in ((25.86,45.24),(28.04,43.57)):
 for a,b in ((2.27,24.31),(26.78,29.86),(32.18,xb)):wall('LightSlot_BackWall',a,b,y)
 for a,b in ((24.31,26.78),(29.86,32.18)):
  seat('LightSlot_ClearDoor_Header',(a+b)/2,y,4.805,b-a,.32,5.025,con)
  for x in (a+.063,b-.063):seat('LightSlot_DoorReturnJamb',x,y,1.13,.112,.405,2.26,met)
  marker('LightSlot_ServicePassage',((a+b)/2,y,0),'door')
# Functional layout: process cells flank clean access; no actual operating machinery.
for x in (9.5,15.2,34.85,40.45):
 for y in (10.1,17.3):
  for s in(-1,1):
   seat('ProcessIsland_BaseShoe',x+s*.94,y,.109,.24,1.34,.211,met)
   for e in(-1,1):seat('ProcessIsland_FrameUpright',x+s*.80,y+e*.58,.52,.10,.10,.81,met)
  seat('ProcessIsland_DeadCurvedGuardBlank',x,y,1.13,1.78,1.40,.41,pan)
  for j in range(6):seat('ProcessIsland_AccessPanelFold',x-.63+j*.25,y-.69,.83,.18,.07,.27,met)
  seat('ProcessIsland_SeatedDripTray',x,y,.29,1.46,.93,.06,met)
marker('Process_Aisle_Clearing',(24.95,16.2,0),'circulation')
marker('Maintenance_SalvageDrop',(35.11,38.21,.92),'chest-slot')
# Provenance-vetted Kenney+authored conveyor as later source assembly, only if exact local files exist.
D=R/'prop_conveyor_and_factory_machine'
for pattern,at in (('A*.fbx',(12.2,13.54,0)),('B*.fbx',(33.6,13.97,0))):
 donor=sorted(D.glob(pattern))
 if donor:
  before=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=str(donor[0]))
  for o in set(bpy.data.objects)-before:
   if not o.parent:o.location+=Vector(at)
for x in (7.1,15.4,35.3,39.2):
 for y in (33.64,40.5):
  seat('Maintenance_ViseBench',x,y,.96,2.35,.66,.13,met)
  for s in(-1,1):seat('MaintenanceBench_HeavyLeg',x+s*.95,y,.446,.13,.56,.89,met)
  seat('MaintenanceBench_RecessedCompartment',x-.73,y,.66,.38,.57,.46,pan)
# Split service mezzanine with actual stair void and upper connection. Nominal below-deck clear 3.50m.
for x0,x1,y0,y1 in ((3,17.75,29.24,44.3),(19.96,42.5,29.24,44.3),(17.75,19.96,36.18,44.30)):
 seat('Mezzanine_PrecastDeck_260mm',(x0+x1)/2,(y0+y1)/2,3.63,x1-x0,y1-y0,.26)
for x in (3.2,8.92,14.3,17.60,20.12,24.86,30.48,36.06,42.22):
 for y in (29.60,43.85):seat('Mezzanine_ColumnBearing',x,y,1.75,.46,.48,3.50)
for i in range(21):
 y=30.16+i*.284;z=(i+1)*3.76/21;seat('Mezz_Stairntread',18.83,y,z-.055,1.26,.301,.110,met)
 for s in(-1,1):
  if i%4==0:rod('Stair_TerminalStanchion',(18.83+s*.64,y,z),(18.83+s*.64,y,z+1.03),.023,met)
for s in(-1,1):
 x=18.83+s*.621
 rod('Stair_ActiveHandrail',(x,29.99,.96),(x,35.95,4.76),.039,met)
 rod('Stair_SteelStringer',(x,29.99,.031),(x,35.95,3.66),.075,met)
marker('MaintenanceStair_Ground',(18.83,29.93,0),'stair');marker('MaintenanceStair_Upper',(18.83,36.26,3.76),'stair')
for a,b in ((3,17.71),(20.05,42.48)):
 for z in (4.20,4.79):rod('Mezzanine_ContinuousRail',(a,29.29,z),(b,29.29,z),.026,met)
 for j in range(1+int((b-a)/1.17)):rod('Mezzanine_BoltedRailPost',(a+j*1.17,29.29,3.76),(a+j*1.17,29.29,4.79),.025,met)
# Real lateral portal frames bearing tilted sawtooth; retain one open roof panel at late repair.
for i,x in enumerate((2.55,8.25,13.95,19.75,25.45,31.25,37.05,44.7)):
 for y in (2.55,25.59):
  seat('ProcessPortal_ColumnFoot',x,y,.23,.82,.74,.46,con)
  seat('ProcessPortal_BoltedColumn',x,y,3.70,.39,.51,7.0,met)
 chord=[(y,7.27) for y in (2.55,8.1,13.82,19.56,25.59)]
 top=[(2.55,7.35),(8.1,8.27),(13.82,8.86),(19.56,8.36),(25.59,7.35)]
 for j in range(4):
  rod('ProcessPortal_UpperChord',(x,*top[j]),(x,*top[j+1]),.118,met)
  rod('ProcessPortal_LowerChord',(x,*chord[j]),(x,*chord[j+1]),.102,met)
  rod('ProcessPortal_LoadedWeb',(x,*chord[j]),(x,*top[j+1]),.069,met)
 x2=(x+((2.55,8.25,13.95,19.75,25.45,31.25,37.05,44.7)[i+1]))/2 if i<7 else x
 if i<7:
  w=2*(x2-x)-.065
  for k,(y,z,a,ln) in enumerate(((5.35,7.83,.162,5.65),(11.0,8.58,.108,5.76),(16.65,8.58,-.081,5.73),(22.6,7.85,-.154,6.02))):
   if i in (2,3) and k==2:continue
   seat('ProcessSawtooth_PatchPanel',x2,y,z,w,ln,.126,pan).rotation_euler.x=a
seat('MaintenanceFlatRoof',22.9,36.75,7.25,41.4,17.6,.28)
for x in (4.17,12.46,33.15,40.31):
 seat('MaintenanceRoof_VentPlinth',x,38.71,7.46,2.08,1.56,.24,con)
 seat('MaintenanceRoof_VentHousing',x,38.71,7.94,1.77,1.17,.80,pan)
 for j in range(7):seat('RoofVent_FoldedOpaqueLouvers',x,38.09,7.67+j*.09,1.64,.13,.054,met)
for x,y,z in ((25.1,12.1,3.52),(18.28,32.34,3.30)):
 seat('RarePractical_VisibleGuard',x,y,z,.71,.25,.14,met);seat('RarePractical_PaleYellowEmitter',x,y,z-.083,.49,.16,.046,pale)
 marker('Rare_Fixture_Emitting_Position',(x,y,z-.11),'pale-yellow practical')

