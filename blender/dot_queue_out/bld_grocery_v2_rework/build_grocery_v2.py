"""Floorfall grocery V2 authored candidate. Run only in an approved Blender session."""
import bpy, math, json, random, shutil
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent
Q=D.parent.parent
V1=Q.parent/'interiors'/'grocery'/'grocery.manifest.json'
OLD=json.loads(V1.read_text(encoding='utf-8-sig'))
assert OLD['units']=='studs' and abs(OLD['studs_per_metre_for_props']-3.33)<.001
G=3.33
# Preserve V1 plot topology, rather than raw stud dimensions; new brief is a 48 m plot.
PLOT_SCALE=48/80
# V1 conversion is recorded rather than confused with new plot convention.
assert OLD['doors'][0]['name']=='door_front'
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
T=material('Worn Ceramic Floor',(.29,.31,.28),.45,'mat_stained_ceramic_tile','stained_ceramic_tile')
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
X=21.4;Y=17.8;H=3.6
box('interior','Full Supported Sales and Stock Floor',(0,0,-.15),(2*X,2*Y,.30),T)
box('shell','Supported Ground-to-Upper Deck',(0,0,H-.14),(2*X,2*Y,.28),C)
box('shell','Top Roof Slab',(0,0,2*H),(2*X,2*Y,.28),C)
for xx in [-X,X]:
 box('shell','Long Side Concrete Shear Wall',(xx,0,H),(.42,2*Y,2*H),C)
front=[(-7,-3.6,.55,2.25),(-2.9,1.7,0,2.62),(2.45,7.7,.55,2.25)]
wall('shell','Street Shopfront',-Y,0,(-X,X),H,front)
wall('shell','Rear Fixed Metal Loading and Escape',Y,0,(-X,X),H,[(.1,3.05,0,2.43)])
mark('Front open salvaged shutter',-.6,-Y,4.6,2.62);mark('Rear personnel exit',1.575,Y,2.95,2.43)
wall('interior','Stock firewall',8.4,0,(-X,X),H,[(-14.4,-11.0,0,2.45),(7.5,12,0,2.55)])
mark('Stock west access',-12.7,8.4,3.4,2.45);mark('Stock aisle access',9.75,8.4,4.5,2.55)
wall('interior','Office front',10.3,0,(13.3,X),H,[(15.1,18.1,0,2.43)])
mark('Back office',16.6,10.3,3,2.43)
box('interior','Office partition side',(13.3,14.02,H/2),(.25,7.31,H),C)
for a,b in [(-7,-3.6),(2.45,7.7)]:
 box('shell','Fixed window glazing dark',( (a+b)/2,-Y+.08,1.4),(b-a,.075,1.7),G0)
 for x in [a+.1,(a+b)/2,b-.1]:member('shell','Salvaged window mullion',(x,-Y-.11,.58),(x,-Y-.11,2.2),.13,.13,M)
for y in [-11,-7,-3,2.3,6.1]:
 for x in [-14,-8,4.5,10.8]:
  for z in [.23,.80,1.37,1.95]:
   box('interior','Supported metal shelf',(x,y,z),(3.15,.69,.12),M)
  for xx in [x-1.54,x+1.54]:
   for yy in [y-.29,y+.29]:member('interior','Shelf upright',(xx,yy,0),(xx,yy,2.03),.07,.07,M)
for x in [3.2,6.7]:
 box('interior','Dead checkout cabinet',(x,-14.7,.47),(1.47,1.73,.94),M)
 box('interior','Bolted till monitor foot',(x,-14.21,.962),(.28,.22,.048),M)
 box('interior','Till monitor physical neck',(x,-14.20,1.025),(.081,.073,.114),M)
 box('interior','Unlit till monitor',(x,-14.2,1.25),(.48,.18,.36),G0)
# Receiving surfaces and rear ramp-less apron are exportable geometry, not preview-only ground.
box('shell','Rear continuous same-grade receiving apron',(1.59,19.70,-.14),(5.8,4.16,.28),C)
box('shell','Rear service canopy with shade',(1.75,18.42,2.98),(6.6,1.98,.20),M)
for x in [-1.26,4.79]:
 member('shell','Rear canopy steel wall knee',(x,17.8,2.42),(x,19.16,2.92),.13,.15,M)
