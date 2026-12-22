import bpy, math, random, json, sys
from mathutils import Vector
from pathlib import Path
R=Path(sys.argv[-1]); rng=random.Random(321)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
sc=bpy.context.scene
hero=bpy.data.collections.new("Hero • observed brick corner");sc.collection.children.link(hero)
site=bpy.data.collections.new("Street • contextual preview only");sc.collection.children.link(site)
def mat(name,c,rough=0.83,metal=0,brick=False):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
 n=m.node_tree.nodes;l=m.node_tree.links;s=n.get("Principled BSDF");s.inputs["Base Color"].default_value=(*c,1);s.inputs["Roughness"].default_value=rough;s.inputs["Metallic"].default_value=metal
 tc=n.new('ShaderNodeTexCoord');noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=9;noise.inputs['Detail'].default_value=3;l.new(tc.outputs['Object'],noise.inputs['Vector'])
 bmp=n.new('ShaderNodeBump');bmp.inputs['Strength'].default_value=.19;bmp.inputs['Distance'].default_value=.045;l.new(noise.outputs['Fac'],bmp.inputs['Height']);l.new(bmp.outputs['Normal'],s.inputs['Normal'])
 if brick:
  v=n.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=(1,1,1);l.new(tc.outputs['Object'],v.inputs[0])
  q=n.new('ShaderNodeSeparateXYZ');l.new(v.outputs[0],q.inputs[0]);join=n.new('ShaderNodeCombineXYZ');xx=n.new('ShaderNodeMath');xx.operation='ADD';l.new(q.outputs['X'],xx.inputs[0]);l.new(q.outputs['Y'],xx.inputs[1]);l.new(xx.outputs[0],join.inputs['X']);l.new(q.outputs['Z'],join.inputs['Y'])
  b=n.new('ShaderNodeTexBrick');l.new(join.outputs[0],b.inputs['Vector']);b.inputs['Scale'].default_value=1;b.inputs['Brick Width'].default_value=.68;b.inputs['Row Height'].default_value=.29;b.inputs['Mortar Size'].default_value=.027;b.inputs['Color1'].default_value=(*c,1);b.inputs['Color2'].default_value=(*(x*.51 for x in c),1);b.inputs['Mortar'].default_value=(.19,.158,.123,1)
  mx=n.new('ShaderNodeMixRGB');mx.blend_type='MULTIPLY';mx.inputs[0].default_value=.25;l.new(b.outputs['Color'],mx.inputs[1]);l.new(noise.outputs['Fac'],mx.inputs[2]);l.new(mx.outputs[0],s.inputs['Base Color']);l.new(b.outputs['Fac'],bmp.inputs['Height']);bmp.invert=True
 return m
brick=mat('01 Old red pressed brick',(.32,.118,.068),brick=True); side=mat('02 Weathered coal-side brick',(.224,.105,.062),brick=True); corn=mat('03 Sooted carved sandstone',(.32,.267,.184)); lip=mat('04 Pale limestone',(.44,.381,.264)); iron=mat('05 Black iron',(.036,.041,.034),.56,.60); teal=mat('06 Oxidized painted trims',(.073,.116,.108)); void=mat('07 Recess interior',(.013,.018,.015)); glass=mat('08 Old glass deep slate',(.074,.11,.115),.34,.17); glass2=mat('09 Clouded glass',(.165,.173,.134),.43,.1); shutter=mat('10 Dull galvanized rolling gate',(.233,.242,.207),.52,.31); dirty=mat('11 Wet asphalt',(.052,.061,.056),.42); curb=mat('12 Walk concrete',(.251,.247,.201)); damp=mat('13 Glossy rain accumulation',(.079,.101,.090),.22,.13); roadline=mat('14 Faded ochre traffic markings',(.44,.33,.125)); opposing=mat('15 Quiet context masonry',(.139,.148,.122),brick=True); cap=mat('16 Zinc roof',(.053,.067,.061),.46,.28)
def mesh(collection,n,vs,fs,m):
 d=bpy.data.meshes.new(n);d.from_pydata(vs,[],fs);d.update();o=bpy.data.objects.new(n,d);collection.objects.link(o);d.materials.append(m);return o
