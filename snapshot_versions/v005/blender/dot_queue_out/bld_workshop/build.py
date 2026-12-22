"""The Keel Repair Shop; independent staged workshop."""
import bpy, math, json, shutil
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent;R=D.parents[1]
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def mat(n,folder,stem,tile):
 m=bpy.data.materials.new(n);m.use_nodes=True;m['repeat_m']=tile;ns=m.node_tree.nodes;ll=m.node_tree.links;p=ns.get('Principled BSDF')
 for k,d in (('albedo','Base Color'),('normal_gl','Normal'),('roughness','Roughness')):
  t=ns.new('ShaderNodeTexImage');f=f'{stem}_{k}.png';shutil.copyfile(R/folder/f,D/f);t.image=bpy.data.images.load(str(D/f),check_existing=True);t.image.colorspace_settings.name='sRGB' if k=='albedo' else 'Non-Color'
  if k=='normal_gl':
   q=ns.new('ShaderNodeNormalMap');q.inputs['Strength'].default_value=.70;ll.new(t.outputs['Color'],q.inputs['Color']);ll.new(q.outputs[0],p.inputs[d])
  else:ll.new(t.outputs['Color'],p.inputs[d])
 return m
con=mat('Wet cast concrete','mat_mossy_concrete_wall','mossy_concrete',3)
steel=mat('Corroded structural steel','mat_corroded_steel_plate','corroded_steel_plate',2)
tile=mat('Worn ceramic','mat_stained_ceramic_tile','stained_ceramic_tile',1.2)
panel=mat('Removable composite panel','mat_futuristic_composite_wall_panels','futuristic_composite',2.4)
def finish(o,n,m):
 o.name=n;o.data.materials.append(m); tilem=m['repeat_m'];uv=o.data.uv_layers.active or o.data.uv_layers.new()
 for f in o.data.polygons:
  axis=max(range(3),key=lambda i:abs(f.normal[i]));a,b=[i for i in range(3) if i!=axis]
  for j in f.loop_indices:
   q=o.data.vertices[o.data.loops[j].vertex_index].co;uv.data[j].uv=(q[a]/tilem+.41,q[b]/tilem+.39)
 return o
def box(n,xyz,size,m,be=.009):
 bpy.ops.mesh.primitive_cube_add(size=1,location=xyz);o=bpy.context.object;o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);finish(o,n,m);q=o.modifiers.new('Edge wear radius','BEVEL');q.width=be;q.segments=3;return o
def rod(n,a,b,r,m):
 a,b=Vector(a),Vector(b);bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=r,depth=(b-a).length,location=(a+b)*.5);o=finish(bpy.context.object,n,m);o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o
def marker(n,p):
 o=bpy.data.objects.new(n,None);bpy.context.collection.objects.link(o);o.location=p;o.empty_display_type='CUBE';o.empty_display_size=.07;o['design_marker_only']=True
def slab(n,coords,z,thick,m):
 v=[(x,y,z+zz) for zz in (0,-thick) for x,y in coords];l=len(coords)
 f=[tuple(range(l)),tuple(range(2*l-1,l-1,-1))]+[(i,(i+1)%l,(i+1)%l+l,i+l) for i in range(l)]
 d=bpy.data.meshes.new(n);d.from_pydata(v,[],f);d.update();o=bpy.data.objects.new(n,d);bpy.context.collection.objects.link(o);finish(o,n,m);return o

