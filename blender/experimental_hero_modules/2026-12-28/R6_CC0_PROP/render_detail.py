import bpy,os
from mathutils import Vector
s=bpy.context.scene;d=bpy.data.cameras.new('Transient true donor detail');o=bpy.data.objects.new('Transient true donor detail',d);s.collection.objects.link(o)
o.location=(11.42,-.88,1.14);o.rotation_euler=(Vector((13.32,.23,.45))-o.location).to_track_quat('-Z','Y').to_euler();d.lens=43;d.clip_end=200
s.camera=o;s.cycles.samples=20;s.cycles.use_denoising=False;s.render.resolution_x=960;s.render.resolution_y=720;s.render.resolution_percentage=100;s.render.threads_mode='FIXED';s.render.threads=2
s.render.filepath=os.path.join(os.path.dirname(bpy.data.filepath),'R6_CC0_bag_detail.png');bpy.ops.render.render(write_still=True)
