"""E calibrated source-only successor: same D geometry, view/lighting. Exact scans, local material controls.
Broad rough cast is a physical material response test, not new scan/portable/queue proof.
"""
from pathlib import Path
import bpy,hashlib,json
from mathutils import Vector
E=Path(__file__).resolve().parent;D=E.parent/'floorfall_cloud_r12_material_D';CC=E.parent/'floorfall_cloud_cc0_r12';PLAIN=E.parent/'floorfall_cloud_cc0_plaincast_r12';SRC=D/'R12_material_D_selective.blend'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(SRC)=='e889802b3798d60feaa253b80a251494a2fd820baf096ab61b9ccce62019c79c' and Path(bpy.data.filepath).resolve()==SRC
assert sha(D/'ACTUAL_D_RECEIPT.json')=='6261dbd1f5e18c8df0971d78b0a604d6fbc06fcad34aa61799137b053f9b4e74' and sha(D/'D_ACTUAL_SELECTIVE_UV_READBACK.json')=='aeae840fff4b92fa91a60339a652bcc5394d5a30a0cdea43eb21aa57abf9c643'
assert sha(CC/'SOURCE_MANIFEST.json')=='b0bbb7aa55e51d455563c5d00f21324fee4346cda58381ec17aadb18837889f6' and sha(PLAIN/'SOURCE_MANIFEST.json')=='76cdc12188b7053ea0d6a25f7b74783e91fbec9ccfaaadbc06a2a506fa9b443a'
read=json.loads((D/'D_ACTUAL_SELECTIVE_UV_READBACK.json').read_text());s=bpy.context.scene;cam=s.camera;sun=bpy.data.objects['Broad overcast directional sunlight'];world=s.world

def controls():return {'camera_matrix':[list(r)for r in cam.matrix_world],'lens':cam.data.lens,'sun_matrix':[list(r)for r in sun.matrix_world],'sun_energy':sun.data.energy,'sun_angle':sun.data.angle,'world_bg':list(world.node_tree.nodes.get('Background').inputs[0].default_value),'world_strength':world.node_tree.nodes.get('Background').inputs[1].default_value,'exposure':s.view_settings.exposure,'view_transform':s.view_settings.view_transform,'look':s.view_settings.look,'resolution':[s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage]}
old=controls();assert old==read['exact_B_camera_daylight']
# Preserve all ten actual original source bytes, actual path/size/colorspace as opened by D.
raw=[]
for r in read['actual_image_roles']:
 p=Path(r['path']);assert p.is_absolute()and p.is_file()and not p.is_symlink()and p.stat().st_size==r['bytes']and sha(p)==r['sha256']
 n=bpy.data.images[r['asset']+' exact '+r['role']];assert Path(bpy.path.abspath(n.filepath)).resolve()==p and tuple(n.size)==(2048,2048) and n.colorspace_settings.name==r['colorspace'];raw.append(r)
assert len(raw)==10
metric=bpy.data.objects['Metric world origin (1 Blender unit = 1 metre)']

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

def rng(m,x,a,b,c,d,label=''):
 n=node(m,'ShaderNodeMapRange',label);n.clamp=True;put(m,n,'Value',x);n.inputs['From Min'].default_value=a;n.inputs['From Max'].default_value=b;n.inputs['To Min'].default_value=c;n.inputs['To Max'].default_value=d;return n.outputs['Result']

def prod(m,a,b):return mathn(m,'MULTIPLY',a,b)
def maxn(m,a,b):return mathn(m,'MAXIMUM',a,b)

def sep(m):n=node(m,'ShaderNodeTexCoord','E metric weather coordinate');n.object=metric;p=node(m,'ShaderNodeSeparateXYZ','E gravity coordinates');put(m,p,0,n.outputs['Object']);return p.outputs['X'],p.outputs['Y'],p.outputs['Z']
def absd(m,a,b):return mathn(m,'ABSOLUTE',mathn(m,'SUBTRACT',a,b))

def stain(m,x,z,c,head,L,w):
 d=mathn(m,'SUBTRACT',head,z);t=rng(m,d,0,L,w,.008);side=mathn(m,'DIVIDE',absd(m,x,c),t);return prod(m,prod(m,rng(m,side,.30,1,1,0),rng(m,d,0,.012,0,1)),rng(m,d,L*.45,L,1,0))

def scalar_blend(m,a,b,f):return mathn(m,'ADD',prod(m,a,mathn(m,'SUBTRACT',1.,f)),prod(m,b,f))
def vector_blend(m,a,b,f):
 u=node(m,'ShaderNodeVectorMath','E protected normal');u.operation='SCALE';put(m,u,0,a);put(m,u,'Scale',mathn(m,'SUBTRACT',1.,f));v=node(m,'ShaderNodeVectorMath','E scan normal');v.operation='SCALE';put(m,v,0,b);put(m,v,'Scale',f);n=node(m,'ShaderNodeVectorMath','E normal mix');n.operation='ADD';put(m,n,0,u.outputs['Vector']);put(m,n,1,v.outputs['Vector']);nt=node(m,'ShaderNodeVectorMath','E normalized normal');nt.operation='NORMALIZE';put(m,nt,0,n.outputs['Vector']);return nt.outputs['Vector']

