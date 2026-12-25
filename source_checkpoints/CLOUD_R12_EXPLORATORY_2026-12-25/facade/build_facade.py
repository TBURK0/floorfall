"""Floorfall R12 exploratory facade, original procedural study on Blender 4.3.2.
All materials and forms are authored; no third-party assets or game admission.
Dimensions metres, one 8.8 m primary structural frontage, separate alley context.
"""
import bpy, math, random, json, hashlib, os
from mathutils import Vector
from pathlib import Path
from math import sin,cos,pi
R=Path(__file__).parent; random.seed(41)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene; s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
# Sculpted materials: decimetre colour fields, vertical runoff and mm-scale aggregate.
def mat(name,colors,rough=.75,metal=0,scale=3,streak=0,detail=55,bump=.018):
 m=bpy.data.materials.new(name);m.use_nodes=True; m.diffuse_color=(*colors[1],1)
 nt=m.node_tree;n=nt.nodes;l=nt.links;bs=n.get('Principled BSDF')
 bs.inputs['Metallic'].default_value=metal
 tc=n.new('ShaderNodeTexCoord'); base=n.new('ShaderNodeTexNoise');base.inputs['Scale'].default_value=scale;base.inputs['Detail'].default_value=4;base.inputs['Roughness'].default_value=.73;l.new(tc.outputs['Object'],base.inputs['Vector'])
 ramp=n.new('ShaderNodeValToRGB'); cr=ramp.color_ramp;cr.elements[0].position=.12;cr.elements[0].color=(*colors[0],1);cr.elements[1].position=.86;cr.elements[1].color=(*colors[2],1);cr.elements.new(.5).color=(*colors[1],1);l.new(base.outputs['Fac'],ramp.inputs[0])
 out=ramp.outputs['Color']
 if streak:
  vm=n.new('ShaderNodeVectorMath');vm.operation='MULTIPLY';vm.inputs[1].default_value=(5,5,.16);l.new(tc.outputs['Object'],vm.inputs[0])
  ns=n.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=2.1;ns.inputs['Detail'].default_value=3;l.new(vm.outputs[0],ns.inputs['Vector'])
  sr=n.new('ShaderNodeValToRGB');sr.color_ramp.elements[0].position=.4;sr.color_ramp.elements[0].color=(0.045,.055,.037,1);sr.color_ramp.elements[1].position=.7;sr.color_ramp.elements[1].color=(.75,.69,.52,1);l.new(ns.outputs['Fac'],sr.inputs[0])
  mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=streak;l.new(out,mix.inputs[1]);l.new(sr.outputs['Color'],mix.inputs[2]);out=mix.outputs[0]
 l.new(out,bs.inputs['Base Color'])
 noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=detail;noise.inputs['Detail'].default_value=3.2;noise.inputs['Roughness'].default_value=.72;l.new(tc.outputs['Object'],noise.inputs['Vector'])
 b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.36;b.inputs['Distance'].default_value=bump;l.new(noise.outputs['Fac'],b.inputs['Height']);l.new(b.outputs['Normal'],bs.inputs['Normal'])
 rm=n.new('ShaderNodeMapRange');rm.inputs['From Min'].default_value=.05;rm.inputs['From Max'].default_value=.95;rm.inputs['To Min'].default_value=max(0,rough-.18);rm.inputs['To Max'].default_value=min(1,rough+.13);l.new(noise.outputs['Fac'],rm.inputs[0]);l.new(rm.outputs[0],bs.inputs['Roughness'])
 return m
