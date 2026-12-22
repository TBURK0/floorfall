"""Small warehouse original source, meter scale. No file exports or previews."""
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
# 48x24m plot, building at x 1.8..46 y 2.2..22; no basement in this candidate.
block('WetFactorySlab',(24,12,-.15),(44.4,20,.30),con)
for y in (2.25,21.80):
 for x in (2.1,7.3,12.7,18.15,23.65,29.2,34.55,40,45.8):
  block('PrecastColumn_TrueSupport',(x,y,3.61),(.62,.56,7.22),con)
for x in (2.05,45.94):
 for cy in (5.4,10.7,16.1,20):
  block('TallPartyWall',(x,cy,3.45),(.26,5.38,6.9),con)
# Shipping court fronts south. Geometry openings where raised; some maintenance bays permanently closed.
for i,x in enumerate((4.7,9.95,15.45,20.9,26.38,31.96,37.27,42.89)):
 w=4.28
 block('Dock_HeadSpandrel',(x,2.24,3.93),(w,.64,.72),con)
 block('Dock_ShutterDrum',(x,2.13,3.47),(w,.48,.40),met)
 for s in (-1,1):
  block('DockRecess_SteelGuide',(x+s*2.085,2.23,1.82),(.082,.24,3.6),met)
  block('Dock_ParkedTruckBumper',(x+s*1.81,1.88,.49),(.23,.46,.37),met)
 low=(2.78,.48,2.87,.37,.28,2.44,.55,2.67)[i]
 for k in range(int((3.28-low)/.13)):block('DeadRollerCurtain_Fold',(x,2.20,low+.13*k),(4.09,.105,.123),met,.007)
 if low>2.40:marker('Shipping_GradeEntrance',(x,2.05,0),'door')
 for j in range(3):
  if j==1 and i in (1,3,5,6):continue
  block('Upper_WeatherBaffle',(x-1.33+j*1.32,2.29,5.81),(1.27,.28,1.86),pan if (i+j)%4 else met)
 block('ConcreteUpper_Sill',(x,2.25,4.66),(w,.44,.64),con)
# Back service egress: contiguous wall with actual 2.2m doorway near x=17.
for x0,x1 in ((1.8,15.9),(18.1,46)):
 block('NorthWall_OffsetReturn',((x0+x1)/2,21.93,3.57),(x1-x0,.29,7.14),con)
block('Service_Door_ConcreteLintel',(17,21.93,3.56),(2.2,.29,2.71),con)
for s in(-1,1):block('Service_Door_Frame',(17+s*1.08,21.88,1.08),(.082,.33,2.16),met)
marker('Service_OpenEgress_Center',(17,21.94,0),'door')
# Raised service deck only over north lane, stair enters a real landing cut.
for x0,x1,y0,y1 in ((2,13.8,13.0,21.7),(15.7,45.8,13,21.7),(13.8,15.7,19.38,21.70)):
 block('Mezzanine_270mm_RealSlab',((x0+x1)/2,(y0+y1)/2,3.765),(x1-x0,y1-y0,.27),con)
for x in (3,8.85,13.72,15.89,21.5,27.2,32.8,38.38,44.05):
 for y in (13.15,20.95):block('Mezzanine_SeatPillar',(x,y,1.81),(.43,.52,3.62),con)
for i in range(22):
 y=13.16+i*.289;z=(i+1)*3.90/22
 block('ServiceStair_Tread',(14.71,y,z-.055),(1.14,.296,.11),met)
 for s in(-1,1):
  if i%4==0:rod('ServiceStair_Post',(14.71+s*.58,y,z),(14.71+s*.58,y,z+1.03),.022,met)
for s in(-1,1):
 x=14.71+s*.56
 rod('ServiceStair_Handrail',(x,13.02,.98),(x,19.27,4.91),.037,met)
 rod('ServiceStair_Stringer',(x,13.02,-.12),(x,19.27,3.80),.084,met)
