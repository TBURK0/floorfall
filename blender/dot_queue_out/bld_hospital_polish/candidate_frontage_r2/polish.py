import bpy, math, json
from pathlib import Path
from mathutils import Vector
p=Path(__file__).resolve().parent;q=p.parents[1]/'bld_hospital'
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
for n in ['shell','interior']:bpy.ops.import_scene.fbx(filepath=str(q/('wardline_hospital_'+n+'.fbx')))
existing=set(bpy.data.objects)
def mat(n,c,metal=.1,rough=.68):
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*c,1);b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;return m
deck=mat('Riveted salvaged iron',(.16,.128,.099),.63);tape=mat('Pale yellow worn paint',(.31,.277,.139));moss=mat('Gutter growth',(.102,.126,.062));cable=mat('Aged rubber wire',(.038,.046,.037));washed=mat('Wet asphalt contact patch',(.077,.088,.082),0,.23);cloth=mat('Faded green partition fabric',(.10,.145,.11),0,.92)
def cube(n,l,d,m,edge=.018):
 bpy.ops.mesh.primitive_cube_add(size=1,location=l);o=bpy.context.object;o.name=n;o.dimensions=d;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m);v=o.modifiers.new('Contact edge bevel','BEVEL');v.width=edge;v.segments=1;return o
def bar(n,a,b,w,m):
 a,b=Vector(a),Vector(b);o=cube(n,(a+b)/2,(w,w,(b-a).length),m,.003);o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o
for x in [-2.63,2.70]:
 cube('Apron end bearing shoe',(x,-18.64,.122),(.27,.28,.244),deck)
 bar('Gusseted salvage canopy post',(x,-18.64,.22),(x,-18.64,3.12),.12,deck)
 bar('Knife brace into old spandrel',(x,-18.64,2.55),(x,-16.21,3.21),.084,deck)
 for off in [-.075,.075]:cube('Bearing shoe anchor',(x+off,-18.69,.25),(.04,.04,.028),deck,.002)
for i in range(16):
 x=-2.68+i*.363;cube('Canopy replacement zinc skin',(x,-17.74,3.17),(.375,2.00,.061),deck)
for x in [-2.18,2.18]:
 cube('Non-emissive metal triage blade',(x,-18.02,3.02),(.137,.64,.70),deck)
 for k,(dy,dz) in enumerate([(-.145,.13),(.10,.13),(-.11,-.13)]):
  bar('Painted wedge glyph, not a word',(x-.074,-18.02+dy,3.02+dz),(x-.074,-17.90+dy,3.20+dz),.027,tape)
for k in range(3):
 pts=[(-3.5+i*.38,-15.99-k*.093,4.64+k*.13-.58*math.sin(i/19*math.pi)) for i in range(20)]
 for a,b in zip(pts,pts[1:]):bar('Sagged overhead service loom',a,b,.027,cable)
 for x,y,z in pts[::19]:cube('Loom tie down bolted into jamb',(x,y+.12,z),(.098,.28,.12),deck)
for j,x in enumerate([-3.93,-3.45,3.57,3.81,4.02]):
 cube('Old drain damp patch',(x,-19.83+j%2*.27,-.111),(.45+j*.06,.61-j*.02,.014),washed,.006)
for x in [-3.38,-3.12,3.40]:
 for j in range(4):
  bar('Moss rooted behind socket',(x+j*.045,-16.08,3.72),(x+j*.045+.037,-16.093,3.37-j*.059),.029,moss)
for x,y,siz in [(-3.08,-11.6,1),(2.99,-9.22,1),(-3.05,-6.24,1)]:
 cube('Intake salvage cabinet',(x,y,.48),(.84,.47,.96),deck)
 for d in [-.24,.24]:
  cube('Counter frame feet',(x+d,y,.092),(.065,.36,.184),deck)
 cube('Shallow intake tray',(x,y,.99),(.92,.51,.069),deck)
 for i in range(4):
  cube('Folded isolation curtain panel',(x-.44,y+.45+i*.29,1.5),(.04,.32,1.80),cloth)
 bar('Supported isolation curtain rail',(x-.44,y+.42,2.42),(x-.44,y+1.36,2.42),.036,deck)
 for yy in [y+.45,y+1.35]:
  bar('Fixed partition post',(x-.44,yy,.03),(x-.44,yy,2.45),.043,deck)
