"""Floorfall rowhouse candidate A authored candidate. Run only in an approved Blender session."""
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
# Narrow vertical lodging splice, long axis inward from the covered south lane.
# One full-depth party wall; building reads as a fragment of a packed city.
W=4.35; A=-7.5; B=8.65; H=3.50
def slab(z,slot=None):
 def p(a,b,c,d):
  box('interior','Supported Floor Plate',( (a+b)/2,(c+d)/2,z-.12),(b-a,d-c,.24),C)
 if not slot:p(-W,W,A,B);return
 a,b,c,d=slot
 p(-W,a,A,B);p(b,W,A,B);p(a,b,A,c);p(a,b,d,B)
slab(-H);slab(0,(-3.7,-1.72,-5.65,.27));slab(H,(1.66,3.68,-1.30,4.51))
box('shell','Continuous blind neighboring party wall',(-W,(A+B)/2,1.75),(.41,B-A,10.50),C)
box('shell','Grafted east boundary wall',(W,(A+B)/2,1.75),(.38,B-A,10.50),C)
for z in [-H,0,H]:
 wall('shell','Rear tenement retaining wall',B,z,(-W,W),H,[])
 holes=[(-.97,.99,0,2.38)] if z==0 else [(-2.89,-1.24,.88,2.20),(1.20,2.82,1.02,2.27)] if z==H else []
 wall('shell','Recessed street-facing enclosure',A,z,(-W,W),H,holes)
 partition_y=5.65 if z!=0 else 3.45
 wall('interior','Private room partition',partition_y,z,(-W,W),H,[(-1.17,.65,0,2.37)])
 marks['doors'].append({'name':'rear room at '+str(z),'center_m':[-.26,partition_y,z],'clear_m':[1.77,2.335]})
marks['doors'].append({'name':'covered lane', 'center_m':[0,A,0],'clear_m':[1.91,2.345]})
box('shell','Flush entry apron',(0,-8.15,-.09),(2.8,1.44,.18),C)
for x in [-2.065,2.01]:
 box('shell','Dark salvage window backing',(x,A+.09,H+1.6),(1.61,.10,1.25),G0)
 for y in [A-.26,A-.58]:
  box('shell','Deep rusted drip ledge',(x,y,H+.86),(1.79,.53,.135),M)
box('shell','Full structural roof slab',(0,.58,7.12),(8.82,16.25,.24),C)
for xx,yy,z0 in [(-2.71,-5.54,-H),(2.67,-1.17,0)]:
 name='West Basement Flight' if z0<0 else 'East Upper Flight'
 t=[]
 for i in range(20):
  zz=z0+(i+1)*.175;y=yy+i*.285
  box('interior',name+' real tread',(xx,y,zz-.082),(1.69,.286,.164),M,.008);t.append([xx,y,zz])
 for x in [xx-.61,xx+.61]:
  member('interior',name+' two load-bearing stringers',(x,yy-.18,z0-.02),(x,yy+5.58,z0+3.46),.13,.22,M)
 for x in [xx-.92,xx+.92]:
  member('interior',name+' gripped rail',(x,yy,z0+1.05),(x,yy+5.41,z0+4.49),.059,.062,M)
  for k in [0,4,8,12,16,19]:
   y=yy+k*.285;z=z0+(k+1)*.175
   member('interior',name+' handrail posts',(x,y,z),(x,y,z+.98),.052,.052,M)
 box('interior',name+' flange landing extension',(xx,yy+5.61,z0+3.42),(1.77,.43,.16),M)
 marks['stairs'].append({'name':name,'tread_centers_m':t,'riser_m':.175,'run_m':.285,'clear_width_m':1.69,
  'landings_m':[[xx,yy-.70,z0],[xx,yy+5.98,z0+H]]})
