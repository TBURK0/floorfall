"""Floorfall detached-slum V2 authored candidate. Run only in an approved Blender session."""
import bpy, math, json, random, shutil
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent
Q=D.parent.parent
V1=Q.parent/'interiors'/'detached_house'/'detached_house.manifest.json'
OLD=json.loads(V1.read_text(encoding='utf-8-sig'))
assert OLD['units']=='studs' and abs(OLD['studs_per_metre_for_props']-3.33)<.001
G=3.33
# Preserve V1 plot topology, rather than raw stud dimensions; new brief is a 48 m plot.
SOURCE_PROP_SCALE=1/G
# V1 conversion is recorded rather than confused with new plot convention.
assert OLD['doors'][0]['name']=='front_door'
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
# Reinterpreted as a courtyard dwelling fused to enclosing improvised walls, not suburban.
X,Y,H=5.8,5,3.6
box('interior','Flush continuous ground deck',(0,0,-.135),(2*X,2*Y,.27),C)
box('shell','Step-free exterior sill and alley approach',(1.35,-6.28,-.133),(2.9,2.75,.266),C)
for x0,x1,y0,y1 in [(-5.80,2.78,-5,5),(4.92,5.80,-5,5),(2.78,4.92,-5,-3.90),(2.78,4.92,2.20,5)]:
 box('interior','Supported upper floor around true stair aperture',((x1+x0)/2,(y1+y0)/2,3.46),(x1-x0,y1-y0,.28),C)
for x in (-X,X):box('shell','Side retaining wall tied to stacked deck',(x,0,H),(.38,10,2*H),C)
wall('shell','Retaining rear with visible service seams',Y,0,(-X,X),2*H,[])
wall('shell','Retained street entry under patched screen',-Y,0,(-X,X),H,[(.20,2.50,0,2.45)])
wall('shell','Upper setback room exterior',-3.72,H,(-X,.79),H,[(-4.65,-2.78,1.03,2.48)])
wall('shell','Forward stacked east bay exterior',-Y,H,(.79,X),H,[(2.82,4.65,1.08,2.41)])
box('shell','Side return of set-back west room',(.79,-4.35,5.4),(.24,1.28,3.6),M)
for x,y in [(-3.74,-3.72),(3.74,-Y)]:
 box('shell','Dark weathered shutter backing',(x,y+.13,5.32),(1.82,.12,1.43),G0)
 for dx in [-.89,.89]:box('shell','Deep window return',(x+dx,y-.22,5.32),(.18,.56,1.55),C)
 for i in range(5):box('shell','Angled welded privacy shutter',(x,y-.37,4.80+i*.21),(1.69,.11,.085),M).rotation_euler.y=.12
box('shell','West flat deck roof',(-2.52,.64,7.26),(6.56,8.75,.28),C)
box('shell','East forward roof deck',(3.29,0,7.26),(5.0,10.1,.28),C)
box('shell','West lower terrace roof slab',(-2.6,-4.4,3.63),(6.4,1.31,.31),C)
for x in [-5.5,-1.2,5.35]:
 box('shell','Column transferring balcony load to grade',(x,-5.55,1.78),(.33,.38,3.57),M)
box('shell','Recessed scavenged entrance canopy',(1.35,-5.53,2.91),(2.9,1.27,.18),M)
for x in [.05,2.63]:member('shell','Visible flexible canopy bracket',(x,-Y,2.28),(x,-6.1,2.89),.10,.12,M)
marks['doors'].append({'name':'step-free alley entry','center_m':[1.35,-Y,0.0],'clear_m':[2.24,2.41]})
wall('interior','Ground living shop partition',2.93,0,(-X,X),H,[(-2.4,-.52,0,2.43),(2.6,4.27,0,2.42)])
wall('interior','Upper sleeping partition',3.25,H,(-X,X),H,[(-1.5,.38,0,2.38)])
for x,y,z in [(1.35,-4.2,3.24),(-1.9,3.9,3.26),(-1.25,3.71,6.9)]:
 box('interior','Lantern_Housing_Fixed',(x,y,z),(.44,.20,.14),M)
 box('interior','Lantern_Glow_PaleYellow',(x,y,z-.09),(.32,.125,.039),L)
 marks['lights'].append({'name':'Lantern_Glow_PaleYellow','position_m':[x,y,z-.09],'palette':'pale yellow'})
