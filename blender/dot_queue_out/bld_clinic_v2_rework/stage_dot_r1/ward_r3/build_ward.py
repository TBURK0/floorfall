import bpy, math, random, shutil, json
from pathlib import Path
from mathutils import Vector
p=Path(__file__).resolve().parent
q=p.parents[2]
tx=p/'textures';tx.mkdir(exist_ok=True)
rng=random.Random(2407)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC'
records={}
def inp(n,c,r=.7,metal=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True
 a=m.node_tree.nodes.get('Principled BSDF');a.inputs['Base Color'].default_value=(*c,1);a.inputs['Roughness'].default_value=r;a.inputs['Metallic'].default_value=metal
 return m,a
def tex(n,folder,stem,repeat):
 m,a=inp(n,(.32,.33,.30));N=m.node_tree.nodes;L=m.node_tree.links
 records[n]={}
 for key,suffix in [('color','albedo'),('normal','normal_gl'),('roughness','roughness'),('metalness','metalness')]:
  src=q/folder/(stem+'_'+suffix+'.png')
  if not src.is_file():
   assert key=='metalness',src
   continue
  dst=tx/src.name
  if not dst.exists():shutil.copy2(src,dst)
  im=bpy.data.images.load(str(dst),check_existing=True)
  assert tuple(im.size)==(2048,2048),(dst,tuple(im.size))
  if key!='color':im.colorspace_settings.name='Non-Color'
  t=N.new('ShaderNodeTexImage');t.image=im
  if key=='normal':
   z=N.new('ShaderNodeNormalMap');z.inputs['Strength'].default_value=.55;L.new(t.outputs['Color'],z.inputs['Color']);L.new(z.outputs[0],a.inputs['Normal'])
  else:L.new(t.outputs['Color'],a.inputs[{'color':'Base Color','roughness':'Roughness','metalness':'Metallic'}[key]])
  records[n][key]='textures/'+dst.name
 return m
con=tex('Runoff concrete','mat_mossy_concrete_wall','mossy_concrete',3)
pre=tex('Precast ribs','mat_ribbed_precast_cement_cladding','ribbed_precast',2)
tin=tex('Oxide corrugated','mat_rusted_corrugated_metal','rusted_corrugated_metal',2)
steel=inp('Oxidized load steel',(.115,.115,.093),.66,.58)[0]
black=inp('Blackened glass',(.045,.063,.058),.23,.3)[0]
paint=inp('Old sage medical enamel',(.22,.27,.21),.54,.21)[0]
damp=inp('Shallow settled water',(.060,.07,.054),.17,.28)[0]
cloth=inp('Unwashed textile',(.20,.25,.18),.87)[0]
leaf=inp('Rooted moss green',(.115,.163,.067),.84)[0]
lamp,em=inp('Isolated pale yellow lens',(.78,.69,.39),.32)
em.inputs['Emission Color'].default_value=(1,.84,.45,1);em.inputs['Emission Strength'].default_value=3
asset=[]
def add(o,n,m,bev=.02,tile=2):
 o.name=n;o.data.materials.append(m);asset.append(o)
 if o.type=='MESH' and 'Cube' in o.data.name:
  me=o.data;uv=me.uv_layers.active.data
  for f in me.polygons:
   axes=sorted(range(3),key=lambda k:abs(f.normal[k]))[:2]
   for ix in f.loop_indices:
    v=me.vertices[me.loops[ix].vertex_index].co
    uv[ix].uv=(v[axes[0]]/tile+.17,v[axes[1]]/tile+.31)
 if bev:
  mod=o.modifiers.new('Manufactured edge break','BEVEL');mod.width=bev;mod.segments=2
  mod=o.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL')
 return o
def box(n,loc,dim,m,bev=.025):
 dx,dy,dz=(v/2 for v in dim)
 me=bpy.data.meshes.new("Cube authored dimensions")
 me.from_pydata([(-dx,-dy,-dz),(dx,-dy,-dz),(dx,dy,-dz),(-dx,dy,-dz),(-dx,-dy,dz),(dx,-dy,dz),(dx,dy,dz),(-dx,dy,dz)],[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
 me.update();me.uv_layers.new(name="World repeat")
 o=bpy.data.objects.new(n,me);scene.collection.objects.link(o);o.location=loc
 return add(o,n,m,bev,3 if m==con else 2)
def tube(n,a,b,r,m,verts=10):
 A,B=Vector(a),Vector(b)
 bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=(B-A).length,location=(A+B)/2)
 o=bpy.context.object;o.rotation_euler=(B-A).to_track_quat('Z','Y').to_euler()
 return add(o,n,m,0)
def line(n,arr,r,m):
 for a,b in zip(arr,arr[1:]):tube(n,a,b,r,m,8)
def stem(a,b):
 tube('Root vine toward standing water',a,b,.014,leaf,6)
for x,y,z,w,d in [(0,0,-.16,13,15),(0,.2,3.27,13,14),(1,.9,6.64,11,12.6),(1.7,1.45,9.9,9.6,11.5),(1.95,2.1,13,8.9,8.8)]:
 if abs(z-3.27)<.01:
  # Four panels, no face spans the indoor stair aperture.
  for ax,bx,ay,by in [(-6.5,6.5,-6.8,-3.62),(-6.5,3.38,-3.62,2.55),(5.94,6.5,-3.62,2.55),(-6.5,6.5,2.55,7.2)]:
   box('Interior_Upper_slab around actual void',((ax+bx)/2,(ay+by)/2,z),(bx-ax,by-ay,.32),con)
 else:box('Landing slab with weathered structural edge',(x,y,z),(w,d,.32),con)
 if z>0:box('Precast slab fascia',(x,y-d/2,z),(w+.16,.19,.47),pre)
for x in (-6.05,6.05):
 box('Structural side shear wall',(x,0,1.52),(.44,14,3.19),con)
box('Back retaining wall',(0,6.8,1.52),(12.4,.44,3.19),con)
for x,w in [(-4.11,4.3),(4.32,4.1)]:
 box('Entry split pier keeps 3.8m clear',(x,-6.8,1.45),(w,.49,2.90),con)
box('Header over open intake',(0,-6.8,2.9),(4.1,.62,.47),pre)
for z,x0,w,y in [(3.42,0,12.65,-5.95),(6.80,1,10.95,-5.15),(10.06,1.65,9.48,-4.05)]:
 for x in [x0-w*.48,x0-w*.17,x0+w*.16,x0+w*.47]:
  box('Bearing deep precast pier',(x,y,z+1.40),(.44,.55,2.82),pre)
 for j in range(3):
  x=x0+w*(j-1)*.316
  box('Subdued dark upper room behind deep returns',(x,y+.37,z+1.38),(w*.295,.16,2.42),black)
  for xx in [x-w*.147,x+w*.147]:
   box('Recess side return',(xx,y+.08,z+1.38),(.14,.57,2.55),con)
  box('Concrete sill with retained depth',(x,y-.17,z+.32),(w*.30,.51,.19),con)
  if (j+int(z))%2:box('Single oxidized retrofitted privacy panel',(x+.24,y+.14,z+1.24),(w*.172,.063,1.66),tin)
 if z>4:box('Backed upper mass',(x0,1.3,z+1.40),(w-.20,7.55,2.80),con)
 else:
  # Independent physical walls, replacing solid rooms; external deep bays remain.
  for xx in (-4.18,6.15):
   box('Enclosing first ward exterior side wall',(xx,.88,4.93),(.32,11.47,3.01),con)
  box('Enclosing first ward back wall',(.98,6.44,4.93),(10.64,.24,3.01),con)
  box('Ward front shade header seals the deep roof-to-window gap',(1.00,-5.68,6.26),(10.57,.86,.43),pre)
  for xx in (-3.96,-.92,2.15,5.22):
   box('Ward header has anchored junction return',(xx,-5.41,6.39),(.23,.49,.20),con)
  box('First ward side closure to west roof at floor datum',(-5.37,.28,4.00),(1.95,11.0,1.14),con)
for z,x,y,w in [(3.48,2.4,-7.01,7.9),(6.84,-.1,-6.12,7.22),(10.20,2.55,-5.1,6.2)]:
 box('Cantilever maintenance balcony',(x,y,z),(w,1.61,.16),steel)
 for i in range(1,12):tube('Broken interval guardrail picket',(x-w/2+i*w/12,y-.74,z),(x-w/2+i*w/12,y-.74,z+.96),.023,steel)
 tube('Continuous top guardrail',(x-w/2,y-.74,z+.96),(x+w/2,y-.74,z+.96),.038,steel)
 for e in (-1,1):tube('Pier-seated diagonal corbel',(x+e*w*.36,y+.62,z-.91),(x+e*w*.36,y-.64,z-.04),.06,steel)
 for e in (-1,1):
  xx=x+e*w*.34;yy=y+.42
  box('Bolted external HVAC case',(xx,yy,z+1.68),(.66,.45,.69),tin)
  for j in range(6):box('Setback vent ribs',(xx,yy-.237,z+1.45+j*.085),(.52,.025,.028),steel,.004)
for k in range(2):
 for i in range(17):
  t=i/16
  box('External service stair metal tread',(4.9-k*1.5,-7.17+k*.84+(t-.5)*.93,3.50+k*3.34+t*3.30),(.89,.24,.077),steel,.009)
for a in [-4.5,-4.35,-4.21]:
 line('Sagged electrical feeder with fixed anchors',[(x,-6.47,7.31-1.04*math.sin(i*math.pi/14)) for i in range(15) for x in [a+i*.54]],.023,steel)
tube('Roof tank shell',(2.82,2.32,13.24),(2.82,2.32,14.72),1.0,steel,28)
for j in range(4):
 x=2.82+.61*math.cos(j*math.pi/2);y=2.32+.61*math.sin(j*math.pi/2);tube('Tank leg seated on roof',(x,y,13.10),(x,y,13.35),.055,steel)
for x,z,h in [(-1.96,13.25,.57),(3.2,13.25,.57),(4.6,13.26,.44)]:
 box('Truncated leaking rooftop parapet',(x,-2.08,z),(2.0,.2,h),con)
for k in range(12):
 x=rng.uniform(-2.9,5.0);z=rng.choice([3.45,6.84,10.05])
 a=(x,-6.30,z);b=(x+rng.uniform(-.23,.23),-6.36,z-rng.uniform(.36,1.82))
 stem(a,b)
 for j in range(6):
  t=j/6;v=Vector(a).lerp(Vector(b),t)
  o=box('Small weathered vine leaf',v,(rng.uniform(.074,.19),.032,.093),leaf,0);o.rotation_euler[1]=rng.random()
# Quiet floor-depth clues support use without crossing central corridor.
for x in (-5.79,5.79):
 for y in (-4.9,-1.1,2.68,5.4):
  box("Flush removable enamel washdown panels",(x,y,.68),(.055,2.65,1.17),paint,.012)
for x in (-4.36,4.55):
 for y in ((-2.95,4.47) if x<0 else (-5.78,4.47)):
  box("Left-luggage intake shallow shelf",(x,y,.66),(.69,.61,.066),steel)
  for dx in (-.24,.24):
   tube("Salvage shelf angle leg",(x+dx,y,.03),(x+dx,y,.63),.030,steel)
  for i in range(3):
   box("Unmarked closed medical bin",(x-.21+i*.22,y,.79),(.15,.32,.18),paint,.019)
# Original clinical intent: two true triage berths and waiting off the four-metre central clear line.
for x in (-4.1,2.35):
 for y in (-.5,3.05):
  for dx in (-.40,.40):
   for dy in (-.88,.88):tube('Cot frame foot',(x+dx,y+dy,.05),(x+dx,y+dy,.54),.028,steel)
  box('Enamel triage cot frame',(x,y,.47),(.9,1.99,.09),paint)
  box('Collapsed patient mattress',(x,y,.62),(.86,1.91,.25),cloth,.087)
  box('Folded head pad',(x,y+.65,.789),(.57,.40,.10),cloth,.033)
  tube('Salvage IV stand',(x-.64,y+.56,.04),(x-.64,y+.56,1.82),.023,steel)
  tube('Bent IV cross fitting',(x-.78,y+.56,1.82),(x-.5,y+.56,1.82),.021,steel)
  for j in range(9):
   d=j*.123
   box('Gathered curtain fold',(x+(.82 if x>0 else -.82)+math.sin(j*1.4)*.033,y-.80+d,1.46),(.054,.155,1.71),cloth,.012)
box('Sage salvage check-in desk off central aisle',(-4.05,-4.52,.55),(2.38,.73,1.10),paint)
for x,y in [(-3,-2.7),(4.92,-4.92),(-4.98,5.6),(3.85,5.65)]:
 box('Sealed triage supply tin',(x,y,.24),(.65,.51,.44),steel)
for i in range(23):
 x=rng.choice([-1,1])*rng.uniform(2.4,5.8);y=rng.uniform(-6.7,6.0)
 o=box('Water and spalling kept out of central walk',(x,y,.013),(rng.uniform(.12,.56),rng.uniform(.18,.55),.018),damp if i%3 else con,.004);o.rotation_euler.z=rng.random()*3.14
box('Blade_Clinic rusted perpendicular backing',(-3.54,-7.08,2.81),(.10,1.06,.92),tin)
for y,z,w in [(-7.2,3.02,.45),(-7.21,2.79,.59),(-7.35,2.67,.15)]:
 box('Blade_Clinic abstract nonemissive relief',(-3.602,y,z),(.036,w,.073),pre)
for x,y,z in [(0,-5,2.72),(1.8,1.35,2.96)]:
 box('Fixture armored metal housing',(x,y,z),(.19,.88,.11),steel)
 lens=box('Fixture pale-yellow diffuser',(x,y,z-.066),(.13,.74,.042),lamp)
 bpy.ops.object.light_add(type='AREA',location=(x,y,z-.105));ls=bpy.context.object;ls.name='Practical_'+lens.name;ls.data.energy=104 if y<0 else 145;ls.data.color=(1,.87,.63);ls.data.size=.70
# Detail that escaped the first oblique playability model: physical support and occupied side silhouette.
for k in range(2):
 x=4.9-k*1.5;y=-7.17+k*.84;z=3.50+k*3.34
 # Existing 17-tread centers above; two side stringers reach the floor level bearings.
 for dx in (-.38,.38):
  tube("Steel stair stringer seats on both balconies",(x+dx,y-.49,z-.13),(x+dx,y+.49,z+3.20),.055,steel)
  tube("External stair continuous side guard",(x+dx,y-.49,z+.80),(x+dx,y+.49,z+4.19),.032,steel)
  for t in (.08,.27,.50,.72,.91):
   tube("Stair guard stanchion",(x+dx,y-.465+.93*t,z+3.30*t),(x+dx,y-.465+.93*t,z+.88+3.30*t),.025,steel)
# Sidewall volumes: actual added oxygen and plant enclosure supported by distinct slab and corbels.
for z,xx,yy,w in [(3.50,6.10,-.43,4.98),(6.82,6.35,1.55,3.42),(10.10,6.38,.66,2.61)]:
 box("Side utility apron on inherited floor datum",(xx+.16,yy,z),(.96,w,.29),pre)
 box("Recessed plant aperture inside frame",(xx+.025,yy,z+1.37),(.045,w-.38,2.26),black)
 for j,t in enumerate([-.45,-.15,.17,.46]):
  y=yy+w*t
  box("Thick concrete side plant face rib",(xx+.13,y,z+1.45),(.44,.21,2.76),pre)
  if j<=2:
   box("Detachable side utility panel shifted on datum",(xx+.24,y+w*.13,z+.91),(.11,w*.22,1.25),tin)
  if j in [0,2]:
   tube("Side-room supporting angled steel saddle",(xx-.48,y,z-.65),(xx+.55,y,z-.08),.11,steel)
 for e in [-1,1]:
  box("Side service bay shoulder",(max(xx-.31,6.43) if z<4 else xx-.31,yy+e*w*.46,z+1.29),(.91,.24,2.59),con)
for y,z in [(-2.75,3.34),(-3.10,6.68),(-2.88,10.0)]:
 line("Continuous rain riser follows two slab edges",[(6.09,y,z-2.62),(6.29,y,z-2.40),(6.29,y,z-.14),(6.47,y,z+.02)],.055,steel)
for x,y in [(1.15,2.47),(3.90,3.52),(4.65,1.46)]:
 box("Roof air duct on flashed equipment curb",(x,y,13.29),(.75,.83,.43),tin)
 tube("Rusted vent pipe and smoked collar",(x,y,13.50),(x,y,14.40 if x>4 else 13.95),.093,steel)
 tube("Tall flue cap",(x,y,14.42 if x>4 else 13.97),(x,y,14.50 if x>4 else 14.05),.151,steel)
for x in (-1.9,1.95):
 box("Chunky precast intake end return",(x,-6.65,1.32),(.20,.75,2.64),pre)
for j in range(7):
 x=3.7+rng.uniform(-.7,.62);y=-6.1+rng.uniform(-.29,.24)
 o=box("Sawn-off abandoned triage case pile",(x,y,.07+j*.01),(.15+.022*j,.10+.033*j,.14),tin if j%2 else paint,.015)
 o.rotation_euler.z=rng.random()*2.2
# Clinic-specific public entry: intake canopy, unlit vertical wayfinding and separate dry waiting point.
box("Distinct public intake flat awning slab",(0,-7.24,2.71),(4.46,1.73,.18),tin)
for x in (-1.83,1.87):
 tube("Intake canopy steel tie into original precast header",(x,-6.49,2.96),(x,-7.97,2.73),.055,steel)
 box("Intake awning fascia seat over recessed jamb",(x,-7.17,2.67),(.24,1.51,.14),steel)
box("Intake projecting old fascia",(0,-8.09,2.63),(4.52,.09,.33),paint)
for x,z,w,col in [(-1.08,2.65,.47,pre),(-.20,2.68,.61,pre),(.73,2.64,.29,pre),(1.26,2.61,.46,pre)]:
 box("Faded direction glyph cast into awning fascia",(x,-8.147,z),(w,.022,.040),col,.003)
 box("Faded glyph transverse stem",(x+.11,-8.15,z+.022),(.045,.029,.13),col,.003)
box("Triage marker stacked pillbox sign housing",(-2.42,-6.99,1.52),(.72,.20,1.68),tin)
for j in range(3):
 z=1.02+j*.48
 box("Triage wayfinding inked swatch",(-2.42,-7.112,z),(.50,.036,.39),paint,.009)
 for k in range(j+1):
  box("Triage faded stamped pictogram",(-2.56+k*.115,-7.143,z),(.062,.032,.20-k*.035),pre,.004)
# Accessible street waiting spot left of intake: integrated seat and handhold off the center entry.
box("Waiting recess weathered ledge fixed to the wall",(-4.12,-7.22,.49),(2.02,.62,.12),steel)
for x in (-4.89,-3.37):
 tube("Waiting bench support hits ground",(x,-7.33,.02),(x,-7.33,.44),.046,steel)
tube("Old curbside attendant rail",(-4.82,-7.43,.80),(-3.41,-7.43,.80),.036,steel)
for x in (3.74,4.52,5.35):
 box("Old sealed waiting privacy panels along street wall",(x,-7.063,1.22),(.61,.069,1.60),pre)
# One shifted add-on makes salvage ducts distinguish the former isolation floor from the upper ward.
box("Left isolation exhaust cage service add-on",(-4.46,-6.42,5.03),(2.37,1.45,2.32),steel)
box("Deep black left exhaust recess",(-4.46,-7.18,5.18),(2.03,.062,1.73),black)
for j in range(8):
 box("Isolation louver purposeful horizontal bay",(-4.46,-7.231,4.53+j*.159),(1.95,.07,.053),tin,.009)
for x in (-5.24,-3.73):
 tube("Cantilever plant saddle grounded to front pier",(x,-5.71,3.76),(x,-7.19,4.11),.074,steel)
line("Cracked isolator rooftop return duct",[(-4.91,-6.62,5.70),(-4.92,-6.62,7.03),(-4.93,-5.72,7.63),(-4.95,-5.72,8.86)],.14,steel)
# Three upper zones have distinct uses: screened quiet ward, closed mechanical plenum, unused rooms.
box("Ward translucent protective screen only on second floor",(2.34,-5.84,8.27),(2.64,.10,1.89),paint)
for i in range(6):
 box("Triage wardrobe protective fins",(1.26+i*.41,-5.92,8.27),(.053,.14,1.79),steel,.009)
for i in range(2):
 box("Top roof equipment dark vent cover on uneven supports",(3.28+i*.63,1.43,13.68+i*.16),(.48,.64,.53),tin)
# A band of rooted side growth starts exactly under service drains and tails off outside the intake.
for j in range(13):
 y=-2.75+rng.uniform(-.44,.28);z=6.67; x=6.43
 end=z-rng.uniform(.75,2.74)
 pts=[(x,y,z), (x+.034,y-rng.uniform(.02,.18),z-.52),(x+.021,y+rng.uniform(-.15,.17),end)]
 line("Wet side-return vine actually starts at downpipe",pts,.022,leaf)
 for k in range(5):
  t=k/5;v=Vector(pts[0]).lerp(Vector(pts[2]),t)
  o=box("Damp side-return foliage scales",v+Vector((.027,rng.uniform(-.17,.17),0)),(.036,.13,.13),leaf,.006);o.rotation_euler.x=rng.random()*4.0
# Interior ground-to-first-floor care stair; upper facade tiers above it are not walkable.
stx,ystart,width=4.66,-3.46,2.38
count,top,tread=20,3.43,.3005
rise=top/count
for i in range(count):
 y=ystart+(i+.5)*tread
 z=(i+1)*rise
 box('Interior_Stair open-riser tread',(stx,y,z-.045),(width,tread+.024,.09),steel,.012)
for dx in (-1.135,1.135):
 for zoff,r,lab in [(-.12,.056,'Interior_Stair paired bearing stringer'),(.91,.027,'Interior_Stair handrail')]:
  tube(lab,(stx+dx,ystart-.08,zoff),(stx+dx,2.55,top+zoff),r,steel)
 for i in (0,4,8,12,16,19):
  y=ystart+i*tread
  z=(i+1)*rise
  tube('Interior_Stair baluster',(stx+dx,y,z),(stx+dx,y,z+.88),.023,steel)
# Short flush landing on far side of shaft, continuing left toward ward clear lane.
box('Interior_Upper landing flush wear plate',(4.66,3.19,3.433),(2.47,1.19,.006),paint,0)
for x in (3.525,5.795):
 tube('Interior_Upper landing edge rail',(x,2.50,4.33),(x,3.36,4.33),.026,steel)
 for y in (2.58,3.27):tube('Interior_Upper guard fixed to landing',(x,y,3.44),(x,y,4.33),.023,steel)
tube('Interior_Upper shaft guard ends at far exit',(3.37,-3.51,4.33),(3.37,2.48,4.33),.029,steel)
for j in range(11):
 y=-3.49+j*.56
 tube('Interior_Upper void rail anchored outside the opening',(3.36,y,3.43),(3.36,y,4.33),.019,steel)
# Ward occupies front-left of stair return, not a stack of closed adjacent apartments.
for j,y in enumerate((-1.55,1.35,4.65)):
 xx=-2.0
 for dx in (-.35,.35):
  for dy in (-.72,.72):tube('Interior_Ward recovery cot leg',(xx+dx,y+dy,3.44),(xx+dx,y+dy,3.94),.028,steel)
 box('Interior_Ward enamel cot unit',(xx,y,3.93),(.82,1.75,.15),paint)
 box('Interior_Ward uneven canvas mattress',(xx,y,4.08),(.79,1.70,.19),cloth,.040)
 box('Interior_Ward removable quiet screen',(xx-.72,y-.13,4.27),(.06,1.42,1.64),cloth,.011)
box('Interior_Ward utility partition outside aisle',(-3.67,.92,4.21),(.19,6.40,1.52),paint)
for y in (-4.82,5.43):box('Interior_Ward closed salvage footlocker',(-2.34,y,3.69),(.77,.65,.49),tin)
box('Interior_Ward pale lamp armored housing',(0.10,1.7,6.18),(.19,.88,.11),steel)
box('Interior_Ward visible pale diffuser',(0.1,1.7,6.105),(.13,.74,.042),lamp)
bpy.ops.object.light_add(type='AREA',location=(.10,1.7,6.063))
wl=bpy.context.object;wl.name='Practical_Ward';wl.data.color=(1,.87,.63);wl.data.energy=100;wl.data.size=.68
wl.rotation_euler=(Vector((4.66,.55,2.38))-wl.location).to_track_quat('-Z','Y').to_euler()
# Superseded shaft/cot ownership never leaves the preserved ground-only stage.
# Raised unlit medical wayfinding: high-contrast cross and simple cot silhouette; no protected red cross mark.
med=inp('Faded off-white clinical wayfinder paint',(.47,.47,.36),.89)[0]
box('Sign_Clinic pale vertical cross stem',(-2.42,-7.183,2.00),(.087,.028,.33),med,.007)
box('Sign_Clinic pale horizontal crossbar',(-2.42,-7.183,2.00),(.32,.028,.093),med,.007)
box('Sign_Clinic cot glyph mattress',(-2.40,-7.183,1.53),(.31,.028,.063),med,.006)
box('Sign_Clinic cot glyph head end',(-2.55,-7.183,1.56),(.054,.028,.14),med,.006)
for x in (-2.51,-2.29):box('Sign_Clinic cot glyph leg',(x,-7.183,1.46),(.033,.028,.09),med,.004)
# Evaluation excludes preview-set dressing and verifies actual modifiers under budget.
d=bpy.context.evaluated_depsgraph_get()
parts=[]
for o in asset:
 e=o.evaluated_get(d);m=e.to_mesh();m.calc_loop_triangles()
 parts.append(dict(name=o.name,triangles=len(m.loop_triangles),material=o.data.materials[0].name));e.to_mesh_clear()
tris=sum(t['triangles'] for t in parts);assert tris<150000,tris
scene.render.engine='CYCLES';scene.cycles.samples=12;scene.cycles.use_denoising=True
scene.world=bpy.data.worlds.new('Open green-gray overcast');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.39,.48,.43,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.69
scene.render.resolution_x=850;scene.render.resolution_y=675;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
def cam(pos,look,lens):
 bpy.ops.object.camera_add(location=pos);o=bpy.context.object;o.rotation_euler=(Vector(look)-o.location).to_track_quat('-Z','Y').to_euler();o.data.lens=lens;scene.camera=o
cam((20,-24,16),(0,-.4,6.1),47)
bpy.ops.object.select_all(action='DESELECT')
for o in asset:o.select_set(True)
bpy.ops.export_scene.fbx(filepath=str(p/'clinic_v2_ward_combined.fbx'),use_selection=True,path_mode='RELATIVE',axis_forward='-Z',axis_up='Y',use_mesh_modifiers=True,add_leaf_bones=False)
original_interior=set('Flush removable enamel washdown panels|Left-luggage intake shallow shelf|Salvage shelf angle leg|Unmarked closed medical bin|Cot frame foot|Enamel triage cot frame|Collapsed patient mattress|Folded head pad|Salvage IV stand|Bent IV cross fitting|Gathered curtain fold|Sage salvage check-in desk off central aisle|Sealed triage supply tin|Water and spalling kept out of central walk|Fixture armored metal housing|Fixture pale-yellow diffuser'.split('|'))
def is_inside(o):
 return o.name.startswith('Interior_') or o.name.split('.')[0] in original_interior or (o.name.startswith('Landing slab with weathered structural edge') and o.location.z<0)
roles={k:[] for k in ('shell','interior')}
for o in asset:roles['interior' if is_inside(o) else 'shell'].append(o)
for k,r in roles.items():
 bpy.ops.object.select_all(action='DESELECT')
 for o in r:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(p/('clinic_v2_ward_'+k+'.fbx')),use_selection=True,path_mode='RELATIVE',axis_forward='-Z',axis_up='Y',use_mesh_modifiers=True,add_leaf_bones=False)
def cast(start,vec,dist):
 h,at,n,i,o,w=scene.ray_cast(d,Vector(start),Vector(vec),distance=dist)
 return (o.name,list(at)) if h else None
stair=[]
for j in range(count):
 z=rise*(j+1);y=ystart+(j+.5)*tread
 for x in (stx-.80,stx,stx+.80):
  under=cast((x,y,z+.08),(0,0,-1),.16)
  overhead=cast((x,y,z+.13),(0,0,1),1.98)
  stair.append({'step':j+1,'xyz':[x,y,z],'walk_surface':under,'headspace_block':overhead})
walk=[]
for label,a,b,z in [('ground_entry',(0,-7.25),(0,4.6),0),('ground_to_foot',(0,-3.60),(4.66,-3.60),0),('upper_landing',(4.66,2.62),(4.66,3.82),top),('upper_ward_connector',(4.66,3.63),(.1,3.63),top),('upper_ward_spur',(.1,3.63),(.1,-3.28),top)]:
 vector=Vector((b[0]-a[0],b[1]-a[1],0))
 blocked=[(h,cast((*a,z+h),vector.normalized(),vector.length)) for h in (.2,.95,1.65,2.05)]
 floor=[cast((a[0]+(b[0]-a[0])*k/8,a[1]+(b[1]-a[1])*k/8,z+.16),(0,0,-1),.29) for k in range(9)]
 walk.append({'route':label,'blocked':blocked,'floor':floor})
(p/'route_authoring.json').write_text(json.dumps({'clear_stair_width_between_rails_m':2.216,'stair_going_m':tread,'rise_m':rise,'stair':stair,'route':walk,'files':{k:{'mesh_count':len(v),'members':[o.name for o in v]} for k,v in roles.items()},'neither_roof_nor_higher_tiers_playable':True},indent=2))
print('WARD AUTHORING',sum(t['walk_surface'] is not None for t in stair),len(stair),sum(t['headspace_block'] is None for t in stair),len(stair),[(m['route'],sum(h[1] is None for h in m['blocked']),sum(x is not None for x in m['floor'])) for m in walk],flush=True)
for im in bpy.data.images:
 if im.source=='FILE':im.filepath='//textures/'+Path(im.filepath).name
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(p/'clinic_v2_ward.blend'))
from hashlib import sha256
def packed(name,objects):
 f=p/name; ids={o.name for o in objects}
 return dict(file=name,sha256=sha256(f.read_bytes()).hexdigest(),mesh_count=len(ids),triangles=sum(x['triangles'] for x in parts if x['name'] in ids))