for a,b,c,d,z in [(-3.7,-1.72,-5.65,.27,0),(1.66,3.68,-1.30,4.51,H)]:
 for x in [a,b]:
  member('interior','Upper shaft guard',(x,c+.14,z+1),(x,d-.13,z+1),.069,.067,M)
  for y in [c+.24,(c+d)/2,d-.24]:member('interior','Actual shaft guard post',(x,y,z),(x,y,z+1),.065,.065,M)
for z in [0,H]:
 for x,y,n in [(-3.1,6.84,'Scavenged bench'),(2.51,7.22,'Lodger sleeping platform')]:
  for dx in [-.53,.53]:
   for dy in [-.52,.52]:box('interior',n+' anchored foot',(x+dx,y+dy,z+.30),(.105,.10,.60),M)
  box('interior',n+' folded top',(x,y,z+.66),(1.31,1.38,.18),M)
  box('interior',n+' thin weathered pad',(x,y,z+.79),(1.20,1.21,.10),T)
for x,y,z in [(0,-5.65,3.22),(-.3,6.75,3.26),(.1,6.45,6.74)]:
 box('interior','Lantern_Housing salvaged cage',(x,y,z),(.37,.18,.17),M)
 box('interior','Lantern_Glow pale-yellow pin',(x,y,z-.105),(.23,.09,.038),L)
 marks['lights'].append({'name':'Lantern_Glow pale-yellow pin','position_m':[x,y,z-.105],'palette':'pale yellow'})
marks['chest_slots']=[{'position_m':[.8,7.1,-H],'room':'cellar box store'},{'position_m':[-2.2,7,0],'room':'ground family back room'},{'position_m':[.2,7.45,H],'room':'upper lodging nook'}]
# Distinct street section: very narrow overlap, improvised kitchen bay, upper services and wedge awning.
for xx,dep,zz,w in [(-2.11,-8.11,2.87,3.70),(.6,-8.54,4.22,3.74),(2.31,-8.15,6.08,3.42)]:
 box('shell','Overlapping steel salvage balcony',(xx,dep,zz),(w,1.38,.19),M)
 for x in [xx-w/2+.18,xx+w/2-.18]:
  member('shell','Balcony structural knee',(x,A,zz-.86),(x,dep-.65,zz-.09),.13,.15,M)
  member('shell','Balcony guard post',(x,dep-.63,zz+.085),(x,dep-.63,zz+1.06),.062,.062,M)
 member('shell','Balcony guard rail',(xx-w/2+.095,dep-.64,zz+1.05),(xx+w/2-.095,dep-.64,zz+1.05),.064,.064,M)
for x in [-3.89,3.73]:
 box('shell','Layered structural face stiffener',(x,A-.31,3.58),(.39,.61,7.08),C)
 member('shell','Live-looking disconnected drainage riser',(x,A-.66,.32),(x,A-.66,7.85),.10,.10,M)
for x,z in [(-2.78,4.25),(2.8,5.08),(.3,6.0)]:
 box('shell','Patched rooftop-duct wall condenser',(x,A-.50,z),(1.10,.92,.63),M)
 for i in range(6):box('shell','Separate unlit condenser slat',(x,A-1.0,z-.20+.073*i),(.76,.069,.042),G0,.006)
for k in range(4):
 a=[(-4.05+i*.78,A-.78-k*.036,6.74+.077*k-.38*math.sin(i*math.pi/10)) for i in range(11)]
 for p,q in zip(a,a[1:]):member('shell','Loose shared utility supply cable',p,q,.03,.035,M)
box('shell','Blade_Sign_PhysicalBox',(1.39,-8.66,2.75),(.16,1.57,.70),M)
for i in range(5):
 box('shell','Blade_Sign_Separate_InventedGlyph',(1.30,-8.08-i*.24,2.61+.062*i),(.025,.145,.064),F).rotation_euler.x=.32
