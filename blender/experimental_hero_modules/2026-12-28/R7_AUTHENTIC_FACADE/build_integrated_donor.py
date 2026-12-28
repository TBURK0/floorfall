"""Experimental authentic facade selection -> actual measured R6 near-branch receiver.
Only conditional gallery-approved large/double wall/window pairs; no unrelated donor/hero edits.
"""
import bpy,sys,json,hashlib
from pathlib import Path
from mathutils import Matrix,Vector
H=Path(__file__).resolve().parent;P=H.parent/'R7_SOURCE';E=P/'donor_eval'
R6=H.parent/'R6/Floorfall_A01_Kestrel_Mini_Alley_R6.blend';DONOR=E/'Selected_CC0_Facade_Donor_Gallery.blend';MAN=E/'actual_donor_gallery_manifest.json'
sys.path.insert(0,str(P));sys.path.insert(0,str(E))
from receiver_fit_helper import verify_sources,load_templates,replace_near_bay,worldbox,closebox
from context_donor_finish import age_donor_wall,add_measured_utility
M=verify_sources(R6,DONOR,MAN)
# Root explicitly selected newer exact R7 L-market including grounded native CC0 bag. The helper remeasures left receiver natively.
INPUT=H.parents[1]/'hero_vertical_b/R7_market_actual/Floorfall_R7_L_Market_Actual.blend'
assert hashlib.sha256(INPUT.read_bytes()).hexdigest()=='3e3303e2e922ec0aa7309244a3e5d27613025daa072e642059d142cfb7f1a76d'
bpy.ops.wm.open_mainfile(filepath=str(INPUT));S=bpy.context.scene
bag=bpy.data.objects['CC0 R2 trashbag placement 1'];bag_bounds_before=worldbox(bag)
assert closebox(bag_bounds_before,[[13.143790245,.109283060,.189000085],[13.502877235,.424050301,.579999685]],.0001)
# Blender libraries.load may mutate the input names vector into objects; normalize by actual source custom property.
templates0=load_templates(DONOR,M);templates={o['source_name']:o for o in templates0.values()}
stats={x['name']:x for x in M['actual_import_stats']}
# Library-linked unlinked object's matrix_world may be stale until evaluation; explicitly restore exact verified gallery transform for fit helper.
for n,o in templates.items():
 q=stats[n];base=Matrix([q['source_matrix'][j:j+4] for j in range(0,16,4)])
 group=next(x for x in M['gallery_groups'] if n in x['nodes'])
 o.matrix_world=Matrix.Translation(group['group_translation'])@base
C=bpy.data.collections.new('R7 donor | exact recovered CC0 residential utility wing');S.collection.children.link(C)
# Large pair conditional first; stagger with double pair. Avoid j0 known riser interference.
choices=[(0,1,'large'),(1,1,'double'),(0,2,'double'),(1,2,'large'),(2,1,'large')]
results=[]
for floor,cell,kind in choices:
 result=replace_near_bay(S,C,templates,M,floor,cell,kind)
 results.append(result);print('R7_DONOR_RECEIVER',floor,cell,kind,result['state'],len(result.get('hits',[])),flush=True)
# No positive overlaps or forced admission; any HOLD preserved unchanged.
clear=[r for r in results if r['state'].startswith('PAIRED')]
assert clear,results
finished=[];infill_materials={}
for r in clear:
 kind=r['kind']
 for p in r['placed']:
  o=bpy.data.objects[p['name']]
  if p['role']=='authentic donor' and p['source'].startswith('wall_window'):
   q=age_donor_wall(o,kind);finished.append(q)
  elif p['role']=='structural infill':
   old=o.data.materials[0];m=infill_materials.get(kind)
   if m is None:
    m=old.copy();m.name='R7 aged structural cast receiver infill '+kind
    bs=next(n for n in m.node_tree.nodes if n.bl_idname=='ShaderNodeBsdfPrincipled')
    mix=bs.inputs['Base Color'].links[0].from_node;assert mix.bl_idname=='ShaderNodeMixRGB' and mix.blend_type=='MULTIPLY'
    mix.inputs[0].default_value=1;mix.inputs[2].default_value=(.38,.42,.47,1) if kind=='large' else (.44,.46,.48,1)
    infill_materials[kind]=m
   o.data.materials[0]=m
bpy.context.view_layer.update()
utility=add_measured_utility(S,C,bay_joint_y=4.75) if any(r['cell']==1 for r in clear) else {'status':'HOLD_NO_ADMITTED_BAY'}
assert closebox(worldbox(bag),bag_bounds_before,1e-7)
# Unlinked exact donor templates contain selected-only mesh data; they are not scene objects.
# Preserve source copy in donor gallery file; candidate stores only actual linked admissions.
# Remove orphan appended template objects so final asset inventory does not falsely include a non-admitted kit.
for o in templates.values():bpy.data.objects.remove(o,do_unlink=True)
# Keep original R6 matched clear branch camera and add oblique actual donor receiver view.
V=bpy.data.collections['REVIEW | sky & cameras']
d=bpy.data.cameras.new('R7 donor branch oblique');d.lens=27;d.clip_end=200;o=bpy.data.objects.new(d.name,d);V.objects.link(o)
o.location=(12.05,-1.95,1.72);o.rotation_euler=(Vector((8.88,4.05,2.45))-o.location).to_track_quat('-Z','Y').to_euler()
S.camera=bpy.data.objects['R6 R5 matched clear branch'];S.cycles.use_denoising=False;S.render.threads_mode='FIXED';S.render.threads=2
D=bpy.context.evaluated_depsgraph_get();inventory=[]
for o in C.objects:
 if o.type not in ('MESH','CURVE'):continue
 e=o.evaluated_get(D);me=e.to_mesh();me.calc_loop_triangles();inventory.append({'name':o.name,'triangles':len(me.loop_triangles),'custom_normals':o.data.has_custom_normals if o.type=='MESH' else None,'UV_layers':[u.name for u in o.data.uv_layers] if o.type=='MESH' else []});e.to_mesh_clear()
assert max(q['triangles'] for q in inventory)<17000
json.dump({'state':'R7 exact donor receivers experimental not AAA','input_R7_L_market_sha256':hashlib.sha256(INPUT.read_bytes()).hexdigest(),'baseline_R6_geometry_source_sha256':hashlib.sha256(R6.read_bytes()).hexdigest(),'donor_gallery_sha256':hashlib.sha256(DONOR.read_bytes()).hexdigest(),'conditional_candidates':results,'actual_admitted_count':len(clear),'finished_actual_front_materials':finished,'utility':utility,'actual_new_inventory':inventory,'max_new_chunk_tris':max(x['triangles'] for x in inventory),'new_total_tris':sum(x['triangles'] for x in inventory),'hero_A_B_and_R7_L_market_and_grounded_bag_not_edited':True,'actual_grounded_bag_bbox_preserved':bag_bounds_before},open(H/'manifest_r7_donor.json','w'),indent=2)
bpy.ops.wm.save_as_mainfile(filepath=str(H/'Floorfall_R7_Authentic_Facade_Experimental.blend'),compress=True)
print('R7_DONOR_SAVED',len(clear),utility['status'],len(inventory),flush=True)
