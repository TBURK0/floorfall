"""Garage v2 original source, meter scale. No file exports or previews."""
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
# Grade is at z=0. Street runs west/east at y=0. Slabs divided at expansion seams, with ramp pass-through.
# Omit just the affected grade cell: four solids leave a real 1.16 x 3.64 m through opening.
PIT=(13.55,15.0)
for x in (2.75,8.15,13.55,18.95):
 for y in (3,9,15,21):
  if (x,y)==PIT:continue
  block('Grade_WetPrecast',(x,y,-.13),(5.37,5.94,.26),con)
# East strip extends paving from last original grade cell to the plot edge.
block('Grade_EastContinuousSupport',(22.8175,12,-.13),(2.365,24,.26),con)
px,py=PIT
for s in (-1,1):
 block('PitFlank_SlabReturn',(px+s*1.6325,py,-.13),(2.105,5.94,.26),con)
 block('PitEnd_SlabReturn',(px,py+s*2.395,-.13),(1.16,1.15,.26),con)
 block('PitLinedWall',(px+s*.68,py,-.79),(.20,3.83,1.58),con)
 block('PitLinedEnd',(px,py+s*1.91,-.79),(1.56,.18,1.58),con)
block('Pit_DrainBed',(px,py,-1.70),(1.56,4.0,.24),con)
for s in (-1,1):
 x=px+s*.81
 for i in range(4):
  y=py-1.75+i*1.17
  block('PitGuard_Footplate',(x,y,.023),(.17,.18,.047),met)
  rod('PitGuard_Stanchion',(x,y,.04),(x,y,1.025),.025,met)
 for h in (.47,1.02):rod('PitGuard_ContinuousHandrail',(x,py-1.79,h),(x,py+1.79,h),.033,met)
# Both heads are guarded in the default static state. The south ladder remains a
# service position, not a walkable route. A separate removable gate model is explicit.
for h in (.47,1.02):
 rod('PitGuard_SouthReturnLeft',(px-.81,py-1.79,h),(px-.32,py-1.79,h),.030,met)
 rod('PitGuard_SouthReturnRight',(px+.32,py-1.79,h),(px+.81,py-1.79,h),.030,met)
 rod('PitGuard_SouthGateClosed',(px-.32,py-1.79,h),(px+.32,py-1.79,h),.029,met)
for x in (px-.32,px+.32):
 rod('PitGuard_SouthGateStile',(x,py-1.79,.06),(x,py-1.79,1.02),.026,met)
block('PitGuard_DarkWarningThreshold',(px,py-1.99,.007),(1.41,.15,.014),met)
# North fixed head.
for h in (.47,1.02):rod('PitGuard_ClosedNorthHead',(px-.81,py+1.79,h),(px+.81,py+1.79,h),.03,met)
for s in (-1,1):
 x=px+s*.21
 rod('PitLadder_FixedRail',(x,py-1.62,-1.61),(x,py-1.73,.61),.022,met)
for i in range(7):
 z=-1.49+i*.275
 rod('PitLadder_Rung',(px-.21,py-1.64,z),(px+.21,py-1.64,z),.014,met)
marker('InspectionPit_SouthLadder',(px,py-1.93,0),'maintenance ladder behind default-closed gate; not route')
marker('InspectionPit_GuardedEastBypass',(px+1.62,py,0),'ground bypass; verify width and avatar collision')
# Building enclosure and floor stacks: distinct shop loft, panel service bar, narrow vertical utility stack.
for x,y in ((1.0,1.05),(5.3,1.05),(10.1,1.05),(14.65,1.05),(18.65,1.05),(22.9,1.05),(1,10),(1,17),(1,22),(12,19),(17.76,17.10),(22.9,11),(22.9,22)):
 block('Cast_TaperRead_Pier',(x,y,2.07),(.48,.67,4.2),con)
for x in (3.15,7.7,12.375):
 block('ServiceBay_High_Lintel',(x,1.11,3.53),(4.55,.66,.66),con)
