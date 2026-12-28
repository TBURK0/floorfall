"""Actual donor subset technical gallery, selected mesh primitives and original materials.
Only measured forward plaster fields rebound to verified CC0 rough bare-cast wall; original return plaster desaturated; trim/object/glass untouched.
"""
import bpy,math,json,hashlib
from pathlib import Path
from mathutils import Vector,Matrix
H=Path(__file__).resolve().parent;ROOT=H.parents[2]
rec=json.loads((H/'subset_receipt.json').read_text())
assert hashlib.sha256((H/'selected_modules.gltf').read_bytes()).hexdigest()==rec['selection_wrapper_sha256']
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(H/'selected_modules.gltf'));bpy.context.view_layer.update()
objs={o.name:o for o in bpy.data.objects if o not in before and o.type=='MESH'}
assert set(objs)==set(rec['selected_names']),(set(objs),rec['selected_names'])
donors=bpy.data.collections.new('SELECTED EXACT CC0 MODULES');S.collection.children.link(donors)
stage=bpy.data.collections.new('REVIEW ONLY | donor gallery');S.collection.children.link(stage)
for o in objs.values():
 for c in list(o.users_collection):c.objects.unlink(o)
 donors.objects.link(o)
 o['source_asset']='Poly Haven modular_urban_apartments_facade 2K (CC0)'
 o['source_name']=o.name
 o['source_base_matrix_identical_catalog_reset']=[float(v) for row in o.matrix_world for v in row]
 o['source_uv_layer_count']=len(o.data.uv_layers)
# Exact neutral rough wall maps already restored in locally verified project. Source normal restrained, no invented AO.
RAW=ROOT/'r16e_material_restore/rough_concrete_subset/verified_subset'
rr=json.loads((RAW/'VERIFIED_ROUGH_CONCRETE_SUBSET_RECEIPT.json').read_text())
assert rr['state']=='EXACT_CC0_ROUGH_CONCRETE_WALL_SOURCE_RESTORED_NOT_ART'
images={}
for role,q in rr['roles'].items():
 p=RAW/q['file'];assert hashlib.sha256(p.read_bytes()).hexdigest()==q['sha256']
 im=bpy.data.images.load(str(p),check_existing=True);assert tuple(im.size)==(2048,2048)
 im.colorspace_settings.name='sRGB' if role=='diff' else 'Non-Color';im.pack();images[role]=im
neutral=bpy.data.materials.new('DONOR neutral ash cement rebind | CC0 rough_concrete');neutral.diffuse_color=(.27,.29,.27,1);neutral.use_nodes=True
n=neutral.node_tree.nodes;l=neutral.node_tree.links;bs=n.get('Principled BSDF')
uv=n.new('ShaderNodeUVMap');uv.uv_map='Neutral metric cement 1.2m'
tx={}
for role,im in images.items():
 t=n.new('ShaderNodeTexImage');t.image=im;t.extension='REPEAT';l.new(uv.outputs['UV'],t.inputs['Vector']);tx[role]=t
mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1.0;mix.inputs[2].default_value=(.55,.58,.62,1);l.new(tx['diff'].outputs['Color'],mix.inputs[1]);l.new(mix.outputs[0],bs.inputs['Base Color'])
nm=n.new('ShaderNodeNormalMap');nm.space='TANGENT';nm.uv_map=uv.uv_map;nm.inputs['Strength'].default_value=.18;l.new(tx['nor_gl'].outputs['Color'],nm.inputs['Color']);l.new(nm.outputs['Normal'],bs.inputs['Normal']);l.new(tx['rough'].outputs['Color'],bs.inputs['Roughness'])
# Original source UV atlas layer and custom normals preserved; new physical projection UV only for neutral-rebound plaster/trim roles.
rebind=[]
# Retain exact source trim/object/glass atlases. Original plaster returns/desaturated reveal maps stay.
orig_plaster=next(m for m in bpy.data.materials if m.name=='modular_urban_apartments_facade_plaster')
orig_plaster.use_fake_user=True
return_mat=orig_plaster.copy();return_mat.name='DONOR original plaster return | neutral desaturation'
rn=return_mat.node_tree.nodes;rl=return_mat.node_tree.links;rb=next(x for x in rn if x.bl_idname=='ShaderNodeBsdfPrincipled')
old=rb.inputs['Base Color'].links[0].from_socket
hs=rn.new('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=.12;hs.inputs['Value'].default_value=.88;rl.new(old,hs.inputs['Color']);rl.new(hs.outputs['Color'],rb.inputs['Base Color'])
front_expected={'wall_window_centered_double_03':3360,'wall_window_centered_large_03':3152}
for o in objs.values():
 if o.name not in front_expected:continue
 ids=[i for i,x in enumerate(o.material_slots) if x.material==orig_plaster]
 assert len(ids)==1
 orig_idx=ids[0];o.material_slots[orig_idx].material=return_mat
 o.data.materials.append(neutral);newidx=len(o.data.materials)-1
 uv2=o.data.uv_layers.new(name=uv.uv_map);M=o.matrix_world
 front_count=0
 for f in o.data.polygons:
  normal=(M.to_3x3()@f.normal).normalized();axis=max(range(3),key=lambda k:abs(normal[k]));sign=1 if normal[axis]>=0 else -1
  world=[M@o.data.vertices[o.data.loops[li].vertex_index].co for li in f.loop_indices]
  # glTF outward plane z=0,+Z converts to Blender y=0,-Y.
  if f.material_index==orig_idx and normal.y<-.999 and max(abs(p.y) for p in world)<1e-5:
   f.material_index=newidx;front_count+=len(f.vertices)-2
  for li,pt in zip(f.loop_indices,world):
   if axis==0:u=pt.y*sign;vv=pt.z
   elif axis==1:u=-pt.x*sign;vv=pt.z
   else:u=pt.x*sign;vv=pt.y
   uv2.data[li].uv=(u/1.2,vv/1.2)
 assert front_count==front_expected[o.name],(o.name,front_count,front_expected)
 if len(o.data.uv_layers)>1:o.data.uv_layers.active_index=0
 changes={'node':o.name,'front_exact_triangles':front_count,'original_plaster_slot':orig_idx,'return_material':return_mat.name,'new_material':neutral.name}
 o['rebound_slots_json']=json.dumps(changes);rebind.append(changes)
# Ensure original selected object PBR images remain packed, source texture role colorspaces from glTF import.
for im in bpy.data.images:
 if im.source=='FILE' and im.filepath and not im.packed_file:
  im.pack()
# Layout groups by source-local evaluated coordinates. Paired wall/window retain exact relative placement.
def verts_world(o):return [o.matrix_world@v.co for v in o.data.vertices]
def bounds(ob):
 allv=[p for o in ob for p in verts_world(o)];return [min(v[i] for v in allv) for i in range(3)],[max(v[i] for v in allv) for i in range(3)]
groups=[
 ('door/window 03',['door_window_small_03'],-3.85,0),
 ('door offset 01',['door_offset_small_01'],-.62,0),
 ('double window 02',['window_centered_double_02'],2.75,0),
 ('double wall pair 03',['wall_window_centered_double_03','window_centered_double_03'],-2.1,3.25),
 ('large wall pair 03',['wall_window_centered_large_03','window_centered_large_03'],2.0,3.25)]
inventory=[]
for name,names,x,z in groups:
 os=[objs[n] for n in names];lo,hi=bounds(os)
 # shift group together; source front plane likely -Y, verify actual view.
 off=Vector((x-(lo[0]+hi[0])*.5,-(lo[1]+hi[1])*.5,z-lo[2]))
 for o in os:o.matrix_world=Matrix.Translation(off)@o.matrix_world
 bpy.context.view_layer.update()
 bb=bounds(os)
 inventory.append({'gallery_group':name,'nodes':names,'source_common_bounds': [lo,hi],'gallery_bounds':bb,'group_translation':list(off)})
# Simple neutral review backdrops for separate module inspection, not part of donor admission.
def material(name,color,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;return m
platform=material('Review backdrop',(.13,.16,.16),.8)
def box(name,loc,dim,m):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=dim
 for c in list(o.users_collection):c.objects.unlink(o)
 stage.objects.link(o);o.data.materials.append(m);return o
box('Review wall behind modules',(0,.80,3.0),(12,.10,6.85),platform)
box('Review floor',(0,0,-.095),(12,3,.19),platform)
# Backdrop labels are 3D text only in review collection, not donor.
for label,x,z in [('door + frame',-3.85,-.23),('offset door',-.62,-.23),('double window',2.75,-.23),('double wall pair',-2.1,3.03),('large wall pair',2.0,3.03)]:
 c=bpy.data.curves.new(label,'FONT');c.body=label;c.align_x='CENTER';c.size=.19;o=bpy.data.objects.new('Review label '+label,c);stage.objects.link(o);o.location=(x,-.34,z);o.rotation_euler=(math.pi/2,0,0);c.materials.append(material('Review label cream',(0.76,.80,.73),.8))
world=bpy.data.worlds.new('Neutral overcast gallery');world.use_nodes=True;S.world=world;world.node_tree.nodes.get('Background').inputs[0].default_value=(.48,.53,.55,1);world.node_tree.nodes.get('Background').inputs[1].default_value=.68
def area(n,loc,aim,energy,size):
 d=bpy.data.lights.new(n,'AREA');d.energy=energy;d.shape='DISK';d.size=size;o=bpy.data.objects.new(n,d);stage.objects.link(o);o.location=loc;o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler()
area('Gallery large neutral sky',(-4,-7,8),(0,0,3),1800,6)
c=bpy.data.cameras.new('Donor front gallery');c.type='ORTHO';c.ortho_scale=12.9;o=bpy.data.objects.new(c.name,c);stage.objects.link(o);o.location=(0,-15,4.2);o.rotation_euler=(Vector((0,0,3.15))-o.location).to_track_quat('-Z','Y').to_euler();S.camera=o
S.render.engine='CYCLES';S.cycles.samples=12;S.cycles.use_denoising=False;S.render.threads_mode='FIXED';S.render.threads=2;S.render.resolution_x=1280;S.render.resolution_y=850;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=str(H/'donor_gallery.png');S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.35
# Actual mesh triangle count and UV/material roles; no admission claim.
stats=[]
for o in objs.values():
 o.data.calc_loop_triangles()
 stats.append({'name':o.name,'tris':len(o.data.loop_triangles),'uv_names':[u.name for u in o.data.uv_layers],'has_custom_normals':o.data.has_custom_normals,'source_matrix':list(o['source_base_matrix_identical_catalog_reset']),'materials':[m.name for m in o.data.materials],'gallery_world_bounds':bounds([o])})
assert sum(x['tris'] for x in stats)==rec['selected_source_triangles'],(stats,rec)
json.dump({'scope':'actual selected source preview, not full kit/canonical/AAA','source_selection':rec,'actual_import_stats':stats,'neutral_rebinds':rebind,'gallery_groups':inventory,'source_normals_and_original_UV_preserved':True,'neutral_actual_wall_maps_source':rr['official_existing_receipt'],'new_metric_repeat':1.2,'normal_strength':.18},open(H/'actual_donor_gallery_manifest.json','w'),indent=2)
bpy.ops.wm.save_as_mainfile(filepath=str(H/'Selected_CC0_Facade_Donor_Gallery.blend'),compress=True)
print('DONOR_GALLERY_SAVED',len(stats),sum(x['tris'] for x in stats),flush=True)
