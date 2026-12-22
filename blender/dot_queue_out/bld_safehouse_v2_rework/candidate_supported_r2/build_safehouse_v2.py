"""Floorfall safehouse V2 authored candidate. Run only in an approved Blender session."""
import bpy, math, json, random, shutil
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent
Q=D.parent.parent
V1=Q.parent/'interiors'/'safehouse'/'safehouse.manifest.json'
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
# Independent interior structural layers and two actual, nonoverlapping shaft holes.
X,Y,H=6.8,5.2,3.6
def floor(z,shaft=None):
 n='Continuous structural deck'
 if not shaft:
  box('interior',n,(0,0,z-.13),(2*X,2*Y,.26),C);return
 a,b,c,d=shaft
 for x0,x1,y0,y1 in [(-X,a,-Y,Y),(b,X,-Y,Y),(a,b,-Y,c),(a,b,d,Y)]:
  box('interior',n,((x0+x1)/2,(y0+y1)/2,z-.13),(x1-x0,y1-y0,.26),C)
floor(-H)
floor(0,(-5.65,-3.45,-4.18,1.80))
floor(H,(3.45,5.65,-4.18,1.80))
box('shell','Roof deck strong bearing slab',(0,0,7.27),(13.68,10.45,.27),C)
for x in [-X,X]:
 box('shell','Repaired shear wall',(x,0,1.8),(.43,10.4,10.8),C)
for z in [-H,0,H]:
 wall('shell','Reclaimed rear slab',Y,z,(-X,X),H,[])
 wall('shell','Bunker frontage existing infill',-Y,z,(-X,X),H,
      [(-2.96,-1.05,0,2.38)] if z==0 else [(-4.1,-2.45,1.02,2.31),(2.40,4.05,1.02,2.31)] if z==H else [])
 wall('interior','Partition aligned away from stairs',2.75,z,(-X,X),H,[(-1.85,.1,0,2.39)])
 marks['doors'].append({'name':'rear internal partition','center_m':[-.875,2.75,z],'clear_m':[1.90,2.35]})
marks['doors'].append({'name':'Bunker front','center_m':[-2.005,-Y,0],'clear_m':[1.86,2.34]})
box('shell','Concrete exterior threshold',(-2.005,-5.85,-.10),(2.65,1.71,.20),C)
for a,b in [(-4.1,-2.45),(2.4,4.05)]:
 x=(a+b)/2
 box('shell','Dark armored window inner backing',(x,-Y+.135,H+1.67),(b-a,.11,1.3),G0)
 box('shell','Cast window drip head',(x,-Y-.31,H+2.40),(2.11,.88,.18),C)
 for xx in [a,b]:box('shell','True deep steel jamb',(xx,-Y-.13,H+1.66),(.17,.48,1.37),M)
 for k in range(4):
  box('shell','Overlapping anti-entry plates',(x,-Y-.18,H+1.14+k*.25),(1.31,.16,.09),M).rotation_euler.y=.17
def stair(x,z,name):
 for i in range(20):
  yy=-4.10+i*.302;zz=z+(i+1)*.18
  box('interior',name+' tread',(x,yy,zz-.08),(1.87,.304,.16),M,.012)
 for xx in [x-.69,x+.69]:
  member('interior',name+' steel bearing stringer',(xx,-4.25,z-.01),(xx,1.86,z+3.53),.15,.22,M)
 for xx in [x-1.02,x+1.02]:
  member('interior',name+' grip',(xx,-4.1,z+1.15),(xx,1.64,z+4.57),.065,.065,M)
  for i in [1,6,12,18]:
   yy=-4.10+i*.302;zz=z+(i+1)*.18
   member('interior',name+' guard upright',(xx,yy,zz),(xx,yy,zz+1.0),.065,.065,M)
 box('interior',name+' upper bridge sill',(x,1.90,z+H-.09),(1.91,.45,.18),M)
 marks['stairs'].append({'name':name,'levels_m':[z,z+H],'riser_m':.18,'tread_depth_m':.302,'tread_width_m':1.87,
  'landings':[[x,-4.80,z],[x,2.24,z+H]],'tread_samples_m':[[x,-4.10+i*.302,z+(i+1)*.18] for i in range(20)]})
stair(-4.55,-H,'West Basement Stair')
stair(4.55,0,'East Upper Stair')
for z in [0,H]:
 for x in ([-5.65,-3.45] if z==0 else [3.45,5.65]):
  member('interior','Guard along live upper cut',(x,-4.12,z+.98),(x,1.86,z+.98),.078,.078,M)
  for y in [-3.9,-2.3,-.8,.6,1.76]:
   member('interior','Opening guard anchored post',(x,y,z),(x,y,z+.99),.074,.074,M)
for x,y,z,n in [(3.7,4.1,-3.6,'Emergency stock'),(3.4,4.2,0,'Quiet service workbench'),(-3.3,4.05,H,'Salvaged bunk')]:
 for xx in [x-.77,x+.77]:
  for yy in [y-.40,y+.40]:
   box('interior',n+' metal foot',(xx,yy,z+.33),(.074,.09,.66),M)
 box('interior',n+' worn top',(x,y,z+.70),(1.74,1.04,.18),T)