for x,y,z,name in [(-3.85,-1,0,'Salvaged cook counter'),(-3.7,4.09,0,'Repurposed bench'),(-3.9,4.02,H,'Upper bedframe')]:
 box('interior',name,(x,y,z+.38),(1.8,.98,.76),M)
 box('interior',name+' distinct upper surface',(x,y,z+.79),(1.70,.89,.12),T)
for i in range(20):
 y=-3.81+.302*i;z=.18*(i+1)
 box('interior','Real stair tread', (3.85,y,z-.079),(1.80,.304,.158),M,.014)
for x in [3.14,4.56]:
 member('interior','Two bearing stair stringers',(x,-4.02,.013),(x,2.04,3.56),.17,.22,M)
for x in [2.86,4.84]:
 member('interior','Climb rail',(x,-3.9,1.13),(x,2,4.56),.07,.07,M)
 for i in [1,5,10,15,19]:
  y=-3.81+.302*i;z=.18*(i+1)
  member('interior','Guard spindle',(x,y,z),(x,y,z+.99),.063,.063,M)
 member('interior','Upper floor shaft-side guard',(x,-3.82,4.62),(x,2.1,4.62),.068,.068,M)
 for y in [-3.62,-2,-.45,1.23,2.02]:member('interior','Shaft rail post',(x,y,3.6),(x,y,4.62),.067,.067,M)
box('interior','Bearing bridge to 2F landing',(3.85,2.16,3.51),(1.84,.41,.18),M)
marks['stairs'].append({'name':'East structural stair','levels_m':[0,3.6],'riser_m':.18,'run_m':.302,'width_m':1.8,
 'treads_m':[[3.85,-3.81+.302*i,.18*(i+1)] for i in range(20)],'landings_m':[[3.85,-4.48,0],[3.85,2.59,3.6]]})
marks['chest_slots']=[{'position_m':[-2.6,3.88,0],'room':'work bay'},{'position_m':[.3,4.0,3.6],'room':'upper bunks'}]
# Dense plugged-in front: overlapping scavenged utility panels conceal clean apartment silhouettes.
for x,y,z in [(-5.1,-5.4,2.82),(-3.8,-4.74,3.57),(4.12,-5.43,4.95)]:
 box('shell','Wall-braced balcony service cage',(x,y,z),(1.6,.93,.20),M)
 for d in [-.55,.55]:
  member('shell','Diagonal balcony reaction brace',(x+d,y+.45,z-.68),(x+d,y-.48,z-.05),.11,.13,M)
  member('shell','Cage rail post',(x+d,y-.43,z+.1),(x+d,y-.43,z+1.09),.063,.065,M)
 member('shell','Cage handrail',(x-.7,y-.43,z+1.05),(x+.7,y-.43,z+1.05),.064,.064,M)
 for d in [-.46,0,.46]:box('shell','Piecemeal rusted cage windscreen',(x+d,y-.49,z+.49),(.41,.075,.43),M)
for x,y,z in [(-3.7,-4.27,5.9),(4.2,-5.5,3.5),(-5.05,-5.58,2.15)]:
 box('shell','Scavenged condenser wall bracket and body',(x,y,z),(1.05,.66,.62),M)
 for i in range(7):box('shell','Condenser dead grate',(x,y-.36,z-.24+.068*i),(.74,.059,.041),G0,.008)
for x in [-5.51,-.7,4.91]:
 member('shell','Riser clamped to adjoining wall',(x,-5.23,.16),(x,-5.23,7.72),.11,.12,M)
 for z in [1.04,3.06,5.26]:box('shell','Riser mounting saddle',(x,-5.19,z),(.21,.126,.115),M)
for k in range(6):
 pts=[(-5.3+i*.95,-5.54-k*.028,6.17+k*.051-.35*math.sin(i*math.pi/11)) for i in range(12)]
 for a,b in zip(pts,pts[1:]):member('shell','Sagged reclaimed cable',a,b,.029,.029,M)
for x in [-2.7,2.63]:
 box('shell','Blade_Sign_Rusted_Casing',(x,-5.96,3.06),(.16,1.48,.84),M)
 member('shell','Blade_Sign_BearingArm',(x,-5.06,3.35),(x,-6.64,3.35),.11,.13,M)
 for i in range(4):
  o=box('shell','Blade_Sign_InventedGlyph',(x-.09,-5.49-i*.2,2.79+i*.11),(.028,.16,.068),F);o.rotation_euler.x=.57
for xx in [1.1,2.58]:
 for yy in [.26,1.85]:
  member('shell','Tank column through bearing rails',(xx,yy,7.36),(xx,yy,8.17),.16,.16,M)
bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=.93,depth=1.25,location=(1.84,1.06,8.81))
o=bpy.context.object;o.name='Metal roof water tank';o.data.materials.append(M);groups['shell'].append(o)
box('shell','Existing dead billboard backing',(-3.0,-3.91,7.98),(3.18,.38,.70),M)
for x in [-4.2,-1.8]:member('shell','Dead billboard roof brace',(x,-2.95,7.35),(x,-3.91,8.12),.13,.13,M)
for i in range(13):
 box('shell','Facade service escape tread',(5.12,-5.63-i*.072,2.98+i*.17),(.79,.105,.075),M)
for x in [4.73,5.51]:
 member('shell','Braced scenic escape stringer',(x,-5.55,2.87),(x,-6.63,5.14),.13,.18,M)
 member('shell','Scenic escape back reaction',(x,-6.58,5.14),(x,-5.03,4.22),.13,.15,M)
for i in range(21):
 x=r.choice([-5.3,-4.4,-3.1,4.8,5.4])+r.uniform(-.2,.2);z=r.uniform(5.41,7.37)
 member('shell','Plants rooted in leaky roof seam',(x,-5.28,z),(x+r.uniform(-.31,.31),-5.37,z-r.uniform(.32,1.60)),.027,.033,V)
box('stage','Preview continuous street grade',(0,-5,-.215),(30,27,.43),C)
s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True
s.render.resolution_x=1152;s.render.resolution_y=768;s.render.resolution_percentage=100
def export(g):
 bpy.ops.object.select_all(action='DESELECT')
 for o in groups[g]:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(D/('detached_house_'+g+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',path_mode='RELATIVE',bake_anim=False)
dg=bpy.context.evaluated_depsgraph_get()
tri={}
for g in ['shell','interior']:
 total=0
 for o in groups[g]:
  e=o.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles();total+=len(m.loop_triangles);e.to_mesh_clear()
 tri[g]=total
assert sum(tri.values())<150000,tri
for g in ['shell','interior']:export(g)
j={'id':'bld_detached_house_v2_rework','stage':'candidate not promoted','units':'meters Z up','plot_m':[24,24],
   'pivot_m':[0,0,0],'triangles_evaluated':tri,'source_v1':{'file':'blender/interiors/detached_house/detached_house.manifest.json',
   'recorded_units':'studs','v1_studs_per_prop_meter':G,'v1_approx_physical_m_per_stud':1/G,
   'v1_exact_m_per_stud':SOURCE_PROP_SCALE,'v1_axis':'Roblox x,y,z to Blender x,-z,y',
   'transformation':'V1 3.33 studs/m is provenance only; grade threshold and one shaft were laid out anew in metric. No collision data inherited.'},
   'routes_for_offline_probe':{'step_free_grade_to_workbay':[[1.35,-7.47,0],[1.35,-4.39,0],[.1,-2,0],[-1.4,1,0],[-1.4,4.0,0]],
   'entry_to_stair_foot':[[1.35,-4.48,0],[3.85,-4.48,0]],
   'upper_landing_to_sleeping':[[3.85,2.59,3.6],[-.6,2.59,3.6],[-.6,4.2,3.6]]},**marks}
(D/'manifest.json').write_text(json.dumps(j,indent=2),encoding='utf-8')
for im in bpy.data.images:
 if im.filepath:im.filepath='//'+Path(im.filepath).name
bpy.ops.wm.save_as_mainfile(filepath=str(D/'detached_house_v2_master.blend'))
s.world=bpy.data.worlds.new('Muted open skylight');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[1].default_value=.55
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.34,.42,.39,1)
def spot(pos,e,rgb,size,target):
 bpy.ops.object.light_add(type='AREA',location=pos);o=bpy.context.object;o.data.energy=e;o.data.color=rgb;o.data.size=size
 o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
spot((-8,-14,15),1750,(.84,.93,.90),8,(0,-Y,2))
for item in marks['lights']:
 x,y,z=item['position_m'];spot((x,y,z-.055),95,(1,.85,.61),.56,(x,y,z-1))
bpy.ops.object.camera_add();s.camera=bpy.context.object
for tag,pos,target,lens in [('street',(-13,-19,5.35),(0,-3.8,3.7),40),('threshold',(1.35,-6.6,1.63),(1.35,-1,1.39),24)]:
 s.camera.location=pos;s.camera.rotation_euler=(Vector(target)-s.camera.location).to_track_quat('-Z','Y').to_euler();s.camera.data.lens=lens
 s.render.filepath=str(D/('preview_'+tag+'.png'));bpy.ops.render.render(write_still=True)


