import bpy, math, shutil, json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent;q=p.parents[1]/'bld_factory';bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
for f in q.glob('*.png'):
 if not f.name.startswith('preview_'):shutil.copy2(f,p/f.name)
sets={}
for n in ['shell','interior']:
 old=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=str(q/('cinder_factory_'+n+'.fbx')));sets[n]=[o for o in bpy.data.objects if o not in old and o.type=='MESH']
for im in bpy.data.images:
 f=p/Path(im.filepath.replace(chr(92),'/')).name
 if f.is_file():im.filepath=str(f);im.reload()
base=json.loads((q/'manifest.json').read_text())
def mat(n,c,metal=.1,rough=.68):
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*c,1);b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;return m
rust=mat('Dull worn industrial steel',(.149,.109,.083),.56);iron=mat('Patinated conduit steel',(.094,.11,.108),.73);light=mat('Worn faded ochre marking',(.225,.202,.121));green=mat('Oxidized enamel',(.069,.098,.079),.37);rubber=mat('Dry old cable jacket',(.027,.033,.028));moss=mat('Root joint algae',(.072,.098,.041))
def cube(n,l,d,m,be=.010):
 bpy.ops.mesh.primitive_cube_add(size=1,location=l);o=bpy.context.object;o.name=n;o.dimensions=d;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m);v=o.modifiers.new('Contact rounding','BEVEL');v.width=be;v.segments=1;return o
def bar(n,a,b,w,m):
 a,b=Vector(a),Vector(b);o=cube(n,(a+b)/2,(w,w,(b-a).length),m,.003);o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o
old=set(bpy.data.objects)
for side in [-1,1]:
 x=-3.3+side*2.4
 cube('Existing pier external retrofit back plate',(x,-16.58,3.4),(.29,.25,2.16),iron)
 bar('Dock utility canopy seat',(x,-16.50,3.48),(x,-18.40,3.45),.115,rust)
 bar('Dock cantilever load diagonal',(x,-16.54,2.81),(x,-18.30,3.45),.084,rust)
 for z in [2.86,3.45,4.18]:
  cube('Worn plate hull bolt',(x,-16.72,z),(.081,.059,.080),rust)
for j in range(13):
 x=-5.85+j*.40;o=cube('Replacement folded zinc canopy pan',(x,-17.56,3.52),(.418,1.94,.065),green);o.rotation_euler.x=.032
for k in range(3):
 pts=[(-6.3+j*.31,-16.91-.083*k,4.74-.43*math.sin(j/18*math.pi)+.095*k) for j in range(19)]
 for a,b in zip(pts,pts[1:]):bar('Sagging dead service cable',a,b,.035,rubber)
 for x,y,z in pts[::18]:bar('Loom support peg',(x,y+.35,z),(x,y,z),.076,rust)
for x in [-11.7,-10.88]:
 cube('Retrofit groundside motor bank cabinet',(x,-17.04,.77),(.68,.57,1.54),green)
 for z in [.48,.6,.72,.84,1.05]:
  cube('Pressed intake louver',(x,-17.34,z),(.55,.051,.034),iron)
for x in [-11.91,-11.57,-10.98]:
 for j in range(5):
  bar('Short anchored drain root',(x+j*.04,-17.37,.37),(x+j*.04+.024,-17.39,.10),.019,moss)
cube('Blade_DockMarkerOld',(1.14,-17.09,3.4),(.12,.77,.63),rust)
bar('Original blind glyph paint',(1.07,-17.33,3.24),(1.07,-16.90,3.55),.038,light)
sets['shell'] += [o for o in bpy.data.objects if o not in old]
old=set(bpy.data.objects)
for i,x in enumerate([-14.28,-10.47,-6.58]):
 y=10.0
 cube('Belt station bolted guard support',(x,y,.51),(.1,.25,1.02),iron)
 cube('Belt station bearing gearbox',(x,y,.805),(.40,.32,.45),rust)
 for dz in [-.11,.11]:
  for dx in [-.12,.12]:cube('Gearbox bolt',(x+dx,y-.17,.805+dz),(.045,.037,.045),iron,.004)
 for h in range(5):cube('Fixed motor case cooling fin',(x-.132+h*.062,y,.823),(.028,.25,.16),green)
 bar('Motor dead line into guarded steel trough',(x,y,.59),(x+.31,y+.16,.35),.044,rubber)
 for k in range(5):
  cube('Station foot wayfinding worn enamel tab',(x-.27+k*.132,9.62,.006),(.06,.105,.013),light,.002)
for l in [-14.15,-10.44,-6.55]:
 for j in range(6):
  cube('Drain slat under disconnected drive',(l-.24+j*.084,10.25,.009),(.048,.47,.018),iron,.002)
