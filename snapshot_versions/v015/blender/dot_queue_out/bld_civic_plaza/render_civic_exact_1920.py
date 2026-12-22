import bpy,hashlib,json
from pathlib import Path
from mathutils import Vector
p=Path(__file__).resolve().parent
native=p/'civic_plaza_master.blend'
assert Path(bpy.data.filepath).resolve()==native.resolve()
pins={'civic_plaza.fbx': '460605e8fe59e691482059200a33132e92fcbd74a799a09c719970ad374b9144', 'civic_plaza_master.blend': '1e7b4045f9df3fd0df5de0733efe43e5507db5e3829aa5d2b3ec8b003b574a15', 'QA_INDEPENDENT.json': 'e42d291278b2d8dd11f7b86499da592ca3d59c1832bef7df2274fbf0d2671fe4', 'manifest.json': '741d815bb0927c375f283c710c9d0a285fff817b57b3a1f6be04b2bf1450511e'}
for n,d in pins.items():assert hashlib.sha256((p/n).read_bytes()).hexdigest()==d
m=json.loads((p/'manifest.json').read_text());qa=json.loads((p/'QA_INDEPENDENT.json').read_text())
assert qa['grade']=='PASS'
s=bpy.context.scene;groups={'stage':list(bpy.data.collections['REVIEW_CONTEXT_NOT_EXPORTED'].objects)}
lights=m['lights']
s.world=bpy.data.worlds.new('Overcast urban air');s.world.use_nodes=True;bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.28,.35,.35,1);bg.inputs[1].default_value=.52
def light(n,l,t,e,w,c):
 d=bpy.data.lights.new(n,'AREA');d.energy=e;d.size=w;d.color=c;o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=l;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
light('Sky-directed exterior overcast daylight',(-9,-21,29),(0,6,3),14200,13,(.83,.95,1))
for a in lights:
 x,y,z=a['position_m'];light(a['name'],(x,y,z-.09),a['aim_m'],270,.42,(1,.88,.60))
bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam;s.render.engine='BLENDER_EEVEE';s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.view_settings.exposure=.04
if hasattr(s,'eevee') and hasattr(s.eevee,'use_raytracing'):s.eevee.use_raytracing=True
views=[('street_eye',(-5.0,-20.0,1.68),(4.0,2.1,4.6),30,False),('wide_complete',(39,-48,33),(0,0,5.2),31,True),('transfer_underpass',(0,-4.4,1.68),(0,18.2,2.8),28,False),('water_exchange',(-14.5,-16.7,1.65),(-13.8,-12.1,1.16),28,False),('salvage_exchange',(13.8,-16.6,1.65),(13.0,-12.0,1.18),28,False),('stair_link',(-16.5,-4.95,1.65),(-16.5,2.1,3.1),27,False),('upper_transfer',(-17.0,6.25,5.86),(14.0,6.2,5.5),28,False),('reclaimed_basin',(4.9,12.3,1.67),(14.9,16.0,.10),28,False),('rear_exit',(0,20.4,1.68),(0,-8,3.1),27,False)]
for n,l,t,f,iso in views:
 for o in groups['stage']:o.hide_render=iso
 cam.location=l;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=f;s.render.filepath=str(p/('preview_r2_exact_'+n+'.png'));bpy.ops.render.render(write_still=True)

for n,d in pins.items():assert hashlib.sha256((p/n).read_bytes()).hexdigest()==d
print('Exact civic master, FBX and QA hashes unchanged by all review renders')
