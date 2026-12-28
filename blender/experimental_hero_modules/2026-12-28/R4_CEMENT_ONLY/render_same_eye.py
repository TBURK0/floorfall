import bpy,os
s=bpy.context.scene
assert s.camera.name=='Alley eye northbound'
s.cycles.samples=16;s.cycles.use_denoising=False;s.render.resolution_x=960;s.render.resolution_y=720;s.render.resolution_percentage=100;s.render.threads_mode='FIXED';s.render.threads=2
s.render.filepath=os.path.join(os.path.dirname(bpy.data.filepath),'alley_eye_r4_cement.png')
bpy.ops.render.render(write_still=True)