def box(n,p,s,m,col=hero):
 x,y,z=p;a,b,c=[v*.5 for v in s];vs=[(x+i*a,y+j*b,z+k*c) for i,j,k in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
 return mesh(col,n,vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
def bar(n,a,b,w,m,col=hero):
 a,b=Vector(a),Vector(b);o=box(n,(0,0,0),(w,w,(b-a).length),m,col);o.location=(a+b)*.5;o.rotation_mode='QUATERNION';o.rotation_quaternion=(b-a).to_track_quat('Z','Y');return o
def front(n,u0,u1,z0,z1,m,d0=0,d1=.75,orient='east'):
 if min(u1-u0,z1-z0,d1-d0)<.004:return
 if orient=='east': return box(n,(14-(d0+d1)/2,(u0+u1)/2,(z0+z1)/2),(d1-d0,u1-u0,z1-z0),m)
 return box(n,((u0+u1)/2,-14+(d0+d1)/2,(z0+z1)/2),(u1-u0,d1-d0,z1-z0),m)
def curved(n,u0,u1,z0,z1,Z0,Z1,m,depth0,depth1):
 vs=[(14-d,u,z) for d in (depth0,depth1) for u,z in ((u0,z0),(u1,z1),(u1,Z1),(u0,Z0))]
 return mesh(hero,n,vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
def wall(bounds, bottom,top, opens,m,orient='east'):
 lo,hi=bounds;chunks=sorted({lo,hi,*[i for o in opens for i in o[:2]]})
 for x,y in zip(chunks,chunks[1:]):
  bands=sorted([o[2:] for o in opens if o[0]<=(x+y)/2<=o[1]]);k=bottom
  for low,high in bands:
   front('Real masonry wall pier',x,y,k,low,m,orient=orient);k=high
  front('Real masonry wall pier',x,y,k,top,m,orient=orient)
def window(a,b,c,d,shade,orient='east'):
 def f(n,u,v,z,w,m,dep0=.52,dep1=.60):front(n,u,v,z,w,m,dep0,dep1,orient)
 f('Shadow pocket beyond jamb',a,b,c,d,void,.79,.89)
 f('Deep cloudy sash glazing',a+.18,b-.18,c+.19,d-.15,shade)
 for u in (a+.09,(a+b)/2,b-.11): f('Narrow timber vertical sash',u-.055,u+.055,c+.11,d-.07,teal,.38,.59)
 for z in (c+.14,c+(d-c)*.53,d-.12): f('Visible meeting rail',a+.075,b-.075,z-.055,z+.075,teal,.37,.61)
 f('Limestone projecting sill',a-.22,b+.22,c-.24,c-.04,lip,-.24,.28)
 f('Shallow weathering lintel',a-.22,b+.22,d+.04,d+.24,corn,-.12,.18)
def arches():
 for u in (-7.78,5.78):
  rad=5.38; z=24.48; bottom=22.45; h=7.25 if u<0 else 6.77
  for j in range(28):
   ta=math.pi*j/28;tb=math.pi*(j+1)/28
   l,r=u-rad*math.cos(ta),u-rad*math.cos(tb)
   zl,zr=z+h*math.sin(ta),z+h*math.sin(tb)
   curved('Solid voussoir backing with open arch underneath',l,r,zl,zr,32.49,32.49,brick,0,.75)
   curved('Recessed curved dark transom',l,r,bottom,bottom,zl,zr,void,.81,.91)
   if r-l>.04:curved('Recessed curved glazing inside arch',l,r,z-.02,z-.02,zl,zr,glass,.55,.59)
   pad=.012; aa=ta+pad;bb=tb-pad
   span=(rad+.43)
   curved('Individual radial sandstone voussoir',u-rad*math.cos(aa),u-rad*math.cos(bb),z+h*math.sin(aa),z+h*math.sin(bb),z+(h+.4)*math.sin(aa)+.09,z+(h+.4)*math.sin(bb)+.09,corn,-.19,.05)
  for k in range(3):
   a=u-rad+.50+k*3.23;b=a+3.02
   front('Tall grouped arch sash',a,b,bottom+.12,z+.015,[glass2,glass,glass2][k],.40,.61)
   front('Vertical meeting stile',a,a+.13,bottom+.08,z+.05,teal,.27,.56)
   front('Upper horizontal fanlight rail',a,b,z-.15,z+.02,teal,.25,.55)
  front('Grounded spring lintel',u-rad-.24,u+rad+.24,bottom-.22,bottom,lip,-.21,.23)
# Ground floor shutters and wall sections
door=[(-12.25,-2.35,.65,5.55),(.10,12.4,.65,5.55)]
tiles=[(a,b,c,d) for c,d in ((7.5,12.45),(14.04,20.43)) for a,b in ((-12.05,-7.82),(-6.82,-2.18),(1.20,5.50),(6.54,10.91))]
wall((-13.23,14),.20,22.45,door+tiles,brick)
wall((-13.23,14),22.45,32.50,[(-13.16,-2.40,22.45,32.50),(.40,11.16,22.45,32.5)],brick)
for k,(a,b,c,d) in enumerate(tiles):window(a,b,c,d,glass if k%3 else glass2)
arches()
for a,b,c,d in door:
 front('Closed rolling shutter with reveal',a,b,c,d,shutter,.58,.75)
 for j in range(22):
  z=c+.13+j*.215;front('Rolling gate individual bent slat',a+.17,b-.17,z,z+.055,iron,.49,.58)
 for u in (a+.08,b-.08):front('Rolling gate steel jamb',u-.11,u+.11,c,d,iron,.27,.63)
 front('Distorted storefront header',a-.23,b+.21,d+.1,d+.6,iron,-.25,.26)
front('Continuous thick shop sign belt',-13.52,13.45,6.06,7.05,corn,-.31,.24)
for i,m in enumerate((lip,teal,lip,iron,lip,teal,lip)):
 a=-13.27+i*3.745;front('Inset individually boarded sign face, no logo',a,a+3.35,6.15,6.93,m,-.34,-.26)
sw=[(a,b,c,d) for c,d in ((7.30,12.14),(14.05,20.25),(22.15,28.72)) for a,b in ((1.15,4.38),(6.0,9.30))]
wall((-14,13.23),.23,32.45,sw,side,'south')
# A single solid bonded corner fills the exact removed end-cap volumes. A 0.025 stud face lip avoids coincident outer planes.
box('Structural bonded brick corner spine',(13.6275,-13.6275,16.34),(.795,.795,32.24),brick)
box('Structural continuous corner footing',(13.6275,-13.6275,.145),(.795,.795,.29),curb)
for i,(a,b,c,d) in enumerate(sw):window(a,b,c,d, glass2 if i%3==1 else glass,'south')
front('Corner floor datum',-14,14,.05,.31,cap,0,1,'south')
for m,z0,z1,d0 in ((corn,31.76,32.12,-.14),(iron,32.12,32.41,-.32),(corn,32.41,33.07,-.48),(cap,33.07,33.40,-.68),(corn,33.40,33.55,-.40)):
 front('Continuous deep shadow cornice',-14.46,14.41,z0,z1,m,d0,.4)
 front('Cornice return',-14.41,14.44,z0,z1,m,d0,.4,'south')
for u in [-13+i*1.12 for i in range(24)]:
 front('Cut cornice dentil',u,u+.37,31.69,32.08,corn,-.42,-.095)
for u in [-13+i*1.15 for i in range(24)]:
 front('Corner cornice return dentil',u,u+.38,31.71,32.08,corn,-.40,-.092,'south')
box('Flat roof behind observed parapet',(0,0,32.61),(27.55,27.55,.26),cap)
box('Bottom floor shell',(0,0,.11),(27.9,27.9,.20),curb)
for y in (13.62,):
 box('Unobserved simplified north return',(0,y,16.30),(27.8,.62,32.3),side)
box('Unobserved simplified back return',(-13.72,0,16.30),(.55,28,32.35),side)
# Black iron street escape: three real open grated landings and alternating traversable-looking stairs.
for tier,(z,start,end) in enumerate(((13.07,-13.22,13.01),(21.05,-13.17,12.45),(24.79,-13.03,-1.82))):
 for k in range(14): 
  za=start+(end-start)*(k+.25)/14;bar('Expanded steel grating crossrail',(14.19,za,z),(14.91,za,z),.073,iron)
 for x in [14.19+k*.16 for k in range(6)]:bar('Expanded steel grating longitudinal',(x,start,z),(x,end,z),.050,iron)
 bar('Landing outboard railing',(14.90,start,z+2.30),(14.90,end,z+2.30),.095,iron)
 for y in [start+(end-start)*k/(math.ceil((end-start)/.58)) for k in range(math.ceil((end-start)/.58)+1)]:
  bar('Thin stair landing baluster',(14.91,y,z),(14.91,y,z+2.30),.056,iron)
 for y in (start+.38,(start+end)/2,end-.26):
  bar('Anchored landing diagonal bracket',(13.79,y,z-1.2),(14.92,y,z),.103,iron)
for lo,hi,u0,u1 in ((13.15,21.12,-7.9,4.55),(21.09,24.90,5.43,-1.8)):
 for x in (14.38,14.90):
  bar('Inclined stair stringer',(x,u0,lo),(x,u1,hi),.098,iron)
  bar('Inclined stair handrail',(x,u0,lo+2.13),(x,u1,hi+2.13),.082,iron)
 for j in range(18):
  t=j/17;y=(1-t)*u0+t*u1;z=(1-t)*lo+t*hi
  box('Open individual steel tread',(14.64,y,z),(.46,.39,.055),iron)
  if j%2==0:bar('Stair vertical baluster',(14.90,y,z),(14.90,y,z+2.1),.056,iron)
# Pipe on southern side and narrow wall vents.
bar('Actual downspout against shadow wall',(10.8,-14.16,31.9),(10.8,-14.16,.45),.14,teal)
for z in (10,20,26):front('Spout wall strap',10.55,11,z,z+.08,iron,-.28,.14,'south')
for k in range(3):
 z=8+8*k
 front('Cast iron wall grille pocket',11.40,12.36,z,z+.7,iron,-.15,.20,'south')
 for j in range(4):front('Cast iron vent blades',11.47,12.29,z+.09+j*.12,z+.13+j*.12,teal,-.18,-.15,'south')
# Build one curb turn and contextual city canyon independently of the exported 30×30 hero.
box('Asphalt spine',(33,42,-.28),(176,218,.52),dirty,site)
box('Hero dry strip — continuous registered footway',(17.65,-20,.16),(7.3,125,.312),curb,site)
box('Hero curb turn walkway',(-4.55,-16.80,.16),(37.10,5.60,.312),curb,site)
box('Defined dry curb outer edge',(21.38,-20,.11),(.32,125,.41),lip,site)
box('Turn outer edge',(-4.55,-19.73,.10),(37.10,.24,.4),lip,site)
for y in range(-79,44,5):box('Subtle concrete sawcut',(17.78,y,.32),(6.85,.036,.014),corn,site)
for x in (36.77,37.26):box('Double paint stripe',(x,32,-.010),(.11,143,.013),roadline,site)
for i in range(50):
 y=rng.uniform(-37,100);x=rng.choice((21.85,51.85))+rng.uniform(-.76,.8);z=-.011
 vs=[(x,y,z)]+[(x+math.cos(a)*rng.uniform(.1,1.05),y+math.sin(a)*rng.uniform(.24,1.8),z) for a in [6.283*j/12 for j in range(12)]]
 mesh(site,'Irregular wet gutter reflection',vs,[(0,j,1+(j%12)) for j in range(1,13)],damp)
def ctx(e,y,w,h,m):
 box('Repeating contextual party wall',(e,y,h/2),(16,w,h),m,site)
 face=e+(-8.05 if e>35 else 8.05)
 for z in range(6,int(h)-3,7):
  for q in ((-.33,-.04,.27) if int(y)%2 else (-.31,-.095,.12,.33)):
   yr=y+w*q;box('Deep shade on opposite sash',(face,yr,z),(.15,2.15,3.4),void,site)
   box('Window ledge opposite',(face,yr,z-1.82),(.48,2.45,.14),corn,site)
 box('Opposite continuous cornice',(face,y,h-.51),(.95,w+.33,.64),corn,site)
for y,w,h in ((-19,23,31),(6.4,25,28),(33.4,27,34),(63,32,37),(101,35,30),(135,29,27)):ctx(62.5,y,w,h,opposing)
for y,w,h in ((38,17,22),(55,18,32),(75,22,27),(99,21,25),(129,27,22)):ctx(5.6,y,w,h,side)
# Focused R2 street story. Narrow openwork fence is set behind the dry strip.
def cylinder(n,p,rad,h,m,col=site,N=16):
 x,y,z=p
 vs=[(x+rad*math.cos(i*math.tau/N),y+rad*math.sin(i*math.tau/N),z+sgn*h/2) for sgn in (-1,1) for i in range(N)]
 fs=[tuple(range(N-1,-1,-1)),tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
 return mesh(col,n,vs,fs,m)
for yy in (15.1,18.4,21.8,25.3,28.7,32.0):
 box('Setback fence concrete anchorage',(13.15,yy,.105),(.33,.36,.24),curb,site)
 bar('Setback fence narrow post',(13.21,yy,.15),(13.21,yy,4.2),.115,teal,site)
for z in (.55,3.95):bar('Setback fence top and bottom tube',(13.21,15.11,z),(13.21,32.0,z),.058,iron,site)
for k in range(56):
 y=15.19+k*.293
 bar('Thin weathered fence open mesh',(13.22,y,.71),(13.22,min(31.98,y+.61),3.84),.019,iron,site)
for k in range(53):
 y=15.21+k*.31
 bar('Crossed open chain-link',(13.22,y,.73),(13.22,max(15.1,y-.61),3.84),.017,teal,site)
box('Setback inside lot broken-dark aggregate',(8.5,23,-.002),(9.1,15.4,.041),dirty,site)
for yy in (14.6,17.3,19.8,23.7,26.7):
 box('Irregular inside fence salvage, never in walk',(11.6,yy,.47),(.6,1.4,.88),opposing,site)
box('Following masonry mezzanine setback cap',(7.4,54,32.8),(12,8.5,2.4),opposing,site)
for xx in (5.7,8.9):
 for yy in (53.9,57.1):bar('Tank steel stilt',(xx,yy,33.65),(xx,yy,36.3),.16,iron,site)
cylinder('Recognizable next-building elevated tank',(7.3,55.5,38.0),2.34,3.5,teal)
for z in (36.41,37.69,39.19):cylinder('Tank dark hoops',(7.3,55.5,z),2.38,.095,iron)
cylinder('Tank roof broad cap',(7.3,55.5,39.8),2.44,.25,cap)
# Right side recess signaled by a shadow lip, nested archivolt and two differently sized existing shop closures. Not an avatar route.
for yy,w in ((-12.8,10.7),(3.8,7.7),(16.3,7.2)):
 box('Opposite simple sign cornice',(54.12,yy,5.87),(.65,w,.50),corn,site)
 box('Opposite muted store frontage',(54.29,yy,2.82),(.54,w,5.47),void,site)
 box('Opposite pulled steel shutter',(54.02,yy,2.57),(.14,w-.46,4.58),shutter,site)
 for j in range(16):box('Opposite darker shutter rib',(53.92,yy,.48+j*.271),(.055,w-.46,.060),iron,site)
u=-3.65;rz=4.15;rad=1.81
box('Shadowed narrow opposing entry door',(53.84,u,2.05),(.095,3.34,4.05),void,site)
for z in (.24,.40):box('Opposing door shallow riser',(53.35,u,z),(.82,3.78,.16),corn,site)
for yy in (u-rad,u+rad):box('Opposing stone portal jamb',(54.03,yy,2.14),(.50,.36,4.15),corn,site)
for j in range(16):
 a=math.pi*j/16+.02;b=math.pi*(j+1)/16-.02
 pts=[(53.78,u+rr*math.cos(t),rz+rr*math.sin(t)) for rr,t in [(rad,a),(rad,b),(rad+.31,b),(rad+.31,a)]]
 mesh(site,'Opposing doorway carved radials',pts,[(0,1,2,3)],corn)
for y in (-10,6,21):box('Opposing wall traditional round planter base',(55.2,y,.22),(1,.73,.45),teal,site)
# Material regions tell plausible damp patterns, not blanket rust: shadier base courses and pipe-leak bloom.
wetbrick=mat('17 Damp deep-red brick at runoff',(.168,.084,.057),.65,brick=True)
wetwall=mat('18 Sooted coal brick splashback',(.125,.069,.046),.70,brick=True)
for u0,u1,h in ((-13.18,-12.22,1.19),(-2.28,.08,1.36),(12.37,13.98,.92)):
 front('Lower damp masonry above gutter return',u0,u1,.22,h,wetbrick,-.024,.038)
for uu,hh in ((10.7,4.2),(10.45,2.27),(10.20,1.31),(11.02,1.65)):
 front('Uneven dark wet pipe halo',uu,uu+.265,.35,hh,wetwall,-.030,.038,'south')
for yy in [-19+i*1.87 for i in range(28)]:
 x=21.57+(rng.random()-.5)*.54
 vs=[(x,yy,-.003)]+[(x+math.cos(a)*rng.uniform(.14,.38),yy+math.sin(a)*rng.uniform(.31,.95),-.003) for a in [6.283*k/12 for k in range(12)]]
 mesh(site,'Tapered damp stain at actual gutter',vs,[(0,k,1+(k%12)) for k in range(1,13)],damp)
# Abrasion only near curb; high-frequency geometry remains below a hand-width.
for i in range(65):
 y=rng.uniform(-37,43);x=rng.uniform(20.55,21.04);w=rng.uniform(.05,.19);ds=rng.uniform(.05,.34)
 box('Wet curb abrasion with exposed concrete',(x,y,.318),(w,ds,.004),corn,site)
# Bounded distant atmosphere and stepped walls keep the far street legible instead of a back-wall black cutout.
for xx,yy,ht,ww in ((20,135,16,16),(47,147,19,12),(58,161,24,16),(30,159,16,13),(41,188,16,18),(21,192,21,16),(56,194,13,19)):
 box('Overlapping distinct distant masonry face',(xx,yy,ht/2),(ww,12,ht),opposing,site)
 box('Distinct roof cap at street end',(xx-.9,yy+.5,ht+.52),(ww-1,8,1.06),corn,site)
fog=bpy.data.materials.new('Distant atmosphere only');fog.use_nodes=True;no=fog.node_tree.nodes;no.clear();v=no.new('ShaderNodeVolumePrincipled');v.inputs['Density'].default_value=.014;v.inputs['Color'].default_value=(.64,.69,.65,1);v.inputs['Emission Strength'].default_value=.0024;v.inputs['Emission Color'].default_value=(.56,.65,.68,1);o=no.new('ShaderNodeOutputMaterial');fog.node_tree.links.new(v.outputs['Volume'],o.inputs['Volume']);geo=no.new('ShaderNodeNewGeometry');sep=no.new('ShaderNodeSeparateXYZ');fog.node_tree.links.new(geo.outputs['Position'],sep.inputs[0]);ramp=no.new('ShaderNodeMapRange');ramp.clamp=True;ramp.interpolation_type='SMOOTHSTEP';ramp.inputs['From Min'].default_value=58;ramp.inputs['From Max'].default_value=158;ramp.inputs['To Max'].default_value=.017;fog.node_tree.links.new(sep.outputs['Y'],ramp.inputs['Value']);fog.node_tree.links.new(ramp.outputs['Result'],v.inputs['Density'])
box('Distance haze volume, never exported',(39,133,29),(180,149,58),fog,site)
fade=mat('19 Chalk-faded crosswalk pigment',(.266,.256,.206),.76)
for i in range(11):
 x=22.1+i*2.66
 box('Quiet faded worn crossing stripe',(x,78.2+(i%3)*.044,-.011),(1.31+(i%3)*.13,3.6-(i%4)*.20,.012),fade,site)
bar('Human-scale street lamp post',(20.35,39.4,.318),(20.35,39.4,13.65),.17,teal,site)
for a,b in zip([(20.35,39.4,13.65),(20.46,39.4,14.20),(20.88,39.4,14.59),(21.48,39.4,14.75)],[(20.46,39.4,14.20),(20.88,39.4,14.59),(21.48,39.4,14.75),(22.33,39.4,14.77)]):bar('Gently curved lamp neck',a,b,.12,teal,site)
box('Hooded diffuse lamp fixture',(22.53,39.4,14.71),(.68,.35,.17),teal,site)
box('Daytime non-emissive aged lamp diffuser',(22.52,39.4,14.61),(.58,.25,.055),lip,site)

route=[(18,y) for y in range(-39,29)]+[(x,-17) for x in range(-16,19)]
# Flat solid deck throughout proof path: all sampled points within non-overlapping through/return slab rectangles.
assert all((14<=x<=21.30 and -82.5<=y<=42.5) or (-23.10<=x<=14 and -19.60<=y<=-14) for x,y in route)
# Export the hero only; joined by genuinely meaningful material, split below strict triangle limit.
bpy.ops.object.select_all(action='DESELECT')
for m in list(bpy.data.materials):
 objs=[o for o in hero.objects if o.type=='MESH' and o.data.materials and o.data.materials[0]==m]
 if not objs:continue
 for o in objs:o.select_set(True)
 bpy.context.view_layer.objects.active=objs[0];bpy.ops.object.join();o=bpy.context.object;o.name=m.name
 bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
 o.data.calc_loop_triangles()
 assert len(o.data.loop_triangles)<17000,(o.name,len(o.data.loop_triangles))
 o.select_set(False)
tri={}
xyz=[]
for o in hero.objects:
 o.select_set(True);o.data.calc_loop_triangles();tri[o.name]=len(o.data.loop_triangles);xyz += [o.matrix_world@v.co for v in o.data.vertices]
bounds=[(min(v[i] for v in xyz),max(v[i] for v in xyz)) for i in range(3)]
assert all(bounds[i][1]-bounds[i][0]<=30 for i in [0,1]),bounds
bpy.ops.export_scene.gltf(filepath=str(R/"A_Masonry.glb"),use_selection=True,export_apply=True)
bpy.ops.export_scene.fbx(filepath=str(R/"A_Masonry.fbx"),use_selection=True,apply_unit_scale=True,axis_forward="-Z",axis_up="Y")
(R/"validation.json").write_text(json.dumps({"triangle_chunks":tri,"bounds_xyz_studs":bounds,"scale":"1 Blender unit = 1 stud","route":{"tested_ground_xy_samples":len(route),"walk_surface_z":.316,"through_bounds":[14,21.3,-82.5,42.5],"return_bounds":[-23.1,14,-19.6,-14],"note":"Deck coverage analytical; actual avatar/collision not tested by Blender."},"source":"city-03 geometry reference only; all material/source original. Procedural BSDFs are for Blender; exported base colors not texture-baked.","unobserved":"North/back plain representative returns, not reconstructed."},indent=2))
def cam(name,loc,look,fx=None):
 d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(look)-o.location).to_track_quat('-Z','Y').to_euler();d.sensor_width=36;d.lens=fx or 36/(2*math.tan(math.radians(68/2)));d.clip_end=550;return o
a=cam('MATCH — shared approximate projection',(37,-77,13.5),(37,0,13.5),30.9375);a.data.shift_x=-.0234375;a.data.shift_y=-.0078125
eye=cam('PLAYER — near curb',(25,-21,5.3),(11,0,8));reverse=cam('PLAYER — reverse',(26,22,5.3),(12,1,7.5))
def light(n,p,target,power,sz,col,kind):
 d=bpy.data.lights.new(n,kind);d.energy=power;d.color=col
 if kind=='AREA':d.shape='DISK';d.size=sz
 else:d.angle=sz
 ob=bpy.data.objects.new(n,d);sc.collection.objects.link(ob);ob.location=p;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
light('Soft directional overcast break',(38,7,42),(0,-2,12),2.34,.18,(1,.91,.78),'SUN')
light('Broad diffuse sky bounce',(22,-25,32),(0,-1,15),1800,28,(.80,.86,1),'AREA')
sc.world.color=(.37,.40,.41)
world=sc.world;world.use_nodes=True;nd=world.node_tree.nodes.get('Background');nd.inputs['Color'].default_value=(.68,.74,.76,1);nd.inputs['Strength'].default_value=.52
sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.volume_step_rate=.80;sc.cycles.use_denoising=True;sc.render.resolution_x=2560;sc.render.resolution_y=1440;sc.render.resolution_percentage=38
sc.render.image_settings.file_format='PNG'
sc.view_settings.view_transform='AgX';sc.view_settings.exposure=.18
sc.camera=a
bpy.ops.wm.save_as_mainfile(filepath=str(R/"A_Masonry.blend"))
for c,n in [(a,'01_Match_styled'),(eye,'02_Player_entry'),(reverse,'03_Player_reverse')]:
 sc.camera=c;sc.render.filepath=str(R/(n+".png"));bpy.ops.render.render(write_still=True)
cl=mat('Neutral clay override',(.43,.42,.39),.84);sc.view_layers[0].material_override=cl;sc.camera=a;sc.render.filepath=str(R/"04_Match_clay.png");bpy.ops.render.render(write_still=True)