for x0,x1,y0,y1 in ((.77,15.0,1,11),(1,18,11,15.00),
 (1,15.71,15.00,17),(17.39,18,15.00,17),
 (1,15.71,17,19.34),(17.39,23,17,19.34),
 (1,23,19.34,22.8),(18,23,1,1.87)):
 block('L1_Deck_TrueSlab',((x0+x1)/2,(y0+y1)/2,3.67),(x1-x0,y1-y0,.26),con)
# Guard the upper sides of the void, preserving the entrance at upper end.
for x in (15.75,17.35):
 for z in (4.30,4.90):rod('Stairwell_UpperGuard',(x,15.02,z),(x,19.29,z),.028,met)
 for yy in (15.03,16.43,17.86,19.27):
  rod('Stairwell_UpperGuardPost',(x,yy,3.81),(x,yy,4.90),.023,met)
for z in (4.30,4.90):rod('Stairwell_UpperSouthGuard',(15.75,15.03,z),(17.35,15.03,z),.028,met)
for x0,x1,y0,y1,z in ((.78,10.05,1,8,7.48),(10.15,14.90,3.8,13.1,7.48),(1.2,14.6,16.8,22.2,7.53),(2,9.55,4.4,7.9,11.17)):
 block('Roof_Setback_LoadedEdge',((x0+x1)/2,(y0+y1)/2,z),(x1-x0,y1-y0,.28),con)