marks['chest_slots']=[{'position_m':[1.2,4.0,-H],'room':'Emergency stock'},{'position_m':[-3.4,3.86,0],'room':'Service'},{'position_m':[2,4,H],'room':'Upper bunk'}]
for x,y,z in [(-2,-3.95,3.26),(.2,3.65,3.25),(-1.7,3.5,6.87)]:
 box('interior','Lantern_Frame_Metal',(x,y,z),(.36,.21,.18),M)
 box('interior','Lantern_Glow_PaleYellow',(x,y,z-.12),(.28,.154,.065),L)
 marks['lights'].append({'name':'Lantern_Glow_PaleYellow','position_m':[x,y,z-.12],'palette':'pale yellow'})
# Urban vertical silhouette: bearing supports, steel winterized access cages, ducts, low sign.
for x in [-6.2,1.2,5.82]:
 box('shell','Vertical weathered concrete brace',(x,-Y-.27,3.64),(.52,.67,7.12),C)
for z,x,ln in [(2.79,-3.45,4.6),(3.62,3.15,5.7),(6.56,1.10,8.75)]:
 box('shell','Staggered scavenged canopy band',(x,-Y-.79,z),(ln,1.70,.22),M)
 for dx in (-ln/2+.24,ln/2-.24):
  member('shell','Canopy load triangle',(x+dx,-Y,z-.9),(x+dx,-Y-1.58,z-.06),.11,.15,M)
for x,z in [(-5.5,4.92),(1.6,4.72),(4.9,5.9)]:
 box('shell','Walled condenser mount',(x,-Y-.51,z),(1.12,1.13,.70),M)
 for j in range(7):box('shell','Condenser fins dark',(x,-Y-1.11,z-.25+j*.084),(.82,.043,.029),G0,.006)
for x in [-1.15,1.27]:
 member('shell','Tall capped salvage riser',(x,-Y-.42,.3),(x,-Y-.42,8.8),.11,.13,M)
for k in range(4):
 p=[(-6.45+i*1.15,-Y-.76-k*.045,6.35+k*.08-.36*math.sin(i*math.pi/11)) for i in range(12)]
 for a,b in zip(p,p[1:]):member('shell','Disconnected sagged cable',a,b,.029,.029,M)
for x,z in [(-4.9,2.43),(3.8,5.34)]:
 box('shell','Blade_Sign_Enclosure',(x,-Y-.78,z),(.145,1.47,.96),M)
 for i in range(4):
  o=box('shell','Blade_Sign_Invented_Glyph',(x-.08,-Y-.42-i*.214,z-.22+i*.11),(.03,.15,.08),F);o.rotation_euler.x=.45
 member('shell','Sign wall bracket',(x,-Y,z+.25),(x,-Y-1.43,z+.25),.09,.09,M)
box('shell','Dead roof billboard screened frame',(0,-4.48,8.16),(5.4,.24,1.14),M)
for xx in [-2,2]:member('shell','Roof billboard back leg',(xx,-3.60,7.4),(xx,-4.48,8.4),.12,.14,M)
for xx in [2.08,3.68]:
 for yy in [1.40,2.60]:member('shell','Tank load leg',(xx,yy,7.38),(xx,yy,8.23),.13,.13,M)
bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=.91,depth=1.23,location=(2.88,2,8.85))
o=bpy.context.object;o.name='Rooftop water tank';o.data.materials.append(M);groups['shell'].append(o)
for x in [-6.34,-5.82,2.69,5.85]:
 for i in range(4):
  q=x+r.uniform(-.3,.3);z=r.uniform(5.9,7.2)
  member('shell','Rain-fed hanging roots',(q,-Y-.23,z),(q+r.uniform(-.26,.26),-Y-.31,z-r.uniform(.6,1.46)),.032,.03,V)
for i in range(7):
 z=3.55+i*.19;y=-Y-.95-i*.145
 box('shell','Reclaimed inaccessible step on facade cage',(5.55,y,z),(1.18,.16,.09),M)
for x in [4.97,6.13]:
 member('shell','External scenic access stringer',(x,-Y-.8,3.42),(x,-Y-1.94,4.73),.11,.19,M)
 member('shell','External cage knee bracket',(x,-Y-1.94,4.73),(x,-Y,4.72),.11,.13,M)
# Physical defensive entry and quiet distinct domestic remnants. All outside reserved routes.
for x in [-3.15,-.86]:
 box('shell','Reinforced threshold jamb vertical plate',(x,-5.31,1.25),(.23,.40,2.50),M)
 for z in [.31,.91,1.51,2.1]:box('shell','Countersunk exterior jamb stud',(x,-5.52,z),(.15,.063,.13),F)