import random, os
BLOCKOUT=os.environ.get('WORKSHOP_RENDER_MODE')=='blockout'
r=random.Random(17);basement_roll=r.random()
def flat(n,c,rough=.65,metal=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=(*c,1);q.inputs['Roughness'].default_value=rough;q.inputs['Metallic'].default_value=metal;m['repeat_m']=1;return m
black=flat('Sludge rubber',(.038,.045,.036));green=flat('Oxide enamel',(.089,.114,.061));leaf=flat('Soot moss',(.052,.085,.041));ochre=flat('Faded ochre stencil',(.32,.27,.13));glass=flat('Opaque salvage glass',(.069,.074,.063),.45);lamp=flat('glow_a',(.63,.55,.32))
q=lamp.node_tree.nodes.get('Principled BSDF');q.inputs['Emission Color'].default_value=(.9,.81,.47,1);q.inputs['Emission Strength'].default_value=1.6
wet=mat('Wet lane asphalt','mat_wet_cracked_asphalt','wet_cracked_asphalt',3)
def line(n,a,b,w,m):
 a,b=Vector(a),Vector(b);o=box(n,(a+b)/2,(w,w,(b-a).length),m,min(.02,w*.15));o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o
def span(n,xlo,xhi,y,zlo,zhi,m=con):return box(n,((xlo+xhi)/2,y,(zlo+zhi)/2),(xhi-xlo,.38,zhi-zlo),m)
S=set(bpy.context.scene.objects)
box('Wet lane and recessed entry apron',(0,-10.75,-.105),(22,2.5,.21),wet)
span('South solid wall left',-10,-5,-9.4,0,3.65)
span('South pier stock',-1,1.7,-9.4,0,3.65)
span('South bench wall',3.4,10,-9.4,0,3.65)
span('Common south lintel',-10,10,-9.4,2.65,3.65)
# Exposed second storey envelope with grouped bays and blank infill; one led roof offset.
box('East high structural perimeter wall',(9.81,0,3.65),(.38,18.8,7.30),con)
box('West independent lower perimeter wall',(-9.81,0,2.06),(.38,18.8,4.12),con)
span('Rear enclosure',-10,10,9.4,0,7.3)
for x in [-9,-6,0,5.2,6.8,9]:
 box('Anchored frontage pilaster',(x,-9.65,2.55),(.25,.34,5.1),con)
for x0,x1,z in [(-10,-5,4.6),(-5,1.7,4.95),(1.7,10,4.2)]:
 span('Stepped south upper panel frame',x0,x1,-9.4,3.65,z,panel)
 for x in [x0+.45+i*.75 for i in range(int((x1-x0)/.75))]:
  box('Pressed metal edge fold',(x,-9.62,(z+3.65)/2),(.09,.18,z-3.65),steel)
for a,c,lo in [(-6.9,-5,4.6),(-5,-1,4.95),(-1,1.7,4.95),(1.7,4.8,4.2),(5.8,9.9,4.2)]:
 span('Upper repaired cladding deck infill',a,c,-9.39,lo,7.27,panel)
 for x in [a+.25+i*.59 for i in range(int((c-a)/.59))]:
  box('Upper seam clip strip',(x,-9.615,(lo+7.27)/2),(.055,.10,7.27-lo),steel)
for x in [-8.3,-7.3,-6.3,5.3,6.3,7.3,8.3]:
 box('Recess dark-glass bay',(x,-9.622,1.92),(.88,.1,.66),glass)
 for z in [1.68,1.86,2.04,2.22]:box('Retired shop shutter slat',(x,-9.77,z),(.91,.12,.082),steel)
for y in [-8,-4,0,4,8]:
 for x in [-9.2,9.2]:
  box('Roof-bearing steel column',(x,y,3.63),(.31,.37,7.26),steel)
  box('Grounded column shoe',(x,y,.09),(.55,.62,.18),steel)
 line('Roof transverse load tie',(-9.2,y,7.20),(9.2,y,7.20),.24,steel)
 for x,sg in [(-9.2,1),(9.2,-1)]:line('Roof knee brace',(x,y,6.38),(x+sg*1.12,y,7.16),.11,steel)
# Main bay has a smaller shared high roof. Side booth is a physically independent lower abutment.
for y in [-8,-4,0,4,8]:
 box('Main bay retained high/low joint column',(-6.91,y,3.62),(.24,.32,7.24),steel)
 box('Main bay joint repaired ground shoe',(-6.91,y,.081),(.42,.46,.162),con)
 line('Main bay asymmetric cross brace',(-6.91,y,6.4),(-5.8,y,7.2),.11,steel)
for j in range(41):
 x=-6.78+j*.401
 z=7.49+.032*(x+6.78)+.022*math.sin(j*1.7)
 if j in range(11,23):
  A=-2.24+.17*(j-11)+.26*math.sin(j*2);B=2.84-.082*(j-11)+.31*math.sin(j*1.71)
  runs=[(-9.58,A),(B,9.56)]
 elif j in [25,26,27]:runs=[(-9.58,5.1+.48*(j-25)),(6.63+.33*(j-25),9.56)]
 else:runs=[(-9.58,9.56)]
 for lo,hi in runs:
  ma=panel if j%7 in [0,1,2,3] else steel
  box('Main irregular standing seam roof panel',(x,(lo+hi)/2,z),(.397,hi-lo,.114),ma)
  box('Main standing folded seam',(x-.193,(lo+hi)/2,z+.065),(.036,hi-lo,.039),steel)
  if len(runs)>1:
   y=hi if lo<0 else lo;o=box('Peeling storm torn sheet lip',(x,y,z-.036),(.35,.24,.051),steel);o.rotation_euler.x=r.uniform(-.5,.34)
for x in [-2.45,-1.15,.15,1.45]:
 for y0,y1 in [(-2.53,-.7),(2.25,3.48)]:
  line('Ragged sheet tear grounded in purlin',(x,y0,7.20),(x,y1,7.20),.128,steel)
for a,c in [((-2.61,-1.44,7.22),(-1.12,-.82,7.22)),((-1.12,-.82,7.22),(1.44,-.41,7.22)),((-2.6,2.91,7.24),(1.52,2.2,7.24))]:
 line('Torn bay retained transverse tie',a,c,.112,steel)
# South-west lower annex: clamped steel posts, diagonal hips and independently punched service front.
for x in [-10.83,-7.04]:
 for y in [-9.91,-5.71,-1.31,2.85,7.75]:
  z=4.03+(x+10.83)*.47
  box('West lean-to separate anchored post',(x,y,z/2),(.21,.23,z),steel)
  box('West lean-to anchored post heel',(x,y,.074),(.37,.39,.148),con)
  line('West lean-to knee',(x,y,z-.57),(x+.55 if x<-9 else x-.55,y,z-.09),.085,steel)
for i in range(10):
 x=-10.75+i*.405;z=4.11+(x+10.75)*.47
 for lo,hi in [(-10.24,-4.62),(-4.62,3.30),(3.30,8.27)]:
  o=box('West lean-to differently patched sheets',(x,(lo+hi)/2,z),(.43,hi-lo,.102),[steel,panel,con][(i+(lo<0))%3]);o.rotation_euler.y=-.439
for x in [-10.95,-9.8,-8.65,-7.5]:
 box('West lean-to fascia infill panel',(x,-10.02,3.58+(x+10.95)*.34),(1.09,.13,.56),[green,steel,panel][int(abs(x))%3])
box('Lean-to street service shutter backing',(-9.11,-10.04,1.42),(2.81,.196,2.56),green)
for j in range(11):
 o=box('Closed lean-to repair shutter strips',(-9.11,-10.167,.31+j*.20),(2.72,.083,.125),[steel,green,panel][j%3]);o.rotation_euler.y=.014*(j%3-1)
for a in [-10.57,-7.67]:box('Lean-to shutter guides',(a,-10.18,1.46),(.15,.19,2.67),steel)
# A usable side collection point, visible at human height, out of main doorway x -5..-1.
box('Repair parts dispatch hatch frame',(-7.23,-9.97,1.68),(.73,.24,1.18),steel)
box('Repair parts dispatch hatch dark infill',(-7.23,-10.105,1.69),(.59,.052,.94),glass)
box('Repair parts dispatch hatch ledge',(-7.23,-10.29,1.18),(.94,.54,.088),steel)
for x,y in [(-11.19,-11.03),(-10.61,-11.43),(-7.84,-11.11)]:
 box('Exterior retained parts crate',(x,y,.23),(.45,.52,.46),green)
 box('Exterior parts lidded bead',(x,y,.465),(.47,.55,.054),steel)
 for sy in [-.22,.22]:box('Exterior parts crate band',(x,sy+y,.26),(.48,.046,.40),steel)
for x in [-8.88,-7.88]:
 line('Repair apron compressed-air scuffed riser',(x,-10.24,.10),(x,-10.20,2.68),.065,steel)
 for z in [.44,1.39,2.02]:box('Wall-supported compressed air clip',(x,-10.105,z),(.16,.23,.048),steel)
# Narrow back stairhead bulkhead silhouette, supported by existing rear perimeter and new steel seat/plinth.
for x in [2.93,6.14]:
 box('Rear stairhead seated mast post',(x,8.15,4.13),(.27,.25,8.26),steel)
 box('Rear stairhead foot anchored on subslab',(x,8.15,.095),(.52,.51,.19),con)
box('Rear stairhead service mass',(4.53,8.76,8.12),(3.21,2.01,1.90),green)
box('Rear stairhead setback roof',(4.63,8.82,9.14),(3.53,2.30,.18),steel)
for x in [3.12,3.69,4.29,4.92,5.58]:
 box('Stairhead uneven rear relief panel',(x,9.82,8.11),(.45,.12,.99),[green,steel,panel][int(x*10)%3])
for x in [-6.7,-4.8,-2.9]:
 p=[(x+i*.44,-9.87,4.51-.33*math.sin(i/13*math.pi)+.11*(x+6.7)) for i in range(14)]
 for a,b in zip(p,p[1:]):rod('Slack front service bundle',a,b,.022,black)
 for a in (p[0],p[-1]):line('Cable anchored to facade',a,(a[0],-9.55,a[2]),.095,steel)
box('Canopy rail',(-3,-10.2,3.28),(5.2,.16,.18),steel)
for x in [-5.6,-3,-.4]:
 line('Canopy bearing bracket',(x,-9.60,2.85),(x,-10.25,3.26),.11,steel)
for i in range(17):
 x=-5.53+i*.31;o=box('Patchwork canopy ribbed pan',(x,-10.06,3.38),(.30,1.27,.075),steel);o.rotation_euler.x=.06
box('Blade_RepairGlyph',(-5.12,-10.03,2.85),(.15,.65,.78),green)
for i,(y,z) in enumerate([(-10.23,2.67),(-10.0,2.71),(-9.87,2.58)]):
 line('Faded invented glyph stroke',(-5.215,y,z),(-5.215,y-.03,z+.24),.035,ochre)
for x in [-7.3,7.5]:
 box('Vertical roof drain',(x,-9.82,2.80),(.13,.16,5.55),steel)
 for z in [.75,2.1,3.9,5.4]:box('Drain band anchored to facade',(x,-9.72,z),(.23,.29,.045),steel)
 for i in range(7):
  xx=x+r.uniform(-.26,.26);zz=.07+r.uniform(.18,1.48)
  line('Damp base growth stem',(xx,-9.68,.03),(xx+.12,-9.81,zz),.025,leaf)
  box('Damp base leaf',(xx+.12,-9.81,zz),(.15,.05,.13),leaf)
for x in [-7.0,7.2]:
 for i in range(4):
  y=7.16+i*.49;box('Roof vent chassis anchor',(x,y,7.78),(1.85,.35,.14),steel)
 box('Roof extraction stack sheet case',(x,7.95,8.08),(1.51,1.36,.56),panel)
 for y in [7.5,7.75,8,8.25]:box('Roof louver with dented flange',(x,y,8.42),(1.57,.15,.075),steel)
# Repair aperture is a retained removed extraction skylight: steel purlin edges support bent panel lips.
for x in [-1.25,1.15]:
 line('Failed extractor aperture trimmer',(x,-1.12,7.22),(x,4.12,7.22),.165,steel)
 for y in [-.76,1.14,3.82]:
  line('Aperture diagonal hang bracket',(x,y,7.14),(x-.50 if x<0 else x+.50,y,7.45),.072,steel)
for y in [-.82,.09,.95,3.32,3.88]:
 o=box('Bent salvaged flashing edge',(-1.13,y,7.43),(.29,.54,.054),green);o.rotation_euler.y=r.uniform(-.33,.24)
for yy in [-.86,-.42,3.51,3.83]:
 line('Cut roof bent retaining clip',(1.16,yy,7.52),(.97,yy+.08,7.27),.044,steel)
shell=[o for o in bpy.context.scene.objects if o not in S]
S=set(bpy.context.scene.objects)
for x,w in [(-3,4.0),(2.55,1.7)]:
 box('Flush threshold supported concrete bridge',(x,-9.3375,-.11),(w,.325,.22),con,0)
 box('Threshold concrete continuous ground seat',(x,-9.3375,-.28),(w,.37,.13),con,0)
box('Walkable shop datum slab',(0,0,-.11),(19.2,18.35,.22),con)
# Shop lane x -3; bench x+4; stock room back-west, office back-east.
for x in [-5.2,5.1]:
 box('North room return',(x,7.0,1.72),(.20,4.6,3.44),con)
for a,c in [(-9.60,-7.65),(-6.4,-4.1),(-2.6,5.92),(8.52,9.60)]:
 span('North room corridor partition',a,c,4.80,0,3.5)
for a,c in [(-7.65,-6.4),(-4.1,-2.6),(5.92,6.80)]:span('Room portal steel header',a,c,4.80,2.35,3.5,steel)
for x in [-8.8,-5,4.8,8.7]:
 box('Mezzanine supporting post',(x,5.32,1.72),(.24,.24,3.44),steel)
 box('Mezzanine post base plate',(x,5.32,.057),(.41,.43,.114),steel)
box('Mezzanine walk slab',(0,7.48,3.575),(19.16,3.75,.25),con)
for x in [-8.8,-5,4.8,8.7]:
 line('Mezzanine chair bearing beam',(x,5.35,3.45),(x,9.3,3.45),.21,steel)
for x in [-9.35,-6.1,-3,0,3,6,7.0,9.28]:
 line('Mezzanine handrail anchored to slab',(x,5.64,3.6),(x,5.64,4.75),.083,steel)
for x0,x1 in [(-9.35,6.75),(8.48,9.28)]:
 line('Mezzanine main fall rail',(x0,5.64,4.70),(x1,5.64,4.70),.092,steel)
 # Distinct side of staircase entry (x=7.65).
for i in range(20):
 y=-.145+.30*i;z=3.70*(i+1)/20
 box('Shop stair concrete tread',(7.65,y,z-.068),(1.57,.312,.136),con,.008)
for s in [-1,1]:
 x=7.65+s*.76;line('Stair contact steel stringer',(x,-.31,-.10),(x,5.77,3.62),.17,steel)
 line('Stair salvage railing',(x,-.31,1.15),(x,5.77,4.78),.074,steel)
 for i in [0,4,8,12,16,19]:
  y=-.145+.30*i;z=3.70*(i+1)/20;line('Stair clamp upright',(x,y,z-.07),(x,y,z+1.01),.055,steel)
# A repair task mid-stream: vise is set over an open motor casing, disconnected lead and parts order visible at human scale.
for x in [2.07,4.34]:box('Workbench taskboard frame upright',(x,-5.86,1.48),(.052,.074,.77),steel)
box('Workbench stained maintenance taskboard',(3.2,-5.855,1.68),(2.27,.073,.50),panel)
for i in range(5):
 x=2.31+i*.38;line('Workbench numbered tool hook',(x,-5.79,1.77),(x,-5.71,1.71),.020,steel)
for i in range(3):
 x=2.58+i*.20;box('Workbench hex screw sorted in bin',(x,-5.50,1.132),(.038,.04,.036),steel)
# Teardown casing sits on two actual blocks, with an exposed shaft and its disconnected power leg.
for x in [3.22,3.62]:
 box('Bench motor cradle seated cleat',(x,-5.42,1.139),(.14,.23,.073),green)
rod('Bench open motor casing',(3.15,-5.41,1.26),(3.71,-5.41,1.26),.124,steel)
rod('Bench removed motor shaft',(3.72,-5.41,1.26),(3.98,-5.41,1.26),.041,steel)
for i in range(8):
 a=i*math.pi/4
 x0,y0=3.72,-5.41+.127*math.cos(a);z0=1.26+.127*math.sin(a)
 line('Bench rust cooling fin',(3.19,y0,z0),(x0,y0,z0),.024,green)
P=[(3.19,-5.41,1.22),(3.07,-5.23,1.12),(3.2,-5.08,1.11),(3.48,-5.16,1.11)]
for a,c in zip(P,P[1:]):rod('Bench disconnected motor lead',a,c,.014,black)
# Real kit donor: local standalone steel locker use if the canonical FBX exists; otherwise original fixture from cited interior kit materials.
# Paired practical bench: disconnected bench vise, pivot feet, anvil blocks, catch pans, hand tools, wall pegging.
for x in [2.0,4.4]:
 for y in [-5.72,-4.91]:
  box('Workbench rooted leg',(x,y,.49),(.14,.15,.98),steel)
  box('Workbench heel plate',(x,y,.032),(.25,.25,.064),steel)
box('Workbench scarred steel top',(3.2,-5.3,1.01),(2.80,1.16,.18),steel)
box('Workbench parts tray',(3.2,-5.34,.38),(2.55,.63,.07),panel)
for x in [2.24,3.0,3.85]:
 box('Workbench salvaged drawer carcass',(x,-5.34,.72),(.62,.64,.41),panel)
 box('Workbench pull grip',(x,-4.99,.72),(.32,.06,.052),steel)
box('Fixed vice base',(2.35,-5.29,1.15),(.41,.35,.10),steel)
for x in [2.24,2.49]:box('Separated vise jaw',(x,-5.29,1.31),(.14,.28,.26),steel)
rod('Vise disconnected threaded rod',(2.04,-5.28,1.24),(2.61,-5.28,1.24),.033,steel)
rod('Vise cross handle',(2.04,-5.47,1.24),(2.04,-5.10,1.24),.019,steel)
for i in range(8):
 x=2.66+i*.17;y=-5.58+r.random()*.47
 line('Workbench dropped hand-tool shaft',(x,y,1.126),(x+.115,y+.174,1.126),.025,steel)
 box('Workbench dropped hand-tool grip',(x+.114,y+.178,1.133),(.063,.062,.044),ochre if i%3==0 else black)
# Uneven rack of salvage boxes does not block lane.
for x in [-8.32,-6.95,4.27]:
 for z in [.12,1.13,2.19]:
  box('Stock shelf sheet',(x,8.6,z),(1.10,1.00,.14),steel)
  for k in range(3):
   xx=x-.36+k*.35
   box('Salvage crate with welded corner',(xx,8.71,z+.20),(.27,.54,.24),panel)
 for xx in [x-.53,x+.53]:
  box('Stock shelf planted upright',(xx,8.64,1.35),(.085,1.02,2.7),steel)
for x in [-6.2,1.3]:
 box('Cutoff triage tool board',(x,4.0,1.57),(1.06,.12,1.0),steel)
 for i in range(6):line('Stored pinned wrench',(x-.43+i*.16,3.91,1.21),(x-.38+i*.16,3.91,1.70),.033,steel)
for x,y in [(-7.5,-6.78),(-7.72,-5.8),(5.12,-2.6)]:
 box('Low scrap trolley chassis',(x,y,.31),(.77,.77,.27),panel)
 for dx in [-.29,.29]:
  for dy in [-.28,.28]:rod('Scrap trolley wheel',(x+dx-.05,y+dy,.13),(x+dx+.05,y+dy,.13),.123,black)
donor=R/'prop_workshop_bench_and_tools';track=set(bpy.context.scene.objects)
bpy.ops.import_scene.fbx(filepath=str(donor/'A_corner_repair_bench_vice_and_hand_tools.fbx'))
derived=[o for o in bpy.context.scene.objects if o not in track]
pts=[o.matrix_world@v.co for o in derived if o.type=='MESH' for v in o.data.vertices]
lo=Vector([min(v[k] for v in pts) for k in range(3)]);hi=Vector([max(v[k] for v in pts) for k in range(3)])
offset=Vector((-6.92,-1.85,0))-Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z))
for o in derived:
 if o.parent not in derived:o.location+=offset
 if o.type=='MESH':
  o.name='Kit_CornerBench_'+o.name
  for ss in o.material_slots:
   if ss.material and ('masonry' in ss.material.name.lower() or 'brick' in ss.material.name.lower()):ss.material=con
