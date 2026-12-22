import bpy,hashlib,json
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
Q=json.loads((P/'QA_INDEPENDENT.json').read_text());assert Q['pass']
assert hashlib.sha256((P/'silt_exchange_storage_yard.fbx').read_bytes()).hexdigest()==Q['fbx_sha256']
assert hashlib.sha256((P/'silt_exchange_storage_yard.blend').read_bytes()).hexdigest()==Q['native_sha256']
bpy.ops.wm.open_mainfile(filepath=str(P/'silt_exchange_review_only.blend'));S=bpy.context.scene;cam=S.camera
S.render.engine='BLENDER_EEVEE';S.eevee.taa_render_samples=24;S.render.threads_mode='FIXED';S.render.threads=2;S.render.resolution_x=1920;S.render.resolution_y=1080;S.render.resolution_percentage=100
for n,p,t,lens in [('street_eye',(.85,-25.4,1.68),(-.7,-8,3.2),23),('yard_lane',(1.05,-17.0,1.68),(-5.8,-1.5,3.3),23),('wide_plot',(-31,-43,31),(0,0,3.0),22),('freight_detail',(-3.1,-9.95,1.68),(-8.6,-9.0,2.05),27),('repair_shed',(-16.8,16.45,1.68),(-17.8,19.2,1.45),24)]:
 out=P/('preview_r2_'+n+'.png');assert not out.exists()
 cam.location=p;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;S.render.filepath=str(out);bpy.ops.render.render(write_still=True);print('ACTUAL',out,flush=True)