member('shell','Blade_Sign_AnchoredArm',(1.39,A,2.98),(1.39,-9.24,2.98),.105,.09,M)
for x in [-.77,.82]:
 for y in [3.18,4.55]:member('shell','Roof tank stand on slab',(x,y,7.19),(x,y,8.14),.15,.16,M)
bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=.94,depth=1.5,location=(0,3.87,8.83))
ob=bpy.context.object;ob.name='Roof water tank';ob.data.materials.append(M);groups['shell'].append(ob)
for i in range(19):
 x=r.choice([-3.08,-.52,2.63,3.92])+r.uniform(-.23,.23);z=r.uniform(6.22,7.48)
 member('shell','Rainfed trailing root by seam',(x,A-.4,z),(x+r.uniform(-.21,.21),A-.46,z-r.uniform(.38,1.33)),.03,.038,V)
box('stage','Preview city paving only',(0,-8,-.22),(27,25,.44),C)
s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True
s.render.resolution_x=1152;s.render.resolution_y=768;s.render.resolution_percentage=100
def export(g):
 bpy.ops.object.select_all(action='DESELECT')
 for o in groups[g]:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(D/('rowhouse_'+g+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',path_mode='RELATIVE',bake_anim=False)
dg=bpy.context.evaluated_depsgraph_get()
tri={}
for g in ['shell','interior']:
 total=0
 for o in groups[g]:
  e=o.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles();total+=len(m.loop_triangles);e.to_mesh_clear()
 tri[g]=total
assert sum(tri.values())<150000,tri
for g in ['shell','interior']:export(g)
j={'id':'bld_rowhouse','stage':'candidate not promoted','units':'meters Z up','plot_m':[24,24],
   'pivot_m':[0,0,0],'triangles_evaluated':tri,'basement_draw':{'seed':197,'recorded_roll':random.Random(197).random(),'threshold':.60,'authored':True},
   'routes_for_offline_probe':{'entry_to_ground_rear':[[0,-8.42,0],[0,-7.1,0],[0,.8,0],[-.25,3.1,0],[-.25,6.9,0]],
   'entry_to_basement_top':[[0,-6.9,0],[0,.61,0],[-2.71,.64,0]],'basement_bottom_to_store':[[-2.71,-6.26,-3.5],[0,-6.26,-3.5],[0,5.24,-3.5],[-.25,7,-3.5]],
   'entry_to_upper_bottom':[[0,-6.9,0],[0,-1.87,0],[2.67,-1.87,0]],'upper_landing_to_room':[[2.67,4.81,3.5],[0,4.85,3.5],[-.25,7.21,3.5]]},**marks}
(D/'manifest.json').write_text(json.dumps(j,indent=2),encoding='utf-8')
for im in bpy.data.images:
 if im.filepath:im.filepath='//'+Path(im.filepath).name
bpy.ops.wm.save_as_mainfile(filepath=str(D/'rowhouse_master.blend'))
s.world=bpy.data.worlds.new('Muted open skylight');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[1].default_value=.55
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.34,.42,.39,1)
def spot(pos,e,rgb,size,target):
 bpy.ops.object.light_add(type='AREA',location=pos);o=bpy.context.object;o.data.energy=e;o.data.color=rgb;o.data.size=size
 o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
spot((-8,-14,15),1750,(.84,.93,.90),8,(0,A,2))
for item in marks['lights']:
 x,y,z=item['position_m'];spot((x,y,z-.055),95,(1,.85,.61),.56,(x,y,z-1))
bpy.ops.object.camera_add();s.camera=bpy.context.object
for tag,pos,target,lens in [('street',(-11,-19,4.7),(0,-6.1,3.7),39),('lower_lane',(0,-8.4,1.63),(0,-1.3,1.47),27)]:
 s.camera.location=pos;s.camera.rotation_euler=(Vector(target)-s.camera.location).to_track_quat('-Z','Y').to_euler();s.camera.data.lens=lens
 s.render.filepath=str(D/('preview_'+tag+'.png'));bpy.ops.render.render(write_still=True)



