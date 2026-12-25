"""C actual CC0 scan diagnostic. Same B physical geometry/camera/daylight; preserve B bounded causal weather.
No source recolor, resample, upscale, bake, or runtime claim; explicit metric UV and GL tangent normal.
"""
from pathlib import Path
import bpy,hashlib,json,math
from mathutils import Vector
D=Path(__file__).resolve().parent;B=D.parent/'floorfall_cloud_r12_material_B';CC=D.parent/'floorfall_cloud_cc0_r12';SRC=B/'R12_material_B.blend'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(SRC)=='8e965e1f5c7c989a9dc21fe632633fe48284c85b754c46ed3ccbdb05b906d16f' and Path(bpy.data.filepath).resolve()==SRC
assert sha(B/'ACTUAL_B_RECEIPT.json')=='5724da6a736c6658771e9406879c60fbdda65bc12c9345b73b85931ac0f489bc'
assert sha(CC/'SOURCE_MANIFEST.json')=='b0bbb7aa55e51d455563c5d00f21324fee4346cda58381ec17aadb18837889f6'
M=json.loads((CC/'SOURCE_MANIFEST.json').read_text());assert M['state']=='ACTUAL_OFFICIAL_CC0_SOURCE_DOWNLOADS_NOT_NATIVE_NOT_ART' and set(M['sets'])=={'concrete_slab_wall_02','rusty_metal_04'}
s=bpy.context.scene;cam=s.camera;sun=bpy.data.objects['Broad overcast directional sunlight'];world=s.world

def controls():return {'camera_matrix':[list(r)for r in cam.matrix_world],'lens':cam.data.lens,'sun_matrix':[list(r)for r in sun.matrix_world],'sun_energy':sun.data.energy,'sun_angle':sun.data.angle,'world_bg':list(world.node_tree.nodes.get('Background').inputs[0].default_value),'world_strength':world.node_tree.nodes.get('Background').inputs[1].default_value,'exposure':s.view_settings.exposure,'view_transform':s.view_settings.view_transform,'look':s.view_settings.look,'resolution':[s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage]}
old=controls();assert old==json.loads((B/'B_ACTUAL_SOURCE_READBACK.json').read_text())['exact_A_camera_daylight_controls']
UV='C_source_metric_tangent'
images={};actual_maps=[]
for asset,setrow in M['sets'].items():
 assert setrow['license']=='CC0 1.0' and setrow['published_width_m']==(2.1 if asset=='concrete_slab_wall_02' else 2.0)
 images[asset]={}
 for role,r in setrow['actual_2k_role_files'].items():
  p=CC/asset/r['file'];assert p.is_file() and not p.is_symlink() and p.stat().st_size==r['bytes'] and sha(p)==r['sha256'] and r['dimensions']==[2048,2048]
  a=bpy.data.images.load(str(p),check_existing=False);a.name=asset+' exact '+role;a.colorspace_settings.name='sRGB' if role=='diff' else 'Non-Color';assert tuple(a.size)==(2048,2048)
  images[asset][role]=a;actual_maps.append({'asset':asset,'role':role,'path':str(p),'sha256':r['sha256'],'bytes':r['bytes'],'size':list(a.size),'colorspace':a.colorspace_settings.name,'source_original_bytes':True,'not_baked':True})
assert len(actual_maps)==7

def sock(n,k):
 a=n.inputs[k];assert a.is_linked and len(a.links)==1;return a.links[0].from_node

def node(m,t,label):n=m.node_tree.nodes.new(t);n.label=label;return n

def input_(m,n,k,v):
 a=n.inputs[k]
 for l in list(a.links):m.node_tree.links.remove(l)
 if isinstance(v,bpy.types.NodeSocket):m.node_tree.links.new(v,a)
 else:a.default_value=v

def label(m,name):
 a=[n for n in m.node_tree.nodes if n.label==name];assert len(a)==1,(m.name,name,[n.label for n in a]);return a[0]

