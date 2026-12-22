"""Render nine final-size exact modular review frames from pinned standalone native file. No save."""
import json,hashlib,sys
from pathlib import Path
p=Path(__file__).resolve().parent
pins={'broken_lens_signal_modular_master.blend':'72528ebf1db6e2abcea34f144230eb1a5897b6f52176a698f47d220e31dd84ad','broken_lens_signal_shell.fbx':'194f3f0dbae45190418a408bd37e0f65d32b42e78c98afda05b3907ebb11ef22','broken_lens_signal_interior.fbx':'f82092731de49de0ef86d732931f7a5037d77fc87e86294a1569e79674fcbc80','manifest.json':'e9669cb8a905c7da7da95d37b85659442c2ce23a2daa938e7bd85ce9412f11cf','QA_INDEPENDENT.json':'0a0147cc556cc26fe4ec6abcf0118bcf7fa2072076be8ee9766a3a01261f8996'}
for n,h in pins.items():assert hashlib.sha256((p/n).read_bytes()).hexdigest()==h,n
m=json.loads((p/'manifest.json').read_text());qa=json.loads((p/'QA_INDEPENDENT.json').read_text());assert qa['grade']=='PASS' and qa['geometry']['total']==495681 and qa['geometry']['max_chunk']==14500 and not qa['failures']
for x in m['sidecars']:assert hashlib.sha256((p/'textures'/x['file']).read_bytes()).hexdigest()==x['sha256'],x['file']
if '--source-check' in sys.argv:
 print('Exact FBX/native/QA/84 sidecar hashes PASS, 9 camera records',len(m['actual_camera_views']))
else:
 assert '--execute-reviewed-final-modular-render' in sys.argv
 import bpy
 from mathutils import Vector
 bpy.ops.wm.open_mainfile(filepath=str(p/'broken_lens_signal_modular_master.blend'));s=bpy.context.scene
 cam=s.camera;assert cam and len(m['actual_camera_views'])==9
 fog=bpy.data.objects['Stage fog volume']
 s.render.engine='BLENDER_EEVEE';s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
 for name,loc,target,f in m['actual_camera_views']:
  fog.hide_render=name in {'entry_threshold','intake_workbay','upper_relay','utility_basement','stair_landing'}
  cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=f
  s.render.filepath=str(p/('preview_r2_'+name+'.png'));bpy.ops.render.render(write_still=True)
 print('Nine exact modular full-size preview frames written, no native save')

