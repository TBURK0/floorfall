"""Produce R2 only; preview context excluded from native and FBX."""
import bpy,shutil,json,hashlib,sys
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent; O=D/'review_outputs'
assert not O.exists()
sys.path.insert(0,str(D))
S=D/'build_sign_kit.py';exec(compile(S.read_text(encoding='utf-8'),str(S),'exec'),{'__file__':str(S)})
scene=bpy.context.scene; O.mkdir(); (O/'textures').mkdir()
record={}
for im in bpy.data.images:
 if im.source!='FILE':continue
 p=Path(bpy.path.abspath(im.filepath)); assert p.is_file() and tuple(im.size)==(2048,2048)
 out=O/'textures'/p.name;shutil.copy2(p,out);im.filepath=str(out)
 record[p.name]=hashlib.sha256(p.read_bytes()).hexdigest()
assert len(record)==9,record
scene.unit_settings.system='METRIC'
dg=bpy.context.evaluated_depsgraph_get(); tris=0
for o in scene.objects:
 if o.type=='MESH':
  e=o.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles();tris+=len(m.loop_triangles);e.to_mesh_clear()
# Logical fixture-level sockets on the visible fixture surface. Keep individual emissive strokes.
markers=[]
for n,xyz,parts in [
 ('Blade_PaleYellow_Fixture_Marker',(-.98,-.108,1.82),'Blade_PaleYellow_'),
 ('Lantern_PaleYellow_Fixture_Marker',(3.30,0,2.25),'Lantern_PaleYellow_')]:
 o=bpy.data.objects.new(n,None);scene.collection.objects.link(o);o.empty_display_type='PLAIN_AXES';o.empty_display_size=.075;o.location=xyz
 o['fixture_light_marker']=True; o['practical_color']='pale yellow'
 emitters=sorted(x.name for x in scene.objects if x.name.startswith(parts) and x.get('practical_emitter'))
 assert emitters,parts
 markers.append({'name':n,'xyz_m':list(xyz),'color':'pale yellow','mesh_emitters':emitters})
assert len(markers)==2
from draw_glyph_atlas import generate
atlas=generate(O/'textures')
bpy.ops.wm.save_as_mainfile(filepath=str(O/'sign_kit_r3.blend'),compress=True)
bpy.ops.export_scene.fbx(filepath=str(O/'sign_kit_r3.fbx'),use_selection=False,object_types={'MESH','EMPTY'},path_mode='RELATIVE',axis_forward='-Y',axis_up='Z',bake_anim=False)
(O/'manifest.json').write_text(json.dumps({'job_id':'kit_blade_signs_billboards_glyphs','unit':'meter','z_up':True,'evaluated_triangles':tris,'pbr_file_hashes':record,'physical_emitter_markers':markers,'glyph_atlas':atlas,'inventory':['Blade_FullyDark','Blade_PaleYellow','Sign_Billboard_Dead','Lantern_FullyDark','Lantern_PaleYellow','Lantern_FullyDarkDamaged','Glyph_AtlasSampler'],'preview_rig_not_exported':True},indent=2))
def clay(n,at,size,col):
 bpy.ops.mesh.primitive_cube_add(location=at); o=bpy.context.object;o.name=n;o.dimensions=size
 m=bpy.data.materials.new(n);m.diffuse_color=(*col,1);m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*col,1);o.data.materials.append(m)
clay('Review-only wall',(0,.57,1.8),(11,.38,4.6),(.074,.084,.071))
clay('Review-only overhead laneway anchors',(3.3,-.02,3.28),(1.91,.27,.30),(.112,.118,.106))
clay('Review-only walk',(0,-1.4,-.25),(11,5,.38),(.074,.082,.067))
scene.world=bpy.data.worlds.new('Review ambience');scene.world.use_nodes=True
scene.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.24
def area(n,p,t,power,size,col):
 u=bpy.data.lights.new(n,'AREA');u.energy=power;u.size=size;u.color=col
 o=bpy.data.objects.new(n,u);scene.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
area('Cool key',(-3,-4,5),(-.2,0,1.48),500,6,(.86,.94,.89))
area('Side service bounce',(4.3,-1.5,4),(2,0,1.8),190,4,(.78,.90,.81))
scene.render.engine='CYCLES';scene.cycles.samples=20;scene.cycles.use_denoising=True
scene.render.resolution_x=1000;scene.render.resolution_y=680;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX'
cam=bpy.data.objects.new('Review',bpy.data.cameras.new('Review'));scene.collection.objects.link(cam);scene.camera=cam
for n,at,target,lens in [('alley',(1.32,-8.1,2.9),(.77,-.04,1.83),37),('mounts_and_glyphs',(-3.5,-3.4,2.17),(-1.49,.075,1.82),44)]:
 cam.location=at;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 scene.render.filepath=str(O/f'preview_{n}.png');bpy.ops.render.render(write_still=True)
print('Sign kit review:',tris,'triangles',len(record),'2K maps',len(markers),'fixture markers')