x=-6.58
cube('Gearbox vertical load plate',(x,9.94,.67),(.51,.08,.76),iron)
bar('Dead coupling into belt roller',(x,10.02,.88),(x,10.54,.88),.116,iron)
cube('Catch pan under gearbox',(x,9.97,.268),(.54,.35,.052),rust)
for u in [x-.25,x+.25]:
 cube('Raised catch-pan folded lip',(u,9.97,.307),(.045,.34,.058),rust)
bar('Oxide-stained downward spout',(x+.18,9.98,.28),(x+.235,10.18,.046),.043,rust)
slick=mat('Damp dried gearbox runoff',(.054,.041,.029),0,.27)
for i in range(6):
 cube('Broken wet run into drain', (x+.19+i*.014,10.16+i*.027,.013),(.091-i*.007,.045,.006),slick,.002)
shade=cube('Caged worklight steel hood',(x,9.96,2.26),(.58,.24,.056),iron)
bar('Worklight cantilever into existing press upright',(x,9.96,2.29),(x,10.84,2.53),.071,iron)
lamp=mat('Pale utility lens',(.59,.48,.30),0,.41)
bs=lamp.node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=(1,.85,.55,1);bs.inputs['Emission Strength'].default_value=2.4
cube('Lantern_ProcessServiceLens',(x,9.92,2.224),(.43,.164,.025),lamp,.008)
for i in range(5):
 cube('Cage wire across lens',(x-.19+i*.095,9.92,2.202),(.018,.184,.018),iron,.004)
for y in [9.826,10.014]:cube('Cage side edge',(x,y,2.201),(.45,.017,.019),iron,.004)
prior=base.get('lights',[])
base['lights']=prior+[{'name':'Lantern_ProcessServiceLens','xyz':[x,9.92,2.224],'kind':'pale-yellow visible practical'}]
sets['interior'] += [o for o in bpy.data.objects if o not in old]
dg=bpy.context.evaluated_depsgraph_get();tris={}
for role in sets:
 for o in sets[role]:
  e=o.evaluated_get(dg);e.data.calc_loop_triangles();tris[o.name]=len(e.data.loop_triangles)
assert max(tris.values())<17000,tris
for role,objects in sets.items():
 bpy.ops.object.select_all(action='DESELECT')
 for o in objects:o.select_set(True)
 bpy.context.view_layer.objects.active=objects[0]
 bpy.ops.export_scene.fbx(filepath=str(p/('factory_polish_'+role+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',apply_unit_scale=True,path_mode='RELATIVE')
base.update({'status':'candidate only, replaced exports unverified','triangles_by_object':tris,'walk_test':'inherited route metadata only; independent stage probes not run','variants':['factory_polish_shell.fbx','factory_polish_interior.fbx']})
(p/'manifest.json').write_text(json.dumps(base,indent=2))
asphalt=bpy.data.materials.get('Road') or (sets['shell'][0].data.materials[0] if sets['shell'][0].data.materials else iron)
cube('Review street extension not exported',(0,-26,-.274),(170,155,.055),asphalt)
def area(n,l,q,e,w,col):
 d=bpy.data.lights.new(n,'AREA');d.energy=e;d.size=w;d.color=col;o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=l;o.rotation_euler=(Vector(q)-o.location).to_track_quat('-Z','Y').to_euler()
s.world=bpy.data.worlds.new('Cool smog');s.world.use_nodes=True;bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.28,.37,.32,1);bg.inputs[1].default_value=.48
area('Cool overcast outside high bay',(10,-27,32),(2,-4,4),32600,30,(.86,.96,.90))
area('Open northlight sunlight',(-5,8,12.5),(-9,10,.8),2750,8,(.82,.93,.88))
for la in prior:
 x,y,z=la['xyz'];area('Existing practical local throw',(x,y,z-.075),(x-.15,y+.92,z-2.62),168,.55,(1,.91,.69))
area('Lantern_ProcessServiceLens actual throw',(-6.58,9.92,2.190),(-7.2,10.1,.53),97,.37,(1,.87,.55))
bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam;s.render.engine='CYCLES';s.cycles.samples=10;s.cycles.use_denoising=True;s.render.resolution_x=920;s.render.resolution_y=640;s.render.resolution_percentage=100
for n,l,t,zoom in [('dock',(-14,-27,1.72),(-4,-16.5,3.1),35),('process',(-2.7,7.2,1.82),(-11.5,10.4,2.0),24)]:
 cam.location=l;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=zoom;s.render.filepath=str(p/('preview_polish_'+n+'.png'));bpy.ops.render.render(write_still=True)


