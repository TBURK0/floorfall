# Render exact approved native only; no asset or native mutation on disk.
import bpy as b,hashlib,json,shutil,sys
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
assert '--render-r6' in sys.argv
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
qa=D/'QA_INDEPENDENT.json';native=D/'meridian_master.blend'
assert sha(qa)=='7cffd3d70c8b29c457ce22195e546026c710df1bc463226b756e835f68df6b01'
assert sha(native)=='86e8a1c2515f070caaed8a3fb94d4b82310323fba028e5cc0847b9c71a3b3d0a'
r=json.loads(qa.read_text());assert r['pass']
assert sha(D/'meridian_shell.fbx')==r['mesh']['shell']['sha256'] and sha(D/'meridian_interior.fbx')==r['mesh']['interior']['sha256']
for row in json.loads((D/'BOUND_TEXTURES.json').read_text())['map_references']:assert sha(D/row['file'])==row['sha256']
assert shutil.disk_usage('C:/').free>10*2**30
b.ops.wm.open_mainfile(filepath=str(native),load_ui=False);s=b.context.scene;co=s.camera;cam=co.data;H=3.42
s.render.engine='BLENDER_EEVEE';s.render.threads_mode='FIXED';s.render.threads=2
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
views=[('street',(-14.6,-18.5,1.65),(3.3,-10.8,4.2),24),('wide',(0,-23.4,15.7),(0,-.78,5.4),15),('close',(-8.8,-16.4,1.65),(-4.8,-10.8,3.7),26),('lightwell',(-2.0,-4.4,1.65),(1.2,4.6,4.3),21),('protected_gallery',(3.8,1.48,H+1.62),(3.8,-5.1,H+1.12),20),('stairs',(8.55,-6.0,1.65),(8.55,-.7,2.4),23),('kitchen',(-7.3,-2.3,1.58),(-11.3,-1.9,.95),24),('dwelling',(-6.55,3.6,H+1.58),(-9.7,5.1,H+.77),22),('roof',(15,-16,16),(0,0,10.8),26)]
lo=[min(v['world_bounds'][0][i] for v in r['mesh'].values()) for i in range(3)];hi=[max(v['world_bounds'][1][i] for v in r['mesh'].values()) for i in range(3)]
corners=[Vector((x,y,z)) for x in (lo[0],hi[0]) for y in (lo[1],hi[1]) for z in (lo[2],hi[2])]
for n,p,t,f in views:
 assert shutil.disk_usage('C:/').free>10*2**30
 co.location=p;co.rotation_euler=(Vector(t)-co.location).to_track_quat('-Z','Y').to_euler();cam.lens=f
 if n=='wide':
  for _ in range(12):
   b.context.view_layer.update();proj=[world_to_camera_view(s,co,c) for c in corners]
   if all(.04<c.x<.96 and .04<c.y<.96 and c.z>0 for c in proj):break
   cam.lens*=.91
  else:raise RuntimeError('Cannot frame actual complete native bounds')
  print('ACTUAL MODEL WIDE FRUSTUM',cam.lens,[(round(c.x,4),round(c.y,4)) for c in proj],flush=True)
 out=D/('preview_r6_'+n+'.png');assert not out.exists();s.render.filepath=str(out);b.ops.render.render(write_still=True);assert out.exists()
 print('R6 FINAL',n,sha(out),out.stat().st_size,flush=True)
assert sha(native)=='86e8a1c2515f070caaed8a3fb94d4b82310323fba028e5cc0847b9c71a3b3d0a'
