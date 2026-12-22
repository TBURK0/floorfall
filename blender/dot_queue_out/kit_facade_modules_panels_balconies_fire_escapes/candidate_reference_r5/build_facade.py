import bpy, math, json, shutil
from pathlib import Path
from mathutils import Vector
p=Path(__file__).resolve().parent;q=p.parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
def mat(name,col,metal=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=.74;b.inputs['Metallic'].default_value=metal
 return m
def mapped(name,folder,stem,metal=False):
 m=mat(name,(.26,.27,.22));t=m.node_tree;b=t.nodes.get('Principled BSDF')
 for suff,port in [('albedo','Base Color'),('roughness','Roughness'),('normal_gl','Normal')]+([('metalness','Metallic')] if metal else []):
  f=stem+'_'+suff+'.png';shutil.copy2(q/folder/f,p/f);n=t.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(p/f));n.image.colorspace_settings.name='sRGB' if suff=='albedo' else 'Non-Color'
  if suff=='normal_gl':
   nm=t.nodes.new('ShaderNodeNormalMap');t.links.new(n.outputs[0],nm.inputs['Color']);t.links.new(nm.outputs[0],b.inputs[port])
  else:t.links.new(n.outputs[0],b.inputs[port])
 return m
cement=mapped('Damp precast','mat_mossy_concrete_wall','mossy_concrete')
steel=mapped('Oxidized cladding','mat_rusted_corrugated_metal','rusted_corrugated_metal',True)
iron=mat('Blackened angle steel',(.075,.085,.079),.78);black=mat('Dusty dark glass',(.04,.047,.044));leaf=mat('Clinging growth',(.075,.10,.035))
made={}; parts=[]
def cube(n,l,d,m,bev=.009):
 bpy.ops.mesh.primitive_cube_add(size=1,location=l);o=bpy.context.object;o.name=n;o.dimensions=d;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 o.data.materials.append(m);v=o.modifiers.new('Soft edges','BEVEL');v.width=bev;v.segments=1
 for f in o.data.polygons:
  i=max(range(3),key=lambda i:abs(f.normal[i]));a,b=[j for j in range(3) if j!=i]
  for idx in f.loop_indices:
   co=o.data.vertices[o.data.loops[idx].vertex_index].co;o.data.uv_layers.active.data[idx].uv=(co[a]/2+.5,co[b]/2+.5)
 parts.append(o);return o
def bar(n,a,b,w,m):
 A=Vector(a);B=Vector(b);o=cube(n,(A+B)/2,(w,w,(B-A).length),m,.002);o.rotation_euler=(B-A).to_track_quat('Z','Y').to_euler();return o
def group(n):
 global parts
 made[n]=parts;parts=[]
for z in [3.75,6.45]:
 for x in [-2,0,2]:
  for dx in [-.83,.83]:cube('Keyed pier',(x+dx,.04,z),(.29,.46,2.59),cement)
  for dz in [-1.03,1.03]:cube('Spandrel with reveal',(x,.07,z+dz),(1.56,.43,.52),cement)
  cube('Deep glazing',(x,.19,z),(1.37,.11,1.46),black);cube('Mullion',(x,-.02,z),(.047,.094,1.46),iron)
  cube('Drip sill',(x,-.26,z-.75),(1.53,.2,.069),iron)
for x in [-3.08,3.08]:
 cube('Continuous cast pier footing to canopy',(x,.08,3.91),(.40,.60,7.82),cement,.016)
for z in [2.46,4.97,7.76]:
 cube('Cast ledger engaging end piers',(0,.17,z),(6.56,.42,.185),cement,.017)
for i in range(3):
 o=cube('Salvaged zinc boarding',(-2.39+.38*i,-.049,3.74),(.35,.055,1.25),steel);o.rotation_euler.y=(i-1)*.035
cube('Dusty backed mesh infill',(2.01,-.025,6.45),(1.29,.072,1.38),iron)
for i in range(5):cube('Matched horizontal vent louver',(2.01,-.074,6.05+i*.18),(1.21,.08,.053),steel)
for z in [3.07,5.78]:
 cube('Localized damp return under leaking sill',(.42,-.23,z+.10),(.25,.012,.23),cement,.002)
cube('Full upper bank rebated concrete backpan',(0,.405,5.13),(6.48,.19,5.14),cement)
group('PrecastWindowBank')
for x in [-1.83,1.83]:
 for y in [-.18,.08]:cube('Storefront jamb',(x,y,1.4),(.24,.19,2.8),cement)
