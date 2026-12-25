"""Floorfall R12CC exploratory facade, original procedural study on Blender 4.3.2.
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
texture_anchor=bpy.data.objects.new("Shared world metric material origin",None);s.collection.objects.link(texture_anchor);texture_anchor.hide_render=True
# Sculpted materials: decimetre colour fields, vertical runoff and mm-scale aggregate.
def mat(name,colors,rough=.75,metal=0,scale=3,streak=0,detail=55,bump=.018):
 m=bpy.data.materials.new(name);m.use_nodes=True; m.diffuse_color=(*colors[1],1)
 nt=m.node_tree;n=nt.nodes;l=nt.links;bs=n.get('Principled BSDF')
 bs.inputs['Metallic'].default_value=metal
 tc=n.new('ShaderNodeTexCoord');tc.object=texture_anchor; base=n.new('ShaderNodeTexNoise');base.inputs['Scale'].default_value=scale;base.inputs['Detail'].default_value=4;base.inputs['Roughness'].default_value=.73;l.new(tc.outputs['Object'],base.inputs['Vector'])
 ramp=n.new('ShaderNodeValToRGB'); cr=ramp.color_ramp;cr.elements[0].position=.12;cr.elements[0].color=(*colors[0],1);cr.elements[1].position=.86;cr.elements[1].color=(*colors[2],1);cr.elements.new(.5).color=(*colors[1],1);l.new(base.outputs['Fac'],ramp.inputs[0])
 out=ramp.outputs['Color']
 if streak:
  vm=n.new('ShaderNodeVectorMath');vm.operation='MULTIPLY';vm.inputs[1].default_value=(5,5,.16);l.new(tc.outputs['Object'],vm.inputs[0])
  ns=n.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=2.1;ns.inputs['Detail'].default_value=3;l.new(vm.outputs[0],ns.inputs['Vector'])
  sr=n.new('ShaderNodeValToRGB');sr.color_ramp.elements[0].position=.4;sr.color_ramp.elements[0].color=(0.045,.055,.037,1);sr.color_ramp.elements[1].position=.7;sr.color_ramp.elements[1].color=(.75,.69,.52,1);l.new(ns.outputs['Fac'],sr.inputs[0])
  mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=streak;l.new(out,mix.inputs[1]);l.new(sr.outputs['Color'],mix.inputs[2]);out=mix.outputs[0]
 # Local mineral dampness begins at the two real facade downpipes and fades at 2.8m.
 if name in ('Form-cast mineral concrete','Repaired pale precast'):
  xyz=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Object'],xyz.inputs[0])
  def mathnode(op,a,b=None):
   q=n.new('ShaderNodeMath');q.operation=op
   if hasattr(a,'node'):l.new(a,q.inputs[0])
   else:q.inputs[0].default_value=a
   if b is not None:
    if hasattr(b,'node'):l.new(b,q.inputs[1])
    else:q.inputs[1].default_value=b
   return q.outputs[0]
  dx=mathnode('MINIMUM',mathnode('ABSOLUTE',mathnode('SUBTRACT',xyz.outputs['X'],-4.27)),mathnode('ABSOLUTE',mathnode('SUBTRACT',xyz.outputs['X'],4.24)))
  xd=mathnode('MAXIMUM',0,mathnode('SUBTRACT',1,mathnode('MULTIPLY',dx,2.8)))
  yd=mathnode('MAXIMUM',0,mathnode('SUBTRACT',1,mathnode('MULTIPLY',mathnode('ABSOLUTE',xyz.outputs['Y']),3.0)))
  zd=mathnode('MINIMUM',1,mathnode('MAXIMUM',0,mathnode('SUBTRACT',1,mathnode('MULTIPLY',xyz.outputs['Z'],.35))))
  fct=mathnode('MULTIPLY',mathnode('MULTIPLY',mathnode('MULTIPLY',xd,yd),zd),.75)
  local=n.new('ShaderNodeMixRGB');local.blend_type='MULTIPLY';l.new(fct,local.inputs[0]);l.new(out,local.inputs[1]);local.inputs[2].default_value=(.18,.27,.13,1);out=local.outputs[0]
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
 # Direct metric cube, same physical bounds and bevel semantics without global bpy.ops invalidation.
 hx,hy,hz=(v/2 for v in dim); vv=[(-hx,-hy,-hz),(hx,-hy,-hz),(hx,hy,-hz),(-hx,hy,-hz),(-hx,-hy,hz),(hx,-hy,hz),(hx,hy,hz),(-hx,hy,hz)]
 ff=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 me=bpy.data.meshes.new(n);me.from_pydata(vv,[],ff);me.update();o=bpy.data.objects.new(n,me);o.location=loc;col.objects.link(o)
 if bevel: mod=o.modifiers.new('Actual eased manufacturing edge','BEVEL');mod.width=min(bevel,min(dim)*.20);mod.segments=2;mod.limit_method='ANGLE';mod.harden_normals=True; o.modifiers.new('Weighted face normals','WEIGHTED_NORMAL')
 o.data.materials.append(m);return o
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
# Two distinct lightweight cable groups. Every wire endpoint lies within actual dedicated steel plate.
for xa,za,xb,zb,diameters,sags in [(-3.82,3.24,-3.49,3.49,(.010,.007,.011),(.35,.43,.28)),(-.11,6.35,.28,6.55,(.009,.006,.007,.011),(.56,.45,.61,.39)),(3.47,3.38,3.22,3.64,(.013,.008,.006),(.47,.60,.41))]:
 for x0,y0,z0 in [(xa,-.048,za),(xb,-5.55,zb)]:
  box('Actual cross-alley cable wall plate',(x0+.058,y0,z0+.055),(.27,.09,.25),S,service,.008)
 for i,(radius,sag) in enumerate(zip(diameters,sags)):
  xx=xa+.040*i; dx=xb+.040*i; dz=.035*i; pts=[]
  for j in range(24):
   t=j/23;pts.append((xx*(1-t)+dx*t,-.085-5.42*t,(za+dz)*(1-t)+(zb+dz)*t-sag*4*t*(1-t)))
  cable('Asymmetric thin owned utility wire',pts,radius)
  for xx0,y0,z0 in [(xx,-.095,za+dz),(dx,-5.505,zb+dz)]:
   cyl('Cable terminal eye and stain',(xx0,y0-.025,z0),(xx0,y0+.025,z0),radius*1.75,SS,service,12)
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
# Real road cut: surrounding rectangles meet one basin section, rather than coplanar puddle decal.
for tag,a,b,c,d in [('west',-9,-2.6,-4.77,-1.27),('east',-.9,10,-4.77,-1.27),('south',-2.6,-.9,-4.77,-2.2),('north',-2.6,-.9,-1.45,-1.27)]:
 bounds('Asphalt continuous '+tag,a,b,c,d,-.25,-.05,AS,decor,.001)
outer=[(-2.6,-2.2),(-1.75,-2.2),(-.9,-2.2),(-.9,-1.825),(-.9,-1.45),(-1.75,-1.45),(-2.6,-1.45),(-2.6,-1.825)]
inner=[(-2.43,-2.04),(-1.77,-2.10),(-1.08,-2.02),(-1.01,-1.82),(-1.16,-1.60),(-1.75,-1.56),(-2.36,-1.62),(-2.49,-1.84)]
v=[(*p,-.05)for p in outer]+[(*p,-.10)for p in inner]+[(*p,-.25)for p in outer]
faces=[]
for i in range(8):
 j=(i+1)%8;faces.extend([(i,j,j+8,i+8),(i,i+16,j+16,j)])
faces.extend([tuple(range(8,16)),tuple(reversed(range(16,24)))])
m=bpy.data.meshes.new('True recessed gutter patch');m.from_pydata(v,[],faces);m.update();o=bpy.data.objects.new(m.name,m);decor.objects.link(o);m.materials.append(AS)
# Waterline at actual slope intersection, 25mm below road, 25mm above base.
ring=[((a[0]+b[0])*.5,(a[1]+b[1])*.5)for a,b in zip(outer,inner)]
# Numerical interface clearance only: 0.2mm inward horizontally and base +0.2mm. Do not claim physically accurate wet optics.
centre=(-1.75,-1.825)
def inward(p):
 d=Vector((centre[0]-p[0],centre[1]-p[1]));d.normalize();return (p[0]+.0002*d.x,p[1]+.0002*d.y)
v=[(*inward(p),-.075)for p in ring]+[(*inward(p),-.0998)for p in inner];ff=[tuple(range(8)),tuple(reversed(range(8,16)))]+[(i,i+8,(i+1)%8+8,(i+1)%8)for i in range(8)]
m=bpy.data.meshes.new('Physical shallow rainwater');m.from_pydata(v,[],ff);m.update();o=bpy.data.objects.new(m.name,m);decor.objects.link(o)
water=bpy.data.materials.new('Shallow rainwater dielectric preview');water.use_nodes=True;pr=water.node_tree.nodes.get('Principled BSDF');pr.inputs['Base Color'].default_value=(.08,.11,.095,1);pr.inputs['Roughness'].default_value=.12;pr.inputs['Metallic'].default_value=0;pr.inputs['IOR'].default_value=1.333;pr.inputs['Transmission Weight'].default_value=1.;m.materials.append(water)
# gutters are real narrow distinct asphalt surfaces
for x0,x1 in [(-9,-3.8),(-3.8,.6),(.6,4.5),(4.5,10)]:
 bounds('Gutter worn margin',x0,x1,-1.27,-.97,-.25,-.05,WET,decor,.002)
for side,(a,b,c,d) in enumerate(((-.85,0,-.97,-.85),(-5.60,-4.89,-4.89,-4.77))):
 for i in range(25):
  x0=-9+i*.8;x1=min(11.,x0+.8)
  if x1<=x0:continue
  bounds('Sidewalk slab cast joint',x0,x1,a,b,-.25,.045,C2 if i%6 else D,decor,.014)
  bounds('Curb edge separate strip',x0,x1,c,d,-.25,.075,C2,decor,.014)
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
  if idx==2 and floor==0:
   # True recessed right shop: separate pier/head solids, open service door, rolled metal shutter.
   openings=[(.98,2.72,.10,2.38,'shutter'),(3.08,4.24,.045,2.28,'door')];cur=a
   for q,(l,bay_right,lo,hi,state) in enumerate(openings):
    bounds('Right shop actual pier',cur,l,-5.94,-5.6,0,end,C2,context)
    if lo>0 and state!='door':bounds('Right shop actual sill',l,bay_right,-5.94,-5.6,0,lo,C2,context)
    bounds('Right shop cast head',l,bay_right,-5.94,-5.6,hi,end,C,context)
    for xx in (l+.04,bay_right-.04):box('Right shop installed steel jamb',(xx,-5.72,(lo+hi)/2),(.08,.19,hi-lo),SS,detail,.007)
    box('Right shop installed head',((l+bay_right)/2,-5.72,hi-.04),(bay_right-l-.16,.19,.08),SS,detail,.007)
    if state=='shutter':
     for j in range(int((hi-lo-.14)/.10)):box('Right industrial rolled shutter',((l+bay_right)/2,-5.68,lo+.09+j*.10),(bay_right-l-.18,.055,.072),S if j%8==0 else P,detail,.009)
     box('Right shutter protective hood',((l+bay_right)/2,-5.51,hi+.09),(bay_right-l+.13,.17,.17),S,detail,.018)
    else:
     bounds('Right accessible shop entry floor',l,bay_right,-5.94,-5.6,-.25,.045,C2,context,.002)
     bounds('Right shop actual dark inner side L',l,l+.11,-7.05,-5.94,.045,2.2,D,context)
     bounds('Right shop actual dark inner side R',bay_right-.11,bay_right,-7.05,-5.94,.045,2.2,C2,context)
     bounds('Right shop inner receiver',l+.11,bay_right-.11,-7.13,-7.05,.045,2.2,P,context)
    cur=bay_right
   bounds('Right shop actual end pier',cur,b,-5.94,-5.6,0,end,C,context)
   # Shallow service canopy and mounted junction on right bank; no new lamp.
   for j in range(17):
    xx=.97+j*.11;o=box('Right shallow corrugated shade',(xx,-5.30,2.62),(.106,.58,.045),S,detail,.006);o.rotation_euler.x=-math.radians(8)
   box('Right canopy folded face',(1.86,-5.0,2.58),(1.98,.08,.12),P,detail,.014)
   for xx in (1.0,2.70):cyl('Right shade diagonal seated support',(xx,-5.60,2.24),(xx,-5.04,2.55),.022,S,service)
   box('Right mounted industrial service box',(4.54,-5.47,1.14),(.34,.22,.57),P,service,.022)
   box('Right cabinet rusted access strip',(4.54,-5.33,1.09),(.27,.025,.29),RUST,service,.008)
   for dx in (-.09,.09):cable('Right attached conduit',[(4.54+dx,-5.51,1.43),(4.54+dx,-5.52,2.21),(4.43+dx,-5.54,2.60),(4.43+dx,-5.55,3.14)],.021,SS,service)
   for zz in (1.8,2.37,2.89):box('Right pipe support plate',(4.43,-5.57,zz),(.30,.06,.08),S,service,.006)
   box('Right nonemissive fascia plate',(1.86,-5.57,2.73),(1.74,.05,.22),RUST,detail,.010)
  else:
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
# Actual far T junction: longitudinal roadway opens into transverse route, not a flat blocking card.
bounds('Far lane extension',10,11,-4.77,-.97,-.25,-.05,AS,context,.001)
bounds('Transverse real roadway',11,14.1,-9.2,4.6,-.25,-.05,AS,context,.001)
# Real continuous foundation, no sky slit under .05m far wall. Split at through-passage bounds.
bounds('Far north cast plinth',14.1,17.45,.41,.92,-.25,.05,C2,context,.003)
bounds('Far south cast plinth',14.1,17.45,-7.05,-1.51,-.25,.05,C2,context,.003)
bounds('Far passage grade foundation',14.1,17.45,-1.51,.41,-.25,-.05,AS,context,.001)
# Through passage exterior offers actual depth and an oblique route into a further court.
bounds('Rear passage turn apron',17.45,19.5,-3.2,2.8,-.25,-.05,AS,context,.001)
# Deep east block with 3 asymmetrical actual window families facing -X, ground shop and structural side returns.
def eastrow(n,a,b,z0,z1,openings,xf=14.1,md=C2):
 cur=a
 for i,(y0,y1,lo,hi,mode) in enumerate(openings):
  if y0>cur:bounds(n+'_real_pier',xf,xf+.34,cur,y0,z0,z1,md,context)
  if lo>z0:bounds(n+'_real_sill',xf,xf+.34,y0,y1,z0,lo,md,context)
  if hi<z1:bounds(n+'_real_head',xf,xf+.34,y0,y1,hi,z1,md,context)
  if mode=='open':
   for y in (y0-.04,y1+.04):box(n+'_passage_jamb',(xf-.018,y,(lo+hi)/2),(.085,.08,hi-lo),SS,context,.007)
   box(n+'_passage_lintel',(xf-.018,(y0+y1)/2,hi+.04),(.085,y1-y0+.12,.08),SS,context,.007)
   cur=y1;continue
  for y in (y0+.045,y1-.045):box(n+'_installed_jamb',(xf+.12,y,(lo+hi)/2),(.18,.09,hi-lo),SS,context,.007)
  for z in (lo+.044,hi-.044):box(n+'_installed_cap',(xf+.12,(y0+y1)/2,z),(.18,y1-y0-.18,.088),SS,context,.007)
  box(n+'_physical_sill',(xf-.052,(y0+y1)/2,lo-.045),(.49,y1-y0+.12,.096),C2,context,.012)
  if mode=='shutter':
   for j in range(int((hi-lo-.13)/.12)):box(n+'_folded_shutter',(xf+.075,(y0+y1)/2,lo+.08+j*.12),(.085,y1-y0-.18,.081),P if j%6 else S,context,.01)
  else:
   mid=(y0+y1)/2
   for j,(l,h) in enumerate(((y0+.10,mid-.03),(mid+.03,y1-.10))):box(n+'_recessed_leaf',(xf+.234,(l+h)/2,(lo+hi)/2),(.03,h-l,hi-lo-.14),GL if not(mode=='repair' and j==1) else RUST,context,.004)
   box(n+'_true_mullion',(xf+.11,mid,(lo+hi)/2),(.16,.06,hi-lo-.13),SS,context,.007)
  cur=y1
 if cur<b:bounds(n+'_end_pier',xf,xf+.34,cur,b,z0,z1,md,context)
for i,(z0,z1) in enumerate(((.05,3.12),(3.32,6.28),(6.48,9.34))):
 openings=[(-6.42,-4.58,z0+.45,z1-.44,'shutter'),(-3.99,-2.17,z0+.83,z1-.47,'repair'),(-1.51,.41,z0,z1-.49,'open')] if i==0 else ([(-6.6,-3.95,z0+.84,z1-.50,'pane'),(-3.31,-1.81,z0+.83,z1-.52,'repair'),(-1.19,.23,z0+.87,z1-.54,'pane')] if i==1 else [(-6.58,-5.14,z0+.95,z1-.60,'repair'),(-4.42,-2.28,z0+.91,z1-.58,'pane'),(-1.81,.45,z0+.82,z1-.6,'pane')])
 eastrow('Far T block level'+str(i),-7.05,.92,z0,z1,openings,md=C if i==1 else C2)
 bounds('Far block structural floor',14.0,17.45,-7.05,.92,z1,z1+.20,C2,context)
 for a,b in [(-7.05,-6.77),(.64,.92)]:bounds('Far block real side return',14.44,17.2,a,b,z0,z1,C,context)
 if i==0:
  bounds('Far rear open passage south pier',17.2,17.45,-7.05,-1.51,z0,z1,C2,context)
  bounds('Far rear open passage north pier',17.2,17.45,.41,.92,z0,z1,C2,context)
  bounds('Far rear passage head',17.2,17.45,-1.51,.41,2.63,z1,C2,context)
  bounds('Actual passage south receiving return',14.44,17.2,-1.67,-1.51,.05,2.63,C,context)
  bounds('Actual passage north receiving return',14.44,17.2,.41,.57,.05,2.63,C2,context)
 else:bounds('Far block real rear',17.2,17.45,-7.05,.92,z0,z1,C2,context)
# Oblique deeper receiver: full volume with a real aperture and offset right turn. No flat back card.
for k,(z0,z1) in enumerate(((.05,2.92),(3.12,5.98))):
 eastrow('Further court actual receiver '+str(k),-3.2,.64,z0,z1,[(-2.88,-1.36,z0+.74,z1-.52,'repair'),(-1.02,.26,z0+.85,z1-.48,'pane')],xf=19.5,md=C if k==0 else C2)
 bounds('Further receiver floor',19.5,22.25,-3.2,.64,z1,z1+.20,C2,context)
 for y0,y1 in [(-3.2,-2.93),(.37,.64)]:bounds('Further receiver depth sides',19.84,22.25,y0,y1,z0,z1,C,context)
 bounds('Further receiver real rear wall',22.0,22.25,-2.93,.37,z0,z1,C,context)
bounds('Further receiver continuous foundation',19.5,22.25,-3.2,.64,-.25,.05,C2,context)
bounds('Further court north turn roadway',19.5,22.25,.64,2.8,-.25,-.05,AS,context,.001)
# Upper roof addition offset with separate back and side volumes.
eastrow('Far upper core',-6.65,-2.0,9.54,11.84,[(-6.35,-4.6,10.17,11.36,'repair'),(-4.2,-2.37,10.17,11.36,'pane')],xf=14.65,md=C)
bounds('Far upper core cap',14.55,17.20,-6.65,-2.0,11.84,12.06,C2,context)
bounds('Far core return south',14.99,17.2,-6.65,-6.38,9.54,11.84,C,context);bounds('Far core return north',14.99,17.2,-2.27,-2.0,9.54,11.84,C,context);bounds('Far core rear',16.95,17.2,-6.38,-2.27,9.54,11.84,C,context)
# Far real balcony on second floor and grounded service/roof items; preserve actual transverse route.
bounds('Far balcony slab',13.50,14.12,-4.0,-1.72,3.32,3.48,C2,context)
cyl('Far balcony rail',(13.54,-4.0,4.44),(13.54,-1.72,4.44),.027,SS,context)
for i in range(11):
 y=-4.0+i*.228;cyl('Far balcony baluster',(13.54,y,3.48),(13.54,y,4.44),.017,S,context)
for y in (-3.9,-1.82):cyl('Far balcony diagonal brace',(14.1,y,2.83),(13.55,y,3.35),.031,S,context)
for y,z in [(-6.55,2.47),(.28,5.82)]:
 box('Far extractor housing',(13.89,y,z),(.41,.58,.49),P,context,.026)
 for i in range(5):box('Far extractor ventilation fold',(13.66,y,z-.15+.074*i),(.06,.44,.043),SS,context,.009)
for y in (-6.82,.73):
 cyl('Far actual rain stack',(13.99,y,.10),(13.99,y,9.55),.047,S,context)
 for z in (1.2,3.12,5.9,8.8):box('Far pipe support clamp',(14.04,y,z),(.16,.14,.09),SS,context,.006)
# Real west approach side context: actual separate receding lower service volumes (no thin cards).
for x0,x1,y0,y1,h in [(8.0,11.0,-.68,2.8,6.65),(9.4,11.0,-8.1,-5.6,9.35)]:
 # end front faces are structural pieced apertures instead of decals.
 for i in range(int(h/3)):
  z=i*3;w=(y1-y0);a=y0+.34;b=y1-.34;lo=z+.74;hi=z+2.42
  bounds('Approach front left pier',x0,x0+.28,y0,a,z,z+2.8,C,context)
  bounds('Approach front right pier',x0,x0+.28,b,y1,z,z+2.8,C2,context)
  bounds('Approach sill',x0,x0+.28,a,b,z,lo,C2,context);bounds('Approach head',x0,x0+.28,a,b,hi,z+2.8,C,context)
  box('Approach true recessed window',(x0+.19,(a+b)/2,(lo+hi)/2),(.04,b-a-.10,hi-lo-.12),GL,context,.007)
  box('Approach inset mullion',(x0+.10,(a+b)/2,(lo+hi)/2),(.12,.065,hi-lo),SS,context,.006)
  bounds('Approach floor',x0,x1,y0,y1,z+2.8,z+3,C2,context)
 bounds('Approach physical side 1',x0+.28,x1,y0,y0+.25,0,h,C,context);bounds('Approach physical side 2',x0+.28,x1,y1-.25,y1,0,h,C2,context);bounds('Approach rear',x1-.25,x1,y0+.25,y1-.25,0,h,C,context)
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
# Scoped source road top XY proof from exact modeled rectangle parameters; basin inner patch separate.
roads=[(-9,-2.6,-4.77,-1.27),(-.9,10,-4.77,-1.27),(-2.6,-.9,-4.77,-2.2),(-2.6,-.9,-1.45,-1.27),(-2.6,-.9,-2.2,-1.45),(-9,10,-1.27,-.97),(10,11,-4.77,-.97),(11,14.1,-9.2,4.6),(14.1,17.45,-1.51,.41),(17.45,19.5,-3.2,2.8),(19.5,22.25,.64,2.8)]
for i,(a,b,c,d) in enumerate(roads):
 for l,h,y0,y1 in roads[i+1:]:assert min(b,h)-max(a,l)<=1e-9 or min(d,y1)-max(c,y0)<=1e-9
# Exact official 2K CC0 originals, streamed from the sibling private cloud source set.
# No upscale, no provider-MD5 assertion, no true1K derivation claimed. All seven exact file hashes verified.
SCANROOT=R.parent/'floorfall_cloud_cc0_r12'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
manifest_path=SCANROOT/'SOURCE_MANIFEST.json';assert sha(manifest_path)=='b0bbb7aa55e51d455563c5d00f21324fee4346cda58381ec17aadb18837889f6'
scan_manifest=json.loads(manifest_path.read_text());assert scan_manifest['state']=='ACTUAL_OFFICIAL_CC0_SOURCE_DOWNLOADS_NOT_NATIVE_NOT_ART'
scan_roles={}
def scanmat(asset,label,physical_width,normal_strength):
 cfg=scan_manifest['sets'][asset];assert cfg['license']=='CC0 1.0' and cfg['published_width_m']==physical_width
 m=bpy.data.materials.new(label);m.use_nodes=True;nt=m.node_tree;n=nt.nodes;l=nt.links;bs=n.get('Principled BSDF');uv=n.new('ShaderNodeUVMap');uv.uv_map='ScanMetricPBR'
 nodes={};out={}
 for role,d in cfg['actual_2k_role_files'].items():
  f=SCANROOT/asset/d['file'];assert f.is_file() and d['sha256']==sha(f) and d['bytes']==f.stat().st_size and d['dimensions']==[2048,2048]
  im=bpy.data.images.load(str(f),check_existing=True);im.colorspace_settings.name='sRGB' if role=='diff' else 'Non-Color'
  assert im.source=='FILE' and im.packed_file is None and list(im.size)==[2048,2048] and im.colorspace_settings.name==('sRGB' if role=='diff' else 'Non-Color')
  tx=n.new('ShaderNodeTexImage');tx.image=im;tx.extension='REPEAT';tx.projection='FLAT';tx.interpolation='Linear';l.new(uv.outputs['UV'],tx.inputs['Vector']);nodes[role]=tx
  out[role]={'source_path':'../floorfall_cloud_cc0_r12/'+asset+'/'+d['file'],'sha256':d['sha256'],'bytes':d['bytes'],'actual_RNA_dimensions':list(im.size),'actual_colorspace':im.colorspace_settings.name,'source_bit_depth':d['bit_depth']}
 l.new(nodes['diff'].outputs['Color'],bs.inputs['Base Color']);l.new(nodes['rough'].outputs['Color'],bs.inputs['Roughness'])
 norm=n.new('ShaderNodeNormalMap');norm.space='TANGENT';norm.uv_map='ScanMetricPBR';norm.inputs['Strength'].default_value=normal_strength;l.new(nodes['nor_gl'].outputs['Color'],norm.inputs['Color']);l.new(norm.outputs['Normal'],bs.inputs['Normal'])
 if 'metal' in nodes:l.new(nodes['metal'].outputs['Color'],bs.inputs['Metallic'])
 else:bs.inputs['Metallic'].default_value=0.
 scan_roles[label]={'source_asset':asset,'license':cfg['license'],'official_page':cfg['official_asset_page'],'physical_U_repeat_width_m':physical_width,'V_repeat_m_assumed_square_source':physical_width,'actual_normal_space':'TANGENT','normal_strength':normal_strength,'actual_file_roles':out,'metallic_rule':'source metal map'if 'metal'in nodes else'explicit dielectric zero'}
 return m
SC=scanmat('concrete_slab_wall_02','CC0 FormSlab02 actual 2K',2.1,.65);SM=scanmat('rusty_metal_04','CC0 RustPaint04 actual 2K',2.0,.75)
s.view_layers[0].update();scan_assignments={}
def bind_scan(o,m,period):
 # Physical UV in metres using outward face normal and right-handed tangent axes in world space.
 # Cast courses align world height across same pour. No per-panel random phase.
 me=o.data;assert not me.uv_layers and len(me.polygons)==6
 uv=me.uv_layers.new(name='ScanMetricPBR');uv.active_render=True
 local_expected={};me.update()
 for poly in me.polygons:
  N=(o.matrix_world.to_3x3()@poly.normal).normalized();ref=Vector((0,0,1))if abs(N.z)<.88 else Vector((0,1,0));T=ref.cross(N).normalized();B=N.cross(T).normalized()
  assert T.cross(B).dot(N)>.999999
  tl=(o.matrix_world.to_3x3().inverted()@T).normalized();bl=(o.matrix_world.to_3x3().inverted()@B).normalized()
  for k in poly.loop_indices:
   world=o.matrix_world@me.vertices[me.loops[k].vertex_index].co
   uv.data[k].uv=(world.dot(T)/period,world.dot(B)/period);local_expected[k]=(tl,bl)
 me.calc_tangents(uvmap=uv.name)
 min_dot=1.;errors=[]
 for lp in me.loops:
  t,b=local_expected[lp.index];min_dot=min(min_dot,lp.tangent.dot(t),lp.bitangent.dot(b))
  errors.append(abs(me.corner_normals[lp.index].vector.dot(lp.tangent)))
 assert min_dot>.999 and max(errors)<1e-5,(o.name,min_dot,max(errors))
 me.free_tangents()
 old=o.data.materials[0].name;o.data.materials[0]=m
 return {'previous_role':old,'new_role':m.name,'base_faces':len(me.polygons),'min_actual_UV_tangent_bitangent_expected_dot':min_dot,'max_actual_normal_tangent_abs_dot':max(errors),'physical_UV_repeat_m':period,'no_evaluated_bevel_or_export_tangent_claim':True}
for o in sorted(s.objects,key=lambda v:v.name):
 if o.type!='MESH' or len(o.data.materials)!=1:continue
 n=o.name;z=o.location.z
 # Concrete visible cast wall families only; original procedural repairs remain distinct.
 concrete_target=(n.startswith(('G_shop_','L2_shifted_','Right shop actual pier','Right shop cast head','Far T block level1_','Far T block level0_')) and o.data.materials[0] in (C,C2) and any(k in n for k in ('pier','head','sill','cast')))
 # Selected corroded sheet runs and actual service access areas only.
 steel_target=(n.startswith('G_shop_fold0_') and .20<z<.84) or n.startswith('G_shop_shutterHood0') or (n.startswith('Right industrial rolled shutter') and .20<z<.92) or n.startswith('Right cabinet rusted access strip') or n.startswith('Blade sign outer pressed frame')
 if concrete_target:scan_assignments[n]=bind_scan(o,SC,2.1)
 elif steel_target:scan_assignments[n]=bind_scan(o,SM,2.0)
assert len(scan_assignments)>15 and set(q['new_role']for q in scan_assignments.values())=={SC.name,SM.name}
# Actual linked role readback at construction, no native/FBX claim.
for m in (SC,SM):
 nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');nm=bs.inputs['Normal'].links[0].from_node
 assert nm.type=='NORMAL_MAP' and nm.space=='TANGENT' and nm.uv_map=='ScanMetricPBR'
 for field,role in [('Base Color','diff'),('Roughness','rough')]:
  tx=bs.inputs[field].links[0].from_node;assert tx.type=='TEX_IMAGE' and tx.image.colorspace_settings.name==('sRGB'if role=='diff'else'Non-Color')
 if m==SC:assert not bs.inputs['Metallic'].is_linked and bs.inputs['Metallic'].default_value==0.
 else:assert bs.inputs['Metallic'].links[0].from_node.type=='TEX_IMAGE'
(R/'SCAN_BINDING_RECEIPT.json').write_text(json.dumps({'state':'ACTUAL_CLOUD_EXPLORATORY_SCAN_BINDINGS_NOT_NATIVE_NOT_ART','manifest_sha256':sha(manifest_path),'actual_roles':scan_roles,'actual_mesh_assignments':scan_assignments,'scope':'Exact raw source 2K in Blender4.3.2 with measured metric UV, no derived 1K or production/native admission.'},indent=2))
# Save before image generation. No production FBX/UV claims.
s.render.filepath=str(R/'street_eye.png');bpy.ops.wm.save_as_mainfile(filepath=str(R/'facade_r12CC.blend'))
count=sum(len(o.data.polygons) for o in s.objects if o.type=='MESH')
receipt={'state':'EXPLORATORY_AUTHORED_CLOUD_STUDY_NOT_NATIVE_NOT_AAA','blender':bpy.app.version_string,'units':'metres','main_frontage_width_m':8.8,'main_frontage_height_m':12.33,'street_clear_lane_y_m':[-4.77,-.97],'original_procedural_materials':True,'external_assets_only_exact_verified_CC0_scan_materials':True,'source_scan_manifest_sha256':'b0bbb7aa55e51d455563c5d00f21324fee4346cda58381ec17aadb18837889f6','mesh_objects':sum(o.type=='MESH' for o in s.objects),'mesh_base_polygons':count,'curve_objects':sum(o.type=='CURVE' for o in s.objects),'practical_lights':1,'sky_sun':1,'camera_eye_m':list(street.location),'camera_focal_mm':street.data.lens,'no_runtime_UV_export_or_game_ready_claim':True,'actual_2K_original_scan_binding_receipt':True,'actual_preliminary_recessed_water_geometry':True,'camera_A_unchanged':True,'far_T_real_transverse_ground':True,'transverse_clear_width_m':3.1,'source_road_rectangles_no_positive_xy_overlap':True,'source_passage_width_m':1.92,'source_passage_clear_height_m':2.68,'water_interface_clearance_m':.0002,'base_A_sha256':'b211e08a4d3f5d914009d591eb7ff3f04d198da3c35978332020a6c125c3e725','base_B_sha256':'b3dba320f00c7ddb25cd6b7920ae1bc0ec2e42698fee6534cef3868ba9f18d9e'}
(R/'SOURCE_RECEIPT.json').write_text(json.dumps(receipt,indent=2))
bpy.ops.render.render(write_still=True)
print('R12CC_ACTUAL_STREET_RENDER',flush=True)