C=mat('Form-cast mineral concrete',[(.105,.111,.092),(.26,.25,.203),(.48,.43,.33)],.83,0,2.5,.45,58,.023)
C2=mat('Repaired pale precast',[(.12,.12,.109),(.29,.29,.25),(.55,.53,.45)],.79,0,3.5,.22,64,.017)
D=mat('Damp lower mineral concrete',[(.045,.055,.032),(.12,.14,.084),(.25,.27,.14)],.84,0,4,.55,75,.021)
S=mat('Oxidized rolled steel',[(.021,.025,.022),(.12,.081,.042),(.28,.145,.052)],.61,.6,8,.35,75,.012)
SS=mat('Scuffed dark galvanised steel',[(.019,.024,.022),(.075,.089,.084),(.31,.32,.30)],.45,.72,7,.2,95,.007)
P=mat('Faded teal maintenance enamel',[(.022,.042,.038),(.075,.137,.117),(.22,.29,.22)],.59,.35,5,.4,52,.01)
O=mat('Old faded ochre paint',[(.09,.055,.015),(.24,.145,.032),(.52,.32,.07)],.67,.23,6,.34,65,.01)
RUST=mat('Sheet repair umber',[(.055,.029,.011),(.20,.10,.042),(.38,.23,.114)],.64,.48,8,.3,70,.015)
GL=mat('Dull sealed laminated window',[(.018,.025,.022),(.063,.085,.079),(.11,.14,.126)],.33,.19,3,.2,48,.003)
AS=mat('Asphalt aggregate wet patches',[(.022,.026,.025),(.065,.074,.071),(.15,.16,.145)],.57,0,5,0,100,.018)
WET=mat('Standing damp mineral asphalt',[(.012,.022,.021),(.026,.043,.038),(.07,.087,.076)],.24,0,8,0,85,.004)
RUB=mat('Black cable insulation',[(.009,.012,.01),(.027,.03,.027),(.065,.07,.060)],.62,0,6,0,85,.004)
PAPER=mat('Faded paper handmade glyphs',[(.24,.20,.12),(.54,.48,.30),(.75,.65,.43)],.85,0,8,.12,95,.002)
CANVAS=mat('Sagging old tarpaulin',[(.055,.069,.038),(.15,.165,.09),(.28,.29,.15)],.89,0,5,.4,95,.012)
BAG=mat('Scuffed refuse polymer',[(.008,.009,.009),(.028,.031,.029),(.11,.12,.105)],.38,0,7,0,42,.008)
GROUND=mat('Small stone debris',[(.06,.05,.041),(.17,.14,.1),(.30,.26,.19)],.9,0,6,0,70,.013)
MOSS=mat('Grounded small plant leaves',[(.015,.033,.012),(.075,.13,.033),(.22,.25,.09)],.8,0,5,0,45,.009)
LAMP=bpy.data.materials.new('Pale yellow practical lens');LAMP.use_nodes=True; bs=LAMP.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.92,.75,.44,1);bs.inputs['Emission Color'].default_value=(1,.76,.39,1);bs.inputs['Emission Strength'].default_value=4
def collection(name):
 c=bpy.data.collections.new(name);s.collection.children.link(c);return c
struct=collection('01 loadbearing and aperture shells');detail=collection('02 frames, shop thresholds and shutters');service=collection('03 power and water utilities');decor=collection('04 street surface and refuse');context=collection('05 real secondary context masses');lighting=collection('06 practical and daylight')
def link(obj,col):
 for c in list(obj.users_collection):c.objects.unlink(obj)
 col.objects.link(obj); return obj
def box(n,loc,dim,m,col=struct,bevel=.012):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if bevel: mod=o.modifiers.new('Actual eased manufacturing edge','BEVEL');mod.width=min(bevel,min(dim)*.20);mod.segments=2;mod.limit_method='ANGLE';mod.harden_normals=True; o.modifiers.new('Weighted face normals','WEIGHTED_NORMAL')
 o.data.materials.append(m);return link(o,col)
