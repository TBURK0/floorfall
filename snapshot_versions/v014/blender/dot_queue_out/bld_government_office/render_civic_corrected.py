import bpy,json,hashlib
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent;Q=json.loads((P/'QA_CORRECTED.json').read_text());assert Q['pass']
for f,k in [('civic_registry_corrected_shell.fbx','shell_sha256'),('civic_registry_corrected_interior.fbx','interior_sha256'),('civic_registry_corrected.blend','native_sha256'),('civic_registry_corrected_review_only.blend','review_native_sha256')]:assert hashlib.sha256((P/f).read_bytes()).hexdigest()==Q[k]
bpy.ops.wm.open_mainfile(filepath=str(P/'civic_registry_corrected_review_only.blend'));sc=bpy.context.scene;cam=sc.camera
sc.render.engine='BLENDER_EEVEE';sc.eevee.taa_render_samples=24;sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.render.resolution_percentage=100
H=3.65;CX=8.65;N=5.0;haze=bpy.data.objects.get('BoundedReviewHaze');assert haze
for n,p,t,lens in [('street_eye',(-10.2,-19.9,1.68),(-.65,-13.95,3.15),25),('wide_plot',(-30,-37,24),(0,-1,7.1),21),('entry_detail',(.55,-15.65,1.68),(-1.7,-10.7,1.57),24),('registry_counter',(-7.1,-7.8,1.68),(-7.3,-4.72,1.55),25),('upper_office',(-4.3,6.1,H+1.68),(-7.6,8.65,H+1.28),24),('archive_basement',(-4.3,-7,-H+1.68),(-8.8,-10.1,-H+1.18),24),('stair_route',(CX,N+.59,H+1.68),(CX,-.10,1.7),24)]:
 haze.hide_render=n in ('registry_counter','upper_office','archive_basement','stair_route')
 for o in sc.objects:
  if o.get('review_opposite'):o.hide_render=(n=='wide_plot')
 f=P/('preview_r2_'+n+'.png');assert not f.exists()
 cam.location=p;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;sc.render.filepath=str(f);bpy.ops.render.render(write_still=True);print('ACTUAL',f,flush=True)
