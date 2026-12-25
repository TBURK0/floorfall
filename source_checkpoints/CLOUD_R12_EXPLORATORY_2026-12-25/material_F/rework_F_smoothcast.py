"""F original smooth cement diagnostic, source-only until authorized.
Scuffed Cement is a real CC0 floor photograph, not a measured wall. Broad fine cement substrate,
original E coarse concrete only under physically bounded B repair/spall mask. Exact E controls.
"""
from pathlib import Path
import bpy,hashlib,json
from mathutils import Vector
F=Path(__file__).resolve().parent;E=F.parent/'floorfall_cloud_r12_material_E';D=F.parent/'floorfall_cloud_r12_material_D';CC=F.parent/'floorfall_cloud_cc0_r12';PLAIN=F.parent/'floorfall_cloud_cc0_plaincast_r12';SMOOTH=F.parent/'floorfall_cloud_cc0_smoothcast_r12';SRC=E/'R12_material_E.blend'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(SRC)=='09096d8615f3bdb782fba414bd49c0a0a5aef5de9ec6b0209efe9fa8ade8f4a9' and Path(bpy.data.filepath).resolve()==SRC
assert sha(E/'ACTUAL_E_RECEIPT.json')=='87baf7df3af9fbb051a54b849f2ce188c9e0f9a0c38aa7f5d9a4d9812a048e9b' and sha(E/'E_ACTUAL_MATERIAL_READBACK.json')=='463b5076e872a7b0c441fb8a55ed3b517e8f3993d3c8fb2a701ca418a63c235e'
assert sha(CC/'SOURCE_MANIFEST.json')=='b0bbb7aa55e51d455563c5d00f21324fee4346cda58381ec17aadb18837889f6' and sha(PLAIN/'SOURCE_MANIFEST.json')=='76cdc12188b7053ea0d6a25f7b74783e91fbec9ccfaaadbc06a2a506fa9b443a' and sha(SMOOTH/'SOURCE_MANIFEST.json')=='8e08c54f495535017740f07f7c42fab52e2013dda409e6d1bd8d4d39d01d1dd4'
read=json.loads((E/'E_ACTUAL_MATERIAL_READBACK.json').read_text());s=bpy.context.scene;cam=s.camera;sun=bpy.data.objects['Broad overcast directional sunlight'];world=s.world

def controls():return {'camera_matrix':[list(r)for r in cam.matrix_world],'lens':cam.data.lens,'sun_matrix':[list(r)for r in sun.matrix_world],'sun_energy':sun.data.energy,'sun_angle':sun.data.angle,'world_bg':list(world.node_tree.nodes.get('Background').inputs[0].default_value),'world_strength':world.node_tree.nodes.get('Background').inputs[1].default_value,'exposure':s.view_settings.exposure,'view_transform':s.view_settings.view_transform,'look':s.view_settings.look,'resolution':[s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage]}
old=controls();assert old==read['exact_D_camera_daylight']
# Prior ten role bytes and actual image bindings exactly preserved, including E hardware images.
raw=[]
for r in read['actual_source_images']:
 p=Path(r['path']);assert p.is_absolute()and p.is_file()and not p.is_symlink()and p.stat().st_size==r['bytes']and sha(p)==r['sha256'];n=bpy.data.images[r['asset']+' exact '+r['role']];assert Path(bpy.path.abspath(n.filepath)).resolve()==p and tuple(n.size)==(2048,2048) and n.colorspace_settings.name==r['colorspace'];raw.append(r)
assert len(raw)==10
M=json.loads((SMOOTH/'SOURCE_MANIFEST.json').read_text());assert M['state']=='ACTUAL_OFFICIAL_CC0_SOURCE_DOWNLOADS_NOT_NATIVE_NOT_ART' and set(M['sets'])=={'scuffed_cement'};m=M['sets']['scuffed_cement'];assert m['license']=='CC0 1.0'and m['published_width_m']==1.6;imgs={}
for role,r in m['actual_2k_role_files'].items():
 p=SMOOTH/'scuffed_cement'/r['file'];assert p.is_file()and not p.is_symlink()and p.stat().st_size==r['bytes']and sha(p)==r['sha256']and r['dimensions']==[2048,2048];n=bpy.data.images.load(str(p),check_existing=False);n.name='scuffed_cement exact '+role;n.colorspace_settings.name='sRGB'if role=='diff'else'Non-Color';assert tuple(n.size)==(2048,2048);imgs[role]=n;raw.append({'asset':'scuffed_cement','role':role,'path':str(p),'sha256':r['sha256'],'bytes':r['bytes'],'size':list(n.size),'colorspace':n.colorspace_settings.name,'source_original_bytes':True,'not_baked':True})