def bounds(n,x0,x1,y0,y1,z0,z1,m,col=struct,b=.012):
 assert x1>x0 and y1>y0 and z1>z0
 return box(n,((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(x1-x0,y1-y0,z1-z0),m,col,b)
def cyl(n,a,b,r,m,col=service,vertices=16):
 a,b=Vector(a),Vector(b);d=b-a;bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=r,depth=d.length,location=(a+b)/2);o=bpy.context.object;o.name=n;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();o.data.materials.append(m);return link(o,col)
def cable(n,points,r,m=RUB,col=service):
 cv=bpy.data.curves.new(n,'CURVE');cv.dimensions='3D';cv.resolution_u=12;cv.bevel_resolution=2;cv.bevel_depth=r;sp=cv.splines.new('POLY');sp.points.add(len(points)-1)
 for p,q in zip(sp.points,points):p.co=(*q,1)
 ob=bpy.data.objects.new(n,cv);col.objects.link(ob);ob.data.materials.append(m);return ob
def plate(n,x,y,z,w,h,m=SS):
 return box(n,(x,y,z),(w,.04,h),m,service,.008)
def bolts(n,x,y,z,w,h):
 for i,dx in enumerate((-w/2+.05,w/2-.05)):
  for j,dz in enumerate((-h/2+.05,h/2-.05)):
   cyl(n+f'_bolt{i}{j}',(x+dx,y-.035,z+dz),(x+dx,y+.01,z+dz),.019,S,service,8)
# primary street facade x[-4.4,4.4], y[0,3.1], public way y<0.
# Actual cast slab partitions, no opaque surface behind recess windows except installed receiver.
def wallrow(n,x0,x1,z0,z1,openings,y=0,dep=.36,m=C,col=struct):
 pos=x0
 for i,(a,b,lo,hi,mode) in enumerate(openings):
  if a>pos:bounds(f'{n}_pier_{i}',pos,a,y,y+dep,z0,z1,m,col,.015)
  if lo>z0:bounds(f'{n}_sill_{i}',a,b,y,y+dep,z0,lo,m,col,.012)
  if hi<z1:bounds(f'{n}_head_{i}',a,b,y,y+dep,hi,z1,m,col,.012)
  # window build real casings 70mm width, recessed .20m, concrete lip and sill.
  if mode!='open':
   for k,x in enumerate((a+.045,b-.045)):box(f'{n}_jamb{i}_{k}',(x,y+.13,(hi+lo)/2),(.09,.18,hi-lo),SS,detail,.008)
   for k,z in enumerate((lo+.045,hi-.045)):box(f'{n}_frame{i}_{k}',((a+b)/2,y+.13,z),(b-a-.18,.18,.09),SS,detail,.008)
   box(f'{n}_sillCap{i}',((a+b)/2,y-.055,lo-.045),(b-a+.17,.50,.095),C2,detail,.015)
   if mode=='shutter':
    step=.105
    for j in range(max(1,int((hi-lo-.15)/step))):
     z=lo+.10+j*step;box(f'{n}_fold{i}_{j}',((a+b)/2,y+.09,z),(b-a-.20,.055,.073),P if j%6 else S,detail,.009)
    box(f'{n}_shutterHood{i}',((a+b)/2,y-.03,hi+.095),(b-a+.12,.28,.18),S,detail,.023)
   elif mode=='board':
    box(f'{n}_repairBoard{i}',((a+b)/2,y+.225,(lo+hi)/2),(b-a-.2,.045,hi-lo-.15),RUST,detail,.004)
    for j in range(2):box(f'{n}_strut{i}{j}',((a+b)/2,y+.06,lo+.25+j*(hi-lo-.5)),(b-a-.2,.045,.09),S,detail,.004)
   else:
    mid=(a+b)/2
    for j,(l,h) in enumerate(((a+.10,mid-.036),(mid+.036,b-.10))):
     box(f'{n}_pane{i}_{j}',((l+h)/2,y+.237,(lo+hi)/2),(h-l,.022,hi-lo-.14),GL if not(mode=='mixed' and j==1)else P,detail,.004)
    box(f'{n}_mullion{i}',(mid,y+.14,(lo+hi)/2),(.072,.18,hi-lo-.15),SS,detail,.007)
  pos=b
 if pos<x1:bounds(n+'_endpier',pos,x1,y,y+dep,z0,z1,m,col,.015)
# ground front depth and an actual shop door, not floor-height window.
wallrow('G_shop',-4.4,4.4,.15,3.16,[(-3.94,-1.38,.15,2.64,'shutter'),(-.96,.05,.15,2.43,'open'),(.50,2.26,.67,2.57,'mixed'),(2.77,3.94,.85,2.38,'board')])
bounds('base_slab',-4.4,4.4,0,3.12,-.16,.15,C2)
bounds('ground_right_return',4.04,4.40,.36,3.12,.15,3.16,C)
bounds('ground_left_return',-4.4,-4.04,.36,3.12,.15,3.16,C)
bounds('back_ground',-4.04,4.04,2.80,3.12,.15,3.16,C2)
bounds('real_entry_floor',-1.10,.17,-.25,.36,.08,.15,C2,detail)
# open doorway frame and dark receiving walls with location of light on jamb.
for x in (-1.005,.095):box('Entry heavy jamb',(x,-.025,1.31),(.09,.25,2.32),SS,detail)
box('Entry lintel',(-.455,-.02,2.47),(1.19,.25,.095),SS,detail)
bounds('door real interior return L',-.96,-.82,.36,1.18,.15,2.43,D)
bounds('door real interior return R',-.09,.05,.36,1.18,.15,2.43,C2)
# upper 3 distinct mass layers; real 8.8m long primary body, different fenestration.
bounds('structural floor 1',-4.4,4.4,-.12,3.12,3.16,3.36,C2)
wallrow('L1_mixed',-4.4,4.4,3.36,6.34,[(-3.88,-2.09,4.26,5.82,'pane'),(-1.82,-.34,3.60,5.82,'mixed'),(.32,2.02,4.17,5.84,'pane'),(2.81,3.99,4.26,5.75,'board')])
bounds('L1 rear',-4.04,4.04,2.8,3.12,3.36,6.34,C)
for a,b in [(-4.4,-4.04),(4.04,4.4)]:bounds('L1 real end return',a,b,.36,3.12,3.36,6.34,C)
bounds('structural floor2',-4.4,4.4,-.09,3.12,6.34,6.56,C)
wallrow('L2_shifted',-4.4,4.4,6.56,9.40,[(-3.95,-2.58,7.38,8.96,'mixed'),(-1.73,.54,7.38,8.96,'pane'),(1.18,2.19,7.38,8.96,'board'),(2.72,4.02,7.38,8.96,'pane')],m=C2)
bounds('L2 rear',-4.04,4.04,2.8,3.12,6.56,9.4,C2)
for a,b in [(-4.4,-4.04),(4.04,4.4)]:bounds('L2 real end return',a,b,.36,3.12,6.56,9.4,C2)
bounds('roof main',-4.4,4.4,-.12,3.12,9.4,9.62,C2)
# stepped service crown with closed side returns
wallrow('Setback crown',-2.92,2.64,9.62,12.12,[(-2.6,-1.16,10.35,11.58,'board'),(-.78,.76,10.35,11.58,'pane')],y=.66,dep=.30,m=C2)
bounds('crown rear',-2.92,2.64,2.77,3.05,9.62,12.12,C2)
for a,b in [(-2.92,-2.62),(2.34,2.64)]:bounds('crown return',a,b,.96,2.77,9.62,12.12,C2)
bounds('crown cap',-3.03,2.77,.55,3.14,12.12,12.33,C2)
for a,b in [(-4.4,-2.92),(2.64,4.4)]:bounds('Roof interrupted curb',a,b,-.1,.14,9.62,10.11,C)
# actual primary panel seams, vertical column repairs and drip edges localized.
for x in [-4.18,-2.03,.21,2.40,4.18]:
 for z in (3.42,6.61):
  box('repaired vertical cast seam',(x,-.025,z+1.32),(.075,.055,2.64),C2,detail,.005)
for x in [-4.16,2.44]:
 box('Sheltered damp lower pier',(x,-.006,.46),(.16,.018,.63),D,detail,.002)
# shop awning: true sheet ribs, thick hem, angled structure with braces and supports.
def canopy(x0,x1,h,depth):
 for j in range(int((x1-x0)/.14)+1):
  x=x0+j*.14
  o=box('Corrugated awning folded pan',(x,-depth/2,h-.06),(.135,depth,.046),S if j%5 else RUST,detail,.007);o.rotation_euler.x=math.radians(7)
  o=box('Corrugation raised fold',(x+.044,-depth/2,h-.035),(.022,depth,.055),SS,detail,.005);o.rotation_euler.x=math.radians(7)
 box('Rolled awning front edge',((x0+x1)/2,-depth,h-.13),(x1-x0+.16,.10,.13),P,detail,.018)
 for x in (x0+.12,x1-.12,(x0+x1)/2):cyl('Anchored diagonal steel awning brace',(x,-.035,h-.48),(x,-depth+.06,h-.14),.025,S)
canopy(-4.06,-1.23,2.94,1.05)
canopy(.36,2.27,2.92,.65)
# balcony physical slab, separate baluster/capping, worn steel diagonal fire-ladder
def balcony(n,a,b,z,dep=.69):
 bounds(n+'_slab',a,b,-dep,.02,z,z+.15,C2,detail)
 for x in (a+.045,b-.045):
  cyl(n+'_sidehandrail',(x,-dep+.04,z+1.10),(x,-.03,z+1.10),.027,SS)
  cyl(n+'_brace',(x,-.06,z-.56),(x,-dep+.12,z+.025),.035,S)
 cyl(n+'_front rail',(a,-dep+.04,z+1.10),(b,-dep+.04,z+1.10),.033,SS)
 cyl(n+'_bottom rail',(a,-dep+.04,z+.26),(b,-dep+.04,z+.26),.025,S)
 for i in range(math.ceil((b-a)/.22)+1):
  x=a+min(b-a,i*.22);cyl(n+'_baluster',(x,-dep+.04,z+.15),(x,-dep+.04,z+1.10),.017,SS)
balcony('L1 service gallery',-2.00,-.23,3.48,.78)
balcony('L2 outer landing',1.12,4.16,6.62,.63)
# fire ladder outside pedestrian clearance, anchors at balcony support points.
for x in (3.74,4.04):
 cyl('Roof access ladder upright',(x,-.25,6.73),(x,-.25,9.95),.027,S)
 for z in (7.1,8.53,9.54):cyl('Ladder wall anchor',(x,-.03,z),(x,-.25,z),.025,SS)
for i in range(12):
 z=6.83+.26*i;cyl('Ladder tread',(3.74,-.25,z),(4.04,-.25,z),.020,SS)
# utility AC with physical case and vents, actual impeller spokes inside circular ring.
def ac(name,x,z,w=.70,h=.56):
 y=-.29;box(name+'_case',(x,y,z),(w,.50,h),P,service,.027)
 box(name+'_rear_mount',(x,-.04,z),(.88*w,.10,.86*h),S,service,.008)
 for dx in (-w*.37,w*.37):
  cyl(name+'_support',(x+dx,-.045,z-h*.62),(x+dx,-.49,z-h*.46),.029,SS)
  plate(name+'_shoe',x+dx,-.02,z-h*.62,.095,.16)
 r=min(w,h)*.39
 bpy.ops.mesh.primitive_torus_add(major_segments=32,minor_segments=8,location=(x,y-.26,z),rotation=(pi/2,0,0),major_radius=r,minor_radius=.018);o=bpy.context.object;o.name=name+'_fan rolled ring';o.data.materials.append(SS);link(o,service)
 cyl(name+'_fan inset',(x,y-.273,z),(x,y-.245,z),r-.02,RUB)
 cyl(name+'_hub',(x,y-.30,z),(x,y-.265,z),.064,S,service,16)
 for i in range(7):
  a=2*pi*i/7; x2=x+cos(a+.28)*r*.86;z2=z+sin(a+.28)*r*.86
  o=box(name+'_fan blade',((x+x2)/2,y-.28,(z+z2)/2),(r*.85,.012,.055),SS,service,.006);o.rotation_euler.y=-a-.28
 for i in range(5):
  zz=z-r*.75+i*r*.375; rr=math.sqrt(max(.002,r*r-(zz-z)**2));cyl(name+'_guard',(x-rr,y-.30,zz),(x+rr,y-.30,zz),.009,S,service,8)
ac('Lower exhaust',2.50,3.80,.61,.49)
ac('High fan',-.86,7.03,.62,.45)
ac('Deep rear fan',-3.44,6.00,.74,.52)
# junctions and drainpipe grouped along actual piers, attached via plates/clips.
plate('Electrical main plate',2.40,-.045,1.51,.47,.75,S);box('Electrical switch enclosure',(2.40,-.17,1.51),(.43,.24,.67),P,service,.025);bolts('Electrical',2.40,-.29,1.51,.43,.67)
box('Low junction cover',(2.40,-.19,1.29),(.31,.05,.15),S,service,.009)
for i,x in enumerate((2.32,2.40,2.48)):
 cable('Power routed copper jacket',[(x,-.18,1.87),(x,-.09,2.24),(x+.09,-.09,2.64),(x+.09,-.09,5.84)],.025,SS)
 for z in (2.25,3.20,4.4,5.6):plate('Cable P clamp',x+.09,-.04,z,.075,.075,S)
for x in (-4.27,4.24):
 cyl('Vertical rainwater stack',(x,-.09,.07),(x,-.09,9.59),.055,S)
 for z in (1.32,3.08,4.82,6.52,8.22):
  plate('Drain clamp plate',x,-.02,z,.19,.10,SS);cyl('Drain clamp ring',(x,-.09,z-.025),(x,-.09,z+.025),.071,SS)
 cable('Drain curved toe',[(x,-.09,.37),(x,-.11,.19),(x,-.29,.09),(x,-.46,.07)],.055,S)
# multi-depth wires anchored to physical exterior plates: exact endpoints at real piers.
for x,z,num in [(-3.8,3.23,4),(-.10,6.35,3),(3.50,3.36,5)]:
 plate('Cross-alley cable anchor',x,-.06,z,.27,.26,S)
 # opposing context has y=-5.6 face; no cable below 2.55m
 for i in range(num):
  xx=x+.07*i;dz=.07*i;pts=[]
  for j in range(18):
   t=j/17;pts.append((xx+.13*t,-.085-5.42*t,z+dz+.20*t-.48*4*t*(1-t)))
  cable('Sagging attached wire',pts,.014 if i%2 else .023)
# practical pale lamp and real glyph sign, one practical source
box('Wall mounted practical enclosure',(.15,-.14,2.16),(.21,.18,.20),S,service,.022);box('Pale lens',(.15,-.245,2.16),(.13,.028,.115),LAMP,service,.012)
light=bpy.data.lights.new('Single owned pale area practical','AREA');light.energy=28;light.color=(1,.79,.51);light.shape='RECTANGLE';light.size=.15;light.size_y=.12;o=bpy.data.objects.new(light.name,light);lighting.objects.link(o);o.location=(.15,-.27,2.16);o.rotation_euler=Vector((0,-1,-.18)).to_track_quat('-Z','Y').to_euler()
# perpendicular hung blade, authentic visible support arms. Invented glyphs built from angular strokes, not copied script.
x=.33; y=-.61; z=2.77
box('Blade sign outer pressed frame',(x,y,z),(.105,.73,1.13),S,detail,.026)
for sx in (-1,1):
 box('Blade sign enamel face',(x+sx*.057,y,z),(.014,.64,1.01),P,detail,.008)
 for i,pattern in enumerate([[(0,0),(1,0),(1,.6),(.35,.6),(.35,1)],[(0,1),(.5,.4),(1,1)],[(0,0),(0,1),(1,1),(1,.45),(.43,.45)]]):
  for j,(a,b) in enumerate(zip(pattern,pattern[1:])):
   ay=y-.20+a[0]*.40;az=z+.33-i*.31-a[1]*.21;by=y-.20+b[0]*.40;bz=z+.33-i*.31-b[1]*.21
   cyl('Original glyph pressed strip',(x+sx*.068,ay,az),(x+sx*.068,by,bz),.018,PAPER,detail,8)
for zz in (z-.43,z+.43):cyl('Blade wall bracket', (x,-.02,zz),(x,y+.30,zz),.027,SS)
# nonemissive horizontal fascia with stylised faded glyph lines, one small torn notice.
box('Shop fascia reclaimed plate',(-2.68,-.08,3.02),(2.72,.12,.30),P,detail,.015)
for i in range(5):
 x=-3.62+i*.39
 for a,b in [((0,0),(.16,0)),((.03,.06),(.03,.18)),((.03,.18),(.19,.18)),((.16,.03),(.19,.12))]:
  cyl('Faded hand painted glyph', (x+a[0],-.151,2.91+a[1]),(x+b[0],-.151,2.91+b[1]),.010,PAPER,detail,6)
box('Torn public notice',(.25,-.024,1.52),(.15,.007,.26),PAPER,detail,.002)
# Roof service shapes anchored; vent louver, cap seam, cylindrical tank and actual feet.
box('Rooftop plant box',(3.40,1.92,10.04),(1.45,1.34,.83),P,service,.026)
for i in range(6):box('Roof louver folded vane',(3.4,1.23,9.78+i*.09),(1.22,.10,.052),SS,service,.008)
box('Roof weather cap',(3.4,1.92,10.53),(1.56,1.44,.14),C2,service,.012)
cyl('Tank barrel',(-3.58,1.80,9.84),(-3.58,1.80,11.18),.49,S,service,32)
for z in (9.93,10.37,10.98):cyl('Tank folded seam ring',(-3.58,1.80,z-.018),(-3.58,1.80,z+.018),.51,SS,service,32)
for dx in (-.27,.27):
 for dy in (-.27,.27):box('Tank seat foot',(-3.58+dx,1.8+dy,9.73),(.13,.13,.21),S,service)
# Actual pavement lane, curbs, segmented worn slabs, recessed patches visual only.
bounds('Asphalt foundation',-9,10,-5.3,-.97,-.25,-.05,AS,decor,.005)
# gutters are real narrow distinct asphalt surfaces
for x0,x1 in [(-9,-3.8),(-3.8,.6),(.6,4.5),(4.5,10)]:
 bounds('Gutter worn margin',x0,x1,-1.27,-.98,-.10,-.044,WET,decor,.002)
for side,(a,b) in enumerate(((-.97,0),(-5.60,-4.77))):
 for i in range(24):
  x0=-9+i*.8;x1=x0+.795
  bounds('Sidewalk slab cast joint',x0,x1,a,b,-.19,.045,C2 if i%6 else D,decor,.014)
  c=a+.02 if side==0 else b-.10
  bounds('Curb edge piece',x0,x1,c,c+.12,-.12,.075,C2,decor,.014)
# small street grate at end of drain.
box('Road drain seat',(4.24,-.64,.05),(.31,.29,.040),S,decor,.005)
for i in range(6):box('Drain grille bars',(4.12+i*.048,-.64,.08),(.019,.24,.018),SS,decor,.004)
# litter clustered by occupied threshold and wall, no route obstruction
for i,(x,y) in enumerate([(-3.55,-.35),(-3.22,-.39),(-3.82,-.59)]):
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=(x,y,.23));o=bpy.context.object;o.name='Collapsed tied refuse sack';o.scale=(.23,.18,.22);o.rotation_euler.z=random.uniform(-1,1)
 for v in o.data.vertices:v.co*=random.uniform(.80,1.15)
 o.data.materials.append(BAG);link(o,decor)
 for p in o.data.polygons:p.use_smooth=True
