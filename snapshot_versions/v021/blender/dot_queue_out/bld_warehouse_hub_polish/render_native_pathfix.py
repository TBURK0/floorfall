import bpy,json,hashlib
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
M=json.loads((D/'manifest_native_pathfix.json').read_text());Q=json.loads((D/'QA_INDEPENDENT_NATIVE_PATHFIX.json').read_text());assert Q['state']=='PASS' and not Q['failures']
for role in ('shell','interior'):assert sha(D/('ironleaf_polish_'+role+'.fbx'))==Q[role+'_sha256']
assert sha(D/'ironleaf_polish_master_native_pathfix.blend')==Q['native_sha256']
bpy.ops.wm.open_mainfile(filepath=str(D/'ironleaf_polish_master_native_pathfix.blend'));S=bpy.context.scene
for o in S.objects:
 if o.hide_render and o.hide_viewport:o.hide_render=False;o.hide_viewport=False
for x in M['maps']:assert sha(D/x['file'])==x['sha256']
S.render.engine='BLENDER_EEVEE';S.eevee.taa_render_samples=48;S.render.threads_mode='FIXED';S.render.threads=2;S.render.resolution_x=1920;S.render.resolution_y=1080;S.render.resolution_percentage=100
cam=S.camera;assert cam
for n,p,t,l in [('dock_approach',(-14.8,-26.2,1.68),(-6.7,-17.2,3.4),24),('dock_right',(25.9,-25.6,1.68),(18.8,-17.0,4.0),25),('shutter_close',(-11.8,-21.7,2.7),(-12.7,-17.40,5.35),32),('wide_roof',(42,-30,25),(1,-1,5.0),24),('storage_aisle',(5.6,5.1,1.67),(10.72,10.65,2.2),24),('east_stair',(20.02,-13.10,1.66),(19.89,-3.84,3.93),22),('dispatch_office',(-22.8,1.0,5.51),(-25.3,.85,4.88),24),('basement_service',(5.11,-7.35,-2.13),(12.5,-12.6,-2.66),23)]:
 cam.location=p;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=l;path=D/f'preview_pathfix_{n}.png';assert not path.exists();S.render.filepath=str(path);bpy.ops.render.render(write_still=True);print('SAVED',path,flush=True)
