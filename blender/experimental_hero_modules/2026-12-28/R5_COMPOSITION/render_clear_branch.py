"""Read-only camera correction on exact saved R5 model. Actual preview only."""
import bpy,hashlib
from pathlib import Path
from mathutils import Vector
H=Path(__file__).resolve().parent
p=H/'Floorfall_A01_Kestrel_Mini_Alley_R5.blend'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='ad8082722938aff83062070536126c0066828a5bd545865149bbd9f4da575229'
bpy.ops.wm.open_mainfile(filepath=str(p));s=bpy.context.scene
loc=Vector((10.05,-6.50,1.72));target=Vector((11.30,13.4,2.48));lens=25
# Ray intersects original frontage at x=10.26, strictly between branch bounds x=8.88667..13.04333.
t=(-3.16-loc.y)/(target.y-loc.y);cross=loc.lerp(target,t)
assert 9.15<cross.x<12.79
d=bpy.data.cameras.new('R5 runtime CLEAR branch camera');d.lens=lens;d.clip_end=200
o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(target-loc).to_track_quat('-Z','Y').to_euler();s.camera=o
s.render.resolution_x=960;s.render.resolution_y=720;s.cycles.samples=12;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.filepath=str(H/'R5_clear_branch_eye.png')
print('ACTUAL R5 CLEAR BRANCH CAMERA',tuple(loc),tuple(target),lens,'frontage intersection',tuple(cross),flush=True)
bpy.ops.render.render(write_still=True)