box('shell','Concrete bunker lintel hood',(-2.005,-5.74,2.58),(2.45,1.36,.23),C)
for x in [-3.03,-.97]:member('shell','Entry hood anchored knee',(x,-5.18,2.44),(x,-6.24,2.58),.09,.12,M)
box('interior','Built-in cook alcove off the guarded route',(.17,4.43,.445),(1.6,.49,.89),M)
box('interior','Dead reclaimed cooktop',(.18,4.49,.915),(1.31,.40,.054),G0)
for y,z in [(3.97,3.6),(4.16,-3.6)]:
 box('interior','Sparse quiet domestic locker',(-5.60,y,z+.75),(.76,.73,1.5),M)
 box('interior','Seated locker pull',(-5.60,y-.38,z+.78),(.18,.023,.07),F)
box('interior','Molded sleeping pad supported on bunk',(-3.3,4.05,4.47),(1.62,.95,.16),T)
box('shell','Capped access below revoked scenic fire stair',(5.55,-5.82,3.33),(1.40,.70,.17),M)
for x in [5.01,6.07]:
 member('shell','Revoked access bay bearing knee',(x,-5.16,2.76),(x,-6.14,3.31),.135,.142,M)
 member('shell','No-access low guard post',(x,-6.12,3.42),(x,-6.12,4.47),.076,.076,M)
member('shell','No-access low guard bar',(4.94,-6.12,4.45),(6.15,-6.12,4.45),.083,.081,M)
marks['stairs'].append({'name':'Revoked exterior scenic fire escape','walkable':False,'reason':'no connection to occupied route; guarded wall-mounted historic fragment'})
box('stage','Preview grade',(0,-5,-.145),(30,25,.22),C)
s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.use_denoising=True
s.render.resolution_x=1152;s.render.resolution_y=768;s.render.resolution_percentage=100
def export(g):
 bpy.ops.object.select_all(action='DESELECT')
 for o in groups[g]:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(D/('safehouse_'+g+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',path_mode='RELATIVE',bake_anim=False)
dg=bpy.context.evaluated_depsgraph_get()
tri={}
for g in ['shell','interior']:
 total=0
 for o in groups[g]:
  e=o.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles();total+=len(m.loop_triangles);e.to_mesh_clear()
 tri[g]=total
assert sum(tri.values())<150000,tri
for g in ['shell','interior']:export(g)
j={'id':'bld_safehouse_v2_rework','stage':'candidate not promoted','units':'meters Z up','plot_m':[24,24],
   'pivot_m':[0,0,0],'triangles_evaluated':tri,'source_v1':{'file':'blender/interiors/safehouse/safehouse.manifest.json',
   'recorded_units':'studs','v1_studs_per_prop_meter':G,'v1_approx_physical_m_per_stud':1/G,
   'v1_exact_m_per_stud':SOURCE_PROP_SCALE,'v1_axis':'Roblox x,y,z to Blender x,-z,y',
   'transformation':'V1 3.33 studs/m is provenance only; two shafts were laid out anew in metric. No collision data inherited.'},
   'routes_for_offline_probe':{'entry_to_basement_top':[[-2,-5.55,0],[-2,-2.7,0],[-2,2.20,0],[-4.55,2.20,0]],
   'entry_to_upper_bottom':[[-2,-5.55,0],[-2,-4.64,0],[4.55,-4.64,0]],
   'basement_landing_to_store':[[-4.55,-4.75,-3.6],[-.88,-4.75,-3.6],[-.88,4,-3.6]],
   'upper_landing_to_bunk':[[4.55,2.20,3.6],[-.88,2.20,3.6],[-.88,4.1,3.6]]},**marks}
(D/'manifest.json').write_text(json.dumps(j,indent=2),encoding='utf-8')
for im in bpy.data.images:
 if im.filepath:im.filepath='//'+Path(im.filepath).name
bpy.ops.wm.save_as_mainfile(filepath=str(D/'safehouse_v2_master.blend'))
s.world=bpy.data.worlds.new('Muted open skylight');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[1].default_value=.55
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.34,.42,.39,1)
def spot(pos,e,rgb,size,target):
 bpy.ops.object.light_add(type='AREA',location=pos);o=bpy.context.object;o.data.energy=e;o.data.color=rgb;o.data.size=size
 o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
spot((-8,-14,15),1750,(.84,.93,.90),8,(0,-Y,2))
for item in marks['lights']:
 x,y,z=item['position_m'];spot((x,y,z-.055),95,(1,.85,.61),.56,(x,y,z-1))
bpy.ops.object.camera_add();s.camera=bpy.context.object
for tag,pos,target,lens in [('street',(-13,-19,4.9),(0,-4.6,3.6),40),('bunker',(-2,-4.8,1.62),(1.9,.8,1.5),25),('upper_bunk',(-1.5,3.3,5.22),(-3.8,4.22,4.42),28)]:
 s.camera.location=pos;s.camera.rotation_euler=(Vector(target)-s.camera.location).to_track_quat('-Z','Y').to_euler();s.camera.data.lens=lens
 s.render.filepath=str(D/('preview_'+tag+'.png'));bpy.ops.render.render(write_still=True)



