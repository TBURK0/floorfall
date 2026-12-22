import bpy
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent/'candidate_r4'
bpy.ops.wm.read_factory_settings(use_empty=True)
for role in ('shell','interior'):bpy.ops.import_scene.fbx(filepath=str(D/('cinder_factory_'+role+'.fbx')))
s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=10;s.cycles.use_denoising=True
s.render.resolution_x=840;s.render.resolution_y=583;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX'
cam=bpy.data.cameras.new('Only for geometry review');o=bpy.data.objects.new('Geometry review camera',cam);s.collection.objects.link(o);s.camera=o
d=bpy.data.lights.new('Review softbox not exported','AREA');d.size=2.25;d.energy=135;d.color=(.98,.89,.72)
a=bpy.data.objects.new('Review softbox not exported',d);s.collection.objects.link(a)
for n,p,q,l in [('08_boiler_access_review',(16.53,14.45,1.63),(17.93,16.62,1.1),22),('09_change_room_review',(-27.2,-5.40,1.57),(-29.5,-2.9,1.18),21)]:
 o.location=p;o.rotation_euler=(Vector(q)-o.location).to_track_quat('-Z','Y').to_euler();cam.lens=l
 a.location=Vector(p)+Vector((.23,.05,.53));a.rotation_euler=(Vector(q)-a.location).to_track_quat('-Z','Y').to_euler()
 s.render.filepath=str(D/('preview_'+n+'.png'));bpy.ops.render.render(write_still=True)
