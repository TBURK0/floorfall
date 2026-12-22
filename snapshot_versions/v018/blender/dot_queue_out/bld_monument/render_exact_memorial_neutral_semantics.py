"""Exact native review only after independent PASS."""
import bpy,math,json,hashlib
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent;Q=json.loads((D/'QA_INDEPENDENT_NEUTRAL_SEMANTICS.json').read_text());M=json.loads((D/'manifest.json').read_text())
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(D/'QA_INDEPENDENT_NEUTRAL_SEMANTICS.json')=='15e173f4c3ff92dc0ce2e017dbc51b6b492e388a879f7e84225cfec9d03c9550' and sha(D/'QA_INDEPENDENT.json')=='94c8a0c306efbdf6fb6c73cab222b6562e5815e8bb177a94bc7b7c5512c072be'
assert Q['state']=='PASS' and not Q['failures'] and sha(D/'annular_memorial_site.fbx')==Q['fbx_sha256'] and sha(D/'annular_memorial_master.blend')==Q['native_sha256']
bpy.ops.wm.open_mainfile(filepath=str(D/'annular_memorial_master.blend'));S=bpy.context.scene
for o in S.objects:
 if o.hide_render and o.hide_viewport:o.hide_render=False;o.hide_viewport=False
for x in M['maps']:
 p=D/x['file'];assert p.is_file() and sha(p)==x['sha256']
S.render.engine='BLENDER_EEVEE';S.eevee.taa_render_samples=48;S.render.threads_mode='FIXED';S.render.threads=2;S.render.resolution_x=1920;S.render.resolution_y=1080;S.render.resolution_percentage=100
cam=S.camera;assert cam
for n,p,t,l in [('street_eye',(-2.1,-22.8,1.68),(8.5,3.7,6.0),24),('memorial_low',(-2.1,-5.8,1.68),(9.25,3.2,6.2),22),('toppled_figure',(3.3,-9.4,1.68),(8.9,-4.5,1.45),28),('kiosk',(-9.55,8.05,1.68),(-10.1,12.2,1.4),26),('wide_plot',(21,-24.5,14.2),(2,2,4.5),22),('north_return',(-2.1,22.0,1.68),(7,3.2,6),24)]:
 cam.location=p;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=l
 p=D/f'preview_r3_exact_{n}.png';assert not p.exists();S.render.filepath=str(p);bpy.ops.render.render(write_still=True)
 print('SAVED',p,flush=True)