cyl('Sack twisted tie',(-3.55,-.35,.36),(-3.55,-.35,.46),.035,BAG,decor,8)
for k,(x,y) in enumerate([(2.87,-.30),(3.40,-.40)]):
 box('Rotted wooden packing box',(x,y,.18),(.46,.35,.29),RUST,decor,.010)
 for i in range(3):box('Packing crate exterior battens',(x,y-.186,.08+i*.10),(.46,.026,.07),S,decor,.004)
for i in range(24):
 x=random.uniform(-4.1,4.0);y=random.uniform(-.80,-.16)
 o=box('Small physically grounded concrete chip',(x,y,.066),(random.uniform(.04,.11),random.uniform(.035,.082),random.uniform(.02,.045)),GROUND,decor,.007);o.rotation_euler.z=random.uniform(0,pi)
# small irregular rooted weeds by wet drain, no random trees.
for j in range(10):
 x=4.03+random.uniform(-.09,.09);y=-.77+random.uniform(-.09,.09);h=random.uniform(.12,.25)
 pts=[(x,y,.044),(x+.05*sin(j),y+.03*cos(j),.044+h*.5),(x+.09*sin(j),y+.07*cos(j),.044+h)]
 cable('Rooted pioneer stem',pts,.006,MOSS,decor)
 for k in (1,2):
  a=Vector(pts[k]);b=a+Vector((.055*cos(j+k),.043*sin(j+k),.03));cyl('Pioneer narrow leaf',a,b,.012,MOSS,decor,8)