assert len(raw)==13 and set(imgs)=={'diff','nor_gl','rough'}
UV='F_smooth_cement_metric_tangent'

def node(m,t,name):n=m.node_tree.nodes.new(t);n.label=name;return n

def get(n,k):a=n.inputs[k];assert a.is_linked and len(a.links)==1;return a.links[0].from_socket

def one(m,name):a=[n for n in m.node_tree.nodes if n.label==name];assert len(a)==1,(m.name,name);return a[0]

def put(m,n,k,v):
 a=n.inputs[k]
 for l in list(a.links):m.node_tree.links.remove(l)
 if isinstance(v,bpy.types.NodeSocket):m.node_tree.links.new(v,a)
 else:a.default_value=v

def mathn(m,op,a,b=None,label=''):
 n=node(m,'ShaderNodeMath',label);n.operation=op;put(m,n,0,a)
 if b is not None:put(m,n,1,b)
 return n.outputs[0]

def scalar_blend(m,a,b,f):return mathn(m,'ADD',mathn(m,'MULTIPLY',a,mathn(m,'SUBTRACT',1.,f)),mathn(m,'MULTIPLY',b,f))
def vector_blend(m,a,b,f):
 u=node(m,'ShaderNodeVectorMath','F fine material normal');u.operation='SCALE';put(m,u,0,a);put(m,u,'Scale',mathn(m,'SUBTRACT',1.,f));v=node(m,'ShaderNodeVectorMath','F local actual rough repair normal');v.operation='SCALE';put(m,v,0,b);put(m,v,'Scale',f);n=node(m,'ShaderNodeVectorMath','F selected repair normal mix');n.operation='ADD';put(m,n,0,u.outputs['Vector']);put(m,n,1,v.outputs['Vector']);nt=node(m,'ShaderNodeVectorMath','F normalized normal');nt.operation='NORMALIZE';put(m,nt,0,n.outputs['Vector']);return nt.outputs['Vector']
def material(m,tint):
 bs=m.node_tree.nodes.get('Principled BSDF');g=one(m,'gravity anchored stain');base_moss=get(g,1).node;assert base_moss.bl_idname=='ShaderNodeMixRGB';old_rough_color=get(base_moss,1);assert old_rough_color.node.label=='E explicit linear base multiplier | not baked shadow'
 uv=node(m,'ShaderNodeUVMap','F exact 1.6 metre scan UV');uv.uv_map=UV;a={}
 for k,img in imgs.items():
  t=node(m,'ShaderNodeTexImage','F exact scuffed cement '+k);t.image=img;t.extension='REPEAT';t.interpolation='Linear';put(m,t,'Vector',uv.outputs['UV']);a[k]=t.outputs['Color']
 hue=node(m,'ShaderNodeHueSaturation','F neutral cement binder, source floor taupe');hue.inputs['Saturation'].default_value=.45;hue.inputs['Value'].default_value=1.;put(m,hue,'Color',a['diff']);mult=node(m,'ShaderNodeMixRGB','F documented linear neutral material tint');mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1.;put(m,mult,1,hue.outputs['Color']);put(m,mult,2,(*tint,1));put(m,base_moss,1,mult.outputs[0])
 # Existing B local aggregate material mask stays exact; prior E roughcast now used ONLY in this local repair component.
 repair=one(m,'local old spall and exposed aggregate');assert repair.bl_idname=='ShaderNodeMixRGB'and get(bs,'Base Color').node==repair;factor=get(repair,0);put(m,repair,2,old_rough_color)
 mx=get(bs,'Roughness').node;mn=get(mx,1).node;ad=get(mn,1).node;sub=get(ad,0).node;base=get(sub,0).node;assert mx.operation=='MAXIMUM'and mn.operation=='MINIMUM'and ad.operation=='ADD'and sub.operation==base.operation=='SUBTRACT';oldrough=get(base,0);assert oldrough.node.image.name=='rough_concrete exact rough';put(m,base,0,scalar_blend(m,a['rough'],oldrough,factor))
 bump=one(m,'Local coarse aggregate spall depth');assert get(bs,'Normal').node==bump;oldnorm=get(bump,'Normal');assert oldnorm.node.label=='C exact OpenGL tangent normal';nm=node(m,'ShaderNodeNormalMap','F exact softer GL tangent normal');nm.space='TANGENT';nm.uv_map=UV;nm.inputs['Strength'].default_value=1.;put(m,nm,'Color',a['nor_gl']);put(m,bump,'Normal',vector_blend(m,nm.outputs['Normal'],oldnorm,factor))
 assert not bs.inputs['Metallic'].is_linked and bs.inputs['Metallic'].default_value==0.
 return {'material':m.name,'main_source':'scuffed_cement CC0 original floor photograph, matte fine binder proxy not actual measured wall','main_repeat_m':1.6,'main_tangent_normal_strength':1.,'source_roughness_true_mean':.7510496555244551,'source_roughness_true_std':.005782542392795693,'no_strict_roughness_std_claim':True,'shader_saturation':.45,'shader_linear_neutral_tint':tint,'local_repair_source':'rough_concrete E 1.2m exact retained source underlying coupled original B aggregate mask','A_ground_moss_B_streak_B_local_repair_C_D_E_steel_untouched':True}
