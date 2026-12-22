import bpy,json,hashlib
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent; P=D.parent/'candidate_ironleaf_dockworks_r3_rgb16_source'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(P/'QA_INDEPENDENT.json')=='3ce133561f19265f276db2824e9decf99032a43d368395979846db745a249a59'
M=json.loads((P/'manifest.json').read_text());Q=json.loads((P/'QA_INDEPENDENT.json').read_text())
assert Q['state']=='PASS' and not Q['failures'] and sha(P/'ironleaf_polish_master.blend')==Q['native_sha256']=='638b20e4e5b2a353f103f57588cb99fc424c28819257bd41ff8e7fe5e6d08249'
assert sha(P/'preview_polish_basement_service.png')=='370f5d75fdeac70eded099e5a0fd59a8f3c5d285db9e2545269ab04adf626042'
for role in ('shell','interior'):assert sha(P/('ironleaf_polish_'+role+'.fbx'))==Q[role+'_sha256']
for x in M['maps']:assert sha(P/x['file'])==x['sha256']
bpy.ops.wm.open_mainfile(filepath=str(P/'ironleaf_polish_master.blend'),load_ui=False);S=bpy.context.scene
for o in S.objects:
 if o.hide_render and o.hide_viewport:o.hide_render=False;o.hide_viewport=False
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=8;S.cycles.use_denoising=True;S.render.threads_mode='FIXED';S.render.threads=2;S.render.resolution_x=640;S.render.resolution_y=360;S.render.resolution_percentage=100
cam=S.camera;assert cam;cam.location=(5.11,-7.35,-2.13);cam.rotation_euler=(Vector((12.5,-12.6,-2.66))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=23
assert sha(D.parent/'candidate_ironleaf_dockworks_r3_rgb16_basement_probe'/'preview_polish_basement_service_fresh.png')=='62e2d1cbce2c7945422e9709057612a29b490a367a47ee81cb9e693d6409995c'
out=D/'diagnostic_basement_cpu_640.png';assert not out.exists();S.render.filepath=str(out);bpy.ops.render.render(write_still=True)
assert out.is_file();print('SAVED_FRESH_BASEMENT',sha(out),flush=True)
