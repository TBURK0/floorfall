
import bpy as b,json,hashlib
from pathlib import Path
from mathutils import Vector
p=Path(__file__).resolve().parent
pins={'retail_block_shell.fbx':'f8eb0f406084aa99612ce5ccaae4e32051b46e1b46f77b190c703458b6132b4e','retail_block_interior.fbx':'e4e89db31042c35a957ff034fc489618ebd90a8186c58b0e81d9deace68f0912','retail_block_master.blend':'eeab76eaee970146e2633a72595f6273e8b264d97f6b5e04776e5454a4e826c4','QA_INDEPENDENT.json':'3d0bfb70442ac51ccf823a4349e1d2102690637412210ee156601ad9506029db'}
native=p/'retail_block_master.blend'
assert Path(b.data.filepath).resolve()==native.resolve()
for n,d in pins.items():assert hashlib.sha256((p/n).read_bytes()).hexdigest()==d
m=json.loads((p/'manifest.json').read_text());s=b.context.scene
context=list(b.data.collections['REVIEW_CONTEXT_NOT_EXPORTED'].objects)
s.world=b.data.worlds.new('Overcast alley air');s.world.use_nodes=True;bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.31,.38,.38,1);bg.inputs[1].default_value=.51
def light(n,l,t,e,w,c):
 d=b.data.lights.new(n,'AREA');d.energy=e;d.size=w;d.color=c;o=b.data.objects.new(n,d);s.collection.objects.link(o);o.location=l;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
light('Sky-directed exterior overcast daylight',(-5,-13,23),(0,-8,5),12800,9,(.83,.95,1))
for a in m['lights']:
 x,y,z=a['position_m'];light(a['name'],(x,y,z-.09),a['aim_m'],260,.42,(1,.88,.60))
me=b.data.meshes.new('Isolated review base');me.from_pydata([(-24,-12,-.245),(24,-12,-.245),(24,12,-.245),(-24,12,-.245)],[],[(0,1,2,3)]);me.update()
pad=b.data.objects.new('REVIEW isolation ground only',me);s.collection.objects.link(pad);me.materials.append(b.data.materials['Cement stained poured panels']);uv=me.uv_layers.new()
for ff in me.polygons:
 for k in ff.loop_indices:
  v=me.vertices[me.loops[k].vertex_index].co;uv.data[k].uv=(v.x/3,v.y/3)
b.ops.object.camera_add();cam=b.context.object;s.camera=cam
s.render.engine='BLENDER_EEVEE';s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.view_settings.exposure=.06
views=[
('street_eye',(-24,-15.65,1.68),(-2.9,-10.3,5.15),29,False),
('wide_complete',(29,-38,17),(0,-.4,5.8),27,True),
('shop_threshold',(-13.4,-11.3,1.67),(-13.82,-2.6,1.29),27,False),
('checkout',(-13.4,-4.95,1.65),(-15.47,-.25,1.1),26,False),
('stock_west_row',(-5.2,5.03,1.66),(-6.98,7.18,1.06),25,False),
('stock_east_row',(-5.2,5.21,1.66),(-3.15,7.75,1.10),26,False),
('stairs',(13.15,-6.35,1.65),(14.47,-2.7,2.1),27,False),
('upper_crosshall',(-10.3,-6.35,8.86),(9,-6.30,8.35),28,False),
('roof',(19,-11,18),(0,2,8.5),28,True)]
for n,l,t,f,iso in views:
 path=p/('preview_r2_exact_'+n+'.png')
 if path.exists():continue
 for o in context:o.hide_render=iso
 pad.hide_render=not iso
 cam.location=l;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=f;s.render.filepath=str(path);b.ops.render.render(write_still=True)
for n,d in pins.items():assert hashlib.sha256((p/n).read_bytes()).hexdigest()==d
print('Retail exact master, FBXs and QA unchanged; all review-only images completed')