for im in bpy.data.images:
 f=donor/Path(im.filepath.replace(chr(92),'/')).name
 if f.is_file() and 'masonry' not in f.name:
  shutil.copy2(f,D/f.name);im.filepath=str(D/f.name);im.reload()
lights=[]
for i,(x,y,z) in enumerate([(0,-9.03,2.88),(3.3,-5.32,2.42),(-5.0,7.2,6.32)]):
 # Door and upper work-area fixtures mount to nearby existing deck structure.
 name='Lantern_Workshop_'+str(i+1)
 if i==1:
  for xx in [1.99,4.45]:rod('Workbench lamp cage upright',(xx,-5.88,1.05),(xx,-5.88,2.55),.046,steel)
  line('Workbench lamp support crossbar',(1.99,-5.88,2.55),(4.45,-5.88,2.55),.10,steel)
  line('Workbench angled fixture hanger',(3.3,-5.88,2.55),(3.3,-5.32,2.51),.068,steel)
 elif i==2:rod('Mezz repair lamp threaded hanger',(x,y,7.54),(x,y,z+.14),.036,steel)
 else:
  line('Entrance mount arm',(x,y,z+.1),(x,-9.6,z+.20),.085,steel)
 box('Lantern metal hood',(x,y,z+.054),(.65,.28,.11),steel)
 box(name,(x,y,z),(.52,.18,.044),lamp)
 for jj in range(5):box('Lantern lens cage wire',(x-.24+.12*jj,y,z-.026),(.019,.21,.015),steel)
 lights.append({'mesh':name,'xyz':[x,y,z],'material':'glow_a','rgb_linear':[.9,.81,.47]})