def work(name,x,y,w,dep):
 for xx in [x-w*.43,x+w*.43]:
  for yy in [y-dep*.42,y+dep*.42]:
   box('interior',name+' flush bolted foot',(xx,yy,.44),(.091,.092,.88),M)
 box('interior',name+' folded worktop',(x,y,.91),(w,dep,.10),M)
work('Receiving inspection',-4.9,15.15,2.3,.91)
work('Stock preparation',-8.1,11.45,2.6,1.05)
work('Dead office operations table',19.46,14.66,1.68,.73)
box('interior','Office monitor seated foot',(19.46,14.94,.98),(.24,.145,.045),M)
box('interior','Office monitor standing neck',(19.46,14.94,1.055),(.065,.061,.128),M)
box('interior','Dead office monitor',(19.46,14.94,1.26),(.38,.098,.32),G0)
for x in [-18.1,-14.6,-11.3]:
 for z in [.25,.80,1.37,1.88]:
  box('interior','Receiving shelf replacement deck',(x,16.22,z),(2.47,.62,.10),M)
 for xx in [x-1.17,x+1.17]:
  for yy in [16.01,16.44]:
   member('interior','Receiving rack leg anchored to floor',(xx,yy,0),(xx,yy,1.96),.06,.06,M)
for i in range(5):
 x=-6.18+(i%3)*.51;y=16.37+(i//3)*.37
 box('interior','Damaged stackable tote outside delivery route',(x,y,.15),(.44,.31,.30),M,.015)
marks['chest_slots']=[{'position_m':[-10.2,13,0],'context':'stock'},{'position_m':[17.1,14.5,0],'context':'office'}]
for x,y,z in [(0,-11,3.3),(-1,3,3.3),(-4.10,14.12,3.26),(16.6,12.83,3.27),(-2,-Y-.74,2.84)]:
 box('interior' if y>-Y else 'shell','Lantern_Housing', (x,y,z),(.62,.24,.18),M)
 box('interior' if y>-Y else 'shell','Lantern_Glow_PaleYellow',(x,y,z-.11),(.48,.12,.045),L)
 marks['lights'].append({'name':'Lantern_Glow_PaleYellow','position_m':[x,y,z-.11],'palette':'pale yellow','shadow':'test later'})
# Structural upper envelope with recessed openings in true depth, no retained brick.
upper=[(x-.88,x+.88,.81,2.26) for x in (-17,-13,-8,2,7,12,17)]
wall('shell','Upper concrete sandwich facade',-Y,H,(-X,X),H,upper)
wall('shell','North braced service wall',Y,H,(-X,X),H,[])
for a,b,low,high in upper:
 x=(a+b)/2
 box('shell','Opaque repaired window infill',(x,-Y+.13,H+(high+low)/2),(b-a,.17,high-low),G0)
 box('shell','Recess lintel rain guard',(x,-Y-.34,H+high+.14),(2.11,.85,.22),M)
 if x<-5 or x>10:
  box('shell','Hung landing on angled bracket',(x,-Y-.94,H+.05),(2.8,1.74,.19),M)
  for dx in [-1,1]:
   member('shell','Triangulated cantilever knee',(x+dx,-Y,H-.76),(x+dx,-Y-1.55,H+.01),.15,.17,M)
   member('shell','Guard upright',(x+dx,-Y-1.70,H+.14),(x+dx,-Y-1.70,H+1.21),.075,.075,M)
  member('shell','Landing rail',(x-1.31,-Y-1.71,H+1.18),(x+1.31,-Y-1.71,H+1.18),.06,.075,M)
 if x in (-17,-8,7,17):
  box('shell','Weathered bolted condenser',(x+.43,-Y-.43,H+1.12),(.94,.60,.70),M)
  for i in range(7):box('shell','Separate unwired condenser grille',(x+.43,-Y-.75,H+.89+i*.066),(.68,.045,.032),G0,.006)
for a,b in [(-21,-13),(-11.5,-4.5),(4.4,11),(12,20.8)]:
 box('shell','Staggered backed fascia strip',((a+b)/2,-Y-.31,3.08),(b-a,.57,.50),M)
for x,y,z in [(-17,-Y-.51,4.9),(12.2,-Y-.56,3.1)]:
 box('shell','Blade_Sign_Casing',(x,y-.68,z),(.17,1.38,1.65),M)
 for j in range(3):
  box('shell','Blade_Sign_InventedGlyph',(x-.095,y-.35-j*.31,z+.24-j*.22),(.025,.21,.07),F).rotation_euler.x=.52
 member('shell','Blade_Sign_WallBracket',(x,-Y,z+.45),(x,y-1.16,z+.45),.12,.1,M)
for x in [-12.8,10.1]:
 for xx in [x-.71,x+.71]:
  for yy in [3.3,5.16]:member('shell','Rooftop tank steel leg',(xx,yy,7.2),(xx,yy,8.15),.16,.16,M)
 bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=1.18,depth=1.72,location=(x,4.24,8.91))
 o=bpy.context.object;o.name='Roof Tank on Supported Stand';o.data.materials.append(M);groups['shell'].append(o)