def bindings(m,asset):
 n=node(m,'ShaderNodeUVMap','C exact metric UV');n.uv_map=UV;inputs={}
 for role,img in images[asset].items():
  t=node(m,'ShaderNodeTexImage','C source '+asset+' '+role);t.image=img;t.interpolation='Linear';t.extension='REPEAT';input_(m,t,'Vector',n.outputs['UV']);inputs[role]=t.outputs['Color']
 nm=node(m,'ShaderNodeNormalMap','C exact OpenGL tangent normal');nm.space='TANGENT';nm.uv_map=UV;nm.inputs['Strength'].default_value=1.;input_(m,nm,'Color',inputs['nor_gl']);inputs['normal']=nm.outputs['Normal'];return inputs

def bind_concrete(m):
 asset='concrete_slab_wall_02';a=bindings(m,asset);bs=m.node_tree.nodes.get('Principled BSDF')
 # Exact B graph: source color is first input of physically causal stain blend, source roughness under local delta, normal under local aggregate bump.
 g=label(m,'gravity anchored stain');assert g.bl_idname=='ShaderNodeMixRGB';input_(m,g,1,a['diff'])
 max_=sock(bs,'Roughness');assert max_.operation=='MAXIMUM';mn=sock(max_,1);assert mn.operation=='MINIMUM';add=sock(mn,1);assert add.operation=='ADD';sub=sock(add,0);assert sub.operation=='SUBTRACT';input_(m,sub,0,a['rough'])
 bn=label(m,'Local coarse aggregate spall depth');assert bn.bl_idname=='ShaderNodeBump';input_(m,bn,'Normal',a['normal']);assert sock(bs,'Normal')==bn
 assert not bs.inputs['Metallic'].is_linked and abs(bs.inputs['Metallic'].default_value)<1e-8
 return {'material':m.name,'asset':asset,'metric_repeat_m':2.1,'B_causal_mask_nodes_preserved':True,'albedo':'actual scan input to localized B stain','roughness':'actual scan input to localized B delta','normal':'GL tangent scan input to B aggregate bump','metallic':'exact dielectric zero'}

def bind_metal(m):
 asset='rusty_metal_04';a=bindings(m,asset);bs=m.node_tree.nodes.get('Principled BSDF');g=label(m,'worn exposed steel');assert g.bl_idname=='ShaderNodeMixRGB';input_(m,g,1,a['diff'])
 mn=sock(bs,'Roughness');assert mn.operation=='MINIMUM';mx=sock(mn,1);assert mx.operation=='MAXIMUM';add=sock(mx,1);assert add.operation=='ADD';sub=sock(add,0);assert sub.operation=='SUBTRACT';input_(m,sub,0,a['rough'])
 mm=sock(bs,'Metallic');assert mm.operation=='MINIMUM';ad=sock(mm,1);assert ad.operation=='ADD';pr=sock(ad,0);assert pr.operation=='MULTIPLY';input_(m,pr,0,a['metal'])
 bn=label(m,'Paint loss fine surface step');assert bn.bl_idname=='ShaderNodeBump';input_(m,bn,'Normal',a['normal']);assert sock(bs,'Normal')==bn
 return {'material':m.name,'asset':asset,'metric_repeat_m':2.,'B_local_coat_loss_nodes_preserved':True,'albedo':'actual scan input to original localized B edge/wear mask','roughness':'actual scan input to localized B delta','metallic':'actual noncolor map through B localized loss/bare metal math','normal':'GL tangent scan under B paint loss bump'}

cast=bpy.data.materials['Cast concrete | weathered warm grey'];pre=bpy.data.materials['Precast patch | pale mottled cement'];body=bpy.data.materials['Cabinet oxide edge | desaturated coated steel'];door=bpy.data.materials['B access leaf | chipped coating at actual door perimeter']
# Keep the distinct right-upper cast repair as the prior B procedural material. Other old cast panels share phase; lower repair gets different physical crop, not stretched.
upper=bpy.data.objects['Real panel: right upper cast'];retained=cast.copy();retained.name='C retained B upper repair | procedural contrast';upper.data.materials[0]=retained
matrows=[bind_concrete(cast),bind_concrete(pre),bind_metal(body),bind_metal(door)]
role_by={cast.name:('concrete_slab_wall_02',2.1),pre.name:('concrete_slab_wall_02',2.1),body.name:('rusty_metal_04',2.),door.name:('rusty_metal_04',2.)}
# Material axis per original mesh face. V follows projected world gravity-up on vertical walls; U=V×N, hence U×V=N. Horizontal top V projected global Y.
# Physically separate material relocation offsets are declared, never per-face random. Global phases keep contiguous cast parts aligned.
def phase(o,mat):
 if mat==cast.name:return (.22,.14)
 if mat==pre.name:return (.51,.32)
 if mat==door.name:return (.10,.23)
 return (.42,.16)