interior=[o for o in bpy.context.scene.objects if o not in S]
sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1
for n,objects in [('shell',shell),('interior',interior)]:
 bpy.ops.object.select_all(action='DESELECT')
 for o in objects:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(D/('keel_workshop_'+n+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',apply_unit_scale=True,path_mode='RELATIVE')
paths={'entry_to_lane':[[-3,-11,0],[-3,-8.4,0],[-3,0,0],[-3,3.9,0]],'bench_access':[[-3,-4.05,0],[.1,-4.05,0],[3.32,-4.05,0]],'stock_room':[[-3.36,3.9,0],[-3.36,5.55,0],[-3.34,7.95,0]],'utility_room':[[6.36,3.9,0],[6.36,5.55,0],[6.36,7.95,0]],'upper_landing':[[7.65,5.72,3.70],[7.65,6.75,3.70],[0,6.75,3.70],[-7,6.75,3.70]]}
doors=[{'mesh':n,'xyz':[x,y,0],'width_m':w,'height_m':h} for n,x,y,w,h in [('Repair_Trolley_Entry',-3,-9.4,4,2.65),('Personnel_Entry',2.55,-9.4,1.7,2.65),('West_Cage',-7.02,4.8,1.25,2.35),('Stock',-3.35,4.8,1.50,2.35),('Utility',6.36,4.8,.88,2.35)]]
treads=[{'p':[7.65,-.145+.30*i,3.70*(i+1)/20]} for i in range(20)]
manifest={'status':'staged','units':'m','axis_up':'Z','origin':[0,0,0],'plot_m':[24,24],'floor_count':2,'basement':{'chance':.30,'seed':17,'roll':basement_roll,'included':False},'doors':doors,'walking_paths':paths,'tread_samples':treads,'chest_slots':[{'xyz':[-7.46,8.52,0]},{'xyz':[-6.8,8.2,3.70]}],'lights':lights,'files':['keel_workshop_shell.fbx','keel_workshop_interior.fbx']}
(D/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
(D/'SOURCE.md').write_text('Keel workshop: original repair architecture, implements the local interior kit concrete shell dimensions and projection conventions; surface sources below inherited unchanged from approved project siblings. R3 split-section: lower braced service lean-to, changed standing-seam bay silhouette with nonrectangular sheet failures and retained ties, back stairhead enclosure, narrow repair dispatch and planted apron clutter. R2 adds ground-seated flush entrances and clears the verified corridor partition from the stair envelope; selected skylight trimmer and an open motor teardown at bench. Reference 8 industrial hierarchy and 10 practical shuttered frontage. No reference pixels reused. Uses local prop_workshop_bench_and_tools canonical A corner repair bench: Poly Haven Bench Vice 01, Wooden Hammer 01, Flathead Screwdriver (CC0), matched SOURCE.md in adjacent kit; remaps masonry-named material to project concrete if applicable. No Studio.\n'+''.join('\n'+(R/f/'SOURCE.md').read_text(encoding='utf-8-sig') for f in ['mat_mossy_concrete_wall','mat_corroded_steel_plate','mat_stained_ceramic_tile','mat_futuristic_composite_wall_panels','mat_wet_cracked_asphalt']),encoding='utf-8')
sc.world.color=(.24,.29,.25);sc.render.engine='CYCLES';sc.cycles.samples=4 if BLOCKOUT else 12;sc.cycles.use_denoising=True
def area(loc,target,w,energy,col):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=energy;o.data.size=w;o.data.color=col;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
area((1,-15,20),(0,-4,2),14,4400,(.82,.94,.88))
area((0,1,12),(2,-3,0),6,1450,(.78,.88,.84))
for t in lights:
 x,y,z=t['xyz'];area((x,y,z-.06),(x,y+.5,z-2.3),.55,145,(1,.88,.61))
bpy.ops.object.camera_add();cam=bpy.context.object;sc.camera=cam;sc.render.resolution_x=640 if BLOCKOUT else 1920;sc.render.resolution_y=360 if BLOCKOUT else 1080;sc.render.resolution_percentage=100
for n,eye,target,lens in [('streetside',(-13.8,-21.5,1.71),(-2.6,-9.8,3.45),30),('workbench',(.67,-3.27,1.58),(3.05,-5.26,1.37),32),('rear_roof',(-16,16,13.5),(0,1,5.04),31)]:
 cam.location=eye;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;sc.render.filepath=str(D/(('blockout_' if BLOCKOUT else 'preview_')+n+'.png'));bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(D/('workshop_blockout.blend' if BLOCKOUT else 'workshop.blend')))




