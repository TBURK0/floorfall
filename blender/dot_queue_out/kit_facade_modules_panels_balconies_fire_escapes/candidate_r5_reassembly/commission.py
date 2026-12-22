import math,json,bpy
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent;q=p.parent/'candidate_reference_r5'
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
def placed(mesh,x,y,sz=1):
 before=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=str(q/(mesh+'.fbx')))
 new=[o for o in bpy.data.objects if o not in before]
 rec=json.loads((q/'manifest.json').read_text())['modules'][mesh]
 assert len(new)==1
 ob=new[0]; ob.data.calc_loop_triangles();assert rec['triangles']==len(ob.data.loop_triangles)<17000
 box=[ob.matrix_world@Vector(v) for v in ob.bound_box]
 actual=[min(v[i] for v in box) for i in range(3)]+[max(v[i] for v in box) for i in range(3)]
 assert max(abs(a-b) for a,b in zip(actual,rec['min_m']+rec['max_m']))<.002,(mesh,actual)
 assert ob.location.length<.002,mesh
 print('R5_BOUND', mesh, rec['triangles'], actual,flush=True)
 xf=Matrix.Translation(Vector((x,y,0))) @ Matrix.Diagonal((1,1,sz,1))
 for o in new:
  if not o.parent:o.matrix_world=xf@o.matrix_world
 return new
a=[]
for key in ['PrecastWindowBank','ShutterCanopy','AnchoredFireEscape']:a+=placed(key,0,0)
b=placed('PrecastLouverBank',7.82,.88)+placed('ShutterCanopy',8.05,.88)+placed('SetbackCornerSocket',3.79,0)
for o in b:
 if 'Boarding' in o.name or 'boarding' in o.name:o.hide_render=True
def mat(n,c,r=.75):
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*c,1);bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=r;return m
con=mat('Original neutral poured context',(.19,.21,.19));dark=mat('Dark aggregate route',(.085,.10,.095));steel=mat('Patinated socket steel',(.13,.145,.135),.44);warm=mat('Pale fixture',(.64,.54,.34))
def block(n,l,d,m):
 bpy.ops.mesh.primitive_cube_add(size=1,location=l);o=bpy.context.object;o.name=n;o.dimensions=d;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m);v=o.modifiers.new('Small poured edge','BEVEL');v.width=.012;v.segments=1;return o
def beam(n,a,b,w,m):
 A,B=Vector(a),Vector(b);o=block(n,(A+B)/2,(w,w,(B-A).length),m);o.rotation_euler=(B-A).to_track_quat('Z','Y').to_euler()
block('Original grade datum',(3.6,-2,-.10),(20,13,.20),dark)
block('Low continuous curb',(3.65,-2.52,.025),(17,.20,.05),con)
for y in [-1.93,-1.57]:
 beam('Corner conduit bracket',(3.27,.26,3.93),(3.27,y,3.93),.038,steel)
beam('Recess side practical bracket',(3.28,.12,2.59),(3.67,-.04,2.59),.055,steel)
fixture=block('Lantern_NichePale',(3.70,-.04,2.52),(.22,.16,.09),warm)
bs=warm.node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=(1,.88,.59,1)
maps={}
for d in sorted(q.glob('*.png')):
 if d.name.startswith('preview_'):continue
 data=bpy.data.images.load(str(d),check_existing=True); data.reload()
 px=[float(data.pixels[i]) for i in range(4)]
 maps[d.name]={'px':list(data.size),'decoded':len(data.pixels)>0,'sample_rgba':px}
 assert list(data.size)==[2048,2048],(d,data.size)
(p/'sidecar_decode.json').write_text(json.dumps(maps,indent=2))
# Geometry samples, not an avatar approval: centers of 0.8m wide lower strip.
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();trees=[]
for o in scene.objects:
 if o.type!='MESH':continue
 ec=o.evaluated_get(dg);mesh=ec.to_mesh();trees.append(BVHTree.FromPolygons([ec.matrix_world@v.co for v in mesh.vertices],[tuple(f.vertices) for f in mesh.polygons]));ec.to_mesh_clear()
clear=0
for i in range(65):
 x=-3+i*.21
 for y in [-3.40,-3.00,-2.60]:
  if not any(t.ray_cast(Vector((x,y,.09)),Vector((0,0,1)),1.9)[0] is not None for t in trees):clear+=1
(p/'manifest.json').write_text(json.dumps({'status':'assembly test scene only, not promotion','source':'candidate_reference_r5','dimensions_m':{'bay_B_offset_x':7.82,'bay_B_setback':.88},'clear_sample_rays':clear,'total_sample_rays':195,'lantern_marker_xyz':[3.7,-.04,2.52]},indent=2))
def area(n,l,t,e,w,c):
 d=bpy.data.lights.new(n,'AREA');d.energy=e;d.size=w;d.color=c;o=bpy.data.objects.new(n,d);scene.collection.objects.link(o);o.location=l;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler();return d
key=area('Review sky',(2,-8,11),(3,0,3.1),2200,7,(.88,.93,1));lamp=area('Niche actual throw',(3.7,-.05,2.49),(4.1,-.48,.6),0,.26,(1,.87,.63))
scene.world=bpy.data.worlds.new('Neutral review world');scene.world.use_nodes=True;bg=scene.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.20,.21,.21,1)
bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam;scene.render.engine='CYCLES';scene.cycles.samples=9;scene.cycles.use_denoising=True;scene.render.resolution_x=960;scene.render.resolution_y=650;scene.render.resolution_percentage=100
main=((-6.6,-10.6,2.12),(3.6,-.13,3.1),34)
for n,(l,t,z) in [('neutral',main),('beauty',main),('overhead',((4.8,-5.5,16),(4.0,.1,2.8),38)),('reverse',((11.6,5,5.2),(3.7,.45,3.1),35)),('shoe',((-5,-5,3.25),(-2.60,-.8,3.11),52))]:
 if n=='beauty':key.energy=1550;lamp.energy=46;bs.inputs['Emission Strength'].default_value=2.6;bg.inputs[1].default_value=.34
 if n in {'overhead','reverse'}:key.energy=2200;lamp.energy=0;bg.inputs[1].default_value=.9;bs.inputs['Emission Strength'].default_value=0
 cam.location=l;cam.data.lens=z;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler()
 scene.render.filepath=str(p/('preview_'+n+'.png'));bpy.ops.render.render(write_still=True)




