import bpy,hashlib,json
from pathlib import Path
D=Path(__file__).resolve().parent
p=D/'R12_material_study.blend'
with p.open('rb') as f: assert hashlib.file_digest(f,'sha256').hexdigest()=='aecb62e9b244644fba3e87ec791693a54565d125138e51198da067e95f6d174e'
assert Path(bpy.data.filepath).resolve()==p
s=bpy.context.scene;assert s.render.engine=='CYCLES' and s.cycles.device=='CPU' and s.render.resolution_x==1920 and s.render.resolution_y==1080
s.cycles.use_denoising=False;s.cycles.samples=64;s.render.filepath=str(D/'R12_material_macro_cpu.png');s['Recovery']='Cloud build lacks OIDN; 64 samples, denoise off, all scene/geometry/material unchanged.'
assert not (D/'R12_material_study_cpu.blend').exists() and not (D/'R12_material_macro_cpu.png').exists()
bpy.ops.wm.save_as_mainfile(filepath=str(D/'R12_material_study_cpu.blend'))
# Read actual node graph and actual evaluated mesh complexity from same scene.
rows=[]
for m in bpy.data.materials:
 if not m.use_nodes: continue
 n=m.node_tree.nodes;bs=n.get('Principled BSDF')
 if bs is None: continue
 rows.append({'name':m.name,'node_count':len(n),'actual_texture_noise_count':sum(a.bl_idname=='ShaderNodeTexNoise' for a in n),'actual_bump_count':sum(a.bl_idname=='ShaderNodeBump' for a in n),'normal_linked':bs.inputs['Normal'].is_linked,'roughness_linked':bs.inputs['Roughness'].is_linked,'metal_linked':bs.inputs['Metallic'].is_linked,'albedo_linked':bs.inputs['Base Color'].is_linked})
dg=bpy.context.evaluated_depsgraph_get();geo=[]
for o in bpy.context.scene.objects:
 if o.type!='MESH':continue
 eo=o.evaluated_get(dg);me=eo.to_mesh();me.calc_loop_triangles();geo.append({'name':o.name,'triangles':len(me.loop_triangles)});eo.to_mesh_clear()
(D/'SOURCE_NODE_READBACK.json').write_text(json.dumps({'state':'ACTUAL_BLEND_NODE_GEOMETRY_READBACK_NOT_GAME_NOT_AAA','material_rows':rows,'mesh_count':len(geo),'max_mesh_triangles':max(x['triangles']for x in geo),'total_triangles':sum(x['triangles']for x in geo),'source_mesh_rows':geo,'resolution':[s.render.resolution_x,s.render.resolution_y],'samples':s.cycles.samples,'denoise':s.cycles.use_denoising},indent=2))
bpy.ops.render.render(write_still=True)