# A supported, intentionally inaccessible exposed façade fire escape.
for xx in [-18.55,-17.34]:
 member('shell','FireEscape_Raker',(xx,-Y-2.44,.65),(xx,-Y-2.44,3.64),.11,.12,M)
for i in range(14):
 y=-Y-3.38+i*.116;z=.73+i*.203
 box('shell','FireEscape_Exposed_Steel_Tread',(-17.95,y,z),(1.21,.15,.075),M)
for xx in [-18.55,-17.34]:
 member('shell','FireEscape_Stringer',(xx,-Y-3.46,.61),(xx,-Y-1.81,3.39),.13,.17,M)
 member('shell','FireEscape_UpperHanger',(xx,-Y-1.81,3.39),(xx,-Y,4.1),.118,.15,M)
for k in range(5):
 pts=[(-20+i*3.7,-Y-.68-k*.038,6.28+.07*k-.45*math.sin(i*math.pi/10)) for i in range(12)]
 for a,b in zip(pts,pts[1:]): member('shell','Sagging facade utility cable',a,b,.033,.033,M)
for x in [-20,-16,-12,10,15,20]:
 for k in range(5):
  q=x+r.uniform(-.28,.28);z=r.uniform(6.69,7.09)
  member('shell','Hanging wall-root from roof seam',(q,-Y-.24,z),(q+r.uniform(-.35,.35),-Y-.31,z-r.uniform(.38,1.72)),.037,.043,V)
box('shell','Upper advertising panel off-white dead substrate',(12,-Y-.53,6.23),(5.8,.48,1.13),M)
for x in [10,10.7,11.9,13.1,14.4]:
 box('shell','Billboard separate nonemissive glyph',(x,-Y-.782,6.21),(.45,.06,.19),F).rotation_euler.y=.26
# Short grafted flight now is visibly supported and reaches the street. Upper platform has no entrance.
box('shell','Grounded old fire escape concrete approach',(-17.95,-22.16,-.13),(2.14,2.32,.26),C)
for i in range(4):
 y=-21.35-.22*i; z=.58-.145*i
 box('shell','Grounded repair stair steel tread',(-17.95,y,z-.055),(1.20,.223,.11),M,.012)
for xx in [-18.54,-17.36]:
 member('shell','Repair stringer seated on ground shoe',(xx,-22.15,.035),(xx,-21.05,.66),.15,.17,M)
 box('shell','Fire escape steel foot on concrete',(xx,-22.12,.028),(.29,.34,.056),M)
 member('shell','Outboard touching grade repair guard',(xx,-22.10,1.03),(xx,-21.06,1.60),.065,.065,M)
 for yy,zz in [(-22.10,.02),(-21.63,.29),(-21.06,.66)]:
  member('shell','Guard post at supported repair stair',(xx,yy,zz),(xx,yy,zz+.99),.065,.065,M)
# This room wall is closed above: stair reads as real access to a dead maintenance landing only.
for zz in [3.69,4.21]:
 member('shell','Dead access landing protective crossbar',(-18.60,-19.63,zz),(-17.31,-19.63,zz),.085,.10,M)
box('interior','Dead fallen produce tray base',(6.9,-14.78,.971),(.64,.48,.036),T)
for xx in [6.604,7.196]:box('interior','Produce tray buckled side',(xx,-14.78,1.05),(.049,.47,.14),M)
for yy in [-15.0,-14.56]:box('interior','Produce tray lip',(6.9,yy,1.035),(.57,.043,.11),M)
for i in range(3):
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=.065,location=(6.76+i*.11,-14.80+.045*(i%2),1.052))
 oo=bpy.context.object;oo.name='Dead dessicated produce in supported bin';oo.scale=(1,.91,.65);oo.data.materials.append(V);groups['interior'].append(oo)
