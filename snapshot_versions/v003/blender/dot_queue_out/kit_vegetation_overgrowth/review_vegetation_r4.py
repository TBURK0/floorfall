import bpy, shutil, json, hashlib
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent;O=D/'review_outputs';assert not O.exists()
p=D/'build_vegetation_r4.py';exec(compile(p.read_text(encoding='utf-8'),str(p),'exec'),{'__file__':str(p)})
s=bpy.context.scene;s.unit_settings.system='METRIC'
O.mkdir();(O/'textures').mkdir();maps={}
for im in bpy.data.images:
 if im.source!='FILE':continue
 p=Path(bpy.path.abspath(im.filepath));assert tuple(im.size)==(2048,2048),(p,im.size)
 q=O/'textures'/p.name;shutil.copy2(p,q);im.filepath=str(q);maps[p.name]=hashlib.sha256(q.read_bytes()).hexdigest()
anchors={o.name:{'xyz_m':list(o.location),'parts':len(o.children),'role':o['module_role']} for o in s.objects if 'module_role' in o}
assert len(anchors)==4 and all(v['parts']>0 for v in anchors.values()),anchors
tris=sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in s.objects if o.type=='MESH')
bpy.ops.wm.save_as_mainfile(filepath=str(O/'vegetation_r4.blend'),compress=True)
bpy.ops.export_scene.fbx(filepath=str(O/'vegetation_r4.fbx'),axis_forward='-Y',axis_up='Z',path_mode='RELATIVE',object_types={'MESH','EMPTY'},bake_anim=False)
(O/'manifest.json').write_text(json.dumps({'id':'kit_vegetation_overgrowth','metric_anchors':anchors,'triangles_base':tris,'2k_textures':maps,'atlas_opacity':'Non-color atlas opacity; runtime not tested'},indent=2))
def base(n,pos,size,col):
 bpy.ops.mesh.primitive_cube_add(location=pos);o=bpy.context.object;o.name=n;o.dimensions=size
 m=bpy.data.materials.new(n);m.diffuse_color=(*col,1);m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*col,1);o.data.materials.append(m)
base('Review backdrop only',(.3,.55,1.72),(2.64,.47,3.46),(.098,.109,.088))
base('Review floor only',(2.55,0,-.095),(12,5,.19),(.10,.107,.086))
base('Review overhead anchor only',(5.48,.24,2.20),(1.35,.4,.084),(.11,.12,.104))
s.world=bpy.data.worlds.new('Cloudy alley');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.22
def area(n,p,t,w,size,c):
 d=bpy.data.lights.new(n,'AREA');d.energy=w;d.size=size;d.color=c;o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
area('Alley cloudy key',(1,-3,5),(1,0,1),430,6,(.9,.96,.91));area('Soft bounce',(6,-1.5,3),(3,0,1),190,4,(.77,.87,.80))
s.render.engine='CYCLES';s.cycles.samples=18;s.cycles.use_denoising=True;s.render.resolution_x=1060;s.render.resolution_y=720;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.view_settings.view_transform='AgX'
cam=bpy.data.objects.new('Review camera',bpy.data.cameras.new('Review camera'));s.collection.objects.link(cam);s.camera=cam
for n,p,t,lens in [('module_group',(3.7,-8,3.18),(2.45,0,1.24),40),('seep_and_roots',(1.9,-4.05,2.18),(1.26,0,1.14),40)]:
 cam.location=p;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 s.render.filepath=str(O/f'preview_{n}.png');bpy.ops.render.render(write_still=True)
print('Vegetation source output:',tris,'triangles',len(maps),'2K images',anchors)