rows=[]
# Two broad actual rough-concrete material roles only. Source normal pixels unchanged; actual normal-map strength calibrated for poured cast rather than exaggerated stucco.
for name,tint,base,extra in [('Cast concrete | weathered warm grey',(.61,.64,.67),.34,.18),('Precast patch | pale mottled cement',(.67,.69,.71),.40,.15)]:
 m=bpy.data.materials[name];g=one(m,'gravity anchored stain');base_moss=get(g,1).node;assert base_moss.bl_idname=='ShaderNodeMixRGB';diff=get(base_moss,1);assert diff.node.image.name=='rough_concrete exact diff'
 hs=node(m,'ShaderNodeHueSaturation','E cast binder desaturation | material calibration');hs.inputs['Saturation'].default_value=.66;hs.inputs['Value'].default_value=1.;put(m,hs,'Color',diff)
 mix=node(m,'ShaderNodeMixRGB','E explicit linear base multiplier | not baked shadow');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1.;put(m,mix,1,hs.outputs['Color']);put(m,mix,2,(*tint,1));put(m,base_moss,1,mix.outputs[0])
 # Preserve true B localized aggregate bump, use its original mask as bounded stronger scan response only there.
 nm=one(m,'C exact OpenGL tangent normal');assert nm.space=='TANGENT' and get(nm,'Color').node.image.name=='rough_concrete exact nor_gl' and not nm.inputs['Strength'].is_linked and nm.inputs['Strength'].default_value==1.
 bump=one(m,'Local coarse aggregate spall depth');h=get(bump,'Height').node;assert h.bl_idname=='ShaderNodeMath' and h.operation=='MULTIPLY';local=get(h,0);strength=mathn(m,'ADD',base,prod(m,extra,local),'E normal strength stronger only on local old aggregate patch');put(m,nm,'Strength',strength)
 rows.append({'material':name,'source':'rough_concrete original exact','shader_linear_multiplier':tint,'shader_saturation':.66,'scan_normal_broad':base,'scan_normal_max_local_aggregate':base+extra,'A_ground_moss_B_causal_stain_and_roughness_unchanged':True,'source_pixels_unchanged':True})
# D boardform actual separate middle cast material and all its source/normal nodes untouched.
board=bpy.data.materials['D one old board-form insert | CC0 slab scan'];assert bpy.data.objects['Real panel: middle cast'].data.materials[0]==board
# Preserve D's coupled mask and add only one narrow physically rooted door handle-foot runoff, plus two lower bolt drip tails.
door=bpy.data.materials['B access leaf | chipped coating at actual door perimeter'];masknode=one(door,'D exact B localized coat loss mask');oldmask=masknode.outputs[0];oldlinks=[(l.to_node,l.to_socket)for l in list(oldmask.links)];assert len(oldlinks)>=4
x,y,z=sep(door);extra=0.
for c,head,L,w in [(1.0675,1.29,.15,.038),(.20,1.13,.043,.039),(1.16,1.13,.043,.039)]:extra=maxn(door,extra,stain(door,x,z,c,head,L,w))
extra=prod(door,extra,.64);newmask=maxn(door,oldmask,extra);# same one mask for actual diffuse, rough, metal, and normalized GL blend
for n,to in oldlinks:
 # Reattach each original consuming socket only; new mask's own input intentionally still uses immutable old mask.
 for lk in list(to.links):assert lk.from_socket==oldmask;door.node_tree.links.remove(lk)
 door.node_tree.links.new(newmask,to)
rows.append({'material':door.name,'additional_local_scan_mask_roots':[[1.0675,1.29,.15,.038],[.20,1.13,.043,.039],[1.16,1.13,.043,.039]],'root_actual_geometry':'handle right anchor leg x1.055..1.08,z1.29..1.315, lower screws x.20/1.16,z1.13','same_mask_all_D_four_roles':True,'old_D_mask_retained_as_max_component':True,'protected_center_unchanged':True})
# Pipe weather localized to actual clamp and bracket seats. No whole pipe scan, no false fluid flow/soot.
UV='E_pipe_metric_tangent';metalimg={role:bpy.data.images['rusty_metal_04 exact '+role]for role in ('diff','nor_gl','rough','metal')}

