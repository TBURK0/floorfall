"""Corner store original source, meter scale. No file exports or previews."""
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
# Source-only corner retail development; no render/save/export.
# 24m tile footprint, shell 19.6 x 19.4m, two storeys; no basement instance.
block('GroundSlab',(12,11.8,-.15),(19.6,19.4,.30),con)
for x in (2.3,21.7):
 block('SidePartyWall',(x,11.8,3.68),(.38,19.4,7.36),con)
block('RearPartyWall',(12,21.36,3.68),(19.6,.29,7.36),con)
for x in (2.52,6.5,12.0,17.85,21.47):block('PrecastStreetPier',(x,2.25,1.9),(.68,.65,3.8),con)
block('StreetBoxGutter',(12,2.14,3.55),(19.65,.65,.59),met)
for x in (4.45,9.2,15.1,19.69):
 y=2.25
 guides=(x-1.22,x+1.22)
 for z in guides:block('Shutter_TrueGuide',(z,y,1.68),(.105,.25,3.35),met)
 block('Shutter_RollHeader',(x,y,3.13),(2.49,.48,.45),pan)
 low={4.45:2.35,9.2:.32,15.1:.64,19.69:2.40}[x]
 for i in range(int((2.98-low)/.092)):block('Shutter_SeparatePressedSlat',(x,y,low+.092*i),(2.38,.085,.087),met,.006)
 if low>2.3:marker('ShopEntry_Clear2p3m',(x,2.22,0),'door')
# Keep main aisle x 6.55-9.6, longitudinally clear from public entrance via receiving passage.
for x in (3.48,4.4,10.75,12.20,13.67):
 for y in (6.1,9.08):
  for z in (.16,.64,1.12,1.52):block('Retail_AngleFrame_Shelf',(x,y,z),(.59,1.69,.079),met)
  for dx in (-.28,.28):
   for dy in (-.78,.78):block('Shelf_AnchorUpright',(x+dx,y+dy,.81),(.043,.045,1.63),met)
block('Looted_StaffCounter_Rear',(16.17,7.79,1.01),(3.54,.71,.154),pan)
for x in (14.53,17.81):block('CheckoutLoadBearingEnds',(x,7.79,.50),(.21,.64,1.01),met)
# Approved individually provenance-verified donor only: no mixed-provenance checkout aggregate.
D=R/'prop_shop_shelf_and_checkout_counter'/'CashRegister_01.fbx'
if D.is_file():
 before=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=str(D))
 for o in set(bpy.data.objects)-before:
  if not o.parent:o.location+=Vector((16.51,7.76,1.12))
for x in (4.55,12.19,16.5,18.9):
 block('Backstock_WallSegment',(x,13.1,1.7),(4.35,.21,3.4),con)
block('Backstock_Passage_Lintel',(8.44,13.1,2.88),(2.8,.24,1.04),con)
marker('Backstock_ClearCarryingPassage',(8.42,13.12,0),'door')
for x in (4.05,5.52,13.77,15.22):
 block('Backstock_Pallet',(x,18.33,.10),(1.0,1.16,.17),met)
 for j in range(3):block('Backstock_ResidualCartons',(x+.09*j,18.35-.13*j,.39+j*.41),(.65,.54,.4),pan)
marker('Salvage_Backstock',(12.25,18.8,.43),'chest-slot')
# 3.65m second floor with true stairwell slot in x=18.1..20.85, y=12.7..19.1.
for x0,x1,y0,y1 in ((2.3,21.7,2.1,12.8),(2.3,18.0,12.8,19.24),(20.86,21.7,12.8,19.24),(2.3,21.7,19.24,21.5)):
 block('UpperLiveSlab_230mm',((x0+x1)/2,(y0+y1)/2,3.535),(x1-x0,y1-y0,.23),con)
for i in range(21):
 y=13.1+i*.288;z=3.65*(i+1)/21;block('Backstock_MetricStair',(19.45,y,z-.052),(1.22,.297,.104),met)
 for s in (-1,1):
  if i%4==0:rod('Backstock_Stair_Stanchion',(19.45+s*.62,y,z-.02),(19.45+s*.62,y,z+1.04),.024,met)
for s in (-1,1):rod('Backstock_ContinuousRail',(19.45+s*.62,12.95,1.03),(19.45+s*.62,19.04,4.69),.034,met)
marker('StairBottom_Pose',(19.45,12.89,0),'stair');marker('StairTop_Pose',(19.45,19.3,3.65),'stair')
for x in (5.9,8.8,11.7,14.6,17.5):
 block('UpperFaçade_MullionMass',(x,2.28,5.43),(.72,.37,3.58),con)
 block('UpperFaçade_DeepSpandrel',(x-1.11,2.26,4.20),(2.18,.39,1.10),pan)
 if x in (5.9,14.6):block('UpperFaçade_BoardedWindow',(x-1.20,2.29,5.7),(2.03,.09,1.42),met)
block('UpperFacade_TopLoadBeam',(12,2.23,7.10),(19.6,.49,.50),con)
block('MainRoof',(12,11.87,7.25),(19.60,19.44,.28),con)
for x,z in ((5.2,4.19),(16.6,4.10)):
 block('AddOnBalcony_SeatedSlab',(x,1.50,z),(3.96,1.45,.19),con)
 for s in (-1,1):
  rod('BalconyCorbel',(x+s*1.63,2.24,z-.63),(x+s*1.63,.91,z-.06),.058,met)
  rod('BalconyRail_Stanchion',(x+s*1.82,.87,z),(x+s*1.82,.87,z+1.03),.027,met)
 rod('BalconyRail_Top',(x-1.82,.87,z+1.03),(x+1.82,.87,z+1.03),.034,met)
 block('BackWallOutdoorAC',(x+.65,2.02,5.42),(.92,.38,.55),pan)
 for j in range(8):block('AC_DrainFacingLouvers',(x+.65,1.813,5.23+j*.047),(.76,.035,.025),met)
for i in range(3):
 pts=[(3.5+j*.60,1.79-i*.043,6.61-.62*math.sin(j*math.pi/28)-.15*i) for j in range(29)]
 for a,b in zip(pts,pts[1:]):rod('FacadeSupportedDrops',a,b,.017,met)
block('Blade_DeadRepairedCase',(6.19,1.61,3.98),(.13,.73,1.52),met)
for j in range(4):
 z=3.53+j*.23
 rod('Blade_InventedMark',(6.115,1.42,z),(6.115,1.66,z+.095),.017,pan)
block('OnlyWarmPractical_CagedHousing',(8.34,11.62,3.17),(.66,.25,.18),met)
block('OnlyWarmPractical_Emitter',(8.34,11.62,3.059),(.46,.14,.03),pale)
marker('Backstock_SparsePaleYellow',(8.34,11.62,3.02),'emitter')

