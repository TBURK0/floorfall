import bpy as b
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent
b.ops.wm.open_mainfile(filepath=str(D/'workshop_blockout.blend'))
s=b.context.scene;cam=s.camera;s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.cycles.samples=12;s.cycles.use_denoising=True
for n,eye,target,lens in [('streetside',(-13.8,-21.5,1.71),(-2.6,-9.8,3.45),30),('workbench',(.67,-3.27,1.58),(3.05,-5.26,1.37),32),('rear_roof',(-16,16,13.5),(0,1,5.04),31),('interior',(-3.05,-6.5,1.68),(4.1,5.15,2.25),25)]:
 cam.location=eye;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;s.render.filepath=str(D/('preview_'+n+'.png'));b.ops.render.render(write_still=True)
b.ops.wm.save_as_mainfile(filepath=str(D/'workshop.blend'))