marker('ServiceStair_Ground',(14.71,12.94,0),'stair');marker('ServiceStair_Upper',(14.71,19.56,3.9),'stair')
for x0,x1 in ((2.15,13.78),(15.72,45.74)):
 rod('DeckFront_TopRail',(x0,13.05,4.91),(x1,13.05,4.91),.036,met)
 rod('DeckFront_MidRail',(x0,13.05,4.43),(x1,13.05,4.43),.025,met)
 for i in range(1+int((x1-x0)/1.19)):
  x=x0+i*1.19;rod('DeckFront_RailPost',(x,13.05,3.9),(x,13.05,4.91),.024,met)
# Supported steel trusses; alternating upper service box and low shed are backed by own support bearings.
for x in (2.10,7.36,12.81,18.17,23.66,29.12,34.60,40.05,45.82):
 z0=7.14; yz=[(2.2,z0),(5.46,z0),(8.72,z0),(11.98,z0),(15.24,z0),(18.5,z0),(21.76,z0)]
 rod('LongSpan_Truss_LowerChord',(x,yz[0][0],z0),(x,yz[-1][0],z0),.119,met)
 tops=[(yy,z0+.13+(1-abs(yy-12)/10)*1.07) for yy,zz in yz]
 for i in range(6):
  a,b=tops[i],tops[i+1]
  rod('LongSpan_Truss_UpperChord',(x,*a),(x,*b),.095,met)
  rod('Truss_WebDiagonal',(x,*yz[i]),(x,*b),.050,met)
  rod('Truss_TiedVertical',(x,*yz[i]),(x,*a),.043,met)
for i in range(8):
 x=4.74+i*5.45
 for s in(-1,1):
  y=12+s*4.92
  if i==4 and s<0:
   for xx in (-1.72,1.71):block('TornRoof_ReturnLip',(x+xx,y,7.82),(1.98,10,.14),pan).rotation_euler.x=-s*.119
   continue
  block('PatchedStandingSeam_Slope',(x,y,7.80 if i%3 else 7.84),(5.36,10,.14),pan).rotation_euler.x=-s*.117
for x in (6.3,25.0,36.6):
 block('StackedRoofServiceVent_Housing',(x,16.3,8.21),(2.01,1.37,1.19),pan)
 for s in(-1,1):
  block('ServiceVent_DuctBoot',(x+s*.78,16.3,7.73),(.18,1.27,.38),met)
 for j in range(9):block('DeadRoofVentLouvre',(x,15.59,7.89+j*.075),(1.76,.14,.042),met)
# Routes: shipping → central aisle → north egress; racks and dock office kept out of that northward aisle.
for x in (7.1,11.94,22.9,29.56,37.4,41.3):
 for s in (-1,1):
  for y in (7.32,11.28):block('PalletRack_Upright',(x+s*.94,y,1.68),(.083,.116,3.28),met)
 for y in (7.32,11.28):
  for z in (.41,1.28,2.16):block('Rack_PalletBeam',(x,y,z),(1.92,.13,.121),met)
 block('LootedCrate_OnRack',(x,7.69,.66),(1.47,.75,.42),pan)
for x in (5.2,39.1):
 block('LoadingServiceBench',(x,18.24,1.03),(2.36,.66,.16),met)
 for s in(-1,1):block('LoadingServiceBenchLeg',(x+s*.98,18.24,.45),(.11,.52,.90),met)
marker('Salvage_Mezzanine_RearPallet',(25.15,20.21,4.28),'chest-slot')
marker('DocumentedClearRoute_MainLane',(17.04,9.03,0),'circulation')
D=R/'prop_ceiling_pipe_duct_and_cable_bundle'
files=sorted(D.glob('A_straight_ceiling_service*.fbx'))
if files:
 before=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=str(files[0]))
 for o in set(bpy.data.objects)-before:
  if not o.parent:o.location+=Vector((19.28,19.03,0))
for x,y in ((16.93,9.28),(16.93,20.17)):
 block('CagedFixture_MutedHousing',(x,y,3.49),(.69,.30,.16),met)
 block('CagedFixture_PaleYellowEmitter',(x,y,3.39),(.48,.17,.04),pale)
 marker('Fixture_Marker_PaleYellow',(x,y,3.34),'practical emitter')

