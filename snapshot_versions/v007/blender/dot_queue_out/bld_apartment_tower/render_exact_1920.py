
import bpy as b,json,hashlib
from pathlib import Path
from mathutils import Vector
p=Path(__file__).resolve().parent
native=p/'apartment_tower_master.blend'
assert hashlib.sha256(native.read_bytes()).hexdigest()=='36423618f8580d34031fda5f571e47720d49150eb962a48ce577c91ea7cc4900'
assert Path(b.data.filepath).resolve()==native.resolve()
for fn,sha in [('apartment_tower_shell.fbx','cfbada19746cea573594aaa2801559a83afd00ba3957a66b59d7eed4fdd8e5f6'),('apartment_tower_interior.fbx','e6bd997331df2b9968957b76a31506e1e6b55b5e28d622b8670816c826270821'),('QA_INDEPENDENT.json','ea128474d25310ba0a6ee54f34c97469036dc7c7a08d96657f1a1f86141c934d')]:
 assert hashlib.sha256((p/fn).read_bytes()).hexdigest()==sha
m=json.loads((p/'manifest.json').read_text());s=b.context.scene
context=list(b.data.collections['REVIEW_CONTEXT_NOT_EXPORTED'].objects)
s.world=b.data.worlds.new('Outdoor overcast review');s.world.use_nodes=True;bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.39,.44,.43,1);bg.inputs[1].default_value=.58
def light(n,l,t,e,w,c):
 d=b.data.lights.new(n,'AREA');d.energy=e;d.size=w;d.color=c;o=b.data.objects.new(n,d);s.collection.objects.link(o);o.location=l;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
light('Overcast exterior daylight',(-11,-28,33),(0,-13,10),17000,15,(.83,.95,1))
for a in m['lights']:
 x,y,z=a['position_m'];light(a['name'],(x,y,z-.06),a['aim_m'],230,.42,(1,.88,.60))
# An isolated wide visual presentation datum only, below building floor. No modifications to export roles.
mesh=b.data.meshes.new('review display pad');mesh.from_pydata([(-36,-43,-.245),(36,-43,-.245),(36,30,-.245),(-36,30,-.245)],[],[(0,1,2,3)]);mesh.update()
pad=b.data.objects.new('REVIEW isolation base',mesh);s.collection.objects.link(pad)
mesh.materials.append(b.data.materials['Cement stained poured panels']);uv=mesh.uv_layers.new(name='MetricUV')
for poly in mesh.polygons:
 for k in poly.loop_indices:
  v=mesh.vertices[mesh.loops[k].vertex_index].co;uv.data[k].uv=(v.x/3,v.y/3)
b.ops.object.camera_add();cam=b.context.object;s.camera=cam;cam.data.clip_end=180
s.render.engine='BLENDER_EEVEE';s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.view_settings.exposure=.45
views=[
('street_eye',(-1.72,-36.5,1.68),(.65,-14.9,6.2),25,False),
('wide_full',(29,-43,14),(0,-1.4,12),31,True),
('roof_isolated',(14,-19,34),(0,.3,20.6),30,True),
('facade_detail',(2.7,-22,2.1),(-2.9,-15.7,4.15),37,False),
('hall',(-.55,-14.8,1.63),(1.7,-12.3,1.46),26,False),
('flat',(-2.78,-5.08,1.67),(-7.19,-7.39,1.05),24,False),
('flat_kitchen',(-2.35,-4.0,1.66),(-7.15,-1.8,.85),29,False),
('stairs',(2.07,-12.81,1.67),(3.82,-8.0,2.22),25,False)]
for n,l,t,f,isolated in views:
 out=p/('preview_r3_exact_'+n+'.png')
 if out.exists():continue
 for o in context:o.hide_render=isolated
 pad.hide_render=not isolated
 cam.location=l;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=f;s.render.filepath=str(out)
 b.ops.render.render(write_still=True)
assert hashlib.sha256(native.read_bytes()).hexdigest()=='36423618f8580d34031fda5f571e47720d49150eb962a48ce577c91ea7cc4900'
print('Exact pinned native unchanged; render-only completed')