for x0,x1,y,z in ((.86,10.01,1.02,5.48),(10.13,14.91,4.02,5.49),(2,9.58,4.44,9.37),(1.5,14.55,22.17,5.5)):
 for xx in range(int((x1-x0)//1.24)+1):
  x=x0+.37+1.24*xx
  if x+.31>x1: continue
  block('Upper_WindowBay_Pier',(x,y,z),(.42,.38,3.52),con)
  block('Upper_WindowBay_DeepSpandrel',(x+.53,y,z-1.27),(.69,.29,.76),pan)
  if xx%3==1:block('Upper_WindowBay_DarkBoarded',(x+.49,y+.16,z),(.63,.08,1.65),met)
 for zz in (z-1.65,z+1.56):block('Upper_Continuous_Beam',((x0+x1)/2,y,zz),(x1-x0,.43,.42),con)
for x,y,w in ((3.4,.40,4.8),(8.67,.23,4.35),(12.23,3.21,3.45),(5.72,3.82,5.2)):
 z=3.97 if y<3.5 else 7.58
 block('StreetBalcony_TrueDeck',(x,y,z),(w,1.1,.19),con)
 for s in (-1,1):
  p=x+s*(w*.38)
  rod('StreetBalcony_Diagonal_Corbel',(p,y+.59,z-.65),(p,y-.37,z-.12),.076,met)
 for j in range(7):rod('Balcony_Post',(x-w*.47+j*w*.156,y-.49,z),(x-w*.47+j*w*.156,y-.49,z+1.04),.023,met)
 rod('Balcony_TopRail',(x-w*.47,y-.49,z+1.04),(x+w*.47,y-.49,z+1.04),.034,met)
# Ground-bearing exterior escape tucked against the separate east utility spine.
for x in (14.88,17.15):
 for y in (.33,1.43):
  block('Escape_GroundedColumn',(x,y,3.85),(.18,.20,7.7),met)
  block('Escape_Foot',(x,y,.13),(.31,.31,.26),con)
for z in (0,1.90,3.8,5.70,7.60):
 x=14.90 if round(z/1.90)%2==0 else 17.13
 block('Escape_SplitReturnLanding',(x,.85,z-.061),(.72,1.11,.122),met)
 if z>0:
  rod('Escape_LandingRail',(x-.26,.35,z+.98),(x+.26,.35,z+.98),.029,met)
  for xx in (x-.25,x+.25):rod('Escape_LandingStanchion',(xx,.35,z),(xx,.35,z+.98),.022,met)
for k in range(4):
 x0=14.90 if k%2==0 else 17.13
 dx=2.23 if k%2==0 else -2.23
 z=k*1.90
 yy=.54 if k%2==0 else 1.17
 for i in range(11):
  f=(i+1)/12
  block('Escape_SeatedTread',(x0+dx*f,yy,z+1.90*f-.044),(.222,.50,.088),met)
 for dy in (-.22,.22):
  rod('Escape_LoadedStringer',(x0,yy+dy,z-.07),(x0+dx,yy+dy,z+1.83),.053,met)
  rod('Escape_Handrail',(x0,yy+dy,z+1.01),(x0+dx,yy+dy,z+2.91),.030,met)
  for f in (0,.40,.80,1.0):
   rod('Escape_RailPost',(x0+dx*f,yy+dy,z+1.90*f),(x0+dx*f,yy+dy,z+1.90*f+1.01),.024,met)
for z in (3.8,7.6):
 block('Escape_AttachedReturnToUtility',(14.81,1.64,z-.065),(.86,1.17,.13),met)
 rod('Escape_ReturnShelfBrace',(14.80,2.25,z-.67),(14.80,1.31,z-.12),.063,met)
# Vehicle rise at east: 15 m run to +3.8; real opening not a ramp through deck. Upper landing starts at y=17.
r_y0,r_y1,r_h=1.87,17.0,3.8
a=math.atan2(r_h,r_y1-r_y0)
ramp=block('Vehicle_Ramp_ContinuousToDeck',(20.45,(r_y0+r_y1)/2+.13*math.sin(a),r_h/2-.13*math.cos(a)),(3.12,math.hypot(r_y1-r_y0,r_h),.26),con)
ramp.rotation_euler.x=a
for x in (18.94,21.96):
 rod('Ramp_Grade_EdgeRail',(x,r_y0,.93),(x,r_y1,r_h+.93),.042,met)
 for i in range(9):
  y=r_y0+(r_y1-r_y0)*i/8; z=r_h*i/8
  rod('Ramp_Rail_Post',(x,y,z),(x,y,z+.93),.028,met)
marker('GroundEntry_DoorBay',(7.7,.1,0),'door');marker('RampLow_2mClear_Check',(20.45,1.9,0),'ramp');marker('RampUpperLanding',(20.45,17.1,3.8),'ramp')
# Accessible illustrative route: actual stair to roof only across open south-east edge of upper workshop.
for i in range(22):
 y=13.66+.265*i; z=(i+1)*3.8/22
 block('Interior_Caged_Stair_Tread',(16.55,y,z-.060),(1.16,.273,.12),met)
 for s in(-1,1):
  if i%4==0:rod('Interior_Stair_Stanchion',(16.55+.55*s,y,z),(16.55+.55*s,y,z+1.04),.025,met)
for s in(-1,1):rod('Interior_Stair_ExceptionRail',(16.55+.55*s,13.48,.95),(16.55+.55*s,19.34,4.8),.041,met)
marker('InteriorStairBase',(16.55,13.48,0),'stair');marker('InteriorStairTop',(16.55,19.45,3.80),'stair')
# Work bays with actual approach lanes: clear middle along x 8.55-11.1.
for x,y in ((3.35,7.2),(12.75,7.12)):
 for s in(-1,1):
  xx=x+s*1.14
  block('Lift_Post_Seatplate',(xx,y,.05),(.46,.45,.10),met);block('Lift_Column',(xx,y,1.48),(.27,.28,2.96),pan)
  for d in(-1,1):
   rod('Lift_Parked_SwingArm',(xx,y,.24),(x+s*.45,y+d*.61,.24),.083,met)
 block('WorkBay_DrainGrate',(x,y-2.70,.015),(2.55,.27,.035),met)
 for i in range(14):block('DrainSlot',(x-1.16+.176*i,y-2.70,.036),(.059,.18,.011),dark)
 box=block('Wall_WorkBay_Bench',(x,y+2.74,.91),(1.94,.65,.12),met)
 for s in (-1,1):block('Bench_Leg',(x+s*.82,y+2.74,.43),(.10,.48,.86),met)
marker('SalvageSlot_RearBench',(12.7,9.8,1.01),'chest-slot')
# Added utility without window-lit wallpaper.
for i,(x,y,z) in enumerate(((3,.30,5.1),(8,.27,5.03),(12.2,3.17,5.86),(5.81,3.85,8.7))):
 block('AC_RivetedOutdoorUnit',(x,y,z),(.87,.43,.64),met)
 for j in range(11):block('AC_Louver',(x,y-.235,z-.23+j*.044),(.75,.058,.022),pan)
 rod('AC_AnchoredWallBracket',(x-.29,y-.20,z-.38),(x-.29,y+.45,z-.63),.035,met)
 rod('AC_CondensateDrop',(x+.38,y+.10,z-.25),(x+.42,y+.15,z-.84),.016,met)
for i in range(4):
 pts=[(1.42+j*.54,.28+i*.07,6.75-0.66*(math.sin(j*math.pi/22))-.11*i) for j in range(23)]
 for a,b in zip(pts,pts[1:]):rod('Street_SagCable',a,b,.016+i*.002,dark)
for x,y,z in ((4.7,5.89,11.31),(12.8,8.56,7.62)):
 for s in (-1,1):block('RoofWaterTank_Stand',(x+s*.46,y,z+.42),(.16,1.1,.83),met)
 rod('RoofWaterTank_Body',(x,y,z+.82),(x,y,z+1.94),.68,pan)
 for dz in (.85,1.14,1.73):rod('RoofWaterTank_CinchBand',(x,y,z+dz),(x,y,z+dz+.065),.704,met)
 rod('Tank_SharedOverflow',(x+.71,y,z+1.53),(x+.71,y,z-.08),.035,met)
block('Blade_Service_Case_Dark',(5.12,.59,4.89),(.12,.75,1.70),met)
for i in range(4):
 z=4.34+.30*i
 for a,b in (((5.048,.34,z),(5.048,.67,z+.13)),((5.048,.66,z+.13),(5.048,.60,z+.25))):rod('Blade_Glyph_Faded',a,b,.022,pan)
block('Sign_Dead_HighBillboard',(7.37,3.92,9.52),(2.37,.35,1.60),met)
for i in range(5):block('Sign_Dead_PanelReplace',(6.47+.43*i,3.725,9.55),(.394,.055,1.43),pan if i in (1,3) else dark)
block('ServiceCagedPractical_Housing',(7.70,1.22,3.13),(.53,.22,.16),met)
block('ServiceCagedPractical_PaleYellow',(7.70,1.21,3.04),(.36,.14,.035),pale)
marker('Light_ServiceBayPaleYellow',(7.7,1.2,2.99),'pale-yellow fixture')


# Grade office: 3.4 x 3.6 m envelope, 1.0 m clear door facing north, 2.2 m clear height.
for x in (1.14,4.54):
 block('Office_SideWall',(x,17.72,1.48),(.18,3.6,2.96),con)
block('Office_BackWall',(2.84,15.94,1.48),(3.4,.18,2.96),pan)
for x in (1.725,3.955):
 block('Office_DoorSideReturn',(x,19.50,1.48),(1.23,.18,2.96),con)
block('Office_TrueDoorLintel',(2.84,19.50,2.58),(1.0,.18,.76),con)
for s in (-1,1):block('Office_ThinDoorTrim',(2.84+s*.53,19.49,1.098),(.06,.25,2.196),met)
block('Office_ClosedCeiling_3m',(2.84,17.72,3.05),(3.56,3.72,.18),con)
block('Office_FadedWallDesk',(2.78,16.33,.88),(1.67,.61,.13),pan)
for x in (2.10,3.46):block('Office_DeskLeg',(x,16.33,.41),(.09,.57,.82),met)
block('Office_DeadWallTerminal',(1.48,17.21,1.39),(.23,.58,.49),pan)
block('Office_ScorchedInactiveFace',(1.605,17.21,1.40),(.025,.43,.33),dark)
marker('Office_DoorNorth_1mBy2p2m',(2.84,19.62,0),'door')
marker('Office_DeskSalvageSlot',(2.72,16.36,.96),'chest-slot')


# Outer infill and panel skin are outside the previously checked circulation routes.
for x in (.73,23.24):
 for y0,y1,h in ((1.48,4.15,4.08),(4.15,13.0,7.54),(13,22.85,7.54)):
  block('Infill_ContinuousPartyConcrete',(x,(y0+y1)/2,h/2),(.30,y1-y0,h),con)
  for j in range(int((y1-y0)/1.4)):
   y=y0+.72+1.40*j
   block('Infill_ServicePanel_Return',(x+(.18 if x<1 else -.18),y,h-.82),(.08,1.33,1.31),pan)
for x0,x1 in ((.75,7.2),(7.2,14.7),(14.7,23.25)):
  block('Rear_ContinuousSpillWall',((x0+x1)/2,22.87,3.7),(x1-x0,.28,7.4),con)
for x0,x1 in ((15.22,17.75),(22.33,23.24)):
  block('EastStreet_DeepSteelReturn',((x0+x1)/2,1.48,1.70),(x1-x0,.31,3.4),met)
# A load-bearing east utility sleeve, without covering the ramp centerline x=20.45.
block('EastUtility_SupportedShelf',(16.82,2.85,7.60),(3.84,3.42,.27),con)
for x in (15.16,18.46):
 block('EastUtility_PrecastBearingPier',(x,2.70,3.72),(.32,.48,7.44),con)
for y in (2.49,4.30):
 block('EastUtility_UpperStressSkin',(16.8,y,6.45),(3.41,.24,2.02),pan)
# Sloped inboard support along each cheek of actual interior stair.
for x in (16.10,17.00):
 rod('InteriorStair_SlopedStringer',(x,13.52,-.065),(x,19.32,3.61),.072,met)
 block('InteriorStair_GroundedStringerShoe',(x,13.58,.065),(.26,.33,.13),met)
 block('InteriorStair_LandingSeat',(x,19.31,3.59),(.28,.34,.18),met)
for i in range(22):
 y=13.66+.265*i;z=(i+1)*3.8/22
 rod('InteriorStair_ConcealedTreadCrossSeat',(16.10,y,z-.145),(17.00,y,z-.145),.035,met)

# Three states along one facade: high intact, low crooked and entirely torn out.
for xc,lo,extent,state in ((3.14,2.60,3.47,'Raised'),(7.70,2.53,3.47,'Torn'),(12.40,.55,3.47,'Seized')):
 block('StreetShutter_Drum_'+state,(xc,.60,3.42),(3.73,.38,.39),met)
 for k in range(max(0,int((extent-lo)/.126))):
  z=lo+k*.126
  if state=='Torn' and k<3:
   block('StreetShutter_BentRemnant',(xc-1.02,.59,z),(1.58,.08,.118),pan).rotation_euler.y=.082
  else:
   o=block('StreetShutter_PressedSlat_'+state,(xc,.59,z),(3.58,.09,.117),met,.007)
   if state=='Seized' and k<5:o.rotation_euler.y=.022
 for xx in (xc-1.84,xc+1.84):
  block('StreetShutter_FixedTrack_'+state,(xx,.57,1.73),(.11,.18,3.45),met)
# Real gutter fall, downpipe and damp root foothold outside circulation.
rod('RoofGutter_Downfall',(8.5,.18,4.23),(9.63,.21,4.20),.067,met)
for aa,bb in zip([(9.63,.21,4.2),(9.73,.27,4.05),(9.72,.31,.38)],[(9.73,.27,4.05),(9.72,.31,.38),(9.44,.11,.16)]):
 rod('Drain_ActualDownpipe',aa,bb,.056,met)
for z in (1.02,2.23,3.48):block('Drain_AnchorClamp',(9.73,.36,z),(.157,.16,.080),met)
block('Drain_CurbCatch',(9.55,.14,.044),(.54,.26,.088),con)
for j in range(7):block('Drain_GrateBar',(9.34+j*.070,.14,.09),(.027,.22,.019),met)
olive=material('Drain-only roots dull olive',(.094,.105,.052))
for i in range(7):
 coords=[(9.52+(i-3)*.044 + .048*math.sin(j*.65+i),.26+.018*math.sin(j*.48),.12+j*(.06+i*.007)) for j in range(10)]
 for j,(u,v) in enumerate(zip(coords,coords[1:])):rod('Drain_RootFromWetSeam',u,v,max(.005,.014-j*.001),olive)