for i,x in enumerate([-2.55,2.51]):
 for j in range(6):
  cube('Non-slip threshold edge strip',(x,-12.55+j*.38,.006),(.27,.17,.013),tape,.003)
cube('Local retrofit threshold plate',(0,-14.984,-.009),(3.08,.68,.034),deck,.004)
for x,y in [(-2.38,-7.15),(2.39,-8.77)]:
 for dx in [-.26,.26]:
  for dy in [-.79,.79]:
   bar('Cot leg',(x+dx,y+dy,.02),(x+dx,y+dy,.71),.055,deck)
  bar('Cot longitudinal frame',(x+dx,y-.95,.65),(x+dx,y+.95,.65),.057,deck)
 cube('Used cot mattress',(x,y,.734),(.61,1.84,.137),cloth,.039)
 cube('Head bolster',(x,y+.58,.84),(.47,.37,.118),cloth,.043)
 for dx in [-.29,.29]:
  bar('Cot perimeter handle',(x+dx,y+.93,.61),(x+dx,y+.93,.93),.044,deck)
addon=[o for o in bpy.data.objects if o not in existing];bpy.ops.object.select_all(action='DESELECT')
for o in addon:o.select_set(True)
bpy.ops.export_scene.fbx(filepath=str(p/'triage_frontage_overlay.fbx'),use_selection=True,axis_forward='-Y',axis_up='Z',path_mode='RELATIVE')
(p/'manifest.json').write_text(json.dumps({'status':'candidate overlay only','units':'m','origin':[0,0,0],'requires':['bld_hospital shell and interior'],'overlay_objects':len(addon),'emissive_markers':[],'collision_and_runtime':'not tested'},indent=2))
# Camera context only: not selected or exported to the overlay.
ground=cube('Preview asphalt tie-in only',(0,-20,-.267),(120,110,.068),washed,0)
ground_img=bpy.data.images.load(str(q/'road_albedo.png'),check_existing=True)
tree=washed.node_tree; n=tree.nodes.new('ShaderNodeTexImage');n.image=ground_img
uv=tree.nodes.new('ShaderNodeTexCoord');v=tree.nodes.new('ShaderNodeVectorMath');v.operation='SCALE';v.inputs[3].default_value=37
tree.links.new(uv.outputs['Generated'],v.inputs[0]);tree.links.new(v.outputs[0],n.inputs['Vector']);tree.links.new(n.outputs[0],tree.nodes.get('Principled BSDF').inputs['Base Color'])
def area(n,l,target,power,color,size):
 d=bpy.data.lights.new(n,'AREA');d.energy=power;d.color=color;d.size=size;o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=l;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
s.world=bpy.data.worlds.new('Overcast');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.3,.36,.33,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.42
area('Overcast outside intake',(3,-30,16),(0,-15,2),12500,(.86,.96,1),15)
area('Existing pale canopy practical',(0,-16.3,3.164),(0,-14.5,1),107,(1,.91,.68),1.05)
area('Existing caged practical left station',(-5.75,-4.7,3.46),(-2.45,-7.2,.65),285,(1,.91,.69),.49)
bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True;s.render.resolution_x=960;s.render.resolution_y=680;s.render.resolution_percentage=100
for n,l,t,zoom in [('approach',(-8,-31,1.65),(0,-15.3,2.3),39),('intake',(0,-14.55,1.66),(-1.15,-3.1,1.25),22)]:
 cam.location=l;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=zoom;s.render.filepath=str(p/('preview_polish_'+n+'.png'));bpy.ops.render.render(write_still=True)