cube('Inset storefront head',(0,-.14,2.66),(3.65,.26,.36),cement)
for i in range(18):
 z=.92+i*.077;cube('Overlocked shutter slat',(0,-.075,z),(3.35,.096,.08),steel)
for x in [-1.64,1.64]:
 cube('Roll guide',(x,-.13,1.37),(.053,.12,2.7),iron)
 bar('Canopy brace',(x,-.2,2.39),(x,-1.025,2.68),.045,iron)
can=cube('Seamed metal canopy',(0,-.65,2.69),(3.76,1.04,.08),steel);can.rotation_euler.x=.075
cube('Shutter opaque deep service insert',(0,.433,1.23),(3.86,.26,2.68),black)
for dx in [-2.51,2.51]:
 cube('Physical opaque side jamb rebate',(dx,.44,1.22),(1.35,.282,2.45),cement)
group('ShutterCanopy')
for z in [3.07,5.78]:
 for x in [-3,-1.25,1.25,3]:
  bar('Ledger tie',(x,-.2,z),(x,-1.41,z),.072,iron)
  if z>4:bar('Triangular wall anchor',(x,-.22,z-.55),(x,-1.31,z),.065,iron)
 for i in range(32):
  x=-3.02+i*.19;bar('Deck grating',(x,-.24,z),(x,-1.42,z),.033,iron)
 for i in range(19):
  x=-3+i/3
  if (z<4 and x< -1.94) or (z>4 and x>1.94):continue
  bar('Guard upright',(x,-1.42,z),(x,-1.42,z+.87),.036,iron)
 left=-1.94 if z<4 else -3;right=3 if z<4 else 1.94
 bar('Interrupted guard at stair access',(left,-1.42,z+.87),(right,-1.42,z+.87),.052,iron)
 x=-2.60 if z<4 else 2.48
 cube('Stair turnaround floor',(x,-1.68,z),(.88,.92,.060),steel)
 bar('Turnaround outer guard',(x-.42,-2.12,z+.86),(x+.42,-2.12,z+.86),.048,iron)
 for sx in [x-.42,x+.42]:
  bar('Turnaround corner post',(sx,-2.12,z),(sx,-2.12,z+.86),.036,iron)
  bar('Turnaround sole plate',(sx,-2.04,z),(sx,-.20,z),.06,iron)
for y in [-1.4,-2.02]:
 bar('Staged fire escape stair stringer',(-2.56,y,3.07),(2.4,y,5.78),.069,iron)
 bar('Inclined hand rail',(-2.56,y,3.96),(2.4,y,6.67),.043,iron)
for i in range(18):
 x=-2.56+i*4.96/17;z=3.07+i*2.71/17;cube('Open steel tread',(x,-1.71,z),(.219,.68,.051),steel)
for j in range(3):
 points=[(-2.6+j*.075+ .065*math.sin(i*.7),-.255-i*.01,3.1-i*.13) for i in range(14)]
 for a,b in zip(points,points[1:]):bar('Vine stem',a,b,.018,leaf)
 for i,A in enumerate(points[::2]):
  o=cube('Trailing leaf',A,(.13,.033,.064),leaf,.015);o.rotation_euler.y=(-1)**i*.55
for z in [3.07,5.78]:
 for x in [-3.03,3.03]:
  if z<4:
   cube('Distinct bolted lower bearing shoe',(x,-.237,3.37),(.27,.132,.25),iron,.006)
   bar('Lower cantilever triangle entirely over awning clearance',(x,-.275,3.39),(x,-1.36,3.10),.067,iron)
   for dx in [-.075,.075]:
    for zz in [3.30,3.43]:
     cube('Bolt visible on dedicated shoe',(x+dx,-.312,zz),(.042,.045,.046),steel,.003)
  cube('Pier bearing plate',(x,-.23,z-.04),(.235,.115,.32),iron,.006)
  bar('Galvanized bearing seat to face',(x,-.18,z),(x,-1.40,z),.086,iron)
  for dy in [-.10,.10]:
   for dx in [-.069,.069]:cube('Exposed bolt hex silhouette',(x+dx,-.301,z+dy),(.036,.031,.034),steel,.003)
 x=-2.56 if z<4 else 2.4
 for y,ye in [(-2.02,-2.12),(-1.4,-1.42)]:
  bar('Continuous stair end return',(x,y,z+(.89 if z<4 else .89)),(x,ye,z+.86),.043,iron)
  bar('Stair terminal load post',(x,ye,z),(x,ye,z+.86),.043,iron)