marks['stairs'].append({'name':'FireEscape_Scenic','position_m':[-17.95,-Y-2.44,3.6],'walkable':False,'reason':'grounded repair stair to dead protected maintenance landing; no occupied mezzanine'})
# Grade exists as actual model only at the entrance; preview platform is staging-only.
box('shell','Installed exterior entry apron',(-.6,-Y-.91,-.095),(5.35,1.92,.19),C)
box('stage','Preview pavement',(0,-7,-.23),(58,58,.22),C)
s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.use_denoising=True
s.render.resolution_x=1152;s.render.resolution_y=768;s.render.resolution_percentage=100
def export(g):
 bpy.ops.object.select_all(action='DESELECT')
 for o in groups[g]:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(D/('grocery_'+g+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',path_mode='RELATIVE',bake_anim=False)
dg=bpy.context.evaluated_depsgraph_get()
tri={}
for g in ['shell','interior']:
 total=0
 for o in groups[g]:
  e=o.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles();total+=len(m.loop_triangles);e.to_mesh_clear()
 tri[g]=total
assert sum(tri.values())<150000,tri
for g in ['shell','interior']:export(g)
j={'id':'bld_grocery_v2_rework','stage':'candidate not promoted','units':'meters Z up','plot_m':[48,48],
   'pivot_m':[0,0,0],'triangles_evaluated':tri,'source_v1':{'file':'blender/interiors/grocery/grocery.manifest.json',
   'recorded_units':'studs','v1_studs_per_prop_meter':G,'v1_approx_physical_m_per_stud':1/G,
   'v2_plot_layout_m_per_source_stud':PLOT_SCALE,'v1_axis':'Roblox x,y,z to Blender x,-z,y',
   'transformation':'0.6 m per original stud for horizontal reblocked plot only; vertical clearances rebuilt to metric. V1 resemblance is layout reference, not evidence of V2 navigation.'},
   'routes_for_offline_probe':{'sales_to_back':[[-.6,-18.2,0],[-.6,-12,0],[-.6,-2.3,0],[7.8,-.1,0],[7.8,7.25,0],[9.75,7.3,0],[9.75,8.95,0],[6.70,9.1,0],[6.70,12.2,0],[1.575,13.5,0],[1.575,20.85,0]],
   'office_branch':[[9.75,8.95,0],[16.6,9.25,0],[16.6,12.2,0],[18.25,13.8,0]],'receiving_to_prep':[[1.575,20.85,0],[1.575,15.1,0],[-3.0,13.49,0],[-7.7,13.18,0]],'receiving_table_branch':[[1.575,15.1,0],[-3.21,15.15,0]]},**marks}
(D/'manifest.json').write_text(json.dumps(j,indent=2),encoding='utf-8')
for im in bpy.data.images:
 if im.filepath:im.filepath='//'+Path(im.filepath).name
bpy.ops.wm.save_as_mainfile(filepath=str(D/'grocery_v2_master.blend'))
s.world=bpy.data.worlds.new('Muted open skylight');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[1].default_value=.55
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.34,.42,.39,1)
def spot(pos,e,rgb,size,target):
 bpy.ops.object.light_add(type='AREA',location=pos);o=bpy.context.object;o.data.energy=e;o.data.color=rgb;o.data.size=size
 o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
spot((-9,-23,22),4600,(.84,.93,.90),14,(0,-Y,2))
for item in marks['lights']:
 x,y,z=item['position_m'];spot((x,y,z-.055),95,(1,.85,.61),.56,(x,y,z-1))
bpy.ops.object.camera_add();s.camera=bpy.context.object
for tag,pos,target,lens in [('street',(-35,-40,6.8),(-1,-12,3.5),40),('sales',(-.6,-16.8,1.64),(5,-5,1.38),28),('receiving',(1.1,16.25,1.62),(-5,12.8,1.36),27),('office',(16.6,10.77,1.62),(19.35,14.61,1.20),27),('rear_apron',(4.8,23.6,2.05),(1.57,17.75,1.18),27),('grounded_stair',(-22,-27,1.73),(-17.9,-20.9,1.55),32),('produce_bin',(7.85,-16.21,1.58),(6.9,-14.78,1.01),36)]:
 s.camera.location=pos;s.camera.rotation_euler=(Vector(target)-s.camera.location).to_track_quat('-Z','Y').to_euler();s.camera.data.lens=lens
 s.render.filepath=str(D/('preview_'+tag+'.png'));bpy.ops.render.render(write_still=True)