cast=bpy.data.materials['Cast concrete | weathered warm grey'];pre=bpy.data.materials['Precast patch | pale mottled cement'];rows=[material(cast,(.88,.94,1.)),material(pre,(.94,.97,1.))]
# Existing physically separate panels only. Distinct declared offsets avoid identical adjacent source motif; gravity-aligned, not arbitrary rotated floor scratches.
phases={'Real panel: left cast':(.19,.12),'Real panel: right upper cast':(.61,.47),'Real panel: right repair lower':(.43,.29)};uvrows=[]
for n,ph in phases.items():
 o=bpy.data.objects[n];assert o.type=='MESH'and len(o.data.materials)==1 and o.data.materials[0]in (cast,pre);me=o.data;assert me.uv_layers.get(UV)is None and me.uv_layers.get('C_source_metric_tangent')is not None;uv=me.uv_layers.new(name=UV);me.uv_layers.active=uv
 normmat=o.matrix_world.to_3x3().inverted().transposed();err=0.;count=0;mindot=1.
 for p in me.polygons:
  nrm=(normmat@p.normal).normalized();v0=Vector((0,0,1))if abs(nrm.z)<.94 else Vector((0,1,0));v=(v0-nrm*v0.dot(nrm)).normalized();u=v.cross(nrm).normalized();v=nrm.cross(u).normalized();mindot=min(mindot,u.cross(v).dot(nrm));assert mindot>.999999
  for li in p.loop_indices:
   w=o.matrix_world@me.vertices[me.loops[li].vertex_index].co;uv.data[li].uv=(w.dot(u)/1.6+ph[0],w.dot(v)/1.6+ph[1])
  ls=list(p.loop_indices)
  for i,li in enumerate(ls):
   lj=ls[(i+1)%len(ls)];x=o.matrix_world@me.vertices[me.loops[li].vertex_index].co;y=o.matrix_world@me.vertices[me.loops[lj].vertex_index].co;err=max(err,abs((x-y).length-(uv.data[li].uv-uv.data[lj].uv).length*1.6));count+=1
 assert err<2e-5 and count;uvrows.append({'name':o.name,'physical_scan_period_m':1.6,'phase_uv':ph,'base_face_edges':count,'max_metric_error_m':err,'min_tangent_handedness':mindot,'prior_1p2m_coarse_uv_preserved':True})
assert len(uvrows)==3 and bpy.data.objects['Real panel: middle cast'].data.materials[0].name=='D one old board-form insert | CC0 slab scan' and controls()==old
s.cycles.use_denoising=False;s.cycles.samples=64;s.render.threads_mode='FIXED';s.render.threads=4;s.render.filepath=str(F/'R12_material_F.png');assert not (F/'R12_material_F.blend').exists()and not(F/'R12_material_F.png').exists();s['Evidence']='F actual CC0 scuffed cement floor source used as finer binder diagnostic, original local roughcast repair/boardform/rust preserved; same geometry, camera and light, not native or AAA.'
bpy.ops.wm.save_as_mainfile(filepath=str(F/'R12_material_F.blend'))
(F/'F_ACTUAL_SOURCE_MATERIAL_READBACK.json').write_text(json.dumps({'state':'ACTUAL_F_SOURCE_ROLES_AND_METRIC_BASE_UV_NOT_ART_NOT_NATIVE','exact_E_blend_sha256':sha(SRC),'exact_E_camera_daylight':old,'actual_source_images':raw,'actual_broad_material_roles':rows,'actual_new_main_scan_base_UV':uvrows,'D_E_steel_and_hardware_untouched':True,'existing_local_patch_mask_all_three_cement_roles':True,'one_boardform_insert_untouched':True,'source_pixels_unchanged':True,'geometry_unchanged':True,'no_evaluated_bevel_or_runtime_proof':True},indent=2))
bpy.ops.render.render(write_still=True)