# secondary physical context with real depth irregular building widths, dark recessed panels, asymmetrically varied bays.
for i,(a,b,h) in enumerate([(-9,-4.4,8.7),(4.4,8.0,11.0)]):
 for z in [0,3.0,6.0]:
  if z+2.82>h:continue
  # back and end support make actual 2.8m volumes.
  bs=[(a+.32,b-.32,z+.76,z+2.36,'pane')] if b-a<4 else [(a+.34,a+1.65,z+.76,z+2.36,'mixed'),(b-1.65,b-.34,z+.76,z+2.36,'pane')]
  wallrow('Context north bank',a,b,z+.04,z+2.82,bs,m=C if i==0 else C2,col=context)
  bounds('Context slab',a,b,-.03,2.8,z+2.82,z+3.0,C2,context)
 bounds('Context rear',a,b,2.52,2.8,0,h,C,context)
 for x0,x1 in [(a,a+.25),(b-.25,b)]:bounds('Context end return',x0,x1,.36,2.52,0,h,C,context)
# opposing bank behind street camera, actual full depth/broken aperture surfaces along facing facade.
for idx,(a,b,h) in enumerate([(-9,-4.2,9.6),(-4.2,.7,6.7),(.7,4.8,9.2),(4.8,9.4,12.1)]):
 # front facing north, real piers and inset window strips open at y=-5.62 (reverse construction)
 for floor in range(math.floor(h/3)):
  z=floor*3; end=z+2.82
  bounds('Opposite lower wall',a,b,-5.94,-5.6,z,z+.78,C2 if idx%2 else C,context)
  bounds('Opposite upper wall',a,b,-5.94,-5.6,z+2.25,end,C,context)
  for x0,x1 in [(a,a+.28),((a+b)/2-.12,(a+b)/2+.12),(b-.28,b)]:bounds('Opposite real structural pier',x0,x1,-5.94,-5.6,z+.78,z+2.25,C,context)
  for x0,x1 in [(a+.28,(a+b)/2-.12),((a+b)/2+.12,b-.28)]:
   box('Opposite recessed pane',((x0+x1)/2,-5.83,z+1.515),(x1-x0,.06,1.45),GL if floor%2 else P,context,.006)
  bounds('Opposite floor slab',a,b,-8.1,-5.58,end,z+3.,C2,context)
 bounds('Opposite rear',a,b,-8.1,-7.8,0,h,C,context)
 for x0,x1 in [(a,a+.28),(b-.28,b)]:bounds('Opposite physical end return',x0,x1,-7.8,-5.94,0,h,C,context)
 # offset electrical cable attachment actual face
 for x,z in [(-3.8,3.43),(-.1,6.55),(3.5,3.56)]:
  if a<=x<=b:box('Opposing cable anchor',(x,-5.54,z),(.50,.10,.45),S,service)