meshrows=[]
for o in s.objects:
 if o.type!='MESH':continue
 eligible=[m.name for m in o.data.materials if m and m.name in role_by]
 if not eligible:continue
 assert len(eligible)==1 and len(o.data.materials)==1;mat=eligible[0];asset,period=role_by[mat];ph=phase(o,mat);me=o.data
 assert me.uv_layers.get(UV) is None;uv=me.uv_layers.new(name=UV);me.uv_layers.active=uv
 normmat=o.matrix_world.to_3x3().inverted().transposed();md=0.;count=0;right_min=1.
 for p in me.polygons:
  n=(normmat@p.normal).normalized();v0=Vector((0,0,1)) if abs(n.z)<.94 else Vector((0,1,0));v=(v0-n*v0.dot(n)).normalized();u=v.cross(n).normalized();v=n.cross(u).normalized();assert abs(u.dot(v))<1e-6 and u.cross(v).dot(n)>.999999;right_min=min(right_min,u.cross(v).dot(n))
  for li in p.loop_indices:
   w=o.matrix_world@me.vertices[me.loops[li].vertex_index].co;uv.data[li].uv=(w.dot(u)/period+ph[0],w.dot(v)/period+ph[1])
  ls=list(p.loop_indices)
  for i,li in enumerate(ls):
   lj=ls[(i+1)%len(ls)];x=o.matrix_world@me.vertices[me.loops[li].vertex_index].co;y=o.matrix_world@me.vertices[me.loops[lj].vertex_index].co;d=(x-y).length;q=(uv.data[li].uv-uv.data[lj].uv).length*period;md=max(md,abs(d-q));count+=1
 assert count>0 and md<2e-5,(o.name,md)
 meshrows.append({'name':o.name,'source_role':mat,'asset':asset,'metric_repeat_m':period,'offset_uv':ph,'base_face_edge_count':count,'worst_absolute_uv_metric_error_m':md,'minimum_tangent_basis_right_handed_dot':right_min,'bevel_generated_faces_not_independently_measured':True})
assert len(meshrows)>5 and controls()==old
# All B geometry, modifiers, conditions unchanged. Exact original image paths preserved; external source folder required to reopen.
s.cycles.use_denoising=False;s.cycles.samples=64;s.render.threads_mode='FIXED';s.render.threads=4;s.render.filepath=str(D/'R12_material_C_scan.png');assert not (D/'R12_material_C_scan.blend').exists() and not (D/'R12_material_C_scan.png').exists()
s['Evidence']='C actual Poly Haven CC0 original scan maps; image mapping + prior bounded B material weather, unchanged B geometry/camera/daylight; not portable, not AAA.'
bpy.ops.wm.save_as_mainfile(filepath=str(D/'R12_material_C_scan.blend'))
(D/'C_ACTUAL_SCAN_UV_READBACK.json').write_text(json.dumps({'state':'ACTUAL_C_SCAN_SHADER_AND_BASE_MESH_METRIC_UV_NOT_ART_NOT_NATIVE','source_manifest_sha256':sha(CC/'SOURCE_MANIFEST.json'),'source_B_blend_sha256':sha(SRC),'exact_B_camera_daylight':old,'actual_image_roles':actual_maps,'actual_material_roles':matrows,'actual_mesh_uv':meshrows,'no_maps_rewritten':True,'no_2K_derivative_or_1K_claim':True,'original_external_source_folder_required':True,'same_B_geometry_modifiers':True,'retained_procedural_upper_repair':upper.name,'base_mesh_uv_not_evaluated_bevel_gate':True},indent=2))
bpy.ops.render.render(write_still=True)
