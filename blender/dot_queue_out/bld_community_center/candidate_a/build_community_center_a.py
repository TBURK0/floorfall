"""Floorfall community center candidate A authored candidate. Run only in an approved Blender session."""
import bpy, math, json, random, shutil
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent
Q=D.parent.parent
# Preserve V1 plot topology, rather than raw stud dimensions; new brief is a 48 m plot.
# V1 conversion is recorded rather than confused with new plot convention.
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
r=random.Random(197)
groups={'shell':[],'interior':[],'stage':[]};marks={'doors':[],'stairs':[],'lights':[],'chest_slots':[]}
def material(name,rgb,rough,asset=None,stem=None,emit=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;p=t.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Roughness'].default_value=rough
 p.inputs['Emission Color'].default_value=(*rgb,1);p.inputs['Emission Strength'].default_value=emit
 if asset:
  for suff,dest in [('albedo','Base Color'),('roughness','Roughness'),('normal_gl','Normal')]:
   f=stem+'_'+suff+'.png';src=Q/asset/f;target=D/f
   if not target.exists():shutil.copy2(src,target)
   n=t.nodes.new('ShaderNodeTexImage');n.name=dest;n.image=bpy.data.images.load(str(target),check_existing=True)
   n.image.colorspace_settings.name='sRGB' if suff=='albedo' else 'Non-Color'
   if suff=='normal_gl':
    q=t.nodes.new('ShaderNodeNormalMap');q.inputs['Strength'].default_value=.48
    t.links.new(n.outputs['Color'],q.inputs['Color']);t.links.new(q.outputs['Normal'],p.inputs[dest])
   else:t.links.new(n.outputs['Color'],p.inputs[dest])
 return m
C=material('Mossy Cast Concrete',(.36,.40,.35),.78,'mat_mossy_concrete_wall','mossy_concrete')
M=material('Corroded Panel and Frame',(.24,.26,.24),.66,'mat_corroded_steel_plate','corroded_steel_plate')
T=material('Worn Ceramic Floor',(.29,.31,.28),.45)
G0=material('Dark Glass and Board',(.07,.09,.085),.40)
F=material('Weathered Neutral Sign',(.52,.53,.43),.58)
L=material('Faint Pale-Yellow Diffuser',(.82,.67,.43),.36,emit=1.1)
V=material('Root Growth',(.08,.112,.045),.95)
def box(g,n,p,d,m,b=.025):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.name=n;o.dimensions=d
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 uv=o.data.uv_layers.active
 for poly in o.data.polygons:
  a=max(range(3),key=lambda i:abs(poly.normal[i]));i,j=[k for k in range(3) if k!=a]
  for l in poly.loop_indices:
   v=o.data.vertices[o.data.loops[l].vertex_index].co
   uv.data[l].uv=((v[i]+p[i])/2.4,(v[j]+p[j])/2.4)
 o.data.materials.append(m)
 if b:
  md=o.modifiers.new('Rounded fabricated edge','BEVEL');md.width=b;md.segments=2
 groups[g].append(o);return o
def member(g,n,a,b,w,h,m):
 a,b=Vector(a),Vector(b);o=box(g,n,(a+b)/2,(w,h,(b-a).length),m);o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
 return o
def wall(g,n,y,z,span,h,openings,m=C):
 e=span[0]
 for a,b,base,top in sorted(openings):
  assert a>=e and b<=span[1] and top<=h
  if a>e:box(g,n,((e+a)/2,y,z+h/2),(a-e,.36,h),m)
  if base:box(g,n+' sill',((a+b)/2,y,z+base/2),(b-a,.36,base),m)
  if h>top:box(g,n+' lintel',((a+b)/2,y,z+(h+top)/2),(b-a,.36,h-top),m)
  e=b
 if span[1]>e:box(g,n,((e+span[1])/2,y,z+h/2),(span[1]-e,.36,h),m)
def mark(n,x,y,w,h):marks['doors'].append({'name':n,'center_m':[x,y,0],'normal_axis':'Y','clear_m':[w-.06,h-.035]})
W=8.2; Y=8.1; H=3.62; SZ=3.62
# Inner connected services ring with uncovered lightwell, not a standalone plaza.
# Ground is supported continuously under accessible rooms, apron and the inset catchment lip.
def deck(g,n,x0,x1,y0,y1,z):
 return box(g,n,((x0+x1)/2,(y0+y1)/2,z-.15),(x1-x0,y1-y0,.30),C)
deck('interior','Continuous ground raft',-W,W,-Y,Y,0)
deck('shell','Flush covered approach',-1.72,1.72,-10,-7.88,0)
def frames(g,n,z,ranges):
 for x0,x1,y0,y1 in ranges:deck(g,n,x0,x1,y0,y1,z)
# Ground stair climbs north in west wing beside the ring, with its own rectangular cut.
frames('interior','Upper connective gallery floor',H,[(-8.2,-7.18,-8.1,8.1),(-5.04,-2.35,-8.1,8.1),
 (-7.18,-5.04,-8.1,-5.23),(-7.18,-5.04,.88,8.1),
 (2.35,8.2,-8.1,8.1),(-2.35,2.35,-8.1,-2.40),(-2.35,2.35,2.40,8.1)])
frames('shell','Beam-supported roof ring',2*H,[(-8.2,-2.42,-8.1,8.1),(2.42,8.2,-8.1,8.1),
 (-2.42,2.42,-8.1,-2.48),(-2.42,2.42,2.48,8.1)])
def lintel(n,a,b,z,w=.28,d=.35):member('shell',n,(*a,z),(*b,z),w,d,M)
for x in [-2.49,2.49]:
 for y in [-2.57,2.57]:
  box('interior','Integral lightwell bearing post',(x,y,3.49),(.31,.31,6.99),C)
for z in [3.45,7.07]:
 for x in [-2.50,2.50]:lintel('Collector girder aligned to root posts',(x,-2.65),(x,2.65),z)
 for y in [-2.57,2.57]:lintel('Orthogonal lightwell header on bearing posts',(-2.55,y),(2.55,y),z)
for x in [-W,W]:box('shell','Neighbor-facing blind support wall',(x,0,H),(.39,16.2,2*H),C)
south=[(-1.42,1.42,0,2.55)]
wall('shell','Covered south civic entry',-Y,0,(-W,W),H,south)
wall('shell','North deliveries',Y,0,(-W,W),H,[(-1.05,1.05,0,2.46)])
wall('shell','Upper street vent room assembly',-Y,H,(-W,W),H,[(-5.85,-4.08,.81,2.55),(-1.72,-.10,.88,2.59),(2.41,4.46,.95,2.63)])
wall('shell','North neighbor shear wall',Y,H,(-W,W),H,[])
for z in (0,H):
 y=5.38 if z==0 else 5.02
 wall('interior','Service classroom and repair-room partition',y,z,(-W,W),H,[(-5.17,-3.02,0,2.52),(3.21,5.09,0,2.52)])
 for x,ww in [(-4.095,2.15),(4.15,1.88)]:
  marks['doors'].append({'name':'Room branch','position_m':[x,y,z],'clear_m':[ww-.05,2.485]})
marks['doors'] += [{'name':'Covered intake','position_m':[0,-Y,0],'clear_m':[2.79,2.515]},
 {'name':'Back supplies exit','position_m':[0,Y,0],'clear_m':[2.05,2.425]}]
# Open rain catchment bounded by concrete lip, adjacent gathering/wash areas are not blocked.
for x in [-1.70,1.70]:box('interior','Low water catchment curb',(x,0,.18),(.16,3.40,.36),C)
for y in [-1.70,1.70]:box('interior','Low water catchment curb',(0,y,.18),(3.40,.16,.36),C)
box('interior','Dark stone catchment floor',(0,0,.022),(3.23,3.23,.044),T)
for q in [-2.34,2.34]:
 member('interior','Gallery rail from post to post',(q,-2.36,H+1.06),(q,2.36,H+1.06),.079,.075,M)
 member('interior','Gallery rail from post to post',(-2.34,q,H+1.06),(2.34,q,H+1.06),.079,.075,M)
 for r0 in [-1.82,0,1.82]:
  member('interior','Gallery post on supported deck',(q+.035*(1 if q>0 else -1),r0,H),(q+.035*(1 if q>0 else -1),r0,H+1.06),.069,.069,M)
  member('interior','Gallery post on supported deck',(r0,q+.085*(1 if q>0 else -1),H),(r0,q+.085*(1 if q>0 else -1),H+1.06),.069,.069,M)
sx=-6.1; sy=-5.14
for i in range(20):
 y=sy+i*.288;z=(i+1)*.181
 box('interior','West switch-free flight tread',(sx,y,z-.081),(1.78,.290,.162),M,.009)
for x in [sx-.65,sx+.65]:
 member('interior','Stair bearing steel stringer',(x,sy-.17,.01),(x,sy+5.65,H-.035),.16,.23,M)
for x in [sx-.97,sx+.97]:
 member('interior','Stair grip',(x,sy,1.15),(x,sy+5.47,H+1.0),.072,.072,M)
 for i in [0,4,8,12,16,19]:
  y=sy+i*.288;z=(i+1)*.181
  member('interior','Stair tread-edge guard',(x,y,z),(x,y,z+.96),.063,.063,M)
for x in [-7.19,-5.03]:
 member('interior','Independent upper shaft rail',(x,-5.15,H+.99),(x,.78,H+.99),.068,.068,M)
 for y in [-4.97,-3.2,-1,.62]:member('interior','Shaft edge posts',(x,y,H),(x,y,H+.99),.071,.07,M)
box('interior','Upper supported landing sill',(sx,.77,H-.09),(1.88,.53,.18),M)
marks['stairs']=[{'name':'West flight','positions_m':[[sx,sy+i*.288,(i+1)*.181] for i in range(20)],'landings_m':[[sx,-5.82,0],[sx,1.34,H]],'riser_m':.181,'tread_m':.288,'width_m':1.78}]
for x,y,z,n in [(-6.08,7.12,0,'Repair counter'),(5.76,6.99,0,'Shared wash counter'),(-5.48,6.75,H,'Communal sorting table'),(5.68,6.91,H,'Old classroom desk')]:
 for dx in [-.76,.76]:
  for dy in [-.37,.37]: box('interior',n+' repaired base',(x+dx,y+dy,z+.43),(.105,.10,.86),M)
 box('interior',n+' steel counter',(x,y,z+.91),(1.67,.87,.14),M)
 if 'wash' in n:
  for dx in [-.46,.45]:
   box('interior','Recessed sanitary insert',(x+dx,y,z+.995),(.66,.53,.029),G0)
   member('interior','Cold disconnected tap',(x+dx,y+.26,z+.98),(x+dx,y+.26,z+1.22),.055,.061,M)
 marks['chest_slots'].append({'room':n,'position_m':[x,y-1.28,z]})
for x,y,z in [(-.5,-6.14,3.27),(4.9,5.95,3.27),(-.48,-6.20,6.89)]:
 box('interior','Lantern_Caged fixture',(x,y,z),(.54,.28,.19),M)
 box('interior','Lantern_Glow pale yellow only',(x,y,z-.12),(.34,.13,.044),L)
 marks['lights'].append({'name':'Lantern_Glow pale yellow only','position_m':[x,y,z-.12],'palette':'pale yellow'})
for x,w,v in [(-4.11,5.84,3.4),(2.30,5.77,3.03)]:
 box('shell','Civic-market crooked canopy',(x,-8.78,v),(w,1.91,.18),M)
 for dx in [-w*.38,w*.38]:
  member('shell','Canopy lower knee bound to wall',(x+dx,-8.1,v-.70),(x+dx,-9.64,v-.02),.14,.15,M)
for x,w in [(-4.965,1.77),(-.91,1.62),(3.43,2.05)]:
 box('shell','Unpowered utility window and shallow backing',(x,-8.04,H+1.68),(w,.143,1.68),G0)
 for j in [-1,1]:
  box('shell','Deep precast rebated wing',(x+j*w*.50,-8.45,H+1.70),(.22,.83,1.87),C)
 box('shell','Rain catch window sill',(x,-8.44,H+.81),(w+.26,.86,.16),M)
for x in [-6.54,4.91]:
 member('shell','Drainage standpipe through facade joints',(x,-8.31,.33),(x,-8.31,8.04),.117,.123,M)
 box('shell','Carbon filter abandoned wall box',(x,-8.71,H+1.3),(1.13,1.06,.79),M)
 for i in range(6):box('shell','Dead filter grille',(x,-9.269,H+1.06+i*.09),(.87,.05,.036),G0,.004)
box('shell','Blade_Sign dark community marker',(-2.49,-9.13,2.94),(.15,1.71,.82),M)
member('shell','Blade_Sign wall restraint',(-2.49,-8.06,3.21),(-2.49,-9.89,3.21),.10,.13,M)
for i in range(5):box('shell','Blade_Sign nonliteral worn glyph',(-2.58,-8.45-i*.27,2.77+i*.075),(.028,.177,.066),F).rotation_euler.x=.45
for i in range(26):
 x=r.choice([-5.46,-.95,2.61,6])+r.uniform(-.21,.21);z=r.uniform(6.79,7.44)
 member('shell','Plants rooted in concrete drain joint',(x,-8.24,z),(x+r.uniform(-.29,.29),-8.47,z-r.uniform(.48,1.56)),.037,.043,V)
for x in [4.57,6.04]:
 for y in [4.02,5.31]:member('shell','Rooftop cistern bearing column',(x,y,7.25),(x,y,7.98),.14,.16,M)
bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=.96,depth=1.15,location=(5.305,4.665,8.57));o=bpy.context.object;o.name='Recovered community cistern';o.data.materials.append(M);groups['shell'].append(o)
box('stage','Preview grade outside only',(0,-5,-.20),(34,34,.40),C)
s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True
s.render.resolution_x=1152;s.render.resolution_y=768;s.render.resolution_percentage=100
def export(g):
 bpy.ops.object.select_all(action='DESELECT')
 for o in groups[g]:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(D/('community_center_'+g+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',path_mode='RELATIVE',bake_anim=False)
dg=bpy.context.evaluated_depsgraph_get()
tri={}
for g in ['shell','interior']:
 total=0
 for o in groups[g]:
  e=o.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles();total+=len(m.loop_triangles);e.to_mesh_clear()
 tri[g]=total
assert sum(tri.values())<150000,tri
for g in ['shell','interior']:export(g)
j={'id':'bld_community_center','stage':'candidate not promoted','units':'meters Z up','plot_m':[24,24],
   'pivot_m':[0,0,0],'triangles_evaluated':tri,'basement_draw':{'seed':197,'recorded_roll':random.Random(197).random(),'threshold':.40,'authored':False},
   'routes_for_offline_probe':{'street_to_repair':[[0,-9,0],[0,-5.8,0],[-3.8,-4,0],[-3.8,3.98,0],[-4.095,6.12,0]],
   'street_to_washing':[[0,-8.8,0],[0,-4,0],[4.15,-3.5,0],[4.15,6.15,0]],
   'ground_to_stair':[[0,-8.8,0],[0,-5.8,0],[-6.1,-5.8,0]],
   'upper_landing_around_lightwell':[[-6.1,1.34,3.62],[-4.2,1.34,3.62],[-4.095,3.55,3.62],[4.15,3.55,3.62],[4.15,5.95,3.62]]},**marks}
(D/'manifest.json').write_text(json.dumps(j,indent=2),encoding='utf-8')
for im in bpy.data.images:
 if im.filepath:im.filepath='//'+Path(im.filepath).name
bpy.ops.wm.save_as_mainfile(filepath=str(D/'community_center_master.blend'))
s.world=bpy.data.worlds.new('Muted open skylight');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[1].default_value=.55
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.34,.42,.39,1)
def spot(pos,e,rgb,size,target):
 bpy.ops.object.light_add(type='AREA',location=pos);o=bpy.context.object;o.data.energy=e;o.data.color=rgb;o.data.size=size
 o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
spot((-8,-14,15),1750,(.84,.93,.90),8,(0,-Y,2))
for item in marks['lights']:
 x,y,z=item['position_m'];spot((x,y,z-.055),95,(1,.85,.61),.56,(x,y,z-1))
bpy.ops.object.camera_add();s.camera=bpy.context.object
for tag,pos,target,lens in [('street',(-17,-23,6.8),(0,-6.3,3.6),39),('lightwell',(.2,-5.1,1.67),(-.31,.4,2.37),22)]:
 s.camera.location=pos;s.camera.rotation_euler=(Vector(target)-s.camera.location).to_track_quat('-Z','Y').to_euler();s.camera.data.lens=lens
 s.render.filepath=str(D/('preview_'+tag+'.png'));bpy.ops.render.render(write_still=True)




