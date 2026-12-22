"""Exact passing original Spindle Court R2 native review only; no scene export/save."""
from pathlib import Path
import hashlib,json,shutil,bpy
from mathutils import Vector
D=Path(__file__).resolve().parent
pins={'spindle_squat_shell.fbx':'73F6891A5820801B2788339ADCC96731B51918D113D78D8A33B2D179EE2DA1F9','spindle_squat_interior.fbx':'BC59D6516CF610D8C9F6A85AB6645D7ABC3E011C664E81160825E109C078BB5A','spindle_squat_master.blend':'B2C58615443B95B656D95FC41C3EBA6B0DE0AFDC67D2DBE51A06BA946E2411A3','QA_INDEPENDENT.json':'81FA439B731B4FD36B7F7DC2A3246FD40BB3ACE8788600BA5D67A815012790AB','BOUND_TEXTURES.json':'3153C59BDC3EDEC0A0634351CEB387C31C2EFF560DD291753C67333EA55EBF3F'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
for n,h in pins.items():assert sha(D/n)==h,n
assert json.loads((D/'QA_INDEPENDENT.json').read_text(encoding='utf8'))['pass']
assert shutil.disk_usage('C:/').free>=8*2**30+150*2**20
rows=json.loads((D/'BOUND_TEXTURES.json').read_text(encoding='utf8'))['map_references']
tex={r['file']:r['sha256'].upper() for r in rows}
for n,h in tex.items():assert sha(D/n)==h,n
bpy.ops.wm.open_mainfile(filepath=str(D/'spindle_squat_master.blend'))
s=bpy.context.scene;s.render.engine='BLENDER_EEVEE';s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
bound=set()
for ob in s.objects:
 if ob.type!='MESH':continue
 for sl in ob.material_slots:
  if not sl.material or not sl.material.node_tree:continue
  for nd in sl.material.node_tree.nodes:
   if nd.type!='TEX_IMAGE' or not nd.image or nd.image.source!='FILE':continue
   im=nd.image;path=Path(bpy.path.abspath(im.filepath));assert path.resolve().parent==D.resolve() and path.name in tex and path.is_file(),str(path)
   assert list(im.size)==[2048,2048],(im.name,list(im.size));bound.add(path.name)
print('Native exact bound 2K independent files',len(bound),flush=True)
fog=bpy.data.objects.get('Exterior limited aerial perspective medium');cam=s.camera;assert fog and cam
H=3.42;xc=2.39
views=[('street',(-10.50,-11.78,1.68),(4.5,-5.85,2.32),27,False),
 ('wide',(-.45,-14.25,9.10),(0,-.15,3.30),17.2,False),
 ('close',(-4.9,-9.14,1.73),(-1.68,-5.77,2.38),29,False),
 ('threshold',(-.86,-6.05,1.64),(.95,-.46,1.08),20,True),
 ('kitchen',(-.85,-.70,1.58),(-2.93,1.08,.58),26,True),
 ('stock',(.12,3.80,1.61),(2.62,4.90,.62),26,True),
 ('workstation',(-.12,3.78,1.62),(-2.38,4.73,.92),27,True),
 ('repair_bench',(-.94,-4.61,1.56),(-3.06,-3.90,.85),28,True),
 ('bunk',(.07,3.85,H+1.56),(-2.18,4.62,H+.55),26,True),
 ('stairs',(xc,2.58,H+1.56),(xc,-2.3,1.17),25,True)]
for n,p,t,lens,inside in views:
 fp=D/('preview_r2_'+n+'.png');assert not fp.exists()
 fog.hide_render=inside;cam.location=p;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 s.render.filepath=str(fp);bpy.ops.render.render(write_still=True);print('SPINDLE EXACT FINAL SAVED',fp.name,flush=True)
for n,h in pins.items():assert sha(D/n)==h,n
print('Exact Spindle native 1920 views complete and pins unchanged',flush=True)