for j in range(4):
 a=Vector((2.99+j*.027,-.268,3.03));b=Vector((2.99+j*.027+.012,-.268,2.64+j*.032))
 bar('Moss runoff hanging off steel bearing',a,b,.018,leaf)
group('AnchoredFireEscape')
# Separate variants are hidden only in aggregate sample views, not in exports.
cube('Full upper backpan',(0,.405,5.13),(6.48,.19,5.14),cement)
for x in [-3.08,3.08]:cube('Continuous bearing pier',(x,.08,3.91),(.4,.60,7.82),cement,.016)
for z in [3.75,6.45]:
 for x in [-2,0,2]:
  for dx in [-.83,.83]:cube('Recess pier edge',(x+dx,.04,z),(.29,.46,2.59),cement)
  for dz in [-1.03,1.03]:cube('Spandrel',(x,.07,z+dz),(1.56,.43,.52),cement)
  if x==0 and z>5:
   for a in [-.34,.34]:
    for j in range(8):cube('Split metal intake louver',(a,-.01,5.91+j*.154),(.62,.105,.047),steel)
   cube('Split intake center mullion',(0,-.067,z),(.075,.08,1.38),iron)
  else:cube('Deep sealed glass',(x,.19,z),(1.39,.11,1.46),black)
group('PrecastLouverBank')
for x,y in [(-.47,0),(.55,.88)]:
 cube('Corner seal jamb',(x,y+.12,3.9),(.35,.59,7.8),cement)
 for z in [3.07,5.78]:cube('Corner brace socket plate',(x,y-.224,z-.32),(.27,.097,.25),iron)
for z in [2.67,4.97,6.64]:cube('Pocket header',(0,.48,z),(1.27,.98,.22),cement)
cube('Corner recess backpan',(0,1.07,3.4),(1.3,.26,6.8),cement)
group('SetbackCornerSocket')
records={}
for n,objs in made.items():
 bpy.ops.object.select_all(action='DESELECT')
 for o in objs:
  bpy.context.view_layer.objects.active=o
  for v in list(o.modifiers):bpy.ops.object.modifier_apply(modifier=v.name)
  o.select_set(True)
 bpy.context.view_layer.objects.active=objs[0]
 bpy.ops.object.join();o=bpy.context.object
 bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);o.name=n
 dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);e.data.calc_loop_triangles();tri=len(e.data.loop_triangles);assert 0<tri<17000,(n,tri)
 vb=[e.matrix_world@Vector(v) for v in e.bound_box]
 records[n]={'fbx':n+'.fbx','triangles':tri,'pivot_m':list(o.location),'min_m':[min(v[i] for v in vb) for i in range(3)],'max_m':[max(v[i] for v in vb) for i in range(3)],'materials':[m.name for m in o.data.materials]}
 bpy.ops.export_scene.fbx(filepath=str(p/(n+'.fbx')),use_selection=True,path_mode='RELATIVE',axis_forward='-Y',axis_up='Z',add_leaf_bones=False,apply_scale_options='FBX_SCALE_UNITS')
 if n in ('PrecastLouverBank','SetbackCornerSocket'):
  o.hide_render=True
(p/'manifest.json').write_text(json.dumps({'status':'candidate only','units':'meters','modules':records,'matching_offsets_m':{'setback':.88,'closed_corner_nominal_width':1.27},'lights':[]},indent=2))
cube('Preview footing',(0,1,-.10),(9,7,.2),cement)
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
for n,l,w,size in [('Cloud bounce',(-4,-6,9),1700,6),('Sky slot',(5,-3,6),750,2)]:
 d=bpy.data.lights.new(n,'AREA');d.energy=w;d.size=size;d.color=(.76,.86,1);o=bpy.data.objects.new(n,d);scene.collection.objects.link(o);o.location=l;aim(o,(0,0,3.7))
bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam
scene.render.engine='CYCLES';scene.cycles.samples=12;scene.cycles.use_denoising=True;scene.render.resolution_x=950;scene.render.resolution_y=730;scene.render.resolution_percentage=100
for n,l,t,zoom in [('whole',(9,-14,6.7),(0,-.1,3.6),49),('anchors',(4.65,-6.7,4.0),(0,-.85,3.55),52)]:
 cam.location=l;aim(cam,t);cam.data.lens=zoom;scene.render.filepath=str(p/('preview_'+n+'.png'));bpy.ops.render.render(write_still=True)