outputs={k:packed('clinic_v2_ward_'+k+'.fbx',r) for k,r in roles.items()}
outputs['combined_reference_only']=packed('clinic_v2_ward_combined.fbx',asset)
(p/'manifest.json').write_text(json.dumps(dict(title='Clinic V2 staged ward candidate',unit='meter',up='Z in Blender',total_tris=tris,parts=parts,materials=records,fbx='clinic_v2_ward_combined.fbx',fbx_role='combined reference only',outputs=outputs,practicals=[{'role':'intake','xyz':[0,-5,2.615]},{'role':'ground_triage','xyz':[1.8,1.35,2.855]},{'role':'upper_ward_and_stair','xyz':[.10,1.7,6.063],'target_xyz':[4.66,.55,2.38]}],scope='Ground triage and first upper ward; no higher tiers playable and no engine validation'),indent=2))
for name,loc,aim,fov in [('exterior',(20,-24,16),(0,-.4,6.1),47),('intake',(1.65,-13.9,1.75),(-.4,-5.2,2.37),34),('triage',(1.55,-3.5,1.56),(-3.8,2.65,1.12),29),('ward',(3.0,4.65,4.95),(-.90,-.35,4.38),27),('stair',(3.49,-4.96,1.52),(4.88,.90,2.68),24)]:
 cam(loc,aim,fov);scene.render.filepath=str(p/f'preview_{name}.png');bpy.ops.render.render(write_still=True)
print('CLINIC_TRIS',tris)