def pipe_uv(o,period=2.):
 me=o.data;assert me.uv_layers.get(UV)is None;uv=me.uv_layers.new(name=UV);me.uv_layers.active=uv;normmat=o.matrix_world.to_3x3().inverted().transposed();err=0.;count=0
 for p in me.polygons:
  n=(normmat@p.normal).normalized();v0=Vector((0,0,1))if abs(n.z)<.94 else Vector((0,1,0));v=(v0-n*v0.dot(n)).normalized();u=v.cross(n).normalized();v=n.cross(u).normalized();assert u.cross(v).dot(n)>.999999
  for li in p.loop_indices:
   w=o.matrix_world@me.vertices[me.loops[li].vertex_index].co;uv.data[li].uv=(w.dot(u)/period+.12,w.dot(v)/period+.37)
  ls=list(p.loop_indices)
  for i,li in enumerate(ls):
   lj=ls[(i+1)%len(ls)];x=o.matrix_world@me.vertices[me.loops[li].vertex_index].co;y=o.matrix_world@me.vertices[me.loops[lj].vertex_index].co;err=max(err,abs((x-y).length-(uv.data[li].uv-uv.data[lj].uv).length*period));count+=1
 assert err<2e-5 and count;return count,err

def input_bind(m):
 uv=node(m,'ShaderNodeUVMap','E local hardware metric UV');uv.uv_map=UV;a={}
 for k,img in metalimg.items():
  t=node(m,'ShaderNodeTexImage','E exact local hardware rust '+k);t.image=img;t.extension='REPEAT';t.interpolation='Linear';put(m,t,'Vector',uv.outputs['UV']);a[k]=t.outputs['Color']
 nm=node(m,'ShaderNodeNormalMap','E local hardware GL tangent');nm.space='TANGENT';nm.uv_map=UV;nm.inputs['Strength'].default_value=.55;put(m,nm,'Color',a['nor_gl']);a['normal']=nm.outputs['Normal'];return a

def linked_or_default(bs,k):
 a=bs.inputs[k];return get(bs,k)if a.is_linked else tuple(a.default_value)if k=='Base Color'else a.default_value
hardware=[]
for o in sorted(s.objects,key=lambda o:o.name):
 if not(o.name.startswith('Pipe clamp ring')or o.name.startswith('Pipe bracket seated to wall')):continue
 assert o.type=='MESH' and len(o.data.materials)==1;bb=[o.matrix_world@Vector(v)for v in o.bound_box];zl=min(v.z for v in bb);zh=max(v.z for v in bb);assert .02<zh-zl<.12
 m=o.data.materials[0].copy();m.name='E localized corroded seat | '+o.name;o.data.materials[0]=m;bs=m.node_tree.nodes.get('Principled BSDF');a=input_bind(m);x,y,z=sep(m);# lower clamp lip retains water; upper protected, no whole component blanket
 f=prod(m,rng(m,z,zl+(zh-zl)*.10,zl+(zh-zl)*.57,.80,0.),.76)
 c0=linked_or_default(bs,'Base Color');r0=linked_or_default(bs,'Roughness');me0=linked_or_default(bs,'Metallic');n0=linked_or_default(bs,'Normal');cb=node(m,'ShaderNodeMixRGB','E clamp lower lip actual corrosion');put(m,cb,0,f);put(m,cb,1,c0);put(m,cb,2,a['diff']);put(m,bs,'Base Color',cb.outputs[0]);put(m,bs,'Roughness',scalar_blend(m,r0,a['rough'],f));put(m,bs,'Metallic',scalar_blend(m,me0,a['metal'],f))
 if isinstance(n0,bpy.types.NodeSocket):put(m,bs,'Normal',vector_blend(m,n0,a['normal'],f))
 else:
  ng=node(m,'ShaderNodeNewGeometry','E prior geometric normal');put(m,bs,'Normal',vector_blend(m,ng.outputs['Normal'],a['normal'],f))
 count,err=pipe_uv(o);hardware.append({'name':o.name,'world_z':[zl,zh],'base_uv_edges':count,'max_metric_error_m':err,'scan_period_m':2.,'lower_lip_only_max_mask':.608,'same_role_mask_diff_rough_metal_normal':True})
assert len(hardware)==6
assert controls()==old
s.cycles.use_denoising=False;s.cycles.samples=64;s.render.threads_mode='FIXED';s.render.threads=4;s.render.filepath=str(E/'R12_material_E.png');assert not (E/'R12_material_E.blend').exists()and not(E/'R12_material_E.png').exists()
s['Evidence']='E actual original CC0 scan map roles preserved, calibrated broad cast shader normal/tone, physically localized cabinet+clamp weather; same D geometry/daylight/camera, not runtime or AAA.'
bpy.ops.wm.save_as_mainfile(filepath=str(E/'R12_material_E.blend'))
(E/'E_ACTUAL_MATERIAL_READBACK.json').write_text(json.dumps({'state':'ACTUAL_E_LOCAL_SHADER_CALIBRATION_NOT_ART_NOT_NATIVE','exact_D_blend_sha256':sha(SRC),'exact_D_camera_daylight':old,'actual_source_images':raw,'broad_cast_tone_and_normal_calibration':rows,'actual_local_hardware_UV_rows':hardware,'no_source_pixel_edits':True,'D_geometry_unchanged':True,'one_boardform_insert_unchanged':True,'no_evaluated_bevel_gate':True},indent=2))
bpy.ops.render.render(write_still=True)
