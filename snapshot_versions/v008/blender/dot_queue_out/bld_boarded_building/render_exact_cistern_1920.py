"""Render-only pinned review scene; no authored asset transformation or FBX write."""
import bpy,hashlib,json
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
pins={'cistern_court_shell.fbx':'dd5aa4f85c29701036cc7fb84f82843a65345ad8cf3ff591a01831cee1f37b6c','cistern_court_interior.fbx':'08c029a7701b2e58805a235056bf4bcc7718222c990a683e63c9bc45f0d07aa1','cistern_court.blend':'c75010016460b01e5af7b6c17b7d6a145d4a55416a2199f940dbf21836f4f80c','cistern_court_review_scene.blend':'75b022f2a9045ff0c4ace484886e5d03ac35702b89435569a212f5472c274b1f','QA_INDEPENDENT.json':'d6bca03d559b67961f2a454502763bb17a506074f17531f9db0e623c79f1cb7a'}
for name,sha in pins.items():assert hashlib.sha256((P/name).read_bytes()).hexdigest()==sha,name
assert json.loads((P/'QA_INDEPENDENT.json').read_text())['grade']=='PASS'
assert Path(bpy.data.filepath).resolve()==(P/'cistern_court_review_scene.blend').resolve()
sc=bpy.context.scene;cam=sc.camera;assert cam and cam.name.startswith('ReviewCamera')
sc.render.engine='BLENDER_EEVEE';sc.eevee.taa_render_samples=48
sc.render.threads_mode='FIXED';sc.render.threads=2
sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.render.resolution_percentage=100
# Wide and aerial isolate only the constructed review opposite, and the review-only crossing
# wires which would otherwise appear unsupported when their preview hosts are hidden.
review_occluders=[o for o in sc.objects if o.get('review_opposite') or o.name.startswith('StreetCableSpan') or o.name.startswith('CableHostPlate')]
for n,p,t,lens in [
 ('street_eye',(-10.5,-12.89,1.68),(1.8,-8.7,3.33),21),
 ('wide_complete',(0,-29.5,14.0),(0,-2.8,6.10),23),
 ('entry_through',(.08,-9.85,1.66),(.13,-4.7,1.73),24),
 ('furnished_room_front',(-2.30,-6.96,1.66),(-3.65,-5.55,.79),24),
 ('interior_return',(.53,-5.7,1.66),(2.96,-2.25,1.82),23),
 ('stair_route',(2.94,-4.38,1.67),(2.94,-.30,2.61),24),
 ('roof_plant_aerial',(0,-17.5,18.5),(0,-1.25,10.2),27)
]:
 for o in review_occluders:o.hide_render=n in ('wide_complete','roof_plant_aerial')
 f=P/f'preview_r2_{n}.png';assert not f.exists()
 cam.location=p;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;sc.render.filepath=str(f);bpy.ops.render.render(write_still=True);print('ACTUAL EXACT VIEW',f,flush=True)

