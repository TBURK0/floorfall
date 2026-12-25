"""D selective CC0 scan diagnostic. Same B physical geometry/camera/daylight; preserve bounded A/B causal weather.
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
C=D.parent/'floorfall_cloud_r12_material_C';PLAIN=D.parent/'floorfall_cloud_cc0_plaincast_r12'
assert sha(C/'ACTUAL_C_RECEIPT.json')=='6c7b5a620c76abb244e51c5aa03d039f536f55b45a1b233ffb7f124a23c0ae33'
assert sha(PLAIN/'SOURCE_MANIFEST.json')=='76cdc12188b7053ea0d6a25f7b74783e91fbec9ccfaaadbc06a2a506fa9b443a'
M=json.loads((CC/'SOURCE_MANIFEST.json').read_text());P=json.loads((PLAIN/'SOURCE_MANIFEST.json').read_text());assert M['state']==P['state']=='ACTUAL_OFFICIAL_CC0_SOURCE_DOWNLOADS_NOT_NATIVE_NOT_ART' and set(M['sets'])=={'concrete_slab_wall_02','rusty_metal_04'} and set(P['sets'])=={'rough_concrete'}
M['sets'].update(P['sets']);WIDTHS={'concrete_slab_wall_02':2.1,'rusty_metal_04':2.,'rough_concrete':1.2}
s=bpy.context.scene;cam=s.camera;sun=bpy.data.objects['Broad overcast directional sunlight'];world=s.world

def controls():return {'camera_matrix':[list(r)for r in cam.matrix_world],'lens':cam.data.lens,'sun_matrix':[list(r)for r in sun.matrix_world],'sun_energy':sun.data.energy,'sun_angle':sun.data.angle,'world_bg':list(world.node_tree.nodes.get('Background').inputs[0].default_value),'world_strength':world.node_tree.nodes.get('Background').inputs[1].default_value,'exposure':s.view_settings.exposure,'view_transform':s.view_settings.view_transform,'look':s.view_settings.look,'resolution':[s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage]}
old=controls();assert old==json.loads((B/'B_ACTUAL_SOURCE_READBACK.json').read_text())['exact_A_camera_daylight_controls']
UV='C_source_metric_tangent'
images={};actual_maps=[]
for asset,setrow in M['sets'].items():
 assert setrow['license']=='CC0 1.0' and setrow['published_width_m']==WIDTHS[asset]
 images[asset]={}
 for role,r in setrow['actual_2k_role_files'].items():
  p=(PLAIN if asset=='rough_concrete' else CC)/asset/r['file'];assert p.is_file() and not p.is_symlink() and p.stat().st_size==r['bytes'] and sha(p)==r['sha256'] and r['dimensions']==[2048,2048]
  a=bpy.data.images.load(str(p),check_existing=False);a.name=asset+' exact '+role;a.colorspace_settings.name='sRGB' if role=='diff' else 'Non-Color';assert tuple(a.size)==(2048,2048)
  images[asset][role]=a;actual_maps.append({'asset':asset,'role':role,'path':str(p),'sha256':r['sha256'],'bytes':r['bytes'],'size':list(a.size),'colorspace':a.colorspace_settings.name,'source_original_bytes':True,'not_baked':True})
assert len(actual_maps)==10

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

def bind_concrete(m,asset):
 a=bindings(m,asset);bs=m.node_tree.nodes.get('Principled BSDF')
 # Preserve A bounded base moss and B physical streak/spall masks. Only substitute unweathered source under existing mask math.
 g=label(m,'gravity anchored stain');assert g.bl_idname=='ShaderNodeMixRGB';old_base=sock(g,1);assert old_base.bl_idname=='ShaderNodeMixRGB' and not old_base.inputs[2].is_linked and all(abs(a-b)<1e-6 for a,b in zip(old_base.inputs[2].default_value,(.033,.055,.022,1.)))
 input_(m,old_base,1,a['diff'])
 max_=sock(bs,'Roughness');assert max_.operation=='MAXIMUM';mn=sock(max_,1);assert mn.operation=='MINIMUM';ad=sock(mn,1);assert ad.operation=='ADD';sub=sock(ad,0);assert sub.operation=='SUBTRACT';base_rough=sock(sub,0);assert base_rough.operation=='SUBTRACT';input_(m,base_rough,0,a['rough'])
 bn=label(m,'Local coarse aggregate spall depth');assert bn.bl_idname=='ShaderNodeBump';input_(m,bn,'Normal',a['normal']);assert sock(bs,'Normal')==bn
 assert not bs.inputs['Metallic'].is_linked and abs(bs.inputs['Metallic'].default_value)<1e-8
 return {'material':m.name,'asset':asset,'metric_repeat_m':WIDTHS[asset],'A_base_moss_and_B_causal_mask_nodes_preserved':True,'albedo':'actual scan under existing localized A ground moss and B runoff','roughness':'actual scan under A base wet+B local delta','normal':'GL tangent scan into B local aggregate bump','metallic':'dielectric zero'}

def getout(n,k):
 assert n.inputs[k].is_linked and len(n.inputs[k].links)==1;return n.inputs[k].links[0].from_socket

def math_(m,op,a,b=None,label_=''):
 n=node(m,'ShaderNodeMath',label_);n.operation=op;input_(m,n,0,a)
 if b is not None:input_(m,n,1,b)
 return n.outputs[0]

def scalar_blend(m,a,b,f):return math_(m,'ADD',math_(m,'MULTIPLY',a,math_(m,'SUBTRACT',1.,f)),math_(m,'MULTIPLY',b,f))

def vector_blend(m,a,b,f):
 u=node(m,'ShaderNodeVectorMath','D old protected normal component');u.operation='SCALE';input_(m,u,0,a);input_(m,u,'Scale',math_(m,'SUBTRACT',1.,f));v=node(m,'ShaderNodeVectorMath','D scan normal component');v.operation='SCALE';input_(m,v,0,b);input_(m,v,'Scale',f);n=node(m,'ShaderNodeVectorMath','D coupled material normal');n.operation='ADD';input_(m,n,0,u.outputs['Vector']);input_(m,n,1,v.outputs['Vector']);nt=node(m,'ShaderNodeVectorMath','D normalized blended normal');nt.operation='NORMALIZE';input_(m,nt,0,n.outputs['Vector']);return nt.outputs['Vector']

def bind_metal(m):
 asset='rusty_metal_04';a=bindings(m,asset);bs=m.node_tree.nodes.get('Principled BSDF');bare=label(m,'worn exposed steel');rust=label(m,'local oxidation only at coat loss');assert bare.bl_idname==rust.bl_idname=='ShaderNodeMixRGB' and sock(bs,'Base Color')==rust and sock(rust,1)==bare
 # B masks are physically rooted edge/contact zones, bare+rust=sum loss. Same single bounded mask controls ALL scan roles.
 f=math_(m,'MINIMUM',1.,math_(m,'MAXIMUM',0.,math_(m,'ADD',getout(bare,0),getout(rust,0))),'D exact B localized coat loss mask');# no global rust term
 c0=getout(bs,'Base Color');r0=getout(bs,'Roughness');me0=getout(bs,'Metallic');n0=getout(bs,'Normal');cb=node(m,'ShaderNodeMixRGB','D selectively expose actual scan');input_(m,cb,0,f);input_(m,cb,1,c0);input_(m,cb,2,a['diff']);input_(m,bs,'Base Color',cb.outputs[0]);input_(m,bs,'Roughness',scalar_blend(m,r0,a['rough'],f));input_(m,bs,'Metallic',scalar_blend(m,me0,a['metal'],f));input_(m,bs,'Normal',vector_blend(m,n0,a['normal'],f))
 return {'material':m.name,'asset':asset,'metric_repeat_m':2.,'exact_B_rooted_loss_mask_reused_all_four_roles':True,'protected_B_coated_material_preserved':True,'albedo':'B weathered coating versus original scan by same bounded mask','roughness':'B roughness versus actual scan by same bounded mask','metallic':'B metal versus actual scan by same bounded mask','normal':'normalized B normal versus original tangent GL scan by same bounded mask'}

cast=bpy.data.materials['Cast concrete | weathered warm grey'];pre=bpy.data.materials['Precast patch | pale mottled cement'];body=bpy.data.materials['Cabinet oxide edge | desaturated coated steel'];door=bpy.data.materials['B access leaf | chipped coating at actual door perimeter']
# Actual B middle cast is a distinct .748m-wide panel with real structural seam and chip. Restrict boardform scan to only this part; broad faces use seamless rough cast.
middle=bpy.data.objects['Real panel: middle cast'];board=cast.copy();board.name='D one old board-form insert | CC0 slab scan';middle.data.materials[0]=board
matrows=[bind_concrete(cast,'rough_concrete'),bind_concrete(pre,'rough_concrete'),bind_concrete(board,'concrete_slab_wall_02'),bind_metal(body),bind_metal(door)]
role_by={cast.name:('rough_concrete',1.2),pre.name:('rough_concrete',1.2),board.name:('concrete_slab_wall_02',2.1),body.name:('rusty_metal_04',2.),door.name:('rusty_metal_04',2.)}
# Material axis per original mesh face. V follows projected world gravity-up on vertical walls; U=V×N, hence U×V=N. Horizontal top V projected global Y.
# Physically separate material relocation offsets are declared, never per-face random. Global phases keep contiguous cast parts aligned.
def phase(o,mat):
 if mat==cast.name:return (.22,.14) if o.name!='Real panel: right upper cast' else (.57,.21)
 if mat==pre.name:return (.51,.32)
 if mat==board.name:return (.22,.14)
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
s.cycles.use_denoising=False;s.cycles.samples=64;s.render.threads_mode='FIXED';s.render.threads=4;s.render.filepath=str(D/'R12_material_D_selective.png');assert not (D/'R12_material_D_selective.blend').exists() and not (D/'R12_material_D_selective.png').exists()
s['Evidence']='D actual Poly Haven CC0 seam-free concrete + selected boardform insert and bounded scanned rust; original B geometry/camera/daylight, not portable or AAA.'
bpy.ops.wm.save_as_mainfile(filepath=str(D/'R12_material_D_selective.blend'))
(D/'D_ACTUAL_SELECTIVE_UV_READBACK.json').write_text(json.dumps({'state':'ACTUAL_D_SELECTIVE_SCAN_SHADER_AND_BASE_MESH_METRIC_UV_NOT_ART_NOT_NATIVE','source_manifest_sha256':sha(CC/'SOURCE_MANIFEST.json'),'seam_free_source_manifest_sha256':sha(PLAIN/'SOURCE_MANIFEST.json'),'prior_C_receipt_sha256':sha(C/'ACTUAL_C_RECEIPT.json'),'source_B_blend_sha256':sha(SRC),'exact_B_camera_daylight':old,'actual_image_roles':actual_maps,'actual_material_roles':matrows,'actual_mesh_uv':meshrows,'no_maps_rewritten':True,'no_2K_derivative_or_1K_claim':True,'original_external_source_folder_required':True,'same_B_geometry_modifiers':True,'only_boardform_insert':middle.name,'broad_seam_free_rough_concrete':True,'selective_rust_all_map_roles_shared_mask':True,'base_mesh_uv_not_evaluated_bevel_gate':True},indent=2))
bpy.ops.render.render(write_still=True)
