import bpy, math, random, json, shutil
from pathlib import Path
from mathutils import Vector
D=Path(__file__).parent; LIB=D.parent.parent; random.seed(73)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
def image(p,n,col):
 src=LIB/p/n; dst=D/n;shutil.copy2(src,dst);im=bpy.data.images.load(str(dst),check_existing=True);im.colorspace_settings.name=col;return im
def mat(name,c,r,src=None,emit=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;p=t.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r
 p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=emit
 if src:
  folder,stem=src
  for suffix,target in [('albedo','Base Color'),('roughness','Roughness'),('normal_gl','Normal')]:
   n=t.nodes.new('ShaderNodeTexImage');n.image=image(folder,stem+'_'+suffix+'.png','sRGB' if suffix=='albedo' else 'Non-Color')
   if suffix=='normal_gl':
    q=t.nodes.new('ShaderNodeNormalMap');q.inputs['Strength'].default_value=.38;t.links.new(n.outputs['Color'],q.inputs['Color']);t.links.new(q.outputs['Normal'],p.inputs[target])
   else:t.links.new(n.outputs['Color'],p.inputs[target])
 return m
C=mat('Wet moss cast concrete',(.24,.25,.21),.74,('mat_mossy_concrete_wall','mossy_concrete'))
M=mat('Scavenged corroded steel',(.2,.22,.2),.65,('mat_corroded_steel_plate','corroded_steel_plate'))
Q=mat('Off-white dead medical enamel',(.31,.34,.29),.65)
R=mat('Old olive hospital cloth',(.12,.17,.12),.84)
V=mat('Root and moss',(.085,.13,.054),.91)
G=mat('Dark window backing',(.05,.073,.066),.28)
L=mat('Faded warm bulb',(.78,.61,.35),.4,emit=2)
groups={'shell':[],'interior':[],'preview':[]}; doors=[]; stairs=[]; lights=[]; chests=[]
def box(k,n,p,d,m,b=.035):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.name=n;o.dimensions=d;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 uv=o.data.uv_layers.active
 if uv:
  for f in o.data.polygons:
   a=max(range(3),key=lambda i:abs(f.normal[i])); ix=[i for i in range(3) if i!=a]
   for j in f.loop_indices:
    co=o.data.vertices[o.data.loops[j].vertex_index].co
    uv.data[j].uv=((co[ix[0]]+p[ix[0]])/3,(co[ix[1]]+p[ix[1]])/3)
 o.data.materials.append(m)
 if b:
  mod=o.modifiers.new('Readable edge','BEVEL');mod.width=b;mod.segments=2;mod.limit_method='ANGLE'
 groups[k].append(o);return o
def span(k,n,axis,mn,mx,constant,z,h,m=C):
 p=[constant,constant,z+h/2];p[axis]=(mn+mx)/2;d=[.32,.32,h];d[axis]=mx-mn
 return box(k,n,p,d,m)
def partition(k,n,axis,mn,mx,const,z,holes):
 edge=mn
 for a,b in sorted(holes):
  if a>edge:span(k,n,axis,edge,a,const,z,3.6)
  span(k,n+' header',axis,a,b,const,z+2.26,1.34)
  ctr=[const,const,z];ctr[axis]=(a+b)/2
  doors.append({'name':n,'center_m':ctr,'clear_m':[b-a,2.225]})
  edge=b
 if mx>edge:span(k,n,axis,edge,mx,const,z,3.6)
for z in [-3.6,0,3.6]:
 box('interior','Continuous support floor',(0,0,z-.11),(34,28,.22),C)
 partition('shell','West medical barrier',1,-14,14,-17,z,[(4.75,6.55)])
 partition('shell','East lightwell edge',1,-14,14,17,z,[])
 partition('shell','South intake',0,-17,17,-14,z,[(-1.05,1.05)] if z==0 else [])
 partition('shell','North escape',0,-17,17,14,z,[(-1.05,1.05)] if z==0 else [])
 for x in [-2.15,2.15]:
  partition('interior','Ward corridor partition',1,-13.85,13.85,x,z,[(-8.7,-6.95),(-.9,.85),(6.7,8.45)])
  for y in [-4.1,4.1]:
   lo,hi=(-16.85,-2.32) if x<0 else (2.32,16.85)
   span('interior','Ward separation',0,lo,hi,y,z,3.38)
 for x,y in [(-11,-10),(10,-9),(-10,7),(10,8)]:
  box('interior','Repair clinic bed feet',(x,y,z+.29),(1.02,2.07,.57),M)
  box('interior','Stained foam mattress',(x,y,z+.66),(1.04,2.06,.18),R)
  box('interior','Sheet-metal wall cabinet',(x+2,y,z+.61),(.62,.62,1.21),M)
  chests.append([x+2,y-1,z])
 for y in [-9,8]:
  p=(0,y,z+3.19);box('interior','Physical caged lamp',p,(.68,.23,.17),M)
  box('interior','Only pale yellow emitter',(0,y,z+3.08),(.52,.11,.055),L)
  lights.append({'fixture':'Physical caged lamp','location_m':[0,y,z+3.08],'color':'pale yellow'})
 for y in [-11,-8,-4,0,4,8,11]:
  box('shell','Blind patchwork window recess',(-17.19,y,z+1.95),(.19,1.35,.92),G)
  box('shell','Drip shelf',(-17.36,y,z+1.43),(.46,1.68,.14),M)
for n,start,z in [('From pump basement',-5,-3.6),('To upper ward',7,0)]:
 for i in range(20):
  y=start+i*.28; rise=(i+1)*.18
  box('interior',n+' tread',(-20.50,y,z+rise-.09),(1.8,.282,.18),M,.012)
 for xx in [-21.18,-19.84]:
  aa=Vector((xx,start-.18,z-.04));bb=Vector((xx,start+5.51,z+3.56))
  oo=box('interior',n+' welded stair stringer',(aa+bb)/2,(.15,.24,(bb-aa).length),M)
  oo.rotation_euler=(bb-aa).to_track_quat('Z','Y').to_euler()
 for x in [-21.45,-19.53]:
  for i in range(0,20,4):
   box('interior',n+' outer rail', (x,start+i*.28,z+(i+1)*.18+.53),(.09,.09,1.06),M)
  p=Vector((x,start,z+1.10));q=Vector((x,start+5.32,z+4.52));o=box('interior',n+' grip',(p+q)/2,(.10,.10,(q-p).length),M);o.rotation_euler=(q-p).to_track_quat('Z','Y').to_euler()
 for end,zz in [(start-.80,z),(start+6.43,z+3.6)]:
  box('interior',n+' full landing',(-19.60,end,zz-.1),(3.65,1.99,.20),M)
 stairs.append({'name':n,'center_x_m':-20.50,'start_y_m':start,'base_z_m':z,'treads':20,'riser_m':.18,'run_m':.28})
for z,y0,y1 in [(-3.6,-7,7),(0,-1.5,8.2),(3.6,4,14.8)]:
 box('interior','Supported western access deck',(-18.15,(y0+y1)/2,z-.16),(2.35,y1-y0,.32),C)

 box('interior','Seat-wall threshold',(-17.43,5.65,z-.11),(1.2,1.9,.22),C)
box('shell','Offset broken roof slab',(0,0,7.34),(34,28,.28),C)
box('shell','Sheet metal rooftop airhouse',(9,6,8.45),(7,9,2.05),M)
box('shell','Asymmetric abandoned service canopy',(-8,-15.8,2.98),(12,3.05,.24),M)
for x in [-13,-5]:
 box('shell','Scavenged spliced canopy support',(x,-16.5,1.50),(.22,.25,3),M)
for i in range(29):
 x=random.uniform(-16.2,16); z=random.uniform(1.8,7.1)
 box('shell','Patched asymmetric facade cassette',(x,-14.25,z),(random.uniform(.38,1.22),.27,random.uniform(.28,.86)),M)
for i in range(28):
 x=random.uniform(5,16); ht=random.uniform(.3,2.3)
 o=box('shell','Hanging root from failed roof',(x,-14.20,7.2-ht/2),(.032,.042,ht),V,.008)
 o.rotation_euler.y=random.uniform(-.22,.22)
for i in range(7):
 o=box('shell','Shuttered side extension',(-13+i*1.10,13.92,4.75),(.92,.54,2.3),M)
box('shell','Perpendicular weathered clinic blade',(-5.4,-15,2.9),(.13,1.65,1.12),M)
for dy,dz in [(-14.52,3.09),(-15.05,3.11),(-15.43,2.95),(-14.80,2.61)]:
 o=box('shell','Invented worn blade glyph',(-5.48,dy,dz),(.026,.22,.07),Q);o.rotation_euler.x=.5
for z in (0,3.6):
 for x in [-13,-9,-5,5,9,13]:
  box('shell','Boarded utility embrasure dark recessed back',(x,-14.18,z+1.8),(2.2,.14,1.47),G)
  for sx in [-1.18,1.18]:
   box('shell','Concrete deep reveal cheek',(x+sx,-14.45,z+1.8),(.20,.67,1.68),C)
  box('shell','Thick salvaged window hood',(x,-14.55,z+2.61),(2.58,1.04,.21),M)
  box('shell','Sloped water sill',(x,-14.53,z+.98),(2.50,.96,.19),C)
  if int(x)%3:
   box('shell','Non-glowing shutter sheet scab',(x-.53,-14.56,z+1.76),(.96,.30,1.36),M)
for x in [-15.0,-3.2,3.2,15.0]:
 box('shell','Rusted cast buttress junction',(x,-14.41,3.58),(.44,.82,7.01),C)
for x,z in [(-11,8.1),(-4,8.48),(7.2,8.65),(10.5,9.67)]:
 box('shell','Capped reclaimed stack',(x,8.1,z),(.38,.41,1.57),M)
for x,z in [(5.2,3.62),(8.4,3.99),(13,4.25)]:
 box('shell','Bolted salvaged air handler',(x,-14.78,z),(1.37,1.23,.80),M)
 for xx in [-.46,-.22,.02,.26,.5]:
  box('shell','Dead fan grille relief',(x+xx,-15.412,z),(.072,.09,.61),G,.01)
for x in [-1.23,1.23]:
 box('shell','Triage portal rib',(x,-14.65,1.27),(.21,1.14,2.54),M)
box('shell','Triage portal canopy header',(0,-15.05,2.69),(2.81,2.1,.22),M)
box('shell','Pale caged entry fixture',(0,-15.45,2.52),(.53,.19,.09),L)
lights.append({'fixture':'Pale caged entry fixture','location_m':[0,-15.45,2.52],'color':'pale yellow'})
box('shell','Real supported exterior threshold',(0,-14.55,-.107),(2.9,1.7,.214),C)
box('preview','Render grade',(0,0,-.24),(75,71,.25),C)
for k in ('shell','interior'):
 bpy.ops.object.select_all(action='DESELECT')
 for o in groups[k]:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(D/f'clinic_{k}.fbx'),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',path_mode='RELATIVE',bake_anim=False)
for im in bpy.data.images:
 if im.filepath:im.filepath='//'+Path(im.filepath).name
bpy.ops.wm.save_as_mainfile(filepath=str(D/'clinic_master.blend'))
(D/'manifest.json').write_text(json.dumps({'id':'bld_clinic','status':'candidate not promoted','units':'meters Z up','pivot_m':[0,0,0],'plot_m':[48,48],'above_grade_levels_m':[0,3.6],'basement_m':-3.6,'stairs':stairs,'doors':doors,'chest_slots_m':chests,'practicals':lights,'qa_limit':'Geometry connectivity and clearance require independent validation; not Studio-tested.'},indent=2))
s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.use_denoising=True
s.world=bpy.data.worlds.new('Pale smoke-grey sky');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.32,.39,.35,1);s.world.node_tree.nodes.get('Background').inputs[1].default_value=.55
def lamp(p,e,sz):
 bpy.ops.object.light_add(type='AREA',location=p);o=bpy.context.object;o.data.energy=e;o.data.shape='DISK';o.data.size=sz
lamp((-8,-22,22),3400,18)
bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam;s.render.resolution_x=1050;s.render.resolution_y=690;s.render.resolution_percentage=100
for n,p,t,lens in [('exterior',(-32,-38,8.2),(-2,-1,2.8),41),('triage',(0,-11,1.65),(0,5,1.50),27)]:
 cam.location=p;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 if n=='triage':
  for fx in lights:
   if fx['location_m'][2]<4 and fx['location_m'][2]>2:
    q=fx['location_m'];lamp((q[0],q[1],q[2]-.065),52,.36);bpy.context.object.data.color=(1,.86,.64)
 s.render.filepath=str(D/('preview_'+n+'.png'));bpy.ops.render.render(write_still=True)