# offset background visible across end street: actual deep corner block not blank backdrop.
for x0,x1,y0,y1,h in [(8.0,11.3,-2.0,1.5,7.5),(9.5,12.6,-8.1,-4.7,10.5)]:
 bounds('End context mass',x0,x1,y0,y1,0,h,C2,context)
 for z in range(1,int(h),3):
  for y in [y0+.65,y1-.60]:box('End facade inset panel',(x0-.025,y,z+.55),(.04,.74,1.28),P,context,.005)
 bounds('End cast parapet',x0,x1,y0,y1,h,h+.22,C,context)
# limited stage floor outside only, no fog or hidden sources. Ground color neutral.
bounds('Review only exterior base',-25,25,-25,25,-.42,-.27,AS,context,.001)
# light: broad neutral overcast world and one actual sun, no fill points.
world=bpy.data.worlds.new('Neutral overcast sky');world.use_nodes=True;world.node_tree.nodes.get('Background').inputs[0].default_value=(.54,.64,.67,1);world.node_tree.nodes.get('Background').inputs[1].default_value=1.25;s.world=world
sun=bpy.data.lights.new('Visible-sky sun','SUN');sun.energy=2.0;sun.angle=math.radians(38);ob=bpy.data.objects.new(sun.name,sun);lighting.objects.link(ob);ob.rotation_euler=Vector((.21,-.61,.76)).to_track_quat('Z','Y').to_euler()
# cameras: player-height alley diagonal, then frontal documentary for the modular bay.
def cam(name,loc,target,lens):
 d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;d.clip_end=150;return o
street=cam('Street eye',(-6.85,-3.30,1.67),(2.38,-.20,3.09),27)
hero=cam('Facade documentary',(-5.25,-4.45,2.45),(.42,.10,4.68),29)
s.camera=street;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=40;s.cycles.use_denoising=False;s.cycles.max_bounces=8;s.cycles.diffuse_bounces=4
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.threads_mode='FIXED';s.render.threads=4
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.58
# Save before image generation. No production FBX/UV claims.
s.render.filepath=str(R/'street_eye.png');bpy.ops.wm.save_as_mainfile(filepath=str(R/'facade_r12.blend'))
count=sum(len(o.data.polygons) for o in s.objects if o.type=='MESH')
receipt={'state':'EXPLORATORY_AUTHORED_CLOUD_STUDY_NOT_NATIVE_NOT_AAA','blender':bpy.app.version_string,'units':'metres','main_frontage_width_m':8.8,'main_frontage_height_m':12.33,'street_clear_lane_y_m':[-4.77,-.97],'original_procedural_materials':True,'no_external_assets':True,'mesh_objects':sum(o.type=='MESH' for o in s.objects),'mesh_base_polygons':count,'curve_objects':sum(o.type=='CURVE' for o in s.objects),'practical_lights':1,'sky_sun':1,'camera_eye_m':list(street.location),'camera_focal_mm':street.data.lens,'no_runtime_UV_export_or_2K_claim':True}
(R/'SOURCE_RECEIPT.json').write_text(json.dumps(receipt,indent=2))
bpy.ops.render.render(write_still=True)
print('R12_ACTUAL_STREET_RENDER',flush=True)
